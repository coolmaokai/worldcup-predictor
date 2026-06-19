#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
世界杯预测系统 - 回测引擎
用于验证预测模型的历史准确率和收益表现
"""

import sys
import os
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher, TEAM_DB
from backtest_data import get_historical_matches


class BacktestEngine:
    """回测引擎"""

    def __init__(self):
        self.analyzer = ScoreAnalyzer()
        self.fetcher = FootballDataFetcher()
        self.results = []

    def run_backtest(self, matches=None, verbose=True):
        """运行回测"""
        if matches is None:
            matches = get_historical_matches()

        if verbose:
            print("=" * 70)
            print("世界杯预测系统 - 历史回测")
            print("=" * 70)
            print(f"共 {len(matches)} 场历史比赛")
            print()

        correct = 0
        wrong = 0
        total_profit = 0
        total_stake = 0

        for i, match in enumerate(matches, 1):
            result = self._analyze_match(match)
            self.results.append(result)

            if result['correct']:
                correct += 1
            else:
                wrong += 1

            # 计算投注收益 (假设每场下注100元)
            stake = 100
            total_stake += stake
            if result['correct']:
                odds = self._get_prediction_odds(result)
                profit = stake * (odds - 1)
                total_profit += profit
            else:
                total_profit -= stake

            if verbose and i <= 20:  # 只打印前20场详细信息
                self._print_match_result(i, result)

        # 统计汇总
        summary = self._calculate_summary(correct, wrong, total_profit, total_stake)

        if verbose:
            self._print_summary(summary)

        return summary, self.results

    def _analyze_match(self, match):
        """分析单场比赛"""
        home = match["home"]
        away = match["away"]
        actual_result = match["result"]
        odds = match.get("odds", {})

        # 获取球队信息
        hd = self.fetcher.get_team_details(home)
        ad = self.fetcher.get_team_details(away)

        # 获取历史交锋
        h2h = self.fetcher.get_head_to_head(home, away)

        # 模拟天气
        weather = {"temperature": 25, "humidity": 60, "weather": "晴朗"}

        # 10维度评分分析
        analysis = self.analyzer.comprehensive_score(hd, ad, h2h, weather, odds, "")

        # 预测结果
        predicted_result = analysis["prediction"]
        correct = (predicted_result == actual_result)

        # 计算信心指数
        confidence = self._calculate_confidence(analysis, predicted_result)

        return {
            "home": home,
            "away": away,
            "home_name": self._get_team_name_cn(home),
            "away_name": self._get_team_name_cn(away),
            "score": f"{match['home_score']}:{match['away_score']}",
            "actual_result": actual_result,
            "predicted_result": predicted_result,
            "correct": correct,
            "confidence": confidence,
            "home_pct": analysis["home_pct"],
            "draw_pct": analysis["draw_pct"],
            "away_pct": analysis["away_pct"],
            "home_total": analysis["home_total"],
            "away_total": analysis["away_total"],
            "tournament": match["tournament"],
            "date": match["date"],
            "actual_odds": odds,
            "details": analysis["details"]
        }

    def _get_team_name_cn(self, team_en):
        """获取球队中文名"""
        cn_names = {
            "Argentina": "阿根廷", "Brazil": "巴西", "Germany": "德国",
            "France": "法国", "Spain": "西班牙", "England": "英格兰",
            "Netherlands": "荷兰", "Portugal": "葡萄牙", "Italy": "意大利",
            "Belgium": "比利时", "Croatia": "克罗地亚", "Japan": "日本",
            "South Korea": "韩国", "Saudi Arabia": "沙特", "Iran": "伊朗",
            "Australia": "澳大利亚", "Morocco": "摩洛哥", "Senegal": "塞内加尔",
            "Serbia": "塞尔维亚", "Costa Rica": "哥斯达黎加", "Mexico": "墨西哥",
            "United States": "美国", "Poland": "波兰", "Scotland": "苏格兰"
        }
        return cn_names.get(team_en, team_en)

    def _calculate_confidence(self, analysis, predicted_result):
        """计算预测信心指数"""
        if predicted_result == "主胜":
            return analysis["home_pct"]
        elif predicted_result == "客胜":
            return analysis["away_pct"]
        else:
            return analysis["draw_pct"]

    def _get_prediction_odds(self, result):
        """获取预测结果对应的赔率"""
        odds = result["actual_odds"]
        if result["predicted_result"] == "主胜":
            return float(odds.get("home_odds", 2.5))
        elif result["predicted_result"] == "客胜":
            return float(odds.get("away_odds", 2.5))
        else:
            return float(odds.get("draw_odds", 3.2))

    def _print_match_result(self, idx, result):
        """打印单场比赛结果"""
        marker = "OK" if result['correct'] else "NO"
        conf = result['confidence']
        print(f"{idx:3d}. {result['home_name']:12s} vs {result['away_name']:12s} "
              f"[{result['score']:5s}] "
              f"预测: {result['predicted_result']:3s} "
              f"实际: {result['actual_result']:3s} "
              f"{marker}  信心: {conf:5.1f}%  "
              f"{result['tournament']}")

    def _calculate_summary(self, correct, wrong, total_profit, total_stake):
        """计算汇总统计"""
        total = correct + wrong
        accuracy = correct / total * 100 if total > 0 else 0

        # 按信心区间统计
        confidence_bands = [
            (0, 30), (30, 40), (40, 50), (50, 60), (60, 100)
        ]
        band_stats = {}
        for low, high in confidence_bands:
            band_matches = [r for r in self.results if low <= r['confidence'] < high]
            if band_matches:
                band_correct = sum(1 for r in band_matches if r['correct'])
                band_stats[f"{low}-{high}%"] = {
                    "total": len(band_matches),
                    "correct": band_correct,
                    "accuracy": band_correct / len(band_matches) * 100
                }

        # 按赛事类型统计
        tour_stats = {}
        for r in self.results:
            tour = r['tournament']
            if tour not in tour_stats:
                tour_stats[tour] = {"total": 0, "correct": 0}
            tour_stats[tour]["total"] += 1
            if r['correct']:
                tour_stats[tour]["correct"] += 1

        # 按结果类型统计
        result_stats = {}
        for pred_type in ["主胜", "平局", "客胜"]:
            pred_matches = [r for r in self.results if r['predicted_result'] == pred_type]
            if pred_matches:
                pred_correct = sum(1 for r in pred_matches if r['correct'])
                result_stats[pred_type] = {
                    "total": len(pred_matches),
                    "correct": pred_correct,
                    "accuracy": pred_correct / len(pred_matches) * 100
                }

        return {
            "total": total,
            "correct": correct,
            "wrong": wrong,
            "accuracy": accuracy,
            "total_profit": total_profit,
            "total_stake": total_stake,
            "roi": total_profit / total_stake * 100 if total_stake > 0 else 0,
            "confidence_bands": band_stats,
            "by_tournament": tour_stats,
            "by_prediction": result_stats
        }

    def _print_summary(self, summary):
        """打印汇总报告"""
        print("\n" + "=" * 70)
        print("回测结果汇总")
        print("=" * 70)

        print(f"\n总场次: {summary['total']}")
        print(f"预测正确: {summary['correct']} 场")
        print(f"预测错误: {summary['wrong']} 场")
        print(f"准确率: {summary['accuracy']:.1f}%")

        print(f"\n投注模拟 (每场100元):")
        print(f"  总投入: {summary['total_stake']:.0f} 元")
        print(f"  净收益: {summary['total_profit']:+.0f} 元")
        print(f"  收益率: {summary['roi']:+.1f}%")

        print(f"\n按预测类型统计:")
        for pred_type, stats in summary['by_prediction'].items():
            print(f"  {pred_type}: {stats['correct']}/{stats['total']:2d}  "
                  f"准确率 {stats['accuracy']:4.1f}%")

        print(f"\n按信心区间统计:")
        for band, stats in summary['confidence_bands'].items():
            print(f"  信心{band:>8s}: {stats['correct']}/{stats['total']:2d}  "
                  f"准确率 {stats['accuracy']:4.1f}%")

        print(f"\n按赛事类型统计:")
        for tour, stats in summary['by_tournament'].items():
            acc = stats['correct'] / stats['total'] * 100
            print(f"  {tour:20s}: {stats['correct']}/{stats['total']:2d}  "
                  f"准确率 {acc:4.1f}%")

        # 详细错误案例分析
        wrong_cases = [r for r in self.results if not r['correct']]
        if wrong_cases:
            print(f"\n预测错误的比赛 ({len(wrong_cases)}场):")
            for r in wrong_cases:
                print(f"  {r['home_name']} vs {r['away_name']} "
                      f"[{r['score']}] 预测{r['predicted_result']}→实际{r['actual_result']} "
                      f"信心{r['confidence']:.1f}%")

        # 高分案例
        high_conf_correct = [r for r in self.results if r['correct'] and r['confidence'] >= 50]
        print(f"\n高信心正确预测案例 (≥50%, {len(high_conf_correct)}场):")
        for r in high_conf_correct[:5]:
            print(f"  {r['home_name']} vs {r['away_name']} "
                  f"[{r['score']}] {r['predicted_result']} 信心{r['confidence']:.1f}%")

        print()
        print("=" * 70)

    def generate_detailed_report(self, output_file=None):
        """生成详细回测报告"""
        if not self.results:
            self.run_backtest(verbose=False)

        # 重新计算汇总
        correct = sum(1 for r in self.results if r['correct'])
        wrong = len(self.results) - correct
        total_stake = len(self.results) * 100
        total_profit = 0
        for r in self.results:
            if r['correct']:
                odds = self._get_prediction_odds(r)
                total_profit += 100 * (odds - 1)
            else:
                total_profit -= 100

        summary = self._calculate_summary(correct, wrong, total_profit, total_stake)

        report_lines = [
            "=" * 70,
            "世界杯预测系统 - 详细回测报告",
            "=" * 70,
            "",
            f"报告生成时间: {self._get_current_time()}",
            f"回测数据: 共 {len(self.results)} 场历史比赛",
            "",
            "-" * 70,
            "一、整体表现",
            "-" * 70,
            "",
            f"总场次: {summary['total']}",
            f"预测正确: {summary['correct']} 场",
            f"预测错误: {summary['wrong']} 场",
            f"准确率: {summary['accuracy']:.1f}%",
            "",
            "投注模拟 (每场下注100元):",
            f"  总投入: {summary['total_stake']:.0f} 元",
            f"  净收益: {summary['total_profit']:+.0f} 元",
            f"  收益率: {summary['roi']:+.1f}%",
            "",
            "-" * 70,
            "二、各维度准确率分析",
            "-" * 70,
            "",
            "按预测类型:",
        ]

        for pred_type, stats in summary['by_prediction'].items():
            report_lines.append(
                f"  {pred_type}: {stats['correct']}/{stats['total']:2d}  "
                f"准确率 {stats['accuracy']:4.1f}%"
            )

        report_lines.extend([
            "",
            "按信心区间:",
        ])

        for band, stats in summary['confidence_bands'].items():
            report_lines.append(
                f"  信心{band:>8s}: {stats['correct']}/{stats['total']:2d}  "
                f"准确率 {stats['accuracy']:4.1f}%"
            )

        report_lines.extend([
            "",
            "按赛事类型:",
        ])

        for tour, stats in summary['by_tournament'].items():
            acc = stats['correct'] / stats['total'] * 100
            report_lines.append(
                f"  {tour:20s}: {stats['correct']}/{stats['total']:2d}  "
                f"准确率 {acc:4.1f}%"
            )

        report_lines.extend([
            "",
            "-" * 70,
            "三、详细比赛结果",
            "-" * 70,
            "",
            f"{'序号':>4s} {'对阵':25s} {'比分':>7s} {'预测':>6s} {'实际':>6s} {'正确':>4s} {'信心':>8s} {'赛事'}",
            "-" * 70,
        ])

        for i, r in enumerate(self.results, 1):
            marker = "OK" if r['correct'] else "NO"
            matchup = f"{r['home_name']} vs {r['away_name']}"
            report_lines.append(
                f"{i:4d} {matchup:25s} {r['score']:>7s} "
                f"{r['predicted_result']:>6s} {r['actual_result']:>6s} {marker:>4s} "
                f"{r['confidence']:7.1f}%  {r['tournament']}"
            )

        report_lines.extend([
            "",
            "-" * 70,
            "四、模型评估",
            "-" * 70,
            "",
            self._get_model_assessment(summary),
            "",
            "=" * 70,
        ])

        report = "\n".join(report_lines)

        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"详细报告已保存到: {output_file}")

        return report

    def _get_current_time(self):
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _get_model_assessment(self, summary):
        """生成模型评估"""
        assessment = []

        # 准确率评估
        acc = summary['accuracy']
        if acc >= 60:
            assessment.append(f"[OK] 准确率 {acc:.1f}% - 表现优秀，显著高于随机概率")
        elif acc >= 50:
            assessment.append(f"[--] 准确率 {acc:.1f}% - 表现良好，具有预测价值")
        elif acc >= 40:
            assessment.append(f"[!!] 准确率 {acc:.1f}% - 表现一般，仍有提升空间")
        else:
            assessment.append(f"[NO] 准确率 {acc:.1f}% - 表现较差，需要优化模型")

        # 收益率评估
        roi = summary['roi']
        if roi >= 10:
            assessment.append(f"[OK] 收益率 {roi:+.1f}% - 盈利能力强，可用于实战")
        elif roi >= 0:
            assessment.append(f"[--] 收益率 {roi:+.1f}% - 略有盈利，需进一步优化")
        elif roi >= -10:
            assessment.append(f"[!!] 收益率 {roi:+.1f}% - 小幅亏损，需调整策略")
        else:
            assessment.append(f"[NO] 收益率 {roi:+.1f}% - 亏损较大，建议谨慎使用")

        # 高信心预测表现
        high_conf = summary['confidence_bands'].get("50-100%", {})
        if high_conf and high_conf.get('accuracy', 0) >= 60:
            assessment.append(f"[OK] 高信心区间准确率 {high_conf.get('accuracy', 0):.1f}% - 信心指标有效")
        else:
            assessment.append(f"[!!] 高信心区间表现一般 - 建议优化信心计算算法")

        return "\n".join(assessment)


def run_full_backtest():
    """运行完整回测"""
    engine = BacktestEngine()
    summary, results = engine.run_backtest()

    # 生成详细报告
    report_file = "D:\\demo\\worldcup-predictor\\backtest_report.txt"
    engine.generate_detailed_report(report_file)

    return summary, results


if __name__ == "__main__":
    run_full_backtest()
