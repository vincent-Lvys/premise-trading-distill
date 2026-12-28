# ITER-20261229-05-ledger-entry-review 测试报告（Iteration 5）

- 迭代 ID：`ITER-20261229-05-ledger-entry-review`（交割单解析 + 进场分析核心闭环）
- 需求 ID：`REQ-20261229-05-ledger-entry-review`（**AC 已冻结 v1.0**；检查命令见 REQ §5.1；本报告不改 AC、不放宽阈值）
- 独立测试/QA：`qa-iter5`（非构建角色，未参与实现；只读检查，只写 `docs/testing/` 本迭代产物）
- 报告首版撰写：2026-12-29 04:31（UTC+8）；终态更新：2026-12-29 04:45（UTC+8，见 §9）
- 执行时间：首跑 2026-12-29 04:28:25–04:28:55（UTC+8，整块 C1–C9，日志 mtime 04:28:55）；独立补充首跑 04:29:19–04:30:16（UTC+8）；终态整块复跑 04:42:45–04:43:17（UTC+8，日志 mtime 04:43:17）；独立补充终态 04:43:24–04:43:44（UTC+8）
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），`iter/ITER-20261229-05-ledger-entry-review`
- 被测 HEAD：`793fd7e4cfa312cd934cb59f942fea8896f2d9d3`（main `793fd7e`；Iteration 5 交付物为当前工作区未提交改动，见 §7）
- 环境：WSL2 Linux bash；Python 3.12.3；pytest 9.2.0；语料根经 `$XINSHEN_CORPUS_DIR` 只读导出（日志/报告以 `$XINSHEN_CORPUS_DIR` 占位，不含本机绝对路径）；ledger/review 源码仅标准库 + `premise_distill`，零新依赖、无网络/LLM 模块
- 测试计划：`docs/testing/ITER-20261229-05-ledger-entry-review-test-plan.md`
- REQ §5.1 冻结脚本指纹：独立从 REQ 提取唯一 ```bash 块到 `/tmp/iter5_req_qa.sh`（Python 按围栏解析），**1172 行**、sha256 `cbe7ffbeaf247f3e0fc4ada9cb958f7a7499411ddfdd9c96fea3781d72b034dd`、含 `# ---- C1`…`# ---- C9` 九个标记、`bash -n` 通过、未修改内容、未使用 Leader 的 `/tmp/iter5_req.sh`
- 原始日志：
  - 首跑整块：`docs/testing/ITER-20261229-05-ledger-entry-review-raw/C1-C9-first.log`（26 行、1,485 字节；含脚本指纹、命令、完整 stdout/stderr、EXIT 码）
  - 首跑独立补充：`docs/testing/ITER-20261229-05-ledger-entry-review-raw/EXTRA-first.log`（186 行、12,561 字节；EXTRA-E1–E9）
  - 终态整块：`docs/testing/ITER-20261229-05-ledger-entry-review-raw/C1-C9-final.log`（整块复跑 21 行、1,341 字节；其后追加 `POSTWRITE-C9` / `POSTWRITE-C9-2` / `POSTWRITE-C9-3` 写后 C9-only 复检，见 §9；审校报告与 QA 报告落盘后整块复跑，`exit_code=0`）
  - 终态独立补充：`docs/testing/ITER-20261229-05-ledger-entry-review-raw/EXTRA-final.log`（188 行、12,800 字节；EXTRA-E1–E9）
  - 审校轮询记录：`docs/testing/ITER-20261229-05-ledger-entry-review-raw/reviews-poll.log`（7 行、1,063 字节；审校落盘/复审时间线与 C9 机检口径摘要）
- 执行前状态：`git status --porcelain` 13 项未跟踪（Iteration 5 交付物：`docs/iterations/`、`docs/requirements/REQ-20261229-05-…`、`docs/usage/`、`examples/`、`src/premise_distill/ledger/`、`src/premise_distill/review/`、`templates/`、4 个 synthetic `ledger_*` 夹具、3 个测试文件）；`git diff --stat` 与 `git diff --cached --stat` 均为空（未修改任何已跟踪文件）；待提交文件集合 171 个（未含 QA/审校产物）
- 首跑时 `docs/reviews/` 下无 Iteration 5 审校文件（两位审校并发进行中）
- 首跑被测文件指纹见 `EXTRA-first.log` EXTRA-E7（ledger 9 个 py 文件 / review 2 个 py 文件；`entry_review.py` 1,146 行；`ledger/parse.py` 682 行；`templates/entry-review.md` 42 行；样例 160 行 sha256 `b78d57bd…`；usage 162 行）；终态被测文件指纹见 `EXTRA-final.log` EXTRA-E7（领域审校初审 B-1/N-1 修复后：`ledger/match.py` 352 行 sha256 `1562b60e…`、`tests/test_ledger_parse.py` 1,450 行 sha256 `6b5b8099…`、`docs/usage/entry-review.md` 162 行 sha256 `59120ce3…`；其余交付物与首跑一致）
- **首跑结论：AC1–AC8 通过（8/8），AC9 FAIL（预期 pending：QA 测试报告与两份审校报告尚未落盘；公开交付物合规扫描 0 违规，6 条 ERR 全为证据文件待落盘/待提交）。**
- **终态结论：AC1–AC9 全部通过（9/9，终态整块 `C1-C9-final.log` `exit_code=0`、无 `ERR` 行）。** 领域审校初审「不通过 / 驳回：1（B-1）」→ `build-ledger-iter5` 修复 B-1/N-1（04:38）→ 领域审校复审「通过 / 驳回：0」（04:42:15）与合规审校复审维持「通过 / 驳回：0」（04:40:58）落盘后整块复跑；详见 §9。

## 1. 执行摘要

1. QA 先写测试计划，再从 REQ §5.1 独立提取唯一 ```bash 块到 `/tmp/iter5_req_qa.sh`：1172 行，sha256 `cbe7ffbeaf247f3e0fc4ada9cb958f7a7499411ddfdd9c96fea3781d72b034dd`，含 `# ---- C1` … `# ---- C9` 九个标记，`bash -n` 通过；未修改内容。
2. 首跑整块执行（`C1-C9-first.log` L10–L18，`exit_code=1`）：`AC1 PASS files=11 pending=173`、`AC2 PASS seed_trades=6 errs=0`、`AC3 PASS xlsx_csv_equal=yes errs=0`、`AC4 PASS errs=0`、`AC5 PASS errs=0`、`AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`、`AC7 PASS md_lines=160 errs=0`、`AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`；`AC9 FAIL scanned=78 violations=6`。
3. 首跑 `AC9` 6 条 ERR（`C1-C9-first.log` L19–L24）全部为证据文件尚未落盘/尚未进入待提交集合的预期中间态：`ERR QA 测试报告缺失或 < 20 行`、`ERR 领域审校报告 缺失或 < 20 行`、`ERR 合规审校报告 缺失或 < 20 行`、`ERR docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md 未在待提交文件集合`、`ERR docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md 未在待提交文件集合`、`ERR docs/reviews/ITER-20261229-05-ledger-entry-review-compliance-review.md 未在待提交文件集合`；公开交付物合规扫描（`scanned=78` 文件）与新增文件体系隔离本身 0 违规。QA 如实记录，不伪造 AC9 PASS。
4. 独立补充（首跑，`EXTRA-first.log`）：
   - `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → **282 passed, 1 warning in 11.56s**，exit 0、skipped=0（阈值 ≥190；预期 282 passed、0 skipped 吻合）；
   - `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py` → **125 passed**，exit 0、0 skipped（≥33）；
   - 无 `XINSHEN_CORPUS_DIR` 时 C6 段独立复跑 → `AC6 PASS citations=152 unique=70 corpus=unset unset`，exit 0（结构 + 子集通过）；
   - 两次 review CLI 输出 `cmp` 均 exit 0，JSON sha256 `3eaecbdb…` 两次一致、MD sha256 `b78d57bd…` 两次一致；`render_markdown(review_entry(seed))` 与 `examples/reports/entry-review-sample.md` `cmp` exit 0、sha256 均 `b78d57bd9d2f34168b9e0dd5d81e70929f0c90c2e05cd149d80c93485184d0f8`（17,976 字节、160 行）；
   - `git status --porcelain` 无 `data/`、无真实交割单、无已跟踪文件修改；`tests/test_repo_hygiene.py` → 4 passed，exit 0；
   - 逐文件新测试计数：`test_ledger_parse.py` 67 passed、`test_ledger_xlsx.py` 13 passed、`test_entry_review.py` 45 passed（均 exit 0）；原有 11 个测试文件 157 passed（C8 输出）。
5. 首跑期间未修改任何实现/模板/样例/测试/需求/审校文件，未写入 `$XINSHEN_CORPUS_DIR`，未执行任何 Git 写操作；QA 产物仅写入 `docs/testing/`。
6. 审校时序：合规审校 04:30:55 落盘（137 行，最终结论：通过、驳回：0）；领域审校 04:37:58 初次落盘（178 行，**初审最终结论：不通过、驳回：1**，阻塞 B-1：等量反向 OPEN `q == Q` 反手实现与 REQ §4.1.5 冻结口径相反；非阻塞 N-1）；QA 未在初审状态做终态复跑、未修改任何实现，记录于 `reviews-poll.log` 并通知 Leader。
7. 修复与复审：`build-ledger-iter5` 于 04:38:42–04:38:53 修订 `docs/usage/entry-review.md`、`src/premise_distill/ledger/match.py`（351→352 行）、`tests/test_ledger_parse.py`（1,427→1,450 行）；合规审校 04:40:58 复审更新（153 行、25,535 字节，维持通过、驳回：0）；领域审校 04:42:15 复审更新（198 行、35,551 字节，最终结论：通过、驳回：0、阻塞项：0，B-1 关闭、N-1 已处理）。
8. 终态整块复跑（`C1-C9-final.log` L11–L19，`exit_code=0`，无 `ERR` 行）：`AC1 PASS files=11 pending=179`、`AC2 PASS seed_trades=6 errs=0`、`AC3 PASS xlsx_csv_equal=yes errs=0`、`AC4 PASS errs=0`、`AC5 PASS errs=0`、`AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`、`AC7 PASS md_lines=160 errs=0`、`AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`、`AC9 PASS scanned=78 violations=0`。AC1–AC8 的计数与首跑完全一致（仅 AC1 `pending` 173→179 因 QA/审校产物落盘，AC9 6→0 违规）。
9. 终态独立补充（`EXTRA-final.log`）：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → **282 passed, 1 warning in 11.47s**、exit 0、0 skipped；hostile env 新测试 → **125 passed, 1 warning in 2.77s**、exit 0、0 skipped；无 env C6 → `AC6 PASS citations=152 unique=70 corpus=unset unset`、exit 0；两次 CLI JSON/MD `cmp` 均 exit 0（sha256 分别 `3eaecbdb…` / `b78d57bd…`）；`render_markdown(review_entry(seed))` 与样例 `cmp` exit 0（sha256 均 `b78d57bd…`，17,976 字节、160 行）；`git status --porcelain` 无 `data/`、无已跟踪文件改动；`test_repo_hygiene` 4 passed；逐文件新测试 67/13/45 passed。
10. 终态期间 QA 未修改任何实现/模板/样例/测试/需求/审校文件，未写入 `$XINSHEN_CORPUS_DIR`，未执行任何 Git 写操作；QA 仅更新 `docs/testing/` 本报告与原始日志。终态复跑细节见 §9。

## 2. 逐条 AC 结论总表

| AC | 首跑结论 | 终态结论 | 关键计数 / 退出码（首跑） | 证据（行号） |
|---|---|---|---|---|
| AC1 交付物 / API / CLI / 依赖 / 路径卫生 | **通过** | **通过** | C1 exit 0 `AC1 PASS files=11 pending=173`；14 交付物齐备；ledger 9 py + review 2 py 仅标准库 + `premise_distill`；两 CLI `--help` 关键字齐全；API 导入通过；`pyproject.toml`/`ci.yml` 无第三方；待提交路径 0 违规 | `C1-C9-first.log` L10；`EXTRA-first.log` EXTRA-E7 |
| AC2 交割单解析（CSV / 种子回归 / 配对与错误处理） | **通过** | **通过** | C2 exit 0 `AC2 PASS seed_trades=6 errs=0`；种子 6 笔逐字段一致；探针（部分出场、FIFO、多 entry 多 exit、显式/隐式反手、去重、R/对账、15 错误码、中英文别名、占位夹具、新夹具）全过；CLI 正常/坏文件行为符合 | `C1-C9-first.log` L11；`EXTRA-first.log` EXTRA-E9 |
| AC3 XLSX（标准库）与 CSV 等价 | **通过** | **通过** | C3 exit 0 `AC3 PASS xlsx_csv_equal=yes errs=0`；`ledger_fill_level.xlsx` ≡ CSV（除 `source_format`）；`sharedStrings` + 日期序列 → 2030-04-01T14:00:00Z / 14:30:00Z、pnl=400.0、R=2.0；`inlineStr` 探针通过；多表 → `unsupported_xlsx`；坏 ZIP → `bad_xlsx` | `C1-C9-first.log` L12 |
| AC4 信息级别判定（L0/L1）与边界 | **通过** | **通过** | C4 exit 0 `AC4 PASS errs=0`；L0 字段与 9 项 unverifiable（含 HTF/DOL/清扫/位移/IFVG/CISD/SMT/PDA/盘前/滑点）；三形式输入等价；L1 单键/`notes` 判定与 17 键回显；7 组非法上下文 `bad_context`；CLI L1 与坏 context 行为符合 | `C1-C9-first.log` L13 |
| AC5 规则三态与证据级别 | **通过** | **通过** | C5 exit 0 `AC5 PASS errs=0`；38 findings 顺序/字段/枚举/required_evidence/needs/关键词全符；L0 = 32 unknown（27 unverifiable + 5 needs_human_judgment）+ 6 na、pass=0/fail=0；FAV 13 pass；ADV 13 fail；部分上下文缺证 unknown；主观不自动 pass/fail；grade 恒「无法判定」；全盈利/全亏损不倒推 | `C1-C9-first.log` L14；`EXTRA-first.log` EXTRA-E9 |
| AC6 引用有效性（子集 + 回源） | **通过** | **通过** | C6 exit 0 `AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`；L0+L1 共 152 条引用 / 70 条唯一，全部为 rubric 既有 citations 子集；回源 70/70 valid/ok；规则库回归 148/148；无 env 时 `corpus=unset` 仍 PASS | `C1-C9-first.log` L15；`EXTRA-first.log` EXTRA-E3 |
| AC7 报告 JSON / Markdown 契约与样例一致 | **通过** | **通过** | C7 exit 0 `AC7 PASS md_lines=160 errs=0`；16 顶层键；summary 6/38/0/0/32/6、r 5/1、fees 0.0、net_pnl 1750.0；SYN-0005 `r_multiple is None`；样例逐字节一致 160 行；首 20 行 5 关键词；8 二级标题；38 rule_id；13 列表格与 `—`；模板 14 占位符；未知占位符 `template_error`；禁用词正向 0；CLI 输出一致 | `C1-C9-first.log` L16；`EXTRA-first.log` EXTRA-E4/E5 |
| AC8 确定性与测试 / 回归 | **通过** | **通过** | C8 exit 0 `AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`；两次 review/render 与两次 CLI 输出字节一致；pytest 282 passed（≥190）、0 skipped；原有 157 passed（≥157）；ledger 80（≥21）；review 45（≥12）；hostile env 通过；关键字覆盖通过；补充实测 282 passed/0 skipped、hostile 125 passed/0 skipped | `C1-C9-first.log` L17；`EXTRA-first.log` E1/E2/E4/E8 |
| AC9 文档 / 合规扫描 / QA 与审校证据 | **不通过（首跑预期 pending）** | **通过（终态复跑）** | 首跑 C9 exit 1 `AC9 FAIL scanned=78 violations=6`（6 条 ERR 全为 QA 报告/两份审校报告未落盘与未进待提交集合，非构建缺陷）；终态 C9 exit 0 `AC9 PASS scanned=78 violations=0`；usage 162 行 6 标题 20 关键词通过；样例 160 行关键词通过；公开交付物扫描 0 违规；新增文件体系隔离 0 违规；领域审校复审 198 行（通过/驳回：0）、合规审校复审 153 行（通过/驳回：0）；QA 报告与 raw 目录非空；证据与 14 交付物均在待提交集合 | `C1-C9-first.log` L18–L24；`C1-C9-final.log` L19 |

## 3. 逐条 AC 详细结果（首跑）

> 终态复跑（`C1-C9-final.log`）中 AC1–AC8 全部 `PASS` 且计数与首跑完全一致（仅 AC1 `pending` 173→179 因 QA/审校产物落盘）；AC9 转为 `PASS scanned=78 violations=0`、无 `ERR` 行。终态逐项细节见 §9。

### AC1 — 交付物 / API / CLI / 依赖 / 路径卫生：**通过**

- 首跑 C1 执行（`C1-C9-first.log` L10，exit 0）：stdout `AC1 PASS files=11 pending=173`，无 `ERR` 行。
- 子项核对：
  - ① 14 个交付物文件齐备：`src/premise_distill/ledger/__init__.py`（22 行）、`__main__.py`（69 行）、`src/premise_distill/review/__init__.py`（22 行）、`entry_review.py`（1,146 行）、`templates/entry-review.md`（42 行）、`tests/fixtures/synthetic/ledger_fill_level.csv`（15 行）、`ledger_fill_level.xlsx`（8,180 字节）、`ledger_aliases.csv`（5 行）、`ledger_bad_missing_column.csv`（2 行）、`tests/test_ledger_parse.py`（1,427 行）、`tests/test_ledger_xlsx.py`（653 行）、`tests/test_entry_review.py`（771 行）、`docs/usage/entry-review.md`（162 行）、`examples/reports/entry-review-sample.md`（160 行）；ledger 包另有 `aliases.py`（215）、`constants.py`（74）、`errors.py`（29）、`match.py`（351）、`parse.py`（682）、`util.py`（24）、`xlsx.py`（378），合计 9 个 py 文件；review 2 个 py 文件（`files=11`）（C1 无 ERR；EXTRA-E7 指纹）。
  - ② AST 依赖检查：ledger/review 全部 11 个 py 文件仅标准库 + `premise_distill`；无 `socket`/`urllib`/`http`/`requests`/`httpx`/`openai`/`anthropic`/`openpyxl`/`pandas`/`xlrd`/`numpy` 等（C1 无 ERR）。
  - ③ `python3 -m premise_distill.ledger --help` 含 `--ledger`/`--out`/`--format` 且退出 0；`python3 -m premise_distill.review.entry_review --help` 含 `--ledger`/`--context`/`--format`/`--out-json`/`--out-md` 且退出 0（C1 无 ERR）。
  - ④ `from premise_distill.ledger import parse_ledger, load_trades, LedgerError`、`from premise_distill.review import review_entry, render_markdown, ReviewError` 与 `premise_distill.review.entry_review` 模块同名导入均可（C1 无 ERR）。
  - ⑤ `pyproject.toml` 无 `openpyxl`/`pandas`/`xlrd`，`dependencies = []`、`dev = ["pytest>=8", "PyYAML>=6.0"]`；`.github/workflows/ci.yml` 无 `openpyxl`/`pandas`/`xlrd`，仍为 `python -m pip install pytest PyYAML`（C1 无 ERR；QA 直接读取确认）。
  - ⑥ 待提交文件集合 `git ls-files --cached --others --exclude-standard`（首跑 173 个，含 QA 测试计划与原始日志；11 个 ledger/review py 文件 + 14 交付物均在），禁用路径模式（`data/`、`private/`、`*.sqlite/.db`、媒体、`transcripts*/corpus/cleaned/raw`、含 `token` 片段、含 `@`）0 违规；文件名匹配 `(^|/)(trades?|ledger|交割单)[^/]*$` 的仅位于 `tests/fixtures/synthetic/`（C1 无 ERR）。
- 证据：`C1-C9-first.log` L10；`EXTRA-first.log` EXTRA-E6/E7。

### AC2 — 交割单解析（CSV / 种子回归 / 配对与错误处理）：**通过**

- 首跑 C2 执行（`C1-C9-first.log` L11，exit 0）：stdout `AC2 PASS seed_trades=6 errs=0`，无 `ERR` 行。
- 子项核对：
  - ① 种子 `evals/seed/synthetic_ledger.csv`：`schema_version="1.0"`、`source_format="csv"`、`mode="trade"`、`rows_total=rows_kept=6`、`duplicates_removed=0`；6 笔逐字段与 REQ 期望一致（SYN-0001 400.0/2.0、SYN-0002 -200.0/-1.0、SYN-0003 1200.0/3.0、SYN-0004 0.0/0.0、SYN-0005 300.0/null 且 stop null、SYN-0006 50.0/2.5；fees=0.0、flags=[]、fills 2 条）；`load_trades` 相等；两次解析一致（C2 无 ERR；EXTRA-E9 独立探针同值）。
  - ② 临时探针：部分出场（entry 21000/stop 20995、exit 21010/21020、fee 2+1+1）→ 1 trade：`entry_price=21000.0`、`exit_price=21015.0`、q=2、fees=4.0、pnl=596.0、R=3.0、3 fills；FIFO 部分平仓（ES 5000/5010，平 1 手 5020）→ `trades=[]`、`open_positions` 1 项 `entry_price=5010.0`、q=1、`realized_pnl_usd=1000.0`；多 entry 多 exit 全平（5000/5010 → 5020/5030，stop 4995）→ 1 trade：`entry_price=5005.0`、`exit_price=5025.0`、pnl=2000.0、R=2.0、4 fills；显式反手（同秒 CLOSE 行排在 OPEN 行之后仍先平后开）→ 2 笔 trade（LONG 400.0、SHORT 400.0，第二笔 entry_time=第一笔 exit_time=同秒）；隐式反手（LONG 1 手持仓时反向 OPEN SHORT 2 手）→ 2 笔各 400.0，第二笔 stop=21030（C2 无 ERR）。
  - ③ 去重：同 fill_id 重复行 → `rows_total=3, rows_kept=2, duplicates_removed=1`、1 trade pnl=400.0；trade 级同 trade_id 完全重复行 → `(2,1,1)`、1 笔；同 fill_id 不同内容 → `duplicate_conflict`（C2 无 ERR）。
  - ④ R 与对账：缺止损 + 记录 R=2.0 → `r_multiple=null` 且 flag 含 `r_unverifiable`、pnl=400.0；记录 R=5.0/pnl=999 而计算 2.0/400.0 → 输出 2.0/400.0 且 flags=`{r_mismatch, pnl_mismatch}`；stop==entry → `r_multiple=null` 且含 `stop_invalid`（C2 无 ERR）。
  - ⑤ 错误码探针：`empty_file`（空文件与仅表头）、`missing_required_column`（`ledger_bad_missing_column.csv`）、`bad_number`、`bad_timestamp`（坏时间与 exit<entry）、`bad_side`、`bad_action`、`bad_quantity`（0 与 1.5）、`unsupported_symbol`（EURUSD）、`missing_value`、`duplicate_column`、`unmatched_exit`、`over_close`、`unsupported_format`（`.txt` 与非法 fmt）、`bad_encoding`（非 UTF-8 字节）全部符合（C2 无 ERR）。
  - ⑥ 中文别名探针（`交易编号,合约,方向,开仓时间,开仓价,平仓时间,平仓价,数量,止损价,手续费,盈亏,R,备注`，2 行 多/空）→ 2 笔（LONG ES pnl=397.9/R=2.0；SHORT NQ pnl=200.0/R=1.0，flags 空）；英文别名探针（`open_time/qty/stop_loss/commission/pnl/r/buy`）→ 1 笔 pnl=98.5、R=2.5、LONG；既有 `tests/fixtures/synthetic/synthetic-ledger.csv` → 4 笔，fees 2.1/2.1/4.2/2.1、pnl 242.9/222.9/-229.2/-452.1、r 全 null（C2 无 ERR；EXTRA-E9 同值）。
  - ⑦ 新夹具：`ledger_fill_level.csv` → `rows_total=14 rows_kept=13 duplicates_removed=1`、trades=5、其中 AUTO-000001 fills=3/pnl=596.0/R=3.0、AUTO-000002 fills=4/pnl=1998.0/R=2.0、AUTO-000005 r=null、均 fees>0 除缺止损单、AUTO-000003/004 为同标的同秒异向反手对、日期均 2030、flags 合法；`ledger_aliases.csv` → mode=trade、trades=4（A-1 397.9/R2.0、A-2 200.0/R1.0、A-3 79.0/R2.0、A-4 495.8/R1.0）（C2 无 ERR；EXTRA-E9 独立探针）。
  - ⑧ ledgers CLI：`--ledger evals/seed/synthetic_ledger.csv --out <tmp>` 退出 0、stdout 含 `trades=6`、`--out` JSON 与 `parse_ledger` 相等；坏夹具 `ledger_bad_missing_column.csv` 退出 2 且 stderr 含 `ERROR:` 与 `missing_required_column`（C2 无 ERR）。
- 证据：`C1-C9-first.log` L11；`EXTRA-first.log` EXTRA-E9。

### AC3 — XLSX（标准库）与 CSV 等价：**通过**

- 首跑 C3 执行（`C1-C9-first.log` L12，exit 0）：stdout `AC3 PASS xlsx_csv_equal=yes errs=0`，无 `ERR` 行。
- 子项核对：
  - ① `parse_ledger("tests/fixtures/synthetic/ledger_fill_level.xlsx")`：`source_format="xlsx"`，除 `source_format` 外与 `parse_ledger("tests/fixtures/synthetic/ledger_fill_level.csv")`（`source_format="csv"`）完全相等（C3 无 ERR）。
  - ② 临时最小 XLSX（`zipfile` 构造，含 `[Content_Types].xml`、`_rels/.rels`、`xl/workbook.xml`、`xl/_rels/workbook.xml.rels`、`xl/styles.xml`）：`sharedStrings` + 数值 + 日期样式序列（1900 系统、`cellXfs numFmtId=14`）→ 1 trade，`entry_time="2030-04-01T14:00:00Z"`、`exit_time="2030-04-01T14:30:00Z"`、`pnl_usd=400.0`、`r_multiple=2.0`；`inlineStr` 探针 → 1 trade `pnl_usd=400.0`（C3 无 ERR）。
  - ③ 2 个工作表 → `unsupported_xlsx`；损坏 ZIP 字节 → `bad_xlsx`（C3 无 ERR）。
  - ④ 不依赖第三方：C1 AST 检查 0 非标准库导入；`pyproject.toml`/`ci.yml` 无 `openpyxl`/`pandas`/`xlrd`（C1/C3 无 ERR）。
- 证据：`C1-C9-first.log` L12；`EXTRA-first.log` EXTRA-E7（`ledger_fill_level.xlsx` 8,180 字节、`sha256 0e406ac4…`）。

### AC4 — 信息级别判定（L0/L1）与边界：**通过**

- 首跑 C4 执行（`C1-C9-first.log` L13，exit 0）：stdout `AC4 PASS errs=0`，无 `ERR` 行。
- 子项核对：
  - ① `review_entry("evals/seed/synthetic_ledger.csv")`：`info_level="L0"`、`market_data_read=false`、`market_data_notice` 含「未读取行情」、`disclaimer` 含「仅供学习研究」「不构成投资建议」、`context=null`、`context_assessment=null`、`info_level_notice` 含 `L0` 与「未读取行情」；`unverifiable` 恰 9 项、`context_provided` 全 false、合并文本含 `HTF`/`DOL`/`清扫`/`位移`/`IFVG`/`CISD`/`SMT`/`PDA`/`盘前`/`滑点`（C4 无 ERR）。
  - ② `context={}`、`context={"htf_bias": null, "notes": null}` 均为 L0 且与无 context 等价；`review_entry(parse_ledger(seed))`、`review_entry(parse_ledger(seed)["trades"])` 与 `review_entry(seed)` 报告 JSON 相等（C4 无 ERR）。
  - ③ `context={"htf_bias": "bullish"}` → `info_level="L1"`、`context.htf_bias="bullish"` 且 17 键齐全、`context_assessment.user_reported=true`/`verified=false`、`provided_fields=["htf_bias"]`、`info_level_notice` 含 `L1`/「用户自报」/「未验证」；9 项 `unverifiable` 中仅 `context_fields` 含 `htf_bias` 的一项 `context_provided=true`、其余 8 项 false；`context={"notes": "用户自报说明"}` 也判 L1（C4 无 ERR）。
  - ④ 非法上下文 7 组：`{"ohlcv": []}`、`{"info_level": "L2"}`、`{"htf_bias": "up"}`、`{"liquidity_sweep": "yes"}`、`{"notes": 123}`、`{"notes": "<501 字符>"}`、非 dict `"L2"` → 均抛 `ReviewError` 且 `code="bad_context"`（C4 无 ERR）。
  - ⑤ CLI：`--context <tmp json>`（对象 `{"htf_bias":"bullish"}`）→ 退出 0、`--out-json` 中 `info_level="L1"`、`--out-md` 含 `L1`；`--context` 为 JSON 数组 `[1,2]` 或坏 JSON `{not json` → 退出 2、stderr 含 `ERROR:` 与 `bad_context`（C4 无 ERR）。
- 证据：`C1-C9-first.log` L13。

### AC5 — 规则三态与证据级别：**通过**

- 首跑 C5 执行（`C1-C9-first.log` L14，exit 0）：stdout `AC5 PASS errs=0`，无 `ERR` 行。
- 子项核对：
  - ① 报告 `findings` 恰 38 条、rule_id 顺序与 `knowledge/rules/a-plus-rubric.json` 完全一致；每条含 `rule_id/category/rule_strength/decision_eligible/status/evidence/evidence_level/citations/required_evidence/needs`；`status` ∈ {pass,fail,unknown,na}；`evidence_level` ∈ 6 枚举；`required_evidence` 与 rubric 逐字一致；`status=="unknown"` 时 `needs` 非空、其余为 null；evidence 关键词规则（user_reported→「用户自报」；needs_human_judgment→「人工判断」；not_applicable→「不适用」/「不用于判定」；unverifiable→「无法验证」/「未读取行情」/「交割单」/「无法」）；citations 非空；主观规则不出现 pass/fail（C5 无 ERR）。
  - ② L0：AF-1..5、AF-7、LQ-1..7、TIER-A+/A-/B、IFVG-1..5、CISD-1..5、RISK-1..6 全 `status="unknown"`，其中 5 条主观 `needs_human_judgment`、27 条 `unverifiable`；AF-6 与 REVIEW-1..5 为 `na/not_applicable`；`summary`：pass=0、fail=0、unknown=32、na=6，`by_evidence_level` 合计 38（EXTRA-E9 独立探针：`{recorded:0, computed:0, user_reported:0, unverifiable:27, not_applicable:6, needs_human_judgment:5}`）（C5 无 ERR）。
  - ③ L1 FAV：13 条 pass（AF-1..5、LQ-3..7、RISK-1..3，`user_reported`）、14 条 `unknown/unverifiable`、5 条 `unknown/needs_human_judgment`、6 条 `na/not_applicable`（pass=13、fail=0、unknown=19、na=6）；L1 ADV：13 条 fail（同上 13 条，`user_reported`）、pass=0（C5 无 ERR）。
  - ④ 部分上下文 `{"htf_bias":"bullish"}`：AF-1 pass、LQ-5 pass；AF-2/AF-3/AF-4/AF-5/RISK-1/RISK-2/LQ-3/LQ-4/LQ-6/LQ-7 仍 `unknown`（缺证据不默认 pass）（C5 无 ERR）。
  - ⑤ 主观规则（`rule_strength=="主观"`）在 L0/L1 均无 pass/fail（C5 无 ERR）。
  - ⑥ `grade=="无法判定"` 在 L0/L1 均成立，不出现 A+ 档位（C5 无 ERR）。
  - ⑦ 不倒推：全盈利与全亏损临时交割单的 L0 `(rule_id,status,evidence_level)` 完全相同且与种子一致；ADV 上下文用于全盈利单仍 13 条 fail；FAV 上下文用于全亏损单仍 13 条 pass；两份 L1 报告 `grade` 恒「无法判定」（C5 无 ERR）。
- 证据：`C1-C9-first.log` L14；`EXTRA-first.log` EXTRA-E9。

### AC6 — 引用有效性（子集 + 回源）：**通过**

- 首跑 C6 执行（`C1-C9-first.log` L15，exit 0）：stdout `AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`，无 `ERR` 行。
- 子项核对：
  - ① L0 与 L1（`htf_bias=bullish, dol=external, dol_space=enough, liquidity_sweep=true`）两份报告共 152 条 citation、70 条唯一四字段对象；每条均完全等于 rubric 中该 `rule_id` 的某条既有 citation（子集关系；无新增/改写）（C6 无 ERR）。
  - ② 结构：`source_id` ∈ manifest `sources` 且 ∉ `missing`；`file` == manifest `path` 的 basename；`locator` 非空；`quote` 非空且 ≤120 字符（C6 无 ERR）。
  - ③ `$XINSHEN_CORPUS_DIR` 已导出且为目录：`CitationValidator(manifest, corpus).validate(c)` 对 70 条唯一引用全部 `valid/ok`（70/70）；规则库既有 148 条引用回归 `148/148 valid/ok`（C6 无 ERR）。
  - ④ 无 `XINSHEN_CORPUS_DIR` 时：`EXTRA-E3` 独立复跑 C6 段 → `AC6 PASS citations=152 unique=70 corpus=unset unset`，exit 0（结构 + 子集通过，回源按 REQ 跳过并标注 `corpus=unset`）。
- 证据：`C1-C9-first.log` L15；`EXTRA-first.log` EXTRA-E3。

### AC7 — 报告 JSON / Markdown 契约与样例一致：**通过**

- 首跑 C7 执行（`C1-C9-first.log` L16，exit 0）：stdout `AC7 PASS md_lines=160 errs=0`，无 `ERR` 行。
- 子项核对：
  - ① 顶层 16 键齐全：`schema_version="1.0"`、`report_type="entry-review"`、`info_level`、`info_level_notice`、`market_data_read`、`market_data_notice`、`disclaimer`、`grade`、`grade_reason`、`unverifiable`、`findings`、`trades`、`open_positions`、`summary`、`context`、`context_assessment`；`summary` 键齐全且 `trades=6`、`findings=38`、`pass+fail+unknown+na=0+0+32+6=38`、`r_defined=5`、`r_undefined=1`、`fees_usd=0.0`、`net_pnl_usd=1750.0`、`by_evidence_level` 合计 38（C7 无 ERR；EXTRA-E9 同值）。
  - ② `trades` 6 笔与 `parse_ledger` 一致；SYN-0001 2.0/400.0、SYN-0002 -1.0/-200.0、SYN-0003 3.0/1200.0、SYN-0004 0.0/0.0、SYN-0005 `r_multiple is None`/300.0、SYN-0006 2.5/50.0；JSON/MD 不含 `2026-` 运行日期与本机路径（C7 无 ERR）。
  - ③ `render_markdown(review_entry(seed))` 与 `examples/reports/entry-review-sample.md` 逐字节相等（`cmp` exit 0；sha256 均 `b78d57bd9d2f34168b9e0dd5d81e70929f0c90c2e05cd149d80c93485184d0f8`）；样例 160 行（≥40）（C7 无 ERR；EXTRA-E5）。
  - ④ 渲染首 20 行含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证项`；8 个二级标题按序（`## 无法验证项`、`## 摘要`、`## 交易摘要`、`## 规则三态核对表`、`## 需补充证据`、`## 下次检查表`、`## 用户上下文（L1）`、`## 免责声明`）；含 38 个 rule_id 与 SYN-0001…SYN-0006；交易摘要表 13 列 `|` 行：SYN-0001 `400.00`/`2.0000`、SYN-0002 `-200.00`/`-1.0000`、SYN-0003 `1200.00`/`3.0000`、SYN-0004 `0.00`/`0.0000`、SYN-0006 `50.00`/`2.5000`、SYN-0005 `stop_price` 与 `r_multiple` 两列均 `—`（C7 无 ERR）。
  - ⑤ 模板 14 占位符齐全；临时模板 `X {{info_level}} Y` 渲染为 `X L0 Y\n`；未知占位符 `{{nope_xyz}}` 抛 `ReviewError(code="template_error")`（C7 无 ERR）。
  - ⑥ 渲染文本与 JSON 禁用词正向命中 0（C7 无 ERR）。
  - ⑦ CLI `--ledger evals/seed/synthetic_ledger.csv --out-json <tmp> --out-md <tmp>` 退出 0、stdout 含 `info_level=L0` 与 `grade=无法判定`、JSON 字节等于规范 JSON、MD 字节等于样例（C7 无 ERR；EXTRA-E4 两次运行两次一致）。
- 证据：`C1-C9-first.log` L16；`EXTRA-first.log` EXTRA-E4/E5。

### AC8 — 确定性与测试 / 回归：**通过**

- 首跑 C8 执行（`C1-C9-first.log` L17，exit 0）：stdout `AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`，无 `ERR` 行。
- 子项核对：
  - ① 两次 `review_entry(seed)` 规范 JSON 一致、两次 `render_markdown` 一致；两次 CLI `--out-json`/`--out-md` 字节一致（C8 无 ERR；EXTRA-E4 `cmp` exit 0）。
  - ② `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed=282（≥190）、skipped=0（C8 无 ERR；EXTRA-E1 独立复跑 `282 passed, 1 warning in 11.56s`，exit 0）。
  - ③ 原有 11 个测试文件合计 passed=157（≥157）、退出 0、skipped=0（C8 无 ERR）。
  - ④ `tests/test_ledger_*.py` 2 个文件（`test_ledger_parse.py`、`test_ledger_xlsx.py`）合计 passed=80（≥21；拆分 67 + 13，EXTRA-E8）；`tests/test_entry_review.py` passed=45（≥12）；各自退出 0、skipped=0。
  - ⑤ hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）新测试退出 0、passed=125（≥33）、skipped=0（C8 无 ERR；EXTRA-E2 独立复跑 `125 passed`、exit 0）。
  - ⑥ 关键字覆盖：`test_ledger_parse.py` 含 `parse_ledger`/`load_trades`/`LedgerError`/`r_multiple`/`部分出场`/`反手`/`FIFO`/`去重`/`费用`/`别名`；`test_ledger_xlsx.py` 含 `parse_ledger`/`xlsx`/`sharedStrings`/`inlineStr`/日期或 date；`test_entry_review.py` 含 `review_entry`/`render_markdown`/`ReviewError`/`info_level`/`evidence_level`/`unknown`/`citations`/`无法判定`/`user_reported`/确定性或 determinis（C8 无 ERR）。
- 证据：`C1-C9-first.log` L17；`EXTRA-first.log` EXTRA-E1/E2/E4/E8。

### AC9 — 文档 / 合规扫描 / QA 与审校证据：**首跑不通过（预期 pending；终态见 §9）**

- 首跑 C9 执行（`C1-C9-first.log` L18–L24，exit 1）：stdout `AC9 FAIL scanned=78 violations=6`，6 条 ERR 均为证据文件尚未落盘的预期中间态（见 §1 第 3 条），非构建缺陷、非合规违规。
- 子项核对（首跑）：
  - ① `docs/usage/entry-review.md` 162 行（≥40）、6 个二级标题 `## 用法`/`## 输入格式`/`## 列名别名表`/`## 信息级别与边界`/`## 限制`/`## 复现命令` 齐全、20 个必需关键词全部出现（C9 无 ERR）。
  - ② `examples/reports/entry-review-sample.md` 160 行（≥40），含 `不构成投资建议`、`未读取行情`、`信息级别`、`L0`、`无法判定`、`无法验证`、`SYN-0001`…`SYN-0006`（C9 无 ERR）。
  - ③ 公开交付物合规扫描 `scanned=78`（`src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/reports/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/terminology.md`）0 违规（无本机路径/个人邮箱/凭据/`xsec_token`/禁用词正向使用）（C9 无 ERR）。
  - ④ 新增文件体系隔离 0 违规（外部体系词仅否定语境）（C9 无 ERR）。
  - ⑤ QA 证据：测试计划已落盘（186 行 ≥20、含 `AC1`）；测试报告与原始日志目录在首跑时尚未落盘（`ERR QA 测试报告缺失或 < 20 行`；原始日志目录检查通过，因为 C1-C9-first.log 已在目录内）；`ERR …test-report.md 未在待提交文件集合`。
  - ⑥/⑦ 领域审校报告与合规审校报告首跑时尚未落盘：`ERR 领域审校报告 缺失或 < 20 行`、`ERR 合规审校报告 缺失或 < 20 行`，且两份均 `未在待提交文件集合`。
  - ⑧ 14 个交付物均在待提交文件集合（C9 无 ERR）；QA/审校证据文件待落盘后由终态复跑核对。
- 证据：`C1-C9-first.log` L18–L24；`EXTRA-first.log` EXTRA-E7。

## 4. 独立命令结果（首跑与终态）

> 首跑各行证据见 `EXTRA-first.log`；终态复跑各行证据见 `EXTRA-final.log`（同脚本同命令，数字除计时外与首跑一致，见下表末段）。

| 命令 | 退出码 | 实际输出摘要 | 证据 |
|---|---:|---|---|
| `bash /tmp/iter5_req_qa.sh`（首跑，REQ §5.1 原样，1172 行，sha256 `cbe7ffbe…`） | 1 | `AC1 PASS files=11 pending=173`；`AC2 PASS seed_trades=6 errs=0`；`AC3 PASS xlsx_csv_equal=yes errs=0`；`AC4 PASS errs=0`；`AC5 PASS errs=0`；`AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`；`AC7 PASS md_lines=160 errs=0`；`AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`；`AC9 FAIL scanned=78 violations=6`（6 条证据待落盘 ERR） | `C1-C9-first.log` L10–L26 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` | 0 | `282 passed, 1 warning in 11.56s`（0 skipped） | `EXTRA-first.log` EXTRA-E1 |
| `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py` | 0 | `125 passed, 1 warning in 2.88s`（0 skipped） | `EXTRA-first.log` EXTRA-E2 |
| `env -u XINSHEN_CORPUS_DIR bash /tmp/iter5_c6_only.sh`（C6 段原样截取，74 行，sha256 `ee034ca4…`） | 0 | `AC6 PASS citations=152 unique=70 corpus=unset unset` | `EXTRA-first.log` EXTRA-E3 |
| `PYTHONPATH=src python3 -m premise_distill.review.entry_review --ledger evals/seed/synthetic_ledger.csv --out-json … --out-md …` ×2 | 0（两次） | stdout `info_level=L0 grade=无法判定 findings=38 pass=0 fail=0 unknown=32 na=6`；`cmp` JSON/MD 均 exit 0；JSON sha256 `3eaecbdb…`、MD sha256 `b78d57bd…` 两次一致 | `EXTRA-first.log` EXTRA-E4 |
| `PYTHONPATH=src python3 - <<'PY'`（`render_markdown(review_entry(seed))` → `/tmp/qa5_render.md`） | 0 | `rendered_bytes=17976 lines=160`；与样例 `cmp` exit 0；sha256 均 `b78d57bd9d2f34168b9e0dd5d81e70929f0c90c2e05cd149d80c93485184d0f8` | `EXTRA-first.log` EXTRA-E5 |
| `git status --porcelain`；`git diff --stat`；`git diff --cached --stat` | 0 | 仅未跟踪新交付物与 `docs/testing/` 产物；无 `data/`/`.sqlite`/`.db` 条目；已跟踪文件零改动 | `EXTRA-first.log` EXTRA-E6 |
| `python3 -m pytest -q tests/test_repo_hygiene.py` | 0 | `4 passed, 1 warning in 0.12s` | `EXTRA-first.log` EXTRA-E6 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q tests/test_ledger_parse.py` / `tests/test_ledger_xlsx.py` / `tests/test_entry_review.py` | 0（三次） | `67 passed` / `13 passed` / `45 passed` | `EXTRA-first.log` EXTRA-E8 |
| `PYTHONPATH=src python3 -`（只读探针：4 份交割单解析 + L0 summary） | 0 | `synthetic_ledger.csv` 6 笔；`ledger_fill_level.csv` 14→13 行 5 笔；`ledger_aliases.csv` 4 笔；`synthetic-ledger.csv` 4 笔；review L0 summary `trades=6 findings=38 pass=0 fail=0 unknown=32 na=6 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`；`by_evidence_level` 27/6/5；`unverifiable=9` | `EXTRA-first.log` EXTRA-E9 |
| `bash /tmp/iter5_req_qa.sh`（**终态复跑**，审校复审落盘后，REQ §5.1 原样，1172 行，sha256 `cbe7ffbe…`） | 0 | `AC1 PASS files=11 pending=179`；`AC2 PASS seed_trades=6 errs=0`；`AC3 PASS xlsx_csv_equal=yes errs=0`；`AC4 PASS errs=0`；`AC5 PASS errs=0`；`AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`；`AC7 PASS md_lines=160 errs=0`；`AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`；`AC9 PASS scanned=78 violations=0`；无 `ERR` 行 | `C1-C9-final.log` L11–L21 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`（**终态**） | 0 | `282 passed, 1 warning in 11.47s`（0 skipped） | `EXTRA-final.log` EXTRA-E1 |
| `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py`（**终态**） | 0 | `125 passed, 1 warning in 2.77s`（0 skipped） | `EXTRA-final.log` EXTRA-E2 |
| `env -u XINSHEN_CORPUS_DIR bash /tmp/iter5_c6_only.sh`（**终态**，C6 段原样截取 74 行 sha256 `ee034ca4…`） | 0 | `AC6 PASS citations=152 unique=70 corpus=unset unset` | `EXTRA-final.log` EXTRA-E3 |
| `PYTHONPATH=src python3 -m premise_distill.review.entry_review --ledger evals/seed/synthetic_ledger.csv --out-json … --out-md …` ×2（**终态**） | 0（两次） | stdout `info_level=L0 grade=无法判定 findings=38 pass=0 fail=0 unknown=32 na=6`；`cmp` JSON/MD 均 exit 0；JSON sha256 `3eaecbdb…`、MD sha256 `b78d57bd…` 两次一致 | `EXTRA-final.log` EXTRA-E4 |
| `render_markdown(review_entry(seed))` vs `examples/reports/entry-review-sample.md`（**终态**） | 0 | `rendered_bytes=17976 lines=160`；`cmp` exit 0；sha256 均 `b78d57bd9d2f34168b9e0dd5d81e70929f0c90c2e05cd149d80c93485184d0f8` | `EXTRA-final.log` EXTRA-E5 |
| `git status --porcelain`；`git diff --stat`；`git diff --cached --stat`（**终态**） | 0 | 仅未跟踪的新交付物、审校报告与 `docs/testing/` 产物；无 `data/`/`.sqlite`/`.db` 条目；已跟踪文件零改动 | `EXTRA-final.log` EXTRA-E6 |
| `python3 -m pytest -q tests/test_repo_hygiene.py`（**终态**） | 0 | `4 passed, 1 warning in 0.12s` | `EXTRA-final.log` EXTRA-E6 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q tests/test_ledger_parse.py` / `tests/test_ledger_xlsx.py` / `tests/test_entry_review.py`（**终态**） | 0（三次） | `67 passed` / `13 passed` / `45 passed` | `EXTRA-final.log` EXTRA-E8 |
| 只读探针（4 份交割单解析 + L0 summary，**终态**） | 0 | 与首跑一致：种子 6 笔、fill 夹具 14→13 行 5 笔、别名 4 笔、占位 4 笔；L0 summary `trades=6 findings=38 pass=0 fail=0 unknown=32 na=6 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`；`by_evidence_level` 27/6/5；`unverifiable=9` | `EXTRA-final.log` EXTRA-E9 |

## 5. 人工核对项记录

| 项 | 核对人 / 日期 | 方法 | 结论 | 证据 |
|---|---|---|---|---|
| REQ §5.1 代码块提取 | `qa-iter5` / 2026-12-29 | Python 按 Markdown 围栏解析唯一 ```bash 块到 `/tmp/iter5_req_qa.sh`；核对 1172 行、sha256 `cbe7ffbe…`、9 个 C1–C9 标记、`bash -n` | 一致，原样执行；未复用 Leader 脚本 | 计划 §2；`C1-C9-first.log` L6 |
| AC1 交付物与待提交集合 | `qa-iter5` / 2026-12-29 | C1 机检 + `wc -l`/`sha256sum` 指纹（EXTRA-E7） | 14 交付物 + 11 py 文件齐备；`files=11`；首跑 `pending=173` 0 违规；无已跟踪文件改动 | `C1-C9-first.log` L10；`EXTRA-first.log` EXTRA-E6/E7 |
| AC2 种子与夹具独立探针 | `qa-iter5` / 2026-12-29 | 只读 `parse_ledger` 探针打印 4 份交割单逐笔字段（EXTRA-E9） | 种子 6 笔 R/pnl 与 REQ 期望一致（SYN-0005 r=None）；fill 夹具 14→13 行、5 笔（部分出场 3 fills/pnl 596/R 3.0；多 entry 多 exit 4 fills；同秒反手对；缺止损 r=None；fees>0）；别名夹具 4 笔；占位夹具 4 笔 fees 2.1/2.1/4.2/2.1、pnl 242.9/222.9/-229.2/-452.1、R 全 null | `EXTRA-first.log` EXTRA-E9 |
| AC3 CSV ≡ XLSX | `qa-iter5` / 2026-12-29 | C3 机检 + 夹具文件指纹 | `xlsx_csv_equal=yes`；`ledger_fill_level.xlsx` 8,180 字节 sha256 `0e406ac4…` | `C1-C9-first.log` L12；EXTRA-E7 |
| AC6 引用回源 | `qa-iter5` / 2026-12-29 | C6 `CitationValidator` 回查 `$XINSHEN_CORPUS_DIR`；无 env 独立复跑 C6 段 | 有 env：152 条引用 / 70 唯一 70/70 valid/ok、规则库 148/148；无 env：`corpus=unset` 仍 PASS | `C1-C9-first.log` L15；`EXTRA-first.log` EXTRA-E3 |
| AC7 样例与代码逐字节一致 | `qa-iter5` / 2026-12-29 | `render_markdown(review_entry(seed))` 写 `/tmp` 后 `cmp` + `sha256sum` | 逐字节一致，160 行、17,976 字节、sha256 `b78d57bd…` | `EXTRA-first.log` EXTRA-E5 |
| AC8 确定性 / 无 env / hostile env | `qa-iter5` / 2026-12-29 | 两次 CLI 输出 `cmp`；无 env 全量 pytest；hostile env 三个新测试 | 两次 JSON/MD `cmp` exit 0；282 passed / 0 skipped；125 passed / 0 skipped | `EXTRA-first.log` EXTRA-E1/E2/E4/E8 |
| 数据边界抽查 | `qa-iter5` / 2026-12-29 | `git status --porcelain`、`git diff --stat`、`git diff --cached --stat`、hygiene 测试 | 无 `data/`、无真实交割单、无原始语料/既有文件改动；4 个 synthetic 夹具均为 2030 年合成数据；hygiene 4 passed | `EXTRA-first.log` EXTRA-E6；fixture 内容抽读 |
| 首跑 AC9 状态 | `qa-iter5` / 2026-12-29 | C9 输出 + `ls docs/reviews/` | 首跑 6 条 ERR 全为证据文件待落盘/待提交；公开交付物合规扫描 78 文件 0 违规；体系隔离 0 违规 | `C1-C9-first.log` L18–L24 |
| 审校落盘与复审时序 | `qa-iter5` / 2026-12-29 | 每 15 秒轮询 `docs/reviews/`；只读核对行数/字节/mtime/sha256 与 C9 最终结论段口径 | 合规审校 04:30:55 初审（137 行、21,078 字节，通过/驳回：0）→ 04:40:58 复审（153 行、25,535 字节，通过/驳回：0，sha256 `a895c24e…`）；领域审校 04:37:58 初审（178 行、31,967 字节，**不通过/驳回：1，B-1**，sha256 `75be1ad2…`）→ 04:42:15 复审（198 行、35,551 字节，**通过/驳回：0、阻塞项：0**，sha256 `e36acb0d…`）；`build-ledger-iter5` 于 04:38:42–04:38:53 修改 `docs/usage/entry-review.md`、`src/premise_distill/ledger/match.py`、`tests/test_ledger_parse.py` | `reviews-poll.log`；`C1-C9-final.log` L8 |
| 终态复跑 AC1–AC9 | `qa-iter5` / 2026-12-29 | 两份审校复审落盘且满足 C9 口径后整块执行 `/tmp/iter5_req_qa.sh`；补跑 EXTRA-E1–E9 | 9/9 `PASS`、`exit_code=0`、无 `ERR` 行；AC1–AC8 计数与首跑一致（AC1 pending 173→179）；`AC9 PASS scanned=78 violations=0` | `C1-C9-final.log` L11–L21；`EXTRA-final.log` |
| 终态交付物指纹 | `qa-iter5` / 2026-12-29 | `wc -l` + `sha256sum`（EXTRA-E7） | `match.py` 352 行 sha256 `1562b60e…`、`test_ledger_parse.py` 1,450 行 sha256 `6b5b8099…`、`docs/usage/entry-review.md` 162 行 sha256 `59120ce3…`；其余交付物与首跑指纹一致（样例 `b78d57bd…`、`entry_review.py` `00a3c370…`、`parse.py` `8d614b92…`） | `EXTRA-final.log` L115–L139 |

## 6. 失败项清单

- **终态：无失败项**（终态复跑 C1–C9 9/9 通过，均 `ACn PASS`、无 `ERR` 行、`exit_code=0`）。
- **历史（已解除）：**
  1. **C9 首跑 pending**：首跑唯一 FAIL 来自 QA 测试报告与两份审校报告尚未落盘（6 条证据 ERR，非构建缺陷）；公开交付物合规扫描 78 文件 0 违规、新增文件体系隔离 0 违规。QA 测试报告、原始日志落盘，两份审校复审落盘后终态复跑转为 `AC9 PASS`。
  2. **领域审校初审阻塞项 B-1（已由构建角色修复并由审校复审关闭，不属 QA 判定）**：领域审校初审（04:37:58；178 行）最终结论不通过、驳回：1，提出 B-1（等量反向 OPEN `q == Q` 反手实现与 REQ §4.1.5 冻结口径相反；`match.py:269-273` + `test_ledger_parse.py:330-351` + `docs/usage/entry-review.md:57`）与非阻塞 N-1；`build-ledger-iter5` 于 04:38:42–04:38:53 修订 `docs/usage/entry-review.md`、`src/premise_distill/ledger/match.py`（351→352 行）、`tests/test_ledger_parse.py`（1,427→1,450 行）；领域审校复审（04:42:15；198 行）确认 B-1 关闭、N-1 已处理、最终结论通过、驳回：0、阻塞项：0；合规审校复审（04:40:58；153 行）维持通过、驳回：0。QA 终态复跑在修订后产物上全部通过（AC1–AC8 计数不变、AC9 0 违规）。
- **需构建修复项：无（终态）。**
- **观察项（非失败，不影响判定）：**
  1. pytest 输出 1 条 warning，来自环境第三方 anyio 插件（`PytestRemovedIn10Warning`），非项目代码问题；`-q` 计数 282 passed 不受影响。
  2. `parse_ledger` 对 `ledger_fill_level.csv` 生成的 trade_id 为 `AUTO-000001`…`AUTO-000005`（fill 模式无记录 trade_id，按 REQ §4.1.5 生成），与 REQ 一致。
  3. Iteration 5 交付物当前为工作区未提交改动（HEAD 为 main `793fd7e`）；C1/C9 的待提交集合与合规扫描按磁盘/`git ls-files --others` 执行，不依赖提交状态；提交后需按同一命令复跑。终态复跑时待提交集合 179（C1 输出；其后新增 `reviews-poll.log`、`EXTRA-final.log` 与报告终态更新，当前 180）。
  4. 日志中 pytest warning 行含环境第三方路径与 `/tmp` 临时路径（命令原始输出，未裁剪）；测试报告仅引用计数/哈希，不引用该等路径。
  5. 领域审校初审 B-1 属规则实现口径缺陷，由领域审校独立发现、构建修复、审校复审关闭；QA 按 C1–C9 机检执行未覆盖该等语义口径判定（属领域审校职责），QA 未参与修复或代签。

## 7. 未覆盖项与限制说明

1. **审校与 Leader 终验未由 QA 代签**：领域审校 `domain-review-iter5`、引用/合规审校 `compliance-review-iter5` 与 Leader `team-lead` 的逐条终验属其他角色职责；本报告仅代表 QA 独立执行 REQ §5.1 的结果。C9 仅按脚本口径核对审校报告存在/行数/关键词/驳回=0，不代签其内容结论。
2. **提交后复扫**：执行时本迭代交付物未纳入 `git ls-files`；C1/C9 已按待提交集合（`--others`）核对（首跑 173、终态 179 路径）0 违规，提交后需按同一命令复跑确认。
3. **人工核对项**：交付物指纹/行数、种子与夹具逐笔字段、样例与 CLI 字节一致性、`git status` 与语料只读边界由 QA 独立核对；规则三态口径与《课本》/规则库一致性由领域审校复核，引用可回源与隐私/合规由合规审校复核。
4. **语料只读**：QA 未写入 `$XINSHEN_CORPUS_DIR`；全部命令只读（C1–C9 临时产物写在 `tempfile.TemporaryDirectory`；EXTRA 临时文件在 `/tmp`）；如发现语料被写入，立即中止并上报 Leader（REQ §6）。
5. **环境路径**：测试计划/报告不含本机绝对路径（语料根以 `$XINSHEN_CORPUS_DIR` 占位）；原始日志按实保留命令输出（含 `/tmp` 临时目录路径、pytest 第三方插件 warning 路径），报告引用时仅取计数/哈希。
6. **QA 产物影响**：QA 在 `docs/testing/` 写入的计划/报告/日志不在 C9 的 `dels` 扫描范围；C9 另检查 QA 报告/raw 目录存在性、行数与关键词，终态复跑在该等产物落盘后执行。
7. **范围外**：未评价 Iteration 6–9 内容（历史复盘、ICT 教学、Skill 封装与 `make demo`、全量评测/CI 门禁/tag/Release 等）。

## 8. 总结论

- **QA 独立检查结论（终态复跑）：AC1–AC9 全部通过（9/9）。** 终态复跑整块 C1–C9 均 `PASS`、`exit_code=0`、无 `ERR` 行：`AC1 PASS files=11 pending=179`、`AC2 PASS seed_trades=6 errs=0`、`AC3 PASS xlsx_csv_equal=yes errs=0`、`AC4 PASS errs=0`、`AC5 PASS errs=0`、`AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`、`AC7 PASS md_lines=160 errs=0`、`AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`、`AC9 PASS scanned=78 violations=0`。
- 阈值计数全部满足：14 交付物齐备（`files=11`；ledger 9 py + review 2 py）；种子 6 笔 R/pnl/缺止损全部符合（SYN-0001 400.0/2.0、SYN-0002 -200.0/-1.0、SYN-0003 1200.0/3.0、SYN-0004 0.0/0.0、SYN-0005 300.0/null、SYN-0006 50.0/2.5）；`ledger_fill_level.csv` 14→13 行、5 笔；`ledger_aliases.csv` 4 笔；CSV≡XLSX；L0/L1 判定与 7 组非法上下文符合；38 findings、L0 32 unknown（27 unverifiable + 5 needs_human_judgment）+ 6 na、FAV 13 pass、ADV 13 fail、部分上下文与不倒推通过；引用 152 条 / 70 唯一，子集 100%、回源 70/70、规则库 148/148、无 env `corpus=unset` 仍通过；报告 16 顶层键、summary `trades=6 findings=38 pass=0 fail=0 unknown=32 na=6 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`；样例 160 行与 `render_markdown(review_entry(seed))` 逐字节一致（sha256 `b78d57bd…`）；两次 CLI 输出字节一致；pytest `total_passed=282 ≥ 190`、`orig_passed=157 ≥ 157`、`ledger=80 ≥ 21`、`review=45 ≥ 12`、0 skipped；hostile env 125 passed；无 env 282 passed；`test_repo_hygiene` 4 passed；公开交付物合规扫描 `scanned=78` 0 违规、新增文件体系隔离 0 违规；QA 证据（计划 186 行、报告 ≥20 行含「通过」与 `AC1`…`AC9`、raw 目录 5 个文件）与两份审校复审报告（领域审校 198 行，通过/驳回：0；合规审校 153 行，通过/驳回：0）齐备且均在待提交集合。
- 首跑记录：AC1–AC8 通过（8/8），AC9 首跑 FAIL（6 条证据待落盘 ERR，属预期 pending，非构建缺陷）。领域审校初审「不通过 / 驳回：1（B-1）」由 `build-ledger-iter5` 修复、领域审校复审关闭（通过/驳回：0），合规审校复审维持通过；两份审校复审落盘后终态复跑转为 AC1–AC9 全部通过（9/9），见 §9。
- 无失败项、无需构建修复项（终态）。遗留事项：Leader 按 REQ v1.0 逐条终验并写入 `docs/iterations/ITER-20261229-05-ledger-entry-review.md`；交付物提交后按同一命令复跑 C1/C9 追踪文件扫描；领域审校复审结论、合规审校复审结论由各自角色负责，QA 未代签。

## 9. 审校后终态复跑

- **触发与时间线（2026-12-29，UTC+8）**：
  - 04:28:25–04:28:55 首跑 `bash /tmp/iter5_req_qa.sh`（`C1-C9-first.log`）：AC1–AC8 PASS，AC9 FAIL（6 条证据 ERR）；
  - 04:29:19–04:30:16 首跑独立补充 EXTRA-E1–E9（`EXTRA-first.log`）；
  - 04:30:55 合规审校初审落盘（137 行、21,078 字节，sha256 `7e99ab36…`；最终结论：通过、驳回：0）；
  - 04:31:15 QA 测试报告首版落盘（220 行）；
  - 04:37:58 领域审校初审落盘（178 行、31,967 字节，sha256 `75be1ad2…`；**最终结论：不通过、驳回：1**，阻塞 B-1：等量反向 OPEN `q == Q` 反手实现与 REQ §4.1.5 冻结口径相反；非阻塞 N-1）；
  - 04:38:32 QA 记录 `reviews-poll.log` 并向 Leader 发送中间状态；**未在初审状态执行终态复跑**；
  - 04:38:42–04:38:53 `build-ledger-iter5` 修复 B-1/N-1：`docs/usage/entry-review.md`（162 行，sha256 `59120ce3…`）、`src/premise_distill/ledger/match.py`（351→352 行，sha256 `1562b60e…`）、`tests/test_ledger_parse.py`（1,427→1,450 行，sha256 `6b5b8099…`）；
  - 04:40:58 合规审校复审更新（153 行、25,535 字节，sha256 `a895c24e…`；最终结论：通过、驳回：0；B-1/N-1 修复后复审维持通过）；
  - 04:42:15 领域审校复审更新（198 行、35,551 字节，sha256 `e36acb0d…`；**最终结论：通过、驳回：0、阻塞项：0**；B-1 关闭、N-1 已处理）；
  - 04:42:45–04:43:17 终态整块复跑 `bash /tmp/iter5_req_qa.sh` → `C1-C9-final.log`（21 行、1,341 字节，`exit_code=0`）；
  - 04:43:24–04:43:44 终态独立补充 EXTRA-E1–E9 → `EXTRA-final.log`（188 行、12,800 字节）；
  - 04:45 本测试报告终态更新；报告定稿后按 REQ §5.1 的 C9 段原样截取做 `POSTWRITE-C9` sanity 复检（`C1-C9-final.log` 末尾）。
- **环境与前置**：仓库根、分支 `iter/ITER-20261229-05-ledger-entry-review`、HEAD `793fd7e4cfa312cd934cb59f942fea8896f2d9d3`；Python 3.12.3、pytest 9.2.0；`$XINSHEN_CORPUS_DIR` 只读导出；REQ §5.1 块未变（1172 行，sha256 `cbe7ffbeaf247f3e0fc4ada9cb958f7a7499411ddfdd9c96fea3781d72b034dd`）；终态复跑日志 L8 记录两份审校报告 sha256/行数（domain `e36acb0d…`/198 行；compliance `a895c24e…`/153 行）。
- **FULL-BLOCK（`C1-C9-final.log` L11–L21，`exit_code=0`，无 `ERR` 行）**：`AC1 PASS files=11 pending=179`；`AC2 PASS seed_trades=6 errs=0`；`AC3 PASS xlsx_csv_equal=yes errs=0`；`AC4 PASS errs=0`；`AC5 PASS errs=0`；`AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`；`AC7 PASS md_lines=160 errs=0`；`AC8 PASS total_passed=282 orig_passed=157 ledger=80 review=45`；`AC9 PASS scanned=78 violations=0`。
- **独立补充（终态，`EXTRA-final.log`）**：
  - `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → `282 passed, 1 warning in 11.47s`，exit 0、0 skipped（L4–L20）；
  - `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py` → `125 passed, 1 warning in 2.77s`，exit 0、0 skipped（L22–L36）；
  - 无 `XINSHEN_CORPUS_DIR` C6 段复跑 → `AC6 PASS citations=152 unique=70 corpus=unset unset`，exit 0（L38–L43）；
  - 两次 review CLI `cmp` 均 exit 0；JSON sha256 `3eaecbdb…` 两次一致、MD sha256 `b78d57bd…` 两次一致（L45–L60）；
  - `render_markdown(review_entry(seed))` 与 `examples/reports/entry-review-sample.md` `cmp` exit 0；sha256 均 `b78d57bd9d2f34168b9e0dd5d81e70929f0c90c2e05cd149d80c93485184d0f8`（17,976 字节、160 行）（L62–L70）；
  - `git status --porcelain` 仅未跟踪的新交付物、审校报告与 `docs/testing/` 产物，无 `data/`/sqlite/db 条目；`git diff --stat` 与 `git diff --cached --stat` 为空；`tests/test_repo_hygiene.py` → `4 passed`（L72–L112）；
  - 交付物指纹（L115–L139）与首跑相比仅 B-1/N-1 修复文件变化（`match.py` 352 行 `1562b60e…`、`test_ledger_parse.py` 1,450 行 `6b5b8099…`、`docs/usage/entry-review.md` 162 行 `59120ce3…`），其余一致（样例 `b78d57bd…`、`entry_review.py` 1,146 行 `00a3c370…`、`parse.py` 682 行 `8d614b92…`、模板 42 行 `bcbab8fa…`、`ledger_fill_level.xlsx` `0e406ac4…`）；QA 文档自检：测试计划 186 行 / 30,457 字节、测试报告 ≥20 行，均 0 issues（无本机绝对路径、无个人邮箱、无禁用词正向使用）；
  - 逐文件新测试计数：`test_ledger_parse.py` 67 passed、`test_ledger_xlsx.py` 13 passed、`test_entry_review.py` 45 passed（L144–L159，均 exit 0）；
  - 只读探针（L161–L188）：种子 6 笔、fill 夹具 14→13 行 5 笔（含部分出场 3 fills/pnl 596/R 3.0、多 entry 多 exit 4 fills、同秒反手对、缺止损 r=None）、别名夹具 4 笔、占位夹具 4 笔与首跑一致；L0 summary `trades=6 findings=38 pass=0 fail=0 unknown=32 na=6 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`、`by_evidence_level` 27/6/5、`unverifiable=9`。
- **审校文件核对（C9 机检口径）**：领域审校复审版 198 行、35,551 字节：最终结论段（L170 起）含「通过」、不含「不通过」、含 `驳回：0`；全文无「最终结论：不通过」、无非零「驳回：N」；含 `L0`/`L1`/`user_reported`/`unverifiable` 核对。合规审校复审版 153 行、25,535 字节：最终结论段（L142 起）含「通过」、不含「不通过」、含 `驳回：0`；全文无「最终结论：不通过」、无非零「驳回：N」。QA 仅按 C9 机检口径核对文件存在/行数/关键词/结论行与待提交集合，不代签审校内容结论。
- **写后 sanity（POSTWRITE-C9，`C1-C9-final.log` L23–L29，2026-12-29 04:44:55；POSTWRITE-C9-2，L31–L37，04:45:05）**：在本测试报告终态更新（274 行）与两份审校复审报告落盘后，按 REQ §5.1 的 C9 段原样截取（`awk '/^# ---- C9 /{p=1} p'`，118 行，sha256 `de325130…`；前置 `cd` 与 `RC=0`）执行复检 → `AC9 PASS scanned=78 violations=0`、`exit_code=0`；报告定稿（274 行、57,859 字节、sha256 `fa5ea932…`）后再次复检同结果；QA 产物（计划/报告/原始日志）不在 C9 的 `dels` 扫描目录，结果与终态复跑一致。
- **复测结论：AC1–AC9 全部通过（9/9）**；首跑 pending 的 AC9 已转为通过；领域审校初审 B-1（阻塞）经构建修复与审校复审关闭，终态全量数字与修订后产物一致（AC1–AC8 计数同首跑，仅 AC1 pending 173→179；AC9 violations 6→0）；无 `ERR` 行、无失败项。QA 仅写入 `docs/testing/`（计划/报告/原始日志），未修改实现/模板/样例/测试/需求/审校文件，未执行 Git 写操作，未写入 `$XINSHEN_CORPUS_DIR`。
