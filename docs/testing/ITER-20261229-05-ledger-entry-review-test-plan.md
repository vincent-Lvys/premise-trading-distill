# ITER-20261229-05-ledger-entry-review 测试计划（Iteration 5）

- 迭代 ID：`ITER-20261229-05-ledger-entry-review`（代码 / 评测 / 文档迭代：交割单解析 + 进场分析核心闭环）
- 需求 ID：`REQ-20261229-05-ledger-entry-review`（需求文档：`docs/requirements/REQ-20261229-05-ledger-entry-review.md`，**AC 已冻结 v1.0**；REQ sha256 `2cd65303cad80fc4fbf97fb646966db80f684c868a249a84518dd9d69a229da4`）
- 独立测试/QA：`qa-iter5`（独立测试/QA 角色；非构建角色，未参与本迭代任何实现）
- 计划撰写日期：2026-12-29
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），分支 `iter/ITER-20261229-05-ledger-entry-review`
- 被测 HEAD：`793fd7e4cfa312cd934cb59f942fea8896f2d9d3`（main `793fd7e`；Iteration 5 交付物为当前工作区未提交改动，见 §2）
- 冻结 AC 版本：REQ v1.0（AC1–AC9；检查命令 C1–C9 见 REQ §5.1，唯一 ```bash 代码块 **1172 行**、sha256 `cbe7ffbeaf247f3e0fc4ada9cb958f7a7499411ddfdd9c96fea3781d72b034dd`、含 `# ---- C1`…`# ---- C9` 九个标记、`bash -n` 通过）
- 语料根：`$XINSHEN_CORPUS_DIR`（只读；命令、日志与文档中使用环境变量占位，不写本机绝对路径）
- 独立审校：领域审校 `domain-review-iter5`（`docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md`）、引用/合规审校 `compliance-review-iter5`（`docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md`）——由审校角色独立出具，QA 不代签、不代写

## 1. 测试范围与范围外

**测试范围**：按 `REQ-20261229-05-ledger-entry-review` v1.0 §5 冻结 AC 表（AC1–AC9）与 §5.1 检查命令（C1–C9），在仓库根导出 `XINSHEN_CORPUS_DIR`（只读语料根）后独立执行：

1. 从 REQ §5.1 原样提取唯一 bash 代码块到 `/tmp/iter5_req_qa.sh`（Python 按 Markdown 围栏解析：唯一 ```bash 块 → 对应闭合围栏；核对行数 1172、sha256、9 个 `# ---- C1`…`# ---- C9` 标记与 `bash -n` 语法检查），不修改内容、不复用 Leader 的脚本；
2. 整体执行 `bash /tmp/iter5_req_qa.sh`，记录完整 stdout/stderr 与退出码，保存到 `docs/testing/ITER-20261229-05-ledger-entry-review-raw/C1-C9-first.log`（含命令、环境与 EXIT 码标注）；**首跑预期**：AC1–AC8 全部 PASS，AC9 因 QA 测试报告、QA 原始日志与两份审校报告尚未落盘而 FAIL（审校角色并发进行中），如实记录为中间态，不伪造 AC9 PASS；
3. 独立补充验证（写入单独日志 `EXTRA-first.log` / `EXTRA-final.log` 或在同日志 `EXTRA-*` 章节）：
   - `EXTRA-E1`：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`（记录总 passed 与 skipped，预期 282 passed、0 skipped，退出码 0）；
   - `EXTRA-E2`：`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py`（预期 0 skipped、退出码 0）；
   - `EXTRA-E3`：无 `XINSHEN_CORPUS_DIR` 时按 C6 口径独立复跑（从提取脚本原样截取 C6 段执行，确认输出 `corpus=unset` 且结构 + 子集仍通过、`AC6 PASS`）；
   - `EXTRA-E4`：两次运行 review CLI（`--out-json` / `--out-md`），对两次 JSON 与 MD 做 `cmp` 与 sha256 字节比对（逐字节一致）；
   - `EXTRA-E5`：`examples/reports/entry-review-sample.md` 与 `render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))` 逐字节比对（`cmp` + sha256）；
   - `EXTRA-E6`：抽查 `git status --porcelain` 确认无 `data/`、无真实交割单、无原始语料被改（迭代 5 交付物均为未跟踪新文件，无对既有语料/知识资产的修改）；执行 `python3 -m pytest -q tests/test_repo_hygiene.py` 确认通过；
   - `EXTRA-E7`：独立复核交付物清单/行数/文件指纹与 `docs/testing/` 自检（本计划/报告不含本机绝对路径、个人邮箱、禁用词正向使用；报告行数 ≥20）；
4. 原始输出保存到 `docs/testing/ITER-20261229-05-ledger-entry-review-raw/C1-C9-first.log`（首跑）与 `.../C1-C9-final.log`（审校报告与 QA 报告落盘后整块复跑，含 EXIT 码）；
5. 出具本测试计划与测试报告 `docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md`（≥20 行，含「通过」与 `AC1`…`AC9`）。

**范围外**：

1. 不实现、不修复任何产品代码、模板、样例、文档、测试或 fixture；不修改 `src/`、`templates/`、`examples/`、`docs/usage/`、`tests/`、`evals/`、`knowledge/`、`config/`、`scripts/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`。
2. 不代替领域审校 `domain-review-iter5` 与引用/合规审校 `compliance-review-iter5` 出具 `docs/reviews/` 报告；不代签审校结论；C9 的 QA/审校证据检查只在报告与审校完成后终态复跑，不代写审校内容。
3. 不代替 Leader `team-lead` 做逐条终验签字；不填写 `docs/iterations/ITER-20261229-05-ledger-entry-review.md`。
4. 不执行任何 `git add` / `git commit` / `git push` / `git tag` 等 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`；不读取、复制、改写任何真实交割单或个人交易数据；不伪造命令输出或退出码；不把语料原文复制进计划/报告/日志。
5. 不评价 Iteration 6–9 内容（历史复盘、ICT 教学、Skill 封装与 `make demo`、全量评测/CI 门禁/tag/Release）。

## 2. 测试环境与前置条件

| 项 | 值 |
|---|---|
| 平台 | WSL2 Linux，bash |
| Python | `Python 3.12.3`（≥3.10，满足 REQ §5.1 前置） |
| pytest | `pytest 9.2.0`（`python3 -m pytest` 可用） |
| 分支 / HEAD | `iter/ITER-20261229-05-ledger-entry-review` / `793fd7e4cfa312cd934cb59f942fea8896f2d9d3`（基于 main `793fd7e`） |
| 工作区状态（执行前） | Iteration 5 交付物为未提交改动：`git status --porcelain` 13 项未跟踪（`docs/iterations/ITER-20261229-05-ledger-entry-review.md`、`docs/requirements/REQ-20261229-05-ledger-entry-review.md`、`docs/usage/`、`examples/`、`src/premise_distill/ledger/`、`src/premise_distill/review/`、`templates/`、`tests/fixtures/synthetic/ledger_aliases.csv`、`ledger_bad_missing_column.csv`、`ledger_fill_level.csv`、`ledger_fill_level.xlsx`、`tests/test_entry_review.py`、`tests/test_ledger_parse.py`、`tests/test_ledger_xlsx.py`）；执行前待提交文件集合 171 个 |
| 语料根 | 通过 `export XINSHEN_CORPUS_DIR=<语料只读根目录>` 设置（只读；日志/报告以 `$XINSHEN_CORPUS_DIR` 占位） |
| 依赖 | 仅标准库 + PyYAML + 已安装 `pytest`；ledger/review 源码零新依赖（CAP：`pyproject.toml` `dependencies = []`、`dev = ["pytest>=8", "PyYAML>=6.0"]`；CI 仍安装 `pytest PyYAML`）；无网络/LLM 模块；无需联网 |
| 本地派生层 | `data/`（gitignored；Iteration 2–4 本地派生：`data/cleaned/`、`data/index.sqlite`），本迭代不新增任何 `data/` 派生文件、不进入待提交集合 |
| 基线 | Iteration 4 基线 `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → 157 passed；本迭代预期总计 282 passed、0 skipped |
| 远端 CI | 未查询（本地独立执行；不在本迭代 AC 判定范围） |

**执行前置**：`cd "$(git rev-parse --show-toplevel)"`；`export XINSHEN_CORPUS_DIR=<语料只读根目录>`。

**执行顺序**：
1. 撰写本测试计划（不触碰被测交付物）。
2. 从 `docs/requirements/REQ-20261229-05-ledger-entry-review.md` §5.1 独立提取唯一 bash 代码块到 `/tmp/iter5_req_qa.sh`，`bash -n` 语法检查，核对行数 1172 / sha256 / 9 个 C 标记。
3. 在仓库根导出 `XINSHEN_CORPUS_DIR` 后整体执行 `/tmp/iter5_req_qa.sh`，完整输出与退出码落盘 `C1-C9-first.log`；预期 AC1–AC8 PASS、AC9 FAIL（QA 报告与审校报告未落盘，属预期 pending）。
4. 执行独立补充验证 EXTRA-E1…E7，原始输出落盘 `EXTRA-first.log`。
5. 依据首跑日志撰写测试报告（先记录 AC1–AC8 PASS 与 AC9 待终态复跑，不伪造 AC9 PASS）。
6. 轮询等待 `docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md` 与 `...-compliance-review.md` 落盘（每 15 秒检查文件存在、≥20 行且含「最终结论」段；最多等待约 25 分钟）；若审校给出「不通过 / 驳回 N」导致 C9 FAIL，如实记录并等待 Leader 组织构建修复与审校复审（观察审校报告 mtime 变化，每 15 秒，最多再等 25 分钟后复跑）。两份审校报告落盘且结论段满足 C9 机检口径后，整块复跑 `/tmp/iter5_req_qa.sh`，保存为 `C1-C9-final.log`（含 EXIT 码），同时复跑 EXTRA 段到 `EXTRA-final.log`，并更新测试报告终态复跑节为实际结果；若 AC9 仍 FAIL，如实记录 ERR 行，不伪报，并向 Leader 留消息。

## 3. 判定规则

1. 逐条执行 REQ §5.1 的 C1–C9 原始检查脚本；单条 AC 内**全部子检查**（脚本输出 `ACn PASS`/`ERR` 行/计数阈值 + 人工核对项）满足才判「通过」；任一子项不满足即判「不通过」，不放宽标准、不修改实现、不跳项。
2. 每条 AC 记录包含：实际执行命令（C 编号与脚本原文，见原始日志）、退出码、关键计数/阈值对照、证据路径（原始日志章节与行号）。
3. 不采信「已通过」等无证据表述；命令退出码以真实执行结果为准（`0` 通过，非 0 需解释并列入需构建修复项或 pending 审校项）。
4. 数字阈值以 REQ v1.0 为准：
   - **AC1**：14 个交付物文件齐备（`src/premise_distill/ledger/__init__.py`、`__main__.py`、`src/premise_distill/review/__init__.py`、`entry_review.py`、`templates/entry-review.md`、4 个 `tests/fixtures/synthetic/ledger_*` 夹具、3 个测试文件、`docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md`）；ledger/review 包源码 AST 仅标准库 + `premise_distill`，无网络/LLM/`openpyxl`/`pandas`/`xlrd`/`numpy`；两个 CLI `--help` 关键字齐全且退出 0；`parse_ledger`/`load_trades`/`LedgerError`、`review_entry`/`render_markdown`/`ReviewError` 与 `entry_review` 模块同名导入均可；`pyproject.toml`/`ci.yml` 不含 `openpyxl`/`pandas`/`xlrd` 且 CI 仍为 `python -m pip install pytest PyYAML`；待提交文件集合无 `data/`/`private/`/`*.sqlite/.db`/媒体/`transcripts*/corpus/cleaned/raw`/含 `token` 片段/含 `@`；文件名匹配 `(^|/)(trades?|ledger|交割单)[^/]*$` 仅可位于 `tests/fixtures/synthetic/`；14 个交付物均在待提交集合。
   - **AC2**：`parse_ledger("evals/seed/synthetic_ledger.csv")` 顶层计数 `(6,6,0)` 与 6 笔交易逐字段（SYN-0001 400.0/2.0、SYN-0002 -200.0/-1.0、SYN-0003 1200.0/3.0、SYN-0004 0.0/0.0、SYN-0005 300.0/null、SYN-0006 50.0/2.5，fees=0.0、flags=[]、fills 2 条）全符；`load_trades` 相等、两次解析一致；14 组探针（部分出场、FIFO 部分平仓、多 entry 多 exit、显式/隐式反手、3 组去重、3 组 R/对账、15 个错误码探针、中文/英文别名、既有占位夹具、2 个新夹具）全部通过；CLI 成功/失败行为符合；`errors=0`。
   - **AC3**：`ledger_fill_level.xlsx` 除 `source_format` 外与 CSV 解析结果完全相等；临时最小 XLSX 探针 `sharedStrings` + 日期序列（1900 系统、`numFmtId=14`）→ 1 trade `entry_time=2030-04-01T14:00:00Z` / `exit_time=2030-04-01T14:30:00Z`、`pnl_usd=400.0`、`r_multiple=2.0`；`inlineStr` 探针 → 1 trade `pnl_usd=400.0`；多工作表 → `unsupported_xlsx`；损坏 ZIP → `bad_xlsx`；0 新依赖。
   - **AC4**：L0 判定与 9 项 `unverifiable` 关键词；`context={}`/全 null 仍 L0；path / parse_ledger dict / trades 列表三形式报告相等；L1 单键 `htf_bias` 判定、17 键回显、`context_assessment` 与 `context_provided` 分布；`notes` 非空判 L1；7 组非法上下文均 `bad_context`；CLI L1 正常与坏 context 退出 2 行为符合。
   - **AC5**：findings 38 条按 rubric 顺序、字段/枚举/`required_evidence` 逐字一致、`needs` 规则、evidence 关键词规则；L0 = 32 unknown（27 unverifiable + 5 needs_human_judgment）+ 6 na，pass=0/fail=0；L1 FAV = 13 pass / 19 unknown / 6 na；L1 ADV = 13 fail / pass=0；部分上下文（`htf_bias=bullish`）AF-1/LQ-5 pass 且缺证规则 unknown；主观规则不出现 pass/fail；`grade=="无法判定"`；全盈利/全亏损不倒推。
   - **AC6**：L0 与 L1 报告全部 citations 非空、四字段、为 rubric 对应 rule 既有 citations 子集；结构（`source_id` ∈ manifest 且 ∉ missing、`file` == basename、`locator`/`quote` 非空、`quote` ≤120）；有 `$XINSHEN_CORPUS_DIR` 时 `CitationValidator` 回源全部 `valid/ok` 且规则库既有引用回归 148/148；无 env 时 `corpus=unset` 结构 + 子集通过。
   - **AC7**：16 个顶层键；`summary` 键齐且 `pass+fail+unknown+na=38`、`trades=6`、`findings=38`、`r_defined=5`、`r_undefined=1`、`fees_usd=0.0`、`net_pnl_usd=1750.0`；SYN-0005 `r_multiple is None`；JSON/MD 无 `2026-` 运行日期与本机路径；样例与 `render_markdown(review_entry(seed))` 逐字节一致且 ≥40 行；首 20 行 5 关键词、8 个二级标题、38 个 rule_id、SYN-0001…SYN-0006、13 列交易表与 `—` 渲染；模板 14 占位符、临时模板渲染、未知占位符 `template_error`；禁用词正向命中 0；CLI 行为符合。
   - **AC8**：两次 `review_entry` / `render_markdown` / CLI 输出字节一致；`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` 退出 0、passed ≥190、skipped=0；原有 11 个测试文件合计 passed ≥157、退出 0；`tests/test_ledger_*.py` ≥2 文件合计 passed ≥21；`tests/test_entry_review.py` passed ≥12；hostile env 新测试退出 0、passed ≥33、skipped=0；三个测试文件关键字覆盖齐全。
   - **AC9**：`docs/usage/entry-review.md` ≥40 行、6 个二级标题、20 个必需关键词；样例 ≥40 行与必需关键词；公开交付物合规扫描 0 违规（本机路径/个人邮箱/凭据/`xsec_token`/禁用词）；新增文件体系隔离 0 违规；QA 证据（测试计划 ≥20 行含 `AC1`、测试报告 ≥20 行含「通过」与 `AC1`…`AC9`、原始日志目录非空）；领域审校报告 ≥20 行且最终结论段含「通过」/「驳回：0」、无「不通过」、无「最终结论：不通过」、无非零「驳回：N」、含 `L0`/`L1`/`user_reported`/`unverifiable` 或 `无法验证`；合规审校报告 ≥20 行且满足同一最终结论判定；QA/审校证据与 14 个交付物均在待提交集合。
5. 人工核对项（交付物行数/哈希、样例与 CLI 字节一致性、两次 CLI 字节比对、`git status` 抽查、无真实交割单/原始语料未改）由 QA 独立核对并在测试报告记录结论与依据；规则三态口径与《课本》/规则库一致性的权威判定由领域审校复核，引用可回源与隐私/合规的权威判定由合规审校复核，QA 不代签。
6. 证据路径与行号：原始日志 `docs/testing/ITER-20261229-05-ledger-entry-review-raw/C1-C9-first.log`（首跑）与 `C1-C9-final.log`（终态复跑）的对应章节；独立命令结果见 `EXTRA-first.log` / `EXTRA-final.log`（或同日志 `EXTRA-*` 章节）。

## 4. 独立性声明

- 本测试计划作者 `qa-iter5` 为独立测试/QA 角色，不属于本迭代任何构建角色（`build-ledger-iter5`、`build-review-iter5`、`build-docs-iter5`），未参与交割单解析包、规则引擎、模板、夹具、测试、使用文档或样例报告的编写。
- QA 只读检查被测交付物与只读语料；只写 `docs/testing/` 下本迭代的测试计划、测试报告与原始日志；不改 `src/`、`templates/`、`examples/`、`docs/usage/`、`tests/`、`evals/`、`knowledge/`、`config/`、`scripts/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`；不执行 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`。
- 开发自测只作 smoke，不作为本计划/测试报告的证据；本报告证据全部来自 QA 独立复跑（独立从 REQ 提取检查脚本，不使用 Leader 的 `/tmp/iter5_req.sh`）。
- 检查脚本的临时产物写在系统临时目录（`tempfile.TemporaryDirectory`），不写入仓库（`docs/testing/` 原始日志除外）；C6 回源只读 `$XINSHEN_CORPUS_DIR`。

## 5. 逐条 AC 测试计划

> 以下命令原文均以 `docs/requirements/REQ-20261229-05-ledger-entry-review.md` §5.1 的 C1–C9 为准，在仓库根执行；原始日志：`docs/testing/ITER-20261229-05-ledger-entry-review-raw/C1-C9-first.log`（首跑）与 `C1-C9-final.log`（终态复跑）。

### AC1 — 交付物 / API / CLI / 依赖 / 路径卫生（C1）

- **测试方法**：执行 C1（REQ §5.1 `# ---- C1 交付物 / API / CLI / 依赖 / 路径卫生 ----` 段）：核对 14 个交付物文件；AST 解析 `src/premise_distill/ledger/` 与 `src/premise_distill/review/` 全部 `.py` 的 import 仅标准库 + `premise_distill`，无网络/LLM/第三方数值库模块；`pyproject.toml`/`.github/workflows/ci.yml` 依赖检查；两个 CLI `--help` 关键字与退出码；公开 API 导入；`git ls-files --cached --others --exclude-standard` 扫描禁用路径模式与个人交割单命名豁免。
- **阈值**：`AC1 PASS`、退出码 0、`ERR` 0 行；`files` 齐全（ledger/review 包 Python 文件 11 个）；`pending` 0 违规；14 个交付物均在待提交集合。
- **期望输出/退出码**：脚本输出 `AC1 PASS files=11 pending=<n>`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C1 段；`EXTRA-*` 段；交付物文件本身。

### AC2 — 交割单解析（CSV / 种子回归 / 配对与错误处理）（C2）

- **测试方法**：执行 C2（`# ---- C2 交割单解析（CSV / 种子回归 / 配对与错误处理） ----` 段）：种子 6 笔逐字段回归；临时 fill 级探针（部分出场、FIFO 部分平仓、多 entry 多 exit、显式/隐式反手、去重 3 组、R/对账 3 组、15 个错误码探针、中文/英文别名）；既有 `synthetic-ledger.csv` 占位夹具 4 笔回归；`ledger_fill_level.csv`（去重、≥3 笔、fills ≥3、缺止损、费用>0、同秒反手对、2030 日期、合法 flags）与 `ledger_aliases.csv`（trade 模式、≥2 笔）；ledger CLI 成功/坏文件行为。
- **阈值**：`AC2 PASS`、退出码 0、`errs=0`、`seed_trades=6`。
- **期望输出/退出码**：脚本输出 `AC2 PASS seed_trades=6 errs=0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C2 段；`tests/test_ledger_parse.py`；`evals/seed/synthetic_ledger.csv`；`tests/fixtures/synthetic/ledger_*`。

### AC3 — XLSX（标准库）与 CSV 等价（C3）

- **测试方法**：执行 C3（`# ---- C3 XLSX（标准库）与 CSV 等价 ----` 段）：夹具 CSV ≡ XLSX 除 `source_format` 外全等；临时最小 XLSX（`sharedStrings` + 数值 + 日期样式序列 1900 系统 `numFmtId=14`）→ 1 trade 时间 `2030-04-01T14:00:00Z` / `14:30:00Z`、`pnl_usd=400.0`、`r_multiple=2.0`；`inlineStr` 探针 → 1 trade `pnl_usd=400.0`；2 个工作表 → `unsupported_xlsx`；损坏 ZIP → `bad_xlsx`。
- **阈值**：`AC3 PASS`、退出码 0、`errs=0`、`xlsx_csv_equal=yes`。
- **期望输出/退出码**：脚本输出 `AC3 PASS xlsx_csv_equal=yes errs=0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C3 段；`tests/test_ledger_xlsx.py`；`tests/fixtures/synthetic/ledger_fill_level.xlsx`。

### AC4 — 信息级别判定（L0/L1）与边界（C4）

- **测试方法**：执行 C4（`# ---- C4 信息级别（L0/L1）与边界 ----` 段）：L0 报告字段与 9 项 `unverifiable`（`context_provided` 全 false、10 个关键词）；`context={}`/全 null → L0；三种 ledger 输入形式等价；L1 单键 `htf_bias=bullish`（17 键、`context_assessment`、`provided_fields`、`context_provided` 分布）；`notes` 非空判 L1；7 组非法上下文 `bad_context`；CLI L1 正常与数组/坏 JSON context 退出 2。
- **阈值**：`AC4 PASS`、退出码 0、`errs=0`。
- **期望输出/退出码**：脚本输出 `AC4 PASS errs=0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C4 段；`tests/test_entry_review.py`。

### AC5 — 规则三态与证据级别（C5）

- **测试方法**：执行 C5（`# ---- C5 规则三态与证据级别 ----` 段）：38 条 findings 顺序/字段/枚举/`required_evidence`/`needs`/evidence 关键词；L0 期望 27 unverifiable + 5 needs_human_judgment + 6 na（pass=0/fail=0/unknown=32/na=6）；L1 FAV 13 pass + 19 unknown + 6 na；L1 ADV 13 fail / pass=0；部分上下文；主观规则不自动 pass/fail；`grade=="无法判定"`；全盈利/全亏损临时交割单不倒推。
- **阈值**：`AC5 PASS`、退出码 0、`errs=0`。
- **期望输出/退出码**：脚本输出 `AC5 PASS errs=0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C5 段；`knowledge/rules/a-plus-rubric.json`。

### AC6 — 引用有效性（子集 + 回源）（C6）

- **测试方法**：执行 C6（`# ---- C6 引用有效性（子集 + 回源） ----` 段）：L0 与 L1 报告全部 citations 非空、四字段、为 rubric 该 rule 既有 citations 子集；结构校验（manifest 来源、非 missing、basename、locator/quote 非空、quote ≤120）；`$XINSHEN_CORPUS_DIR` 已导出且为目录时 `CitationValidator` 回源全部 `valid/ok` 并回归规则库 148 条引用；未导出时标注 `corpus=unset` 走结构 + 子集判定（另见 EXTRA-E3 独立复跑）。
- **阈值**：`AC6 PASS`；子集 100%；结构 0 违规；有 env 时回源 valid 100%（`checked=<n>/<n>`、`rules=148/148`）。
- **期望输出/退出码**：脚本输出 `AC6 PASS citations=<n> unique=<n> corpus=on checked=<n>/<n> rules=148/148`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C6 段；`EXTRA-E3`（无 env `corpus=unset`）；`src/premise_distill/citations.py`。

### AC7 — 报告 JSON / Markdown 契约与样例一致（C7）

- **测试方法**：执行 C7（`# ---- C7 报告 JSON / Markdown 契约与样例一致 ----` 段）：16 个顶层键、schema/type、summary 计数（6 trades、38 findings、r 5/1、fees 0.0、net_pnl 1750.0）；trades 与 `parse_ledger` 一致、SYN-0005 `r_multiple is None`；无 `2026-` 运行日期与本机路径；样例逐字节相等且 ≥40 行；首 20 行 5 关键词、8 个二级标题按序、38 rule_id、6 个 SYN 行、13 列表格与 `—` 渲染；模板 14 占位符、临时模板 `X {{info_level}} Y` → `X L0 Y`、未知占位符 `template_error`；禁用词正向 0 命中；CLI 输出 JSON/MD 与规范/样例字节一致。
- **阈值**：`AC7 PASS`、退出码 0、`errs=0`、`md_lines≥40`。
- **期望输出/退出码**：脚本输出 `AC7 PASS md_lines=<n> errs=0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C7 段；`examples/reports/entry-review-sample.md`；`templates/entry-review.md`；`EXTRA-E4`/`EXTRA-E5`。

### AC8 — 确定性与测试 / 回归（C8）

- **测试方法**：执行 C8（`# ---- C8 确定性与测试 / 回归 ----` 段）：两次 `review_entry` 规范 JSON 与 `render_markdown` 字节一致；`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider`（≥190 passed、0 skipped）；原有 11 个测试文件（≥157 passed）；`tests/test_ledger_*.py`（≥21 passed）与 `tests/test_entry_review.py`（≥12 passed）；hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）新测试（≥33 passed、0 skipped）；三个测试文件关键字覆盖；CLI 两次 `--out-json`/`--out-md` 字节一致。
- **阈值**：`AC8 PASS`、退出码 0、`total_passed ≥ 190`、`orig_passed ≥ 157`、`ledger ≥ 21`、`review ≥ 12`、0 skipped；独立补充 EXTRA-E1 预期 282 passed、0 skipped。
- **期望输出/退出码**：脚本输出 `AC8 PASS total_passed=<n> orig_passed=<n> ledger=<n> review=<n>`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C8 段；`EXTRA-E1`/`EXTRA-E2`；`docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md`。

### AC9 — 文档 / 合规扫描 / QA 与审校证据（C9）

- **测试方法**：执行 C9（`# ---- C9 文档 / 合规扫描 / QA 与审校证据 ----` 段）：`docs/usage/entry-review.md` 行数/6 标题/20 关键词；样例行数与关键词；公开交付物目录（`src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/reports/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/terminology.md`）本机路径/个人邮箱/凭据/`xsec_token`/禁用词扫描；新增文件体系隔离（`Keyshotvv`/`温温` 仅否定语境）；QA 证据（测试计划 ≥20 行含 `AC1`、测试报告 ≥20 行含「通过」与 `AC1`…`AC9`、原始日志目录非空）；领域审校与合规审校报告最终结论口径（≥20 行、最终结论段含「通过」、不含「不通过」、含 `驳回：0`、全文无「最终结论：不通过」、无非零 `驳回：N`；领域审校另含 `L0`/`L1`/`user_reported`/`unverifiable` 或 `无法验证`）；QA/审校证据与 14 个交付物在待提交集合。
- **阈值**：`AC9 PASS`、退出码 0、`violations=0`、`scanned=<n>`；QA/审校证据齐备且最终结论=通过/驳回 0；证据未落盘即 FAIL。
- **期望输出/退出码**：首跑预期 `AC9 FAIL`（QA 测试报告、原始日志目录与两份审校报告尚未落盘，属预期中间态）；终态复跑预期 `AC9 PASS scanned=<n> violations=0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C9 段；`docs/usage/entry-review.md`；`examples/reports/entry-review-sample.md`；`docs/reviews/ITER-20261229-05-ledger-entry-review-{domain,compliance}-review.md`；`docs/testing/ITER-20261229-05-ledger-entry-review-raw/`。

## 6. 独立补充验证项（EXTRA，不替代 C1–C9，仅交叉印证）

| 编号 | 命令 / 方法 | 预期 | 证据 |
|---|---|---|---|
| EXTRA-E1 | `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` | 退出 0；总 passed=282、skipped=0（≥190） | `EXTRA-first.log` / `EXTRA-final.log` |
| EXTRA-E2 | `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py` | 退出 0；0 skipped；passed ≥33 | 同上 |
| EXTRA-E3 | 无 `XINSHEN_CORPUS_DIR` 时独立执行 C6 段（从 `/tmp/iter5_req_qa.sh` 原样截取 `# ---- C6` 至 `# ---- C7` 之前，前置 `cd` 与 `RC=0`） | `AC6 PASS ... corpus=unset`，退出 0（结构 + 子集通过） | 同上 |
| EXTRA-E4 | 两次 `PYTHONPATH=src python3 -m premise_distill.review.entry_review --ledger evals/seed/synthetic_ledger.csv --out-json /tmp/qa5_*.json --out-md /tmp/qa5_*.md`，`cmp` + `sha256sum` 两次 JSON 与 MD | 两次 JSON 逐字节一致、两次 MD 逐字节一致、`cmp` 退出 0 | 同上 |
| EXTRA-E5 | `render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))` 写 `/tmp/qa5_render.md` 后与 `examples/reports/entry-review-sample.md` 做 `cmp` + `sha256sum` | 逐字节一致（`cmp` 退出 0，sha256 相等） | 同上 |
| EXTRA-E6 | `git status --porcelain` 抽查（无 `data/`、无真实交割单、无原始语料修改；仅新交付物 + QA/审校证据未跟踪）；`python3 -m pytest -q tests/test_repo_hygiene.py`；`git diff --stat`（已跟踪文件无改动） | 无 `data/`、无真实交割单、未修改既有文件；hygiene 测试退出 0 全 passed | 同上 |
| EXTRA-E7 | 独立统计交付物行数与 sha256；自检本计划/报告行数 ≥20、不含本机绝对路径/个人邮箱/禁用词正向使用 | 全部符合 | `EXTRA-*` 日志 |

## 7. 风险与假设

1. **审校并发时序**：两位审校与 QA 并发执行，首跑时 `docs/reviews/` 下 Iteration 5 报告尚未落盘，C9 必然 FAIL（预期中间态，非构建缺陷）；QA 轮询等待后做终态复跑，并在报告中如实区分首跑/终态。
2. **审校结论质量**：若审校给出「不通过 / 驳回 N」，C9 终态将 FAIL；QA 如实记录并等待 Leader 组织修复与复审，不代签、不修改审校文件；QA 只按 C9 机检口径核对文件存在、行数与结论行。
3. **语料根只读**：`XINSHEN_CORPUS_DIR` 仅被 C6 的 `CitationValidator` 只读用于回源校验规则库既有引用；QA 不写入语料根、不在公开产物中写本机绝对路径；无 env 与 hostile env 下 C6/C8 也必须通过。
4. **第三方依赖**：本迭代冻结零新依赖（XLSX 用标准库 `zipfile` + `xml.etree.ElementTree`）；若构建引入 `openpyxl`/`pandas`/`xlrd`，C1 直接 FAIL，QA 交构建修复后复测。
5. **数据口径**：所有数字（交易笔数、R/pnl/fees、summary 计数、findings 状态计数、引用条数、pytest 计数）以脚本实测与独立补充命令为准；三段产物（`parse_ledger`、报告 JSON、样例 MD）对同一指标不一致即不通过。
6. **不改产品**：QA 不修复任何缺陷；发现失败项记录命令原文、退出码与 ERR 行，交 Leader 派构建修复后全量复测。
7. **假设**：被测工作区为 Iteration 5 构建完成状态（14 个交付物齐备、无未完成占位）；执行期间构建/审校可能并发写文件，QA 在报告中记录每次执行的被测文件 mtime/哈希以便追溯。

## 8. 证据路径与留存

- 测试计划：`docs/testing/ITER-20261229-05-ledger-entry-review-test-plan.md`
- 测试报告：`docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md`（≥20 行，含「通过」与 `AC1`…`AC9`）
- 原始日志目录：`docs/testing/ITER-20261229-05-ledger-entry-review-raw/`
  - `C1-C9-first.log`：首跑整块（含提取脚本指纹、命令、完整 stdout/stderr、EXIT 码、C1–C9 段与 ERR 行）
  - `EXTRA-first.log`：首跑独立补充验证 E1–E7
  - `C1-C9-final.log`：终态整块复跑（审校报告与 QA 报告落盘后；含 EXIT 码）
  - `EXTRA-final.log`：终态独立补充验证 E1–E7
- 日志规范：原始命令输出原样保存，不裁剪、不改写、不伪造；日志与报告只写 `$XINSHEN_CORPUS_DIR` 占位，不含本机绝对路径、个人邮箱、凭据或语料原文。
