# ITER-20261229-06-history-review 测试计划（Iteration 6）

- 迭代 ID：`ITER-20261229-06-history-review`（代码 / 评测 / 文档迭代：历史复盘 v0 记录层）
- 需求 ID：`REQ-20261229-06-history-review`（需求文档：`docs/requirements/REQ-20261229-06-history-review.md`，**AC 已冻结 v1.0**；REQ sha256 `5420f5d399cde1313024cfc244fe0f75979211a0e114e25fa10c944deed25236`、2056 行）
- 独立测试/QA：`qa-iter6`（独立测试/QA 角色；非构建角色，未参与本迭代任何实现）
- 计划撰写日期：2026-12-29
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），分支 `iter/ITER-20261229-06-history-review`
- 被测 HEAD：`90a8ce413da13105e9b500f10e3ffb377aaa4aac`（main `90a8ce4`；Iteration 6 交付物为当前工作区未提交改动，见 §2）
- 冻结 AC 版本：REQ v1.0（AC1–AC9；检查命令 C1–C9 见 REQ §5.1，唯一 ```bash 代码块位于 REQ L523–L2036、**1512 行**、sha256 `691eb68c0c68f4119420edb86375902dbfa51495b0d21d5019429f1b9b681e3a`、含 9 个 `# ===== C1`…`# ===== C9` 标记、`bash -n` 通过）
- 语料根：`$XINSHEN_CORPUS_DIR`（只读；命令、日志与文档中使用环境变量占位，不写本机绝对路径）
- 独立审校：领域审校 `domain-review-iter6`（`docs/reviews/ITER-20261229-06-history-review-domain-review.md`）、引用/合规审校 `compliance-review-iter6`（`docs/reviews/ITER-20261229-06-history-review-compliance-review.md`）——由审校角色独立出具，QA 不代签、不代写

## 1. 测试范围与范围外

**测试范围**：按 `REQ-20261229-06-history-review` v1.0 §5 冻结 AC 表（AC1–AC9）与 §5.1 检查命令（C1–C9），在仓库根导出 `XINSHEN_CORPUS_DIR`（只读语料根）后独立执行：

1. 从 REQ §5.1 原样提取唯一 bash 代码块到 `/tmp/iter6_req_qa.sh`（Python 按 Markdown 围栏解析：唯一 ```bash 块 → 对应闭合围栏；核对 1512 行、sha256 `691eb68c…`、9 个 `# ===== C1`…`# ===== C9` 标记与 `bash -n` 语法检查），不修改内容、不复用 Leader 的 `/tmp/iter6_req.sh`；
2. 整体执行 `bash /tmp/iter6_req_qa.sh`，记录完整 stdout/stderr 与退出码，保存到 `docs/testing/ITER-20261229-06-history-review-raw/C1-C9-first.log`（含命令、环境、脚本指纹与 EXIT 码标注）；**首跑预期**：AC1–AC8 全部 PASS，AC9 因 QA 测试报告、QA 原始日志与两份审校报告尚未落盘而 FAIL（审校角色并发进行中），如实记录为中间态，不伪造 AC9 PASS；
3. 独立补充验证（写入单独日志 `EXTRA-first.log` / `EXTRA-final.log`）：
   - `EXTRA-E1`：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`（记录总 passed 与 skipped，预期 332 passed、0 skipped，退出码 0；基线 282 + 新增 50）；
   - `EXTRA-E2`：`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_history_review.py`（预期 50 passed、0 skipped、退出码 0）；
   - `EXTRA-E3`：无 `XINSHEN_CORPUS_DIR` 时按 C3 口径独立复跑（从提取脚本原样截取 C3 段执行，确认输出 `corpus=unset` 且结构 + 子集仍通过、`AC3 PASS`）；
   - `EXTRA-E4`：两次运行 history review CLI（`--out-json` / `--out-md`），对两次 JSON 与 MD 做 `cmp` 与 sha256 字节比对（逐字节一致）；
   - `EXTRA-E5`：`examples/reports/history-review-sample.md` 与 `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` 逐字节比对（`cmp` + sha256）；
   - `EXTRA-E6`：抽查 `git status --porcelain` 确认无 `data/`、无真实交割单、无原始语料被改（迭代 6 交付物含 1 个既有文件增量修改 `review/__init__.py` 与 7 个新增文件，无对既有语料/知识资产的修改）；执行 `python3 -m pytest -q tests/test_repo_hygiene.py` 确认通过；执行 `python3 -m pytest -q tests/test_entry_review.py tests/test_ledger_parse.py tests/test_ledger_xlsx.py` 确认无回归；
   - `EXTRA-E7`：独立复核种子 summary 数字（`trades=6 open_positions=0 timeline_events=12 rule_comparison=5 pass=0 fail=0 unknown=5 na=0 did_right=5 did_wrong=1 to_confirm=18 review_questions=8 unverifiable=9 next_checklist=17 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`）与 `evals/seed/record_review_case.json` 期望（必须声明「未读取行情」、列出 HTF/DOL 等无法验证项、SYN-0005 不得反推缺失止损或 R、不做行情级判断/交易指令/收益承诺）的语义一致性；核对交付物行数/指纹；自检本计划/报告 ≥20 行、不含本机绝对路径、不含个人邮箱、不含禁用收益承诺词正向使用；
4. 原始输出保存到 `docs/testing/ITER-20261229-06-history-review-raw/C1-C9-first.log`（首跑）与 `.../C1-C9-final.log`（审校报告与 QA 报告落盘后整块复跑，含 EXIT 码）；报告定稿后做 `POSTWRITE-C9` sanity 复检追加到 `C1-C9-final.log`；
5. 出具本测试计划与测试报告 `docs/testing/ITER-20261229-06-history-review-test-report.md`（≥20 行，含「通过」与 `AC1`…`AC9`）。

**范围外**：

1. 不实现、不修复任何产品代码、模板、样例、文档、测试或 fixture；不修改 `src/`、`templates/`、`examples/`、`docs/usage/`、`tests/`、`evals/`、`knowledge/`、`config/`、`scripts/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`。
2. 不代替领域审校 `domain-review-iter6` 与引用/合规审校 `compliance-review-iter6` 出具 `docs/reviews/` 报告；不代签审校结论；C9 的 QA/审校证据检查只在报告与审校完成后终态复跑，不代写审校内容。
3. 不代替 Leader `team-lead` 做逐条终验签字；不填写 `docs/iterations/ITER-20261229-06-history-review.md`。
4. 不执行任何 `git add` / `git commit` / `git push` / `git tag` 等 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`；不读取、复制、改写任何真实交割单或个人交易数据；不伪造命令输出或退出码；不把语料原文复制进计划/报告/日志。
5. 不评价 Iteration 7–9 内容（ICT 教学、Skill 封装与 `make demo`、全量评测/CI 门禁/tag/Release）。

## 2. 测试环境与前置条件

| 项 | 值 |
|---|---|
| 平台 | WSL2 Linux，bash |
| Python | `Python 3.12.3`（≥3.10，满足 REQ §5.1 前置） |
| pytest | `pytest 9.2.0`（`python3 -m pytest` 可用） |
| 分支 / HEAD | `iter/ITER-20261229-06-history-review` / `90a8ce413da13105e9b500f10e3ffb377aaa4aac`（基于 main `90a8ce4`） |
| 工作区状态（执行前） | 1 项已跟踪文件修改（`src/premise_distill/review/__init__.py`，增量导出，Iteration 6 要求）与 7 项新增未跟踪文件（`docs/iterations/ITER-20261229-06-history-review.md`、`docs/requirements/REQ-20261229-06-history-review.md`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md`、`src/premise_distill/review/history_review.py`、`templates/history-review.md`、`tests/test_history_review.py`）；执行前待提交文件集合 187 个 |
| 语料根 | 通过 `export XINSHEN_CORPUS_DIR=<语料只读根目录>` 设置（只读；日志/报告以 `$XINSHEN_CORPUS_DIR` 占位） |
| 依赖 | 仅标准库 + `premise_distill`（可导入 `premise_distill.ledger`）；`pyproject.toml` `dependencies = []`、CI 仍安装 `pytest PyYAML`；无网络/LLM 第三方模块；无需联网 |
| 本地派生层 | `data/`（gitignored；Iteration 2–4 本地派生），本迭代不新增任何 `data/` 派生文件、不进入待提交集合 |
| 基线 | `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` → 282 passed（14 个既有测试文件）；本迭代预期总计 332 passed（282 + `tests/test_history_review.py` 50）、0 skipped |
| 远端 CI | 未查询（本地独立执行；不在本迭代 AC 判定范围） |

**执行前置**：`cd "$(git rev-parse --show-toplevel)"`；`export XINSHEN_CORPUS_DIR=<语料只读根目录>`。

**执行顺序**：
1. 撰写本测试计划（不触碰被测交付物）。
2. 从 `docs/requirements/REQ-20261229-06-history-review.md` §5.1 独立提取唯一 bash 代码块到 `/tmp/iter6_req_qa.sh`，`bash -n` 语法检查，核对 1512 行 / sha256 / 9 个 C 标记。
3. 在仓库根导出 `XINSHEN_CORPUS_DIR` 后整体执行 `/tmp/iter6_req_qa.sh`，完整输出与退出码落盘 `C1-C9-first.log`；预期 AC1–AC8 PASS、AC9 FAIL（QA 报告、raw 目录与审校报告未落盘，属预期 pending）。
4. 执行独立补充验证 EXTRA-E1…E7，原始输出落盘 `EXTRA-first.log`。
5. 依据首跑日志撰写测试报告（先记录 AC1–AC8 PASS 与 AC9 待终态复跑，不伪造 AC9 PASS）。
6. 轮询等待 `docs/reviews/ITER-20261229-06-history-review-domain-review.md` 与 `...-compliance-review.md` 落盘（每 15 秒检查文件存在、≥20 行且含「最终结论」段；最多等待约 25 分钟，必要时再等 10 分钟）；若审校给出「不通过 / 驳回 N」导致 C9 FAIL，如实记录并等待 Leader 组织构建修复与审校复审（观察审校报告 mtime 变化，每 15 秒）；两份审校报告落盘且结论段满足 C9 机检口径后，整块复跑 `/tmp/iter6_req_qa.sh`，保存为 `C1-C9-final.log`（含 EXIT 码），同时复跑 EXTRA 段到 `EXTRA-final.log`，并更新测试报告终态复跑节为实际结果；报告定稿后按 C9 段原样截取做 `POSTWRITE-C9` sanity 复检追加到 `C1-C9-final.log`；若 AC9 仍 FAIL，如实记录 ERR 行，不伪报，并向 Leader 留消息。

## 3. 判定规则

1. 逐条执行 REQ §5.1 的 C1–C9 原始检查脚本；单条 AC 内**全部子检查**（脚本输出 `ACn PASS`/`ERR` 行/计数阈值 + 人工核对项）满足才判「通过」；任一子项不满足即判「不通过」，不放宽标准、不修改实现、不跳项。
2. 每条 AC 记录包含：实际执行命令（C 编号与脚本原文，见原始日志）、退出码、关键计数/阈值对照、证据路径（原始日志章节与行号）。
3. 不采信「已通过」等无证据表述；命令退出码以真实执行结果为准（`0` 通过，非 0 需解释并列入需构建修复项或 pending 审校项）。
4. 数字阈值以 REQ v1.0 为准：
   - **AC1**：6 个交付物文件齐备（`src/premise_distill/review/history_review.py`、`src/premise_distill/review/__init__.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md`）；review 包源码 AST 仅标准库 + `premise_distill`，无网络/LLM/`openpyxl`/`pandas`/`xlrd`/`numpy`；两个 CLI `--help` 关键字齐全且退出 0；`review_entry`/`render_markdown`/`ReviewError`、`review_history`/`render_history_markdown`/`HistoryReviewError`、`visible_bars`/`OHLCVAdapter`/`main` 导入均成功；`pyproject.toml`/`ci.yml` 不含 `openpyxl`/`pandas`/`xlrd` 且 CI 仍为 `python -m pip install pytest PyYAML`；待提交文件集合无 `data/`/`private/`/`*.sqlite/.db`/媒体/`transcripts*/corpus/cleaned/raw`/含 `token` 片段/含 `@`；文件名匹配 `(^|/)(trades?|ledger|交割单)[^/]*$` 仅可位于 `tests/fixtures/synthetic/`；6 个交付物均在待提交集合。
   - **AC2**：`review_history("evals/seed/synthetic_ledger.csv")` 顶层 20 键、`schema_version="1.0"`、`report_type="history-review"`、`info_level="L0"`、`market_data_read=false`、冻结文本含 `未读取行情`/`L0`/`仅供学习研究`/`不构成投资建议`；`period` 9 键种子值 `(null, null, "entry_time", true, 6, 6, 0, 0)`；`summary` 18 键种子值 `trades=6 open_positions=0 timeline_events=12 rule_comparison=5 pass=0 fail=0 unknown=5 na=0 did_right=5 did_wrong=1 to_confirm=18 review_questions=8 unverifiable=9 next_checklist=17 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`；三种输入形式（路径 / `parse_ledger` 结果 / trade 列表）报告 JSON 相等；`timeline` 12 条 11 键按 `(time, event_type_rank, trade_id, symbol)` 排序、SYN-0005 exit `r_multiple=null`；`rule_comparison` 5 条 REVIEW-1..5、11 键、status 全 `unknown`、evidence_level 全 `unverifiable`、citations 为 rubric 前 2 条子集、REVIEW-2/4/5 evidence 关键词；`did_right` 5 项（SYN-0001/0002/0003/0004/0006）、`did_wrong` 1 项（SYN-0005，缺止损、不得反推）、7 键规则；`to_confirm` 18 项构成（9+3+6）；`unverifiable` 9 项含 HTF/DOL/清扫/位移/IFVG/CISD/SMT/PDA/盘前/滑点；`next_checklist` 17 项、`why` 含 `非交易指令`/`仅供复盘`；`ohlcv_interface` 6 键；`trades`/`open_positions` 与 `parse_ledger(seed)` 相等；period 过滤（2 月段 4 笔、闭区间边界、仅 start、仅 end、空期间 `to_confirm=12`、未平仓探针 `to_confirm=13`）；错误码（`bad_period`/`l2_not_supported`/`bad_context`/`bad_ledger_data`/`LedgerError(file_not_found)`/`bad_rubric`）；CLI 行为与退出码。
   - **AC3**：`review_questions` 恰 8 条 Q1..Q8、8 键、§10.1 三问 / §10.2 五问、`source_rule_ids`、citations 为 rubric 既有引用四字段子集且含冻结 quote、Q1–Q3 locator 含 `§10.1`、Q4/Q6 locator 含 `§10.2`；结构（manifest 来源、非 missing、basename、locator/quote 非空、quote ≤120）；报告 JSON/MD 含 `§10.1`/`§10.2`；有 `$XINSHEN_CORPUS_DIR` 时 `CitationValidator` 回源报告全部引用 `valid/ok` 且规则库既有 148 条引用 148/148；无 env 时 `corpus=unset` 仍按结构 + 子集通过。
   - **AC4**：`rule_comparison` 5 条全 `unknown`/`unverifiable`、`summary.pass=0 fail=0`；`market_data_read=false`；`did_right`/`did_wrong` 的 `evidence_level ∈ {recorded, computed}`、不含 `pnl_usd`/`r_multiple` 字段、SYN-0002 不在 `did_wrong`；盈亏翻转对照（T1/T2/T3 全盈利版 vs 全亏损版）`did_right`/`did_wrong`/`to_confirm` 三类集合逐字节相同、T1 进 `did_right`、T2/T3 进 `did_wrong`；`to_confirm` 关键词覆盖；`unverifiable` 9 项；8 个禁用行情方向词在报告 JSON/MD、`history_review.py`、`review/__init__.py`、模板、测试、usage、样例中字面量 0 命中。
   - **AC5**：`review_history(seed, ohlcv=[])`、`ohlcv={"symbol": "NQZ30", "bars": []}`、`ohlcv=True` 均 `l2_not_supported`；`context={}` 与 `context={"notes": "x"}` 均 `bad_context`；两者同时非 None 先报 `bad_context`；`ohlcv_interface` 6 键；`visible_bars` 3 根 bars 在 `as_of=14:05:00Z` 返回前 2 根（等号包含）、未来 bar 不可见、输入不变、返回新列表；`as_of=14:09:59Z` 返回 2 根；早于全部 / 空 bars → `[]`；非法参数 → `bad_ohlcv`；`OHLCVAdapter` 的 `get_bars` 签名与 `as_of` 为 `KEYWORD_ONLY`、stub 实例 `isinstance` 为真且不返回未来 bar；测试骨架非空（`visible_bars`/`as_of`/`防未来函数`）。
   - **AC6**：模板 17 占位符恰为 §4.9 集合且无未知；渲染以 `\n` 结尾、前 20 行含 `信息级别`/`L0`/`未读取行情`/`不构成投资建议`/`无法验证项`；9 个 `##` 二级标题按序 + 3 个 `###` 三级标题；含 SYN-0001…0006、REVIEW-1..5、Q1..Q8、§10.1/§10.2、`visible_bars`、`v0.2`；时间线 11 列表格与 `—` 渲染（SYN-0001 entry stop 列 `21490.2500`、pnl/r 为 `—`；exit price `21520.2500`/pnl `400.00`/r `2.0000`；SYN-0005 exit stop 与 r 两列均 `—`、pnl `300.00`）；样例 ≥40 行且与渲染逐字节相等；JSON/MD 无 `2026-` 与本机绝对路径；临时模板 `X {{info_level}} Y` → `X L0 Y`；未知占位符/模板缺失/`render_history_markdown({})` → `template_error`；两次 `review_history`/渲染/CLI 输出字节一致。
   - **AC7**：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed ≥297（282 + ≥15）、skipped=0；原有 14 个测试文件合计 passed ≥282、退出 0、skipped=0；`tests/test_history_review.py` passed ≥15、退出 0、skipped=0；hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）下 `tests/test_history_review.py` 退出 0、passed ≥15、skipped=0；测试文件关键字覆盖（`review_history`/`render_history_markdown`/`HistoryReviewError`/`visible_bars`/`info_level`/`rule_comparison`/`review_questions`/`did_right`/`did_wrong`/`to_confirm`/`§10.1`/`§10.2`/`REVIEW-2`/`REVIEW-4`/`citations`/`l2_not_supported`、`确定性|determinis`、`防未来函数|未来函数|lookahead|as_of`）。
   - **AC8**：`docs/usage/history-review.md` ≥40 行、7 个必需二级标题、26 个必需关键词；样例 ≥40 行且含必需关键词；公开交付物合规扫描 0 违规（本机路径/个人邮箱/凭据/`xsec_token`/禁用收益承诺词按标记规则/禁用行情方向词零容忍）；新增文件体系隔离 0 违规；新增交付物无本机路径/邮箱/凭据/禁用词正向/禁用行情方向词字面量。
   - **AC9**：QA 证据（测试计划 ≥20 行含 `AC1`、测试报告 ≥20 行含「通过」与 `AC1`…`AC9`、raw 目录至少 1 个文件）；领域审校报告 ≥20 行且最终结论段（最后一条含「最终结论」行起至文末、去除 `*`/`_`/反引号）含 `通过`、不含 `不通过`、含 `驳回：0`（正则 `驳回\s*[:：]\s*0`）、全文无 `最终结论：不通过` 与非零 `驳回：N`、含 `L0`/`无法验证` 或 `unverifiable`/`REVIEW-2`/`REVIEW-4`/`防未来函数` 或 `visible_bars` 或 `as_of`/`倒推`；合规审校报告 ≥20 行且满足同一最终结论判定、全文含 `引用` 与 `合规`；QA/审校证据与 6 个交付物均在待提交文件集合。
5. 人工核对项（交付物行数/哈希、样例与 CLI 字节一致性、两次 CLI 字节比对、`git status` 抽查、无真实交割单/原始语料未改、种子 summary 与 `record_review_case.json` 语义一致）由 QA 独立核对并在测试报告记录结论与依据；L0 边界/复盘问题结构与《课本》§10.1·§10.2 一致性的权威判定由领域审校复核，引用可回源与隐私/合规的权威判定由合规审校复核，QA 不代签。
6. 证据路径与行号：原始日志 `docs/testing/ITER-20261229-06-history-review-raw/C1-C9-first.log`（首跑）与 `C1-C9-final.log`（终态复跑）的对应章节；独立命令结果见 `EXTRA-first.log` / `EXTRA-final.log`。

## 4. 独立性声明

- 本测试计划作者 `qa-iter6` 为独立测试/QA 角色，不属于本迭代任何构建角色（`build-history-iter6`、`build-docs-iter6`），未参与历史复盘引擎、模板、测试、使用文档或样例报告的编写。
- QA 只读检查被测交付物与只读语料；只写 `docs/testing/` 下本迭代的测试计划、测试报告与原始日志；不改 `src/`、`templates/`、`examples/`、`docs/usage/`、`tests/`、`evals/`、`knowledge/`、`config/`、`scripts/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`；不执行 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`。
- 开发自测只作 smoke，不作为本计划/测试报告的证据；本报告证据全部来自 QA 独立复跑（独立从 REQ 提取检查脚本，不使用 Leader 的 `/tmp/iter6_req.sh`）。
- 检查脚本的临时产物写在系统临时目录（`tempfile.TemporaryDirectory`），不写入仓库（`docs/testing/` 原始日志除外）；C3 回源只读 `$XINSHEN_CORPUS_DIR`。

## 5. 逐条 AC 测试计划

> 以下命令原文均以 `docs/requirements/REQ-20261229-06-history-review.md` §5.1 的 C1–C9 为准，在仓库根执行；原始日志：`docs/testing/ITER-20261229-06-history-review-raw/C1-C9-first.log`（首跑）与 `C1-C9-final.log`（终态复跑）。

### AC1 — 交付物 / API / CLI / 依赖 / 路径卫生（C1）

- **测试方法**：执行 C1（REQ §5.1 `# ===== C1 交付物 / API / CLI / 依赖 / 路径卫生 =====` 段）：核对 6 个交付物文件；AST 解析 `history_review.py` 与 `review/__init__.py` 的 import 仅标准库 + `premise_distill`，无网络/LLM/第三方数值库模块；`pyproject.toml`/`.github/workflows/ci.yml` 依赖检查；两个 CLI `--help` 关键字与退出码；公开 API 导入 smoke；`git ls-files --cached --others --exclude-standard` 扫描禁用路径模式与个人交割单命名豁免。
- **阈值**：`AC1 PASS`、退出码 0、`ERR` 0 行；6 个交付物齐备；待提交集合 0 违规；6 个交付物均在待提交集合。
- **期望输出/退出码**：脚本输出 `AC1 PASS ...`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C1 段；`EXTRA-*` 段；交付物文件本身。

### AC2 — 复盘报告契约（L0 声明 / 顶层键 / summary / 时间线 / 规则对照 / 做对·做错·待确认 / 下次检查表 / unverifiable / period 过滤 / 三种输入形式 / 错误码 / CLI）（C2）

- **测试方法**：执行 C2（`# ===== C2 复盘报告契约 =====` 段）：顶层 20 键与冻结文本；`period` 9 键与 `summary` 18 键种子值；三种输入形式报告 JSON 相等；`timeline` 12 条排序/字段/与 `parse_ledger` 一致/SYN-0005 exit R=null；`rule_comparison` 5 条元数据/status/evidence/citations 子集/关键词；`did_right` 5 项与 `did_wrong` 1 项（SYN-0005 缺止损、不得反推）；`to_confirm` 18 项构成；`unverifiable` 9 项与 `next_checklist` 17 项；`ohlcv_interface` 6 键；`trades`/`open_positions` 与 `parse_ledger` 相等；period 过滤探针（2 月段、闭区间边界、仅 start、仅 end、空期间、未平仓探针）；错误码探针；CLI `--out-json`/`--out-md`、`--start`/`--end`、坏 ledger/坏 period 退出 2。
- **阈值**：`AC2 PASS`、退出码 0、`errs=0`。
- **期望输出/退出码**：脚本输出 `AC2 PASS ... errs=0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C2 段；`tests/test_history_review.py`；`evals/seed/synthetic_ledger.csv`。

### AC3 — 复盘问题 §10.1 / §10.2 对照（引用子集 + 结构 + 回源）（C3）

- **测试方法**：执行 C3（`# ===== C3 复盘问题 §10.1 / §10.2 对照与引用子集 =====` 段）：8 条 Q1..Q8 的 section/source_rule_ids/status/evidence_level/needs/问题关键词/冻结 quote/§10.1·§10.2 locator 与引用子集；结构（manifest 来源、非 missing、basename、locator/quote、quote ≤120）；报告 JSON/MD 含 `§10.1`/`§10.2`；`$XINSHEN_CORPUS_DIR` 已导出且为目录时 `CitationValidator` 回源全部 `valid/ok` 并回归规则库 148 条引用；未导出时标注 `corpus=unset` 走结构 + 子集判定（另见 EXTRA-E3 独立复跑）。
- **阈值**：`AC3 PASS`；8 题结构与覆盖 100%；子集 100%；有 env 时回源 valid 100%（148/148 回归）。
- **期望输出/退出码**：脚本输出 `AC3 PASS ... corpus=on ... rules=148/148`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C3 段；`EXTRA-E3`（无 env `corpus=unset`）；`src/premise_distill/citations.py`。

### AC4 — 不反推 / 不倒推与 L0 边界（C4）

- **测试方法**：执行 C4（`# ===== C4 不反推 / 不倒推与 L0 边界 =====` 段）：`rule_comparison` 全 `unknown`/`unverifiable`、`summary.pass=0 fail=0`；`market_data_read=false`；`did_right`/`did_wrong` 字段与 evidence_level、种子 SYN-0002 不在 `did_wrong`；盈亏翻转对照（T1/T2/T3 全盈利 vs 全亏损）三类集合逐字节相同；`to_confirm` 关键词覆盖与 `unverifiable` 9 项；8 个禁用行情方向词在报告 JSON/MD 与 6 个交付物的字面量 0 命中。
- **阈值**：`AC4 PASS`、退出码 0；翻转对照三类集合 0 差异；`pass=0 fail=0`；禁用行情词 0 命中。
- **期望输出/退出码**：脚本输出 `AC4 PASS ...`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C4 段。

### AC5 — OHLCV 适配接口与防未来函数骨架（C5）

- **测试方法**：执行 C5（`# ===== C5 OHLCV 适配接口与防未来函数骨架 =====` 段）：`ohlcv` 三类非 None 均 `l2_not_supported`；`context={}`/`{"notes": "x"}` 均 `bad_context`；同时非 None 先报 `bad_context`；`ohlcv_interface` 6 键；`visible_bars` 防未来函数（`<= as_of` 等号包含、未来 bar 不可见、输入不变、返回新列表、空/早于全部 → `[]`、非法参数 `bad_ohlcv`）；`OHLCVAdapter` `get_bars` 签名与 `as_of` KEYWORD_ONLY；stub 实例 `isinstance` 为真且不返回未来 bar；测试骨架非空。
- **阈值**：`AC5 PASS`、退出码 0；拒绝 3 类输入；`visible_bars` 未来 bar 0 泄漏；协议与 stub 断言通过。
- **期望输出/退出码**：脚本输出 `AC5 PASS ...`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C5 段；`tests/test_history_review.py`。

### AC6 — Markdown 模板与样例一致（占位符 / 结构 / 首屏 / 确定性）（C6）

- **测试方法**：执行 C6（`# ===== C6 Markdown 模板与样例一致 / 首屏 / 确定性 =====` 段）：模板 17 占位符恰为 §4.9 集合；渲染首 20 行 5 关键词；9 个二级标题与 3 个三级标题；SYN/REVIEW/Q/§10.1/§10.2/`visible_bars`/`v0.2` 覆盖；时间线 11 列表格与 `—` 渲染；样例 ≥40 行且与渲染逐字节相等；JSON/MD 无 `2026-` 与本机绝对路径；临时模板渲染、未知占位符/模板缺失/`render_history_markdown({})` → `template_error`；两次 `review_history`/渲染/CLI 输出字节一致。
- **阈值**：`AC6 PASS`、退出码 0、`errs=0`；17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 `—`；两跑字节一致。
- **期望输出/退出码**：脚本输出 `AC6 PASS md_lines=<n> errs=0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C6 段；`examples/reports/history-review-sample.md`；`templates/history-review.md`；`EXTRA-E4`/`EXTRA-E5`。

### AC7 — 测试与回归（C7）

- **测试方法**：执行 C7（`# ===== C7 测试与回归 =====` 段）：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider`（≥297 passed、0 skipped）；原有 14 个测试文件（≥282 passed）；`tests/test_history_review.py`（≥15 passed）；hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）下新测试（≥15 passed、0 skipped）；测试文件关键字覆盖。
- **阈值**：`AC7 PASS`、退出码 0、`total_passed ≥ 297`、`orig_passed ≥ 282`、`history ≥ 15`、两跑通过、hostile env 通过、0 skipped；独立补充预期 332 passed / 50 passed。
- **期望输出/退出码**：脚本输出 `AC7 PASS total_passed=... orig_passed=... history=...`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C7 段；`EXTRA-E1`/`EXTRA-E2`；`docs/testing/ITER-20261229-06-history-review-test-report.md`。

### AC8 — 文档与合规（C8）

- **测试方法**：执行 C8（`# ===== C8 文档与合规 =====` 段）：`docs/usage/history-review.md` 行数/7 个二级标题/26 个关键词；样例行数与关键词；公开交付物目录（`src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/reports/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/terminology.md`）本机路径/个人邮箱/凭据/`xsec_token`/禁用收益承诺词/禁用行情方向词扫描；新增文件体系隔离；新增交付物无本机路径/邮箱/凭据/禁用词正向/禁用行情方向词字面量。
- **阈值**：`AC8 PASS`、退出码 0、`violations=0`；标题与关键词齐备；样例 ≥40 行。
- **期望输出/退出码**：脚本输出 `AC8 PASS ... violations=0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C8 段；`docs/usage/history-review.md`；`examples/reports/history-review-sample.md`。

### AC9 — QA 与审校证据（C9）

- **测试方法**：执行 C9（`# ===== C9 QA 与审校证据 =====` 段）：QA 测试计划 ≥20 行含 `AC1`；QA 测试报告 ≥20 行含「通过」与 `AC1`…`AC9`；QA raw 目录非空；领域审校报告 ≥20 行且最终结论段含「通过」/不含「不通过」/含 `驳回：0`、全文无 `最终结论：不通过`/无非零 `驳回：N`、含 `L0`/`无法验证` 或 `unverifiable`/`REVIEW-2`/`REVIEW-4`/`防未来函数` 或 `visible_bars` 或 `as_of`/`倒推`；合规审校报告 ≥20 行且同最终结论判定、含 `引用` 与 `合规`；QA/审校证据与 6 个交付物均在待提交文件集合。
- **阈值**：`AC9 PASS`、退出码 0、`violations=0`；QA/审校证据齐备且最终结论=通过/驳回 0；证据未落盘即 FAIL。
- **期望输出/退出码**：首跑预期 `AC9 FAIL`（QA 测试报告、原始日志目录与两份审校报告尚未落盘，属预期中间态）；终态复跑预期 `AC9 PASS`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C9 段；`docs/reviews/ITER-20261229-06-history-review-{domain,compliance}-review.md`；`docs/testing/ITER-20261229-06-history-review-raw/`。

## 6. 独立补充验证项（EXTRA，不替代 C1–C9，仅交叉印证）

| 编号 | 命令 / 方法 | 预期 | 证据 |
|---|---|---|---|
| EXTRA-E1 | `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` | 退出 0；总 passed=332（282 + 50）、skipped=0（≥297） | `EXTRA-first.log` / `EXTRA-final.log` |
| EXTRA-E2 | `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_history_review.py` | 退出 0；passed=50、0 skipped（≥15） | 同上 |
| EXTRA-E3 | 无 `XINSHEN_CORPUS_DIR` 时独立执行 C3 段（从 `/tmp/iter6_req_qa.sh` 原样截取 `# ===== C3` 至 `# ===== C4` 之前，前置 `cd` 与 `RC=0`） | `AC3 PASS ... corpus=unset ...`，退出 0（结构 + 子集通过） | 同上 |
| EXTRA-E4 | 两次 `PYTHONPATH=src python3 -m premise_distill.review.history_review --ledger evals/seed/synthetic_ledger.csv --out-json /tmp/qa6_*.json --out-md /tmp/qa6_*.md`，`cmp` + `sha256sum` 两次 JSON 与 MD | 两次 JSON 逐字节一致、两次 MD 逐字节一致、`cmp` 退出 0 | 同上 |
| EXTRA-E5 | `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` 写 `/tmp/qa6_render.md` 后与 `examples/reports/history-review-sample.md` 做 `cmp` + `sha256sum` | 逐字节一致（`cmp` 退出 0，sha256 相等） | 同上 |
| EXTRA-E6 | `git status --porcelain` 抽查（无 `data/`、无真实交割单、无原始语料修改；Iteration 6 仅 1 项既有文件增量修改 + 7 项新增交付物 + QA/审校证据）；`python3 -m pytest -q tests/test_repo_hygiene.py`；`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q tests/test_entry_review.py tests/test_ledger_parse.py tests/test_ledger_xlsx.py` | 无 `data/`、无真实交割单、未修改既有语料/知识文件；hygiene 测试退出 0；三个既有测试文件全部通过（无回归） | 同上 |
| EXTRA-E7 | 独立只读探针：`review_history(seed)` summary 计数与种子 6 笔逐笔 R/pnl、`record_review_case.json` 语义一致性（未读取行情声明、无法验证项 HTF/DOL/清扫/位移、SYN-0005 不反推、无交易指令/收益承诺）；交付物行数/sha256；自检 QA 文档 ≥20 行、不含本机绝对路径、不含个人邮箱、不含禁用收益承诺词正向使用 | 全部符合 REQ v1.0 数字与 `record_review_case.json` 期望语义；QA 文档自检 0 issues | `EXTRA-*` 日志 |

## 7. 风险与假设

1. **审校并发时序**：两位审校与 QA 并发执行，首跑时 `docs/reviews/` 下 Iteration 6 报告尚未落盘，C9 必然 FAIL（预期中间态，非构建缺陷）；QA 轮询等待后做终态复跑，并在报告中如实区分首跑/终态。
2. **审校结论质量**：若审校给出「不通过 / 驳回 N」，C9 终态将 FAIL；QA 如实记录并等待 Leader 组织修复与复审，不代签、不修改审校文件；QA 只按 C9 机检口径核对文件存在、行数与结论行。
3. **语料根只读**：`XINSHEN_CORPUS_DIR` 仅被 C3 的 `CitationValidator` 只读用于回源校验规则库既有引用；QA 不写入语料根、不在公开产物中写本机绝对路径；无 env 与 hostile env 下 C3/C7 也必须通过。
4. **第三方依赖**：本迭代冻结零新依赖；若构建引入 `openpyxl`/`pandas`/`xlrd`/`numpy` 等，C1 直接 FAIL，QA 交构建修复后复测。
5. **数据口径**：所有数字（交易笔数、R/pnl/fees、summary 计数、did_right/did_wrong/to_confirm 条数、复盘问题与引用条数、pytest 计数）以脚本实测与独立补充命令为准；报告 JSON、样例 MD 与 `record_review_case.json` 期望对同一指标不一致即不通过。
6. **不改产品**：QA 不修复任何缺陷；发现失败项记录命令原文、退出码与 ERR 行，交 Leader 派构建修复后全量复测。
7. **假设**：被测工作区为 Iteration 6 构建完成状态（6 个交付物齐备、无未完成占位）；执行期间构建/审校可能并发写文件，QA 在报告中记录每次执行的被测文件 mtime/哈希以便追溯。

## 8. 证据路径与留存

- 测试计划：`docs/testing/ITER-20261229-06-history-review-test-plan.md`
- 测试报告：`docs/testing/ITER-20261229-06-history-review-test-report.md`（≥20 行，含「通过」与 `AC1`…`AC9`）
- 原始日志目录：`docs/testing/ITER-20261229-06-history-review-raw/`
  - `C1-C9-first.log`：首跑整块（含提取脚本指纹、命令、完整 stdout/stderr、EXIT 码、C1–C9 段与 ERR 行）
  - `EXTRA-first.log`：首跑独立补充验证 E1–E7
  - `C1-C9-final.log`：终态整块复跑（审校报告与 QA 报告落盘后；含 EXIT 码）与 `POSTWRITE-C9` 写后复检
  - `EXTRA-final.log`：终态独立补充验证 E1–E7
- 日志规范：原始命令输出原样保存，不裁剪、不改写、不伪造；日志与报告只写 `$XINSHEN_CORPUS_DIR` 占位，不含本机绝对路径、个人邮箱、凭据或语料原文。
