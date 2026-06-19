#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试新的大小球逻辑"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher

fetcher = FootballDataFetcher()

print("=" * 70)
print("新比分预测逻辑测试 - 先判断大小球，再推导比分")
print("=" * 70)

test_cases = [
    {
        "name": "强弱悬殊（大球预期）",
        "home": "Brazil",
        "away": "Saudi Arabia",
        "odds": {"home_odds": 1.2, "draw_odds": 5.5, "away_odds": 15.0}
    },
    {
        "name": "实力接近（小球/平局预期）",
        "home": "France",
        "away": "England",
        "odds": {"home_odds": 2.4, "draw_odds": 3.0, "away_odds": 2.8}
    },
    {
        "name": "进攻对决（大球预期）",
        "home": "Argentina",
        "away": "Netherlands",
        "odds": {"home_odds": 2.2, "draw_odds": 3.4, "away_odds": 3.2}
    },
    {
        "name": "防守大战（小球预期）",
        "home": "Italy",
        "away": "Germany",
        "odds": {"home_odds": 2.8, "draw_odds": 2.9, "away_odds": 2.6}
    },
]

for tc in test_cases:
    print(f"\n{'-' * 70}")
    print(f"【{tc['name']}】")
    print(f"{tc['home']} vs {tc['away']}")
    print(f"赔率: 主{tc['odds']['home_odds']} 平{tc['odds']['draw_odds']} 客{tc['odds']['away_odds']}")
    print("-" * 70)

    hd = fetcher.get_team_details(tc['home'])
    ad = fetcher.get_team_details(tc['away'])

    result = ScoreAnalyzer.comprehensive_score(hd, ad, [], {}, tc['odds'], '')

    print(f"\n胜负预测: {result['prediction']}")
    print(f"概率分布: 主{result['home_pct']:.1f}%  平{result['draw_pct']:.1f}%  客{result['away_pct']:.1f}%")
    print(f"预期总进球: {result.get('expected_goals', 'N/A')}球")
    print(f"比分预测: {result.get('score_prediction', 'N/A')}")
    print(f"预测依据: {result.get('score_basis', 'N/A')}")

print("\n" + "=" * 70)
print("新逻辑核心优势:")
print("  1. 先独立计算预期总进球数，再判断大小球")
print("  2. 大小球有独立的6项影响因素（排名、状态、防守、平局概率、平赔、身价）")
print("  3. 比分根据胜负关系和大小球趋势共同推导")
print("  4. 双重校验：比分总进球必须符合大小球结论")
print("=" * 70)
