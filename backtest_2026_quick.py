# -*- coding: utf-8 -*-
"""重跡 BACKTEST_2026_REAL.md 里的 24 场已完赛赛事，跡现有引擎。"""
from __future__ import annotations
import sys, json
sys.path.insert(0, ".")
from football_data import FootballDataFetcher, TEAM_DB
from score_analyzer import ScoreAnalyzer

# (home, away, hg, ag) - 24 场 2026 完赛比赛
COMPLETED = [
    ("Mexico","South Africa",2,0),
    ("South Korea","Czechia",2,1),
    ("Canada","Bosnia-Herzegovina",1,1),
    ("United States","Paraguay",4,1),
    ("Qatar","Switzerland",1,1),
    ("Brazil","Morocco",1,1),
    ("Haiti","Scotland",0,1),
    ("Australia","Türkiye",2,0),
    ("Germany","Curaçao",7,1),
    ("Netherlands","Japan",2,2),
    ("Ivory Coast","Ecuador",1,0),
    ("Sweden","Tunisia",5,1),
    ("Spain","Cape Verde",0,0),
    ("Belgium","Egypt",1,1),
    ("Saudi Arabia","Uruguay",1,1),
    ("Iran","New Zealand",2,2),
    ("France","Senegal",3,1),
    ("Iraq","Norway",1,4),
    ("Argentina","Algeria",3,0),
    ("Austria","Jordan",3,1),
    ("Portugal","Congo DR",1,1),
    ("England","Croatia",4,2),
    ("Ghana","Panama",1,0),
    ("Uzbekistan","Colombia",1,3),
]


def actual_outcome(hg, ag):
    if hg > ag: return "Home Win"
    if hg < ag: return "Away Win"
    return "Draw"


def predict(home, away):
    f = FootballDataFetcher()
    hd = f.get_team_details(home)
    hd.update({"name": home, **{k: v for k, v in TEAM_DB.get(home, {}).items()}})
    ad = f.get_team_details(away)
    ad.update({"name": away, **{k: v for k, v in TEAM_DB.get(away, {}).items()}})
    h2h = f.get_head_to_head(home, away)
    odds = f.get_odds(None, home, away)
    weather = {"temperature": 24, "humidity": 60, "weather": "晴"}
    r = ScoreAnalyzer.comprehensive_score(hd, ad, h2h, weather, odds, "")
    return r


def main():
    correct = 0
    rows = []
    for home, away, hg, ag in COMPLETED:
        r = predict(home, away)
        actual = actual_outcome(hg, ag)
        pred = r.get("prediction", "?")
        ok = "OK" if pred == actual else "NO"
        if pred == actual:
            correct += 1
        rows.append({
            "match": f"{home} vs {away}",
            "actual": f"{hg}:{ag} {actual}",
            "pred": pred,
            "h%": r["home_pct"], "d%": r["draw_pct"], "a%": r["away_pct"],
            "ok": ok,
        })
        print(f"  {ok} {home} vs {away}: actual {hg}:{ag} {actual} | pred {pred} ({r["home_pct"]}/{r["draw_pct"]}/{r["away_pct"]})")
    print()
    print(f"1X2 准确率: {correct}/{len(COMPLETED)} = {correct/len(COMPLETED)*100:.1f}%")


if __name__ == "__main__":
    main()
