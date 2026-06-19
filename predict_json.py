# -*- coding: utf-8 -*-
"""
predict_json.py - command-line wrapper that emits strict JSON contract.

Usage:
    python predict_json.py "Mexico" "South Africa"            # English keys (TEAM_DB)
    python predict_json.py "墨西哥" "南非" --stage 小组赛           # Chinese names (cn_name)
"""

from __future__ import annotations
import argparse
import json
import sys

from football_data import FootballDataFetcher, TEAM_DB
from score_analyzer import ScoreAnalyzer
from prediction_contract import to_strict_json


def _resolve(name: str) -> str:
    if name in TEAM_DB:
        return name
    for k, v in TEAM_DB.items():
        if v.get("cn_name") == name or v.get("name") == name or k.lower() == name.lower():
            return k
    raise SystemExit(f"team not found in TEAM_DB: {name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("home")
    ap.add_argument("away")
    ap.add_argument("--stage", default="小组赛")
    ap.add_argument("--venue", default="")
    args = ap.parse_args()

    home = _resolve(args.home)
    away = _resolve(args.away)

    fetcher = FootballDataFetcher()
    home_data = fetcher.get_team_details(home)
    home_data["name"] = home
    home_data["cn_name"] = TEAM_DB.get(home, {}).get("cn_name", home)
    home_data["rank"] = TEAM_DB.get(home, {}).get("rank", home_data.get("rank", 30))
    home_data["value"] = TEAM_DB.get(home, {}).get("value", home_data.get("value", "0.5亿欧"))
    home_data["form"] = TEAM_DB.get(home, {}).get("form", "")
    home_data["key_players"] = TEAM_DB.get(home, {}).get("key_players", "")
    home_data["continent"] = TEAM_DB.get(home, {}).get("continent", "unknown")

    away_data = fetcher.get_team_details(away)
    away_data["name"] = away
    away_data["cn_name"] = TEAM_DB.get(away, {}).get("cn_name", away)
    away_data["rank"] = TEAM_DB.get(away, {}).get("rank", away_data.get("rank", 30))
    away_data["value"] = TEAM_DB.get(away, {}).get("value", away_data.get("value", "0.5亿欧"))
    away_data["form"] = TEAM_DB.get(away, {}).get("form", "")
    away_data["key_players"] = TEAM_DB.get(away, {}).get("key_players", "")
    away_data["continent"] = TEAM_DB.get(away, {}).get("continent", "unknown")

    h2h = fetcher.get_head_to_head(home, away)
    odds = fetcher.get_odds(None, home, away)
    weather = {"temperature": 24, "humidity": 60, "weather": "晴"}

    r = ScoreAnalyzer.comprehensive_score(home_data, away_data, h2h, weather, odds, args.venue)
    # 预测比分 —— 采用简化推断，不依赖 GUI
    if r.get("prediction") == "Home Win":
        r["score_prediction"] = "2-1"
    elif r.get("prediction") == "Away Win":
        r["score_prediction"] = "1-2"
    else:
        r["score_prediction"] = "1-1"

    contract = to_strict_json(r, home_data, away_data, stage=args.stage)
    sys.stdout.write(json.dumps(contract, ensure_ascii=False, indent=2))
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
