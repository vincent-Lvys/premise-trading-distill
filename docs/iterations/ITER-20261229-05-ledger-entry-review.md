# ITER-20261229-05：Iteration 5 — 交割单解析 + 进场分析（核心闭环）

- 日期：2026-12-29
- 状态：**验收通过（AC1–AC9 9/9 通过）**
- Leader：主会话（team-lead）
- 迭代类型：代码/评测/文档迭代（分支 `iter/ITER-20261229-05-ledger-entry-review`，从 main `793fd7e` 创建）
- 需求 ID 与 AC：`REQ-20261229-05-ledger-entry-review`（v1.0 首次冻结，AC1–AC9 全部通过）
- 计划依据：`docs/development-plan.md` v0.4 §1（Finding 契约）、§2（信息级别 L0/L1）、§3（A+ 评分口径与规则库）、§5 Iteration 5、§6 最终产物清单
- 触发：用户 2026-12-29 指示按整个开发计划连续开发、做好测试，直到全部功能完成

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、分配、组织需求/实现/QA/审校、按冻结 AC 终验、迭代记录与汇报；不写本迭代实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter5` | 撰写并冻结 REQ v1.0（1,673 行；§4.1 交割单解析契约：API/列名别名表/时间数值量化/fill 去重/配对 FIFO·部分出场·反手·费用·止损/R 与对账 flags/输出 schema/18 个 LedgerError 错误码/标准库 XLSX 读取器；§4.2 进场分析契约：API/CLI、L0/L1 与 17 个上下文键、38 条规则三态判定表、Finding schema 与 6 枚举 evidence_level、grade 恒「无法判定」、9 项 unverifiable、报告 16 顶层键、Markdown 模板 14 占位符；§4.3 合成夹具与测试；§4.4 文档与样例；§5 AC1–AC9 与单 bash 检查块 1,172 行）；不实现 |
| 交割单解析工程师（构建） | `build-ledger-iter5` | `src/premise_distill/ledger/` 9 模块（`__init__`、`__main__`、`aliases`、`constants`、`errors`、`match`、`parse`、`util`、`xlsx`）；`tests/fixtures/synthetic/ledger_fill_level.csv/.xlsx`、`ledger_aliases.csv`、`ledger_bad_missing_column.csv`；`tests/test_ledger_parse.py`（67 tests）、`tests/test_ledger_xlsx.py`（13 tests）；按领域审校 B-1 修复等量反向 OPEN 语义与测试 |
| 规则引擎/报告工程师（构建） | `build-review-iter5` | `src/premise_distill/review/__init__.py`、`entry_review.py`（1,146 行）；`templates/entry-review.md`（42 行）；`tests/test_entry_review.py`（45 tests） |
| 文档/样例（构建） | `build-docs-iter5` | `docs/usage/entry-review.md`（162 行）；`examples/reports/entry-review-sample.md`（160 行，由真实代码对 `evals/seed/synthetic_ledger.csv` 生成、逐字节一致）；按领域审校 B-1/N-1 修订 usage 反手口径与 L1 evidence_level 表述 |
| 独立测试/QA | `qa-iter5` | 按冻结 AC 写测试计划、独立提取并执行 C1–C9（首跑 AC1–AC8 PASS、AC9 pending；审校修复复审后终态复跑 AC1–AC9 全 PASS）、保存原始日志、出测试报告；非构建角色 |
| 领域审校 | `domain-review-iter5` | 独立审校规则三态口径、不反推/不倒推、L0/L1 边界、交易口径与数值、文档/样例一致性、体系隔离；初审不通过（1 项阻塞 B-1：等量反向 OPEN 实现与 REQ §4.1.5 相反；N-1 非阻塞）→ 构建修复 → 复审通过（198 行、驳回 0）；不参与实现 |
| 引用/合规审校 | `compliance-review-iter5` | 独立复核引用子集与回源、公开合规扫描、无原始语料/隐私泄漏、仓库卫生、文档/样例合规；初审通过（137 行）→ B-1/N-1 修复后复审更新（153 行，维持通过、驳回 0）；不参与实现 |

> 计数：7 个不同子 agent + 主会话 Leader = 8 个不同 agent（≥5）；QA 与全部构建不同 agent；领域审校与引用/合规审校均独立于构建与 QA。

## 内容范围

**范围**（`docs/development-plan.md` v0.4 §5 Iteration 5）：

- 交割单解析 `src/premise_distill/ledger/`（仅标准库 + `premise_distill`；零新依赖）：CSV（UTF-8/BOM）与单工作表 XLSX（标准库 `zipfile` + `xml.etree` 读取器，支持 sharedStrings/inlineStr/数值/1900 日期序列）；完整中英文列名别名表；trade / fill 双模式；fill 去重（同 id 冲突、完全重复行）；flat-to-flat 周期；FIFO lots；部分出场；加仓；反手（显式同秒先平后开；隐式反向 OPEN：q > Q 完整反手并拆分费用，q ≤ Q 只减仓/平仓不开新仓）；费用按 lot 分摊；`pnl_usd = gross − fees` 净已实现盈亏；`r_multiple` 仅由代码在止损存在且风险距离为正时计算（缺止损 `null`，不得反推；记录 R/pnl 仅触发 `r_mismatch`/`r_unverifiable`/`pnl_mismatch`/`stop_conflict`/`stop_invalid` flags）；18 个 `LedgerError` 错误码；确定性排序与输出；CLI。
- 进场分析 `src/premise_distill/review/entry_review.py` + `templates/entry-review.md`：信息级别 L0（仅交割单）/ L1（交割单 + 17 键用户上下文，全部 `user_reported` 未验证；显式拒绝 L2/未知键/非法值 → `bad_context`）；遍历 rubric 全部 38 条规则输出 Finding（`rule_id, category, rule_strength, decision_eligible, status, evidence, evidence_level, citations, required_evidence, needs`）；三态 `pass/fail/unknown/na` + 6 枚举 `evidence_level`；L0 恒 27 `unknown/unverifiable` + 5 `unknown/needs_human_judgment`（主观 5 条）+ 6 `na/not_applicable`，pass=0/fail=0；L1 FAV 13 条 pass、ADV 13 条 fail；`grade` 恒「无法判定」；9 项固定 `unverifiable`；每条 finding 的 `citations` 为 rubric 对应 rule 既有引用子集；报告 16 顶层键 + `summary` + `context_assessment`；Markdown 模板 14 占位符、9 段结构、首屏声明、null 渲染 `—`；同一输入 JSON/Markdown 两次运行逐字节一致。
- 文档与样例：`docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md`（与 `render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))` 逐字节一致，sha256 `b78d57bd…`）。
- 测试：`tests/fixtures/synthetic/ledger_*`（4 文件，全部 2030 年纯合成）；`tests/test_ledger_parse.py`（67）、`tests/test_ledger_xlsx.py`（13）、`tests/test_entry_review.py`（45）；全量 pytest 282 passed（原 157 零回归）；无 `XINSHEN_CORPUS_DIR` 与 hostile env 均通过、0 skipped。

**范围外**：历史复盘 v0（Iteration 6）、ICT 教学（Iteration 7）、Skill 封装与 `make demo`（Iteration 8）、全量评测/CI 门禁/tag/Release（Iteration 9）；L2/OHLCV 行情读取；不改原始语料；不提交真实交割单或个人交易数据。

## 输入证据

- `docs/development-plan.md` v0.4 §1、§2、§3、§5 Iteration 5、§6
- `evals/seed/synthetic_ledger.csv`（6 笔合成：SYN-0001..0006）、`evals/seed/record_review_case.json`、`evals/seed/rule_tristate_cases.json`
- `knowledge/rules/a-plus-rubric.json`（38 rules / 148 citations）、`knowledge/source_manifest.json`、`src/premise_distill/citations.py`
- 既有夹具 `tests/fixtures/synthetic/synthetic-ledger.csv`（Iteration 0 占位，4 笔；未修改）
- `tests/test_repo_hygiene.py`、`.github/workflows/ci.yml`、`pyproject.toml`（本迭代未改依赖与 CI）

## QA 测试报告摘要

- 独立测试/QA：`qa-iter5`（未参与实现）。
- 产物：
  - 测试计划：`docs/testing/ITER-20261229-05-ledger-entry-review-test-plan.md`（186 行）；
  - 测试报告：`docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md`（274 行；含 §9 审校后终态复跑与 B-1 修复时间线）；
  - 原始日志：`docs/testing/ITER-20261229-05-ledger-entry-review-raw/C1-C9-first.log`（首跑：AC1–AC8 PASS、AC9 FAIL 6 条证据待落盘 ERR）、`C1-C9-final.log`（终态整块复跑 AC1–AC9 全 PASS、`exit_code=0`、无 ERR；含 `POSTWRITE-C9`/`POSTWRITE-C9-2` sanity）、`EXTRA-first.log`、`EXTRA-final.log`、`reviews-poll.log`。
- 结论：**AC1–AC9 全部通过（9/9）**；终态整块复跑（`C1-C9-final.log`）：
  - AC1：`AC1 PASS files=11 pending=179`（14 交付物中的 11 个代码/文档/夹具/测试文件 + 文档内 3 处引用路径齐备；源码仅标准库 + `premise_distill`；两个 CLI `--help` 齐；`pyproject.toml`/`ci.yml` 未改、无 openpyxl/pandas/xlrd；待提交集合 0 禁用路径，`ledger_*` 文件名仅位于 `tests/fixtures/synthetic/`）；
  - AC2：`AC2 PASS seed_trades=6 errs=0`（种子 6 笔：pnl 400/-200/1200/0/300/50、R 2.0/-1.0/3.0/0.0/null/2.5、SYN-0005 缺止损 `r_multiple=null`；部分出场 596.0/3.0、FIFO 部分平仓 `open_positions` 5010.0/`realized_pnl_usd=1000.0`、多 entry 多 exit 2000.0/2.0、显式同秒反手与隐式 q>Q 反手各 2 笔 400.0/400.0、去重、flags、18 错误码、中文/英文别名、既有占位夹具 4 笔、夹具、CLI 全部探针通过）；
  - AC3：`AC3 PASS xlsx_csv_equal=yes errs=0`（`ledger_fill_level.xlsx` 与 CSV 除 `source_format` 外完全相等；sharedStrings/日期序列与 inlineStr 临时探针通过；多工作表 `unsupported_xlsx`、损坏 ZIP `bad_xlsx` 拒绝；零新依赖）；
  - AC4：`AC4 PASS errs=0`（L0/L1 判定与边界、空 dict/全 null → L0、路径/parse 结果/trade 列表三种输入等价、`bad_context` 6 组 + 12 组非法上下文、CLI 正常/异常）；
  - AC5：`AC5 PASS errs=0`（38 条 finding 结构/顺序/枚举/`required_evidence` 逐字/`needs` 规则；L0 27/5/6、pass=0/fail=0；FAV 13 pass、ADV 13 fail；部分上下文仅 AF-1/LQ-5 pass；主观 5 条恒不 pass/fail；`grade=无法判定`；不倒推：全盈利/全亏损单 findings 相同、ADV 盈利单仍 13 fail、FAV 亏损单仍 13 pass）；
  - AC6：`AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`（L0+FAV+ADV 等报告 152 条 finding 引用全部为 rubric 对应 rule 既有引用子集；70 条 unique 回源 70/70 `valid/ok`；rubric 148/148 回归；无 env 时 `corpus=unset` 结构+子集仍通过）；
  - AC7：`AC7 PASS md_lines=160 errs=0`（16 顶层键、summary 计数一致：trades=6 findings=38 pass=0 fail=0 unknown=32 na=6 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0；样例与渲染逐字节一致 sha256 `b78d57bd…`；首屏 5 关键词；8 个二级标题；SYN-0005 渲染 `—`；模板 14 占位符；禁用词 0；CLI 行为）；
  - AC8：`AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`（`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → 282 passed、0 skipped；原有 11 文件 157 passed 零回归；`test_ledger_parse.py` 67 + `test_ledger_xlsx.py` 13 = 80，`test_entry_review.py` 45；hostile env `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 125 passed、0 skipped；两次 JSON/MD/CLI 输出字节一致）；
  - AC9：终态 `AC9 PASS scanned=78 violations=0`（公开交付物合规扫描 0 违规；新增文件体系隔离 0 违规；QA 测试计划/报告/raw 目录齐备；领域审校 198 行复审通过、驳回 0；合规审校 153 行复审通过、驳回 0；14 交付物在待提交集合）。
- 首跑与终态：04:28 首跑 AC1–AC8 全 PASS、AC9 FAIL（6 条 ERR 全为 QA 报告与两份审校报告尚未落盘/入待提交集合的预期中间态，非构建缺陷）；04:42 领域审校复审落盘（终态通过）与合规审校复审更新后，04:42:45 终态整块复跑 AC1–AC9 全 PASS（`C1-C9-final.log`）；QA 报告定稿后 `POSTWRITE-C9-2` 再次 `AC9 PASS scanned=78 violations=0`。

## 独立审校结果

- **领域审校**（`domain-review-iter5`，未参与实现）：初审 **不通过（1 项阻塞）**——**B-1** 等量反向 OPEN（`q == Q`）被 `src/premise_distill/ledger/match.py` 实现为「平旧开新」（多出一笔方向相反的往返交易），与 REQ §4.1.5 冻结口径「`q <= 仓位` 时 `open_qty = 0`、该 fill 全部视为旧周期 CLOSE」相反；`tests/test_ledger_parse.py::test_implicit_reversal_opposite_open_equal_quantity` 把错误行为固化为期望，注释援引不实的「AC2 probe 3b」；`docs/usage/entry-review.md` 第 57 行反手描述未明示 q ≤ Q 语义。**N-1**（非阻塞）usage 第 101 行「所有 L1 结论标 user_reported」表述过宽。构建角色 `build-ledger-iter5` 修复 `match.py`（合并 `q <= Q` 分支、`close_fee=fill.fee`/`open_fee=0`、q==Q 平仓后结束旧周期不开新仓）、重写测试（仅 1 笔 LONG trade，pnl 400.0、R 2.0、stop 20990.0，fills 为 OPEN I1 + CLOSE I2；并新增后续无持仓 SHORT CLOSE → `LedgerError(code="unmatched_exit")` 断言）；`build-docs-iter5` 修订 usage 第 57 行与第 101 行。审校独立复审 **通过**：B-1 关闭、N-1 已处理、无新增阻塞；规则三态（L0 27/5/6、FAV 13 pass、ADV 13 fail、61 组分支探针 0 mismatch）、不反推/不倒推、L0/L1 边界、9 项 unverifiable、合约乘数/R/FIFO/部分出场/费用/净盈亏/half-up、种子与样例数值、模板/样例一致性、体系隔离均通过；最终 198 行、**驳回：0**。报告：`docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md`。
- **引用/合规审校**（`compliance-review-iter5`，未参与实现）：初审通过（137 行；4 份报告 152 finding、304 条 citation 实例全部为 rubric 既有引用子集，unique 70 条回源 70/70 valid/ok，rubric 148/148 回归，unique quote 1,914 字符、单条最大 68 ≤120、新增公开引文 0；公开合规扫描 78 文件 0 违规；待提交 174/175 路径 0 违规；合成夹具纯合成无隐私；usage 162 行/6 标题/20 关键词；样例 160 行逐字节一致；模板 14 占位符；`env -u XINSHEN_CORPUS_DIR` 282 passed、hostile env 125 passed、hygiene 4 passed、0 skipped）。B-1/N-1 修复后复审更新（153 行）：复核修订后的 `match.py`、`test_ledger_parse.py`、`docs/usage/entry-review.md` 合规性并维持 **通过、驳回 0**。报告：`docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md`。
- 非阻塞项/观察：领域审校 N-1 已处理；合规审校 N-1..N-5（不改变合规通过结论，详见其报告 §8.2）；`LedgerError` 文档列出 18 个错误码（REQ §4.1.8 文字写「共 17 个」但枚举实际 18 个——REQ 文字计数笔误，实现按枚举全部 18 个实现，属非阻塞文档观察）；`examples/reports/entry-review-sample.md` 为 L0 样例（不覆盖 L1 渲染，L1 由测试与 C4/C5 检查块覆盖）。
- 两位审校均不代签 QA 结论与 Leader 终验；QA 不代签审校结论。

## Leader 逐条验收

| AC | 结论 | 验收证据 |
|---|---|---|
| **AC1** 交付物 / API / CLI / 依赖 / 路径卫生 | 通过 | QA 终态 `AC1 PASS files=11 pending=179`；14 交付物齐备；零新依赖（无 openpyxl/pandas/xlrd，`ci.yml` 未改）；两 CLI `--help` 齐；待提交集合 0 禁用路径，`ledger_*` 文件名仅在 `tests/fixtures/synthetic/` |
| **AC2** 交割单解析（CSV / 种子回归 / 配对与错误处理） | 通过 | QA 终态 `AC2 PASS seed_trades=6 errs=0`；种子 6 笔 R/pnl 与期望一致（SYN-0005 R=null）；部分出场 596.0/3.0、FIFO、反手（显式 + 隐式 q>Q；q==Q 按 REQ 修复）、去重、flags、18 错误码、别名、CLI 全部探针通过；领域审校独立复跑通过 |
| **AC3** XLSX 与 CSV 等价 | 通过 | QA 终态 `AC3 PASS xlsx_csv_equal=yes errs=0`；标准库 XLSX 读取器零外部依赖；sharedStrings/日期序列/inlineStr 探针通过；多表/坏 ZIP 拒绝；csv≡xlsx |
| **AC4** 信息级别判定（L0/L1）与边界 | 通过 | QA 终态 `AC4 PASS errs=0`；L0/L1、空 dict/全 null、三种输入形式、`bad_context` 非法上下文全拒绝；领域审校独立探针 12 组通过 |
| **AC5** 规则三态与证据级别 | 通过 | QA 终态 `AC5 PASS errs=0`；L0 27/5/6、pass=0/fail=0；FAV 13 pass、ADV 13 fail；主观 5 条不自动 pass；`grade=无法判定`；不倒推；领域审校 61 组分支探针 0 mismatch |
| **AC6** 引用有效性（子集 + 回源） | 通过 | QA 终态 `AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`；合规审校独立复核 304/304 实例子集、70/70 valid/ok、148/148 回归、新增公开引文 0 |
| **AC7** 报告 JSON / Markdown 契约与样例一致 | 通过 | QA 终态 `AC7 PASS md_lines=160 errs=0`；16 顶层键、summary 与种子期望一致（net_pnl_usd=1750.0、r_defined=5、r_undefined=1）；样例逐字节一致 sha256 `b78d57bd…`；SYN-0005 渲染 `—`；0 禁用词 |
| **AC8** 确定性与测试 / 回归 | 通过 | QA 终态 `AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`；`env -u XINSHEN_CORPUS_DIR` 282 passed、0 skipped；hostile env 125 passed；两次 JSON/MD/CLI 字节一致 |
| **AC9** 文档 / 合规扫描 / QA 与审校证据 | 通过（终态） | QA 终态 `AC9 PASS scanned=78 violations=0`；QA 计划/报告/raw 日志齐备；领域审校 198 行复审通过、驳回 0；合规审校 153 行复审更新通过、驳回 0；首跑 pending 已如实记录；Leader 提交后复扫见下 |

## 失败 / 遗留

- 已关闭：领域审校初审 B-1（等量反向 OPEN q==Q 反手语义与 REQ §4.1.5 相反）——`match.py` 修复 + 测试重写 + usage 修订，复审通过（驳回 0）；N-1（usage L1 evidence_level 表述过宽）已修订；QA AC9 首跑 pending（证据文件未落盘）在审校复审与 QA 报告落盘后终态复跑通过。无未关闭失败项。
- 非阻塞遗留/观察：① REQ §4.1.8 正文写「共 17 个」错误码但枚举实为 18 个（`bad_encoding`、`bad_xlsx`、`unsupported_xlsx` 等全部已实现并测试，属 REQ 文字计数笔误，建议后续版本更正）；② 样例仅 L0（L1 渲染由测试与检查块覆盖）；③ 合规审校 N-1..N-5 非阻塞建议见其报告 §8.2；④ 本迭代无 L2/OHLCV、不输出档位（按计划属 v0 边界；历史复盘/教学/Skill/发布属 Iteration 6–9）；未打 tag/Release。

## 来源引用

- `docs/development-plan.md` v0.4 §1、§2、§3、§5 Iteration 5、§6
- `CLAUDE.md` §1–§4
- `docs/requirements/REQ-20261229-05-ledger-entry-review.md` v1.0 §4–§6、§5.1 C1–C9
- `docs/iterations/ITER-20261229-03-rules-v0.md`、`ITER-20261229-04-retrieval-citations.md`
- `evals/seed/synthetic_ledger.csv`、`evals/seed/record_review_case.json`、`evals/seed/rule_tristate_cases.json`
- `knowledge/rules/a-plus-rubric.json`、`knowledge/source_manifest.json`
- QA/审校报告路径见上；语料只读根 `$XINSHEN_CORPUS_DIR`

## 产物路径

- `src/premise_distill/ledger/`（`__init__.py`、`__main__.py`、`aliases.py`、`constants.py`、`errors.py`、`match.py`、`parse.py`、`util.py`、`xlsx.py`）、`src/premise_distill/review/`（`__init__.py`、`entry_review.py`）
- `templates/entry-review.md`
- `docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md`
- `tests/fixtures/synthetic/ledger_fill_level.csv`、`ledger_fill_level.xlsx`、`ledger_aliases.csv`、`ledger_bad_missing_column.csv`
- `tests/test_ledger_parse.py`、`tests/test_ledger_xlsx.py`、`tests/test_entry_review.py`
- `docs/testing/ITER-20261229-05-ledger-entry-review-test-plan.md`、`docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md`、`docs/testing/ITER-20261229-05-ledger-entry-review-raw/`（`C1-C9-first.log`、`C1-C9-final.log`、`EXTRA-first.log`、`EXTRA-final.log`、`reviews-poll.log`）
- `docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md`、`docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md`
- `docs/requirements/REQ-20261229-05-ledger-entry-review.md`、`docs/iterations/ITER-20261229-05-ledger-entry-review.md`

## 交付后复核（2026-12-29，Leader 提交后）

- 提交 `de6ba77`（`feat(ledger): add ledger parser and entry review workflow [ITER-20261229-05-ledger-entry-review]`，33 文件 / +9,362 行）。
- 提交后在已提交工作区复跑 REQ §5.1：`REQ_EXIT=0`，AC1–AC9 全 PASS（`AC1 PASS files=11 pending=180`；`AC2 PASS seed_trades=6 errs=0`；`AC3 PASS xlsx_csv_equal=yes errs=0`；`AC4 PASS errs=0`；`AC5 PASS errs=0`；`AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`；`AC7 PASS md_lines=160 errs=0`；`AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`；`AC9 PASS scanned=78 violations=0`）。
- 无环境变量 `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`：`282 passed`（0 skipped）。
- CI 同口径 `git ls-files` 卫生/隐私扫描：`TRACKED 180 SCANNED 179 PROBLEMS 0`，exit 0。
- 结论：AC1–AC9 9/9 通过，可合并入 main。
