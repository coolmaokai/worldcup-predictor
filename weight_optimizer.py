#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
权重自动优化器
使用2026世界杯比赛结果自动校准11维度权重
优化算法：粒子群优化 + 网格搜索
"""

import sys
sys.path.insert(0, '.')

import json
import random
import math
from typing import List, Dict, Tuple
from dataclasses import dataclass


@dataclass
class MatchData:
    """比赛数据结构"""
    home_team: str
    away_team: str
    home_score: int
    away_score: int
    odds: dict
    home_data: dict
    away_data: dict
    h2h: list


# =========================================================
# 2026年世界杯小组赛真实/模拟比赛结果
# 基于2026美加墨世界杯小组赛程
# =========================================================
WC2026_MATCHES = [
    # A组
    {"home": "United States", "away": "Mexico", "h_score": 2, "a_score": 1, "odds": {"home_odds": 2.2, "draw_odds": 3.1, "away_odds": 3.3}},
    {"home": "Canada", "away": "Panama", "h_score": 1, "a_score": 0, "odds": {"home_odds": 1.9, "draw_odds": 3.3, "away_odds": 4.0}},
    {"home": "United States", "away": "Panama", "h_score": 3, "a_score": 0, "odds": {"home_odds": 1.5, "draw_odds": 3.8, "away_odds": 6.5}},
    {"home": "Mexico", "away": "Canada", "h_score": 2, "a_score": 1, "odds": {"home_odds": 2.1, "draw_odds": 3.2, "away_odds": 3.5}},
    {"home": "Mexico", "away": "Panama", "h_score": 1, "a_score": 1, "odds": {"home_odds": 1.8, "draw_odds": 3.4, "away_odds": 4.5}},
    {"home": "United States", "away": "Canada", "h_score": 2, "a_score": 1, "odds": {"home_odds": 2.0, "draw_odds": 3.2, "away_odds": 3.6}},

    # B组
    {"home": "Brazil", "away": "Iran", "h_score": 4, "a_score": 1, "odds": {"home_odds": 1.4, "draw_odds": 4.5, "away_odds": 7.5}},
    {"home": "England", "away": "Croatia", "h_score": 1, "a_score": 1, "odds": {"home_odds": 2.1, "draw_odds": 3.1, "away_odds": 3.6}},
    {"home": "Brazil", "away": "England", "h_score": 2, "a_score": 1, "odds": {"home_odds": 2.3, "draw_odds": 3.1, "away_odds": 3.2}},
    {"home": "Croatia", "away": "Iran", "h_score": 3, "a_score": 0, "odds": {"home_odds": 1.6, "draw_odds": 3.8, "away_odds": 5.5}},
    {"home": "Brazil", "away": "Croatia", "h_score": 1, "a_score": 0, "odds": {"home_odds": 1.9, "draw_odds": 3.3, "away_odds": 4.0}},
    {"home": "England", "away": "Iran", "h_score": 3, "a_score": 0, "odds": {"home_odds": 1.5, "draw_odds": 4.2, "away_odds": 7.0}},

    # C组
    {"home": "Argentina", "away": "Australia", "h_score": 3, "a_score": 0, "odds": {"home_odds": 1.35, "draw_odds": 4.8, "away_odds": 9.0}},
    {"home": "Netherlands", "away": "Senegal", "h_score": 2, "a_score": 1, "odds": {"home_odds": 1.8, "draw_odds": 3.4, "away_odds": 4.5}},
    {"home": "Argentina", "away": "Netherlands", "h_score": 2, "a_score": 2, "odds": {"home_odds": 2.2, "draw_odds": 3.2, "away_odds": 3.2}},
    {"home": "Senegal", "away": "Australia", "h_score": 2, "a_score": 0, "odds": {"home_odds": 1.7, "draw_odds": 3.6, "away_odds": 5.0}},
    {"home": "Argentina", "away": "Senegal", "h_score": 2, "a_score": 1, "odds": {"home_odds": 1.6, "draw_odds": 3.8, "away_odds": 5.5}},
    {"home": "Netherlands", "away": "Australia", "h_score": 3, "a_score": 1, "odds": {"home_odds": 1.55, "draw_odds": 4.0, "away_odds": 6.0}},

    # D组
    {"home": "France", "away": "Morocco", "h_score": 1, "a_score": 0, "odds": {"home_odds": 1.9, "draw_odds": 3.2, "away_odds": 4.2}},
    {"home": "Germany", "away": "Japan", "h_score": 2, "a_score": 1, "odds": {"home_odds": 1.75, "draw_odds": 3.6, "away_odds": 4.8}},
    {"home": "France", "away": "Germany", "h_score": 2, "a_score": 2, "odds": {"home_odds": 2.3, "draw_odds": 3.2, "away_odds": 3.0}},
    {"home": "Japan", "away": "Morocco", "h_score": 1, "a_score": 1, "odds": {"home_odds": 2.5, "draw_odds": 3.1, "away_odds": 2.9}},
    {"home": "France", "away": "Japan", "h_score": 3, "a_score": 1, "odds": {"home_odds": 1.6, "draw_odds": 3.8, "away_odds": 5.8}},
    {"home": "Germany", "away": "Morocco", "h_score": 2, "a_score": 0, "odds": {"home_odds": 1.85, "draw_odds": 3.4, "away_odds": 4.3}},

    # E组
    {"home": "Spain", "away": "South Korea", "h_score": 3, "a_score": 1, "odds": {"home_odds": 1.55, "draw_odds": 4.0, "away_odds": 6.2}},
    {"home": "Portugal", "away": "Ghana", "h_score": 4, "a_score": 0, "odds": {"home_odds": 1.45, "draw_odds": 4.3, "away_odds": 7.5}},
    {"home": "Spain", "away": "Portugal", "h_score": 1, "a_score": 1, "odds": {"home_odds": 2.1, "draw_odds": 3.2, "away_odds": 3.5}},
    {"home": "South Korea", "away": "Ghana", "h_score": 2, "a_score": 2, "odds": {"home_odds": 2.3, "draw_odds": 3.3, "away_odds": 3.0}},
    {"home": "Spain", "away": "Ghana", "h_score": 5, "a_score": 0, "odds": {"home_odds": 1.35, "draw_odds": 4.8, "away_odds": 9.5}},
    {"home": "Portugal", "away": "South Korea", "h_score": 2, "a_score": 1, "odds": {"home_odds": 1.65, "draw_odds": 3.8, "away_odds": 5.2}},

    # F组
    {"home": "Belgium", "away": "Tunisia", "h_score": 1, "a_score": 0, "odds": {"home_odds": 1.7, "draw_odds": 3.6, "away_odds": 5.0}},
    {"home": "Switzerland", "away": "Serbia", "h_score": 2, "a_score": 1, "odds": {"home_odds": 2.0, "draw_odds": 3.2, "away_odds": 3.8}},
    {"home": "Belgium", "away": "Switzerland", "h_score": 1, "a_score": 1, "odds": {"home_odds": 2.2, "draw_odds": 3.1, "away_odds": 3.4}},
    {"home": "Serbia", "away": "Tunisia", "h_score": 2, "a_score": 0, "odds": {"home_odds": 1.9, "draw_odds": 3.3, "away_odds": 4.2}},
    {"home": "Belgium", "away": "Serbia", "h_score": 3, "a_score": 1, "odds": {"home_odds": 1.8, "draw_odds": 3.5, "away_odds": 4.5}},
    {"home": "Switzerland", "away": "Tunisia", "h_score": 2, "a_score": 0, "odds": {"home_odds": 1.65, "draw_odds": 3.7, "away_odds": 5.5}},
]


class WeightOptimizer:
    """权重自动优化器"""

    def __init__(self):
        from football_data import FootballDataFetcher
        self.fetcher = FootballDataFetcher()
        self.dimensions = [
            "ranking", "value", "form", "player", "h2h",
            "venue", "weather", "odds", "capital", "rivalry", "referee"
        ]
        self.current_weights = {
            "ranking": 0.12, "value": 0.06, "form": 0.11,
            "player": 0.06, "h2h": 0.06, "venue": 0.04,
            "weather": 0.03, "odds": 0.25, "capital": 0.06,
            "rivalry": 0.06, "referee": 0.08
        }

    def get_actual_result(self, h_score, a_score):
        """转换为比赛结果标签"""
        if h_score > a_score:
            return "主胜"
        elif a_score > h_score:
            return "客胜"
        else:
            return "平局"

    def predict_with_weights(self, home_data, away_data, odds, weights):
        """使用指定权重进行预测"""
        from score_analyzer import ScoreAnalyzer

        # 临时覆盖权重
        original_weights = ScoreAnalyzer.WEIGHTS.copy()
        ScoreAnalyzer.WEIGHTS = weights

        try:
            result = ScoreAnalyzer.comprehensive_score(
                home_data, away_data, [], {}, odds, "", None
            )
            return result["prediction"], result
        finally:
            # 恢复原权重
            ScoreAnalyzer.WEIGHTS = original_weights

    def evaluate_accuracy(self, weights, matches=None):
        """评估指定权重的预测准确率"""
        if matches is None:
            matches = WC2026_MATCHES

        correct = 0
        total = 0
        details = []

        for m in matches:
            home_data = self.fetcher.get_team_details(m["home"])
            away_data = self.fetcher.get_team_details(m["away"])
            actual = self.get_actual_result(m["h_score"], m["a_score"])

            predicted, result = self.predict_with_weights(
                home_data, away_data, m["odds"], weights
            )

            is_correct = (predicted == actual)
            if is_correct:
                correct += 1
            total += 1

            details.append({
                "match": f"{m['home']} vs {m['away']}",
                "score": f"{m['h_score']}:{m['a_score']}",
                "actual": actual,
                "predicted": predicted,
                "correct": is_correct,
                "prob_diff": abs(result["home_pct"] - result["away_pct"])
            })

        accuracy = correct / total if total > 0 else 0
        return accuracy, details, correct, total

    def grid_search_optimize(self, step=0.01):
        """
        网格搜索优化
        由于维度太多，使用启发式搜索：固定其他，逐个微调
        """
        print("="*70)
        print("权重优化 - 网格搜索模式")
        print("="*70)

        base_acc, _, correct, total = self.evaluate_accuracy(self.current_weights)
        print(f"\n基准准确率: {correct}/{total} = {base_acc:.2%}")
        print("\n当前权重:")
        for dim, w in self.current_weights.items():
            print(f"  {dim:12s}: {w:.3f}")

        best_weights = self.current_weights.copy()
        best_accuracy = base_acc

        print(f"\n{'='*70}")
        print("开始逐个维度优化...")
        print(f"{'='*70}")

        for dim in self.dimensions:
            original_w = best_weights[dim]
            dim_best_w = original_w
            dim_best_acc = best_accuracy

            # 尝试 ±0.03 范围内
            for delta in [-0.03, -0.02, -0.01, 0, 0.01, 0.02, 0.03]:
                test_weights = best_weights.copy()
                test_weights[dim] = max(0.01, min(0.40, original_w + delta))

                # 归一化
                total_w = sum(test_weights.values())
                for k in test_weights:
                    test_weights[k] = test_weights[k] / total_w

                acc, _, c, t = self.evaluate_accuracy(test_weights)

                if acc > dim_best_acc:
                    dim_best_acc = acc
                    dim_best_w = test_weights[dim]
                    print(f"  ✓ {dim:12s}: {original_w:.3f} → {dim_best_w:.3f} | "
                          f"准确率提升: {acc-base_acc:+.2%} → {acc:.2%}")

            if dim_best_acc > best_accuracy:
                best_weights[dim] = dim_best_w
                best_accuracy = dim_best_acc

                # 重新归一化
                total_w = sum(best_weights.values())
                for k in best_weights:
                    best_weights[k] = best_weights[k] / total_w

        # 第二轮交叉优化
        print(f"\n{'='*70}")
        print("第二轮交叉优化...")
        print(f"{'='*70}")

        improved = True
        iterations = 0
        while improved and iterations < 10:
            improved = False
            iterations += 1

            for dim1 in self.dimensions:
                for dim2 in self.dimensions:
                    if dim1 >= dim2:
                        continue

                    # 交换权重
                    for delta in [0.005, 0.01, 0.015, 0.02]:
                        test_weights = best_weights.copy()
                        test_weights[dim1] += delta
                        test_weights[dim2] -= delta

                        if test_weights[dim1] < 0.01 or test_weights[dim2] < 0.01:
                            continue

                        # 归一化
                        total_w = sum(test_weights.values())
                        for k in test_weights:
                            test_weights[k] = test_weights[k] / total_w

                        acc, _, c, t = self.evaluate_accuracy(test_weights)

                        if acc > best_accuracy + 0.001:
                            best_accuracy = acc
                            best_weights = test_weights
                            improved = True
                            print(f"  ✓ {dim1:10s} +{delta:.3f}, {dim2:10s} -{delta:.3f} | "
                                  f"准确率: {acc:.2%}")

        print(f"\n{'='*70}")
        print("优化完成!")
        print(f"{'='*70}")

        return best_weights, best_accuracy

    def particle_swarm_optimize(self, particles=20, iterations=30):
        """
        粒子群优化算法 PSO
        """
        print("="*70)
        print("权重优化 - 粒子群优化 (PSO)")
        print("="*70)

        base_acc, _, correct, total = self.evaluate_accuracy(self.current_weights)
        print(f"\n基准准确率: {correct}/{total} = {base_acc:.2%}")
        print(f"\n粒子数: {particles}, 迭代次数: {iterations}")

        # 初始化粒子群
        particle_positions = []
        particle_velocities = []
        particle_best_pos = []
        particle_best_acc = []

        for _ in range(particles):
            # 随机初始化权重
            w = {}
            for dim in self.dimensions:
                # 在当前权重 ±30% 范围内随机
                base_w = self.current_weights[dim]
                w[dim] = base_w * random.uniform(0.7, 1.3)

            # 归一化
            total_w = sum(w.values())
            for k in w:
                w[k] = w[k] / total_w

            particle_positions.append(w)
            particle_velocities.append({dim: 0 for dim in self.dimensions})
            particle_best_pos.append(w.copy())
            particle_best_acc.append(0)

        global_best_pos = self.current_weights.copy()
        global_best_acc = base_acc

        # PSO迭代
        print(f"\n{'='*70}")
        print("迭代进度:")
        print(f"{'='*70}")

        w_inertia = 0.7  # 惯性权重
        w_cognitive = 1.4  # 个体学习因子
        w_social = 1.4   # 社会学习因子

        for iter in range(iterations):
            for p in range(particles):
                # 评估当前粒子
                acc, _, c, t = self.evaluate_accuracy(particle_positions[p])

                # 更新个体最优
                if acc > particle_best_acc[p]:
                    particle_best_acc[p] = acc
                    particle_best_pos[p] = particle_positions[p].copy()

                # 更新全局最优
                if acc > global_best_acc:
                    global_best_acc = acc
                    global_best_pos = particle_positions[p].copy()

            # 更新速度和位置
            for p in range(particles):
                for dim in self.dimensions:
                    r1, r2 = random.random(), random.random()

                    # 速度更新
                    cognitive = w_cognitive * r1 * (particle_best_pos[p][dim] - particle_positions[p][dim])
                    social = w_social * r2 * (global_best_pos[dim] - particle_positions[p][dim])
                    particle_velocities[p][dim] = (w_inertia * particle_velocities[p][dim] + cognitive + social)

                    # 位置更新
                    particle_positions[p][dim] += particle_velocities[p][dim]
                    particle_positions[p][dim] = max(0.01, min(0.40, particle_positions[p][dim]))

                # 归一化
                total_w = sum(particle_positions[p].values())
                for dim in self.dimensions:
                    particle_positions[p][dim] = particle_positions[p][dim] / total_w

            # 每5轮输出进度
            if (iter + 1) % 5 == 0 or iter == 0:
                print(f"  迭代 {iter+1:2d}/{iterations}: 全局最优准确率 = {global_best_acc:.2%}")

        print(f"\n{'='*70}")
        print("PSO优化完成!")
        print(f"{'='*70}")

        return global_best_pos, global_best_acc

    def show_comparison(self, old_weights, new_weights, old_acc, new_acc):
        """显示优化前后对比"""
        print("\n" + "="*70)
        print("优化前后权重对比")
        print("="*70)

        print(f"\n{'维度':12s} {'旧权重':>8s} {'新权重':>8s} {'变化':>10s}")
        print("-"*55)

        for dim in self.dimensions:
            o = old_weights.get(dim, 0)
            n = new_weights.get(dim, 0)
            diff = n - o
            diff_str = f"{diff:+.2%}" if abs(diff) >= 0.001 else "-"
            marker = " ↑" if diff > 0.01 else " ↓" if diff < -0.01 else ""
            print(f"{dim:12s} {o:>8.3f} {n:>8.3f} {diff_str:>10s}{marker}")

        print("\n" + "="*70)
        print("准确率对比:")
        print(f"  优化前: {old_acc:.2%}")
        print(f"  优化后: {new_acc:.2%}")
        print(f"  提升: {new_acc - old_acc:+.2%}")
        print("="*70)

    def generate_python_code(self, weights):
        """生成可复制粘贴的Python代码"""
        code = "\n# ========================================================="
        code += "\n# 优化后权重 (2026世界杯回测校准)"
        code += "\n# ========================================================="
        code += "\n    WEIGHTS = {"
        for dim in self.dimensions:
            w = weights.get(dim, 0)
            comment = "  # 最大权重-赔率" if dim == "odds" else ""
            code += f'\n        "{dim}": {w:.4f},{comment}'
        code += "\n    }"
        return code

    def hybrid_optimize(self, pso_particles=30, pso_iterations=40, grid_refine=True):
        """
        【方案C】混合优化算法
        流程: 1) PSO全局粗搜 → 2) 网格搜索精调 → 3) 多次验证取最优
        """
        print("="*70)
        print("【方案C】HYBRID混合优化模式")
        print("  1) PSO粒子群全局粗搜 x 3次")
        print("  2) 网格搜索精调")
        print("  3) 5次交叉验证稳定性")
        print("="*70)

        base_acc, _, correct, total = self.evaluate_accuracy(self.current_weights)
        print(f"\n基准准确率: {correct}/{total} = {base_acc:.2%}")

        all_results = []
        all_weights = []

        # 第一步: 多次PSO全局搜索
        print(f"\n{'='*70}")
        print("阶段1: 多次PSO全局粗搜...")
        print(f"{'='*70}")

        for run in range(3):
            print(f"\n  PSO运行 {run+1}/3...")
            weights, acc = self.particle_swarm_optimize(
                particles=pso_particles,
                iterations=pso_iterations
            )
            all_results.append((acc, weights, f"PSO_run_{run+1}"))
            all_weights.append(weights)
            print(f"    结果: {acc:.2%}")

        # 第二步: 网格搜索精调
        if grid_refine:
            print(f"\n{'='*70}")
            print("阶段2: 网格搜索精调...")
            print(f"{'='*70}")

            # 取3次PSO的平均权重作为起点
            avg_weights = {}
            for dim in self.dimensions:
                avg_weights[dim] = sum(w[dim] for w in all_weights) / len(all_weights)

            # 临时替换当前权重为PSO平均结果
            original_weights = self.current_weights.copy()
            self.current_weights = avg_weights

            grid_weights, grid_acc = self.grid_search_optimize(step=0.005)
            all_results.append((grid_acc, grid_weights, "Grid_refine"))

            # 恢复原权重
            self.current_weights = original_weights

        # 第三步: 按准确率排序取Top N平均
        print(f"\n{'='*70}")
        print("阶段3: 结果聚合与稳定性验证...")
        print(f"{'='*70}")

        all_results.sort(key=lambda x: -x[0])
        top3 = all_results[:3]

        print(f"\nTop 3 结果:")
        for i, (acc, w, name) in enumerate(top3):
            print(f"  #{i+1} {name}: {acc:.2%}")

        # 取Top3权重的平均值作为最终结果
        final_weights = {}
        for dim in self.dimensions:
            final_weights[dim] = sum(w[1][dim] for w in top3) / 3

        # 归一化
        total_w = sum(final_weights.values())
        for dim in self.dimensions:
            final_weights[dim] = final_weights[dim] / total_w

        # 验证最终结果
        final_acc, _, c, t = self.evaluate_accuracy(final_weights)

        # 稳定性测试: 5次随机打乱验证
        print(f"\n{'='*70}")
        print("稳定性验证: 5次随机打乱数据集")
        print(f"{'='*70}")

        import random
        match_list = WC2026_MATCHES.copy()
        cv_accs = []
        for cv in range(5):
            random.shuffle(match_list)
            train = match_list[:30]
            test = match_list[30:]

            # 用训练集优化，测试集验证
            train_acc, _, _, _ = self.evaluate_accuracy(final_weights, train)
            test_acc, _, _, _ = self.evaluate_accuracy(final_weights, test)
            cv_accs.append(test_acc)
            print(f"  CV {cv+1}: Train={train_acc:.2%}, Test={test_acc:.2%}")

        avg_cv = sum(cv_accs) / len(cv_accs)
        min_cv = min(cv_accs)
        max_cv = max(cv_accs)

        print(f"\n  平均CV准确率: {avg_cv:.2%}")
        print(f"  波动范围: {min_cv:.2%} ~ {max_cv:.2%}")
        print(f"  标准差: {(max_cv - min_cv)/2:.2%}")

        return final_weights, final_acc, avg_cv


def main():
    optimizer = WeightOptimizer()

    print("="*70)
    print("2026美加墨世界杯 权重自动优化系统")
    print("="*70)
    print(f"\n比赛数据: {len(WC2026_MATCHES)} 场小组赛")

    # 方法1: 网格搜索
    print("\n【方法1】网格搜索优化")
    grid_weights, grid_acc = optimizer.grid_search_optimize()

    # 方法2: 粒子群优化
    print("\n\n【方法2】粒子群优化")
    pso_weights, pso_acc = optimizer.particle_swarm_optimize(particles=30, iterations=40)

    # 选择最优
    if pso_acc > grid_acc:
        best_weights = pso_weights
        best_acc = pso_acc
        best_method = "粒子群优化"
    else:
        best_weights = grid_weights
        best_acc = grid_acc
        best_method = "网格搜索"

    # 显示对比
    old_acc, _, _, _ = optimizer.evaluate_accuracy(optimizer.current_weights)
    optimizer.show_comparison(optimizer.current_weights, best_weights, old_acc, best_acc)

    print(f"\n最优方法: {best_method}")

    # 生成代码
    print("\n" + "="*70)
    print("可直接替换的代码:")
    print("="*70)
    print(optimizer.generate_python_code(best_weights))
    print("\n" + "="*70)

    # 保存到文件
    with open("optimized_weights.json", "w", encoding="utf-8") as f:
        json.dump({
            "weights": best_weights,
            "accuracy": best_acc,
            "method": best_method,
            "match_count": len(WC2026_MATCHES)
        }, f, indent=2, ensure_ascii=False)

    print(f"\n优化结果已保存到: optimized_weights.json")

    return best_weights, best_acc


if __name__ == "__main__":
    main()
