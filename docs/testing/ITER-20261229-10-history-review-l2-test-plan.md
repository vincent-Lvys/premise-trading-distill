# ITER-20261229-10-history-review-l2 测试计划（Iteration 10）

- 迭代 ID：`ITER-20261229-10-history-review-l2`（代码 / 评测 / 文档迭代：历史复盘 L2 — 读取本地 OHLCV 行情）
- 需求 ID：`REQ-20261229-10-history-review-l2`（文档：`docs/requirements/REQ-20261229-10-history-review-l2.md`，**AC 已冻结 v1.2**；REQ 3,226 行 / 260,542 字节 / sha256 `b39b4feb1725f96daeec63d58bd329a856442e9817c1caeaa23f41adf8c9a425`）
- 独立测试/QA：`qa-iter10`（独立测试/QA 角色；非构建角色，未参与本迭代任何实现）
- 计划撰写日期：2026-12-29（先于首跑撰写）
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），分支 `iter/ITER-20261229-10-history-review-l2`
- 被测 HEAD：`6ee2dcf375058f26e6f43a696503cf9f500f7987`（main 同为 `6ee2dcf`；Iteration 10 交付物为当前工作区未提交改动 + 新文件）
- 冻结 AC 版本：REQ v1.2（AC1–AC9；检查命令 C1–C9 见 REQ §5.1，唯一 ```bash 代码块位于 REQ L485 围栏–L3147 围栏，正文 L486–L3146，**2,661 行 / 138,730 字节 / sha256 `2e120f0871a02641b7ab364775d9e85152e7d5ff4d708533a3bd2db5766d2795`**、`bash -n` 通过；独立提取，未改一字）
- 独立审校：领域审校 `domain-review-iter10`（`docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md`）、引用/合规审校 `compliance-review-iter10`（`docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md`）——由独立审校角色出具，QA 不代签、不代写
- 原始日志目录：`docs/testing/ITER-20261229-10-history-review-l2-raw/`

## 1. 测试范围与范围外

**测试范围**：按 `REQ-20261229-10-history-review-l2` v1.2 §5 冻结 AC 表（AC1–AC9）与 §5.1 检查命令（C1–C9），在仓库根独立执行：

1. 从 REQ §5.1 原样提取唯一 ```bash 代码块到 `/tmp/req10_check.sh`（Python 按 Markdown 围栏解析，唯一 bash 块 → 闭合围栏；核对 2,661 行 / 138,730 字节 / sha256 `2e120f08…` / `bash -n` 通过），不修改任何字符；
2. 首跑整块：`bash /tmp/req10_check.sh`（`</dev/null`，带 `timeout`），记录完整 stdout/stderr 与退出码，保存到 `docs/testing/ITER-20261229-10-history-review-l2-raw/C1-C9-first.log`；**首跑预期**：AC1–AC8 全部 PASS，AC9 因 QA 测试报告、QA raw 目录与两份审校报告尚未落盘/未进待提交集合而 FAIL（审校角色并发进行中），如实记录为中间态，不伪造 AC9 PASS；
3. 独立补充验证（不依赖仓库测试代码；脚本写 `/tmp`，不进仓库），保存到 `EXTRA-first.log` / `EXTRA-final.log`：
   - `EXTRA-E1`：独立全量 pytest（`env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`），记录 passed/failed/skipped；预期 749 passed、0 skipped（基线 669 + 历史 50 + L2 30）；
   - `EXTRA-E2`：单文件复跑 `tests/test_history_review.py`（预期 50 passed）、`tests/test_history_review_l2.py`（预期 30 passed）、`tests/test_repo_hygiene.py tests/test_email_scan.py`（预期 6 passed）；hostile env `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下两个历史测试文件合计 80 passed；均 0 skipped；
   - `EXTRA-E3`：独立防未来函数与口径探针（自写脚本，只用 `tmp_path` 合成 2030 年数据）：截断探针（仅窗口内 CSV vs 窗口+极端未来 bars CSV → 同一笔 trade 的 `market_data` 规范 JSON 完全一致）；leaky adapter（忽略 `as_of` 返回全量）与正常 CSV 适配器 `market_data` 一致；独立手算 LONG/SHORT 的 inclusive/interior MFE/MAE 与乘数美元并比对输出；坏 CSV（缺列/非递增/非 UTC 偏移/非 00 秒/负 volume 等）全部 `bad_ohlcv`；`ohlcv=[]` → `bad_ohlcv`（非 `l2_not_supported`）；L0 报告规范 JSON sha256 仍为 `1e4587b9…`、L0 样例 sha256 仍为 `8ed907f2…`；
   - `EXTRA-E4`：CLI 独立复跑：L2 样例命令（3 个 `--ohlcv`）stdout 摘要行精确匹配与样例文件 sha256/逐字节比对；两次运行（`--out-json`/`--out-md`）字节一致；`--ohlcv` 坏格式（`NQ`、`NQ=`、`=x`、`XYZ=x`、重复 `NQ`）退出 2 且 stderr 含 `ERROR: bad_ohlcv:`；
   - `EXTRA-E5`：`evals/results/v0.1.0.json` 与 `git show main:evals/results/v0.1.0.json` 的 JSON 深度 diff 仅 `suites.compliance.metrics.files_scanned` 138→145；`env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json` 退出 0；
   - `EXTRA-E6`：合规独立复核：`evals/run_all.py --suite compliance` 与 `scan_compliance` 口径确认 10 类违规 0、files_scanned=145；独立扫描新增/改动交付物无本机绝对路径片段/真实行情/真实交割单/个人邮箱/凭据/禁用词正向/禁用行情方向词字面量；
4. 原始输出保存到 `...-raw/C1-C9-first.log`（首跑）与 `...-raw/C1-C9-final.log`（QA 报告与两位审校报告落盘后整块复跑）；报告定稿后按 C9 段原样截取做 `POSTWRITE-C9` 写后复检并追加到 `C1-C9-final.log`；
5. 出具本测试计划与测试报告 `docs/testing/ITER-20261229-10-history-review-l2-test-report.md`（≥20 行，含「通过」与 `AC1`…`AC9`）。

**范围外**：

1. 不实现、不修复任何产品代码、模板、样例、文档、测试、fixture 或评测结果；不修改 `src/`、`knowledge/`、`templates/`、`examples/`、`tests/`、`evals/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/usage/`、`CHANGELOG.md`。
2. 不代替领域审校与引用/合规审校出具审校报告、不代签审校结论；不签 Leader 终验。
3. 不执行任何 Git 写操作（`add`/`commit`/`branch`/`checkout`/`push`/`tag`/`stash` 等）；不读取、复制、改写仓库外真实行情、真实交割单或个人数据；不联网；不伪造命令输出或退出码。
4. 不修改冻结 AC 或放宽阈值；发现 AC 缺陷交需求/产品角色走变更记录；发现实现缺陷交 Leader 派构建修复后由 QA 全量复测。

## 2. 测试环境与前置条件

| 项 | 值 |
|---|---|
| 平台 | WSL2 Linux，bash |
| Python / pytest / git | Python 3.12.3；pytest 9.2.0；git 2.43.0 |
| 分支 / HEAD | `iter/ITER-20261229-10-history-review-l2` / `6ee2dcf375058f26e6f43a696503cf9f500f7987`（main `6ee2dcf`） |
| 工作区状态（执行前） | 12 项已跟踪文件修改（`CHANGELOG.md`、`docs/development-plan.md`、`docs/evals/eval-report-v0.1.md`、`docs/usage/history-review.md`、`evals/results/v0.1.0.json`、`src/premise_distill/review/__init__.py`、`src/premise_distill/review/history_review.py`、`tests/test_history_review.py` 等）与 11 项新增未跟踪文件（REQ、迭代记录、`ohlcv.py`、L2 模板/样例/测试、3 个 CSV fixtures 等）；执行前待提交文件集合 291 个 |
| 交付物（执行前实测行数） | `src/premise_distill/review/ohlcv.py` 305 行；`history_review.py` 2,692 行；`review/__init__.py` 52 行；`templates/history-review-l2.md` 84 行；`templates/history-review.md` 58 行；`tests/test_history_review_l2.py` 2,167 行；`tests/test_history_review.py` 1,354 行；`tests/fixtures/synthetic/ohlcv_{nq,es,mnq}_synthetic.csv` 83/63/34 行；`examples/reports/history-review-l2-sample.md` 233 行；`examples/reports/history-review-sample.md` 158 行；`docs/usage/history-review.md` 392 行；`CHANGELOG.md` 108 行；`docs/evals/eval-report-v0.1.md` 231 行；`evals/results/v0.1.0.json` 363 行 |
| 语料根 | 本迭代 L2 引擎与测试**不读取** `$XINSHEN_CORPUS_DIR`（检查块 pytest 子进程显式 `env -u XINSHEN_CORPUS_DIR`）；QA 不读取/复制任何仓库外行情或交割单 |
| 依赖 | 仅 Python 标准库 + `premise_distill`；`pyproject.toml` `dependencies = []`；CI 仍 `python -m pip install pytest PyYAML`；无网络/LLM 第三方模块；无需联网 |
| 基线 | 既有基线 669 passed + `tests/test_history_review.py` 50 + `tests/test_history_review_l2.py` ≥30 → 预期全量 749 passed、0 skipped |
| 首跑时审校状态 | `docs/reviews/` 下无 `ITER-20261229-10-*` 审校文件（两位审校并发进行中） |

**执行前置**：`cd "$(git rev-parse --show-toplevel)"`；所有 Python 命令带 `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1` 与 `-p no:cacheprovider`；结束前确认仓库内无 QA 运行新增的 `__pycache__`/`.pytest_cache`（检查块自身使用 `PYTHONDONTWRITEBYTECODE=1` 与 `mktemp -d`）。

**执行顺序**：写本计划 → 独立提取检查块并核指纹 → 首跑整块（`C1-C9-first.log`）→ EXTRA-E1…E6（`EXTRA-first.log`）→ 写测试报告首版（AC9 如实记待定/FAIL）→ 回报 Leader → 等待两份审校报告落盘（`reviews-poll.log` 记录轮询）→ 终态整块复跑（`C1-C9-final.log`）与 EXTRA 终态（`EXTRA-final.log`）→ 更新测试报告并 `POSTWRITE-C9` 复检。

## 3. 判定规则

1. 逐条执行 REQ §5.1 的 C1–C9 原始检查脚本；单条 AC 内全部子检查（`ACn PASS`/无 `ERR` 行/阈值计数 + 人工核对项）满足才判「通过」；任一子项不满足即判「不通过」，不放宽标准、不修改实现、不跳项。
2. 每条 AC 记录：实际执行命令（C 编号与脚本原文，见原始日志）、退出码、关键计数/阈值对照、证据路径（原始日志章节与行号）。
3. 不采信「已通过」等无证据表述；命令退出码以真实执行结果为准（`0` 通过，非 0 需逐条解释）。
4. 数字阈值以 REQ v1.2 为准：
   - **AC1**：交付物齐备（`ohlcv.py`、`history_review.py`、`review/__init__.py`、`templates/history-review-l2.md`、`tests/test_history_review_l2.py`、`tests/test_history_review.py`、3 个 CSV fixtures、`examples/reports/history-review-l2-sample.md`、`docs/usage/history-review.md`、`CHANGELOG.md`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`；L0 模板与 L0 样例仍在）；review 包源码 AST 仅标准库 + `premise_distill`，无网络/LLM/`openpyxl`/`pandas`/`xlrd`/`numpy`/`yaml`；`ohlcv.py` 顶层不导入 `history_review`；`ohlcv.__all__` 恰 4 名字；`ROOT_SYMBOLS`/`DEFAULT_MULTIPLIERS`/`symbol_root` 口径正确；全新解释器先导入 `review.ohlcv` 与 `from premise_distill.review import CsvOHLCVAdapter, OHLCVAdapter, visible_bars` 均成功；4 个签名精确；`pkg.__all__` 6 名字、`__dir__()`；`CsvOHLCVAdapter` 满足 `isinstance(..., OHLCVAdapter)`；两个 CLI `--help`；`pyproject.toml`/`ci.yml` 未变；`git diff main --name-only` 未改授权外文件；待提交集合无 `data/`/`.env`/密钥/媒体/`.raw.txt`/`transcripts*/discord/notion/corpus/cleaned/`/`token`/`@`/`.sqlite/.db`；个人交割单文件名仅 `tests/fixtures/synthetic/`；3 个 CSV fixtures 纯 ASCII。
   - **AC2**：`review_history(SEED)` 20 键同序、`info_level="L0"`、`market_data_read=false`、无 `market_data`；L0 规范 JSON sha256 `1e4587b9b56e5982d615fa7e1112ffd85c815d183f5ff99c919afce0b28f7e43`；L0 Markdown sha256 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`、158 行；L2 报告 21 键（L0 20 键同序 + `market_data`）、`info_level="L2"`、`market_data_read=true`、冻结文本逐字符相等、`ohlcv_interface` 6 键（`supported=true`、`version="v0.2"`、`no_lookahead_required=true`、`notice=OHLCV_NOTICE_L2`）；13 个 L0 字段与同输入 L0 规范 JSON 逐字节相等；校验顺序与错误码（`bad_context` → `bad_ohlcv` → `bad_rubric` → `bad_period` → ledger；`ohclv=[]` 等 8 类非适配器 → `bad_ohlcv` 且非 `l2_not_supported`；坏 ledger + 适配器调用 0 次）；L2 JSON/MD 不含 `2026-`、本机绝对路径片段、语料目录名 token。
   - **AC3**：`CsvOHLCVAdapter` 构造（单文件/映射、`roots` 升序、`source=="csv"`、默认/覆盖乘数、构造不读文件、构造错误全 `bad_ohlcv`）；解析（3 种时间戳格式归一化、表头别名/大小写/空白、乱序/额外列/BOM、平 bar、`volume=0`、过滤含等号且 `<= as_of`、返回新 list/dict 6 键）；坏 CSV 全部 `bad_ohlcv`（空/仅表头/缺列/重复列/歧义/列数不匹配/空行/非法时间戳/重复倒序/OHLC 非法/负 volume/窗口外非法行/不存在/目录/非 UTF-8）；`get_bars` 参数非法全 `bad_ohlcv`；错误统一 `HistoryReviewError(code="bad_ohlcv")`、detail 非空；全新解释器先导入 `review.ohlcv` 后错误类一致。
   - **AC4**：截断探针三次 CSV 变体 `market_data` 规范 JSON 逐字节相同；leaky adapter 与正常 CSV 适配器 `market_data` 逐字节相同；无 `source` 适配器 → `source=="adapter"`；录制适配器调用恰 1 次、参数精确（trade：`(symbol, floor_min(entry_time), exit_time)`、`as_of=exit_time`；open_position：`(symbol, floor_min(entry_time), "9999-12-31T23:59:59Z")`、`as_of="9999-12-31T23:59:59Z"`）；调用顺序 == 特征顺序；`root_unknown`/`root_not_configured` 调用 0 次；适配器返回校验全 `bad_ohlcv`；源码 `visible_bars(` ≥ 2 次；`window.last_bar <= as_of`、`fill_bar_checks[].bar_timestamp <= as_of`。
   - **AC5**：受控合成探针：LONG/SHORT inclusive/interior MFE/MAE 公式、乘数美元（NQ 20 / ES 50 / MNQ 2 / MES 5）、interior 可负不钳制、缺口 `missing_minutes=1`、缺口分钟 fill `bar_found=false` 四字段 null、平 bar `bar_range_position=null`、越界不钳制、ROUND_HALF_UP 边界（`0.00025→0.0003` 点、`×20→0.01` 美元；`0.00015→0.0002` 点、`×20→0.00` 美元）、`multipliers` 覆盖、非 00 秒 `floor_min` 与 interior 边界；键集合与键序精确（`market_data` 9 / `summary` 8 / `coverage[]` 8 / `features[]` 19 / `window` 5 / `fill_bar_checks[]` 10 / `excursion` 2+7+7）；`label`/`not_rule_citation`/`as_of_rule`/`limitations` 12 条逐字符相等；`summary`/`coverage` 计数一致；`no_data` 三原因；未平仓 `OPEN-001`/`OPEN-002`；特征顺序；不倒推（盈亏翻转、缺止损 + 极端行情 → `did_right`/`did_wrong`/`to_confirm`/`rule_comparison` 不变，`pass=0`/`fail=0`）。
   - **AC6**：L0 模板 sha256 `a32476c8c9198ea05e0f31d75e97f07a9de501ae24c2bf1365c075e64351c065`（58 行）；L0 样例 sha256 `8ed907f2…`（158 行）；L2 模板 25 占位符（17+8）各至少 1 次、无未知；11 个 `##` + 7 个 `###` 标题按序；自动选 L2 模板 == 显式 L2 模板；首屏 20 行 5 关键词；样例 80–600 行、以 `\n` 结尾、与渲染逐字节一致、含全部要求关键词与锚点（`summary` 6/6/0/6/0/12/12/12、`coverage` root `["ES","MNQ","NQ"]`、≥1 特征 `missing_minutes>=1`、6 特征 `as_of==exit_time`）；不含 `2026-`/本机路径/语料 token；CLI 摘要行精确、`--out-md` 字节一致、L0 摘要行不变、2 月期间 `trades=4 market_features=4`、`--ohlcv` 格式错误/坏 CSV 退出 2 且 stderr 含 `ERROR: bad_ohlcv:`；确定性两跑字节一致；模板错误全 `template_error`。
   - **AC7**：全量 pytest 退出 0、`failed==0`、`skipped==0`、`passed >= 744` 且 `passed == 669 + 50 + l2_passed`；`tests/test_history_review.py` passed == 50、顶层 `def test_` == 31、授权 diff（删/增各 ≤6，各含指定断言）；`tests/test_history_review_l2.py` passed ≥ 25、0 skipped、关键字/正则/禁用词；hostile env 两历史测试 ≥ 75 passed、0 skipped；hygiene+email passed == 6；`evals/run_all.py --suite all` 末行 `EVAL_ALL PASS suites=11 passed=\d+ failed=0`、`--out` 字节 == artifact、`--check` 退出 0 且末行 `EVAL_CHECK PASS suites=11 suite=all`；artifact `ok=true`、`summary.passed==429`、`suites_failed==0`、`files_scanned >= 145`、10 类违规 0、`record_review` 指标（`L0`/158 行/`market_data_read=false`/`citations_total=47`）、`determinism` 5 对全 true；与 main 深度 diff 仅 `files_scanned`；`docs/evals/eval-report-v0.1.md` 3 处数字等于 artifact 且不残留 138。
   - **AC8**：`docs/usage/history-review.md` ≥ 250 行、7 个既有 `##` 按序、4 个新 `##`、26 旧关键词 + 30 新关键词、含 `l2_not_supported` 与 `不再抛出`、不含 `未启用 OHLCV 行情层`；`CHANGELOG.md` `[0.1.0]` 与 main 字节相同、`[Unreleased]` 机检项；公开合规扫描 10 类违规 0、`violations=0`；新增/改动交付物 0 违规；引用为 rubric 既有子集、`market_data` 无引用字段、`knowledge/` 无改动；fixtures 纯 ASCII、2030 年、无 `@`/本机路径/语料 token、行数 ≤400、表头与时间戳格式符合 §4.6。
   - **AC9**：QA 测试计划 ≥ 20 行含 `AC1`；QA 测试报告 ≥ 20 行含「通过」与 `AC1`…`AC9`；QA raw 目录非空；领域审校报告 ≥ 20 行且最终结论段含 `通过`、不含 `不通过`、含 `驳回：0`（正则 `驳回\s*[:：]\s*0`）、全文无 `最终结论：不通过` 与非零 `驳回：N`、含 `L2`/`engineering_implementation`/`防未来函数`或`visible_bars`或`as_of`/`MFE`或`MAE`/`inclusive`/`interior`/`倒推`；合规审校报告 ≥ 20 行且同最终结论判定、含 `引用`/`合规`/`真实行情`或`合成`；证据与 §1 表交付物均在待提交文件集合。**证据未落盘即 FAIL；首跑预期 AC9 FAIL 属中间态。**
5. 人工核对项（交付物行数/指纹、样例与 CLI 字节一致性、EXTRA 独立探针）由 QA 独立核对并记录结论；领域审校与引用/合规审校的权威判定由独立审校角色出具，QA 不代签。
6. 证据路径与行号：原始日志 `docs/testing/ITER-20261229-10-history-review-l2-raw/C1-C9-first.log`（首跑）与 `C1-C9-final.log`（终态复跑）对应章节；独立命令结果见 `EXTRA-first.log` / `EXTRA-final.log`。

## 4. 逐条 AC 测试计划（方法 / 命令 / 阈值 / 期望 / 证据 / 判定人）

> 以下 C1–C9 命令原文以 `docs/requirements/REQ-20261229-10-history-review-l2.md` §5.1 为准，在仓库根执行；原始日志：`docs/testing/ITER-20261229-10-history-review-l2-raw/C1-C9-first.log` 与 `C1-C9-final.log`。每个 C 段为检查块内独立 `python3` heredoc，输出 `AC<n> PASS` 或 `AC<n> FAIL errors=<k>` 与 `ERR AC<n>: ...` 行；整块退出码 0 当且仅当 AC1–AC9 全 PASS，末行 `ALL CHECKS PASS (AC1-AC9)`。

### AC1 — 交付物 / API / CLI / 依赖 / 路径卫生 / 未改动文件（C1）

- **测试方法**：执行 C1 段：核对 §1 表全部交付物与 L0 模板/样例；AST 解析 `review` 包源码 import 仅标准库 + `premise_distill`；`ohlcv.py` 顶层不导入 `history_review`、`__all__`/`ROOT_SYMBOLS`/`DEFAULT_MULTIPLIERS`/`symbol_root` 口径；全新解释器导入顺序；4 个签名精确；`pkg.__all__`/`__dir__()`/`isinstance`；两个 CLI `--help`；`pyproject.toml`/`ci.yml`；`git diff main --name-only` 未改动授权外文件；待提交文件集合路径卫生与 3 个 CSV fixtures 纯 ASCII。
- **阈值**：`AC1 PASS`、`errs=0`、退出码 0。
- **期望输出/退出码**：`AC1 PASS`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` AC1 段；`EXTRA-*` E3/E6；交付物文件本身。
- **判定人**：QA `qa-iter10` 执行；Leader 终验。

### AC2 — L2 报告契约与 L0 兼容（C2）

- **测试方法**：执行 C2 段：L0 报告 20 键/冻结文本/规范 JSON sha256/L0 Markdown sha256 与 158 行；L2 报告 21 键/5 个变更字段/L2 冻结文本/`ohlcv_interface`/13 字段与 L0 逐字节相等；校验顺序与错误码组合（含 `ohlcv` 8 类非适配器 → `bad_ohlcv` 且非 `l2_not_supported`；坏 rubric/period/ledger 与适配器调用次数）；L2 JSON/MD 不含 `2026-`、本机路径、语料 token。
- **阈值**：全部探针断言通过；`errs=0`；退出码 0。
- **期望输出/退出码**：`AC2 PASS`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` AC2 段；`EXTRA-*` E3；`tests/test_history_review_l2.py`。
- **判定人**：QA 执行；领域审校复核；Leader 终验。

### AC3 — `CsvOHLCVAdapter` 输入契约与确定性错误（C3）

- **测试方法**：执行 C3 段：构造单文件/映射/乘数覆盖/构造不读文件/构造错误；三种时间戳格式与别名/BOM/乱序/额外列/平 bar/`volume=0`/过滤边界/返回新对象；20+ 类坏 CSV（含窗口外非法行整文件校验）；`get_bars` 参数非法；错误统一 `HistoryReviewError`、detail 非空；全新解释器先导入 `review.ohlcv` 后错误类同一。
- **阈值**：全部探针断言通过；`errs=0`；退出码 0。
- **期望输出/退出码**：`AC3 PASS`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` AC3 段；`EXTRA-*` E3；`tests/test_history_review_l2.py`。
- **判定人**：QA 执行；领域审校复核；Leader 终验。

### AC4 — 防未来函数（截断探针 + leaky adapter + 调用参数 + 返回校验）（C4）

- **测试方法**：执行 C4 段：三次 CSV 变体截断探针 `market_data` 逐字节相同；leaky adapter 与正常适配器一致、通用适配器 `source="adapter"`；录制适配器调用 1 次与参数精确、调用顺序、`root_unknown`/`root_not_configured` 0 次调用；适配器返回非法结构/非法未来 bar 全 `bad_ohlcv`、异常包装；源码 `visible_bars(` 计数与 `window.last_bar <= as_of` 等静态/不变量检查。
- **阈值**：截断探针 0 差异；leaky 0 差异；调用参数 100% 匹配；非法返回 100% `bad_ohlcv`；`errs=0`；退出码 0。
- **期望输出/退出码**：`AC4 PASS`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` AC4 段；`EXTRA-*` E3。
- **判定人**：QA 执行；领域审校复核；Leader 终验。

### AC5 — 行情特征语义（窗口 / 成交核对 / MFE·MAE 双口径 / 乘数美元 / `no_data` / 未平仓 / 不倒推）（C5）

- **测试方法**：执行 C5 段：受控合成探针（LONG/SHORT、inclusive 5/interior 3、负值不钳制、缺口、平 bar、越界不钳制、ROUND_HALF_UP 边界、乘数 20/50/2/5 与覆盖、非 00 秒 `floor_min` 与 interior 边界）；键集合与键序精确、冻结文本与 `limitations` 12 条；`summary`/`coverage` 计数；`no_data` 三原因；未平仓 `OPEN-001`/`OPEN-002`；特征顺序；不倒推探针。
- **阈值**：全部手算期望命中；键序 100% 精确；`limitations` 12 条一致；`errs=0`；退出码 0。
- **期望输出/退出码**：`AC5 PASS`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` AC5 段；`EXTRA-*` E3。
- **判定人**：QA 执行；领域审校复核；Leader 终验。

### AC6 — 模板 / 样例 / CLI stdout / 确定性（C6）

- **测试方法**：执行 C6 段：L0 模板与 L0 样例 sha256/行数；L2 模板 25 占位符与 11+7 标题；自动选 L2 模板 == 显式模板；首屏 20 行 5 关键词；样例行数/逐字节一致/关键词/锚点/禁用内容；模板错误全 `template_error`；CLI 摘要行、`--out-md` 字节一致、L0 摘要行、2 月期间、坏 `--ohlcv` 退出 2；两跑字节一致。
- **阈值**：25 占位符；11+7 标题；首屏 5 关键词；样例逐字节一致；CLI 摘要行精确；两跑字节一致；`errs=0`；退出码 0。
- **期望输出/退出码**：`AC6 PASS`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` AC6 段；`EXTRA-*` E4；`templates/history-review-l2.md`；`examples/reports/history-review-l2-sample.md`。
- **判定人**：QA 执行；合规审校复核；Leader 终验。

### AC7 — 测试与回归（pytest / hostile env / eval 套件 / artifact 刷新 / 授权 diff）（C7）

- **测试方法**：执行 C7 段：全量 pytest（`env -u XINSHEN_CORPUS_DIR`）、`tests/test_history_review.py`（50、顶层 `def test_` 31、授权 diff 机检）、`tests/test_history_review_l2.py`（≥25、关键字/正则/禁用词）、hostile env 两历史测试（≥75）、hygiene+email（6）、`evals/run_all.py --suite all`/`--out`/`--check`、artifact 指标与和 main 的深度 diff（仅 `files_scanned`）、评测报告 3 处数字。
- **阈值**：`total_passed >= 744`；`history == 50`；`l2 >= 25`；hostile 通过；eval `EVAL_ALL PASS`；artifact 仅 `files_scanned` 变化；退出码 0、`errs=0`。
- **期望输出/退出码**：`AC7 PASS`，退出码 `0`（独立 EXTRA 预期 749 passed / 0 skipped）。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` AC7 段；`EXTRA-*` E1/E2/E5；`docs/testing/ITER-20261229-10-history-review-l2-test-report.md`。
- **判定人**：QA 执行；Leader 终验。

### AC8 — 文档与合规（usage / CHANGELOG / 合规扫描 / 引用 / fixtures）（C8）

- **测试方法**：执行 C8 段：`docs/usage/history-review.md` 行数/7+4 标题/26+30 关键词/`l2_not_supported`+`不再抛出`/禁用旧表述；`CHANGELOG.md` `[0.1.0]` 与 main 字节相同、`[Unreleased]` 机检；公开合规扫描 10 类违规计数；新增/改动交付物 0 违规；引用子集与 `market_data` 无引用字段、`knowledge/` 无改动；fixtures 合规。
- **阈值**：`violations=0`；usage 行数与标题/关键词齐备；CHANGELOG 机检通过；fixtures 合规；退出码 0、`errs=0`。
- **期望输出/退出码**：`AC8 PASS`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` AC8 段；`EXTRA-*` E6；`docs/usage/history-review.md`；`CHANGELOG.md`。
- **判定人**：QA 执行；合规审校复核；Leader 终验。

### AC9 — QA 与审校证据（C9）

- **测试方法**：执行 C9 段：QA 测试计划 ≥20 行含 `AC1`；QA 测试报告 ≥20 行含「通过」与 `AC1`…`AC9`；QA raw 目录非空且至少 1 个文件在待提交集合；领域审校与合规审校报告 ≥20 行、最终结论段（最后一条含「最终结论」行起至文末、去 `*`/`_`/反引号）含「通过」/不含「不通过」/含 `驳回：0`、全文无 `最终结论：不通过` 与非零 `驳回：N`、含各自必需关键词；QA/审校证据与 §1 表交付物均在待提交文件集合。
- **阈值**：`violations=0`；QA/审校证据齐备且最终结论=通过/驳回 0；证据未落盘即 FAIL；退出码 0、`errs=0`。
- **期望输出/退出码**：首跑预期 `AC9 FAIL`（QA 测试报告/raw 与两份审校报告尚未落盘/未进待提交集合，属预期中间态）；终态复跑预期 `AC9 PASS`、末行 `ALL CHECKS PASS (AC1-AC9)`、退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C9 段；`docs/reviews/ITER-20261229-10-history-review-l2-{domain,compliance}-review.md`；`docs/testing/ITER-20261229-10-history-review-l2-raw/`；`reviews-poll.log`。
- **判定人**：QA 执行（C9 审校后终态复跑）；合规审校复核；Leader 终验。

## 5. 独立补充验证项（EXTRA，不替代 C1–C9，仅交叉印证）

| 编号 | 命令 / 方法 | 预期 | 证据 |
|---|---|---|---|
| EXTRA-E1 | `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | 退出 0；passed=749、failed=0、skipped=0（≥744） | `EXTRA-first.log` / `EXTRA-final.log` |
| EXTRA-E2 | 单文件：`tests/test_history_review.py`（50）、`tests/test_history_review_l2.py`（30）、`tests/test_repo_hygiene.py tests/test_email_scan.py`（6）；hostile env `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 跑两历史测试文件（80） | 退出均 0、0 skipped、计数吻合 | 同上 |
| EXTRA-E3 | 自写独立探针（`/tmp` 脚本 + `tempfile.TemporaryDirectory`）：截断探针（仅窗口 vs 窗口+极端未来 bars → 同 trade `market_data` 规范 JSON 相同）；leaky adapter vs 正常适配器 `market_data` 相同；独立手算 LONG/SHORT inclusive/interior MFE/MAE 与 ×20 美元比对；6 类坏 CSV 全 `bad_ohlcv`；`ohlcv=[]` → `bad_ohlcv` 且非 `l2_not_supported`；L0 规范 JSON sha256 `1e4587b9…`、L0 样例 sha256 `8ed907f2…` | 全部断言 True | 同上 |
| EXTRA-E4 | CLI 复跑：L2 样例命令（3 个 `--ohlcv`）stdout 摘要行与样例 sha256/`cmp`；两次运行 `--out-json`/`--out-md` 字节一致；5 类 `--ohlcv` 格式错误 + 坏 CSV 退出 2 且 stderr 含 `ERROR: bad_ohlcv:` | 摘要行精确；两跑 `cmp` 退出 0；坏格式退出 2 | 同上 |
| EXTRA-E5 | `evals/results/v0.1.0.json` 与 `git show main:evals/results/v0.1.0.json` 深度 diff（自写递归 walk）；`evals/run_all.py --suite all --check evals/results/v0.1.0.json` | diff 仅 `suites/compliance/metrics/files_scanned` 138→145；`--check` 退出 0 且末行 `EVAL_CHECK PASS suites=11 suite=all` | 同上 |
| EXTRA-E6 | 合规复核：`evals/run_all.py --suite compliance` 与 import `scan_compliance` 确认 10 类违规 0、`files_scanned=145`；扫描交付物无本机绝对路径片段/个人邮箱/凭据/禁用词正向/禁用行情方向词/真实行情/真实交割单 | 违规 0；files_scanned=145；0 命中 | 同上 |

## 6. 独立性声明

- 本测试计划作者 `qa-iter10` 为独立测试/QA 角色，不属于本迭代任何构建角色（`build-history-iter10`、`build-docs-iter10`），未参与 L2 引擎、适配器、模板、测试、fixtures、样例、文档或评测结果的编写。
- QA 只读检查被测交付物；只写 `docs/testing/` 下本迭代的测试计划、测试报告与原始日志；不改 `src/`、`knowledge/`、`templates/`、`examples/`、`tests/`、`evals/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/usage/`、`CHANGELOG.md`；不执行 Git 写操作。
- 不读取、复制仓库外真实行情或真实交割单；全部测试数据为仓库内 2030 年合成 fixtures、种子 `evals/seed/synthetic_ledger.csv` 与 `/tmp` 临时 `tmp_path` 合成数据。
- 开发自测只作 smoke，不作为本计划/测试报告的证据；证据全部来自 QA 独立复跑（独立从 REQ 提取检查脚本，不使用构建方或 Leader 的临时脚本）。
- 检查脚本的临时产物写在系统临时目录（`mktemp -d` 与 `tempfile.TemporaryDirectory`），不写入仓库（`docs/testing/` 原始日志除外）。

## 7. 风险与假设

1. **审校并发时序**：两位审校与 QA 并发执行，首跑时 `docs/reviews/` 下 Iteration 10 报告尚未落盘，C9 必然 FAIL（预期中间态，非构建缺陷）；QA 轮询等待后做终态复跑，并在报告中如实区分首跑/终态。
2. **审校结论质量**：若审校给出「不通过 / 驳回 N」，C9 终态将 FAIL；QA 如实记录并等待 Leader 组织修复与复审，不代签、不修改审校文件；QA 只按 C9 机检口径核对文件存在、行数与结论行。
3. **AC9 首跑 pending**：QA 测试报告本身由 QA 在首跑后撰写、raw 目录在首跑时创建，故首跑 C9 报告缺失属正常流程；报告首版将 AC9 如实记为待定/FAIL 并说明原因。
4. **数据口径**：所有数字（pytest 计数、summary 6/6/0/6/0/12/12/12、coverage root、MFE/MAE 手算、files_scanned 145）以脚本实测与独立补充命令为准；报告 JSON、样例 MD、fixtures、artifact 与 REQ 锚点对同一指标不一致即不通过。
5. **零新依赖 / 不联网**：本迭代冻结仅标准库 + `premise_distill`；若引入第三方依赖，C1 直接 FAIL，QA 记录后交构建修复复测。
6. **不改产品**：QA 不修复任何缺陷；发现失败项记录命令原文、退出码与 ERR 行，交 Leader 派构建修复后全量复测。
7. **证据卫生**：原始日志保留原始输出（含 `AC<n> PASS/FAIL`、`ERR` 行与退出码），不裁剪、不改写；测试计划/报告只写仓库相对路径与 `/tmp` 临时路径占位，不写本机绝对路径、个人邮箱、凭据或禁用词字面量。

## 8. 证据路径与留存

- 测试计划：`docs/testing/ITER-20261229-10-history-review-l2-test-plan.md`（本文件）
- 测试报告：`docs/testing/ITER-20261229-10-history-review-l2-test-report.md`（≥20 行，含「通过」与 `AC1`…`AC9`）
- 原始日志目录：`docs/testing/ITER-20261229-10-history-review-l2-raw/`
  - `C1-C9-first.log`：首跑整块（含脚本指纹、命令、完整 stdout/stderr、EXIT 码、AC1–AC9 行与 ERR 行）
  - `EXTRA-first.log`：首跑独立补充验证 E1–E6
  - `C1-C9-final.log`：终态整块复跑（QA 报告与两份审校报告落盘后；含 EXIT 码）与 `POSTWRITE-C9` 写后复检
  - `EXTRA-final.log`：终态独立补充验证 E1–E6
  - `reviews-poll.log`：审校落盘轮询记录（时间线、文件指纹、C9 机检摘要）
- 日志规范：原始命令输出原样保存，不裁剪、不改写、不伪造；日志与报告不写本机绝对路径（仓库内相对路径与 `/tmp` 临时路径除外）、个人邮箱、凭据或语料原文。
