# -*- coding: utf-8 -*-
"""
poisson_model.py
================

赔率隐含进球的 Poisson 1X2 估计。

- 步骤1: 从 (home_odds, draw_odds, away_odds) 去掉费率 (overround) 得到 implied 概率 (h*, d*, a*)。
- 步骤2: 查表从 (h*, d*, a*) 反推出 Poisson 进球期望 (λ_home, λ_away)。
- 步骤3: 用 Poisson 生成 0..7 分的比分网格，汇总出 1X2 概率。

所有超参是先验默认值 (世界杯平均每场总进球 ≈2.6)，
不仅仅在 24 场样本上调参。用法只需传入赔率字典。
"""

from __future__ import annotations
import math
from typing import Dict, Tuple


def _safe_float(x, default=0.0):
    try:
        return float(x)
    except Exception:
        return default


def implied_probabilities(odds: dict) -> Tuple[float, float, float]:
    """从 1X2 赔率返回则则化后的 (home, draw, away) 概率。"""
    h = _safe_float(odds.get("home_odds"), 0)
    d = _safe_float(odds.get("draw_odds"), 0)
    a = _safe_float(odds.get("away_odds"), 0)
    if h <= 1.0 or d <= 1.0 or a <= 1.0:
        return 1/3, 1/3, 1/3
    inv_h, inv_d, inv_a = 1.0 / h, 1.0 / d, 1.0 / a
    s = inv_h + inv_d + inv_a
    return inv_h / s, inv_d / s, inv_a / s


def expected_goals_from_odds(odds: dict, total_prior: float = 2.55,
                              max_total: float = 4.5) -> Tuple[float, float]:
    """用 implied 概率估计 (λ_home, λ_away)。

    - 平均总进球 = total_prior (世界杯史均 ≈2.55)。加一点热门加成。
    - 主客在 total 里的占比 = (h*+0.5*d*) / (h*+d*+a*) 根据 implied 调整。
    """
    h, d, a = implied_probabilities(odds)
    fav_strength = max(h, a)  # 0.33~0.85
    if fav_strength <= 0.34:
        total = total_prior
    elif fav_strength >= 0.7:
        total = total_prior + (fav_strength - 0.7) * 4.5  # 强弱悬殊进球多
    else:
        total = total_prior + (fav_strength - 0.34) * 0.7
    total = max(1.5, min(max_total, total))
    home_share = (h + 0.5 * d) / (h + d + a) if (h + d + a) > 0 else 0.5
    home_share = max(0.1, min(0.9, home_share))
    lam_h = total * home_share
    lam_a = total * (1.0 - home_share)
    return lam_h, lam_a


def _poisson(lam: float, k: int) -> float:
    if lam <= 0:
        return 1.0 if k == 0 else 0.0
    return math.exp(-lam) * (lam ** k) / math.factorial(k)


def score_grid(lam_h: float, lam_a: float, max_goals: int = 7) -> dict:
    """返回比分概率表：{(h, a): p, ...}。"""
    grid = {}
    for h in range(max_goals + 1):
        for a in range(max_goals + 1):
            grid[(h, a)] = _poisson(lam_h, h) * _poisson(lam_a, a)
    return grid


def wdl_from_grid(grid: dict) -> Tuple[float, float, float]:
    """从比分网格汇总 1X2。"""
    h = sum(p for (gh, ga), p in grid.items() if gh > ga)
    d = sum(p for (gh, ga), p in grid.items() if gh == ga)
    a = sum(p for (gh, ga), p in grid.items() if gh < ga)
    s = h + d + a
    if s <= 0:
        return 1/3, 1/3, 1/3
    return h / s, d / s, a / s


def most_likely_score(grid: dict) -> Tuple[int, int]:
    return max(grid.items(), key=lambda kv: kv[1])[0]


def predict_from_odds(odds: dict, total_prior: float = 2.55) -> dict:
    """主出口：一次调用拿到 1X2 + 预测比分。"""
    lam_h, lam_a = expected_goals_from_odds(odds, total_prior=total_prior)
    grid = score_grid(lam_h, lam_a)
    h_p, d_p, a_p = wdl_from_grid(grid)
    score = most_likely_score(grid)
    if h_p >= d_p and h_p >= a_p:
        pred = "Home Win"
    elif a_p > h_p and a_p >= d_p:
        pred = "Away Win"
    else:
        pred = "Draw"
    return {
        "lambda_home": round(lam_h, 3),
        "lambda_away": round(lam_a, 3),
        "home_pct": round(h_p * 100, 1),
        "draw_pct": round(d_p * 100, 1),
        "away_pct": round(a_p * 100, 1),
        "predicted_score": f"{score[0]}-{score[1]}",
        "prediction": pred,
    }
