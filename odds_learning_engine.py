#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
赔率深度学习引擎
功能：亚盘分析、大小球分析、凯利指数、离散度、机构异动识别
"""

import math


class OddsLearningEngine:
    """赔率深度学习引擎"""

    # 机构操盘手法数据库
    BOOKIE_PATTERNS = {
        "early_drop_heat": {
            "name": "初赔降水受热",
            "description": "初盘即降水，受注后继续降，真实看好",
            "confidence": 0.85,
            "signal": "strong_buy"
        },
        "late_drop_cold": {
            "name": "临盘降水诱盘",
            "description": "赛前24小时内突然大幅降水，热门方诱盘",
            "confidence": 0.7,
            "signal": "trap"
        },
        "stable_low_odds": {
            "name": "低位稳定",
            "description": "赔率持续低位且稳定，真实看好",
            "confidence": 0.9,
            "signal": "strong_buy"
        },
        "fluctuating_high": {
            "name": "高位震荡",
            "description": "赔率高位频繁波动，机构不看好",
            "confidence": 0.75,
            "signal": "avoid"
        },
        "draw_odds_sudden_drop": {
            "name": "平赔突降",
            "description": "平局赔率突然大幅下降，防平信号",
            "confidence": 0.8,
            "signal": "draw_alert"
        },
    }

    @staticmethod
    def analyze_asian_handicap(home_odds, away_odds, handicap=0.0):
        """
        亚盘深度分析
        handicap: 让球数（正=主队让球，负=客队让球）
        """
        result = {
            "handicap": handicap,
            "home_win_prob": 0.0,
            "away_win_prob": 0.0,
            "handicap_value": 0.0,  # 让球价值
            "bookie_bias": "",      # 机构倾向
            "signal_strength": 0.0
        }

        # 亚盘隐含概率（去除利润）
        inv_h = 1.0 / home_odds if home_odds > 0 else 0
        inv_a = 1.0 / away_odds if away_odds > 0 else 0
        total_inv = inv_h + inv_a
        if total_inv > 0:
            result["home_win_prob"] = inv_h / total_inv
            result["away_win_prob"] = inv_a / total_inv

        # 让球价值分析
        if handicap > 0:
            # 主队让球
            result["handicap_value"] = handicap * 0.15  # 让1球≈+0.15优势
            if home_odds < 1.8:
                result["bookie_bias"] = "机构看好主队赢盘"
                result["signal_strength"] = 0.8
            elif home_odds > 2.2:
                result["bookie_bias"] = "机构看淡主队赢盘"
                result["signal_strength"] = 0.6
        elif handicap < 0:
            # 客队让球
            result["handicap_value"] = abs(handicap) * 0.15
            if away_odds < 1.8:
                result["bookie_bias"] = "机构看好客队赢盘"
                result["signal_strength"] = 0.8
            elif away_odds > 2.2:
                result["bookie_bias"] = "机构看淡客队赢盘"
                result["signal_strength"] = 0.6
        else:
            # 平手盘
            if abs(home_odds - away_odds) < 0.2:
                result["bookie_bias"] = "平手盘，机构态度中立"
                result["signal_strength"] = 0.5
            elif home_odds < away_odds:
                result["bookie_bias"] = "平手盘略微倾向主队"
                result["signal_strength"] = 0.55
            else:
                result["bookie_bias"] = "平手盘略微倾向客队"
                result["signal_strength"] = 0.55

        return result

    @staticmethod
    def analyze_over_under(ou_odds, ou_line=2.5):
        """
        大小球赔率深度分析
        """
        result = {
            "ou_line": ou_line,
            "over_prob": 0.0,
            "under_prob": 0.0,
            "expected_goals": 0.0,
            "value_bet": "",
            "confidence": 0.0
        }

        # 大小球隐含概率
        over_odds = ou_odds.get("over", 1.9)
        under_odds = ou_odds.get("under", 1.9)

        inv_over = 1.0 / over_odds if over_odds > 0 else 0
        inv_under = 1.0 / under_odds if under_odds > 0 else 0
        total_inv = inv_over + inv_under

        if total_inv > 0:
            result["over_prob"] = inv_over / total_inv
            result["under_prob"] = inv_under / total_inv

        # 预期进球数换算
        if ou_line == 2.5:
            result["expected_goals"] = 2.0 + result["over_prob"] * 1.5
        elif ou_line == 3.0:
            result["expected_goals"] = 2.5 + result["over_prob"] * 1.5
        elif ou_line == 2.0:
            result["expected_goals"] = 1.5 + result["over_prob"] * 1.5
        else:
            result["expected_goals"] = ou_line

        # 价值投注判断
        if over_odds < 1.8:
            result["value_bet"] = "机构强烈看好大球"
            result["confidence"] = 0.8
        elif under_odds < 1.8:
            result["value_bet"] = "机构强烈看好小球"
            result["confidence"] = 0.8
        elif over_odds < 1.9:
            result["value_bet"] = "机构略微看好大球"
            result["confidence"] = 0.6
        elif under_odds < 1.9:
            result["value_bet"] = "机构略微看好小球"
            result["confidence"] = 0.6
        else:
            result["value_bet"] = "大小球均衡"
            result["confidence"] = 0.5

        return result

    @staticmethod
    def calculate_kelly_index(home_odds, draw_odds, away_odds,
                              home_win_p, draw_p, away_win_p):
        """
        凯利指数计算
        判断赔率是否有价值
        """
        def kelly_single(odds, prob):
            if odds <= 1:
                return 0
            # 凯利公式：f* = (bp - q) / b
            b = odds - 1
            p = prob
            q = 1 - p
            f_star = (b * p - q) / b
            return max(0, min(1, f_star))

        # 去除利润后的公平赔率
        margin = (1/home_odds + 1/draw_odds + 1/away_odds) - 1
        fair_h = home_odds * (1 + margin)
        fair_d = draw_odds * (1 + margin)
        fair_a = away_odds * (1 + margin)

        result = {
            "home_kelly": kelly_single(fair_h, home_win_p),
            "draw_kelly": kelly_single(fair_d, draw_p),
            "away_kelly": kelly_single(fair_a, away_win_p),
            "margin": margin,
            "recommendation": ""
        }

        # 凯利指数判断价值
        kelly_values = [result["home_kelly"], result["draw_kelly"], result["away_kelly"]]
        max_k = max(kelly_values)
        min_k = min(kelly_values)

        if max_k > 0.25:
            # 正向价值
            if result["home_kelly"] == max_k:
                result["recommendation"] = "主胜有凯利价值"
            elif result["away_kelly"] == max_k:
                result["recommendation"] = "客胜有凯利价值"
            else:
                result["recommendation"] = "平局有凯利价值"
        elif min_k < 0.05:
            # 价值极低
            if result["home_kelly"] == min_k:
                result["recommendation"] = "主胜无凯利价值"
            elif result["away_kelly"] == min_k:
                result["recommendation"] = "客胜无凯利价值"
            else:
                result["recommendation"] = "平局无凯利价值"
        else:
            result["recommendation"] = "凯利指数均衡"

        return result

    @staticmethod
    def calculate_odds_dispersion(odds_list):
        """
        计算赔率离散度
        输入：多家公司的赔率列表，如 [1.8, 1.85, 1.78, 1.82, 1.9]
        离散度低=机构意见统一；离散度高=意见分歧，冷门概率大
        """
        if not odds_list or len(odds_list) < 2:
            return {"dispersion": 0.0, "coefficient": 0.0, "interpretation": "数据不足"}

        n = len(odds_list)
        mean = sum(odds_list) / n
        variance = sum((x - mean) ** 2 for x in odds_list) / n
        std_dev = math.sqrt(variance)
        cv = std_dev / mean if mean > 0 else 0  # 变异系数

        result = {
            "mean": mean,
            "std_dev": std_dev,
            "coefficient": cv,
            "interpretation": ""
        }

        if cv < 0.02:
            result["interpretation"] = "机构意见高度统一，打出概率高"
        elif cv < 0.05:
            result["interpretation"] = "机构意见基本一致"
        elif cv < 0.1:
            result["interpretation"] = "机构意见有一定分歧，需防冷"
        else:
            result["interpretation"] = "机构意见严重分歧，冷门概率大增"

        return result

    @staticmethod
    def detect_odds_movement(initial_odds, current_odds, hours_before_match=24):
        """
        赔率异动检测
        分析初盘到现盘的变化，识别机构意图
        """
        movement = {
            "change_percent": 0.0,
            "direction": "stable",
            "movement_type": "",
            "confidence": 0.0,
            "bookie_intent": ""
        }

        if initial_odds <= 0 or current_odds <= 0:
            movement["movement_type"] = "no_data"
            return movement

        change = (current_odds - initial_odds) / initial_odds * 100
        movement["change_percent"] = change

        # 方向判断
        if change < -5:
            movement["direction"] = "drop_heavy"
        elif change < -2:
            movement["direction"] = "drop_light"
        elif change > 5:
            movement["direction"] = "rise_heavy"
        elif change > 2:
            movement["direction"] = "rise_light"

        # 结合时间判断异动类型
        abs_change = abs(change)
        if hours_before_match <= 24:
            # 临盘变化
            if change < -8:
                movement["movement_type"] = "late_heavy_drop"
                movement["bookie_intent"] = "临盘大降水，真实看好或诱盘需结合热度"
                movement["confidence"] = 0.85
            elif change > 8:
                movement["movement_type"] = "late_heavy_rise"
                movement["bookie_intent"] = "临盘大升水，机构不看好或阻盘"
                movement["confidence"] = 0.8
        else:
            # 早盘变化
            if change < -10:
                movement["movement_type"] = "early_heavy_drop"
                movement["bookie_intent"] = "初盘即大降，机构真实看好"
                movement["confidence"] = 0.9
            elif abs_change < 2:
                movement["movement_type"] = "stable"
                movement["bookie_intent"] = "赔率稳定，机构态度明确"
                movement["confidence"] = 0.85

        return movement

    @staticmethod
    def comprehensive_odds_analysis(odds_data, team_data=None):
        """
        综合赔率分析
        整合：亚盘、大小球、凯利、离散度、异动检测
        返回最终的赔率评分和建议
        """
        result = {
            "final_score_home": 5.0,
            "final_score_away": 5.0,
            "confidence": 0.0,
            "recommendation": "",
            "risk_level": 0,
            "factors": []
        }

        home_odds = odds_data.get("home_odds", 2.5)
        draw_odds = odds_data.get("draw_odds", 3.3)
        away_odds = odds_data.get("away_odds", 2.5)

        # 1. 基础赔率转分
        base_h = OddsLearningEngine.odds_to_score(home_odds)
        base_a = OddsLearningEngine.odds_to_score(away_odds)
        result["factors"].append(f"基础赔率评分:主{base_h:.1f} vs 客{base_a:.1f}")

        # 2. 亚盘分析
        handicap = odds_data.get("handicap", 0.0)
        asian = OddsLearningEngine.analyze_asian_handicap(home_odds, away_odds, handicap)
        if asian["signal_strength"] > 0.7:
            if "主队" in asian["bookie_bias"]:
                base_h += 0.5
            elif "客队" in asian["bookie_bias"]:
                base_a += 0.5
            result["factors"].append(f"亚盘信号: {asian['bookie_bias']}")

        # 3. 凯利指数
        prob_h = 1/home_odds / (1/home_odds + 1/draw_odds + 1/away_odds)
        prob_d = 1/draw_odds / (1/home_odds + 1/draw_odds + 1/away_odds)
        prob_a = 1/away_odds / (1/home_odds + 1/draw_odds + 1/away_odds)
        kelly = OddsLearningEngine.calculate_kelly_index(
            home_odds, draw_odds, away_odds, prob_h, prob_d, prob_a
        )
        result["factors"].append(f"凯利指数: {kelly['recommendation']}")
        if "有凯利价值" in kelly["recommendation"]:
            if "主胜" in kelly["recommendation"]:
                base_h += 0.3
            elif "客胜" in kelly["recommendation"]:
                base_a += 0.3

        # 4. 离散度分析（如果有多公司数据）
        home_odds_list = odds_data.get("home_odds_list", [])
        if home_odds_list and len(home_odds_list) >= 3:
            dispersion = OddsLearningEngine.calculate_odds_dispersion(home_odds_list)
            result["factors"].append(f"离散度: {dispersion['interpretation']}")
            if "分歧" in dispersion["interpretation"]:
                result["risk_level"] += 1

        # 5. 赔率异动检测
        if "home_initial" in odds_data:
            movement = OddsLearningEngine.detect_odds_movement(
                odds_data["home_initial"], home_odds,
                odds_data.get("hours_before_match", 48)
            )
            if movement["movement_type"] != "no_data":
                result["factors"].append(f"赔率异动: {movement['bookie_intent']}")
                # 早期大降分加更多（真实看好）
                if movement["movement_type"] == "early_heavy_drop":
                    base_h += 0.4
                elif movement["movement_type"] == "late_heavy_rise":
                    base_h -= 0.3  # 晚期大升扣分

        # 6. 大小球分析
        if "ou_odds" in odds_data:
            ou_analysis = OddsLearningEngine.analyze_over_under(odds_data["ou_odds"], odds_data.get("ou_line", 2.5))
            result["factors"].append(f"大小球: {ou_analysis['value_bet']}")

        # 最终归一化评分
        result["final_score_home"] = max(1.0, min(10.0, base_h))
        result["final_score_away"] = max(1.0, min(10.0, base_a))
        result["confidence"] = 0.7 + (0.1 if result["risk_level"] == 0 else 0)

        # 最终建议
        score_diff = result["final_score_home"] - result["final_score_away"]
        if score_diff > 1.0:
            result["recommendation"] = "赔率深度看好主胜"
        elif score_diff > 0.5:
            result["recommendation"] = "赔率略微看好主胜"
        elif score_diff > -0.5:
            result["recommendation"] = "赔率倾向平局"
        elif score_diff > -1.0:
            result["recommendation"] = "赔率略微看好客胜"
        else:
            result["recommendation"] = "赔率深度看好客胜"

        return result

    @staticmethod
    def odds_to_score(odds):
        """赔率转换为1-10分（非线性映射）"""
        if odds <= 0:
            return 5.0

        # 使用分段函数，低赔率更敏感
        if odds < 1.2:
            return 10.0
        elif odds < 1.4:
            return 9.5 - (odds - 1.2) * 2.5
        elif odds < 1.7:
            return 9.0 - (odds - 1.4) * 1.67
        elif odds < 2.1:
            return 8.5 - (odds - 1.7) * 1.25
        elif odds < 2.6:
            return 8.0 - (odds - 2.1) * 1.0
        elif odds < 3.3:
            return 7.5 - (odds - 2.6) * 0.71
        elif odds < 4.5:
            return 7.0 - (odds - 3.3) * 0.42
        elif odds < 6.5:
            return 6.5 - (odds - 4.5) * 0.25
        elif odds < 10.0:
            return 6.0 - (odds - 6.5) * 0.14
        else:
            return max(1.0, 5.5 - (odds - 10.0) * 0.05)


# 学习机制：记录历史赔率模式
odds_history_db = []


def learn_from_match(match_data, actual_result):
    """
    从历史比赛中学习赔率模式
    """
    global odds_history_db
    record = {
        "odds": match_data.get("odds", {}),
        "predicted": match_data.get("predicted", ""),
        "actual": actual_result,
        "correct": match_data.get("predicted", "") == actual_result
    }
    odds_history_db.append(record)
    if len(odds_history_db) > 1000:
        odds_history_db = odds_history_db[-1000:]  # 保留最近1000场


if __name__ == "__main__":
    print("=" * 60)
    print("赔率深度学习引擎 v1.0")
    print("=" * 60)

    # 测试综合分析
    test_odds = {
        "home_odds": 1.8, "draw_odds": 3.4, "away_odds": 4.2,
        "home_initial": 2.0, "handicap": 0.5,
        "ou_odds": {"over": 1.85, "under": 1.95}, "ou_line": 2.5,
        "home_odds_list": [1.78, 1.8, 1.82, 1.79, 1.81]
    }

    result = OddsLearningEngine.comprehensive_odds_analysis(test_odds)
    print("\n综合赔率分析结果:")
    print(f"  最终评分: 主队 {result['final_score_home']:.1f} vs 客队 {result['final_score_away']:.1f}")
    print(f"  推荐: {result['recommendation']}")
    print(f"  风险等级: {result['risk_level']}")
    print("\n分析因子:")
    for f in result["factors"]:
        print(f"  - {f}")

    print("\n" + "=" * 60)
    print("引擎功能:")
    print("  ✓ 亚盘深度分析（让球价值、机构倾向）")
    print("  ✓ 大小球赔率分析（预期进球、价值投注）")
    print("  ✓ 凯利指数计算（赔率价值评估）")
    print("  ✓ 赔率离散度分析（机构意见统一度）")
    print("  ✓ 赔率异动检测（初终盘变化、操盘手法识别）")
    print("  ✓ 综合评分系统（所有维度加权整合）")
    print("=" * 60)
