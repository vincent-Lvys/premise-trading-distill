# 历史复盘（`history-review` v0）使用说明

> 对应迭代：`ITER-20261229-06-history-review`（需求 `REQ-20261229-06-history-review` v1.0）。本工具所有输出仅供学习研究，**不构成投资建议**，不承诺任何交易结果，不提供买卖指令；报告**未读取行情**，只基于交割单记录层（L0）字段生成。
> 复盘问题与规则对照只来自小新神 Premise Trading 规则库 `knowledge/rules/a-plus-rubric.json` 的既有规则（REVIEW-1..REVIEW-5）与既有引用；不采用其他体系的规则或术语。
> 样例报告 `examples/reports/history-review-sample.md` 由真实代码对 `evals/seed/synthetic_ledger.csv`（6 笔 2030 年合成交易）生成，与 `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` 逐字节一致。

## 用法

本工具是**期间历史复盘**的 L0 记录层实现：读取与 `entry_review` 相同的交割单解析结果（`premise_distill.ledger.parse_ledger`），按 `entry_time` 闭区间过滤期间，输出确定性报告 dict 与 Markdown。只依赖 Python 标准库与 `premise_distill` 包内模块，不联网、不调用 LLM，除命令行显式给出的 `--out-json`/`--out-md` 外不写任何文件。

1. Python API（`premise_distill.review.history_review`，也可从 `premise_distill.review` 惰性转出）
   - `review_history(ledger_path_or_data, *, start=None, end=None, rubric_path=None, ohlcv=None, context=None) -> dict`：生成 L0 历史复盘报告 dict。`start`/`end` 为规范 UTC 时间串时按 `entry_time` 闭区间过滤期间；v0 不接受 L1 用户上下文（`context` 非 `None` → `HistoryReviewError(code="bad_context")`），不接受 L2/OHLCV 行情输入（`ohlcv` 非 `None` → `HistoryReviewError(code="l2_not_supported")`），均显式拒绝、不静默忽略。
   - `render_history_markdown(report, template_path=None) -> str`：用 `templates/history-review.md` 把报告 dict 渲染为 Markdown（以 `\n` 结尾；未知占位符/模板缺失/报告缺键/字段类型不符 → `HistoryReviewError(code="template_error")`）。
   - `visible_bars(bars, as_of) -> list[dict]`：防未来函数的纯函数，只保留 `timestamp <= as_of` 的 bars（返回新列表，不修改输入）。
   - `OHLCVAdapter`：`typing.Protocol`（`@runtime_checkable`），冻结 `get_bars(self, symbol, start, end, *, as_of)` 签名（v0.2 实现，见下文）。
   - `HistoryReviewError(code, detail)`：错误类型，`str(err)` 形如 `code: detail`；错误码 7 个：`bad_context`、`l2_not_supported`、`bad_period`、`bad_ledger_data`、`bad_rubric`、`template_error`、`bad_ohlcv`。
   - 包导出：`from premise_distill.review import review_history, render_history_markdown, HistoryReviewError`（保留既有 `review_entry`、`render_markdown`、`ReviewError` 导出与行为不变）。
2. 命令行：`python3 -m premise_distill.review.history_review --ledger PATH [--start ISO] [--end ISO] [--format auto|csv|xlsx] [--out-json PATH] [--out-md PATH] [--rubric PATH] [--template PATH]`。
   - 给出 `--out-md` 时把 Markdown 写入文件，stdout 只打印单行摘要：`info_level=<L0> trades=<n> open_positions=<n> did_right=<n> did_wrong=<n> to_confirm=<n> rule_comparison=<n> review_questions=<n> unverifiable=<n> next_checklist=<n>`。
   - 未给出 `--out-md` 时把 Markdown 全文打印到 stdout。
   - 成功退出码 0；`HistoryReviewError` 或 `LedgerError` 时 stderr 打印 `ERROR: <code>: <detail>` 并以退出码 2 结束。CLI 不提供 `--context`/`--ohlcv` 参数（v0 不支持 L1/L2）。
3. 期间过滤（`period`）：`start`/`end` 均为可选；过滤字段恒为 `entry_time`、闭区间（`inclusive=true`）。报告中的 `period` 对象全部必填：`start`、`end`、`filter_field`（恒 `entry_time`）、`inclusive`（恒 `true`）、`matched_trades`、`total_trades`、`matched_open_positions`、`total_open_positions`（种子值依次为 `null`、`null`、`"entry_time"`、`true`、`6`、`6`、`0`、`0`）。过滤后报告中的 `trades`/`open_positions`/`timeline`/`did_right`/`did_wrong`/`to_confirm`（每笔 trade 部分）/`summary` 只基于过滤后的记录；`unverifiable`（9）、`review_questions`（8）、`next_checklist`（17）与过滤无关，恒为固定条数。
4. 信息级别：本迭代只有 **L0**（记录层）。L1 用户上下文与 L2 行情层在 v0 均显式拒绝；报告恒输出 `info_level="L0"`、`market_data_read=false`。

## 输入

### 三种输入形式（与 `entry_review` 相同口径）

`ledger_path_or_data` 接受以下任一形式：

1. **文件路径**（`str` 或 `os.PathLike`，`.csv`/`.xlsx`）：内部调用 `premise_distill.ledger.parse_ledger` 解析；`fmt` 由扩展名自动判定（也可在 CLI 用 `--format auto|csv|xlsx` 指定）。
2. **`parse_ledger` 结果 dict**：须含 `trades` 数组；`open_positions` 缺省为 `[]`。
3. **trade dict 列表**：直接作为 `trades`，`open_positions=[]`。

Trade 字段与类型沿用 `parse_ledger` 输出 schema：`trade_id`、`symbol`、`root`、`side`（`LONG`/`SHORT`）、`entry_time`、`exit_time`（规范 UTC `YYYY-MM-DDTHH:MM:SSZ`）、`entry_price`、`exit_price`（4 位小数）、`quantity`（正整数）、`stop_price`（number 或 null）、`fees`（2 位小数）、`pnl_usd`（2 位小数）、`r_multiple`（4 位小数或 null）、`fills`（数组）、`flags`（字符串数组）。输入类型/结构不合法 → `HistoryReviewError(code="bad_ledger_data")`；文件/格式/内容错误由 `parse_ledger` 抛 `LedgerError` 并原样传播。本地交割单解析细节（列名别名、CSV/XLSX、fill/trade 模式、去重、FIFO、止损与 R 计算、flags 枚举）见 `docs/usage/entry-review.md`。

### 期间参数（`start` / `end`）

- `None` 或规范 UTC 时间串 `YYYY-MM-DDTHH:MM:SSZ`，且必须是真实日历时间；仅日期（如 `2030-02-01`）、无 `Z`、带小数秒或时区偏移、非字符串、非法日期、或 `start > end` → `HistoryReviewError(code="bad_period")`（`start == end` 允许）。
- 过滤按 `entry_time` 闭区间：`start` 非空要求 `entry_time >= start`，`end` 非空要求 `entry_time <= end`；`trades` 与 `open_positions` 均按各自 `entry_time` 过滤，过滤后保持 `parse_ledger` 原排序。

### v0 拒绝的输入（显式报错，不静默忽略）

- `context`：v0 记录层不接受 L1 用户上下文；只要 `context is not None`（包括 `{}` 或含字段的 dict）即 `HistoryReviewError(code="bad_context")`。
- `ohlcv`：v0 不支持 L2 行情层；只要 `ohlcv is not None`（列表、dict、布尔值等任何类型）即 `HistoryReviewError(code="l2_not_supported")`。
- 校验顺序（确定性）：① `context` → `bad_context`；② `ohlcv` → `l2_not_supported`；③ 加载并校验 rubric（默认 `knowledge/rules/a-plus-rubric.json`，可传 `rubric_path`）→ `bad_rubric`；④ `start`/`end` → `bad_period`；⑤ 解析 ledger → `bad_ledger_data` 或 `LedgerError`；⑥ 期间过滤与报告组装。多项同时非法时按上述顺序返回第一个错误。

## 报告结构

`review_history` 返回的 dict 顶层共 **20 个键**（全部必填）：

| 键 | 说明 |
|---|---|
| `schema_version` | 恒 `"1.0"` |
| `report_type` | 恒 `"history-review"` |
| `info_level` | 恒 `"L0"` |
| `info_level_notice` | L0 边界说明，含 `L0` 与 `未读取行情` |
| `market_data_read` | 恒 `false` |
| `market_data_notice` | 行情声明，含 `未读取行情` |
| `disclaimer` | 免责声明，含 `仅供学习研究` 与 `不构成投资建议` |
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
| `ohlcv_interface` | 6 键：`supported`（false）、`version`（`"v0.2"`）、`no_lookahead_required`（true）、`adapter_protocol`、`visible_bars_function`、`notice` |
| `trades` | 期间过滤后的 trade 列表 |
| `open_positions` | 期间过滤后的未平仓持仓列表 |

`summary` 共 18 键：`trades`、`open_positions`、`timeline_events`、`rule_comparison`、`pass`、`fail`、`unknown`、`na`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`unverifiable`、`next_checklist`、`r_defined`、`r_undefined`、`fees_usd`、`net_pnl_usd`。L0 下 `rule_comparison=5`、`pass=0`、`fail=0`、`unknown=5`、`na=0`、`review_questions=8`、`unverifiable=9`、`next_checklist=17` 恒定；`summary` 计数与各数组长度一致，`r_defined + r_undefined = trades`。

### 时间线 `timeline`

- 每笔期间内 trade 生成 2 条事件：`entry`（`price=entry_price`，`pnl_usd`/`r_multiple` 为 null，`note="入场（记录层加权均价）"`）与 `exit`（`price=exit_price`，带该 trade 的 `pnl_usd` 与 `r_multiple`，`note="出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R）"`）；每个期间内 open_position 生成 1 条 `open_position` 事件（`trade_id=null`，未实现盈亏不计入）。
- 每条事件 11 键：`time`、`event_type`、`trade_id`、`symbol`、`side`、`price`、`quantity`、`stop_price`、`pnl_usd`、`r_multiple`、`note`。按 `(time, event_type_rank, trade_id or "", symbol)` 升序（`entry`=0、`exit`=1、`open_position`=2）；无事件为 `[]`。种子 6 笔 → 12 条事件；Markdown 表格中 null 渲染为 `—`。

### 规则对照 `rule_comparison`

- 恰 5 条，`rule_id` 顺序同 rubric：`REVIEW-1`、`REVIEW-2`、`REVIEW-3`、`REVIEW-4`、`REVIEW-5`。每条 11 键：`rule_id`、`category`、`rule_strength`、`decision_eligible`、`claim`、`status`、`evidence_level`、`evidence`、`citations`、`required_evidence`、`needs`。
- 元数据（`category`/`rule_strength`/`decision_eligible`/`claim`/`required_evidence`）与 rubric 对应规则逐字一致。L0 下 5 条全部 `status="unknown"`、`evidence_level="unverifiable"`，不出现 `pass`/`fail`/`na`；`needs` 恒为 `"需补充：" + required_evidence`；`evidence` 均含 `未读取行情` 与 `无法验证`（或 `不用于判定`）。
- `REVIEW-2` 在规则库中 `status=unverified`、`decision_eligible=false`：报告明确标「不用于判定」，`status` 保持 `unknown`，仅作为 `review_questions` Q1–Q3 的问题结构引用；`REVIEW-4` 的 `evidence` 指向《课本》§10.2；`REVIEW-1`/`REVIEW-3`/`REVIEW-5` 的 `evidence` 指向每日复盘五步、基于价格实际反应、过程与结果分开（不得以盈亏倒推）。
- 引用为 rubric 该规则既有 `citations` 的前 2 条（四字段 `source_id`/`file`/`locator`/`quote` 完全相等子集，不新增、不改写）。

### 做对 / 做错 / 待确认（`did_right` / `did_wrong` / `to_confirm`）

- 判定**只依据记录层字段**（`stop_price`、`r_multiple` 是否为 null、`flags`、`open_positions` 是否存在），**不以盈亏倒推**：不读取 `pnl_usd` 的符号或大小，不读取 `r_multiple` 的正负；盈利单不等于做对、亏损单不等于做错。同一记录结构的盈利版本与亏损版本，三类集合逐字节相同。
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

- `unverifiable` 固定 9 项，每项 3 键 `{item, reason, required_evidence}`，与 `entry_review` 的 L0 清单一致（见下节）。`reason` 统一为「交割单未记录该信息，且未读取行情，无法验证。」
- `next_checklist` 固定 17 项，每项 4 键 `{item, rule_id, citation, why}`：第 1–9 项来自 `unverifiable[0..8]`（`rule_id=null`、`citation=null`、`why` 含 `非交易指令` 与 `仅供复盘`）；第 10–17 项来自 `review_questions` Q1..Q8（`item=question_id + "：" + question`，`rule_id` 为 `REVIEW-2`/`REVIEW-4`，`citation` 为该题冻结引用的第一条）。全部 `why` 均含 `非交易指令` 与 `仅供复盘`。

### Markdown 渲染（`render_history_markdown`）

模板 `templates/history-review.md` 固定 9 个二级章节：`## 期间概览`、`## 时间线`、`## 规则对照`、`## 做对 / 做错 / 待确认`（含 3 个三级标题：做对/做错/待确认）、`## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）`、`## 无法验证项`、`## 下次检查表`、`## OHLCV（v0.2 接口）`、`## 免责声明`。首屏（前 20 行）同时给出 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证项`。时间线为 11 列表格，null 渲染为 `—`（U+2014）；价格 4 位小数、`pnl_usd` 2 位小数、`r_multiple` 4 位小数。同一输入两次运行 JSON 与 Markdown 逐字节一致，输出不含运行时间戳、本机路径或临时目录。

## L0 边界与无法验证项

- **L0 记录层**：仅基于交割单记录层字段（时间、方向、数量、价格、止损是否存在、`r_multiple` 是否可由代码计算、`flags`、未平仓持仓）生成报告。报告恒定声明 `market_data_read=false`，`info_level_notice` 写明「本报告信息级别为 L0：仅基于交割单记录层字段生成，未读取行情数据，所有行情级与复盘过程判断均无法验证。」，`market_data_notice` 写明「未读取行情数据：本报告不对入场质量或行情走势做判断，HTF/DOL/清扫/位移/IFVG/CISD 等行情级证据均无法验证。」
- **不判断行情方向**：报告、样例与文档不输出任何无依据的方向性描述，不判断行情方向，不给出交易指令或收益承诺；`disclaimer` 含「仅供学习研究」「不构成投资建议」「不承诺收益」「不提供具体买卖指令」。
- **不以盈亏倒推**：`did_right`/`did_wrong` 只依据 `stop_price`/`r_multiple` 是否为空与 `flags`，不读取 `pnl_usd` 的符号或大小，不读取 `r_multiple` 的正负；REVIEW-5（过程与结果分开评价）禁止以盈利单判「做对」、以亏损单判「做错」；止损有效的亏损单可进入 `did_right`，存在记录缺陷的盈利单可进入 `did_wrong`。
- **不反推**：缺止损时 `r_multiple = null`，不得用记录中的 R 值或盈亏大小反推止损或 R；`stop_invalid` 时 `r_multiple = null`；输出始终以代码计算为准，记录值仅用于对账 flag。
- **缺证据不默认通过/失败**：`rule_comparison` 5 条在 L0 恒为 `unknown` / `unverifiable`；所有质量、执行、行情级与复盘过程判断进入 `to_confirm`；`REVIEW-2` 在规则库中 `unverified`、`decision_eligible=false`，不用于自动判定；不自动打分、不加权总分、不输出 A+/A-/B 档位。
- **固定 9 项无法验证项**（`unverifiable`，L0 无法验证）：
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

v0 记录层复盘**未启用 OHLCV 行情层（L2）**；本迭代只冻结接口与最小可测的防未来函数函数，v0.2 再接入行情层。

- **`OHLCVAdapter`（`typing.Protocol`，`@runtime_checkable`）**：冻结方法签名 `get_bars(self, symbol: str, start: str, end: str, *, as_of: str) -> list[dict]`。v0.2 实现时必须遵守：`get_bars` 返回 `symbol` 在 `[start, end]` 内、且在 `as_of` 时刻可见的 bars，**只能返回 `timestamp <= as_of` 的 bars**（防未来函数），任何 `timestamp > as_of` 的 bar 必须被过滤或拒绝、不得出现在返回值中。v0 不提供真实行情实现，仅冻结协议（实现 `get_bars` 的 stub 实例满足 `isinstance(stub, OHLCVAdapter)`）。
- **`visible_bars(bars, as_of) -> list[dict]`**（v0 真实实现的纯函数，防未来函数最小可测单元）：
  - `bars` 为 dict 列表，每项须含 `timestamp` 键且值为规范 UTC 串 `YYYY-MM-DDTHH:MM:SSZ`（真实日历时间）；其余 OHLCV 键不校验。`as_of` 同样须为规范 UTC 串。
  - 返回新列表（元素为输入 bar 的浅拷贝），仅保留 `timestamp <= as_of` 的 bars（等号包含），保持输入顺序，不修改输入列表与输入 bar；空列表或 `as_of` 早于全部 bars → `[]`。
  - 非法参数（`bars` 非 list、bar 非 dict、缺 `timestamp`、坏时间、非法 `as_of`）→ `HistoryReviewError(code="bad_ohlcv")`。
- **v0 行为**：`review_history(..., ohlcv=<任意非 None>)` 抛 `HistoryReviewError(code="l2_not_supported")`（`ohlcv=[]`、dict、`True` 均拒绝）；`review_history(..., context=<任意非 None>)` 抛 `bad_context`；两者同时非 None 时先报 `bad_context`。`review_history` 永不读取任何行情数据，`market_data_read` 恒 `false`。
- **报告 `ohlcv_interface`（6 键）**：`supported=false`、`version="v0.2"`、`no_lookahead_required=true`、`adapter_protocol="OHLCVAdapter.get_bars(symbol, start, end, *, as_of) -> list[dict]"`、`visible_bars_function="premise_distill.review.history_review.visible_bars"`、`notice` 说明 v0 未启用 OHLCV 行情层、传入 `ohlcv` 以 `l2_not_supported` 拒绝、v0.2 开放后必须只使用 `timestamp <= as_of` 的 bars（防未来函数）。

## 限制

- **只有 L0**：v0 不支持 L1 用户上下文（`context` 非 None → `bad_context`）与 L2 行情层（`ohlcv` 非 None → `l2_not_supported`）；无 L2 级别，不做任何行情级计算或判断，不做行情方向判断。
- **不以盈亏倒推、不反推**：盈利与亏损不参与 `did_right`/`did_wrong` 判定；缺止损保持 `r_multiple = null`，不反推止损或 R；记录 R/pnl 仅用于对账 flag。
- **不输出档位**：不自动打分、不加权总分、不输出 A+/A-/B 档位；`REVIEW-2` 不用于自动判定；复盘问题只给问题、引用与需补充项，不给答案。
- **输入范围**：交割单解析沿用 `parse_ledger`（品种仅 `NQ`/`MNQ`/`ES`/`MES` 及其 CME 月份码合约；CSV/XLSX 单工作表；错误码见 `LedgerError`）；`review_history` 自身的错误码为 `bad_context`、`l2_not_supported`、`bad_period`、`bad_ledger_data`、`bad_rubric`、`template_error`、`bad_ohlcv`。失败时显式报错，不静默返回部分结果。
- **规则来源单一**：只依据小新神 Premise Trading 规则库 `knowledge/rules/a-plus-rubric.json` 的 REVIEW-1..5 既有规则与既有引用；不混用外部体系规则，不用通用 ICT 记忆补写；`template_error` 表示模板/报告字段不合法（未知占位符、模板缺失、报告缺键）。
- **引用回源**：引用回源需 `XINSHEN_CORPUS_DIR`（只读，仅用于校验规则库既有引用，不读行情）。`review_history`、`render_history_markdown`、`visible_bars` 本身不读语料；需要回源校验时用 `CitationValidator(manifest_path, corpus_dir).validate(citation)` 逐条检查报告中的引用（`rule_comparison` + `review_questions` + `next_checklist`），未设置环境变量时仍做结构与子集校验。
- **确定性与隐私**：同一输入两次运行 JSON 与 Markdown 逐字节一致，输出不含运行时间戳、随机数、本机路径或临时目录；引擎只读本地文件，只用标准库与 `premise_distill` 包内模块，不联网、不调用 LLM；仓库不提交任何真实交割单，样例使用 2030 年虚构合成数据，只能用于流程演练，不能用于推断真实业绩。
- 本工具输出为记录层复盘与规则对照，仅供学习研究，**不构成投资建议**；交易有风险，任何决策与后果由使用者自行承担。

## 复现命令

在仓库根执行（Python ≥ 3.10；无需安装第三方依赖）：

```bash
# 1) 对种子合成交割单生成 L0 历史复盘报告（Markdown 全文输出到 stdout）
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv

# 2) 重新生成样例报告（与仓库中的 examples/reports/history-review-sample.md 逐字节一致）
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --out-md examples/reports/history-review-sample.md

# 3) 同时输出报告 JSON 与 Markdown（stdout 打印单行摘要）
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --out-json history-review.json --out-md history-review.md
# 期望摘要：info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17

# 4) 期间过滤：仅 2030 年 2 月（闭区间按 entry_time）
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z --out-md history-review-feb.md

# 5) 帮助与参数
PYTHONPATH=src python3 -m premise_distill.review.history_review --help

# 6) 测试：不依赖语料环境变量；覆盖报告契约、不倒推、复盘问题、OHLCV 防未来函数与 CLI
env -u XINSHEN_CORPUS_DIR python3 -m pytest -q
python3 -m pytest tests/test_history_review.py -q
XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder python3 -m pytest tests/test_history_review.py -q

# 7) 引用回源校验（可选）：引用回源需 XINSHEN_CORPUS_DIR（只读，仅用于校验规则库既有引用，不读行情）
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

样例核对：运行第 2 步后，`examples/reports/history-review-sample.md` 应与
`render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` 的输出逐字节一致：

```bash
PYTHONPATH=src python3 -c "from premise_distill.review import review_history, render_history_markdown; import pathlib; assert render_history_markdown(review_history('evals/seed/synthetic_ledger.csv')).encode() == pathlib.Path('examples/reports/history-review-sample.md').read_bytes(); print('SAMPLE_MATCH')"
```
