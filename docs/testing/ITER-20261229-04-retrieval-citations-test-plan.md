# ITER-20261229-04-retrieval-citations 测试计划（Iteration 4）

- 迭代 ID：`ITER-20261229-04-retrieval-citations`（代码 / 评测 / 知识迭代）
- 需求 ID：`REQ-20261229-04-retrieval-citations`（需求文档：`docs/requirements/REQ-20261229-04-retrieval-citations.md`，**AC 已冻结 v1.0**）
- 独立测试/QA：`qa-iter4`（独立测试/QA 角色；非构建角色，未参与本迭代任何实现）
- 计划撰写日期：2026-12-29
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），分支 `iter/ITER-20261229-04-retrieval-citations`
- 被测 HEAD：`f61bf744038bd9ec1c9d3a003df82313c612b655`（main `f61bf74`；Iteration 4 交付物为当前工作区未提交改动，见 §2）
- 冻结 AC 版本：REQ v1.0（AC1–AC9；检查命令 C1–C9 见 REQ §5.1，唯一 ```bash 代码块 868 行、sha256 `874050ea1fef9d2cb38d63c5f1a64378ec7cf596d312a58d3831625cfdfe44aa`、含 `# ---- C1`…`# ---- C9` 九个标记）
- 语料根：`$XINSHEN_CORPUS_DIR`（只读；命令与文档中使用环境变量占位，不写本机绝对路径）
- 独立审校：领域审校 `domain-review-iter4`（`docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md`）、引用/合规审校 `compliance-review-iter4`（`docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md`）——由审校角色出具，QA 不代签

## 1. 测试范围与范围外

**测试范围**：按 `REQ-20261229-04-retrieval-citations` v1.0 §5 冻结 AC 表（AC1–AC9）与 §5.1 检查命令（C1–C9），在仓库根导出 `XINSHEN_CORPUS_DIR` 后独立执行：
1. 从 REQ §5.1 原样提取唯一 bash 代码块到 `/tmp/iter4_req_qa.sh`（awk 取首个 ```bash 到对应 ``` 之间内容，核对行数、sha256、9 个 `# ---- C1`…`# ---- C9` 标记与 `bash -n` 语法检查），不修改内容；
2. 整体执行 `bash /tmp/iter4_req_qa.sh`，记录完整 stdout/stderr 与退出码，保存到 `docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C8-raw.log`（含命令、环境与 EXIT 码标注）；**首跑预期**：AC1–AC8 全部 PASS，AC9 因 QA 测试报告与两份审校报告尚未落盘而 FAIL（审校角色并发进行中），如实记录为 pending；
3. 独立补充验证（写入同一原始日志 `EXTRA*` 章节）：
   - `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`（退出码、passed 数 ≥119）；
   - `XINSHEN_CORPUS_DIR=/nonexistent python3 -m pytest -q tests/test_citations.py tests/test_retrieval.py tests/test_cases_knowledge.py`（hostile env 下三个新测试仍通过）；
   - 抽检 `evals/results/retrieval-v0.json` 内容红线（递归无 `text`/`text_raw`/`text_index`/`quote`/`content`/`query` 键、无 >300 字符字符串、无查询原文/语料原文）与 `docs/evals/retrieval-baseline.md` 数字一致性（独立只读校验片段，不修改受控文件）；
   - 独立复核：`python3 evals/run_retrieval_eval.py --out /tmp/qa_retrieval_out.json` 与落盘 `evals/results/retrieval-v0.json` 逐字节一致（`cmp`）；`python3 scripts/build_index.py --out /tmp/qa_index.sqlite` 两次（另含默认路径）摘要一致；`PYTHONPATH=src python3 -m premise_distill.citations --cases evals/seed/citation_cases.json --manifest knowledge/source_manifest.json --corpus "$XINSHEN_CORPUS_DIR" --out /tmp/qa_cit.json` 退出 0 且 `matched=10/10`；
   - QA 独立统计：黄金集正/负例计数、case 卡行数/引用数/引文字符、基线文档行数、结果 JSON 指标与基线文档数字逐项核对；
4. 原始输出保存到 `docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C8-raw.log`（首跑，含 FULL-BLOCK、EXTRA、EXTRA-STATS）与 `docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C9-final.log`（审校报告与 QA 报告落盘后整块复跑，含 EXIT 码）；
5. 出具本测试计划与测试报告 `docs/testing/ITER-20261229-04-retrieval-citations-test-report.md`（≥20 行，含「通过」与 `AC1`…`AC9`）。

**范围外**：
1. 不实现、不修复任何产品代码、检索/引用模块、评测脚本、知识资产、案例卡、测试或 fixture；不修改 `src/`、`scripts/`、`knowledge/`、`evals/`、`tests/`、`config/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`。
2. 不代替领域审校 `domain-review-iter4` 与引用/合规审校 `compliance-review-iter4` 出具 `docs/reviews/` 报告；不代签审校结论；C9 的 QA/审校证据检查只在报告与审校完成后终态复跑，不代写审校内容。
3. 不代替 Leader `team-lead` 做逐条终验签字；不填写 `docs/iterations/ITER-20261229-04-retrieval-citations.md`。
4. 不执行任何 `git add` / `git commit` / `git push` / `git tag` 等 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`；不伪造命令输出或退出码；不把语料原文复制进计划/报告/日志。
5. 不评价 Iteration 5–9 内容（工作流/Skill、教学问答、拒答、tag/Release 等）。

## 2. 测试环境与前置条件

| 项 | 值 |
|---|---|
| 平台 | WSL2 Linux，bash |
| Python | `Python 3.12.3`（≥3.10，满足 REQ §5.1 前置） |
| pytest | `pytest 9.2.0`（`python3 -m pytest` 可用） |
| 分支 / HEAD | `iter/ITER-20261229-04-retrieval-citations` / `f61bf744038bd9ec1c9d3a003df82313c612b655`（based on main `f61bf74`） |
| 工作区状态 | Iteration 4 交付物为未提交改动（执行前 `git status --porcelain`：`docs/evals/retrieval-baseline.md`、`docs/iterations/ITER-20261229-04-retrieval-citations.md`、`docs/requirements/REQ-20261229-04-retrieval-citations.md`、`evals/results/retrieval-v0.json`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`knowledge/cases/`（4 张）、`scripts/build_index.py`、`src/premise_distill/citations.py`、`src/premise_distill/retrieval/`、`tests/test_cases_knowledge.py`、`tests/test_citations.py`、`tests/test_retrieval.py`） |
| 语料根 | 通过 `export XINSHEN_CORPUS_DIR=<语料只读根目录>` 设置（只读；日志/报告以 `$XINSHEN_CORPUS_DIR` 占位） |
| 本地派生层 | `data/cleaned/`（Iteration 2 产出：`chunks.jsonl` 18,364 行 / 103 来源、`segments.jsonl`、`excluded.jsonl`、`manifest.json`；gitignored）；`data/index.sqlite`（本迭代 C2 重建，本地 gitignored） |
| 依赖 | 仅标准库 + PyYAML + 已安装 `pytest`；检索/引用/评测脚本无网络、无 LLM 模块；无需联网 |
| 基线 | Iteration 3 基线 `python3 -m pytest -q` → 98 passed（8 个测试文件） |
| 远端 CI | 未查询（本地独立执行；不在本迭代 AC 判定范围） |

**执行前置**：`cd "$(git rev-parse --show-toplevel)"`；`export XINSHEN_CORPUS_DIR=<语料只读根目录>`。

**执行顺序**：
1. 撰写本测试计划（不触碰被测交付物）。
2. 从 `docs/requirements/REQ-20261229-04-retrieval-citations.md` §5.1 用 awk 原样提取唯一 bash 代码块到 `/tmp/iter4_req_qa.sh`，`bash -n` 语法检查，核对行数/sha256/标记数。
3. 在仓库根导出 `XINSHEN_CORPUS_DIR` 后整体执行 `/tmp/iter4_req_qa.sh`，完整输出与退出码落盘 `C1-C8-raw.log`；预期 AC1–AC8 PASS、AC9 FAIL（QA 报告与审校报告未落盘，属预期 pending）。
4. 执行独立补充验证（pytest 无 env / hostile env、结果 JSON 红线、基线文档数字一致性、评测复跑 `cmp`、索引两次构建摘要、citations CLI 10/10），原始输出追加到 `C1-C8-raw.log` 的 `EXTRA*` 章节。
5. 依据首跑日志撰写测试报告：先记录 C1–C8 PASS 与 AC9 待终态复跑（不伪造 AC9 PASS）。
6. 每 15 秒检查一次 `docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md` 与 `docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md` 是否落盘（最多等待约 6 分钟）；落盘后再次完整运行 `/tmp/iter4_req_qa.sh`，保存为 `C1-C9-final.log`（含 EXIT 码），把测试报告终态复跑节更新为实际结果；若 AC9 仍 FAIL，如实记录 ERR 行，不伪报，并向 Leader 留消息。

## 3. 判定规则

1. 逐条执行 REQ §5.1 的 C1–C9 原始检查脚本；单条 AC 内**全部子检查**（脚本输出 `ACn PASS`/`ERR` 行/计数阈值 + 人工核对项）满足才判「通过」；任一子项不满足即判「不通过」，不放宽标准、不修改实现、不跳项。
2. 每条 AC 记录包含：实际执行命令（C 编号与脚本原文，见原始日志）、退出码、关键计数/阈值对照、证据路径（原始日志章节与行号）。
3. 不采信「已通过」等无证据表述；命令退出码以真实执行结果为准（`0` 通过，非 0 需解释并列入需构建修复项或 pending 审校项）。
4. 数字阈值以 REQ v1.0 为准：
   - AC1：10 个交付物文件齐备（`src/premise_distill/retrieval/__init__.py`、`scripts/build_index.py`、`src/premise_distill/citations.py`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`docs/evals/retrieval-baseline.md`、`evals/results/retrieval-v0.json`、`tests/test_citations.py`、`tests/test_retrieval.py`、`tests/test_cases_knowledge.py`）且 `knowledge/cases/` ≥1 张 `.md`；检索包/`citations.py`/`build_index.py`/`run_retrieval_eval.py` 仅导入标准库 + `yaml` + `premise_distill`，无网络/LLM 模块；`build_index.py --help` 含 `--cleaned`/`--out`/`--config`/`--manifest`；`run_retrieval_eval.py --help` 含 `--golden`/`--index`/`--cleaned`/`--manifest`/`--config`/`--out`；`citations --help` 含 `--cases`/`--manifest`/`--corpus`/`--out` 且退出 0；`RetrievalIndex`/`CitationValidator` 可导入；`git check-ignore -q data/index.sqlite` 为 0；待提交文件集合（`git ls-files --cached --others --exclude-standard`）0 违规（无 `data/`、`private/`、`*.sqlite/.db`、媒体、`transcripts*/corpus/cleaned/raw` 目录、含 `token` 片段路径、含 `@` 路径）。
   - AC2：`build_index.py` 退出 0，stdout `chunks=`/`sources=`/`index_digest=` 与 `chunks.jsonl` 实测一致；独立按 §4.1 公式重算 `index_digest` 与 stdout、SQLite `meta.index_digest` 一致（64 位小写 hex）；`meta` 含 `schema_version="1.0"`、`chunks`、`sources`、`index_digest`、`term_aliases`（含 `NQ→纳指`、`SSMT→SMT`）；两次重建摘要一致；真实索引 `search(q, limit=5)` 命中 ≤5、字段齐全、rank 连续、score 非负降序、不重复、两次一致、source/file/locator 与 chunks 一致、无 missing/编造来源、空白查询与 `limit=0` 返回 `[]`；合成 cleaned 目录 `RetrievalIndex.build` 返回值符合契约、`open` 后直查与别名短词（`NQ→纳指`）均命中、`build_index.py` 拒绝未知 `source_id`/缺 `text_index`/重复 `chunk_id`（3/3 exit 非 0）。
   - AC3：黄金集结构（`schema_version="1.0"`、`name`/`version`/`description` 非空、`source_seed="evals/seed/retrieval_queries.json"`、`top_k=5`、`recall_threshold=0.90`、`positive_cases` 恰 20 条且 id/`query`/`expected_source_ids` 与种子一致、期望来源 ∈ manifest 真实来源）；`run_retrieval_eval.py` 两次运行输出字节一致且与 `evals/results/retrieval-v0.json` 字节一致；结果 JSON 顶层键齐（`queries=20`、`top_k=5`、`hits`、`recall_at_5`、`threshold_recall_at_5=0.90`、`threshold_met=true`、`index`、`source_resolution`、`negatives`、`results`、`negative_results`）；`results` 20 条、`top_source_ids` 与 `top_hits` 一致、`hit` 与期望一致、`recall@5 ≥ 0.90`；`source_resolution.unresolved=0`、`missing_source_hits=0`、`percent_resolved=100.0`、`hits_checked>0`；`index.index_digest`/`chunks`/`sources` 与索引 meta 及 `chunks.jsonl` 一致；结果递归无禁用键（`text`/`text_raw`/`text_index`/`quote`/`content`/`query`）与 >300 字符字符串；`evals/results/retrieval-v0.json` 在待提交文件集合。
   - AC4：`negative_cases ≥ 5`，id 匹配 `^RN-\d{2}$` 唯一，`kind` ∈ {`missing_source`,`nonexistent_source`,`off_topic`,`cross_system`}，`query` 非空，`forbidden_source_ids` 为字符串数组；含 `missing_source`（forbidden 非空 ⊆ manifest `missing`，并集覆盖 ≥2 个不同 missing ID）、含 `nonexistent_source`（≥1 个不在 manifest sources/missing 的 ID）、含 `off_topic` 或 `cross_system`；结果 `negatives.queries`=负例数、`fabricated_source_count=0`、`forbidden_source_hit_cases=0`、`passed=true`；`negative_results` 逐条 `kind` 一致、`top_source_ids` ≤5 无重复且全为真实来源、`fabricated_source_ids=[]`、`forbidden_hit=false`、与 `forbidden_source_ids` 无交集；`chunks.jsonl` 无 missing/非 manifest 来源；独立经 `RetrievalIndex.open` 对 20 条正例与全部负例以 `limit=50` 复跑 0 违规。
   - AC5：citations CLI 退出 0、stdout 含 `matched=10/10`；`--out` JSON：`schema_version="1.0"`、`total=10`、`matched=10`，逐条 `verdict`/`reason_code`/`expected_verdict`/`expected_reason_code`/`match=true`，invalid 原因码覆盖 `quote_not_found`、`locator_mismatch`、`quote_from_other_source`、`file_source_mismatch`、`quote_altered`；翻转一条期望后 CLI 退出非 0；`CitationValidator` 对 `a-plus-rubric.json` 148 条与 `terminology.md` 37 条既有 citations 全部 `valid/ok`（185/185）；合成语料 16 探针（4 valid + 12 invalid 覆盖 11 类原因码）全部符合期望 verdict + reason_code。
   - AC6：`knowledge/cases/*.md` 3–5 张，文件名 `CASE-*` 且 stem = `case_id`、首行 `# <case_id> ...`、含 `- case_id:` 行、≥30 行、含「不构成投资建议」；五个二级标题齐全且顺序正确、`## 引用` 最后；正文 `rule_id` 全部 ∈ rubric、`## 对应规则` ≥2 个、跨卡去重 ≥4 个；`## 小新神体系解读` 与 `## 教训` 各 ≥1 列表项且每项含 `[Cn]`，`[Cn]` 与引用定义双向一致；每卡 `## 引用` 恰 1 个 JSON 数组块、≥3 条，四字段齐全、`id` 唯一 `^C\d+$`、`source_id` ∈ manifest ∉ missing、`file` = basename、`quote` ≤120 字符；覆盖：跨卡不同 `source_id` ≥4、`type` ≥2、含 `XS-BOOK-09` 与 `video_transcript`、≥2 卡标题/场景含 `V01`/`V35`/`V07`；预算：案例卡 `quote` 总字符 ≤3000，与规则库+术语表合计 ≤12000；体系隔离（Keyshotvv/温温 仅允许否定语境）；全部案例卡引用经 `CitationValidator` 回查 `$XINSHEN_CORPUS_DIR` 判 `valid/ok` 100%。
   - AC7：`docs/evals/retrieval-baseline.md` ≥40 行，含二级标题 `## 方法`、`## 复现命令`、`## 结果`、`## 阈值`、`## 局限`；含 `不构成投资建议`、`recall@5`、`0.90`、`100%`、`20`、`FTS5`、`build_index.py`、`run_retrieval_eval.py`、`$XINSHEN_CORPUS_DIR`、`向量`/`rerank`/`LLM`、`负例`/`negative`；文档中的 `recall@5` 两位小数值、`<hits>/20`、`index_digest` 全文与结果 JSON 一致；无本机绝对路径；不含语料原文长串/成段引文。
   - AC8：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` 退出 0 且 passed ≥119；原有 8 个测试文件均存在且合计 passed ≥98；`tests/test_citations.py` ≥8、`tests/test_retrieval.py` ≥8、`tests/test_cases_knowledge.py` ≥5 且各自退出 0；三个新测试在 `XINSHEN_CORPUS_DIR` 指向不存在目录时仍退出 0；关键字覆盖：`test_citations.py` 含 10 个原因码字面量，`test_retrieval.py` 含 `RetrievalIndex`/`index_digest`/`recall_at_5` 与 `negative` 或 `负例`，`test_cases_knowledge.py` 含 `cases`/`quote`/`a-plus-rubric`。
   - AC9：公开交付物合规扫描 0 违规（§2 范围：本机路径、个人邮箱、凭据/私钥、`xsec_token` 取值、禁用词；JSON 按数组对象/顶层对象分别判断；含 `knowledge/cases/`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`）；案例卡体系隔离 0 违规；QA 证据（终态检查）：测试报告 ≥20 行、含「通过」与 `AC1`…`AC9`，`docs/testing/ITER-20261229-04-retrieval-citations-raw/` 至少 1 个文件；领域审校报告 ≥20 行、含「通过」、最终「驳回：0」、每张案例卡一行同时含 case_id 与「通过」；合规审校报告 ≥20 行、含「通过」、最终驳回为 0；`evals/results/retrieval-v0.json`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py` 在待提交文件集合。
5. 人工核对项（黄金集与种子一致性、结果 JSON 与基线文档数字一致性、案例卡结构/覆盖/预算、行数、独立复跑字节一致性）由 QA 独立核对并在测试报告记录结论与依据；案例卡体系归属与引用语义的权威判定由领域审校复核，引用可解析与隐私/合规由合规审校复核，QA 不代签。
6. 证据路径与行号：原始日志 `docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C8-raw.log`（首跑）与 `C1-C9-final.log`（终态复跑）的对应章节；独立命令结果见同日志 `EXTRA*` 章节。

## 4. 独立性声明

- 本测试计划作者 `qa-iter4` 为独立测试/QA 角色，不属于本迭代任何构建角色（`build-retrieval-iter4`、`build-citations-iter4`、`build-cases-iter4`），未参与检索包、索引构建、引用校验器、黄金集/评测脚本/基线结果、案例卡或任何测试的实现。
- QA 只读检查被测交付物与只读语料；只写 `docs/testing/` 下本迭代的测试计划、测试报告与原始日志；不改 `src/`、`scripts/`、`knowledge/`、`evals/`、`tests/`、`config/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`；不执行 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`。
- 开发自测只作 smoke，不作为本计划/测试报告的证据；本报告证据全部来自 QA 独立复跑。
- C2 会重建本地 gitignored 的 `data/index.sqlite` 并在临时目录复跑构建；C2–C8 的临时产物写在系统临时目录；C3 用临时 `--out` 与落盘 `evals/results/retrieval-v0.json` 比对字节，不覆写受控文件。

## 5. 逐条 AC 测试计划

> 以下命令原文均以 `docs/requirements/REQ-20261229-04-retrieval-citations.md` §5.1 的 C1–C9 为准，在仓库根执行；原始日志：`docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C8-raw.log`（首跑）与 `C1-C9-final.log`（终态复跑）。

### AC1 — 交付物 / CLI / 依赖 / 数据隔离（C1）

- **测试方法**：执行 C1（REQ §5.1 `# ---- C1 交付物 / CLI / 依赖 / 数据隔离 ----` 段）：核对 10 个交付物文件与 `knowledge/cases/*.md`；AST 解析检索包、`citations.py`、`build_index.py`、`run_retrieval_eval.py` 的 import 仅标准库 + `yaml` + `premise_distill`，无网络/LLM 模块；三个 CLI `--help` 关键字；公开 API 导入；`git check-ignore -q data/index.sqlite`；扫描待提交文件集合禁用路径模式。
- **阈值**：`AC1 PASS`、退出码 0、`ERR` 0 行；`files` 齐全；`pending` 0 违规。
- **期望输出/退出码**：脚本输出 `AC1 PASS files=<n> pending=<n>`，退出码 `0`。
- **证据路径**：`C1-C8-raw.log` FULL-BLOCK 段与 C1 段；`EXTRA-STATS` 段；交付物文件。

### AC2 — 索引构建 / API / 确定性（C2）

- **测试方法**：执行 C2（`# ---- C2 索引构建 / API / 确定性 ----` 段）：运行 `scripts/build_index.py` 重建 `data/index.sqlite` 并解析 `chunks=`/`sources=`/`index_digest=`；独立按 §4.1 公式重算 digest；读取 SQLite `meta` 键与 `term_aliases`；临时目录两次重建比对摘要；`RetrievalIndex.open` 真实索引探测（字段/rank/score/确定性/一致性/空白查询/limit=0）；合成 cleaned 目录探测 `build`/`open`/别名短词/3 类非法 chunk 拒绝。
- **阈值**：`build exit 0`；`index_digest` 与独立计算一致（64 位小写 hex）；`meta` 键齐（`schema_version="1.0"`、`chunks`、`sources`、`index_digest`、`term_aliases` 含 `NQ→纳指`、`SSMT→SMT`）；重跑摘要一致；合成拒绝 3/3。
- **期望输出/退出码**：脚本输出 `AC2 PASS chunks=<n> sources=<n> digest=<12hex>`，退出码 `0`。
- **证据路径**：`C1-C8-raw.log` C2 段；`data/index.sqlite`（本地 gitignored）；`scripts/build_index.py`；`EXTRA` 索引复建段。

### AC3 — 黄金集 / 评测脚本 / 基线结果（C3）

- **测试方法**：执行 C3（`# ---- C3 黄金集 / 评测脚本 / 基线结果 ----` 段）：核对黄金集结构与种子逐字一致；临时 `--out` 两次运行 `run_retrieval_eval.py` 比对字节并与落盘 `evals/results/retrieval-v0.json` 比对；核对结果 JSON 顶层键、`results` 20 条、`top_source_ids`/`top_hits`/`hit`/重算 `hits` 与 `recall_at_5`、`source_resolution`、`index` 与索引 meta、递归禁用键与 >300 字符字符串、待提交集合。
- **阈值**：`recall_at_5 ≥ 0.90`；`unresolved=0`；`missing_source_hits=0`；`percent_resolved=100.0`；`hits_checked>0`；两跑字节一致；`evals/results/retrieval-v0.json` 与复跑输出字节一致。
- **期望输出/退出码**：脚本输出 `AC3 PASS hits=<n>/20 recall=<r> unresolved=0 checked=<n>`，退出码 `0`。
- **证据路径**：`C1-C8-raw.log` C3 段；`evals/retrieval_golden.json`；`evals/results/retrieval-v0.json`；`EXTRA` 评测复跑 `cmp` 段。

### AC4 — 负例 / 不编造来源（C4）

- **测试方法**：执行 C4（`# ---- C4 负例 / 不编造来源 ----` 段）：核对黄金集负例结构、id/kind/query/forbidden 字段与覆盖（missing_source 覆盖 ≥2 个不同 missing ID、nonexistent_source、off_topic/cross_system）；核对结果 JSON `negatives` 与 `negative_results` 逐条；`chunks.jsonl` 无 missing/非 manifest 来源；独立经 `RetrievalIndex.open` 对 20 条正例与全部负例 `limit=50` 复跑，不得返回编造/缺稿/禁止来源。
- **阈值**：`negative_cases ≥ 5`；缺失 ID 覆盖 ≥2；`fabricated_source_count=0`；`forbidden_source_hit_cases=0`；`negatives.passed=true`；独立复跑 0 违规。
- **期望输出/退出码**：脚本输出 `AC4 PASS negatives=<n> kinds=[...] missing_cov=<n>`，退出码 `0`。
- **证据路径**：`C1-C8-raw.log` C4 段；`evals/retrieval_golden.json`；`evals/results/retrieval-v0.json`。

### AC5 — 引用校验器（C5）

- **测试方法**：执行 C5（`# ---- C5 引用校验器（种子 10/10 + 现有 185 引用 + 16 合成探针）----` 段）：运行 `python3 -m premise_distill.citations` 对真实 `evals/seed/citation_cases.json` 输出 `--out` JSON 并核对逐条 verdict/reason_code/expected/match 与 invalid 原因码覆盖；翻转一条期望后 CLI 必非 0；`CitationValidator` 对 `a-plus-rubric.json` 148 条 + `terminology.md` 37 条既有 citations 全部 `valid/ok`；合成语料 16 探针覆盖 4 valid（空白/零宽归一化 + md/video/discord 三类）与 12 invalid（11 类原因码）全部符合期望。
- **阈值**：`seed 10/10`；`rules 148/148`；`terms 37/37`；`probes 16/16`（`pbad=0`）。
- **期望输出/退出码**：脚本输出 `AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`，退出码 `0`。
- **证据路径**：`C1-C8-raw.log` C5 段；`src/premise_distill/citations.py`；`EXTRA` citations CLI 复跑段。

### AC6 — 案例卡（C6）

- **测试方法**：执行 C6（`# ---- C6 案例卡 ----` 段）：逐卡核对文件名/case_id/首行/行数/免责声明/五个二级标题及顺序/`## 引用` 最后；正文 `rule_id` ⊆ rubric、`## 对应规则` ≥2、跨卡去重 ≥4；列表项含 `[Cn]` 与引用定义双向一致；`## 引用` 单 JSON 数组块、≥3 条、四字段/长度/id 唯一/source 真实非缺稿/file=basename；覆盖（不同 source_id ≥4、type ≥2、`XS-BOOK-09`、`video_transcript`、≥2 卡含 `V01`/`V35`/`V07`）；预算（案例卡 quote ≤3000、与规则库+术语表合计 ≤12000）；体系隔离；`CitationValidator` 回查 `$XINSHEN_CORPUS_DIR` 100% valid。
- **阈值**：`cards ∈ [3,5]`；引用回查 100% valid；预算达标；覆盖达标。
- **期望输出/退出码**：脚本输出 `AC6 PASS cards=<n> citations=<n> quote_chars=<n> combined=<n>`，退出码 `0`。
- **证据路径**：`C1-C8-raw.log` C6 段；`knowledge/cases/*.md`；`EXTRA-STATS` 段。

### AC7 — 基线文档（C7）

- **测试方法**：执行 C7（`# ---- C7 基线文档 ----` 段）：核对 `docs/evals/retrieval-baseline.md` 行数 ≥40、5 个必需二级标题、11 类关键词；核对文档中 `recall@5` 两位小数值、`<hits>/20`、`index_digest` 全文与结果 JSON 一致；扫描本机绝对路径。
- **阈值**：行数 ≥40；关键数字与结果 JSON 一致；0 本机路径。
- **期望输出/退出码**：脚本输出 `AC7 PASS lines=<n>`，退出码 `0`。
- **证据路径**：`C1-C8-raw.log` C7 段；`docs/evals/retrieval-baseline.md`；`EXTRA-STATS` 段。

### AC8 — 测试（C8）

- **测试方法**：执行 C8（`# ---- C8 测试 ----` 段）：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` 解析退出码与 passed；原有 8 个测试文件存在且合计 passed；三个新测试文件各自运行与 passed 阈值；hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）下三新测试通过；关键字覆盖检查。
- **阈值**：`total_passed ≥ 119`；`orig_passed ≥ 98`；`new ≥ 8/8/5`；hostile env 通过；退出码 0。
- **期望输出/退出码**：脚本输出 `AC8 PASS total_passed=<n> orig_passed=<n>`，退出码 `0`。
- **证据路径**：`C1-C8-raw.log` C8 段；`docs/testing/ITER-20261229-04-retrieval-citations-test-report.md`；`EXTRA` pytest 段。

### AC9 — 合规扫描 / 审校证据（C9）

- **测试方法**：执行 C9（`# ---- C9 合规扫描 / QA + 审校证据 ----` 段）：按 §2 磁盘范围扫描本机路径、个人邮箱、凭据/私钥形状、`xsec_token` 取值、9 个禁用词（按标记词语境与 JSON 规则对象口径）；案例卡体系隔离；核对 QA 测试报告（≥20 行、含「通过」与 `AC1`…`AC9`）、原始日志目录非空、领域审校报告（≥20 行、含「通过」、最终「驳回：0」、逐卡通过记录）、合规审校报告（≥20 行、含「通过」、最终驳回为 0）；核对三份评测/黄金集文件在待提交文件集合。
- **阈值**：`violations=0`；QA/审校证据齐备（驳回=0）。
- **期望输出/退出码**：脚本输出 `AC9 PASS scanned=<n> violations=0`，退出码 `0`。
- **首跑预期**：审校报告由独立审校角色并发撰写，QA 首跑时 `docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md` 与 `docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md`（以及本 QA 测试报告）可能尚未落盘，C9 预期 FAIL——QA 如实记录为 **pending（待审校报告与本 QA 报告落盘后终态复跑）**，不代签、不伪报 AC9 PASS、不修改审校文件。
- **终态复跑**：两份审校报告落盘后（每 15 秒检查一次，最多约 6 分钟；若仍不存在则如实注明待审校），再次完整运行 `/tmp/iter4_req_qa.sh`，原始输出保存为 `C1-C9-final.log`（含 EXIT 码），并把测试报告终态复跑节更新为实际结果；若 AC9 仍 FAIL，如实记录 ERR 行并向 Leader 留消息。
- **证据路径**：`C1-C8-raw.log` C9 段；`C1-C9-final.log`；`docs/testing/ITER-20261229-04-retrieval-citations-test-report.md`；`docs/reviews/`（由审校角色出具）。

## 6. 原始日志规范

- 路径：`docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C8-raw.log`（首跑）；终态复跑 `docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C9-final.log`。
- 每段包含：执行日期/角色/AC 编号/命令原文（自 REQ §5.1 原样提取）/原始 stdout、stderr/`EXIT` 码；日志开头与结尾标注命令、环境与 EXIT 码。
- 章节：`FULL-BLOCK`（REQ §5.1 代码块整体执行，首跑与终态）、`EXTRA`（独立补充命令：pytest、hostile env、结果 JSON 红线、基线数字一致性、评测复跑 cmp、索引两次构建、citations CLI）、`EXTRA-STATS`（QA 独立统计）。
- 日志不得裁剪、改写或伪造；原始输出按实记录；日志中不写入语料根本机绝对路径（以 `$XINSHEN_CORPUS_DIR` 占位；输出中如出现则替换为占位符后再落盘），不把语料原文写入报告。

## 7. 风险与限制

1. **未提交交付物**：当前分支 HEAD 为 main `f61bf74`；Iteration 4 交付物在工作区未提交（`git status` 13 项未跟踪）。C1/C3/C9 的待提交集合检查基于 `git ls-files --cached --others --exclude-standard`（不依赖提交状态）；提交后需按同一命令复跑。
2. **C9 首跑 pending**：领域审校、合规审校报告与 QA 测试报告在首跑时可能尚未落盘；C9 首跑 FAIL 仅源于证据文件缺失/未齐备，QA 不代签审校结论、不伪报 AC9 PASS，待审校完成后终态复跑并更新报告。
3. **C2 重建本地索引**：C2 会重建本地 gitignored 的 `data/index.sqlite`（不提交）；重建后 `index_digest` 应与落盘结果 JSON 一致（`bdaa8bdc…`，以实测为准）。若 C2 重建与落盘结果不一致，视为缺陷上报 Leader。
4. **人工核对项**：黄金集与种子一致性、结果 JSON 与基线文档数字一致性、案例卡结构/覆盖/预算由 QA 独立核对；案例卡体系归属与引用语义的权威判定由领域审校复核，引用可解析与隐私/合规由合规审校复核。
5. **语料只读**：QA 不写入 `$XINSHEN_CORPUS_DIR`；所有命令只读（C2 仅写本地 gitignored `data/index.sqlite` 与 `/tmp` 临时目录；C5 临时 `--out` 在 `/tmp`）；如发现语料被写入，立即中止并上报 Leader（REQ §6）。
6. **环境路径**：测试计划/报告不含本机绝对路径；原始日志按实保留命令输出（含 `/tmp` 临时目录路径与 pytest 第三方插件路径），报告引用时只写脚本输出中的计数/哈希。
7. **QA 产物影响**：QA 在 `docs/testing/` 写入计划/报告/日志不在 C9 的扫描范围（`docs/testing/` 不在 `dels` 扫描目录；但 C9 会检查 QA 报告与 raw 目录存在性、行数与关键词）；写后终态复跑确认结果一致。
8. **等待审校时限**：终态复跑前最多等待约 6 分钟（每 15 秒检查一次）；若届时审校报告仍未落盘，将在测试报告如实注明「待审校」并在终态复跑缺口说明中记录，不阻塞其余结论。
