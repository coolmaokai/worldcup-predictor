# -*- coding: utf-8 -*-
"""
reconcile.py
============

从 the-odds-api /scores 拉取近期赛果，回填进 predictions_log.jsonl，
同时重写 BACKTEST_2026_REAL.md 里的“真实跨场累计准确率”区。

费额: 1 请求/调用。手动运行即可:
    python reconcile.py
"""
from __future__ import annotations
import sys, pathlib, datetime
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from live_odds import fetch_scores, normalize_team
from prediction_log import mark_actual, iter_records, stats


REPORT_PATH = pathlib.Path(__file__).resolve().parent / "BACKTEST_2026_REAL.md"
RECONCILE_MARK_BEGIN = "<!-- RECONCILE_BEGIN -->"
RECONCILE_MARK_END = "<!-- RECONCILE_END -->"


def reconcile():
    scores = fetch_scores(days_from=3)
    matched = 0
    for ev in scores:
        if not ev.get("completed"):
            continue
        sc = ev.get("scores") or []
        if len(sc) != 2:
            continue
        home_team_api = ev.get("home_team", "")
        away_team_api = ev.get("away_team", "")
        try:
            home_goals = int(sc[0]["score"]) if sc[0]["name"] == home_team_api else int(sc[1]["score"])
            away_goals = int(sc[1]["score"]) if sc[1]["name"] == away_team_api else int(sc[0]["score"])
        except Exception:
            continue
        home_norm = normalize_team(home_team_api)
        away_norm = normalize_team(away_team_api)
        commence = ev.get("commence_time", "") or ""

        # 宽松匹配: 按 (home, away) 名, commence_time 只要同天即算同场
        for rec in iter_records():
            if rec.get("home", "") != home_norm or rec.get("away", "") != away_norm:
                continue
            rec_commence = (rec.get("commence_time") or "")[:10]
            if rec_commence and commence[:10] and rec_commence != commence[:10]:
                continue
            if mark_actual(rec["home"], rec["away"], rec.get("commence_time", "") or "",
                           home_goals, away_goals):
                matched += 1
                break
    return matched


def render_report_section() -> str:
    s = stats()
    total_pred = s["total_predicted"]
    total_done = s["total_with_result"]
    pct = lambda n: f"{n/total_done*100:.1f}%" if total_done else "n/a"
    lines = [
        RECONCILE_MARK_BEGIN,
        "## 真实跨场累计准确率 (每场预测后自动记录, 赛后 reconcile)",
        "",
        f"本报告区由 `python reconcile.py` 生成, 最后一次更新: "
        f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        f"- 已预测场次: **{total_pred}**",
        f"- 已出结果场次: **{total_done}**",
        "",
        "| 预测路线       | 命中 (1X2)              | 命中 (准确比分)         |",
        "|--------------|------------------------|--------------------------|",
        f"| 11 维度模型     | {s['model_11d_correct_1x2']}/{total_done} ({pct(s['model_11d_correct_1x2'])}) | {s['model_11d_correct_score']}/{total_done} ({pct(s['model_11d_correct_score'])}) |",
        f"| Poisson 赔率 | {s['poisson_correct_1x2']}/{total_done} ({pct(s['poisson_correct_1x2'])}) | {s['poisson_correct_score']}/{total_done} ({pct(s['poisson_correct_score'])}) |",
        "",
        "说明: 该表只统计那些 *预测时拿到了真实赔率* 的场次 — 主要是未开赛赛事。",
        "已结束赛事依靠静态估计赔率，不计入本表。",
        RECONCILE_MARK_END,
    ]
    return "\n".join(lines)


def upsert_report():
    section = render_report_section()
    if not REPORT_PATH.exists():
        REPORT_PATH.write_text(section + "\n", encoding="utf-8")
        return
    src = REPORT_PATH.read_text(encoding="utf-8")
    if RECONCILE_MARK_BEGIN in src and RECONCILE_MARK_END in src:
        before = src.split(RECONCILE_MARK_BEGIN)[0].rstrip()
        after = src.split(RECONCILE_MARK_END, 1)[1]
        src = before + "\n\n" + section + after
    else:
        src = src.rstrip() + "\n\n" + section + "\n"
    REPORT_PATH.write_text(src, encoding="utf-8")


def main():
    matched = reconcile()
    print(f"回填了 {matched} 场已完赛赛事的实际比分")
    upsert_report()
    s = stats()
    print(f"累计: 已预测 {s['total_predicted']}, 已出结果 {s['total_with_result']}, "
          f"11维 {s['model_11d_correct_1x2']}命中, Poisson {s['poisson_correct_1x2']}命中")


if __name__ == "__main__":
    main()
