# ITER-20261229-06：Iteration 6 — 历史复盘 v0（记录层）

- 日期：2026-12-29
- 状态：**验收通过（AC1–AC9 9/9 通过）**
- Leader：主会话（team-lead）
- 迭代类型：代码/评测/文档迭代（分支 `iter/ITER-20261229-06-history-review`，从 main `90a8ce4` 创建）
- 需求 ID 与 AC：`REQ-20261229-06-history-review`（v1.0 首次冻结，AC1–AC9 全部通过）
- 计划依据：`docs/development-plan.md` v0.4 §1（Finding 契约）、§2（L0 记录层）、§5 Iteration 6、§6 最终产物清单
- 触发：用户 2026-12-29 指示按整个开发计划连续开发、做好测试，直到全部功能完成

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、分配、组织需求/实现/QA/审校、按冻结 AC 终验、迭代记录与汇报；不写本迭代实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter6` | 撰写并冻结 REQ v1.0（数据契约：复盘报告 JSON 与 Markdown 结构、时间线、规则对照、做对/做错/待确认判定边界、复盘问题与课本 §10.1 三问/§10.2 最低要求对照与引用、OHLCV 适配接口与防未来函数测试骨架、信息级别声明、确定性要求、测试与检查块）；不实现 |
| 复盘引擎工程师（构建） | `build-history-iter6` | `src/premise_distill/review/history_review.py`、`templates/history-review.md`、`tests/test_history_review.py`（纯合成 fixture，不读 `$XINSHEN_CORPUS_DIR`） |
| 文档/样例（构建） | `build-docs-iter6` | `docs/usage/history-review.md`、`examples/reports/history-review-sample.md`（由真实代码对 `evals/seed/synthetic_ledger.csv` 生成并逐字节一致） |
| 独立测试/QA | `qa-iter6` | 按冻结 AC 写测试计划、独立执行检查块、保存原始日志、出测试报告；非构建角色 |
| 领域审校 | `domain-review-iter6` | 独立审校 L0 边界（不出现行情判断、不按盈亏倒推做对/做错）、复盘问题结构与课本 §10.1/§10.2 及规则库一致、引用语义正确、OHLCV 防未来函数骨架合理；不参与实现 |
| 引用/合规审校 | `compliance-review-iter6` | 独立复核引用可解析/无编造、引文预算、无投资建议禁用词、无本机路径/邮箱/凭据、体系隔离、公开合规扫描与待提交集合、合成夹具无真实数据；不参与实现 |

> 计数：≥6 个不同子 agent + 主会话 Leader（≥5）；QA 与全部构建不同 agent；领域审校与引用/合规审校均独立于构建与 QA。

## 内容范围

**范围**（`docs/development-plan.md` v0.4 §5 Iteration 6）：

1. 期间复盘引擎 `src/premise_distill/review/history_review.py`（只标准库 + `premise_distill`；复用 Iteration 5 `premise_distill.ledger.parse_ledger` 与 `knowledge/rules/a-plus-rubric.json`）：
   - 用同一 ledger 数据生成期间复盘（L0 记录层，不读取行情）：时间线、规则对照、做对/做错/待确认、下次检查表、复盘问题结构；
   - **首行 / 首屏声明「未读取行情」**；报告明确列出 L0 无法验证项（HTF 前提、DOL、流动性清扫、位移、IFVG/CISD 入场、SMT、PDA、盘前计划执行、真实滑点/对账单等），全部标 `unverifiable`；不得出现「行情显示」「应该会…」「大概率会…」等无依据行情描述；
   - **复盘问题结构**与《课本》§10.1 三问 / §10.2 最低要求对照并附引用（优先取自 `knowledge/rules/a-plus-rubric.json` 的 REVIEW-1..5 既有 citations，如 REVIEW-2 三问、REVIEW-4 最低要求、REVIEW-5 过程与结果分开等；每条问题带 `question_id`/文本/`rule_id`/对应引用/当前 `status` 与 `to_confirm`/`needs`；引用必须为 rubric 既有引用子集并可通过 `CitationValidator` 回源 valid；不得新增/改写引文）；
   - 做对/做错/待确认：**不得以盈亏结果倒推**（盈利单不等于做对、亏损单不等于做错；REVIEW-5）。v0 L0 仅能依据记录层可核实事实分类（例如记录完整度/止损字段是否存在/记录 R 与 pnl 对账 flags/未平仓等，具体口径由 REQ 冻结），其余全部「待确认」；每条结论有 `rule_id`（如适用）、`evidence_level`、引用或「素材未覆盖/需补充证据」说明；
   - 下次检查表（针对待确认/缺口项生成可执行检查项，不构成交易指令）；
   - 确定性：同一输入两次运行 JSON 与 Markdown 逐字节一致；无运行时间戳/本机路径/随机顺序；
   - 可同时接受 ledger 路径 / `parse_ledger` 结果 / trade 列表（与 `entry_review` 一致的输入口径由 REQ 冻结）；非法输入抛确定性错误。
2. **OHLCV 适配接口与防未来函数测试骨架（v0.2 实现）**：在 `history_review.py` 中冻结接口（如 `OHLCVAdapter`/`get_bars(symbol, start, end, *, as_of=...)` 或等价协议；v0 调用应显式拒绝或返回 `l2_not_supported` 确定性错误，不得静默忽略行情输入）；`tests/test_history_review.py` 含防未来函数测试骨架（例如 stub adapter 仅返回 `time <= as_of` 的 bars，断言未来 bar 不可见；v0 报告明确 `market_data_read=false`、`info_level="L0"`），文档写明 v0.2 实现。
3. 文档与样例：`docs/usage/history-review.md`（≥40 行，用法、输入、复盘结构、L0 边界与无法验证项、OHLCV v0.2 接口说明、限制、复现命令、免责声明）；`examples/reports/history-review-sample.md`（由真实代码对 `evals/seed/synthetic_ledger.csv` 生成、逐字节一致）。
4. 测试：`tests/test_history_review.py`（纯合成、无 `XINSHEN_CORPUS_DIR` 可跑、`XINSHEN_CORPUS_DIR=/nonexistent` 通过、0 skipped）；覆盖时间线、规则对照、做对/做错/待确认边界、不倒推（全盈利/全亏损同分类）、复盘问题 §10.1/§10.2 对照与引用、首行「未读取行情」、禁用无依据行情词、确定性、CLI、OHLCV 接口拒绝与防未来函数骨架、错误处理；原有 282 tests 零回归。

**范围外**：ICT 教学（Iteration 7）、Skill 封装与 `make demo`（Iteration 8）、全量评测/CI 门禁/tag/Release（Iteration 9）；L2/OHLCV 行情实际计算（v0.2）；真实交易数据；不改原始语料；不提交真实交割单。

## 关键约束（Leader 预先告知，写入 REQ 冻结）

- **仓库卫生**：tracked 路径不得含 `data/` 目录段、`token` 片段、`@`、`.sqlite/.db`、媒体后缀、`.raw.txt`、`transcripts*/discord/notion/corpus/cleaned/` 目录段；文件名末段不得以 `trade(s)`/`ledger`/`交割单` 开头（除 `tests/fixtures/synthetic/` 前缀）。本迭代新增路径 `src/premise_distill/review/history_review.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md` 均不触发；若新增合成 fixture 放 `tests/fixtures/synthetic/`。
- **合规**：公开文档/样例/渲染文本/测试不得出现收益承诺类禁用词（`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`）的正向使用；必须有「仅供学习研究，不构成投资建议」类声明；不混用 Keyshotvv / Trader 温温 / 通用 ICT；无本机绝对路径（如 `/mnt/e/`）；无个人邮箱或凭据。
- **引用**：所有引用取自 `knowledge/rules/a-plus-rubric.json` 既有条目（四字段完全相等子集），公开引文预算不新增语料长引文；至少覆盖 REVIEW-2（§10.1 三问）与 REVIEW-4（§10.2 最低要求）相关引用；`CitationValidator` 回源 valid。
- **检查块**：REQ §5.1 单 bash 块，可在仓库根直接执行、不联网、不写仓库（/tmp 除外），AC 编号 + `AC<n> PASS/FAIL` + `ERR` 行，含 QA/审校证据检查（吸取前两迭代教训：审校最终结论判定要严格匹配最终结论段且排除「不通过」子串，证据未落盘即 FAIL；不得留非零 `驳回：N` 误判空间），检查块需同时适配提交前（未 tracked 待提交集合）与提交后（`git ls-files`）。
- **AGENTS 规则**：所有子 agent 不做 Git 写操作；QA 与审校输出分别写 `docs/testing/` 与 `docs/reviews/`。

## 输入证据

- `docs/development-plan.md` v0.4 §1、§2、§5 Iteration 6、§6
- `evals/seed/synthetic_ledger.csv`（6 笔合成）、`evals/seed/record_review_case.json`（L0 复盘期望：声明、expected_findings、expected_unverifiable）
- `knowledge/rules/a-plus-rubric.json`（REVIEW-1..5 及其 citations；`docs/requirements/REQ-20261229-03-rules-v0.md` 背景）、`knowledge/rules/a-plus-checklist.md`、`knowledge/rules/risk-and-review.md`
- `src/premise_distill/ledger/`（`parse_ledger`、`load_trades`、`LedgerError`）、`src/premise_distill/review/entry_review.py`（Iteration 5，输入口径与错误模型参考，保持复用不破坏）
- `src/premise_distill/citations.py`、`tests/test_repo_hygiene.py`、`.github/workflows/ci.yml`

## QA 测试报告摘要

- 独立测试/QA：`qa-iter6`（未参与实现）。
- 产物：
  - 测试计划：`docs/testing/ITER-20261229-06-history-review-test-plan.md`（186 行）；
  - 测试报告：`docs/testing/ITER-20261229-06-history-review-test-report.md`（279 行；含 §9 审校后终态复跑与 POSTWRITE-C9 写后复检）；
  - 原始日志：`docs/testing/ITER-20261229-06-history-review-raw/C1-C9-first.log`（首跑：AC1–AC8 PASS、AC9 FAIL 6 条证据待落盘 ERR）、`C1-C9-final.log`（终态整块复跑 AC1–AC9 全 PASS、`exit_code=0`、无 ERR，末尾追加 `POSTWRITE-C9`/`POSTWRITE-C9-2`/`POSTWRITE-C9-3` 写后复检全 PASS）、`EXTRA-first.log`、`EXTRA-final.log`、`reviews-poll.log`。
- REQ §5.1 冻结脚本指纹：QA 独立从 REQ 提取唯一 bash 块到 `/tmp/iter6_req_qa.sh`（1,512 行、sha256 `691eb68c…`，`bash -n` 通过）；Leader 提取 `/tmp/iter6_req.sh`（1,483 行、sha256 `dc23f4f9…`）。
- 结论：**AC1–AC9 全部通过（9/9）**；终态整块复跑（`C1-C9-final.log`）：
  - AC1：`AC1 PASS 交付物 6 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规`（6 个代码/模板/测试/文档/样例交付物齐备；`history_review.py` 仅标准库 + `premise_distill`；两个 CLI `--help` 关键字齐全；`pyproject.toml`/`ci.yml` 未改、无第三方依赖；待提交集合 0 禁用路径）；
  - AC2：`AC2 PASS 顶层 20 键/L0 声明/summary/时间线/规则对照/做对·做错·待确认/期间过滤/三输入/错误码/CLI 全部通过`（种子 6 笔 summary 18 键与 REQ 一致：`trades=6 open_positions=0 timeline_events=12 rule_comparison=5 pass=0 fail=0 unknown=5 na=0 did_right=5 did_wrong=1 to_confirm=18 review_questions=8 unverifiable=9 next_checklist=17 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`；时间线 12 条排序正确；规则对照 5 条全 `unknown`/`unverifiable`；`did_right` 5 项 SYN-0001/0002/0003/0004/0006、`did_wrong` 1 项 SYN-0005；期间过滤探针（2 月段 4 笔、闭区间边界、仅 start、仅 end、空期间）、未平仓探针、三种输入形式、7 类错误码、CLI 正常/异常均通过）；
  - C3：`C3 corpus=set 报告引用 29 条回源通过；rubric 引用 148/148 回源通过` + `AC3 PASS Q1–Q8 覆盖 §10.1/§10.2；source_rule_ids REVIEW-2/REVIEW-4；引用四字段为 rubric 既有引用子集`（无 env 时 `corpus=unset` 以结构+子集校验仍 PASS）；
  - AC4：`AC4 PASS rule_comparison 全 unknown；盈亏翻转三类集合一致；禁用行情方向词 0 命中`（`pass=0 fail=0`；SYN-0002 不在 `did_wrong`；8 个冻结禁用行情方向词字面量 0 命中）；
  - AC5：`AC5 PASS l2_not_supported/bad_context 正确；ohlcv_interface v0.2；visible_bars 未来 bar 0 泄漏；OHLCVAdapter 协议与 stub 断言通过`；
  - AC6：`AC6 PASS 17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 —；确定性两跑一致`（样例 158 行 / 15,802 字节 sha256 `8ed907f2…`；两次 CLI JSON `59e0d7ed…`/MD `8ed907f2…` 一致；模板 17 占位符、9 个 `##` + 3 个 `###` 标题）；
  - AC7：`AC7 PASS 全量 ≥297；原有 ≥282；新测试 ≥15 且 hostile env 通过；0 skipped；关键字覆盖`（`C7 全量: passed=332 skipped=0 failed=0`；`C7 原有 14 文件: passed=282 skipped=0 failed=0`；`C7 新测试: passed=50 skipped=0 failed=0`；`C7 hostile env: passed=50 skipped=0 failed=0`）；
  - AC8：`AC8 PASS usage/样例 达标；公开合规扫描 83 文件 0 违规；体系隔离 0 违规`（usage 214 行 / 7 个二级标题 / 26 关键词；样例 158 行）；
  - AC9：终态 `AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据均在待提交集合`。
- 首跑与终态：05:13 首跑 AC1–AC8 全 PASS、AC9 FAIL（6 条 ERR 全为 QA 测试报告与两份审校报告尚未落盘/未入待提交集合的预期中间态，非构建缺陷）；两份审校报告 05:18:47 / 05:19:55 落盘后，05:20:29–05:21:04 终态整块复跑 AC1–AC9 全 PASS（`exit_code=0`，AC1–AC8 计数与首跑逐字一致）；报告定稿后 `POSTWRITE-C9`/`POSTWRITE-C9-2`/`POSTWRITE-C9-3` 写后复检 `AC9 PASS`、`exit_code=0`。
- 独立补充：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → 332 passed、0 skipped；hostile env `test_history_review.py` → 50 passed、0 skipped；`render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` 与 `examples/reports/history-review-sample.md` `cmp` 逐字节一致；`tests/test_repo_hygiene.py` 4 passed；既有回归 125 passed（entry_review 45 + ledger_parse 67 + ledger_xlsx 13）。

## 独立审校结果

- **领域审校**（`domain-review-iter6`，未参与实现）：**通过**（110 行、29,184 字节、sha256 `236c6dea…`；**驳回：0**，阻塞项 0，非阻塞 N-1–N-3）。独立复核确认：① L0 记录层边界真实——`history_review.py` 仅标准库 + `premise_distill.ledger`，无网络/行情文件，5 段冻结声明文本与 REQ 逐字一致，9 项 `unverifiable` 覆盖计划 §2 全部「不能核」清单（HTF/DOL/清扫/位移/IFVG·CISD/SMT/PDA/盘前/滑点），`to_confirm` 18 项完整；② 不按盈亏倒推/不倒推——`_evaluate_record_facts` 不读取 `pnl_usd`/`r_multiple` 数值，独立构造全盈利/全亏损翻转对照并做全量 JSON 比较，`did_right`/`did_wrong`/`to_confirm` 三类集合完全相等且 `did_right=["T1"]`、`did_wrong=["T2","T3"]`；③ 复盘问题 Q1–Q8 与《课本》§10.1 三问 / §10.2 最低要求对应（Q1–Q3 `REVIEW-2`、Q4–Q8 `REVIEW-4`），引用为 rubric 既有 citations 四字段精确子集，`REVIEW-2` 的 `unverified`/`decision_eligible=false` 未被当作已核实规则使用；④ 规则对照 5 条全 `unknown`/`unverifiable`；⑤ `visible_bars` 闭区间等号、不改输入、返回新列表，`OHLCVAdapter` `@runtime_checkable` 且 `as_of` keyword-only，v0 非 None `ohlcv` 显式 `l2_not_supported`，测试骨架真实断言未来 bar 不可见；⑥ 数值/期间过滤/空期间/未平仓/模板/样例/文档一致。非阻塞：N-1 Q7 两条冻结引用为 REVIEW-4 既有引文的间接语义支持（建议后续规则库/REQ 补录直接引文）；N-2 `tests/test_history_review.py:677` 翻转对照测试 `classes()` 只比较字段元组，未按 REQ §4.10 第 7 项字面做全量 `sort_keys=True` JSON 比较（审校独立全量 JSON 比较结果相同、实现无倒推）；N-3 REQ §4.1.2 正文「`period` 对象（9 键）」与表格/AC2/C2 的 8 键不一致（需求文字笔误，实现 8 键正确）。报告：`docs/reviews/ITER-20261229-06-history-review-domain-review.md`。
- **引用/合规审校**（`compliance-review-iter6`，未参与实现）：**通过**（144 行、22,381 字节、sha256 `bff0f8d2…`；**驳回：0**，阻塞项 0，非阻塞 N-1–N-5）。独立复核：报告引用 29 条实例（`rule_comparison` 10 + `review_questions` 11 + `next_checklist` 8）、unique 17 条（unique quote 304 字符、单条最大 34 ≤120、实例合计 486 字符），四字段子集 29/29（100%）、回源 `valid/ok` 29/29（100%）、rubric 既有引用回归 148/148 `valid/ok`、新增公开引文 0 条/0 字符；公开合规扫描 83 个文本文件 0 违规（本机路径 0、个人邮箱 0、凭据 0、`xsec_token` 取值 0、禁用行情方向词 0、禁用收益承诺词正向 0、外部体系词违规 0）；待提交集合 193 条（含其报告）0 违规，个人交割单模式路径 4 条均在 `tests/fixtures/synthetic/`；语料重叠最长 34 字符为 rubric 既有短引；usage 214 行 / 7 个二级标题 / 26 关键词齐全；样例 158 行且与渲染逐字节一致；模板 17 个允许占位符；独立测试 `env -u XINSHEN_CORPUS_DIR` 332 passed、hostile env 50 passed、hygiene 4 passed、既有回归 125 passed；REQ §5.1 落盘后复跑 AC1–AC9 全 PASS。非阻塞：N-1 `docs/usage/history-review.md:149` 1 处「通用 ICT」位于否定边界句（按 REQ §2 标记规则允许）；N-2 第 188 行 `export XINSHEN_CORPUS_DIR=<只读语料目录>` 占位符建议加引号；N-3 报告/样例/源码中 `@char:` 定位串与装饰器语法非邮箱/非路径；N-4 Q7 冻结引用语义由领域审校独立负责；N-5 既有文件（Iteration 0–5）含禁用词/外部体系词均属拒答用例/校验清单/否定边界语境，C8 与独立扫描均判 0 违规。报告：`docs/reviews/ITER-20261229-06-history-review-compliance-review.md`。
- 两位审校均不代签 QA 结论与 Leader 终验；QA 不代签审校结论。本迭代两位审校初审即通过，无阻塞修复轮次。

## Leader 逐条验收

| AC | 结论 | 验收证据 |
|---|---|---|
| **AC1** 交付物 / API / CLI / 依赖 / 路径卫生 | 通过 | QA 终态 `AC1 PASS 交付物 6 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规`；6 交付物（`history_review.py` 1,716 行、`review/__init__.py` 41 行、模板 58 行、测试 1,354 行、usage 214 行、样例 158 行）齐备；零新依赖（`pyproject.toml`/`ci.yml` 未改） |
| **AC2** 历史复盘报告契约（L0 声明 / 顶层 20 键 / summary / 时间线 / 规则对照 / 做对·做错·待确认 / 下次检查表 / unverifiable / 期间过滤 / 三种输入 / 错误码 / CLI） | 通过 | QA 终态 `AC2 PASS … 全部通过`；种子 summary 18 键与期望一致（net_pnl_usd=1750.0、r_defined=5、r_undefined=1、did_right=5、did_wrong=1、to_confirm=18、next_checklist=17）；领域审校独立数值/过滤探针通过 |
| **AC3** 复盘问题 §10.1 / §10.2 对照（引用子集 + 结构 + 回源） | 通过 | QA 终态 `AC3 PASS Q1–Q8 覆盖 §10.1/§10.2；source_rule_ids REVIEW-2/REVIEW-4；引用四字段为 rubric 既有引用子集`；`C3 corpus=set 报告引用 29 条回源通过；rubric 引用 148/148 回源通过`；合规审校独立复核 29/29 子集与回源 100% |
| **AC4** 不反推 / 不倒推与 L0 边界 | 通过 | QA 终态 `AC4 PASS rule_comparison 全 unknown；盈亏翻转三类集合一致；禁用行情方向词 0 命中`；领域审校独立全量 JSON 翻转对照三类集合完全相等、8 个冻结禁用词 0 命中 |
| **AC5** OHLCV 适配接口与防未来函数骨架 | 通过 | QA 终态 `AC5 PASS l2_not_supported/bad_context 正确；ohlcv_interface v0.2；visible_bars 未来 bar 0 泄漏；OHLCVAdapter 协议与 stub 断言通过`；领域审校核验协议签名、`as_of` keyword-only、闭区间与非 None 显式拒绝 |
| **AC6** Markdown 模板与样例一致（占位符 / 结构 / 首屏 / 确定性） | 通过 | QA 终态 `AC6 PASS 17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 —；确定性两跑一致`；样例 sha256 `8ed907f2…`（15,802 字节、158 行），与渲染逐字节一致；两次 CLI JSON/MD 字节一致 |
| **AC7** 测试与回归 | 通过 | QA 终态 `AC7 PASS 全量 ≥297；原有 ≥282；新测试 ≥15 且 hostile env 通过；0 skipped；关键字覆盖`；`total_passed=332`（原 282 + 新 50）、0 skipped；hostile env 50 passed |
| **AC8** 文档与合规 | 通过 | QA 终态 `AC8 PASS usage/样例 达标；公开合规扫描 83 文件 0 违规；体系隔离 0 违规`；合规审校独立扫描 83 文件 0 违规、待提交 193 路径 0 违规 |
| **AC9** QA 与审校证据 | 通过（终态） | QA 终态 `AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据均在待提交集合`；领域审校 110 行通过/驳回 0；合规审校 144 行通过/驳回 0；首跑 pending 已如实记录；Leader 提交后复扫见下 |

## 失败 / 遗留

- 已关闭：QA AC9 首跑 pending（QA 测试报告与两份审校报告未落盘/未入待提交集合的预期中间态）在证据落盘后终态复跑通过（`exit_code=0`）。无构建缺陷、无审校阻塞项、无未关闭失败项。
- 非阻塞遗留/观察：① 领域审校 N-1 Q7 两条冻结引用为 REVIEW-4 既有引文的间接语义支持（引用逐字来自 rubric/V14、无编造；建议后续规则库/REQ 补录直接引文）；② 领域审校 N-2 `tests/test_history_review.py:677` 翻转对照测试 `classes()` 可加强为全量 `sort_keys=True` JSON 比较（实现与审校独立验证均无倒推）；③ 领域审校 N-3 REQ §4.1.2 正文写「`period` 对象（9 键）」但表格/AC2/C2 均为 8 键——REQ 文字笔误，实现 8 键正确，建议后续版本更正；④ 合规审校 N-1..N-5（usage 第 149 行 1 处外部体系词位于否定边界句、按 REQ §2 标记规则允许；第 188 行占位符建议加引号；`@char:` 语法非邮箱；Q7 语义由领域审校负责；既有文件禁用词/外部体系词均属拒答或否定语境，详见其报告 §8.2）；⑤ 本迭代为 L0 记录层，OHLCV/L2 实际行情计算按计划属 v0.2（接口与防未来函数骨架已冻结），不读取行情；ICT 教学、Skill 封装、全量评测/发布属 Iteration 7–9；未打 tag/Release。

## 来源引用

- `docs/development-plan.md` v0.4 §1、§2、§5 Iteration 6、§6
- `CLAUDE.md` 项目约定（可溯源、体系隔离、不构成投资建议）
- `docs/requirements/REQ-20261229-06-history-review.md` v1.0 §4–§6、§5.1 C1–C9
- `docs/iterations/ITER-20261229-03-rules-v0.md`、`ITER-20261229-04-retrieval-citations.md`、`ITER-20261229-05-ledger-entry-review.md`
- `evals/seed/synthetic_ledger.csv`、`evals/seed/record_review_case.json`
- `knowledge/rules/a-plus-rubric.json`（REVIEW-1..5 及 citations）、`knowledge/source_manifest.json`、`src/premise_distill/citations.py`
- QA/审校报告路径见上；语料只读根 `$XINSHEN_CORPUS_DIR`

## 产物路径

- `src/premise_distill/review/history_review.py`（1,716 行）、`src/premise_distill/review/__init__.py`（41 行，追加导出 `review_history`、`render_history_markdown`、`HistoryReviewError`）
- `templates/history-review.md`（58 行，17 占位符）
- `docs/usage/history-review.md`（214 行）、`examples/reports/history-review-sample.md`（158 行 / 15,802 字节，sha256 `8ed907f2…`）
- `tests/test_history_review.py`（1,354 行，50 tests）
- `docs/testing/ITER-20261229-06-history-review-test-plan.md`（186 行）、`docs/testing/ITER-20261229-06-history-review-test-report.md`（279 行）、`docs/testing/ITER-20261229-06-history-review-raw/`（`C1-C9-first.log`、`C1-C9-final.log`、`EXTRA-first.log`、`EXTRA-final.log`、`reviews-poll.log`）
- `docs/reviews/ITER-20261229-06-history-review-domain-review.md`（110 行）、`docs/reviews/ITER-20261229-06-history-review-compliance-review.md`（144 行）
- `docs/requirements/REQ-20261229-06-history-review.md`（v1.0，2,056 行）、`docs/iterations/ITER-20261229-06-history-review.md`

## 交付后复核（2026-12-29，Leader 提交后）

- 提交 `173648b`（`feat(review): add history review v0 record-layer workflow [ITER-20261229-06-history-review]`，18 文件 / +6,821 行 / −6 行；作者 `vincent-Lvys <42958499+vincent-Lvys@users.noreply.github.com>`）。
- 提交后在已提交工作区复跑 REQ §5.1：`REQ_EXIT=0`，AC1–AC9 全 PASS（`AC1 PASS 交付物 6 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规`；`AC2 PASS 顶层 20 键/L0 声明/summary/时间线/规则对照/做对·做错·待确认/期间过滤/三输入/错误码/CLI 全部通过`；`AC3 PASS Q1–Q8 覆盖 §10.1/§10.2；source_rule_ids REVIEW-2/REVIEW-4；引用四字段为 rubric 既有引用子集`；`AC4 PASS rule_comparison 全 unknown；盈亏翻转三类集合一致；禁用行情方向词 0 命中`；`AC5 PASS l2_not_supported/bad_context 正确；ohlcv_interface v0.2；visible_bars 未来 bar 0 泄漏；OHLCVAdapter 协议与 stub 断言通过`；`AC6 PASS 17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 —；确定性两跑一致`；`AC7 PASS 全量 ≥297；原有 ≥282；新测试 ≥15 且 hostile env 通过；0 skipped；关键字覆盖`；`AC8 PASS usage/样例 达标；公开合规扫描 83 文件 0 违规；体系隔离 0 违规`；`AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据均在待提交集合`）。
- 无环境变量 `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`：`332 passed`（0 skipped）。
- CI 同口径 `git ls-files` 卫生/隐私扫描：`TRACKED 196 SCANNED 195 PROBLEMS 0`，exit 0。
- 结论：AC1–AC9 9/9 通过，可合并入 main。
