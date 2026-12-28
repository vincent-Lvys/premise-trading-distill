# Iteration 5 领域审校报告（交割单解析 `ledger` + 入场复盘 `entry-review`）

- 迭代：`ITER-20261229-05-ledger-entry-review`
- 审校角色：`domain-review-iter5`（独立领域审校；不参与本迭代实现、不代签 QA）
- 审校日期：2026-12-29（初审；复审同日针对 B-1、N-1 修复后的终稿）
- 审校对象（只读）：`src/premise_distill/ledger/{__init__,__main__,aliases,constants,errors,match,parse,util,xlsx}.py`、`src/premise_distill/review/{__init__,entry_review}.py`、`templates/entry-review.md`、`docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md`、`tests/test_ledger_parse.py`、`tests/test_ledger_xlsx.py`、`tests/test_entry_review.py`、`tests/fixtures/synthetic/ledger_fill_level.csv`、`ledger_fill_level.xlsx`、`ledger_aliases.csv`、`ledger_bad_missing_column.csv`、`evals/seed/synthetic_ledger.csv`、`evals/seed/record_review_case.json`、`knowledge/rules/a-plus-rubric.json`、`docs/requirements/REQ-20261229-05-ledger-entry-review.md`（v1.0 冻结）、`docs/development-plan.md`
- 审校依据：REQ v1.0 §4.1.5、§4.1.6、§4.2.3–§4.2.7、§5 AC1–AC9、§5.1 C9；`docs/development-plan.md` §1–§3（L0/L1、A+ 条件、不反推）；`knowledge/rules/a-plus-rubric.json` 38 条规则；`knowledge/terminology.md`
- 审校声明：本报告仅覆盖领域审校范围，不代签 `qa-iter5` 的 C1–C9 执行结论与 Leader 终验。审校期间未修改任何实现、测试、模板、文档、需求、规则库、种子或夹具文件；未执行 Git 写操作；所有探针均在仓库外临时目录运行；除本报告外未写入仓库文件；全文不含本机绝对路径，未读取行情。

## 1. 审校范围与方法

1. **规则三态口径**：独立读取 `knowledge/rules/a-plus-rubric.json` 全部 38 条规则的 `rule_strength`/`decision_eligible`/`status`/`claim`，逐条对照 REQ §4.2.3 三态判定表；对 `review_entry` 在 L0、L1 全字段有利/不利上下文（FAV/ADV）、部分上下文下实际输出的 38 条 Finding 逐条核对 `status`/`evidence_level`/`citations`/`required_evidence`/`needs`/`evidence` 语义；对 13 条可判定流程规则逐分支构造 61 组探针（pass/fail/unknown 各分支）与三态表比对。
2. **不反推/不倒推**：构造缺止损、记录 R/pnl 冲突、保本止损等临时交割单探针，核对 `r_multiple` 只由代码按止损计算、记录值只触发 flag 不改变输出；核对同一上下文下盈利单与亏损单 findings 完全一致（`tests/test_entry_review.py:495` 及独立重跑）；核对 `grade` 恒「无法判定」与 `grade_reason` 措辞。
3. **信息级别边界**：核对 L0/L1 判定条件（`context` 为 None/空 dict/全 null → L0）、17 个冻结上下文键、`bad_context` 对 L2 键/未知键/非法枚举/非布尔/超长文本/非对象输入的拒绝、`context_assessment`、9 项 `unverifiable` 清单与 `context_provided` 联动、`evidence_level` 六枚举的实际使用与 `evidence` 关键词语义。
4. **交易口径与数值**：手工复算合约乘数（NQ 20、MNQ 2、ES 50、MES 5）、R 公式、FIFO、部分出场、加仓、显式同秒反手、隐式反向 OPEN（q>Q / q<Q / q==Q）、费用分摊、`pnl_usd = gross − fees`、half-up 量化；核对种子 6 笔与 `evals/seed/record_review_case.json`、样例报告、`ledger_fill_level.csv`/`.xlsx`、`ledger_aliases.csv`、既有 `tests/fixtures/synthetic/synthetic-ledger.csv` 的全部数字。
5. **文档/样例一致性与体系隔离**：比对 `docs/usage/entry-review.md` 与实现及 REQ 字面（别名表、口径、限制、复现命令）；核对 `templates/entry-review.md` 14 个冻结占位符、样例与 `render_markdown(review_entry(...))` 逐字节一致、样例结构与首屏声明；扫描全部新增交付物是否混入 Keyshotvv/Trader 温温/通用 ICT/GEX 等外部体系词与禁用词。
6. **独立复跑**：全部命令由本角色重跑（见 §6），不依赖构建方或 QA 自述；不修改任何被测文件。复审阶段对 B-1 修复（反手代码、测试、usage 文档）与 N-1 文档修订做定向核验，并重跑全部测试、夹具、探针与扫描（见 §9）。

## 2. 规则三态口径核对（规则库 / 三态表 / L0·L1 冻结期望）

### 2.1 规则库元数据与引擎映射（通过）

- rubric 38 条：`rule_strength` 硬性 17 / 建议 16 / 主观 5；`status` verified 36 / conflict 1（AF-6）/ unverified 1（REVIEW-2）；`decision_eligible=false` 仅 AF-6 与 REVIEW-2；主观 5 条为 AF-7、LQ-1、TIER-A+、TIER-A-、TIER-B；固定不适用 6 条为 AF-6、REVIEW-1、REVIEW-2、REVIEW-3、REVIEW-4、REVIEW-5。
- 在 L0、FAV、ADV 三份报告中，38 条 Finding 的 `rule_id` 顺序与 rubric 完全一致，`category`/`rule_strength`/`decision_eligible` 与 rubric 逐条相等，`required_evidence` 与 rubric 逐字一致（差异 0），`citations` 非空且是 rubric 既有引用子集（四字段完全相等，取前 2 条，无改写/新增），`status=="unknown"` 的 finding 均有非空 `needs`，非 unknown 的 `needs` 均为 null，`evidence` 关键词符合 §4.2.4（`user_reported` 含「用户自报」、`needs_human_judgment` 含「人工判断」、`not_applicable` 含「不适用」或「不用于判定」、`unverifiable` 含「无法验证/未读取行情/交割单/无法」）。
- 三态表逐分支探针：61 组（AF-1/2/3/4/5、LQ-3/4/5/6/7、RISK-1/2/3 的 pass/fail/unknown 全分支，含 AF-2 的 internal/none/too_far/too_near/unknown/unclear 组合、AF-5 的 IFVG/CISD/none/other/false/null 组合、RISK-1 三个布尔任意 false 组合与部分缺省）→ **61/61 与 REQ §4.2.3 表一致，0 mismatch**。

### 2.2 L0（无上下文，通过）

- 种子 `evals/seed/synthetic_ledger.csv` 的 L0 报告：`info_level="L0"`，38 条 Finding = **27 条 `unknown/unverifiable` + 5 条 `unknown/needs_human_judgment` + 6 条 `na/not_applicable`**；`pass=0`、`fail=0`；`summary`：`trades=6 findings=38 pass=0 fail=0 unknown=32 na=6`，`by_evidence_level={recorded:0, computed:0, user_reported:0, unverifiable:27, not_applicable:6, needs_human_judgment:5}`，`needs_human_judgment=["AF-7","LQ-1","TIER-A+","TIER-A-","TIER-B"]`，`r_defined=5`、`r_undefined=1`、`fees_usd=0.0`、`net_pnl_usd=1750.0`。
- 27 条 unverifiable 恰为 AF-1..5、LQ-2..7、IFVG-1..5、CISD-1..5、RISK-1..6（与 REQ §4.2.3「L0 冻结期望」逐项一致）；6 条 na 恰为 AF-6、REVIEW-1..5。未出现任何 `pass/fail`，未给主观项自动 pass。
- 关键语义：L0 下 RISK-2 即使交割单有止损也输出 `unknown/unverifiable`（不因「有止损」推断结构位）；AF-2/LQ-4 的 DOL 相关项不读取 trade 的 `pnl_usd`/`r_multiple` 推断盈亏比。

### 2.3 L1（FAV / ADV / 部分上下文，通过）

- **FAV**（15 个上下文键全给有利值）：`pass=13`、`fail=0`、`unknown=19`、`na=6`；`by_evidence_level={user_reported:13, unverifiable:14, not_applicable:6, needs_human_judgment:5}`。13 条 pass 恰为 **AF-1、AF-2、AF-3、AF-4、AF-5、LQ-3、LQ-4、LQ-5、LQ-6、LQ-7、RISK-1、RISK-2、RISK-3**，全部 `user_reported`；14 条 `unknown/unverifiable` 为无上下文键的 LQ-2、IFVG-1..5、CISD-1..5、RISK-4..6；5 条主观项、6 条 na 不变。
- **ADV**（15 键全给不利值）：上述 13 条全部 `fail`（`user_reported`），`pass=0`；其余 14/5/6 条与 FAV 相同。语义对照：AF-1 与 LQ-5 在 `htf_bias` ∈ {bullish, bearish} 时 pass、∈ {unclear, conflict} 时 fail；AF-2 要求 `dol=external` 且 `dol_space=enough`；AF-5 要求 `entry_model ∈ {IFVG, CISD}` 且 `close_confirmation=true`；RISK-1 三个布尔（`stop_preset`/`risk_budget_defined`/`position_sized_by_risk`）任一 false 即 fail、全 true 才 pass、缺一即 unknown；RISK-2 只认 `stop_structural`；RISK-3 只认 `stop_moved_without_structure=false`。均与规则 `claim` 语义一致，未把「主观项」或「规则库不用于判定项」判成 pass/fail。
- **部分上下文** `{"htf_bias":"bullish"}`：`pass=2`（仅 AF-1、LQ-5），`fail=0`、`unknown=30`、`na=6`；`by_evidence_level={user_reported:2, unverifiable:25, not_applicable:6, needs_human_judgment:5}`。未提供的字段保持 `unknown`，未默认 pass/fail。
- **主观项与 na 不变式**：在 None、`{"htf_bias":"bullish"}`、`{"htf_bias":"conflict","liquidity_sweep":false}` 三种上下文下，AF-7/LQ-1/TIER-A+/TIER-A-/TIER-B 恒 `unknown/needs_human_judgment` 且 `evidence` 含「人工判断」；AF-6/REVIEW-1..5 恒 `na/not_applicable` 且 `evidence` 含「不适用」或「不用于判定」。

### 2.4 固定 9 项无法验证项（通过）

- L0/L1 均输出 9 项，顺序与文本与 REQ §4.2.5 表逐字一致：HTF 方向与偏见（4H/1H 同向）；DOL（流动性目标）位置与距离；流动性清扫；位移（displacement）；入场模型（IFVG/CISD）与实体收盘确认；SMT（ES/NQ 相对强弱）；HTF PDA / 前方反向 PDA；盘前情景与计划执行；真实成交滑点与对账单级费用。
- `context_fields` 与 REQ 表一致：1→`["htf_bias"]`、2→`["dol","dol_space"]`、3→`["liquidity_sweep"]`、4→`["displacement"]`、5→`["entry_model","close_confirmation"]`、6→`[]`、7→`[]`、8→`["premarket_scenario","in_plan"]`、9→`[]`。
- `context_provided`：L0 全为 `false`；FAV 下 1–5、8 为 `true`，6/7/9 因无冻结上下文键恒 `false`；部分上下文下仅第 1 项为 `true`。L1 下每项 `reason` 含「用户自报，未验证」。L0 报告文本可检索到 `HTF`、`DOL`、`清扫`、`位移`、`IFVG`、`CISD`、`SMT`、`PDA`、`盘前`、`滑点` 全部 10 个关键词（样例中命中次数 28/17/27/15/30/36/5/19/7/1）。

## 3. 不反推、不倒推与信息级别边界

### 3.1 缺止损与记录 R/pnl 冲突（探针，通过）

在仓库外临时目录构造临时交割单（3 笔独立周期，日期不重叠；`fill_id` 各异）：

| 探针 | 输入 | 输出 `stop_price` | 输出 `pnl_usd` | 输出 `r_multiple` | `flags` |
|---|---|---|---|---|---|
| N1 | 缺止损；未填记录 R/pnl | null | 400.0（代码算） | null | `[]` |
| N2 | 缺止损；记录 R=2.0、记录 pnl=999.0 | null | 400.0（代码算，不采用 999） | null（不采用 2.0） | `["pnl_mismatch","r_unverifiable"]` |
| N3 | 止损 20990.0；记录 R=3.0、记录 pnl=797.0 | 20990.0 | 400.0（代码算） | 2.0（代码算） | `["pnl_mismatch","r_mismatch"]` |

- 缺止损（含 `stop_price` 空）→ `r_multiple=null`；记录 R 只触发 `r_unverifiable`，输出仍为 null；记录 pnl 只触发 `pnl_mismatch`，输出仍为代码计算值；有止损且记录 R 不一致时输出代码值并记 `r_mismatch`（|差| > 0.0001）。与 REQ §4.1.6 完全一致。
- 种子 SYN-0005（`stop_price` 缺失）：输出 `r_multiple=null`、`pnl_usd=300.0`、`flags=[]`；样例第 34 行 `stop_price` 与 `r_multiple` 两列均渲染为 `—`，第 37 行注明「不得反推」。

### 3.2 规则状态与盈亏无关（不倒推，通过）

- `tests/test_entry_review.py:495` `test_no_reverse_inference_from_pnl_or_r`：同一 context 下盈利单（WIN-1，R=3.0、pnl=600）与亏损单（LOSE-1，R=−2.0、pnl=−400）的 38 条 `(rule_id, status, evidence_level)` 向量与种子报告完全相同，`findings` JSON 逐字节相同；ADV 下盈利单仍 13 fail、FAV 下亏损单仍 13 pass；无止损/无 R 的亏损单也不改变任何 finding。该测试在本次全量 pytest 中通过。
- 独立探针：种子的 6 笔混合盈亏（+400/−200/+1200/0/+300/+50）在 FAV/ADV 下的 findings 状态只由 context 决定（§2.3），与各笔盈亏无关；未发现任何读取 `trades[].pnl_usd`/`r_multiple` 影响 status/evidence_level 的路径。
- 未发现「用盈亏判定 A+」「用缺失止损推断 R」「以 |pnl| 反推止损」等正向表述；相关措辞仅出现在禁止性上下文（`grade_reason`「不得以盈亏或 R 倍数倒推档位」、样例注「不得反推」、usage「不反推」）。

### 3.3 档位 `grade`（通过）

- L0、FAV、ADV、部分上下文四份报告的 `grade` 均为「无法判定」，`grade_reason` 非空且含「主观」「人工判断」，并写明「不得以盈亏或 R 倍数倒推档位」；报告不含 A+/A-/B 档位输出。`market_data_read` 恒 `false`。

### 3.4 信息级别边界与 `bad_context`（通过）

- L0 判定：`context=None`、`{}`、`{"htf_bias":None,"notes":""}` 均归为 L0（`context=null`、`context_assessment=null`）；任一已识别键非空 → L1。
- v0 无 L2、显式拒绝：12 组非法上下文全部抛 `ReviewError(code="bad_context")`，含 `info_level`/`ohlcv`/`market_data`/`bars`（L2 或行情键）、未列出键 `foo`、非法枚举 `htf_bias="up"`、布尔写成 `"yes"` 或 `1`、`notes` 501 字符、`premarket_scenario` 501 字符、非字符串 `notes=123`、非 dict（list）。无静默忽略。
- `context_assessment`（L1）：`user_reported=true`、`verified=false`、`notice` 含「未验证」、`provided_fields` 为升序非 null 键名数组、并带 `in_plan`/`stop_preset`/`premarket_scenario`/`notes` 原值；L0 为 null。
- 未发现把用户自报当已验证的处理：L1 的 13 条 pass/fail 均标 `user_reported`（非 `recorded`/`computed`），`evidence` 含「用户自报」，`context_assessment.verified=false`，9 项 unverifiable 在 L1 仍保持 `unknown/unverifiable` 并追加「用户自报，未验证」。

## 4. 交易口径与数值复核

### 4.1 合约乘数与 R 公式（通过）

- `src/premise_distill/ledger/constants.py`：NQ=20、MNQ=2、ES=50、MES=5 美元/点；符号正则 `^(MNQ|MES|NQ|ES)([FGHJKMNQUVXZ]\d{1,4})?$`；时间统一 UTC。与 REQ §4.1.3 及 usage 别名/合约说明一致。
- R 只在 `stop_price` 非空且 risk>0 时由代码计算：LONG `risk=entry−stop`、`r=(exit−entry)/risk`；SHORT `risk=stop−entry`、`r=(entry−exit)/risk`；4 位小数 half-up；`stop==entry` → `r=null` + `stop_invalid`（探针验证：`stop=21000, entry=21000` → r null、flag `stop_invalid`、pnl 400.0）。与 REQ §4.1.6 一致。

### 4.2 种子 6 笔与样例数值（通过，与 `record_review_case.json` 一致）

| trade | 方向/合约 | 价格计算（gross） | fees | 输出 `pnl_usd` | 输出 `r_multiple` |
|---|---|---|---|---|---|
| SYN-0001 | LONG NQ | (21520.25−21500.25)=20.00 点 ×1×20=400.00 | 0.00 | 400.00 | 2.0000（risk 10.00） |
| SYN-0002 | SHORT NQ | (21540.00−21550.00)=−10.00 ×1×20=−200.00 | 0.00 | −200.00 | −1.0000（risk 10.00） |
| SYN-0003 | LONG ES | (5432.50−5420.50)=12.00 ×2×50=1200.00 | 0.00 | 1200.00 | 3.0000（risk 4.00） |
| SYN-0004 | SHORT ES | (5432.00−5432.00)=0 ×1×50=0.00 | 0.00 | 0.00 | 0.0000（risk 5.00） |
| SYN-0005 | LONG NQ | (21815.00−21800.00)=15.00 ×1×20=300.00 | 0.00 | 300.00 | null（stop 缺失） |
| SYN-0006 | LONG MNQ | (22025.00−22000.00)=25.00 ×1×2=50.00 | 0.00 | 50.00 | 2.5000（risk 10.00） |

- `summary.net_pnl_usd = 400−200+1200+0+300+50 = 1750.00`；`fees_usd=0.0`；`r_defined=5`、`r_undefined=1`。样例第 30–35 行的 13 列表格数值（`400.00/2.0000`、`-200.00/-1.0000`、`1200.00/3.0000`、`0.00/0.0000`、`300.00/—`、`50.00/2.5000`）与 `evals/seed/record_review_case.json` 的期望（每点美元、点数、R）逐项吻合。

### 4.3 部分出场、FIFO、费用分摊与净盈亏（通过）

- `tests/fixtures/synthetic/ledger_fill_level.csv`：14 数据行 → `rows_total=14, rows_kept=13, duplicates_removed=1`（重复行 `F-A1` 被删后者），5 笔 trade、0 未平仓；全部日期为 2030 年虚构值。
  - **F-A（单入场 + 两笔部分出场）**：NQ LONG 2 手 @21000（fee 2.00，stop 20995）；CLOSE 1 手 @21010（fee 1.00）；CLOSE 1 手 @21020（fee 1.00）→ FIFO 两 lot 均 @21000：gross=(10+20)×1×20=600.00；fees=2.00+1.00+1.00=4.00；`pnl_usd=596.00`；`entry_price=21000.0`、`exit_price=21015.0`（数量加权）、`quantity=2`、`fees=4.0`、`r=3.0000`（risk 5.0）。
  - **F-B（2 入场 + 2 出场，FIFO）**：ES LONG 1 手 @5000（fee 0.50）+ 1 手 @5010（fee 0.50）；CLOSE 1 手 @5020（fee 0.50）+ 1 手 @5030（fee 0.50）→ FIFO 配对 (5000→5020)=20×50=1000、(5010→5030)=20×50=1000，gross 2000.00；fees=2.00；`pnl_usd=1998.00`；`entry_price=5005.0`、`exit_price=5025.0`、`stop_price=4995.0`、`r=2.0000`。
  - **F-C（显式同秒反手）**：NQ LONG 1 手 @21100（stop 21090）；14:30 同秒 `LONG CLOSE 1 @21120` 与 `SHORT OPEN 1 @21120`；14:45 `SHORT CLOSE 1 @21100` → 处理顺序 CLOSE(0) 先于 OPEN(1) → 2 笔 trade：LONG pnl 398.00 / R 2.0000 / stop 21090，SHORT pnl 398.00 / R 2.0000 / stop 21130（各 fees 2.00）。
  - **F-D（缺止损）**：MNQ LONG 2 手 @22000 → CLOSE 2 手 @22010 → gross=10×2×2=40.00、fees 0、`pnl_usd=40.00`、`r_multiple=null`。
- 既有 `tests/fixtures/synthetic/synthetic-ledger.csv`：4 笔 `pnl_usd=242.9/222.9/−229.2/−452.1`、`fees=2.1/2.1/4.2/2.1`、`r_multiple` 全 null；复算：NQ (21512.5−21500.25)×20=245−2.1=242.9；NQ SHORT (21540−21528.75)×20=225−2.1=222.9；ES (5418.25−5420.5)×2×50=−225−4.2=−229.2；ES SHORT (5432−5441)×50=−450−2.1=−452.1，均吻合；`pnl_usd` 为净已实现盈亏（gross − fees）。
- 入场费用按 lot 消耗比例分摊（整手消耗取剩余全部）、出场 fill 费用全额计入周期、反手按 `close_fee = quantize(fill.fee × closed_qty / fill.quantity, 2)`、`open_fee = fill.fee − close_fee`（`open_qty=0` 时 `close_fee = fill.fee`、`open_fee = 0`）。

### 4.4 反手：显式同秒与隐式反向 OPEN（q>Q、q<Q、q==Q 均通过；B-1 修复已复审确认）

- **显式同秒**：见 §4.3 F-C，符合 REQ「先平后开」。
- **隐式反向 OPEN，q < Q（减仓）**：探针 LONG 2 手 @21000（fee 2.00，stop 20990）；SHORT OPEN 1 手 @21020（fee 1.00）→ `trades=0`、`open_positions=1`：LONG 数量 1、`stop_price=20990.0`、`fees=1.0`（仍挂在剩余 lot 上的入场费分摊）、`realized_pnl_usd=398.0`（已平 gross 400 − 已平入场费分摊 1.0 − 出场 fill 费用 1.0）；符合 REQ §4.1.5「q ≤ Q 只是减仓（平 q，不新开）」及 OpenPosition schema。
- **隐式反向 OPEN，q == Q（仅平仓、不新开）**：探针 I1 `LONG OPEN 1 @21000 stop 20990`、I2 `SHORT OPEN 1 @21020 stop 21030` → `trades=1, open_positions=0`：LONG qty 1、`entry_price=21000.0`、`exit_price=21020.0`、`pnl_usd=400.00`、`r_multiple=2.0000`、`stop_price=20990.0`、`fills=[I1 OPEN 1] + [I2 CLOSE 1]`（I2 的 `fill_id`/`source_row` 与原始反向 OPEN 一致，整笔计为旧周期 CLOSE）。再追加 I3 `SHORT CLOSE 1 @21000` → 退出码 2、`ERROR: unmatched_exit: CLOSE fill for NQZ30 has no open position`。带费用探针（I1 fee 2.50、I2 fee 1.50）→ 1 笔 LONG：`fees=4.00`（2.50+1.50，`open_qty=0` 时 `close_fee=fill.fee`）、`pnl_usd=396.00`、`r_multiple=2.0000`、`fills=[I1 OPEN 1 fee 2.5, I2 CLOSE 1 fee 1.5]`。与 REQ §4.1.5 第 138 行一致。
- **隐式反向 OPEN，q > Q（完整反手）**：探针 LONG 1 手 @21000（fee 3.00，stop 20990）；SHORT OPEN 2 手 @21020（fee 3.00，stop 21030）；SHORT CLOSE 1 手 @21000 → 2 笔 trade：LONG gross 400.00、fees 3.00+1.50=4.50、`pnl_usd=395.50`、R 2.0000、stop 20990；SHORT entry 21020、qty 1、open_fee 1.50、gross 400.00、fees 1.50、`pnl_usd=398.50`、R 2.0000、stop 21030——平 Q 开 q−Q、费用拆分 `close_fee=1.5 / open_fee=1.5` 与 REQ 公式逐分吻合。
- 结论：三支分支均符合 REQ §4.1.5 与净头寸口径；初审 B-1 指出的「等量反向 OPEN 开新仓」问题在修复后已消除（见 §7、§9）。

### 4.5 止损取首个非空、`stop_conflict` / `stop_invalid`（通过）

- 探针：两笔加仓 OPEN 分别带 stop 20990 与 20995（其余同向 LONG 1 手 @21000、@21010，exit 21030 两手）→ `stop_price=20990.0`（取首个非空）、`flags=["stop_conflict"]`、`entry_price=21005.0`、`exit_price=21030.0`、`pnl_usd=1000.0`、`r_multiple=1.6667`（(21030−21005)/(21005−20990)=25/15）；后续入场带不同止损不修改止损，只记 flag。符合 REQ §4.1.5/§4.1.6 与 usage「止损与 R 倍数」。

### 4.6 量化（half-up，通过）

- `src/premise_distill/ledger/util.py:11-17` `quantize_places` 使用 `decimal.ROUND_HALF_UP` 并归一 `-0`；价格 4 位、金额 2 位、R 4 位；与 REQ §4.1.3 第 118 行一致。《课本》与规则库不规定工程舍入位数，此处为 REQ 冻结口径，未发现与之相反的小新神口径；`r_multiple` 按 4 位 half-up（如 25/15=1.6667）。

### 4.7 XLSX 与 CSV 等价、别名夹具与错误码（通过）

- `tests/fixtures/synthetic/ledger_fill_level.xlsx`：`source_format="xlsx"`，除 `source_format` 外与同名 CSV 的解析结果完全相等（`rows_total=14, rows_kept=13, duplicates_removed=1`，5 笔 trade 的字段逐项相同）；两份文件日期均为 2030 年合成值。
- `tests/fixtures/synthetic/ledger_aliases.csv`（中文别名表头）：4 笔 trade——A-1 ES LONG `pnl_usd=397.9`、R 2.0000（400−2.1）；A-2 NQ SHORT `200.0`、R 1.0000；A-3 MNQ LONG `79.0`、R 2.0000（80−1.0）；A-4 ES SHORT `495.8`、R 1.0000（500−4.2），与手工复算及 AC2 期望一致。
- `tests/fixtures/synthetic/ledger_bad_missing_column.csv` → `ERROR: missing_required_column: missing required column(s) for trade mode: exit_price`，退出码 2。
- 18 个 `LedgerError` 错误码在 `src/premise_distill/ledger/*.py` 中均有抛出点；`ReviewError` 5 个错误码与 usage「限制」一致。

## 5. 文档 / 样例 / 模板一致性与体系隔离

- **模板** `templates/entry-review.md`：42 行，14 个冻结占位符（`title`、`info_level`、`info_level_notice`、`market_data_notice`、`grade`、`grade_reason`、`disclaimer`、`summary_line`、`trades_table`、`findings_table`、`unknown_evidence_list`、`unverifiable_list`、`context_section`、`next_checklist`），无多余占位符；样例 8 个二级标题按序齐全（`无法验证项`→`摘要`→`交易摘要`→`规则三态核对表`→`需补充证据`→`下次检查表`→`用户上下文（L1）`→`免责声明`）。
- **样例** `examples/reports/entry-review-sample.md`：160 行、17,976 字节；与 `render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))` 的输出经 `cmp` 逐字节一致（`SAMPLE_MATCH`）；首 20 行含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证项`；含 38 个 `rule_id` 与 `SYN-0001`…`SYN-0006`；SYN-0005 的 `stop_price` 与 `r_multiple` 两列为 `—`；含「不得反推」。`record_review_case.json` 的 `expected_findings`/`expected_unverifiable`/`expected_declaration` 与报告语义一致（「未读取行情」、不构成投资建议、不得反推缺失止损/R、无行情级判断）。
- **使用说明** `docs/usage/entry-review.md`：162 行；6 个必需二级标题（`用法`、`输入格式`、`列名别名表`、`信息级别与边界`、`限制`、`复现命令`）齐全；20 个必需关键词全部出现；18 字段别名表与 REQ 冻结表一致（独立脚本核对）；L0/L1 边界、9 项 unverifiable、不反推、18 个 LedgerError 错误码、复现命令与实现一致。**复审确认 N-1 已处理**：第 101 行已改为「L1 下由用户自报字段判为 pass/fail 的 13 条结论标 `evidence_level = "user_reported"`…未提供对应字段的规则仍为 `unknown/unverifiable`；主观 5 条恒 `unknown/needs_human_judgment`；`decision_eligible=false`（AF-6、REVIEW-2）与复盘流程规则（REVIEW-1、REVIEW-3..5）恒 `na/not_applicable`」，与 FAV/ADV/部分上下文实测（13 user_reported + 14 unverifiable + 5 needs_human_judgment + 6 not_applicable）逐项一致；第 57 行已补明反手「按 FIFO 平掉 `min(q, 持仓数量)`；仅当 q > 持仓数量时余量开新周期；q ≤ 持仓数量时只减仓/平仓（`open_qty=0`，不新开仓，费用全额计入旧周期；q == Q 时旧周期结束，之后同方向 `CLOSE` 因无持仓报 `unmatched_exit`）」，与 `match.py` 修复后实现及 REQ §4.1.5 一致。
- **体系隔离与合规**：对 20 个新增/改动交付物（ledger/review 源码、模板、usage、样例、3 个测试、3 个 `ledger_*` 夹具）扫描：`Keyshotvv|温温` 外部体系词 0 命中（REQ C9 SYSRE 口径）；扩展词表 `GEX|Gamma|Max Pain|订单流|CVD|VWAP|AMD|CRT|独角兽|日经|黄金|BTC` 0 命中；禁用词（稳赚/保证胜率/保证收益/必赚/包赚/躺赚/稳赢/荐股/保本保收益）非否定语境 0 命中；未发现本机绝对路径、个人邮箱、凭据或 `xsec_token`。样例与 usage 均含「仅供学习研究」「不构成投资建议」「不承诺收益」「未读取行情」；无行情级判断、无买卖指令、无收益承诺；报告不含运行时间戳与随机顺序。

## 6. 独立复核命令与结果（复审重跑，修复后状态）

1. 全量测试：`PYTHONPATH=src env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → **282 passed, 1 warning（0 skipped）**（12.10s）。
2. 分文件：`tests/test_ledger_parse.py` 67 passed、`tests/test_ledger_xlsx.py` 13 passed、`tests/test_entry_review.py` 45 passed（合计 125）；hostile 环境 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder python3 -m pytest tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py -q` → **125 passed**（2.80s）。
3. 交割单 CLI：`PYTHONPATH=src env -u XINSHEN_CORPUS_DIR python3 -m premise_distill.ledger --ledger evals/seed/synthetic_ledger.csv` → `trades=6 open_positions=0 rows_total=6 rows_kept=6 duplicates_removed=0`。
4. 复盘 CLI（L0）：`PYTHONPATH=src env -u XINSHEN_CORPUS_DIR python3 -m premise_distill.review.entry_review --ledger evals/seed/synthetic_ledger.csv --out-json <tmp>/l0.json --out-md <tmp>/l0.md` → stdout 摘要 `info_level=L0 grade=无法判定 findings=38 pass=0 fail=0 unknown=32 na=6`；`cmp <tmp>/l0.md examples/reports/entry-review-sample.md` → 一致（17,976 字节）。
5. L0 JSON 核验：`findings=38`；`(unknown,unverifiable)=27`、`(unknown,needs_human_judgment)=5`、`(na,not_applicable)=6`；`pass=0`、`fail=0`；`grade=无法判定`；`market_data_read=false`；9 项 unverifiable 的 `context_provided` 全 `false`；`net_pnl_usd=1750.0`、`r_defined=5`、`r_undefined=1`。
6. L1 CLI（`--context <tmp>/fav.json`、`adv.json`、`partial.json`）：FAV → `pass=13 fail=0 unknown=19 na=6`（`user_reported=13`、`unverifiable=14`、`not_applicable=6`、`needs_human_judgment=5`）；ADV → `pass=0 fail=13 unknown=19 na=6`；部分上下文 → `pass=2 fail=0 unknown=30 na=6`（仅 AF-1、LQ-5 pass；仅第 1 项 unverifiable `context_provided=true`）；三者 `grade=无法判定`、`context_assessment.verified=false`。
7. 三态表分支探针：61 组 → 0 mismatch；主观 5 条 / na 6 条在 3 种上下文中不变式通过。
8. `bad_context` 探针：12 组非法上下文全部 `ReviewError(code="bad_context")`；`None`/`{}`/全 null → L0。
9. 反手探针（复审重点）：q<Q → 0 trade / 1 open（LONG 1，fees 1.0，realized 398.0）；q==Q → 1 trade LONG（400.00 / R 2.0000 / stop 20990.0 / fills I1 OPEN + I2 CLOSE），追加 I3 SHORT CLOSE → 退出码 2 `unmatched_exit`；q==Q 带费用 → 1 trade LONG（pnl 396.00、fees 4.00）；q>Q → 2 trade（395.50 / 398.50，fee split 1.5/1.5）。均符合 REQ §4.1.5。
10. 缺止损/记录冲突探针（N1/N2/N3，见 §3.1）与止损探针（`stop_conflict`：stop 20990.0、pnl 1000.0、R 1.6667；`stop_invalid`：R null、flag `stop_invalid`）。
11. 夹具解析：`ledger_fill_level.csv` 与 `.xlsx` 均 `rows_total=14 rows_kept=13 duplicates_removed=1`、5 笔 trade、0 未平仓、除 `source_format` 外相等；`ledger_aliases.csv` 4 笔（397.9/2.0、200.0/1.0、79.0/2.0、495.8/1.0）；`synthetic-ledger.csv` 4 笔（242.9/222.9/−229.2/−452.1，fees 2.1/2.1/4.2/2.1）；种子 6 笔与 §4.2 一致。
12. 规则库对照脚本：38 条 Finding 的 `rule_id` 顺序=rubric 顺序；`citations` 子集/`required_evidence` 逐字/元数据三字段 0 差异。

## 7. 发现与处置

### B-1（初审阻塞项；已修复并关闭）

- **初审发现**：`src/premise_distill/ledger/match.py`（原 269–273 行）的 `else`（`fill.quantity == position_qty`）分支写成 `close_qty = position_qty; open_qty = fill.quantity`（先平旧周期、再以全部数量开启新方向周期），与 REQ §4.1.5 第 138 行「`fill.quantity <= 持仓数量` 时**不**开启新仓，`open_qty = 0`，该 fill 全部视为旧周期的一笔 `CLOSE`」「q ≤ Q 只是减仓（平 q，不新开）」相反；`tests/test_ledger_parse.py:330-351` 把错误行为固化为「两笔各 400」；`docs/usage/entry-review.md:57` 未明示 q ≤ Q 语义。初审探针（LONG OPEN 1@21000 stop 20990；SHORT OPEN 1@21020 stop 21030）实测 2 笔 trade、并多出 SHORT 止损 21030。
- **修复核验（复审独立读取并重跑）**：
  - 代码：`src/premise_distill/ledger/match.py:259-287` 已合并为 `if fill.quantity <= position_qty: close_qty = fill.quantity; open_qty = 0`（第 265–267 行）；`if open_qty == 0: close_fee = fill.fee; open_fee = Decimal("0")`（第 271–273 行）；旧周期归零后 `_finalize_trade` 并移除 active（第 280–282 行）；仅 `open_qty > 0` 才开新周期（第 283–287 行）；不实注释已删除，改为引用 REQ §4.1.5。
  - 测试：`tests/test_ledger_parse.py:330-374` `test_implicit_reversal_opposite_open_equal_quantity` 已改为断言仅 1 笔 LONG trade（`pnl_usd=400.0`、`r_multiple=2.0`、`stop_price=20990.0`、`quantity=1`、`fills` 为 I1 OPEN 1 与 I2 CLOSE 1 且 `fill_id`/`source_row` 对应），并追加 I3 SHORT CLOSE 场景断言 `LedgerError(code="unmatched_exit")`；`test_reversal_larger_fill_splits_fee_and_opens_remainder`（第 377 行起）与 `test_reversal_smaller_fill_reduces_position_only`（第 416 行起）仍通过。
  - 文档：`docs/usage/entry-review.md:57` 已补「按 FIFO 平掉 `min(q, 持仓数量)`；仅当 q > 持仓数量时余量开新周期；q ≤ 持仓数量时只减仓/平仓（`open_qty=0`，不新开仓，费用全额计入旧周期；q == Q 时旧周期结束，之后同方向 `CLOSE` 因无持仓报 `unmatched_exit`）」。
  - 探针（§4.4、§6 第 9 项）：q==Q → 1 笔 LONG（400.00 / R 2.0000 / stop 20990.0），追加 SHORT CLOSE → `unmatched_exit`；q==Q 带费用 → pnl 396.00、fees 4.00；q<Q 减仓、q>Q 拆分与初审一致；`ledger_fill_level.csv/.xlsx`、种子、FIFO、费用、显式同秒反手、`synthetic-ledger.csv` 数值与初审一致（无回归）。
- **状态**：关闭。

### N-1（初审非阻塞项；已处理并关闭）

- **初审发现**：`docs/usage/entry-review.md:101`「所有 L1 结论标 `evidence_level = "user_reported"`」过宽；L1 实际为 13 `user_reported`（pass/fail）+ 14 `unverifiable` + 5 `needs_human_judgment` + 6 `not_applicable`。
- **修复核验（复审）**：第 101 行已改为「L1 下由用户自报字段判为 pass/fail 的 13 条结论标 `evidence_level = "user_reported"`（`evidence` 含「用户自报」）…未提供对应字段的规则仍为 `unknown/unverifiable`（缺证据不默认 pass/fail）；主观 5 条恒 `unknown/needs_human_judgment`；`decision_eligible=false`（AF-6、REVIEW-2）与复盘流程规则（REVIEW-1、REVIEW-3..5）恒 `na/not_applicable`」；与 FAV/ADV/部分上下文实测（§2.3）逐项一致。
- **状态**：关闭。

## 8. 初审记录摘要（历史，均已关闭）

- 初审共记录阻塞项 1 条（B-1）与非阻塞项 1 条（N-1），并已按流程通知 Leader 交由 `build-ledger-iter5` 修复；修复后由本角色独立复审（不依赖构建方自述）。B-1、N-1 的原始问题描述与修复核验见 §7，复审过程见 §9。初审时其余领域核对项（规则三态口径、不反推/不倒推、L0/L1 边界与 `bad_context`、9 项 unverifiable、乘数与 R/FIFO/部分出场/费用/净盈亏/half-up、样例与文档一致性、体系隔离）均通过。

## 9. 复审记录（2026-12-29）

- **复审触发**：Leader 通知 B-1、N-1 已修复；本角色独立复核修复后的文件与运行时行为。
- **独立复核结果**（全部由本角色重跑）：
  1. 代码读取：`match.py:259-287` 的 `<=` 合并分支、`open_qty == 0` 费用分支、`_finalize_trade`/active 清理与 `open_qty > 0` 新周期分支均与 REQ §4.1.5 一致；无等量开新仓路径残留。
  2. 测试读取：`test_ledger_parse.py:330-374` 已断言 1 笔 LONG + `unmatched_exit`；测试总数 67（parse）/13（xlsx）/45（review）= 125，全量 282 passed、0 skipped、hostile 环境 125 passed。
  3. 反手探针：q<Q（0 trade、1 open、fees 1.0、realized 398.0）、q==Q（1 trade 400.00/R 2.0000/stop 20990.0；追加 CLOSE → exit 2 `unmatched_exit`；带费用 pnl 396.00/fees 4.00）、q>Q（2 trade 395.50/398.50、fee split 1.5/1.5）——均符合 REQ §4.1.5。
  4. 回归：`ledger_fill_level.csv/.xlsx`（14/13/1、5 trades、596.0/1998.0/398.0/398.0/40.0、CSV≡XLSX）、`ledger_aliases.csv`（4 trades 397.9/200.0/79.0/495.8）、`synthetic-ledger.csv`（4 trades 242.9/222.9/−229.2/−452.1，R 全 null）、种子 6 笔（400/−200/1200/0/300/50，R 2.0/−1.0/3.0/0.0/null/2.5，net 1750.0）与初审完全一致；样例逐字节一致（`SAMPLE_MATCH`）。
  5. 规则三态：L0 27/5/6（pass=0 fail=0）、FAV 13 pass、ADV 13 fail、部分上下文 2 pass（AF-1、LQ-5）、61 组分枝探针 0 mismatch、12 组 `bad_context` 全拒绝、9 项 unverifiable 与 `context_provided` 联动、rubric 元数据/引用子集/`required_evidence` 0 差异——均与初审一致。
  6. 不反推：N1/N2/N3 探针、`stop_conflict`/`stop_invalid` 探针与初审一致；`test_no_reverse_inference_from_pnl_or_r` 通过。
  7. 文档：`docs/usage/entry-review.md` 第 57、101 行修订与实现/REQ 一致；行数 162，6 个必需标题与 20 个关键词齐全。
  8. 体系隔离/合规：20 个新增/改动文件扫描 0 命中（外部体系词、扩展词表、禁用词、本机路径/邮箱/凭据）。
  9. 新发现问题：无阻塞项；未发现需记录的新非阻塞项。
- **复审结论**：B-1 修复正确、无回归；N-1 已按建议改写；无新增阻塞项；全部领域核对项通过。

## 10. 最终结论（复审）

- **最终结论：通过**（2026-12-29，`domain-review-iter5`，领域审校范围，复审）。
- 汇总：通过：领域审校 1 项；阻塞项：0；驳回：0。
- 说明：初审阻塞项 1 条（B-1，已关闭）、非阻塞 1 条（N-1，已处理）；复审独立重跑确认 `match.py:259-287` 的 q ≤ Q 反手口径与 REQ §4.1.5 一致（q==Q → 1 笔 LONG、追加 CLOSE → `unmatched_exit`），无回归；规则三态口径、不反推/不倒推、L0/L1 边界、9 项 unverifiable、交易数值、样例/文档一致性与体系隔离全部通过。本报告为复审后的定稿结论，不代签 `qa-iter5` 的 C1–C9 执行结论与 Leader 终验。

---

审校角色：`domain-review-iter5`　　日期：2026-12-29
