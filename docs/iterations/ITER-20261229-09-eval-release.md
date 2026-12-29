# ITER-20261229-09：Iteration 9 — 全量评测 + CI 门禁 + 开源发布 v0.1

- 日期：2026-12-29
- 状态：**验收通过（AC1–AC9 9/9 通过）**；分支 `iter/ITER-20261229-09-eval-release`，提交链 `d0cc94d`（main 基线）→ `cde4761` → `d67ba42` → `ea1cb2e` → 证据提交 → 交付后复核提交 → 合并入 main（`--no-ff`）
- Leader：主会话（team-lead）
- 迭代类型：评测/CI/文档/发布迭代（分支 `iter/ITER-20261229-09-eval-release`，从 main `d0cc94d` 创建）
- 需求 ID 与 AC：`REQ-20261229-09-eval-release` **v1.5**（v1.0 → v1.1 → v1.2 → v1.3 → v1.4 → v1.5；2,402 行 / 262,422 字节 / sha256 `d1eb5a33e6f9a2dfc6cb7086d9ba10c29c5dd79959c9e4683a5ca8de3cc0f3fc`；§5.1 唯一 bash 检查块 1,792 行 / 93,515 字节 / sha256 `a2ca7bfd84e0631d9018ead0bcf0645ddc73a60b71ff3c335f4115d13226a097`）
- 计划依据：`docs/development-plan.md` v0.4 §4.1（门禁）、§5 Iteration 9（阶段三：评测固化与开源发布）、§6（最终产物清单 / v0 发布物）、§7（角色与流程）
- 触发：用户 2026-12-29 指示按整个开发计划连续开发、做好测试，直到全部功能完成（Iteration 1–8 已完成并推送；Iteration 9 为计划最后一步）

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、分配、组织需求/实现/QA/审校、按冻结 AC 终验、迭代记录与汇报、提交/合并/推送、创建 tag `v0.1.0` 与 GitHub Release；不写本迭代实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter9` | 撰写并冻结 REQ/AC：全量评测套件口径与阈值、`evals/results/v0.1.0.json` 结构、`docs/evals/eval-report-v0.1.md`、CI 完整门禁（含干净 clone + `make demo`、卫生扫描、gitleaks、全历史 + n-gram 指纹扫描）、README/CONTRIBUTING/SECURITY/THIRD_PARTY_NOTICES/LICENSE/CHANGELOG、发布清单（tag/Release 由 Leader 在合并且 CI 绿后执行）、测试与单 bash 检查块；不实现 |
| 评测/历史扫描工程师（构建） | `build-eval-iter9` | `evals/run_all.py` 全量评测套件、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`knowledge/corpus_fingerprints.json`、`scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py`、`tests/test_eval_full.py`、`tests/test_history_scan.py` |
| CI/发布工程（构建） | `build-ci-iter9` | `.github/workflows/ci.yml` 完整门禁（pytest、全量评测与结果一致、干净 clone + `make demo`/`make test`、`git ls-files` 卫生/隐私扫描、全历史扫描、gitleaks v8.18.4）、`Makefile` 7 目标、`.gitleaks.toml`、`tests/test_ci_release.py` |
| 文档/发布材料（构建） | `build-docs-iter9` | `README.md`（v0.1.0 重写）、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`docs/releases/v0.1.0.md`、`CHANGELOG.md`（Iter9 条目与 `[0.1.0]` 发布节）、`pyproject.toml`（仅 version 行 `0.0.0` → `0.1.0`）、`tests/test_release_docs.py`；校验 `LICENSE` 不改 |
| 独立测试/QA | `qa-iter9` | 按冻结 AC 写测试计划、独立提取并执行检查块、独立复跑全量评测/干净副本 `make demo` 等价 recipe/历史扫描/引用回源/EXTRA E1–E13、保存原始日志、出测试报告；非构建角色 |
| 领域审校 | `domain-review-iter9` | 独立审校全量评测口径与结果（阈值、指标、引用可解析/编造来源/检索 `recall@5`/拒答/规则三态/确定性/禁用词）、评测报告与 README/发布说明的领域准确性、发布材料与实现一致；不参与实现 |
| 引用/合规审校 | `compliance-review-iter9` | 独立复核全历史 + n-gram 指纹扫描、gitleaks、隐私/邮箱/凭据/本机路径、引用回源与预算、禁用词、体系隔离、第三方法律与 LICENSE/THIRD_PARTY_NOTICES、干净 clone、CI 门禁与发布清单；不参与实现 |

> 计数：≥7 个不同子 agent + 主会话 Leader；QA 与全部构建不同 agent；领域审校与引用/合规审校均独立于构建与 QA。

## 内容范围

**范围**（`docs/development-plan.md` v0.4 §5 Iteration 9）：

1. **全量评测**：以既有种子与资产为输入（`evals/seed/citation_cases.json` 10、`evals/seed/retrieval_queries.json` 20 与 `evals/retrieval_golden.json` 20 正例 + 6 负例、`evals/seed/refusal_cases.json` 15、`evals/seed/rule_tristate_cases.json` 9、`evals/seed/teaching_qa.json` 3、`evals/seed/record_review_case.json`、`evals/seed/synthetic_ledger.csv`、`knowledge/`、`skills/premise-trading/`、`examples/demo/`），在 `evals/run_all.py` 固化 11 个门禁套件（`schema`、`citations`、`retrieval`、`refusal`、`tristate`、`teaching`、`record_review`、`entry_review`、`demo`、`compliance`、`determinism`）+ 2 个可选套件（`citations_corpus`、`retrieval_live`，不属 `all`、不写入 JSON）；产出确定性 `evals/results/v0.1.0.json` 与 `docs/evals/eval-report-v0.1.md`。
2. **CI 完整门禁**（`.github/workflows/ci.yml`，11 步）：pytest、schema、全量评测 + `cmp` 一致、干净 clone（无原始语料、无 `data/`）`make demo` 5 产物 + `make demo-check` + `make test` + clean eval `cmp`、`git ls-files` 卫生隐私扫描、全历史 + n-gram 指纹扫描、gitleaks v8.18.4（checksums 校验）；本地无 `make`/`gitleaks` 按 REQ 冻结等价口径。
3. **全历史扫描 + n-gram 指纹**：`knowledge/corpus_fingerprints.json`（仅哈希与计数）、`scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py`（全历史 blob、提交元数据与待提交集合；五类违规：路径/邮箱/凭据/提交信息/指纹命中）。
4. **开源发布材料**：`README.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`docs/releases/v0.1.0.md`、`CHANGELOG.md` `[0.1.0] - 2026-12-29`、`pyproject.toml` version `0.1.0`；`LICENSE`/`.gitignore` 不变；tag `v0.1.0` + GitHub Release 由 Leader 在合并入 main 且 CI 绿后执行（§4.9）。
5. **测试与检查块**：4 个新测试文件共 133 tests（阈值 25/15/12/12、合计 ≥64；全量 ≥650、原 16 文件 ≥489、Iter8 两文件 ≥97）零回归；REQ §5.1 单 bash 检查块 `AC1`–`AC9`（提交前/提交后均可判定，不联网、不写仓库）。

**范围外**：修改 `src/premise_distill/` 既有业务语义、既有 `knowledge/`（`corpus_fingerprints.json` 除外）、`evals/seed/`、`examples/`、`skills/`、`docs/usage/` 既有文件、`LICENSE`、`.gitignore`、改写 Git 历史、真实行情/下单/LLM、打 tag 以外的 GitHub 设置变更。

## 关键约束（Leader 预先告知，写入 REQ 冻结）

- **仓库卫生**：tracked 路径不得含 `data/`、`token`、`@`、`.sqlite/.db`、媒体后缀、`.raw.txt`、语料目录段、语料课本文件名；新交付物路径不触发。
- **合规**：9 个收益承诺类禁用词与 8 个行情方向词在 14 新 + 6 修改文件（`NEW_PLUS_MOD` = 14 新文件 + `README.md`、`Makefile`、`pyproject.toml`、`.github/workflows/ci.yml`、`evals/run_all.py`）与 `CHANGELOG.md[0.1.0]` 中零字面量（否定不豁免；匹配用字符串拼接）；三种语料 token 零；体系隔离按 `SYSOK` ±1 行；新建文件不写本机绝对路径（统一 `$XINSHEN_CORPUS_DIR`）；无个人邮箱/真实姓名/Cookie/Token/密码/凭据；无原始语料全文/完整文字稿/Discord/Notion/课本全文/真实交割单；必须有「仅供学习研究，不构成投资建议」声明。
- **引用**：公开引用只来自既有知识资产短引（318 条 / 7,373 字符 ≤ 12,000；单条最长 68 ≤ 120；不新增/改写）；不得编造引用；`CitationValidator` 回源 valid。
- **指纹/历史扫描**：n-gram 指纹数据只存 24-hex 哈希，不含原文；全历史扫描只读、不重写历史。
- **CI 门禁**：`permissions: contents: read`、不依赖私有 secret；只用公开 action / 固定版本工具 / 标准库脚本；不在 CI 中读取原始语料。
- **AGENTS 规则**：所有子 agent 不做 Git 写操作；QA 与审校输出分别写 `docs/testing/` 与 `docs/reviews/`；子 agent 只在各自负责路径写文件。

## 输入证据

- `docs/development-plan.md` v0.4 §4.1、§5 Iteration 9、§6、§7
- Iteration 0–8 产物：`src/premise_distill/`、`knowledge/`、`evals/`、`scripts/`、`skills/premise-trading/`、`examples/demo/`、`docs/usage/*`、`docs/evals/*`、`docs/iterations/ITER-20261229-08-skill-demo.md`
- 当前仓库状态：main `d0cc94d`（253 tracked 文件、30 提交、无 tag、无 Release）；`evals/run_all.py` 仅 `schema` 套件；`README.md` 仍为 Iteration 0 描述；`LICENSE` 已含 MIT + CC BY 4.0
- `evals/seed/*.json`、`evals/retrieval_golden.json`、`evals/results/*.json`、`evals/schema/*.json`
- `tests/test_repo_hygiene.py`、`tests/test_email_scan.py`、`.github/workflows/ci.yml`
- Iteration 8 QA/审校报告范本：`docs/testing/ITER-20261229-08-skill-demo-{test-plan,test-report}.md`、`docs/reviews/ITER-20261229-08-skill-demo-{domain,compliance}-review.md`

## QA 测试报告摘要

- 独立测试/QA：`qa-iter9`（未参与实现）。
- 产物：
  - 测试计划：`docs/testing/ITER-20261229-09-eval-release-test-plan.md`（100 行 / 29,155 字节，sha256 `b25490fd4952ba69cb27af2db8440ebda821b33810d59e7b92d436f1a9257837`，含 `AC1`）；
  - 测试报告：`docs/testing/ITER-20261229-09-eval-release-test-report.md`（114 行 / 20,541 字节，sha256 `446189f5b02283d6ccd8741efd96e7fa154bc6e3979264556d5aac878ad0a6f9`，含 `通过` 与 `AC1`…`AC9`）；
  - 原始日志：`docs/testing/ITER-20261229-09-eval-release-raw/` 9 个文件：`C1-C9-first.log`（23 行 / 1,549 字节，v1.5 块正式首跑 02:15:42Z–02:21:09Z：AC1–AC8 PASS、AC9 FAIL 仅 2 条预期缺项——QA 测试报告与合规审校报告未落盘，EXIT_CODE=1）、`EXTRA-first.log`（15 行 / 2,221 字节，E1–E13 11/13：E5 为 QA 脚本自身字符串/整数比较缺陷、E12 为外部并发写入）、`C1-C9-final.log`（21 行 / 1,514 字节，sha256 `5af9b1ad684bc78c…`，02:30:39Z–02:35:46Z，AC1–AC9 全 PASS、`ALL CHECKS PASS (AC1-AC9)`、EXIT 0）、`EXTRA-final.log`（15 行 / 2,216 字节，sha256 `b430194084dd4d0d…`，13/13 PASS、E12 `repo_tree_unchanged=True`）、`C1-C9-final-after-review.log`（26 行 / 2,031 字节，sha256 `caccfe7564df5070…`，02:42:09Z–02:47:24Z，两份审校终稿与 QA 报告定稿后终态复跑，首部记录 REQ v1.5 `d1eb5a33…` / 计划 `b25490fd…` / 报告 `446189f5…` / 领域审校 `d6ed94c8…` / 合规审校 `d50af46b…` / ITER 72 行 `44f16052…` 快照，AC9 `raw_files=8`，AC1–AC9 全 PASS、EXIT 0），以及 4 个并发/中断尝试留存日志（`C1-C9-first-interrupted-v13.log` 26 行 / 1,896 字节；`C1-C9-first-attempt2-domain-review-race.log` 24 行 / 1,600 字节；`C1-C9-first-attempt3-terminated.log`、`C1-C9-first-attempt4-terminated.log` 各 8 行 / 562 字节）。
- REQ §5.1 冻结脚本指纹：QA 独立从 REQ v1.5 提取唯一 bash 块到 `/tmp/iter9_req_qa.sh`（1,792 行 / 93,515 字节，sha256 `a2ca7bfd84e0631d9018ead0bcf0645ddc73a60b71ff3c335f4115d13226a097`，`bash -n` 退出 0）；Leader 提取 `/tmp/iter9_req.sh`（同指纹）。
- 结论：**AC1–AC9 全部通过（9/9）**；终态整块复跑（`C1-C9-final-after-review.log`，REQ v1.5，HEAD `ea1cb2e`）：
  - AC1：`AC1 PASS deliverables=20 pending=281`（20 交付物齐备且在待提交集合；`pending=281` 含 14 新 + 6 改 + REQ + ITER + QA/审校证据）；
  - AC2：`AC2 PASS suites=11 passed=429 retrieval_live=ran`（11 门禁套件顺序与 passed 2/328/26/15/13/3/10/10/7/10/5 合计 429；`--out` 与入库 JSON 逐字节一致；`--check` PASS；hostile env 逐字节一致；篡改副本 `--check` rc=1 含 `ERR CHECK:`；`citations_corpus` unset 跳过、`retrieval_live` 本地有 `data/index.sqlite` → ran；运行前后仓库树不变）；
  - AC3：`AC3 PASS report_lines=231 suites=11 passed_sum=429`（`docs/evals/eval-report-v0.1.md` 231 行 / 9 H2 / 35 关键词 / 表 11 行与 JSON 逐项一致；`evals/results/v0.1.0.json` 363 行 / 9,838 字节 / sha256 `17396a2a…`）；
  - AC4：`AC4 PASS fingerprints=8494 bytes=229710 commits=33 corpus_off`（`knowledge/corpus_fingerprints.json` 13 键、8,494 条 24-hex 严格升序、`fingerprints_sha256=d1b4c837…`、无 CJK；本机 `XINSHEN_CORPUS_DIR` unset → `NOTE AC4` 走 corpus_off；EXTRA 以只读语料根复核 `--check PASS` 与 `--out` 逐字节一致）；
  - AC5：`AC5 PASS ci_steps=11 gitleaks=fallback clean=make=no`（`ci.yml` 11 步冻结顺序与命令子串、`.gitleaks.toml` 唯一窄豁免、`Makefile` 7 recipe 精确；本机无 gitleaks/make 按 REQ 冻结等价口径走 stdlib 凭据扫描兜底与 `sh -c` 等价执行；真实 gitleaks 与 make 由 CI 覆盖）；
  - AC6：`AC6 PASS docs=5 license_sha_ok changelog_tokens=10 pyproject=0.1.0`（README 169 行 / 12 H2、CONTRIBUTING 74/6、SECURITY 52/5、THIRD_PARTY_NOTICES 42/5、release notes 83/7；`LICENSE` sha256 `fb9a74e7…` 无 diff；`CHANGELOG.md` `[0.1.0]` 10 token + 13 关键词 + 0 字面量；`pyproject.toml` 仅 version 行改动）；
  - AC7：`AC7 PASS pytest_passed=719 collected=719 new=133 orig16=489 iter8=97 hostile=133`（4 新文件 46/26/19/42 = 133 passed；原有 16 文件 489；Iter8 两文件 97；hostile env 133 passed；0 skipped / 0 failed）；
  - AC8：`AC8 PASS files_scanned=138 citations=318 chars=7373 max=68`（公开合规扫描 138 文件 10 类违规全 0；`NEW_PLUS_MOD` 19 文件 + `CHANGELOG.md[0.1.0]` 9+8 禁用词零字面量、三种语料 token 零、体系隔离 0 违规；引用 318 条 / 7,373 字符 / 最大 68；`git diff --name-only --diff-filter=MD d0cc94d` = MOD6；不可变路径 diff 为空）；
  - AC9：`AC9 PASS plan=ok report=ok raw_files=8 domain=ok compliance=ok iter=ok`（QA 计划/报告/raw 齐备；领域与合规审校最终结论 `通过` / `驳回：0`；ITER 记录与证据均在待提交集合；`NOTE AC9: tag v0.1.0 not created yet (Leader post-delivery action per REQ 4.9)` 为预期）。
- 首跑与终态：正式首跑（02:15:42Z–02:21:09Z，HEAD `ea1cb2e`，REQ v1.5）AC1–AC8 PASS、AC9 FAIL（预期：缺 QA 报告与合规审校报告，`errors=2`）→ 领域审校定稿（`d6ed94c8…`）+ 合规审校落盘（`d50af46b…`）+ QA 报告定稿（`446189f5…`）→ 终态 `C1-C9-final.log`（AC1–AC9 PASS，EXIT 0）→ 定稿后静默复跑 `C1-C9-final-after-review.log`（AC1–AC9 PASS，EXIT 0）与 `EXTRA-final.log`（E1–E13 13/13 PASS，E12 `repo_tree_unchanged=True`）。
- 独立补充：`env -u XINSHEN_CORPUS_DIR` 与 hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）全量 pytest 均 719 passed、0 skipped；EXTRA E1 719 passed、E2 hostile 133 passed、E3 collect-only 新 46/26/19/42=133 / orig16 489 / iter8 97、E4 JSON canonical/报告一致/指纹滑窗 0、E5 `scan_history` 文本+JSON 确定性 15 键 `HISTORY_SCAN commits=33 blobs=305 blobs_skipped=2 paths=269 current_files=279 fingerprints=8494` 五类违规 0、corpus-on `--check`/`--out` 一致、E6 干净副本 5 产物三方一致 + 7 recipe 等价全过、E7 两 CI run 11/11 步 + `no leaks found`、E8 pending=280 扫描 279 跳过 1 二进制 违规 0、E9 引用 318/7,373/68 + M/D=MOD6 + immutable 0、E10 文档/许可/CHANGELOG/pyproject/`NEW_PLUS_MOD` 0 字面量、E11 `--suite all` 两跑与 hostile 逐字节一致 + `--check` PASS/篡改 FAIL + `citations_corpus=PASS328` + `retrieval_live=ran`、E12 `repo_tree_unchanged=True data_unchanged=True porcelain_unchanged=True`、E13 QA 证据 9 文件 0 违规；`CitationValidator` 只读回源 318/318 `valid/ok`（合规审校实测）。

## 独立审校结果

- **领域审校**（`domain-review-iter9`，未参与实现）：**通过**（118 行 / 27,416 字节，sha256 `d6ed94c869befef4c016ef10df2c4fa41affbc060bc790fd6007c605e4d8e1f5`；**驳回：0**，阻塞项 0，无需复审）。审校经过：初审于 HEAD `d67ba42` + REQ v1.3 提出阻塞项 **B-1**（`evals/run_all.py` `MARK_RE` 含第 8 个收益承诺类禁用词三字否定形式字面量；`NEW14` 遗漏 5 个修改文件致 `compliance`/报告/README「零字面量」不成立；`.github/workflows/ci.yml` 沿用两个语料 token 字面量）→ 修复提交 `ea1cb2e`（REQ v1.5 + 4 文件）→ 在新 HEAD 全量复核并定稿，**B-1 关闭**。独立复验：REQ v1.5 指纹与检查块 `a2ca7bfd…`（相对 v1.3 仅 3 行变化：L290 `new_scope = list(NEW_PLUS_MOD)`、L311 `iso_scope = list(NEW_PLUS_MOD) + ["CHANGELOG.md"]`、L1656 `--diff-filter=MD`）；`EVAL_CHECK PASS suites=11 suite=all`；`EVAL_ALL PASS suites=11 passed=429 failed=0` 且 `--out` 与入库 JSON 逐字节一致；11 套件顺序与 passed 2/328/26/15/13/3/10/10/7/10/5；拒答 15/15 契约 + `literal_weicoverage_cases=0`；规则三态 13/13（AF-6/REVIEW-2 `na`/`not_applicable`，`na=6`、`unknown=32`）；引用 318 条 / 7,373 字符 / 最大 68 / 编造 0；确定性 5/5；指纹 8,494 条 0 命中；`scan_history` commits=33 / blobs=305 / 0 违规；`review_entry`/`review_history` L0 不读行情、不以盈亏倒推档位；`tests/test_release_docs.py` 42 passed，4 新测试 133 passed，全量 719 passed；v1.5 `req9lib` `scan_compliance()` 138 文件 / 0 违规；分支 CI run 52429108781 全绿。非阻塞观察 5 条：N-1 报告第 15 行顶层键列举顺序（`summary` 在 `suites` 前，JSON 实际 canonical 排序正确）；N-2 报告第 21 行「语料指纹扫描 0 命中」归属建议注明由 `scripts/scan_history.py` 执行；N-3 `hits_checked=1300` 措辞（回放仅对 20 条正例 `top_hits` 合计 100 条重算 `unresolved`/`missing_source_hits`；REQ §4.2.2 括注亦与实测 100 不符，冻结阈值与结论不受影响）；N-4 ITER-09 交付后复核待 Leader 回填（本记录已实填）；N-5 `pyproject.toml` description 仍为 v0 阶段措辞（REQ 只允许 version 行改动，非缺陷）。报告：`docs/reviews/ITER-20261229-09-eval-release-domain-review.md`。
- **引用/合规审校**（`compliance-review-iter9`，未参与实现）：**通过**（127 行 / 37,476 字节，sha256 `d50af46bc2bf528974479c9920d132ffbf58f23c3c241aa04ec9938bc15c2964`；**驳回：0**，阻塞项 0，无需复审）。审校期间发现并报告 4 项阻塞，均已由构建/需求角色修复并于 `ea1cb2e` 前闭环、本角色独立复跑确认：**B-1** `evals/run_all.py` `MARK_RE` 禁用词字面量 → `"不" + "荐" + "股"` 拼接；**B-2** REQ v1.3 C8 ③ `git diff --name-only d0cc94d` 提交后把新增文件误判为 MOD6 之外 → REQ v1.5 改 `--diff-filter=MD`；**B-3** REQ v1.4 扩 scope 后 `run_all.py` 隔离扫描行含两体系名字面量（±1 行无 SYSOK）→ `ISOLATION_WORDS = ["Keyshot" + "vv", "温" + "温"]` 拼接 + 内部 `scan_compliance()` 与 `tests/test_release_docs.py` scope 同步 `NEW_PLUS_MOD`；**B-4** `.github/workflows/ci.yml` 卫生 heredoc 含两个语料 token 字面量 → 拼接（正则语义等价）。独立复核：`scan_history.py`（579 行 / sha256 `13fb34dc…`）文本/JSON 双模式 0 违规、15 键严格字典序、`--json` 两跑逐字节一致、错误路径退出 2；`knowledge/corpus_fingerprints.json` 229,710 字节单行 canonical / 13 键 / 8,494 条 24-hex 严格升序 / `fingerprints_sha256=d1b4c837…` 重算一致 / 无 CJK / 无三种语料 token；独立实现重算（sources=109、units=18960、normalized_chars=1132971、window_count=8624、unique=8494）与入库一致；`--check` 回源 PASS、`--out` 逐字节一致；`.gitleaks.toml` 17 行 / sha256 `e25ea2eb…` 唯一窄豁免（1 path 仅 2 份 Iter7 raw 日志、1 锚定 64-hex 仅公开样例 sha256 值）；`ci.yml` 143 行 / sha256 `23c4e6f3…` 11 步冻结顺序、`permissions: contents: read`、无 `secrets.`、`XINSHEN_CORPUS_DIR` 仅 `env -u`；CI run 52429108781 12 步全 success（pytest 719、EVAL_ALL 11/429 且 cmp 一致、干净 clone `DEMO_OK files=5`/`DEMO_CHECK PASS files=5`/719/EVAL_ALL PASS、`SCANNED_FILES 268 PROBLEMS 0`、`HISTORY_SCAN commits=33 blobs=305 blobs_skipped=2 paths=269 current_files=268 fingerprints=8494 … 0` + `HISTORY_SCAN PASS`、gitleaks v8.18.4 `25 commits scanned` / `no leaks found`）；待提交集合 275 文件（审校时点）路径 0 违规、非白名单邮箱 0、凭据 0；全历史 33 提交作者/提交者均 noreply、subject 均含 `[ITER-`；引文预算独立重算 318 条 / 7,373 字符 / 最长 68（rubric 148/3,655、terminology 37/793、cases 72/1,585、teaching 61/1,340）；`CitationValidator(knowledge/source_manifest.json, $XINSHEN_CORPUS_DIR)` corpus=on **318/318 `valid/ok`**，种子 10/10 预期一致；`NEW_PLUS_MOD` + `CHANGELOG.md[0.1.0]` 9+8 禁用词零字面量、三种语料 token 零、体系隔离 0 违规（仅 README L148 与 CONTRIBUTING L43 含两体系名且同行带「不混体系：不采用」）；公开合规扫描 138 文件 10 类 0 违规；8 个声明文件含「仅供学习研究」「不构成投资建议」；`LICENSE` 无 diff / `.gitignore` 无 diff；`docs/releases/v0.1.0.md` 83 行 / 7 H2，仅含验证指令、无「已创建」不实声明；`pyproject.toml` diff 恰 1 行；`Makefile` 7 recipe 精确；不可变路径 diff 为空；独立干净 clone 无 `data/` 走通 demo/demo-check/eval-check/scan-history/pytest/eval cmp；v1.5 检查块独立执行 AC1–AC8 PASS、AC9 仅证据时序 FAIL（缺 QA 报告与其自身报告），本报告落盘后 C9 复核仅余 QA 报告 1 项。非阻塞观察 O-1..O-10：O-1 本机无 make/gitleaks 走等价口径（真实由 CI 覆盖）；O-2 `blobs_skipped_binary=2` 计数口径；O-3 gitleaks 25 非 merge 提交 vs 33 提交元数据全扫互补；O-4 窄豁免针对公开样例/哈希形字符串非秘密；O-5 范围外历史文档本机路径按 REQ 保留；O-6 REQ 检查块自身 `MARK_RE` 字面量（范围外）；O-7 `discord/` 路径段口径；O-8 gitignored `__pycache__` 不在待提交集合；O-9 `files_scanned=138` 稳定；O-10 CI `SCANNED_FILES 268` 与本地 `current_files_scanned` 差异来源。报告：`docs/reviews/ITER-20261229-09-eval-release-compliance-review.md`。
- 两位审校均不代签 QA 结论与 Leader 终验；QA 不代签审校结论。本迭代经修复提交 `ea1cb2e` 后再无阻塞（两审校终稿均一次通过「通过；驳回：0」）；领域初审 1 项 + 合规审校 4 项阻塞均已在终态前闭环。

## Leader 逐条验收

| AC | 结论 | 验收证据 |
|---|---|---|
| **AC1** 交付物 / 路径卫生 / 依赖 / CLI `--help` | 通过 | QA 终态 `AC1 PASS deliverables=20 pending=281`；20 交付物（14 新 6 改）齐备且在待提交集合；零新依赖；`NEW_PLUS_MOD` 19 文件作用域；待提交集合路径/邮箱/凭据 0 违规（合规审校独立 275 文件 0 违规） |
| **AC2** 评测运行器 11+2 套件 / 确定性 / 不写仓库 | 通过 | QA 终态 `AC2 PASS suites=11 passed=429 retrieval_live=ran`；`EVAL_ALL PASS suites=11 passed=429 failed=0`；`--out` 与入库 JSON 逐字节一致；`--check` PASS；hostile 逐字节一致；篡改副本 FAIL；`citations_corpus` unset 跳过、`retrieval_live` ran；EXTRA E11 两跑 + hostile 一致；`CitationValidator` 318/318 valid（合规审校） |
| **AC3** 结果 JSON 与评测报告 | 通过 | QA 终态 `AC3 PASS report_lines=231 suites=11 passed_sum=429`；JSON 363 行 / sha256 `17396a2a…`；报告 231 行 / 9 H2 / 35 关键词 / 11 行表与 JSON 逐项一致；领域审校与合规审校独立复算一致 |
| **AC4** n-gram 指纹 / 生成器 / 全历史扫描 | 通过 | QA 终态 `AC4 PASS fingerprints=8494 bytes=229710 commits=33 corpus_off`；EXTRA E5 corpus-on `--check`/`--out` 一致、`HISTORY_SCAN PASS` 五类违规 0；合规审校独立实现重算 8,494 指纹一致、`scan_history.py` 15 键 JSON 双跑一致、错误路径退出 2 |
| **AC5** CI 门禁 / gitleaks / Makefile / 干净副本 | 通过 | QA 终态 `AC5 PASS ci_steps=11 gitleaks=fallback clean=make=no`；本机按 REQ 等价口径（stdlib 凭据扫描 0 命中、`sh -c` 7 recipe、干净副本 5 产物三方一致）；分支 CI run 52429108781 全绿含真实 `make demo`/`make test`/gitleaks v8.18.4 `no leaks found`/`HISTORY_SCAN PASS`/`SCANNED_FILES 268 PROBLEMS 0` |
| **AC6** 开源文档 / LICENSE / CHANGELOG / pyproject | 通过 | QA 终态 `AC6 PASS docs=5 license_sha_ok changelog_tokens=10 pyproject=0.1.0`；EXTRA E10 行数/H2/关键词/豁免声明/sha/diff 全过；合规审校独立核验 `LICENSE` 无 diff、`docs/releases/v0.1.0.md` 无已发布不实声明、`pyproject.toml` 仅 version 行 |
| **AC7** 测试与回归 | 通过 | QA 终态 `AC7 PASS pytest_passed=719 collected=719 new=133 orig16=489 iter8=97 hostile=133`；全量 719 passed / 0 skipped；4 新 46/26/19/42 合计 133；hostile 133 passed；CI `Run pytest` 719 passed（两处） |
| **AC8** 合规扫描 / 体系隔离 / 引用预算 / 不可变路径 | 通过 | QA 终态 `AC8 PASS files_scanned=138 citations=318 chars=7373 max=68`；10 类违规 0；`NEW_PLUS_MOD` + `CHANGELOG.md[0.1.0]` 9+8 零字面量、语料 token 零、体系隔离 0；`--diff-filter=MD d0cc94d` = MOD6；不可变路径 diff 0；合规审校独立复算一致 |
| **AC9** QA 与审校证据 / ITER | 通过（终态） | QA 终态 `AC9 PASS plan=ok report=ok raw_files=8 domain=ok compliance=ok iter=ok`；领域审校 118 行 通过/驳回 0；合规审校 127 行 通过/驳回 0；`C1-C9-final-after-review.log` 终态复跑 `ALL CHECKS PASS (AC1-AC9)`、EXIT 0；Leader 提交后复跑 `ALL CHECKS PASS (AC1-AC9)`、EXIT 0（见交付后复核） |

## 失败 / 遗留

- 已关闭（迭代内）：
  1. **分支 CI 首次失败（run 52423609806）**：`tests/test_ci_release.py::test_clean_copy_smoke_demo_eval_check_and_history_scan` 在 GitHub runner 真实 GNU make 下，`make` 的 `Entering/Leaving directory` 提示行出现在 stdout 末尾，最后一行断言失配（本机无 make 走 `sh -c` 分支未暴露）。修复：`build-ci-iter9` 新增 `MAKE_DIRECTORY_NOISE_RE` / `_strip_make_directory_lines` 过滤目录提示行，四个目标断言改用过滤后 stdout；提交 `d67ba42`；重跑 run 52424354766 全绿。
  2. **合规审校 B-1（run_all.py 禁用词字面量）**：`MARK_RE` 第 8 个收益承诺类禁用词字面量 → `"不" + "荐" + "股"` 拼接（pattern 逐字符相同）；**B-3**（隔离扫描行两体系名字面量 + 内部 scope）→ `ISOLATION_WORDS` 拼接 + `MOD5`/`NEW_PLUS_MOD`（L2224/L2245 作用域同步）；**B-4**（`.github/workflows/ci.yml` 卫生 heredoc 语料 token 字面量）→ 字符串拼接；`build-docs-iter9` 同步 `tests/test_release_docs.py` scope 为 `NEW_PLUS_MOD`。
  3. **合规审校 B-2（REQ 检查块 C8 提交后必 FAIL）**：v1.3 `git diff --name-only d0cc94d` 把提交后新增的 A 项计入 MOD6 之外 → `req-author-iter9` 发布 REQ v1.4（`NEW_PLUS_MOD` 统一）与 **v1.5**（C8 ③ 改 `git diff --name-only --diff-filter=MD d0cc94d`，AC8 措辞与判定列同步）。REQ 版本沿革：v1.0（初稿）→ v1.1（AF-6/REVIEW-2 `na`/`not_applicable` 口径）→ v1.2（C3 顶层键字典序）→ v1.3（C4 `FP_KEYS` 字典序）→ v1.4（`NEW_PLUS_MOD` 统一）→ v1.5（`--diff-filter=MD`）。上述修复合并为提交 `ea1cb2e`（4 文件 +30/−21），重跑分支 CI run 52429108781 全绿（12 步 success）。
  4. **QA 首跑并发写入时序**：C2 的 `snapshot_tree()` 遍历整仓（除 `.git`）比对 `(size, mtime_ns)`，运行期间任何并发写入（REQ 修订、领域审校报告落盘、QA 把 stdout 直接重定向进仓库内 raw 日志）都会触发 `ERR AC2: repo changed during eval runs`；对应留存日志 `C1-C9-first-interrupted-v13.log`、`C1-C9-first-attempt2-domain-review-race.log`、`C1-C9-first-attempt3/4-terminated.log`（后两次为 QA 自污染重定向被 Leader 终止，重跑改「输出写 `/tmp` → 进程退出后 `cp` 入仓」）。非交付物缺陷；在静默窗口重跑正式首跑（AC1–AC8 PASS、AC9 预期 FAIL 2 项）与终态复跑（全 PASS）。
  5. **QA EXTRA-first E5/E12**：E5 为 QA 脚本自身字符串/整数比较缺陷（已修正，非交付物问题）；E12 为写窗口内三方并发写入 + 并行 pytest 生成 gitignored `scripts/__pycache__`；静默 `EXTRA-final.log` 复跑 13/13 PASS（`repo_tree_unchanged=True`）。
  6. **首跑 AC9 预期失败**（缺 QA 报告与合规审校报告两项证据时序）在 QA 报告与两份审校报告落盘后终态通过。
- 非阻塞遗留/观察：
  - 领域审校 N-1..N-5（报告第 15 行键序列举顺序；第 21 行指纹扫描归属措辞；`hits_checked=1300` 措辞与 REQ §4.2.2 括注；ITER 交付后复核已由 Leader 回填；`pyproject.toml` description 沿用 v0 措辞）；
  - 合规审校 O-1..O-10（本机无 make/gitleaks 等价口径与 CI 真实证据；二进制 blob 计数口径；gitleaks 25 非 merge 提交；窄豁免对象为公开样例；范围外历史文档本机路径按 REQ 保留；REQ 检查块自身 `MARK_RE` 字面量；`discord/` 路径段口径；gitignored `__pycache__`；`files_scanned=138` 稳定；CI 与本地待提交集合差异）；
  - QA 观察：本地 `scan_history.py` `current_files` 随未跟踪证据增长（277→279→281），CI 仅已跟踪 `current_files=268`、`SCANNED_FILES 268`；`files_scanned=138` 不因证据文件变化；`fingerprints=8494` 五类违规 0 一致；
  - tag `v0.1.0` 与 GitHub Release 按 REQ §4.9 为 Leader 交付后动作（检查块 C9 打印 NOTE 不阻塞），证据见「交付后复核」。

## 来源引用

- `docs/development-plan.md` v0.4 §1、§4.1、§5 Iteration 9、§6、§7
- `CLAUDE.md` 项目约定（可溯源、体系隔离、不构成投资建议、原始语料只读）
- `docs/requirements/REQ-20261229-09-eval-release.md` v1.5（v1.0→…→v1.5）§1–§7、§4.9、§5.1 C1–C9
- `docs/iterations/ITER-20261229-00-…` 至 `ITER-20261229-08-skill-demo.md`（Iter0–8 记录）
- `evals/seed/*.json`、`evals/retrieval_golden.json`、`evals/run_all.py`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`
- `knowledge/rules/a-plus-rubric.json`、`knowledge/terminology.md`、`knowledge/cases/*.md`、`knowledge/teaching/*.md`、`knowledge/source_manifest.json`、`knowledge/corpus_fingerprints.json`
- `scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py`、`.github/workflows/ci.yml`、`.gitleaks.toml`、`Makefile`
- 分支 CI run 52423609806（失败）→ 52424354766（`d67ba42` success）→ 52429108781（`ea1cb2e` success）
- QA/审校报告路径见上；语料只读根 `$XINSHEN_CORPUS_DIR`

## 产物路径

- 修改（6）：`evals/run_all.py`（2,847 行 / 107,010 字节，sha256 `f6f2576f…`）、`.github/workflows/ci.yml`（143 行 / 5,379 字节，sha256 `23c4e6f3…`）、`Makefile`（25 行 / 915 字节，sha256 `0e818c0e…`）、`README.md`（169 行 / 14,613 字节，sha256 `43b27bd5…`）、`CHANGELOG.md`（104 行 / 29,599 字节，sha256 `50ce8d6c…`）、`pyproject.toml`（26 行 / 710 字节，sha256 `b53fa29c…`）
- 新增（14）：`evals/results/v0.1.0.json`（363 行 / 9,838 字节，sha256 `17396a2a…`）、`docs/evals/eval-report-v0.1.md`（231 行 / 16,637 字节，sha256 `49ad10fd…`）、`scripts/build_leakage_fingerprints.py`（318 行 / 11,720 字节，sha256 `fe63f589…`）、`scripts/scan_history.py`（579 行 / 22,207 字节，sha256 `13fb34dc…`）、`knowledge/corpus_fingerprints.json`（1 行 / 229,710 字节，sha256 `b32d64af…`）、`tests/test_eval_full.py`（872 行 / 29,015 字节，sha256 `94985350…`，46 tests）、`tests/test_history_scan.py`（716 行 / 25,951 字节，sha256 `8d9be179…`，26 tests）、`tests/test_ci_release.py`（592 行 / 21,080 字节，sha256 `37a84d7b…`，19 tests）、`tests/test_release_docs.py`（879 行 / 29,503 字节，sha256 `20b140b7…`，42 tests）、`.gitleaks.toml`（17 行 / 723 字节，sha256 `e25ea2eb…`）、`CONTRIBUTING.md`（74 行 / 7,010 字节，sha256 `040dafa4…`）、`SECURITY.md`（52 行 / 3,867 字节，sha256 `6a9d5457…`）、`THIRD_PARTY_NOTICES.md`（42 行 / 5,098 字节，sha256 `557ca57f…`）、`docs/releases/v0.1.0.md`（83 行 / 8,012 字节，sha256 `6b48b7c7…`）
- 不可变校验：`LICENSE` sha256 `fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498`（无 diff）、`.gitignore` sha256 `d90e4ece2d3f6dadcfb9975cf66378939d0415adbc6dad0f27068d02529ea7f8`（无 diff）
- 需求与迭代：`docs/requirements/REQ-20261229-09-eval-release.md`（v1.5，2,402 行 / 262,422 字节，sha256 `d1eb5a33…`；检查块 1,792 行 / 93,515 字节，sha256 `a2ca7bfd…`）、`docs/iterations/ITER-20261229-09-eval-release.md`（本文件）
- QA 证据：`docs/testing/ITER-20261229-09-eval-release-test-plan.md`（100 行 / 29,155 字节，sha256 `b25490fd…`）、`docs/testing/ITER-20261229-09-eval-release-test-report.md`（114 行 / 20,541 字节，sha256 `446189f5…`）、`docs/testing/ITER-20261229-09-eval-release-raw/` 9 日志（`C1-C9-first.log` 23 行 `fcc59ead…`；`EXTRA-first.log` 15 行 `713fc10e…`；`C1-C9-final.log` 21 行 `5af9b1ad…`；`EXTRA-final.log` 15 行 `b4301940…`；`C1-C9-final-after-review.log` 26 行 `caccfe75…`；`C1-C9-first-interrupted-v13.log` 26 行 `7559d146…`；`C1-C9-first-attempt2-domain-review-race.log` 24 行 `b38f3ca1…`；`C1-C9-first-attempt3-terminated.log` 8 行 `d4076080…`；`C1-C9-first-attempt4-terminated.log` 8 行 `a672e30c…`）
- 审校证据：`docs/reviews/ITER-20261229-09-eval-release-domain-review.md`（118 行 / 27,416 字节，sha256 `d6ed94c8…`）、`docs/reviews/ITER-20261229-09-eval-release-compliance-review.md`（127 行 / 37,476 字节，sha256 `d50af46b…`）

## 交付后复核（2026-12-29，Leader 提交后）

- 证据提交 `cb3cf73`（`docs(iter): add QA, review evidence and iteration record [ITER-20261229-09-eval-release]`，14 文件 / +725 行 / −37 行：ITER 实填 + QA 计划/报告/raw 9 日志 + 两份审校报告；作者/提交者 `vincent-Lvys <42958499+vincent-Lvys@users.noreply.github.com>`）。
- 提交后在已提交工作区复跑 REQ v1.5 §5.1 检查块（`env -u XINSHEN_CORPUS_DIR bash /tmp/iter9_req.sh`，脚本 sha256 `a2ca7bfd…`）：`EXIT=0`，`ALL CHECKS PASS (AC1-AC9)`，AC1–AC9 全 PASS：
  - `AC1 PASS deliverables=20 pending=282`
  - `AC2 PASS suites=11 passed=429 retrieval_live=ran`
  - `AC3 PASS report_lines=231 suites=11 passed_sum=429`
  - `AC4 PASS fingerprints=8494 bytes=229710 commits=34 corpus_off`（`NOTE AC4`：`XINSHEN_CORPUS_DIR` unset 跳过 corpus-on）
  - `AC5 PASS ci_steps=11 gitleaks=fallback clean=make=no`（`NOTE AC5`：本机无 gitleaks 走 stdlib 兜底；真实 gitleaks 由 CI 覆盖）
  - `AC6 PASS docs=5 license_sha_ok changelog_tokens=10 pyproject=0.1.0`
  - `AC7 PASS pytest_passed=719 collected=719 new=133 orig16=489 iter8=97 hostile=133`
  - `AC8 PASS files_scanned=138 citations=318 chars=7373 max=68`
  - `AC9 PASS plan=ok report=ok raw_files=9 domain=ok compliance=ok iter=ok`（`NOTE AC9`：tag `v0.1.0` 未建，属交付后动作）
- 无环境变量 `env -u XINSHEN_CORPUS_DIR PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m pytest -q -p no:cacheprovider`：`719 passed`（0 skipped；QA 终态、审校独立与 CI `Run pytest` 同口径一致）。
- 结论：AC1–AC9 9/9 通过，可合并入 main。
- 合并：`git checkout main`（`git pull --ff-only` 后 main 位于 `d0cc94d`）→ `git merge --no-ff iter/ITER-20261229-09-eval-release -m "Merge branch 'iter/ITER-20261229-09-eval-release' into main [ITER-20261229-09-eval-release]"` → 合并提交 `d8c8968781408414d13dfc4ef6763dd06c2e12b8`（35 文件 / +10,980 行 / −90 行），已 `git push origin main`（`d0cc94d..d8c8968`）；分支亦推送至 `9e406fc`。
- main 上 CI run **52436807776**（push，head `d8c8968`，2026-12-29T02:55:10Z 触发，URL https://github.com/vincent-Lvys/premise-trading-distill/actions/runs/52436807776 ）结论 **success**，12 个实质步骤全 success：
  - `Run pytest`：`719 passed in 60.00s`；
  - `Run schema evals`：`SUITE schema ok=true passed=2 failed=0`；
  - `Run full eval gate`：`EVAL_ALL PASS suites=11 passed=429 failed=0`（与入库 `evals/results/v0.1.0.json` `cmp` 一致）；
  - `Clean clone demo and tests`：`DEMO_OK out_dir=~/work/_temp/demo-out files=5`、`DEMO_CHECK PASS files=5`、`719 passed in 66.22s`、`EVAL_ALL PASS suites=11 passed=429 failed=0`（干净 clone 无 `data/`）；
  - `Repository hygiene and privacy scan (git ls-files)`：`SCANNED_FILES 281`、`PROBLEMS 0`；
  - `History scan (full history + n-gram fingerprints)`：`HISTORY_SCAN commits=36 blobs=320 blobs_skipped=2 paths=282 current_files=281 fingerprints=8494 fingerprint_hits=0 path_violations=0 email_violations=0 credential_violations=0 commit_message_violations=0` 与 `HISTORY_SCAN PASS`；
  - `Install gitleaks`：v8.18.4 + checksums 校验通过；`Run gitleaks`：`27 commits scanned.`、`no leaks found`。
- 合并后 main HEAD（`d8c8968`，干净工作树）复跑 REQ v1.5 §5.1 检查块（`env -u XINSHEN_CORPUS_DIR bash /tmp/iter9_req.sh`，脚本 sha256 `a2ca7bfd…`）：`EXIT=0`，`ALL CHECKS PASS (AC1-AC9)`；`AC1 PASS deliverables=20 pending=282`、`AC2 PASS suites=11 passed=429 retrieval_live=ran`、`AC3 PASS report_lines=231 suites=11 passed_sum=429`、`AC4 PASS fingerprints=8494 bytes=229710 commits=36 corpus_off`、`AC5 PASS ci_steps=11 gitleaks=fallback clean=make=no`、`AC6 PASS docs=5 license_sha_ok changelog_tokens=10 pyproject=0.1.0`、`AC7 PASS pytest_passed=719 collected=719 new=133 orig16=489 iter8=97 hostile=133`、`AC8 PASS files_scanned=138 citations=318 chars=7373 max=68`、`AC9 PASS plan=ok report=ok raw_files=9 domain=ok compliance=ok iter=ok`。
- tag（annotated，消息 `Release v0.1.0 [ITER-20261229-09-eval-release]`，已在 main 上创建并 `git push origin v0.1.0`）：`git cat-file -t v0.1.0` → `tag`；tag 对象 sha **`8a15d9ca34ddc934037f319307ecb9fcb31c967e`**；被指向提交 sha **`d8c8968781408414d13dfc4ef6763dd06c2e12b8`**（即合并提交）。
- `git ls-remote --tags origin v0.1.0` 输出：`8a15d9ca34ddc934037f319307ecb9fcb31c967e	refs/tags/v0.1.0`（pattern 形式按 git 行为仅列条目本身）；`git ls-remote --tags origin | grep v0.1.0` 输出两行：`8a15d9ca34ddc934037f319307ecb9fcb31c967e	refs/tags/v0.1.0` 与 `d8c8968781408414d13dfc4ef6763dd06c2e12b8	refs/tags/v0.1.0^{}`（含 peeled 行，与 `d8c8968` 一致）。
- GitHub Release：`gh release create v0.1.0 --title "v0.1.0 - Premise Trading 蒸馏工具包首个发布" --notes-file docs/releases/v0.1.0.md` 创建成功；URL https://github.com/vincent-Lvys/premise-trading-distill/releases/tag/v0.1.0 ；`gh release view v0.1.0` 结果：`name=v0.1.0 - Premise Trading 蒸馏工具包首个发布`、`tagName=v0.1.0`、`isDraft=false`、`isPrerelease=false`、`publishedAt=2026-12-29T03:01:30Z`、`targetCommitish=main`；正文与 `docs/releases/v0.1.0.md` 一致（`gh release view --json body` 8,013 字节 vs 文件 8,012 字节，仅平台追加一个结尾换行）；正文经 C8 公开合规扫描 0 违规（无本机路径/非白名单邮箱/凭据/禁用词字面量）。
- 说明：REQ §5.1 检查块不要求 tag/Release 已存在（发布前复跑打印 `NOTE AC9: tag v0.1.0 not created yet` 不失败，发布后仍不改检查块）；tag `v0.1.0` 与 Release 均由 Leader 在合并入 main 且 CI 绿后按 §4.9 执行；本段为发布后回填。
