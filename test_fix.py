#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试修复后的预测逻辑"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher, TEAM_DB


def test_prediction_logic():
    """测试预测逻辑"""
    print("=" * 60)
    print("测试1: 评分分析器逻辑")
    print("=" * 60)

    fetcher = FootballDataFetcher()
    analyzer = ScoreAnalyzer()

    test_cases = [
        ("Brazil", "Germany", "巴德大战 (强强对话)"),
        ("United States", "Mexico", "美墨德比 (都是东道主)"),
        ("Argentina", "Costa Rica", "阿根廷对哥斯达黎加 (实力差距)"),
        ("Japan", "South Korea", "日韩大战 (宿敌)"),
        ("Saudi Arabia", "Iran", "沙特对伊朗 (宿敌)"),
    ]

    for home, away, desc in test_cases:
        print(f"\n{'-' * 50}")
        print(f"对阵: {home} vs {away} - {desc}")
        print(f"{'-' * 50}")

        hd = fetcher.get_team_details(home)
        ad = fetcher.get_team_details(away)
        h2h = fetcher.get_head_to_head(home, away)
        weather = {"temperature": 25, "humidity": 60, "weather": "晴朗"}
        odds = fetcher.get_odds("", home, away)
        venue_city = "洛杉矶"

        result = analyzer.comprehensive_score(hd, ad, h2h, weather, odds, venue_city)

        print(f"  主队排名: {hd.get('rank')} 身价: {hd.get('value')} 状态: {hd.get('form')}")
        print(f"  客队排名: {ad.get('rank')} 身价: {ad.get('value')} 状态: {ad.get('form')}")
        print(f"  赔率: 主胜 {odds['home_odds']} 平局 {odds['draw_odds']} 客胜 {odds['away_odds']}")
        print()
        print(f"  综合得分: 主队 {result['home_total']:.2f} vs 客队 {result['away_total']:.2f}")
        print(f"  预测结果: {result['prediction']}")
        print(f"  概率分布: 主胜 {result['home_pct']}% / 平局 {result['draw_pct']}% / 客胜 {result['away_pct']}%")

        total = result['home_pct'] + result['draw_pct'] + result['away_pct']
        print(f"  概率总和: {total:.1f}% (应该是100.0%)")

        # 验证逻辑一致性
        if result['prediction'] == "主胜" and result['home_pct'] < result['away_pct']:
            print("  WARNING: 预测是主胜，但主胜概率低于客胜！")
        elif result['prediction'] == "客胜" and result['away_pct'] < result['home_pct']:
            print("  WARNING: 预测是客胜，但客胜概率低于主胜！")
        else:
            print("  OK 预测与概率一致")


def test_percentage_consistency():
    """测试百分比计算一致性"""
    print("\n" + "=" * 60)
    print("测试2: 百分比计算一致性")
    print("=" * 60)

    analyzer = ScoreAnalyzer()
    fetcher = FootballDataFetcher()

    teams = list(TEAM_DB.keys())[:5]
    all_consistent = True

    for i, home in enumerate(teams):
        for away in teams[i+1:]:
            hd = fetcher.get_team_details(home)
            ad = fetcher.get_team_details(away)
            h2h = fetcher.get_head_to_head(home, away)
            weather = {"temperature": 25, "humidity": 60, "weather": "晴朗"}
            odds = fetcher.get_odds("", home, away)
            venue_city = "洛杉矶"

            result = analyzer.comprehensive_score(hd, ad, h2h, weather, odds, venue_city)
            total = result['home_pct'] + result['draw_pct'] + result['away_pct']

            if abs(total - 100.0) > 0.1:
                print(f"  WARNING {home} vs {away}: 概率总和 {total:.1f}% != 100%")
                all_consistent = False

            # 验证预测与最高概率一致
            pcts = [("主胜", result['home_pct']), ("平局", result['draw_pct']), ("客胜", result['away_pct'])]
            pcts.sort(key=lambda x: -x[1])
            highest = pcts[0][0]
            if result['prediction'] != highest and abs(pcts[0][1] - pcts[1][1]) > 5:
                print(f"  WARNING {home} vs {away}: 预测是{result['prediction']}，但最高概率是{highest}")
                all_consistent = False

    if all_consistent:
        print("  OK 所有测试通过！")


def test_deterministic_score():
    """测试比分预测的确定性"""
    print("\n" + "=" * 60)
    print("测试3: 比分预测确定性验证")
    print("=" * 60)

    from main import WorldCupPredictorApp
    import tkinter as tk

    # 创建一个临时的app对象来调用内部方法
    root = tk.Tk()
    root.withdraw()
    app = WorldCupPredictorApp()
    app.root = root

    test_data = {
        'prediction': '主胜',
        'home_pct': 60,
        'away_pct': 25,
        'draw_pct': 15,
        'home_data': {'rank': 5, 'value': '10亿欧', 'form': '4胜1平0负'},
        'away_data': {'rank': 50, 'value': '0.5亿欧', 'form': '1胜1平3负'},
        'odds': {'home_odds': 1.5, 'draw_odds': 4.0, 'away_odds': 7.0}
    }

    # 运行多次，确保结果一致
    scores = set()
    for i in range(5):
        score = app._predict_score(test_data, test_data)
        scores.add(score)
        print(f"  第{i+1}次运行: {score}")

    if len(scores) == 1:
        print(f"  OK 比分预测是确定性的: {scores.pop()}")
    else:
        print(f"  WARNING 比分预测不一致，结果不同: {scores}")

    root.destroy()


if __name__ == "__main__":
    test_prediction_logic()
    test_percentage_consistency()
    test_deterministic_score()
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
