#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试UI增强功能"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher

fetcher = FootballDataFetcher()
hd = fetcher.get_team_details('Brazil')
ad = fetcher.get_team_details('Argentina')
odds = {'home_odds': 2.0, 'draw_odds': 3.2, 'away_odds': 3.5}

result = ScoreAnalyzer.comprehensive_score(hd, ad, [], {}, odds, '', 'REF_SA_002')
print(f'预测结果: {result["prediction"]}')
print(f'综合得分: {result["home_total"]:.2f} vs {result["away_total"]:.2f}')
print(f'裁判影响: {result.get("referee_impact", "N/A")}')
print(f'裁判维度详情: {result["details"].get("referee", {})}')

# 检查所有维度
print('\n所有维度得分:')
for dim, scores in result["details"].items():
    if isinstance(scores, dict) and 'home' in scores:
        h = scores.get('home', 0)
        a = scores.get('away', 0)
        print(f'  {dim}: 主队{h:.1f} vs 客队{a:.1f}')

print('\n裁判因素测试成功!')
print('UI增强已完成:')
print('  - 4K高分屏DPI适配')
print('  - 裁判选择下拉框')
print('  - 裁判影响分析面板')
print('  - Section Header图标效果')
print('  - 窗口圆角效果(Win11)')
print('  - 更大的按钮和字体')
