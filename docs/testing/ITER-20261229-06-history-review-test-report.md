# ITER-20261229-06-history-review 测试报告（Iteration 6）

- 迭代 ID：`ITER-20261229-06-history-review`（历史复盘 v0 记录层）
- 需求 ID：`REQ-20261229-06-history-review`（**AC 已冻结 v1.0**；检查命令见 REQ §5.1；本报告不改 AC、不放宽阈值）
- 独立测试/QA：`qa-iter6`（非构建角色，未参与实现；只读检查，只写 `docs/testing/` 本迭代产物）
- 报告首版撰写：2026-12-29 05:16（UTC+8）；终态更新：2026-12-29 05:24（UTC+8，见 §9）
- 执行时间：首跑 2026-12-29 05:13:50–05:14:25（UTC+8，整块 C1–C9，日志 mtime 05:14:25）；独立补充首跑 05:14:48–05:15:50（UTC+8）；终态整块复跑 05:20:29–05:21:04（UTC+8，日志 mtime 05:21:04）；独立补充终态 05:21:11–05:21:34（UTC+8）
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），`iter/ITER-20261229-06-history-review`
- 被测 HEAD：`90a8ce413da13105e9b500f10e3ffb377aaa4aac`（main `90a8ce4`；Iteration 6 交付物为当前工作区未提交改动，见 §7）
- 环境：WSL2 Linux bash；Python 3.12.3；pytest 9.2.0；语料根经 `$XINSHEN_CORPUS_DIR` 只读导出（日志/报告以 `$XINSHEN_CORPUS_DIR` 占位，不含本机绝对路径）；review 源码仅标准库 + `premise_distill`，零新依赖、无网络/LLM 模块
- 测试计划：`docs/testing/ITER-20261229-06-history-review-test-plan.md`
- REQ §5.1 冻结脚本指纹：独立从 REQ 提取唯一 ```bash 块到 `/tmp/iter6_req_qa.sh`（Python 按围栏解析，REQ L523–L2036），**1512 行**、sha256 `691eb68c0c68f4119420edb86375902dbfa51495b0d21d5019429f1b9b681e3a`、含 `# ===== C1`…`# ===== C9` 九个标记、`bash -n` 通过、未修改内容、未使用 Leader 的 `/tmp/iter6_req.sh`
- 原始日志：
  - 首跑整块：`docs/testing/ITER-20261229-06-history-review-raw/C1-C9-first.log`（32 行；含脚本指纹、命令、完整 stdout/stderr、EXIT 码）
  - 首跑独立补充：`docs/testing/ITER-20261229-06-history-review-raw/EXTRA-first.log`（140 行；EXTRA-E1–E7）
  - 终态整块：`docs/testing/ITER-20261229-06-history-review-raw/C1-C9-final.log`（28 行整块复跑 + 其后追加 `POSTWRITE-C9` 写后复检，见 §9）
  - 终态独立补充：`docs/testing/ITER-20261229-06-history-review-raw/EXTRA-final.log`（143 行；EXTRA-E1–E7）
  - 审校轮询记录：`docs/testing/ITER-20261229-06-history-review-raw/reviews-poll.log`（8 行；审校落盘时间线与 C9 机检口径摘要）
- 执行前状态：`git status --porcelain` 1 项已跟踪文件修改（`src/premise_distill/review/__init__.py`，+25/-6，增量导出 3 个新名字）与 7 项新增未跟踪文件（`docs/iterations/ITER-20261229-06-history-review.md`、`docs/requirements/REQ-20261229-06-history-review.md`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md`、`src/premise_distill/review/history_review.py`、`templates/history-review.md`、`tests/test_history_review.py`）；`git diff --cached --stat` 为空；待提交文件集合 187 个（未含 QA/审校产物）
- 首跑时 `docs/reviews/` 下无 Iteration 6 审校文件（两位审校并发进行中）
- 首跑被测文件指纹见 `EXTRA-first.log` EXTRA-E7（`history_review.py` 1,716 行、`review/__init__.py` 41 行、`templates/history-review.md` 58 行、`tests/test_history_review.py` 1,354 行、`docs/usage/history-review.md` 214 行、`examples/reports/history-review-sample.md` 158 行/15,802 字节 sha256 `8ed907f2…`）
- **首跑结论：AC1–AC8 通过（8/8），AC9 FAIL（预期 pending：QA 测试报告与两份审校报告尚未落盘；公开交付物合规扫描 0 违规，6 条 ERR 全为证据文件待落盘/待提交）。**
- **终态结论：AC1–AC9 全部通过（9/9，终态整块 `C1-C9-final.log` `exit_code=0`、无 `ERR` 行）。** 领域审校 `domain-review-iter6`（110 行，最终结论：通过，驳回：0，阻塞项 0，非阻塞 N-1–N-3）与合规审校 `compliance-review-iter6`（144 行，最终结论：通过，驳回：0，阻塞项 0，非阻塞 N-1–N-5）落盘后整块复跑；详见 §9。

## 1. 执行摘要（首跑）

1. QA 先写测试计划，再从 REQ §5.1 独立提取唯一 ```bash 块到 `/tmp/iter6_req_qa.sh`：1512 行，sha256 `691eb68c0c68f4119420edb86375902dbfa51495b0d21d5019429f1b9b681e3a`，含 `# ===== C1` … `# ===== C9` 九个标记，`bash -n` 通过；未修改内容。
2. 首跑整块执行（`C1-C9-first.log` L9–L21，`exit_code=1`）：`AC1 PASS 交付物 6 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规`、`AC2 PASS 顶层 20 键/L0 声明/summary/时间线/规则对照/做对·做错·待确认/期间过滤/三输入/错误码/CLI 全部通过`、`C3 corpus=set 报告引用 29 条回源通过；rubric 引用 148/148 回源通过` + `AC3 PASS`、`AC4 PASS rule_comparison 全 unknown；盈亏翻转三类集合一致；禁用行情方向词 0 命中`、`AC5 PASS l2_not_supported/bad_context 正确；ohlcv_interface v0.2；visible_bars 未来 bar 0 泄漏；OHLCVAdapter 协议与 stub 断言通过`、`AC6 PASS 17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 —；确定性两跑一致`、`AC7 PASS 全量 ≥297；原有 ≥282；新测试 ≥15 且 hostile env 通过；0 skipped；关键字覆盖`（`C7 全量: passed=332 skipped=0 failed=0`；`C7 原有 14 文件: passed=282 skipped=0 failed=0`；`C7 新测试: passed=50 skipped=0 failed=0`；`C7 hostile env: passed=50 skipped=0 failed=0`）、`AC8 PASS usage/样例 达标；公开合规扫描 83 文件 0 违规；体系隔离 0 违规`；`AC9 FAIL QA 与审校证据`。
3. 首跑 `AC9` 6 条 ERR（`C1-C9-first.log` L23–L28）全部为证据文件尚未落盘/尚未进入待提交集合的预期中间态：`ERR AC9: 缺 QA 测试报告 docs/testing/ITER-20261229-06-history-review-test-report.md`、`ERR AC9: 缺审校报告 docs/reviews/ITER-20261229-06-history-review-domain-review.md`、`ERR AC9: 缺审校报告 docs/reviews/ITER-20261229-06-history-review-compliance-review.md`、`ERR AC9: 不在待提交文件集合: docs/testing/ITER-20261229-06-history-review-test-report.md`、`ERR AC9: 不在待提交文件集合: docs/reviews/ITER-20261229-06-history-review-domain-review.md`、`ERR AC9: 不在待提交文件集合: docs/reviews/ITER-20261229-06-history-review-compliance-review.md`；公开交付物合规扫描（`scanned=83` 文件）与新增文件体系隔离本身 0 违规。QA 如实记录，不伪造 AC9 PASS。
4. 独立补充（首跑，`EXTRA-first.log`）：
   - `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → **332 passed, 1 warning in 14.61s**，exit 0、skipped=0（阈值 ≥297；预期 332 passed、0 skipped 吻合）；
   - `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_history_review.py` → **50 passed, 1 warning in 1.86s**，exit 0、0 skipped（≥15）；
   - 无 `XINSHEN_CORPUS_DIR` 时 C3 段独立复跑（163 行，sha256 `52335f3f…`）→ `C3 corpus=unset（以结构+子集校验判定）` + `AC3 PASS`，exit 0；
   - 两次 history review CLI 输出 `cmp` 均 exit 0，JSON sha256 `59e0d7ed…` 两次一致、MD sha256 `8ed907f2…` 两次一致；stdout 摘要两次均为 `info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17`；
   - `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` 与 `examples/reports/history-review-sample.md` `cmp` exit 0、sha256 均 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`（15,802 字节、158 行）；
   - `git status --porcelain` 仅 1 项已跟踪文件增量修改（`review/__init__.py`）+ 未跟踪的新交付物与 `docs/testing/` 产物，无 `data/`、无真实交割单（文件名匹配个人交割单模式的仅 `tests/fixtures/synthetic/ledger_aliases.csv`、`ledger_bad_missing_column.csv`、`ledger_fill_level.csv`、`ledger_fill_level.xlsx`，均为既有合成夹具豁免前缀）；`tests/test_repo_hygiene.py` → 4 passed，exit 0；既有回归 `tests/test_entry_review.py` 45 passed、`tests/test_ledger_parse.py` 67 passed、`tests/test_ledger_xlsx.py` 13 passed（合计 125 passed，exit 0）；
   - 独立只读探针（`EXTRA-E7`）：CSV 直算 `trades=6 net_pnl_usd=1750.0 r_defined=5 r_undefined=1 stop_missing=["SYN-0005"]` 与报告 `summary` 18 键完全一致；`did_right` 5 项（SYN-0001/0002/0003/0004/0006）、`did_wrong` 1 项（SYN-0005，item 含「缺少初始止损」与「不得反推」）、`to_confirm=18`、`unverifiable` 9 项、`review_questions` Q1..Q8（Q1–Q3 §10.1/REVIEW-2；Q4–Q8 §10.2/REVIEW-4）、`next_checklist=17`（全部 `why` 含「非交易指令」「仅供复盘」）、报告引用合计 29 条；`record_review_case.json` 语义核对：声明未读取行情 = true、免责声明 = true、无法验证项覆盖 HTF/DOL/清扫/位移/盘前/滑点 = true、SYN-0005 不反推 R = true、无交易指令动词 = true、种子 6 笔 notes 均含 `synthetic` = true、报告 trades 与种子 trade_id 顺序一致 = true。
5. 首跑期间未修改任何实现/模板/样例/测试/需求/审校文件，未写入 `$XINSHEN_CORPUS_DIR`，未执行任何 Git 写操作；QA 产物仅写入 `docs/testing/`。
6. 审校时序：05:17:13 开始轮询（每 15 秒，`reviews-poll.log`）；领域审校 `domain-review-iter6` 05:18:47 落盘（110 行、29,184 字节、sha256 `236c6dea…`；最终结论：通过、驳回：0，阻塞项 0，非阻塞 N-1–N-3）；合规审校 `compliance-review-iter6` 05:19:55 落盘（144 行、22,381 字节、sha256 `bff0f8d2…`；最终结论：通过、驳回：0，阻塞项 0，非阻塞 N-1–N-5）；05:20:29–05:21:04 终态整块复跑 → `C1-C9-final.log`（28 行，`exit_code=0`，AC1–AC9 全部 PASS、无 `ERR` 行）；05:21:11–05:21:34 终态独立补充 → `EXTRA-final.log`（143 行）；05:23–05:24 本测试报告终态更新与写后复检；报告定稿后做 `POSTWRITE-C9` sanity 复检（见 §9）。

## 2. 逐条 AC 结论总表

| AC | 首跑结论 | 终态结论 | 关键计数 / 退出码（首跑/终态） | 证据（行号） |
|---|---|---|---|---|
| AC1 交付物 / API / CLI / 依赖 / 路径卫生 | **通过** | **通过** | C1 exit 0 `AC1 PASS 交付物 6 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规`；6 交付物齐备；仅标准库 + `premise_distill`；两 CLI `--help` 关键字齐全；API 导入 smoke 通过；`pyproject.toml`/`ci.yml` 无第三方；待提交路径 0 违规（首跑与终态一致） | `C1-C9-first.log` L9；`C1-C9-final.log` L11；`EXTRA-first.log`/`EXTRA-final.log` EXTRA-E6/E7 |
| AC2 复盘报告契约（L0 声明 / 顶层键 / summary / 时间线 / 规则对照 / 做对·做错·待确认 / 下次检查表 / unverifiable / period 过滤 / 三种输入形式 / 错误码 / CLI） | **通过** | **通过** | C2 exit 0 `AC2 PASS 顶层 20 键/L0 声明/summary/时间线/规则对照/做对·做错·待确认/期间过滤/三输入/错误码/CLI 全部通过`；种子 summary 18 键与 REQ 一致；period 过滤探针、未平仓探针、7 类错误码、CLI 行为全过（首跑与终态一致） | `C1-C9-first.log` L10；`C1-C9-final.log` L12；`EXTRA-*` EXTRA-E7 |
| AC3 复盘问题 §10.1 / §10.2 对照（引用子集 + 结构 + 回源） | **通过** | **通过** | C3 exit 0 `C3 corpus=set 报告引用 29 条回源通过；rubric 引用 148/148 回源通过` + `AC3 PASS Q1–Q8 覆盖 §10.1/§10.2；source_rule_ids REVIEW-2/REVIEW-4；引用四字段为 rubric 既有引用子集`；无 env `corpus=unset` 仍 PASS（首跑与终态一致） | `C1-C9-first.log` L11–L12；`C1-C9-final.log` L13–L14；`EXTRA-*` EXTRA-E3 |
| AC4 不反推 / 不倒推与 L0 边界 | **通过** | **通过** | C4 exit 0 `AC4 PASS rule_comparison 全 unknown；盈亏翻转三类集合一致；禁用行情方向词 0 命中`；`pass=0 fail=0`；SYN-0002 不在 `did_wrong`；8 禁用行情方向词 0 命中（首跑与终态一致） | `C1-C9-first.log` L13；`C1-C9-final.log` L15；`EXTRA-*` EXTRA-E7 |
| AC5 OHLCV 适配接口与防未来函数骨架 | **通过** | **通过** | C5 exit 0 `AC5 PASS l2_not_supported/bad_context 正确；ohlcv_interface v0.2；visible_bars 未来 bar 0 泄漏；OHLCVAdapter 协议与 stub 断言通过`（首跑与终态一致） | `C1-C9-first.log` L14；`C1-C9-final.log` L16 |
| AC6 Markdown 模板与样例一致（占位符 / 结构 / 首屏 / 确定性） | **通过** | **通过** | C6 exit 0 `AC6 PASS 17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 —；确定性两跑一致`；样例 158 行 sha256 `8ed907f2…`；两次 CLI JSON `59e0d7ed…`/MD `8ed907f2…` 一致（首跑与终态一致） | `C1-C9-first.log` L15；`C1-C9-final.log` L17；`EXTRA-*` EXTRA-E4/E5 |
| AC7 测试与回归 | **通过** | **通过** | C7 exit 0 `AC7 PASS 全量 ≥297；原有 ≥282；新测试 ≥15 且 hostile env 通过；0 skipped；关键字覆盖`；`total_passed=332 orig_passed=282 history=50`；hostile env 50 passed；补充实测 332 passed / 50 passed、0 skipped（首跑与终态一致） | `C1-C9-first.log` L16–L21；`C1-C9-final.log` L18–L22；`EXTRA-*` E1/E2/E6 |
| AC8 文档与合规 | **通过** | **通过** | C8 exit 0 `AC8 PASS usage/样例 达标；公开合规扫描 83 文件 0 违规；体系隔离 0 违规`；usage 214 行 7 标题 26 关键词；样例 158 行（首跑与终态一致） | `C1-C9-first.log` L21；`C1-C9-final.log` L23；`EXTRA-*` E7 |
| AC9 QA 与审校证据 | **不通过（首跑预期 pending）** | **通过（终态复跑）** | 首跑 C9 exit 1 `AC9 FAIL QA 与审校证据`（6 条 ERR 全为 QA 报告/两份审校报告未落盘与未进待提交集合，非构建缺陷）；终态 C9 exit 0 `AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据均在待提交集合` | `C1-C9-first.log` L22–L28；`C1-C9-final.log` L24 |

## 3. 逐条 AC 详细结果（首跑）

> 终态复跑（`C1-C9-final.log`）结果与计数差异见 §9。

### AC1 — 交付物 / API / CLI / 依赖 / 路径卫生：**通过**

- 首跑 C1 执行（`C1-C9-first.log` L9，exit 0）：stdout `AC1 PASS 交付物 6 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规`，无 `ERR` 行。
- 子项核对：
  - ① 6 个交付物文件齐备且均在待提交集合：`src/premise_distill/review/history_review.py`（1,716 行）、`src/premise_distill/review/__init__.py`（41 行，已跟踪文件增量修改）、`templates/history-review.md`（58 行）、`tests/test_history_review.py`（1,354 行）、`docs/usage/history-review.md`（214 行）、`examples/reports/history-review-sample.md`（158 行、15,802 字节）；指纹见 `EXTRA-first.log` EXTRA-E7（C1 无 ERR）。
  - ② AST 依赖检查：`history_review.py` 与 `review/__init__.py` 仅标准库 + `premise_distill`；无 `socket`/`urllib`/`http`/`requests`/`httpx`/`openai`/`anthropic`/`openpyxl`/`pandas`/`xlrd`/`numpy` 等（C1 无 ERR）。
  - ③ `python3 -m premise_distill.review.history_review --help` 含 `--ledger`/`--start`/`--end`/`--format`/`--out-json`/`--out-md`/`--rubric`/`--template` 且退出 0；既有 `python3 -m premise_distill.review.entry_review --help` 仍含 `--ledger`/`--context`/`--out-json`/`--out-md` 且退出 0（C1 无 ERR）。
  - ④ `from premise_distill.review import review_entry, render_markdown, ReviewError, review_history, render_history_markdown, HistoryReviewError`、`from premise_distill.review.history_review import review_history, render_history_markdown, HistoryReviewError, visible_bars, OHLCVAdapter, main` 与 `from premise_distill.review.entry_review import review_entry, render_markdown, ReviewError` 均成功；`__all__` 恰含 6 个名字；`HistoryReviewError("bad_period", "detail-x")` 属性与字符串符合（C1 无 ERR）。
  - ⑤ `pyproject.toml` 无 `openpyxl`/`pandas`/`xlrd`（`dependencies = []`）；`.github/workflows/ci.yml` 无上述第三方且仍为 `python -m pip install pytest PyYAML`（C1 无 ERR）。
  - ⑥ 待提交文件集合（首跑 189 个 = 执行前 187 + 测试计划 + 首跑日志）`git ls-files --cached --others --exclude-standard` 禁用路径模式（`data/`、`private/`、`*.sqlite/.db`、媒体、`transcripts*/corpus/cleaned/raw`、含 `token` 片段、含 `@`）0 违规；文件名匹配 `(^|/)(trades?|ledger|交割单)[^/]*$` 的仅位于 `tests/fixtures/synthetic/`（既有合成夹具 4 件）；6 个交付物均在待提交集合（C1 无 ERR）。
- 证据：`C1-C9-first.log` L9；`EXTRA-first.log` EXTRA-E6/E7。

### AC2 — 复盘报告契约（L0 声明 / 顶层键 / summary / 时间线 / 规则对照 / 做对·做错·待确认 / 下次检查表 / unverifiable / period 过滤 / 三种输入形式 / 错误码 / CLI）：**通过**

- 首跑 C2 执行（`C1-C9-first.log` L10，exit 0）：stdout `AC2 PASS 顶层 20 键/L0 声明/summary/时间线/规则对照/做对·做错·待确认/期间过滤/三输入/错误码/CLI 全部通过`，无 `ERR` 行。
- 子项核对：
  - ① 顶层 20 键齐全；`schema_version="1.0"`、`report_type="history-review"`、`info_level="L0"`、`market_data_read=false`；`info_level_notice` 含 `L0` 与「未读取行情」；`market_data_notice` 含「未读取行情」；`disclaimer` 含「仅供学习研究」「不构成投资建议」（C2 无 ERR；EXTRA-E7 同值）。
  - ② `period` 9 键种子值 `{"start": null, "end": null, "filter_field": "entry_time", "inclusive": true, "matched_trades": 6, "total_trades": 6, "matched_open_positions": 0, "total_open_positions": 0}`；`summary` 18 键种子值 `trades=6 open_positions=0 timeline_events=12 rule_comparison=5 pass=0 fail=0 unknown=5 na=0 did_right=5 did_wrong=1 to_confirm=18 review_questions=8 unverifiable=9 next_checklist=17 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`（C2 无 ERR；EXTRA-E7 独立复算 CSV 得 `trades=6 net_pnl_usd=1750.0 r_defined=5 r_undefined=1 stop_missing=["SYN-0005"]` 一致）。
  - ③ 三种输入形式（路径 / `parse_ledger` 结果 / trade 列表）报告 JSON 相等（C2 无 ERR）。
  - ④ `timeline` 12 条、按 `(time, event_type_rank, trade_id, symbol)` 排序、11 键齐全、每笔 trade entry/exit 与 `parse_ledger` 一致、entry 的 `pnl_usd`/`r_multiple` 为 null、SYN-0005 exit `r_multiple=null`（C2 无 ERR；EXTRA-E7 同值）。
  - ⑤ `rule_comparison` 5 条 REVIEW-1..5（rubric 顺序）11 键、元数据与 rubric 逐字一致、status 全 `unknown`、evidence_level 全 `unverifiable`、citations 各 2 条为 rubric 既有引用子集、REVIEW-2/4/5 evidence 关键词与全部 evidence 含「未读取行情」+「无法验证」/「不用于判定」（C2 无 ERR；EXTRA-E7：5 条各 2 引用）。
  - ⑥ `did_right` 5 项 `SYN-0001, SYN-0002, SYN-0003, SYN-0004, SYN-0006`、`did_wrong` 1 项 `SYN-0005`（item 含「缺少初始止损」与「不得反推」）；7 键齐全，`rule_id=null`、`citations=[]`、`rule_note="记录层事实（非规则判定）"`、`evidence_level ∈ {recorded, computed}`（C2 无 ERR；EXTRA-E7 同值）。
  - ⑦ `to_confirm` 18 项构成（9 对齐 + REVIEW-1/3/4 各 1 + 每笔 trade REVIEW-5 共 6）；前 12 项 evidence 含「未读取行情」；规则项 citation 子集且 `rule_note=null`（C2 无 ERR）。
  - ⑧ `unverifiable` 9 项 3 键齐全，文本与 REQ §4.7 表一致，关键词 `HTF`/`DOL`/`清扫`/`位移`/`IFVG`/`CISD`/`SMT`/`PDA`/`盘前`/`滑点` 全覆盖（C2 无 ERR；EXTRA-E7 打印 9 项 item）。
  - ⑨ `next_checklist` 17 项 4 键齐全、全部 `why` 含「非交易指令」「仅供复盘」、第 10–17 项 `rule_id ∈ {REVIEW-2, REVIEW-4}` 且 `citation` 为 rubric 子集、第 1–9 项 `rule_id=null` 且 `citation=null`（C2 无 ERR；EXTRA-E7 `all_why_ok: True`）。
  - ⑩ `ohlcv_interface` 6 键（`supported=false`、`version="v0.2"`、`no_lookahead_required=true`、`adapter_protocol` 含 `get_bars`、`visible_bars_function` 含 `visible_bars`、`notice` 含 `v0.2`/`防未来函数`/`as_of`）（C2 无 ERR；EXTRA-E7 键集合一致）。
  - ⑪ `trades`/`open_positions` 与 `parse_ledger(seed)` 相等（C2 无 ERR；EXTRA-E7 trade_id 顺序一致）。
  - ⑫ period 过滤：2 月段（`start=2030-02-01T00:00:00Z`、`end=2030-02-28T23:59:59Z`）→ 4 笔 SYN-0003..0006、`matched_trades=4`/`total_trades=6`、`timeline_events=8`、`did_right=3`、`did_wrong=1`、`to_confirm=16`、`r_defined=3`、`r_undefined=1`、`net_pnl_usd=1550.0`；闭区间边界 `start=end=2030-01-16T15:10:00Z` → 1 笔 SYN-0002；仅 start → 4 笔；仅 end → SYN-0001/0002；空期间 → `trades=[]`、`timeline=[]`、`did_right=[]`、`did_wrong=[]`、`to_confirm=12`、`next_checklist=17`；未平仓探针（仅 OPEN fill）→ `trades=[]`、`open_positions` 1 项、`timeline` 1 条 `open_position`（`trade_id=null`）、`to_confirm=13`（末项 `evidence_level="recorded"`）（C2 无 ERR）。
  - ⑬ 错误码：非法 period（仅日期/无 `Z`/坏日期/`start>end`/非字符串）→ `bad_period`；`ohlcv` 非 None → `l2_not_supported`；`context` 非 None（含 `{}`）→ `bad_context`；坏 ledger 数据 → `bad_ledger_data`；不存在路径 → `LedgerError(file_not_found)`；坏 rubric（坏 JSON / 37 条 / 缺失）→ `bad_rubric`（C2 无 ERR）。
  - ⑭ CLI：`--ledger seed --out-json --out-md` 退出 0、stdout 含 `info_level=L0`/`trades=6`/`did_right=5`/`did_wrong=1`/`to_confirm=18`/`review_questions=8`/`unverifiable=9`、`--out-json` 等于规范 JSON、`--out-md` 等于样例；`--start/--end` 过滤生效；坏 ledger 退出 2 且 stderr 含 `ERROR:` 与 `missing_required_column`；坏 period 退出 2 且含 `bad_period`（C2 无 ERR；EXTRA-E4 两次 CLI 同摘要）。
- 证据：`C1-C9-first.log` L10；`EXTRA-first.log` EXTRA-E4/E7。

### AC3 — 复盘问题 §10.1 / §10.2 对照（引用子集 + 结构 + 回源）：**通过**

- 首跑 C3 执行（`C1-C9-first.log` L11–L12，exit 0）：stdout `C3 corpus=set 报告引用 29 条回源通过；rubric 引用 148/148 回源通过`、`AC3 PASS Q1–Q8 覆盖 §10.1/§10.2；source_rule_ids REVIEW-2/REVIEW-4；引用四字段为 rubric 既有引用子集`，无 `ERR` 行。
- 子项核对：
  - ① `review_questions` 恰 8 条 Q1..Q8、8 键齐全；Q1–Q3 `section="§10.1"`、`source_rule_ids=["REVIEW-2"]`；Q4–Q8 `section="§10.2"`、`source_rule_ids=["REVIEW-4"]`；全部 `status="to_confirm"`、`evidence_level="unverifiable"`、`needs` 含「补充」（C3 无 ERR；EXTRA-E7 列表一致）。
  - ② 每题问题文本含冻结关键词、citations 非空且为对应 rule 在 rubric 中既有 citation 四字段完全相等子集、冻结 quote 在列；Q1–Q3 locator 含 `§10.1`、Q4/Q6 locator 含 `§10.2`（C3 无 ERR）。
  - ③ 结构：`source_id` ∈ manifest 且 ∉ `missing`、`file` == basename、`locator`/`quote` 非空、`quote` ≤120（C3 无 ERR）。
  - ④ 报告 JSON 与 Markdown 均含 `§10.1`/`§10.2`，Markdown 含 `Q1`..`Q8`、`REVIEW-2`、`REVIEW-4`（C3 无 ERR）。
  - ⑤ `$XINSHEN_CORPUS_DIR` 已导出且为目录：`CitationValidator(manifest, corpus).validate(c)` 对报告引用 29 条（`rule_comparison` 10 + `review_questions` 11 + `next_checklist` 8）全部 `valid/ok`；规则库既有 148 条引用回归 `148/148 valid/ok`（C3 无 ERR；EXTRA-E7 合计 29 条）。
  - ⑥ 无 `XINSHEN_CORPUS_DIR` 时：`EXTRA-E3` 独立复跑 C3 段 → `C3 corpus=unset（以结构+子集校验判定）` + `AC3 PASS`，exit 0（结构 + 子集通过，回源按 REQ 跳过并标注 `corpus=unset`）。
- 证据：`C1-C9-first.log` L11–L12；`EXTRA-first.log` EXTRA-E3/E7。

### AC4 — 不反推 / 不倒推与 L0 边界：**通过**

- 首跑 C4 执行（`C1-C9-first.log` L13，exit 0）：stdout `AC4 PASS rule_comparison 全 unknown；盈亏翻转三类集合一致；禁用行情方向词 0 命中`，无 `ERR` 行。
- 子项核对：
  - ① `rule_comparison` 5 条 status 全 `unknown`、无 `pass`/`fail`、evidence_level 全 `unverifiable`，`summary.pass=0 fail=0`（C4 无 ERR；EXTRA-E7 同值）。
  - ② `market_data_read=false`（C4 无 ERR；EXTRA-E7 同值）。
  - ③ `did_right`/`did_wrong` 的 `evidence_level ∈ {recorded, computed}`、项内不含 `pnl_usd`/`r_multiple` 字段；种子亏损单 SYN-0002 不在 `did_wrong`、盈利单 SYN-0001/0003/0004/0006 不在 `did_wrong`（C4 无 ERR；EXTRA-E7 `did_wrong_ids=['SYN-0005']`）。
  - ④ 盈亏翻转对照（同结构 3 笔 T1 止损有效 / T2 缺止损 / T3 止损在错误侧，全盈利版 vs 全亏损版）：`did_right`/`did_wrong`/`to_confirm` 三类集合 `sort_keys=True` JSON 已核对完整含嵌套字段相等；两版 `did_right` trade_id 均为 `["T1"]`、`did_wrong` 均为 `["T2", "T3"]`；T1 亏损版不在 `did_wrong`、T2/T3 盈利版不在 `did_right`（C4 无 ERR）。
  - ⑤ `to_confirm` 覆盖 9 项行情级/计划级无法验证项（合并文本含 `HTF`/`DOL`/`清扫`/`位移`/`IFVG`/`CISD`/`SMT`/`PDA`/`盘前`/`滑点`）且每项 `needs`/`required_evidence` 非空（C4 无 ERR；EXTRA-E7 同值）。
  - ⑥ `unverifiable` 9 项齐全（C4 无 ERR；EXTRA-E7 打印 9 项 item）。
  - ⑦ 8 个禁用行情方向词在报告 JSON、报告 Markdown、`src/premise_distill/review/history_review.py`、`src/premise_distill/review/__init__.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md` 中字面量 0 命中（C4 无 ERR）。
- 证据：`C1-C9-first.log` L13；`EXTRA-first.log` EXTRA-E7。

### AC5 — OHLCV 适配接口与防未来函数骨架：**通过**

- 首跑 C5 执行（`C1-C9-first.log` L14，exit 0）：stdout `AC5 PASS l2_not_supported/bad_context 正确；ohlcv_interface v0.2；visible_bars 未来 bar 0 泄漏；OHLCVAdapter 协议与 stub 断言通过`，无 `ERR` 行。
- 子项核对：
  - ① `review_history(seed, ohlcv=[])`、`ohlcv={"symbol": "NQZ30", "bars": []}`、`ohlcv=True` 均抛 `HistoryReviewError(code="l2_not_supported")`；`context={}` 与 `context={"notes": "x"}` 抛 `bad_context`；两者同时非 None 先报 `bad_context`（C5 无 ERR）。
  - ② 报告 `market_data_read=false`；`ohlcv_interface` 6 键（`supported=false`、`version="v0.2"`、`no_lookahead_required=true`、notice 含 `v0.2`/`防未来函数`/`as_of`）（C5 无 ERR；EXTRA-E7 键集合一致）。
  - ③ `visible_bars(bars, as_of)`：3 根 bars（14:00/14:05/14:10）在 `as_of=14:05:00Z` 返回前 2 根（含等号）、第 3 根不可见、输入列表长度不变、返回新列表；`as_of=14:09:59Z` 返回 2 根且无 `> as_of` 的 bar；早于全部 → `[]`；空 bars → `[]`；非法参数（bars 非 list、bar 非 dict、缺 `timestamp`、坏 timestamp、坏 `as_of`、非法日期）→ `HistoryReviewError(code="bad_ohlcv")`（C5 无 ERR）。
  - ④ `OHLCVAdapter` 存在 `get_bars`，参数 `symbol`/`start`/`end`/`as_of` 齐全且 `as_of` 为 `KEYWORD_ONLY`；stub adapter（用 `visible_bars` 实现 `get_bars`）实例 `isinstance(stub, OHLCVAdapter)` 为真，调用 `get_bars(..., as_of=14:05:00Z)` 返回不含未来 bar（C5 无 ERR）。
  - ⑤ `tests/test_history_review.py` 含非空防未来函数测试骨架（C5/C7 关键字覆盖通过）；文档说明 v0.2（AC8/C8 通过）。
- 证据：`C1-C9-first.log` L14；`tests/test_history_review.py`。

### AC6 — Markdown 模板与样例一致（占位符 / 结构 / 首屏 / 确定性）：**通过**

- 首跑 C6 执行（`C1-C9-first.log` L15，exit 0）：stdout `AC6 PASS 17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 —；确定性两跑一致`，无 `ERR` 行。
- 子项核对：
  - ① 模板 `templates/history-review.md`（58 行）占位符集合恰为 §4.9 的 17 个（全部出现、无未知）（C6 无 ERR）。
  - ② `render_history_markdown(review_history(seed))` 以 `\n` 结尾，前 20 行同时含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证项`（C6 无 ERR）。
  - ③ 9 个 `##` 二级标题按序齐全、3 个 `###` 三级标题齐全（C6 无 ERR；样例 L8/L18/L20/L26/L76/L85/L92/L126/L154 等可见）。
  - ④ 渲染文本含 `SYN-0001`…`SYN-0006`、`REVIEW-1`..`REVIEW-5`、`Q1`..`Q8`、`§10.1`、`§10.2`、`visible_bars`、`v0.2`（C6 无 ERR）。
  - ⑤ 时间线表 11 列：SYN-0001 entry 行 stop_price 列 `21490.2500` 且 pnl/r 列为 `—`；SYN-0001 exit 行 price `21520.2500`、pnl `400.00`、r `2.0000`；SYN-0005 exit 行 stop_price 与 r_multiple 两列均为 `—`、pnl 列 `300.00`（C6 无 ERR；样例 L27–L28 可见）。
  - ⑥ `examples/reports/history-review-sample.md` 158 行（≥40），与渲染输出逐字节相等（sha256 均 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`）；含必需关键词（C6 无 ERR；EXTRA-E5 `cmp` exit 0）。
  - ⑦ 报告 JSON/MD 不含 `2026-` 与本机绝对路径（C6 无 ERR）。
  - ⑧ 临时模板 `X {{info_level}} Y\n` → `X L0 Y\n`；未知占位符 `{{nope_xyz}}`、模板缺失、`render_history_markdown({})` → `HistoryReviewError(code="template_error")`（C6 无 ERR）。
  - ⑨ 确定性：两次 `review_history` 规范 JSON 逐字节一致、两次 `render_history_markdown` 逐字节一致、两次 CLI `--out-json`/`--out-md` 字节一致（C6 无 ERR；EXTRA-E4 JSON/MD `cmp` 均 exit 0，sha256 分别 `59e0d7ed…`/`8ed907f2…`）。
- 证据：`C1-C9-first.log` L15；`EXTRA-first.log` EXTRA-E4/E5；`examples/reports/history-review-sample.md`。

### AC7 — 测试与回归：**通过**

- 首跑 C7 执行（`C1-C9-first.log` L16–L21，exit 0）：stdout `C7 全量: passed=332 skipped=0 failed=0`、`C7 原有 14 文件: passed=282 skipped=0 failed=0`、`C7 新测试: passed=50 skipped=0 failed=0`、`C7 hostile env: passed=50 skipped=0 failed=0`、`AC7 PASS 全量 ≥297；原有 ≥282；新测试 ≥15 且 hostile env 通过；0 skipped；关键字覆盖`，无 `ERR` 行。
- 子项核对：
  - ① `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed=332（≥297）、skipped=0（C7 无 ERR；EXTRA-E1 独立复跑 `332 passed, 1 warning in 14.61s`，exit 0）。
  - ② 原有 14 个测试文件合计 passed=282（≥282）、退出 0、skipped=0（C7 无 ERR）。
  - ③ `tests/test_history_review.py` passed=50（≥15）、退出 0、skipped=0（C7 无 ERR）。
  - ④ hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）下 `tests/test_history_review.py` 退出 0、passed=50（≥15）、skipped=0（C7 无 ERR；EXTRA-E2 独立复跑 `50 passed, 1 warning in 1.86s`，exit 0）。
  - ⑤ 关键字覆盖（C7 无 ERR）。
- 证据：`C1-C9-first.log` L16–L21；`EXTRA-first.log` EXTRA-E1/E2/E6。

### AC8 — 文档与合规：**通过**

- 首跑 C8 执行（`C1-C9-first.log` L21，exit 0）：stdout `AC8 PASS usage/样例 达标；公开合规扫描 83 文件 0 违规；体系隔离 0 违规`，无 `ERR` 行。
- 子项核对：
  - ① `docs/usage/history-review.md` 214 行（≥40）、7 个必需二级标题齐全（`## 用法`、`## 输入`、`## 报告结构`、`## L0 边界与无法验证项`、`## OHLCV 适配接口（v0.2）`、`## 限制`、`## 复现命令`）、26 个必需关键词全部出现（C8 无 ERR）。
  - ② `examples/reports/history-review-sample.md` 158 行（≥40），含 `不构成投资建议`、`未读取行情`、`信息级别`、`L0`、`无法验证`、`§10.1`、`§10.2`、`REVIEW-2`、`REVIEW-4`、`OHLCV`、`v0.2`、`SYN-0001`…`SYN-0006`（C8 无 ERR）。
  - ③ 公开交付物合规扫描 `scanned=83`（`src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/reports/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/terminology.md`）0 违规（无本机路径/个人邮箱/凭据/`xsec_token`/禁用收益承诺词正向/禁用行情方向词）（C8 无 ERR）。
  - ④ 新增文件体系隔离 0 违规（C8 无 ERR）。
  - ⑤ 新增交付物无本机路径/邮箱/凭据/禁用收益承诺词正向/禁用行情方向词字面量（C8 无 ERR）。
- 证据：`C1-C9-first.log` L21；`docs/usage/history-review.md`；`examples/reports/history-review-sample.md`。

### AC9 — QA 与审校证据：**首跑不通过（预期 pending；终态见 §9）**

- 首跑 C9 执行（`C1-C9-first.log` L22–L28，exit 1）：stdout `AC9 FAIL QA 与审校证据`，6 条 ERR 均为证据文件尚未落盘的预期中间态（见 §1 第 3 条），非构建缺陷、非合规违规：
  - `ERR AC9: 缺 QA 测试报告 docs/testing/ITER-20261229-06-history-review-test-report.md`
  - `ERR AC9: 缺审校报告 docs/reviews/ITER-20261229-06-history-review-domain-review.md`
  - `ERR AC9: 缺审校报告 docs/reviews/ITER-20261229-06-history-review-compliance-review.md`
  - `ERR AC9: 不在待提交文件集合: docs/testing/ITER-20261229-06-history-review-test-report.md`
  - `ERR AC9: 不在待提交文件集合: docs/reviews/ITER-20261229-06-history-review-domain-review.md`
  - `ERR AC9: 不在待提交文件集合: docs/reviews/ITER-20261229-06-history-review-compliance-review.md`
- 子项核对（首跑）：
  - ① QA 测试计划已落盘（186 行 ≥20、含 `AC1`）；测试报告与原始日志目录在首跑时尚未落盘（`ERR QA 测试报告缺失或 < 20 行` 时报告文件不存在；C9 的 `raw` 目录检查通过，因为 `C1-C9-first.log` 已在目录内）。
  - ② 领域审校报告与合规审校报告首跑时尚未落盘（两位审校并发进行中），且均未在待提交文件集合。
  - ③ 6 个交付物均在待提交文件集合（C9 对交付物无 ERR）。
- 证据：`C1-C9-first.log` L22–L28。

## 4. 独立命令结果（首跑与终态）

| 命令 | 退出码 | 实际输出摘要 | 证据 |
|---|---:|---|---|
| `bash /tmp/iter6_req_qa.sh`（首跑，REQ §5.1 原样，1512 行，sha256 `691eb68c…`） | 1 | `AC1 PASS …`；`AC2 PASS …`；`C3 corpus=set 报告引用 29 条回源通过；rubric 引用 148/148 回源通过`；`AC3 PASS …`；`AC4 PASS …`；`AC5 PASS …`；`AC6 PASS …`；`AC7 PASS …`（`C7 全量: passed=332 skipped=0 failed=0`）；`AC8 PASS … 83 文件 0 违规`；`AC9 FAIL QA 与审校证据`（6 条证据待落盘 ERR） | `C1-C9-first.log` L9–L28 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` | 0 | `332 passed, 1 warning in 14.61s`（0 skipped） | `EXTRA-first.log` EXTRA-E1 |
| `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_history_review.py` | 0 | `50 passed, 1 warning in 1.86s`（0 skipped） | `EXTRA-first.log` EXTRA-E2 |
| `env -u XINSHEN_CORPUS_DIR bash /tmp/iter6_c3_only.sh`（C3 段原样截取，163 行，sha256 `52335f3f…`） | 0 | `C3 corpus=unset（以结构+子集校验判定）` + `AC3 PASS …` | `EXTRA-first.log` EXTRA-E3 |
| `PYTHONPATH=src python3 -m premise_distill.review.history_review --ledger evals/seed/synthetic_ledger.csv --out-json … --out-md …` ×2 | 0（两次） | stdout 两次均 `info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17`；`cmp` JSON/MD 均 exit 0；JSON sha256 `59e0d7ed…`、MD sha256 `8ed907f2…` 两次一致 | `EXTRA-first.log` EXTRA-E4 |
| `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` vs sample | 0 | `rendered_bytes=15802 lines=158`；`cmp` exit 0；sha256 均 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605` | `EXTRA-first.log` EXTRA-E5 |
| `git status --porcelain`；`git diff --stat`；`git diff --cached --stat` | 0 | 1 项已跟踪文件增量修改（`review/__init__.py`，+25/-6）+ 未跟踪新交付物与 `docs/testing/` 产物；无 `data/`/`.sqlite`/`.db` 条目 | `EXTRA-first.log` EXTRA-E6 |
| `python3 -m pytest -q tests/test_repo_hygiene.py` | 0 | `4 passed, 1 warning in 0.12s` | `EXTRA-first.log` EXTRA-E6 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q tests/test_entry_review.py tests/test_ledger_parse.py tests/test_ledger_xlsx.py` | 0 | `125 passed`；分文件 `test_entry_review.py` 45 passed、`test_ledger_parse.py` 67 passed、`test_ledger_xlsx.py` 13 passed | `EXTRA-first.log` EXTRA-E6 |
| `PYTHONPATH=src python3 -`（E7 只读探针：CSV 直算 + `review_history(seed)` 报告 + `record_review_case.json` 语义） | 0 | CSV 直算 `trades=6 net_pnl_usd=1750.0 r_defined=5 r_undefined=1 stop_missing=["SYN-0005"]`；报告 `summary` 18 键一致；`did_right` 5 / `did_wrong` 1（SYN-0005）/ `to_confirm=18` / 引用 29 条；`case_semantics` 全部 true | `EXTRA-first.log` EXTRA-E7 |
| `bash /tmp/iter6_req_qa.sh`（**终态复跑**，两份审校报告落盘后，REQ §5.1 原样，1512 行，sha256 `691eb68c…`） | 0 | `AC1 PASS …` 至 `AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据均在待提交集合`；`ALL CHECKS PASS (AC1-AC9)`；无 `ERR` 行 | `C1-C9-final.log` L11–L24 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`（**终态**） | 0 | `332 passed, 1 warning in 13.84s`（0 skipped） | `EXTRA-final.log` EXTRA-E1 |
| `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_history_review.py`（**终态**） | 0 | `50 passed, 1 warning in 1.70s`（0 skipped） | `EXTRA-final.log` EXTRA-E2 |
| `env -u XINSHEN_CORPUS_DIR bash /tmp/iter6_c3_only.sh`（**终态**，C3 段原样截取，163 行，sha256 `52335f3f…`） | 0 | `C3 corpus=unset（以结构+子集校验判定）` + `AC3 PASS …` | `EXTRA-final.log` EXTRA-E3 |
| `PYTHONPATH=src python3 -m premise_distill.review.history_review --ledger evals/seed/synthetic_ledger.csv --out-json … --out-md …` ×2（**终态**） | 0（两次） | stdout 两次均 `info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17`；`cmp` JSON/MD 均 exit 0；JSON sha256 `59e0d7ed…`、MD sha256 `8ed907f2…` 两次一致 | `EXTRA-final.log` EXTRA-E4 |
| `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` vs sample（**终态**） | 0 | `rendered_bytes=15802 lines=158`；`cmp` exit 0；sha256 均 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605` | `EXTRA-final.log` EXTRA-E5 |
| `git status --porcelain`；`git diff --stat`；`git diff --cached --stat`（**终态**） | 0 | 1 项已跟踪文件增量修改（`review/__init__.py`，+25/-6）+ 未跟踪新交付物、两份审校报告与 `docs/testing/` 产物；无 `data/`/`.sqlite`/`.db` 条目 | `EXTRA-final.log` EXTRA-E6 |
| `python3 -m pytest -q tests/test_repo_hygiene.py`（**终态**） | 0 | `4 passed, 1 warning in 0.12s` | `EXTRA-final.log` EXTRA-E6 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q tests/test_entry_review.py tests/test_ledger_parse.py tests/test_ledger_xlsx.py`（**终态**） | 0 | `125 passed`；分文件 45 passed / 67 passed / 13 passed | `EXTRA-final.log` EXTRA-E6 |
| `PYTHONPATH=src python3 -`（E7 只读探针，**终态**） | 0 | 与首跑一致：CSV 直算 `trades=6 net_pnl_usd=1750.0 r_defined=5 r_undefined=1 stop_missing=["SYN-0005"]`；`summary` 18 键一致；`did_right` 5 / `did_wrong` 1（SYN-0005）/ `to_confirm=18` / 引用 29 条；`case_semantics` 全部 true；六件交付物行数与 sha256 同首跑 | `EXTRA-final.log` EXTRA-E7 |

## 5. 人工核对项记录

| 项 | 核对人 / 日期 | 方法 | 结论 | 证据 |
|---|---|---|---|---|
| REQ §5.1 代码块提取 | `qa-iter6` / 2026-12-29 | Python 按 Markdown 围栏解析唯一 ```bash 块到 `/tmp/iter6_req_qa.sh`；核对 1512 行、sha256 `691eb68c…`、9 个 C 标记、`bash -n` | 一致，原样执行；未复用 Leader 脚本 | 计划 §2；`C1-C9-first.log` L4 |
| AC1 交付物与待提交集合 | `qa-iter6` / 2026-12-29 | C1 机检 + `wc -l`/`sha256sum` 指纹（EXTRA-E7） | 6 交付物齐备；首跑待提交集合 0 违规；无已跟踪语料改动 | `C1-C9-first.log` L9；`EXTRA-first.log` EXTRA-E6/E7 |
| AC2 种子 summary 与 `record_review_case.json` 语义 | `qa-iter6` / 2026-12-29 | 只读 CSV 直算（不经常 `parse_ledger`）与报告 `summary` 对照；报告文本检索 `未读取行情`/HTF/DOL/清扫/位移/盘前/滑点/`不得反推`；检查交易指令动词 | 直算 `trades=6 net_pnl_usd=1750.0 r_defined=5 r_undefined=1 stop_missing=["SYN-0005"]` 与报告一致；声明未读取行情、无法验证项、SYN-0005 不反推、无交易指令动词、种子全 synthetic、trade_id 顺序一致均为 true | `EXTRA-first.log` EXTRA-E7 |
| AC3 引用回源 | `qa-iter6` / 2026-12-29 | C3 `CitationValidator` 回查 `$XINSHEN_CORPUS_DIR`；无 env 独立复跑 C3 段 | 有 env：报告引用 29 条回源通过、规则库 148/148；无 env：`corpus=unset` 仍 PASS | `C1-C9-first.log` L11–L12；`EXTRA-first.log` EXTRA-E3 |
| AC6 样例与代码逐字节一致 | `qa-iter6` / 2026-12-29 | `render_history_markdown(review_history(seed))` 写 `/tmp` 后 `cmp` + `sha256sum` | 逐字节一致，158 行、15,802 字节、sha256 `8ed907f2…` | `EXTRA-first.log` EXTRA-E5 |
| AC7 确定性 / 无 env / hostile env | `qa-iter6` / 2026-12-29 | 两次 CLI 输出 `cmp`；无 env 全量 pytest；hostile env 新测试 | 两次 JSON/MD `cmp` exit 0；332 passed / 0 skipped；50 passed / 0 skipped；既有三文件 125 passed | `EXTRA-first.log` EXTRA-E1/E2/E4/E6 |
| 数据边界抽查 | `qa-iter6` / 2026-12-29 | `git status --porcelain`、`git diff --stat`、`git diff --cached --stat`、hygiene 测试 | 无 `data/`、无真实交割单、无原始语料/既有测试资产改动；4 个 synthetic 夹具均为既有合成数据；hygiene 4 passed | `EXTRA-first.log` EXTRA-E6 |
| 首跑 AC9 状态 | `qa-iter6` / 2026-12-29 | C9 输出 + `ls docs/reviews/` | 首跑 6 条 ERR 全为证据文件待落盘/待提交；公开交付物合规扫描 83 文件 0 违规；体系隔离 0 违规 | `C1-C9-first.log` L22–L28 |
| QA 文档自检 | `qa-iter6` / 2026-12-29 | 行数、本机绝对路径、邮箱正则、禁用词/禁用行情方向词字面量扫描 | 测试计划 186 行、33,873 字节、issues=none（EXTRA-E7）；测试报告终态（§9 定稿后）外部自检 issues=none、行数 ≥20（无本机绝对路径、无个人邮箱、无禁用收益承诺词正向使用） | `EXTRA-first.log`/`EXTRA-final.log` EXTRA-E7；§9 |
| 审校落盘与 C9 机检口径核对 | `qa-iter6` / 2026-12-29 | 每 15 秒轮询 `docs/reviews/`（`reviews-poll.log`）；只读核对行数/字节/mtime/sha256 与 C9 最终结论段口径 | 领域审校 05:18:47 落盘（110 行、29,184 字节、sha256 `236c6dea…`；最终结论段含「通过」、不含「不通过」、含「驳回：0」；全文含 `L0`/`无法验证`/`REVIEW-2`/`REVIEW-4`/`防未来函数`/`倒推`）；合规审校 05:19:55 落盘（144 行、22,381 字节、sha256 `bff0f8d2…`；最终结论段含「通过」、不含「不通过」、含「驳回：0」；全文含 `引用`/`合规`）；均未代签 | `reviews-poll.log`；`C1-C9-final.log` L5–L6 |
| 终态复跑 AC1–AC9 | `qa-iter6` / 2026-12-29 | 两份审校报告落盘且满足 C9 口径后整块执行 `/tmp/iter6_req_qa.sh`；补跑 EXTRA-E1–E7 | 9/9 `PASS`、`exit_code=0`、无 `ERR` 行；AC1–AC8 输出与首跑一致；`AC9 PASS`；待提交集合 0 违规 | `C1-C9-final.log` L11–L24；`EXTRA-final.log` |
| 终态交付物指纹 | `qa-iter6` / 2026-12-29 | `wc -l` + `sha256sum`（EXTRA-E7） | `history_review.py` 1,716 行 `58677d8e…`、`review/__init__.py` 41 行 `a2254d81…`、模板 58 行 `a32476c8…`、测试 1,354 行 `4be8f897…`、usage 214 行 `71870885…`、样例 158 行 `8ed907f2…`；与首跑一致 | `EXTRA-final.log` EXTRA-E7 |

## 6. 失败项清单

- **终态：无失败项**（终态复跑 C1–C9 9/9 通过，均 `ACn PASS`、无 `ERR` 行、`exit_code=0`）。
- **历史（已解除）：**
  1. **C9 首跑 pending**：首跑唯一 FAIL 来自 QA 测试报告与两份审校报告尚未落盘（6 条证据 ERR，非构建缺陷）；公开交付物合规扫描 83 文件 0 违规、新增文件体系隔离 0 违规。QA 测试报告、原始日志落盘，两份审校报告落盘后终态复跑转为 `AC9 PASS`。
- **需构建修复项：无（终态）。**
- **审校非阻塞项（不阻断验收，QA 未修改交付物；记录备查）：**
  - 领域审校（110 行，最终结论：通过、驳回：0、阻塞项 0）非阻塞 N-1（Q7 两引文为 REVIEW-4 既有引文的间接语义支持，实现符合 REQ 冻结表与 rubric 子集约束）、N-2（`tests/test_history_review.py:677` 翻转对照测试的 `classes()` 仅比较部分字段元组，未按 REQ §4.10 第 7 项字面做三类集合全量 `sort_keys=True` JSON 比较；QA 的 C4 检查块独立做了全量 JSON 比较并通过，属测试断言可加强项）、N-3（REQ §4.1.2 正文「`period` 对象（9 键）」与表格/AC2 ②/C2 的 8 键不一致，属需求文字笔误，实现按 8 键通过）。
  - 合规审校（144 行，最终结论：通过、驳回：0、阻塞项 0）非阻塞 N-1（`docs/usage/history-review.md:149`「通用 ICT」位于否定边界句，按 REQ §2 标记规则允许）、N-2（`docs/usage/history-review.md:188` 占位符 `<只读语料目录>` 建议加引号）、N-3（`@char:` 定位串与 `@pytest.mark.parametrize`/`@runtime_checkable` 语法非邮箱、待提交路径不含 `@`）、N-4（Q7 引文逐字来自 rubric 既有 citations，无编造）、N-5（既有文件中的禁用词/外部体系词为拒答/否定语境，非本迭代新增）。
- **观察项（非失败，不影响判定）：**
  1. pytest 输出 1 条 warning，来自环境第三方 anyio 插件（`PytestRemovedIn10Warning`），非项目代码问题；`-q` 计数不受影响。
  2. Iteration 6 交付物含 1 项已跟踪文件增量修改（`src/premise_distill/review/__init__.py`，+25/-6；REQ §4.1.1 要求追加惰性导出且不得破坏既有导出与行为，既有 `test_entry_review.py` 45 passed 无回归）与 7 项新增未跟踪文件；C1/C9 的待提交集合与合规扫描按磁盘/`git ls-files --others` 执行，不依赖提交状态；提交后需按同一命令复跑。
  3. `EXTRA-first.log`/`EXTRA-final.log` 的 pytest warning 行含环境第三方插件路径（命令原始输出，未裁剪）；本测试报告仅引用计数/哈希，不引用该等路径。
  4. 两份审校报告分别为 110 行（领域）与 144 行（合规），均通过且驳回 0；QA 仅按 C9 机检口径核对文件存在/行数/关键词/结论行，未代签审校内容结论。

## 7. 未覆盖项与限制说明

1. **审校与 Leader 终验未由 QA 代签**：领域审校 `domain-review-iter6`、引用/合规审校 `compliance-review-iter6` 与 Leader `team-lead` 的逐条终验属其他角色职责；本报告仅代表 QA 独立执行 REQ §5.1 的结果。C9 仅按脚本口径核对审校报告存在/行数/关键词/驳回=0，不代签其内容结论。
2. **提交后复扫**：执行时本迭代交付物未纳入 `git ls-files`；C1/C9 已按待提交集合（`--others`）核对 0 违规，提交后需按同一命令复跑确认。
3. **人工核对项**：交付物指纹/行数、种子 summary 与 `record_review_case.json` 语义、样例与 CLI 字节一致性、`git status` 与语料只读边界由 QA 独立核对；L0 边界、复盘问题结构与《课本》§10.1·§10.2 及规则库一致性由领域审校复核，引用可回源与隐私/合规由合规审校复核。
4. **语料只读**：QA 未写入 `$XINSHEN_CORPUS_DIR`；全部命令只读（C1–C9 临时产物写在 `tempfile.TemporaryDirectory`；EXTRA 临时文件在 `/tmp`）；如发现语料被写入，立即中止并上报 Leader（REQ §6）。
5. **环境路径**：测试计划/报告不含本机绝对路径（语料根以 `$XINSHEN_CORPUS_DIR` 占位）；原始日志按实保留命令输出（含 `/tmp` 临时目录路径、pytest 第三方插件 warning 路径），报告引用时仅取计数/哈希。
6. **QA 产物影响**：QA 在 `docs/testing/` 写入的计划/报告/日志不在 C8 的公开交付物扫描范围；C9 另检查 QA 报告/raw 目录存在性、行数与关键词，终态复跑在该等产物落盘后执行。
7. **范围外**：未评价 Iteration 7–9 内容（ICT 教学、Skill 封装与 `make demo`、全量评测/CI 门禁/tag/Release 等）。

## 8. 总结论

- **QA 独立检查结论（终态复跑）：AC1–AC9 全部通过（9/9）。** 终态复跑整块 C1–C9 均 `PASS`、`exit_code=0`、无 `ERR` 行：`AC1 PASS 交付物 6 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规`、`AC2 PASS 顶层 20 键/L0 声明/summary/时间线/规则对照/做对·做错·待确认/期间过滤/三输入/错误码/CLI 全部通过`、`C3 corpus=set 报告引用 29 条回源通过；rubric 引用 148/148 回源通过` + `AC3 PASS Q1–Q8 覆盖 §10.1/§10.2；source_rule_ids REVIEW-2/REVIEW-4；引用四字段为 rubric 既有引用子集`、`AC4 PASS rule_comparison 全 unknown；盈亏翻转三类集合一致；禁用行情方向词 0 命中`、`AC5 PASS l2_not_supported/bad_context 正确；ohlcv_interface v0.2；visible_bars 未来 bar 0 泄漏；OHLCVAdapter 协议与 stub 断言通过`、`AC6 PASS 17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 —；确定性两跑一致`、`AC7 PASS 全量 ≥297；原有 ≥282；新测试 ≥15 且 hostile env 通过；0 skipped；关键字覆盖`（`C7 全量: passed=332 skipped=0 failed=0`；`C7 原有 14 文件: passed=282 skipped=0 failed=0`；`C7 新测试: passed=50 skipped=0 failed=0`；`C7 hostile env: passed=50 skipped=0 failed=0`）、`AC8 PASS usage/样例 达标；公开合规扫描 83 文件 0 违规；体系隔离 0 违规`、`AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据均在待提交集合`。
- 阈值计数全部满足（终态，与首跑 AC1–AC8 一致）：6 交付物齐备（`history_review.py` 1,716 行、`review/__init__.py` 41 行、模板 58 行、测试 1,354 行、usage 214 行、样例 158 行）；种子 summary `trades=6 open_positions=0 timeline_events=12 rule_comparison=5 pass=0 fail=0 unknown=5 na=0 did_right=5 did_wrong=1 to_confirm=18 review_questions=8 unverifiable=9 next_checklist=17 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`；`did_right` 5 项、`did_wrong` 1 项（SYN-0005 缺止损、不得反推）；引用 29 条回源通过、规则库 148/148、无 env `corpus=unset` 仍通过；盈亏翻转对照三类集合一致、`pass=0 fail=0`、8 个禁用行情方向词 0 命中；`l2_not_supported`/`bad_context`/`visible_bars`/`OHLCVAdapter` 通过；17 占位符、9+3 标题、首屏 5 关键词、样例逐字节一致（sha256 `8ed907f2…`）、null 渲染 `—`、两次 CLI 输出字节一致；pytest `total_passed=332 ≥ 297`、`orig_passed=282 ≥ 282`、`history=50 ≥ 15`、hostile env 50 passed、0 skipped；`test_repo_hygiene` 4 passed；既有三测试文件 125 passed（45/67/13）无回归；公开交付物合规扫描 `scanned=83` 0 违规、体系隔离 0 违规；领域审校 110 行（通过/驳回：0）、合规审校 144 行（通过/驳回：0），QA 报告与 raw 目录（5 个文件）齐备且均在待提交集合。
- 首跑记录：AC1–AC8 通过（8/8），AC9 首跑 FAIL（6 条证据待落盘 ERR，属预期 pending，非构建缺陷）；两份审校报告落盘（均通过、驳回 0）后终态复跑转为 AC1–AC9 全部通过（9/9），见 §9。
- 无失败项、无需构建修复项（终态）。遗留事项：Leader 按 REQ v1.0 逐条终验并写入 `docs/iterations/ITER-20261229-06-history-review.md`；交付物提交后按同一命令复跑 C1/C9 追踪文件扫描；领域审校 3 条与合规审校 5 条非阻塞项已记录（§6），均不阻断验收；审校结论由各自角色负责，QA 未代签。

## 9. 审校后终态复跑

- **触发与时间线（2026-12-29，UTC+8）**：
  - 05:13:50–05:14:25 首跑 `bash /tmp/iter6_req_qa.sh`（`C1-C9-first.log`）：AC1–AC8 PASS，AC9 FAIL（6 条证据 ERR）；
  - 05:14:48–05:15:50 首跑独立补充 EXTRA-E1–E7（`EXTRA-first.log`）；05:16 本测试报告首版落盘；
  - 05:17:13 开始每 15 秒轮询 `docs/reviews/`（`reviews-poll.log`）；
  - 05:18:47 领域审校 `domain-review-iter6` 落盘（110 行、29,184 字节、sha256 `236c6dea04dd…`；最终结论：通过、驳回：0、阻塞项 0，非阻塞 N-1–N-3）；
  - 05:19:55 合规审校 `compliance-review-iter6` 落盘（144 行、22,381 字节、sha256 `bff0f8d25bc0…`；最终结论：通过、驳回：0、阻塞项 0，非阻塞 N-1–N-5）；
  - 05:20:13 轮询确认两份审校报告均满足 C9 机检口径（`c9_ok=True`）；
  - 05:20:29–05:21:04 终态整块复跑 `bash /tmp/iter6_req_qa.sh` → `C1-C9-final.log`（28 行，`exit_code=0`）；
  - 05:21:11–05:21:34 终态独立补充 EXTRA-E1–E7 → `EXTRA-final.log`（143 行）；
  - 05:23–05:24 本测试报告终态更新；报告定稿后按 REQ §5.1 的 C9 段原样截取做 `POSTWRITE-C9` sanity 复检（追加于 `C1-C9-final.log` 末尾）。
- **环境与前置**：仓库根、分支 `iter/ITER-20261229-06-history-review`、HEAD `90a8ce413da13105e9b500f10e3ffb377aaa4aac`；Python 3.12.3、pytest 9.2.0；`$XINSHEN_CORPUS_DIR` 只读导出；REQ §5.1 块未变（1512 行，sha256 `691eb68c0c68f4119420edb86375902dbfa51495b0d21d5019429f1b9b681e3a`）；终态复跑日志 L5–L6 记录两份审校报告 sha256/行数（domain `236c6dea…`/110 行；compliance `bff0f8d2…`/144 行）。
- **FULL-BLOCK（`C1-C9-final.log` L11–L24，`exit_code=0`，无 `ERR` 行）**：`AC1 PASS 交付物 6 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规`；`AC2 PASS 顶层 20 键/L0 声明/summary/时间线/规则对照/做对·做错·待确认/期间过滤/三输入/错误码/CLI 全部通过`；`C3 corpus=set 报告引用 29 条回源通过；rubric 引用 148/148 回源通过`；`AC3 PASS Q1–Q8 覆盖 §10.1/§10.2；source_rule_ids REVIEW-2/REVIEW-4；引用四字段为 rubric 既有引用子集`；`AC4 PASS rule_comparison 全 unknown；盈亏翻转三类集合一致；禁用行情方向词 0 命中`；`AC5 PASS l2_not_supported/bad_context 正确；ohlcv_interface v0.2；visible_bars 未来 bar 0 泄漏；OHLCVAdapter 协议与 stub 断言通过`；`C7 全量: passed=332 skipped=0 failed=0`；`C7 原有 14 文件: passed=282 skipped=0 failed=0`；`C7 新测试: passed=50 skipped=0 failed=0`；`C7 hostile env: passed=50 skipped=0 failed=0`；`AC7 PASS 全量 ≥297；原有 ≥282；新测试 ≥15 且 hostile env 通过；0 skipped；关键字覆盖`；`AC8 PASS usage/样例 达标；公开合规扫描 83 文件 0 违规；体系隔离 0 违规`；`AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据均在待提交集合`；`ALL CHECKS PASS (AC1-AC9)`。
- **AC1–AC8 首跑/终态差异**：无（AC1–AC8 输出与计数逐字一致）；AC9 由 `FAIL`（6 条证据待落盘 ERR、`exit_code=1`）转为 `PASS`（0 违规、`exit_code=0`），唯一状态变化来源为 QA 测试报告、QA raw 目录与两份审校报告落盘并进入待提交集合。
- **独立补充（终态，`EXTRA-final.log`）**：
  - `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → `332 passed, 1 warning in 13.84s`，exit 0、0 skipped（首跑 14.61s，计数一致）；
  - `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env python3 -m pytest -q tests/test_history_review.py` → `50 passed, 1 warning in 1.70s`，exit 0、0 skipped（首跑 1.86s，计数一致）；
  - 无 `XINSHEN_CORPUS_DIR` C3 段复跑（163 行，sha256 `52335f3f…`）→ `C3 corpus=unset（以结构+子集校验判定）` + `AC3 PASS`，exit 0；
  - 两次 history review CLI `cmp` JSON/MD 均 exit 0；JSON sha256 `59e0d7ed…` 两次一致、MD sha256 `8ed907f2…` 两次一致；stdout 摘要两次同首跑；
  - `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` 与 `examples/reports/history-review-sample.md` `cmp` exit 0；sha256 均 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`（15,802 字节、158 行）；
  - `git status --porcelain` 为 1 项已跟踪文件增量修改（`review/__init__.py`，+25/-6）+ 12 项未跟踪条目（7 个新增交付物/需求/迭代文件、2 份审校报告、`docs/testing/` 计划/报告/raw 日志），无 `data/`/sqlite/db 条目；`git diff --cached --stat` 为空；待提交文件集合 196 条（QA 产物落盘后）；`tests/test_repo_hygiene.py` → `4 passed`；既有回归 `tests/test_entry_review.py` 45 passed、`tests/test_ledger_parse.py` 67 passed、`tests/test_ledger_xlsx.py` 13 passed（合计 125 passed，exit 0）；
  - 独立只读探针（EXTRA-E7）与首跑完全一致：CSV 直算 `trades=6 net_pnl_usd=1750.0 r_defined=5 r_undefined=1 stop_missing=["SYN-0005"]`；报告 `summary` 18 键一致；`did_right` 5 / `did_wrong` 1（SYN-0005，item 含「缺少初始止损」与「不得反推」）/ `to_confirm=18` / 引用 29 条；`case_semantics` 全部 true（声明未读取行情、免责声明、HTF/DOL/清扫/位移/盘前/滑点无法验证项、SYN-0005 不反推 R、无交易指令动词、种子全 synthetic、trade_id 顺序一致）；
  - 交付物指纹与首跑一致：`history_review.py` 1,716 行 `58677d8e…`、`review/__init__.py` 41 行 `a2254d81…`、模板 58 行 `a32476c8…`、测试 1,354 行 `4be8f897…`、usage 214 行 `71870885…`、样例 158 行 `8ed907f2…`。
- **审校文件核对（C9 机检口径）**：领域审校 110 行、29,184 字节、sha256 `236c6dea04ddba0b019d7399cdba4c0badf110aec8e520f66cf36485ae0ed9b3`：最后一条含「最终结论」行（L104）为「- 最终结论：通过（2026-12-29，`domain-review-iter6`，领域审校范围）。」，最终结论段（去 markdown 标记后）含「通过」、不含「不通过」、含「驳回：0」；全文无「最终结论：不通过」、无非零「驳回：N」；全文含 `L0`、`无法验证`/`unverifiable`、`REVIEW-2`、`REVIEW-4`、`防未来函数`/`visible_bars`/`as_of`、`倒推`。合规审校 144 行、22,381 字节、sha256 `bff0f8d25bc03c84c5003e315ed2b7b119472ee0e259eb39b3d09a68ba468f1c`：最后一条含「最终结论」行（L141）为「- **最终结论：通过**」，最终结论段含「通过」、不含「不通过」、含「驳回：0」；全文无「最终结论：不通过」、无非零「驳回：N」；全文含 `引用` 与 `合规`。QA 仅按 C9 机检口径核对文件存在/行数/关键词/结论行与待提交集合，不代签审校内容结论。
- **写后 sanity（POSTWRITE-C9，`C1-C9-final.log` 末尾）**：在本测试报告终态落盘后，按 REQ §5.1 的 C9 段原样截取（从 `/tmp/iter6_req_qa.sh` 的 `# ===== C9:` 至文件末尾，生成 `/tmp/iter6_c9_only.sh` 107 行、sha256 `999a02f5…`，前置 `cd` 与 `RC=0`）执行复检：2026-12-29 05:24:02 运行时报告 279 行、60,374 字节、sha256 `5f1c9eee…` → `AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据均在待提交集合`、`exit_code=0`；QA 产物（计划/报告/原始日志）不在 C8 的公开交付物扫描目录，C9 复检结果与终态整块一致。其后本节仅补充该结果措辞，并在本行落盘后执行 `POSTWRITE-C9-2` 复检（结果见 `C1-C9-final.log` 末尾）。
- **复测结论**：**AC1–AC9 全部通过（9/9）**；首跑 pending 的 AC9 已转为通过；两份审校报告均为「最终结论：通过、驳回：0」；终态 AC1–AC8 计数与首跑逐字一致（仅 AC9 由 FAIL 转为 PASS、待提交集合因证据落盘增加）；无 `ERR` 行、无失败项、无需构建修复项。QA 仅写入 `docs/testing/`（计划/报告/原始日志），未修改实现/模板/样例/测试/需求/审校文件，未执行 Git 写操作，未写入 `$XINSHEN_CORPUS_DIR`。
