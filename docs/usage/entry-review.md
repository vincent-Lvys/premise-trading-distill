# 交割单解析与进场分析使用说明（`entry-review` v0）

> 对应迭代：`ITER-20261229-05-ledger-entry-review`（需求 `REQ-20261229-05-ledger-entry-review`）。本工具所有输出仅供学习研究，**不构成投资建议**，不承诺任何交易结果，不提供买卖指令。
> 规则判定只来自小新神 Premise Trading 规则库 `knowledge/rules/a-plus-rubric.json`（38 条规则及其既有引用）；不采用其他体系的规则或术语。报告**未读取行情**，只做记录层（交割单）与用户自报上下文的规则对照。

## 用法

本工具分两步：先把交割单解析为确定性的逐笔交易，再按规则三态引擎生成进场分析报告（JSON + Markdown）。两者都只依赖 Python 标准库与 `premise_distill` 包内模块，不联网、不调用 LLM，除命令行显式给出的 `--out*` 外不写任何文件。

1. 交割单解析（`premise_distill.ledger`）
   - `parse_ledger(source, *, fmt="auto") -> dict`：读取 CSV 或 XLSX 交割单，返回 `schema_version`、`source_format`、`mode`、`rows_total`、`rows_kept`、`duplicates_removed`、`trades`、`open_positions`。
   - `load_trades(source, *, fmt="auto") -> list[dict]`：等价于 `parse_ledger(source, fmt=fmt)["trades"]`。
   - 命令行：`python3 -m premise_distill.ledger --ledger PATH [--out PATH] [--format auto|csv|xlsx]`。成功时 stdout 打印单行 `trades=<n> open_positions=<n> rows_total=<n> rows_kept=<n> duplicates_removed=<n>`，失败时 stderr 打印 `ERROR: <code>: <detail>` 并以退出码 2 结束。
2. 进场分析（`premise_distill.review`）
   - `review_entry(ledger_path_or_data, context=None, *, rubric_path=None) -> dict`：接受交割单路径（CSV/XLSX）、`parse_ledger` 结果 dict 或 trade 列表；返回报告 dict（38 条 Finding、9 项无法验证项、`summary`、免责声明等）。
   - `render_markdown(report, template_path=None) -> str`：用 `templates/entry-review.md` 把报告渲染为 Markdown（以 `\n` 结尾）。
   - 命令行：`python3 -m premise_distill.review.entry_review --ledger PATH [--context PATH] [--out-json PATH] [--out-md PATH] [--format auto|csv|xlsx] [--rubric PATH] [--template PATH]`。给出 `--out-md` 时 stdout 只打印单行摘要 `info_level=<L0|L1> grade=无法判定 findings=38 pass=<n> fail=<n> unknown=<n> na=<n>`；未给出时把 Markdown 全文打印到 stdout。
3. 信息级别：不传 `context` 时为 **L0**（仅交割单记录）；传入 17 键用户上下文 JSON 且含非空值时进入 **L1**（用户自报，未验证）。v0 不支持 L2（行情层）。
4. 报告样例：`examples/reports/entry-review-sample.md` 由真实代码对 `evals/seed/synthetic_ledger.csv`（L0）生成，与 `render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))` 逐字节一致，可用下方「复现命令」重新生成。

## 输入格式

### 文件与编码

- **CSV**：按 UTF-8 / UTF-8-BOM（`utf-8-sig`）读取；解码失败报 `bad_encoding`。完全空白的行忽略；首个非空白行为表头，其后每行一条数据。
- **XLSX**：只接受单工作表工作簿。读取器基于标准库 `zipfile` + `xml.etree.ElementTree`（零第三方依赖，不使用 openpyxl/pandas 等），支持 `sharedStrings`、`inlineStr`、字符串、数值、布尔与日期样式序列（1900 日期系统并兼容 `date1904`），日期序列换算为 `YYYY-MM-DDTHH:MM:SSZ`。多于 1 个工作表报 `unsupported_xlsx`；ZIP 损坏、XML 解析失败或工作簿缺失报 `bad_xlsx`。同一逻辑内容用 XLSX 与 CSV 解析，除 `source_format` 外结果完全一致。
- 表头归一化：每个表头单元格 `strip().lower()` 后把空格与 `-` 替换为 `_`，合并连续 `_` 并去掉首尾 `_`；中文**别名**按原样比较（不转拼音、不删字）。未识别列（如 `account`、`currency`）直接忽略、不报错；同一文件内两列映射到同一规范字段报 `duplicate_column`。

### 模式判定与必需列

- 表头含 `action` 列 → **fill 模式**（逐笔成交，按时间配对为交易）。
- 否则表头含 `exit_time` 或 `exit_price` → **trade 模式**（每行一笔已平仓交易，解析器展开为一条入场 fill + 一条出场 fill）。
- 两者都不满足 → `missing_required_column`（无法判定模式）。
- trade 模式必需列：`symbol, side, entry_time, entry_price, exit_time, exit_price, quantity`。
- fill 模式必需列：`symbol, side, action, time, price, quantity`。
- 缺任一必需列报 `missing_required_column`，并在 `detail` 中列出缺失字段。

### 值归一化

- `side` 始终表示**持仓方向**（不是买卖动作）：`long/l/buy/多/做多/多头/买/买入` → `LONG`；`short/s/sell/空/做空/空头/卖/卖出` → `SHORT`；否则 `bad_side`。
- `action`（仅 fill 模式）：`open/entry/开/开仓/开多/开空/建仓` → `OPEN`；`close/exit/平/平仓/平多/平空/平掉` → `CLOSE`；否则 `bad_action`。
- `symbol`：去空白后转大写，仅支持 `NQ` / `MNQ` / `ES` / `MES`（可带一个 CME 月份码 + 1–4 位年份，正则 `^(MNQ|MES|NQ|ES)([FGHJKMNQUVXZ]\d{1,4})?$`），否则 `unsupported_symbol`。合约乘数（每点美元）：`NQ`=20、`MNQ`=2、`ES`=50、`MES`=5。
- 时间：接受 ISO-8601 `YYYY-MM-DD[T ]HH:MM:SS[.ffffff][Z|±HH:MM]`（无时区按 UTC），输出统一为 UTC `YYYY-MM-DDTHH:MM:SSZ`；trade 模式 `exit_time < entry_time` 报 `bad_timestamp`。
- 数值：`quantity` 必须为正整数（`bad_quantity`）；价格必须 > 0；`fee`/`fees` 空视为 0 且必须 ≥ 0；`stop_price`/`pnl_usd`/`r_multiple` 空视为 `null`；无法解析或越界报 `bad_number`，必需值为空报 `missing_value`。
- 量化：价格类保留 4 位小数，金额类保留 2 位小数，`r_multiple` 保留 4 位小数，一律 half-up 四舍五入。

### 去重（fill 去重）

- 每条 fill 有内容键 `(symbol, side, action, time, price, quantity, fee, stop_price)`；trade 模式按源行内容键去重。
- 同 `fill_id`（或 trade 模式同非空 `trade_id`）且内容相同 → 视为重复导出，删除后者；内容不同 → `duplicate_conflict`。
- 无 `fill_id` 的完全重复行删除后者（保留首次）；有不同非空 `fill_id` 的两条成交即使其余内容相同也**不**视为重复。
- 计数：`rows_total` 为去重前数据行数，`rows_kept` 为去重后保留的源行数，`duplicates_removed = rows_total − rows_kept`；无数据行报 `empty_file`。

### 配对：flat-to-flat、部分出场、FIFO、反手

- 全部 fill 按 `(time, phase_rank, source_row)` 升序处理：同一秒内 `CLOSE`（0）先于 `OPEN`（1），再按来源行号；同一秒内无持仓的 `CLOSE` 报 `unmatched_exit`。
- 按 `symbol` 维护 FIFO lot 队列与「flat-to-flat 周期」：空仓后的首笔 `OPEN` 开启新周期；同方向 `OPEN` 为加仓；反向 `OPEN` 为**反手**：按 FIFO 平掉 `min(q, 持仓数量)`；仅当 q > 持仓数量时，余量 q−Q 以该成交价开启新方向周期（该 fill 的 `fee` 按数量比例拆成 `close_fee` / `open_fee`，分别计入原周期与新周期）；当 q ≤ 持仓数量时只按 FIFO 减仓/平仓（`open_qty=0`，不新开仓，费用全额计入旧周期；q == Q 时旧周期结束，之后同方向 `CLOSE` 因无持仓报 `unmatched_exit`）；`CLOSE` 按 FIFO 消耗 lots，数量超过当前持仓报 `over_close`，无持仓报 `unmatched_exit`。
- 同一周期可有多笔 `OPEN` 与多笔 `CLOSE`（**部分出场**）；持仓回到 0 即周期结束并产出一笔 trade；处理结束仍未平仓的进入 `open_positions`（不进入 `trades`）。
- FIFO 毛利：LONG `(exit_price − entry_price) × qty × 乘数`，SHORT `(entry_price − exit_price) × qty × 乘数`；部分平仓后剩余 lot 保留最早未平部分的入场价，而非加权平均。
- 费用：入场费用随 lot 消耗按数量比例分摊（`alloc = quantize(剩余费用 × q / 剩余数量, 2)`，整手消耗时取剩余全部）；出场 fill 的费用全额计入本周期。`fees` = 本周期全部入场费用分摊 + 全部出场 fill 费用（含反手的 `close_fee`）。
- **`pnl_usd` 为扣除全部费用后的净已实现盈亏（gross − fees）**，保留 2 位小数。
- 聚合：`entry_price` / `exit_price` 为数量加权均价（4 位小数）；`entry_time` 为首条入场 fill 的时间，`exit_time` 为使持仓归零的最后一条出场 fill 的时间；`quantity` 为周期总入场数量。

### 止损与 R 倍数

- `stop_price`（初始止损价）取本周期入场 fills 中首个非空值；后续入场 fill 带不同止损只记 flag `stop_conflict`，不修改止损；全部入场 fill 均无止损则 `stop_price = null`。
- `r_multiple` 只由代码计算，且仅在 `stop_price` 非空且风险距离为正时给出：LONG `risk = entry_price − stop_price`、`r = (exit_price − entry_price) / risk`；SHORT `risk = stop_price − entry_price`、`r = (entry_price − exit_price) / risk`；保留 4 位小数。
- `stop_price` 为空 → `r_multiple = null`，**不得用记录中的 R 值或盈亏大小反推**；`stop_price` 方向无效（risk ≤ 0）→ `r_multiple = null` 并记 `stop_invalid`。
- 记录中的 `r_multiple` / `pnl_usd` 仅作对账：与代码计算值不一致记 `r_mismatch` / `pnl_mismatch`，代码无法算 R 但记录有值记 `r_unverifiable`；输出始终是代码计算值。flags 枚举：`r_mismatch`、`r_unverifiable`、`pnl_mismatch`、`stop_conflict`、`stop_invalid`。

## 列名别名表

下表为冻结的完整**别名**表（别名键为归一化后的形式：英文小写、空格与 `-` 转 `_`；中文别名原样比较）。未列出的列一律忽略、不报错。

| 规范字段 | 含义 | 别名（归一化键） | 适用模式 |
|---|---|---|---|
| `trade_id` | 交易编号 | `trade_id`, `trade_no`, `trade_number`, `ticket`, `ticket_id`, `交易编号`, `交易id`, `交易号`, `订单编号`, `编号` | trade / fill（fill 可选） |
| `fill_id` | 成交编号 | `fill_id`, `execution_id`, `exec_id`, `fill_no`, `成交编号`, `成交id`, `成交号`, `执行编号` | fill（trade 可选，仅用于去重） |
| `order_id` | 订单号 | `order_id`, `order_no`, `订单号`, `委托编号`, `委托号` | fill（可选） |
| `symbol` | 合约代码 | `symbol`, `ticker`, `instrument`, `contract`, `contract_symbol`, `合约`, `合约代码`, `代码`, `标的`, `品种` | trade / fill（必需） |
| `side` | 持仓方向 | `side`, `direction`, `position_side`, `方向`, `多空`, `持仓方向` | trade / fill（必需） |
| `action` | 开平 | `action`, `leg`, `leg_type`, `open_close`, `event`, `开平`, `开平标志`, `动作`, `类型` | fill（必需；存在该列即判定为 fill 模式） |
| `time` | 成交时间 | `time`, `fill_time`, `exec_time`, `trade_time`, `timestamp`, `executed_at`, `成交时间`, `时间`, `成交时刻` | fill（必需） |
| `price` | 成交价 | `price`, `fill_price`, `exec_price`, `成交价`, `成交价格`, `价格` | fill（必需） |
| `entry_time` | 开仓时间 | `entry_time`, `open_time`, `entry_time_utc`, `open_time_utc`, `entry_at`, `开仓时间`, `建仓时间`, `入场时间`, `开仓时刻` | trade（必需） |
| `entry_price` | 开仓价 | `entry_price`, `open_price`, `entry`, `avg_entry_price`, `开仓价`, `开仓价格`, `入场价`, `入场价格`, `建仓价` | trade（必需） |
| `exit_time` | 平仓时间 | `exit_time`, `close_time`, `exit_time_utc`, `close_time_utc`, `exit_at`, `平仓时间`, `离场时间`, `出场时间`, `平仓时刻` | trade（必需） |
| `exit_price` | 平仓价 | `exit_price`, `close_price`, `avg_exit_price`, `平仓价`, `平仓价格`, `离场价`, `出场价` | trade（必需） |
| `quantity` | 数量 | `quantity`, `qty`, `size`, `contracts`, `lots`, `数量`, `手数`, `张数`, `合约数` | trade / fill（必需） |
| `stop_price` | 初始止损价 | `stop_price`, `stop_loss`, `stop_loss_price`, `stop`, `sl`, `止损价`, `止损`, `止损位`, `止损价格` | trade / fill（可选） |
| `fees` | 手续费/佣金 | `fee`, `fees`, `commission`, `commissions`, `fee_usd`, `fees_usd`, `手续费`, `佣金`, `费用`, `交易费用` | trade / fill（可选，默认 0） |
| `pnl_usd` | 记录盈亏 | `pnl_usd`, `pnl`, `net_pnl`, `realized_pnl`, `profit`, `profit_usd`, `盈亏`, `已实现盈亏`, `净盈亏`, `盈亏金额` | trade / fill（可选，仅作对账） |
| `r_multiple` | 记录 R 倍数 | `r_multiple`, `r_mult`, `r_multiple_recorded`, `r`, `r倍数`, `r值` | trade / fill（可选，仅作对账） |
| `notes` | 备注 | `notes`, `note`, `remark`, `remarks`, `comment`, `memo`, `备注`, `说明`, `注释` | trade / fill（可选） |

说明：`account`、`currency` 等未列出的列不参与解析；`trades` 中每条交易还带 `root`、`fills`、`flags` 等由解析器生成的字段。

## 信息级别与边界

- **L0（记录层）**：`context` 为 `None`，或为 dict 且所有已识别键均为 `null`/空字符串。只基于交割单记录可核的内容：时间、方向、数量、加减仓、反手、部分出场、费用、净已实现盈亏，以及有止损时的 R 倍数。所有行情级判断——HTF 方向与偏见、DOL、流动性清扫、位移、IFVG/CISD 入场模型、SMT、HTF PDA、盘前情景与计划执行、真实成交滑点——因**未读取行情**而全部 `unknown` 且 `evidence_level = "unverifiable"`。L0 固定期望：27 条 `unknown/unverifiable` + 5 条 `unknown/needs_human_judgment`（主观项：AF-7、LQ-1、TIER-A+、TIER-A-、TIER-B）+ 6 条 `na/not_applicable`（AF-6、REVIEW-1..REVIEW-5）；`pass=0`、`fail=0`。
- **L1（记录 + 用户上下文）**：`context` 中任一已识别键为非空值。上下文共 17 个冻结键：`htf_bias`、`premarket_scenario`、`dol`、`dol_space`、`liquidity_sweep`、`displacement`、`entry_model`、`close_confirmation`、`stop_preset`、`stop_structural`、`in_plan`、`chase_missed`、`news_chase`、`risk_budget_defined`、`position_sized_by_risk`、`stop_moved_without_structure`、`notes`。L1 下由用户自报字段判为 pass/fail 的 13 条结论标 `evidence_level = "user_reported"`（`evidence` 含「用户自报」）、`context_assessment.verified = false`（未独立验证）；未提供对应字段的规则仍为 `unknown/unverifiable`（缺证据不默认 pass/fail）；主观 5 条恒 `unknown/needs_human_judgment`；`decision_eligible=false`（AF-6、REVIEW-2）与复盘流程规则（REVIEW-1、REVIEW-3..5）恒 `na/not_applicable`。同一 context 下盈利单与亏损单的 findings 状态必须完全相同（不得用盈亏倒推）。
- **v0 无 L2**：上下文出现 `info_level`、`ohlcv`、`market_data`、`bars` 等未列出键 → `ReviewError(code="bad_context")`，显式拒绝、不静默忽略；枚举、布尔、字符串超长等越界同样报 `bad_context`。
- **首屏声明**：报告恒定输出 `market_data_read = false`、`market_data_notice`（含「未读取行情」）、`info_level_notice`（说明 L0/L1）、`disclaimer`（含「仅供学习研究」「不构成投资建议」）、`grade`（恒「无法判定」）与 `grade_reason`（说明分档为主观评估、需人工判断，不得以盈亏或 R 倒推）。
- **9 项固定无法验证项**（L0/L1 均输出，每项含 `item`、`reason`、`required_evidence`、`context_fields`、`context_provided`；L1 下相关字段已提供的项追加「用户自报，未验证」）：HTF 方向与偏见（4H/1H 同向）；DOL（流动性目标）位置与距离；流动性清扫；位移（displacement）；入场模型（IFVG/CISD）与实体收盘确认；SMT（ES/NQ 相对强弱）；HTF PDA / 前方反向 PDA；盘前情景与计划执行；真实成交滑点与对账单级费用。
- **引用边界**：每条 Finding 的 `citations` 非空，且是 `knowledge/rules/a-plus-rubric.json` 中该规则既有引用的子集（四字段 `source_id`/`file`/`locator`/`quote` 完全相等，不新增、不改写）。引用回源校验需环境变量 `XINSHEN_CORPUS_DIR`（只读；仅用于校验规则库既有引用文字能否在语料原文中精确命中，**不读行情**、不写语料）；未设置时仍做结构与子集校验。

## 限制

- **不读取行情**：v0 不接收、不解析任何 OHLCV/K 线/截图/行情接口，不做行情级判断，`market_data_read` 恒为 `false`，无 L2 级别；行情相关规则只能输出 `unknown` 并列出需要补的证据。
- **不输出档位**：`grade` 恒为「无法判定」，不输出 A+ / A- / B 及以下，不造加权总分、不自动打分；主观项只提示「需人工判断」；`AF-6`（来源冲突）与 `REVIEW-2`（未回源）标 `na`，不用于判定。
- **不反推**：缺止损时 `r_multiple = null`；不得用盈亏、记录中的 R 或 |pnl| 大小反推止损、R 或规则状态；记录 R/pnl 仅用于对账 flag，输出始终为代码计算值。
- **品种与格式范围**：仅支持 `NQ` / `MNQ` / `ES` / `MES` 及其 CME 月份码合约；XLSX 仅支持单工作表，不解析公式与合并单元格；其他扩展名或非法 `fmt` 报 `unsupported_format`。
- **显式报错**：`LedgerError` 错误码共 18 个（`file_not_found`、`unsupported_format`、`empty_file`、`missing_required_column`、`duplicate_column`、`bad_encoding`、`bad_number`、`missing_value`、`bad_quantity`、`bad_side`、`bad_action`、`bad_timestamp`、`unsupported_symbol`、`duplicate_conflict`、`unmatched_exit`、`over_close`、`bad_xlsx`、`unsupported_xlsx`）；`ReviewError` 错误码为 `bad_context`、`bad_ledger_data`、`bad_rubric`、`template_error`、`unknown_rule`。解析失败不静默吞掉、不返回部分结果。
- **确定性与隐私**：同一输入两次运行的 JSON 与 Markdown 逐字节一致，输出不含运行时间戳、随机数、本机路径或临时目录；引擎只读本地文件，只用标准库与 `premise_distill` 包内模块，不联网、不调用 LLM；仓库不提交任何真实交割单，样例使用 2030 年虚构合成数据。
- **规则来源单一**：判定只依据小新神 Premise Trading 规则库的 38 条规则与三态判定表；不混用外部体系规则，不用通用 ICT 记忆补写。合成数据与样例只能用于流程演练，不能用于推断真实业绩。
- 本工具输出为规则对照与记录核对，仅供学习研究，**不构成投资建议**；交易有风险，任何决策与后果由使用者自行承担。

## 复现命令

在仓库根执行（Python ≥ 3.10；无需安装第三方依赖）：

```bash
# 1) 解析种子合成交割单（6 笔 trade 级记录）
PYTHONPATH=src python3 -m premise_distill.ledger --ledger evals/seed/synthetic_ledger.csv

# 2) 解析并写出解析结果 JSON
PYTHONPATH=src python3 -m premise_distill.ledger --ledger evals/seed/synthetic_ledger.csv --out parsed-ledger.json

# 3) 对种子交割单生成 L0 进场分析报告（Markdown 全文输出到 stdout）
PYTHONPATH=src python3 -m premise_distill.review.entry_review --ledger evals/seed/synthetic_ledger.csv

# 4) 重新生成样例报告（与仓库中的 examples/reports/entry-review-sample.md 逐字节一致）
PYTHONPATH=src python3 -m premise_distill.review.entry_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --out-md examples/reports/entry-review-sample.md

# 5) 同时输出报告 JSON 与 Markdown
PYTHONPATH=src python3 -m premise_distill.review.entry_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --out-json entry-review.json --out-md entry-review.md

# 6) L1：传入用户自报上下文 JSON（键见「信息级别与边界」的 17 个上下文键）
PYTHONPATH=src python3 -m premise_distill.review.entry_review \
  --ledger evals/seed/synthetic_ledger.csv --context entry-context.json --out-md entry-review-l1.md

# 7) 测试：不依赖语料环境变量；覆盖交割单解析、XLSX、规则三态与报告契约
env -u XINSHEN_CORPUS_DIR python3 -m pytest -q
python3 -m pytest tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py -q
XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder python3 -m pytest tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py -q

# 8) 引用回源校验（可选）：引用回源需 XINSHEN_CORPUS_DIR（只读，仅用于校验规则库既有引用，不读行情）
export XINSHEN_CORPUS_DIR=<只读语料目录>
PYTHONPATH=src python3 -m premise_distill.citations --cases evals/seed/citation_cases.json \
  --manifest knowledge/source_manifest.json --corpus "$XINSHEN_CORPUS_DIR"
```

样例核对：运行第 4 步后，`examples/reports/entry-review-sample.md` 应与
`render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))` 的输出逐字节一致：

```bash
PYTHONPATH=src python3 -c "from premise_distill.review import review_entry, render_markdown; import pathlib; assert render_markdown(review_entry('evals/seed/synthetic_ledger.csv')).encode() == pathlib.Path('examples/reports/entry-review-sample.md').read_bytes(); print('SAMPLE_MATCH')"
```
