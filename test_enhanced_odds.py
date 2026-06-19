#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试增强型赔率分析对预测结果的影响
"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher, TEAM_DB


def test_enhanced_odds_prediction():
    """测试增强赔率分析"""
    print("=" * 70)
    print("增强型赔率分析测试 - 结合初盘/终盘/投注比例")
    print("=" * 70)

    fetcher = FootballDataFetcher()

    # 测试案例: 模拟2022世界杯阿根廷vs沙特（经典冷门）
    print("\n【测试1】阿根廷 vs 沙特阿拉伯 (模拟冷门检测)")
    print("-" * 70)

    hd = fetcher.get_team_details("Argentina")
    ad = fetcher.get_team_details("Saudi Arabia")

    # 模拟赔率数据 - 典型的诱盘模式
    # 初盘看好阿根廷，终盘进一步降低赔率，但投注过热
    odds_cold = {
        "home_odds": 1.15, "draw_odds": 6.50, "away_odds": 19.00,
        "home_initial": 1.20, "draw_initial": 5.50, "away_initial": 15.00,
        "home_bet": 85, "draw_bet": 10, "away_bet": 5
    }

    # 无投注比例（旧方法）
    odds_simple = {
        "home_odds": 1.15, "draw_odds": 6.50, "away_odds": 19.00,
    }

    print("\n--- 简单赔率模式（无投注比例）---")
    result_simple = ScoreAnalyzer.comprehensive_score(hd, ad, [], {}, odds_simple, "")
    print(f"预测结果: {result_simple['prediction']}")
    print(f"阿根廷胜率: {result_simple['home_pct']}%")
    print(f"平局概率: {result_simple['draw_pct']}%")
    print(f"沙特胜率: {result_simple['away_pct']}%")
    print(f"综合得分: {result_simple['home_total']:.2f} vs {result_simple['away_total']:.2f}")

    print("\n--- 增强赔率模式（含初盘/终盘/投注比例）---")
    result_enhanced = ScoreAnalyzer.comprehensive_score(hd, ad, [], {}, odds_cold, "")
    print(f"预测结果: {result_enhanced['prediction']}")
    print(f"阿根廷胜率: {result_enhanced['home_pct']}%")
    print(f"平局概率: {result_enhanced['draw_pct']}%")
    print(f"沙特胜率: {result_enhanced['away_pct']}%")
    print(f"综合得分: {result_enhanced['home_total']:.2f} vs {result_enhanced['away_total']:.2f}")

    print("\n赔率分析详情:")
    odds_detail = result_enhanced['details']['odds']
    print(f"阿根廷赔率评分: {odds_detail['home']}")
    print(f"沙特赔率评分: {odds_detail['away']}")

    # 显示分析因子
    if 'home_analysis' in odds_detail and 'movement' in odds_detail['home_analysis']:
        print("\n阿根廷赔率分析因子:")
        for f in odds_detail['home_analysis']['movement']['factors']:
            print(f"  - {f}")

    # 测试案例2: 正常比赛，赔率稳定
    print("\n\n【测试2】巴西 vs 瑞士 (正常比赛)")
    print("-" * 70)

    hd2 = fetcher.get_team_details("Brazil")
    ad2 = fetcher.get_team_details("Switzerland")

    odds_normal = {
        "home_odds": 1.65, "draw_odds": 3.50, "away_odds": 5.50,
        "home_initial": 1.70, "draw_initial": 3.40, "away_initial": 5.00,
        "home_bet": 55, "draw_bet": 25, "away_bet": 20
    }

    result_normal = ScoreAnalyzer.comprehensive_score(hd2, ad2, [], {}, odds_normal, "")
    print(f"预测结果: {result_normal['prediction']}")
    print(f"巴西胜率: {result_normal['home_pct']}%")
    print(f"平局概率: {result_normal['draw_pct']}%")
    print(f"瑞士胜率: {result_normal['away_pct']}%")

    print("\n赔率分析详情:")
    odds_detail2 = result_normal['details']['odds']
    print(f"巴西赔率评分: {odds_detail2['home']}")
    print(f"瑞士赔率评分: {odds_detail2['away']}")

    if 'home_analysis' in odds_detail2 and 'movement' in odds_detail2['home_analysis']:
        print("\n巴西赔率分析因子:")
        for f in odds_detail2['home_analysis']['movement']['factors']:
            print(f"  - {f}")

    # 测试案例3: 热度异常检测
    print("\n\n【测试3】热度异常检测 - 模拟诱盘")
    print("-" * 70)

    hd3 = fetcher.get_team_details("Germany")
    ad3 = fetcher.get_team_details("Japan")

    # 模拟: 德国初盘看好，但升赔诱热，投注过热
    odds_hot = {
        "home_odds": 2.20, "draw_odds": 3.10, "away_odds": 3.50,
        "home_initial": 2.00, "draw_initial": 3.20, "away_initial": 3.80,
        "home_bet": 70, "draw_bet": 15, "away_bet": 15
    }

    result_hot = ScoreAnalyzer.comprehensive_score(hd3, ad3, [], {}, odds_hot, "")
    print(f"预测结果: {result_hot['prediction']}")
    print(f"德国胜率: {result_hot['home_pct']}%")
    print(f"平局概率: {result_hot['draw_pct']}%")
    print(f"日本胜率: {result_hot['away_pct']}%")

    print("\n赔率分析详情:")
    odds_detail3 = result_hot['details']['odds']
    print(f"德国赔率评分: {odds_detail3['home']}")
    print(f"日本赔率评分: {odds_detail3['away']}")

    if 'home_analysis' in odds_detail3 and 'movement' in odds_detail3['home_analysis']:
        print("\n德国赔率分析因子:")
        for f in odds_detail3['home_analysis']['movement']['factors']:
            print(f"  - {f}")

    # 评分对比
    print("\n\n【总结】赔率增强效果对比")
    print("-" * 70)
    print(f"测试1 (阿根廷vs沙特): 简单模式 vs 增强模式")
    print(f"  阿根廷得分变化: {result_simple['details']['odds']['home']} -> {result_enhanced['details']['odds']['home']}")
    print(f"  胜率变化: {result_simple['home_pct']}% -> {result_enhanced['home_pct']}%")

    print("\n关键改进:")
    print("  1. 投注热度检测: 过热方向自动扣分")
    print("  2. 机构意图识别: 诱盘/保护/稳定")
    print("  3. 价值投注识别: 低调赔率下降加分")
    print("  4. 平局赔率分析: 低平局赔率提高平局概率")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    test_enhanced_odds_prediction()
