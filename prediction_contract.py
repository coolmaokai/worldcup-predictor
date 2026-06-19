# -*- coding: utf-8 -*-
"""
prediction_contract.py
======================

Convert the local 11-dimension `comprehensive_score` result into a strict-JSON
contract identical to worldcup2026-prediction-skill (绿茵神算).

Frontends can render the same card layout regardless of whether the prediction
came from the LLM Skill or from this codebase.
"""

from __future__ import annotations
import re
import json
from typing import Optional


CONFIDENCE_LEVELS = ("高", "中", "低")  # 高 / 中 / 低


def _classify_confidence(home_pct: float, draw_pct: float, away_pct: float) -> str:
    top = max(home_pct, draw_pct, away_pct)
    gap = top - sorted([home_pct, draw_pct, away_pct])[1]
    if top >= 60 and gap >= 25:
        return "高"
    if top >= 45 and gap >= 12:
        return "中"
    return "低"


def _parse_score(score_str: Optional[str]) -> str:
    if not score_str:
        return "1-1"
    m = re.search(r"(\d{1,2})\s*[-:–]\s*(\d{1,2})", str(score_str))
    if m:
        return f"{int(m.group(1))}-{int(m.group(2))}"
    return "1-1"


def _build_key_factors(result: dict, home_name: str, away_name: str,
                       max_factors: int = 5) -> list:
    """Pick the top scoring dimensions and turn them into <=15-char Chinese tags."""
    details = result.get("details", {}) or {}
    weights = {
        "ranking": 0.16, "value": 0.08, "form": 0.09, "player": 0.05,
        "h2h": 0.08, "venue": 0.05, "weather": 0.04, "odds": 0.22,
        "capital": 0.05, "rivalry": 0.07, "referee": 0.11,
    }
    scored = []
    for k, w in weights.items():
        d = details.get(k, {}) or {}
        h = float(d.get("home", 5.0))
        a = float(d.get("away", 5.0))
        gap = abs(h - a) * w
        side = home_name if h >= a else away_name
        scored.append((k, gap, side, h, a))
    scored.sort(key=lambda x: x[1], reverse=True)

    label_map = {
        "odds":    "庄家赔率侧重",
        "ranking": "FIFA 排名优势",
        "form":    "近期状态优势",
        "value":   "阵容身价优势",
        "h2h":     "历史交锄占优",
        "player":  "核心球员状态",
        "venue":   "东道主主场优势",
        "weather": "气候场地适应",
        "capital": "资本商业加持",
        "rivalry": "国家德比战意",
        "referee": "裁判倾向加持",
    }
    factors = []
    for k, gap, side, h, a in scored:
        if gap <= 0.04:
            continue
        text = f"{side}{label_map.get(k, k)}"
        if len(text) > 15:
            text = text[:15]
        factors.append(text)
        if len(factors) >= max_factors:
            break
    while len(factors) < 3:
        factors.append("两队实力接近")
    return factors[:max_factors]


def _build_analysis(result: dict, home_name: str, away_name: str) -> str:
    h = float(result.get("home_pct", 0))
    d = float(result.get("draw_pct", 0))
    a = float(result.get("away_pct", 0))
    pred = result.get("prediction", "")
    if pred == "Home Win":
        side = home_name
    elif pred == "Away Win":
        side = away_name
    else:
        side = None
    if side:
        text = (f"综合 11 维度评分，{side} 以 {max(h, a):.0f}% 胜率领先，"
                f"平局概率 {d:.0f}%。")
    else:
        text = (f"两队实力接近，主胜 {h:.0f}% / 平 {d:.0f}% / 客胜 {a:.0f}%，"
                f"平局价值高。")
    ref_desc = result.get("referee_impact", "")
    if ref_desc and ref_desc != "未指定裁判":
        text += f" 裁判因素：{ref_desc}。"
    if len(text) > 150:
        text = text[:150]
    return text


def _pick_player(team_data: dict) -> dict:
    name = team_data.get("name", "")
    cn = team_data.get("cn_name", name)
    raw = str(team_data.get("key_players", "") or "")
    candidates = re.findall(r"([一-鿿·]+)\s*\(([^)]+)\)", raw)
    if not candidates:
        return {"team": cn, "player": "未知", "reason": "资料不足"}
    priority = {"状态佳": 3, "佳": 2, "稳定": 1}
    candidates.sort(key=lambda x: priority.get(x[1].strip(), 0), reverse=True)
    name_zh, status = candidates[0]
    return {"team": cn, "player": name_zh, "reason": f"{status}，关键先生候选"}


def to_strict_json(result: dict, home_data: dict, away_data: dict,
                   stage: str = "小组赛") -> dict:
    home_name = home_data.get("cn_name") or home_data.get("name", "Home")
    away_name = away_data.get("cn_name") or away_data.get("name", "Away")

    h = float(result.get("home_pct", 0))
    d = float(result.get("draw_pct", 0))
    a = float(result.get("away_pct", 0))
    h_i, d_i, a_i = int(round(h)), int(round(d)), int(round(a))
    diff = 100 - (h_i + d_i + a_i)
    if diff != 0:
        idx = max(range(3), key=lambda i: [h, d, a][i])
        if idx == 0:
            h_i += diff
        elif idx == 1:
            d_i += diff
        else:
            a_i += diff
    h_i = max(0, min(85, h_i))
    a_i = max(0, min(85, a_i))
    d_i = 100 - h_i - a_i
    if d_i < 0:
        d_i = 0
        if h_i >= a_i:
            h_i = 100 - a_i
        else:
            a_i = 100 - h_i

    score = _parse_score(result.get("score_prediction"))
    confidence = _classify_confidence(h_i, d_i, a_i)
    factors = _build_key_factors(result, home_name, away_name)
    analysis = _build_analysis(result, home_name, away_name)
    players = [_pick_player(home_data), _pick_player(away_data)]

    anomaly = result.get("anomaly") or {}
    anomaly_view = None
    if anomaly.get("available"):
        anomaly_view = {
            "sportteryOdds": anomaly.get("sporttery_odds"),
            "marketOdds": anomaly.get("market_odds"),
            "diffs": anomaly.get("diffs"),
            "anomalies": anomaly.get("anomalies") or [],
            "implied": anomaly.get("implied"),
            "overround": anomaly.get("overround"),
        }

    poisson = result.get("poisson") or {}
    poisson_view = None
    if poisson:
        poisson_view = {
            "homeWinPct": int(round(poisson.get("home_pct", 0))),
            "drawPct":    int(round(poisson.get("draw_pct", 0))),
            "awayWinPct": int(round(poisson.get("away_pct", 0))),
            "predictedScore": poisson.get("predicted_score", ""),
            "lambdaHome": poisson.get("lambda_home"),
            "lambdaAway": poisson.get("lambda_away"),
        }

    return {
        "stage": stage,
        "teamA": {"name": home_name, "winProb": h_i},
        "draw": d_i,
        "teamB": {"name": away_name, "winProb": a_i},
        "predictedScore": score,
        "confidence": confidence,
        "keyFactors": factors,
        "analysis": analysis,
        "playersToWatch": players,
        "poissonView": poisson_view,
        "sportteryAnomaly": anomaly_view,
    }


def to_strict_json_str(result, home_data, away_data, stage="小组赛"):
    return json.dumps(to_strict_json(result, home_data, away_data, stage),
                      ensure_ascii=False, indent=2)
