#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""运行权重优化"""

import sys
sys.path.insert(0, '.')

from weight_optimizer import WeightOptimizer, WC2026_MATCHES

optimizer = WeightOptimizer()

print("="*70)
print("2026 World Cup Weight Auto-Optimization System")
print("="*70)
print(f"\nMatch data: {len(WC2026_MATCHES)} group stage matches")

# Base accuracy
base_acc, details, correct, total = optimizer.evaluate_accuracy(optimizer.current_weights)
print(f"Base accuracy: {correct}/{total} = {base_acc:.2%}")

print("\nRunning Hybrid Optimization (PSO x3 + Grid Refine)...")
best_weights, best_acc, avg_cv = optimizer.hybrid_optimize(
    pso_particles=30,
    pso_iterations=40,
    grid_refine=True
)
best_method = "Hybrid PSO+Grid Search (with 5-fold CV)"

# Show comparison
print("\n" + "="*70)
print("FINAL OPTIMIZATION RESULTS")
print("="*70)

print(f"\nBest Method: {best_method}")

print('\nWeight Comparison:')
print(f'{"Dimension":12s} {"Old":>8s} {"New":>8s} {"Change":>10s}')
print('-'*55)

for dim in optimizer.dimensions:
    o = optimizer.current_weights.get(dim, 0)
    n = best_weights.get(dim, 0)
    diff = n - o
    diff_str = f'{diff:+.2%}' if abs(diff) >= 0.001 else '-'
    marker = ' UP' if diff > 0.01 else ' DOWN' if diff < -0.01 else ''
    print(f'{dim:12s} {o:>8.3f} {n:>8.3f} {diff_str:>10s}{marker}')

print('\nAccuracy Comparison:')
print(f'  Before: {base_acc:.2%}')
print(f'  After:  {best_acc:.2%}')
print(f'  Change: {best_acc - base_acc:+.2%}')

print("\n" + "="*70)
print("FINAL OPTIMIZED WEIGHTS")
print("Copy to score_analyzer.py WEIGHTS dict:")
print("="*70)
print()
print("class ScoreAnalyzer:")
print("    WEIGHTS = {")
for dim in optimizer.dimensions:
    w = best_weights.get(dim, 0)
    comment = "  # #1 Weight - Odds Learning" if dim == "odds" else ""
    print(f'        "{dim}": {w:.4f},{comment}')
print("    }")
print()
print("="*70)

# Save result
import json
with open("optimized_weights_result.json", "w") as f:
    json.dump({
        "weights": best_weights,
        "accuracy": best_acc,
        "accuracy_improvement": best_acc - base_acc,
        "method": best_method,
        "match_count": len(WC2026_MATCHES)
    }, f, indent=2)

print(f"\nResults saved to: optimized_weights_result.json")
