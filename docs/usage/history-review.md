# 历史复盘（`history-review` v0.2：L0 记录层 + L2 本地 OHLCV 行情）使用说明

> 迭代：`ITER-20261229-06-history-review`（L0 记录层，需求 `REQ-20261229-06-history-review` v1.0）与 `ITER-20261229-10-history-review-l2`（L2 本地 OHLCV 行情，需求 `REQ-20261229-10-history-review-l2` v1.1）。本工具所有输出仅供学习研究，**不构成投资建议**，不承诺任何交易结果，不提供买卖指令；报告不输出 A+/A-/B 档位，不判断行情方向。
> 信息级别：`ohlcv=None` 时为 **L0** 记录层报告，**未读取行情**，只基于交割单记录层（L0）字段生成；`ohlcv=<适配器>` 时为 **L2** 报告，在 L0 基础上读取本地 OHLCV 行情并新增 `market_data` 工程实现行情特征（`label="engineering_implementation"`）。L2 的 `rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`unverifiable`、`review_questions`、`next_checklist`、`timeline`、`summary`、`period`、`trades`、`open_positions` 与同输入 L0 报告逐字节相同，**不按行情特征或盈亏倒推**。
> 复盘问题与规则对照只来自小新神 Premise Trading 规则库 `knowledge/rules/a-plus-rubric.json` 的既有规则（REVIEW-1..REVIEW-5）与既有引用；不采用其他体系的规则或术语；L2 行情特征是工程实现事实，不是规则引用。
> 样例报告：L0 `examples/reports/history-review-sample.md`（158 行，与 `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` 逐字节一致）；L2 `examples/reports/history-review-l2-sample.md`（由真实代码对 `evals/seed/synthetic_ledger.csv` 与 3 个 2030 年合成 OHLCV fixtures 生成，与 `render_history_markdown(review_history(..., ohlcv=CsvOHLCVAdapter(...)))` 逐字节一致）。

## 用法

本工具是**期间历史复盘**实现，包含两个信息级别：L0 记录层（`ohlcv=None`，既有行为，与 v0.1.0 逐字节一致）与 L2 本地 OHLCV 行情层（`ohlcv=<适配器>` 或 CLI `--ohlcv ROOT=PATH`）。读取与 `entry_review` 相同的交割单解析结果（`premise_distill.ledger.parse_ledger`），按 `entry_time` 闭区间过滤期间，输出确定性报告 dict 与 Markdown。只依赖 Python 标准库与 `premise_distill` 包内模块，不联网、不调用 LLM，除命令行显式给出的 `--out-json`/`--out-md` 外不写任何文件。

1. Python API（`premise_distill.review.history_review`，也可从 `premise_distill.review` 惰性转出）
   - `review_history(ledger_path_or_data, *, start=None, end=None, rubric_path=None, ohlcv=None, context=None) -> dict`：生成历史复盘报告 dict。
     - `ohlcv=None` → **L0** 记录层报告（20 个顶层键，`info_level="L0"`、`market_data_read=false`，无 `market_data`）。
     - `ohlcv` 为满足 `OHLCVAdapter` 协议且 `get_bars` 可调用的对象（如 `CsvOHLCVAdapter`）→ **L2** 报告（21 个顶层键 = L0 20 键同序 + 末尾 `market_data`，`info_level="L2"`、`market_data_read=true`）。
     - `ohlcv` 为其他任何非 `None` 值（`[]`、`{}`、`True`、`False`、`0`、`"csv"`、`object()` 等）→ `HistoryReviewError(code="bad_ohlcv")`。**`l2_not_supported` 不再抛出**（保留为历史/保留错误码，见下文）。
     - `context` 非 `None`（包括 `{}`）→ `HistoryReviewError(code="bad_context")`：v0.2 仍不开放 L1 用户上下文。
   - `render_history_markdown(report, template_path=None) -> str`：渲染 Markdown（以 `\n` 结尾）。`template_path is None` 且 `report["info_level"] == "L2"` 时自动使用 `templates/history-review-l2.md`；否则使用 `templates/history-review.md`；显式 `template_path` 始终优先。占位符白名单 25 个（17 个 L0 + 8 个 L2）；未知占位符、模板缺失、报告缺键、L2 报告缺 `market_data` 或子结构缺键/类型不符、非 L2 报告使用 L2 占位符模板 → `HistoryReviewError(code="template_error")`。
   - `visible_bars(bars, as_of) -> list[dict]`：防未来函数的纯函数，只保留 `timestamp <= as_of` 的 bars（闭区间，返回浅拷贝新列表，不修改输入）。
   - `OHLCVAdapter`：`typing.Protocol`（`@runtime_checkable`），冻结 `get_bars(self, symbol, start, end, *, as_of)` 签名（`as_of` 为 keyword-only）。
   - `CsvOHLCVAdapter(sources, *, symbol=None, multipliers=None)`：本地 CSV 行情适配器（`premise_distill.review.ohlcv`，也可 `from premise_distill.review import CsvOHLCVAdapter` 惰性导入）；`ROOT_SYMBOLS = ("NQ", "ES", "MNQ", "MES")`、`DEFAULT_MULTIPLIERS = {"MNQ": 2.0, "NQ": 20.0, "MES": 5.0, "ES": 50.0}`、`symbol_root(symbol)`。
   - `HistoryReviewError(code, detail)`：错误类型，`str(err)` 形如 `code: detail`；错误码 7 个：`bad_context`、`l2_not_supported`（历史/保留，**不再抛出**）、`bad_period`、`bad_ledger_data`、`bad_rubric`、`template_error`、`bad_ohlcv`。
   - 包导出：`from premise_distill.review import review_history, render_history_markdown, HistoryReviewError`（既有 6 个 `__all__` 名字与惰性导出行为不变）；`CsvOHLCVAdapter`、`OHLCVAdapter`、`visible_bars` 经 `__getattr__` 惰性导出。
2. 命令行：`python3 -m premise_distill.review.history_review --ledger PATH [--start ISO] [--end ISO] [--format auto|csv|xlsx] [--out-json PATH] [--out-md PATH] [--rubric PATH] [--template PATH] [--ohlcv ROOT=PATH ...]`。
   - `--ohlcv ROOT=PATH` 可重复（`action="append"`）；`ROOT` 必须恰为 `NQ`/`ES`/`MNQ`/`MES` 之一（大写精确）；值按第一个 `=` 切分；缺少 `=`、空 `ROOT`、空 `PATH`、未知 `ROOT`、重复 `ROOT` 一律 `HistoryReviewError(code="bad_ohlcv")`；`PATH` 相对当前工作目录解析；未给 `--ohlcv` 时不构造适配器、走 L0。`--help` 含 `--ohlcv` 与 `ROOT=PATH`，不含 `--context`。
   - 给出 `--out-md` 时把 Markdown 写入文件，stdout 只打印单行摘要：
     - L0：`info_level=L0 trades=<n> open_positions=<n> did_right=<n> did_wrong=<n> to_confirm=<n> rule_comparison=<n> review_questions=<n> unverifiable=<n> next_checklist=<n>`；
     - L2：在同一行末尾追加 `market_features=<m> market_computed=<c> market_no_data=<d>`（依次取自 `market_data.summary.features_total`/`computed`/`no_data`）。种子 + 3 个合成 fixtures 的 L2 冻结摘要行为 `info_level=L2 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17 market_features=6 market_computed=6 market_no_data=0`。
   - 未给出 `--out-md` 时把 Markdown 全文（L0 或 L2）打印到 stdout。
   - 成功退出码 0；`HistoryReviewError` 或 `LedgerError` 时 stderr 打印 `ERROR: <code>: <detail>` 并以退出码 2 结束；`--ohlcv` 格式错误或坏 CSV 打印 `ERROR: bad_ohlcv: ...`。
3. 期间过滤（`period`）：`start`/`end` 均为可选；过滤字段恒为 `entry_time`、闭区间（`inclusive=true`）。报告中的 `period` 对象全部必填：`start`、`end`、`filter_field`（恒 `entry_time`）、`inclusive`（恒 `true`）、`matched_trades`、`total_trades`、`matched_open_positions`、`total_open_positions`（种子值依次为 `null`、`null`、`"entry_time"`、`true`、`6`、`6`、`0`、`0`）。过滤后报告中的 `trades`/`open_positions`/`timeline`/`did_right`/`did_wrong`/`to_confirm`（每笔 trade 部分）以及 L2 的 `market_data.features`/`summary`/`coverage` 只基于过滤后的记录；`unverifiable`（9）、`review_questions`（8）、`next_checklist`（17）与过滤无关，恒为固定条数。
4. 信息级别：**L0**（记录层，`ohlcv=None`，`market_data_read=false`，`未读取行情`）与 **L2**（记录 + 本地 OHLCV 行情，`ohlcv=<适配器>`，`market_data_read=true`，`market_data` 9 键）。L1 用户上下文仍不开放（`context` 非 `None` → `bad_context`）。

## 输入

### 三种输入形式（与 `entry_review` 相同口径）

`ledger_path_or_data` 接受以下任一形式：

1. **文件路径**（`str` 或 `os.PathLike`，`.csv`/`.xlsx`）：内部调用 `premise_distill.ledger.parse_ledger` 解析；`fmt` 由扩展名自动判定（也可在 CLI 用 `--format auto|csv|xlsx` 指定）。
2. **`parse_ledger` 结果 dict**：须含 `trades` 数组；`open_positions` 缺省为 `[]`。
3. **trade dict 列表**：直接作为 `trades`，`open_positions=[]`。

Trade 字段与类型沿用 `parse_ledger` 输出 schema：`trade_id`、`symbol`、`root`、`side`（`LONG`/`SHORT`）、`entry_time`、`exit_time`（规范 UTC `YYYY-MM-DDTHH:MM:SSZ`）、`entry_price`、`exit_price`（4 位小数）、`quantity`（正整数）、`stop_price`（number 或 null）、`fees`（2 位小数）、`pnl_usd`（2 位小数）、`r_multiple`（4 位小数或 null）、`fills`（数组）、`flags`（字符串数组）。输入类型/结构不合法 → `HistoryReviewError(code="bad_ledger_data")`；文件/格式/内容错误由 `parse_ledger` 抛 `LedgerError` 并原样传播。本地交割单解析细节（列名别名、CSV/XLSX、fill/trade 模式、去重、FIFO、止损与 R 计算、flags 枚举）见 `docs/usage/entry-review.md`。

L2 下，期间过滤后命中的 `trade`/`open_position` 的 `fills` 还会做结构校验：`fills` 须为 list（trade 必填；open_position 缺省视为 `[]`，存在但非 list → `bad_ledger_data`）；每项须为 dict 且含 `fill_id`（`str` 或 `null`）、`action`（`str`）、`time`（规范 UTC 串）、`price`（数值，非 `bool`）；否则 `HistoryReviewError(code="bad_ledger_data")`。L0 不做这项额外校验，保持 v0.1.0 行为。

### 期间参数（`start` / `end`）

- `None` 或规范 UTC 时间串 `YYYY-MM-DDTHH:MM:SSZ`，且必须是真实日历时间；仅日期（如 `2030-02-01`）、无 `Z`、带小数秒或时区偏移、非字符串、非法日期、或 `start > end` → `HistoryReviewError(code="bad_period")`（`start == end` 允许）。
- 过滤按 `entry_time` 闭区间：`start` 非空要求 `entry_time >= start`，`end` 非空要求 `entry_time <= end`；`trades` 与 `open_positions` 均按各自 `entry_time` 过滤，过滤后保持 `parse_ledger` 原排序。

### 被拒绝的输入（显式报错，不静默忽略）

- `context`：v0.2 记录层不接受 L1 用户上下文；只要 `context is not None`（包括 `{}` 或含字段的 dict）即 `HistoryReviewError(code="bad_context")`。
- `ohlcv`：`None` 走 L0；只有满足 `OHLCVAdapter` 协议（`isinstance(ohlcv, OHLCVAdapter)` 且 `get_bars` 可调用）的对象走 L2；其余任何非 `None` 值（列表、dict、布尔值、数字、字符串等）→ `HistoryReviewError(code="bad_ohlcv")`。**`l2_not_supported` 不再抛出**（保留为历史/保留错误码）。
- 校验顺序（确定性）：① `context` → `bad_context`；② `ohlcv` 类型（非 None 且不是适配器）→ `bad_ohlcv`；③ 加载并校验 rubric（默认 `knowledge/rules/a-plus-rubric.json`，可传 `rubric_path`）→ `bad_rubric`；④ `start`/`end` → `bad_period`；⑤ 解析 ledger → `bad_ledger_data` 或 `LedgerError`（此步之前不调用适配器）；⑥ L2 适配器读取、bars 校验、fills 校验与特征组装 → 适配器/行情数据问题 `bad_ohlcv`、L2 才检查的 fills 结构问题 `bad_ledger_data`。多项同时非法时按上述顺序返回第一个错误。

## 报告结构

`review_history` 返回的 dict 顶层在 L0 时共 **20 个键**（全部必填）；L2 时为 **21 个键**（L0 20 键同序 + 末尾追加 `market_data`）。L2 相对同输入 L0 报告只改 5 个字段（`info_level`、`info_level_notice`、`market_data_read`、`market_data_notice`、`ohlcv_interface`）并新增 `market_data`，其余 15 个顶层字段（`schema_version`、`report_type`、`disclaimer`、`period`、`summary`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`next_checklist`、`unverifiable`、`trades`、`open_positions`）与同输入 L0 报告规范 JSON 逐字节相等。

| 键 | 说明 |
|---|---|
| `schema_version` | 恒 `"1.0"` |
| `report_type` | 恒 `"history-review"` |
| `info_level` | L0 恒 `"L0"`；L2 恒 `"L2"` |
| `info_level_notice` | L0 边界说明，含 `L0` 与 `未读取行情`；L2 为 L2 边界说明（说明读取本地 OHLCV 行情、行情特征标 `engineering_implementation`、不改变规则判定、经 `visible_bars(as_of)` 截断防未来函数） |
| `market_data_read` | L0 恒 `false`；L2 恒 `true` |
| `market_data_notice` | L0 行情声明，含 `未读取行情`；L2 声明「已读取本地 OHLCV 行情（L2）」，行情特征仅作事实证据（`engineering_implementation`），不判断入场质量或行情方向，不输出交易指令 |
| `disclaimer` | 免责声明，含 `仅供学习研究` 与 `不构成投资建议`（L0/L2 相同） |
| `period` | `start`、`end`、`filter_field`（恒 `entry_time`）、`inclusive`（恒 `true`）、`matched_trades`、`total_trades`、`matched_open_positions`、`total_open_positions` |
| `summary` | 18 键汇总（见下） |
| `timeline` | 时间线事件数组（11 键/条） |
| `rule_comparison` | 恰 5 条 REVIEW-1..5（rubric 顺序） |
| `did_right` | 记录层规范事实（做对） |
| `did_wrong` | 记录层缺陷（做错） |
| `to_confirm` | L0 无法验证 / 待确认项 |
| `review_questions` | 恰 8 条 Q1..Q8（《课本》§10.1 三问 / §10.2 最低要求） |
| `next_checklist` | 恰 17 条下次检查项 |
| `unverifiable` | 恰 9 条固定无法验证项 |
| `ohlcv_interface` | 6 键：`supported`（L0 `false` / L2 `true`）、`version`（`"v0.2"`）、`no_lookahead_required`（`true`）、`adapter_protocol`、`visible_bars_function`、`notice`（L0 保留 v0.1.0 历史说明文本；L2 为 L2 已启用说明） |
| `trades` | 期间过滤后的 trade 列表 |
| `open_positions` | 期间过滤后的未平仓持仓列表 |
| `market_data` | **仅 L2**（第 21 键）：9 键行情覆盖、摘要、限制与特征（详见《L2 行情特征口径》） |

`summary` 共 18 键：`trades`、`open_positions`、`timeline_events`、`rule_comparison`、`pass`、`fail`、`unknown`、`na`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`unverifiable`、`next_checklist`、`r_defined`、`r_undefined`、`fees_usd`、`net_pnl_usd`。L0 下 `rule_comparison=5`、`pass=0`、`fail=0`、`unknown=5`、`na=0`、`review_questions=8`、`unverifiable=9`、`next_checklist=17` 恒定；L2 下 `summary` 与同输入 L0 完全相同（行情计数另见 `market_data.summary`）。`summary` 计数与各数组长度一致，`r_defined + r_undefined = trades`。

### 时间线 `timeline`

- 每笔期间内 trade 生成 2 条事件：`entry`（`price=entry_price`，`pnl_usd`/`r_multiple` 为 null，`note="入场（记录层加权均价）"`）与 `exit`（`price=exit_price`，带该 trade 的 `pnl_usd` 与 `r_multiple`，`note="出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R）"`）；每个期间内 open_position 生成 1 条 `open_position` 事件（`trade_id=null`，未实现盈亏不计入）。
- 每条事件 11 键：`time`、`event_type`、`trade_id`、`symbol`、`side`、`price`、`quantity`、`stop_price`、`pnl_usd`、`r_multiple`、`note`。按 `(time, event_type_rank, trade_id or "", symbol)` 升序（`entry`=0、`exit`=1、`open_position`=2）；无事件为 `[]`。种子 6 笔 → 12 条事件；Markdown 表格中 null 渲染为 `—`。

### 规则对照 `rule_comparison`

- 恰 5 条，`rule_id` 顺序同 rubric：`REVIEW-1`、`REVIEW-2`、`REVIEW-3`、`REVIEW-4`、`REVIEW-5`。每条 11 键：`rule_id`、`category`、`rule_strength`、`decision_eligible`、`claim`、`status`、`evidence_level`、`evidence`、`citations`、`required_evidence`、`needs`。
- 元数据（`category`/`rule_strength`/`decision_eligible`/`claim`/`required_evidence`）与 rubric 对应规则逐字一致。L0 与 L2 下 5 条全部 `status="unknown"`、`evidence_level="unverifiable"`，不出现 `pass`/`fail`/`na`；`needs` 恒为 `"需补充：" + required_evidence`；`evidence` 均含 `未读取行情` 与 `无法验证`（或 `不用于判定`）。L2 报告沿用 L0 冻结文本（这是刻意保留的 L0 兼容语义；L2 是否读取行情以 `market_data_read`、`market_data_notice` 与 `market_data` 为准）。
- `REVIEW-2` 在规则库中 `status=unverified`、`decision_eligible=false`：报告明确标「不用于判定」，`status` 保持 `unknown`，仅作为 `review_questions` Q1–Q3 的问题结构引用；`REVIEW-4` 的 `evidence` 指向《课本》§10.2；`REVIEW-1`/`REVIEW-3`/`REVIEW-5` 的 `evidence` 指向每日复盘五步、基于价格实际反应、过程与结果分开（不得以盈亏倒推）。
- 引用为 rubric 该规则既有 `citations` 的前 2 条（四字段 `source_id`/`file`/`locator`/`quote` 完全相等子集，不新增、不改写）；L2 报告中的引用与同输入 L0 完全相同。

### 做对 / 做错 / 待确认（`did_right` / `did_wrong` / `to_confirm`）

- 判定**只依据记录层字段**（`stop_price`、`r_multiple` 是否为 null、`flags`、`open_positions` 是否存在），**不以盈亏倒推**：不读取 `pnl_usd` 的符号或大小，不读取 `r_multiple` 的正负；盈利单不等于做对、亏损单不等于做错。同一记录结构的盈利版本与亏损版本，三类集合逐字节相同。L2 的行情特征（MFE/MAE、`fill_bar_checks`、`no_data` 等）不参与上述判定，不改变任何字段。
- `did_right` / `did_wrong` 项 7 键：`item`、`trade_id`、`rule_id`（恒 null）、`evidence`（说明记录层依据，不含盈亏数值）、`evidence_level`（`recorded` 或 `computed`）、`citations`（恒 `[]`）、`rule_note`（恒 `"记录层事实（非规则判定）"`）。
  - 做对（R1）：`stop_price` 非 null、`r_multiple` 非 null 且 `flags` 不含 `stop_invalid`、`r_mismatch` → `trade {trade_id}：已记录初始止损价，R 倍数可由代码按入场价与止损价计算（不采用记录 R，不反推）`（`computed`）。
  - 做错（W1–W6）：缺少止损价（W1，`recorded`）；`stop_invalid` 止损未位于风险侧（W2，`computed`）；`r_mismatch` 记录 R 与代码计算不一致（W3，`computed`）；`r_unverifiable` 记录含 R 但缺止损无法验证（W4，`computed`）；`pnl_mismatch` 记录盈亏与代码计算不一致（W5，`computed`）；`stop_conflict` 同周期多次入场止损不一致（W6，`recorded`）。同一 trade 可同时命中 `did_right` 与多条 `did_wrong`。
- `to_confirm` 项 9 键：`item`、`trade_id`、`rule_id`、`rule_note`、`evidence`、`evidence_level`（`unverifiable` 或 `recorded`）、`citations`、`needs`、`required_evidence`。固定顺序：第 1–9 项与 `unverifiable[0..8]` 逐项对齐（`rule_id=null`）；第 10–12 项依次为 `REVIEW-1`、`REVIEW-3`、`REVIEW-4`；第 13 项起每笔期间内 trade 一项 `REVIEW-5`（`trade {trade_id}：是否系统内交易、是否按规则执行、过程与结果是否分开评价`）；末段每个 open_position 一项（`evidence_level="recorded"`）。种子 6 笔 → 18 条 = 9 + 3 + 6；空期间 → 12 条。

### 复盘问题 `review_questions`（《课本》§10.1 三问 / §10.2 最低要求）

- 恰 8 条，`question_id` 依次 `Q1`..`Q8`；每条 8 键：`question_id`、`section`、`question`、`source_rule_ids`、`citations`、`status`（恒 `"to_confirm"`）、`evidence_level`（恒 `"unverifiable"`）、`needs`（非空且含 `补充`）。
- `Q1`–`Q3`：`section="§10.1"`（周复盘三问：上周的高周期前提是什么？哪些交易是系统内/系统外？下周的三种情景是什么？），`source_rule_ids=["REVIEW-2"]`，引用对应规则库 REVIEW-2 的 `XS-BOOK-10` §10.1 L15/L16/L17 既有引用。
- `Q4`–`Q8`：`section="§10.2"`（大周期分析/偏见如何建立、如何运用到小周期、为什么在这个位置入场、止损理由与问题出在哪里、持仓过程中的情绪与管理改进），`source_rule_ids=["REVIEW-4"]`，引用对应规则库 REVIEW-4 的既有引用（`XS-V14` 与 `XS-BOOK-10` §10.2 L63/L65）。
- 引用全部为 rubric 既有引用的四字段完全相等子集，不新增、不改写、不编造 locator；报告只为这些题目输出问题、引用与 `needs`（需要用户补充/对照什么），**不生成任何「答案」**。

### 无法验证项 `unverifiable` 与下次检查表 `next_checklist`

- `unverifiable` 固定 9 项，每项 3 键 `{item, reason, required_evidence}`，与 `entry_review` 的 L0 清单一致（见下节）。`reason` 统一为「交割单未记录该信息，且未读取行情，无法验证。」L2 下该清单与 L0 逐字节相同（L2 只新增工程实现行情特征，不把这些项改为已验证）。
- `next_checklist` 固定 17 项，每项 4 键 `{item, rule_id, citation, why}`：第 1–9 项来自 `unverifiable[0..8]`（`rule_id=null`、`citation=null`、`why` 含 `非交易指令` 与 `仅供复盘`）；第 10–17 项来自 `review_questions` Q1..Q8（`item=question_id + "：" + question`，`rule_id` 为 `REVIEW-2`/`REVIEW-4`，`citation` 为该题冻结引用的第一条）。全部 `why` 均含 `非交易指令` 与 `仅供复盘`。

### Markdown 渲染（`render_history_markdown`）

- L0 模板 `templates/history-review.md` 固定 9 个二级章节：`## 期间概览`、`## 时间线`、`## 规则对照`、`## 做对 / 做错 / 待确认`（含 3 个三级标题：做对/做错/待确认）、`## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）`、`## 无法验证项`、`## 下次检查表`、`## OHLCV（v0.2 接口）`、`## 免责声明`。首屏（前 20 行）同时给出 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证项`。
- L2 模板 `templates/history-review-l2.md` 固定 11 个二级章节 + 7 个三级章节，按序为：`## 期间概览`、`## 行情覆盖与数据质量`、`## 行情特征（engineering_implementation）`（含 4 个三级小节：`### 区间极值 inclusive（含入场 bar 与出场 bar；MFE/MAE 近似上界）`、`### 区间极值 interior（不含入场 bar 与出场 bar；MFE/MAE 严格下界）`、`### 成交价与 1 分钟 bar 区间核对`、`### 行情特征边界与不可核项`）、`## 时间线`、`## 规则对照`、`## 做对 / 做错 / 待确认`（3 个三级标题）、`## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）`、`## 无法验证项`、`## 下次检查表`、`## OHLCV（v0.2 接口）`、`## 免责声明`。首屏（前 20 行）同时给出 `信息级别`、`L2`、`已读取`、`不构成投资建议`、`engineering_implementation`。
- 时间线为 11 列表格，null 渲染为 `—`（U+2014）；价格 4 位小数、`pnl_usd` 2 位小数、`r_multiple` 4 位小数；L2 行情表格中 `mfe_points`/`mae_points`/`bar_range_position` 等 4 位小数、`mfe_usd`/`mae_usd` 2 位小数、`multiplier` 4 位小数、`bar_found`/`in_range` 渲染 `true`/`false`（null 为 `—`）。同一输入两次运行 JSON 与 Markdown 逐字节一致，输出不含运行时间戳、本机路径或临时目录。

## L2 用法（本地 OHLCV 行情）

L2 在 L0 记录层字段之上读取**本地** OHLCV 1 分钟 bars，输出可核对的工程实现行情特征。L2 不联网、不调用 LLM、不复制任何真实行情；仓库内只用 2030 年虚构合成数据（种子 `evals/seed/synthetic_ledger.csv` 与 3 个合成 fixtures）。

### Python API 示例

```python
from premise_distill.review import review_history, render_history_markdown, CsvOHLCVAdapter

adapter = CsvOHLCVAdapter({
    "NQ": "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv",
    "ES": "tests/fixtures/synthetic/ohlcv_es_synthetic.csv",
    "MNQ": "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv",
})
report = review_history("evals/seed/synthetic_ledger.csv", ohlcv=adapter)
markdown = render_history_markdown(report)  # info_level == "L2" → 自动选 templates/history-review-l2.md
assert report["info_level"] == "L2" and report["market_data_read"] is True
```

- 单文件形式：`CsvOHLCVAdapter("tests/fixtures/synthetic/ohlcv_nq_synthetic.csv", symbol="NQZ30")` 等价于 `CsvOHLCVAdapter({"NQ": "..."})`。
- 也可注入任意满足 `OHLCVAdapter` 协议的自定义适配器（实现 `get_bars(self, symbol, start, end, *, as_of)`）；`market_data.source` 取 `"csv"`（适配器 `source == "csv"`）否则 `"adapter"`。
- `ohlcv` 传 `[]`、dict、`True`、`False`、`0`、`"csv"`、`object()` 等非适配器值 → `HistoryReviewError(code="bad_ohlcv")`，**不再抛出** `l2_not_supported`。

### CLI 示例

```bash
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --ohlcv NQ=tests/fixtures/synthetic/ohlcv_nq_synthetic.csv \
  --ohlcv ES=tests/fixtures/synthetic/ohlcv_es_synthetic.csv \
  --ohlcv MNQ=tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv \
  --out-md examples/reports/history-review-l2-sample.md
# stdout（单行摘要，种子输入）：
# info_level=L2 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17 market_features=6 market_computed=6 market_no_data=0
```

同一命令不带 `--out-md` 时，stdout 输出 L2 Markdown 全文；加 `--start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z` 时期间内 4 笔交易（SYN-0003..SYN-0006）对应 4 个行情特征，摘要行含 `trades=4` 与 `market_features=4 market_no_data=0`。`--ohlcv` 格式错误（`NQ`、`NQ=`、`=path`、`XYZ=path`、`nq=path`、重复 `NQ=...`）或路径不存在/CSV 非法 → 退出码 2，stderr 含 `ERROR: bad_ohlcv:`。

### L0 与 L2 差异（同输入对比）

| 维度 | L0（`ohlcv=None`） | L2（`ohlcv=<适配器>`） |
|---|---|---|
| 顶层键 | 20 个，无 `market_data` | 21 个 = L0 20 键同序 + `market_data` |
| `info_level` / `info_level_notice` | `"L0"` / L0 说明（含 `未读取行情`） | `"L2"` / L2 说明（已读取行情、`engineering_implementation`、`visible_bars(as_of)` 防未来函数） |
| `market_data_read` / `market_data_notice` | `false` / 未读取行情声明 | `true` / 已读取本地 OHLCV 行情声明 |
| `ohlcv_interface.supported` / `notice` | `false` / v0.1.0 历史说明 | `true` / L2 已启用说明（`OHLCV_NOTICE_L2`） |
| 默认 Markdown 模板 | `templates/history-review.md` | `templates/history-review-l2.md` |
| CLI stdout 摘要（带 `--out-md`） | `info_level=L0 ... next_checklist=17` | 同 L0 前缀 + `market_features=<m> market_computed=<c> market_no_data=<d>` |
| 记录层区块 | `period`/`summary`/`timeline`/`rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`review_questions`/`next_checklist`/`unverifiable`/`trades`/`open_positions` | 与同输入 L0 逐字节相同（不因行情特征改变状态或分类） |
| `market_data` | 无 | 9 键（见《L2 行情特征口径》） |

## L2 输入：OHLCV CSV 与 CsvOHLCVAdapter

### CSV 格式（`ts_event,open,high,low,close,volume`）

- 第一行为表头，标准库 `csv` 解析；表头单元格去两端空白并转小写后匹配。
- 时间戳列别名：`ts_event`、`timestamp`、`datetime`；表头必须恰含其中一个（含 0 个或多个 → `bad_ohlcv`）。
- 必需列：时间戳列 + `open`、`high`、`low`、`close`、`volume`；缺任一或任一必需列重复 → `bad_ohlcv`；列顺序任意；额外列允许并被忽略。
- 时间戳单元格去两端空白后必须匹配三种 UTC 格式之一：`YYYY-MM-DDTHH:MM:SSZ`、`YYYY-MM-DD HH:MM:SS+00:00`、`YYYY-MM-DDTHH:MM:SS+00:00`（即正则 `^(\d{4})-(\d{2})-(\d{2})(T| )(\d{2}):(\d{2}):(\d{2})(Z|\+00:00)$`，不允许「空格 + Z」）；必须是真实日历时间；**秒必须为 `00`**（1 分钟 bar 起始时间）；不允许小数秒、小写 `z`、`UTC` 后缀、其他时区偏移或无时区；归一化为规范 UTC `YYYY-MM-DDTHH:MM:SSZ`。
- 数值列去两端空白后须可被 `float()` 解析且有限（`nan`/`inf`/空串/非数字 → `bad_ohlcv`）；`open`/`high`/`low`/`close` 必须 `> 0`，`volume` 必须 `>= 0`（允许 0，允许非整数）；bar 一致性：`high >= max(open, close, low)` 且 `low <= min(open, close, high)`。
- 时间戳必须**严格递增**（重复或倒序 → `bad_ohlcv`）；表头之后每行都是数据行，列数须等于表头列数；中间空行、只有表头、空文件 → `bad_ohlcv`。
- **整文件校验**：无论查询窗口如何，文件中任意一行非法即 `bad_ohlcv`（不会只校验窗口内行）；错误 `detail` 含行号/字段等可定位信息，且不拼接本地绝对路径。
- UTF-8 解码，文件头 UTF-8 BOM（`\ufeff`）允许并忽略；换行接受 `\n` 与 `\r\n`。

合成格式示意（2030 年虚构占位值，非真实行情）：

```text
ts_event,open,high,low,close,volume
2030-01-15 14:30:00+00:00,100.00,100.75,99.75,100.50,10
2030-01-15 14:31:00+00:00,100.50,101.00,100.25,100.75,12
```

### `CsvOHLCVAdapter` 构造

`CsvOHLCVAdapter(sources, *, symbol=None, multipliers=None)`；构造只校验配置形状、**不读取文件**（文件存在性/可读性/内容合法性在 `get_bars` 时校验，抛 `bad_ohlcv`）。

- **单文件形式**：`sources` 为 `str` 或 `os.PathLike`（非空）且 `symbol` 为非空 `str`；`symbol_root(symbol)` 必须非 `None`；配置为 `{root: sources}`。`symbol` 缺失/空串/非 str/无法匹配 root → `bad_ohlcv`。
- **映射形式**：`sources` 为非空 `dict`，键必须恰为 `ROOT_SYMBOLS` 之一（`"NQ"`/`"ES"`/`"MNQ"`/`"MES"`，大写精确）；值为非空 `str` 或 `os.PathLike`；此时 `symbol` 必须为 `None`（同时给出 → `bad_ohlcv`）。其它类型（`None`、`int`、`list`、`set` 等）→ `bad_ohlcv`。
- `multipliers`：`None` 或 `dict`；键必须 ∈ `ROOT_SYMBOLS`（可含未配置 root）；值为 `int`/`float`（非 `bool`）、有限且 `> 0`；否则 `bad_ohlcv`。合并规则：在 `DEFAULT_MULTIPLIERS`（`MNQ` 2.0、`NQ` 20.0、`MES` 5.0、`ES` 50.0）上按 key 覆盖。
- 属性：类属性 `source == "csv"`；`roots` 为已配置 root 的升序 `tuple`；`multipliers` 为 4 个 root 全覆盖的 `dict`（float）。
- `symbol_root(symbol)`：`symbol` 非 `str` 或空串 → `None`；否则去空白转大写后按 `ROOT_SYMBOLS` **最长前缀**匹配（如 `MNQZ30` → `MNQ`、`MESZ30` → `MES`、`NQ.c.0` → `NQ`、`NQZ30` → `NQ`、`ESZ30` → `ES`、`XYZ30` → `None`）。

### `get_bars` 与 `visible_bars`

- `get_bars(self, symbol, start, end, *, as_of) -> list[dict]`（`as_of` 为 keyword-only）：参数校验（`symbol` 非空且 root 可匹配且已在构造时配置；`start`/`end`/`as_of` 均为规范 UTC 串且真实日历时间，**不要求**秒为 00；`start <= end`）失败 → `bad_ohlcv`。返回满足 `start <= timestamp <= end` 且 `timestamp <= as_of` 的 bars（升序），每项为 dict，键与顺序恰为 `["timestamp", "open", "high", "low", "close", "volume"]`（`timestamp` 为规范 UTC 串，其余为 float）；无匹配 → `[]`；每次调用返回新的 list 与新的 dict。所有错误统一 `HistoryReviewError(code="bad_ohlcv")`。
- `visible_bars(bars, as_of) -> list[dict]`：防未来函数的纯函数；`bars` 为 dict 列表，每项须含 `timestamp`（规范 UTC 串）；返回新列表（元素为浅拷贝），仅保留 `timestamp <= as_of` 的 bars（等号包含），保持输入顺序、不修改输入；空列表或 `as_of` 早于全部 bars → `[]`；非法参数 → `bad_ohlcv`。
- 自定义适配器：`review_history` 还会校验 `get_bars` 返回值——必须是 `list`，每项 dict 含 `timestamp`/`open`/`high`/`low`/`close`/`volume`（额外键忽略），`timestamp` 为规范 UTC 且秒为 00，OHLC 有限且 `> 0`，`volume >= 0`，`high >= max(open, close, low)`、`low <= min(open, close, high)`，时间戳严格递增；否则 `bad_ohlcv`。适配器返回的 `timestamp > as_of` 或 `< start` 的合法 bar 不报错，由 `visible_bars` 与窗口下界过滤（防未来函数）。
- CLI `--ohlcv ROOT=PATH`：每个值按第一个 `=` 切分为 `ROOT` 与 `PATH`；`ROOT` 必须恰为 `NQ`/`ES`/`MNQ`/`MES` 之一；`PATH` 非空且相对当前工作目录解析；重复 `ROOT` → `bad_ohlcv`；合法时构造 `CsvOHLCVAdapter({ROOT: PATH, ...})` 传入 `review_history`。

## L2 行情特征口径（engineering_implementation）

`market_data` 是 L2 报告第 21 个顶层键（9 键，顺序冻结）：`enabled`（恒 `true`）、`source`（`"csv"` 或 `"adapter"`，不写入任何路径）、`label`（恒 `"engineering_implementation"`）、`no_lookahead`（恒 `true`）、`as_of_rule`（冻结的 `as_of` 规则文本）、`summary`（8 键）、`coverage`（数组）、`limitations`（12 条，顺序冻结）、`features`（数组）。每个特征带 `label="engineering_implementation"` 与冻结的 `not_rule_citation` 文本（「工程实现特征：不是规则判定，不是小新神原文引用，不改变 rule_comparison / did_right / did_wrong / to_confirm 状态。」）；`market_data` 内不出现 `citations`/`source_id`/`rule_id`/`quote` 等引用字段。

### 摘要与覆盖

- `summary`（8 键）：`features_total`、`computed`（`status=="computed"` 数）、`no_data`（`status=="no_data"` 数）、`trades`（`kind=="trade"` 数）、`open_positions`（`kind=="open_position"` 数）、`fill_checks_total`（所有特征 `fill_bar_checks` 条数之和）、`fill_checks_bar_found`（`bar_found is True` 条数）、`fill_checks_in_range`（`in_range is True` 条数）。
- `coverage`：对 `features` 中出现过的每个非 null root 恰一条，按 `root` 字典序升序（`root is None` 不产生覆盖项；无特征 → `[]`）。每项 8 键：`root`、`symbols`（distinct symbol 升序列表）、`data_start`/`data_end`（该 root 下所有 `computed` 特征的 inclusive 窗口 bars 的最小/最大 timestamp；无 → `null`）、`bars_used`（这些窗口 bars 的 timestamp 去重并集大小；无 → 0）、`features`、`computed`、`no_data`。`coverage` 只基于经 `visible_bars` 后的可见 bars。
- `features` 顺序：先 `report["trades"]` 原顺序（`kind="trade"`），再 `report["open_positions"]` 原顺序（`kind="open_position"`）；数量等于 `summary.trades + summary.open_positions`。每特征 19 键：`feature_id`（trade → `trade_id`；open_position → `OPEN-001` 起的三位序号）、`kind`、`trade_id`（open_position 为 `null`）、`position_id`（trade 为 `null`）、`symbol`、`root`（`symbol_root` 结果或 `null`）、`side`、`status`（`computed` / `no_data`）、`no_data_reason`（`computed` → `null`；`no_data` → `root_unknown` / `root_not_configured` / `no_bars`）、`as_of`、`entry_time`、`entry_price`、`exit_time`（open_position 为 `null`）、`multiplier`（root 已知时取适配器 `multipliers` 覆盖值或 `DEFAULT_MULTIPLIERS[root]`；root 为 `null` 时为 `null`；非有限正数 → `bad_ohlcv`）、`label`、`not_rule_citation`、`window`、`fill_bar_checks`、`excursion`。

### 窗口与 `as_of`（防未来函数）

- 记 `floor_min(ts)` = 把规范 UTC 时间串的秒置 `00` 后的同分钟时间串（如 `2030-01-15T14:30:45Z` → `2030-01-15T14:30:00Z`）。
- **trade**：`as_of` 恒为 `exit_time`（即使 `no_data`）；调用适配器 `get_bars(symbol, start, end, as_of=as_of)`，其中 `start = floor_min(entry_time)`、`end = as_of`（每特征恰 1 次调用，`symbol`/`start`/`end` 位置参数，`as_of` 关键字参数）；返回 bars 一律经 `visible_bars(bars, as_of)` 截断；窗口 bars = 可见 bars 中 `floor_min(entry_time) <= ts` 的 bars。
- **open_position**：先以 `start = floor_min(entry_time)`、`end = as_of = "9999-12-31T23:59:59Z"` 调用适配器（恰 1 次）；若返回 bars 非空，取最后一根（最大 timestamp）为 `derived_as_of`，`as_of = derived_as_of`；随后经 `visible_bars(bars, as_of)`；窗口 bars = `floor_min(entry_time) <= ts` 的可见 bars。若返回为空 → `status="no_data"`、`no_data_reason="no_bars"`、`as_of=null`。
- 未调用适配器的情况：`root is None` → `no_data_reason="root_unknown"`（`multiplier=null`，`as_of` 对 trade 仍为 `exit_time`）；适配器暴露 `roots` 属性且 root 不在其中 → `no_data_reason="root_not_configured"`；这两种情况调用 0 次，`fill_bar_checks` 仍按 fills 生成（全部 `bar_found=false`）。
- `no_lookahead=true`；`as_of` 之后的 bar 被 `visible_bars` 过滤而非报错——忽略 `as_of` 全量返回的适配器与正常适配器产生完全相同的 `market_data`。
- `window`（5 键，基于 inclusive 窗口 bars）：`first_bar`（最小 timestamp）、`last_bar`（最大 timestamp）、`bars`（`len(inclusive)`）、`minutes_span`（`floor_min(as_of) - floor_min(entry_time)` 的整分钟数 + 1；trade 取 `floor_min(exit_time)`）、`missing_minutes`（`minutes_span - bars`，不插值、不补 bar）。`no_data` 特征：`first_bar=null`、`last_bar=null`、`bars=0`、`minutes_span=null`、`missing_minutes=null`。

### 成交价与 1 分钟 bar 区间核对 `fill_bar_checks`

- 对 trade 遍历 `trade["fills"]`、对 open_position 遍历 `open_position.get("fills", [])`，保持原顺序；每条 10 键：`fill_id`、`action`、`time`、`price`、`bar_timestamp`（`floor_min(fill["time"])`）、`bar_found`、`bar_low`、`bar_high`、`in_range`、`bar_range_position`。
- `bar_found`：该特征 inclusive 窗口 bars 中是否存在 `timestamp == bar_timestamp` 的 bar。找到 → `bar_low`/`bar_high` 为 float，`in_range = bar_low <= price <= bar_high`（闭区间）；`bar_range_position = (Decimal(str(price)) - Decimal(str(bar_low))) / (Decimal(str(bar_high)) - Decimal(str(bar_low)))`，商 `quantize(Decimal("0.0001"), ROUND_HALF_UP)` 后转 float；`bar_high == bar_low`（一字 bar）时 `bar_range_position = null`（不除零）；**不钳制**：越界时 `bar_range_position < 0` 或 `> 1` 原样保留。
- 未找到（含 `no_data` 特征、缺口分钟）→ `bar_found=false`、`bar_low=null`、`bar_high=null`、`in_range=null`、`bar_range_position=null`。`fill_bar_checks` 为空数组当且仅当该特征关联的 fills 为空。

### 区间极值 `excursion`（inclusive / interior 双口径 MFE/MAE）

- `excursion = {"inclusive": E, "interior": E}`，每个 `E` 7 键：`bars`、`min_low`、`max_high`、`mfe_points`、`mae_points`、`mfe_usd`、`mae_usd`。
- **inclusive 窗口**：`floor_min(entry_time) <= ts <= as_of` 的可见 bars（即 `window` 的 bars；trade 含入场分钟 bar 与出场分钟 bar 的整段；open_position 含入场分钟 bar 至最后一根 bar）——MFE/MAE 近似上界。
- **interior 窗口**：trade → `floor_min(entry_time) < ts < floor_min(as_of)`（不含入场分钟 bar 与出场分钟 bar）；open_position → `floor_min(entry_time) < ts <= as_of`（不含入场分钟 bar，保留最后一根 bar，因为未平仓没有出场 bar）——MFE/MAE 严格下界。
- `bars == 0` → `min_low`/`max_high`/`mfe_points`/`mae_points`/`mfe_usd`/`mae_usd` 全为 `null`；`no_data` 特征两窗口均 `bars=0` 且 6 项为 `null`。`bars >= 1`：`min_low = min(low)`、`max_high = max(high)`。
- 公式（LONG）：`MFE = max_high - entry_price`、`MAE = entry_price - min_low`；SHORT：`MFE = entry_price - min_low`、`MAE = max_high - entry_price`。**不在 0 处钳制**：有利方向为负时 `mfe_points` 可为负；不利方向为负时 `mae_points` 可为负。
- 舍入：一律先把每个操作数转 `Decimal(str(x))`（float 的十进制最短表示；**不得**先用 float 做减法再 `str()`）再运算；`mfe_points`/`mae_points` = 未舍入差值 `quantize(Decimal("0.0001"), ROUND_HALF_UP)` 后转 float；`mfe_usd`/`mae_usd` = 未舍入差值 × `Decimal(str(multiplier))` 再 `quantize(Decimal("0.01"), ROUND_HALF_UP)` 后转 float（不得先舍入点数再乘乘数）；`multiplier is None` 时为 `null`（`computed` 特征不会出现）。
- 乘数表：`MNQ=2.0`、`NQ=20.0`、`MES=5.0`、`ES=50.0`（可通过 `CsvOHLCVAdapter(..., multipliers=...)` 覆盖）。

### 边界与不倒推

- `market_data` 是工程实现事实证据，不是规则判定、不是小新神原文引用；不新增/改写 `knowledge/rules/a-plus-rubric.json`；`rule_comparison` 5 条仍 `unknown`/`unverifiable`（`pass=0`/`fail=0`），`did_right`/`did_wrong`/`to_confirm`/`unverifiable` 与同输入 L0 逐字节相同。
- 盈亏翻转（仅 `pnl_usd` 变号）不改变 `market_data` 与 `did_right`/`did_wrong`/`to_confirm`；缺止损交易即使行情特征显示有利区间，也只是 L2 工程特征，不改变 `did_wrong`。
- 缺 bar 记 `no_data` + 原因（`root_unknown`/`root_not_configured`/`no_bars`），不造数、不插值；缺口分钟计入 `missing_minutes`。

## L2 边界、限制与不可核项

- **不是规则来源**：行情特征只作工程实现事实证据（`engineering_implementation`），不是规则判定、不是小新神原文引用；`market_data` 不含引用字段；不引入其他体系或通用 ICT 的指标/阈值作为判定来源。
- **语料口径不可核项**：HTF 方向与偏见、DOL、流动性清扫、位移、IFVG/CISD、SMT、HTF PDA、盘前情景等仍需人工判断或素材未覆盖；`rule_comparison`、`to_confirm`、`unverifiable`（固定 9 项）沿用 L0 口径，不因读取行情而自动改为 `pass`/`fail` 或已验证。
- **主观项不自动判定**：语料未定义的阈值与主观项（如位移是否强、快、连续、是否流畅等）仍 `needs_human_judgment` / 素材未覆盖，不由行情特征替代。
- **不倒推、不输出档位/方向/指令**：不按盈亏或行情特征倒推 `did_right`/`did_wrong`/`to_confirm`；不自动打分、不加权总分、不输出 A+/A-/B 档位；不判断行情方向、不输出无依据的方向性描述或交易指令、不承诺收益。
- **数据边界**：数据缺口不计入可核项（`missing_minutes`，不插值、不补 bar；缺口分钟的成交 `bar_found=false`）；未复权连续合约可能在换月日产生跳空，影响 MFE/MAE 与 bar 区间核对；成交量仅作展示，不做异常判定；不校验 tick 规则与撮合细节；不做跨品种（SMT）对比；时间口径为 UTC，不推断交易所时区、半日市与休市日历，仅以数据中的 bar 为准。
- **滑点与对账单**：真实成交滑点、盘前情景与计划执行仍需对账单与人工复盘，行情特征不替代对账单。
- **离线与隐私**：行情来源只能是本地 CSV 或注入的适配器；不联网、不调用 LLM；`market_data` 不含文件路径；`review_history`/`render_history_markdown`/`visible_bars`/`CsvOHLCVAdapter` 不读语料。
- **合成数据**：fixtures 与 L2 样例均为 2030 年虚构合成占位数据，与真实行情无关，只能用于流程演练，不能用于推断真实业绩；不复制任何真实行情行或真实交割单。

## L0 边界与无法验证项

- **L0 记录层**（`ohlcv=None`）：仅基于交割单记录层字段（时间、方向、数量、价格、止损是否存在、`r_multiple` 是否可由代码计算、`flags`、未平仓持仓）生成报告。L0 报告恒定声明 `market_data_read=false`，`info_level_notice` 写明「本报告信息级别为 L0：仅基于交割单记录层字段生成，未读取行情数据，所有行情级与复盘过程判断均无法验证。」，`market_data_notice` 写明「未读取行情数据：本报告不对入场质量或行情走势做判断，HTF/DOL/清扫/位移/IFVG/CISD 等行情级证据均无法验证。」
- **不判断行情方向**：报告、样例与文档不输出任何无依据的方向性描述，不判断行情方向，不给出交易指令或收益承诺；`disclaimer` 含「仅供学习研究」「不构成投资建议」「不承诺收益」「不提供具体买卖指令」。
- **不以盈亏倒推**：`did_right`/`did_wrong` 只依据 `stop_price`/`r_multiple` 是否为空与 `flags`，不读取 `pnl_usd` 的符号或大小，不读取 `r_multiple` 的正负；REVIEW-5（过程与结果分开评价）禁止以盈利单判「做对」、以亏损单判「做错」；止损有效的亏损单可进入 `did_right`，存在记录缺陷的盈利单可进入 `did_wrong`。L2 下同样成立。
- **不反推**：缺止损时 `r_multiple = null`，不得用记录中的 R 值或盈亏大小反推止损或 R；`stop_invalid` 时 `r_multiple = null`；输出始终以代码计算为准，记录值仅用于对账 flag。
- **缺证据不默认通过/失败**：`rule_comparison` 5 条在 L0 与 L2 恒为 `unknown` / `unverifiable`；所有质量、执行、行情级与复盘过程判断进入 `to_confirm`；`REVIEW-2` 在规则库中 `unverified`、`decision_eligible=false`，不用于自动判定；不自动打分、不加权总分、不输出 A+/A-/B 档位。
- **固定 9 项无法验证项**（`unverifiable`，L0 与 L2 均无法验证）：
  1. `HTF 方向与偏见（4H/1H 同向）` — 需补：4H 与 1H 图表/盘前 HTF 偏见记录
  2. `DOL（流动性目标）位置与距离` — 需补：外部 DOL 标注与现价距离/剩余空间
  3. `流动性清扫` — 需补：被清扫的流动性位置与清扫 K 线
  4. `位移（displacement）` — 需补：位移段 K 线与 FVG
  5. `入场模型（IFVG/CISD）与实体收盘确认` — 需补：入场周期 K 线收盘与 IFVG/CISD 确认位
  6. `SMT（ES/NQ 相对强弱）` — 需补：ES/NQ 同步对比
  7. `HTF PDA / 前方反向 PDA` — 需补：HTF PDA 标注与反向 PDA
  8. `盘前情景与计划执行` — 需补：盘前情景与计划记录
  9. `真实成交滑点与对账单级费用` — 需补：对账单与行情数据

## OHLCV 适配接口（v0.2）

v0.2 已实现本地 OHLCV 行情层（L2）：`CsvOHLCVAdapter` 按上述 CSV 契约读取本地 1 分钟 bars，`review_history(..., ohlcv=<适配器>)` 经 `visible_bars(bars, as_of)` 截断后组装 `market_data`。L0 路径（`ohlcv=None`）保持 v0.1.0 行为不变。

- **`OHLCVAdapter`（`typing.Protocol`，`@runtime_checkable`）**：冻结方法签名 `get_bars(self, symbol: str, start: str, end: str, *, as_of: str) -> list[dict]`。实现方必须只返回 `timestamp <= as_of` 的 bars；`review_history` 自身仍会对返回值再经 `visible_bars` 截断与结构校验，适配器忽略 `as_of` 时未来 bar 被过滤而非报错。
- **`CsvOHLCVAdapter`**（`premise_distill.review.ohlcv`）：公开名 `CsvOHLCVAdapter`、`DEFAULT_MULTIPLIERS`、`ROOT_SYMBOLS`、`symbol_root`（`__all__` 恰 4 个名字）；仅标准库；`source="csv"`；构造不读文件；所有错误 `HistoryReviewError(code="bad_ohlcv")`。`python3 -c "from premise_distill.review import CsvOHLCVAdapter, OHLCVAdapter, visible_bars"` 可在全新解释器中成功（`premise_distill.review.__all__` 仍为既有 6 个名字，新名字经 `__getattr__` 惰性导出）。
- **`visible_bars(bars, as_of) -> list[dict]`**：防未来函数最小可测单元，纯函数；只保留 `timestamp <= as_of` 的 bars（等号包含），返回浅拷贝新列表，不修改输入；非法参数 → `HistoryReviewError(code="bad_ohlcv")`。
- **`ohlcv` 入参与 `l2_not_supported`**：`ohlcv=None` → L0；满足协议的适配器 → L2；其余非 `None` → `bad_ohlcv`。`l2_not_supported` **不再抛出**（保留为历史/保留错误码，替代关系：`ohlcv` 非适配器 → `bad_ohlcv`；坏 CSV/适配器/行情数据 → `bad_ohlcv`）。
- **报告 `ohlcv_interface`（6 键，L0 与 L2 同键序）**：`supported`（L0 `false` / L2 `true`）、`version="v0.2"`、`no_lookahead_required=true`、`adapter_protocol="OHLCVAdapter.get_bars(symbol, start, end, *, as_of) -> list[dict]"`、`visible_bars_function="premise_distill.review.history_review.visible_bars"`、`notice`（L0 保留 v0.1.0 冻结历史说明文本；L2 为 `OHLCV_NOTICE_L2`：已启用本地 OHLCV 行情读取、所有行情读取经 `visible_bars(as_of=...)` 截断防未来函数、行情特征标 `engineering_implementation` 不是规则引用）。

## 限制

- **L1 不开放**：`context` 非 `None` → `bad_context`；L2 只做本地 OHLCV 行情层，不做 L1 用户上下文。
- **L2 是工程实现**：行情特征只做工程实现事实证据（`engineering_implementation`），不是规则判定，不是小新神原文引用；不改变 `rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`unverifiable`/`review_questions`/`next_checklist`/`timeline`/`summary`/`period`；不输出 A+/A-/B 档位、方向判断或交易指令。
- **不以盈亏倒推、不反推**：L0 与 L2 均不以盈亏或行情特征倒推 `did_right`/`did_wrong`；缺止损保持 `r_multiple = null`，不反推止损或 R；记录 R/pnl 仅用于对账 flag。
- **不输出档位**：不自动打分、不加权总分、不输出 A+/A-/B 档位；`REVIEW-2` 不用于自动判定；复盘问题只给问题、引用与需补充项，不给答案。
- **输入范围**：交割单解析沿用 `parse_ledger`（品种仅 `NQ`/`MNQ`/`ES`/`MES` 及其 CME 月份码合约；CSV/XLSX 单工作表；错误码见 `LedgerError`）；`review_history` 自身的错误码为 `bad_context`、`l2_not_supported`（历史/保留，不再抛出）、`bad_period`、`bad_ledger_data`、`bad_rubric`、`template_error`、`bad_ohlcv`。失败时显式报错，不静默返回部分结果。
- **规则来源单一**：只依据小新神 Premise Trading 规则库 `knowledge/rules/a-plus-rubric.json` 的 REVIEW-1..5 既有规则与既有引用；不混用外部体系规则，不用通用 ICT 记忆补写；`template_error` 表示模板/报告字段不合法（未知占位符、模板缺失、报告缺键、L2 子结构缺键/类型不符）。
- **引用回源**：引用回源需 `XINSHEN_CORPUS_DIR`（只读，仅用于校验规则库既有引用，不读行情）。`review_history`、`render_history_markdown`、`visible_bars`、`CsvOHLCVAdapter` 本身不读语料；需要回源校验时用 `CitationValidator(manifest_path, corpus_dir).validate(citation)` 逐条检查报告中的引用（`rule_comparison` + `review_questions` + `next_checklist`），未设置环境变量时仍做结构与子集校验。
- **确定性与隐私**：同一输入两次运行 JSON 与 Markdown 逐字节一致，输出不含运行时间戳、随机数、本机路径或临时目录；引擎只读本地文件（交割单、规则库与本地 CSV 行情），只用标准库与 `premise_distill` 包内模块，不联网、不调用 LLM；仓库不提交任何真实交割单或真实行情，样例使用 2030 年虚构合成数据，只能用于流程演练，不能用于推断真实业绩。
- 本工具输出为记录层复盘、规则对照与工程实现行情特征，仅供学习研究，**不构成投资建议**；交易有风险，任何决策与后果由使用者自行承担。

## 复现命令

在仓库根执行（Python ≥ 3.10；无需安装第三方依赖）：

```bash
# 1) 对种子合成交割单生成 L0 历史复盘报告（Markdown 全文输出到 stdout）
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv

# 2) 重新生成 L0 样例报告（与仓库中的 examples/reports/history-review-sample.md 逐字节一致）
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --out-md examples/reports/history-review-sample.md

# 3) 重新生成 L2 样例报告（l2sample；与 examples/reports/history-review-l2-sample.md 逐字节一致）
#    stdout 单行摘要应为：
#    info_level=L2 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17 market_features=6 market_computed=6 market_no_data=0
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --ohlcv NQ=tests/fixtures/synthetic/ohlcv_nq_synthetic.csv \
  --ohlcv ES=tests/fixtures/synthetic/ohlcv_es_synthetic.csv \
  --ohlcv MNQ=tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv \
  --out-md examples/reports/history-review-l2-sample.md

# 4) L2 CLI：不给 --out-md 时 stdout 输出 L2 Markdown 全文
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --ohlcv NQ=tests/fixtures/synthetic/ohlcv_nq_synthetic.csv \
  --ohlcv ES=tests/fixtures/synthetic/ohlcv_es_synthetic.csv \
  --ohlcv MNQ=tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv

# 5) L2 CLI + 期间过滤：仅 2030 年 2 月（闭区间按 entry_time；期望 trades=4、market_features=4）
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z \
  --ohlcv NQ=tests/fixtures/synthetic/ohlcv_nq_synthetic.csv \
  --ohlcv ES=tests/fixtures/synthetic/ohlcv_es_synthetic.csv \
  --ohlcv MNQ=tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv \
  --out-md history-review-feb.md

# 6) 同时输出报告 JSON 与 Markdown（stdout 打印单行摘要；--ohlcv 省略时同为 L0）
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --out-json history-review.json --out-md history-review.md
# 期望摘要：info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17

# 7) 帮助与参数
PYTHONPATH=src python3 -m premise_distill.review.history_review --help

# 8) 测试：不依赖语料环境变量；覆盖 L0/L2 报告契约、不倒推、复盘问题、防未来函数、CSV 适配器与 CLI
env -u XINSHEN_CORPUS_DIR python3 -m pytest -q
python3 -m pytest tests/test_history_review.py -q
python3 -m pytest tests/test_history_review_l2.py -q
XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder python3 -m pytest tests/test_history_review_l2.py tests/test_history_review.py -q

# 9) 引用回源校验（可选）：引用回源需 XINSHEN_CORPUS_DIR（只读，仅用于校验规则库既有引用，不读行情）
export XINSHEN_CORPUS_DIR=<只读语料目录>
PYTHONPATH=src python3 - <<'PY'
from premise_distill.citations import CitationValidator
from premise_distill.review import review_history
import os

report = review_history("evals/seed/synthetic_ledger.csv")
validator = CitationValidator("knowledge/source_manifest.json", os.environ["XINSHEN_CORPUS_DIR"])
citations = []
for item in report["rule_comparison"]:
    citations.extend(item["citations"])
for q in report["review_questions"]:
    citations.extend(q["citations"])
for item in report["next_checklist"]:
    if item["citation"] is not None:
        citations.append(item["citation"])
bad = [c for c in citations if validator.validate(c) != {"verdict": "valid", "reason_code": "ok"}]
print(f"citations={len(citations)} invalid={len(bad)}")
PY
```

样例核对：L0 样例与 `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` 逐字节一致；L2 样例与
`render_history_markdown(review_history("evals/seed/synthetic_ledger.csv", ohlcv=CsvOHLCVAdapter({"NQ": "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv", "ES": "tests/fixtures/synthetic/ohlcv_es_synthetic.csv", "MNQ": "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv"})))` 的输出逐字节一致：

```bash
PYTHONPATH=src python3 -c "from premise_distill.review import review_history, render_history_markdown; import pathlib; assert render_history_markdown(review_history('evals/seed/synthetic_ledger.csv')).encode() == pathlib.Path('examples/reports/history-review-sample.md').read_bytes(); print('SAMPLE_MATCH')"

PYTHONPATH=src python3 -c "from premise_distill.review import review_history, render_history_markdown, CsvOHLCVAdapter; import pathlib; a = CsvOHLCVAdapter({'NQ': 'tests/fixtures/synthetic/ohlcv_nq_synthetic.csv', 'ES': 'tests/fixtures/synthetic/ohlcv_es_synthetic.csv', 'MNQ': 'tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv'}); assert render_history_markdown(review_history('evals/seed/synthetic_ledger.csv', ohlcv=a)).encode() == pathlib.Path('examples/reports/history-review-l2-sample.md').read_bytes(); print('L2_SAMPLE_MATCH')"
```
