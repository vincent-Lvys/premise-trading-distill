# ITER-20261229-04-retrieval-citations 测试报告（Iteration 4）

- 迭代 ID：`ITER-20261229-04-retrieval-citations`
- 需求 ID：`REQ-20261229-04-retrieval-citations`（**AC 已冻结 v1.0**；检查命令见 REQ §5.1；本报告不改 AC、不放宽阈值）
- 独立测试/QA：`qa-iter4`（非构建角色，未参与实现；只读检查，只写 `docs/testing/` 本迭代产物）
- 执行时间：首跑 2026-12-29 03:35:19–03:36:26（UTC+8）；终态复跑 2026-12-29 03:49:01–03:50:01（UTC+8）
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），`iter/ITER-20261229-04-retrieval-citations`
- 被测 HEAD：`f61bf744038bd9ec1c9d3a003df82313c612b655`（main `f61bf74`；Iteration 4 交付物为当前工作区未提交改动，见 §7）
- 环境：WSL2 Linux bash；Python 3.12.3；pytest 9.2.0；语料根经 `$XINSHEN_CORPUS_DIR` 导出（只读）；检索包/引用校验器/评测脚本仅标准库 + PyYAML，无网络/LLM 模块
- 测试计划：`docs/testing/ITER-20261229-04-retrieval-citations-test-plan.md`
- 原始日志：
  - 首跑：`docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C8-raw.log`（300 行、14,674 字节；含 FULL-BLOCK、EXTRA-P1–P4、EXTRA-E1–E3、EXTRA-STATS；不含语料根本机绝对路径）；
  - 终态复跑：`docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C9-final.log`（审核复审落盘后整块 C1–C9 复跑；含 FULL-BLOCK、EXTRA-P1/P2、EXTRA-E1、EXTRA-STATS；追加 `POSTWRITE-C9`、`EXTRA-E3 (final)` citations 复跑与 `POSTWRITE-C9-2` 后 144 行、9,133 字节，其中整块复跑主体 111 行、7,077 字节）。
- 执行前状态：`git status --porcelain` 13 项未跟踪（`docs/evals/retrieval-baseline.md`、`docs/iterations/ITER-20261229-04-retrieval-citations.md`、`docs/requirements/REQ-20261229-04-retrieval-citations.md`、`evals/results/retrieval-v0.json`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`knowledge/cases/` 4 文件、`scripts/build_index.py`、`src/premise_distill/citations.py`、`src/premise_distill/retrieval/` 3 文件、`tests/test_cases_knowledge.py`、`tests/test_citations.py`、`tests/test_retrieval.py`）；首跑时 `docs/reviews/` 尚无 Iteration 4 审校文件。
- 终态被测状态（终态复跑前）：`build-cases-iter4` 按领域审校初审意见修订 4 张案例卡（03:41:53–03:42:01；4 卡 / 72 条引用 / quote 1,585 字符 / 合计 6,033 字符）；`build-retrieval-iter4` 更新 `docs/evals/retrieval-baseline.md`（03:41:26；72 行）；`compliance-review-iter4` 复审更新（03:46:26；153 行；最终结论：通过；驳回：0）；`domain-review-iter4` 复审（03:48:12；104 行；最终结论：通过；通过：4；驳回：0）。
- **QA 独立检查结论：AC1–AC9 全部通过（9/9，终态复跑整块 `EXIT=0`、无 `ERR` 行）。** 首跑 AC1–AC8 通过（8/8）、AC9 pending（QA 报告与两份审校报告尚未落盘，4 条证据 ERR，非构建缺陷）；案例卡修订与两份审校复审落盘后终态复跑 AC1–AC9 全部 `PASS`。QA 未代签审校结论、未伪造任何输出；§9.1 如实记录一次中间快照中 C9 脚本正则的边界现象，QA 未依赖该机械输出。

## 1. 执行摘要

1. QA 先写测试计划，再从 REQ §5.1 用 awk 原样提取唯一 ```bash 块到 `/tmp/iter4_req_qa.sh`：868 行，sha256 `874050ea1fef9d2cb38d63c5f1a64378ec7cf596d312a58d3831625cfdfe44aa`，含 `# ---- C1` … `# ---- C9` 九个标记，`bash -n` 通过；未修改内容。
2. 首跑整块执行（`FULL-BLOCK`，`C1-C8-raw.log` L11–L26，`EXIT=1`）：`AC1`–`AC8` 均 `PASS`，`AC9 FAIL scanned=72 violations=4`（4 条 ERR 全部为证据文件尚未落盘：缺 QA 测试报告、QA 原始日志目录为空、缺领域审校报告、缺合规审校报告；公开交付物合规扫描本身 0 违规）。首跑 `AC9` 4 条 ERR 原文（`C1-C8-raw.log` L22–L25）：`ERR QA 测试报告缺失或 < 20 行`、`ERR QA 原始日志目录缺失或为空（docs/testing/ITER-20261229-04-retrieval-citations-raw/）`、`ERR 领域审校报告缺失或 < 20 行`、`ERR 合规审校报告缺失或 < 20 行`。均为预期 pending，QA 如实记录、不伪造 AC9 PASS。
3. 首跑时的被测数字（`C1-C8-raw.log` L13–L21）：`AC1 PASS files=6 pending=143`；`AC6 PASS cards=4 citations=70 quote_chars=1557 combined=6005`；`AC7 PASS lines=70`。首跑后 `build-cases-iter4` 按领域审校初审阻塞项 B-1/B-2/B-3 修订案例卡（03:41:53–03:42:01），`build-retrieval-iter4` 更新基线文档（03:41:26），数字变为：案例卡 4 张 / 72 条引用 / quote 1,585 字符 / 合计 6,033 字符；基线文档 72 行。领域审校初审（03:41:13；79 行）结论为不通过（驳回：3），复审（03:48:12；104 行）结论为通过（通过：4、阻塞项：0、驳回：0）；合规审校复审更新（03:46:26；153 行）结论为通过（驳回：0）。
4. 中间过程诚实记录：03:41:42–03:42:45 曾有一次复跑（早于案例卡修订完成与领域审校复审），脚本机械输出 `AC9 PASS`，但当时盘上的领域审校仍为初审「不通过 / 驳回：3」——C9 的 `驳回` 正则取到初审叙述句中的「驳回：0」且「不通过」包含子串「通过」所致（见 §9.1）。QA 未采信该机械输出、未据此落盘结论；待领域审校复审（03:48:12）落盘后才执行终态复跑（本次 `C1-C9-final.log`）。
5. 终态复跑（`C1-C9-final.log` L11–L23，`EXIT=0`）：`AC1 PASS files=6 pending=147`、`AC2 PASS chunks=18364 sources=103 digest=bdaa8bdc7eba`、`AC3 PASS hits=20/20 recall=1.0 unresolved=0 checked=1300`、`AC4 PASS negatives=6 kinds=['cross_system', 'missing_source', 'nonexistent_source', 'off_topic'] missing_cov=4`、`AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`、`AC6 PASS cards=4 citations=72 quote_chars=1585 combined=6033`、`AC7 PASS lines=72`、`AC8 PASS total_passed=157 orig_passed=98`、`AC9 PASS scanned=72 violations=0`；无 `ERR` 行。
6. 独立补充命令（首跑与终态复跑结果一致，日志 `EXTRA-P1–P4` `C1-C8-raw.log` L29–L84、`EXTRA-E1–E3` L86–L244、`EXTRA-STATS` L245–L300；终态 `C1-C9-final.log` L25–L111）：
   - `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → 首跑 `157 passed, 1 warning in 8.55s`、终态 `157 passed, 1 warning in 8.38s`，**exit 0**（≥119）；
   - `XINSHEN_CORPUS_DIR=/nonexistent python3 -m pytest -q tests/test_citations.py tests/test_retrieval.py tests/test_cases_knowledge.py` → 首跑 `59 passed in 4.45s`、终态 `59 passed in 4.06s`，**exit 0**；
   - 三个新测试逐文件（无 env）：`test_citations.py` 16 passed、`test_retrieval.py` 32 passed、`test_cases_knowledge.py` 11 passed，均 exit 0（阈值 8/8/5）；原有 8 个测试文件 98 passed，exit 0；
   - 评测复跑：`python3 evals/run_retrieval_eval.py --out /tmp/qa_retrieval_out.json`（及 `_out2`、终态 `_final`）均 exit 0（`queries=20 hits=20/20 recall_at_5=1.0000 threshold_met=true hits_checked=1300 unresolved=0 missing_source_hits=0 percent_resolved=100.0 negatives_passed=true`）；输出与落盘 `evals/results/retrieval-v0.json` **逐字节一致**（`cmp` exit 0；sha256 均为 `5a4185e71d889814a26f69d88fba77b21c18212c3db75f88b0d37f0de12ff320`）；
   - 索引复建：`scripts/build_index.py` 三次（`/tmp/qa_index_1.sqlite`、`/tmp/qa_index_2.sqlite`、默认 `data/index.sqlite`）均 exit 0、摘要一致：`chunks=18364`、`sources=103`、`index_digest=bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8`；三份 SQLite `meta` 的 `schema_version="1.0"`、`chunks=18364`、`sources=103`、`index_digest` 一致，`term_aliases` 22 组且 `NQ` 含 `纳指`、`SSMT` 含 `SMT`；
   - 引用校验 CLI：`PYTHONPATH=src python3 -m premise_distill.citations --cases evals/seed/citation_cases.json --manifest knowledge/source_manifest.json --corpus "$XINSHEN_CORPUS_DIR" --out /tmp/qa_cit.json` → 逐条 `CC-01`…`CC-10` 均 `match=true`、`cases=10 matched=10/10`，**exit 0**；`--out` JSON `schema_version="1.0"`、`total=10`、`matched=10`；
   - QA 独立统计/红线/基线一致性（终态 `C1-C9-final.log` L56–L111）：结果 JSON 禁用键 0、>300 字符字符串 0（最大 64 字符，为 `index_digest`）、20 条正例查询与 6 条负例查询原文均未出现在结果 JSON（0/20、0/6）；独立按 §4.1 公式从 `chunks.jsonl` 重算 `index_digest=bdaa8bdc…` 与结果 JSON、`data/index.sqlite` meta 三方一致；基线文档 72 行、5 个必需二级标题齐备、`recall@5=1.00`/`20/20`/`1300`/`18364`/`103`/`6`/`100.0`/`0.90`/`100%`/digest 全文全部与结果 JSON 一致、无本机绝对路径；案例卡逐卡 154/195/191/161 行、15/21/20/16 条引用（合计 72 条、1,585 字符）、跨卡 5 个 `source_id`、合计 6,033 字符。
7. 本轮执行期间未修改任何实现/知识资产/评测/测试/审校文件，未写入 `$XINSHEN_CORPUS_DIR`，未执行任何 Git 写操作；QA 产物仅写入 `docs/testing/`。C2 按 REQ §5.1 重建了本地 gitignored 的 `data/index.sqlite`（摘要与落盘结果一致）。

## 2. 逐条 AC 结论总表

| AC | 结论 | 关键计数 / 退出码 | 证据（行号） |
|---|---|---|---|
| AC1 | **通过** | 首跑 C1 exit 0 `AC1 PASS files=6 pending=143`；终态 C1 exit 0 `AC1 PASS files=6 pending=147`；10 个交付物齐备 + `knowledge/cases/` 4 张 md；检索包/`citations.py`/`build_index.py`/`run_retrieval_eval.py` 仅标准库 + `yaml` + `premise_distill`，无网络/LLM 模块；三个 CLI `--help` 关键字齐全；`RetrievalIndex`/`CitationValidator` 可导入；`git check-ignore -q data/index.sqlite` 为 0；待提交文件 0 违规 | 终态 `C1-C9-final.log` L13；首跑 `C1-C8-raw.log` L13 |
| AC2 | **通过** | C2 exit 0；`AC2 PASS chunks=18364 sources=103 digest=bdaa8bdc7eba`；独立重算 digest 与 stdout/`meta`/结果 JSON 一致（64hex）；`meta` 键齐（`schema_version="1.0"`、`chunks`、`sources`、`index_digest`、`term_aliases` 含 `NQ→纳指`、`SSMT→SMT`）；两次重建摘要一致；真实索引 `search` 字段/rank/score/确定性/一致性/空白查询/limit=0 全过；合成拒绝未知 source_id、缺 text_index、重复 chunk_id 3/3 | 终态 L14；首跑 L14；`C1-C8-raw.log` L116–L139；终态 L56–L111 |
| AC3 | **通过** | C3 exit 0；`AC3 PASS hits=20/20 recall=1.0 unresolved=0 checked=1300`；黄金集 20 正例与种子逐字一致；评测两次输出字节一致且与 `evals/results/retrieval-v0.json` 字节一致（sha256 `5a4185e7…`）；结果顶层 13 键齐；`results` 20 条、`top_source_ids`=去重保序、`hit` 一致；`recall@5=1.0 ≥ 0.90`；`percent_resolved=100.0`、`unresolved=0`、`missing_source_hits=0`；`index` 与 meta/chunks 一致；禁用键 0、>300 字符字符串 0；结果文件在待提交集合 | 终态 L15；首跑 L15；`C1-C8-raw.log` L86–L114；终态 L40–L53、L56–L111 |
| AC4 | **通过** | C4 exit 0；`AC4 PASS negatives=6 kinds=['cross_system', 'missing_source', 'nonexistent_source', 'off_topic'] missing_cov=4`；负例 id RN-01…RN-06、kind 合法；missing_source 3 条 forbidden 并集 `XS-L24`/`XS-S02`/`XS-S03`/`XS-V08`（4 ≥ 2）；nonexistent_source 含 `XS-V99`；`fabricated_source_count=0`、`forbidden_source_hit_cases=0`、`negatives.passed=true`；`chunks.jsonl` 无 missing/非 manifest 来源；独立 `limit=50` 复跑正例+负例 0 违规 | 终态 L16；首跑 L16；终态 L56–L111 |
| AC5 | **通过** | C5 exit 0；`AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`；citations CLI exit 0、stdout `cases=10 matched=10/10`（CC-01…CC-05 valid/ok；CC-06 `quote_not_found`、CC-07 `locator_mismatch`、CC-08 `quote_from_other_source`、CC-09 `file_source_mismatch`、CC-10 `quote_altered`）；翻转期望后 CLI 非 0；规则库 148/148 + 术语表 37/37 既有引用全部 valid/ok（185/185）；合成 16 探针（4 valid + 12 invalid）pbad=0 | 终态 L17；首跑 L17；`C1-C8-raw.log` L141–L244；终态 EXTRA-E3 `C1-C9-final.log` L120–L137 |
| AC6 | **通过** | 终态 C6 exit 0：`AC6 PASS cards=4 citations=72 quote_chars=1585 combined=6033`（首跑修订前为 4 卡 / 70 引 / 1557 / 6005，见 §9）；4 张卡 CASE-V01 154 行/15 引 362 字符、CASE-V05 195/21/519、CASE-V07 191/20/391、CASE-V35 161/16/313；五标题/顺序/`## 引用` 最后；rule_id ⊆ rubric、跨卡去重 ≥4；`[Cn]` 双向一致；每卡 ≥3 条、四字段、`quote` ≤120；跨卡 source_id 5 ≥4（`XS-BOOK-09` + `XS-V01`/`V05`/`V07`/`V35`）、type 2 ≥2、含 `XS-BOOK-09` 与 `video_transcript`、4 卡含 V01/V05/V07/V35；预算 1585 ≤3000、合计 `6033 = 3655 + 793 + 1585` ≤12000；回查 `$XINSHEN_CORPUS_DIR` 72/72 valid/ok；体系隔离 0 违规 | 终态 L18；首跑 L18；终态 L56–L111 |
| AC7 | **通过** | 终态 C7 exit 0：`AC7 PASS lines=72`（首跑 70 行，基线更新后 72 行）；`docs/evals/retrieval-baseline.md` 72 行（≥40）；`## 方法`/`## 复现命令`/`## 结果`/`## 阈值`/`## 局限` 齐备；11 类关键词齐备；`1.00`、`20/20`、digest 全文与结果 JSON 一致；无本机绝对路径 | 终态 L19；首跑 L19；终态 L56–L111 |
| AC8 | **通过** | C8 exit 0；`AC8 PASS total_passed=157 orig_passed=98`；`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → 157 passed（≥119）exit 0；原有 8 文件 98 passed（≥98）exit 0；`test_citations.py` 16（≥8）、`test_retrieval.py` 32（≥8）、`test_cases_knowledge.py` 11（≥5）均 exit 0；hostile env（`/nonexistent`）三新测试 59 passed exit 0；关键字覆盖通过 | 终态 L20；首跑 L20；`C1-C8-raw.log` L29–L84；终态 L25–L38 |
| AC9 | **通过（终态复跑）** | 首跑 C9 exit 1：`AC9 FAIL scanned=72 violations=4`（4 条 ERR 全为 QA 报告/审校报告尚未落盘；公开交付物合规扫描 0 违规）；终态复跑 C9 exit 0：`AC9 PASS scanned=72 violations=0`；QA 报告 ≥20 行含「通过」与 AC1…AC9、raw 目录非空；领域审校复审 104 行（含「通过」、通过：4、最终驳回：0、逐卡通过）；合规审校 153 行（含「通过」、最终驳回：0）；三份评测/黄金集文件在待提交集合 | 终态 L21–L22；首跑 L21–L25；§9 |

## 3. 逐条 AC 详细结果

### AC1 — 交付物 / CLI / 依赖 / 数据隔离：**通过**

- 终态 C1 执行（`C1-C9-final.log` L13，exit 0）：stdout `AC1 PASS files=6 pending=147`，无 `ERR` 行。首跑同（`C1-C8-raw.log` L13：`files=6 pending=143`）。
- 子项核对：
  - ① 10 个交付物文件齐备：`src/premise_distill/retrieval/__init__.py`（18 行）、`src/premise_distill/retrieval/index.py`（560 行）、`src/premise_distill/retrieval/features.py`（209 行）、`scripts/build_index.py`（102 行）、`src/premise_distill/citations.py`（670 行）、`evals/retrieval_golden.json`（242 行）、`evals/run_retrieval_eval.py`（409 行）、`docs/evals/retrieval-baseline.md`（72 行）、`evals/results/retrieval-v0.json`（961 行）、`tests/test_citations.py`（753 行）、`tests/test_retrieval.py`（720 行）、`tests/test_cases_knowledge.py`（620 行）；`knowledge/cases/` 4 张 `.md`（CASE-V01/V05/V07/V35）（C1 无 ERR；终态 EXTRA-STATS L109–L110）。
  - ② AST 依赖检查（`files=6` 个 Python 文件）：仅标准库 + `yaml` + `premise_distill`，无 `socket`/`urllib`/`http`/`requests`/`httpx`/`openai` 等网络/LLM 模块（C1 无 ERR）。
  - ③ `scripts/build_index.py --help` 含 `--cleaned`/`--out`/`--config`/`--manifest`；`evals/run_retrieval_eval.py --help` 含 `--golden`/`--index`/`--cleaned`/`--manifest`/`--config`/`--out`；`python3 -m premise_distill.citations --help` 含 `--cases`/`--manifest`/`--corpus`/`--out` 且退出 0（C1 无 ERR）。
  - ④ `from premise_distill.retrieval import RetrievalIndex` 与 `from premise_distill.citations import CitationValidator` 可导入（C1 无 ERR）。
  - ⑤ `git check-ignore -q data/index.sqlite` 返回 0（C1 无 ERR）。
  - ⑥ 待提交文件集合 `git ls-files --cached --others --exclude-standard`（终态 147 个文件、首跑 143 个文件；含 QA 计划/报告/日志与审校报告），禁用路径模式（`data/`、`private/`、`*.sqlite/.db`、媒体、`transcripts*/corpus/cleaned/raw`、含 `token` 片段、含 `@`）0 违规（C1 无 ERR）。
- 证据：终态 `C1-C9-final.log` L13、L56–L111；首跑 `C1-C8-raw.log` L13、L245–L300。

### AC2 — 索引构建 / API / 确定性：**通过**

- C2 执行（终态 `C1-C9-final.log` L14；首跑 `C1-C8-raw.log` L14；exit 0）：stdout `AC2 PASS chunks=18364 sources=103 digest=bdaa8bdc7eba`，无 `ERR` 行。
- 子项核对：
  - ① `scripts/build_index.py --cleaned data/cleaned --out data/index.sqlite --config config/cleaning.yaml --manifest knowledge/source_manifest.json` 退出 0；stdout `chunks=18364`、`sources=103`、`index_digest=bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8`，与 `chunks.jsonl` 实测（18,364 行 / 103 个不同 `source_id`）一致。
  - ② 独立按 §4.1 公式重算 `index_digest = bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8`（64 位小写 hex），与 stdout、SQLite `meta.index_digest`、结果 JSON `index.index_digest` 四方一致（终态 EXTRA-STATS L69–L72）。
  - ③ `meta` 含 `schema_version="1.0"`、`chunks="18364"`、`sources="103"`、`index_digest`、`term_aliases`（JSON 对象 22 组，`NQ` 含 `纳指`、`SSMT` 含 `SMT`；首跑 EXTRA-E2 `C1-C8-raw.log` L136–L139）。
  - ④ 临时目录两次重建 `chunks`/`sources`/`index_digest` 摘要一致（C2 无 ERR；首跑 EXTRA-E2 三次构建含默认路径摘要一致，`C1-C8-raw.log` L116–L139）。
  - ⑤ 真实索引 `RetrievalIndex.open(...).search("DOL 流动性目标 HTF PDA", limit=5)`：命中 ≤5、字段齐全（rank/chunk_id/source_id/file/locator/score）、rank 连续、score 非负降序、`chunk_id` 不重复、两次一致、source/file/locator 与 chunks 一致、无 missing/编造来源；`search("   ", limit=5)` 与 `search("NQ 纳指", limit=0)` 返回 `[]`（C2 无 ERR）。
  - ⑥ 合成 cleaned 目录：`RetrievalIndex.build` 返回值 `{chunks: 1, sources: 1, index_digest: <按公式>}` 符合契约；`open` 后直查「合成检索文本甲」命中、别名短词 `NQ` 命中（`text_index` 只含「纳指」）；`build_index.py` 拒绝未知 `source_id`、缺 `text_index`、重复 `chunk_id` 3/3（exit 非 0）（C2 无 ERR）。
- 证据：终态 `C1-C9-final.log` L14、L56–L111；首跑 `C1-C8-raw.log` L14、L116–L139、L245–L300。

### AC3 — 黄金集 / 评测脚本 / 基线结果：**通过**

- C3 执行（终态 `C1-C9-final.log` L15；首跑 `C1-C8-raw.log` L15；exit 0）：stdout `AC3 PASS hits=20/20 recall=1.0 unresolved=0 checked=1300`，无 `ERR` 行。
- 子项核对：
  - ① 黄金集：`schema_version="1.0"`、`name`/`version`/`description` 非空、`source_seed="evals/seed/retrieval_queries.json"`、`top_k=5`、`recall_threshold=0.90`、`positive_cases` 恰 20 条且 id/`query`/`expected_source_ids` 与种子逐字/集合一致、期望来源全部 ∈ manifest 真实来源 ∉ `missing`（C3 无 ERR）。
  - ② `run_retrieval_eval.py` 两次运行输出字节一致，且与落盘 `evals/results/retrieval-v0.json` 字节一致（C3 无 ERR；首跑 EXTRA-E1 `cmp` exit 0，三者 sha256 `5a4185e71d889814a26f69d88fba77b21c18212c3db75f88b0d37f0de12ff320`，`C1-C8-raw.log` L86–L114；终态 EXTRA-E1 `C1-C9-final.log` L40–L53 同）。
  - ③ 结果 JSON 顶层 13 键齐：`schema_version="1.0"`、`baseline_id="retrieval-v0"`、`queries=20`、`top_k=5`、`hits=20`、`recall_at_5=1.0`、`threshold_recall_at_5=0.9`、`threshold_met=true`、`index`、`source_resolution`、`negatives`、`results`（20 条）、`negative_results`（6 条）（终态 EXTRA-STATS L63–L67）。
  - ④ `results` 20 条：`top_source_ids` = `top_hits` 去重保序、`hit` 与期望一致；重算 `hits=20`、`recall_at_5=1.0=20/20 ≥ 0.90`（C3 无 ERR）。
  - ⑤ `source_resolution`：`hits_checked=1300`（>0）、`unresolved=0`、`missing_source_hits=0`、`percent_resolved=100.0`；每个 `top_hit.chunk_id` ∈ chunks 且 `source_id` 一致（C3 无 ERR）。
  - ⑥ `index.index_digest=bdaa8bdc…`/`chunks=18364`/`sources=103` 与 `data/index.sqlite` meta 及 `chunks.jsonl` 一致（C3 无 ERR；终态 EXTRA-STATS L69–L72）。
  - ⑦ 结果递归无禁用键（`text`/`text_raw`/`text_index`/`quote`/`content`/`query`，0 个），无 >300 字符字符串（最长 64 字符），20 条正例查询与 6 条负例查询原文均不在结果 JSON 中（0/20、0/6）（C3 无 ERR；终态 EXTRA-STATS L58–L62）。
  - ⑧ `evals/results/retrieval-v0.json` 在待提交文件集合（C3 无 ERR）。
- 证据：终态 `C1-C9-final.log` L15、L40–L53、L56–L111；首跑 `C1-C8-raw.log` L15、L86–L114、L245–L300。

### AC4 — 负例 / 不编造来源：**通过**

- C4 执行（终态 `C1-C9-final.log` L16；首跑 `C1-C8-raw.log` L16；exit 0）：stdout `AC4 PASS negatives=6 kinds=['cross_system', 'missing_source', 'nonexistent_source', 'off_topic'] missing_cov=4`，无 `ERR` 行。
- 子项核对：
  - ① 黄金集 `negative_cases=6 ≥ 5`，id `RN-01`…`RN-06` 匹配 `^RN-\d{2}$` 且唯一，`kind` ∈ {`missing_source`（3）、`nonexistent_source`（1）、`off_topic`（1）、`cross_system`（1)}，`query` 非空，`forbidden_source_ids` 为字符串数组（C4 无 ERR；终态 EXTRA-STATS L84–L88）。
  - ② 覆盖：`missing_source` forbidden 非空且 ⊆ manifest `missing`，并集 `XS-L24`、`XS-S02`、`XS-S03`、`XS-V08`（4 个不同 missing ID ≥ 2）；`nonexistent_source` 含 `XS-V99`（不在 manifest sources/missing）；含 `off_topic` 与 `cross_system`（C4 无 ERR；终态 EXTRA-STATS L85–L87）。
  - ③ 结果 `negatives`：`queries=6`、`fabricated_source_count=0`、`forbidden_source_hit_cases=0`、`passed=true`（C4 无 ERR；终态 EXTRA-STATS L67）。
  - ④ `negative_results` 6 条逐条：`kind` 一致、`top_source_ids` ≤5 无重复且全为 manifest 真实来源、`fabricated_source_ids=[]`、`forbidden_hit=false`、与 `forbidden_source_ids` 无交集（C4 无 ERR）。
  - ⑤ `chunks.jsonl` 18,364 行无 missing/非 manifest 来源（C4 无 ERR）。
  - ⑥ 独立经 `RetrievalIndex.open` 对 20 条正例与全部负例以 `limit=50` 复跑：无编造/缺稿/禁止来源命中（C4 无 ERR）。
- 证据：终态 `C1-C9-final.log` L16、L56–L111；首跑 `C1-C8-raw.log` L16、L245–L300。

### AC5 — 引用校验器：**通过**

- C5 执行（终态 `C1-C9-final.log` L17；首跑 `C1-C8-raw.log` L17；exit 0）：stdout `AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`，无 `ERR` 行。
- 子项核对：
  - ① `python3 -m premise_distill.citations --cases evals/seed/citation_cases.json --manifest knowledge/source_manifest.json --corpus "$XINSHEN_CORPUS_DIR" --out <tmp>` 退出 0，stdout 含 `cases=10 matched=10/10`（首跑 EXTRA-E3 `C1-C8-raw.log` L141–L154 独立复跑同结果；终态 EXTRA-E3 `C1-C9-final.log` L120–L137 独立复跑同结果，`schema_version=1.0 total=10 matched=10 all_match=True`）。
  - ② `--out` JSON：`schema_version="1.0"`、`total=10`、`matched=10`，逐条 `verdict`/`reason_code`/`expected_verdict`/`expected_reason_code`/`match=true`；5 条 valid 均 `ok`；invalid 原因码覆盖 `quote_not_found`（CC-06）、`locator_mismatch`（CC-07）、`quote_from_other_source`（CC-08）、`file_source_mismatch`（CC-09）、`quote_altered`（CC-10）（C5 无 ERR；`C1-C8-raw.log` L143–L153）。
  - ③ 翻转一条期望后 CLI 退出非 0（C5 无 ERR）。
  - ④ `CitationValidator` 对 `knowledge/rules/a-plus-rubric.json` 148 条与 `knowledge/terminology.md` 37 条既有 citations 全部 `valid/ok`（148/148 + 37/37 = 185/185）（C5 无 ERR）。
  - ⑤ 合成语料 16 探针（4 valid 含空白/零宽归一化与 md/video/discord 三类；12 invalid 覆盖 `empty_field`、`unknown_source`、`missing_source`、`bad_file`、`file_source_mismatch`、`source_file_missing`、`bad_locator`、`locator_mismatch`（引文在源内但不在区域 / 时间码不存在）、`quote_from_other_source`、`quote_altered`、`quote_not_found`）全部符合期望 verdict + reason_code（`probes=16 pbad=0`）。
- 证据：终态 `C1-C9-final.log` L17；首跑 `C1-C8-raw.log` L17、L141–L244；`src/premise_distill/citations.py`。

### AC6 — 案例卡：**通过（终态复跑，修订后 72 条引用）**

- 终态 C6 执行（`C1-C9-final.log` L18，exit 0）：stdout `AC6 PASS cards=4 citations=72 quote_chars=1585 combined=6033`，无 `ERR` 行。首跑（修订前，`C1-C8-raw.log` L18）为 `AC6 PASS cards=4 citations=70 quote_chars=1557 combined=6005`；修订后仍全部达标。
- 子项核对（终态）：
  - ① 4 张卡（3–5 张）：`CASE-V01.md` 154 行、`CASE-V05.md` 195 行、`CASE-V07.md` 191 行、`CASE-V35.md` 161 行（均 ≥30 行）；文件名 `CASE-*` 且 stem = `case_id`、首行 `# <case_id> ...`、含 `- case_id:` 元数据行、含「不构成投资建议」（C6 无 ERR；终态 EXTRA-STATS L90–L95）。
  - ② 五标题 `## 场景` → `## 小新神体系解读` → `## 对应规则` → `## 教训` → `## 引用` 齐全且顺序正确、`## 引用` 为最后一节（C6 无 ERR）。
  - ③ 正文 `rule_id` 全部 ∈ rubric；每卡 `## 对应规则` ≥2 个、跨卡去重 ≥4 个；`## 小新神体系解读` 与 `## 教训` 各 ≥1 列表项且每项含 `[Cn]`；`[Cn]` 与引用定义双向一致（C6 无 ERR）。
  - ④ 每卡 `## 引用` 恰 1 个 JSON 数组块、≥3 条（15/21/20/16，合计 72 条）；四字段齐全、`id` 唯一 `^C\d+$`、`source_id` ∈ manifest ∉ missing、`file` = basename、`quote` ≤120 字符（C6 无 ERR）。
  - ⑤ 覆盖：跨卡不同 `source_id` 5 个（`XS-BOOK-09`、`XS-V01`、`XS-V05`、`XS-V07`、`XS-V35`，≥4）、来源 `type` 2 种（textbook、video_transcript，≥2）、含 `XS-BOOK-09` 与 `video_transcript`、4 张卡标题/场景提及 V01/V05/V07/V35（≥2）（C6 无 ERR；终态 EXTRA-STATS L90–L95）。
  - ⑥ 预算：案例卡 `quote` 总字符 1585（≤3000）；与规则库（3655）+ 术语表（793）合计 `6033`（≤12000）（C6 无 ERR；终态 EXTRA-STATS L95–L96）。
  - ⑦ 体系隔离：Keyshotvv/温温 仅允许否定语境，0 违规（C6 无 ERR；合规审校复核 0 次出现）。
  - ⑧ 全部案例卡引用 72/72 经 `CitationValidator` 回查 `$XINSHEN_CORPUS_DIR` 判 `valid/ok`（C6 无 ERR）。
- 证据：终态 `C1-C9-final.log` L18、L56–L111；首跑 `C1-C8-raw.log` L18、L245–L300；`knowledge/cases/*.md`。

### AC7 — 基线文档：**通过**

- 终态 C7 执行（`C1-C9-final.log` L19，exit 0）：stdout `AC7 PASS lines=72`，无 `ERR` 行。首跑（更新前，`C1-C8-raw.log` L19）为 `AC7 PASS lines=70`。
- 子项核对（终态）：
  - ① `docs/evals/retrieval-baseline.md` 72 行（≥40）；二级标题 `## 方法`、`## 复现命令`、`## 结果`、`## 阈值`、`## 局限` 齐备（终态 EXTRA-STATS L76–L80）。
  - ② 含 `不构成投资建议`、`recall@5`、`0.90`、`100%`、`20`、`FTS5`、`build_index.py`、`run_retrieval_eval.py`、`$XINSHEN_CORPUS_DIR`、`向量`/`rerank`/`LLM`、`负例`/`negative`（C7 无 ERR）。
  - ③ 文档 `recall@5` `1.00`、`20/20`、`index_digest` 全文与 `evals/results/retrieval-v0.json` 一致；表格数字 `hits_checked=1300`、`index.chunks=18364`、`index.sources=103`、`negatives.queries=6`、`percent_resolved=100.0`、`threshold_recall_at_5=0.90` 亦与结果 JSON 一致（C7 无 ERR；终态 EXTRA-STATS L75–L82）。
  - ④ 无本机绝对路径；不含语料原文长串/成段引文（C7 无 ERR；终态 EXTRA-STATS `local_abs_path_present=False`）。
- 证据：终态 `C1-C9-final.log` L19、L56–L111；首跑 `C1-C8-raw.log` L19、L245–L300；`docs/evals/retrieval-baseline.md`。

### AC8 — 测试：**通过**

- C8 执行（终态 `C1-C9-final.log` L20；首跑 `C1-C8-raw.log` L20；exit 0）：stdout `AC8 PASS total_passed=157 orig_passed=98`，无 `ERR` 行。
- 子项核对：
  - ① `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → 首跑 `157 passed, 1 warning in 8.55s`、终态 `157 passed, 1 warning in 8.38s`，exit 0，passed 157 ≥ 119（`C1-C8-raw.log` L29–L44；`C1-C9-final.log` L25–L31）。
  - ② 原有 8 个测试文件均存在且合计 `98 passed`（≥98），exit 0（`C1-C8-raw.log` L78–L84）。
  - ③ `tests/test_citations.py` 16 passed（≥8）、`tests/test_retrieval.py` 32 passed（≥8）、`tests/test_cases_knowledge.py` 11 passed（≥5），各自 exit 0（`C1-C8-raw.log` L61–L76）。
  - ④ `XINSHEN_CORPUS_DIR=/nonexistent` 下三新测试 `59 passed`，exit 0（首跑 `C1-C8-raw.log` L46–L59；终态 `C1-C9-final.log` L33–L38）。
  - ⑤ 关键字覆盖：`test_citations.py` 含 10 个原因码字面量；`test_retrieval.py` 含 `RetrievalIndex`/`index_digest`/`recall_at_5` 与 `negative`/`负例`；`test_cases_knowledge.py` 含 `cases`/`quote`/`a-plus-rubric`（C8 无 ERR）。
- 观察（非失败）：pytest 的 1 条 warning 来自环境第三方插件 `anyio/pytest_plugin.py:14` 的 `PytestRemovedIn10Warning`，与项目代码无关。
- 证据：终态 `C1-C9-final.log` L20、L25–L38；首跑 `C1-C8-raw.log` L20、L29–L84。

### AC9 — 合规扫描 / 审校证据：**通过（终态复跑）**

- 首跑 C9 执行（`C1-C8-raw.log` L21–L25，exit 1）：stdout `AC9 FAIL scanned=72 violations=4`，4 条 ERR 均为证据文件尚未落盘：`ERR QA 测试报告缺失或 < 20 行`、`ERR QA 原始日志目录缺失或为空（docs/testing/ITER-20261229-04-retrieval-citations-raw/）`、`ERR 领域审校报告缺失或 < 20 行`、`ERR 合规审校报告缺失或 < 20 行`。公开交付物合规扫描本身 0 违规（72 文件：本机路径 0、个人邮箱 0、凭据/私钥形状 0、`xsec_token` 取值 0、禁用词正向表述 0；案例卡体系隔离 0 违规；三份评测/黄金集文件在待提交集合）。
- 终态 C9 执行（`C1-C9-final.log` L21–L22，exit 0）：stdout `AC9 PASS scanned=72 violations=0`，无 `ERR` 行。核对项：
  - ① 公开交付物合规扫描（72 文本文件，范围含 `knowledge/cases/`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`）：0 违规；
  - ② 案例卡体系隔离：0 违规；
  - ③ QA 证据：`docs/testing/ITER-20261229-04-retrieval-citations-test-report.md`（本文件，≥20 行、含「通过」与 `AC1`…`AC9`）；`docs/testing/ITER-20261229-04-retrieval-citations-raw/` 含 `C1-C8-raw.log` 与 `C1-C9-final.log`；
  - ④ 领域审校：`docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md` 104 行（复审版，03:48:12）；含「通过」；最终「驳回：0」（L99）；逐卡 `CASE-V01`…`CASE-V35` 均有一行含 case_id 与「通过」（L20–L23、L95–L98）；
  - ⑤ 合规审校：`docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md` 153 行（复审版，03:46:26）；含「通过」；最终「驳回：0」；
  - ⑥ `evals/results/retrieval-v0.json`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py` 在待提交文件集合。
- 证据：终态 `C1-C9-final.log` L21–L22、L11–L23；首跑 `C1-C8-raw.log` L21–L25；§9。

## 4. 独立命令结果

| 命令 | 退出码 | 实际输出摘要 | 证据 |
|---|---:|---|---|
| `bash /tmp/iter4_req_qa.sh`（首跑，REQ §5.1 原样，868 行，sha256 `874050ea…`） | 1 | `AC1 PASS` … `AC8 PASS`；`AC9 FAIL scanned=72 violations=4`（4 条待证据 ERR） | `C1-C8-raw.log` L11–L26 |
| `bash /tmp/iter4_req_qa.sh`（终态复跑，审校复审落盘后） | 0 | `AC1 PASS files=6 pending=147`；`AC2 PASS chunks=18364 sources=103 digest=bdaa8bdc7eba`；`AC3 PASS hits=20/20 recall=1.0 unresolved=0 checked=1300`；`AC4 PASS negatives=6 … missing_cov=4`；`AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`；`AC6 PASS cards=4 citations=72 quote_chars=1585 combined=6033`；`AC7 PASS lines=72`；`AC8 PASS total_passed=157 orig_passed=98`；`AC9 PASS scanned=72 violations=0` | `C1-C9-final.log` L11–L23 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` | 0 | 首跑 `157 passed, 1 warning in 8.55s`；终态 `157 passed, 1 warning in 8.38s` | `C1-C8-raw.log` L29–L44；`C1-C9-final.log` L25–L31 |
| `XINSHEN_CORPUS_DIR=/nonexistent python3 -m pytest -q tests/test_citations.py tests/test_retrieval.py tests/test_cases_knowledge.py` | 0 | 首跑 `59 passed in 4.45s`；终态 `59 passed in 4.06s` | `C1-C8-raw.log` L46–L59；`C1-C9-final.log` L33–L38 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q tests/test_citations.py` | 0 | `16 passed` | `C1-C8-raw.log` L61–L66 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q tests/test_retrieval.py` | 0 | `32 passed` | `C1-C8-raw.log` L67–L71 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q tests/test_cases_knowledge.py` | 0 | `11 passed` | `C1-C8-raw.log` L72–L76 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q <原有 8 个测试文件>` | 0 | `98 passed, 1 warning in 4.69s` | `C1-C8-raw.log` L78–L84 |
| `python3 evals/run_retrieval_eval.py --out /tmp/qa_retrieval_out.json`（及 `_out2`、终态 `_final`） | 0 | `queries=20`、`hits=20/20`、`recall_at_5=1.0000`、`threshold_met=true`、`hits_checked=1300 unresolved=0 missing_source_hits=0`、`percent_resolved=100.0`、`negatives_passed=true`；与落盘结果 JSON `cmp` exit 0（sha256 `5a4185e7…` 一致） | `C1-C8-raw.log` L86–L114；`C1-C9-final.log` L40–L53 |
| `python3 scripts/build_index.py --out /tmp/qa_index_1.sqlite` / `--out /tmp/qa_index_2.sqlite` / 默认 `data/index.sqlite` | 0（三次） | 均 `chunks=18364 sources=103 index_digest=bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8`；三份 meta 一致（`schema_version=1.0`、`term_aliases` 22 组、`NQ→纳指`、`SSMT→SMT`） | `C1-C8-raw.log` L116–L139 |
| `PYTHONPATH=src python3 -m premise_distill.citations --cases evals/seed/citation_cases.json --manifest knowledge/source_manifest.json --corpus "$XINSHEN_CORPUS_DIR" --out /tmp/qa_cit.json` | 0 | 逐条 CC-01…CC-10 `match=true`；`cases=10 matched=10/10`；`--out` JSON `total=10 matched=10` | `C1-C8-raw.log` L141–L244；`C1-C9-final.log` L120–L137 |
| `python3 /tmp/qa_stats_iter4.py`（QA 独立统计/红线/基线一致性） | 0 | 终态：禁用键 0、>300 字符 0（最大 64）、种子查询原文 0/20 与 0/6、digest 三方一致、基线 72 行数字一致、案例卡 4 张 72 引 1585 字符、合计 6005→6033 | `C1-C8-raw.log` L245–L300；`C1-C9-final.log` L56–L111 |

## 5. 人工核对项记录

| 项 | 核对人 / 日期 | 方法 | 结论 | 证据 |
|---|---|---|---|---|
| REQ §5.1 代码块提取 | `qa-iter4` / 2026-12-29 | awk 提取 §5.1 首个 ```bash 块到 `/tmp/iter4_req_qa.sh`；核对 868 行、sha256 `874050ea…`、9 个 C1–C9 标记、`bash -n` | 一致，原样执行 | 计划 §2；`C1-C8-raw.log` L1–L11；`C1-C9-final.log` L1–L11 |
| AC1 交付物与待提交集合 | `qa-iter4` / 2026-12-29 | C1 机检 + `ls`/行数统计 | 10 交付物 + 4 案例卡齐备；`files=6`；首跑 `pending=143`、终态 `pending=147`，均 0 违规 | `C1-C8-raw.log` L13；`C1-C9-final.log` L13、L109–L110 |
| AC2/AC3 索引摘要一致性 | `qa-iter4` / 2026-12-29 | 独立按 §4.1 公式从 `chunks.jsonl` 重算；三次构建 + SQLite meta 对照 | `index_digest=bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8` 四方一致；`chunks=18364`、`sources=103` | `C1-C8-raw.log` L116–L139；`C1-C9-final.log` L69–L72 |
| AC3 结果 JSON 红线 | `qa-iter4` / 2026-12-29 | 递归键扫描、字符串长度、种子/负例查询原文子串扫描 | 禁用键 0；最大字符串 64 字符（`index_digest`），>300 字符 0；正例查询 0/20、负例查询 0/6 出现 | `C1-C9-final.log` L58–L62 |
| AC3/AC7 基线数字一致性 | `qa-iter4` / 2026-12-29 | 基线文档（终态 72 行）解析与结果 JSON 逐项对照 | `1.00`、`20/20`、digest 全文、`1300`、`18364`、`103`、`6`、`100.0`、`0.90`、`100%` 全部一致；无本机路径 | `C1-C9-final.log` L75–L82 |
| AC5 引用校验 185 既有引用 | `qa-iter4` / 2026-12-29 | C5 `CitationValidator` 循环 + 独立 CLI 复跑 | 规则库 148/148、术语表 37/37 全部 valid/ok；种子 10/10 匹配 | `C1-C8-raw.log` L17、L141–L244 |
| AC6 案例卡结构/覆盖/预算（终态） | `qa-iter4` / 2026-12-29 | C6 机检 + EXTRA-STATS 逐卡解析 | 4 卡 154/195/191/161 行；引用 15/21/20/16 = 72 条；quote 字符 362/519/391/313 = 1585；source_id 5 个；合计 6033 ≤12000 | `C1-C9-final.log` L18、L90–L96 |
| AC6 案例卡回源（终态） | `qa-iter4` / 2026-12-29 | C6 内 `CitationValidator` 回查 `$XINSHEN_CORPUS_DIR` | 72/72 valid/ok（100%） | `C1-C9-final.log` L18（无 ERR） |
| AC8 无 env / hostile env 口径 | `qa-iter4` / 2026-12-29 | `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`；`XINSHEN_CORPUS_DIR=/nonexistent` 三新测试 | 157 passed / 59 passed，exit 0（首跑与终态一致） | `C1-C8-raw.log` L29–L59；`C1-C9-final.log` L25–L38 |
| AC9 审校证据状态 | `qa-iter4` / 2026-12-29 | 首跑 C9 与 `ls docs/reviews/`；审校初审→修订→复审时间线；终态 C9 | 首跑 pending；终态 `AC9 PASS scanned=72 violations=0`；两份审校复审均 通过 / 驳回：0 | `C1-C8-raw.log` L21–L25；`C1-C9-final.log` L21–L22；§9 |

## 6. 失败项清单

- **终态 C1–C9：无失败项**（终态复跑 9/9 通过，均 `ACn PASS`、无 `ERR` 行、退出码 0）。
- **历史（已解除）**：
  1. **C9 首跑 pending**：唯一 FAIL 来自 QA 测试报告与两份审校报告尚未落盘（4 条证据 ERR，非构建缺陷）；公开交付物合规扫描 72 文件 0 违规、案例卡体系隔离 0 违规。QA 测试报告与 `C1-C8-raw.log` 落盘、两份审校复审落盘后终态复跑转为 `AC9 PASS`。
  2. **领域审校初审阻塞项（已由构建角色修订并由审校复审关闭，不属 QA 判定）**：初审（03:41:13）提出 B-1（`CASE-V05` `AF-2` 误用）、B-2（`CASE-V07` 5 分钟 FVG 方向事实错误）、B-3（`CASE-V07` `IFVG-5` 与执行不一致）3 条阻塞项、驳回：3；`build-cases-iter4` 于 03:41:53–03:42:01 修订 4 张案例卡（引用 70→72 条、quote 1,557→1,585 字符、合计 6,005→6,033），`build-retrieval-iter4` 于 03:41:26 更新基线文档（70→72 行）；领域审校复审（03:48:12）确认 B-1/B-2/B-3 全部关闭、4 卡通过、驳回：0；合规审校复审（03:46:26）确认 72/72 引用、1,585 字符、6,033 合计、72 行基线，通过、驳回：0。QA 终态复跑在修订后的产物上全部通过。
- 需构建修复项：**无**（终态）。
- 观察项（非失败，不影响判定）：
  1. **C9 脚本边界（重要，已如实披露）**：见 §9.1。C9 的 `驳回\s*[:：]\s*(\d+)` 取全文最后一个匹配、且逐卡检查用子串 `"通过" in ln`；若审校报告仍为初审「不通过」但正文含「最终『驳回：0』」等预告性措辞，会被机械判过。QA 在中间快照（03:41:42–03:42:45）观察到该现象，**未采信**；以领域审校复审（03:48:12，最终结论：通过、驳回：0）落盘后的终态复跑为准。建议需求/产品角色在后续 REQ 修订时收紧 C9 检查（如限定在「最终结论」节内取驳回计数、或排除「不通过」子串误匹配），本迭代不擅自改 REQ/脚本。
  2. Iteration 4 交付物当前为工作区未提交改动（HEAD 为 main `f61bf74`）；C1/C3/C9 的待提交集合与合规扫描按磁盘/`git ls-files` 执行，不依赖提交状态；提交后需按同一命令复跑。
  3. `pytest` 输出 1 条 warning，来自环境第三方 anyio 插件（`PytestRemovedIn10Warning`），非项目代码问题。
  4. C2 按 REQ §5.1 重建了本地 gitignored 的 `data/index.sqlite`；重建后 `index_digest` 与落盘结果 JSON 一致（`bdaa8bdc…`），未改动受控文件。
  5. 案例卡引用来源为 `XS-BOOK-09` + 4 支视频（`XS-V01`/`V05`/`V07`/`V35`）共 5 个 source_id，满足覆盖阈值（≥4）；案例卡体系归属与语义正确性由领域审校复核（复审通过：4 卡）。

## 7. 未覆盖项与限制说明

1. **审校与 Leader 终验未由 QA 代签**：领域审校 `domain-review-iter4`、引用/合规审校 `compliance-review-iter4` 与 Leader `team-lead` 的逐条终验属其他角色职责；本报告仅代表 QA 独立执行 REQ §5.1 的结果。C9 仅按脚本口径核对审校报告存在/行数/关键词/驳回=0/逐卡通过行，不代签其内容结论。
2. **提交后复扫**：执行时本迭代交付物未纳入 `git ls-files`；C1/C9 已按待提交集合（`--others`）核对（首跑 143、终态 147 路径）0 违规，提交后需按同一命令复跑确认。
3. **人工核对项**：黄金集与种子一致性、结果 JSON 与基线文档数字一致性、案例卡结构/覆盖/预算由 QA 独立核对；案例卡体系归属与引用语义的权威判定由领域审校复核，引用可解析与隐私/合规由合规审校复核。
4. **语料只读**：QA 未写入 `$XINSHEN_CORPUS_DIR`；全部命令只读（C2 仅写本地 gitignored `data/index.sqlite` 与 `/tmp` 临时目录；C5 临时 `--out` 在 `/tmp`）；如发现语料被写入，立即中止并上报 Leader（REQ §6）。
5. **环境路径**：测试计划/报告不含本机绝对路径；原始日志按实保留命令输出（含 `/tmp` 临时目录路径与 pytest 第三方插件路径），报告引用时仅取计数/哈希。
6. **QA 产物影响**：QA 在 `docs/testing/` 写入计划/报告/日志不在 C9 的扫描范围（`docs/testing/` 不在 `dels` 扫描目录；C9 另检查 QA 报告/raw 目录存在性、行数与关键词）；终态复跑在该等产物落盘后执行，确认结果一致。
7. **范围外**：未评价 Iteration 5–9 内容（工作流/Skill、教学问答、拒答、tag/Release 等）。

## 8. 总结论

- **QA 独立检查结论（终态复跑）：AC1–AC9 全部通过（9/9）。** 终态复跑整块 C1–C9 均 `PASS`、`EXIT=0`、无 `ERR` 行：`AC1 PASS files=6 pending=147`、`AC2 PASS chunks=18364 sources=103 digest=bdaa8bdc7eba`、`AC3 PASS hits=20/20 recall=1.0 unresolved=0 checked=1300`、`AC4 PASS negatives=6 kinds=['cross_system', 'missing_source', 'nonexistent_source', 'off_topic'] missing_cov=4`、`AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`、`AC6 PASS cards=4 citations=72 quote_chars=1585 combined=6033`、`AC7 PASS lines=72`、`AC8 PASS total_passed=157 orig_passed=98`、`AC9 PASS scanned=72 violations=0`。
- 阈值计数全部满足：10 交付物齐备；`chunks=18364`、`sources=103`、`index_digest` 四方一致（`bdaa8bdc…`）；`recall@5=1.0 ≥ 0.90`；`unresolved=0`、`missing_source_hits=0`、`percent_resolved=100.0`、`hits_checked=1300`；负例 `6 ≥ 5`、missing 覆盖 4 ≥ 2、`fabricated_source_count=0`、`forbidden_source_hit_cases=0`；引用校验 `seed 10/10`、`rules 148/148`、`terms 37/37`、`probes 16/16`；案例卡 `4 ∈ [3,5]`、引用 72 条 100% valid、quote 1585 ≤3000、合计 6033 ≤12000；基线 72 行；`total_passed=157 ≥ 119`、`orig_passed=98 ≥ 98`、新测试 16/32/11 ≥ 8/8/5、hostile env 59 passed；审校证据齐备（领域审校 104 行 复审 通过/驳回：0/通过：4；合规审校 153 行 通过/驳回：0）。
- 首跑记录：AC1–AC8 通过（8/8），AC9 pending（仅因证据文件尚未落盘）；案例卡修订与两份审校复审落盘后终态复跑转为 AC1–AC9 全部通过（9/9），见 §9。
- 无失败项、无需构建修复项（终态）；遗留事项：交付物提交后按同一命令复跑 C1/C9 追踪文件扫描；Leader 按 REQ v1.0 逐条终验并写入 `docs/iterations/ITER-20261229-04-retrieval-citations.md`；§9.1 的 C9 脚本边界现象供需求角色后续修订参考。

## 9. 审校后终态复跑

- **触发与时间线（2026-12-29，UTC+8）**：
  - 03:35:19–03:36:26 首跑 `bash /tmp/iter4_req_qa.sh`（`C1-C8-raw.log`）：AC1–AC8 PASS，AC9 FAIL（4 条证据 ERR）；
  - 03:38:57 合规审校初审落盘（139 行、29,240 字节；通过、驳回：0）；
  - 03:41:13 领域审校初审落盘（79 行；不通过；阻塞 B-1/B-2/B-3；驳回：3）；
  - 03:41:26 `docs/evals/retrieval-baseline.md` 更新（70→72 行、6,176 字节）；
  - 03:41:53–03:42:01 `build-cases-iter4` 修订 4 张案例卡（4 卡 / 72 条引用 / 1,585 字符 / 合计 6,033 字符）；
  - 03:41:42–03:42:45 中间快照复跑（未落盘为终态；见 §9.1）；
  - 03:46:26 合规审校复审更新（153 行、34,212 字节；通过、驳回：0；72/1,585/6,033/72 行）；
  - 03:48:12 领域审校复审更新（104 行、29,646 字节；最终结论：通过；通过：4；阻塞项：0；驳回：0）；
  - 03:49:01–03:50:01 终态复跑 `bash /tmp/iter4_req_qa.sh` → `C1-C9-final.log`（FULL-BLOCK + EXTRA 共 111 行、7,077 字节）；
  - 03:52:20 本测试报告终态更新后，按 REQ §5.1 的 C9 段原样提取做 `POSTWRITE-C9` sanity 复跑（`C1-C9-final.log` L113–L118）：`AC9 PASS scanned=72 violations=0`，`EXIT=0`；
  - 03:53:22 按 Leader 要求重跑关键独立验证中的 citations CLI（`C1-C9-final.log` L120–L137，`EXTRA-E3 (final)`）：CC-01…CC-10 全部 `match=true`、`cases=10 matched=10/10`、`EXIT=0`；`/tmp/qa_cit_final.json` `schema_version=1.0 total=10 matched=10`；此时日志 137 行、8,696 字节；
  - 03:54:52 测试报告完成 `EXTRA-E3 (final)` 证据引用更新（当时 252 行）后再次做 C9-only 复检（`C1-C9-final.log` L139–L144，`POSTWRITE-C9-2`）：`AC9 PASS scanned=72 violations=0`，`EXIT=0`；终态日志合计 144 行、9,133 字节。
- **环境与前置**：仓库根、分支 `iter/ITER-20261229-04-retrieval-citations`、HEAD `f61bf744038bd9ec1c9d3a003df82313c612b655`；Python 3.12.3、pytest 9.2.0；`$XINSHEN_CORPUS_DIR` 只读导出；REQ §5.1 块未变（868 行，sha256 `874050ea1fef9d2cb38d63c5f1a64378ec7cf596d312a58d3831625cfdfe44aa`）；终态复跑前各被测文件 mtime 稳定（案例卡 03:41:53–03:42:01、基线 03:41:26、合规审校 03:46:26、领域审校 03:48:12）。
- **FULL-BLOCK（`C1-C9-final.log` L11–L23，exit 0）**：`AC1 PASS files=6 pending=147`；`AC2 PASS chunks=18364 sources=103 digest=bdaa8bdc7eba`；`AC3 PASS hits=20/20 recall=1.0 unresolved=0 checked=1300`；`AC4 PASS negatives=6 kinds=['cross_system', 'missing_source', 'nonexistent_source', 'off_topic'] missing_cov=4`；`AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`；`AC6 PASS cards=4 citations=72 quote_chars=1585 combined=6033`；`AC7 PASS lines=72`；`AC8 PASS total_passed=157 orig_passed=98`；`AC9 PASS scanned=72 violations=0`；无 `ERR` 行。
- **独立补充（终态，`C1-C9-final.log` L25–L111）**：
  - `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → `157 passed, 1 warning in 8.38s`，exit 0（L25–L31）；
  - `XINSHEN_CORPUS_DIR=/nonexistent python3 -m pytest -q tests/test_citations.py tests/test_retrieval.py tests/test_cases_knowledge.py` → `59 passed, 1 warning in 4.06s`，exit 0（L33–L38）；
  - `python3 evals/run_retrieval_eval.py --out /tmp/qa_retrieval_final.json` → exit 0；与 `evals/results/retrieval-v0.json` `cmp` exit 0，sha256 均为 `5a4185e71d889814a26f69d88fba77b21c18212c3db75f88b0d37f0de12ff320`（L40–L53）；
  - `EXTRA-STATS`（L56–L111）：结果 JSON 禁用键 0、>300 字符 0（最大 64）、正/负例查询原文 0/20、0/6；digest 重算 `bdaa8bdc…` 与结果 JSON、`data/index.sqlite` meta 一致；基线 72 行、5 标题齐备、`baseline_numbers` 全 true、无本机路径；golden 20 正例 / 6 负例（missing_source 3 / nonexistent_source 1 / off_topic 1 / cross_system 1；missing 并集 `XS-L24`/`XS-S02`/`XS-S03`/`XS-V08`；nonexistent `XS-V99`）；案例卡逐卡 V01 154 行/15 引/362 字符、V05 195/21/519、V07 191/20/391、V35 161/16/313，合计 72 条 / 1,585 字符；规则 3,655 + 术语 793 + 案例 1,585 = 6,033；交付物行数（retrieval `index.py` 560、`features.py` 209、`citations.py` 670、`build_index.py` 102、`run_retrieval_eval.py` 409、`retrieval_golden.json` 242、`retrieval-v0.json` 961、基线 72、三个测试 753/720/620）。
- **写后 sanity（`POSTWRITE-C9`，`C1-C9-final.log` L113–L118，2026-12-29 03:52:20）**：在测试报告终态更新（当时 249 行）与两份审校复审报告落盘后，按 REQ §5.1 的 C9 段原样提取执行 → `AC9 PASS scanned=72 violations=0`、`EXIT=0`；QA 产物（计划/报告/两份原始日志）不在 C9 的 `dels` 扫描目录，结果与终态复跑一致。其后追加 `EXTRA-E3 (final)`（L120–L137）：citations CLI 10/10、`EXIT=0`；报告 252 行定稿后追加 `POSTWRITE-C9-2`（L139–L144，03:54:52）：`AC9 PASS scanned=72 violations=0`、`EXIT=0`。
- **审校文件核对（C9 口径）**：领域审校复审版 104 行（含「通过」、通过：4、最终「驳回：0」、逐卡 CASE-V01/V05/V07/V35 均含「通过」）；合规审校复审版 153 行（≥20、含「通过」、最终「驳回：0」）；QA 测试报告与 `C1-C8-raw.log` 均已落盘。QA 仅按 C9 机检口径核对文件存在/行数/关键词/驳回=0/逐卡通过行，不代签审校内容结论。
- **复测结论：AC1–AC9 全部通过（9/9）**；首跑 pending 的 AC9 已转为通过；全量数字与修订后的产物一致（案例卡 72 引 / 1,585 字符 / 6,033 合计；基线 72 行；检索结果 JSON 与索引摘要未变），无 `ERR` 行、无失败项。QA 仅写入 `docs/testing/`（测试报告本节与 `C1-C9-final.log`），未修改实现/知识资产/审校文件，未执行 Git 写操作，未写入语料。

### 9.1 中间快照与 C9 脚本边界说明（如实披露）

- 03:41:42–03:42:45 的一次中间复跑（输出未落盘为终态日志）在案例卡修订完成前后、领域审校复审落盘前执行，机械输出为 `AC9 PASS scanned=72 violations=0`；**但当时盘上的领域审校报告仍是初审版（79 行，最终结论：不通过，驳回：3）**，其 §8 说明句含「复审通过后本报告将更新为『通过』并写明最终『驳回：0』」。C9 脚本的 `re.findall(r"驳回\s*[:：]\s*(\d+)", dom)` 取全文最后一个匹配（命中该预告句的「驳回：0」），逐卡检查 `"通过" in ln` 又被「不通过」包含子串「通过」满足，故机械 PASS 与审校实质结论不符。
- QA 未采信该中间快照：等待 `domain-review-iter4` 复审（03:48:12；最终结论：通过；通过：4；驳回：0）落盘后重新完整执行，得到本次终态 `C1-C9-final.log`（`AC9 PASS`，`EXIT=0`）。终态域名审校报告已为复审版（`grep 驳回` 仅命中 L99「驳回：0」；逐卡 L20–L23、L95–L98 均为「通过」），AC9 ④ 的实质条件与机检条件同时满足。
- 建议：C9 检查脚本对审校「驳回」的判定宜限定在最终结论节或排除「不通过」子串（例如以 `驳回[：:]0` 且无「最终结论：不通过」/排除含「不通过」行判定）；因本迭代冻结 REQ v1.0 且 QA 不得改 AC/脚本，此处仅作观察项提交 Leader/需求角色后续修订参考，不改变本迭代终态结论。
