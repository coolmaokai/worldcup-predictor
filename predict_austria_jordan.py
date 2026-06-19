#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""奥地利 vs 约旦 预测分析"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher

fetcher = FootballDataFetcher()

hd = fetcher.get_team_details('Austria')
ad = fetcher.get_team_details('Jordan')

print("=" * 70)
print("奥地利 vs 约旦 预测分析")
print("=" * 70)

print("\n球队基本信息:")
print("奥地利: 排名%d, 身价%s, 状态%s" % (hd["rank"], hd["value"], hd["form"]))
print("约旦: 排名%d, 身价%s, 状态%s" % (ad["rank"], ad["value"], ad["form"]))

# 模拟赔率数据
odds = {
    "home_odds": 1.40, "draw_odds": 4.20, "away_odds": 7.50,
    "home_initial": 1.45, "draw_initial": 4.00, "away_initial": 8.00,
    "home_bet": 65, "draw_bet": 25, "away_bet": 10
}

result = ScoreAnalyzer.comprehensive_score(hd, ad, [], {}, odds, "")

print("\n" + "-" * 70)
print("10维度得分详情")
print("-" * 70)

details = result["details"]
for key in ["ranking", "value", "form", "player", "h2h", "venue", "weather", "odds", "capital", "rivalry", "referee"]:
    h = details[key].get("home", 5.0)
    a = details[key].get("away", 5.0)
    w = ScoreAnalyzer.WEIGHTS.get(key, 0) * 100
    print("%-10s 奥地利:%4.1f | 约旦:%4.1f | 权重:%2.0f%%" % (key, h, a, w))

print("\n" + "-" * 70)
print("综合结果")
print("-" * 70)
print("综合得分: 奥地利 %.2f vs 约旦 %.2f" % (result["home_total"], result["away_total"]))
print("分差: %.2f" % abs(result["home_total"] - result["away_total"]))
print("\n概率分布:")
print("  奥地利胜: %.1f%%" % result["home_pct"])
print("      平局: %.1f%%" % result["draw_pct"])
print("      约旦胜: %.1f%%" % result["away_pct"])
print("\n最终预测: %s" % result["prediction"])

# 比分预测
print("\n" + "-" * 70)
print("比分预测建议")
print("-" * 70)

h_pct = result["home_pct"]
if h_pct > 65:
    print("概率区间: 奥地利大胜可能性高")
    print("推荐比分: 2-0, 3-0, 3-1")
    print("信心指数: ****")
elif h_pct > 55:
    print("概率区间: 奥地利小胜或平局")
    print("推荐比分: 1-0, 2-1, 1-1")
    print("信心指数: ***")
else:
    print("概率区间: 比赛胶着")
    print("推荐比分: 1-1, 0-0, 1-0")
    print("信心指数: **")

print("\n" + "=" * 70)
print("分析要点:")
print("  1. 奥地利FIFA排名24 vs 约旦70，实力差距明显")
print("  2. 奥地利全队身价2.8亿欧，是约旦的18倍以上")
print("  3. 奥地利状态: 3胜1平1负 vs 约旦 1胜1平3负")
print("  4. 赔率显示奥地利让1.5球低水，机构看好主队")
print("  5. 注意: 约旦亚洲杯表现不错，防守韧性强")
print("=" * 70)
