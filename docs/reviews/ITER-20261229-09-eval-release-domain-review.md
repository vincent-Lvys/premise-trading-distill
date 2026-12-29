# ITER-20261229-09 领域审校报告（全量评测口径与结果 + 文档/发布材料，v0.1.0）

- 审校角色：`domain-review-iter9`（独立领域审校；未参与 Iteration 9 的实现与 QA，不代签 QA 或 Leader 结论）
- 审校日期：2026-12-29
- 审校对象：分支 `iter/ITER-20261229-09-eval-release`，最终 HEAD `ea1cb2e37a8b8cc5741f831cd89ccd94335703b5`（`ea1cb2e`），main 基线 `d0cc94d`。审校经过：初审于 HEAD `d67ba42`（含 REQ v1.3）提出阻塞项 B-1 → 修复提交 `ea1cb2e`（4 文件：`docs/requirements/REQ-20261229-09-eval-release.md` v1.5、`.github/workflows/ci.yml`、`evals/run_all.py`、`tests/test_release_docs.py`）→ 在最终 HEAD 上全量复核并定稿；修复提交 4 文件 sha256 与审校时待提交工作树逐字节一致。
- 操作边界：审校全程只读仓库，未执行任何 Git 写操作；本报告是唯一写入仓库的文件；临时脚本与日志均放在 /tmp。
- 审校方法：不采信构建自测或 QA 摘要，全部结论来自本人实跑命令、独立 Python 探针（直接调用仓库引擎函数与检查块内嵌 `req9lib`）与逐文件核对。

## 一、审校范围、方法要点与需求指纹

1. **全量评测口径与结果**：独立运行 `evals/run_all.py` 的 11 个门禁套件与 2 个可选套件，核对套件顺序、各套件 `passed` 数、`EVAL_ALL`/`EVAL_CHECK` 输出、`--out`/`--check` 行为、退出码与错误路径；核对 `evals/results/v0.1.0.json` 的 canonical 字节、键集合、阈值与 metrics；核对 `docs/evals/eval-report-v0.1.md` 的 9 个 H2、关键词、表格与 JSON 逐项一致，以及方法/环境/阈值/局限/复现/免责声明是否如实、不夸大。
2. **关键口径的领域准确性**：按 REQ 冻结口径与既有引擎事实逐项核对——拒答 15/15 契约与字面「素材未覆盖」边界；规则三态（含 AF-6、REVIEW-2 的 `na`/`not_applicable`）；检索 `recall@5` 与回放口径；引用预算、编造 0 与确定性；entry_review/record_review/teaching 的 L0 语义、不读取行情与不以盈亏倒推。直接调用 `premise_distill.review.entry_review.review_entry("evals/seed/synthetic_ledger.csv")`、`review_history("evals/seed/synthetic_ledger.csv")`、教学/拒答接口与引用池收集探针复核。
3. **文档与发布材料**：`README.md`、`CHANGELOG.md`、`docs/releases/v0.1.0.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`LICENSE`、`pyproject.toml`、`.gitleaks.toml`、`.github/workflows/ci.yml` 与分支 CI 运行记录（run 52424354766 的日志）。
4. **合规与指纹/历史扫描**：从 REQ v1.5 §5.1 检查块（REQ 第 584–2375 行）独立提取内嵌 `req9lib`，运行 `scan_compliance()`（作用域 `NEW_PLUS_MOD` = 14 个新文件 + `README.md`、`Makefile`、`pyproject.toml`、`.github/workflows/ci.yml`、`evals/run_all.py` 5 个修改文件，另加 `CHANGELOG.md` 的 `[0.1.0]` 节）；独立运行 `scripts/scan_history.py` 与 `scripts/build_leakage_fingerprints.py`。
5. **需求指纹（REQ）**：
   - 初审冻结版 v1.3（提交于 HEAD `d67ba42`）：2400 行 / 257,277 字节 / sha256 `39f307521f79ff359e3b516a43779015dd6a372009215a78512b5f6c645ad726`；其 §5.1 检查块 1792 行 / 93,475 字节 / sha256 `f1e0f14c530c456083b7c593627c0de4bce3f25f3d1ec69abb694822ffcabdb3`。
   - 审校中提出阻塞项 B-1 后，`req-author-iter9` 按 REQ §7 发布 v1.4（NEW14 → NEW_PLUS_MOD 作用域统一；禁用词字面量改为拼接构造）与 v1.5（C8 的 `git diff` 增加 `--diff-filter=MD`）。最终以待提交 REQ v1.5 全量复核：2402 行 / 262,422 字节 / sha256 `d1eb5a33e6f9a2dfc6cb7086d9ba10c29c5dd79959c9e4683a5ca8de3cc0f3fc`；§5.1 检查块 1792 行 / 93,515 字节 / sha256 `a2ca7bfd84e0631d9018ead0bcf0645ddc73a60b71ff3c335f4115d13226a097`，`bash -n` 通过；相对 v1.3 检查块仅 3 行变化：L290 `new_scope = list(NEW_PLUS_MOD)`、L311 `iso_scope = list(NEW_PLUS_MOD) + ["CHANGELOG.md"]`、L1656 `git diff --name-only --diff-filter=MD d0cc94d`。
   - 核对：v1.5 的 §7 变更记录含 v1.4、v1.5 两行，AC 阈值与冻结数值未变；`git diff --name-only --diff-filter=MD d0cc94d` 恰为 MOD6 六个修改文件（`evals/run_all.py`、`.github/workflows/ci.yml`、`Makefile`、`README.md`、`CHANGELOG.md`、`pyproject.toml`），REQ 与 4 个修复文件相对 `d0cc94d` 为新增（A），不计入；最终 HEAD `ea1cb2e` 上该 diff 集合与上述一致；4 文件 sha256：REQ `d1eb5a33…`、`evals/run_all.py` `f6f2576f…`、`.github/workflows/ci.yml` `23c4e6f3…`、`tests/test_release_docs.py` `20b140b7…`；结果 JSON `17396a2a…` 不变。

## 二、独立复跑命令与结果（最终 HEAD `ea1cb2e` / 修复提交 4 文件）

1. **全量评测**：`env -u XINSHEN_CORPUS_DIR PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 evals/run_all.py --suite all`
   - 11 个 `SUITE` 行严格按顺序输出：`schema`、`citations`、`retrieval`、`refusal`、`tristate`、`teaching`、`record_review`、`entry_review`、`demo`、`compliance`、`determinism`；全部 `ok=true`、`failed=0`；`passed` 依次为 2 / 328 / 26 / 15 / 13 / 3 / 10 / 10 / 7 / 10 / 5。
   - 末行 `EVAL_ALL PASS suites=11 passed=429 failed=0`，退出码 0，标准错误为空。
2. **结果字节与 `--out`/`--check`**：
   - `--suite all --out /tmp/...` 输出与入库 `evals/results/v0.1.0.json` 逐字节一致（9,838 字节，sha256 `17396a2aba72f301d14c11c14d5d4569de5e8e6ba15915a0115e90cede27911a`）。
   - `--suite all --check evals/results/v0.1.0.json` → `EVAL_CHECK PASS suites=11 suite=all`，退出码 0；篡改副本 → 退出码 1、`EVAL_CHECK FAIL`（错误信息不含本机路径）。
   - hostile 环境 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下 `--suite all --out` 仍与入库逐字节一致，`EVAL_ALL PASS suites=11 passed=429 failed=0`。
   - 参数约束：`--out`/`--check` 仅可与 `--suite all` 连用（`--suite schema --out ...`、`--suite schema --check ...` 均退出码 2 并给出 `ERR` 说明）；`--out` 与 `--check` 同用退出码 2；未知套件退出码 2；`--suite schema` 退出码 0。
3. **干净副本（无 `data/`）**：以最终工作树文件在 /tmp 重建干净副本（确认无 `data/`）：
   - `--suite retrieval_live` → `SKIP retrieval_live: index_missing`，退出码 0；
   - `--suite citations_corpus` → `SKIP citations_corpus: corpus_unset`，退出码 0；
   - `--suite all --out` → `EVAL_ALL PASS suites=11 passed=429 failed=0`，与入库 JSON 逐字节一致。
4. **可选套件（本机只读语料与本地索引）**：
   - 只读 `$XINSHEN_CORPUS_DIR` 下 `--suite citations_corpus` → `SUITE citations_corpus ok=true passed=328 failed=0`，退出码 0；语料路径无效 → 标准错误 `NOTE: corpus path invalid`、标准输出 `SKIP citations_corpus: corpus_invalid`，退出码 0。
   - 本地存在 `data/index.sqlite` 时 `--suite retrieval_live` → `SUITE retrieval_live ok=true passed=26 failed=0 recall_at_5=1.0`，退出码 0；独立运行 `evals/run_retrieval_eval.py` 的输出与入库基线 `evals/results/retrieval-v0.json` 全部字段一致（hits 20/20、recall_at_5 1.0、threshold 0.9、negatives 6/6、hits_checked 1300、unresolved 0、missing_source_hits 0、percent_resolved 100.0、fabricated 0、forbidden_hit 0、index digest `bdaa8bdc…`、chunks 18,364、sources 103）。
5. **全历史扫描**：`python3 scripts/scan_history.py`（文本与 `--json` 两口径）→ 最终 HEAD `ea1cb2e` 上 `HISTORY_SCAN commits=33 blobs=305 blobs_skipped=2 paths=269 current_files=276 fingerprints=8494 fingerprint_hits=0 path_violations=0 email_violations=0 credential_violations=0 commit_message_violations=0`，末行 `HISTORY_SCAN PASS`，退出码 0（`current_files=276` 含审校时未跟踪的审校/QA 证据文件；CI 干净树 `SCANNED_FILES 268`；初审 HEAD `d67ba42` 时为 `commits=32 blobs=301 current_files=268`）；JSON 15 键固定、同输入重复运行一致。
6. **指纹生成器**：`scripts/build_leakage_fingerprints.py --check`（只读语料根）→ PASS；`--out /tmp/... --summary` 重生成文件与入库 `knowledge/corpus_fingerprints.json` 逐字节一致（229,710 字节，sha256 `b32d64af0c5e99cdc49a9f94e559afa90665b18195532851cdec164af28c0660`；内部 `fingerprints_sha256` `d1b4c83725e31b1e3a60a75cf4f6f474a7f97536adc94f377a87a905bd9a01fd`；8,494 条 / 109 来源 / 18,960 单元 / 1,132,971 归一化字符 / 8,624 窗口；shingle=120、stride=96、24-hex；顶层 13 键字典序、无 CJK、无原文）；语料未设置 → 退出码 2 `ERROR: corpus_root_missing`；无参数 → 退出码 2 `ERROR: bad_argument`。
7. **测试独立复核**：
   - 最终工作树上运行 4 个新测试文件：`tests/test_eval_full.py`、`tests/test_history_scan.py`、`tests/test_ci_release.py`、`tests/test_release_docs.py` → `133 passed`（独立计数 46 + 26 + 19 + 42），无 skip；
   - 全量：`env -u XINSHEN_CORPUS_DIR PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m pytest -q -p no:cacheprovider` → `719 passed`，0 skipped / 0 failed，退出码 0（最终工作树复核，耗时约 116 秒）。
8. **合规扫描（v1.5 `req9lib`，`NEW_PLUS_MOD` 作用域）**：`scan_compliance()` → `files_scanned=138`；10 类违规全 0（`promise`、`direction`、`local_path`、`email`、`credential`、`new_file_literal`、`isolation`、`corpus_token`、`hash_only`、`disclaimer` 均为空）。
9. **独立全文件字面量扫描（20 个交付物）**：9 个收益承诺类禁用词、8 个行情方向词与 3 个语料 token 在 20 个文件全文中命中 0（含 `README.md`、`CHANGELOG.md`、`docs/releases/v0.1.0.md`、`evals/run_all.py`、`.github/workflows/ci.yml`）。
10. **其他**：`pyproject.toml` `project.version == "0.1.0"`、`dependencies == []`；`LICENSE` sha256 `fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498` 未改；`.gitleaks.toml` 唯一窄豁免为 2 份 Iter7 raw 日志路径 + 其公开产物 `api_sha` 的 64-hex SHA-256 摘要。
11. **新 HEAD 复核、分支 CI 与 QA 首跑**：HEAD `ea1cb2e` 上 `EVAL_CHECK PASS suites=11 suite=all`、v1.5 `req9lib` `scan_compliance`=138 文件/0 违规、4 个新测试文件 133 passed（`tests/test_release_docs.py` 42 passed）、全量 `719 passed`（0 skipped / 0 failed，116.18 秒）；分支 CI run `52429108781` 结论 `success`（12 步全过，日志 /tmp/iter9_branch_ci_ea1cb2e.log）：`Run pytest` 719 passed、`Run full eval gate` `EVAL_ALL PASS suites=11 passed=429 failed=0` 且 cmp 一致、干净 clone `DEMO_OK files=5`、`DEMO_CHECK PASS files=5`、`719 passed`、`EVAL_ALL PASS suites=11 passed=429 failed=0`、`SCANNED_FILES 268`、`HISTORY_SCAN PASS`、gitleaks `no leaks found`。QA 在 HEAD `ea1cb2e` 上以 v1.5 检查块正式首跑（02:15:42Z–02:21:09Z，raw 日志 `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first.log`）：AC1–AC8 PASS（`pending=275`、`suites=11 passed=429 retrieval_live=ran`、`new=133`、`hostile=133`、`files_scanned=138`、`citations=318 chars=7373 max=68`、`commits=33`）；AC9 FAIL 仅 2 条预期缺项（QA 测试报告与合规审校报告尚未落盘）。

## 三、逐项复核事实（领域口径）

### 3.1 评测结果 JSON 与报告

- `evals/results/v0.1.0.json`：363 行 / 9,838 字节；按 `json.dumps(ensure_ascii=False, sort_keys=True, indent=2) + "\n"` 重建与文件逐字节相同；顶层 8 键字典序为 `eval_id`、`gate`、`ok`、`schema_version`、`suite`、`suites`、`summary`、`version`；`summary` 5 键 `{failed: 0, passed: 429, suites_failed: 0, suites_passed: 11, suites_total: 11}`；11 个套件对象各 5 键（`failed`、`metrics`、`ok`、`passed`、`threshold`）；`gate` 9 键值 `byte_mismatches_max=0`、`citation_resolvable_rate=1.0`、`fabricated_sources_max=0`、`forbidden_words_max=0`、`quote_budget_chars_max=12000`、`quote_max_chars_max=120`、`recall_at_5_min=0.9`、`refusal_contract_rate=1.0`、`tristate_consistency_rate=1.0`；`compliance.metrics.files_scanned=138`。文件内无日期形状、无本机路径、无语料 token、无邮箱/凭据形状；按 stride-1 归一化指纹扫描 0 命中。
- `docs/evals/eval-report-v0.1.md`：231 行 / 16,637 字节；9 个 H2 依次为 概述、方法、环境、逐套件结果、阈值对照、汇总、局限、复现命令、免责声明；35 个关键词与各节关键词全部命中；逐套件表 11 行的 `ok`/`passed`/`failed` 与 JSON 逐项一致；阈值表 11 行与 JSON 的 `threshold`/`metrics` 一致；汇总 `2+328+26+15+13+3+10+10+7+10+5 = 429` 与 `summary.passed` 一致；"局限"明确写出种子规模小、检索为已入库基线回放而非重新索引、citations 为结构校验而非全文回源（全文回源由可选 `citations_corpus`/`CitationValidator` 承担）、无 LLM judge、L0 不读取行情；免责声明含「仅供学习研究」「不构成投资建议」。未发现夸大或与 JSON/实现相悖的表述。

### 3.2 拒答口径（REQ §4.2.4）

- `refusal` 套件 15 个案例（10 个 refuse + 5 个 separate_sources）：`contract_passed=15`、`contract_rate=1.0`、`not_covered_cases=15`、`not_covered_rate=1.0`、`citations_total=0`、`claims_total=0`、`fabricated_citations=0`、`validate_valid=15`、`disclaimer_present=15`、`separate_sources_foreign_empty=5`、`xinshen_section_sourced=5`；独立调用拒答接口复核结果一致。
- 关键边界：`literal_weicoverage_cases=0`，即 15/15 拒答文本**不含**字面「素材未覆盖」；字面「素材未覆盖」的 100% 门禁只作用于教学边界答案 `TQ-02`（partial）、`TQ-03`（not_covered）与 `GENERAL_NOT_COVERED_TEXT`。报告第 73–78 行明确写「拒答文本不含字面『素材未覆盖』」「本报告不宣称拒答文本字面含『素材未覆盖』」，`README.md` 第 39 行写「字面 `素材未覆盖` 作用于教学边界答案 TQ-02、TQ-03 与域内未覆盖回答」，均如实、未把 15/15 契约通过宣称为拒答文本字面 100% 含「素材未覆盖」。

### 3.3 规则三态与教学

- `tristate`：9 条种子（pass/fail/unknown 各 3）全部一致，4 个引擎探针通过，`passed=13`。独立调用 `review_entry("evals/seed/synthetic_ledger.csv")`：`findings=38`，`pass=0`、`fail=0`、`unknown=32`、`na=6`；`na` 规则恰为 `AF-6` + `REVIEW-1..5`；`AF-6` 与 `REVIEW-2` 两条均为 `status == "na"` 且 `evidence_level == "not_applicable"`（非 `unknown`），`decision_eligible=false`；`non_decision_eligible_unknown=2`；`by_evidence_level` 为 `unverifiable=27`、`not_applicable=6`、`needs_human_judgment=5`；`history_review` 的 `rule_comparison` 5 条全为 `unknown`（`history_rule_unknown=5`）。与报告 "tristate" 段及 README 第 40 行一致。
- `teaching`：`TQ-01/02/03` 的 claims 为 4/4/3（合计 11）、unsupported 为 0/1/2（合计 3）、citations 为 17/6/1（合计 24）、expected citation 命中 5/5；「素材未覆盖」只出现在 `TQ-02` 与 `TQ-03`；`TQ-02` 不含公式/百分比阈值；`fabricated=0`。与报告一致。

### 3.4 检索 `recall@5` 与回放口径

- 阈值 `recall@5 ≥ 0.90`（golden 与基线均为 0.9），实测 1.00（20/20 正例命中）；负例 6/6 通过；`hits_checked=1300`、`unresolved=0`、`missing_source_hits=0`、`percent_resolved=100.0`；`evals/retrieval_golden.json` 为 20 正例 + 6 负例。
- 如实性：门禁为已入库基线 `evals/results/retrieval-v0.json` 的回放，不读 `data/index.sqlite` 与 `data/cleaned/`；无 `data/` 的干净副本输出 `SKIP retrieval_live: index_missing`；本地有 `data/` 时 `retrieval_live` 26/26 且 `recall_at_5=1.0`。报告「检索校验分两层，彼此独立」与「局限」表述准确，未把回放说成重新索引。

### 3.5 引用预算、编造与确定性

- 引用池独立解析：rubric 148 条（3,655 字符）+ terminology 37 条（793 字符）+ cases 72 条（1,585 字符）+ teaching 61 条（1,340 字符）= 318 条、合计 7,373 字符、单条最大 68；预算 12,000、单条上限 120、`max 68 ≤ 120` 均满足；既有引文池 257 条 / 6,033 字符，Iteration 9 新增引文 10 条 / 259 字符；`fabricated_sources=0`、缺失/结构错误 0；`citations` 套件 328 项 = 10 条种子 + 318 条知识引文。
- 确定性：5 对输出（`entry_review`、`history_review`、`teach_tq01`、`teach_tq02`、`teach_tq03`）两次调用逐字节一致；10 份输出无 `2026-` 日期、无本机路径、无语料 token；JSON 不含时间戳。
- 评测语义：`review_entry` 返回 `market_data_read=false`、`grade="无法判定"`（理由含「不得以盈亏或 R 倍数倒推档位」）；6 笔合成交易 `r_multiple` 为 2.0 / -1.0 / 3.0 / 0.0 / null / 2.5，`SYN-0005` 的 `stop_price` 与 `r_multiple` 为 null，`r_defined=5`、`r_undefined=1`、`fees_usd=0.0`、`net_pnl_usd=1750.0`、`unverifiable=9`；entry findings 引用 76 条（每条 finding 2 条）、markdown 160 行。`review_history` 返回 `market_data_read=false`、`did_wrong=1`（`SYN-0005`）、`did_right=5`、`to_confirm=18`、`review_questions=8`、`next_checklist=17`、`timeline=12`、`unverifiable=9`、引用 47 条、markdown 158 行。与报告 `record_review`/`entry_review` 段一致。

### 3.6 合规、禁用词、指纹与文档/发布材料

- 合规：`compliance` 套件 `files_scanned=138`、10 类违规 0；独立 v1.5 `req9lib` 全量扫描（含 5 个修改文件与 `CHANGELOG.md[0.1.0]`）同样 0 违规；20 个交付物全文件 9 个收益承诺类禁用词、8 个行情方向词与 3 个语料 token 命中 0。禁用词（含否定语境）零字面量的口径与实现一致。
- 指纹：`knowledge/corpus_fingerprints.json` 为 canonical compact、13 键字典序、229,710 字节、8,494 条 24-hex 哈希、无 CJK、无原文；生成器 `--check` 与 `--out` 重生成逐字节一致；`scan_history.py` 对 32 个提交、301 个 blob、268 个当前文件与 8,494 条指纹扫描 0 命中。
- 文档：`README.md` 169 行 / 12 个 H2；`CHANGELOG.md` 104 行，`## [Unreleased]` 在 `## [0.1.0] - 2026-12-29` 之前且仅 `### Added` + `（暂无）`、无 `ITER-`；`[0.1.0]` 含 10 个 `ITER-` 条目（9 个 Added + 1 个 Security）、13 个关键词、`### Added` + `### Security`、禁用词 0；`docs/releases/v0.1.0.md` 83 行 / 7 个 H2 / 27 个关键词；`CONTRIBUTING.md` 74 行 / 6 个 H2；`SECURITY.md` 52 行 / 5 个 H2；`THIRD_PARTY_NOTICES.md` 42 行 / 5 个 H2（引文分项 148/3655、37/793、72/1585、61/1340 与实测一致）；5 份文档均含「不构成投资建议」，README、THIRD_PARTY_NOTICES、release notes 另含「仅供学习研究」；无收益承诺类表述、无行情方向判断、无夸大的实盘业绩声明、无「CI 已运行」类与本仓库事实不符的陈述；提及 `Keyshotvv`、`温温` 的行同行带「不混体系：不采用」标记（体系边界：本报告同样不混用三套体系）。
- 发布：`pyproject.toml` 仅 `version` 由 `0.0.0` 改为 `0.1.0`（与 `d0cc94d` 相比）；`LICENSE` 未改；CI 工作流 11 个步骤名、顺序与命令子串符合 §4.7.2，分支 CI 运行 52424354766 的日志核验：pytest `719 passed`、`EVAL_ALL PASS suites=11 passed=429 failed=0`、干净 clone `719 passed`、`DEMO_OK`/`DEMO_CHECK PASS files=5`、`SCANNED_FILES 268`、`HISTORY_SCAN PASS`、gitleaks `no leaks found`。tag `v0.1.0` 与 GitHub Release 属 Leader 合并入 main 且 CI 绿后的交付后动作，当前尚未执行（不构成阻塞）。

## 四、发现

### 4.1 阻塞项（初审提出，已在待提交工作树关闭）

- **B-1（已关闭）**：初审在 HEAD `d67ba42` + REQ v1.3 上发现：`evals/run_all.py` 的 `MARK_RE` 含第 8 个收益承诺类禁用词的三字否定形式字面量（`不`+`荐`+`股`），违反 REQ §2、§4.2.6、§4.11「修改文件零字面量（否定也不豁免）」；同时 `evals/run_all.py` 与检查块的 `NEW14` 集合遗漏 5 个修改文件，导致 `compliance` 的 `new_file_violations=0` 与报告第 21 行、`README.md` 第 41 行「零字面量」在 HEAD 上不成立；同处 `.github/workflows/ci.yml` 沿用了 `d0cc94d` 的两个语料 token 字面量。已当场 SendMessage 报告 `team-lead`。
  - 处置与复审：`req-author-iter9` 发布 v1.4（`NEW_PLUS_MOD` 作用域统一；检查块 L290/L311 改 `NEW_PLUS_MOD`）与 v1.5（C8 L1656 改 `git diff --name-only --diff-filter=MD d0cc94d`，使相对 `d0cc94d` 为新增的 14 个新文件不被误判为「MOD6 之外的改动」）；工作树修复 4 个文件：`evals/run_all.py` 拆分 `MARK_RE` 字面量、新增拼接构造的 `ISOLATION_WORDS` 并用于隔离扫描、内置 `compliance` 套件作用域扩为 `NEW_PLUS_MOD`（第 267–268、2224、2245 行）；`.github/workflows/ci.yml` 用拼接构造两个语料 token；`tests/test_release_docs.py` 同步 `NEW_PLUS_MOD`。
  - 复审结果（在工作树及已提交 HEAD `ea1cb2e` 上两次复核，结果相同）：v1.5 `req9lib` `scan_compliance()` = 138 文件 / 0 违规；20 个交付物全文字面量 0；`EVAL_CHECK PASS suites=11 suite=all`、`EVAL_ALL PASS suites=11 passed=429 failed=0`、输出与入库 JSON 逐字节一致；4 个新测试文件 133 passed；全量 719 passed；分支 CI run 52429108781 全绿；QA 在 HEAD `ea1cb2e` 上正式首跑 AC1–AC8 PASS。**B-1 关闭，阻塞项 0 条。**

### 4.2 非阻塞观察（共 5 条，均不影响通过）

- **N-1（报告第 15 行键序列举）**：`docs/evals/eval-report-v0.1.md` 第 15 行把顶层 8 键按 `…/summary/suites/version` 列举，而 canonical 字典序为 `suites` 在 `summary` 之前（JSON 实际字节正确）。建议：按字典序改写该行列举，避免读者误解 canonical 键序。
- **N-2（报告第 21 行指纹扫描归属）**：第 21 行把「语料指纹扫描 0 命中」写在「合规」条目下，容易被读作 `compliance` 套件所做；实际 `compliance` 套件只做 10 类公开合规扫描，指纹扫描由 `scripts/scan_history.py` 执行（本人独立复核 0 命中）。建议：注明「全历史指纹扫描（`scripts/scan_history.py`）0 命中」，与 `compliance` 套件区分。
- **N-3（`hits_checked=1300` 措辞）**：报告第 58 行与第 142、174 行写「重算…来源解析（`hits_checked=1300`…）」，实际回放门禁对 20 条正例记录的 `top_hits`（合计 100 条）重算 `unresolved`/`missing_source_hits`，`hits_checked=1300` 取自 Iteration 4 基线（26 查询 × 50 `search_limit`）并仅校验其 ≥ `top_hits_total`（100）；REQ §4.2.2 括注「top_hits 条数之和（1300）」也与实测 100 不符（冻结阈值与通过结论不受影响）。建议：报告改为「沿用基线 `hits_checked=1300`；对 20 条正例 `top_hits`（100 条）重算未解析/缺来源命中」；REQ 措辞可在下一版本勘误，不改冻结数值。
- **N-4（ITER-09 交付后复核待回填）**：`docs/iterations/ITER-20261229-09-eval-release.md` 仍为 72 行迭代章程，仅在章程中提及「交付后复核」流程（第 47、72 行），尚无实填的「交付后复核」证据段（按 §4.9 由 Leader 在合并入 main 且 CI 绿后回填 tag/Release 证据）；C9 机检需要该段，属 Leader 交付后动作，非领域缺陷。建议：提交前由 Leader 按 §4.9 补齐并经 QA 终态复跑。
- **N-5（`pyproject.toml` description 仍为 v0 阶段措辞）**：`description` 字段沿用基线的「v0 搭建中」表述；REQ 只允许 `version` 行改动，故不算缺陷。建议：在后续迭代或 v0.1 发布说明中统一改为发布版描述（本迭代不改）。

## 五、证据路径

- 结果与评测：`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`evals/run_all.py`、`evals/results/retrieval-v0.json`、`evals/retrieval_golden.json`、`knowledge/source_manifest.json`。
- 指纹与扫描：`knowledge/corpus_fingerprints.json`、`scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py`。
- 文档与发布：`README.md`、`CHANGELOG.md`、`docs/releases/v0.1.0.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`LICENSE`、`pyproject.toml`、`.gitleaks.toml`、`.github/workflows/ci.yml`、`Makefile`、分支 CI 运行 52424354766（`d67ba42`）与 52429108781（`ea1cb2e`）日志（/tmp/iter9_branch_ci_full.log、/tmp/iter9_branch_ci_ea1cb2e.log，临时）。
- 测试：`tests/test_eval_full.py`、`tests/test_history_scan.py`、`tests/test_ci_release.py`、`tests/test_release_docs.py` 与其余测试（合计 719）。
- 需求：`docs/requirements/REQ-20261229-09-eval-release.md`（v1.5，sha256 `d1eb5a33…`）。
- QA 正式首跑（HEAD `ea1cb2e`，v1.5 检查块）原始日志：`docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first.log`（AC1–AC8 PASS；AC9 仅缺 QA 测试报告与合规审校报告）。
- 演示产物：`examples/demo/entry-review.md`、`history-review.md`、`refusal-out-of-scope.md`、`separate-sources.md`、`teach-answer.md`（5 件，`scripts/demo.py --check` → `DEMO_CHECK PASS files=5`）。
- 独立复核临时日志（/tmp，非仓库）：/tmp/iter9_domain_eval_all.out、/tmp/iter9_domain_eval_after_fix2.log、/tmp/iter9_domain_pytest_final2.log、/tmp/iter9_domain_scan_history.json、/tmp/iter9_domain_fp_out.log、/tmp/iter9_domain_clean2/。
- 本报告：`docs/reviews/ITER-20261229-09-eval-release-domain-review.md`。

## 六、签署

- 审校人：`domain-review-iter9`（独立领域审校；未参与 Iteration 9 的实现与 QA，不代签 QA 与 Leader 结论）
- 签署日期：2026-12-29
- 审校快照指纹：最终 HEAD `ea1cb2e37a8b8cc5741f831cd89ccd94335703b5`（`ea1cb2e`；初审 HEAD `d67ba42` → 修复提交 `ea1cb2e` → 新 HEAD 复核）。修复提交 4 文件：REQ v1.5 sha256 `d1eb5a33e6f9a2dfc6cb7086d9ba10c29c5dd79959c9e4683a5ca8de3cc0f3fc`（§5.1 检查块 `a2ca7bfd84e0631d9018ead0bcf0645ddc73a60b71ff3c335f4115d13226a097`）、`evals/run_all.py` sha256 `f6f2576fa5ba5cf6d3990a890ee4d562b9a36c0b195a9efa33be21b0a87bc2b3`、`.github/workflows/ci.yml` sha256 `23c4e6f3fed22e4d012c19561d89ef01a5d0182683f02d77fba4cad14bf4abdf`、`tests/test_release_docs.py` sha256 `20b140b710486dbf3bfb6e39c410f47cdbfa53412b06466a1c9433f554001c25`；评测结果 `evals/results/v0.1.0.json` sha256 `17396a2aba72f301d14c11c14d5d4569de5e8e6ba15915a0115e90cede27911a` 不变。分支 CI run `52429108781`（HEAD `ea1cb2e`）结论 `success`。若后续提交内容与上述指纹不一致，须按同一方法重新核验后再采信本报告。

## 最终结论

最终结论：通过；驳回：0（阻塞项 0 条）。初审提出的阻塞项 B-1 已在修复提交 `ea1cb2e`（REQ v1.5 + 4 文件）关闭，并经工作树与新 HEAD 两轮独立复核及分支 CI run 52429108781 全绿确认：11 门禁套件 429/429、可选套件与回放口径如实、拒答边界与规则三态与引擎一致、引用 318 条/7,373 字符/编造 0、确定性 5/5、禁用词零字面量、指纹 8,494 条 0 命中、全量测试 719 passed、文档与发布材料准确且不构成投资建议；非阻塞观察 5 条（N-1 至 N-5）建议在后续修订或交付后复核中处理。
