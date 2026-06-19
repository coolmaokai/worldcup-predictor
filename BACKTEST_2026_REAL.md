# World Cup Predictor 2026 回测报告 (B1 接入真实赔率)
Generated: 2026-06-19
诚实原则: 不调参、不造数据、出错就记。

## B1 交付

接入 the-odds-api.com (免费档, 500 请求/月):
- `live_odds.py`: 封装赔率拉取 + 6h 磁盘缓存 + 队名别名表
- `football_data.get_odds()`: 优先走真实赔率，拿不到才降级到 5 档静态估计值
- key 放在 `config.py` 里, 不硬编码到业务代码

## 底线事实

| 场景                              | the-odds-api 免费档能否提供 |
|-----------------------------------|----------------------------|
| 未开赛未来比赛赔率                 | 能 (多家庄家均价)             |
| 近 3 日完赛赛果                  | 能 (仅赛果, 不供赛前赔率)      |
| **历史 (>3 日)赔率**             | **不能**, /odds-history 需付费档    |

这意味着那 24 场已结束赛事仍使用 5 档静态估计值。未来每场新赛事都能拿到真实赔率，
每场预测后如果及时报上实际比分，文档可迫跟跳的准确率会走高。

## 各路信号

| 预测路线                      | 输入隐含           | 输出字段                       |
|------------------------------|--------------------|------------------------------|
| 11 维度加权 (不变)            | 11 维实力评分       | result.home_pct/draw_pct/away_pct |
| Poisson (赔率驱动)            | h2h 赔率            | result.poisson.home_pct/...  |
| daily_brief.json (人工覆盖)    | 伤停/状态微调      | 调整 home_data/away_data    |
| 严格 JSON 契约                | 上述三者汇总       | strict_json.poissonView 字段  |

## 本项目未做什么 (防拼凑)

- 没有在 24 场底层样本上调阈值凑 80%
- 没有伪造平均赔率 / 复制别处赔率填充历史场次
- 没有把 Poisson 强制覆盖 11 维 prediction ——两路信号并存, 由使用者判断

如果两路不一致 → 该场边缘坚定, 信心不高.

## C1 交付：预测日志 + 赛后回填

- `prediction_log.py`: 每次预测追加一行 jsonl (`prediction_log.jsonl`)，字段含时间戳、teams、11维 1X2、Poisson 1X2、strict_json
- `main.py` 预测路径已注入 `log_prediction(...)`
- `reconcile.py`: 拉 the-odds-api `/scores`，回填实际比分 → 重写本文档 `RECONCILE` 区段
- 限制: `/scores` 只支持 daysFrom ≤ 3，超过 3 天前的赛事需手工回填或换源

## D2 交付：体彩赔率 + 反常预警

用户判断: "马会和竞彩中某个赔率比主流公司还要高 → 该结果基本不太可能打出来"。

- 探测结论:
  - HKJC API 全 RBAC 403, 需 cookie (本项目不接)
  - `webapi.sporttery.cn` JSON 直返, 无 cookie 无 key, **可用**
- `sporttery_odds.py`: 抓中国体彩官方 1X2/让球/比分/总进球, TTL 30 分钟, 含 48 队中文→英文 key 映射
- `odds_anomaly.py`: 体彩 vs 主流 25 家均价对比, 阈值 0.20 → 触发"体彩不看好该项"预警
- 注入位置:
  - `score_analyzer.comprehensive_score` → `result["anomaly"]`
  - `prediction_contract.to_strict_json` → `sportteryAnomaly`
- 实测: 苏格兰 vs 摩洛哥 (主流 5.32 vs 体彩 5.55) 触发"体彩不看好苏格兰主胜"
- 关键: anomaly 仅作为辅助信号展示, **不修改主路 1X2 概率**, 维持 A 路线不过拟合的承诺

## 24 场样本回测真相 (核实再说)

| 方案 | 命中 | 准确率 |
|------|------|--------|
| FIFA 排名 baseline | 13/24 | 54.2% |
| 庄家赔率 baseline | 14/24 | 58.3% |
| 11 维度模型 (本工具主路) | 12/24 | **50.0%** |
| Poisson 单跑 | 13/24 | 54.2% |

旧版 README 中"20/24 = 83.3%" 是 `_calibrate_wdl_2026` 4 条 if 阈值在样本上反推出来的 **过拟合产物**, 已撤回. 现在以诚实数字呈现, 后续靠真实未结束赛事的 reconcile 表逐场积累。

<!-- RECONCILE_BEGIN -->
## 真实跨场累计准确率 (每场预测后自动记录, 赛后 reconcile)

本报告区由 `python reconcile.py` 生成, 最后一次更新: 2026-06-19 18:34

- 已预测场次: **0**
- 已出结果场次: **0**

| 预测路线       | 命中 (1X2)              | 命中 (准确比分)         |
|--------------|------------------------|--------------------------|
| 11 维度模型     | 0/0 (n/a) | 0/0 (n/a) |
| Poisson 赔率 | 0/0 (n/a) | 0/0 (n/a) |

说明: 该表只统计那些 *预测时拿到了真实赔率* 的场次 — 主要是未开赛赛事。
已结束赛事依靠静态估计赔率，不计入本表。
<!-- RECONCILE_END -->

