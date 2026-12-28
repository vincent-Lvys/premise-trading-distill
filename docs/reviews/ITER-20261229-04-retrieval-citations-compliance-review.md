# ITER-20261229-04-retrieval-citations 引用/合规独立审校报告（Iteration 4：本地检索 + 引用校验 + 最小案例卡）

- 日期：2026-12-29（初审）；复审：2026-12-29（修订后复核，见 §5）
- 审校角色：`compliance-review-iter4`（引用/合规审校；独立于构建与 QA，未参与本迭代任何实现，未参与 QA 执行）
- 迭代 / 分支：`ITER-20261229-04-retrieval-citations`（分支 `iter/ITER-20261229-04-retrieval-citations`）
- 冻结依据：`docs/requirements/REQ-20261229-04-retrieval-citations.md` v1.0（§2 硬约束、§4.1–§4.8、§5 AC1–AC9、§5.1 C1–C9 脚本原文）、`docs/development-plan.md` v0.4 §4 / §4.1 / §5 Iteration 4、`docs/sources/citation-conventions.md`、`knowledge/source_manifest.json`
- 职责依据：REQ §2 / §6 的 `compliance-review-iter4` 职责——独立复核引用可解析与回源、无编造、引文预算、隐私 / 凭据 / 本机路径 / 禁用词 / 体系隔离、公开产物与 `git ls-files` 合规，并落盘本报告（≥20 行，含「通过」）。
- 审校对象（仓库相对路径）：`src/premise_distill/citations.py`、`src/premise_distill/retrieval/`（`__init__.py`、`index.py`、`features.py`）、`scripts/build_index.py`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`evals/results/retrieval-v0.json`、`docs/evals/retrieval-baseline.md`、`knowledge/cases/CASE-V01.md` / `CASE-V05.md` / `CASE-V07.md` / `CASE-V35.md`、`tests/test_citations.py`、`tests/test_retrieval.py`、`tests/test_cases_knowledge.py`、`tests/fixtures/`、`knowledge/rules/a-plus-rubric.json`、`knowledge/terminology.md`、`evals/seed/citation_cases.json`、`evals/seed/retrieval_queries.json`、`knowledge/source_manifest.json`
- 只读语料根：`$XINSHEN_CORPUS_DIR`（manifest 109 个来源：65 文字稿 / 26 Notion / 13 课本 / Discord / X / B 站 / 小红书 / 官网；缺稿 5：`XS-L24`、`XS-V08`、`XS-S01`–`XS-S03`；只读回源，本报告不写本机绝对路径）
- 审校方式：只读代码与文档审阅 + 独立复跑（`python3 -m premise_distill.citations` 种子 CLI、`CitationValidator` 全量回查、临时目录重建索引与两次评测字节比对、`RetrievalIndex` 独立 API 复跑、canonical 与 `text_index` 探针、独立合规扫描器（含自测）、`git ls-files` 待提交集合检查、8 字 CJK 滑窗泄漏比对、新增测试独立运行）；修订后对案例卡与基线文档重新执行同一套复核（§5）。
- 独立性：不修改知识库、实现、脚本、配置、测试、REQ、QA 产物与领域审校文件；不执行任何 git 写操作；不写入只读语料；唯一写入为本报告。本报告不含语料原文成段，也不含本机绝对路径。

## 结论

**通过（合规审校范围内，2026-12-29；含修订后复审）**

- 最终结论：通过；阻塞项 0；驳回：0。
- 复审说明：领域审校初审提出阻塞后，`build-cases-iter4` 修订了 `knowledge/cases/` 4 张案例卡（现为 **72** 条引用、quote 合计 **1,585** 字符）、`build-retrieval-iter4` 修订了 `docs/evals/retrieval-baseline.md`（现 **72** 行，数字未变）；本报告已按修订后产物独立复核并更新数字，初审记录（70 条 / 1,557 字符 / 6,005 / 70 行）保留于 §5 并注明已复核关闭（2026-12-29）。
- 引用可解析：种子 `citation_cases.json` **10/10**（退出码 0）；既有引用 **185/185**（规则 148/148 + 术语 37/37）与案例卡 **72/72** 全部 `valid/ok`；无缺稿引用、无未知来源、无编造、无本机路径。
- 引文预算：案例卡 **72** 条引文合计 **1,585** 字符（≤3000），单条最大 **47**（≤120）；与规则 3,655 + 术语 793 合计 **6,033** 字符（≤12000，占 50.3%）。
- 检索结果与负例：`evals/results/retrieval-v0.json` 递归无禁用键、最长字符串 **64**（≤300）；`source_resolution` 检查 1,300 条命中，`unresolved=0`、`missing_source_hits=0`、`percent_resolved=100.0`；负例 `fabricated_source_count=0`、`forbidden_source_hit_cases=0`、`passed=true`；独立 API 以 `limit=50` 复跑 20 正例 + 6 负例 0 违规、0 正文泄漏。
- 公开合规：REQ §2 / §5.1 C9 口径扫描 **72** 个文本文件 **0** 违规（修订后复审仍 0）；待提交集合 **147** 条路径 **0** 违规（复审时）；`data/index.sqlite` 与 `data/cleaned/chunks.jsonl` 被 `.gitignore` 忽略（`git check-ignore` 退出 0），未进入待提交集合。
- 合成夹具：新增 3 个测试文件与 `tests/fixtures/` 全部 8 字 CJK 滑窗 **920** 个窗口对 canonical 语料命中 **0**（0.000%，最长公共子串 0）；对种子引文 / 种子查询命中 0。
- 引用层与检索层分离：`RetrievalIndex` 仅索引 `chunks.jsonl` 的 `text_index`（SQLite `chunks_fts` 仅 5 列，无 `text_raw`），命中仅返回 6 个定位字段；`CitationValidator` 只读 manifest + `$XINSHEN_CORPUS_DIR` 源文件（在无 `data/cleaned` 的工作目录下复跑仍 10/10）；以 `text_index` 片段构造的 15 条探针 **15/15 被判非 valid**。

## 1. 逐项检查表总览

| # | 审校要点（任务 / REQ） | 结论 | 关键证据（独立复跑 / 独立复算） |
|---|---|---|---|
| 1 | 种子引用 CLI 可解析（AC5 ①） | 通过 | `PYTHONPATH=src python3 -m premise_distill.citations --cases evals/seed/citation_cases.json --manifest knowledge/source_manifest.json --corpus "$XINSHEN_CORPUS_DIR" --out /tmp/comp_cit.json` → 退出码 **0**，`cases=10 matched=10/10`；`--out`：`schema_version="1.0"`、`total=10`、`matched=10`，逐条 `match=true`；5 valid 均 `ok`，5 invalid 原因码依次 `quote_not_found` / `locator_mismatch` / `quote_from_other_source` / `file_source_mismatch` / `quote_altered` |
| 2 | 既有 185 条引用回查（AC5 ④） | 通过 | `CitationValidator` 独立全量回查：规则库 **148/148** `valid/ok`（quote 合计 **3,655** 字符、最大 **68**）；术语表 **37/37** `valid/ok`（quote 合计 **793** 字符、最大 **47**）；与 REQ §3 基线数字一致 |
| 3 | 案例卡引用回查（AC6 ⑧） | 通过 | 修订后 4 张卡共 **72** 条（V01 15 / V05 21 / V07 20 / V35 16），**72/72** `valid/ok`；单条最大 **47** ≤120；每卡合计 362 / 519 / 391 / 313，总 **1,585** ≤3000（复审独立复算，2026-12-29） |
| 4 | 引文预算（AC6 ⑥） | 通过 | 案例卡 1,585 + 规则 3,655 + 术语 793 = **6,033** ≤12000（50.3%，余 5,967）；与规则+术语 4,448 基线一致 |
| 5 | 引用结构无缺稿 / 无编造 / 无本机路径 | 通过 | 种子 valid 5 条、规则 148、术语 37、案例 72：`source_id` 均 ∈ manifest `sources` 且 ∉ `missing`；`file` == manifest `path` basename **262/262**（5+148+37+72）；citation 字段无 WSL 挂载路径前缀、用户主目录前缀、Windows 盘符等本机路径 **0** |
| 6 | quote 来自 canonical 层而非 `text_index` | 通过 | 校验器 `_source_path` = `corpus_dir / manifest.path`，仅 `read_text` 源文件；无 `sqlite` / `chunks` / `data/cleaned` 引用；在无 `data/cleaned` 的临时工作目录运行 CLI 仍 `10/10`；缺语料根 → stderr `ERROR:` 退出 **2**；15 条取自 chunk `text_index`（含上下文头/规范化差异）的探针 **0 valid / 15 拒绝** |
| 7 | 检索结果 JSON 红线（AC3 ⑦） | 通过 | 递归扫描：禁用键 `text`/`text_raw`/`text_index`/`quote`/`content`/`query` **0**；>300 字符字符串 **0**；最长字符串 64（`index_digest`）；全部键为契约字段；无查询原文、无语料正文 |
| 8 | 检索指标与解析率（AC3 ④⑤⑥） | 通过 | `queries=20`、`hits=20`、`recall_at_5=1.0`、`threshold_recall_at_5=0.9`、`threshold_met=true`、`index={digest bdaa8bdc…f00d8, chunks 18364, sources 103}`；`source_resolution={hits_checked 1300, unresolved 0, missing_source_hits 0, percent_resolved 100.0}`；`results` 20 条、`top_source_ids` 与 `top_hits` 去重保序一致 |
| 9 | 负例不编造 / 不命中禁止来源（AC4） | 通过 | `negative_results` 6 条：`fabricated_source_ids=[]`、`forbidden_hit=false`、`top_source_ids` ≤5 无重复且全为真实来源；`negatives={queries 6, fabricated_source_count 0, forbidden_source_hit_cases 0, passed true}`；`chunks.jsonl` 含 missing/非 manifest 来源 **0** 条 |
| 10 | 黄金集结构（AC3 ① / AC4 ①②） | 通过 | 20 条正例 id 顺序与种子一致，`query` 逐字一致 **0 差异**，`expected_source_ids` 集合一致 **0 差异**，期望来源 ∈ manifest ∉ missing；6 条负例 id `RN-01`…`RN-06` 唯一，kind = missing_source 3 / nonexistent_source 1 / off_topic 1 / cross_system 1；missing_source 禁止集合并集覆盖 4 个缺稿 ID（`XS-L24`、`XS-V08`、`XS-S02`、`XS-S03`）≥2；nonexistent 含 `XS-V99`；非 missing_source 负例未列任何真实来源 |
| 11 | 确定性与可复现（AC2 / AC3 ②） | 通过 | 临时索引重建：退出 0，`chunks=18364 sources=103 index_digest=bdaa8bdc…f00d8` 与 `data/index.sqlite` meta、结果 JSON、基线文档一致；两次评测输出字节一致，且与落盘 `evals/results/retrieval-v0.json` 字节一致（sha256 `5a4185e7…ff320`）；评测退出码 **0** |
| 12 | 检索 API 独立复跑（AC4 ⑥） | 通过 | `RetrievalIndex.open(...).search(q, limit=50)` 对 20 正例 + 6 负例复跑：非真实/缺稿/禁止来源 **0**；返回对象仅 `rank/chunk_id/source_id/file/locator/score` 6 键，无正文字段；空白查询与 `limit=0` 返回 `[]`；命中 `source/file/locator` 与 `chunks.jsonl` 一致 |
| 13 | 引用层 / 检索层分离结构（REQ §2/§4.1/§4.5） | 通过 | `index.py` `_REQUIRED_FIELDS` 仅 `chunk_id/source_id/file/locator/text_index`，不读取 `text_raw`；SQLite `chunks_fts` 列 5 个、无 `text_raw`；包导入仅标准库 + `yaml` + `premise_distill`；`citations.py` 仅标准库且不联网、不写文件；两者无相互导入、无共享改写文本 |
| 14 | 公开交付物合规扫描（AC9 ①） | 通过 | 独立扫描器（含注入样本自测，能命中本机路径 / 邮箱 / 凭据 / `xsec_token` 取值 / 禁用词 / 外部体系词）扫描 **72** 个文本文件：本机路径 **0**、个人邮箱 **0**、凭据/私钥形状 **0**、`xsec_token` 取值 **0**、收益承诺禁用词正向表述 **0**、案例卡外部体系词 **0**（修订后复审同结果） |
| 15 | 案例卡体系隔离（AC9 ②） | 通过 | `knowledge/cases/*.md` 中 `Keyshotvv` / `温温` 出现 **0** 次；修订后 72 条 citation 来源仅 `XS-BOOK-09` 与 `XS-V01`/`V05`/`V07`/`V35`；案例卡 quote 无禁用词；4 张卡均含「不构成投资建议」、≥30 行（154/195/191/161）、五个二级标题按序且 `## 引用` 最后 |
| 16 | 待提交集合与数据隔离（AC1 ⑥） | 通过 | `git ls-files --cached --others --exclude-standard` 复审时共 **147** 路径，路径规则违规 **0**（无 `data/`、`private/`、`*.sqlite/.db`、媒体、`transcripts*/corpus/cleaned/raw`、含 `token`、含 `@`）；`git check-ignore data/index.sqlite data/cleaned/chunks.jsonl` 退出 0（`.gitignore` `/data/`）；`evals/results/retrieval-v0.json`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、4 张案例卡、3 个新测试与检索/引用源码均在待提交集合 |
| 17 | 合成夹具与原文防泄漏 | 通过 | 三个新测试文件 + `tests/fixtures/` 全部文本：8 字 CJK 滑窗 920 个，canonical 语料命中 **0**（0.000%，最长公共子串 **0**），种子引文命中 0，种子查询命中 0；修订后 `knowledge/cases/*.md` 最长公共 CJK 子串 27 字符（即一条短引本身，V05），其余正文不成段复制；`docs/evals/retrieval-baseline.md` 对语料命中 0、无 >300 字符引文行 |
| 18 | 基线文档（AC7 合规复核） | 通过 | 修订后 **72** 行 ≥40；含五个必需二级标题与全部必需关键词（含 `不构成投资建议`、`$XINSHEN_CORPUS_DIR`、`向量`/`rerank`/`LLM`、`负例`）；`recall@5` 写作 `1.00`、`20/20`、64 位 `index_digest`、`18,364`、`103`、`1300`、`100.0`、`6` 与结果 JSON 逐项一致；本机绝对路径 **0**、禁用词 **0** |
| 19 | 新增测试独立性（AC8 相关） | 通过 | `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider tests/test_citations.py tests/test_retrieval.py tests/test_cases_knowledge.py` → **59 passed**，退出 0（修订后复跑同结果）；`XINSHEN_CORPUS_DIR` 指向不存在目录时同样 **59 passed**；测试源码无 `Keyshotvv`/`温温`、无禁用词、无本机路径、无凭据形状；真实仓库文件仅读取公开静态文件（seed、rubric、manifest、terminology、cases） |
| 20 | CLI / 依赖（AC1 ②③） | 通过 | `build_index.py --help`、`run_retrieval_eval.py --help`、`python3 -m premise_distill.citations --help` 均退出 0；AST 导入仅标准库 + `yaml` + `premise_distill`，无 `socket/urllib/http/requests/httpx/openai/anthropic` 等网络/LLM 模块；翻转一条种子期望后 CLI 退出 **1**（`matched=9/10`，真实比对） |
| **综合** | **合规审校范围** | **通过** | 阻塞项 **0**；非阻塞建议见 §3；初审记录与复审关闭见 §5 |

## 2. 独立复核方法与结果

### 2.1 引用校验器与种子用例

- 独立命令（仓库根、导出只读语料根 `$XINSHEN_CORPUS_DIR`）：
  `PYTHONPATH=src python3 -m premise_distill.citations --cases evals/seed/citation_cases.json --manifest knowledge/source_manifest.json --corpus "$XINSHEN_CORPUS_DIR" --out /tmp/comp_cit.json`
  退出码 **0**；stdout 末行 `cases=10 matched=10/10`；`/tmp/comp_cit.json` 解析得 `schema_version="1.0"`、`total=10`、`matched=10`，10 条 `match=true`。
- 5 条 valid：`CC-01`…`CC-05` 均 `verdict=valid reason=ok`；5 条 invalid：`CC-06 quote_not_found`、`CC-07 locator_mismatch`、`CC-08 quote_from_other_source`、`CC-09 file_source_mismatch`、`CC-10 quote_altered`，与 `expected_reason` 前缀一致。
- 负向核验：把 `CC-01` 的期望翻转为 invalid 后重跑，退出码 **1**、`cases=10 matched=9/10`（证明 CLI 做真实比对而非固定输出）；`--corpus` 指向不存在目录时 stderr 输出 `ERROR: corpus directory missing or not found…`、退出码 **2**；在无 `data/cleaned` 的工作目录（临时目录）以绝对路径运行同命令仍 `matched=10/10`、退出 0。
- 逐条原因码实现与 REQ §4.5 判定顺序一致（阅读 `src/premise_distill/citations.py` 确认：`empty_field` → `missing_source` → `unknown_source` → `bad_file` → `file_source_mismatch` → `source_file_missing` → `bad_locator` → `locator_mismatch` → `valid/ok` → `locator_mismatch`（区域内）→ `quote_from_other_source` → `quote_altered`（0.70 / 句长≥4）→ `quote_not_found`）。

### 2.2 全量引用回查与引文预算（独立，修订后数字）

| 集合 | 条数 | valid/ok | quote 合计字符 | 单条最大 | 来源数 |
|---|---:|---:|---:|---:|---:|
| `evals/seed/citation_cases.json`（valid） | 5 | 5 | —（种子既有，最大 46） | 46 | 5 |
| `knowledge/rules/a-plus-rubric.json` | 148 | 148 | 3,655 | 68 | 25 |
| `knowledge/terminology.md` | 37 | 37 | 793 | 47 | 11 |
| `knowledge/cases/*.md`（修订后） | 72 | 72 | 1,585 | 47 | 5 |
| 合计（规则 + 术语 + 案例） | 257 | 257 | **6,033** | 68 | — |

- `CitationValidator` 由 manifest + `$XINSHEN_CORPUS_DIR` 直接构造，独立对 148 + 37 + 72 = **257** 条引用判 `valid/ok`（257/257 = 100%），无一条落在 `missing`/未知来源/`file` 不符。
- 结构独立复核：seed valid 5、规则 148、术语 37、案例 72 共 **262** 条引用的 `source_id` 均 ∈ manifest `sources` 且 ∉ `missing`；`file` == manifest `path` 的 basename **262/262**；citation 四字段无本机绝对路径（WSL 挂载路径前缀、用户主目录前缀、Windows 盘符路径）**0**；无 `xsec_token` 取值、无个人邮箱、无凭据形状。
- 案例卡预算（修订后）：CASE-V01 15 条 / 362 字符、CASE-V05 21 条 / 519 字符、CASE-V07 20 条 / 391 字符、CASE-V35 16 条 / 313 字符；单条最大 47 ≤120，卡合计 1,585 ≤3000；与规则 + 术语合计 6,033 ≤12000。
- canonical 层验证：校验器 `_source_path` 直接拼接 `corpus_dir / manifest.path` 并 `read_text`，代码内无 `data/cleaned` / `chunks.jsonl` / `sqlite3` 读取；用 15 个 `XS-BOOK-*` chunk 的 `text_index` 片段（其 `text_raw` 与 `text_index` 均不同）构造四字段引用回查：**15 条全部被拒绝（0 valid）**，说明引文校验不走检索层改写文本。

### 2.3 检索索引、评测与负例（独立复跑）

- 临时重建索引：`python3 scripts/build_index.py --cleaned data/cleaned --out /tmp/comp_index.sqlite --config config/cleaning.yaml --manifest knowledge/source_manifest.json` → 退出 0，`chunks=18364`、`sources=103`、`index_digest=bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8`；与 `data/index.sqlite` meta、`evals/results/retrieval-v0.json` 的 `index`、`docs/evals/retrieval-baseline.md` 记录一致。
- 评测两次独立复跑（一次用临时索引、一次用 `data/index.sqlite`，输出到 `/tmp`）：两次均退出 0；`cmp` 两输出字节一致；`cmp` 与落盘 `evals/results/retrieval-v0.json` 字节一致（sha256 `5a4185e71d889814a26f69d88fba77b21c18212c3db75f88b0d37f0de12ff320`）。stdout：`queries=20 hits=20/20 recall_at_5=1.0000 threshold_met=true hits_checked=1300 unresolved=0 missing_source_hits=0 percent_resolved=100.0 negatives_passed=true`。
- 结果 JSON 红线（独立递归遍历）：禁用键 `text`/`text_raw`/`text_index`/`quote`/`content`/`query` **0 次**；全部字符串最大长度 **64**（`index_digest`），>300 字符 **0**；全部键为 `schema_version/baseline_id/queries/top_k/hits/recall_at_5/threshold_recall_at_5/threshold_met/index/source_resolution/negatives/results/negative_results/id/top_source_ids/top_hits/rank/chunk_id/source_id/score/hit/kind/fabricated_source_ids/forbidden_hit/…`，无正文/查询文本。
- 索引内容与来源解析：`chunks.jsonl` 18,364 行，103 个 `source_id`，缺稿/未知来源 **0**、必填字段缺失 **0**、`file` ≠ manifest basename **0**；`chunks_fts` 列仅 `chunk_id/source_id/file/locator/text_index`（无 `text_raw`），`meta` 含 5 键（`schema_version=1.0`、`chunks`、`sources`、`index_digest`、`term_aliases`；`NQ` 组含 `纳指`、`SSMT` 组含 `SMT`）。
- 独立 API 复跑：`RetrievalIndex.open("data/index.sqlite", config_path="config/cleaning.yaml")` 对 20 正例 + 6 负例逐一 `search(q, limit=50)`：非真实来源/缺稿来源 **0**；负例命中 `forbidden_source_ids` **0**；每条命中仅 6 键（无 `text*`/`quote`/`content`）；`rank` 连续、`score` 非负降序、`chunk_id` 无重复；空白查询与 `limit=0` 返回 `[]`。
- 黄金集独立对照：20 条正例与 `evals/seed/retrieval_queries.json` 的 id 顺序、`query`、`expected_source_ids` 集合全部一致（差异 0）；期望来源 ∈ manifest 且 ∉ missing；6 条负例 id `RN-01`…`RN-06` 唯一且 kind 合法；`missing_source` 3 条 forbid 并集 = `{XS-L24, XS-V08, XS-S02, XS-S03}`（⊆ manifest missing，覆盖 4 ≥2）；`nonexistent_source` forbid 含 `XS-V99`（不在 manifest sources/missing）；`off_topic`（RN-05）与 `cross_system`（RN-06）forbid 为空；无真实来源被误列 forbid。
- 复审核对：`evals/results/retrieval-v0.json`、`data/index.sqlite`、`evals/run_retrieval_eval.py`、`src/premise_distill/retrieval/` 未因案例卡/基线文档修订而变化，digest 仍为 `bdaa8bdc…f00d8`，结果 JSON 关键字段仍为 `hits=20/20`、`recall_at_5=1.0`、`unresolved=0`、`percent_resolved=100.0`、`negatives.passed=true`。

### 2.4 引用层 / 检索层分离结构审计

- `src/premise_distill/retrieval/index.py`：`_read_chunks` 仅提取 `chunk_id/source_id/file/locator/text_index` 五字段并校验（`_REQUIRED_FIELDS` 不含 `text_raw`）；`_write_index` 的 FTS5 表列仅含 `text_index`（`chunk_id UNINDEXED, source_id UNINDEXED, file UNINDEXED, locator UNINDEXED, text_index`）；评分只读 `text_index`，`search` 返回 `rank/chunk_id/source_id/file/locator/score` 六键，无正文字段；文件内无 `$XINSHEN_CORPUS_DIR`、无源文件读取、无网络/LLM 导入（AST 导入：`argparse/hashlib/json/os/re/sqlite3/sys/tempfile/math/pathlib/typing/yaml` + `premise_distill.cleaning.retrieval_smoke`）。
- `src/premise_distill/citations.py`：只读 manifest 与 `corpus_dir / manifest.path` 源文件，按类型读取 canonical 口径（文字稿 `[hh:mm:ss]` 段正文、Markdown 全文、JSONL `content`/`text`/`title`、B 站 `items[].text/archive.title`）；不导入 `sqlite3`/检索模块、不引用 `data/cleaned`、不联网、不写文件（仅 CLI `--out` 写报告）；CLI 缺 `--corpus`/环境变量或目录不存在时退出 2。
- `scripts/build_index.py`、`evals/run_retrieval_eval.py` 仅导入标准库 + `premise_distill.retrieval`（后者另导入 `json/re/argparse/pathlib`）；`--help` 参数齐全（`--cleaned/--out/--config/--manifest`；`--golden/--index/--cleaned/--manifest/--config/--out/--search-limit`）。
- `src/premise_distill/retrieval/__init__.py` 导出 `RetrievalIndex`、`SCHEMA_VERSION`；`from premise_distill.retrieval import RetrievalIndex` 与 `from premise_distill.citations import CitationValidator` 均可导入。

### 2.5 公开交付物合规扫描与待提交集合（独立实现，修订后复审）

- 扫描范围与 REQ §2 / §5.1 C9 一致：磁盘目录 `src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/cases/` + 单文件 `knowledge/terminology.md`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`，复审时仍为 **72** 个文本文件（`src` 11、`scripts` 7、`config` 1、`docs/sources` 6、`docs/evals` 2、`evals/results` 2、`evals/seed` 7、`tests` 25、`knowledge/rules` 4、`knowledge/cases` 4、单文件 3）。
- 独立扫描器按 REQ 口径构造模式（字符串拼接，不匹配自身；JSON 按数组对象 / 顶层对象分单元判断禁用词上下文；文本按同一行或上下 1 行判断标记词），并用注入样本自测（本机路径 / 邮箱 / 凭据 / `xsec_token` 取值 / 禁用词 / 外部体系词均被检出）后扫描真实产物：
  - 本机绝对路径（WSL 挂载前缀、用户主目录前缀、Windows 盘符、`Users\…`）：**0**；
  - 个人邮箱（`git@github.com`、`*@users.noreply.github.com` 之外）：**0**；
  - 凭据 / 私钥形状（`ghp_`、`gho_`、`github_pat_`、`sk-`、`AKIA`、`BEGIN … PRIVATE KEY`、`xox*-`、`AIza`）：**0**；
  - `xsec_token` 取值：**0**（扫描范围内仅 `src/premise_distill/cleaning/verify.py` 出现过由字符串拼接构造的检测规则 `xsec_token` 键名，无取值，属 Iteration 2 既有文件）；
  - 收益承诺禁用词（`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`）正向表述：**0**；
  - 案例卡外部体系词（`Keyshotvv` / `温温`，按否定语境标记词规则）：**0**（修订后 `knowledge/cases/` 实际出现次数仍为 0）。
- 说明：扫描范围内其余位置出现 `温温`/`Keyshotvv` 的文本为 `evals/seed/refusal_cases.json`、`rule_tristate_cases.json`、`teaching_qa.json`（Iteration 1 既有跨体系拒答/三态种子）、`docs/sources/citation-conventions.md` 与 `docs/evals/seed-notes.md`（体系边界说明）、`scripts/validate_rules.py`（检测正则）、`evals/retrieval_golden.json` 的 `RN-06 cross_system` 负例（REQ §4.3 要求），均不属案例卡或规则来源，不构成混体系。
- 待提交集合：`git ls-files --cached --others --exclude-standard` 复审时共 **147** 条（较初审 143 条增加领域审校、QA 测试报告与原始日志等未跟踪产物），按 C1 路径规则（`^data/`、`^private/`、原始语料/媒体/数据库目录与后缀、含 `token` 片段、含 `@`）检查：**0 违规**；`git check-ignore -q data/index.sqlite data/cleaned/chunks.jsonl` 退出 0（`.gitignore:2:/data/`），`data/` 未进入待提交集合；`evals/results/retrieval-v0.json`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、4 张案例卡、3 个新测试文件与检索/引用/索引脚本均在待提交集合。

### 2.6 合成夹具、案例卡与基线文档防泄漏（修订后复审）

- 目标文件：`tests/test_citations.py`、`tests/test_retrieval.py`、`tests/test_cases_knowledge.py`、`tests/fixtures/` 全部 16 个文本文件（含 `cleaning/` 既有合成 fixture 与 `synthetic/synthetic-ledger.csv`）、`knowledge/cases/*.md`、`docs/evals/retrieval-baseline.md`。
- 方法：读取 manifest 109 个来源的 canonical 文本（去空白后拼接，1,130,540 字符），对目标文件 CJK 连续串做 8 字滑窗查重，并比对 `evals/seed/citation_cases.json` 的 10 条 quote（最大 46 字符）与 `evals/seed/retrieval_queries.json` 的 20 条 query。
- 结果（修订后 2026-12-29 复跑）：
  - 三个新增测试文件：CJK 窗口 87 / 10 / 22 个，命中 canonical **0 / 0 / 0**，最长公共子串 **0**，命中种子引文 0、种子查询 0；
  - `tests/fixtures/` 全部文本：CJK 窗口 801 个（`book.md` 623、`T01.md` 50、`citation_cases.json` 49、`discord.jsonl` 26 等），命中 canonical **0**，最长公共子串 **0**；fixture 内「合成 / 虚构 / 占位」及 `本地 Whisper` 为通用合成标记，无真实语料片段；
  - 测试与 fixture 合计 920 个窗口，命中率 **0.000%**；
  - 修订后案例卡 4 张：最长公共 CJK 子串 27 字符（即 CASE-V05 的一条 27 字符短引）、V07 25、V01 21、V35 19，均属于已登记的短引；**72** 条 quote 最大 47、合计 **1,585**，正文其余部分无成段复制；
  - 修订后 `docs/evals/retrieval-baseline.md`：CJK 窗口 122 个，命中 canonical **0**，无成段引文、无本机绝对路径、无 >300 字符引文行（唯一 306 字符行为方法说明散文，不含语料原文）。
- 扩展核查：对 72 个扫描文件整体做同一最长公共子串扫描，命中仅来自既有公开短引 / 规则 / 种子 / 清洗配置模板（最大 43 字符，位于 `knowledge/rules/` 既有规则文件，属 Iteration 3 已审校的 ≤120 短引；其余 54 个文件为 0），无原始语料全文或长段复制。
- 新增测试独立运行：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider tests/test_citations.py tests/test_retrieval.py tests/test_cases_knowledge.py` → **59 passed**（退出 0，修订后复跑同结果）；`XINSHEN_CORPUS_DIR` 指向不存在目录时同样 **59 passed**（退出 0）；测试源码不含外部体系词、禁用词、本机路径、凭据形状。

## 3. 非阻塞建议

| 编号 | 级别 | 说明 | 建议 |
|---|---|---|---|
| N-1 | 非阻塞（流程提示） | 本次审校时 Iteration 4 新增交付物在工作区尚未 `git add` / commit（复审时以 `--others` 计入待提交集合 147 条，0 违规）；磁盘扫描与待提交集合检查均已覆盖 | 提交后由 QA / Leader 按 `git ls-files` 复跑 C9 合规扫描，确认新增文件全部为公开交付物且不含 `data/`、索引、媒体或原始语料 |
| N-2 | 非阻塞（说明性） | `evals/retrieval_golden.json` 的 `RN-06`（`cross_system`）按 REQ §4.3 在负例 query 中含「Trader 温温」字样；`knowledge/cases/` 0 次出现外部体系词，不构成混体系违规 | 后续维护黄金集时保留该负例的 `cross_system` 用途，避免误当作混体系删除；如担心误读可在 `docs/evals/retrieval-baseline.md` 的负例说明中注明 |
| N-3 | 非阻塞（既有文件备案） | `src/premise_distill/cleaning/verify.py` 含 `xsec_token` 检测规则（由 `"xsec" + "_token"` 拼接构造，无取值），属 Iteration 2 既有合规扫描器，本次扫描确认无 `xsec_token` 取值泄漏 | 无需修改；保留该检测规则用于后续清洗层防泄漏 |

## 4. 审校限制与声明

- 本报告仅覆盖引用 / 合规审校范围（REQ §2 / §6 及任务所列 1–5 项要点：引用可解析与无编造、检索结果与负例合规、公开仓库合规、原文/合成夹具防泄漏、引用层/检索层分离）；案例卡内容是否符合小新神体系、规则解读是否准确、检索结果语义质量（recall 之外的领域判断）由 `domain-review-iter4` 独立负责，**本报告不代签**；AC1–AC9 的 QA 独立执行结论由 `qa-iter4` 负责，Leader 终验由 `team-lead` 负责。
- 独立复核期间未修改任何知识库、实现、脚本、配置、测试、REQ、QA 产物或领域审校文件；未执行 git 写操作；未写入 `data/` 或派生文件；除本报告外未在仓库写入任何文件（临时脚本与临时输出均位于 `/tmp`，报告内不出现本机绝对路径，语料根以 `$XINSHEN_CORPUS_DIR` 指代）。
- 复核口径：quote 回查以 manifest 指向的 canonical 源文件为准，仅去 `\s+` 与零宽字符 `\u200b\u200c\u200d\ufeff`；预算按 Python `len(quote)`；合规扫描按 REQ §2 / §6 的 10 个磁盘路径 + 3 个单文件（72 个文本文件）；体系隔离仅检查 `knowledge/cases/`；检索结果红线按递归键与字符串长度检查。
- 初审时 `docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md` 与 QA 最终报告尚未落盘；复审时该两文件已存在，属其他角色产物，本报告不对其结论作判断。本报告落盘后满足 AC9 ⑤ 的「≥20 行、含『通过』、最终驳回 0」条件。

## 5. 复审记录（2026-12-29 修订后复核，初审记录保留并关闭）

- **初审记录（保留，2026-12-29 修订前）**：案例卡 4 张、**70** 条引用、quote 合计 **1,557** 字符（V01 15/362、V05 20/495、V07 20/399、V35 15/301），与规则 3,655 + 术语 793 合计 **6,005** 字符（占 50.0%）；`docs/evals/retrieval-baseline.md` **70** 行；独立复核引用 255/255 `valid/ok`、结构 260/260、公开扫描 72 文件 0 违规、待提交集合 143 路径 0 违规、合成夹具 920 窗 0 命中，初审结论为通过、阻塞项 0。
- **修订触发**：领域审校初审发现阻塞后，`build-cases-iter4` 修订 4 张案例卡（CASE-V05 删除 AF-2、改引 §9.4 L130 等；CASE-V07 修正看涨 FVG 表述等），`build-retrieval-iter4` 在 `docs/evals/retrieval-baseline.md` 补两句（负例 `passed=true` 范围说明与书面语料派生层覆盖范围说明，数字未变）。
- **复审结果（2026-12-29，独立复算）**：
  - 案例卡：4 张，**72** 条引用（V01 15、V05 21、V07 20、V35 16），**72/72** `valid/ok`；quote 合计 **1,585** 字符（V01 362、V05 519、V07 391、V35 313），单条最大 47 ≤120、案例 ≤3000；与规则 3,655 + 术语 793 合计 **6,033** ≤12000（占 50.3%）；`source_id` ∈ manifest ∉ missing、`file`=basename、无本机路径 72/72；结构（154/195/191/161 行 ≥30、五个二级标题按序、`## 引用` 最后、`[Cn]` 双向一致、`rule_id` ⊆ rubric、含「不构成投资建议」）全部通过；`Keyshotvv`/`温温` 0 次；禁用词 0。
  - 基线文档：**72** 行 ≥40；五个必需二级标题与必需关键词齐全；`recall@5` 1.00、`20/20`、`index_digest`、`18,364`、`103`、`1300`、`100.0`、`6` 与结果 JSON 仍逐项一致；本机绝对路径 0、禁用词 0、对语料 8 字 CJK 滑窗 122 窗 0 命中、无成段引文（唯一 306 字符行为方法说明散文）。
  - 公开合规扫描：仍为 **72** 个文本文件、**0** 违规（本机路径 / 个人邮箱 / 凭据 / `xsec_token` 取值 / 禁用词 / 案例卡外部体系词均 0）。
  - 待提交集合：复审时 **147** 条路径、**0** 违规（`data/index.sqlite`、`data/cleaned/chunks.jsonl` 仍被 `.gitignore` 忽略）；`evals/results/retrieval-v0.json`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、4 张案例卡、3 个新测试仍在待提交集合。
  - 回归：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider tests/test_citations.py tests/test_retrieval.py tests/test_cases_knowledge.py` → **59 passed**；检索结果 JSON、索引 digest 与评测脚本未变（digest `bdaa8bdc…f00d8`、`hits=20/20`、`recall_at_5=1.0`、`unresolved=0`）。
- **关闭说明**：初审记录中的 70 条 / 1,557 字符 / 6,005 / 70 行等数字已被本次复审数字（72 条 / 1,585 字符 / 6,033 / 72 行）取代，旧数字仅保留于本条存档并注明 **已复核关闭**；领域审校初审提出的案例卡阻塞项经修订后由 `domain-review-iter4` 复核（不属本报告代签范围）；合规层面初审阻塞项 0、复审阻塞项 0，初审记录自 2026-12-29 起关闭。

## 6. 最终结论（2026-12-29，含修订后复审）

- **最终结论：通过**（2026-12-29，`compliance-review-iter4`，合规审校范围内；初审与修订后复审均通过）。
- 独立复核数字（修订后）：种子 CLI `matched=10/10`（退出 0）；规则 148/148、术语 37/37、案例 72/72（均 `valid/ok`）；引文 3,655 + 793 + 1,585 = 6,033 ≤12000，案例单条最大 47 ≤120、合计 1,585 ≤3000；结果 JSON `recall_at_5=1.0`、`hits=20/20`、`hits_checked=1300`、`unresolved=0`、`missing_source_hits=0`、`percent_resolved=100.0`、`fabricated_source_count=0`、`forbidden_source_hit_cases=0`；`index_digest=bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8`；基线文档 72 行、数字与结果 JSON 一致、无绝对路径/禁用词；公开合规扫描 72 文件 0 违规；待提交集合 147 路径 0 违规；合成夹具 920 窗 0 命中。
- 阻塞项：**0**。非阻塞建议 N-1–N-3 不改变上述合规通过结论。初审记录已复核关闭（§5）。
- 驳回：0
