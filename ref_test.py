#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""简单测试裁判影响"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher

fetcher = FootballDataFetcher()
hd = fetcher.get_team_details('Brazil')
ad = fetcher.get_team_details('Argentina')

print("=" * 60)
print("裁判影响测试：巴西 vs 阿根廷")
print("=" * 60)

# 无裁判因素
result2 = ScoreAnalyzer.comprehensive_score(hd,ad,[],{},{},'','')
print(f"\n无裁判因素:")
print(f"  巴西 胜率 {result2['home_pct']}%  |  平局 {result2['draw_pct']}%  |  阿根廷 {result2['away_pct']}%")
print(f"  预测结果: {result2['prediction']}")
print(f"  综合得分: {result2['home_total']:.2f} vs {result2['away_total']:.2f}")

# 有阿根廷裁判
result1 = ScoreAnalyzer.comprehensive_score(hd,ad,[],{},{},'','REF_SA_002')
print(f"\n有阿根廷裁判 (内斯托尔·皮塔纳):")
print(f"  巴西 胜率 {result1['home_pct']}%  |  平局 {result1['draw_pct']}%  |  阿根廷 {result1['away_pct']}%")
print(f"  预测结果: {result1['prediction']}")
print(f"  综合得分: {result1['home_total']:.2f} vs {result1['away_total']:.2f}")
print(f"\n裁判影响详情:")
print(f"  {result1['referee_impact']}")

# 计算胜率变化
h_change = result1['home_pct'] - result2['home_pct']
a_change = result1['away_pct'] - result2['away_pct']
print(f"\n胜率变化: 巴西 {h_change:+.1f}%, 阿根廷 {a_change:+.1f}%")

if result1['prediction'] != result2['prediction']:
    print(f"\n裁判因素改变了预测结果: {result2['prediction']} -> {result1['prediction']}")
