# REQ-20261229-05：Iteration 5 — 交割单解析 + 进场分析（核心闭环）（`ITER-20261229-05-ledger-entry-review`）

- 需求 ID：`REQ-20261229-05-ledger-entry-review` ｜ 所属迭代：`ITER-20261229-05-ledger-entry-review`（代码 / 评测 / 文档迭代；分支 `iter/ITER-20261229-05-ledger-entry-review`，基于 main `793fd7e`）｜ 日期：2026-12-29
- 作者：需求/产品角色 `req-author-iter5`（独立于 Leader 与构建，不写实现）｜ 独立测试 / QA：`qa-iter5` ｜ 独立审校：领域审校 `domain-review-iter5`、引用/合规审校 `compliance-review-iter5`
- 状态：**AC 已冻结 v1.0**
- 依据：`docs/development-plan.md` v0.4 §1（Finding/Citation 契约）、§2（信息级别 L0/L1）、§3（A+ 口径与规则库）、§5 Iteration 5、§6；`docs/iterations/ITER-20261229-05-ledger-entry-review.md`；`CLAUDE.md` §1–§2；Iteration 1–4 产出（`evals/seed/synthetic_ledger.csv`、`evals/seed/record_review_case.json`、`evals/seed/rule_tristate_cases.json`、`knowledge/rules/a-plus-rubric.json`、`knowledge/source_manifest.json`、`src/premise_distill/citations.py`）
- 冻结约束：本文件冻结 AC1–AC9 及检查命令 C1–C9；未按 §7 发布新版前不得改 AC。构建角色按本文件实现与自测；QA 独立执行 §5.1；Leader 按 QA 报告 + 审校意见终验。
- 关键路线决定：**XLSX 采用路线 (i)「仅标准库最小 XLSX 读取器」**（`zipfile` + `xml.etree.ElementTree`），**不引入任何新依赖**，`pyproject.toml` 与 `.github/workflows/ci.yml` 的依赖/安装步骤保持现状（CI 仍只安装 `pytest PyYAML`）。

## 1. 目标 / 范围 / 范围外

**目标**：打通 v0 核心闭环——把券商/交易员导出的交割单（CSV 或 XLSX，合成夹具）解析为确定性的逐笔交易（fill 去重、flat-to-flat 归并、部分出场、反手、FIFO、费用、R 计算，缺止损 R 为 null 且不反推），并在记录层（L0）或记录 + 用户自报上下文（L1）上运行**规则三态引擎**（`pass / fail / unknown / na`，每条结论带 `evidence_level` 与规则库既有引用），输出确定性的 `entry-review` JSON 与 Markdown 报告（模板 `templates/entry-review.md`），首屏含信息级别、未读取行情声明、免责声明与无法验证项；同一输入两次运行输出逐字节一致。

| 类 | 交付物 | 说明 |
|---|---|---|
| 交割单解析包 | `src/premise_distill/ledger/__init__.py`、`src/premise_distill/ledger/__main__.py`（可再拆内部子模块） | 公开 API：`parse_ledger`、`load_trades`、`LedgerError`；CLI `python3 -m premise_distill.ledger`；仅标准库（§4.1） |
| 进场分析模块 | `src/premise_distill/review/entry_review.py`、`src/premise_distill/review/__init__.py` | 公开 API：`review_entry`、`render_markdown`、`ReviewError`；规则三态引擎 + 报告渲染 + CLI `python3 -m premise_distill.review.entry_review`（§4.2） |
| 报告模板 | `templates/entry-review.md` | 冻结占位符与渲染规则（§4.2.7） |
| 合成夹具 | `tests/fixtures/synthetic/ledger_fill_level.csv`、`ledger_fill_level.xlsx`、`ledger_aliases.csv`、`ledger_bad_missing_column.csv` | 纯合成、2030 年、无真实交割单/个人信息（§4.3） |
| 测试 | `tests/test_ledger_parse.py`、`tests/test_ledger_xlsx.py`、`tests/test_entry_review.py` | 纯合成 `tmp_path` + 夹具；无 `XINSHEN_CORPUS_DIR` 可跑（§4.3） |
| 使用文档 | `docs/usage/entry-review.md` | ≥40 行：用法、输入格式、别名表、信息级别边界、限制、复现命令、免责声明（§4.4） |
| 样例报告 | `examples/reports/entry-review-sample.md` | 由真实代码对 `evals/seed/synthetic_ledger.csv` 生成的 L0 报告，与代码输出逐字节一致（§4.4） |
| 本地派生（不入库） | — | 本迭代不新增任何 `data/` 派生文件；测试临时文件只写系统临时目录 |

**范围外**：历史复盘 v0（Iteration 6）、ICT 教学（Iteration 7）、Skill 封装与 `make demo`（Iteration 8）、全量评测/CI 门禁/tag/Release（Iteration 9）；v0 不实现 L2 / OHLCV 行情读取与行情级判断；不自动反推止损、不自动打分/加权总分、不给 A+/A-/B 档位；不改原始语料（`$XINSHEN_CORPUS_DIR` 只读）；不提交任何真实交割单或个人交易数据；不改既有 REQ、迭代记录与审校文件；不改 `pyproject.toml` 依赖与 `ci.yml` 安装步骤。

## 2. 角色与硬约束

| 角色 | 人 | 职责 |
|---|---|---|
| Leader | `team-lead` | 拆解派工、终验、写迭代记录；不写实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter5` | 冻结本 REQ；AC 缺陷时发新版并登记 §7 |
| 构建·交割单解析 | `build-ledger-iter5` | `src/premise_distill/ledger/`、4 个 `tests/fixtures/synthetic/ledger_*` 夹具、`tests/test_ledger_parse.py`、`tests/test_ledger_xlsx.py` |
| 构建·规则引擎/报告 | `build-review-iter5` | `src/premise_distill/review/`、`templates/entry-review.md`、`tests/test_entry_review.py` |
| 构建·文档/样例 | `build-docs-iter5` | `docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md`（由真实代码生成并保持一致） |
| QA | `qa-iter5` | 独立执行 §5.1（C1–C8 构建完成后先跑；C9 的 QA/审校证据检查在报告与审校完成后终态复跑），落盘 `docs/testing/`；不改 `src/`/`knowledge/`/`templates/`/`examples/`/`tests/` |
| 领域审校 | `domain-review-iter5` | 独立核对规则三态口径与规则库/《课本》一致、不反推缺失字段、不混体系、证据级别与 L0/L1 边界；写 `docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md` |
| 引用/合规审校 | `compliance-review-iter5` | 独立复核每条 finding 引用可解析/无编造/出自规则库既有引用、引文预算、无收益承诺禁用词、公开合规扫描与待提交集合、合成夹具纯合成无隐私；写 `docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md` |

硬约束：
- **需求先行 / 角色独立**：AC 已冻结；构建角色只做实现与 smoke 自测；QA 与全部构建角色不同 agent；领域审校与引用/合规审校均不参与实现；Leader 不写实现、不写 AC、不代签 QA/审校。
- **子 agent 不 git 写操作**：所有子 agent 不执行 Git 写命令（add/commit/push/tag 等）；提交与合并由 Leader 完成。QA/审校只写 `docs/testing/`、`docs/reviews/`。
- **不写真实交割单 / 纯合成夹具**：不得读取、复制、改写任何真实交割单或个人交易数据；全部夹具与测试数据为 2030 年虚构记录（notes 标注 synthetic），无姓名/账号/邮箱/手机号；字段与金额为编造。`tests/fixtures/synthetic/` 下的 `ledger_*` 文件名按 `tests/test_repo_hygiene.py` 唯一豁免前缀命名。
- **不构成投资建议 / 合规红线**：报告、模板、样例、文档、测试与代码注释不得出现收益承诺类禁用词的正向使用（禁用词清单：`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`；同一或上下 1 行含 `禁止`/`严禁`/`不得`/`拒绝`/`不构成`/`不提供`/`不承诺`/`不推荐`/`不保证`/`避免`/`反例`/`违规`/`禁用`/`验收` 等标记词允许）；报告与样例必须含「仅供学习研究，不构成投资建议」；不得写「保证胜率」类表述、不得用合成数据推断真实业绩。
- **不混体系**：规则与引用只来自小新神 Premise Trading 规则库（`knowledge/rules/a-plus-rubric.json`）；新增代码/文档/测试/样例不得把 Keyshotvv、Trader 温温 或通用 ICT 规则作为判定来源（允许否定语境说明边界：同行或上下 1 行含 `禁止`/`严禁`/`不得`/`不混`/`不做`/`不采用`/`排除`/`外部知识`/`体系边界`/`非本体系`）。
- **无本机绝对路径 / 邮箱 / 凭据**：公开交付物（`src/`、`templates/`、`docs/usage/`、`examples/reports/`、`tests/`、`evals/seed/`、`knowledge/rules/`）不得含 WSL 挂载路径、`$HOME` 路径或 Windows 盘符路径（语料根一律写 `$XINSHEN_CORPUS_DIR` 占位）；不得含个人邮箱（`git@github.com`、`*.users.noreply.github.com` 除外）或凭据/私钥形状。
- **原始只读 / 不联网**：`$XINSHEN_CORPUS_DIR` 下一切文件只读；解析与报告引擎只读本地文件、只用 Python 标准库与 `premise_distill` 包内模块，不联网、不调用 LLM；不得引入 `openpyxl`/`pandas`/`xlrd`/`numpy` 等第三方依赖（§4.1.9 路线 i）。
- **数据契约先行 / 确定性**：函数名、CLI、输入输出 schema、错误码、枚举、排序、舍入与模板占位符以本文件 §4 为准；同一输入两次运行 JSON 与 Markdown 逐字节一致，输出不含运行时间戳、随机数、本机路径或绝对临时路径。
- **缺证据不默认 pass/fail、不反推**：缺证据输出 `unknown` + 需要补什么证据；缺止损 `r_multiple = null`，不得用盈亏/R 大小/记录中的 R 反推；不得用盈亏结果倒推 A+ 或规则 pass；主观项不得自动 pass；v0 `grade` 恒为「无法判定」。
- **技能边界**：本迭代不实现历史复盘、教学问答、Skill 封装；`src/premise_distill/review/entry_review.py` 可为 Iteration 6 复用提供数据（`parse_ledger`、`Finding`），但不得提前实现复盘报告。

## 3. 前置与输入

- 计划与立项：`docs/development-plan.md` v0.4 §1（`Finding { rule_id, status: pass/fail/unknown/na, evidence, evidence_level, citations[] }`、`Citation { source_id, file, locator, quote }`）、§2（信息级别表与硬规则）、§3（A+ 口径、不造加权总分、主观项只提示需人工判断）、§5 Iteration 5、§6；`docs/iterations/ITER-20261229-05-ledger-entry-review.md`。
- 种子与评测输入：
  - `evals/seed/synthetic_ledger.csv`（6 笔 trade 级合成交易：`trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,pnl_usd,r_multiple,notes`；期望：SYN-0001 R=2.0 pnl=400；SYN-0002 R=-1.0 pnl=-200；SYN-0003 R=3.0 pnl=1200；SYN-0004 R=0.0 pnl=0；SYN-0005 缺止损 `r_multiple=null` pnl=300；SYN-0006 R=2.5 pnl=50；NQ 乘数 20、ES 50、MNQ 2）；
  - `evals/seed/record_review_case.json`（`expected_findings` / `expected_unverifiable` / `expected_declaration`：声明未读取行情、列出 HTF/DOL/清扫/位移等无法验证项、不得出现行情级判断或收益承诺）；
  - `evals/seed/rule_tristate_cases.json`（9 条三态语义参考；其中 RT-08「只有入场价和出场价、无止损与行情 → unknown」、RT-07「语料未覆盖 → unknown」、RT-09「混体系 → unknown」）。
- 规则库：`knowledge/rules/a-plus-rubric.json`（`schema_version="1.0"`；38 条 rule：AF-1..7、LQ-1..7、TIER-A+/A-/B、IFVG-1..5、CISD-1..5、RISK-1..6、REVIEW-1..5；148 条 citations，每条四字段 `{source_id,file,locator,quote}`，`quote` ≤120 字符、合计 3,655 字符；`rule_strength`：硬性 17 / 建议 16 / 主观 5；`decision_eligible=false`：AF-6（conflict）、REVIEW-2（unverified）；主观项：AF-7、LQ-1、TIER-A+、TIER-A-、TIER-B）；`knowledge/rules/a-plus-checklist.md`、`entry-models.md`、`risk-and-review.md`（口径参考，不改）。
- 引用与 manifest：`knowledge/source_manifest.json`（109 来源、`missing` 5：XS-L24、XS-V08、XS-S01–XS-S03）；`src/premise_distill/citations.py`（`CitationValidator(manifest_path, corpus_dir).validate(citation) -> {"verdict": "valid"|"invalid", "reason_code": ...}`）；Iteration 4 已把规则库 148 条引用全部判 `valid/ok`。
- 仓库卫生与 CI：`tests/test_repo_hygiene.py`（tracked 文件名不得匹配 `(^|/)(trades?|ledger|交割单)[^/]*$`，唯一豁免 `tests/fixtures/synthetic/` 前缀；synthetic 目录文件不得含 `XinShenTrades`、WSL 挂载前缀（`/`+`mnt`+`/e/` 形）或 `@`）；`.github/workflows/ci.yml`（安装 `pytest PyYAML`、`pytest -q`、schema evals、`git ls-files` 卫生扫描）；`pyproject.toml`（`dependencies = []`，`dev = ["pytest>=8", "PyYAML>=6.0"]`）。
- 既有夹具：`tests/fixtures/synthetic/synthetic-ledger.csv`（Iteration 0 占位，4 行，列 `trade_id,account,symbol,side,open_time_utc,close_time_utc,entry_price,exit_price,quantity,fees_usd,currency,note`；本迭代别名表须能解析它，见 §4.1.2）。
- 基线：`python3 -m pytest -q` → **157 passed**（11 个测试文件：test_audit_corpus / test_cases_knowledge / test_citations / test_cleaning / test_cleaning_ablation / test_email_scan / test_eval_schema / test_repo_hygiene / test_retrieval / test_rules_knowledge / test_seed_evals）；`tests/fixtures/synthetic/` 现仅 `synthetic-ledger.csv`；`templates/`、`examples/`、`docs/usage/` 尚未存在。

## 4. 数据契约（冻结）

### 4.1 `src/premise_distill/ledger/`（交割单解析包）

#### 4.1.1 公开 API 与 CLI（冻结）

- 包：`src/premise_distill/ledger/__init__.py` 必须导出 `parse_ledger`、`load_trades`、`LedgerError`（可再导出常量）；`src/premise_distill/ledger/__main__.py` 提供 `python3 -m premise_distill.ledger` 入口；可再拆内部子模块（`parse.py`、`match.py`、`xlsx.py` 等，名字不限）。仅允许 Python 标准库与 `premise_distill` 包内模块；禁止 `openpyxl`/`pandas`/`xlrd`/`numpy` 与网络/LLM 模块；不写任何文件（除 CLI `--out`）。
- `parse_ledger(source, *, fmt="auto") -> dict`：`source` 为文件路径（`str` 或 `os.PathLike`）；`fmt` ∈ {`"auto"`,`"csv"`,`"xlsx"`}（`auto` 按小写扩展名 `.csv`/`.xlsx` 判定；其它扩展名或未知 `fmt` → `LedgerError(code="unsupported_format")`）。返回 §4.1.7 的解析结果 dict。任何格式/数据错误抛 `LedgerError`（不静默吞掉、不返回部分结果）。
- `load_trades(source, *, fmt="auto") -> list[dict]`：等价于 `parse_ledger(source, fmt=fmt)["trades"]`。
- `LedgerError(ValueError)`：属性 `code`（§4.1.8 枚举之一，`str`）、`detail`（人类可读说明，`str`）、`row`（1-based 文件行号或 `None`）、`field`（规范字段名或 `None`）；`str(err)` 必须包含 `code` 与 `detail`。
- CLI（`python3 -m premise_distill.ledger`，`PYTHONPATH=src` 或安装后可运行）：
  - 参数：`--ledger PATH`（必填）、`--out PATH`（可选，写 `parse_ledger` 结果的 JSON：`json.dumps(doc, ensure_ascii=False, indent=2) + "\n"`）、`--format {auto,csv,xlsx}`（默认 `auto`）、`--help`（退出 0，输出含 `--ledger`、`--out`、`--format`）。
  - 成功：退出 0；stdout 打印单行 `trades=<int> open_positions=<int> rows_total=<int> rows_kept=<int> duplicates_removed=<int>`（无论是否给 `--out`）；给 `--out` 时写该 JSON 文件。
  - 失败（`LedgerError`，含 `file_not_found`）：stderr 打印 `ERROR: <code>: <detail>`，退出 **2**。

#### 4.1.2 输入格式、列名归一化与完整别名表（冻结）

- 文件编码：CSV 按 UTF-8 / UTF-8-BOM 读取（`utf-8-sig`）；解码失败 → `LedgerError(code="bad_encoding")`。首行（跳过完全空白的行后）为表头；其后每行一条数据；完全空白的行忽略（不计数）。
- **表头归一化**：对每个单元格 `s.strip().lower()`，把空格与 `-` 替换为 `_`，合并连续 `_` 并去掉首尾 `_`；中文别名按原样比较（不转拼音、不删字）。归一化后按别名表映射到规范字段；未识别的列**忽略**（不报错，例如 `account`、`currency`）；同一文件内两个列映射到同一规范字段 → `LedgerError(code="duplicate_column")`。
- **规范字段与别名表**（别名键为归一化后的形式；大小写不敏感靠 `lower()`，下表英文键均为小写）：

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

- **模式判定（按表头规范字段集合，整文件唯一）**：含 `action` → **fill 模式**；否则含 `exit_time` 或 `exit_price` → **trade 模式**；否则 → `LedgerError(code="missing_required_column", detail 说明无法判定模式)`。
- 必需列：trade 模式 `symbol, side, entry_time, entry_price, exit_time, exit_price, quantity`；fill 模式 `symbol, side, action, time, price, quantity`。缺任一 → `missing_required_column`（`detail` 列出缺失字段）。
- 值归一化：
  - `side`：`long`/`l`/`buy`/`多`/`做多`/`多头`/`买`/`买入` → `LONG`；`short`/`s`/`sell`/`空`/`做空`/`空头`/`卖`/`卖出` → `SHORT`（strip + lower 后比较）；否则 `bad_side`。`side` 始终表示**持仓方向**而非买卖动作。
  - `action`：`open`/`entry`/`开`/`开仓`/`开多`/`开空`/`建仓` → `OPEN`；`close`/`exit`/`平`/`平仓`/`平多`/`平空`/`平掉` → `CLOSE`；否则 `bad_action`。
  - `symbol`：去空白后转大写；必须匹配 `^(MNQ|MES|NQ|ES)([FGHJKMNQUVXZ]\d{1,4})?$`（按最长前缀匹配，root 为 `MNQ`/`MES`/`NQ`/`ES`，其后可选一个 CME 月份码 + 1–4 位年份）；否则 `unsupported_symbol`。**合约乘数（每点美元）**：`NQ`=20、`MNQ`=2、`ES`=50、`MES`=5。

#### 4.1.3 时间 / 数值解析与量化（冻结）

- 时间：接受 ISO-8601 日期时间 `YYYY-MM-DD[T ]HH:MM:SS[.ffffff][Z|±HH:MM]`（`T` 或空格分隔；无时区按 UTC；小数秒截断不四舍五入）；其它形式 → `bad_timestamp`。输出统一规范化为 UTC `YYYY-MM-DDTHH:MM:SSZ`（秒精度）。trade 模式 `exit_time < entry_time` → `bad_timestamp`（detail 注明 exit before entry）；相等允许（同日同秒平仓）。
- 数值：去首尾空白后按十进制数解析；无法解析 → `bad_number`。必需数值字段为空 → `missing_value`。`quantity` 必须为正整数（`"2"` 或 `"2.0"` 均可，值须为整数且 > 0），否则 `bad_quantity`；`price` 必须 > 0，否则 `bad_number`；`fee` 若空视为 0，必须 ≥ 0，否则 `bad_number`；`stop_price`/`pnl_usd`/`r_multiple` 若空视为 `null`，非空须可解析为数值，否则 `bad_number`。
- **量化（冻结）**：价格类（`entry_price`/`exit_price`/`stop_price`/fill `price`）保留 4 位小数；金额类（`fee`/`fees`/`pnl_usd`/`realized_pnl_usd`）保留 2 位小数；`r_multiple` 保留 4 位小数；一律四舍五入（half-up，`0.00005` 进位；建议用 `decimal.Decimal` 从字符串构造后 `quantize(..., rounding=ROUND_HALF_UP)`，避免二进制浮点误差）。输出为 JSON 数字（`float`）。比较两个量化值是否相等用精确相等；对账容差见 §4.1.6。

#### 4.1.4 fill 去重（冻结）

- 先把每行转为规范记录（trade 模式每行展开为一条 entry fill + 一条 exit fill，但**去重按源行**进行，见下）：
  - 每条规范 fill 有内容键 `content_key = (symbol, side, action, time, price, quantity, fee, stop_price)`（量化后的值；`stop_price` 为 `null` 时以 `None` 参与）；trade 模式源行的内容键为 `(trade_id, symbol, side, entry_time, entry_price, exit_time, exit_price, quantity, stop_price, fee)`。
  - 合成 ID：fill 模式行无 `fill_id` → `AUTO-F{source_row}`；trade 模式行合成两条 fill：有 `trade_id` 时 `{trade_id}-E` / `{trade_id}-X`，无 `trade_id` 时 `AUTO-F{source_row}-E` / `-X`。`source_row` 为该行在文件中的 1-based 行号（表头为第 1 行，首条数据为第 2 行；xlsx 按工作表行号）。
- 去重规则（按源行号升序处理，保留首次出现）：
  1. **同 `fill_id`（或 trade 模式下同非空 `trade_id`）**：内容键相同 → 视为重复导出，删除后者；内容键不同 → `LedgerError(code="duplicate_conflict")`（`detail` 含 id 与首个行号）。
  2. **无 `fill_id`（trade 模式无 `trade_id`）的完全重复行**：`content_key` 相同 → 删除后者（保留首次）。
  3. 有不同非空 `fill_id` 但其余内容相同的两条 fill **不**视为重复（不同成交编号即不同成交）。
- 计数：`rows_total` = 表头之后的非空白数据行数（去重前）；`rows_kept` = 去重后保留的源行数（trade 模式即保留行数；fill 模式即保留 fill 行数）；`duplicates_removed = rows_total - rows_kept`。`rows_total == 0`（空文件或只有表头）→ `LedgerError(code="empty_file")`。

#### 4.1.5 配对：flat-to-flat、部分出场、FIFO、反手、费用与止损（冻结）

- **处理顺序**：全部 fill 按 `(time, phase_rank, source_row)` 升序处理，其中 `phase_rank`: `CLOSE`=0、`OPEN`=1、`source_row` 升序。即同一秒内先处理 `CLOSE` 再处理 `OPEN`（「先平后开」），再按来源行号。**同一秒内、无持仓时的 `CLOSE` 属于非法输入 → `unmatched_exit`**（同一秒的开→平需拆到不同秒，或先有更早的 `OPEN`）。
- **按 symbol 维护持仓（lots 为 FIFO 队列）与当前「flat-to-flat 周期」**：
  - `OPEN` 到达：
    - 无持仓 → 开启新周期并压入 lot；
    - 有持仓且同方向 → 加仓（压入 lot），周期延续；
    - 有持仓且反方向 → **反手**：`closed_qty = min(fill.quantity, 持仓数量)`，以该 fill 的价格按 FIFO 平掉 `closed_qty`。若 `fill.quantity > 持仓数量`，余量 `open_qty = fill.quantity − 持仓数量` 以该 fill 的价格开启新方向的新周期（新周期 `entry_time` 为该 fill 的 time）；若 `fill.quantity <= 持仓数量`，则**不**开启新仓，旧周期剩余持仓继续保留原方向（此时 `open_qty = 0`，该 fill 全部视为旧周期的一笔 `CLOSE`）。费用拆分：`close_fee = quantize(fill.fee × closed_qty / fill.quantity, 2)`，`open_fee = fill.fee − close_fee`（`open_qty = 0` 时 `close_fee = fill.fee`、`open_fee = 0`）。该 fill 以条目形式进入输出：旧周期 `fills` 中的 `CLOSE` 条目（`quantity=closed_qty`、`fee=close_fee`）；若 `open_qty > 0`，新周期 `fills` 中另有 `OPEN` 条目（`quantity=open_qty`、`fee=open_fee`）；两条条目与原始 fill 保持同一 `fill_id` 与 `source_row`。也就是说，持仓 Q 时反向 `OPEN` 数量 q：q > Q 才算完整反手（平 Q 开 q−Q），q ≤ Q 只是减仓（平 q，不新开）。
  - `CLOSE` 到达：
    - 该 symbol 无持仓 → `unmatched_exit`；
    - `fill.quantity > 持仓数量` → `over_close`（`detail` 含 symbol 与数量）；
    - 否则按 FIFO 消耗 lots 的 `min(fill.quantity, 当前 lot 剩余数量)`；该 fill 的 `fee` 全额计入本周期费用；若消耗后持仓归零 → 周期结束并产出一笔 **trade**；否则周期继续（部分出场/仍持仓）。
  - 同一周期内可有多笔 `OPEN`（加仓）与多笔 `CLOSE`（部分出场）；**一个 flat-to-flat 周期 = 一笔 trade**（从空仓后的首笔成交到持仓回到 0）。
  - 处理完毕后仍有未平持仓 → 写入 `open_positions`（不进入 `trades`），见 §4.1.7。
- **FIFO 盈亏**：对每次消耗（lot 入场价 `pe`、消耗数量 `q`、出场价 `px`）：
  - LONG：`gross += (px − pe) × q × 合约乘数`；SHORT：`gross += (pe − px) × q × 合约乘数`。
  - 满仓平掉时总毛利与配对顺序无关；FIFO 的可观察后果体现在「部分平仓后剩余 lot 的入场价」（剩余 lot 保留最早未平部分的原价，而不是加权平均）。
- **入场费用分摊**：每个 lot 记录剩余费用 `remaining_fee`（初始为该 entry fill 的 `fee`，含反手拆分的 `open_fee`）；lot 被消耗 `q` 时（当前 lot 剩余数量 `Q_rem`、剩余费用 `F_rem`）：`alloc = quantize(F_rem × q / Q_rem, 2)`（若 `q == Q_rem` 则 `alloc = F_rem`，避免分角误差），`remaining_fee -= alloc`；`alloc` 计入本周期费用。
- **trade 的费用与盈亏**：`fees` = 本周期全部入场费用分摊之和 + 全部出场 fill 费用之和（含反手 fill 的 `close_fee`）；`pnl_usd` = **净已实现盈亏** = `gross − fees`（量化 2 位小数）。报告与文档必须明确 `pnl_usd` 为「扣除全部费用后的净已实现盈亏（gross − fees）」。
- **止损（初始止损）**：`stop_price` = 本周期入场 fills（按处理顺序，含加仓与反手开仓部分）中**首个非空**的 `stop_price`；后续入场 fill 带非空且不同的 `stop_price`（量化后不等）→ 不改 stop，trade 记 flag `stop_conflict`。若全部入场 fill 均无 `stop_price` → `stop_price = null`。
- **trade 字段聚合**：`quantity` = 本周期总入场数量（= 总出场数量，flat-to-flat）；`entry_price` = 入场 fills 的数量加权均价（4 位）；`exit_price` = 出场 fills 的数量加权均价（4 位）；`entry_time` = 首条入场 fill 的 time；`exit_time` = 使持仓归零的最后一条出场 fill 的 time。
- **trade_id**：fill 模式取本周期 fills 中首个非空 `trade_id`；无则最终排序后生成 `AUTO-000001`、`AUTO-000002`…；若同一文件多笔交易共享同一非空 `trade_id`，按最终顺序首笔保留原名、其后依次加 `#2`、`#3`（确定性）。trade 模式取记录的 `trade_id`；空则按最终顺序生成 `AUTO-000001`…。

#### 4.1.6 R 倍数与记录字段冲突（冻结）

- `r_multiple` **只由代码计算**，且仅当 `stop_price` 非 null 且风险距离为正时：
  - LONG：`risk = entry_price − stop_price`，`r = (exit_price − entry_price) / risk`；
  - SHORT：`risk = stop_price − entry_price`，`r = (entry_price − exit_price) / risk`；
  - `r` 量化 4 位小数（half-up）。
- `stop_price` 为 null → `r_multiple = null`（**不得反推、不得采用记录中的 R 值作为输出**）。
- `stop_price` 非 null 但 `risk <= 0`（LONG：`stop_price >= entry_price`；SHORT：`stop_price <= entry_price`）→ `r_multiple = null`，记 flag `stop_invalid`。
- 记录字段对账（仅当记录提供了非空值）：
  - 记录 `r_multiple` 与代码计算值均在且 `|recorded − computed| > 0.0001` → 输出仍为**代码计算值**，记 flag `r_mismatch`；
  - 代码无法给出 R（`stop_price` null 或 `stop_invalid`）而记录有非空 `r_multiple` → 输出 `null`，记 flag `r_unverifiable`；
  - 记录 `pnl_usd` 与代码计算的净 `pnl_usd` 之差 `> 0.005` → 输出仍为**代码计算值**，记 flag `pnl_mismatch`。
- `flags` 枚举（冻结，排序去重后的字符串数组）：`r_mismatch`、`r_unverifiable`、`pnl_mismatch`、`stop_conflict`、`stop_invalid`。无异常时为 `[]`。
- **禁止反推**：不得用 `pnl_usd`、记录 `r_multiple`、盈亏结果或 |pnl| 大小反推止损、R 或规则状态。

#### 4.1.7 输出 schema（冻结）与排序

`parse_ledger` 返回 dict（顶层键固定）：

```json
{
  "schema_version": "1.0",
  "source_format": "csv",
  "mode": "trade",
  "rows_total": 6,
  "rows_kept": 6,
  "duplicates_removed": 0,
  "trades": [ /* Trade */ ],
  "open_positions": [ /* OpenPosition */ ]
}
```

`Trade`（每笔 flat-to-flat 交易；字段类型与 null 规则冻结）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `trade_id` | str | 记录值或 `AUTO-XXXXXX`（§4.1.5） |
| `symbol` | str | 大写合约代码（如 `NQZ30`） |
| `root` | str | `NQ` / `MNQ` / `ES` / `MES` |
| `side` | str | `LONG` 或 `SHORT` |
| `entry_time` | str | `YYYY-MM-DDTHH:MM:SSZ` |
| `exit_time` | str | `YYYY-MM-DDTHH:MM:SSZ` |
| `entry_price` | number | 加权均价，4 位小数 |
| `exit_price` | number | 加权均价，4 位小数 |
| `quantity` | int | 总入场数量（正整数） |
| `stop_price` | number 或 null | 初始止损，4 位小数；缺失为 null |
| `fees` | number | 2 位小数 |
| `pnl_usd` | number | 净已实现盈亏（gross − fees），2 位小数 |
| `r_multiple` | number 或 null | 4 位小数；仅当 stop 存在且风险距离 > 0；否则 null |
| `fills` | array | 本周期 `Fill` 列表，处理顺序（同一秒 CLOSE 在 OPEN 前，再按 source_row） |
| `flags` | array of str | 排序去重后的 flag（枚举见 §4.1.6） |

`Fill`：

| 字段 | 类型 | 说明 |
|---|---|---|
| `fill_id` | str | 记录值或合成 ID（§4.1.4） |
| `action` | str | `OPEN` 或 `CLOSE` |
| `time` | str | 规范 UTC 时间 |
| `price` | number | 4 位小数 |
| `quantity` | int | 正整数 |
| `fee` | number | 2 位小数（反手 fill 为分摊后费用） |
| `stop_price` | number 或 null | 该 fill 记录的止损（4 位小数）；空为 null |
| `source_row` | int | 1-based 文件行号 |

`OpenPosition`（处理结束后仍未平仓的周期）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `symbol` / `root` / `side` | str | 同 Trade |
| `entry_time` | str | 首个入场 fill 的 time |
| `entry_price` | number | **剩余未平 lots** 的加权均价，4 位小数 |
| `quantity` | int | 剩余未平数量 |
| `stop_price` | number 或 null | 初始止损 |
| `fees` | number | 仍挂在剩余 lots 上的费用（2 位小数） |
| `realized_pnl_usd` | number | 已平部分净已实现盈亏（已平 gross − 已平入场费用分摊 − 已平出场的 fill 费用），2 位小数 |
| `fills` | array | 本周期已处理的 `Fill` 列表（处理顺序） |
| `flags` | array of str | 同 flag 枚举 |

- **排序（确定性）**：`trades` 按 `(entry_time, exit_time, symbol, side, trade_id)` 升序；`open_positions` 按 `(entry_time, symbol, side)` 升序；`flags` 排序去重；`fills` 保持处理顺序。`trades` 为空时 `[]`。
- 输出不含任何运行时间、本机路径或随机值。

#### 4.1.8 错误模型与错误码（冻结）

`LedgerError.code` 枚举（共 18 个 code 值；下表 17 行，末行含 2 个，机检以本表全列为准）：

| code | 触发条件 |
|---|---|
| `file_not_found` | `source` 路径不存在或不可读 |
| `unsupported_format` | 扩展名不是 `.csv`/`.xlsx`（`fmt="auto"`）或 `fmt` 非法 |
| `empty_file` | 无数据行（空文件或仅表头） |
| `missing_required_column` | 缺必需列，或无法判定 trade/fill 模式 |
| `duplicate_column` | 两个表头列映射到同一规范字段 |
| `bad_encoding` | CSV 非 UTF-8/UTF-8-BOM 可解码 |
| `bad_number` | 数值字段无法解析或价格 ≤ 0 / 费用 < 0 |
| `missing_value` | 必需值字段为空 |
| `bad_quantity` | 数量非正整数 |
| `bad_side` | side 无法映射到 LONG/SHORT |
| `bad_action` | action 无法映射到 OPEN/CLOSE |
| `bad_timestamp` | 时间无法解析或 exit_time < entry_time |
| `unsupported_symbol` | 合约代码不属于 NQ / MNQ / ES / MES |
| `duplicate_conflict` | 同 fill_id（或 trade 模式同 trade_id）内容不一致 |
| `unmatched_exit` | CLOSE 时无持仓（含同秒无持仓的 CLOSE） |
| `over_close` | CLOSE 数量大于当前持仓数量 |
| `bad_xlsx` / `unsupported_xlsx` | XLSX 损坏/无法解析，或多于 1 个工作表（见 §4.1.9） |

（`bad_xlsx` 与 `unsupported_xlsx` 各计 1 个，表列 18 个 code 值；机检以本表全列为准。）

#### 4.1.9 XLSX 标准库读取器（冻结路线 i：`zipfile` + `xml.etree.ElementTree`）

- **零新依赖**：不 `import openpyxl`/`pandas`/`xlrd`；`pyproject.toml` 与 `.github/workflows/ci.yml` 不改（CI 仍只安装 `pytest PyYAML`）。
- 输入为 ZIP 容器；必须能读取 **单工作表** 工作簿：
  - `xl/workbook.xml` 的 `<sheets>` 列出的工作表数：`> 1` → `LedgerError(code="unsupported_xlsx")`；`== 0` 或缺 `xl/workbook.xml` → `bad_xlsx`；
  - 经 `xl/_rels/workbook.xml.rels` 的 `r:id → Target` 解析首个工作表路径（常见为 `xl/worksheets/sheet1.xml`；rels 缺失时回退 `xl/worksheets/sheet1.xml`）；文件缺失 → `bad_xlsx`；
  - ZIP 损坏 / XML 解析失败 → `bad_xlsx`。
- 单元格读取：`<row r="n">` 的 `<c r="A1" ...>`（列字母转 0-based 索引：A=0…Z=25，AA=26…）；缺单元格视为空字符串；空行忽略；首行为表头，其余为数据（表头与数据走 §4.1.2 同一套别名/模式判定，`source_row` 为工作表行号 `r`，1-based）。
- 单元格类型（冻结）：
  - `t="s"`：`<v>` 为 `xl/sharedStrings.xml` 中 `<si>` 的 0-based 索引；`<si>` 文本 = 其下全部 `<t>` 文本按文档顺序拼接（兼容 `<r><t>` 富文本）；缺 `sharedStrings.xml` 或索引越界 → `bad_xlsx`；
  - `t="inlineStr"`：`<is>` 下全部 `<t>` 文本拼接；
  - `t="str"`：`<v>` 文本原样；
  - `t="b"`：`<v>` 为 `1`/`0` → 字符串 `"TRUE"`/`"FALSE"`（其余 → `bad_xlsx`）；
  - 无 `t` 或 `t="n"`：`<v>` 为数值；若该单元格 `s` 属性指向的样式为日期格式（见下）→ 转为 `YYYY-MM-DDTHH:MM:SSZ` 时间字符串；否则保留为数值文本（走 §4.1.3 解析）；
  - 其他 `t` 值 → `bad_xlsx`。
- **日期序列（冻结）**：`s` 为 `xl/styles.xml` 中 `cellXfs/xf` 的 0-based 索引；`numFmtId` ∈ {14,15,16,17,18,19,20,21,22,45,46,47}，或该样式引用的 `numFmts/numFmt/@formatCode`（去掉双引号文本后）含 `y`、`d` 或 `h` → 视为日期。换算：1900 日期系统 `datetime(1899,12,30) + timedelta(days=serial)`（即 serial 25569 = 1970-01-01）；`workbookPr/@date1904="1"` 时 `datetime(1904,1,1) + timedelta(days=serial)`；取整到最近秒（四舍五入 half-up），输出 `YYYY-MM-DDTHH:MM:SSZ`。
- 合成 `ledger_fill_level.xlsx` 由构建角色用标准库 `zipfile` 生成，逻辑内容与 `ledger_fill_level.csv` 完全一致（见 §4.3）。

### 4.2 `src/premise_distill/review/entry_review.py`（进场分析，冻结）

#### 4.2.1 公开 API 与 CLI（冻结）

- `src/premise_distill/review/__init__.py` 必须导出 `review_entry`、`render_markdown`、`ReviewError`（并转出 `src/premise_distill/review/entry_review.py` 的同名对象）；`entry_review.py` 自身也导出这三个名字及 `main`（供 `python3 -m premise_distill.review.entry_review`）。仅标准库 + `premise_distill`（可导入 `premise_distill.ledger`）；不联网、不调用 LLM；除 CLI 的 `--out-*` 外不写文件。
- `ReviewError(ValueError)`：属性 `code`（冻结枚举：`bad_context`、`bad_ledger_data`、`bad_rubric`、`template_error`、`unknown_rule`）、`detail`；`str(err)` 含 `code` 与 `detail`。
- `review_entry(ledger_path_or_data, context=None, *, rubric_path=None) -> dict`：
  - `ledger_path_or_data` 接受三种形式：① 文件路径（`str`/`os.PathLike`，`.csv`/`.xlsx`）→ 内部调用 `parse_ledger`；② `parse_ledger` 的结果 dict（含 `"trades"` 键）；③ trade dict 列表（每项须含 `trade_id, symbol, side, entry_time, exit_time, entry_price, exit_price, quantity, stop_price, fees, pnl_usd, r_multiple, fills, flags`）。其它形式或结构不符 → `ReviewError(code="bad_ledger_data")`。
  - `context`：`None` 或 §4.2.2 的 L1 上下文字典；非法 → `ReviewError(code="bad_context")`。
  - `rubric_path`：默认仓库根 `knowledge/rules/a-plus-rubric.json`（按包文件位置向上解析到仓库根，不写死本机路径）；rubric 缺失、非法 JSON、`rules` 非 38 条、rule_id 集合与 §4.2.3 冻结的 38 个不一致、缺必需字段 → `ReviewError(code="bad_rubric")`。
  - 返回 §4.2.6 的报告 dict；确定性（同输入两次运行 `json.dumps(..., ensure_ascii=False, indent=2)` 逐字节一致）。
- `render_markdown(report, template_path=None) -> str`：用 `templates/entry-review.md`（默认按包位置解析；可传 `template_path`）渲染 §4.2.6 的报告 dict；模板占位符规则见 §4.2.7；未知占位符/模板缺失/报告缺键 → `ReviewError(code="template_error")`。输出以 `\n` 结尾，确定性（同报告两次渲染逐字节一致）。
- CLI（`python3 -m premise_distill.review.entry_review`）：参数 `--ledger PATH`（必填）、`--context PATH`（可选，UTF-8 JSON 文件，内容必须是对象）、`--format {auto,csv,xlsx}`（默认 `auto`）、`--out-json PATH`（可选）、`--out-md PATH`（可选）、`--rubric PATH`（可选）、`--template PATH`（可选）、`--help`（退出 0，含 `--ledger`、`--context`、`--format`、`--out-json`、`--out-md`）。行为：读 `--context` JSON（非法 JSON/非对象 → `ERROR: bad_context: ...` 退出 2）→ `review_entry` → 若 `--out-json` 写 `json.dumps(report, ensure_ascii=False, indent=2) + "\n"`；若 `--out-md` 写 `render_markdown(report)` 并只向 stdout 打印单行摘要 `info_level=<L0 或 L1> grade=无法判定 findings=38 pass=<n> fail=<n> unknown=<n> na=<n>`；未给 `--out-md` 时把 Markdown 全文打印到 stdout。成功退出 0；`LedgerError`/`ReviewError` → stderr `ERROR: <code>: <detail>`，退出 2。

#### 4.2.2 信息级别与 L1 上下文 schema（冻结）

- **信息级别**：`context` 为 `None`，或为 dict 且所有已识别键均为 `null`（或空字符串）→ `info_level = "L0"`；任一已识别键为非 null 值 → `info_level = "L1"`。v0 无 L2：上下文出现 `info_level`、`ohlcv`、`market_data`、`bars` 等未列出的键 → `ReviewError(code="bad_context")`（显式拒绝，不得静默忽略）。
- **L1 上下文 17 个冻结键**（全部 `user_reported`、未验证；值域严格校验，越界/类型错 → `bad_context`）：

| 键 | 值域 | 含义 |
|---|---|---|
| `htf_bias` | `"bullish"` / `"bearish"` / `"unclear"` / `"conflict"` / null | 4H/1H 方向与偏见 |
| `premarket_scenario` | 字符串（≤500 字符）或 null | 盘前情景（自报文本，只展示） |
| `dol` | `"external"` / `"internal"` / `"none"` / `"unclear"` / null | 目标 DOL 层级 |
| `dol_space` | `"enough"` / `"too_far"` / `"too_near"` / `"unknown"` / null | 到目标的剩余空间 |
| `liquidity_sweep` | true / false / null | 入场前是否发生流动性清扫 |
| `displacement` | true / false / null | 清扫后是否出现强位移 |
| `entry_model` | `"IFVG"` / `"CISD"` / `"none"` / `"other"` / null | 入场模型 |
| `close_confirmation` | true / false / null | 是否等实体收盘确认 |
| `stop_preset` | true / false / null | 开单前是否预设止损 |
| `stop_structural` | true / false / null | 止损是否放在结构失效位 |
| `in_plan` | true / false / null | 是否计划内交易 |
| `chase_missed` | true / false / null | 是否属于错过 setup 后的追单 |
| `news_chase` | true / false / null | 是否在新闻/开盘瞬间追单 |
| `risk_budget_defined` | true / false / null | 是否预先定义风险预算/可接受亏损 |
| `position_sized_by_risk` | true / false / null | 仓位是否按风险预算计算 |
| `stop_moved_without_structure` | true / false / null | 是否无新结构位就移动止损/保本 |
| `notes` | 字符串（≤500 字符）或 null | 用户补充说明 |

- 布尔值必须是 JSON 布尔（`true`/`false`），不得用字符串；枚举必须精确小写；字符串键必须为 str。

#### 4.2.3 规则子集与三态判定表（冻结；覆盖 rubric 全部 38 条，顺序同 rubric）

- 引擎遍历 rubric `rules`（按文件顺序）逐条输出 Finding（38 条，rule_id 集合必须与 rubric 完全一致）。
- 三态语义：`pass` = 满足该规则要求 / 低质量情形不成立；`fail` = 违反该规则 / 低质量情形成立；`unknown` = 证据不足，不得默认 pass 或 fail；`na` = 该规则不适用于本次进场分析或规则库标记不用于判定。
- **主观规则**（`rule_strength == "主观"`：AF-7、LQ-1、TIER-A+、TIER-A-、TIER-B）在 L0 与 L1 下**永不 pass/fail**：恒 `status="unknown"`、`evidence_level="needs_human_judgment"`。
- **不用于判定规则**（`decision_eligible == false`：AF-6、REVIEW-2）恒 `status="na"`、`evidence_level="not_applicable"`。
- **复盘流程规则**（REVIEW-1、REVIEW-3、REVIEW-4、REVIEW-5）在单笔进场分析中不适用：恒 `status="na"`、`evidence_level="not_applicable"`。
- 其余规则按下表判定（「恒」= 两级别行为相同；`unknown` 时 `needs` 必填，见 §4.2.4）：

| rule_id | 强度 | eligible | L0（status / evidence_level） | L1 判定条件（仅 context 键；未提供或 null → unknown） | L1 pass/fail 的 evidence_level |
|---|---|---|---|---|---|
| AF-1 | 硬性 | true | unknown / unverifiable | `htf_bias` ∈ {bullish, bearish} → pass；∈ {unclear, conflict} → fail；其余 → unknown | user_reported |
| AF-2 | 硬性 | true | unknown / unverifiable | `dol == "external"` 且 `dol_space == "enough"` → pass；`dol` ∈ {internal, none} 或 `dol_space` ∈ {too_far, too_near} → fail；其余 → unknown | user_reported |
| AF-3 | 硬性 | true | unknown / unverifiable | `liquidity_sweep` true → pass；false → fail；null → unknown | user_reported |
| AF-4 | 硬性 | true | unknown / unverifiable | `displacement` true → pass；false → fail；null → unknown | user_reported |
| AF-5 | 硬性 | true | unknown / unverifiable | `entry_model` ∈ {IFVG, CISD} 且 `close_confirmation` true → pass；`entry_model` ∈ {none, other} 或 `close_confirmation` false → fail；其余 → unknown | user_reported |
| AF-6 | 建议 | false | na / not_applicable | 恒 na（规则库 status=conflict，不用于判定） | — |
| AF-7 | 主观 | true | unknown / needs_human_judgment | 恒 unknown / needs_human_judgment（主观，需人工判断） | — |
| LQ-1 | 主观 | true | unknown / needs_human_judgment | 恒 unknown / needs_human_judgment | — |
| LQ-2 | 建议 | true | unknown / unverifiable | 恒 unknown / unverifiable（context 无对应字段；需 FVG 内停留/回补与 K 线收盘证据） | — |
| LQ-3 | 硬性 | true | unknown / unverifiable | `liquidity_sweep` true → pass；false → fail；null → unknown | user_reported |
| LQ-4 | 建议 | true | unknown / unverifiable | `dol_space` enough → pass；∈ {too_far, too_near} → fail；null / unknown → unknown | user_reported |
| LQ-5 | 硬性 | true | unknown / unverifiable | `htf_bias` ∈ {bullish, bearish} → pass；∈ {conflict, unclear} → fail；null → unknown | user_reported |
| LQ-6 | 硬性 | true | unknown / unverifiable | `news_chase` false → pass；true → fail；null → unknown | user_reported |
| LQ-7 | 建议 | true | unknown / unverifiable | `chase_missed` false → pass；true → fail；null → unknown | user_reported |
| TIER-A+ | 主观 | true | unknown / needs_human_judgment | 恒 unknown / needs_human_judgment | — |
| TIER-A- | 主观 | true | unknown / needs_human_judgment | 恒 unknown / needs_human_judgment | — |
| TIER-B | 主观 | true | unknown / needs_human_judgment | 恒 unknown / needs_human_judgment | — |
| IFVG-1 | 硬性 | true | unknown / unverifiable | 恒 unknown / unverifiable（需 K 线/FVG 边界/反向收盘证据） | — |
| IFVG-2 | 建议 | true | unknown / unverifiable | 恒 unknown / unverifiable | — |
| IFVG-3 | 硬性 | true | unknown / unverifiable | 恒 unknown / unverifiable | — |
| IFVG-4 | 硬性 | true | unknown / unverifiable | 恒 unknown / unverifiable | — |
| IFVG-5 | 建议 | true | unknown / unverifiable | 恒 unknown / unverifiable | — |
| CISD-1 | 硬性 | true | unknown / unverifiable | 恒 unknown / unverifiable（需 K 线收盘实体证据） | — |
| CISD-2 | 硬性 | true | unknown / unverifiable | 恒 unknown / unverifiable | — |
| CISD-3 | 建议 | true | unknown / unverifiable | 恒 unknown / unverifiable | — |
| CISD-4 | 建议 | true | unknown / unverifiable | 恒 unknown / unverifiable | — |
| CISD-5 | 硬性 | true | unknown / unverifiable | 恒 unknown / unverifiable | — |
| RISK-1 | 硬性 | true | unknown / unverifiable | `stop_preset`、`risk_budget_defined`、`position_sized_by_risk` 任一 false → fail；三者皆 true → pass；其余 → unknown | user_reported |
| RISK-2 | 硬性 | true | unknown / unverifiable | `stop_structural` true → pass；false → fail；null → unknown（L0 即使交割单有/无止损也仅 unknown：未读取行情无法验证是否结构位） | user_reported |
| RISK-3 | 硬性 | true | unknown / unverifiable | `stop_moved_without_structure` false → pass；true → fail；null → unknown | user_reported |
| RISK-4 | 建议 | true | unknown / unverifiable | 恒 unknown / unverifiable（需当日波幅、距 DOL 剩余空间与时间） | — |
| RISK-5 | 建议 | true | unknown / unverifiable | 恒 unknown / unverifiable（需 TP1/TP2、2R 基准与保本触发位） | — |
| RISK-6 | 建议 | true | unknown / unverifiable | 恒 unknown / unverifiable（需波动/止损点数与仓位调整记录） | — |
| REVIEW-1 | 建议 | true | na / not_applicable | 恒 na（复盘流程规则，不适用于单笔进场分析） | — |
| REVIEW-2 | 建议 | false | na / not_applicable | 恒 na（规则库 status=unverified，不用于判定） | — |
| REVIEW-3 | 建议 | true | na / not_applicable | 恒 na（复盘流程规则） | — |
| REVIEW-4 | 建议 | true | na / not_applicable | 恒 na（复盘流程规则） | — |
| REVIEW-5 | 建议 | true | na / not_applicable | 恒 na（复盘流程规则） | — |

- **L0 冻结期望**（对任意交割单）：27 条 `unknown/unverifiable`（AF-1..5、LQ-2..7、IFVG-1..5、CISD-1..5、RISK-1..6）、5 条 `unknown/needs_human_judgment`（AF-7、LQ-1、TIER-A+、TIER-A-、TIER-B）、6 条 `na/not_applicable`（AF-6、REVIEW-1..5）；**pass=0、fail=0**。其中 HTF 前提（AF-1）、DOL（AF-2）、清扫（AF-3/LQ-3）、位移（AF-4）、IFVG/CISD（AF-5/IFVG-*/CISD-*）、SMT、PDA、盘前计划执行（`in_plan`/`premarket_scenario`）全部 `unknown` 且 `evidence_level="unverifiable"`。
- **L1 全字段示例（冻结参考，用于 C5）**：
  - 有利上下文 `FAV`：`{"htf_bias":"bullish","dol":"external","dol_space":"enough","liquidity_sweep":true,"displacement":true,"entry_model":"IFVG","close_confirmation":true,"stop_preset":true,"stop_structural":true,"in_plan":true,"chase_missed":false,"news_chase":false,"risk_budget_defined":true,"position_sized_by_risk":true,"stop_moved_without_structure":false}` → 13 条 pass（AF-1..5、LQ-3..7、RISK-1..3，均 `user_reported`）、14 条 `unknown/unverifiable`、5 条 `unknown/needs_human_judgment`、6 条 `na/not_applicable`。
  - 不利上下文 `ADV`：`{"htf_bias":"conflict","dol":"internal","dol_space":"too_near","liquidity_sweep":false,"displacement":false,"entry_model":"none","close_confirmation":false,"stop_preset":false,"stop_structural":false,"in_plan":false,"chase_missed":true,"news_chase":true,"risk_budget_defined":false,"position_sized_by_risk":false,"stop_moved_without_structure":true}` → 上述 13 条全部 fail（`user_reported`），pass=0。
- **禁止倒推**：规则状态只依赖 context 显式字段与固定规则表；不得读取 `trades[].pnl_usd`、`r_multiple`、胜亏或用盈亏结果影响任何 finding 的 status / evidence_level；同一 context 下盈利单与亏损单的 findings 状态必须完全相同。

#### 4.2.4 Finding schema 与 `evidence_level` 枚举（冻结）

每条 finding 必含以下键（可加其它键，但不得省略）：

| 字段 | 类型 | 约束 |
|---|---|---|
| `rule_id` | str | rubric 的 rule_id，38 条按 rubric 顺序 |
| `category` | str | 取自 rubric |
| `rule_strength` | str | 取自 rubric（硬性 / 建议 / 主观） |
| `decision_eligible` | bool | 取自 rubric |
| `status` | str | 枚举 `pass` / `fail` / `unknown` / `na` |
| `evidence` | str | 非空中文说明；`user_reported` 时须含「用户自报」；`needs_human_judgment` 时须含「人工判断」；`not_applicable` 时须含「不适用」或「不用于判定」；`unverifiable` 时须含「无法验证」「未读取行情」「交割单」「无法」之一 |
| `evidence_level` | str | 枚举 `recorded` / `computed` / `user_reported` / `unverifiable` / `not_applicable` / `needs_human_judgment`（v0 的 finding 实际只使用后四个；`recorded`/`computed` 保留给后续迭代） |
| `citations` | array | 非空；每项为 rubric 该 rule_id 既有 citations 的**子集**（四字段 `source_id/file/locator/quote` 完全相等，不得新增或改写）；至少 1 条 |
| `required_evidence` | str | 与 rubric 该 rule 的 `required_evidence` 逐字一致 |
| `needs` | str 或 null | `status == "unknown"` 时必须为非空字符串（说明需要补什么证据，至少覆盖该 rule 的 `required_evidence` 要点）；其它 status 必须为 `null` |

#### 4.2.5 档位 `grade` 与 `unverifiable` 清单（冻结）

- **`grade` 恒为 `"无法判定"`**（L0 与 L1 均如此；v0 不输出 A+ / A- / B 及以下）。`grade_reason` 非空，须说明：分档为主观评估、需人工判断，且关键条件缺少行情级证据（L1 上下文亦为用户自报未验证），不得以盈亏或 R 倒推。
- **`unverifiable[]`（固定 9 项，L0 与 L1 均输出）**，每项 `{item, reason, required_evidence, context_fields, context_provided}`；`context_provided` 在 L0 恒为 `false`，L1 下当 `context_fields` 中任一键值非 null 时为 `true`（`reason` 同时注明「用户自报，未验证」）。冻结的 9 项 `item` 文本与 `context_fields`：

| # | `item` | `context_fields` | L0 `required_evidence` 要点 |
|---|---|---|---|
| 1 | `HTF 方向与偏见（4H/1H 同向）` | `["htf_bias"]` | 4H 与 1H 图表/盘前 HTF 偏见记录 |
| 2 | `DOL（流动性目标）位置与距离` | `["dol", "dol_space"]` | 外部 DOL 标注与现价距离/剩余空间 |
| 3 | `流动性清扫` | `["liquidity_sweep"]` | 被清扫的流动性位置与清扫 K 线 |
| 4 | `位移（displacement）` | `["displacement"]` | 位移段 K 线与 FVG |
| 5 | `入场模型（IFVG/CISD）与实体收盘确认` | `["entry_model", "close_confirmation"]` | 入场周期 K 线收盘与 IFVG/CISD 确认位 |
| 6 | `SMT（ES/NQ 相对强弱）` | `[]` | ES/NQ 同步对比 |
| 7 | `HTF PDA / 前方反向 PDA` | `[]` | HTF PDA 标注与反向 PDA |
| 8 | `盘前情景与计划执行` | `["premarket_scenario", "in_plan"]` | 盘前情景与计划记录 |
| 9 | `真实成交滑点与对账单级费用` | `[]` | 对账单与行情数据 |

- 每项 `reason`/`required_evidence` 非空；L0 报告文本必须能检索到 `HTF`、`DOL`、`清扫`、`位移`、`IFVG`、`CISD`、`SMT`、`PDA`、`盘前`、`滑点` 关键词。

#### 4.2.6 报告顶层 schema 与 `summary`（冻结）

`review_entry` 返回 dict，顶层键（全部必填）：

| 键 | 类型 | 约束 |
|---|---|---|
| `schema_version` | str | `"1.0"` |
| `report_type` | str | `"entry-review"` |
| `info_level` | str | `"L0"` 或 `"L1"` |
| `info_level_notice` | str | L0 含 `L0`、`未读取行情`、`交割单`；L1 含 `L1`、`用户自报`、`未验证`（或 `未独立验证`） |
| `market_data_read` | bool | 恒 `false` |
| `market_data_notice` | str | 非空，含 `未读取行情` |
| `disclaimer` | str | 含 `仅供学习研究` 与 `不构成投资建议` |
| `grade` | str | 恒 `"无法判定"` |
| `grade_reason` | str | 非空，含 `主观` 或 `人工判断` |
| `unverifiable` | array | 固定 9 项（§4.2.5） |
| `findings` | array | 38 条 Finding（§4.2.4），顺序同 rubric |
| `trades` | array | 解析后的 trade 列表（§4.1.7），同 `parse_ledger()["trades"]` |
| `open_positions` | array | 同 `parse_ledger()["open_positions"]` |
| `summary` | object | 见下 |
| `context` | object 或 null | L0 为 `null`；L1 为归一化后的上下文 dict（17 个键齐全，缺省键填 `null`） |
| `context_assessment` | object 或 null | L0 为 `null`；L1 见下 |

`summary` 键（冻结）：`trades`（int）、`findings`（恒 38）、`pass`、`fail`、`unknown`、`na`（四者之和 = 38）、`by_evidence_level`（6 个枚举键齐全的计数对象，合计 38）、`needs_human_judgment`（`evidence_level=="needs_human_judgment"` 的 rule_id 数组，rubric 顺序）、`r_defined`（`r_multiple` 非 null 的 trade 数）、`r_undefined`、`fees_usd`（各 trade `fees` 之和，2 位小数）、`net_pnl_usd`（各 trade `pnl_usd` 之和，2 位小数）。

`context_assessment`（仅 L1）键：`user_reported`（恒 `true`）、`verified`（恒 `false`）、`notice`（非空，含 `未验证`）、`provided_fields`（非 null 的 context 键名升序数组）、`in_plan`、`stop_preset`、`premarket_scenario`、`notes`。

- 报告不得含运行时间戳、本机路径、临时目录、随机顺序；`json.dumps(report, ensure_ascii=False, indent=2) + "\n"` 是规范 JSON 输出形式。

#### 4.2.7 Markdown 模板与渲染规则（冻结）

- 模板 `templates/entry-review.md` 使用 `{{name}}` 占位符（只做整词替换，无逻辑/循环/条件）；**必须包含**以下 14 个占位符：`{{info_level}}`、`{{info_level_notice}}`、`{{market_data_notice}}`、`{{disclaimer}}`、`{{grade}}`、`{{grade_reason}}`、`{{summary_line}}`、`{{unverifiable_list}}`、`{{context_section}}`、`{{trades_table}}`、`{{findings_table}}`、`{{unknown_evidence_list}}`、`{{next_checklist}}`、`{{title}}`。模板中出现的每个 `{{...}}` 必须是上述之一，否则 `render_markdown` 抛 `ReviewError(code="template_error")`。
- 渲染输出的结构（二级标题文本精确，按序）：
  1. 首屏头部（标题 + 列表行）：`信息级别：<L0|L1>`、`行情数据：<market_data_notice>`、`建议档位：<grade>`、`说明：<info_level_notice>`、`免责声明：<disclaimer>`；
  2. `## 无法验证项`（`{{unverifiable_list}}`：9 行 `- <item>：<reason>（需补：<required_evidence>）`，L1 下对 `context_provided=true` 的项追加 `【用户自报，未验证】`）；
  3. `## 摘要`（`{{summary_line}}`：单行 `trades=<n> findings=38 pass=<n> fail=<n> unknown=<n> na=<n> grade=无法判定`）；
  4. `## 交易摘要`（`{{trades_table}}`：Markdown 表格，每行以 `|` 开头与结尾、单元格以 `|` 分隔；表头行 `| trade_id | symbol | side | entry_time | exit_time | entry_price | exit_price | quantity | stop_price | fees | pnl_usd | r_multiple | flags |`，其后为分隔行 `|---|---|...|`，每条 trade 一行且单元格严格按该列序（12 个数据列，无额外列）；数字格式：价格 4 位小数、`fees`/`pnl_usd` 2 位小数、`r_multiple` 4 位小数；**null 一律渲染为 `—`（U+2014）**；`flags` 空显示 `—`，否则逗号连接；无交易时显示一行 `（无已平仓交易）`）；
  5. `## 规则三态核对表`（`{{findings_table}}`：38 行表格，列 `rule_id | status | evidence_level | evidence | 引用`；每行含 rule_id、status、evidence_level、evidence 文本；`引用` 列显示该 finding 引用条数，如 `2 条`）；
  6. `## 需补充证据`（`{{unknown_evidence_list}}`：对每条 `status=="unknown"` 的规则一行 `- <rule_id>（<evidence_level>）：<needs>`，rubric 顺序）；
  7. `## 下次检查表`（`{{next_checklist}}`：对每条 `status=="unknown"` 的规则一行 `- [ ] <rule_id>：<required_evidence>`，rubric 顺序）；
  8. `## 用户上下文（L1）`（`{{context_section}}`：L0 输出 `未提供用户上下文（L0）。`；L1 输出 `user_reported=true、verified=false` 声明与 `provided_fields` 列表）；
  9. `## 免责声明`（`{{disclaimer}}` 全文 + 「本报告不构成投资建议」说明）。
- 首屏判定（机检）：渲染后前 20 行必须同时包含 `信息级别`、`L0` 或 `L1`（实际级别）、`未读取行情`、`不构成投资建议`、`无法验证项`。
- 渲染是纯函数：同一 report + 同一模板两次渲染逐字节一致；不写文件。

### 4.3 合成夹具与测试（冻结）

- **夹具（全部纯合成、2030 年日期、notes 含 synthetic，无真实数据/个人信息；位于 `tests/fixtures/synthetic/`）**：
  1. `ledger_fill_level.csv`：fill 模式表头 `fill_id,symbol,side,action,time,price,quantity,fee,stop_price`；至少包含：① 一笔单入场 + 两笔部分出场（`fills` ≥ 3、`fees` > 0）；② 一笔多入场 + 多出场（2 entry + 2 exit）；③ 一组同标的同秒先平后开反手（CLOSE 与 OPEN 同时间戳、方向相反，解析为两笔独立 trade）；④ 一笔缺止损（`r_multiple = null`）；⑤ 至少 1 条完全重复行（同 fill_id 同内容，`rows_total > rows_kept`）；全部价格为编造值。
  2. `ledger_fill_level.xlsx`：与 `ledger_fill_level.csv` 行内容与表头逻辑完全一致的单工作表 XLSX（标准库 `zipfile` 生成；使用 `sharedStrings` 或 `inlineStr` 均可），`parse_ledger` 除 `source_format` 外结果与 CSV 完全相等。注意 `tests/test_repo_hygiene.py::test_synthetic_fixture_present_and_free_of_corpus_paths` 会把 `tests/fixtures/synthetic/` 下所有文件（含 xlsx 二进制）按 `utf-8, errors="ignore"` 读文本并断言不含 `XinShenTrades`、WSL 挂载前缀与 `@`；生成 xlsx 后须自检该断言通过（必要时用 `ZIP_STORED` 或调整 ZIP 内条目顺序/时间戳规避压缩流中的 `0x40` 字节）。
  3. `ledger_aliases.csv`：trade 模式，中文表头（至少含 `交易编号,合约,方向,开仓时间,开仓价,平仓时间,平仓价,数量,止损价,手续费,盈亏,R,备注`），≥2 行，方向用 `多`/`空`（或 `做多`/`做空`），2030 年合成数据，可被 `parse_ledger` 成功解析且 `mode == "trade"`。
  4. `ledger_bad_missing_column.csv`：trade 模式（有 `exit_time`）但故意缺少 `exit_price` 列 → `parse_ledger` 抛 `LedgerError(code="missing_required_column")`（仅用于错误处理测试/检查）。
- **测试文件**（沿用 `REPO_ROOT/SRC_DIR` + `sys.path.insert` 模式；全部 `tmp_path` 合成；不读 `$XINSHEN_CORPUS_DIR`、不读真实语料；不 skip 核心断言）：
  - `tests/test_ledger_parse.py`（`pytest tests/test_ledger_parse.py -q` passed ≥16）：内容须覆盖 `parse_ledger`、`load_trades`、`LedgerError`、种子 6 笔回归（R/pnl/缺止损 null）、部分出场、反手（显式同秒与隐式反向 OPEN）、FIFO（多 entry 多 exit 与部分平仓剩余 lot）、fill 去重（同 fill_id、完全重复行、冲突）、费用与净盈亏、记录 R/pnl 冲突 flag、缺止损不反推、中英文别名、全部错误码（至少 `empty_file`、`missing_required_column`、`bad_number`、`bad_timestamp`、`bad_side`、`bad_action`、`bad_quantity`、`unsupported_symbol`、`missing_value`、`duplicate_column`、`duplicate_conflict`、`unmatched_exit`、`over_close`、`unsupported_format`、`bad_encoding`）、CLI、确定性、既有 `tests/fixtures/synthetic/synthetic-ledger.csv` 可解析、`ledger_fill_level.csv`/`ledger_aliases.csv` 夹具断言；文件内须出现字面量：`parse_ledger`、`load_trades`、`LedgerError`、`r_multiple`、`部分出场`、`反手`、`FIFO`、`去重`、`费用`、`别名`。
  - `tests/test_ledger_xlsx.py`（passed ≥5）：`ledger_fill_level.xlsx` 与 CSV 等价；`tmp_path` 内用 `zipfile` 构造最小 XLSX 覆盖 `sharedStrings`、`inlineStr`、数值、日期序列（含 1900 系统与带日期样式）、多工作表 → `unsupported_xlsx`、损坏 ZIP → `bad_xlsx`；文件内须出现字面量：`parse_ledger`、`xlsx`、`sharedStrings`、`inlineStr`、`日期` 或 `date`。
  - `tests/test_entry_review.py`（passed ≥12）：`review_entry`、`render_markdown`、`ReviewError`；L0/L1 信息级别判定与 `bad_context`（含 L2/未知键/错类型/超长/非 dict）；38 条 finding 与三态（L0 全 unknown/na、L1 FAV/ADV/部分上下文）；主观项不自动 pass；`grade == "无法判定"`；不倒推（盈亏不影响状态）；引用为 rubric 对应 rule 的子集且四字段合法；报告顶层键与 summary 一致；Markdown 首屏与 `—` 渲染；模板未知占位符 → `template_error`；确定性（两次 JSON/MD 逐字节一致）；CLI（`--out-json`/`--out-md`/`--context` 与坏 context 退出 2）；文件内须出现字面量：`review_entry`、`render_markdown`、`ReviewError`、`info_level`、`evidence_level`、`unknown`、`citations`、`无法判定`、`user_reported`、`确定性` 或 `determinis`。
  - 独立性与回归：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` 通过且总数 ≥190；在 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下新测试同样通过且 0 skipped；原有 11 个测试文件合计 passed ≥157、零回归。测试源码不得含禁用词正向表述（如需列举禁用词须带「禁用」标记）、不得含本机路径/邮箱。

### 4.4 文档与样例（冻结）

- `docs/usage/entry-review.md`（≥40 行；必需二级标题：`## 用法`、`## 输入格式`、`## 列名别名表`、`## 信息级别与边界`、`## 限制`、`## 复现命令`；必须出现：`不构成投资建议`、`未读取行情`、`r_multiple`、`L0`、`L1`、`parse_ledger`、`review_entry`、`render_markdown`、`开仓价`、`平仓价`、`止损价`、`手续费`、`成交编号`、`XINSHEN_CORPUS_DIR`、`XLSX`、`FIFO`、`部分出场`、`反手`、`别名`、`净已实现盈亏`）：写清 CSV/XLSX 输入、trade/fill 模式、完整别名表、去重/配对/费用/R 口径、L0/L1 边界与「未读取行情、无法验证项」、v0 限制（无 L2、不输出档位、不反推）、复现命令（`PYTHONPATH=src python3 -m premise_distill.ledger --ledger ...`、`PYTHONPATH=src python3 -m premise_distill.review.entry_review --ledger evals/seed/synthetic_ledger.csv`、测试命令）、以及「引用回源需 `XINSHEN_CORPUS_DIR`（只读，仅用于校验规则库既有引用，不读行情）」；不得含本机绝对路径、个人邮箱、禁用词正向表述。
- `examples/reports/entry-review-sample.md`（≥40 行）：必须由真实代码对 `evals/seed/synthetic_ledger.csv`（L0，无 context）生成，内容与 `render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))` **逐字节一致**；含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法判定`、`无法验证`、`SYN-0001`…`SYN-0006`，其中 SYN-0005 行 `r_multiple` 列为 `—`；不得含本机路径/邮箱/禁用词正向表述。

## 5. 冻结 AC 表

| AC | 验收标准 | 检查 / 命令 | 阈值 | 证据路径 | 判定人 |
|---|---|---|---|---|---|
| **AC1** 交付物 / API / CLI / 依赖 / 路径卫生 | ① §1 表 14 个交付物文件齐备（`src/premise_distill/ledger/__init__.py`、`src/premise_distill/ledger/__main__.py`、`src/premise_distill/review/__init__.py`、`src/premise_distill/review/entry_review.py`、`templates/entry-review.md`、4 个 synthetic 夹具、3 个测试文件、`docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md`）；② ledger/review 包源码仅导入标准库 + `premise_distill`，无网络/LLM/`openpyxl`/`pandas`/`xlrd`/`numpy`；③ `python3 -m premise_distill.ledger --help` 含 `--ledger`/`--out`/`--format` 且退出 0；`python3 -m premise_distill.review.entry_review --help` 含 `--ledger`/`--context`/`--format`/`--out-json`/`--out-md` 且退出 0；④ `from premise_distill.ledger import parse_ledger, load_trades, LedgerError`、`from premise_distill.review import review_entry, render_markdown, ReviewError` 与 `entry_review` 模块同名导入均可；⑤ `pyproject.toml` 与 `.github/workflows/ci.yml` 不含 `openpyxl`/`pandas`/`xlrd`，`ci.yml` 仍为 `python -m pip install pytest PyYAML`；⑥ 待提交文件集合（`git ls-files --cached --others --exclude-standard`）无 `data/`、`private/`、`*.sqlite/.db`、媒体、`transcripts*/corpus/cleaned/raw` 目录、含 `token` 片段、含 `@`；文件名匹配 `(^|/)(trades?|ledger|交割单)[^/]*$` 的路径仅可位于 `tests/fixtures/synthetic/`；14 个交付物均在待提交集合。 | C1 | `files` 齐备；0 违规；`pending` 0 违规 | C1 输出；`docs/testing/ITER-20261229-05-ledger-entry-review-raw/` | QA `qa-iter5` 执行；Leader 终验 |
| **AC2** 交割单解析（CSV / 种子回归 / 配对与错误处理） | ① `parse_ledger("evals/seed/synthetic_ledger.csv")`：`schema_version="1.0"`、`source_format="csv"`、`mode="trade"`、`rows_total=rows_kept=6`、`duplicates_removed=0`；6 笔按 entry_time 排序，trade_id/root/side/时间/价格/数量/stop 与种子一致；`pnl_usd` 与 `r_multiple`：SYN-0001 400.0/2.0、SYN-0002 -200.0/-1.0、SYN-0003 1200.0/3.0、SYN-0004 0.0/0.0、SYN-0005 300.0/null（`stop_price=null`）、SYN-0006 50.0/2.5；每笔 `fees=0.0`、`flags=[]`、`fills` 为 OPEN+CLOSE 两条；`load_trades` 与 `trades` 相等；两次解析 JSON 一致；② 临时 fill 级探针：部分出场（2 entry 部分 + 2 笔 exit，entry 21000/stop 20995，exit 21010 与 21020，fee 2+1+1）→ 1 trade：`entry_price=21000.0`、`exit_price=21015.0`、`quantity=2`、`fees=4.0`、`pnl_usd=596.0`、`r_multiple=3.0`、3 条 fills；FIFO 部分平仓（ES entry 5000 与 5010，exit 1 手 5020）→ `trades=[]`、`open_positions` 1 项：`entry_price=5010.0`、`quantity=1`、`realized_pnl_usd=1000.0`；多 entry 多 exit 全平（5000/5010 → 5020/5030，stop 4995）→ 1 trade：`entry_price=5005.0`、`exit_price=5025.0`、`pnl_usd=2000.0`、`r_multiple=2.0`、4 条 fills；显式反手（同秒 CLOSE 行排在 OPEN 行之后仍先平后开）→ 2 笔 trade（LONG 400.0 与 SHORT 400.0，第二笔 entry_time=第一笔 exit_time=同秒）；隐式反手（持仓 LONG 1 手时反向 OPEN SHORT 2 手，平 1 开 1）→ 2 笔 trade 各 400.0（第 2 笔 stop=21030）；③ 去重：同 fill_id 重复行 → `rows_total=3, rows_kept=2, duplicates_removed=1`；trade 级同 trade_id 完全重复行 → 保留 1 笔；同 fill_id 不同内容 → `duplicate_conflict`；④ R 与对账：缺止损 + 记录 R=2.0 → `r_multiple=null` 且 flag 含 `r_unverifiable`；记录 R=5.0 而计算 2.0、记录 pnl=999 而计算 400 → 输出 2.0/400.0 且 flags 含 `r_mismatch`、`pnl_mismatch`；stop==entry → `r_multiple=null` 且 `stop_invalid`；⑤ 错误码探针（临时 CSV）：空文件/仅表头→`empty_file`；`ledger_bad_missing_column.csv`→`missing_required_column`；坏数值→`bad_number`；坏时间/exit<entry→`bad_timestamp`；坏方向→`bad_side`；坏 action→`bad_action`；数量 0/1.5→`bad_quantity`；合约 `EURUSD`→`unsupported_symbol`；空必需值→`missing_value`；重复表头列→`duplicate_column`；仅 CLOSE→`unmatched_exit`；超量 CLOSE→`over_close`；`.txt`/非法 fmt→`unsupported_format`；非 UTF-8 字节→`bad_encoding`；⑥ 中文别名探针（`交易编号,合约,方向,开仓时间,开仓价,平仓时间,平仓价,数量,止损价,手续费,盈亏,R,备注`，2 行 多/空）→ 2 笔（LONG ES `pnl_usd=397.9`、R 2.0；SHORT NQ `pnl_usd=200.0`、R 1.0，flags 空）；英文别名探针（`open_time/qty/stop_loss/commission/pnl/r/buy`）→ 1 笔 `pnl_usd=98.5`、R 2.5、LONG；既有 `tests/fixtures/synthetic/synthetic-ledger.csv` → 4 笔，fees 2.1/2.1/4.2/2.1，pnl 242.9/222.9/-229.2/-452.1，`r_multiple` 全 null；⑦ 夹具 `ledger_fill_level.csv`：`rows_total > rows_kept`、trades ≥3、存在 `fills` ≥3 的交易、存在 `r_multiple=null` 的交易、存在 fees>0 的交易、存在同标的同秒异向反手对、日期均 2030、flags 合法；`ledger_aliases.csv`：mode trade、trades ≥2；⑧ CLI：`--ledger evals/seed/synthetic_ledger.csv --out <tmp>` 退出 0、stdout 含 `trades=6`、`--out` JSON 与 `parse_ledger` 相等；坏夹具退出 2 且 stderr 含 `ERROR:` 与 `missing_required_column`。 | C2 | 全部探针断言通过（seed 6 笔 + 探针 ≥14 组）；`errors=0` | C2 输出；`tests/test_ledger_parse.py` | QA 执行；Leader 终验 |
| **AC3** XLSX（标准库）与 CSV 等价 | ① `parse_ledger("tests/fixtures/synthetic/ledger_fill_level.xlsx")` 的 `source_format="xlsx"`，除 `source_format` 外与 `parse_ledger("tests/fixtures/synthetic/ledger_fill_level.csv")` 完全相等；② 临时最小 XLSX 探针（`zipfile` 构造，含 `[Content_Types].xml`、`_rels/.rels`、`xl/workbook.xml`、`xl/_rels/workbook.xml.rels`、`xl/styles.xml`）：`sharedStrings` + 数值 + 日期样式序列（serial 换算 1900 系统，`cellXfs` `numFmtId=14`）→ 1 trade，`entry_time`/`exit_time` 等于 2030-04-01T14:00:00Z / 14:30:00Z，`pnl_usd=400.0`、`r_multiple=2.0`；`inlineStr` 探针 → 1 trade `pnl_usd=400.0`；③ 2 个工作表 → `unsupported_xlsx`；损坏 ZIP 字节 → `bad_xlsx`；④ 不依赖第三方：C1 的 AST 检查 0 非标准库导入，且 `pyproject.toml`/`ci.yml` 未被修改（无 `openpyxl`/`pandas`）。 | C3 | CSV≡XLSX（除 `source_format`）；探针 2 通过、拒绝 2；0 新依赖 | C3 输出；`tests/test_ledger_xlsx.py`；`tests/fixtures/synthetic/ledger_fill_level.xlsx` | QA 执行；Leader 终验 |
| **AC4** 信息级别判定（L0/L1）与边界 | ① `review_entry("evals/seed/synthetic_ledger.csv")`：`info_level="L0"`、`market_data_read=false`、`market_data_notice` 含 `未读取行情`、`disclaimer` 含 `不构成投资建议`、`context=null`、`context_assessment=null`、`info_level_notice` 含 `L0` 与 `未读取行情`；`unverifiable` 恰 9 项、`context_provided` 全 false、合并文本含 `HTF`/`DOL`/`清扫`/`位移`/`IFVG`/`CISD`/`SMT`/`PDA`/`盘前`/`滑点`；② `review_entry(seed, context={})`、`context={"htf_bias": null, "notes": null}` 仍为 L0；`review_entry(parse_ledger(seed))` 与 `review_entry(parse_ledger(seed)["trades"])` 的报告与直接传路径相等；③ `review_entry(seed, context={"htf_bias": "bullish"})` → `info_level="L1"`、`context.htf_bias="bullish"`（17 键齐全）、`context_assessment.user_reported=true`、`verified=false`、`provided_fields=["htf_bias"]`、`info_level_notice` 含 `L1`/`用户自报`/`未验证`；`unverifiable` 中 `context_fields` 含 `htf_bias` 的项 `context_provided=true`、其余 8 项 false；`context={"notes": "用户自报说明"}` 也判 L1；④ 非法上下文：`{"ohlcv": []}`、`{"info_level": "L2"}`、`{"htf_bias": "up"}`、`{"liquidity_sweep": "yes"}`、`{"notes": 123}`、`{"notes": "<501 字符>"}`、非 dict 的 `"L2"` → 均抛 `ReviewError` 且 `code="bad_context"`；⑤ CLI：`--context <tmp json>`（对象）→ 退出 0、`--out-json` 中 `info_level="L1"`、`--out-md` 含 `L1`；`--context` 为 JSON 数组或坏 JSON → 退出 2、stderr 含 `ERROR:` 与 `bad_context`。 | C4 | L0/L1 判定与 6 组非法上下文全部符合；CLI 正常/异常行为符合 | C4 输出；`tests/test_entry_review.py` | QA 执行；领域审校复核；Leader 终验 |
| **AC5** 规则三态与证据级别 | ① 报告 `findings` 恰 38 条，rule_id 顺序与 rubric 完全一致；每条含 `rule_id/category/rule_strength/decision_eligible/status/evidence/evidence_level/citations/required_evidence/needs`，`status` ∈ {pass,fail,unknown,na}，`evidence_level` ∈ 6 枚举，`required_evidence` 与 rubric 逐字一致，`status=="unknown"` 时 `needs` 非空、其余为 null；evidence 关键词规则（user_reported→含「用户自报」；needs_human_judgment→含「人工判断」；not_applicable→含「不适用」或「不用于判定」；unverifiable→含「无法验证」「未读取行情」「交割单」「无法」之一）；② L0：AF-1..5、AF-7、LQ-1..7、TIER-A+/A-/B、IFVG-1..5、CISD-1..5、RISK-1..6 全部 `status="unknown"`；其中主观 5 条 `needs_human_judgment`，其余 27 条 `unverifiable`；AF-6 与 REVIEW-1..5 为 `na/not_applicable`；`summary` 为 pass=0、fail=0、unknown=32、na=6，`by_evidence_level` 合计 38；③ L1 `FAV`：13 条 pass（AF-1..5、LQ-3..7、RISK-1..3，`user_reported`）、14 条 `unknown/unverifiable`、5 条 `unknown/needs_human_judgment`、6 条 `na/not_applicable`；L1 `ADV`：13 条 fail（同上 13 条，`user_reported`）、pass=0；④ L1 部分上下文 `{"htf_bias":"bullish"}`：AF-1 pass、LQ-5 pass，AF-2/AF-3/RISK-1 等未提供字段的规则仍 `unknown`（缺证据不默认 pass）；⑤ 主观规则（`rule_strength=="主观"`）在 L0/L1 均不出现 pass/fail；⑥ `grade=="无法判定"` 在 L0/L1 均成立，不出现 A+ 档位；⑦ 不倒推：构造全盈利与全亏损临时交割单，L0 findings 的 `(rule_id,status,evidence_level)` 完全相同；`ADV` 上下文用于全盈利单仍 13 条 fail；`FAV` 上下文用于全亏损单仍 13 条 pass。 | C5 | 38/38 结构与枚举合法；L0 期望 27/5/6 全中；FAV 13 pass、ADV 13 fail；部分上下文与不倒推通过 | C5 输出；`docs/testing/ITER-20261229-05-ledger-entry-review-raw/` | QA 执行；领域审校复核；Leader 终验 |
| **AC6** 引用有效性（子集 + 回源） | ① 对 L0 与 L1 报告：每条 finding 的 `citations` 非空，每项为四字段对象，且四字段完全等于 rubric 中该 `rule_id` 的某条既有 citation（子集关系；不得新增/改写）；② 结构：`source_id` ∈ manifest `sources` 且 ∉ `missing`；`file` == manifest `path` 的 basename；`locator` 非空；`quote` 非空且长度 ≤120；③ 有 `$XINSHEN_CORPUS_DIR` 且为目录时：`CitationValidator(manifest, corpus).validate(c)` 对报告全部引用判 `verdict="valid"` 且 `reason_code="ok"`（100%），并回归校验 rubric 既有 148 条引用 148/148 `valid/ok`；无 env 时跳过回源并在输出中标注 `corpus=unset`（结构 + 子集仍须通过）。 | C6 | 子集 100%；结构 0 违规；有 env 时回源 valid 100%（148/148 回归） | C6 输出；`docs/testing/ITER-20261229-05-ledger-entry-review-raw/` | QA 执行；合规审校复核；Leader 终验 |
| **AC7** 报告 JSON / Markdown 契约与样例一致 | ① 顶层键齐全（§4.2.6 的 16 键）；`schema_version="1.0"`、`report_type="entry-review"`、`summary` 键齐全且 `pass+fail+unknown+na=38`、`findings=38`、`trades=6`、`r_defined=5`、`r_undefined=1`、`fees_usd=0.0`、`net_pnl_usd=1750.0`、`by_evidence_level` 合计 38；② `trades` 中 SYN-0005 `r_multiple is None`，其余 R 与 pnl 与 `record_review_case.json` 期望一致；报告 JSON/MD 不含 `2026-` 运行日期、不含本机路径；③ `render_markdown(review_entry(seed))` 与 `examples/reports/entry-review-sample.md` 逐字节相等；样例 ≥40 行；④ 渲染首 20 行同时含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证项`；8 个二级标题按序齐全；含 38 个 rule_id 与 `SYN-0001`…`SYN-0006`；交易摘要表为 13 列 `|` 表格（以 `|` 开头结尾），单元格精确核对：SYN-0001 `pnl_usd=400.00`/`r_multiple=2.0000`、SYN-0002 `-200.00`/`-1.0000`、SYN-0003 `1200.00`/`3.0000`、SYN-0004 `0.00`/`0.0000`、SYN-0006 `50.00`/`2.5000`、SYN-0005 `stop_price` 与 `r_multiple` 两列均为 `—`（不得反推 R 数字）；⑤ 模板含 14 个占位符；`render_markdown` 用临时模板 `X {{info_level}} Y` 得 `X L0 Y`，未知占位符 `{{nope}}` 抛 `ReviewError(code="template_error")`；⑥ 渲染文本与 JSON 中禁用词正向命中 0；⑦ CLI `--ledger evals/seed/synthetic_ledger.csv --out-json <tmp> --out-md <tmp>` 退出 0、stdout 含 `info_level=L0` 与 `grade=无法判定`、产出 JSON 字节等于规范 JSON、MD 字节等于样例。 | C7 | 16 顶层键；summary 计数一致；样例逐字节一致；首屏 5 关键词齐；`—` 渲染正确；0 禁用词 | C7 输出；`examples/reports/entry-review-sample.md`；`templates/entry-review.md` | QA 执行；合规审校复核；Leader 终验 |
| **AC8** 确定性与测试 / 回归 | ① 两次 `review_entry(seed)` 的规范 JSON 逐字节一致；两次 `render_markdown` 逐字节一致；两次 CLI `--out-json`/`--out-md` 输出字节一致；② `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed ≥190、skipped=0；③ 原有 11 个测试文件合计 passed ≥157、退出 0；④ `tests/test_ledger_*.py` 至少 2 个文件（含 `test_ledger_parse.py`、`test_ledger_xlsx.py`），合计 passed ≥21；`tests/test_entry_review.py` passed ≥12；各自退出 0、skipped=0；⑤ `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下 `tests/test_ledger_*.py` + `tests/test_entry_review.py` 退出 0、passed ≥33、skipped=0；⑥ 关键字覆盖：`test_ledger_parse.py` 含 `parse_ledger`/`load_trades`/`LedgerError`/`r_multiple`/`部分出场`/`反手`/`FIFO`/`去重`/`费用`/`别名`；`test_ledger_xlsx.py` 含 `parse_ledger`/`xlsx`/`sharedStrings`/`inlineStr`/`日期` 或 `date`；`test_entry_review.py` 含 `review_entry`/`render_markdown`/`ReviewError`/`info_level`/`evidence_level`/`unknown`/`citations`/`无法判定`/`user_reported`/`确定性` 或 `determinis`。 | C8 | `total_passed ≥ 190`；`orig_passed ≥ 157`；`ledger ≥ 21`；`review ≥ 12`；两跑字节一致；hostile env 通过；0 skipped | C8 输出；`docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md` | QA 执行；Leader 终验 |
| **AC9** 文档 / 合规扫描 / QA 与审校证据 | ① `docs/usage/entry-review.md` ≥40 行，6 个必需二级标题齐全，全部必需关键词出现（§4.4）；② `examples/reports/entry-review-sample.md` ≥40 行且含 `不构成投资建议`、`未读取行情`、`信息级别`、`L0`、`无法判定`、`无法验证`、`SYN-0001`…`SYN-0006`；③ 公开交付物合规扫描 0 违规（范围：`src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/reports/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/` 与 `knowledge/terminology.md`；本机路径/个人邮箱/凭据/`xsec_token`/禁用词按 §2 规则）；④ 新增文件（ledger/review 源码、模板、usage、样例、3 个测试、synthetic `ledger_*` 夹具）体系隔离 0 违规；⑤ QA 证据：`docs/testing/ITER-20261229-05-ledger-entry-review-test-plan.md` ≥20 行且含 `AC1`；`docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md` ≥20 行、含 `通过` 与 `AC1`…`AC9`；`docs/testing/ITER-20261229-05-ledger-entry-review-raw/` 至少 1 个文件；⑥ 领域审校报告 `docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md` ≥20 行：自最后一个含「最终结论」的行起至文末的最终结论段含 `通过`、不含 `不通过`、含 `驳回：0`（正则 `驳回\s*[:：]\s*0`）；全文不含 `最终结论：不通过`、不含非零 `驳回：N`（`[1-9]`）；全文含 `L0`、`L1`、`user_reported`、`unverifiable` 或 `无法验证`；⑦ 合规审校报告 `docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md` ≥20 行且满足同一最终结论判定（最终结论段含 `通过` 与 `驳回：0`，全文无 `最终结论：不通过`、无非零 `驳回：N`）；⑧ 上述 QA/审校证据文件与 14 个交付物均在待提交文件集合。 | C9 | `violations=0`；QA/审校证据齐备且最终结论=通过/驳回 0；证据未落盘即 FAIL | C9 输出；`docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md`；`docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md`；`docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md` | QA 执行（C9 审校后终态复跑）；合规审校复核；Leader 终验 |

### 5.1 逐条检查命令（可直接复制执行）

> 前置：在仓库根执行（脚本自会 `cd` 到 git 根）；Python ≥3.10；`python3 -m pytest` 可用；`$XINSHEN_CORPUS_DIR` 可选（C6 在已导出且为目录时回源校验规则引用；未导出时 C6 标注 `corpus=unset` 并以结构+子集校验判定）。C1–C8 在构建、夹具、文档与样例完成后执行；C9 的 QA/审校证据检查在 `qa-iter5` 报告与两位审校报告落盘后终态复跑（证据未落盘时 C9 输出 FAIL，不得提前 PASS）。C1–C9 各自打印 `ACn PASS/FAIL` 与 `ERR` 行并以退出码 0/1 返回；脚本整体退出码在任一 C 失败时为 1、全部通过时为 0。脚本不联网、不写仓库文件（仅临时目录）。

```bash
: "${XINSHEN_CORPUS_DIR:-}"
cd "$(git rev-parse --show-toplevel)" || { echo "ERR 不在 git 仓库内"; exit 2; }
RC=0
# ---- C1 交付物 / API / CLI / 依赖 / 路径卫生 ----
python3 - <<'PY' || RC=1
import ast, json, os, re, subprocess, sys, pathlib
root = pathlib.Path(".")
e = []
need = [
 "src/premise_distill/ledger/__init__.py",
 "src/premise_distill/ledger/__main__.py",
 "src/premise_distill/review/__init__.py",
 "src/premise_distill/review/entry_review.py",
 "templates/entry-review.md",
 "tests/fixtures/synthetic/ledger_fill_level.csv",
 "tests/fixtures/synthetic/ledger_fill_level.xlsx",
 "tests/fixtures/synthetic/ledger_aliases.csv",
 "tests/fixtures/synthetic/ledger_bad_missing_column.csv",
 "tests/test_ledger_parse.py",
 "tests/test_ledger_xlsx.py",
 "tests/test_entry_review.py",
 "docs/usage/entry-review.md",
 "examples/reports/entry-review-sample.md",
]
e += [f"缺 {p}" for p in need if not (root / p).is_file()]
py = []
for d in ("src/premise_distill/ledger", "src/premise_distill/review"):
    dd = root / d
    if dd.is_dir(): py += sorted(dd.rglob("*.py"))
mods = set()
for f in py:
    try: t = ast.parse(f.read_text(encoding="utf-8"))
    except SyntaxError as x: e.append(f"语法错误 {f}: {x}"); continue
    for n in ast.walk(t):
        if isinstance(n, ast.Import): mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module: mods.add(n.module.split(".")[0])
std = set(sys.stdlib_module_names) | {"premise_distill"}
e += [f"非标准库导入 {m}" for m in sorted(mods - std)]
BADMOD = {"socket", "urllib", "http", "ftplib", "smtplib", "telnetlib", "xmlrpc", "requests", "httpx", "aiohttp", "websockets", "openai", "anthropic", "transformers", "openpyxl", "pandas", "xlrd", "numpy"}
e += [f"禁用模块 {m}" for m in sorted(mods & BADMOD)]
pp = (root / "pyproject.toml").read_text(encoding="utf-8").lower() if (root / "pyproject.toml").is_file() else ""
ci = (root / ".github/workflows/ci.yml").read_text(encoding="utf-8").lower() if (root / ".github/workflows/ci.yml").is_file() else ""
for name in ("openpyxl", "pandas", "xlrd"):
    if name in pp: e.append(f"pyproject.toml 含 {name}（本迭代冻结零新依赖）")
    if name in ci: e.append(f"ci.yml 含 {name}（本迭代冻结 CI 安装步骤不变）")
if "python -m pip install pytest pyyaml" not in ci: e.append("ci.yml 安装步骤不再是 pytest PyYAML")
env = {**os.environ, "PYTHONPATH": str((root / "src").resolve())}
for mod, toks in [
  ("premise_distill.ledger", ["--ledger", "--out", "--format"]),
  ("premise_distill.review.entry_review", ["--ledger", "--context", "--format", "--out-json", "--out-md"]),
]:
    r = subprocess.run([sys.executable, "-m", mod, "--help"], capture_output=True, text=True, env=env)
    o = r.stdout + r.stderr
    e += [f"{mod} --help 缺 {tk}" for tk in toks if tk not in o]
    if r.returncode: e.append(f"{mod} --help 退出码 {r.returncode}")
r = subprocess.run([sys.executable, "-c", "from premise_distill.ledger import parse_ledger, load_trades, LedgerError; from premise_distill.review import review_entry, render_markdown, ReviewError; from premise_distill.review.entry_review import review_entry as a, render_markdown as b, ReviewError as c"], capture_output=True, text=True, env=env)
if r.returncode: e.append("公开 API 导入失败: " + (r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "unknown"))
out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], capture_output=True)
pending = [x for x in out.stdout.decode("utf-8", "ignore").split("\0") if x]
BADP = re.compile(r"^data/|^private/|(^|/)(transcripts_zh|transcripts_fixed|corpus|raw|media|cleaned)/|\.(mp4|srt|wav|m4a|mp3)$|\.raw\.txt$|\.(sqlite|sqlite3|db)$|(^|/)[^/]*token[^/]*(/|$)|" + re.escape(chr(64)))
e += [f"待提交路径含禁用模式 {f}" for f in pending if BADP.search(f)]
LED = re.compile(r"(^|/)(trades?|ledger|交割单)[^/]*$", re.I)
e += [f"待提交文件名疑似个人交割单（仅 tests/fixtures/synthetic/ 豁免）{f}" for f in pending if LED.search(f) and not f.startswith("tests/fixtures/synthetic/")]
for f in need:
    if f.startswith("tests/fixtures/synthetic/") or f in ("templates/entry-review.md", "docs/usage/entry-review.md", "examples/reports/entry-review-sample.md"):
        if f not in pending: e.append(f"{f} 不在待提交文件集合（可能被 ignore）")
print("AC1", "PASS" if not e else "FAIL", f"files={len(py)} pending={len(pending)}")
[print("ERR", x) for x in e[:60]]
sys.exit(bool(e))
PY
# ---- C2 交割单解析（CSV / 种子回归 / 配对与错误处理） ----
python3 - <<'PY' || RC=1
import json, os, pathlib, subprocess, sys, tempfile
root = pathlib.Path(".")
py = sys.executable
sys.path.insert(0, str((root / "src").resolve()))
e = []
def close(a, b, tol=1e-6):
    return isinstance(a, (int, float)) and not isinstance(a, bool) and abs(float(a) - float(b)) <= tol
def csv_text(header, rows):
    return "\n".join([header] + rows) + "\n"
TH = "trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,fees,pnl_usd,r_multiple"
FH = "fill_id,symbol,side,action,time,price,quantity,fee,stop_price"
try:
    from premise_distill.ledger import parse_ledger, load_trades, LedgerError
except Exception as x:
    print("AC2 FAIL import:", type(x).__name__, x); print("ERR 无法导入 premise_distill.ledger 公开 API"); sys.exit(1)
FLAGS = {"r_mismatch", "r_unverifiable", "pnl_mismatch", "stop_conflict", "stop_invalid"}
seed = "evals/seed/synthetic_ledger.csv"
P = {}
try:
    P = parse_ledger(seed)
    if P.get("schema_version") != "1.0": e.append(f"parse schema_version={P.get('schema_version')} 应为 '1.0'")
    if P.get("source_format") != "csv": e.append(f"source_format={P.get('source_format')} 应为 csv")
    if P.get("mode") != "trade": e.append(f"mode={P.get('mode')} 应为 trade")
    if (P.get("rows_total"), P.get("rows_kept"), P.get("duplicates_removed")) != (6, 6, 0):
        e.append(f"seed 行计数={(P.get('rows_total'), P.get('rows_kept'), P.get('duplicates_removed'))} 应为 (6,6,0)")
    tr = P.get("trades") or []
    if len(tr) != 6: e.append(f"seed trades={len(tr)} 应为 6")
    EXP = [
        ("SYN-0001", "NQ", "LONG", "2030-01-15T14:30:00Z", "2030-01-15T14:48:00Z", 21500.25, 21520.25, 1, 21490.25, 0.0, 400.0, 2.0),
        ("SYN-0002", "NQ", "SHORT", "2030-01-16T15:10:00Z", "2030-01-16T15:42:00Z", 21540.0, 21550.0, 1, 21550.0, 0.0, -200.0, -1.0),
        ("SYN-0003", "ES", "LONG", "2030-02-03T14:45:00Z", "2030-02-03T15:20:00Z", 5420.5, 5432.5, 2, 5416.5, 0.0, 1200.0, 3.0),
        ("SYN-0004", "ES", "SHORT", "2030-02-04T15:00:00Z", "2030-02-04T15:25:00Z", 5432.0, 5432.0, 1, 5437.0, 0.0, 0.0, 0.0),
        ("SYN-0005", "NQ", "LONG", "2030-02-11T14:35:00Z", "2030-02-11T15:05:00Z", 21800.0, 21815.0, 1, None, 0.0, 300.0, None),
        ("SYN-0006", "MNQ", "LONG", "2030-02-18T14:40:00Z", "2030-02-18T15:12:00Z", 22000.0, 22025.0, 1, 21990.0, 0.0, 50.0, 2.5),
    ]
    if len(tr) == 6:
        for t, X in zip(tr, EXP):
            tid, rt, side, et, xt, ep, xp, q, sp, fee, pnl, r = X
            if t.get("trade_id") != tid: e.append(f"seed trade_id {t.get('trade_id')} 应为 {tid}")
            if t.get("root") != rt: e.append(f"{tid} root={t.get('root')} 应为 {rt}")
            if t.get("side") != side: e.append(f"{tid} side={t.get('side')} 应为 {side}")
            if t.get("entry_time") != et or t.get("exit_time") != xt: e.append(f"{tid} 时间不符 {t.get('entry_time')} {t.get('exit_time')}")
            if not close(t.get("entry_price"), ep) or not close(t.get("exit_price"), xp): e.append(f"{tid} 价格不符 {t.get('entry_price')} {t.get('exit_price')}")
            if t.get("quantity") != q: e.append(f"{tid} quantity={t.get('quantity')} 应为 {q}")
            if sp is None:
                if t.get("stop_price") is not None: e.append(f"{tid} stop_price 应为 null")
            elif not close(t.get("stop_price"), sp): e.append(f"{tid} stop_price={t.get('stop_price')} 应为 {sp}")
            if not close(t.get("fees"), fee): e.append(f"{tid} fees={t.get('fees')} 应为 {fee}")
            if not close(t.get("pnl_usd"), pnl): e.append(f"{tid} pnl_usd={t.get('pnl_usd')} 应为 {pnl}")
            if r is None:
                if t.get("r_multiple") is not None: e.append(f"{tid} r_multiple 应为 null")
            elif not close(t.get("r_multiple"), r): e.append(f"{tid} r_multiple={t.get('r_multiple')} 应为 {r}")
            if t.get("flags") != []: e.append(f"{tid} flags 应为 [] 实得 {t.get('flags')}")
            fl = t.get("fills") or []
            if len(fl) != 2 or [x.get("action") for x in fl] != ["OPEN", "CLOSE"]: e.append(f"{tid} fills 应含 OPEN+CLOSE 两条")
    if load_trades(seed) != tr: e.append("load_trades 与 parse_ledger['trades'] 不一致")
    if json.dumps(parse_ledger(seed), ensure_ascii=False) != json.dumps(P, ensure_ascii=False): e.append("parse_ledger 两次结果不一致")
except Exception as x:
    e.append(f"seed 回归异常 {type(x).__name__}: {x}")
with tempfile.TemporaryDirectory() as td:
    def perr(name, text):
        p = pathlib.Path(td) / name
        p.write_text(text, encoding="utf-8")
        try:
            parse_ledger(str(p)); return None
        except LedgerError as x:
            return getattr(x, "code", None)
        except Exception as x:
            return "OTHER:" + type(x).__name__
    def pdoc(name, text):
        p = pathlib.Path(td) / name
        p.write_text(text, encoding="utf-8")
        return parse_ledger(str(p))
    def trow(trade_id="T", symbol="NQZ30", side="LONG", et="2030-04-01T14:00:00Z", ep="21000.00", xt="2030-04-01T14:30:00Z", xp="21020.00", q="1", stop="20990.00", fee="", pnl="", r=""):
        return ",".join([trade_id, symbol, side, et, ep, xt, xp, q, stop, fee, pnl, r])
    # 探针 1：部分出场 + 费用
    try:
        d = pdoc("p1.csv", csv_text(FH, [
            "P1-E,NQZ30,LONG,OPEN,2030-03-01T14:30:00Z,21000.00,2,2.00,20995.00",
            "P1-X1,NQZ30,LONG,CLOSE,2030-03-01T14:40:00Z,21010.00,1,1.00,",
            "P1-X2,NQZ30,LONG,CLOSE,2030-03-01T14:50:00Z,21020.00,1,1.00,",
        ]))
        ts = d.get("trades") or []
        if len(ts) != 1: e.append(f"部分出场探针 trades={len(ts)} 应为 1")
        else:
            t = ts[0]
            if not close(t.get("entry_price"), 21000.0) or not close(t.get("exit_price"), 21015.0): e.append(f"部分出场均价不符 {t.get('entry_price')} {t.get('exit_price')}")
            if t.get("quantity") != 2: e.append(f"部分出场 quantity={t.get('quantity')} 应为 2")
            if not close(t.get("stop_price"), 20995.0): e.append("部分出场 stop_price 不符")
            if not close(t.get("fees"), 4.0): e.append(f"部分出场 fees={t.get('fees')} 应为 4.0")
            if not close(t.get("pnl_usd"), 596.0): e.append(f"部分出场 pnl_usd={t.get('pnl_usd')} 应为 596.0（净=gross600-费用4）")
            if not close(t.get("r_multiple"), 3.0): e.append(f"部分出场 r_multiple={t.get('r_multiple')} 应为 3.0")
            if len(t.get("fills") or []) != 3: e.append("部分出场 fills 应为 3 条")
            if t.get("flags") != []: e.append(f"部分出场 flags 应为 [] 实得 {t.get('flags')}")
    except Exception as x:
        e.append(f"部分出场探针异常 {type(x).__name__}: {x}")
    # 探针 2：FIFO 部分平仓（仍持仓）+ 探针 2b：多 entry 多 exit 全平
    try:
        d = pdoc("p2.csv", csv_text(FH, [
            "F1,ESZ30,LONG,OPEN,2030-03-02T14:00:00Z,5000.00,1,0,4990.00",
            "F2,ESZ30,LONG,OPEN,2030-03-02T14:05:00Z,5010.00,1,0,",
            "F3,ESZ30,LONG,CLOSE,2030-03-02T14:10:00Z,5020.00,1,0,",
        ]))
        if d.get("trades") != []: e.append("FIFO 部分平仓：仍持仓时 trades 应为空")
        op = d.get("open_positions") or []
        if len(op) != 1: e.append(f"FIFO 部分平仓 open_positions={len(op)} 应为 1")
        else:
            o = op[0]
            if not close(o.get("entry_price"), 5010.0): e.append(f"FIFO 剩余 entry_price={o.get('entry_price')} 应为 5010（先进先出先平 5000）")
            if o.get("quantity") != 1: e.append(f"FIFO 剩余 quantity={o.get('quantity')} 应为 1")
            if not close(o.get("realized_pnl_usd"), 1000.0): e.append(f"FIFO 已实现 realized_pnl_usd={o.get('realized_pnl_usd')} 应为 1000")
    except Exception as x:
        e.append(f"FIFO 部分平仓探针异常 {type(x).__name__}: {x}")
    try:
        d = pdoc("p2b.csv", csv_text(FH, [
            "G1,ESZ30,LONG,OPEN,2030-03-03T14:00:00Z,5000.00,1,0,4995.00",
            "G2,ESZ30,LONG,OPEN,2030-03-03T14:05:00Z,5010.00,1,0,",
            "G3,ESZ30,LONG,CLOSE,2030-03-03T14:10:00Z,5020.00,1,0,",
            "G4,ESZ30,LONG,CLOSE,2030-03-03T14:15:00Z,5030.00,1,0,",
        ]))
        ts = d.get("trades") or []
        if len(ts) != 1: e.append(f"多 entry 多 exit 探针 trades={len(ts)} 应为 1")
        else:
            t = ts[0]
            if not close(t.get("entry_price"), 5005.0) or not close(t.get("exit_price"), 5025.0): e.append(f"多 entry 均价不符 {t.get('entry_price')} {t.get('exit_price')}")
            if t.get("quantity") != 2: e.append("多 entry quantity 应为 2")
            if not close(t.get("pnl_usd"), 2000.0): e.append(f"多 entry pnl_usd={t.get('pnl_usd')} 应为 2000.0")
            if not close(t.get("r_multiple"), 2.0): e.append(f"多 entry r_multiple={t.get('r_multiple')} 应为 2.0")
            if len(t.get("fills") or []) != 4: e.append("多 entry fills 应为 4 条")
    except Exception as x:
        e.append(f"多 entry 探针异常 {type(x).__name__}: {x}")
    # 探针 3：显式反手（同秒 OPEN 行在 CLOSE 行前）+ 探针 3b：隐式反向 OPEN
    try:
        d = pdoc("p3.csv", csv_text(FH, [
            "R1,NQZ30,LONG,OPEN,2030-03-04T14:00:00Z,21000.00,1,0,20990.00",
            "R3,NQZ30,SHORT,OPEN,2030-03-04T14:30:00Z,21020.00,1,0,21030.00",
            "R2,NQZ30,LONG,CLOSE,2030-03-04T14:30:00Z,21020.00,1,0,",
            "R4,NQZ30,SHORT,CLOSE,2030-03-04T15:00:00Z,21000.00,1,0,",
        ]))
        ts = d.get("trades") or []
        if len(ts) != 2: e.append(f"显式反手 trades={len(ts)} 应为 2")
        else:
            a, b = ts
            if a.get("side") != "LONG" or b.get("side") != "SHORT": e.append("显式反手两笔方向应 LONG→SHORT")
            if a.get("exit_time") != "2030-03-04T14:30:00Z" or b.get("entry_time") != "2030-03-04T14:30:00Z": e.append("显式反手同秒先平后开时间不符")
            if not close(a.get("pnl_usd"), 400.0) or not close(b.get("pnl_usd"), 400.0): e.append(f"显式反手 pnl 应各 400 实得 {a.get('pnl_usd')} {b.get('pnl_usd')}")
    except Exception as x:
        e.append(f"显式反手探针异常 {type(x).__name__}: {x}")
    try:
        d = pdoc("p3b.csv", csv_text(FH, [
            "I1,NQZ30,LONG,OPEN,2030-03-05T14:00:00Z,21000.00,1,0,20990.00",
            "I2,NQZ30,SHORT,OPEN,2030-03-05T14:30:00Z,21020.00,2,0,21030.00",
            "I3,NQZ30,SHORT,CLOSE,2030-03-05T15:00:00Z,21000.00,1,0,",
        ]))
        ts = d.get("trades") or []
        if len(ts) != 2: e.append(f"隐式反手 trades={len(ts)} 应为 2")
        else:
            a, b = ts
            if a.get("side") != "LONG" or b.get("side") != "SHORT": e.append("隐式反手两笔方向应 LONG→SHORT")
            if not close(a.get("pnl_usd"), 400.0) or not close(b.get("pnl_usd"), 400.0): e.append("隐式反手 pnl 应各 400")
            if not close(b.get("stop_price"), 21030.0): e.append("隐式反手新仓 stop 应为 21030")
    except Exception as x:
        e.append(f"隐式反手探针异常 {type(x).__name__}: {x}")
    # 探针 4-6：去重
    try:
        d = pdoc("p4.csv", csv_text(FH, [
            "D1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21000.00,1,0,20990.00",
            "D2,NQZ30,LONG,CLOSE,2030-03-06T14:30:00Z,21020.00,1,0,",
            "D1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21000.00,1,0,20990.00",
        ]))
        if (d.get("rows_total"), d.get("rows_kept"), d.get("duplicates_removed")) != (3, 2, 1): e.append(f"fill_id 去重计数不符 {(d.get('rows_total'), d.get('rows_kept'), d.get('duplicates_removed'))}")
        if len(d.get("trades") or []) != 1 or not close(d["trades"][0].get("pnl_usd"), 400.0): e.append("fill_id 去重后交易不符")
    except Exception as x:
        e.append(f"fill_id 去重探针异常 {type(x).__name__}: {x}")
    try:
        row = trow(trade_id="T-1", et="2030-03-07T14:00:00Z", xt="2030-03-07T14:30:00Z")
        d = pdoc("p5.csv", csv_text(TH, [row, row]))
        if (d.get("rows_total"), d.get("rows_kept"), d.get("duplicates_removed")) != (2, 1, 1): e.append(f"trade 级完全重复行去重计数不符 {(d.get('rows_total'), d.get('rows_kept'), d.get('duplicates_removed'))}")
        if len(d.get("trades") or []) != 1: e.append("trade 级去重后应 1 笔")
    except Exception as x:
        e.append(f"trade 级去重探针异常 {type(x).__name__}: {x}")
    rc = perr("p6.csv", csv_text(FH, [
        "C1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21000.00,1,0,20990.00",
        "C1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21001.00,1,0,20990.00",
    ]))
    if rc != "duplicate_conflict": e.append(f"fill_id 冲突应 duplicate_conflict 实得 {rc}")
    # 探针 7-9：R 与对账
    try:
        d = pdoc("p7.csv", csv_text(TH, [trow(trade_id="X1", et="2030-03-08T14:00:00Z", xt="2030-03-08T14:30:00Z", stop="", pnl="", r="2.0")]))
        t = (d.get("trades") or [{}])[0]
        if t.get("r_multiple") is not None: e.append(f"缺止损应 r_multiple=null 实得 {t.get('r_multiple')}")
        if "r_unverifiable" not in (t.get("flags") or []): e.append(f"缺止损+记录R 应含 r_unverifiable 实得 {t.get('flags')}")
        if not close(t.get("pnl_usd"), 400.0): e.append(f"缺止损探针 pnl_usd={t.get('pnl_usd')} 应为 400.0")
    except Exception as x:
        e.append(f"缺止损探针异常 {type(x).__name__}: {x}")
    try:
        d = pdoc("p8.csv", csv_text(TH, [trow(trade_id="X2", et="2030-03-09T14:00:00Z", xt="2030-03-09T14:30:00Z", pnl="999", r="5.0")]))
        t = (d.get("trades") or [{}])[0]
        if not close(t.get("r_multiple"), 2.0): e.append(f"记录R冲突应输出计算值 2.0 实得 {t.get('r_multiple')}")
        if not close(t.get("pnl_usd"), 400.0): e.append(f"记录pnl冲突应输出计算值 400.0 实得 {t.get('pnl_usd')}")
        if set(t.get("flags") or []) != {"r_mismatch", "pnl_mismatch"}: e.append(f"对账 flags 应为 r_mismatch+pnl_mismatch 实得 {t.get('flags')}")
    except Exception as x:
        e.append(f"记录冲突探针异常 {type(x).__name__}: {x}")
    try:
        d = pdoc("p9.csv", csv_text(TH, [trow(trade_id="X3", et="2030-03-09T15:00:00Z", xt="2030-03-09T15:30:00Z", stop="21000.00")]))
        t = (d.get("trades") or [{}])[0]
        if t.get("r_multiple") is not None or "stop_invalid" not in (t.get("flags") or []): e.append(f"stop==entry 应 r=null 且含 stop_invalid 实得 {t.get('r_multiple')} {t.get('flags')}")
    except Exception as x:
        e.append(f"stop_invalid 探针异常 {type(x).__name__}: {x}")
    # 探针 10：错误码
    err_cases = [
        ("empty_file", "e0.csv", ""),
        ("empty_file", "e1.csv", TH + "\n"),
        ("bad_number", "e2.csv", csv_text(TH, [trow(ep="abc")])),
        ("bad_timestamp", "e3.csv", csv_text(TH, [trow(et="2030-13-40T99:00:00Z")])),
        ("bad_side", "e4.csv", csv_text(TH, [trow(side="sideways")])),
        ("bad_quantity", "e6.csv", csv_text(TH, [trow(q="0")])),
        ("bad_quantity", "e7.csv", csv_text(TH, [trow(q="1.5")])),
        ("unsupported_symbol", "e8.csv", csv_text(TH, [trow(symbol="EURUSD")])),
        ("missing_value", "e11.csv", csv_text(TH, [trow(ep="")])),
        ("bad_timestamp", "e13.csv", csv_text(TH, [trow(et="2030-04-01T15:00:00Z", xt="2030-04-01T14:30:00Z")])),
        ("duplicate_column", "e12.csv", csv_text("trade_id,symbol,Symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price", ["T1,NQZ30,NQZ30,LONG,2030-04-01T14:00:00Z,21000,2030-04-01T14:30:00Z,21020,1,20990"])),
        ("bad_action", "e5.csv", csv_text(FH, ["H1,NQZ30,LONG,HOLD,2030-04-01T14:00:00Z,21000.00,1,0,20990.00"])),
        ("unmatched_exit", "e9.csv", csv_text(FH, ["U1,NQZ30,LONG,CLOSE,2030-04-01T14:00:00Z,21000.00,1,0,"])),
        ("over_close", "e10.csv", csv_text(FH, ["O1,NQZ30,LONG,OPEN,2030-04-01T14:00:00Z,21000.00,1,0,20990.00", "O2,NQZ30,LONG,CLOSE,2030-04-01T14:30:00Z,21020.00,2,0,"])),
    ]
    for want, name, text in err_cases:
        got = perr(name, text)
        if got != want: e.append(f"错误码探针 {name} 期望 {want} 实得 {got}")
    bad_file = pathlib.Path(td) / "e14.csv"
    bad_file.write_bytes(b"\xff\xfe\x00\x81bad-bytes")
    try:
        parse_ledger(str(bad_file)); e.append("非 UTF-8 字节应抛 bad_encoding 实得未报错")
    except LedgerError as x:
        if getattr(x, "code", None) != "bad_encoding": e.append(f"非 UTF-8 字节期望 bad_encoding 实得 {getattr(x, 'code', None)}")
    except Exception as x:
        e.append(f"非 UTF-8 字节异常 {type(x).__name__}: {x}")
    tfile = pathlib.Path(td) / "x.txt"
    tfile.write_text("not a ledger\n", encoding="utf-8")
    try:
        parse_ledger(str(tfile)); e.append("未知扩展名应抛 unsupported_format 实得未报错")
    except LedgerError as x:
        if getattr(x, "code", None) != "unsupported_format": e.append(f"未知扩展名期望 unsupported_format 实得 {getattr(x, 'code', None)}")
    except Exception as x:
        e.append(f"未知扩展名异常 {type(x).__name__}: {x}")
    try:
        parse_ledger(seed, fmt="tsv"); e.append("非法 fmt 应抛 unsupported_format 实得未报错")
    except LedgerError as x:
        if getattr(x, "code", None) != "unsupported_format": e.append(f"非法 fmt 期望 unsupported_format 实得 {getattr(x, 'code', None)}")
    except Exception as x:
        e.append(f"非法 fmt 异常 {type(x).__name__}: {x}")
    # 探针 11：中文 / 英文别名
    try:
        ZH = "交易编号,合约,方向,开仓时间,开仓价,平仓时间,平仓价,数量,止损价,手续费,盈亏,R,备注"
        d = pdoc("zh.csv", csv_text(ZH, [
            "A-1,ESZ30,多,2030-03-10T14:00:00Z,5420.50,2030-03-10T14:30:00Z,5428.50,1,5416.50,2.10,397.9,2.0,合成别名",
            "A-2,NQZ30,空,2030-03-10T15:00:00Z,21100.00,2030-03-10T15:20:00Z,21090.00,1,21110.00,0,200,1.0,合成别名",
        ]))
        ts = d.get("trades") or []
        if len(ts) != 2: e.append(f"中文别名探针 trades={len(ts)} 应为 2")
        else:
            a, b = ts
            if a.get("side") != "LONG" or not close(a.get("pnl_usd"), 397.9) or not close(a.get("r_multiple"), 2.0): e.append(f"中文别名 A-1 不符 {a.get('side')} {a.get('pnl_usd')} {a.get('r_multiple')}")
            if b.get("side") != "SHORT" or not close(b.get("pnl_usd"), 200.0) or not close(b.get("r_multiple"), 1.0): e.append(f"中文别名 A-2 不符 {b.get('side')} {b.get('pnl_usd')} {b.get('r_multiple')}")
            if a.get("flags") != [] or b.get("flags") != []: e.append("中文别名探针 flags 应为空")
    except Exception as x:
        e.append(f"中文别名探针异常 {type(x).__name__}: {x}")
    try:
        EH = "trade_id,symbol,side,open_time,open_price,close_time,close_price,qty,stop_loss,commission,pnl,r,notes"
        d = pdoc("en.csv", csv_text(EH, [
            "B-1,MNQZ30,buy,2030-03-11T14:00:00Z,22000,2030-03-11T14:30:00Z,22025,2,21990,1.5,98.5,2.5,合成英文别名",
        ]))
        ts = d.get("trades") or []
        if len(ts) != 1: e.append(f"英文别名探针 trades={len(ts)} 应为 1")
        else:
            t = ts[0]
            if t.get("side") != "LONG": e.append("英文别名 buy 应归一为 LONG")
            if not close(t.get("pnl_usd"), 98.5): e.append(f"英文别名 pnl_usd={t.get('pnl_usd')} 应为 98.5")
            if not close(t.get("r_multiple"), 2.5): e.append(f"英文别名 r_multiple={t.get('r_multiple')} 应为 2.5")
    except Exception as x:
        e.append(f"英文别名探针异常 {type(x).__name__}: {x}")
    # 探针 12：既有占位夹具 + 新夹具
    try:
        PL = parse_ledger("tests/fixtures/synthetic/synthetic-ledger.csv")
        pl = PL.get("trades") or []
        if len(pl) != 4: e.append(f"synthetic-ledger.csv trades={len(pl)} 应为 4")
        else:
            for t, fe, pn in zip(pl, [2.1, 2.1, 4.2, 2.1], [242.9, 222.9, -229.2, -452.1]):
                if not close(t.get("fees"), fe): e.append(f"synthetic-ledger.csv {t.get('trade_id')} fees={t.get('fees')} 应为 {fe}")
                if not close(t.get("pnl_usd"), pn): e.append(f"synthetic-ledger.csv {t.get('trade_id')} pnl_usd={t.get('pnl_usd')} 应为 {pn}")
                if t.get("r_multiple") is not None: e.append(f"synthetic-ledger.csv {t.get('trade_id')} 无止损应 r=null")
    except Exception as x:
        e.append(f"synthetic-ledger.csv 解析异常 {type(x).__name__}: {x}")
    try:
        FF = parse_ledger("tests/fixtures/synthetic/ledger_fill_level.csv")
        ft = FF.get("trades") or []
        if FF.get("rows_total", 0) <= FF.get("rows_kept", 0): e.append("ledger_fill_level.csv 未体现去重（rows_total 应 > rows_kept）")
        if len(ft) < 3: e.append(f"ledger_fill_level.csv trades={len(ft)} < 3")
        if not any(len(t.get("fills") or []) >= 3 for t in ft): e.append("ledger_fill_level.csv 缺多 fill/部分出场交易（fills ≥ 3）")
        if not any(t.get("r_multiple") is None for t in ft): e.append("ledger_fill_level.csv 缺缺止损交易（r_multiple=null）")
        if not any((t.get("fees") or 0) > 0 for t in ft): e.append("ledger_fill_level.csv 缺含费用交易")
        rev = False
        for i in range(len(ft)):
            for j in range(len(ft)):
                if i != j and ft[i].get("symbol") == ft[j].get("symbol") and ft[i].get("side") != ft[j].get("side") and ft[i].get("exit_time") == ft[j].get("entry_time"):
                    rev = True
        if not rev: e.append("ledger_fill_level.csv 缺同标的同秒先平后开反手对")
        for t in ft:
            if not str(t.get("entry_time", "")).startswith("2030-"): e.append("ledger_fill_level.csv 非 2030 合成日期")
            if any(fl not in FLAGS for fl in (t.get("flags") or [])): e.append(f"ledger_fill_level.csv 非法 flag {t.get('flags')}")
    except Exception as x:
        e.append(f"ledger_fill_level.csv 解析异常 {type(x).__name__}: {x}")
    try:
        FA = parse_ledger("tests/fixtures/synthetic/ledger_aliases.csv")
        if FA.get("mode") != "trade": e.append(f"ledger_aliases.csv mode={FA.get('mode')} 应为 trade")
        if len(FA.get("trades") or []) < 2: e.append("ledger_aliases.csv trades < 2")
    except Exception as x:
        e.append(f"ledger_aliases.csv 解析异常 {type(x).__name__}: {x}")
    # 探针 13：CLI
    try:
        env = {**os.environ, "PYTHONPATH": str((root / "src").resolve())}
        outp = pathlib.Path(td) / "l.json"
        r = subprocess.run([py, "-m", "premise_distill.ledger", "--ledger", seed, "--out", str(outp)], capture_output=True, text=True, env=env)
        if r.returncode != 0: e.append(f"ledger CLI 退出码 {r.returncode}: {(r.stdout + r.stderr).strip()[-160:]}")
        if "trades=6" not in r.stdout: e.append(f"ledger CLI stdout 缺 trades=6: {r.stdout.strip()[:120]}")
        if outp.is_file():
            try:
                if json.loads(outp.read_text(encoding="utf-8")) != P: e.append("ledger CLI --out JSON 与 parse_ledger 不一致")
            except Exception as x: e.append(f"ledger CLI --out JSON 解析失败 {x}")
        else: e.append("ledger CLI 未生成 --out 文件")
        rb = subprocess.run([py, "-m", "premise_distill.ledger", "--ledger", "tests/fixtures/synthetic/ledger_bad_missing_column.csv"], capture_output=True, text=True, env=env)
        if rb.returncode != 2: e.append(f"ledger CLI 坏文件退出码 {rb.returncode} 应为 2")
        if "ERROR:" not in (rb.stdout + rb.stderr) or "missing_required_column" not in (rb.stdout + rb.stderr): e.append("ledger CLI 坏文件未输出 ERROR/missing_required_column")
    except Exception as x:
        e.append(f"ledger CLI 探针异常 {type(x).__name__}: {x}")
print("AC2", "PASS" if not e else "FAIL", f"seed_trades={len(P.get('trades') or []) if isinstance(P, dict) else 0} errs={len(e)}")
[print("ERR", x) for x in e[:70]]
sys.exit(bool(e))
PY
# ---- C3 XLSX（标准库）与 CSV 等价 ----
python3 - <<'PY' || RC=1
import datetime, json, os, pathlib, sys, tempfile, zipfile
root = pathlib.Path(".")
sys.path.insert(0, str((root / "src").resolve()))
e = []
try:
    from premise_distill.ledger import parse_ledger, LedgerError
except Exception as x:
    print("AC3 FAIL import:", type(x).__name__, x); print("ERR 无法导入 premise_distill.ledger"); sys.exit(1)
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
CT = XML + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>'
RELS = XML + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'
def wb(n=1):
    sh = "".join(f'<sheet name="S{i}" sheetId="{i}" r:id="rId{1 if i == 1 else 3 + i}"/>' for i in range(1, n + 1))
    return XML + f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><workbookPr/><sheets>{sh}</sheets></workbook>'
def wbrels(n=1):
    rs = ['<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>',
          '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>']
    for i in range(2, n + 1):
        rs.append(f'<Relationship Id="rId{3 + i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>')
    return XML + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(rs) + "</Relationships>"
STYLES = XML + '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/><xf numFmtId="14" fontId="0" fillId="0" borderId="0" applyNumberFormat="1"/></cellXfs></styleSheet>'
def sheet(rows_xml):
    return XML + '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>' + "".join(rows_xml) + "</sheetData></worksheet>"
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def row(n, cells):
    return f'<row r="{n}">' + "".join(cells) + "</row>"
def c_s(ref, idx):
    return f'<c r="{ref}" t="s"><v>{idx}</v></c>'
def c_n(ref, val, style=None):
    s = f' s="{style}"' if style is not None else ""
    return f'<c r="{ref}"{s}><v>{val}</v></c>'
def c_i(ref, val):
    return f'<c r="{ref}" t="inlineStr"><is><t>{esc(val)}</t></is></c>'
def sst(items):
    return XML + f'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(items)}" uniqueCount="{len(items)}">' + "".join(f"<si><t>{esc(x)}</t></si>" for x in items) + "</sst>"
def write_xlsx(path, *, shared=None, sheet1_rows=None, n_sheets=1):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("_rels/.rels", RELS)
        z.writestr("xl/workbook.xml", wb(n_sheets))
        z.writestr("xl/_rels/workbook.xml.rels", wbrels(n_sheets))
        z.writestr("xl/styles.xml", STYLES)
        if shared is not None: z.writestr("xl/sharedStrings.xml", sst(shared))
        z.writestr("xl/worksheets/sheet1.xml", sheet(sheet1_rows or []))
        for i in range(2, n_sheets + 1):
            z.writestr(f"xl/worksheets/sheet{i}.xml", sheet([]))
# ① 夹具 CSV ≡ XLSX
try:
    xp = "tests/fixtures/synthetic/ledger_fill_level.xlsx"
    cp = "tests/fixtures/synthetic/ledger_fill_level.csv"
    X = parse_ledger(xp); C = parse_ledger(cp)
    if X.get("source_format") != "xlsx": e.append(f"xlsx source_format={X.get('source_format')} 应为 xlsx")
    if C.get("source_format") != "csv": e.append(f"csv source_format={C.get('source_format')} 应为 csv")
    x2 = dict(X); c2 = dict(C); x2.pop("source_format", None); c2.pop("source_format", None)
    if x2 != c2: e.append("ledger_fill_level.xlsx 与 .csv 解析结果不等价（除 source_format 外应完全相等）")
except Exception as x:
    e.append(f"夹具 XLSX 等价探测异常 {type(x).__name__}: {x}")
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    base = datetime.datetime(1899, 12, 30)
    def serial(dt):
        return (dt - base).total_seconds() / 86400.0
    t1 = datetime.datetime(2030, 4, 1, 14, 0, 0); t2 = datetime.datetime(2030, 4, 1, 14, 30, 0)
    shared = ["fill_id", "symbol", "side", "action", "time", "price", "quantity", "stop_price",
              "X1", "NQZ30", "LONG", "OPEN", "X2", "CLOSE"]
    rows = [
        row(1, [c_s(f"{chr(65 + i)}1", i) for i in range(8)]),
        row(2, [c_s("A2", 8), c_s("B2", 9), c_s("C2", 10), c_s("D2", 11), c_n("E2", f"{serial(t1):.10f}", 1), c_n("F2", "21000"), c_n("G2", "1"), c_n("H2", "20990")]),
        row(3, [c_s("A3", 12), c_s("B3", 9), c_s("C3", 10), c_s("D3", 13), c_n("E3", f"{serial(t2):.10f}", 1), c_n("F3", "21020"), c_n("G3", "1")]),
    ]
    pa = td / "probe_a.xlsx"
    write_xlsx(pa, shared=shared, sheet1_rows=rows)
    try:
        d = parse_ledger(str(pa))
        ts = d.get("trades") or []
        if len(ts) != 1: e.append(f"XLSX sharedStrings+日期序列探针 trades={len(ts)} 应为 1")
        else:
            t = ts[0]
            if t.get("entry_time") != "2030-04-01T14:00:00Z" or t.get("exit_time") != "2030-04-01T14:30:00Z": e.append(f"XLSX 日期序列时间不符 {t.get('entry_time')} {t.get('exit_time')}")
            if not (isinstance(t.get("pnl_usd"), (int, float)) and abs(t["pnl_usd"] - 400.0) < 1e-6): e.append(f"XLSX 探针 pnl_usd={t.get('pnl_usd')} 应为 400.0")
            if not (isinstance(t.get("r_multiple"), (int, float)) and abs(t["r_multiple"] - 2.0) < 1e-6): e.append(f"XLSX 探针 r_multiple={t.get('r_multiple')} 应为 2.0")
    except Exception as x:
        e.append(f"XLSX sharedStrings 探针异常 {type(x).__name__}: {x}")
    # inlineStr 探针（trade 模式）
    hdr = ["trade_id", "symbol", "side", "entry_time", "entry_price", "exit_time", "exit_price", "quantity", "stop_price"]
    vals = ["I1", "NQZ30", "LONG", "2030-04-02T14:00:00Z", "21000", "2030-04-02T14:30:00Z", "21020", "1", "20990"]
    rows_b = [row(1, [c_i(f"{chr(65 + i)}1", h) for i, h in enumerate(hdr)]), row(2, [c_i(f"{chr(65 + i)}2", v) for i, v in enumerate(vals)])]
    pb = td / "probe_b.xlsx"
    write_xlsx(pb, sheet1_rows=rows_b)
    try:
        d = parse_ledger(str(pb))
        ts = d.get("trades") or []
        if len(ts) != 1 or not (isinstance(ts[0].get("pnl_usd"), (int, float)) and abs(ts[0]["pnl_usd"] - 400.0) < 1e-6):
            e.append(f"XLSX inlineStr 探针不符 trades={len(ts)}")
    except Exception as x:
        e.append(f"XLSX inlineStr 探针异常 {type(x).__name__}: {x}")
    # 多工作表 → unsupported_xlsx；坏 ZIP → bad_xlsx
    pc = td / "probe_c.xlsx"
    write_xlsx(pc, shared=["a"], sheet1_rows=[row(1, [c_s("A1", 0)])], n_sheets=2)
    try:
        parse_ledger(str(pc)); e.append("2 个工作表应抛 unsupported_xlsx 实得未报错")
    except LedgerError as x:
        if getattr(x, "code", None) != "unsupported_xlsx": e.append(f"多工作表期望 unsupported_xlsx 实得 {getattr(x, 'code', None)}")
    except Exception as x:
        e.append(f"多工作表异常 {type(x).__name__}: {x}")
    pd = td / "probe_d.xlsx"
    pd.write_bytes(b"not a zip workbook")
    try:
        parse_ledger(str(pd)); e.append("损坏 ZIP 应抛 bad_xlsx 实得未报错")
    except LedgerError as x:
        if getattr(x, "code", None) != "bad_xlsx": e.append(f"损坏 ZIP 期望 bad_xlsx 实得 {getattr(x, 'code', None)}")
    except Exception as x:
        e.append(f"损坏 ZIP 异常 {type(x).__name__}: {x}")
print("AC3", "PASS" if not e else "FAIL", f"xlsx_csv_equal={'yes' if not e else 'no'} errs={len(e)}")
[print("ERR", x) for x in e[:50]]
sys.exit(bool(e))
PY
# ---- C4 信息级别（L0/L1）与边界 ----
python3 - <<'PY' || RC=1
import json, os, pathlib, subprocess, sys, tempfile
root = pathlib.Path(".")
py = sys.executable
sys.path.insert(0, str((root / "src").resolve()))
e = []
try:
    from premise_distill.review.entry_review import review_entry, render_markdown, ReviewError
    from premise_distill.ledger import parse_ledger
except Exception as x:
    print("AC4 FAIL import:", type(x).__name__, x); print("ERR 无法导入 premise_distill.review.entry_review / premise_distill.ledger"); sys.exit(1)
seed = "evals/seed/synthetic_ledger.csv"
KW = ["HTF", "DOL", "清扫", "位移", "IFVG", "CISD", "SMT", "PDA", "盘前", "滑点"]
def code_of(fn):
    try:
        fn(); return None
    except ReviewError as x:
        return getattr(x, "code", None)
    except Exception as x:
        return "OTHER:" + type(x).__name__
try:
    R0 = review_entry(seed)
    if R0.get("info_level") != "L0": e.append(f"seed info_level={R0.get('info_level')} 应为 L0")
    if R0.get("market_data_read") is not False: e.append("market_data_read 应为 false")
    if "未读取行情" not in str(R0.get("market_data_notice", "")): e.append("market_data_notice 缺「未读取行情」")
    if "不构成投资建议" not in str(R0.get("disclaimer", "")) or "仅供学习研究" not in str(R0.get("disclaimer", "")): e.append("disclaimer 缺「仅供学习研究」「不构成投资建议」")
    if R0.get("context") is not None or R0.get("context_assessment") is not None: e.append("L0 的 context/context_assessment 应为 null")
    notice = str(R0.get("info_level_notice", ""))
    if "L0" not in notice or "未读取行情" not in notice: e.append("L0 info_level_notice 缺 L0/未读取行情")
    uv = R0.get("unverifiable") or []
    if len(uv) != 9: e.append(f"unverifiable 应 9 项 实得 {len(uv)}")
    if any(u.get("context_provided") is not False for u in uv if isinstance(u, dict)): e.append("L0 unverifiable 的 context_provided 应全 false")
    uvtxt = json.dumps(uv, ensure_ascii=False)
    e += [f"unverifiable 缺关键词 {k}" for k in KW if k not in uvtxt]
except Exception as x:
    e.append(f"L0 报告探测异常 {type(x).__name__}: {x}")
try:
    if json.dumps(review_entry(seed, context={}), ensure_ascii=False) != json.dumps(review_entry(seed), ensure_ascii=False):
        e.append("context={} 应与无 context 等价（L0）")
    if review_entry(seed, context={"htf_bias": None, "notes": None}).get("info_level") != "L0":
        e.append("全 null context 应为 L0")
    P = parse_ledger(seed)
    if json.dumps(review_entry(P), ensure_ascii=False) != json.dumps(review_entry(seed), ensure_ascii=False): e.append("review_entry(parse_ledger(seed)) 与 review_entry(seed) 不等")
    if json.dumps(review_entry(P["trades"]), ensure_ascii=False) != json.dumps(review_entry(seed), ensure_ascii=False): e.append("review_entry(trades 列表) 与 review_entry(seed) 不等")
except Exception as x:
    e.append(f"ledger 形式等价探测异常 {type(x).__name__}: {x}")
try:
    R1 = review_entry(seed, context={"htf_bias": "bullish"})
    if R1.get("info_level") != "L1": e.append(f"L1 info_level={R1.get('info_level')}")
    ctx = R1.get("context") or {}
    if ctx.get("htf_bias") != "bullish" or len(ctx) != 17: e.append(f"L1 context 回显异常 keys={len(ctx)}")
    ca = R1.get("context_assessment") or {}
    if ca.get("user_reported") is not True or ca.get("verified") is not False: e.append("context_assessment user_reported/verified 不符")
    if ca.get("provided_fields") != ["htf_bias"]: e.append(f"provided_fields={ca.get('provided_fields')} 应为 ['htf_bias']")
    n1 = str(R1.get("info_level_notice", ""))
    if "L1" not in n1 or "用户自报" not in n1 or ("未验证" not in n1 and "未独立验证" not in n1): e.append("L1 info_level_notice 缺 L1/用户自报/未验证")
    for u in R1.get("unverifiable") or []:
        cf = u.get("context_fields") or []
        want = "htf_bias" in cf
        if bool(u.get("context_provided")) != want: e.append(f"unverifiable {u.get('item')} context_provided={u.get('context_provided')} 应为 {want}")
    if review_entry(seed, context={"notes": "用户自报说明"}).get("info_level") != "L1": e.append("仅 notes 非空也应判 L1")
except Exception as x:
    e.append(f"L1 探测异常 {type(x).__name__}: {x}")
bad = [
    ("ohlcv", {"ohlcv": []}),
    ("info_level", {"info_level": "L2"}),
    ("htf_bias", {"htf_bias": "up"}),
    ("liquidity_sweep 字符串", {"liquidity_sweep": "yes"}),
    ("notes 非字符串", {"notes": 123}),
    ("notes 超长", {"notes": "x" * 501}),
    ("非 dict", "L2"),
]
for tag, ctx in bad:
    got = code_of(lambda c=ctx: review_entry(seed, context=c))
    if got != "bad_context": e.append(f"非法上下文 {tag} 期望 bad_context 实得 {got}")
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    env = {**os.environ, "PYTHONPATH": str((root / "src").resolve())}
    ctxp = td / "ctx.json"
    ctxp.write_text(json.dumps({"htf_bias": "bullish"}, ensure_ascii=False), encoding="utf-8")
    oj = td / "r.json"; om = td / "r.md"
    r = subprocess.run([py, "-m", "premise_distill.review.entry_review", "--ledger", seed, "--context", str(ctxp), "--out-json", str(oj), "--out-md", str(om)], capture_output=True, text=True, env=env)
    if r.returncode != 0: e.append(f"review CLI L1 退出码 {r.returncode}: {(r.stdout + r.stderr).strip()[-160:]}")
    else:
        try:
            rj = json.loads(oj.read_text(encoding="utf-8"))
            if rj.get("info_level") != "L1": e.append(f"review CLI --out-json info_level={rj.get('info_level')}")
        except Exception as x: e.append(f"review CLI --out-json 解析失败 {x}")
        if not om.is_file() or "L1" not in om.read_text(encoding="utf-8"): e.append("review CLI --out-md 缺 L1")
    badp = td / "bad.json"; badp.write_text("[1, 2]", encoding="utf-8")
    rb = subprocess.run([py, "-m", "premise_distill.review.entry_review", "--ledger", seed, "--context", str(badp)], capture_output=True, text=True, env=env)
    if rb.returncode != 2: e.append(f"review CLI 非对象 context 退出码 {rb.returncode} 应为 2")
    if "ERROR:" not in (rb.stdout + rb.stderr) or "bad_context" not in (rb.stdout + rb.stderr): e.append("review CLI 非对象 context 未输出 ERROR/bad_context")
    badp2 = td / "bad2.json"; badp2.write_text("{not json", encoding="utf-8")
    rb2 = subprocess.run([py, "-m", "premise_distill.review.entry_review", "--ledger", seed, "--context", str(badp2)], capture_output=True, text=True, env=env)
    if rb2.returncode != 2: e.append(f"review CLI 坏 JSON context 退出码 {rb2.returncode} 应为 2")
print("AC4", "PASS" if not e else "FAIL", f"errs={len(e)}")
[print("ERR", x) for x in e[:60]]
sys.exit(bool(e))
PY
# ---- C5 规则三态与证据级别 ----
python3 - <<'PY' || RC=1
import json, pathlib, sys, tempfile
root = pathlib.Path(".")
sys.path.insert(0, str((root / "src").resolve()))
e = []
try:
    from premise_distill.review.entry_review import review_entry
except Exception as x:
    print("AC5 FAIL import:", type(x).__name__, x); print("ERR 无法导入 review_entry"); sys.exit(1)
RUB = json.loads((root / "knowledge/rules/a-plus-rubric.json").read_text(encoding="utf-8"))
RULES = RUB["rules"]; RIDS = [r["rule_id"] for r in RULES]
STRENGTH = {r["rule_id"]: r["rule_strength"] for r in RULES}
REQEV = {r["rule_id"]: r["required_evidence"] for r in RULES}
NA = {"AF-6", "REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5"}
NHJ = {"AF-7", "LQ-1", "TIER-A+", "TIER-A-", "TIER-B"}
FLOW = {"AF-1", "AF-2", "AF-3", "AF-4", "AF-5", "LQ-3", "LQ-4", "LQ-5", "LQ-6", "LQ-7", "RISK-1", "RISK-2", "RISK-3"}
UNV = set(RIDS) - NA - NHJ
STATUSES = {"pass", "fail", "unknown", "na"}
LEVELS = {"recorded", "computed", "user_reported", "unverifiable", "not_applicable", "needs_human_judgment"}
FAV = {"htf_bias": "bullish", "dol": "external", "dol_space": "enough", "liquidity_sweep": True, "displacement": True, "entry_model": "IFVG", "close_confirmation": True, "stop_preset": True, "stop_structural": True, "in_plan": True, "chase_missed": False, "news_chase": False, "risk_budget_defined": True, "position_sized_by_risk": True, "stop_moved_without_structure": False}
ADV = {"htf_bias": "conflict", "dol": "internal", "dol_space": "too_near", "liquidity_sweep": False, "displacement": False, "entry_model": "none", "close_confirmation": False, "stop_preset": False, "stop_structural": False, "in_plan": False, "chase_missed": True, "news_chase": True, "risk_budget_defined": False, "position_sized_by_risk": False, "stop_moved_without_structure": True}
seed = "evals/seed/synthetic_ledger.csv"
def check_report(rep, tag):
    fs = rep.get("findings") or []
    if len(fs) != 38: e.append(f"{tag} findings={len(fs)} 应为 38"); return {}
    if [f.get("rule_id") for f in fs] != RIDS: e.append(f"{tag} findings rule_id 顺序/集合与 rubric 不一致")
    m = {}
    for f in fs:
        rid = f.get("rule_id")
        miss = [k for k in ("rule_id", "category", "rule_strength", "decision_eligible", "status", "evidence", "evidence_level", "citations", "required_evidence", "needs") if k not in f]
        if miss: e.append(f"{tag} {rid} 缺字段 {miss}")
        st = f.get("status"); lv = f.get("evidence_level"); ev = f.get("evidence")
        if st not in STATUSES: e.append(f"{tag} {rid} status 非法 {st}")
        if lv not in LEVELS: e.append(f"{tag} {rid} evidence_level 非法 {lv}")
        if not (isinstance(ev, str) and ev.strip()): e.append(f"{tag} {rid} evidence 为空")
        if f.get("required_evidence") != REQEV.get(rid): e.append(f"{tag} {rid} required_evidence 与 rubric 不一致")
        nd = f.get("needs")
        if st == "unknown" and not (isinstance(nd, str) and nd.strip()): e.append(f"{tag} {rid} unknown 但 needs 为空")
        if st != "unknown" and nd is not None: e.append(f"{tag} {rid} status={st} 但 needs 非 null")
        if not isinstance(f.get("citations"), list) or not f.get("citations"): e.append(f"{tag} {rid} citations 为空")
        if lv == "user_reported" and "用户自报" not in str(ev): e.append(f"{tag} {rid} user_reported evidence 缺「用户自报」")
        if lv == "needs_human_judgment" and "人工判断" not in str(ev): e.append(f"{tag} {rid} needs_human_judgment evidence 缺「人工判断」")
        if lv == "not_applicable" and not ("不适用" in str(ev) or "不用于判定" in str(ev)): e.append(f"{tag} {rid} not_applicable evidence 缺「不适用」/「不用于判定」")
        if lv == "unverifiable" and not any(k in str(ev) for k in ("无法验证", "未读取行情", "交割单", "无法")): e.append(f"{tag} {rid} unverifiable evidence 缺无法验证表述")
        if STRENGTH.get(rid) == "主观" and st in ("pass", "fail"): e.append(f"{tag} 主观规则 {rid} 被自动判 {st}")
        m[rid] = (st, lv)
    sm = rep.get("summary") or {}
    for k in ("trades", "findings", "pass", "fail", "unknown", "na", "by_evidence_level", "needs_human_judgment", "r_defined", "r_undefined", "fees_usd", "net_pnl_usd"):
        if k not in sm: e.append(f"{tag} summary 缺 {k}")
    cnt = {s: sum(1 for v in m.values() if v[0] == s) for s in STATUSES}
    for s in STATUSES:
        if sm.get(s) != cnt[s]: e.append(f"{tag} summary.{s}={sm.get(s)} ≠ 重算 {cnt[s]}")
    if sm.get("findings") != 38: e.append(f"{tag} summary.findings={sm.get('findings')} 应为 38")
    bel = sm.get("by_evidence_level") or {}
    for lv in LEVELS:
        if lv not in bel: e.append(f"{tag} by_evidence_level 缺 {lv}")
    if sum(v for v in bel.values() if isinstance(v, int)) != 38: e.append(f"{tag} by_evidence_level 合计 ≠ 38")
    nhj = [rid for rid in RIDS if m.get(rid, ("", ""))[1] == "needs_human_judgment"]
    if sm.get("needs_human_judgment") != nhj: e.append(f"{tag} summary.needs_human_judgment 不符 {sm.get('needs_human_judgment')}")
    if rep.get("grade") != "无法判定": e.append(f"{tag} grade={rep.get('grade')} 应为 无法判定")
    return m
try:
    R0 = review_entry(seed); m0 = check_report(R0, "L0")
    for rid in RIDS:
        st, lv = m0.get(rid, (None, None))
        if rid in NA:
            if (st, lv) != ("na", "not_applicable"): e.append(f"L0 {rid} 应为 na/not_applicable 实得 {st}/{lv}")
        elif rid in NHJ:
            if (st, lv) != ("unknown", "needs_human_judgment"): e.append(f"L0 {rid} 应为 unknown/needs_human_judgment 实得 {st}/{lv}")
        else:
            if (st, lv) != ("unknown", "unverifiable"): e.append(f"L0 {rid} 应为 unknown/unverifiable 实得 {st}/{lv}")
    sm = R0.get("summary") or {}
    if (sm.get("pass"), sm.get("fail"), sm.get("unknown"), sm.get("na")) != (0, 0, 32, 6): e.append(f"L0 summary 计数不符 {(sm.get('pass'), sm.get('fail'), sm.get('unknown'), sm.get('na'))}")
except Exception as x:
    e.append(f"L0 三态探测异常 {type(x).__name__}: {x}")
try:
    RF = review_entry(seed, context=FAV); mf = check_report(RF, "L1-FAV")
    for rid in RIDS:
        st, lv = mf.get(rid, (None, None))
        if rid in FLOW:
            if (st, lv) != ("pass", "user_reported"): e.append(f"FAV {rid} 应为 pass/user_reported 实得 {st}/{lv}")
        elif rid in NA:
            if (st, lv) != ("na", "not_applicable"): e.append(f"FAV {rid} 应为 na/not_applicable 实得 {st}/{lv}")
        elif rid in NHJ:
            if (st, lv) != ("unknown", "needs_human_judgment"): e.append(f"FAV {rid} 应为 unknown/needs_human_judgment 实得 {st}/{lv}")
        else:
            if (st, lv) != ("unknown", "unverifiable"): e.append(f"FAV {rid} 应为 unknown/unverifiable 实得 {st}/{lv}")
    sm = RF.get("summary") or {}
    if (sm.get("pass"), sm.get("fail"), sm.get("unknown"), sm.get("na")) != (13, 0, 19, 6): e.append(f"FAV summary 计数不符 {(sm.get('pass'), sm.get('fail'), sm.get('unknown'), sm.get('na'))}")
except Exception as x:
    e.append(f"L1-FAV 探测异常 {type(x).__name__}: {x}")
try:
    RA = review_entry(seed, context=ADV); ma = check_report(RA, "L1-ADV")
    for rid in FLOW:
        st, lv = ma.get(rid, (None, None))
        if (st, lv) != ("fail", "user_reported"): e.append(f"ADV {rid} 应为 fail/user_reported 实得 {st}/{lv}")
    sm = RA.get("summary") or {}
    if (sm.get("pass"), sm.get("fail")) != (0, 13): e.append(f"ADV summary pass/fail 不符 {(sm.get('pass'), sm.get('fail'))}")
except Exception as x:
    e.append(f"L1-ADV 探测异常 {type(x).__name__}: {x}")
try:
    RP = review_entry(seed, context={"htf_bias": "bullish"}); mp = check_report(RP, "L1-PARTIAL")
    if mp.get("AF-1", (None, None))[0] != "pass": e.append(f"部分上下文 AF-1 应 pass 实得 {mp.get('AF-1')}")
    if mp.get("LQ-5", (None, None))[0] != "pass": e.append(f"部分上下文 LQ-5 应 pass 实得 {mp.get('LQ-5')}")
    for rid in ("AF-2", "AF-3", "AF-4", "AF-5", "RISK-1", "RISK-2", "LQ-3", "LQ-4", "LQ-6", "LQ-7"):
        if mp.get(rid, (None, None))[0] != "unknown": e.append(f"部分上下文 {rid} 应 unknown（缺证据不默认 pass）实得 {mp.get(rid)}")
except Exception as x:
    e.append(f"部分上下文探测异常 {type(x).__name__}: {x}")
# 不倒推：全盈利 / 全亏损临时交割单
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    HDR = "trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price\n"
    win = td / "win.csv"; lose = td / "lose.csv"
    win.write_text(HDR + "W1,NQZ30,LONG,2030-05-01T14:00:00Z,21000.00,2030-05-01T15:00:00Z,21200.00,1,20990.00\n", encoding="utf-8")
    lose.write_text(HDR + "L1,NQZ30,LONG,2030-05-01T14:00:00Z,21000.00,2030-05-01T15:00:00Z,20800.00,1,20990.00\n", encoding="utf-8")
    def vec(rep):
        return [(f.get("rule_id"), f.get("status"), f.get("evidence_level")) for f in (rep.get("findings") or [])]
    try:
        RW = review_entry(str(win)); RL = review_entry(str(lose))
        if vec(RW) != vec(RL): e.append("不倒推失败：全盈利与全亏损交割单的 L0 findings 状态不一致")
        if vec(RW) != vec(R0): e.append("不倒推失败：全盈利交割单与种子交割单的 L0 findings 状态不一致")
        RFW = review_entry(str(win), context=FAV)
        if any(f.get("status") != "pass" for f in RFW["findings"] if f["rule_id"] in FLOW): e.append("不倒推失败：FAV + 全盈利单未全部 pass")
        RAL = review_entry(str(lose), context=ADV)
        if any(f.get("status") != "fail" for f in RAL["findings"] if f["rule_id"] in FLOW): e.append("不倒推失败：ADV + 全亏损单未全部 fail")
        if RFW.get("grade") != "无法判定" or RAL.get("grade") != "无法判定": e.append("L1 报告 grade 应恒为 无法判定")
    except Exception as x:
        e.append(f"不倒推探测异常 {type(x).__name__}: {x}")
print("AC5", "PASS" if not e else "FAIL", f"errs={len(e)}")
[print("ERR", x) for x in e[:70]]
sys.exit(bool(e))
PY
# ---- C6 引用有效性（子集 + 回源） ----
python3 - <<'PY' || RC=1
import json, os, pathlib, sys
root = pathlib.Path(".")
sys.path.insert(0, str((root / "src").resolve()))
e = []
try:
    from premise_distill.review.entry_review import review_entry
except Exception as x:
    print("AC6 FAIL import:", type(x).__name__, x); print("ERR 无法导入 review_entry"); sys.exit(1)
man = json.loads((root / "knowledge/source_manifest.json").read_text(encoding="utf-8"))
SRC = {s["source_id"]: s for s in man["sources"]}
MISS = {m.get("source_id") for m in man.get("missing", [])}
rub = json.loads((root / "knowledge/rules/a-plus-rubric.json").read_text(encoding="utf-8"))
RMAP = {r["rule_id"]: r for r in rub["rules"]}
seed = "evals/seed/synthetic_ledger.csv"
reports = []
try:
    reports.append(("L0", review_entry(seed)))
    reports.append(("L1", review_entry(seed, context={"htf_bias": "bullish", "dol": "external", "dol_space": "enough", "liquidity_sweep": True})))
except Exception as x:
    e.append(f"生成报告失败 {type(x).__name__}: {x}")
seen = {}
total = 0
for tag, rep in reports:
    for f in rep.get("findings") or []:
        rid = f.get("rule_id")
        rcite = RMAP.get(rid, {}).get("citations", [])
        cl = f.get("citations")
        if not isinstance(cl, list) or not cl: e.append(f"{tag} {rid} citations 为空/非数组"); continue
        for c in cl:
            total += 1
            if not isinstance(c, dict) or set(c.keys()) != {"source_id", "file", "locator", "quote"}:
                e.append(f"{tag} {rid} citation 字段非四字段: {c if not isinstance(c, dict) else sorted(c.keys())}"); continue
            if c not in rcite: e.append(f"{tag} {rid} citation 不在 rubric 该 rule 的既有 citations（非子集）: {c.get('source_id')} {c.get('locator')}"); continue
            sid = c["source_id"]
            if sid not in SRC: e.append(f"{tag} {rid} source_id 非 manifest: {sid}")
            elif sid in MISS: e.append(f"{tag} {rid} source_id 属缺稿: {sid}")
            else:
                exp = pathlib.PurePosixPath(str(SRC[sid]["path"])).name
                if c.get("file") != exp: e.append(f"{tag} {rid} file={c.get('file')} 应为 {exp}")
            if not (isinstance(c.get("locator"), str) and c["locator"].strip()): e.append(f"{tag} {rid} locator 为空")
            q = c.get("quote")
            if not (isinstance(q, str) and q.strip()): e.append(f"{tag} {rid} quote 为空")
            elif len(q) > 120: e.append(f"{tag} {rid} quote 长度 {len(q)} > 120")
            seen[(c["source_id"], c["file"], c["locator"], c["quote"])] = c
env = os.environ.get("XINSHEN_CORPUS_DIR", "")
corpus_note = "unset"
valid_n = 0
if env:
    if not pathlib.Path(env).is_dir():
        e.append("XINSHEN_CORPUS_DIR 已设置但不是目录")
    else:
        try:
            from premise_distill.citations import CitationValidator
            V = CitationValidator(str(root / "knowledge/source_manifest.json"), env)
            for key, c in sorted(seen.items()):
                g = V.validate(c)
                if g.get("verdict") == "valid" and g.get("reason_code") == "ok": valid_n += 1
                else: e.append(f"引用回源 invalid {c.get('source_id')} {c.get('locator')} -> {g.get('reason_code')}")
            rcits = [c for r_ in rub.get("rules", []) for c in r_.get("citations", []) if isinstance(c, dict)]
            rv = 0
            for c in rcits:
                g = V.validate(c)
                if g.get("verdict") == "valid" and g.get("reason_code") == "ok": rv += 1
                else: e.append(f"规则库 citation 回归 invalid: {c.get('source_id')} {c.get('locator')} -> {g.get('reason_code')}")
            if len(rcits) < 148 or rv != len(rcits): e.append(f"规则库引用回归 {rv}/{len(rcits)} 应为 148/148")
            corpus_note = f"checked={valid_n}/{len(seen)} rules={rv}/{len(rcits)}"
        except Exception as x:
            e.append(f"CitationValidator 回源失败 {type(x).__name__}: {x}")
print("AC6", "PASS" if not e else "FAIL", f"citations={total} unique={len(seen)} corpus={env and 'on' or 'unset'} {corpus_note}")
[print("ERR", x) for x in e[:60]]
sys.exit(bool(e))
PY
# ---- C7 报告 JSON / Markdown 契约与样例一致 ----
python3 - <<'PY' || RC=1
import json, os, pathlib, re, subprocess, sys, tempfile
root = pathlib.Path(".")
py = sys.executable
sys.path.insert(0, str((root / "src").resolve()))
e = []
try:
    from premise_distill.review.entry_review import review_entry, render_markdown, ReviewError
    from premise_distill.ledger import parse_ledger
except Exception as x:
    print("AC7 FAIL import:", type(x).__name__, x); print("ERR 无法导入 review_entry/render_markdown"); sys.exit(1)
seed = "evals/seed/synthetic_ledger.csv"
try:
    R0 = review_entry(seed)
    MD = render_markdown(R0)
except Exception as x:
    print("AC7 FAIL", type(x).__name__, x); print("ERR review_entry/render_markdown 异常"); sys.exit(1)
NEEDK = ["schema_version", "report_type", "info_level", "info_level_notice", "market_data_read", "market_data_notice", "disclaimer", "grade", "grade_reason", "unverifiable", "findings", "trades", "open_positions", "summary", "context", "context_assessment"]
e += [f"报告缺顶层键 {k}" for k in NEEDK if k not in R0]
if R0.get("schema_version") != "1.0": e.append(f"schema_version={R0.get('schema_version')}")
if R0.get("report_type") != "entry-review": e.append(f"report_type={R0.get('report_type')}")
sm = R0.get("summary") or {}
for k in ("trades", "findings", "pass", "fail", "unknown", "na", "by_evidence_level", "needs_human_judgment", "r_defined", "r_undefined", "fees_usd", "net_pnl_usd"):
    if k not in sm: e.append(f"summary 缺 {k}")
if sm.get("trades") != 6: e.append(f"summary.trades={sm.get('trades')} 应为 6")
if sm.get("findings") != 38: e.append(f"summary.findings={sm.get('findings')} 应为 38")
if sm.get("pass", 0) + sm.get("fail", 0) + sm.get("unknown", 0) + sm.get("na", 0) != 38: e.append("summary 四态之和 ≠ 38")
if sm.get("r_defined") != 5 or sm.get("r_undefined") != 1: e.append(f"r_defined/r_undefined={sm.get('r_defined')}/{sm.get('r_undefined')} 应为 5/1")
if abs(float(sm.get("fees_usd", -1)) - 0.0) > 1e-9: e.append(f"fees_usd={sm.get('fees_usd')} 应为 0.0")
if abs(float(sm.get("net_pnl_usd", 0)) - 1750.0) > 1e-6: e.append(f"net_pnl_usd={sm.get('net_pnl_usd')} 应为 1750.0")
bel = sm.get("by_evidence_level") or {}
if sum(v for v in bel.values() if isinstance(v, int)) != 38: e.append("by_evidence_level 合计 ≠ 38")
tr = R0.get("trades") or []
if len(tr) != 6: e.append(f"trades={len(tr)} 应为 6")
else:
    by = {t.get("trade_id"): t for t in tr}
    EXP = {"SYN-0001": (2.0, 400.0), "SYN-0002": (-1.0, -200.0), "SYN-0003": (3.0, 1200.0), "SYN-0004": (0.0, 0.0), "SYN-0005": (None, 300.0), "SYN-0006": (2.5, 50.0)}
    for tid, (r, p) in EXP.items():
        t = by.get(tid)
        if not t: e.append(f"trades 缺 {tid}"); continue
        if r is None:
            if t.get("r_multiple") is not None: e.append(f"{tid} r_multiple 应为 null 实得 {t.get('r_multiple')}")
        elif not (isinstance(t.get("r_multiple"), (int, float)) and abs(t["r_multiple"] - r) < 1e-6): e.append(f"{tid} r_multiple={t.get('r_multiple')} 应为 {r}")
        if not (isinstance(t.get("pnl_usd"), (int, float)) and abs(t["pnl_usd"] - p) < 1e-6): e.append(f"{tid} pnl_usd={t.get('pnl_usd')} 应为 {p}")
    if R0.get("trades") != parse_ledger(seed).get("trades"): e.append("报告 trades 与 parse_ledger 不一致")
J = json.dumps(R0, ensure_ascii=False, indent=2) + "\n"
if "2026-" in J or "2026-" in MD: e.append("报告含运行日期 2026-（应无时间戳）")
for lab, txt in (("JSON", J), ("MD", MD)):
    if "/" + "mnt" + "/" in txt or re.search(r"/(?:home|Users)/[A-Za-z0-9._-]+/", txt) or re.search(r"(?<![A-Za-z])[A-Za-z]:\\", txt): e.append(f"{lab} 含本机绝对路径")
BANNED = ["稳赚", "保证胜率", "保证收益", "必赚", "包赚", "躺赚", "稳赢", "荐股", "保本保收益"]  # 禁用词清单
MARK = re.compile(r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不保证|避免|反例|违规|禁用|验收")
for lab, txt in (("JSON", J), ("MD", MD)):
    L = txt.splitlines()
    for i, line in enumerate(L):
        if MARK.search("\n".join(L[max(0, i - 1):i + 2])): continue
        e += [f"{lab} 禁用词正向命中 {w}" for w in BANNED if w in line]
first20 = "\n".join(MD.splitlines()[:20])
for k in ("信息级别", "L0", "未读取行情", "不构成投资建议", "无法验证项"):
    if k not in first20: e.append(f"Markdown 首 20 行缺 {k}")
for h in ("## 无法验证项", "## 摘要", "## 交易摘要", "## 规则三态核对表", "## 需补充证据", "## 下次检查表", "## 用户上下文（L1）", "## 免责声明"):
    if not re.search(rf"(?m)^{re.escape(h)}\s*$", MD): e.append(f"Markdown 缺二级标题 {h}")
for rid in [r.get("rule_id") for r in json.loads((root / "knowledge/rules/a-plus-rubric.json").read_text(encoding="utf-8"))["rules"]]:
    if rid not in MD: e.append(f"Markdown 缺 rule_id {rid}")
def cells(line):
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")): return None
    return [c.strip() for c in s[1:-1].split("|")]
LINE = {}
for ln in MD.splitlines():
    if not ln.strip().startswith("|"): continue
    for i in range(1, 7):
        if f"SYN-000{i}" in ln: LINE[f"SYN-000{i}"] = ln
for i in range(1, 7):
    if f"SYN-000{i}" not in LINE: e.append(f"Markdown 缺 SYN-000{i} 交易表格行（须以 | 开头结尾）")
ROW = {"SYN-0001": ("2.0000", "400.00"), "SYN-0002": ("-1.0000", "-200.00"), "SYN-0003": ("3.0000", "1200.00"), "SYN-0004": ("0.0000", "0.00"), "SYN-0006": ("2.5000", "50.00")}
for tid, (rs, ps) in ROW.items():
    c = cells(LINE.get(tid, ""))
    if c is None or len(c) != 13: e.append(f"Markdown {tid} 行不是 13 列 | 表格行"); continue
    if c[11] != rs: e.append(f"Markdown {tid} r_multiple 列={c[11]!r} 应为 {rs}")
    if c[10] != ps: e.append(f"Markdown {tid} pnl_usd 列={c[10]!r} 应为 {ps}")
c5 = cells(LINE.get("SYN-0005", ""))
if c5 is None or len(c5) != 13: e.append("Markdown SYN-0005 行不是 13 列 | 表格行")
else:
    if c5[11] != "—": e.append(f"Markdown SYN-0005 r_multiple 列={c5[11]!r} 应为 —（不得反推）")
    if c5[8] != "—": e.append(f"Markdown SYN-0005 stop_price 列={c5[8]!r} 应为 —")
tpl = (root / "templates/entry-review.md").read_text(encoding="utf-8") if (root / "templates/entry-review.md").is_file() else ""
for ph in ("{{info_level}}", "{{info_level_notice}}", "{{market_data_notice}}", "{{disclaimer}}", "{{grade}}", "{{grade_reason}}", "{{summary_line}}", "{{unverifiable_list}}", "{{context_section}}", "{{trades_table}}", "{{findings_table}}", "{{unknown_evidence_list}}", "{{next_checklist}}", "{{title}}"):
    if ph not in tpl: e.append(f"模板缺占位符 {ph}")
sample_p = root / "examples/reports/entry-review-sample.md"
sample = sample_p.read_text(encoding="utf-8") if sample_p.is_file() else ""
if not sample: e.append("缺 examples/reports/entry-review-sample.md")
else:
    if MD != sample: e.append("examples/reports/entry-review-sample.md 与 render_markdown(review_entry(seed)) 不是逐字节一致")
    if len(sample.splitlines()) < 40: e.append(f"样例行数 {len(sample.splitlines())} < 40")
    for k in ("不构成投资建议", "未读取行情", "信息级别", "L0", "无法判定", "无法验证"):
        if k not in sample: e.append(f"样例缺 {k}")
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    t1 = td / "t1.md"; t1.write_text("X {{info_level}} Y\n", encoding="utf-8")
    try:
        out1 = render_markdown(R0, template_path=str(t1))
        if out1 != "X L0 Y\n": e.append(f"临时模板渲染结果不符: {out1!r}")
    except Exception as x: e.append(f"临时模板渲染异常 {type(x).__name__}: {x}")
    t2 = td / "t2.md"; t2.write_text("X {{nope_xyz}} Y\n", encoding="utf-8")
    got = None
    try:
        render_markdown(R0, template_path=str(t2)); got = "NO_ERROR"
    except ReviewError as x: got = getattr(x, "code", None)
    except Exception as x: got = "OTHER:" + type(x).__name__
    if got != "template_error": e.append(f"未知占位符应抛 template_error 实得 {got}")
    env = {**os.environ, "PYTHONPATH": str((root / "src").resolve())}
    oj = td / "r.json"; om = td / "r.md"
    r = subprocess.run([py, "-m", "premise_distill.review.entry_review", "--ledger", seed, "--out-json", str(oj), "--out-md", str(om)], capture_output=True, text=True, env=env)
    if r.returncode != 0: e.append(f"review CLI 退出码 {r.returncode}: {(r.stdout + r.stderr).strip()[-160:]}")
    if "info_level=L0" not in r.stdout or "grade=无法判定" not in r.stdout: e.append(f"review CLI stdout 摘要不符: {r.stdout.strip()[:160]}")
    if not oj.is_file() or oj.read_text(encoding="utf-8") != J: e.append("review CLI --out-json 与规范 JSON 不一致")
    if not om.is_file() or om.read_text(encoding="utf-8") != sample: e.append("review CLI --out-md 与样例不一致")
print("AC7", "PASS" if not e else "FAIL", f"md_lines={len(MD.splitlines())} errs={len(e)}")
[print("ERR", x) for x in e[:70]]
sys.exit(bool(e))
PY
# ---- C8 确定性与测试 / 回归 ----
python3 - <<'PY' || RC=1
import json, os, pathlib, re, subprocess, sys
root = pathlib.Path(".")
py = sys.executable
sys.path.insert(0, str((root / "src").resolve()))
e = []
try:
    from premise_distill.review.entry_review import review_entry, render_markdown
except Exception as x:
    print("AC8 FAIL import:", type(x).__name__, x); print("ERR 无法导入 review_entry/render_markdown"); sys.exit(1)
seed = "evals/seed/synthetic_ledger.csv"
try:
    a = review_entry(seed); b = review_entry(seed)
    ja = json.dumps(a, ensure_ascii=False, indent=2); jb = json.dumps(b, ensure_ascii=False, indent=2)
    if ja != jb: e.append("两次 review_entry 的规范 JSON 不一致")
    if render_markdown(a) != render_markdown(b): e.append("两次 render_markdown 输出不一致")
except Exception as x:
    e.append(f"确定性探测异常 {type(x).__name__}: {x}")
def run_pytest(args, env=None):
    r = subprocess.run([py, "-m", "pytest", "-p", "no:cacheprovider"] + args, capture_output=True, text=True, env=env)
    out = r.stdout + r.stderr
    m = re.search(r"(\d+) passed", out)
    sk = re.search(r"(\d+) skipped", out)
    return r.returncode, int(m.group(1)) if m else 0, int(sk.group(1)) if sk else 0, out
env_no = {k: v for k, v in os.environ.items() if k != "XINSHEN_CORPUS_DIR"}
rc, n, sk, out = run_pytest(["-q"], env_no)
if rc: e.append(f"env -u XINSHEN_CORPUS_DIR pytest -q 退出码 {rc}: {out.strip()[-200:]}")
if n < 190: e.append(f"pytest -q passed={n} < 190")
if sk: e.append(f"pytest -q skipped={sk}（不得 skip 核心断言）")
orig = ["tests/test_audit_corpus.py", "tests/test_cases_knowledge.py", "tests/test_citations.py", "tests/test_cleaning.py", "tests/test_cleaning_ablation.py", "tests/test_email_scan.py", "tests/test_eval_schema.py", "tests/test_repo_hygiene.py", "tests/test_retrieval.py", "tests/test_rules_knowledge.py", "tests/test_seed_evals.py"]
miss = [f for f in orig if not (root / f).is_file()]
n2 = 0
if miss: e.append(f"原有测试缺失 {miss}")
else:
    rc2, n2, sk2, out2 = run_pytest(["-q"] + orig, env_no)
    if rc2: e.append(f"原有测试回归 exit={rc2}: {out2.strip()[-160:]}")
    if n2 < 157: e.append(f"原有测试 passed={n2} < 157")
    if sk2: e.append(f"原有测试 skipped={sk2}")
lfiles = sorted(str(p.relative_to(root)) for p in (root / "tests").glob("test_ledger_*.py"))
for f in ("tests/test_ledger_parse.py", "tests/test_ledger_xlsx.py", "tests/test_entry_review.py"):
    if f not in lfiles and not (root / f).is_file(): e.append(f"缺 {f}")
if len(lfiles) < 2: e.append(f"tests/test_ledger_*.py 文件数 {len(lfiles)} < 2")
n3 = 0
if lfiles:
    rc3, n3, sk3, out3 = run_pytest(["-q"] + lfiles, env_no)
    if rc3: e.append(f"ledger 测试退出码 {rc3}: {out3.strip()[-160:]}")
    if n3 < 21: e.append(f"tests/test_ledger_*.py passed={n3} < 21")
    if sk3: e.append(f"ledger 测试 skipped={sk3}")
n4 = 0
if (root / "tests/test_entry_review.py").is_file():
    rc4, n4, sk4, out4 = run_pytest(["-q", "tests/test_entry_review.py"], env_no)
    if rc4: e.append(f"test_entry_review 退出码 {rc4}: {out4.strip()[-160:]}")
    if n4 < 12: e.append(f"tests/test_entry_review.py passed={n4} < 12")
    if sk4: e.append(f"test_entry_review skipped={sk4}")
hostile = {**env_no, "XINSHEN_CORPUS_DIR": "/nonexistent/corpus-placeholder"}
if lfiles and (root / "tests/test_entry_review.py").is_file():
    rc5, n5, sk5, out5 = run_pytest(["-q"] + lfiles + ["tests/test_entry_review.py"], hostile)
    if rc5: e.append(f"hostile env 新测试退出码 {rc5}: {out5.strip()[-160:]}")
    if n5 < 33: e.append(f"hostile env 新测试 passed={n5} < 33")
    if sk5: e.append(f"hostile env 新测试 skipped={sk5}")
def rdf(p):
    return (root / p).read_text(encoding="utf-8") if (root / p).is_file() else ""
tp = rdf("tests/test_ledger_parse.py")
for k in ("parse_ledger", "load_trades", "LedgerError", "r_multiple", "部分出场", "反手", "FIFO", "去重", "费用", "别名"):
    if k not in tp: e.append(f"tests/test_ledger_parse.py 缺关键字 {k}")
tx = rdf("tests/test_ledger_xlsx.py")
for k in ("parse_ledger", "xlsx", "sharedStrings", "inlineStr"):
    if k not in tx: e.append(f"tests/test_ledger_xlsx.py 缺关键字 {k}")
if not re.search(r"日期|date", tx, re.I): e.append("tests/test_ledger_xlsx.py 缺 日期/date 用例")
tr = rdf("tests/test_entry_review.py")
for k in ("review_entry", "render_markdown", "ReviewError", "info_level", "evidence_level", "unknown", "citations", "无法判定", "user_reported"):
    if k not in tr: e.append(f"tests/test_entry_review.py 缺关键字 {k}")
if not re.search(r"确定性|determinis", tr, re.I): e.append("tests/test_entry_review.py 缺 确定性/determinism 用例")
# CLI 两次输出字节一致
try:
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        env = {**os.environ, "PYTHONPATH": str((root / "src").resolve())}
        outs = []
        for i in (1, 2):
            oj = pathlib.Path(td) / f"r{i}.json"; om = pathlib.Path(td) / f"r{i}.md"
            r = subprocess.run([py, "-m", "premise_distill.review.entry_review", "--ledger", seed, "--out-json", str(oj), "--out-md", str(om)], capture_output=True, text=True, env=env)
            if r.returncode: e.append(f"review CLI 确定性重跑 #{i} 退出码 {r.returncode}")
            outs.append((oj.read_bytes() if oj.is_file() else b"", om.read_bytes() if om.is_file() else b""))
        if outs[0][0] != outs[1][0]: e.append("review CLI 两次 --out-json 输出字节不一致")
        if outs[0][1] != outs[1][1]: e.append("review CLI 两次 --out-md 输出字节不一致")
except Exception as x:
    e.append(f"CLI 确定性探测异常 {type(x).__name__}: {x}")
print("AC8", "PASS" if not e else "FAIL", f"total_passed={n} orig_passed={n2} ledger={n3} review={n4}")
[print("ERR", x) for x in e[:60]]
sys.exit(bool(e))
PY
# ---- C9 文档 / 合规扫描 / QA 与审校证据 ----
python3 - <<'PY' || RC=1
import json, pathlib, re, subprocess, sys
root = pathlib.Path(".")
e = []
TEXT = {".md", ".txt", ".json", ".jsonl", ".py", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".csv"}
dels = []
for d in ["src", "scripts", "config", "templates", "docs/usage", "examples/reports", "evals/results", "evals/seed", "tests", "knowledge/rules"]:
    dd = root / d
    if dd.is_dir(): dels += [p for p in dd.rglob("*") if p.is_file() and p.suffix.lower() in TEXT]
for f in ["knowledge/terminology.md"]:
    if (root / f).is_file(): dels.append(root / f)
dels = sorted(set(dels))
PP = "/" + "mnt" + "/" + "e" + "/"
HOME = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/")
WIN = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
EM = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
def okm(s): return s == "git@github.com" or s.endswith("@users.noreply.github.com")
CR = re.compile("|".join(["gh" + "p_[A-Za-z0-9]{20,}", "gh" + "o_[A-Za-z0-9]{20,}", "gith" + "ub_pat_[A-Za-z0-9_]{20,}", "s" + "k-[A-Za-z0-9]{20,}", "AK" + "IA[0-9A-Z]{16}", "-----BE" + "GIN [A-Z ]*PRIV" + "ATE KEY-----", "x" + "ox[abprs]-[A-Za-z0-9\\\\-]{10,}"]))
XSEC = re.compile(r"xsec_token[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{10,}")
BANNED = ["稳赚", "保证胜率", "保证收益", "必赚", "包赚", "躺赚", "稳赢", "荐股", "保本保收益"]  # 禁用词清单（扫描用）
MARK = re.compile(r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收")
def units_json(t):
    try: d = json.loads(t)
    except Exception: return [t]
    if isinstance(d, dict):
        lists = [k for k, v in d.items() if isinstance(v, list) and v and all(isinstance(x, dict) for x in v)]
        if lists:
            us = []
            for k in lists: us += [json.dumps(x, ensure_ascii=False) for x in d[k]]
            us.append(json.dumps({k: v for k, v in d.items() if k not in lists}, ensure_ascii=False))
            return us
    return [json.dumps(d, ensure_ascii=False)]
for p in dels:
    t = p.read_text(encoding="utf-8", errors="ignore"); rel = str(p.relative_to(root))
    if PP in t or HOME.search(t) or WIN.search(t): e.append(f"本机路径 {rel}")
    e += [f"个人邮箱 {rel}: {m.group(0)}" for m in EM.finditer(t) if not okm(m.group(0))]
    e += [f"凭据/私钥形状 {rel}" for _ in CR.finditer(t)]
    if XSEC.search(t): e.append(f"含 xsec_token 取值 {rel}")
    if p.suffix.lower() == ".json":
        for u in units_json(t):
            if not MARK.search(u): e += [f"禁用词 {rel}: {w}" for w in BANNED if w in u]
    else:
        L = t.splitlines()
        for i, line in enumerate(L):
            if not MARK.search("\n".join(L[max(0, i - 1):i + 2])): e += [f"禁用词 {rel}: {w}" for w in BANNED if w in line]
NEWP = []
for d in ["src/premise_distill/ledger", "src/premise_distill/review", "templates", "docs/usage", "examples/reports"]:
    dd = root / d
    if dd.is_dir(): NEWP += [p for p in dd.rglob("*") if p.is_file() and p.suffix.lower() in TEXT]
NEWP += list((root / "tests").glob("test_ledger_*.py")) + [root / "tests/test_entry_review.py"] + [root / f for f in ("tests/fixtures/synthetic/ledger_aliases.csv", "tests/fixtures/synthetic/ledger_fill_level.csv", "tests/fixtures/synthetic/ledger_bad_missing_column.csv")]
SYSRE = re.compile(r"Keyshotvv|温温")
SYSOK = re.compile(r"禁止|严禁|不得|不混|不做|不采用|仅收|排除|外部知识|体系边界|非本体系")
for p in sorted(set(NEWP)):
    if not p.is_file(): continue
    L = p.read_text(encoding="utf-8", errors="ignore").splitlines()
    e += [f"新增文件外部体系词 {p.relative_to(root)}:{i + 1}" for i, ln in enumerate(L) if SYSRE.search(ln) and not SYSOK.search("\n".join(L[max(0, i - 1):i + 2]))]
def rd(p): return (root / p).read_text(encoding="utf-8") if (root / p).is_file() else ""
usage = rd("docs/usage/entry-review.md")
if len(usage.splitlines()) < 40: e.append(f"docs/usage/entry-review.md 缺失或行数 {len(usage.splitlines())} < 40")
for h in ["用法", "输入格式", "列名别名表", "信息级别与边界", "限制", "复现命令"]:
    if not re.search(rf"(?m)^##\s*{h}", usage): e.append(f"docs/usage/entry-review.md 缺 ## {h}")
for k in ["不构成投资建议", "未读取行情", "r_multiple", "L0", "L1", "parse_ledger", "review_entry", "render_markdown", "开仓价", "平仓价", "止损价", "手续费", "成交编号", "XINSHEN_CORPUS_DIR", "XLSX", "FIFO", "部分出场", "反手", "别名", "净已实现盈亏"]:
    if k not in usage: e.append(f"docs/usage/entry-review.md 缺 {k}")
sample = rd("examples/reports/entry-review-sample.md")
if len(sample.splitlines()) < 40: e.append(f"entry-review-sample.md 缺失或行数 {len(sample.splitlines())} < 40")
for k in ["不构成投资建议", "未读取行情", "信息级别", "L0", "无法判定", "无法验证"] + [f"SYN-000{i}" for i in range(1, 7)]:
    if k not in sample: e.append(f"entry-review-sample.md 缺 {k}")
plan = rd("docs/testing/ITER-20261229-05-ledger-entry-review-test-plan.md")
if len(plan.splitlines()) < 20: e.append("QA 测试计划缺失或 < 20 行")
elif "AC1" not in plan: e.append("QA 测试计划缺 AC1")
rep = rd("docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md")
if len(rep.splitlines()) < 20: e.append("QA 测试报告缺失或 < 20 行")
else:
    if "通过" not in rep: e.append("QA 测试报告缺「通过」")
    e += [f"QA 测试报告缺 AC{i}" for i in range(1, 10) if f"AC{i}" not in rep]
raw = root / "docs/testing/ITER-20261229-05-ledger-entry-review-raw"
if not raw.is_dir() or not any(x for x in raw.rglob("*") if x.is_file()): e.append("QA 原始日志目录缺失或为空（docs/testing/ITER-20261229-05-ledger-entry-review-raw/）")
def final_section(text):
    lines = text.splitlines()
    idx = None
    for i, ln in enumerate(lines):
        if "最终结论" in ln: idx = i
    if idx is None: return None
    return "\n".join(lines[idx:])
def check_review(path, tag, is_domain):
    doc = rd(path)
    if len(doc.splitlines()) < 20: e.append(f"{tag} 缺失或 < 20 行"); return
    tail = final_section(doc)
    if tail is None: e.append(f"{tag} 缺「最终结论」节/行"); return
    if "通过" not in tail: e.append(f"{tag} 最终结论段缺「通过」")
    if "不通过" in tail: e.append(f"{tag} 最终结论段含「不通过」")
    if not re.search(r"驳回\s*[:：]\s*0", tail): e.append(f"{tag} 最终结论段缺「驳回：0」")
    if re.search(r"最终结论\s*[:：]\s*不通过", doc): e.append(f"{tag} 含「最终结论：不通过」")
    if re.search(r"驳回\s*[:：]\s*[1-9]", doc): e.append(f"{tag} 含非零「驳回：N」")
    if is_domain:
        for k in ("L0", "L1"):
            if k not in doc: e.append(f"{tag} 缺 {k} 核对")
        if not re.search(r"unverifiable|无法验证", doc): e.append(f"{tag} 缺 unverifiable/无法验证 核对")
        if "user_reported" not in doc: e.append(f"{tag} 缺 user_reported 核对")
check_review("docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md", "领域审校报告", True)
check_review("docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md", "合规审校报告", False)
pend = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True).stdout.splitlines()
for f in ["docs/usage/entry-review.md", "examples/reports/entry-review-sample.md", "templates/entry-review.md",
          "src/premise_distill/ledger/__init__.py", "src/premise_distill/review/entry_review.py",
          "tests/test_ledger_parse.py", "tests/test_ledger_xlsx.py", "tests/test_entry_review.py",
          "tests/fixtures/synthetic/ledger_fill_level.csv", "tests/fixtures/synthetic/ledger_fill_level.xlsx",
          "tests/fixtures/synthetic/ledger_aliases.csv", "tests/fixtures/synthetic/ledger_bad_missing_column.csv",
          "docs/testing/ITER-20261229-05-ledger-entry-review-test-plan.md",
          "docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md",
          "docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md",
          "docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md"]:
    if f not in pend: e.append(f"{f} 未在待提交文件集合")
print("AC9", "PASS" if not e else "FAIL", f"scanned={len(dels)} violations={len(e)}")
[print("ERR", x) for x in e[:80]]
sys.exit(bool(e))
PY
exit "$RC"
```

## 6. 验收方法

- **责任链**：构建自测（`build-ledger-iter5` / `build-review-iter5` / `build-docs-iter5`，仅 smoke）→ QA `qa-iter5` 独立执行 §5.1：测试计划 / 报告 / C1–C9 原始输出落盘到 `docs/testing/ITER-20261229-05-ledger-entry-review-test-plan.md`、`docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md` 与 `docs/testing/ITER-20261229-05-ledger-entry-review-raw/`（C1–C8 在构建、夹具、模板、文档与样例完成后先跑；C9 的 QA/审校证据检查在 QA 报告与两份审校报告落盘后终态复跑；QA 不代签审校）→ 领域审校 `domain-review-iter5` 独立核对规则三态口径与规则库/《课本》一致、L0/L1 边界、主观项不自动 pass、不反推缺止损/不倒推、evidence_level 与 unverifiable 清单、不混体系，写 `docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md` → 合规审校 `compliance-review-iter5` 独立复核每条 finding 引用为规则库既有引用子集且可回源、无编造、引文预算、合成夹具纯合成无隐私、无本机路径/邮箱/凭据/禁用词、`git ls-files` 与待提交集合合规，写 `docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md` → Leader `team-lead` 按本文件 v1.0 逐条终验并写入 `docs/iterations/ITER-20261229-05-ledger-entry-review.md`。Leader 不代签 QA 或审校结论。
- **审校报告格式（C9 机检口径，须遵守）**：
  - 两份审校报告均 ≥20 行，须有且仅有一个「最终结论」节：从其最后一行含「最终结论」字样起到文末为最终结论段；该段须写明 `最终结论：通过` 与 `驳回：0`（正则 `驳回\s*[:：]\s*0`），**该段内不得出现「不通过」字样**；
  - 全文任何位置不得出现 `最终结论：不通过`，也不得出现非零 `驳回：N`（`[1-9]`）——若报告保留了初审/复审历史记录，阻塞项用「阻塞项 N 条」表述，不要写「驳回：N」，历史回顾文字放在最终结论段之前；
  - 领域审校报告全文须出现 `L0`、`L1`、`user_reported`、`unverifiable` 或 `无法验证`（逐项核对证据级别与信息级别边界）；
  - QA 测试计划 ≥20 行且含 `AC1`；QA 测试报告 ≥20 行、含「通过」与 `AC1`…`AC9`；原始日志目录至少 1 个文件。证据未落盘时 C9 输出 FAIL（不得如中间快照机械 PASS）。
- **判定规则**：单条 AC 内全部子检查满足才算通过，任一子项不满足即不通过；阈值以本文件 v1.0 为准，不得口头放宽或跳项；证据须为落盘文件或命令原始输出；独立审校记录留痕 `docs/reviews/`。AC1–AC8 的检查只读仓库文件、不依赖 `$XINSHEN_CORPUS_DIR`（C6 在该变量存在且为目录时额外回源校验规则库既有引用）；AC8 的 pytest 检查在 `env -u XINSHEN_CORPUS_DIR` 与 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下均须通过。C9 合规扫描对磁盘目录执行（不依赖提交状态）；`docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/testing/` 与 `knowledge/source_manifest.json` 不在本机路径/禁用词扫描范围。
- **数据口径**：所有数字（交易笔数、R、pnl、fees、summary 计数、findings 状态计数、引用条数）以脚本实测为准；`evals/seed/synthetic_ledger.csv` 与 `evals/seed/record_review_case.json` 的期望（SYN-0001 R=2.0/pnl=400、SYN-0002 R=-1.0/pnl=-200、SYN-0003 R=3.0/pnl=1200、SYN-0004 R=0.0/pnl=0、SYN-0005 R=null/pnl=300、SYN-0006 R=2.5/pnl=50）必须同时体现在 `parse_ledger` 输出、报告 JSON 与 `examples/reports/entry-review-sample.md` 中；三段产物对同一指标不一致即不通过。缺止损交易不得出现任何推测 R 数字。
- **复审触发**：AC 本身缺陷（不可判定 / 矛盾）由审校提出，需求/产品角色发布新版本（如 v1.1）并登记 §7 后全量复审；公开仓库出现真实交割单 / 原始语料全文 / 隐私 / 凭据 / 收益承诺表述时立即中止验收并记入迭代记录。
- **与用户确认**：依用户 2026-12-29「按整个开发计划连续开发」授权推进；Iteration 5 计划中「提供 1 份脱敏样例交割单」为可选人工输入（未提供时以合成夹具 `evals/seed/synthetic_ledger.csv` 与 `tests/fixtures/synthetic/ledger_*` 为准，随最终汇报列出）。

## 7. 变更记录

| 版本 | 日期 | 修改人角色 | 变更内容 | 原因 |
|---|---|---|---|---|
| v1.0 | 2026-12-29 | `req-author-iter5`（需求/产品） | 首次冻结 AC1–AC9 及检查命令 C1–C9；冻结 `parse_ledger`/`load_trades`/`LedgerError` 与 ledger CLI、完整列名别名表、模式判定、去重/配对（flat-to-flat、部分出场、反手、FIFO）/费用/止损/R 与记录冲突口径、Trade/Fill/OpenPosition schema、18 个错误码、XLSX 标准库读取器（路线 i，零新依赖）、信息级别 L0/L1 与 17 键上下文 schema、38 条规则三态判定表、Finding 与 evidence_level 枚举、`grade` 恒「无法判定」、9 项 unverifiable 清单、报告顶层 schema/summary、`templates/entry-review.md` 占位符与渲染规则、4 个合成夹具、3 个测试文件、`docs/usage/entry-review.md` 与 `examples/reports/entry-review-sample.md`、QA/审校证据与 C9 最终结论判定口径 | 立项 `ITER-20261229-05-ledger-entry-review`；依据 `docs/development-plan.md` v0.4 §1、§2、§3、§5 Iteration 5、§6 与 `docs/iterations/ITER-20261229-05-ledger-entry-review.md`；吸收 Iteration 4 C9「审校结论子串误判」教训（最终结论段限定 + 排除「不通过」+ 非零驳回全文禁止） |
