# -*- coding: utf-8 -*-
"""
odds_anomaly.py
===============

体彩官方赔率 vs 主流庄家均价的偏差检测。

思路: 体彩使用者在理论上获取的赔率不会高于市场 (品价会获品价
套利职业玩家一错仔货，公司不跳代。干)。如果体彩某项赔率 大幅 高于 主流均价，
该项被考虑“被认为几乎很难打出”的并不可能事髿。

定义偏差 = 体彩赔率 - 主流均价。默认阈值 0.20 (赔率点)；可调。
"""
from __future__ import annotations
from typing import Optional


def detect_anomaly(sporttery_odds: dict, market_odds: dict,
                   threshold: float = 0.20) -> dict:
    """返回三项偏差 + “不可能”侧。"""
    if not sporttery_odds or not market_odds:
        return {"available": False}
    try:
        ch = float(sporttery_odds["home_odds"])
        cd = float(sporttery_odds["draw_odds"])
        ca = float(sporttery_odds["away_odds"])
        mh = float(market_odds["home_odds"])
        md = float(market_odds["draw_odds"])
        ma = float(market_odds["away_odds"])
    except Exception:
        return {"available": False}

    diffs = {"home": round(ch - mh, 2), "draw": round(cd - md, 2),
             "away": round(ca - ma, 2)}
    anomalies = []   # 体彩 大于 主流 表示体彩不看好该选项
    for side, dv in diffs.items():
        if dv >= threshold:
            anomalies.append({
                "side": side,
                "delta": dv,
                "message": f"体彩 {side} 赔率 ({sporttery_odds[f'{side}_odds']}) 高于主流均价 ({market_odds[f'{side}_odds']}) "
                           f"+{dv:.2f}，可能不看好 {side}",
            })
    return {
        "available": True,
        "diffs": diffs,
        "anomalies": anomalies,           # 可能为空列表
        "threshold": threshold,
        "implied": {
            "sporttery": _implied(ch, cd, ca),
            "market":    _implied(mh, md, ma),
        },
        "overround": {
            "sporttery": round(1/ch + 1/cd + 1/ca, 4),
            "market":    round(1/mh + 1/md + 1/ma, 4),
        }
    }


def _implied(h, d, a):
    s = 1.0/h + 1.0/d + 1.0/a
    return {"home": round((1/h)/s, 3), "draw": round((1/d)/s, 3), "away": round((1/a)/s, 3)}
