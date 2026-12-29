# ITER-20261229-10 领域审校报告（历史复盘 L2）

- 迭代：`ITER-20261229-10-history-review-l2`（分支 `iter/ITER-20261229-10-history-review-l2`，HEAD `6ee2dcf`，基于 main `6ee2dcf`；交付物为当前工作区改动 + 新增文件）
- 需求：`REQ-20261229-10-history-review-l2` v1.2 冻结（3,226 行 / 260,542 字节 / sha256 `b39b4feb1725f96daeec63d58bd329a856442e9817c1caeaa23f41adf8c9a425`；本人独立复算一致）
- 审校角色：领域审校 `domain-review-iter10`（未参与本迭代需求、实现或 QA，仅写本文件）
- 审校日期：2026-12-29
- 审校方式：只读核对 + 独立探针（探针脚本与临时数据仅写 `/tmp/dr10/`；未改仓库其他文件，未做任何 Git 写操作；未读取仓库外真实行情或真实交割单；全部探针使用 2030 年合成数据或仓库内合成 fixtures）

## 1. 审校依据与交付物指纹

- 依据：REQ v1.2 §2 硬约束、§4 数据契约、§5 冻结 AC1–AC9、§6.3 审校格式；`docs/development-plan.md` v0.5 §2（L2 信息级别）、§5 阶段四 Iteration 10、§10（L2 风险行）；`docs/iterations/ITER-20261229-10-history-review-l2.md`。
- 本人独立计算交付物 sha256（前 16 位）与行数，与 QA 测试报告 §5 记录逐一一致：
  - `src/premise_distill/review/ohlcv.py` `8878a1bb583779e2`（305 行）；`src/premise_distill/review/history_review.py` `225e14211d275497`（2,692 行）；`src/premise_distill/review/__init__.py` `d2c4761690b32fe6`（52 行）。
  - `templates/history-review-l2.md` `e6fd30b3aad81945`（84 行；25 个不同占位符、26 处出现，`disclaimer` 2 次；11 个 `##` + 7 个 `###`，与 REQ §4.5 按序一致）。
  - `examples/reports/history-review-l2-sample.md` `ec3698f3c45e7df4`（233 行）；`tests/test_history_review_l2.py` `d6abfbfc7301052f`（2,167 行）；`tests/test_history_review.py` `70350c965b8b52d8`（`git diff main` 仅 3 处断言替换：2×`l2_not_supported`→`bad_ohlcv`、1×`--ohlcv` 断言，无其它改动）。
  - fixtures：`ohlcv_nq_synthetic.csv` `67deafa44d2e2f4d`（82 行）、`ohlcv_es_synthetic.csv` `a66297cb756e05dd`（62 行）、`ohlcv_mnq_synthetic.csv` `56ddfab1b52c07d6`（33 行），均纯 ASCII、2030 年、表头/时间戳格式与 §4.6 一致。
  - `docs/usage/history-review.md` `aed379672c555fd3`（392 行）；`evals/results/v0.1.0.json` `047304a3ca156180`（与 main 深度差异仅 `suites.compliance.metrics.files_scanned` 138→145）；`docs/evals/eval-report-v0.1.md` 3 处 `files_scanned` 均为 145、无 138 残留。
  - L0 冻结：`templates/history-review.md` sha256 `a32476c8…`（58 行）、`examples/reports/history-review-sample.md` sha256 `8ed907f2…`（158 行）、`review_history(SEED)` 规范 JSON sha256 `1e4587b9…` 均与 REQ §4.2 钉死值一致。

## 2. L2 信息级别与领域准确性（符合）

- 种子 L2 报告：21 键（L0 20 键同序 + 末尾 `market_data`）、`info_level="L2"`、`market_data_read=true`；`ohlcv_interface` 6 键 `supported=true`/`version="v0.2"`/`no_lookahead_required=true`/`notice=OHLCV_NOTICE_L2`；`info_level_notice`/`market_data_notice`/`ohlcv_interface.notice`/`not_rule_citation` 与 REQ 冻结文本逐字符相等（从 REQ 正则提取冻结常量独立比对）。
- `market_data` 9 键（`enabled`/`source`/`label`/`no_lookahead`/`as_of_rule`/`summary`/`coverage`/`limitations`/`features`）：`enabled=true`、`source="csv"`、`label="engineering_implementation"`、`no_lookahead=true`、`as_of_rule` 与 `LIMITATIONS`（12 条，顺序与文字）逐字符等于 REQ 冻结值；第 2 条覆盖 HTF/DOL/流动性清扫/位移/IFVG/CISD/SMT/HTF PDA/盘前情景，第 8 条覆盖滑点，第 3 条说明 inclusive 近似上界 / interior 严格下界，第 6 条写明不按盈亏或行情特征倒推、不输出 A+/A-/B 档位或交易指令，第 12 条含「不构成投资建议」。
- 主观项：`docs/usage/history-review.md` §L2 边界明确「位移是否强、快、连续、是否流畅等」仍 `needs_human_judgment` / 素材未覆盖；报告以 limitations 第 2 条「语料口径仍需人工判断或素材未覆盖，本报告不自动判定」表达，未见以行情特征自动判定主观项。
- `rule_comparison` 5 条全部 `unknown`/`unverifiable`（`pass=0`/`fail=0`），L2 不重分类；`market_data` 规范 JSON 中无 `rule_id`/`quote`/`citations`/`source_id`/`locator` 键，无文件路径、无 `.csv` 字样；行情特征仅为事实证据，未冒充规则判定或小新神原文引用。
- L2 样例/模板/测试/文档未出现档位输出、方向判断或交易指令；「A+/A-/B 档位」仅出现在「不输出…」的边界声明中。

## 3. 防未来函数（符合）

- 代码路径：`history_review.py` L1549–L1555（trade）`as_of=exit_time`，调用 `adapter.get_bars(symbol, floor_min(entry_time), as_of, as_of=as_of)` 后一律 `visible_bars(raw_bars, as_of)` 再按 `ts >= start` 过滤；L1556–L1565（open_position）以 `end=as_of="9999-12-31T23:59:59Z"` 调用，取 `[floor_min(entry_time), 数据末]` 最后一根为 derived `as_of`，随后同样 `visible_bars(raw_bars, as_of)`，入场前 bar 不计入；`visible_bars` 为闭区间 `timestamp <= as_of`（L1269）。`coverage` 仅由过滤后的 inclusive bars 计算。
- 独立截断探针（`/tmp/dr10/probe2.py`，1 笔 NQ LONG，entry `2030-05-01T14:30:30Z`、exit `14:35:45Z` 非 00 秒）：4 种 CSV 变体——① 完整（含 14:29 入场前 high 999/low 1 与 14:36/14:40 未来 high 9999/8888、low 0.5/0.25）；② 仅窗口 14:30–14:35；③ 未来 bar 篡改为 50.0001/49.9999 并追加 15:59 bar；④ 删除未来 bar——四次 `market_data` 规范 JSON 完全一致；inclusive `min_low=97.0`/`max_high=104.0` 不受未来 bar 影响，`first_bar=2030-05-01T14:30:00Z`（入场前 bar 未进入）。
- leaky adapter 探针：忽略 `start`/`end`/`as_of` 全量返回（含入场前与未来极端 bar、`source="csv"`）的适配器与正常 `CsvOHLCVAdapter` 的 `market_data` 规范 JSON 逐字节相等；无 `source` 属性适配器 → `market_data.source="adapter"`。
- 录制适配器探针：trade 恰 1 次调用，参数恰为 `(symbol, floor_min(entry_time), exit_time)` 且 `as_of=exit_time`；open_position 恰 1 次调用，`(symbol, floor_min(entry_time), "9999-12-31T23:59:59Z")` 且 `as_of` 同值；`root_unknown`/`root_not_configured` 调用 0 次。
- 不变量：`coverage.data_end=2030-05-01T14:35:00Z <= feature.as_of=14:35:45Z`；`window.last_bar <= as_of`；全部 `fill_bar_checks[].bar_timestamp <= as_of`。

## 4. 行情特征口径（符合；独立手算与实现逐项一致）

- 窗口：bar 时间戳=bar 起始分钟；`floor_min` 将秒置 00（L1281–L1283），非 00 秒 entry/exit 正确落到同分钟起始；`minutes_span = floor_min(as_of) − floor_min(entry_time) 整分钟数 + 1`，`missing_minutes = minutes_span − bars`。
- 独立手算 vs 实现（`/tmp/dr10/probe2.py`，65 项断言全 PASS）：
  - T1 LONG NQ（entry 100.0）：inclusive 6 bars（14:30–14:35）`min_low=97.0`/`max_high=104.0`，`mfe=4.0` 点、`mae=3.0` 点，×20 → `80.00`/`60.00` 美元；interior 4 bars（14:31–14:34，严格不含入场/出场分钟 bar）`min_low=97.0`/`max_high=103.0`，`mfe=3.0`、`mae=3.0`，×20 → `60.00`/`60.00` 美元；与实现逐项相等。
  - T2 SHORT ES（entry 5000.0）：inclusive 6 bars `min_low=4980`/`max_high=5010`，`mfe=20.0`、`mae=10.0`，×50 → `1000.00`/`500.00`；interior 4 bars `min_low=5001`/`max_high=5010`，`mfe=5000−5001=−1.0` 点（`−50.00` 美元，不钳制）、`mae=10.0`（`500.00` 美元）；与实现逐项相等。
  - 舍入边界 T4（NQ LONG，entry 100.0）：inclusive `max_high=100.00025` → `mfe_points=0.0003`、未舍入 0.00025×20=0.005 → `mfe_usd=0.01`；interior `max_high=100.00015` → `0.0002` 点、0.003 → `0.00` 美元；证明 `Decimal(str(x))` 运算、先乘乘数后按 ROUND_HALF_UP 舍入（未先舍入点位再乘）。
  - 缺口/平 bar/越界 T3（MNQ）：缺 14:02 分钟 → `bars=4`/`minutes_span=5`/`missing_minutes=1`；缺口分钟 fill `bar_found=false` 且 `bar_low`/`bar_high`/`in_range`/`bar_range_position` 四字段 null；平 bar（low=high=100.0）`bar_range_position=null`，price=100.0 时 `in_range=true`、100.5 时 `in_range=false`；越界 fill 102.0 → `bar_range_position=2.0`、98.0 → `−0.5` 均不钳制；fill 顺序保持。
  - 乘数：NQ 20.0、ES 50.0、MNQ 2.0、MES 5.0（MES 探针 MFE/MAE 均 5.00 美元）；`adapter.multipliers` 覆盖（MES→7.5）生效（7.50 美元）。
  - `no_data` 三原因：`root_unknown`（root/multiplier null、`as_of=exit_time`、适配器 0 调用、`window` 全 null/0、`excursion` 两窗口 `bars=0` 且 6 项 null、`fill_bar_checks` 全 `bar_found=false` 四字段 null、`coverage=[]`）；`root_not_configured`（root=ES、multiplier=50.0、0 调用、`as_of=exit_time`、coverage `data_start`/`data_end=null`、`bars_used=0`、`no_data=1`）；`no_bars`（调用恰 1 次、trade `as_of=exit_time`；open_position `as_of=null`）。
  - 未平仓：`feature_id=position_id=OPEN-001/OPEN-002`、`kind="open_position"`、`trade_id=null`、`exit_time=null`、`as_of` 为最后一根可见 bar（14:02:00Z）；inclusive 含入场 bar 3 根（入场前 150/50 极端 bar 不计入）；interior 2 根（14:01、14:02，不含入场 bar、保留末根）；SHORT interior 手算 `mfe=2.0`/`mae=3.0` 一致。
- 键集合/键序：`features[]` 19、`window` 5、`fill_bar_checks[]` 10、`excursion` 2+7/7 与 REQ §4.4 完全一致；`fill_bar_checks` 的 `bar_timestamp=floor_min(fill.time)`。

## 5. 不倒推、不假精确（符合）

- 同输入 L2 与 L0：`schema_version`/`report_type`/`disclaimer`/`period`/`summary`/`timeline`/`rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`review_questions`/`next_checklist`/`unverifiable`/`trades`/`open_positions` 规范 JSON 逐字节相等（种子报告与自建探针账本均验证）。
- 盈亏翻转探针：仅把 `pnl_usd` 由 40.0 改为 −99999.0（`r_multiple` 2.0→−500.0）→ `market_data` 规范 JSON 完全不变；`did_right`/`did_wrong`/`to_confirm`/`rule_comparison`/`unverifiable`/`review_questions`/`next_checklist` 与翻转前一致；`timeline`/`summary` 随账本字段变化，但 L2 与同输入 L0 仍逐字节相等。
- 缺止损 + 极端有利行情探针：T5（`stop_price=null`、`r_multiple=null`、11 根 high=200 的合成 bar，inclusive `mfe=100.0` 点 / `2000.00` 美元）→ `did_wrong` 与 L0 相同（「缺少初始止损价…不得反推止损或 R」）、`did_right` 相同、`rule_comparison` 全 `unknown`（`pass=0`/`fail=0`）；行情仅以 `engineering_implementation` 事实记录，不改变分类，不输出档位、方向判断或交易指令。
- 不假精确：MFE/MAE 明确标 inclusive 近似上界 / interior 严格下界，limitations 第 3 条写明两者都不是成交时点可实现的精确值；缺口不插值，`missing_minutes` 显式记录。

## 6. 样本 / 文档 / 数值一致（符合）

- L2 样例 233 行、以 `\n` 结尾、与 `render_history_markdown(review_history(SEED, ohlcv=CsvOHLCVAdapter({三 fixtures})))` 逐字节相等（sha256 `ec3698f3…`）；与 CLI `--out-md` 输出 `cmp` 一致；首屏 20 行含「信息级别/L2/已读取/不构成投资建议/engineering_implementation」；`SYN-0001..0006`、`REVIEW-1..5`、`Q1`、`Q8`、`§10.1`、`§10.2`、`—`、`inclusive`、`interior`、`mfe_points`、`mae_points`、`mfe_usd`、`mae_usd`、`in_range`、`bar_found`、`bar_range_position`、`missing_minutes`、`visible_bars`、`v0.2`、`防未来函数` 齐全；无 `2026-`、本机路径、语料 token。
- 锚点：`summary = 6/6/0/6/0/12/12/12`；`coverage` root `["ES","MNQ","NQ"]`（`bars_used` 62/33/82，`computed==features`，`no_data=0`）；6 特征全部 `computed`、`as_of==exit_time`、`label=engineering_implementation`；`missing_minutes=[1,0,0,0,0,0]`（≥1 成立）；12 条 fill 检查全部 `bar_found=true`/`in_range=true`。
- CLI 独立复跑：L2 摘要行精确为 `info_level=L2 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17 market_features=6 market_computed=6 market_no_data=0`；L0 摘要行不变；不给 `--out-md` 时 stdout==样例；2 月期间 `trades=4 market_features=4`；`--ohlcv` 坏格式（缺 `=`、空 PATH、空 ROOT、未知 ROOT、小写 root、重复 ROOT）与不存在文件均退出 2 且 stderr 含 `ERROR: bad_ohlcv:`；`--help` 含 `--ohlcv`/`ROOT=PATH`、不含 `--context`。
- `docs/usage/history-review.md` 392 行：7 个既有 `##` 按序保留、4 个新 `##` 齐全；26 个旧关键词 + 30 个新关键词 0 缺失；含 `l2_not_supported` 与「不再抛出」；无「未启用 OHLCV 行情层」；键名、乘数、公式、舍入、错误码、窗口、`as_of`、`no_lookahead`、`bar_found`/`in_range`/`missing_minutes` 口径与 REQ/实现一致；复现命令含 L2 样例生成、L2 CLI 示例与 hostile env 测试命令。

## 7. 体系边界（符合）

- 扫描 L2 交付物（`ohlcv.py`、`history_review.py`、L2 模板/样例、usage 文档、L2 测试）：未见 Keyshotvv / 温温 / AMT / Market Profile / CVD / VWAP / Footprint / POC / 独角兽 / CRT / AMD / 日经 / 黄金 / BTC 等外部体系术语；无通用 ICT 指标或阈值被当作判定来源。
- 规则与引用仍仅来自 `knowledge/rules/a-plus-rubric.json` 既有条目（rubric 与 `knowledge/` 对 main 无改动）；行情特征只作事实证据，`market_data` 不含引用语义。
- 测试与 fixtures 均为 2030 年合成数据；未发现真实行情行或真实交割单。

## 8. QA 证据复核（只读）

- REQ sha256 `b39b4feb…` 与 §5.1 提取的唯一 bash 检查块（2,661 行 / 138,730 字节 / sha256 `2e120f08…`，`bash -n` 通过）与 QA 测试计划/报告记录一致；本人从 REQ 独立重提取，未改一字。
- QA 首跑日志 `C1-C9-first.log`（27 行）与 `EXTRA-first.log`（194 行）与测试报告所述一致：AC1–AC8 PASS、AC9 首跑 FAIL errors=6（均为 QA 报告与两份审校报告未落盘/未进待提交集合的预期中间态）。
- 本人独立运行同一冻结检查块（`/tmp/dr10/req10_check.sh`，只写系统临时目录）：`AC1 PASS`、`AC2 PASS`、`AC3 PASS`、`AC4 PASS`、`AC5 PASS`、`AC6 PASS`、`AC7 PASS`、`AC8 PASS`；`AC9 FAIL errors=4`（仅缺本领域审校报告与合规审校报告及其待提交登记——本人报告尚未落盘时的预期中间态），与 QA 首跑结论吻合；检查块运行前后仓库内无新增/改动文件（`find -newermt` 确认）。
- 本人独立运行测试（hostile env `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）：`tests/test_history_review.py` + `tests/test_history_review_l2.py` 80 passed（50 + 30）、0 skipped、exit 0；未产生仓库内缓存文件。
- 交付物指纹（§1）与 QA 报告 §5 逐一一致；未发现 QA 报告/日志与独立复核不一致之处。

## 9. 非阻塞观察（建议，不影响本次通过）

- 非阻塞 N-1（措辞沿用）：L2 报告的 `rule_comparison`/`unverifiable`/`to_confirm` 文本仍含 L0 冻结的「未读取行情」字样（REQ §4.2 有意冻结以保证 L0 兼容），首屏 L2 声明与模板已写明「已读取行情」并沿用 L0 判定口径。领域上这些项（HTF/DOL/清扫/位移/IFVG/CISD/SMT/PDA/盘前/滑点）确不能由 1m 行情自动判定，但「未读取行情」字面与 L2 状态存在张力；建议后续版本在保持 L0 字节兼容前提下把 L2 措辞改为「记录层字段不含该信息；1m 行情特征不自动判定」。
- 非阻塞 N-2（CLI 错误 detail 降级）：以 `python3 -m premise_distill.review.history_review` 运行时，模块以 `__main__` 与 `premise_distill.review.history_review` 两份加载，`CsvOHLCVAdapter` 惰性导入后者抛出的 `HistoryReviewError` 不被 `__main__` 的 `except HistoryReviewError` 命中，被 `_call_adapter` 包装为「trade SYN-0001 适配器 get_bars 抛出异常 HistoryReviewError」，丢失「无法读取 CSV 行情文件」等原始 detail；退出码 2 与 `ERROR: bad_ohlcv:` 前缀仍符合冻结契约，库模式（import）下原样传播且 detail 完整（实测自定义 `custom-detail-xyz` 原样传播）。建议后续统一模块导入或在 `_call_adapter` 依据 `code` 属性识别。
- 非阻塞 N-3（非规范账本时间）：若以 dict 传入 `entry_time`/`exit_time` 非规范 UTC 的账本且使用自定义适配器（非 `CsvOHLCVAdapter`），`_minutes_between` 抛裸 `ValueError`（L0 `_validate_trade` 仅校验 str，属 L0 既有口径）；使用 `CsvOHLCVAdapter` 时干净返回 `bad_ohlcv`；非 00 秒但规范 UTC 的 entry/exit 正常。建议后续在 L2 入口校验或包装为 `bad_ledger_data`。

## 10. 审校结论

- 按 REQ v1.2 的 L2 领域审校要点逐项独立核验：L2 信息级别与领域准确性、防未来函数（`visible_bars`/`as_of` 截断、截断探针与 leaky 适配器探针）、行情特征口径（inclusive/interior、MFE/MAE 手算与舍入、乘数、`no_data`、缺口、成交核对）、不倒推、样本/文档一致、体系边界、QA 证据复核均符合；未发现阻塞缺陷。非阻塞建议 3 条（N-1…N-3）不影响本次通过。

最终结论：通过；驳回：0（阻塞项 0 条）
