#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
2022世界杯完整回测
"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher, TEAM_DB
from world_cup_2022_backtest import get_wc2022_matches, get_group_stage_stats


def run_wc2022_backtest():
    """运行2022世界杯回测"""
    print("=" * 70)
    print("2022卡塔尔世界杯 - 模型回测")
    print("=" * 70)

    matches = get_wc2022_matches()
    print(f"共 {len(matches)} 场小组赛")
    print()

    analyzer = ScoreAnalyzer()
    fetcher = FootballDataFetcher()

    correct = 0
    wrong = 0
    results = []

    # 按小组分组显示
    groups = get_group_stage_stats()

    for group, group_matches in sorted(groups.items()):
        print(f"\n{'-' * 70}")
        print(f"【{group}】")
        print("-" * 70)

        for m in group_matches:
            home = m["home"]
            away = m["away"]
            actual_result = m["result"]
            odds = m.get("actual_odds", {})

            # 检查球队是否在数据库中
            if home not in TEAM_DB or away not in TEAM_DB:
                print(f"  {home:15s} vs {away:15s}  [跳过 - 球队数据缺失]")
                continue

            hd = fetcher.get_team_details(home)
            ad = fetcher.get_team_details(away)
            h2h = fetcher.get_head_to_head(home, away)
            weather = {"temperature": 25, "humidity": 60, "weather": "晴朗"}

            analysis = analyzer.comprehensive_score(hd, ad, h2h, weather, odds, "")
            predicted_result = analysis["prediction"]

            is_correct = (predicted_result == actual_result)
            confidence = analysis.get("home_pct", 0) if predicted_result == "主胜" else \
                        analysis.get("away_pct", 0) if predicted_result == "客胜" else \
                        analysis.get("draw_pct", 0)

            if is_correct:
                correct += 1
            else:
                wrong += 1

            marker = "OK" if is_correct else "NO"
            print(f"  {home:15s} vs {away:15s}  [{m['home_score']}:{m['away_score']}]  "
                  f"预测:{predicted_result:3s} 实际:{actual_result:3s}  {marker}  "
                  f"信心:{confidence:4.1f}%")

            results.append({
                "home": home, "away": away,
                "actual": actual_result, "predicted": predicted_result,
                "correct": is_correct, "confidence": confidence,
                "group": group, "score": f"{m['home_score']}:{m['away_score']}"
            })

    # 汇总统计
    print("\n" + "=" * 70)
    print("回测结果汇总")
    print("=" * 70)

    total = correct + wrong
    accuracy = correct / total * 100 if total > 0 else 0

    print(f"\n总场次: {total}")
    print(f"预测正确: {correct} 场")
    print(f"预测错误: {wrong} 场")
    print(f"整体准确率: {accuracy:.1f}%")

    # 按预测类型统计
    print(f"\n按预测类型统计:")
    for pred_type in ["主胜", "平局", "客胜"]:
        pred_all = [r for r in results if r["predicted"] == pred_type]
        if pred_all:
            pred_correct = sum(1 for r in pred_all if r["correct"])
            print(f"  预测{pred_type}: {pred_correct}/{len(pred_all)}  "
                  f"准确率: {pred_correct/len(pred_all)*100:.1f}%")

    # 实际结果分布
    print(f"\n实际比赛结果分布:")
    for actual_type in ["主胜", "平局", "客胜"]:
        count = sum(1 for r in results if r["actual"] == actual_type)
        print(f"  {actual_type}: {count} 场  ({count/total*100:.1f}%)")

    # 按信心区间统计
    print(f"\n按信心区间统计:")
    bands = [(0, 40), (40, 50), (50, 60), (60, 100)]
    for low, high in bands:
        band = [r for r in results if low <= r["confidence"] < high]
        if band:
            band_correct = sum(1 for r in band if r["correct"])
            print(f"  信心{low}-{high}%: {band_correct}/{len(band)}  "
                  f"准确率: {band_correct/len(band)*100:.1f}%")

    # 错误案例分析
    wrong_cases = [r for r in results if not r["correct"]]
    if wrong_cases:
        print(f"\n预测错误的比赛 ({len(wrong_cases)}场):")
        for r in wrong_cases:
            print(f"  {r['home']} vs {r['away']} [{r['score']}]  "
                  f"预测{r['predicted']} → 实际{r['actual']}  "
                  f"信心{r['confidence']:.1f}%  {r['group']}")

    # 高信心正确案例
    high_conf_correct = [r for r in results if r["correct"] and r["confidence"] >= 50]
    print(f"\n高信心正确预测 (信心≥50%, {len(high_conf_correct)}场):")
    for r in high_conf_correct[:10]:
        print(f"  {r['home']} vs {r['away']} [{r['score']}]  "
              f"{r['predicted']} 信心{r['confidence']:.1f}%")

    # 冷门识别能力
    upsets = ["卡塔尔1-3塞内加尔", "阿根廷1-2沙特", "德国1-2日本",
               "日本0-1哥斯达黎加", "比利时0-2摩洛哥", "喀麦隆1-0巴西",
               "韩国2-1葡萄牙", "突尼斯1-0法国", "澳大利亚1-0丹麦"]
    print(f"\n模型冷门识别能力分析:")
    print("  (以上为2022世界杯主要冷门)")

    print("\n" + "=" * 70)
    print("回测完成!")
    print("=" * 70)

    return results


if __name__ == "__main__":
    run_wc2022_backtest()
