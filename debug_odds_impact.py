#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试赔率增强对冷门的实际影响
"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher

fetcher = FootballDataFetcher()

print("=" * 70)
print("调试: 阿根廷vs沙特 各维度评分对比")
print("=" * 70)

hd = fetcher.get_team_details("Argentina")
ad = fetcher.get_team_details("Saudi Arabia")

odds_enhanced = {
    "home_odds": 1.15, "draw_odds": 6.50, "away_odds": 19.00,
    "home_initial": 1.20, "draw_initial": 5.50, "away_initial": 15.00,
    "home_bet": 85, "draw_bet": 10, "away_bet": 5
}

result = ScoreAnalyzer.comprehensive_score(hd, ad, [], {}, odds_enhanced, "")
details = result['details']

print("\n各维度评分 (阿根廷 vs 沙特):")
print("-" * 50)
for key in details:
    if key != 'referee':
        h = details[key].get('home', 0)
        a = details[key].get('away', 0)
        weight = ScoreAnalyzer.WEIGHTS.get(key, 0) * 100
        diff = h - a
        weighted_diff = diff * ScoreAnalyzer.WEIGHTS.get(key, 0)
        print(f"{key:<12} {h:>5.1f} vs {a:>5.1f} | 差距:{diff:>+5.1f} | 权重:{weight:.0f}% | 加权影响:{weighted_diff:>+.2f}")

print("-" * 50)
print(f"{'合计':<12} {result['home_total']:>5.2f} vs {result['away_total']:>5.2f}")

print("\n赔率分析详情:")
odds_detail = result['details']['odds']
print(f"阿根廷赔率评分: {odds_detail['home']}")
print(f"沙特赔率评分: {odds_detail['away']}")

if 'home_analysis' in odds_detail:
    analysis = odds_detail['home_analysis']
    print(f"基础评分: {analysis.get('base_score', 'N/A')}")
    print(f"评分调整: {analysis.get('score_adjustment', 'N/A')}")
    print(f"调整项: {analysis.get('adjustments', [])}")
    if 'movement' in analysis:
        print(f"分析因子:")
        for f in analysis['movement']['factors']:
            print(f"  - {f}")

print("\n" + "=" * 70)
print("问题分析:")
print("=" * 70)
print("阿根廷总得分 7.56 vs 沙特 4.23，差距 3.33")
print("即使赔率扣分，其他维度（排名、状态、球员、实力）差距太大")
print("需要: 1) 提高过热惩罚力度  2) 增加冷门风险的全局调整")

print("\n建议优化方案:")
print("1. 热度>1.5时增加额外的全局冷门概率调整")
print("2. 赔率评分降低不应只影响该队，还要提高对方胜率")
print("3. 风险等级>5时直接增加平局概率和客胜概率")
