# -*- coding: utf-8 -*-
"""
sporttery_odds.py
=================

中国体彩 (竞彩) 官方赔率拼接。只用 stdlib，TTL=30 分钟磁盘缓存。

能拿到:
- had  (1X2 胜平负)
- hhad (让球胜平负, 类似亚盘)
- crs  (比分赔率)
- ttg  (总进球赔率)
- hafu (半全场)

调用:
    from sporttery_odds import get_match_had
    odds = get_match_had("United States", "Australia")
"""
from __future__ import annotations
import json, time, urllib.request, urllib.error, pathlib

_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
_API = "https://webapi.sporttery.cn/gateway/jc/football/getMatchCalculatorV1.qry?param=had,hhad,crs,ttg"
_CACHE = pathlib.Path(__file__).resolve().parent / ".api_cache" / "sporttery"
_CACHE.mkdir(parents=True, exist_ok=True)
_CACHE_FILE = _CACHE / "matches.json"
_TTL = 1800   # 30 min

# 中文 -> 项目 TEAM_DB 英文 key 映射 (只填 2026 世界杯 48 队)
ZH_TO_EN = {
    "墨西哥": "Mexico", "南非": "South Africa", "韩国": "South Korea", "捷克": "Czechia",
    "加拿大": "Canada", "波黑": "Bosnia-Herzegovina", "卡塔尔": "Qatar", "瑞士": "Switzerland",
    "巴西": "Brazil", "摩洛哥": "Morocco", "海地": "Haiti", "苏格兰": "Scotland",
    "美国": "United States", "巴拉圭": "Paraguay", "澳大利亚": "Australia", "土耳其": "Türkiye",
    "德国": "Germany", "库拉索": "Curaçao", "古拉索": "Curaçao",
    "科特迪瓦": "Ivory Coast", "厌瓜多尔": "Ecuador", "厄瓜多尔": "Ecuador",
    "荷兰": "Netherlands", "日本": "Japan", "瑞典": "Sweden", "突尼斯": "Tunisia",
    "比利时": "Belgium", "埃及": "Egypt", "伊朗": "Iran", "新西兰": "New Zealand",
    "西班牙": "Spain", "佛得角": "Cape Verde", "沙特": "Saudi Arabia",
    "沙特阿拉伯": "Saudi Arabia", "乌拉圭": "Uruguay",
    "法国": "France", "塞内加尔": "Senegal", "伊拉克": "Iraq", "挪威": "Norway",
    "阿根廷": "Argentina", "阿尔及利亚": "Algeria", "奥地利": "Austria", "约旦": "Jordan",
    "葡萄牙": "Portugal", "刚果金": "Congo DR", "乌兹别克斯坦": "Uzbekistan", "哥伦比亚": "Colombia",
    "英格兰": "England", "克罗地亚": "Croatia", "加纳": "Ghana", "巴拿马": "Panama",
}


def _read_cache():
    if not _CACHE_FILE.exists():
        return None
    try:
        d = json.loads(_CACHE_FILE.read_text(encoding="utf-8"))
        if time.time() - d.get("_saved_at", 0) > _TTL:
            return None
        return d.get("data")
    except Exception:
        return None


def _write_cache(data):
    payload = {"_saved_at": time.time(), "data": data}
    _CACHE_FILE.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def _fetch():
    req = urllib.request.Request(_API, headers={
        "User-Agent": _UA,
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.sporttery.cn/",
        "Origin": "https://www.sporttery.cn",
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())
    except Exception as e:
        print(f"[sporttery] fetch err: {type(e).__name__}: {e}")
        return None


def _all_matches():
    cached = _read_cache()
    if cached is not None:
        return cached
    raw = _fetch()
    if not raw or not raw.get("success"):
        return []
    flat = []
    for grp in raw.get("value", {}).get("matchInfoList") or []:
        for m in grp.get("subMatchList") or []:
            flat.append(m)
    _write_cache(flat)
    return flat


def _en_name(zh):
    return ZH_TO_EN.get(zh, zh)


def get_match_had(home_en: str, away_en: str) -> dict | None:
    """返回体彩 1X2 赔率，拿不到返回 None。

    输出与 the-odds-api 同型: home_odds / draw_odds / away_odds / source / last_update
    """
    for m in _all_matches():
        ev_home = _en_name(m.get("homeTeamAbbName", ""))
        ev_away = _en_name(m.get("awayTeamAbbName", ""))
        if (ev_home, ev_away) == (home_en, away_en):
            had = m.get("had") or {}
            try:
                h = float(had.get("h")); d = float(had.get("d")); a = float(had.get("a"))
            except (TypeError, ValueError):
                return None
            return {
                "home_odds": round(h, 2),
                "draw_odds": round(d, 2),
                "away_odds": round(a, 2),
                "source": "sporttery (中国体彩)",
                "last_update": had.get("updateDate", ""),
                "match_num": m.get("matchNumStr", ""),
            }
    return None


def get_match_score_odds(home_en: str, away_en: str) -> dict | None:
    """额外返回比分/总进球赔率，供与本地 Poisson 交叉验证。"""
    for m in _all_matches():
        ev_home = _en_name(m.get("homeTeamAbbName", ""))
        ev_away = _en_name(m.get("awayTeamAbbName", ""))
        if (ev_home, ev_away) == (home_en, away_en):
            crs = m.get("crs") or {}
            ttg = m.get("ttg") or {}
            return {"crs": crs, "ttg": ttg}
    return None


def list_available() -> list:
    out = []
    for m in _all_matches():
        out.append({
            "home_zh": m.get("homeTeamAbbName"),
            "away_zh": m.get("awayTeamAbbName"),
            "home_en": _en_name(m.get("homeTeamAbbName", "")),
            "away_en": _en_name(m.get("awayTeamAbbName", "")),
            "match_date": m.get("matchDate"),
            "match_time": m.get("matchTime"),
            "match_num": m.get("matchNumStr"),
        })
    return out


if __name__ == "__main__":
    for it in list_available()[:20]:
        print(it)
    print()
    print("USA-AUS:", get_match_had("United States", "Australia"))
