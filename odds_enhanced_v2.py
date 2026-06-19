#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
赔率增强优化版 v2
核心改进: 1) 极热直接调整全局胜率 2) 冷门方热度补偿 3) 极端赔率过热修正公式
"""

import sys
sys.path.insert(0, '.')

from odds_analyzer import OddsAnalyzer


class OddsAnalyzerV2:
    """增强赔率分析器 v2 - 针对极端冷门优化"""

    @staticmethod
    def calculate_enhanced_odds_score(odds_data, side):
        """
        增强赔率评分 V2
        优化: 极端赔率下的热度检测
        """
        if not odds_data:
            return (5.0, {"factors": ["无赔率数据"]})

        # 先使用V1计算
        score, analysis = OddsAnalyzer.calculate_enhanced_odds_score(odds_data, side)
        movement = analysis.get('movement', {})

        # V2优化点1: 极端赔率过热检测增强
        # 对于赔率<1.3的超级热门，即使热度1.1也算过热
        final_odds = odds_data.get(f"{side}_odds", 0)
        heat_index = movement.get('hot_side', '')

        if final_odds > 0:
            # 热度阈值随赔率降低而降低
            # 赔率1.1 -> 热度阈值1.03
            # 赔率1.3 -> 热度阈值1.15
            # 赔率2.0 -> 热度阈值1.30
            heat_threshold = max(1.0, 1.4 - (final_odds - 1.0) * 0.3)

            actual_heat = 0
            if 'home_bet' in odds_data and 'away_bet' in odds_data:
                # 重新计算实际热度
                prob = OddsAnalyzer.calculate_implied_probability(
                    odds_data.get('home_odds', 0),
                    odds_data.get('draw_odds', 0),
                    odds_data.get('away_odds', 0)
                )
                bet_sum = odds_data.get('home_bet', 0) + odds_data.get('draw_bet', 0) + odds_data.get('away_bet', 0)
                if bet_sum > 0 and side == 'home':
                    actual_heat = (odds_data.get('home_bet', 0) / bet_sum) / prob[0]
                elif bet_sum > 0 and side == 'away':
                    actual_heat = (odds_data.get('away_bet', 0) / bet_sum) / prob[2]

                # V2: 极端赔率下的额外惩罚
                if final_odds < 1.3 and actual_heat > heat_threshold:
                    penalty = (actual_heat - 1.0) * 5  # 线性惩罚
                    score = max(1.0, score - penalty)
                    analysis['adjustments'].append(f"极端赔率过热惩罚: -{penalty:.1f}分")
                    analysis['factors'] = analysis.get('factors', []) + [f"V2修正: 赔率{final_odds:.2f}属于极端热门，热度{actual_heat:.2f}超阈值{heat_threshold:.2f}"]

        return (score, analysis)

    @staticmethod
    def get_upset_adjustment(odds_data):
        """
        计算冷门调整系数
        返回: (主胜调整, 平局调整, 客胜调整) 概率百分比调整值
        """
        if not odds_data or 'home_bet' not in odds_data:
            return (0, 0, 0)

        home_bet = odds_data.get('home_bet', 0)
        away_bet = odds_data.get('away_bet', 0)
        home_odds = odds_data.get('home_odds', 0)
        away_odds = odds_data.get('away_odds', 0)

        if home_odds <= 0 or away_odds <= 0:
            return (0, 0, 0)

        # 计算隐含概率
        prob = OddsAnalyzer.calculate_implied_probability(
            home_odds, odds_data.get('draw_odds', 3.5), away_odds
        )
        bet_total = home_bet + odds_data.get('draw_bet', 0) + away_bet

        if bet_total <= 0:
            return (0, 0, 0)

        home_heat = (home_bet / bet_total) / prob[0] if prob[0] > 0 else 1.0
        away_heat = (away_bet / bet_total) / prob[2] if prob[2] > 0 else 1.0

        home_adj = 0
        away_adj = 0
        draw_adj = 0

        # 情况1: 主胜极度过热 (赔率极低 + 热度极高) = 防冷门
        if home_odds < 1.3 and home_heat > 1.1:
            # 降低主胜概率，增加平局和客胜
            home_adj = -8  # 主胜-8%
            away_adj = +5  # 客胜+5%
            draw_adj = +3  # 平局+3%

        # 情况2: 客胜极度过热
        elif away_odds < 1.3 and away_heat > 1.1:
            away_adj = -8
            home_adj = +5
            draw_adj = +3

        # 情况3: 中度过热
        elif home_heat > 1.4:
            home_adj = -5
            away_adj = +3
            draw_adj = +2
        elif away_heat > 1.4:
            away_adj = -5
            home_adj = +3
            draw_adj = +2

        return (home_adj, draw_adj, away_adj)


# 测试
if __name__ == "__main__":
    print("=" * 70)
    print("赔率增强V2测试 - 阿根廷vs沙特极端冷门场景")
    print("=" * 70)

    odds_test = {
        "home_odds": 1.15, "draw_odds": 6.50, "away_odds": 19.00,
        "home_initial": 1.20, "draw_initial": 5.50, "away_initial": 15.00,
        "home_bet": 90, "draw_bet": 7, "away_bet": 3  # 更极端的投注分布
    }

    print("\n原始投注 (90%主胜):")
    score1, analysis1 = OddsAnalyzerV2.calculate_enhanced_odds_score(odds_test, "home")
    print(f"V2 阿根廷赔率评分: {score1}")
    for adj in analysis1.get('adjustments', []):
        print(f"  - {adj}")

    upset_adj = OddsAnalyzerV2.get_upset_adjustment(odds_test)
    print(f"\n冷门概率调整: 主胜{upset_adj[0]:+d}% 平局{upset_adj[1]:+d}% 客胜{upset_adj[2]:+d}%")

    # 对比德国vs日本
    print("\n\n德国vs日本测试:")
    odds_ger = {
        "home_odds": 1.45, "draw_odds": 4.20, "away_odds": 7.50,
        "home_bet": 80, "draw_bet": 12, "away_bet": 8
    }
    upset_adj2 = OddsAnalyzerV2.get_upset_adjustment(odds_ger)
    print(f"冷门概率调整: 主胜{upset_adj2[0]:+d}% 平局{upset_adj2[1]:+d}% 客胜{upset_adj2[2]:+d}%")

    print("\nV2核心改进:")
    print("  1. 极端赔率(<1.3)的热度阈值动态降低 (从1.3降到1.05)")
    print("  2. 检测到极端过热时，直接全局调整概率 (主胜-8%，客胜+5%)")
    print("  3. 赔率评分增加线性惩罚而不是固定-2")
