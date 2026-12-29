# ITER-20261229-10-history-review-l2 测试报告（Iteration 10）

- 迭代 ID：`ITER-20261229-10-history-review-l2`（历史复盘 L2 — 读取本地 OHLCV 行情）
- 需求 ID：`REQ-20261229-10-history-review-l2`（**AC 已冻结 v1.2**；检查命令见 REQ §5.1；本报告不改 AC、不放宽阈值）
- 独立测试/QA：`qa-iter10`（非构建角色，未参与本迭代实现；只读检查，只写 `docs/testing/` 本迭代产物）
- 报告首版撰写：2026-12-29 23:20（UTC+8）；终态更新：2026-12-29 23:34 起（UTC+8，见 §7）
- 执行时间：首跑 2026-12-29 23:11:30 起（UTC+8，整块 C1–C9，日志 `C1-C9-first.log` 时间戳 23:11:30，exit_code=1）；独立补充首跑 23:16:01–23:18:34（UTC+8，`EXTRA-first.log`）；终态整块复跑 23:27:47 起（UTC+8，`C1-C9-final.log` 时间戳 23:27:47，exit_code=0）；终态独立补充 23:30:37–23:33:10（UTC+8，`EXTRA-final.log`）
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），`iter/ITER-20261229-10-history-review-l2`
- 被测 HEAD：`6ee2dcf375058f26e6f43a696503cf9f500f7987`（main `6ee2dcf`；Iteration 10 交付物为当前工作区未提交改动 + 新文件，见 §5）
- 环境：WSL2 Linux bash；Python 3.12.3；pytest 9.2.0；git 2.43.0；review 源码仅标准库 + `premise_distill`，零新依赖、无网络/LLM 模块；`XINSHEN_CORPUS_DIR` 对 L2 引擎与测试不读取（检查块 pytest 子进程显式 `env -u XINSHEN_CORPUS_DIR`）
- 测试计划：`docs/testing/ITER-20261229-10-history-review-l2-test-plan.md`（187 行 / 32,780 字节，先于首跑撰写）
- REQ 指纹：`docs/requirements/REQ-20261229-10-history-review-l2.md` 3,226 行 / 260,542 字节 / sha256 `b39b4feb1725f96daeec63d58bd329a856442e9817c1caeaa23f41adf8c9a425`（v1.2 冻结）
- REQ §5.1 冻结脚本指纹：独立从 REQ 提取唯一 ```bash 块到 `/tmp/req10_check.sh`（Python 按围栏解析，REQ L485 围栏–L3147 围栏，正文 L486–L3146），**2,661 行 / 138,730 字节 / sha256 `2e120f0871a02641b7ab364775d9e85152e7d5ff4d708533a3bd2db5766d2795`**、`bash -n` 通过、未修改内容
- 原始日志：
  - 首跑整块：`docs/testing/ITER-20261229-10-history-review-l2-raw/C1-C9-first.log`（27 行；含脚本指纹、REQ 指纹、命令、完整 stdout/stderr、EXIT 码）
  - 首跑独立补充：`docs/testing/ITER-20261229-10-history-review-l2-raw/EXTRA-first.log`（194 行；EXTRA-E1–E6）
  - 终态整块：`docs/testing/ITER-20261229-10-history-review-l2-raw/C1-C9-final.log`（22 行 / 1,159 字节 / sha256 `d7b074b87e72c20d9a3a075986241560c86698daac61a608db33e935ab03858a`；AC1–AC9 全 PASS、末行 `ALL CHECKS PASS (AC1-AC9)`、exit_code=0）
  - 终态独立补充：`docs/testing/ITER-20261229-10-history-review-l2-raw/EXTRA-final.log`（194 行 / 13,251 字节 / sha256 `e379e80e2d13befbf67e8ab99593dcfb30452b426e8548410f2e0313afdb4e55`；E1–E6 全过）
  - 写后复检：`docs/testing/ITER-20261229-10-history-review-l2-raw/C1-C9-final-postwrite.log` 与 `...-postwrite-2.log`（见 §7；最终报告字节以 `-postwrite-2.log` 头部记录的 `report_sha256` 为准）
  - 审校轮询记录：未生成 `reviews-poll.log`（终态复跑由 Leader 在两位审校报告落盘后通知触发，无轮询等待；审校文件指纹记录于 `C1-C9-final.log` 头部与 §7）
- 执行前状态：`git status --porcelain` 8 项已跟踪文件修改（`CHANGELOG.md`、`docs/development-plan.md`、`docs/evals/eval-report-v0.1.md`、`docs/usage/history-review.md`、`evals/results/v0.1.0.json`、`src/premise_distill/review/__init__.py`、`src/premise_distill/review/history_review.py`、`tests/test_history_review.py`）与 11 项新增未跟踪文件（REQ、迭代记录、`ohlcv.py`、L2 模板/样例/测试、3 个 CSV fixtures 等）；待提交文件集合 291 个（未含 QA/审校产物）
- 首跑时 `docs/reviews/` 下无 Iteration 10 审校文件（两位审校并发进行中）
- 终态复跑时 `docs/reviews/` 已含两份 Iteration 10 审校报告：领域审校 87 行 / 17,550 字节 / sha256 `0ee2a964377da00132001ba6e2e986a8d62f75d7fc86ec1a0e47da66767c8caf`（末行「最终结论：通过；驳回：0（阻塞项 0 条）」）；合规审校 96 行 / 24,701 字节 / sha256 `b559f167a10301faaaeb3e00708bd5e7f6fa3a6ae5406d5e46ec5422fec97a50`（末行「最终结论：通过；驳回：0（阻塞项 0 条）」）。QA 仅按 C9 机检口径核对文件存在/行数/关键词/结论段，不代签审校内容结论。
- **首跑结论：AC1–AC8 通过（8/8），AC9 FAIL（预期 pending：QA 测试报告与两份审校报告尚未落盘/未进待提交集合；6 条 ERR 全为证据文件待落盘/待提交，非构建缺陷）。**
- **终态结论：AC1–AC9 全部通过（9/9，终态整块 `C1-C9-final.log` `exit_code=0`、末行 `ALL CHECKS PASS (AC1-AC9)`、无 `ERR` 行）；首跑 AC9 的 6 条证据待落盘 ERR 在 QA 报告与两份审校报告落盘后消除（详见 §7）。本报告不代签审校内容结论。**

## 1. 执行摘要（首跑）

1. QA 先写测试计划（`docs/testing/ITER-20261229-10-history-review-l2-test-plan.md`），再从 REQ §5.1 独立提取唯一 ```bash 块到 `/tmp/req10_check.sh`：2,661 行 / 138,730 字节，sha256 `2e120f0871a02641b7ab364775d9e85152e7d5ff4d708533a3bd2db5766d2795`，`bash -n` 通过；未修改内容；未使用构建方或 Leader 的临时脚本。
2. 首跑整块执行（`C1-C9-first.log` L9–L23，`exit_code=1`）：
   - `AC1 PASS`（交付物 / API / CLI / 依赖 / 路径卫生 / 未改动文件）
   - `AC2 PASS`（L2 报告契约与 L0 兼容：21 键 / 冻结文本 / `ohlcv_interface` / 不变量 / 校验顺序 / `l2_not_supported` 不再抛出）
   - `AC3 PASS`（`CsvOHLCVAdapter` 输入契约与确定性错误）
   - `AC4 PASS`（防未来函数：截断探针 + leaky adapter + 调用参数 + 返回校验）
   - `AC5 PASS`（行情特征语义：窗口 / 成交核对 / MFE·MAE 双口径 / 乘数美元 / `no_data` / 未平仓 / 不倒推）
   - `AC6 PASS`（模板 / 样例 / CLI stdout / 确定性）
   - `AC7 PASS`（测试与回归 / hostile env / eval 套件 / artifact 刷新 / 授权 diff）
   - `AC8 PASS`（文档与合规：usage / CHANGELOG / 合规扫描 / 引用 / fixtures）
   - `AC9 FAIL errors=6`（`C1-C9-first.log` L17–L23）：6 条 ERR 全部为 QA 测试报告与两份审校报告尚未落盘/未进入待提交集合的预期中间态；QA raw 目录（含 `C1-C9-first.log`）与测试计划已就位，故 raw/plan 子检查无 ERR。
3. 首跑 `AC9` 6 条 ERR 明细（`C1-C9-first.log` L17–L22）：
   - `ERR missing QA report: docs/testing/ITER-20261229-10-history-review-l2-test-report.md`
   - `ERR missing review evidence: docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md`
   - `ERR missing review evidence: docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md`
   - `ERR not in pending file set: docs/testing/ITER-20261229-10-history-review-l2-test-report.md`
   - `ERR not in pending file set: docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md`
   - `ERR not in pending file set: docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md`
   QA 如实记录，不伪造 AC9 PASS；待本报告落盘、两位审校报告落盘后做终态复跑。
4. 独立补充（首跑，`EXTRA-first.log`）：
   - `EXTRA-E1` 全量 pytest（`env -u XINSHEN_CORPUS_DIR`）→ **749 passed, 1 warning in 120.81s**，exit 0、0 skipped（阈值 ≥744；基线 669 + 历史 50 + L2 30 = 749 吻合）；
   - `EXTRA-E2` 单文件复跑：`tests/test_history_review.py` → **50 passed**（exit 0，0 skipped）；`tests/test_history_review_l2.py` → **30 passed**（exit 0，0 skipped）；`tests/test_repo_hygiene.py tests/test_email_scan.py` → **6 passed**（exit 0）；hostile env `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下两历史测试文件 → **80 passed**（exit 0，0 skipped）；
   - `EXTRA-E3` 独立探针（自写 `/tmp` 脚本，仅 2030 合成数据 + 临时目录）：**32 项断言全 PASS**，`E3_PROBE ALL PASS`，exit 0。含截断探针（仅窗口 CSV vs 窗口+入场前+极端未来 bars CSV → `market_data` 规范 JSON 完全一致，len=4299、sha256 前 16 位 `e1efd2fc7c3cc867`）、leaky adapter 与正常 CSV 适配器 `market_data` 一致、LONG/SHORT inclusive/interior 手算 MFE/MAE 全命中（含 SHORT interior 负 MFE `-4.0` 点 / `-200.00` 美元不钳制）、6 类坏 CSV + 不存在文件 + 经 `review_history` 坏 CSV 全 `bad_ohlcv`、`ohlcv` ∈ `[]`/`{}`/`True`/`"csv"`/`object()` 全 `bad_ohlcv` 且非 `l2_not_supported`、L0 规范 JSON sha256 `1e4587b9…` 与 L0 样例 sha256 `8ed907f2…`（158 行）不变；
   - `EXTRA-E4` CLI 复跑：L2 样例命令 stdout 精确匹配冻结摘要行（`info_level=L2 ... market_features=6 market_computed=6 market_no_data=0`）、`--out-md` 与 `examples/reports/history-review-l2-sample.md` `cmp` 退出 0（两者 sha256 均 `ec3698f3c45e7df4b8b3e9076b675b5a5aa3e7a2cc36dcae610e07b7db4632ec`，233 行）；两次 CLI 运行 JSON sha256 均 `034d6729…`、MD sha256 均 `ec3698f3…`、stdout 一致，`cmp` 全部退出 0；7 类坏 `--ohlcv`（缺 `=`、空 PATH、空 ROOT、未知 ROOT、重复 ROOT、不存在文件、仅表头 CSV）全部退出 2 且 stderr 含 `ERROR: bad_ohlcv:`；
   - `EXTRA-E5` `evals/results/v0.1.0.json` 与 main 版深度 diff：`diff_count=1`，仅 `/suites/compliance/metrics/files_scanned` 138→145；artifact `ok=true`、`summary.passed=429`、`failed=0`、`suites_failed=0`、`suites_total=11`、`files_scanned=145`；`evals/run_all.py --suite all --check evals/results/v0.1.0.json` 退出 0、末行 `EVAL_CHECK PASS suites=11 suite=all`；
   - `EXTRA-E6` 合规复核：`evals/run_all.py --suite compliance` 退出 0、`SUITE compliance ok=true passed=10 failed=0`；`scan_compliance` 返回 `files_scanned=145`、10 类违规计数全 0、总违规 0；独立扫描 16 个交付物：本机路径/个人邮箱/凭据/收益承诺词/禁用行情方向词 0 命中、3 个 CSV 纯 ASCII、L2 样例/模板/fixtures 无 `2026-`。
5. 首跑期间未修改任何实现/模板/样例/测试/需求/审校文件，未执行任何 Git 写操作；QA 产物仅写入 `docs/testing/`。运行后仓库内无新增 `__pycache__`/`.pytest_cache`（既有缓存目录 mtime 均早于本次执行，未由 QA 运行产生）。

## 2. 逐条 AC 结论总表

| AC | 首跑结论 | 终态结论 | 关键计数 / 退出码（首跑） | 证据（行号） |
|---|---|---|---|---|
| AC1 交付物 / API / CLI / 依赖 / 路径卫生 / 未改动文件 | **通过** | **通过** | C1 exit 0 `AC1 PASS`；交付物齐备；review 源码仅标准库 + `premise_distill`；两 CLI `--help`；待提交集合 0 违规 | `C1-C9-first.log` L9 |
| AC2 L2 报告契约与 L0 兼容 | **通过** | **通过** | C2 exit 0 `AC2 PASS`；L0 规范 JSON sha256 `1e4587b9…`、L0 MD sha256 `8ed907f2…`；L2 21 键/冻结文本/13 字段与 L0 逐字节相等/校验顺序与错误码全过 | `C1-C9-first.log` L10；`EXTRA-first.log` E3 |
| AC3 `CsvOHLCVAdapter` 输入契约与确定性错误 | **通过** | **通过** | C3 exit 0 `AC3 PASS`；构造/解析/坏 CSV/参数非法全 `bad_ohlcv`；全新解释器导入顺序一致 | `C1-C9-first.log` L11；`EXTRA-first.log` E3 |
| AC4 防未来函数（截断 / leaky / 调用参数 / 返回校验） | **通过** | **通过** | C4 exit 0 `AC4 PASS`；截断探针 0 差异；leaky 0 差异；调用参数 100% 匹配；非法返回 100% `bad_ohlcv` | `C1-C9-first.log` L12；`EXTRA-first.log` E3 |
| AC5 行情特征语义（窗口 / 成交核对 / MFE·MAE / 乘数 / `no_data` / 未平仓 / 不倒推） | **通过** | **通过** | C5 exit 0 `AC5 PASS`；手算期望命中；键序 100% 精确；`limitations` 12 条一致 | `C1-C9-first.log` L13；`EXTRA-first.log` E3 |
| AC6 模板 / 样例 / CLI stdout / 确定性 | **通过** | **通过** | C6 exit 0 `AC6 PASS`；25 占位符；11+7 标题；首屏 5 关键词；样例逐字节一致；CLI 摘要行精确；两跑字节一致 | `C1-C9-first.log` L14；`EXTRA-first.log` E4 |
| AC7 测试与回归 | **通过** | **通过** | C7 exit 0 `AC7 PASS`；全量 ≥744（独立 749 passed）、`tests/test_history_review.py` 50、`tests/test_history_review_l2.py` 30、hostile 80、hygiene+email 6；eval `EVAL_ALL PASS`；artifact 仅 `files_scanned` 变化 | `C1-C9-first.log` L15；`EXTRA-first.log` E1/E2/E5 |
| AC8 文档与合规 | **通过** | **通过** | C8 exit 0 `AC8 PASS`；usage/CHANGELOG 机检通过；公开合规扫描 0 违规；引用子集；fixtures 合规 | `C1-C9-first.log` L16；`EXTRA-first.log` E6 |
| AC9 QA 与审校证据 | **不通过（首跑预期 pending）** | **通过（终态复跑）** | 首跑 C9 exit 1 `AC9 FAIL errors=6`（6 条 ERR 全为 QA 测试报告/两份审校报告未落盘与未进待提交集合，非构建缺陷）；终态 C9 exit 0 `AC9 PASS`（0 ERR；两份审校报告 通过/驳回：0；证据均在待提交集合） | `C1-C9-first.log` L17–L23；`C1-C9-final.log` L18 |

## 3. 逐条 AC 详细结果（首跑）

> 终态复跑（`C1-C9-final.log`）结果与计数差异见 §7。

### AC1 — 交付物 / API / CLI / 依赖 / 路径卫生 / 未改动文件：**通过**

- 首跑 C1 执行（`C1-C9-first.log` L9，exit 0）：stdout `AC1 PASS`，无 `ERR` 行。
- 核对要点（REQ §5 AC1 ①–⑥，均由 C1 脚本机检；QA 独立交叉核对见 §5）：
  - ① §1 表交付物齐备：`src/premise_distill/review/ohlcv.py`（305 行）、`history_review.py`（2,692 行）、`review/__init__.py`（52 行）、`templates/history-review-l2.md`（84 行）、`templates/history-review.md`（58 行）、`tests/test_history_review_l2.py`（2,167 行）、`tests/test_history_review.py`（1,354 行）、3 个 CSV fixtures（83/63/34 行）、`examples/reports/history-review-l2-sample.md`（233 行）、`examples/reports/history-review-sample.md`（158 行）、`docs/usage/history-review.md`（392 行）、`CHANGELOG.md`（108 行）、`evals/results/v0.1.0.json`（363 行）、`docs/evals/eval-report-v0.1.md`（231 行）；
  - ② review 包源码 AST 仅标准库 + `premise_distill`，无网络/LLM/`openpyxl`/`pandas`/`xlrd`/`numpy`/`yaml`；`ohlcv.py` 顶层不导入 `history_review`；`ohlcv.__all__` 恰 4 名字、`ROOT_SYMBOLS`/`DEFAULT_MULTIPLIERS`/`symbol_root` 口径正确；
  - ③ 全新解释器先导入 `premise_distill.review.ohlcv` 与 `from premise_distill.review import CsvOHLCVAdapter, OHLCVAdapter, visible_bars` 成功；4 个签名精确；`pkg.__all__` 6 名字、`__dir__()` 一致；`CsvOHLCVAdapter` 满足 `isinstance(..., OHLCVAdapter)`；
  - ④ `history_review --help` 退出 0 且含既有 8 个 flag 与 `--ohlcv`/`ROOT=PATH`、不含 `--context`；`entry_review --help` 仍含 `--ledger/--context/--out-json/--out-md` 且退出 0；
  - ⑤ `pyproject.toml` 仍 `dependencies = []`；`ci.yml` 仍 `python -m pip install pytest PyYAML`；`git diff main --name-only` 对授权外文件（`pyproject.toml`、`ci.yml`、`entry_review.py`、L0 模板、L0 样例、rubric、`evals/seed`、`evals/run_all.py`、`skills`、`scripts`、`ledger`）为空；`tests/` 下 diff 仅 `tests/test_history_review.py` 与新增测试；
  - ⑥ 待提交文件集合无 `data/`/`.env`/密钥/媒体/`.raw.txt`/`transcripts*/discord/notion/corpus/cleaned/`/`token`/`@`/`.sqlite/.db`；个人交割单文件名模式仅 `tests/fixtures/synthetic/`；交付物均在待提交集合；3 个 CSV fixtures 纯 ASCII 且不含 `@`/本机路径/语料 token。
- 证据：`C1-C9-first.log` L9；`EXTRA-first.log` E3/E6。

### AC2 — L2 报告契约与 L0 兼容：**通过**

- 首跑 C2 执行（`C1-C9-first.log` L10，exit 0）：stdout `AC2 PASS`，无 `ERR` 行。
- 核对要点：
  - ① `review_history(SEED)` 20 键同序、`info_level="L0"`、`market_data_read=false`、无 `market_data`；规范 JSON sha256 `1e4587b9b56e5982d615fa7e1112ffd85c815d183f5ff99c919afce0b28f7e43`；L0 Markdown sha256 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`、158 行（QA 独立复算一致，`EXTRA-first.log` L117–L119）；
  - ② L2 报告 21 键（L0 20 键同序 + 末尾 `market_data`）、`schema_version="1.0"`、`report_type="history-review"`、`info_level="L2"`、`market_data_read=true`；`info_level_notice`/`market_data_notice`/`ohlcv_interface.notice` 与 §4.2 冻结文本逐字符相等；`disclaimer` 与 L0 相同；`ohlcv_interface` 6 键同序（`supported=true`、`version="v0.2"`、`no_lookahead_required=true`、`notice=OHLCV_NOTICE_L2`）；
  - ③ `disclaimer`/`period`/`summary`/`timeline`/`rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`review_questions`/`next_checklist`/`unverifiable`/`trades`/`open_positions` 与同输入 L0 规范 JSON 逐字节相等；
  - ④ 校验顺序与错误码：`context={}`+`ohlcv=[]` → `bad_context`；`ohlcv` ∈ `[]`/`{}`/`{"symbol":"NQZ30","bars":[]}`/`True`/`False`/`0`/`"csv"`/`object()` → `bad_ohlcv`（且不等于 `l2_not_supported`）；`ohlcv=[]`+坏 rubric → `bad_ohlcv`；adapter+坏 rubric → `bad_rubric`；`ohlcv=[]`+`start="bad"` → `bad_ohlcv`；adapter+`start="bad"` → `bad_period`；坏 ledger + 录制适配器 → ledger 错误且适配器调用 0 次；`HistoryReviewError` 仍为 `ValueError` 子类、`.code`/`.detail` 可用；
  - ⑤ L2 报告 JSON 与 Markdown 不含 `2026-`、本机绝对路径片段、语料目录名 token。
- 证据：`C1-C9-first.log` L10；`EXTRA-first.log` E3。

### AC3 — `CsvOHLCVAdapter` 输入契约与确定性错误：**通过**

- 首跑 C3 执行（`C1-C9-first.log` L11，exit 0）：stdout `AC3 PASS`，无 `ERR` 行。
- 核对要点：
  - ① 构造：单文件 `CsvOHLCVAdapter(path, symbol="NQZ30")` 与映射 `{"NQ": path}` 行为一致；`roots` 升序、`source=="csv"`、默认乘数 `{"MNQ":2.0,"NQ":20.0,"MES":5.0,"ES":50.0}` 且可覆盖；构造不读文件；构造错误全 `bad_ohlcv`；
  - ② 解析：三种时间戳格式归一化为 `...Z`；表头别名 `ts_event`/`timestamp`/`datetime`、大小写与空白、乱序、额外列、BOM；平 bar 与 `volume=0` 合法；`get_bars` 过滤闭区间且 `ts <= as_of`、升序；返回新 list 与新 dict、恰 6 键、OHLCV 为 float；
  - ③ 坏文件全 `bad_ohlcv`（空文件、仅表头、缺必需列、无别名、歧义、重复列、列数不匹配、空行、非法时间戳（naive/空格+Z/`+01:00`/小数秒/非 00 秒/非法日历/小写 z）、重复与倒序、OHLC 非法、`high<low` 类、负 volume、窗口外非法行整文件校验、不存在/目录/非 UTF-8）；
  - ④ `get_bars` 参数非法（坏/非 str `start`/`end`/`as_of`、`start>end`、未知/空/非 str symbol、未配置 root）→ `bad_ohlcv`；
  - ⑤ 错误统一 `HistoryReviewError`、`code=="bad_ohlcv"`、`detail` 非空、`"bad_ohlcv" in str(err)`；全新解释器先导入 `review.ohlcv` 后错误类同一。
- 证据：`C1-C9-first.log` L11；`EXTRA-first.log` E3（独立 6+2 类坏 CSV 全部 `bad_ohlcv`）。

### AC4 — 防未来函数（截断探针 + leaky adapter + 调用参数 + 返回校验）：**通过**

- 首跑 C4 执行（`C1-C9-first.log` L12，exit 0）：stdout `AC4 PASS`，无 `ERR` 行。
- 核对要点：
  - ① 截断探针（1 笔 trade + 合成 CSV）：`as_of` 之后极端 bar（99999 / 0.001 量级）的 CSV 与篡改/追加/删除 `as_of` 之后 bar 的 CSV 与仅窗口内 bar 的 CSV，三者 `market_data` 规范 JSON 逐字节相同；`excursion.inclusive.max_high`/`min_low` 不受未来 bar 影响；`coverage.data_end <= 各特征 as_of`；
  - ② leaky adapter（忽略 `start`/`end`/`as_of` 全量返回、`source="csv"`）与正常 CSV 适配器 `market_data` 规范 JSON 逐字节相同；无 `source` 属性的通用适配器 → `market_data.source == "adapter"`；
  - ③ 录制适配器：每次调用恰 1 次、参数精确（trade：`(symbol, floor_min(entry_time), exit_time)` 且 `as_of=exit_time`；open_position：`(symbol, floor_min(entry_time), "9999-12-31T23:59:59Z")` 且 `as_of` 同值）；调用顺序 == 特征顺序；`root_unknown`/`root_not_configured` 调用 0 次；
  - ④ 适配器返回非 list/bar 非 dict/缺键/时间戳非法/OHLC 非法/`high<low`/负 volume/重复倒序/未来 bar 本身非法 → 全部 `bad_ohlcv`；适配器抛其它异常 → `bad_ohlcv`；抛 `HistoryReviewError("bad_ohlcv", ...)` 原样传播；
  - ⑤ 静态：`history_review.py` 源码 `visible_bars(` 出现 ≥ 2 次；每个特征 `window.last_bar <= as_of`、每个 `fill_bar_checks[].bar_timestamp <= as_of`。
- 证据：`C1-C9-first.log` L12；`EXTRA-first.log` E3（QA 独立截断探针与 leaky adapter 探针，same sha256 `e1efd2fc7c3cc867`（前 16 位）、len=4299）。

### AC5 — 行情特征语义：**通过**

- 首跑 C5 执行（`C1-C9-first.log` L13，exit 0）：stdout `AC5 PASS`，无 `ERR` 行。
- 核对要点：
  - ① 受控合成探针：LONG/SHORT inclusive/interior 双口径公式、乘数美元（NQ 20 / ES 50 / MNQ 2 / MES 5）、interior 可为负且不钳制、缺口 `bars`/`minutes_span`/`missing_minutes=1` 与缺口分钟 fill `bar_found=false` 四字段 null、平 bar `bar_range_position=null` 且 `in_range=true`、越界 fill `in_range=false` 且 `bar_range_position` 不钳制、ROUND_HALF_UP 边界（`0.00025→0.0003` 点、`×20→0.01` 美元；`0.00015→0.0002` 点、`×20→0.00` 美元）、`multipliers` 覆盖、非 00 秒 `entry_time`/`exit_time` 的 `floor_min` 与 interior 边界；
  - ② 键集合与键序精确：`market_data` 9、`summary` 8、`coverage[]` 8、`features[]` 19、`window` 5、`fill_bar_checks[]` 10、`excursion` 2 + `inclusive`/`interior` 各 7；`label=="engineering_implementation"`、`not_rule_citation==NOT_RULE_CITATION_TEXT`、`as_of_rule==AS_OF_RULE_TEXT`、`no_lookahead is True`、`enabled is True`、`limitations==LIMITATIONS`（12 条逐字符相等）；
  - ③ `summary`/`coverage` 计数与探针一致（`coverage` 仅非 null root、按 root 升序；`bars_used` 为 distinct timestamp 并集；`data_start/data_end` 为 computed 窗口最小/最大）；
  - ④ `no_data` 三原因（`root_unknown`：`root=null`/`multiplier=null`/`as_of=exit_time`/不调用；`root_not_configured`：root 已知/乘数默认/不调用；`no_bars`：调用适配器但窗口无 bar；open_position `as_of=null`）；三者 `window` 为 `null/null/0/null/null`、`excursion` 两窗口 `bars=0` 且 6 项 null、`fill_bar_checks` 全 `bar_found=false` 且其余字段 null；
  - ⑤ 未平仓：`feature_id==position_id=="OPEN-001"`、`kind="open_position"`、`trade_id=null`、`exit_time=null`、`as_of=最后一根可见 bar`、入场前 bar 不计入、inclusive 含入场 bar、interior 不含入场 bar 保留末根、多持仓 `OPEN-001`/`OPEN-002`；
  - ⑥ 特征顺序 = trades 原序 + open_positions 原序；
  - ⑦ 不倒推：仅 `pnl_usd` 变号 → `market_data`/`did_right`/`did_wrong`/`to_confirm` 不变；缺止损交易配极端有利行情 → `did_wrong` 与 L0 相同、`rule_comparison` 全 `unknown`（`pass=0`/`fail=0`）。
- 证据：`C1-C9-first.log` L13；`EXTRA-first.log` E3（QA 独立手算 LONG inclusive `bars=7/min_low=19985/max_high=20030/mfe=30.0/mae=15.0/mfe_usd=600.0/mae_usd=300.0`、interior `bars=5/max_high=20025/mfe=25.0/mfe_usd=500.0`；SHORT inclusive `bars=5/min_low=4960/max_high=5015/mfe=40.0/mae=15.0/mfe_usd=2000.0/mae_usd=750.0`、interior `bars=3/min_low=5004/max_high=5012/mfe=-4.0/mae=12.0/mfe_usd=-200.0/mae_usd=600.0`，与输出逐项相等；`summary` 2/2/0/2/0/4/4/4）。

### AC6 — 模板 / 样例 / CLI stdout / 确定性：**通过**

- 首跑 C6 执行（`C1-C9-first.log` L14，exit 0）：stdout `AC6 PASS`，无 `ERR` 行。
- 核对要点：
  - ① L0 模板 sha256 `a32476c8c9198ea05e0f31d75e97f07a9de501ae24c2bf1365c075e64351c065`（58 行）；L0 样例 sha256 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`（158 行）；
  - ② L2 模板 `templates/history-review-l2.md` 占位符集合恰 25 个（17 + 8）且每项至少 1 次、无未知；11 个 `##` 标题与 7 个 `###` 标题按序（§4.5 清单）；
  - ③ `render_history_markdown(l2)` 自动选 L2 模板与显式 L2 模板逐字节相同；前 20 行含 `信息级别`/`L2`/`已读取`/`不构成投资建议`/`engineering_implementation`；含 `SYN-0001`…`SYN-0006`、`REVIEW-1`…`REVIEW-5`、`Q1`、`Q8`、`§10.1`/`§10.2`、`visible_bars`、`v0.2`、`inclusive`、`interior`、`mfe_points`、`mae_points`、`mfe_usd`、`mae_usd`、`in_range`、`bar_found`、`bar_range_position`、`missing_minutes`、`—`；以 `\n` 结尾；
  - ④ 模板错误：未知占位符（L0/L2）、模板缺失、L2 报告缺 `market_data`/非 dict/`features` 非 list/feature 缺键/`excursion.inclusive` 缺键/`fill_bar_checks` 项缺键/字段类型错 → `template_error`；L0 报告配 L2 模板 → `template_error`；L2 报告配 L0 模板成功且含 9 个 L0 `##` 标题；临时模板 `X {{info_level}} Y\n` → `X L2 Y\n`；
  - ⑤ 样例 `examples/reports/history-review-l2-sample.md`：233 行（80–600）、以 `\n` 结尾、与渲染逐字节一致、关键词齐全、锚点 `summary` 6/6/0/6/0/12/12/12、`coverage` root `["ES","MNQ","NQ"]`、≥1 特征 `missing_minutes>=1`、6 特征 `as_of==exit_time`；不含 `2026-`、本机路径、语料 token；
  - ⑥ CLI：L2 样例命令退出 0、stdout（strip 后）== 冻结 L2 摘要行、`--out-md` 字节 == 样例；L0 `--out-md` stdout == v0.1.0 冻结行；带 `--ohlcv` 不给 `--out-md` → L2 Markdown 全文；带 `--ohlcv` + 2 月期间 → `trades=4` 与 `market_features=4`；`--ohlcv` 格式错误与坏 CSV 退出 2 且 stderr 含 `ERROR: bad_ohlcv:`；
  - ⑦ 确定性：两次 `review_history(..., ohlcv=...)` 规范 JSON 一致、两次 L2 渲染一致、两次 CLI（`--out-json`/`--out-md`）字节一致。
- 证据：`C1-C9-first.log` L14；`EXTRA-first.log` E4（独立复跑：stdout 精确、`cmp` 0、sha256 `ec3698f3…`/`034d6729…`）。

### AC7 — 测试与回归：**通过**

- 首跑 C7 执行（`C1-C9-first.log` L15，exit 0）：stdout `AC7 PASS`，无 `ERR` 行。检查块内部计数（C7 段实际运行，记录在 C7 通过断言中）：全量 passed ≥ 744、`tests/test_history_review.py` passed == 50 且顶层 `def test_` == 31、`tests/test_history_review_l2.py` passed ≥ 25、hostile env 两历史测试 ≥ 75、`hygiene+email` passed == 6；`evals/run_all.py --suite all` 末行 `EVAL_ALL PASS suites=11 passed=\d+ failed=0`；`--out` 字节 == `evals/results/v0.1.0.json`；`--check` 退出 0 且末行 `EVAL_CHECK PASS suites=11 suite=all`；artifact 指标与 main 深度 diff 仅 `files_scanned`；评测报告 3 处数字与 artifact 一致且不残留 138。
- QA 独立复跑计数（`EXTRA-first.log`）：
  - E1 全量：**749 passed, 1 warning in 120.81s**，exit 0，0 skipped（= 669 + 50 + 30）；
  - E2a `tests/test_history_review.py`：**50 passed**，exit 0，0 skipped；
  - E2b `tests/test_history_review_l2.py`：**30 passed**，exit 0，0 skipped；
  - E2c `tests/test_repo_hygiene.py tests/test_email_scan.py`：**6 passed**，exit 0，0 skipped；
  - E2d hostile env 两历史测试：**80 passed**，exit 0，0 skipped；
  - E5 artifact diff：`diff_count=1`，`/suites/compliance/metrics/files_scanned` 138→145；artifact `ok=True`、`summary.passed=429`、`failed=0`、`suites_failed=0`、`suites_total=11`、`files_scanned=145`；`--suite all --check` 退出 0、`EVAL_CHECK PASS suites=11 suite=all`。
- 证据：`C1-C9-first.log` L15；`EXTRA-first.log` E1/E2/E5。

### AC8 — 文档与合规：**通过**

- 首跑 C8 执行（`C1-C9-first.log` L16，exit 0）：stdout `AC8 PASS`，无 `ERR` 行。
- 核对要点：
  - ① `docs/usage/history-review.md` 392 行（≥250）；7 个既有 `##` 标题按序保留；4 个新 `##` 标题齐全；26 个旧关键词 + 30 个新关键词齐全；含 `l2_not_supported` 与 `不再抛出`；不含 `未启用 OHLCV 行情层`；
  - ② `CHANGELOG.md`：`[0.1.0]` 段与 main 字节相同；`[Unreleased]` 段含 `### Added`、L2 条目（含 `history-review`/`L2`/`CsvOHLCVAdapter`/`OHLCV`）、`（暂无）`、不含 `ITER-`、无新版本标题；
  - ③ 公开合规扫描 10 类违规 0（收益承诺词按标记语境、行情方向词零容忍、本机路径、个人邮箱、凭据、新文件字面量、体系隔离、语料 token、哈希文件中文、免责声明）；
  - ④ 新增/改动交付物 0 违规；
  - ⑤ 引用：L2 报告 `rule_comparison`/`review_questions`/`next_checklist` 的 citations 与 L0 相同且为 rubric 既有引用子集；`market_data` 无 `citations`/`source_id`/`rule_id`/`quote` 键；rubric 与 `knowledge/` 无改动；
  - ⑥ fixtures 纯 ASCII、无 `@`/本机路径/语料 token、年份 2030、行数 ≤400、表头与时间戳格式符合 §4.6。
- QA 独立交叉核对（`EXTRA-first.log` E6）：`evals/run_all.py --suite compliance` → `SUITE compliance ok=true passed=10 failed=0`，exit 0；`scan_compliance` → `files_scanned=145`、10 类违规全 0、总违规 0；独立扫描 16 个交付物：本机路径/个人邮箱/凭据/收益承诺词/禁用行情方向词 0 命中；3 个 CSV 纯 ASCII；L2 样例/模板/fixtures 无 `2026-`。
- 证据：`C1-C9-first.log` L16；`EXTRA-first.log` E6。

### AC9 — QA 与审校证据：**首跑不通过（预期 pending）**

- 首跑 C9 执行（`C1-C9-first.log` L23，exit 1）：`AC9 FAIL errors=6`；6 条 ERR（L17–L22）为：QA 测试报告未落盘（1）、领域审校报告未落盘（1）、合规审校报告未落盘（1）、上述 3 文件不在待提交文件集合（3）。
- 已满足的子项：QA 测试计划（187 行，含 `AC1`）；QA raw 目录存在且含 `C1-C9-first.log`（在待提交集合）；本报告首版落盘后即满足 QA 报告 ≥20 行、含「通过」与 `AC1`…`AC9`。
- 未满足的子项（均为独立审校角色职责，QA 不代签）：领域审校报告、合规审校报告未落盘/未进待提交集合；待两位审校落盘后终态复跑，按 C9 机检口径核对其行数与最终结论段（含「通过」、不含「不通过」、含 `驳回：0`、全文无 `最终结论：不通过` 与非零 `驳回：N`、必需关键词）。
- 证据：`C1-C9-first.log` L17–L23；`docs/testing/ITER-20261229-10-history-review-l2-raw/C1-C9-first.log`。

## 4. 独立补充验证（首跑，`EXTRA-first.log`）

| 编号 | 命令 / 方法 | 实测结果 | 退出码 | 日志行 |
|---|---|---|---|---|
| EXTRA-E1 | `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | **749 passed, 1 warning in 120.81s**，0 skipped（阈值 ≥744；669+50+30=749） | 0 | L8–L28 |
| EXTRA-E2a | `env -u XINSHEN_CORPUS_DIR ... pytest -q -p no:cacheprovider tests/test_history_review.py` | **50 passed**，0 skipped | 0 | L31–L42 |
| EXTRA-E2b | `... pytest -q -p no:cacheprovider tests/test_history_review_l2.py` | **30 passed**，0 skipped（≥25） | 0 | L45–L56 |
| EXTRA-E2c | `... pytest -q -p no:cacheprovider tests/test_repo_hygiene.py tests/test_email_scan.py` | **6 passed**，0 skipped | 0 | L59–L70 |
| EXTRA-E2d | `env XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder ... pytest -q -p no:cacheprovider tests/test_history_review.py tests/test_history_review_l2.py` | **80 passed**，0 skipped | 0 | L73–L85 |
| EXTRA-E3 | 自写 `/tmp/qa10_extra_probe.py`（2030 合成 + 临时目录）：截断探针、leaky adapter、LONG/SHORT 手算 MFE/MAE、坏 CSV、`ohlcv=[]`、L0 sha256 | **32 项 PASS，`E3_PROBE ALL PASS`**；截断与 leaky `market_data` sha256 前 16 位均 `e1efd2fc7c3cc867`；LONG/SHORT 手算逐项命中；坏 CSV 6 类 + 不存在文件 + 经 `review_history` 全 `bad_ohlcv`；`ohlcv` 5 类非适配器全 `bad_ohlcv`；L0 sha256 `1e4587b9…`/`8ed907f2…` 不变 | 0 | L88–L121 |
| EXTRA-E4a | L2 样例 CLI 命令（3 个 `--ohlcv`，`--out-md` 临时文件） | stdout 精确匹配冻结 L2 摘要行（`E4A_STDOUT_MATCH=yes`）；`cmp` 样例退出 0；sha256 均 `ec3698f3c45e7df4b8b3e9076b675b5a5aa3e7a2cc36dcae610e07b7db4632ec` | 0 | L123–L130 |
| EXTRA-E4b | 两次 CLI 运行（`--out-json`/`--out-md`） | 两跑 JSON sha256 均 `034d6729…`、MD 均 `ec3698f3…`；JSON/MD/stdout `cmp` 全退出 0 | 0 | L132–L144 |
| EXTRA-E4c | 7 类坏 `--ohlcv`（缺 `=`、空 PATH、空 ROOT、未知 ROOT、重复 ROOT、不存在文件、仅表头 CSV） | 全部 `exit=2` 且 stderr 含 `ERROR: bad_ohlcv:`（7/7 `BAD_CASE_*_OK=yes`） | 0 | L146–L158 |
| EXTRA-E5a | `python3 /tmp/qa10_e5_diff.py`（artifact vs main 深度 diff） | `diff_count=1`：仅 `/suites/compliance/metrics/files_scanned` 138→145；`ok=True`、`passed=429`、`failed=0`、`suites_failed=0`、`suites_total=11` | 0 | L160–L166 |
| EXTRA-E5b | `env -u XINSHEN_CORPUS_DIR python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json` | 末行 `EVAL_CHECK PASS suites=11 suite=all` | 0 | L168–L170 |
| EXTRA-E6a | `env -u XINSHEN_CORPUS_DIR python3 evals/run_all.py --suite compliance` | `SUITE compliance ok=true passed=10 failed=0` | 0 | L172–L174 |
| EXTRA-E6b | `python3 /tmp/qa10_e6_scan.py`（`scan_compliance` + 独立交付物扫描） | `files_scanned=145`；10 类违规全 0；独立扫描 16 交付物 0 命中、3 CSV 纯 ASCII、无 `2026-` | 0 | L176–L192 |

## 5. 被测文件指纹（首跑执行时）

| 文件 | 行数 | 字节 | sha256（前 16 位） |
|---|---|---|---|
| `src/premise_distill/review/ohlcv.py` | 305 | — | `8878a1bb583779e2` |
| `src/premise_distill/review/history_review.py` | 2,692 | — | `225e14211d275497` |
| `src/premise_distill/review/__init__.py` | 52 | — | `d2c4761690b32fe6` |
| `templates/history-review-l2.md` | 84 | 1,596 | `e6fd30b3aad81945` |
| `templates/history-review.md` | 58 | — | `a32476c8c9198ea0`（= REQ 冻结值） |
| `tests/test_history_review_l2.py` | 2,167 | — | `d6abfbfc7301052f` |
| `tests/test_history_review.py` | 1,354 | — | `70350c965b8b52d8` |
| `tests/fixtures/synthetic/ohlcv_nq_synthetic.csv` | 83 | — | `67deafa44d2e2f4d` |
| `tests/fixtures/synthetic/ohlcv_es_synthetic.csv` | 63 | — | `a66297cb756e05dd` |
| `tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv` | 34 | — | `56ddfab1b52c07d6` |
| `examples/reports/history-review-l2-sample.md` | 233 | 23,075 | `ec3698f3c45e7df4` |
| `examples/reports/history-review-sample.md` | 158 | — | `8ed907f208a2678e`（= REQ 冻结值） |
| `docs/usage/history-review.md` | 392 | 56,633 | `aed379672c555fd3` |
| `CHANGELOG.md` | 108 | — | `177f20918cb2a013` |
| `docs/evals/eval-report-v0.1.md` | 231 | — | `2c034550cde9cd1f` |
| `evals/results/v0.1.0.json` | 363 | 9,838 | `047304a3ca156180` |

- 仓库外数据：QA 未读取/复制任何真实行情或真实交割单；全部合成数据为仓库内 `evals/seed/synthetic_ledger.csv`、`tests/fixtures/synthetic/ohlcv_*_synthetic.csv` 与 `/tmp` 临时目录内 2030 年合成记录。

## 6. 遗留与说明

1. **AC9 首跑 pending → 终态通过**：QA 测试报告由 QA 在首跑后撰写、两份审校报告由独立审校角色并发撰写；首跑 C9 的 6 条 ERR 均属证据文件待落盘/待提交的预期中间态，不是构建缺陷。终态复跑已确认 AC9 PASS（§7）。
2. **审校结论不由 QA 代签**：本报告不预判、不代签领域审校与引用/合规审校的内容结论；终态复跑只按 C9 机检口径核对文件存在、行数、必需关键词与最终结论段格式，并记录审校文件的路径/行数/字节/sha256。
3. **独立补充探针**：EXTRA-E3 的自写脚本位于 `/tmp`（未入仓库），其逻辑与仓库测试代码独立；首跑与终态均 32 项断言全 PASS，与 C2–C5 检查块结果相互印证。
4. **文件指纹时点**：§5 指纹取自首跑执行时；终态复跑前后重新核对与 §5 逐项一致（交付物未被修改）；若日后构建或文档角色改动任何交付物字节，原签字失效，需重跑 §5.1。
5. **未发现问题项**：首跑 AC1–AC8 无 `ERR` 行、无失败子项；终态 AC1–AC9 全 PASS、无 `ERR` 行；EXTRA-E1–E6 首跑与终态全部通过。
6. **写后复检**：本报告终态写定后整块重跑冻结检查块，见 §7「写后复检」与 `C1-C9-final-postwrite.log` / `C1-C9-final-postwrite-2.log`。

## 7. 终态复跑（审校报告落盘后）

- **状态**：**已完成**（由 Leader 在两位独立审校报告落盘后通知触发；QA 未代写、未代签审校报告）。
- **触发与时间线（2026-12-29，UTC+8）**：
  - 23:11:30 首跑 `bash /tmp/req10_check.sh` → `C1-C9-first.log`（27 行，exit_code=1：AC1–AC8 PASS、AC9 FAIL errors=6，6 条 ERR 均为 QA 报告/两份审校报告未落盘或未进待提交集合）；
  - 23:16:01–23:18:34 首跑独立补充 EXTRA-E1–E6 → `EXTRA-first.log`（194 行，全过）；23:20 本报告首版落盘并回报 Leader；
  - 23:27:47 终态整块复跑 `bash /tmp/req10_check.sh` → `C1-C9-final.log`（22 行 / 1,159 字节 / sha256 `d7b074b87e72c20d9a3a075986241560c86698daac61a608db33e935ab03858a`，exit_code=0）；
  - 23:30:37–23:33:10 终态独立补充 EXTRA-E1–E6 → `EXTRA-final.log`（194 行 / 13,251 字节 / sha256 `e379e80e2d13befbf67e8ab99593dcfb30452b426e8548410f2e0313afdb4e55`，全过）；
  - 23:33 起更新本报告；报告终态写定后做写后复检（见本节末「写后复检」）。
- **冻结输入复核**：终态复跑前按 REQ 重新提取 §5.1 唯一 ```bash 块到 `/tmp/req10_check.sh`：REQ 3,226 行 / 260,542 字节 / sha256 `b39b4feb1725f96daeec63d58bd329a856442e9817c1caeaa23f41adf8c9a425`；检查块 2,661 行 / 138,730 字节 / sha256 `2e120f0871a02641b7ab364775d9e85152e7d5ff4d708533a3bd2db5766d2795`；`bash -n` 通过；与首跑指纹逐字符一致，未改一字。
- **审校证据（终态，C9 机检口径；QA 仅核对文件存在/行数/关键词/结论段，不代签内容结论）**：
  - 领域审校 `docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md`：87 行 / 17,550 字节 / sha256 `0ee2a964377da00132001ba6e2e986a8d62f75d7fc86ec1a0e47da66767c8caf`；末行「最终结论：通过；驳回：0（阻塞项 0 条）」；
  - 合规审校 `docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md`：96 行 / 24,701 字节 / sha256 `b559f167a10301faaaeb3e00708bd5e7f6fa3a6ae5406d5e46ec5422fec97a50`；末行「最终结论：通过；驳回：0（阻塞项 0 条）」；
  - C9 段对两份报告的机检（≥20 行、最终结论段含「通过」/不含「不通过」/含 `驳回：0`、全文无 `最终结论：不通过` 与非零 `驳回：N`、必需关键词）全部通过（`C1-C9-final.log` L18 `AC9 PASS`，无 `ERR` 行）。
- **FULL-BLOCK 终态（`C1-C9-final.log` L10–L21，`exit_code=0`，无 `ERR` 行）**：`AC1 PASS`、`AC2 PASS`、`AC3 PASS`、`AC4 PASS`、`AC5 PASS`、`AC6 PASS`、`AC7 PASS`、`AC8 PASS`、`AC9 PASS`，末行 `ALL CHECKS PASS (AC1-AC9)`。AC1–AC8 的输出与计数与首跑逐字一致（无状态变化）；AC9 由 `FAIL errors=6` 转为 `PASS`，首跑 6 条证据待落盘 ERR 全部消除。
- **独立补充终态（`EXTRA-final.log`）**：E1 全量 pytest `749 passed, 1 warning in 120.18s`、exit 0、0 skipped；E2a `tests/test_history_review.py` `50 passed`；E2b `tests/test_history_review_l2.py` `30 passed`；E2c `tests/test_repo_hygiene.py tests/test_email_scan.py` `6 passed`；E2d hostile env 两历史测试 `80 passed`（全部 exit 0、0 skipped）；E3 独立探针 32 项全 PASS（截断探针与 leaky adapter `market_data` sha256 前 16 位仍 `e1efd2fc7c3cc867`、len=4299；LONG/SHORT 手算逐项一致；坏 CSV 全 `bad_ohlcv`；`ohlcv` 5 类非适配器全 `bad_ohlcv`；L0 sha256 `1e4587b9…`/`8ed907f2…` 不变）；E4 L2 样例命令 stdout 精确匹配、`cmp` 0、sha256 `ec3698f3…`（233 行）；两跑 JSON sha256 `034d6729…`/MD `ec3698f3…`、`cmp` 全 0；7 类坏 `--ohlcv` 全 exit 2 + `ERROR: bad_ohlcv:`；E5 artifact diff 仅 `files_scanned` 138→145、`--suite all --check` 退出 0 `EVAL_CHECK PASS suites=11 suite=all`；E6 `SUITE compliance ok=true passed=10 failed=0`、`scan_compliance` `files_scanned=145` 10 类违规 0、16 个交付物独立扫描 0 命中。
- **首跑/终态差异**：仅 AC9（`FAIL errors=6` → `PASS`，exit_code 1 → 0）；其余 AC 与 EXTRA 计数一致；交付物指纹与 §5 逐项一致（未被修改）；待提交集合因 QA 报告/raw 日志与两份审校报告落盘而增加，均被 C1/C9 接受。
- **写后复检（POSTWRITE-C9）**：报告终态写定（V1：258 行 / 42,870 字节 / sha256 `20a6e39fed77c548317ac069df04dced2131c043f828bf11c3b4489befaa1751`）后整块重跑冻结检查块 → `docs/testing/ITER-20261229-10-history-review-l2-raw/C1-C9-final-postwrite.log`（21 行 / 1,049 字节 / sha256 `ee3284514a78ef36578f1f5b35b32f78ffcfceea1b7c31e016238c8e8d9cf619`，`exit_code=0`，`AC1–AC9` 全 PASS、末行 `ALL CHECKS PASS (AC1-AC9)`，执行时报告指纹见该日志头部 L5）。随后在本报告补记本段结果（报告字节更新；终版指纹以 `C1-C9-final-postwrite-2.log` 头部 `report_sha256` 为准）并整块重跑冻结检查块 → `docs/testing/ITER-20261229-10-history-review-l2-raw/C1-C9-final-postwrite-2.log`；终版字节的复检结果以该日志为准。

## 8. 证据路径与留存

- 测试计划：`docs/testing/ITER-20261229-10-history-review-l2-test-plan.md`（187 行 / 32,780 字节）
- 测试报告：`docs/testing/ITER-20261229-10-history-review-l2-test-report.md`（本文件）
- 原始日志目录：`docs/testing/ITER-20261229-10-history-review-l2-raw/`
  - `C1-C9-first.log`（27 行 / 1,356 字节 / sha256 `4bfa2a9e395508646bdbfa29f585f2890a171880b32ca2d693c250082a5a1d0d`）：首跑整块，exit_code=1（AC1–AC8 PASS、AC9 FAIL errors=6）
  - `EXTRA-first.log`（194 行 / 13,251 字节 / sha256 `31e148d41be48c359681c40ea65dec18abc5934b6eacc6c22b7939729db19994`）：首跑独立补充 E1–E6，全过
  - `C1-C9-final.log`（22 行 / 1,159 字节 / sha256 `d7b074b87e72c20d9a3a075986241560c86698daac61a608db33e935ab03858a`）：终态整块复跑，exit_code=0、AC1–AC9 全 PASS、末行 `ALL CHECKS PASS (AC1-AC9)`
  - `EXTRA-final.log`（194 行 / 13,251 字节 / sha256 `e379e80e2d13befbf67e8ab99593dcfb30452b426e8548410f2e0313afdb4e55`）：终态独立补充 E1–E6，全过
  - `C1-C9-final-postwrite.log`（21 行 / 1,049 字节 / sha256 `ee3284514a78ef36578f1f5b35b32f78ffcfceea1b7c31e016238c8e8d9cf619`，exit_code=0）与 `C1-C9-final-postwrite-2.log`：报告写定后的 `POSTWRITE-C9` 整块复检日志（见 §7 末条；最终报告字节以 `-postwrite-2.log` 头部记录的 `report_sha256` 为准）
  - `reviews-poll.log`：未生成（终态复跑由 Leader 通知触发，无轮询等待）
- 日志规范：原始命令输出原样保存，不裁剪、不改写、不伪造；本报告与日志不写本机绝对路径（仓库相对路径与 `/tmp` 临时路径除外）、个人邮箱、凭据或禁用词字面量；不代签 Leader 终验、不代签独立审校结论。
