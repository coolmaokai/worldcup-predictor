# -*- coding: utf-8 -*-
"""
prediction_log.py
=================

追加式写入 predictions_log.jsonl，每行一个 JSON。
同一 (home, away, commence_time) 判为同一场，只保留最后一条预测。

只提供三个函数:
- log_prediction(home, away, our, odds, commence_time=None)
- mark_actual(home, away, commence_time, hg, ag)
- iter_records()
"""
from __future__ import annotations
import json, pathlib, datetime, threading

_LOG_PATH = pathlib.Path(__file__).resolve().parent / "predictions_log.jsonl"
_LOCK = threading.Lock()


def _now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _key(rec):
    return (rec.get("home", ""), rec.get("away", ""), rec.get("commence_time", "") or "")


def _read_all():
    if not _LOG_PATH.exists():
        return []
    out = []
    for line in _LOG_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line: continue
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return out


def _write_all(records):
    body = "\n".join(json.dumps(r, ensure_ascii=False) for r in records)
    _LOG_PATH.write_text(body + ("\n" if records else ""), encoding="utf-8")


def log_prediction(home: str, away: str, our: dict, odds: dict,
                   commence_time: str | None = None) -> None:
    """记录一场预测。our 是 score_analyzer 返回字典。"""
    rec = {
        "logged_at": _now_iso(),
        "home": home,
        "away": away,
        "commence_time": commence_time or "",
        "odds_source": odds.get("source", "unknown"),
        "odds": {"home": odds.get("home_odds"), "draw": odds.get("draw_odds"),
                  "away": odds.get("away_odds")},
        "model_11d": {
            "home_pct": our.get("home_pct"),
            "draw_pct": our.get("draw_pct"),
            "away_pct": our.get("away_pct"),
            "prediction": our.get("prediction"),
            "score_prediction": our.get("score_prediction"),
        },
        "poisson": our.get("poisson"),
        "actual": None,    # 后期交对后填
    }
    with _LOCK:
        records = _read_all()
        k = _key(rec)
        records = [r for r in records if _key(r) != k]
        records.append(rec)
        _write_all(records)


def mark_actual(home: str, away: str, commence_time: str,
                hg: int, ag: int) -> bool:
    """交对实际比分。返回是否找到对应预测。"""
    target_key = (home, away, commence_time or "")
    found = False
    with _LOCK:
        records = _read_all()
        for r in records:
            if _key(r) == target_key:
                r["actual"] = {
                    "home_goals": int(hg),
                    "away_goals": int(ag),
                    "outcome": "Home Win" if hg > ag else "Away Win" if hg < ag else "Draw",
                    "marked_at": _now_iso(),
                }
                found = True
        if found:
            _write_all(records)
    return found


def iter_records():
    return _read_all()


def stats() -> dict:
    """汇总到现在为止的 1X2 / 比分准确率。"""
    out = {
        "total_predicted": 0,
        "total_with_result": 0,
        "model_11d_correct_1x2": 0,
        "poisson_correct_1x2": 0,
        "model_11d_correct_score": 0,
        "poisson_correct_score": 0,
    }
    for r in _read_all():
        out["total_predicted"] += 1
        a = r.get("actual")
        if not a:
            continue
        out["total_with_result"] += 1
        outcome = a["outcome"]
        m11 = (r.get("model_11d") or {})
        if m11.get("prediction") == outcome:
            out["model_11d_correct_1x2"] += 1
        if m11.get("score_prediction") == f"{a['home_goals']}-{a['away_goals']}":
            out["model_11d_correct_score"] += 1
        pos = (r.get("poisson") or {}) or {}
        if pos.get("prediction") == outcome:
            out["poisson_correct_1x2"] += 1
        if pos.get("predicted_score") == f"{a['home_goals']}-{a['away_goals']}":
            out["poisson_correct_score"] += 1
    return out
