#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试V2赔率增强效果
"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher

fetcher = FootballDataFetcher()

print("=" * 70)
print("V2赔率增强测试 - 阿根廷vs沙特极端场景")
print("=" * 70)

hd = fetcher.get_team_details("Argentina")
ad = fetcher.get_team_details("Saudi Arabia")

# 测试不同投注热度
test_cases = [
    {
        "name": "正常热度 50%投注",
        "odds": {
            "home_odds": 1.15, "draw_odds": 6.50, "away_odds": 19.00,
            "home_initial": 1.20, "draw_initial": 5.50, "away_initial": 15.00,
            "home_bet": 50, "draw_bet": 30, "away_bet": 20
        }
    },
    {
        "name": "中度过热 70%投注",
        "odds": {
            "home_odds": 1.15, "draw_odds": 6.50, "away_odds": 19.00,
            "home_initial": 1.20, "draw_initial": 5.50, "away_initial": 15.00,
            "home_bet": 70, "draw_bet": 20, "away_bet": 10
        }
    },
    {
        "name": "极度过热 90%投注",
        "odds": {
            "home_odds": 1.15, "draw_odds": 6.50, "away_odds": 19.00,
            "home_initial": 1.20, "draw_initial": 5.50, "away_initial": 15.00,
            "home_bet": 90, "draw_bet": 7, "away_bet": 3
        }
    }
]

for case in test_cases:
    print(f"\n【{case['name']}】")
    print("-" * 50)
    result = ScoreAnalyzer.comprehensive_score(hd, ad, [], {}, case["odds"], "")

    odds_detail = result['details']['odds']

    print(f"阿根廷胜率: {result['home_pct']}%")
    print(f"平局概率: {result['draw_pct']}%")
    print(f"沙特胜率: {result['away_pct']}%")
    print(f"预测结果: {result['prediction']}")
    print(f"综合得分: {result['home_total']:.2f} vs {result['away_total']:.2f}")

    print(f"\n赔率评分: 阿根廷 {odds_detail['home']} vs 沙特 {odds_detail['away']}")

    if 'home_analysis' in odds_detail:
        adj = odds_detail['home_analysis'].get('adjustments', [])
        if adj:
            print(f"评分调整:")
            for a in adj:
                print(f"  - {a}")

print("\n" + "=" * 70)
print("德国vs日本测试")
print("=" * 70)

hd2 = fetcher.get_team_details("Germany")
ad2 = fetcher.get_team_details("Japan")

odds_ger = {
    "home_odds": 1.45, "draw_odds": 4.20, "away_odds": 7.50,
    "home_initial": 1.50, "draw_initial": 4.00, "away_initial": 8.00,
    "home_bet": 80, "draw_bet": 12, "away_bet": 8
}

result2 = ScoreAnalyzer.comprehensive_score(hd2, ad2, [], {}, odds_ger, "")
print(f"德国胜率: {result2['home_pct']}%")
print(f"平局概率: {result2['draw_pct']}%")
print(f"日本胜率: {result2['away_pct']}%")
print(f"预测结果: {result2['prediction']}")

print("\n" + "=" * 70)
print("V2改进总结")
print("=" * 70)
print("1. 赔率<1.3的极端热门，动态降低热度阈值（从1.3降到1.03）")
print("2. 极度过热（投注>85%）时，线性惩罚赔率评分")
print("3. 全局冷门概率调整：极度过热时主胜-8%，客胜+5%")
print("4. 触发条件：赔率<1.3 + 热度>1.1")
