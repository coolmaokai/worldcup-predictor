# -*- coding: utf-8 -*-
"""
live_odds.py
============

必选赔率源: the-odds-api.com (免费档 500 请求/月)。

接入只调用两个端点:
- /v4/sports/{sport}/odds        实时赔率 (未开赛的未来比赛)
- /v4/sports/{sport}/scores       近期完赛结果 (仅供展示, 不参与预测)

本模块严格磁盘缓存 (TTL 6h)，避免繁忙子火狂耳耳费额度。

返回的赔率字典与原 football_data.get_odds() 同型:
{home_odds: float, draw_odds: float, away_odds: float,
 source: "live:bookmaker_name", last_update: ISO8601,
 bookmakers_count: int}
"""
from __future__ import annotations
import json
import time
import urllib.parse
import urllib.request
import urllib.error
import pathlib
from typing import Optional, List, Dict, Tuple

try:
    from config import (ODDS_API_KEY, ODDS_API_BASE_URL, ODDS_API_SPORT_KEY,
                         ODDS_API_REGIONS, ODDS_API_BOOKMAKERS,
                         ODDS_API_CACHE_TTL_SECONDS)
except Exception:
    ODDS_API_KEY = ""
    ODDS_API_BASE_URL = "https://api.the-odds-api.com/v4"
    ODDS_API_SPORT_KEY = "soccer_fifa_world_cup"
    ODDS_API_REGIONS = "eu"
    ODDS_API_BOOKMAKERS = ""
    ODDS_API_CACHE_TTL_SECONDS = 21600


_CACHE_DIR = pathlib.Path(__file__).resolve().parent / ".api_cache" / "odds_api"
_CACHE_DIR.mkdir(parents=True, exist_ok=True)


# 队名别名/不一致表——the-odds-api 返回的名与项目 TEAM_DB 不一致时在这里映射
_ALIAS = {
    "USA": "United States",
    "U.S.A.": "United States",
    "United States of America": "United States",
    "DR Congo": "Congo DR",
    "Democratic Republic of Congo": "Congo DR",
    "Czech Republic": "Czechia",
    "Cape Verde Islands": "Cape Verde",
    "Curacao": "Curaçao",
    "Turkey": "Türkiye",
    "Korea Republic": "South Korea",
    "Bosnia and Herzegovina": "Bosnia-Herzegovina",
    "South Korea Republic": "South Korea",
}


def normalize_team(name: str) -> str:
    return _ALIAS.get(name, name)


def _cache_path(name: str) -> pathlib.Path:
    return _CACHE_DIR / name


def _read_cache(name: str, ttl: int) -> Optional[dict]:
    p = _cache_path(name)
    if not p.exists():
        return None
    try:
        payload = json.loads(p.read_text(encoding="utf-8"))
        if time.time() - payload.get("_saved_at", 0) > ttl:
            return None
        return payload
    except Exception:
        return None


def _write_cache(name: str, payload: dict):
    payload = dict(payload)
    payload["_saved_at"] = time.time()
    _cache_path(name).write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def _fetch(path: str, params: dict, cache_name: str, ttl: int = None) -> Optional[dict]:
    if not ODDS_API_KEY:
        return None
    if ttl is None:
        ttl = ODDS_API_CACHE_TTL_SECONDS
    cached = _read_cache(cache_name, ttl)
    if cached is not None:
        return cached
    params = dict(params or {})
    params["apiKey"] = ODDS_API_KEY
    url = f"{ODDS_API_BASE_URL}{path}?{urllib.parse.urlencode(params)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "wcpredictor/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read())
            payload = {"data": data, "headers": {
                "x-requests-used": r.headers.get("x-requests-used"),
                "x-requests-remaining": r.headers.get("x-requests-remaining"),
                "x-requests-last": r.headers.get("x-requests-last"),
            }}
            _write_cache(cache_name, payload)
            return payload
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode("utf-8", errors="ignore")
        except Exception:
            body = ""
        print(f"[live_odds] HTTP {e.code}: {body[:200]}")
        return None
    except Exception as e:
        print(f"[live_odds] {type(e).__name__}: {e}")
        return None


def fetch_all_odds() -> List[dict]:
    """拉取全部未开赛的世界杯赔率 (同一调用返回 1 条费额)。"""
    params = {
        "regions": ODDS_API_REGIONS,
        "markets": "h2h",
        "oddsFormat": "decimal",
        "dateFormat": "iso",
    }
    if ODDS_API_BOOKMAKERS:
        params["bookmakers"] = ODDS_API_BOOKMAKERS
    payload = _fetch(f"/sports/{ODDS_API_SPORT_KEY}/odds", params, "odds_all.json")
    return (payload or {}).get("data", []) or []


def fetch_scores(days_from: int = 3) -> List[dict]:
    payload = _fetch(f"/sports/{ODDS_API_SPORT_KEY}/scores",
                      {"daysFrom": str(days_from)}, "scores.json", ttl=1800)
    return (payload or {}).get("data", []) or []


def _aggregate_h2h(event: dict) -> Optional[Dict[str, float]]:
    """多家庄家 h2h 均价的 (home, draw, away) 赔率。"""
    home = normalize_team(event.get("home_team", ""))
    away = normalize_team(event.get("away_team", ""))
    h_list, d_list, a_list = [], [], []
    bk_count = 0
    for bk in event.get("bookmakers") or []:
        for m in bk.get("markets") or []:
            if m.get("key") != "h2h":
                continue
            mapping = {normalize_team(o["name"]): float(o["price"]) for o in m.get("outcomes", []) if o.get("price")}
            ho = mapping.get(home); ao = mapping.get(away); do = mapping.get("Draw")
            if ho and ao and do and ho > 1.0 and ao > 1.0 and do > 1.0:
                h_list.append(ho); d_list.append(do); a_list.append(ao)
                bk_count += 1
            break  # 一家庄家只取一次 h2h
    if not h_list:
        return None
    return {
        "home_odds": round(sum(h_list)/len(h_list), 2),
        "draw_odds": round(sum(d_list)/len(d_list), 2),
        "away_odds": round(sum(a_list)/len(a_list), 2),
        "source": f"live:avg-of-{bk_count}-bookmakers",
        "last_update": event.get("commence_time", ""),
        "bookmakers_count": bk_count,
    }


def get_match_odds(home_team: str, away_team: str) -> Optional[dict]:
    """主出口：返回某场 (home, away) 的真实赔率。拿不到返回 None。"""
    if not ODDS_API_KEY:
        return None
    home_n = normalize_team(home_team)
    away_n = normalize_team(away_team)
    for ev in fetch_all_odds():
        ev_home = normalize_team(ev.get("home_team", ""))
        ev_away = normalize_team(ev.get("away_team", ""))
        if (ev_home == home_n and ev_away == away_n):
            return _aggregate_h2h(ev)
        # 赔率有可能以对调主客返回
        if (ev_home == away_n and ev_away == home_n):
            agg = _aggregate_h2h(ev)
            if agg:
                # 主客互换
                agg["home_odds"], agg["away_odds"] = agg["away_odds"], agg["home_odds"]
                agg["source"] += " (sides-swapped)"
                return agg
    return None


def quota_status() -> Optional[dict]:
    """返回最近一次调用后的费额头。"""
    cached = _read_cache("odds_all.json", ODDS_API_CACHE_TTL_SECONDS)
    if cached:
        return cached.get("headers")
    return None
