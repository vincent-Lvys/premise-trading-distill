# ITER-20261229-09 测试报告：全量评测 + CI 门禁 + 开源发布 v0.1（`qa-iter9` 独立测试）

- 迭代：`ITER-20261229-09-eval-release`（分支 `iter/ITER-20261229-09-eval-release`；main 基线 `d0cc94d`；提交 `cde4761` → `d67ba42` → 修复提交 `ea1cb2e`）
- 测试角色：`qa-iter9`（独立测试/QA；未参与实现；只写 `docs/testing/ITER-20261229-09-eval-release-*` 与 `/tmp`；未修改交付物/REQ/ITER/CHANGELOG/源码/测试；未做任何 Git 写操作）
- 测试计划：`docs/testing/ITER-20261229-09-eval-release-test-plan.md`（100 行 / 29,155 字节 / sha256 `b25490fd4952ba69cb27af2db8440ebda821b33810d59e7b92d436f1a9257837`）
- 测试日期：2026-12-29（UTC）
- 报告状态：**定稿**（首跑、两份审校、终态 C1–C9 与 EXTRA 复跑全部完成；数据见 §3–§6、§10）
- 判定摘要：首跑 AC1–AC8 **PASS**、AC9 **FAIL**（仅证据时序：缺 QA 测试报告与合规审校报告；`EXIT=1`）；终态复跑 **AC1–AC9 全部通过**（`ALL CHECKS PASS (AC1-AC9)`，`EXIT=0`；§6）。两份审校最终结论均为「通过；驳回：0」。

## 1. 需求指纹与检查块独立提取

- 首测时冻结需求：`docs/requirements/REQ-20261229-09-eval-release.md` **v1.3**，2400 行 / 257,277 字节 / sha256 `39f307521f79ff359e3b516a43779015dd6a372009215a78512b5f6c645ad726`；QA 自行用 Python 从 REQ 提取唯一 `bash` 块，得 1792 行 / 93,475 字节 / sha256 `f1e0f14c530c456083b7c593627c0de4bce3f25f3d1ec69abb694822ffcabdb3`，`bash -n` 退出 0。
- 执行期间需求作者按 REQ §7 将需求由 v1.3 经 v1.4 修订为 **v1.5**（2402 行 / 262,422 字节 / sha256 `d1eb5a33e6f9a2dfc6cb7086d9ba10c29c5dd79959c9e4683a5ca8de3cc0f3fc`）。QA 对 v1.5 重新独立提取唯一 `bash` 块到 `/tmp/iter9_req_qa.sh`：**1792 行 / 93,515 字节 / sha256 `a2ca7bfd84e0631d9018ead0bcf0645ddc73a60b71ff3c335f4115d13226a097`**，`bash -n` 退出 0；v1.3→v1.5 检查块仅 3 行变化（L290 `new_scope = list(NEW_PLUS_MOD)`、L311 `iso_scope = list(NEW_PLUS_MOD) + ["CHANGELOG.md"]`、L1656 `git diff --name-only --diff-filter=MD d0cc94d`）。本报告与全部终态证据以 v1.5 检查块为准。
- 关键交付物指纹（QA 独立核对）：`evals/results/v0.1.0.json` 9,838 字节 / sha256 `17396a2aba72f301d14c11c14d5d4569de5e8e6ba15915a0115e90cede27911a`；`knowledge/corpus_fingerprints.json` 229,710 字节 / sha256 `b32d64af0c5e99cdc49a9f94e559afa90665b18195532851cdec164af28c0660`（`fingerprints_sha256=d1b4c83725e31b1e3a60a75cf4f6f474a7f97536adc94f377a87a905bd9a01fd`）；`LICENSE` sha256 `fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498`；`.gitleaks.toml` 17 行 / sha256 `e25ea2ebe8d5da53834ba570f3cd26d7372a58257d2e78f7453f39d6ca9dce2f`；`.github/workflows/ci.yml` 143 行 / sha256 `23c4e6f3fed22e4d012c19561d89ef01a5d0182683f02d77fba4cad14bf4abdf`；`evals/run_all.py` sha256 `f6f2576fa5ba5cf6d3990a890ee4d562b9a36c0b195a9efa33be21b0a87bc2b3`。

## 2. 测试环境（实测）

- Linux（WSL2）；Python 3.12.3；pytest 9.2.0；PyYAML 6.0.1；git 2.43.0；HEAD `ea1cb2e`，工作树仅含未跟踪的 QA/审校证据文件。
- `make` **不可用**、`gitleaks` **不可用**（`command -v` 为空）→ 按 REQ §4.7.4/§4.7.5/§6 口径：C5 打印 `NOTE AC5` 并用 stdlib 凭据扫描兜底；EXTRA E6 以「克隆 + 待提交集合叠加的干净副本 + `sh -c` 等价执行 7 条 recipe」验证；真实 `make` 与 gitleaks 由 CI 证据覆盖（§7）。
- 检查块均以 `env -u XINSHEN_CORPUS_DIR` 执行（corpus=unset）；hostile env 为 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`；EXTRA 的可选回源检查只读使用 `$XINSHEN_CORPUS_DIR`（日志统一以 `$XINSHEN_CORPUS_DIR` 占位，不写本机字面量）。
- 本地 `data/` 存在（gitignored，含 `data/index.sqlite` 与 `data/cleaned/`）→ C2 `retrieval_live=ran`；干净副本与 CI 无 `data/` 走 `SKIP retrieval_live: index_missing`。
- `evals/results/v0.1.0.json` 的 `compliance.metrics.files_scanned=138` 在 QA/审校证据文件落盘后保持不变（这些目录不在公开合规扫描范围）。

## 3. 首跑（First）

- 主日志：`docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first.log`（23 行 / 1,549 字节 / sha256 `fcc59ead792e515a6f748fa6e3b0bd1a0cd3fe3a55e8da5fcc045416357e9b3c`），v1.5 块，2026-12-29T02:15:42Z → 02:21:09Z（5 分 27 秒），`EXIT_CODE=1`，stderr 为空。输出摘录：
  - `AC1 PASS deliverables=20 pending=275`
  - `AC2 PASS suites=11 passed=429 retrieval_live=ran`
  - `AC3 PASS report_lines=231 suites=11 passed_sum=429`
  - `NOTE AC4: XINSHEN_CORPUS_DIR unset/invalid; skip build_leakage_fingerprints corpus-on --check`；`AC4 PASS fingerprints=8494 bytes=229710 commits=33 corpus_off`
  - `NOTE AC5: gitleaks not installed locally; fallback stdlib credential scan over pending files`；`AC5 PASS ci_steps=11 gitleaks=fallback clean=make=no`
  - `AC6 PASS docs=5 license_sha_ok changelog_tokens=10 pyproject=0.1.0`
  - `AC7 PASS pytest_passed=719 collected=719 new=133 orig16=489 iter8=97 hostile=133`
  - `AC8 PASS files_scanned=138 citations=318 chars=7373 max=68`
  - `NOTE AC9: tag v0.1.0 not created yet (Leader post-delivery action per REQ 4.9)`；`ERR AC9: missing docs/testing/ITER-20261229-09-eval-release-test-report.md`、`ERR AC9: missing docs/reviews/ITER-20261229-09-eval-release-compliance-review.md`；`AC9 FAIL errors=2`；`SOME CHECKS FAILED (RC=1)`
- 首跑前的失败/中断尝试（原始日志保留在 raw 目录，均为并发时序或 v1.3 缺陷，非交付物问题）：
  - `C1-C9-first-interrupted-v13.log`（26 行）：v1.3 块首跑 01:36:26Z 期间 REQ 被并发修订，C2 报 `repo changed during eval runs`；且 v1.3 块 C8 未加 `--diff-filter=MD`，把提交后新增交付物误判为 MOD6 之外（v1.4/v1.5 已修复）。
  - `C1-C9-first-attempt2-domain-review-race.log`（24 行）：v1.5 块 01:55:29Z 运行期间领域审校文件于 01:55:49Z 落盘，仅 C2 快照 FAIL，其余 AC1、AC3–AC8 PASS。
  - `C1-C9-first-attempt3-terminated.log` / `C1-C9-first-attempt4-terminated.log`（各 8 行）：02:07:11Z / 02:07:57Z 两次运行在 C2 阶段被外部终止（`Terminated`，退出 144），未产出判定。

## 4. 独立补充验证 EXTRA-first

- 日志：`docs/testing/ITER-20261229-09-eval-release-raw/EXTRA-first.log`（15 行 / 2,221 字节 / sha256 `713fc10ea4a56ec5e5ab5bae8508c458c61694687afcd258d94be12a56c9f932`），2026-12-29T02:21:35Z → 02:27:12Z，`EXIT=1`，`total=13 passed=11 failed=2`，stderr 空。逐项：
  - E1 PASS：全量 pytest 719 passed / 0 skipped / 0 failed / 0 errors；E2 PASS：hostile 下 4 新测试 133 passed；E3 PASS：collect-only 新 4 文件 46/26/19/42 合计 133、原 16 文件 489、Iter8 两文件 97。
  - E4 PASS：JSON canonical/键/阈值/指标一致；报告 231 行 / 9 H2 / 35 关键词 / 表格 11 行逐行一致；JSON 指纹 stride-1 滑窗 0 命中。
  - E5 **FAIL（QA 脚本自身缺陷，非交付物问题）**：脚本把 `scan_history.py` 摘要中的字符串 `"0"` 直接与整数 `0` 比较（`kv.get(k) != 0` 恒真）。实际输出为 `HISTORY_SCAN commits=33 blobs=305 blobs_skipped=2 paths=269 current_files=277 fingerprints=8494 fingerprint_hits=0 path_violations=0 email_violations=0 credential_violations=0 commit_message_violations=0` 与 `HISTORY_SCAN PASS`；指纹 13 键 / 8,494 条 24-hex / sha256 重算一致 / `--json` 两跑逐字节一致 / 错误路径均退出 2 / 只读回源 `FINGERPRINTS_CHECK PASS` 与 `--out` 逐字节一致（corpus-on 检查在日志中记为 `corpus_on_check=PASS out_cmp=OK` 前的部分已完成）。已修正脚本类型转换，终态复跑见 §6。
  - E6 PASS：`ci.yml` 11 步冻结顺序与命令子串、`.gitleaks.toml` 唯一窄豁免（path 仅匹配 2 份 Iter7 raw 日志、regex 严格锚定 64-hex）、`Makefile` 7 条 recipe 精确；干净副本（clone + 待提交集合，无 `data/`）demo 5 产物三方逐字节一致，demo-check / eval-check / scan-history / test（719 passed）全过。
  - E7 PASS：CI run 52424354766（`d67ba42`）success、11 个工作流步骤全 success、`no leaks found`、commits=32 blobs=301；run 52429108781（`ea1cb2e`）success、11 步全 success、`no leaks found`、commits=33 blobs=305（详见 §7）。
  - E8 PASS：待提交集合 278 文件、扫描 277（跳过 1 个二进制夹具）、路径/邮箱/凭据 0 违规；`data/` 不在待提交集合且 `data/index.sqlite` 未跟踪。
  - E9 PASS：引用预算重算 318 条（rubric 148 + terminology 37 + cases 72 + teaching 61）/ 7,373 字符 / 单条最大 68；`git diff --name-only --diff-filter=MD d0cc94d` 恰为 MOD6 6 个修改文件；不可变路径 diff 为 0。
  - E10 PASS：5 份开源文档行数/H2/关键词全过（README 169 行/12 H2、CONTRIBUTING 74/6、SECURITY 52/5、THIRD_PARTY_NOTICES 42/5、release notes 83/7）；`LICENSE` 子串/sha/无 diff；`CHANGELOG.md` 10 token/13 关键词/9+8 禁用词零字面量；`pyproject.toml` diff 恰 1 行；`NEW_PLUS_MOD` 9+8 禁用词与语料 token 零、体系隔离 0；14 新文件无本机路径/邮箱/凭据。
  - E11 PASS：`evals/run_all.py --suite all --out` 两次 + hostile 与入库逐字节一致；`--check` PASS / 篡改 FAIL；`citations_corpus`（只读 `$XINSHEN_CORPUS_DIR`）PASS 328；`retrieval_live` ran。
  - E12 **FAIL（外部并发写入，非交付物问题）**：EXTRA 窗口内他方写入 3 处 — 领域审校文件 02:22:28Z 更新定稿、合规审校文件 02:25:01Z 新建、并行 pytest 生成 `scripts/__pycache__/scan_history.cpython-312.pyc`。交付物运行器/扫描脚本本身未写仓库（A2/C7 的 0 写入快照在首跑均 PASS）。静默窗口终态复跑见 §6。
  - E13 PASS：QA 证据自检 6 文件，本机路径 / 邮箱 / 凭据 / 9 个收益承诺类禁用词 / 8 个行情方向词 / 非零驳回与否定最终结论字面量均 0 命中（首跑时报告尚不存在：`report_present=False`）。

## 5. 逐 AC 结论

| AC | 首跑（C1-C9-first.log） | 证据/备注 | 终态 |
|---|---|---|---|
| AC1 交付物/卫生/依赖/CLI | PASS（deliverables=20 pending=275） | 20 文件齐备且在待提交集合；EXTRA E8/E10 独立复核同过 | 通过（`C1-C9-final.log`） |
| AC2 评测运行器 11+2 套件/确定性 | PASS（suites=11 passed=429 retrieval_live=ran） | 11 套件顺序与阈值一致、hostile 逐字节一致、篡改 FAIL、0 写入；EXTRA E1/E2/E11/E12 | 通过（`C1-C9-final.log`） |
| AC3 结果 JSON 与评测报告 | PASS（report_lines=231 suites=11 passed_sum=429） | canonical/键/阈值/表格一致；EXTRA E4 | 通过（`C1-C9-final.log`） |
| AC4 n-gram 指纹/生成器/全历史扫描 | PASS（fingerprints=8494 bytes=229710 commits=33 corpus_off） | 本机 corpus 未设走 corpus_off + NOTE；EXTRA E5 复核 corpus-on `--check`/`--out` 一致 | 通过（`C1-C9-final.log`） |
| AC5 CI 门禁/gitleaks 配置/Makefile/干净副本 | PASS（ci_steps=11 gitleaks=fallback clean=make=no） | 本机无 make/gitleaks 按 REQ 等价口径；EXTRA E6/E7/E8；真实 gitleaks 证据见 §7 | 通过（`C1-C9-final.log`） |
| AC6 开源文档/LICENSE/CHANGELOG/pyproject | PASS（docs=5 license_sha_ok changelog_tokens=10 pyproject=0.1.0） | EXTRA E10 独立复核行数/H2/关键词/sha/diff | 通过（`C1-C9-final.log`） |
| AC7 测试与回归 | PASS（pytest_passed=719 collected=719 new=133 orig16=489 iter8=97 hostile=133） | 0 skipped；EXTRA E1/E2/E3/E12 | 通过（`C1-C9-final.log`） |
| AC8 合规扫描/体系隔离/引用预算/不可变路径 | PASS（files_scanned=138 citations=318 chars=7373 max=68） | 10 类违规 0；EXTRA E9 引用重算一致；`files_scanned=138` 未漂移 | 通过（`C1-C9-final.log`） |
| AC9 QA 与审校证据/ITER | FAIL（errors=2：缺 QA 报告与合规审校报告；`NOTE AC9` tag 未创建属交付后动作） | 两份审校已落盘并通过 C9 机检复核（§8）；终态 `AC9 PASS plan=ok report=ok raw_files=6 domain=ok compliance=ok iter=ok` | 通过（`C1-C9-final.log`） |

## 6. 终态复跑（定稿）

- `C1-C9-final.log`（v1.5 块，HEAD `ea1cb2e`，2026-12-29T02:30:39Z → 02:35:46Z，`EXIT=0`，stderr 空）：21 行 / 1,514 字节 / sha256 `5af9b1ad684bc78cdae771a456b32d443014cd2c2c8e129c94137d3ee024a8a9`。输出：`AC1 PASS deliverables=20 pending=279`、`AC2 PASS suites=11 passed=429 retrieval_live=ran`、`AC3 PASS report_lines=231 suites=11 passed_sum=429`、`AC4 PASS fingerprints=8494 bytes=229710 commits=33 corpus_off`、`AC5 PASS ci_steps=11 gitleaks=fallback clean=make=no`、`AC6 PASS docs=5 license_sha_ok changelog_tokens=10 pyproject=0.1.0`、`AC7 PASS pytest_passed=719 collected=719 new=133 orig16=489 iter8=97 hostile=133`、`AC8 PASS files_scanned=138 citations=318 chars=7373 max=68`、`AC9 PASS plan=ok report=ok raw_files=6 domain=ok compliance=ok iter=ok`、`ALL CHECKS PASS (AC1-AC9)`；`NOTE AC4`（corpus unset 跳过 corpus-on）、`NOTE AC5`（gitleaks 缺失走 stdlib 兜底）、`NOTE AC9`（tag 未创建属交付后动作）按口径出现。
- `EXTRA-final.log`（E1–E13，修正 E5 类型比较后；2026-12-29T02:35:55Z → 02:41:26Z，`EXIT=0`，stderr 空）：15 行 / 2,216 字节 / sha256 `b430194084dd4d0d14e5ab6f56947092d736b0cd41cb08cad8302873e53c7a0d`；`total=13 passed=13 failed=0`。要点：E1 719 passed、E2 133 passed、E3 133（46/26/19/42）orig16=489 iter8=97、E4 PASS、E5 PASS（scan_history `commits=33 blobs=305 blobs_skipped=2 paths=269 current_files=279 fingerprints=8494` 五类违规 0；corpus-on `--check`/`--out` 一致）、E6 PASS（干净副本 5 产物三方一致 + recipe 等价）、E7 PASS（两 CI run 11/11 步全过 + `no leaks found`）、E8 PASS（pending=280 扫描 279 skipped_binary=1 违规 0）、E9 PASS（318/7,373/68；M/D=MOD6；immutable 0）、E10 PASS、E11 PASS（citations_corpus PASS328、retrieval_live ran）、E12 PASS（repo_tree_unchanged=True data_unchanged=True porcelain_unchanged=True status_lines=5）、E13 PASS（QA 证据自检 9 文件 0 违规，report_present=True）。
- `C1-C9-final-after-review.log`：本报告定稿后于静默仓库执行（首部记录当时 REQ v1.5 / QA 计划 / 本报告定稿 / 领域审校 / 合规审校 的行数+字节+sha256 快照，随后为 v1.5 检查块完整输出与 `EXIT_CODE`）；实际输出以该日志为准。
- 说明：终态时点磁盘上合规审校报告终稿为 127 行 / 37,476 字节 / sha256 `d50af46bc2bf528974479c9920d132ffbf58f23c3c241aa04ec9938bc15c2964`（合规审校 02:25Z 落盘的终稿版本，替代其此前 32104eb5… / 0c83f12b… 旧版）；领域审校为 118 行 / 27,416 字节 / sha256 `d6ed94c8…`。

## 7. CI 与 gitleaks 证据（只读核验）

- run **52424354766**（`workflow_dispatch`，分支 `iter/ITER-20261229-09-eval-release`，HEAD `d67ba42`，conclusion `success`）：11 个工作流步骤全部 success；日志含 `719 passed`（两次）、`EVAL_ALL PASS suites=11 passed=429 failed=0`（两次）、`DEMO_OK out_dir=… files=5`、`DEMO_CHECK PASS files=5`、`SCANNED_FILES 268`、`PROBLEMS 0`、`HISTORY_SCAN commits=32 blobs=301 blobs_skipped=2 paths=269 current_files=268 fingerprints=8494 fingerprint_hits=0 path_violations=0 email_violations=0 credential_violations=0 commit_message_violations=0`、`HISTORY_SCAN PASS`、gitleaks v8.18.4 `no leaks found`。
- run **52429108781**（`workflow_dispatch`，HEAD `ea1cb2e`，conclusion `success`）：11 个工作流步骤全部 success；日志含 `719 passed`（两次）、`EVAL_ALL PASS suites=11 passed=429 failed=0`（两次）、`DEMO_OK out_dir=… files=5`、`DEMO_CHECK PASS files=5`、`SCANNED_FILES 268`、`PROBLEMS 0`、`HISTORY_SCAN commits=33 blobs=305 blobs_skipped=2 paths=269 current_files=268 fingerprints=8494 fingerprint_hits=0 path_violations=0 email_violations=0 credential_violations=0 commit_message_violations=0`、`HISTORY_SCAN PASS`、gitleaks `no leaks found`。
- 说明：QA 本机无 gitleaks；CI 真实 gitleaks 运行（v8.18.4 + checksums，`detect --source . --config .gitleaks.toml --log-opts="--all"`）的 `no leaks found` 与 `.gitleaks.toml` 唯一窄豁免（1 条 path 正则仅匹配 2 份 Iter7 raw 日志、1 条锚定 64-hex 正则仅匹配公开样例 sha256 值）为 AC5 的等价证据。

## 8. 审校报告核验（独立 C9 机检口径复算）

- 领域审校 `docs/reviews/ITER-20261229-09-eval-release-domain-review.md`：118 行 / 27,416 字节 / sha256 `d6ed94c869befef4c016ef10df2c4fa41affbc060bc790fd6007c605e4d8e1f5`；最终结论「通过；驳回：0（阻塞项 0 条）」；初审阻塞项 B-1 已在 `ea1cb2e` 关闭，非阻塞 N-1 至 N-5；14 关键词全含，最终结论段无否定结论。
- 合规审校 `docs/reviews/ITER-20261229-09-eval-release-compliance-review.md`：127 行 / 37,476 字节 / sha256 `d50af46bc2bf528974479c9920d132ffbf58f23c3c241aa04ec9938bc15c2964`；最终结论「通过；驳回：0（阻塞项 0 条）」；审校期间发现并报告的 B-1 至 B-4 均已闭环，非阻塞 O-1 至 O-10；10 关键词 + `XINSHEN_CORPUS_DIR`/`CitationValidator` 全含。
- 两份报告均满足 REQ C9 机检条件（≥20 行、最终结论段含「通过」且不含否定、含「驳回：0」、全文无否定最终结论字面量与非零驳回）。合规审校意见：建议 QA 在本报告落盘后于静默仓库终态复跑 C1–C9。

## 9. 偏差与观察

1. REQ 并发修订 v1.3→v1.4→v1.5：QA 已独立重新提取并核验 v1.5 块（1792 行 / 93,515 字节 / `a2ca7bfd…`）；v1.3 块首跑失败的两条（AC2 并发写、AC8 缺 `--diff-filter=MD`）已在 v1.5 消除；所有终态证据以 v1.5 块为准。
2. 并发写入时序：C2 的整仓快照会把任何并行写入记为失败（attempt2 领域审校 01:55:49Z、EXTRA-first E12 审校更新/新建与并行 pytest 生成 `scripts/__pycache__/scan_history.cpython-312.pyc`）；均非交付物问题，静默窗口复跑验证。
3. 02:07Z 两次运行被外部终止（`Terminated`/退出 144），未产出判定；已重跑并留存日志；未发现交付物造成该现象。
4. 本机无 `make`/`gitleaks`：按 REQ 冻结等价口径在本地验证并以 CI 真实运行作证据（§7）。
5. `scan_history.py` 本地 `current_files=277`（待提交集合含未跟踪 QA/审校证据）与 CI `current_files=268`（仅已跟踪）差异符合口径（合规审校 O-10）；`fingerprints=8494`、五类违规 0 一致。
6. `files_scanned=138` 在 QA 计划/报告/raw 与两份审校报告落盘后未变（EXTRA E4/E9/E10 与 C8 均复核）。
7. 首跑 EXTRA 的 E5 FAIL 为 QA 脚本自身的字符串/整数比较缺陷（已修正，非交付物缺陷）；E12 FAIL 为外部并发写入；终态复跑见 §6。
8. 草稿时点 `docs/iterations/ITER-20261229-09-eval-release.md` 仍为 72 行立项记录（含「交付后复核」字样，满足 C9 文本机检）；Leader 将在交付后实填 QA/审校摘要与交付后复核记录。

## 10. 证据文件清单

| 证据 | 行数 | 字节 | sha256（前 16 位） |
|---|---|---|---|
| `docs/testing/ITER-20261229-09-eval-release-test-plan.md` | 100 | 29,155 | `b25490fd4952ba69` |
| `docs/testing/ITER-20261229-09-eval-release-test-report.md`（本文件，定稿） | — | — | 定稿 sha256 见 `C1-C9-final-after-review.log` 首部快照 |
| `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first.log` | 23 | 1,549 | `fcc59ead792e515a` |
| `docs/testing/ITER-20261229-09-eval-release-raw/EXTRA-first.log` | 15 | 2,221 | `713fc10ea4a56ec5` |
| `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first-interrupted-v13.log` | 26 | 1,896 | `7559d146b3a9f10d` |
| `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first-attempt2-domain-review-race.log` | 24 | 1,600 | `b38f3ca17371a4a8` |
| `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first-attempt3-terminated.log` | 8 | 562 | `d407608094476a6a` |
| `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first-attempt4-terminated.log` | 8 | 562 | `a672e30cc8160371` |
| `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-final.log` | 21 | 1,514 | `5af9b1ad684bc78c` |
| `docs/testing/ITER-20261229-09-eval-release-raw/EXTRA-final.log` | 15 | 2,216 | `b430194084dd4d0d` |
| `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-final-after-review.log` | 报告定稿后执行（首部快照 + 检查块完整输出） | — | 见日志 |
