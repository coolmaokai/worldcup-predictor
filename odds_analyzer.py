#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
赔率深度分析模块
结合初盘、终盘、投注比例进行协同判断，识别真实热度与机构意图
"""

import math


class OddsAnalyzer:
    """赔率深度分析器"""

    # 博彩公司利润率基准
    BOOKMAKER_MARGIN = 0.075  # 7.5% 典型利润率

    @staticmethod
    def calculate_implied_probability(odds_home, odds_draw, odds_away):
        """
        根据赔率计算隐含概率
        返回: (主胜隐含概率, 平局隐含概率, 客胜隐含概率)
        """
        if odds_home <= 0 or odds_draw <= 0 or odds_away <= 0:
            return (0.33, 0.33, 0.34)

        # 计算总赔率倒数（包含利润）
        total_inv = 1 / odds_home + 1 / odds_draw + 1 / odds_away

        # 去除利润率得到真实隐含概率
        margin = total_inv - 1
        prob_home = (1 / odds_home) / total_inv
        prob_draw = (1 / odds_draw) / total_inv
        prob_away = (1 / odds_away) / total_inv

        return (prob_home, prob_draw, prob_away)

    @staticmethod
    def analyze_odds_movement(initial_odds, final_odds, betting_ratio=None):
        """
        分析初盘到终盘的变化，识别机构意图

        参数:
            initial_odds: dict, {home: float, draw: float, away: float} 初盘
            final_odds: dict, {home: float, draw: float, away: float} 终盘
            betting_ratio: dict, {home: float, draw: float, away: float} 投注比例（0-100）

        返回:
            dict, 包含热度分析、机构意图、风险提示等
        """
        result = {
            "hot_side": None,          # 热门方
            "institution_intent": None,  # 机构意图: "protect_hot", "induce_hot", "stable", "protect_cold"
            "value_bet": None,         # 价值投注方向
            "risk_level": 0,           # 风险等级 0-10
            "confidence_boost": 0,     # 对预测结果的信心加成 -10~+10
            "factors": []              # 分析因子说明
        }

        if not initial_odds or not final_odds:
            result["factors"].append("赔率数据不足")
            return result

        h_init = initial_odds.get("home", 0)
        d_init = initial_odds.get("draw", 0)
        a_init = initial_odds.get("away", 0)

        h_final = final_odds.get("home", 0)
        d_final = final_odds.get("draw", 0)
        a_final = final_odds.get("away", 0)

        if h_init <= 0 or a_init <= 0 or h_final <= 0 or a_final <= 0:
            result["factors"].append("赔率数据无效")
            return result

        # 1. 计算赔率变化幅度
        h_change = (h_final - h_init) / h_init * 100
        a_change = (a_final - a_init) / a_init * 100
        d_change = (d_final - d_init) / d_init * 100 if d_init > 0 and d_final > 0 else 0

        result["factors"].append(f"主胜赔率变化: {h_change:+.1f}%")
        result["factors"].append(f"客胜赔率变化: {a_change:+.1f}%")
        result["factors"].append(f"平局赔率变化: {d_change:+.1f}%")

        # 2. 计算初盘和终盘的隐含概率
        prob_init = OddsAnalyzer.calculate_implied_probability(h_init, d_init, a_init)
        prob_final = OddsAnalyzer.calculate_implied_probability(h_final, d_final, a_final)

        prob_shift_home = prob_final[0] - prob_init[0]
        prob_shift_away = prob_final[2] - prob_init[2]

        result["factors"].append(f"主胜隐含概率变化: {prob_shift_home*100:+.1f}%")
        result["factors"].append(f"客胜隐含概率变化: {prob_shift_away*100:+.1f}%")

        # 3. 结合投注比例分析热度
        heat_home = heat_away = heat_draw = 0.5  # 默认热度

        if betting_ratio:
            br_home = betting_ratio.get("home", 0) / 100
            br_draw = betting_ratio.get("draw", 0) / 100
            br_away = betting_ratio.get("away", 0) / 100

            # 投注比例 vs 隐含概率 = 热度偏差
            heat_home = br_home / prob_final[0] if prob_final[0] > 0 else 1.0
            heat_away = br_away / prob_final[2] if prob_final[2] > 0 else 1.0
            heat_draw = br_draw / prob_final[1] if prob_final[1] > 0 else 1.0

            result["factors"].append(f"热度指数 - 主胜:{heat_home:.2f} 平局:{heat_draw:.2f} 客胜:{heat_away:.2f}")

        # 4. 识别热门方（热度>1.2表示过热）
        if heat_home > 1.3 and heat_home > heat_away + 0.15:
            result["hot_side"] = "home"
            result["factors"].append("主胜明显过热")
        elif heat_away > 1.3 and heat_away > heat_home + 0.15:
            result["hot_side"] = "away"
            result["factors"].append("客胜明显过热")
        elif heat_home > 1.2:
            result["hot_side"] = "home"
            result["factors"].append("主胜略热")
        elif heat_away > 1.2:
            result["hot_side"] = "away"
            result["factors"].append("客胜略热")
        else:
            result["hot_side"] = "balanced"
            result["factors"].append("热度均衡")

        # 5. 机构意图分析
        # 赔率下降 = 机构降低赔付 = 机构看好该方向
        # 赔率上升 = 机构提高赔付 = 机构不看好/诱导该方向

        # 情况A: 某方赔率大幅下降（>5%），且投注热度高 = 机构真实看好，保护性降赔
        if h_change < -5 and heat_home > 1.1:
            result["institution_intent"] = "protect_hot"
            result["factors"].append("机构真实看好主胜，保护性降赔")
            result["confidence_boost"] += 5
        elif a_change < -5 and heat_away > 1.1:
            result["institution_intent"] = "protect_hot"
            result["factors"].append("机构真实看好客胜，保护性降赔")
            result["confidence_boost"] += 5

        # 情况B: 某方赔率大幅上升（>5%），但投注热度低 = 机构制造冷门诱惑
        elif h_change > 5 and heat_home < 0.9:
            result["institution_intent"] = "induce_cold"
            result["factors"].append("机构升赔制造主胜冷门假象")
            result["confidence_boost"] -= 3
        elif a_change > 5 and heat_away < 0.9:
            result["institution_intent"] = "induce_cold"
            result["factors"].append("机构升赔制造客胜冷门假象")
            result["confidence_boost"] -= 3

        # 情况C: 某方赔率上升，但投注热度高 = 机构不怕该方向打出，诱盘
        elif h_change > 3 and heat_home > 1.1:
            result["institution_intent"] = "induce_hot"
            result["factors"].append("机构主胜升赔诱热，主胜打出概率低")
            result["confidence_boost"] -= 8
            result["risk_level"] += 3
        elif a_change > 3 and heat_away > 1.1:
            result["institution_intent"] = "induce_hot"
            result["factors"].append("机构客胜升赔诱热，客胜打出概率低")
            result["confidence_boost"] -= 8
            result["risk_level"] += 3

        # 情况D: 赔率稳定
        elif abs(h_change) < 3 and abs(a_change) < 3:
            result["institution_intent"] = "stable"
            result["factors"].append("赔率走势稳定，机构态度明确")
            result["confidence_boost"] += 2

        # 6. 价值投注识别
        # 某方热度低（<0.85）但赔率下降 = 机构悄悄看好，价值投注
        if h_change < -3 and heat_home < 0.85:
            result["value_bet"] = "home"
            result["factors"].append("主胜存在价值投注机会")
            result["confidence_boost"] += 6
        elif a_change < -3 and heat_away < 0.85:
            result["value_bet"] = "away"
            result["factors"].append("客胜存在价值投注机会")
            result["confidence_boost"] += 6

        # 7. 平局诱盘识别
        if d_change < -8:  # 平局赔率大幅下降
            result["factors"].append("平局赔率大幅下降，需防平")
            result["risk_level"] += 2

        # 8. 冷门风险
        if result["hot_side"] == "home" and result["institution_intent"] == "induce_hot":
            result["factors"].append("[警告] 主胜过热+机构诱热，冷门风险高")
            result["risk_level"] += 5
        elif result["hot_side"] == "away" and result["institution_intent"] == "induce_hot":
            result["factors"].append("[警告] 客胜过热+机构诱热，冷门风险高")
            result["risk_level"] += 5

        # 9. 极度过热风险
        if heat_home > 1.5:
            result["factors"].append("[警告] 主胜热度极度异常，防大冷")
            result["risk_level"] += 4
        if heat_away > 1.5:
            result["factors"].append("[警告] 客胜热度极度异常，防大冷")
            result["risk_level"] += 4

        return result

    @staticmethod
    def get_odds_strength_score(odds_value):
        """
        根据赔率值转换为强度评分 1-10
        赔率越低 = 机构越看好 = 评分越高
        """
        if odds_value <= 0:
            return 5.0

        # 使用对数转换，低赔率变化更敏感
        if odds_value < 1.30:
            return 10.0
        elif odds_value < 1.50:
            return 9.5 - (odds_value - 1.30) * 2.5
        elif odds_value < 1.80:
            return 9.0 - (odds_value - 1.50) * 1.67
        elif odds_value < 2.20:
            return 8.5 - (odds_value - 1.80) * 1.25
        elif odds_value < 2.80:
            return 8.0 - (odds_value - 2.20) * 0.83
        elif odds_value < 3.50:
            return 7.5 - (odds_value - 2.80) * 0.71
        elif odds_value < 5.00:
            return 7.0 - (odds_value - 3.50) * 0.33
        elif odds_value < 8.00:
            return 6.5 - (odds_value - 5.00) * 0.17
        elif odds_value < 12.00:
            return 6.0 - (odds_value - 8.00) * 0.125
        else:
            return max(1.0, 5.5 - (odds_value - 12.00) * 0.05)

    @staticmethod
    def calculate_enhanced_odds_score(odds_data, side):
        """
        增强型赔率评分 V2，结合初盘、终盘、投注比例
        新增: 极端赔率动态热度阈值、极热线性惩罚

        参数:
            odds_data: dict, 包含:
                - home_odds/draw_odds/away_odds: 终盘赔率
                - home_initial/draw_initial/away_initial: 初盘赔率（可选）
                - home_bet/draw_bet/away_bet: 投注比例（可选，0-100）
            side: str, "home" 或 "away"

        返回:
            (score, analysis_result) 增强赔率评分和分析结果
        """
        if not odds_data:
            return (5.0, {"factors": ["无赔率数据"]})

        # 1. 基础赔率评分（基于终盘）
        final_odds = odds_data.get(f"{side}_odds", 0)
        base_score = OddsAnalyzer.get_odds_strength_score(final_odds)

        # 2. 初盘分析
        initial_odds = odds_data.get(f"{side}_initial", 0)

        analysis = {
            "base_score": base_score,
            "adjustments": [],
            "factors": []
        }

        # 如果没有初盘数据，返回基础评分
        if initial_odds <= 0:
            analysis["factors"].append("无初盘数据，使用终盘基础评分")
            return (base_score, analysis)

        # 3. 赔率变化分析
        initial_dict = {
            "home": odds_data.get("home_initial", 0),
            "draw": odds_data.get("draw_initial", 0),
            "away": odds_data.get("away_initial", 0)
        }
        final_dict = {
            "home": odds_data.get("home_odds", 0),
            "draw": odds_data.get("draw_odds", 0),
            "away": odds_data.get("away_odds", 0)
        }

        # 投注比例
        betting_ratio = None
        if "home_bet" in odds_data and "away_bet" in odds_data:
            betting_ratio = {
                "home": odds_data.get("home_bet", 33),
                "draw": odds_data.get("draw_bet", 34),
                "away": odds_data.get("away_bet", 33)
            }

        movement_analysis = OddsAnalyzer.analyze_odds_movement(
            initial_dict, final_dict, betting_ratio
        )

        # 4. 根据分析结果调整评分
        final_score = base_score
        boost = movement_analysis["confidence_boost"]

        # 将信心加成转换为评分调整（-10~+10 映射到 -2~+2）
        score_adjustment = boost / 5.0

        # === V2 改进: 极端赔率动态热度阈值 + 极热线性惩罚 ===
        hot_side = movement_analysis["hot_side"]
        risk_level = movement_analysis["risk_level"]

        if hot_side == side and betting_ratio:
            # 计算实际热度值
            prob = OddsAnalyzer.calculate_implied_probability(
                final_dict["home"], final_dict["draw"], final_dict["away"]
            )
            bet_total = betting_ratio["home"] + betting_ratio["draw"] + betting_ratio["away"]
            if bet_total > 0 and final_odds > 0:
                prob_side = prob[0] if side == "home" else prob[2]
                bet_side = betting_ratio["home"] if side == "home" else betting_ratio["away"]
                actual_heat = (bet_side / bet_total) / prob_side if prob_side > 0 else 1.0

                # 动态热度阈值: 赔率越低，阈值越严格
                # 赔率1.1 -> 阈值1.03; 赔率1.3 -> 阈值1.15; 赔率2.0 -> 阈值1.30
                heat_threshold = max(1.0, 1.4 - (final_odds - 1.0) * 0.3)

                if actual_heat > heat_threshold:
                    # 极热线性惩罚: 热度每超0.1罚1分
                    heat_penalty = (actual_heat - 1.0) * 10
                    score_adjustment -= heat_penalty
                    analysis["adjustments"].append(f"极端过热惩罚 -{heat_penalty:.1f}分")
                    analysis["factors"].append(
                        f"V2修正: 赔率{final_odds:.2f}属极端热门，热度{actual_heat:.2f}超阈值{heat_threshold:.2f}"
                    )

        # 基础惩罚: 风险等级高
        if hot_side == side and risk_level >= 5:
            score_adjustment -= 1.5
            analysis["adjustments"].append("高风险过热惩罚 -1.5分")

        # 价值投注奖励
        if movement_analysis["value_bet"] == side:
            score_adjustment += 1.0
            analysis["adjustments"].append("价值投注 +1.0分")

        # 机构真实看好奖励
        if movement_analysis["institution_intent"] == "protect_hot" and hot_side == side:
            score_adjustment += 0.8
            analysis["adjustments"].append("机构真实看好 +0.8分")

        # 机构诱盘惩罚
        if movement_analysis["institution_intent"] == "induce_hot" and hot_side == side:
            score_adjustment -= 2.0
            analysis["adjustments"].append("机构诱盘 -2.0分")

        final_score += score_adjustment
        final_score = max(1.0, min(10.0, round(final_score, 1)))

        analysis["final_score"] = final_score
        analysis["score_adjustment"] = score_adjustment
        analysis["movement"] = movement_analysis

        return (final_score, analysis)

    @staticmethod
    def get_upset_probability_adjustment(odds_data):
        """
        V2新增: 全局冷门概率调整
        检测极端过热并直接调整最终概率分布

        返回: (主胜调整, 平局调整, 客胜调整) 百分比值
        """
        if not odds_data or 'home_bet' not in odds_data:
            return (0, 0, 0)

        home_bet = odds_data.get('home_bet', 0)
        away_bet = odds_data.get('away_bet', 0)
        draw_bet = odds_data.get('draw_bet', 0)
        home_odds = odds_data.get('home_odds', 0)
        away_odds = odds_data.get('away_odds', 0)

        if home_odds <= 0 or away_odds <= 0:
            return (0, 0, 0)

        prob = OddsAnalyzer.calculate_implied_probability(
            home_odds, odds_data.get('draw_odds', 3.5), away_odds
        )
        bet_total = home_bet + draw_bet + away_bet

        if bet_total <= 0:
            return (0, 0, 0)

        home_heat = (home_bet / bet_total) / prob[0] if prob[0] > 0 else 1.0
        away_heat = (away_bet / bet_total) / prob[2] if prob[2] > 0 else 1.0

        # 极端过热检测 (赔率极低 + 热度极高)
        if home_odds < 1.3 and home_heat > 1.1:
            # 超级热门极度过热 = 大冷预警
            return (-8, +3, +5)  # 主胜-8%，平局+3%，客胜+5%
        elif away_odds < 1.3 and away_heat > 1.1:
            return (+5, +3, -8)

        # 中度过热
        elif home_heat > 1.4:
            return (-5, +2, +3)
        elif away_heat > 1.4:
            return (+3, +2, -5)

        # 正常范围
        return (0, 0, 0)

    @staticmethod
    def get_draw_probability_adjustment(odds_data):
        """
        根据赔率数据调整平局概率
        返回: 平局概率调整系数 (0.8 ~ 1.3)
        """
        if not odds_data:
            return 1.0

        draw_odds = odds_data.get("draw_odds", 0)
        draw_initial = odds_data.get("draw_initial", 0)

        if draw_odds <= 0:
            return 1.0

        # 平局赔率 < 3.0 = 机构高度防平
        if draw_odds < 3.0:
            return 1.3  # 平局概率+30%
        elif draw_odds < 3.2:
            return 1.2
        elif draw_odds < 3.4:
            return 1.1
        elif draw_odds > 4.0:
            return 0.8  # 平局概率-20%
        elif draw_odds > 3.6:
            return 0.9

        # 平局赔率大幅下降 = 机构真实防平
        if draw_initial > 0 and (draw_odds - draw_initial) / draw_initial < -0.05:
            return 1.15

        return 1.0


# 常用赔率转换工具函数
def odds_to_probability(odds):
    """单赔率转概率（未去除利润）"""
    return 1 / odds if odds > 0 else 0


def fair_probabilities(odds_home, odds_draw, odds_away):
    """计算公平概率（去除利润）"""
    inv_h = 1 / odds_home if odds_home > 0 else 0
    inv_d = 1 / odds_draw if odds_draw > 0 else 0
    inv_a = 1 / odds_away if odds_away > 0 else 0
    total = inv_h + inv_d + inv_a
    if total > 0:
        return (inv_h / total, inv_d / total, inv_a / total)
    return (1/3, 1/3, 1/3)


def calculate_kelly_criterion(probability, odds, bankroll_fraction=0.1):
    """
    凯利准则计算投注比例
    probability: 真实获胜概率 (0-1)
    odds: 赔率
    返回: 建议投注占资金比例
    """
    if odds <= 1:
        return 0
    b = odds - 1  # 净赔率
    kelly = (b * probability - (1 - probability)) / b
    return max(0, kelly * bankroll_fraction)


if __name__ == "__main__":
    # 测试赔率分析
    print("=" * 70)
    print("赔率深度分析测试")
    print("=" * 70)

    # 案例1: 世界杯 阿根廷vs沙特（真实冷门案例）
    print("\n【案例1】阿根廷 vs 沙特 (2022世界杯冷门)")
    print("初盘: 主胜1.20 平5.50 客胜15.00")
    print("终盘: 主胜1.15 平6.50 客胜19.00")
    print("投注: 主胜85% 平10% 客胜5%")

    test_odds = {
        "home_odds": 1.15, "draw_odds": 6.50, "away_odds": 19.00,
        "home_initial": 1.20, "draw_initial": 5.50, "away_initial": 15.00,
        "home_bet": 85, "draw_bet": 10, "away_bet": 5
    }

    score, analysis = OddsAnalyzer.calculate_enhanced_odds_score(test_odds, "home")
    print(f"\n主胜赔率评分: {score}")
    print(f"分析因子:")
    for f in analysis["movement"]["factors"]:
        print(f"  - {f}")

    # 案例2: 正常比赛
    print("\n\n【案例2】巴西 vs 瑞士")
    print("初盘: 主胜1.70 平3.40 客胜5.00")
    print("终盘: 主胜1.65 平3.50 客胜5.50")
    print("投注: 主胜55% 平25% 客胜20%")

    test_odds2 = {
        "home_odds": 1.65, "draw_odds": 3.50, "away_odds": 5.50,
        "home_initial": 1.70, "draw_initial": 3.40, "away_initial": 5.00,
        "home_bet": 55, "draw_bet": 25, "away_bet": 20
    }

    score2, analysis2 = OddsAnalyzer.calculate_enhanced_odds_score(test_odds2, "home")
    print(f"\n主胜赔率评分: {score2}")
    print(f"分析因子:")
    for f in analysis2["movement"]["factors"]:
        print(f"  - {f}")

    # 案例3: 热度异常
    print("\n\n【案例3】热度异常检测")
    print("初盘: 主胜2.00 平3.20 客胜3.80")
    print("终盘: 主胜2.20 平3.10 客胜3.50")  # 主胜升赔，但热度高
    print("投注: 主胜70% 平15% 客胜15%")

    test_odds3 = {
        "home_odds": 2.20, "draw_odds": 3.10, "away_odds": 3.50,
        "home_initial": 2.00, "draw_initial": 3.20, "away_initial": 3.80,
        "home_bet": 70, "draw_bet": 15, "away_bet": 15
    }

    score3, analysis3 = OddsAnalyzer.calculate_enhanced_odds_score(test_odds3, "home")
    print(f"\n主胜赔率评分: {score3}")
    print(f"分析因子:")
    for f in analysis3["movement"]["factors"]:
        print(f"  - {f}")

    print("\n" + "=" * 70)
