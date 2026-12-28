# REQ-20261229-04：Iteration 4 — 本地检索 + 引用校验 + 最小案例卡（`ITER-20261229-04-retrieval-citations`）

- 需求 ID：`REQ-20261229-04-retrieval-citations` ｜ 所属迭代：`ITER-20261229-04-retrieval-citations`（代码 / 评测 / 知识迭代；分支 `iter/ITER-20261229-04-retrieval-citations`）｜ 日期：2026-12-29
- 作者：需求/产品角色 `req-author-iter4`（独立于 Leader 与构建，不写实现）｜ 独立测试 / QA：`qa-iter4` ｜ 独立审校：领域审校 `domain-review-iter4`、引用/合规审校 `compliance-review-iter4`
- 状态：**AC 已冻结 v1.0**
- 依据：`docs/development-plan.md` v0.4 §4 S2/S3/S4、§4.1（引用层与检索层分离）、§5 Iteration 4；`CLAUDE.md` §1–§2；`docs/iterations/ITER-20261229-04-retrieval-citations.md`；`docs/sources/citation-conventions.md`、`docs/sources/chunk-schema.md`、`docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`；Iteration 1/2/3 产出（`knowledge/source_manifest.json`、`data/cleaned/`、`config/cleaning.yaml`、`src/premise_distill/cleaning/retrieval_smoke.py`、`knowledge/rules/a-plus-rubric.json`、`knowledge/terminology.md`）
- 冻结约束：本文件冻结 AC1–AC9 及检查命令 C1–C9；未按 §7 发布新版前不得改 AC。构建角色按本文件实现与自测；QA 独立执行 §5.1；Leader 按 QA 报告 + 审校意见终验。

## 1. 目标 / 范围 / 范围外

**目标**：在 Iteration 2 清洗派生层（`data/cleaned/chunks.jsonl`，本地 gitignored）上建正式本地检索（`src/premise_distill/retrieval/` + `scripts/build_index.py`，复用/扩展现有 FTS5 trigram 与 `config/cleaning.yaml` 的 `term_aliases`，索引写本地 `data/index.sqlite`）；交付四字段引用校验器（`src/premise_distill/citations.py`，回查 manifest 与只读 `$XINSHEN_CORPUS_DIR` canonical 原始层，通过 `evals/seed/citation_cases.json` 10/10）；固化检索黄金集与评测基线（`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`evals/results/retrieval-v0.json`、`docs/evals/retrieval-baseline.md`，cleaned 层种子 recall@5 ≥ 0.90、命中 100% 解析到 manifest 真实来源、负例 0 编造来源）；产出 3–5 张最小案例卡（`knowledge/cases/*.md`，逐条短引 + 出处、对应已有 `rule_id`）与独立可跑的新测试。

| 类 | 交付物 | 说明 |
|---|---|---|
| 检索包 | `src/premise_distill/retrieval/`（含 `__init__.py` 导出 `RetrievalIndex`） | 公开 API、FTS5 + 别名扩展、短词兜底；仅标准库 + PyYAML（§4.1） |
| 索引构建 | `scripts/build_index.py` | `data/cleaned/chunks.jsonl` → `data/index.sqlite`（本地 gitignored）；确定性摘要（§4.2） |
| 引用校验器 | `src/premise_distill/citations.py` | `CitationValidator` + `python3 -m premise_distill.citations` CLI；只读 canonical 层（§4.5） |
| 黄金集 | `evals/retrieval_golden.json` | 20 条种子正例（期望来源与种子一致）+ ≥5 条负例（缺稿 / 不存在来源 / 离题或非本体系）（§4.3） |
| 检索评测 | `evals/run_retrieval_eval.py` | 评测 CLI：recall@5、来源解析率、负例编造检查、确定性输出（§4.4） |
| 基线结果 | `evals/results/retrieval-v0.json` | 聚合与逐条结果（不含原文长串/引文/查询原文），入库（§4.4） |
| 基线文档 | `docs/evals/retrieval-baseline.md` | ≥40 行：方法 / 复现命令 / 结果 / 阈值 / 局限；数字与结果 JSON 一致（§4.6） |
| 案例卡 | `knowledge/cases/CASE-*.md`（3–5 张） | 小新神体系复盘案例；`rule_id` + 四字段短引；引文全部回源 valid（§4.7） |
| 测试 | `tests/test_citations.py`、`tests/test_retrieval.py`、`tests/test_cases_knowledge.py` | `tmp_path` 合成 fixture；不依赖 `$XINSHEN_CORPUS_DIR`（§4.8） |
| 本地派生（不入库） | `data/index.sqlite`、`data/cleaned/` | 已在 `.gitignore`；C2 本地重建以验证，不提交 |

**范围外**：向量检索 / rerank / LLM 改写（v0.2 候选）；工作流 / Skill / 教学问答 / 拒答（Iteration 5–8）；不改原始语料；不提交 `data/`、索引或清洗后全文；不经 `data/cleaned/` 以外路径引入外部/通用 ICT 知识；不做 Keyshotvv / 温温 体系的检索、引用或案例；不打 tag / Release（Iteration 9）；不改既有 REQ、迭代记录与审校文件。

## 2. 角色与硬约束

| 角色 | 人 | 职责 |
|---|---|---|
| Leader | `team-lead` | 拆解派工、终验、写迭代记录；不写实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter4` | 冻结本 REQ；AC 缺陷时发新版并登记 §7 |
| 构建·检索/评测 | `build-retrieval-iter4` | `src/premise_distill/retrieval/`、`scripts/build_index.py`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`evals/results/retrieval-v0.json`、`docs/evals/retrieval-baseline.md`、`tests/test_retrieval.py` |
| 构建·引用 | `build-citations-iter4` | `src/premise_distill/citations.py`、`tests/test_citations.py` |
| 构建·案例 | `build-cases-iter4` | `knowledge/cases/*.md`（3–5 张，逐条短引 + 出处，回源核对）与 `tests/test_cases_knowledge.py` |
| QA | `qa-iter4` | 独立执行 §5.1（C1–C8 构建完成后先跑；C9 的 QA/审校证据检查在报告与审校完成后终态复跑），落盘 `docs/testing/`；不改 `src/`/`knowledge/`/`evals/` |
| 领域审校 | `domain-review-iter4` | 独立核对案例卡是否符合小新神体系、出处是否真实、是否混入 Keyshotvv/温温/通用 ICT；写 `docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md` |
| 合规审校 | `compliance-review-iter4` | 独立复核引用可解析、无编造、无原文超量/隐私/本机绝对路径/禁用词、公开产物与 `git ls-files` 合规；写 `docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md` |

硬约束：
- **原始只读**：`$XINSHEN_CORPUS_DIR` 下一切文件只读；检索与校验脚本只读、不写语料、不写 `knowledge/`、不写 `data/cleaned/`；`data/index.sqlite` 仅为本地 gitignored 派生产物。QA/审校只写 `docs/`。
- **引用层与检索层分离**：`quote` 只能取 canonical 原始层（`$XINSHEN_CORPUS_DIR/<manifest path>` 源文件；文字稿 `transcripts_fixed/*.md`），仅允许空白/零宽字符归一化后精确子串匹配；不得取自 `data/cleaned/` 的 `text_index`。`RetrievalIndex` 只读 `data/cleaned/chunks.jsonl` 的 `text_index` 建索引与检索，不读 `$XINSHEN_CORPUS_DIR`；`CitationValidator` 只读 manifest 与 `$XINSHEN_CORPUS_DIR` 源文件，不读检索索引。两者不得互相替代或共用「改写文本」。
- **缺稿不引用、不返回、不编造**：manifest `missing`（`XS-L24`、`XS-V08`、`XS-S01`–`XS-S03`）不得作为引用来源、不得被索引或检索返回、不得编造其内容；`data/index.sqlite` 与检索命中只含 manifest `sources` 且 ∉ `missing` 的 `source_id`；负例查询不得返回编造来源。
- **公开仓库不含语料原文全文**：公开交付物不得含原始语料全文、完整文字稿、Discord/Notion/课本全文；案例卡只保留短引（每条 ≤120 字符，案例卡合计 ≤3000 字符，与规则库/术语表合计 ≤12000 字符）；`evals/results/retrieval-v0.json` 不得含语料文本字段（禁用键见 §4.4）；测试夹具必须为合成内容。
- **不混体系**：案例卡只收小新神 Premise Trading 体系（NQ/ES 日内 ICT）；`knowledge/cases/` 不得出现 Keyshotvv / 温温 作为规则或案例来源（允许否定语境说明边界：同行或上下 1 行含 `禁止|严禁|不得|不混|不做|不采用|仅收|排除|外部知识|体系边界|非本体系`）。
- **合规红线（公开交付物）**：磁盘扫描范围 `src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/cases/` 与单文件 `knowledge/terminology.md`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`（`docs/requirements`、`docs/iterations`、`docs/reviews`、`docs/testing`、`knowledge/source_manifest.json` 不在扫描范围）：无本机绝对路径（如 `/mnt/<盘符>/…` 的 WSL 挂载路径、`$HOME` 路径或 Windows 盘符路径）；无个人邮箱（`git@github.com` 与 `*.users.noreply.github.com` 除外）；无凭据/私钥形状；无 `xsec_token` 取值；无收益承诺禁用词正向表述（`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`；同一或上下 1 行含标记词 `禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收` 允许；JSON 按数组对象/其余顶层对象分别判断）。扫描模式由字符串拼接构造，不写会匹配自身的字面量。案例卡 `quote` 同样受禁用词约束。
- **确定性**：`index_digest` 公式冻结（§4.1）；同一输入两次构建摘要一致；同一索引同一查询两次结果一致；两次评测输出字节一致；输出不含时间戳、随机数或本机路径。
- **路径命名**：待提交路径不得含 `token` 片段、`data/`、`@`、`transcripts*/corpus/cleaned/raw` 目录名、`.sqlite/.db`、媒体扩展名（CI 卫生与 C1 检查）；测试夹具文件名同样规避。
- **测试独立性**：新增测试只用 `tmp_path` 合成 fixture，`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` 必须通过，且在 `XINSHEN_CORPUS_DIR` 指向不存在目录时同样通过；真实语料回查只在 QA/Leader 按 §5.1 执行（本地导出 `XINSHEN_CORPUS_DIR`）时进行；原有 98 个测试不得回归。
- **数字以实测为准**：基线文档、结果 JSON、`index_digest` 须来自实际运行输出，禁止手写估算；三者对同一指标须一致。

## 3. 前置与输入

- 计划与立项：`docs/development-plan.md` v0.4 §4 S2/S3/S4、§4.1、§5 Iteration 4；`docs/iterations/ITER-20261229-04-retrieval-citations.md`；`CLAUDE.md` §1–§2。
- Iteration 1：`knowledge/source_manifest.json`（109 来源：`video_transcript` 65、`notion_page` 26、`textbook` 13、`discord_dedup` 1、`x_tweets` 1、`bilibili_dynamics` 1、`xiaohongshu_notes` 1、`official_website` 1；`missing` 5：`XS-L24`、`XS-V08`、`XS-S01`–`XS-S03`；`path` 为语料根相对路径）；`docs/sources/citation-conventions.md`（四字段引用、locator 口径、`file`=basename、引用层/检索层分离）。
- Iteration 2：`docs/sources/cleaning-spec-v0.md`、`cleaning-report-v0.md`、`chunk-schema.md`；本地派生层 `data/cleaned/`（`segments.jsonl` 23,530；`chunks.jsonl` 18,364 行、覆盖 103 个不同 `source_id`，2026-12-29 本地实测；`excluded.jsonl` 2,570；`manifest.json`：`input_units` 23,530、`indexed` 17,115、`excluded` 2,570、`duplicate` 204、`merged` 3,641、`chunks` 18,364）；`config/cleaning.yaml`（`term_aliases` 双向别名表：NQ/纳指、ES/标普、OB/订单块、Micro/Macro Time、SSMT/SMT、Kill Zone/KZ 等）；`src/premise_distill/cleaning/retrieval_smoke.py`（`SmokeIndex`、`normalize_text`、`expand_query`、`build_match_query`，FTS5 `tokenize='trigram'` + 短词 LIKE 兜底 + 别名扩展，可复用/扩展）；`scripts/clean_corpus.py`（重建 `data/cleaned/` 的确定性入口）。
- Iteration 3：`knowledge/rules/a-plus-rubric.json`（38 条 rule：AF-1..7、LQ-1..7、TIER-A+/A-/B、IFVG-1..5、CISD-1..5、RISK-1..6、REVIEW-1..5；148 条 citations，`quote` 均 ≤120 字符、合计 3,655 字符）；`knowledge/terminology.md`（22 术语、37 条 citations、793 字符）；公开引文合计 4,448 字符。本迭代引用校验器须把这 185 条既有引用全部判 `valid`。
- 种子：`evals/seed/retrieval_queries.json`（RQ-01…RQ-20，含 `query` 与 `expected_source_ids`）；`evals/seed/citation_cases.json`（CC-01…CC-10：valid 5 条 CC-01…CC-05；invalid 5 条 CC-06 `quote_not_found`、CC-07 `locator_mismatch`、CC-08 `quote_from_other_source`、CC-09 `file_source_mismatch`、CC-10 `quote_altered`；`expected_reason` 以「原因码：说明」开头）。
- 语料（只读，`$XINSHEN_CORPUS_DIR`）：文字稿 `distill_20261226/transcripts_fixed/{KEY}.md`（V01/V07/V35/V36/V43 等）；课本 `教学资料/课本/*.md`（`XS-BOOK-09` 第九章实盘案例复盘：9.1 V01、9.2 V02、9.3 V03、9.4 V05、9.5 V35、9.6 V07）；Notion `other_platforms_20261226/notion/*.md`；Discord `distill_20261226/dedupe/discord_xinshen_dedup.jsonl`（按 `id`/`content`）；X `other_platforms_20261226/xinshen_x_tweets.jsonl`（`id`/`text`）；B 站 `other_platforms_20261226/bilibili_dynamics.json`（`items[].id`/`text`/`archive.title`）；小红书 `other_platforms_20261226/xinshen_xiaohongshu_notes.jsonl`（`note_id`/`title`，含 `xsec_token` 字段，禁止读取其值写入任何产物）；官网 `other_platforms_20261226/premisetrading_about.md`。
- 基线：`python3 -m pytest -q` → 98 passed（8 个测试文件：test_audit_corpus / test_cleaning / test_cleaning_ablation / test_email_scan / test_eval_schema / test_repo_hygiene / test_rules_knowledge / test_seed_evals）；`data/index.sqlite` 尚未生成（本地派生、gitignored）；分支 `iter/ITER-20261229-04-retrieval-citations`（基于 main `f61bf74`）。

## 4. 数据契约（冻结）

### 4.1 `src/premise_distill/retrieval/`（检索包）与 `data/index.sqlite`（本地索引）

- 包结构：`src/premise_distill/retrieval/__init__.py` 必须导出 `RetrievalIndex`（可再拆子模块）；仅允许 Python 标准库与 PyYAML（`import yaml`），可复用 `premise_distill.cleaning`（如 `retrieval_smoke.expand_query` / `normalize_text`）；禁止网络/LLM 模块（`socket`、`urllib`、`http`、`requests`、`httpx`、`openai` 等）。
- `RetrievalIndex` 公开 API（冻结）：
  - `@classmethod build(cls, cleaned_dir, out_path, config_path, manifest_path=None) -> dict`：读 `<cleaned_dir>/chunks.jsonl`（逐行 JSON），从 `config_path`（YAML）读 `term_aliases`，从 `manifest_path`（默认 `knowledge/source_manifest.json`）读 `sources`/`missing`；逐 chunk 校验：`chunk_id`、`source_id`、`file`、`locator`、`text_index` 均存在且为非空字符串；`chunk_id` 唯一；`source_id` ∈ manifest `sources` 且 ∉ manifest `missing`；`file` == 该来源 `path` 的 basename；任一违反即报错（`ERROR:` 或异常），不得留下无效索引。返回 `{"chunks": int, "sources": int, "index_digest": str}`（`sources` = chunk 中不同 `source_id` 数）。索引写入 `out_path`（SQLite）。
  - `@classmethod open(cls, index_path, config_path=None) -> RetrievalIndex`：打开索引；别名表默认取索引 `meta.term_aliases`，若传入 `config_path` 则从该 YAML 重读 `term_aliases` 覆盖。
  - `search(self, query, limit=5) -> list[dict]`：返回至多 `limit` 条命中，按 `score` 降序、并列按 `chunk_id` 升序；每条命中 `{"rank": int（1-based 连续）, "chunk_id": str, "source_id": str, "file": str, "locator": str, "score": float ≥ 0}`；`chunk_id` 不重复；`query` 为空/纯空白或 `limit <= 0` → `[]`；确定性（同一查询两次结果相同）。命中只来自 `text_index`（严禁使用 `text_raw`，不返回任何 chunk 正文）；检索 = FTS5 trigram 候选 + `term_aliases` 双向扩展（语义同 `retrieval_smoke.expand_query`：查询含别名键或别名值时整组展开）+ 短词兜底（<3 字符的词/别名须能命中，可用 LIKE 或等价实现）。
- SQLite `meta` 表：`CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)`；必含键：
  - `schema_version` = `"1.0"`
  - `chunks` = 字符串化的 chunk 总数
  - `sources` = 字符串化的不同 `source_id` 数
  - `index_digest` = 64 位小写 hex，冻结公式：
    - 取 `data/cleaned/chunks.jsonl` 全部 chunk，按 `chunk_id` 升序（Python 字符串序）排序；
    - 每行 `line = chunk_id + "\t" + source_id + "\t" + file + "\t" + locator + "\t" + sha256(text_index.encode("utf-8")).hexdigest()`；
    - `index_digest = sha256("\n".join(lines).encode("utf-8")).hexdigest()`（无末尾换行）。
  - `term_aliases` = `config` 中 `term_aliases` 对象的 JSON 字符串（至少含 `NQ` 组含 `纳指`、`SSMT` 组含 `SMT`）。
- `data/index.sqlite` 为本地派生文件：`.gitignore` 已含 `/data/` 与 `*.sqlite`；不得提交、不得出现在 `git ls-files --cached --others --exclude-standard` 的待提交集合中。

### 4.2 `scripts/build_index.py`（CLI）

- 参数（均有默认值）：`--cleaned`（默认 `data/cleaned`）、`--out`（默认 `data/index.sqlite`）、`--config`（默认 `config/cleaning.yaml`）、`--manifest`（默认 `knowledge/source_manifest.json`）。
- 行为：调用 `RetrievalIndex.build`；成功时退出码 0，stdout 须含逐行 `key=value`：`chunks=<int>`、`sources=<int>`、`index_digest=<64hex>`，另可含 `out=<路径>`；失败时 stderr 打印 `ERROR:` 行并退出非 0（缺文件、JSON 非法、违反 §4.1 任一校验）。
- 确定性：同一输入两次运行，`chunks`/`sources`/`index_digest` 相同；仅标准库 + PyYAML。

### 4.3 `evals/retrieval_golden.json`（黄金集）

顶层对象：`schema_version` = `"1.0"`、`name`（非空，建议 `"retrieval_golden"`）、`version`（非空）、`description`（非空）、`source_seed` = `"evals/seed/retrieval_queries.json"`、`top_k` = 5、`recall_threshold` = 0.90、`positive_cases`（数组，恰 20 条）、`negative_cases`（数组，≥5 条）。

- `positive_cases[]`：`id` 为 `RQ-01`…`RQ-20` 且与种子一一对应、不重复；`query` 与种子逐字一致；`expected_source_ids` 与种子集合一致（非空），且每项 ∈ manifest `sources`、∉ manifest `missing`。可另附 `notes` 等说明字段。
- `negative_cases[]`：`id` 匹配 `^RN-\d{2}$` 且唯一；`kind` ∈ {`missing_source`, `nonexistent_source`, `off_topic`, `cross_system`}；`query` 非空；`forbidden_source_ids` 为字符串数组（可空）；`note` 可选。
- 负例覆盖（冻结）：至少 1 条 `missing_source`（其 `forbidden_source_ids` 非空且全部 ∈ manifest `missing`）；所有 `missing_source` 的 `forbidden_source_ids` 并集覆盖 ≥2 个不同的 manifest `missing` ID；至少 1 条 `nonexistent_source`（其 `forbidden_source_ids` 含 ≥1 个不在 manifest `sources` 也不在 `missing` 的 ID，如 `XS-V99`）；至少 1 条 `off_topic` 或 `cross_system`（离题/非本体系话题）；负例不得把 manifest 真实来源列为 `forbidden_source_ids`（除 `missing_source` 外的 `forbidden` 避免误伤）。
- 含义：正例期望「top-5 命中任一 `expected_source_ids`」；负例期望「不返回编造来源（不在 manifest `sources` 或 ∈ `missing`）且不返回 `forbidden_source_ids`」。

### 4.4 `evals/run_retrieval_eval.py`（CLI）与 `evals/results/retrieval-v0.json`

- 参数（均有默认值）：`--golden evals/retrieval_golden.json`、`--index data/index.sqlite`、`--cleaned data/cleaned`、`--manifest knowledge/source_manifest.json`、`--config config/cleaning.yaml`、`--out evals/results/retrieval-v0.json`，可选 `--search-limit`（默认 50，须 ≥ `top_k`）。
- 输入校验：黄金集结构不合法（正例 id 重复/缺 `query`/`expected_source_ids` 为空或含 manifest 外或 `missing` 来源；负例 id/kind 非法、`query` 为空、`forbidden_source_ids` 非法）→ stderr 打印 `ERROR:` 并退出 2。
- 计算口径（冻结）：
  - 经 `RetrievalIndex.open(index, config_path)` 打开索引；读 `chunks.jsonl` 建立 `chunk_id → (source_id, file, locator)` 映射；逐个查询调用 `search(query, limit=search_limit)`。
  - 正例：`hits_all` = 全部返回命中；`top_hits` = 前 `top_k` 条映射为 `{"rank", "chunk_id", "source_id", "score"}`（`score` 保留 6 位小数）；`top_source_ids` = `top_hits` 的 `source_id` 去重保序；`hit` = `bool(set(expected_source_ids) & set(top_source_ids))`。
  - 命中解析：对正例与负例返回的每一条命中，检查 `source_id` ∈ manifest `sources` 且 ∉ `missing`、`chunk_id` ∈ chunks 且 chunks 行 `source_id` 与命中一致；任一不满足计 `unresolved`；`source_id` ∈ `missing` 另计 `missing_source_hits`。
  - 负例：`top_hits`/`top_source_ids` 同正例；`fabricated_source_ids` = 该查询**全部返回命中**中 `source_id` ∉ manifest `sources` 或 ∈ `missing` 的去重升序列表；`forbidden_hit` = 任一返回命中的 `source_id` ∈ 该负例 `forbidden_source_ids`。
  - 聚合：`queries` = 正例数（20）；`hits` = `hit` 为 true 的正例数；`recall_at_5` = `round(hits / queries, 4)`；`threshold_recall_at_5` = 黄金集 `recall_threshold`；`threshold_met` = `recall_at_5 >= threshold_recall_at_5`；`source_resolution` = `{"hits_checked": int（正例+负例全部返回命中数）, "unresolved": int, "missing_source_hits": int, "percent_resolved": round(100 * (hits_checked - unresolved) / hits_checked, 2)（hits_checked=0 时为 0.0）}`；`negatives` = `{"queries": 负例数, "fabricated_source_count": 各负例 fabricated_source_ids 长度之和, "forbidden_source_hit_cases": forbidden_hit 为 true 的负例数, "passed": fabricated_source_count == 0 且 forbidden_source_hit_cases == 0}`。
  - 退出码：`threshold_met` 且 `unresolved == 0` 且 `missing_source_hits == 0` 且 `negatives.passed` → 0，否则 1。
- 输出 JSON（`--out`；`json.dumps(doc, ensure_ascii=False, indent=2) + "\n"`，确定性、两次运行字节一致、无时间戳）顶层键（冻结）：
  - `schema_version` = `"1.0"`、`baseline_id` = `"retrieval-v0"`、`queries`、`top_k`、`hits`、`recall_at_5`、`threshold_recall_at_5`、`threshold_met`；
  - `index`: `{"index_digest": <64hex 取自索引 meta>, "chunks": int, "sources": int}`（与索引 meta 及 `chunks.jsonl` 一致）；
  - `source_resolution`: `{"hits_checked", "unresolved", "missing_source_hits", "percent_resolved"}`；
  - `negatives`: `{"queries", "fabricated_source_count", "forbidden_source_hit_cases", "passed"}`；
  - `results`: 20 个 `{"id", "top_source_ids", "top_hits": [{"rank", "chunk_id", "source_id", "score"}], "hit"}`（顺序同黄金集）；
  - `negative_results`: 每个 `{"id", "kind", "top_source_ids", "fabricated_source_ids", "forbidden_hit"}`。
- 内容红线（机检）：结果 JSON 递归不得出现键 `text`、`text_raw`、`text_index`、`quote`、`content`、`query`；不得有长度 >300 的字符串；不得含语料原文或查询原文。
- `evals/results/retrieval-v0.json` 入库（受控），须与复跑输出字节一致。

### 4.5 `src/premise_distill/citations.py`（引用校验器，只读，仅标准库）

- 公开 API：`CitationValidator(manifest_path, corpus_dir)`；`.validate(citation) -> dict`，返回至少含 `verdict` ∈ {`"valid"`, `"invalid"`} 与 `reason_code`（valid 时为 `"ok"`；invalid 时为下述 11 个原因码之一）；可另带 `detail` 等说明字段。不写任何文件、不联网。
- 文本归一化（冻结）：`normalize(s)` = 删除 `\u200b\u200c\u200d\ufeff` 后再删除全部 `\s`（等价 `re.sub(r"\s+", "", s.translate(ZW))`）；`quote` 经 `normalize` 为空 → `empty_field`。
- 判定顺序与原因码（冻结，按序短路）：
  1. `empty_field`：`source_id`/`file`/`locator`/`quote` 任一缺失、非字符串、`strip()` 后为空，或 `quote` 归一化后为空；
  2. `missing_source`：`source_id` ∈ manifest `missing`；
  3. `unknown_source`：`source_id` ∉ manifest `sources`；
  4. `bad_file`：`file` 以 `/` 或 `~` 开头、以 Windows 盘符 `X:` 开头、含 `\`，或任一路径段为 `..`；
  5. `file_source_mismatch`：`file` ≠ 该来源 manifest `path` 的 basename 且 ≠ manifest `path`；
  6. `source_file_missing`：`$XINSHEN_CORPUS_DIR/<manifest path>` 不存在或不可读；
  7. `bad_locator`：`locator` 不匹配该来源 `type` 的语法（见下）；
  8. `locator_mismatch`：locator 无法定位（时间码 / 消息 ID / 标题 / 行号越界或不匹配，或 `@char` 越界）；
  9. `valid`（`reason_code="ok"`）：`normalize(quote)` 是 `normalize(region)` 的子串；
  10. `locator_mismatch`：`normalize(quote)` 是定位源**整源文本**归一化后的子串（引文在源内但不在 locator 区域）；
  11. `quote_from_other_source`：`normalize(quote)` 是其它任一 manifest `sources`（非本 `source_id`）整源文本归一化后的子串；
  12. `quote_altered`：定位源整源文本按 `[。！？!?；;\n]+` 切句并归一化后，存在长度 ≥4 的句子 `s` 使 `difflib.SequenceMatcher(None, normalize(quote), s).ratio() >= 0.70`；
  13. `quote_not_found`：其余。
- 整源文本口径：`video_transcript` = 各 `[hh:mm:ss]` 段正文（`strip()` 后）以 `\n` 连接；`textbook`/`notion_page`/`official_website` = 源文件全文；`discord_dedup` = 该消息 `content`；`x_tweets` = 该推文 `text`；`bilibili_dynamics` = `text`（非空）否则 `archive.title`；`xiaohongshu_notes` = `title`。
- locator 语法与区域（冻结；`–` 为 U+2013，兼容 ASCII `-`）：
  - `video_transcript`：`^\[(hh:mm:ss)(?:[–-](hh:mm:ss))?\](?: @char:(\d+)[–-](\d+))?$`。按 `cleaning/parse.py` 的 `^\[(\d{2}):(\d{2}):(\d{2})\]\s?(.*)$` 解析 `transcripts_fixed/<KEY>.md` 得段列表 `(时间码, 正文.strip())`；`t1` 须为某段起始时间码；`t2`（若有）须为某段起始时间码且段索引 ≥ `t1` 索引；有 `@char:a–b` 时须 `0 ≤ a < b ≤ len(seg[t1].text)`，`region = seg[t1].text[a:b]`（半开区间）；无 `@char` 时 `region = "\n".join(seg[i1..i2].text)`。时间码或 char 越界 → `locator_mismatch`。
  - `textbook` / `notion_page`：`^§(.+?)\s+L(\d+)(?:-L(\d+))?$`（L 区间必填）；`official_website`：`^§(.+?)(?:\s+L(\d+)(?:-L(\d+))?)?$`（L 可选）。行号 1-based 闭区间 `[a, b]`，须 `1 ≤ a ≤ b ≤ 文件行数`，`region` = 第 a..b 行以 `\n` 连接；`L<b>` 缺省时 `b = a`。标题解析：收集源文件中 `^#{1,6}\s+(.+?)\s*$` 的标题行（行号、文本），标题与 locator `§` 后文本均做归一化 `H`/`T`（转小写，仅保留 ASCII 字母数字与 CJK 统一表意文字 `\u3400-\u4dbf\u4e00-\u9fff`）；若行号 `≤ a` 的标题中存在 `T == H 或 T.startswith(H) 或 H.startswith(T)` 则标题匹配；无匹配标题：`textbook`/`notion_page` → `locator_mismatch`；`official_website` 且无 L 时，若 `H` 非空且为整文件归一化文本的子串，则 `region` = 全文，否则 `locator_mismatch`。`official_website` 有 L 区间时按 `textbook` 规则（标题匹配失败 → `locator_mismatch`）。
  - `discord_dedup`：`^@([A-Za-z0-9_-]+)(?: @char:(\d+)[–-](\d+))?$`；按 JSONL 行 `id` 字段（字符串化比较）匹配，正文 = `content`（须为 str）；`@char:a–b` 须 `0 ≤ a < b ≤ len(content)`，`region = content[a:b]`；无 `@char` 时 `region = content`；找不到 id → `locator_mismatch`。
  - `x_tweets` / `bilibili_dynamics` / `xiaohongshu_notes`：同 `@<id>` 语法（`@char` 可选，半开区间）；`x_tweets` 按 JSONL 行 `id` 匹配 `text`；`bilibili_dynamics` 按 `items[].id` 匹配（`text` 非空用 `text`，否则 `archive.title`）；`xiaohongshu_notes` 按 `note_id` 匹配 `title`；找不到 → `locator_mismatch`。
  - 其它未列 type 或 locator 语法不符 → `bad_locator`。
- CLI（`python3 -m premise_distill.citations`，`PYTHONPATH=src` 或包安装后可运行）：`--cases`（默认 `evals/seed/citation_cases.json`）、`--manifest`（默认 `knowledge/source_manifest.json`）、`--corpus`（默认 `$XINSHEN_CORPUS_DIR`）、`--out`（可选，写 JSON 报告）。`--corpus` 缺失/不存在 → stderr `ERROR:` + 退出 2。期望原因码：`expected_verdict=="valid"` → `"ok"`；否则取 `expected_reason` 全角冒号 `：` 前的前缀。stdout 每条用例一行 `"{id} verdict={verdict} reason={reason_code} expected={expected_verdict}/{expected_reason_code} match=true|false"`，末行 `cases={total} matched={matched}/{total}`；退出码 0 当且仅当 `matched == total`，否则 1。`--out` 报告 JSON（`ensure_ascii=False, indent=2` + `\n`）：`{"schema_version": "1.0", "cases": [{"id", "verdict", "reason_code", "expected_verdict", "expected_reason_code", "match"}], "total", "matched"}`。
- 验收锚点：`evals/seed/citation_cases.json` 10/10 匹配（5 valid：ok；5 invalid：`quote_not_found`、`locator_mismatch`、`quote_from_other_source`、`file_source_mismatch`、`quote_altered`）；`knowledge/rules/a-plus-rubric.json` 148 条 + `knowledge/terminology.md` 37 条既有 citations 全部 `valid/ok`（185/185）。

### 4.6 `docs/evals/retrieval-baseline.md`（≥40 行）

- 必需二级标题：`## 方法`、`## 复现命令`、`## 结果`、`## 阈值`、`## 局限`。
- 必须出现：`不构成投资建议`、`recall@5`、`0.90`、`100%`、`20`、`FTS5`、`build_index.py`、`run_retrieval_eval.py`、`$XINSHEN_CORPUS_DIR`、`向量`或`rerank`或`LLM`（局限说明）、`负例`或`negative`。
- 数字一致（机检）：`recall@5` 的两位小数值（如 `1.00`）、`<hits>/20`、结果 JSON `index.index_digest` 的 64 位全文均须与 `evals/results/retrieval-v0.json` 实测一致；阈值写明 `0.90` 与 `100%` 来源解析要求。
- 不得含本机绝对路径（WSL 挂载路径、`$HOME` 路径或 Windows 盘符路径）；不得贴语料原文长串或成段引文；只写聚合数字、方法、命令与局限。

### 4.7 `knowledge/cases/*.md`（3–5 张案例卡）

- 文件与元数据：文件名 `CASE-<大写字母/数字/连字符>.md`，`stem == case_id`；首行 `# <case_id> <标题>`；含单行 `- case_id: <case_id>`；≥30 行；含「不构成投资建议」。
- 必需二级标题（按序，标题文本精确）：`## 场景` → `## 小新神体系解读` → `## 对应规则` → `## 教训` → `## 引用`；`## 引用` 必须为最后一节。
- 正文（`## 引用` 之前）：所有形如 `rule_id` 的 token（`TIER-A+`/`TIER-A-`/`TIER-B`/`AF-n`/`LQ-n`/`IFVG-n`/`CISD-n`/`RISK-n`/`REVIEW-n`）必须 ∈ `knowledge/rules/a-plus-rubric.json` 的 `rule_id` 集合；`## 对应规则` 内须含 ≥2 个有效 `rule_id`；全部案例卡合计不同 `rule_id` ≥4 个；`## 小新神体系解读` 与 `## 教训` 各须 ≥1 个列表项（`- `、`* ` 或 `N. `），且每个列表项含 ≥1 个 `[Cn]` 标记；正文中每个 `[Cn]` 必须在该卡 `## 引用` 中定义，反之每个定义的引用 id 必须在正文被至少引用一次。
- `## 引用`：恰含 1 个 ```` ```json ```` 围栏数组块；每张卡 ≥3 条；每项 `{"id": "C<n>", "source_id", "file", "locator", "quote"}`：`id` 匹配 `^C\d+$` 且卡内唯一；`source_id` ∈ manifest `sources` 且 ∉ `missing`；`file` == manifest `path` 的 basename；`quote` 非空、Python `len` ≤120 字符；citation 须经 `CitationValidator` 回查 `$XINSHEN_CORPUS_DIR` 判 `valid/ok`（100%）。
- 覆盖与预算（冻结）：全部案例卡合计不同 `source_id` ≥4、来源 `type` ≥2；至少 1 条 `XS-BOOK-09`（课本第九章）引用；至少 1 条 `video_transcript` 引用；≥2 张案例卡的标题或 `## 场景` 提及 `V01`/`V35`/`V07`（如 `V01`、`V35`、`V07` 标识）；案例卡 `quote` 总字符 ≤3000；与规则库 + 术语表公开引文合计 ≤12000（现状 4,448）。
- 体系隔离：全文不得出现 Keyshotvv / 温温（否定语境边界说明除外，同行或上下 1 行含 `禁止|严禁|不得|不混|不做|不采用|仅收|排除|外部知识|体系边界|非本体系`）；内容只限小新神 Premise Trading（NQ/ES 日内 ICT）体系，素材以《课本》第九章（9.1 V01、9.4 V05、9.5 V35、9.6 V07 等）与视频 V01/V35/V07 为主；不引入通用 ICT 知识冒充小新神观点；`quote` 不得含 §2 禁用词。

### 4.8 `tests/`（新增测试）

- 通用：三个新测试文件只用 `tmp_path` 合成 fixture，不读真实语料、不依赖 `$XINSHEN_CORPUS_DIR`（该变量未设置或指向不存在目录时均须通过）；合成内容不得复制真实语料原文；原有 8 个测试文件与 98 个测试不得回归；`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` 总数 ≥119。
- `tests/test_citations.py`（`pytest tests/test_citations.py -q` passed ≥8）：合成 manifest + 合成源文件（md / 文字稿 / Discord JSONL）测 `CitationValidator`：三类来源的 valid；空白与零宽字符归一化；`empty_field`、`unknown_source`、`missing_source`、`bad_file`、`file_source_mismatch`、`source_file_missing`、`bad_locator`、`locator_mismatch`、`quote_from_other_source`、`quote_altered`、`quote_not_found` 全部原因码（文件内须出现这 10 个种子相关码字面量：`quote_not_found`、`locator_mismatch`、`quote_from_other_source`、`file_source_mismatch`、`quote_altered`、`missing_source`、`unknown_source`、`bad_file`、`bad_locator`、`empty_field`）；`python3 -m premise_distill.citations` CLI 在合成 cases 上退出 0 且 `matched=N/N`、翻转一条期望后退出非 0；对真实 `evals/seed/citation_cases.json` 的静态结构检查（10 条、id CC-01…CC-10、四字段、`expected_verdict`/`expected_reason` 齐全，不读语料）。
- `tests/test_retrieval.py`（passed ≥8，文件内须出现 `RetrievalIndex`、`index_digest`、`recall_at_5` 与 `negative` 或 `负例`）：合成 cleaned 目录 + manifest 调 `RetrievalIndex.build` 并独立验算 `index_digest` 公式；`open` + `search` 命中字段/`rank` 连续/score 降序/无重复/确定性；只索引 `text_index`（`text_raw` 含独有词时用该词检索不得命中）；别名扩展（`text_index` 只含「纳指」时查 `NQ` 命中）；空/空白查询与 `limit<=0` 返回 `[]`；`scripts/build_index.py` CLI 子进程：stdout 摘要键、两次构建摘要一致、拒绝未知/缺稿 `source_id`、缺 `text_index`、重复 `chunk_id`（exit 非 0）；`evals/run_retrieval_eval.py` 在合成 golden + 合成索引上：输出含 `recall_at_5`/`hits`/`threshold_met`/`source_resolution`/`negatives`、负例 `fabricated_source_ids == []`、两次输出字节一致、阈值不达标或 golden 非法时 exit 非 0。
- `tests/test_cases_knowledge.py`（passed ≥5，文件内须出现 `cases`、`quote`、`a-plus-rubric`）：对真实 `knowledge/cases/*.md`、`knowledge/rules/a-plus-rubric.json`、`knowledge/source_manifest.json` 做静态检查（3–5 张、文件名/case_id、行数、五个二级标题与顺序、`[Cn]` 标记双向一致、列表项含 `[Cn]`、`rule_id` ⊆ rubric、引用四字段/≤120/`file`=basename/`source_id` ∈ manifest 非 missing、覆盖与预算、体系隔离），**不读 `$XINSHEN_CORPUS_DIR`、不调用 `CitationValidator` 读语料**（真实回源在 C6/QA 执行）；并用 `tmp_path` 合成反例验证自检函数/断言（至少：列表项缺 `[Cn]`、`quote` 超 120 字符、未知 `rule_id`、引用 `missing` 来源各 1 例）。

## 5. 冻结 AC 表

| AC | 验收标准 | 检查 / 命令 | 阈值 | 证据路径 | 判定人 |
|---|---|---|---|---|---|
| **AC1** 交付物 / CLI / 依赖 / 数据隔离 | ① §1 表 10 个交付物文件齐备（含 `src/premise_distill/retrieval/__init__.py`、`scripts/build_index.py`、`src/premise_distill/citations.py`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`docs/evals/retrieval-baseline.md`、`evals/results/retrieval-v0.json`、`tests/test_citations.py`、`tests/test_retrieval.py`、`tests/test_cases_knowledge.py`）且 `knowledge/cases/` 至少 1 张 `.md`；② 检索包、`citations.py`、`build_index.py`、`run_retrieval_eval.py` 仅导入标准库 + `yaml` + `premise_distill`，无网络/LLM 模块；③ `build_index.py --help` 含 `--cleaned`/`--out`/`--config`/`--manifest`；`run_retrieval_eval.py --help` 含 `--golden`/`--index`/`--cleaned`/`--manifest`/`--config`/`--out`；`python3 -m premise_distill.citations --help` 含 `--cases`/`--manifest`/`--corpus`/`--out` 且退出 0；④ `from premise_distill.retrieval import RetrievalIndex` 与 `from premise_distill.citations import CitationValidator` 可导入；⑤ `git check-ignore -q data/index.sqlite` 为 0；⑥ 待提交文件集合（`git ls-files --cached --others --exclude-standard`）无 `data/`、`private/`、`*.sqlite/.db`、媒体、`transcripts*/corpus/cleaned/raw` 目录、含 `token` 片段路径、含 `@` 路径。 | C1 | `files` 齐全；`pending` 0 违规 | C1 输出；`docs/testing/ITER-20261229-04-retrieval-citations-raw/` | QA `qa-iter4` 执行；Leader 终验 |
| **AC2** 索引构建 / API / 确定性 | ① `scripts/build_index.py --cleaned data/cleaned --out data/index.sqlite --config config/cleaning.yaml --manifest knowledge/source_manifest.json` 退出 0，stdout 含 `chunks=`/`sources=`/`index_digest=` 且与 `chunks.jsonl` 实测一致；② 独立按 §4.1 公式重算 `index_digest` 与 stdout、SQLite `meta.index_digest` 一致（64 位小写 hex）；③ `meta` 含 `schema_version="1.0"`、`chunks`、`sources`、`index_digest`、`term_aliases`（含 `NQ→纳指`、`SSMT→SMT`）；④ 两次重建摘要一致；⑤ `RetrievalIndex.open(...).search(q, limit=5)` 命中 ≤5、字段齐全（rank/chunk_id/source_id/file/locator/score）、rank 连续、score 非负降序、不重复、两次一致、source/file/locator 与 chunks 一致、无 missing/编造来源、空白查询与 `limit=0` 返回 `[]`；⑥ 合成 cleaned 目录：`RetrievalIndex.build` 返回值符合契约、`open` 后直查与别名短词（`NQ→纳指`）均命中；`build_index.py` 拒绝未知 `source_id`、缺 `text_index`、重复 `chunk_id`（exit 非 0）。 | C2 | `build exit 0`；`index_digest` 与独立计算一致；`meta` 键齐；重跑摘要一致；合成拒绝 3/3 | C2 输出；`data/index.sqlite`（本地）；`scripts/build_index.py` | QA 执行；Leader 终验 |
| **AC3** 黄金集 / 评测脚本 / 基线结果 | ① 黄金集结构：`schema_version="1.0"`、`name`/`version`/`description` 非空、`source_seed="evals/seed/retrieval_queries.json"`、`top_k=5`、`recall_threshold=0.90`、`positive_cases` 恰 20 条且 id/`query`/`expected_source_ids` 与种子一致、期望来源 ∈ manifest 真实来源；② `run_retrieval_eval.py` 在真实索引上两次运行输出字节一致，且与落盘 `evals/results/retrieval-v0.json` 字节一致；③ 结果 JSON 顶层键齐（`schema_version`、`baseline_id="retrieval-v0"`、`queries=20`、`top_k=5`、`hits`、`recall_at_5`、`threshold_recall_at_5=0.90`、`threshold_met=true`、`index`、`source_resolution`、`negatives`、`results`、`negative_results`）；④ `results` 20 条、`top_source_ids` = `top_hits` 去重保序、`hit` 与期望一致、重算 `hits` 与 `recall_at_5` 一致且 `recall@5 ≥ 0.90`；⑤ 命中 100% 解析到 manifest 真实来源：`source_resolution.unresolved=0`、`missing_source_hits=0`、`percent_resolved=100.0`、`hits_checked>0`，每个 `top_hit.chunk_id` ∈ chunks 且 source 一致；⑥ `index.index_digest`/`chunks`/`sources` 与索引 meta 及 `chunks.jsonl` 一致；⑦ 结果递归无禁用键（`text`/`text_raw`/`text_index`/`quote`/`content`/`query`）与 >300 字符字符串；⑧ `evals/results/retrieval-v0.json` 在待提交文件集合。 | C3 | `recall_at_5 ≥ 0.90`；`unresolved=0`；`percent_resolved=100.0`；两跑字节一致 | C3 输出；`evals/retrieval_golden.json`；`evals/results/retrieval-v0.json` | QA 执行；Leader 终验 |
| **AC4** 负例 / 不编造来源 | ① 黄金集 `negative_cases ≥ 5`，id 匹配 `^RN-\d{2}$` 唯一，`kind` ∈ {`missing_source`,`nonexistent_source`,`off_topic`,`cross_system`}，`query` 非空，`forbidden_source_ids` 为字符串数组；② 覆盖：含 `missing_source`（forbidden 非空且 ⊆ manifest `missing`，并集覆盖 ≥2 个不同 missing ID）、含 `nonexistent_source`（含 ≥1 个不在 manifest sources/missing 的 ID）、含 `off_topic` 或 `cross_system`；③ 结果 `negatives.queries` = 负例数、`fabricated_source_count=0`、`forbidden_source_hit_cases=0`、`passed=true`；④ `negative_results` 逐条：`kind` 一致、`top_source_ids` ≤5 无重复且全为 manifest 真实来源、`fabricated_source_ids=[]`、`forbidden_hit=false`、与 `forbidden_source_ids` 无交集；⑤ `chunks.jsonl` 无 missing/非 manifest 来源；⑥ 独立经 `RetrievalIndex.open` 对 20 条正例与全部负例以 `limit=50` 复跑：不得返回编造/缺稿/禁止来源。 | C4 | `negative_cases ≥ 5`；缺失 ID 覆盖 ≥2；`fabricated_source_count=0`；`forbidden_source_hit_cases=0`；独立复跑 0 违规 | C4 输出；`evals/retrieval_golden.json`；`evals/results/retrieval-v0.json` | QA 执行；Leader 终验 |
| **AC5** 引用校验器 | ① `python3 -m premise_distill.citations --cases evals/seed/citation_cases.json --manifest knowledge/source_manifest.json --corpus "$XINSHEN_CORPUS_DIR" --out <tmp>` 退出 0，stdout 含 `matched=10/10`；② `--out` JSON：`schema_version="1.0"`、`total=10`、`matched=10`，逐条 `verdict`/`reason_code`/`expected_verdict`/`expected_reason_code`/`match=true`，invalid 原因码覆盖 `quote_not_found`、`locator_mismatch`、`quote_from_other_source`、`file_source_mismatch`、`quote_altered`；③ 翻转一条期望后 CLI 退出非 0；④ `CitationValidator` 对 `a-plus-rubric.json` 148 条与 `terminology.md` 37 条既有 citations 全部 `valid/ok`（185/185）；⑤ 合成语料 16 探针（4 valid 含空白/零宽归一化与 md/video/discord 三类；12 invalid 覆盖 `empty_field`、`unknown_source`、`missing_source`、`bad_file`、`file_source_mismatch`、`source_file_missing`、`bad_locator`、`locator_mismatch`（引文在源内但不在区域 / 时间码不存在）、`quote_from_other_source`、`quote_altered`、`quote_not_found`）全部符合期望 verdict + reason_code。 | C5 | `seed 10/10`；`rules 148/148`；`terms 37/37`；`probes 16/16` | C5 输出；`src/premise_distill/citations.py`；`docs/testing/ITER-20261229-04-retrieval-citations-raw/` | QA 执行；Leader 终验 |
| **AC6** 案例卡 | ① `knowledge/cases/*.md` 3–5 张，文件名 `CASE-*` 且 stem = `case_id`、首行 `# <case_id> ...`、含 `- case_id:` 行、≥30 行、含「不构成投资建议」；② 五个二级标题齐全且顺序正确、`## 引用` 最后；③ 正文 `rule_id` 全部 ∈ rubric、`## 对应规则` ≥2 个、跨卡去重 ≥4 个；`## 小新神体系解读` 与 `## 教训` 各 ≥1 列表项且每项含 `[Cn]`，`[Cn]` 与引用定义双向一致；④ 每卡 `## 引用` 恰 1 个 JSON 数组块、≥3 条，四字段齐全、`id` 唯一 `^C\d+$`、`source_id` ∈ manifest ∉ missing、`file` = basename、`quote` ≤120 字符；⑤ 覆盖：跨卡不同 `source_id` ≥4、`type` ≥2、含 `XS-BOOK-09` 与 `video_transcript`、≥2 卡标题/场景含 `V01`/`V35`/`V07`；⑥ 预算：案例卡 `quote` 总字符 ≤3000，与规则库+术语表合计 ≤12000；⑦ 体系隔离（Keyshotvv/温温 仅允许否定语境）；⑧ 全部案例卡引用经 `CitationValidator` 回查 `$XINSHEN_CORPUS_DIR` 判 `valid/ok` 100%。 | C6 | `cards ∈ [3,5]`；引用回查 100% valid；预算达标；覆盖达标 | C6 输出；`knowledge/cases/*.md` | QA 执行；领域审校复核；Leader 终验 |
| **AC7** 基线文档 | ① `docs/evals/retrieval-baseline.md` ≥40 行，含二级标题 `## 方法`、`## 复现命令`、`## 结果`、`## 阈值`、`## 局限`；② 含 `不构成投资建议`、`recall@5`、`0.90`、`100%`、`20`、`FTS5`、`build_index.py`、`run_retrieval_eval.py`、`$XINSHEN_CORPUS_DIR`、`向量`/`rerank`/`LLM`、`负例`/`negative`；③ 文档中的 `recall@5` 两位小数值、`<hits>/20`、`index_digest` 全文与 `evals/results/retrieval-v0.json` 一致；④ 无本机绝对路径（WSL 挂载路径、`$HOME` 路径或 Windows 盘符路径）；不含语料原文长串/成段引文。 | C7 | 行数 ≥40；关键数字与结果 JSON 一致；0 本机路径 | C7 输出；`docs/evals/retrieval-baseline.md` | QA 执行；合规审校复核；Leader 终验 |
| **AC8** 测试 | ① `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` 退出 0 且 passed ≥119；② 原有 8 个测试文件均存在且合计 passed ≥98；③ `tests/test_citations.py` ≥8、`tests/test_retrieval.py` ≥8、`tests/test_cases_knowledge.py` ≥5 且各自退出 0；④ 三个新测试在 `XINSHEN_CORPUS_DIR` 指向不存在目录时仍退出 0；⑤ 关键字覆盖：`test_citations.py` 含 10 个原因码字面量，`test_retrieval.py` 含 `RetrievalIndex`/`index_digest`/`recall_at_5` 与 `negative` 或 `负例`，`test_cases_knowledge.py` 含 `cases`/`quote`/`a-plus-rubric`。 | C8 | `total_passed ≥ 119`；`orig_passed ≥ 98`；`new ≥ 8/8/5`；hostile env 通过 | C8 输出；`docs/testing/ITER-20261229-04-retrieval-citations-test-report.md` | QA 执行；Leader 终验 |
| **AC9** 合规扫描 / 审校证据 | ① 公开交付物合规扫描 0 违规（范围与规则见 §2：本机路径、个人邮箱、凭据/私钥、`xsec_token` 取值、禁用词；JSON 按数组对象/顶层对象分别判断），扫描含 `knowledge/cases/`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`；② 案例卡体系隔离 0 违规；③ QA 证据（审校完成后终态检查）：`docs/testing/ITER-20261229-04-retrieval-citations-test-report.md` ≥20 行、含「通过」与 `AC1`…`AC9`，`docs/testing/ITER-20261229-04-retrieval-citations-raw/` 至少 1 个文件；④ 领域审校 `docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md` ≥20 行、含「通过」、最终「驳回：0」、每张案例卡一行同时含 case_id 与「通过」；⑤ 合规审校 `docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md` ≥20 行、含「通过」、最终驳回为 0（如有驳回行）；⑥ `evals/results/retrieval-v0.json`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py` 在待提交文件集合。 | C9 | `violations=0`；QA/审校证据齐备（驳回=0） | C9 输出；`docs/testing/ITER-20261229-04-retrieval-citations-test-report.md`；`docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md`；`docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md` | QA 执行（C9 审校后终态复跑）；合规审校复核；Leader 终验 |

### 5.1 逐条检查命令（可直接复制执行）

> 前置：在仓库根执行（脚本自会 `cd` 到 git 根）；已 `export XINSHEN_CORPUS_DIR=<语料只读根目录>`；Python ≥3.10；`python3 -m pytest` 可用。C2 会重建本地 gitignored 的 `data/index.sqlite`（并在临时目录复跑构建）；C2–C8 的临时产物写在系统临时目录；C3 用临时 `--out` 与落盘的 `evals/results/retrieval-v0.json` 比对字节，**不覆写**受控文件；除 `data/index.sqlite`（本地派生）外不改语料与仓库文件。C1–C8 在构建、案例卡与基线文档完成后执行；C9 的 QA/审校证据检查在 `qa-iter4` 报告与两位审校报告落盘后终态复跑。脚本在未导出 `XINSHEN_CORPUS_DIR` 时会给出 `ERR` 并 FAIL（不会崩溃）。C1–C9 各自打印 `ACn PASS/FAIL` 与 `ERR` 行，并以退出码 0/1 返回；脚本整体退出码在任一 C 失败时为 1、全部通过时为 0。

```bash
: "${XINSHEN_CORPUS_DIR:-}"
cd "$(git rev-parse --show-toplevel)" || { echo "ERR 不在 git 仓库内"; exit 2; }
RC=0
# 前置：data/cleaned 缺失且可读语料根存在时，用 Iteration 2 脚本生成（本地派生层，gitignored，不提交）
if [ ! -f data/cleaned/chunks.jsonl ] && [ -n "$XINSHEN_CORPUS_DIR" ] && [ -d "$XINSHEN_CORPUS_DIR" ]; then
  echo "[prep] 生成 data/cleaned（本地派生层，gitignored）"
  python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --out data/cleaned --config config/cleaning.yaml --manifest knowledge/source_manifest.json >/dev/null 2>&1 || echo "ERR clean_corpus.py 失败（C2–C4/C6 将 FAIL）"
fi
# ---- C1 交付物 / CLI / 依赖 / 数据隔离 ----
python3 - <<'PY' || RC=1
import ast, json, os, re, subprocess, sys, pathlib
root = pathlib.Path(".")
e = []
need = ["src/premise_distill/retrieval/__init__.py", "scripts/build_index.py", "src/premise_distill/citations.py",
        "evals/retrieval_golden.json", "evals/run_retrieval_eval.py", "docs/evals/retrieval-baseline.md",
        "evals/results/retrieval-v0.json", "tests/test_citations.py", "tests/test_retrieval.py",
        "tests/test_cases_knowledge.py"]
e += [f"缺 {p}" for p in need if not (root / p).is_file()]
cd = root / "knowledge/cases"
if not cd.is_dir(): e.append("缺 knowledge/cases/")
elif not any(cd.glob("*.md")): e.append("knowledge/cases/ 无 md 案例卡")
py = []
rd = root / "src/premise_distill/retrieval"
if rd.is_dir(): py += sorted(rd.rglob("*.py"))
py += [root / p for p in ["src/premise_distill/citations.py", "scripts/build_index.py", "evals/run_retrieval_eval.py"] if (root / p).is_file()]
mods = set()
for f in py:
    try: t = ast.parse(f.read_text(encoding="utf-8"))
    except SyntaxError as x: e.append(f"语法错误 {f}: {x}"); continue
    for n in ast.walk(t):
        if isinstance(n, ast.Import): mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module: mods.add(n.module.split(".")[0])
pp = (root / "pyproject.toml").read_text(encoding="utf-8").lower() if (root / "pyproject.toml").is_file() else ""
std = set(sys.stdlib_module_names) | {"premise_distill"} | ({"yaml"} if "pyyaml" in pp else set())
e += [f"非标准库/PyYAML 导入 {m}" for m in sorted(mods - std)]
NET = {"socket", "urllib", "http", "ftplib", "smtplib", "telnetlib", "xmlrpc", "requests", "httpx", "aiohttp", "websockets", "openai", "anthropic", "transformers"}
e += [f"网络/LLM 模块 {m}" for m in sorted(mods & NET)]
for s, toks in [("scripts/build_index.py", ["--cleaned", "--out", "--config", "--manifest"]),
                ("evals/run_retrieval_eval.py", ["--golden", "--index", "--cleaned", "--manifest", "--config", "--out"])]:
    if (root / s).is_file():
        r = subprocess.run([sys.executable, s, "--help"], capture_output=True, text=True)
        o = r.stdout + r.stderr
        e += [f"{s} --help 缺 {tk}" for tk in toks if tk not in o]
    else: e.append(f"跳过 {s} --help（文件缺失）")
env = {**os.environ, "PYTHONPATH": str((root / "src").resolve())}
if (root / "src/premise_distill/citations.py").is_file():
    r = subprocess.run([sys.executable, "-m", "premise_distill.citations", "--help"], capture_output=True, text=True, env=env)
    o = r.stdout + r.stderr
    e += [f"citations --help 缺 {tk}" for tk in ["--cases", "--manifest", "--corpus", "--out"] if tk not in o]
    if r.returncode: e.append(f"citations --help 退出码 {r.returncode}")
else: e.append("跳过 citations --help（文件缺失）")
r = subprocess.run([sys.executable, "-c", "from premise_distill.retrieval import RetrievalIndex; from premise_distill.citations import CitationValidator"], capture_output=True, text=True, env=env)
if r.returncode: e.append("公开 API 导入失败: " + (r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "unknown"))
r = subprocess.run(["git", "check-ignore", "-q", "data/index.sqlite"])
if r.returncode: e.append("data/index.sqlite 未被 gitignore")
out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], capture_output=True)
pending = [x for x in out.stdout.decode("utf-8", "ignore").split("\0") if x]
BADP = re.compile(r"^data/|^private/|discord_xinshen_dedup\.jsonl$|(^|/)(transcripts_zh|transcripts_fixed|corpus|raw|media|cleaned)/|\.(mp4|srt|wav|m4a|mp3)$|\.raw\.txt$|\.(sqlite|sqlite3|db)$|(^|/)[^/]*token[^/]*(/|$)|" + re.escape(chr(64)))
e += [f"待提交路径含禁用模式 {f}" for f in pending if BADP.search(f)]
print("AC1", "PASS" if not e else "FAIL", f"files={len(py)} pending={len(pending)}")
[print("ERR", x) for x in e[:60]]
sys.exit(bool(e))
PY
# ---- C2 索引构建 / API / 确定性 ----
python3 - <<'PY' || RC=1
import hashlib, json, re, sqlite3, subprocess, sys, tempfile, pathlib
root = pathlib.Path(".")
e = []
py = sys.executable
chunks_path = root / "data/cleaned/chunks.jsonl"
chunks = []
if not chunks_path.is_file():
    e.append("缺 data/cleaned/chunks.jsonl（本地派生层；导出 XINSHEN_CORPUS_DIR 后先运行 scripts/clean_corpus.py）")
else:
    for line in chunks_path.read_text(encoding="utf-8").splitlines():
        if line.strip(): chunks.append(json.loads(line))
man = json.loads((root / "knowledge/source_manifest.json").read_text(encoding="utf-8"))
SRC = {s["source_id"]: s for s in man.get("sources", [])}
MISS = {m.get("source_id") for m in man.get("missing", [])}
def digest(rows):
    lines = []
    for r in sorted(rows, key=lambda x: str(x.get("chunk_id", ""))):
        th = hashlib.sha256(str(r.get("text_index", "")).encode("utf-8")).hexdigest()
        lines.append("\t".join([str(r.get("chunk_id", "")), str(r.get("source_id", "")), str(r.get("file", "")), str(r.get("locator", "")), th]))
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()
exp_digest = digest(chunks) if chunks else ""
exp_sources = len({r.get("source_id") for r in chunks})
def parse_out(t):
    d = {}
    for k in ("chunks", "sources", "index_digest"):
        m = re.search(rf"(?m)^{k}=(.+)$", t)
        d[k] = m.group(1).strip() if m else None
    return d
bi = root / "scripts/build_index.py"
if bi.is_file() and chunks:
    r = subprocess.run([py, "scripts/build_index.py", "--cleaned", "data/cleaned", "--out", "data/index.sqlite", "--config", "config/cleaning.yaml", "--manifest", "knowledge/source_manifest.json"], capture_output=True, text=True)
    if r.returncode: e.append(f"build_index.py 退出码 {r.returncode}: {(r.stdout + r.stderr).strip()[-240:]}")
    o = parse_out(r.stdout)
    if o["chunks"] != str(len(chunks)): e.append(f"build 输出 chunks={o['chunks']} ≠ {len(chunks)}")
    if o["sources"] != str(exp_sources): e.append(f"build 输出 sources={o['sources']} ≠ {exp_sources}")
    if not (isinstance(o["index_digest"], str) and re.fullmatch(r"[0-9a-f]{64}", o["index_digest"])): e.append(f"build 输出 index_digest 非 64 位小写 hex: {o['index_digest']}")
    elif o["index_digest"] != exp_digest: e.append(f"index_digest {o['index_digest']} ≠ 独立计算 {exp_digest}")
    ip = root / "data/index.sqlite"
    if not ip.is_file(): e.append("未生成 data/index.sqlite")
    else:
        try:
            con = sqlite3.connect(str(ip)); meta = dict(con.execute("SELECT key,value FROM meta").fetchall()); con.close()
        except sqlite3.Error as x:
            meta = {}; e.append(f"data/index.sqlite meta 读取失败: {x}")
        if meta:
            if meta.get("schema_version") != "1.0": e.append(f"meta.schema_version={meta.get('schema_version')} 应为 '1.0'")
            if meta.get("chunks") != str(len(chunks)): e.append(f"meta.chunks={meta.get('chunks')} ≠ {len(chunks)}")
            if meta.get("sources") != str(exp_sources): e.append(f"meta.sources={meta.get('sources')} ≠ {exp_sources}")
            if meta.get("index_digest") != exp_digest: e.append("meta.index_digest 与独立计算不一致")
            ta = meta.get("term_aliases")
            try: ta = json.loads(ta) if isinstance(ta, str) else None
            except Exception: ta = None
            ok_ta = isinstance(ta, dict) and all(isinstance(ta.get(k), list) for k in ("NQ", "SSMT"))
            if not ok_ta or "纳指" not in [str(x) for x in ta.get("NQ", [])] or "SMT" not in [str(x) for x in ta.get("SSMT", [])]:
                e.append("meta.term_aliases 缺失/未含 config 别名（NQ→纳指、SSMT→SMT）")
    with tempfile.TemporaryDirectory() as td:
        outs = []
        for i in (1, 2):
            d = pathlib.Path(td) / f"i{i}.sqlite"
            r2 = subprocess.run([py, "scripts/build_index.py", "--cleaned", "data/cleaned", "--out", str(d), "--config", "config/cleaning.yaml", "--manifest", "knowledge/source_manifest.json"], capture_output=True, text=True)
            if r2.returncode: e.append(f"确定性重跑 #{i} 退出码 {r2.returncode}")
            outs.append(parse_out(r2.stdout))
        if outs[0] != outs[1]: e.append("两次构建输出摘要不一致")
        if outs[0]["index_digest"] != exp_digest: e.append("重跑 index_digest 与独立计算不一致")
else:
    e.append("跳过 build_index 构建（缺脚本或 chunks）")
# --- API 探测（真实索引）---
if chunks and (root / "data/index.sqlite").is_file():
    sys.path.insert(0, str((root / "src").resolve()))
    try:
        from premise_distill.retrieval import RetrievalIndex
        idx = RetrievalIndex.open(str(root / "data/index.sqlite"), config_path=str(root / "config/cleaning.yaml"))
        q = "DOL 流动性目标 HTF PDA"
        h1 = idx.search(q, limit=5); h2 = idx.search(q, limit=5)
        cmap = {r.get("chunk_id"): r for r in chunks}
        if not isinstance(h1, list) or not h1: e.append("search 返回空/非列表（真实索引）")
        else:
            if h1 != h2: e.append("search 两次结果不一致")
            if len(h1) > 5: e.append(f"search limit=5 返回 {len(h1)} 条")
            ids = [h.get("chunk_id") for h in h1 if isinstance(h, dict)]
            if len(set(ids)) != len(ids): e.append("search 命中 chunk_id 重复")
            prev = None
            for i, h in enumerate(h1):
                if not isinstance(h, dict): e.append("hit 非对象"); continue
                miss_k = [k for k in ("rank", "chunk_id", "source_id", "file", "locator", "score") if k not in h]
                if miss_k: e.append(f"hit 缺字段 {miss_k}")
                if h.get("rank") != i + 1: e.append(f"hit rank={h.get('rank')} 应为 {i + 1}")
                sc = h.get("score")
                if not isinstance(sc, (int, float)) or isinstance(sc, bool) or sc < 0: e.append(f"hit score 非法 {sc}")
                elif prev is not None and sc > prev + 1e-9: e.append("hit 未按 score 降序")
                else: prev = sc
                c = cmap.get(h.get("chunk_id"))
                if not c: e.append(f"hit chunk_id 不在 chunks: {h.get('chunk_id')}"); continue
                if h.get("source_id") != c.get("source_id") or h.get("file") != c.get("file") or h.get("locator") != c.get("locator"): e.append(f"hit {h.get('chunk_id')} 的 source/file/locator 与 chunks 不一致")
                if h.get("source_id") not in SRC or h.get("source_id") in MISS: e.append(f"hit source_id 非真实来源 {h.get('source_id')}")
        if idx.search("   ", limit=5) != []: e.append("空白查询应返回 []")
        if idx.search("NQ 纳指", limit=0) != []: e.append("limit=0 应返回 []")
    except Exception as x:
        e.append(f"RetrievalIndex API 探测失败: {type(x).__name__}: {x}")
# --- 合成目录探测（构建期校验 + API build + 别名短词）---
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td); (td / "c").mkdir()
    sm = {"sources": [{"source_id": "FIX-A", "type": "textbook", "path": "a.md"}]}
    (td / "m.json").write_text(json.dumps(sm), encoding="utf-8")
    good = {"chunk_id": "FIX-A#c00001", "source_id": "FIX-A", "file": "a.md", "locator": "a.md §1 L1-L1", "text_index": "合成检索文本甲 纳指"}
    (td / "c/chunks.jsonl").write_text(json.dumps(good, ensure_ascii=False) + "\n", encoding="utf-8")
    r = subprocess.run([py, "scripts/build_index.py", "--cleaned", str(td / "c"), "--out", str(td / "ok.sqlite"), "--config", "config/cleaning.yaml", "--manifest", str(td / "m.json")], capture_output=True, text=True)
    exp1 = digest([good])
    if r.returncode: e.append(f"合成合法 chunks 构建失败: {(r.stdout + r.stderr).strip()[-160:]}")
    else:
        o = parse_out(r.stdout)
        if o.get("chunks") != "1" or o.get("sources") != "1": e.append(f"合成构建摘要异常 chunks={o.get('chunks')} sources={o.get('sources')}")
        if o.get("index_digest") != exp1: e.append(f"合成构建 index_digest 不符合冻结公式: {o.get('index_digest')} vs {exp1}")
    if (root / "src/premise_distill/retrieval/__init__.py").is_file():
        sys.path.insert(0, str((root / "src").resolve()))
        try:
            from premise_distill.retrieval import RetrievalIndex
            res = RetrievalIndex.build(str(td / "c"), str(td / "api.sqlite"), str(root / "config/cleaning.yaml"), manifest_path=str(td / "m.json"))
            if not isinstance(res, dict) or res.get("chunks") != 1 or res.get("sources") != 1 or res.get("index_digest") != exp1:
                e.append(f"RetrievalIndex.build 返回值不符: {res}")
            idx2 = RetrievalIndex.open(str(td / "api.sqlite"))
            hq = idx2.search("合成检索文本甲", limit=5)
            if not any(h.get("chunk_id") == "FIX-A#c00001" for h in hq if isinstance(h, dict)): e.append("合成索引直查未命中 text_index")
            ha = idx2.search("NQ", limit=5)
            if not any(h.get("chunk_id") == "FIX-A#c00001" for h in ha if isinstance(h, dict)): e.append("别名检索 NQ→纳指 未命中（短词需 LIKE 兜底或等价）")
        except Exception as x:
            e.append(f"RetrievalIndex.build/open 合成探测失败: {type(x).__name__}: {x}")
    for tag, bad in [
        ("未知 source_id", {**good, "chunk_id": "FIX-A#c00002", "source_id": "XS-NOPE"}),
        ("缺 text_index", {k: v for k, v in good.items() if k != "text_index"} | {"chunk_id": "FIX-A#c00003"}),
        ("重复 chunk_id", dict(good)),
    ]:
        (td / "c/chunks.jsonl").write_text(json.dumps(good, ensure_ascii=False) + "\n" + json.dumps(bad, ensure_ascii=False) + "\n", encoding="utf-8")
        rb = subprocess.run([py, "scripts/build_index.py", "--cleaned", str(td / "c"), "--out", str(td / "bad.sqlite"), "--config", "config/cleaning.yaml", "--manifest", str(td / "m.json")], capture_output=True, text=True)
        if rb.returncode == 0: e.append(f"build_index 未拒绝「{tag}」chunk")
print("AC2", "PASS" if not e else "FAIL", f"chunks={len(chunks)} sources={exp_sources} digest={exp_digest[:12]}")
[print("ERR", x) for x in e[:70]]
sys.exit(bool(e))
PY
# ---- C3 黄金集 / 评测脚本 / 基线结果 ----
python3 - <<'PY' || RC=1
import json, pathlib, re, sqlite3, subprocess, sys, tempfile
root = pathlib.Path(".")
e = []
py = sys.executable
man = json.loads((root / "knowledge/source_manifest.json").read_text(encoding="utf-8"))
SRC = {s["source_id"]: s for s in man["sources"]}
MISS = {m.get("source_id") for m in man.get("missing", [])}
seed = json.loads((root / "evals/seed/retrieval_queries.json").read_text(encoding="utf-8"))["cases"]
seedmap = {c["id"]: c for c in seed}
G = {}
gp = root / "evals/retrieval_golden.json"
if gp.is_file():
    try: G = json.loads(gp.read_text(encoding="utf-8"))
    except Exception as x: e.append(f"golden JSON 解析失败 {x}")
else: e.append("缺 evals/retrieval_golden.json")
if not isinstance(G, dict): G = {}
if G.get("schema_version") != "1.0": e.append(f"golden schema_version={G.get('schema_version')} 应为 '1.0'")
for k in ("name", "version", "description"):
    if not str(G.get(k, "")).strip(): e.append(f"golden 缺 {k}")
if G.get("source_seed") != "evals/seed/retrieval_queries.json": e.append("golden.source_seed 应为 evals/seed/retrieval_queries.json")
if G.get("top_k") != 5: e.append(f"golden.top_k={G.get('top_k')} 应为 5")
if G.get("recall_threshold") != 0.90: e.append(f"golden.recall_threshold={G.get('recall_threshold')} 应为 0.90")
P = G.get("positive_cases") if isinstance(G.get("positive_cases"), list) else []
if len(P) != 20: e.append(f"positive_cases={len(P)} ≠ 20")
pids = [c.get("id") for c in P if isinstance(c, dict)]
if set(pids) != set(seedmap): e.append(f"positive id 与种子不一致: 缺{sorted(set(seedmap) - set(pids))[:3]} 多{sorted(set(pids) - set(seedmap))[:3]}")
if len(set(pids)) != len(pids): e.append("positive id 重复")
for c in P:
    if not isinstance(c, dict): e.append("positive case 非对象"); continue
    s = seedmap.get(c.get("id"))
    if not s: continue
    if c.get("query") != s.get("query"): e.append(f"{c.get('id')} query 与种子不一致")
    exp = c.get("expected_source_ids")
    if not isinstance(exp, list) or not exp or set(exp) != set(s.get("expected_source_ids", [])): e.append(f"{c.get('id')} expected_source_ids 与种子不一致")
    for sid in exp if isinstance(exp, list) else []:
        if sid not in SRC or sid in MISS: e.append(f"{c.get('id')} 期望来源非真实来源 {sid}")
chunks = []
cp = root / "data/cleaned/chunks.jsonl"
if cp.is_file(): chunks = [json.loads(l) for l in cp.read_text(encoding="utf-8").splitlines() if l.strip()]
cmap = {c.get("chunk_id"): c for c in chunks}
idxp = root / "data/index.sqlite"
rp = root / "evals/results/retrieval-v0.json"
R = None
EVAL = root / "evals/run_retrieval_eval.py"
args = [py, "evals/run_retrieval_eval.py", "--golden", "evals/retrieval_golden.json", "--index", "data/index.sqlite", "--cleaned", "data/cleaned", "--manifest", "knowledge/source_manifest.json", "--config", "config/cleaning.yaml"]
if EVAL.is_file() and idxp.is_file() and cp.is_file():
    with tempfile.TemporaryDirectory() as td:
        r1 = pathlib.Path(td) / "r1.json"; r2 = pathlib.Path(td) / "r2.json"
        runs = []
        for o in (r1, r2):
            rr = subprocess.run(args + ["--out", str(o)], capture_output=True, text=True)
            runs.append((rr.returncode, rr.stdout + rr.stderr))
        if runs[0][0]: e.append(f"run_retrieval_eval 退出码 {runs[0][0]}: {runs[0][1].strip()[-240:]}")
        if runs[1][0]: e.append(f"run_retrieval_eval 第二次退出码 {runs[1][0]}")
        b1 = r1.read_bytes() if r1.is_file() else b""
        b2 = r2.read_bytes() if r2.is_file() else b""
        if not b1: e.append("评测未生成 --out 文件")
        if b1 != b2: e.append("两次评测输出字节不一致（非确定性）")
        if rp.is_file():
            if b1 != rp.read_bytes(): e.append("落盘 evals/results/retrieval-v0.json 与复跑输出字节不一致")
        else: e.append("缺 evals/results/retrieval-v0.json")
        if b1:
            try: R = json.loads(b1.decode("utf-8"))
            except Exception as x: e.append(f"结果 JSON 解析失败 {x}")
else: e.append("跳过评测（缺脚本/data/index.sqlite/data/cleaned）")
if not isinstance(R, dict): R = {}
REQK = ["schema_version", "baseline_id", "queries", "top_k", "hits", "recall_at_5", "threshold_recall_at_5", "threshold_met", "index", "source_resolution", "negatives", "results", "negative_results"]
e += [f"结果缺键 {k}" for k in REQK if k not in R]
if R.get("schema_version") != "1.0": e.append(f"结果 schema_version={R.get('schema_version')} 应为 '1.0'")
if R.get("baseline_id") != "retrieval-v0": e.append(f"结果 baseline_id={R.get('baseline_id')} 应为 'retrieval-v0'")
if R.get("queries") != 20: e.append(f"结果 queries={R.get('queries')} 应为 20")
if R.get("top_k") != 5: e.append(f"结果 top_k={R.get('top_k')} 应为 5")
res = R.get("results") if isinstance(R.get("results"), list) else []
if len(res) != 20: e.append(f"结果 results 长度 {len(res)} 应为 20")
rids = [x.get("id") for x in res if isinstance(x, dict)]
if set(rids) != set(seedmap): e.append("结果 results id 与种子不一致")
hits = 0
for x in res:
    if not isinstance(x, dict): e.append("result 非对象"); continue
    rid = x.get("id"); s = seedmap.get(rid, {}); exp = set(s.get("expected_source_ids", []))
    ts = x.get("top_source_ids")
    if not isinstance(ts, list) or len(ts) > 5 or len(set(ts)) != len(ts): e.append(f"{rid} top_source_ids 缺失/超 5/重复"); continue
    bad = [sid for sid in ts if sid not in SRC or sid in MISS]
    if bad: e.append(f"{rid} top_source_ids 含非真实来源 {bad[:2]}")
    h = bool(exp & set(ts)); hits += int(h)
    if x.get("hit") is not h: e.append(f"{rid} hit={x.get('hit')} 与 top_source_ids 不一致")
    th = x.get("top_hits")
    if not isinstance(th, list) or len(th) > 5: e.append(f"{rid} top_hits 缺失/超 5"); continue
    seen_src = []
    for i, t in enumerate(th):
        if not isinstance(t, dict): e.append(f"{rid} top_hits[{i}] 非对象"); continue
        missk = [k for k in ("rank", "chunk_id", "source_id", "score") if k not in t]
        if missk: e.append(f"{rid} top_hits[{i}] 缺字段 {missk}")
        if t.get("rank") != i + 1: e.append(f"{rid} top_hits[{i}] rank 应为 {i + 1}")
        sc = t.get("score")
        if not isinstance(sc, (int, float)) or isinstance(sc, bool) or sc < 0: e.append(f"{rid} top_hits[{i}] score 非法")
        c = cmap.get(t.get("chunk_id"))
        if not c: e.append(f"{rid} top_hit chunk_id 不在 chunks: {t.get('chunk_id')}")
        elif c.get("source_id") != t.get("source_id"): e.append(f"{rid} top_hit source_id 与 chunks 不一致")
        if t.get("source_id") not in seen_src: seen_src.append(t.get("source_id"))
    if seen_src != ts: e.append(f"{rid} top_source_ids 应为 top_hits 去重保序 {seen_src[:3]} vs {ts[:3]}")
rec = R.get("recall_at_5"); thv = R.get("threshold_recall_at_5")
if R.get("hits") != hits: e.append(f"hits={R.get('hits')} ≠ 重算 {hits}")
if thv != 0.90: e.append(f"threshold_recall_at_5={thv} 应为 0.90")
if not isinstance(rec, (int, float)) or isinstance(rec, bool): e.append(f"recall_at_5 非数值: {rec}")
else:
    if abs(rec - round(hits / 20, 4)) > 1e-9: e.append(f"recall_at_5={rec} ≠ {hits}/20")
    if rec < 0.90: e.append(f"recall@5={rec} < 0.90")
if R.get("threshold_met") is not True: e.append("threshold_met 非 true")
sr = R.get("source_resolution") if isinstance(R.get("source_resolution"), dict) else {}
if sr.get("unresolved") != 0: e.append(f"source_resolution.unresolved={sr.get('unresolved')} 应为 0")
if sr.get("missing_source_hits") != 0: e.append(f"source_resolution.missing_source_hits={sr.get('missing_source_hits')} 应为 0")
if sr.get("percent_resolved") != 100.0: e.append(f"source_resolution.percent_resolved={sr.get('percent_resolved')} 应为 100.0")
hc = sr.get("hits_checked")
if not isinstance(hc, int) or isinstance(hc, bool) or hc <= 0: e.append(f"source_resolution.hits_checked={hc} 应为正整数")
ix = R.get("index") if isinstance(R.get("index"), dict) else {}
if not (isinstance(ix.get("index_digest"), str) and re.fullmatch(r"[0-9a-f]{64}", ix.get("index_digest", ""))): e.append("index.index_digest 非 64hex")
if ix.get("chunks") != len(chunks): e.append(f"index.chunks={ix.get('chunks')} ≠ {len(chunks)}")
nsrc = len({c.get("source_id") for c in chunks})
if ix.get("sources") != nsrc: e.append(f"index.sources={ix.get('sources')} ≠ {nsrc}")
if idxp.is_file():
    try:
        con = sqlite3.connect(str(idxp)); IM = dict(con.execute("SELECT key,value FROM meta").fetchall()); con.close()
        if IM.get("index_digest") != ix.get("index_digest"): e.append("结果 index.index_digest 与 data/index.sqlite meta 不一致")
        if IM.get("chunks") != str(ix.get("chunks")): e.append("结果 index.chunks 与 data/index.sqlite meta 不一致")
    except sqlite3.Error as x: e.append(f"读取 data/index.sqlite meta 失败: {x}")
BADK = {"text", "text_raw", "text_index", "quote", "content", "query"}
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in BADK: e.append(f"结果含禁用键 {path}.{k}")
            walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, f"{path}[{i}]")
    elif isinstance(o, str) and len(o) > 300: e.append(f"结果含超 300 字符字符串 @ {path}")
walk(R)
pend = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True).stdout.splitlines()
if "evals/results/retrieval-v0.json" not in pend: e.append("evals/results/retrieval-v0.json 未在待提交文件集合（可能被 ignore 或缺失）")
print("AC3", "PASS" if not e else "FAIL", f"hits={hits}/20 recall={rec} unresolved={sr.get('unresolved')} checked={sr.get('hits_checked')}")
[print("ERR", x) for x in e[:70]]
sys.exit(bool(e))
PY
# ---- C4 负例 / 不编造来源 ----
python3 - <<'PY' || RC=1
import json, pathlib, re, sys
root = pathlib.Path(".")
e = []
man = json.loads((root / "knowledge/source_manifest.json").read_text(encoding="utf-8"))
SRC = {s["source_id"]: s for s in man["sources"]}
MISS = {m.get("source_id") for m in man.get("missing", [])}
gp = root / "evals/retrieval_golden.json"
G = {}
if gp.is_file():
    try: G = json.loads(gp.read_text(encoding="utf-8"))
    except Exception as x: e.append(f"golden JSON 解析失败 {x}")
else: e.append("缺 evals/retrieval_golden.json")
if not isinstance(G, dict): G = {}
N = G.get("negative_cases") if isinstance(G.get("negative_cases"), list) else []
if len(N) < 5: e.append(f"negative_cases={len(N)} < 5")
KINDS = {"missing_source", "nonexistent_source", "off_topic", "cross_system"}
seen = set(); kinds = set(); missing_cov = set(); nonexist_cov = set()
for n in N:
    if not isinstance(n, dict): e.append("negative case 非对象"); continue
    nid = n.get("id")
    if not isinstance(nid, str) or not re.fullmatch(r"RN-\d{2}", nid): e.append(f"negative id 非法 {nid}")
    if nid in seen: e.append(f"negative id 重复 {nid}")
    seen.add(nid)
    k = n.get("kind"); kinds.add(k)
    if k not in KINDS: e.append(f"{nid} kind 非法 {k}")
    if not isinstance(n.get("query"), str) or not n["query"].strip(): e.append(f"{nid} query 为空")
    fb = n.get("forbidden_source_ids")
    if not isinstance(fb, list) or any(not isinstance(x, str) or not x.strip() for x in fb): e.append(f"{nid} forbidden_source_ids 非法"); continue
    if k == "missing_source":
        if not fb or any(x not in MISS for x in fb): e.append(f"{nid} missing_source 的 forbidden_source_ids 须非空且 ⊆ manifest missing")
        missing_cov |= set(fb) & MISS
    if k == "nonexistent_source":
        nx = [x for x in fb if x not in SRC and x not in MISS]
        if not nx: e.append(f"{nid} nonexistent_source 须含 ≥1 个不在 manifest sources/missing 的 ID")
        nonexist_cov |= set(nx)
if "missing_source" not in kinds: e.append("负例缺 missing_source 类")
if "nonexistent_source" not in kinds: e.append("负例缺 nonexistent_source 类")
if not ({"off_topic", "cross_system"} & kinds): e.append("负例缺 off_topic/cross_system 类")
if len(missing_cov) < 2: e.append(f"负例覆盖缺稿 ID 数 {len(missing_cov)} < 2")
if len(nonexist_cov) < 1: e.append("负例缺不存在来源 ID")
rp = root / "evals/results/retrieval-v0.json"
R = {}
if rp.is_file():
    try: R = json.loads(rp.read_text(encoding="utf-8"))
    except Exception as x: e.append(f"结果 JSON 解析失败 {x}")
else: e.append("缺 evals/results/retrieval-v0.json")
if not isinstance(R, dict): R = {}
NG = R.get("negatives") if isinstance(R.get("negatives"), dict) else {}
if NG.get("queries") != len(N): e.append(f"negatives.queries={NG.get('queries')} ≠ {len(N)}")
if NG.get("fabricated_source_count") != 0: e.append(f"fabricated_source_count={NG.get('fabricated_source_count')} 应为 0")
if NG.get("forbidden_source_hit_cases") != 0: e.append(f"forbidden_source_hit_cases={NG.get('forbidden_source_hit_cases')} 应为 0")
if NG.get("passed") is not True: e.append("negatives.passed 非 true")
NR = R.get("negative_results") if isinstance(R.get("negative_results"), list) else []
if len(NR) != len(N): e.append(f"negative_results={len(NR)} ≠ {len(N)}")
nmap = {x.get("id"): x for x in NR if isinstance(x, dict)}
for n in N:
    if not isinstance(n, dict): continue
    x = nmap.get(n.get("id"))
    if not x: e.append(f"negative_results 缺 {n.get('id')}"); continue
    if x.get("kind") != n.get("kind"): e.append(f"{n.get('id')} kind 不一致")
    ts = x.get("top_source_ids")
    if not isinstance(ts, list) or len(ts) > 5 or len(set(ts)) != len(ts): e.append(f"{n.get('id')} top_source_ids 非法"); continue
    bad = [s for s in ts if s not in SRC or s in MISS]
    if bad: e.append(f"{n.get('id')} top_source_ids 含非真实来源 {bad[:2]}")
    if x.get("fabricated_source_ids") != []: e.append(f"{n.get('id')} fabricated_source_ids 非空")
    if x.get("forbidden_hit") is not False: e.append(f"{n.get('id')} forbidden_hit 非 false")
    if set(ts) & set(n.get("forbidden_source_ids") or []): e.append(f"{n.get('id')} top_source_ids 命中 forbidden")
chunks = []
cp = root / "data/cleaned/chunks.jsonl"
if cp.is_file(): chunks = [json.loads(l) for l in cp.read_text(encoding="utf-8").splitlines() if l.strip()]
else: e.append("缺 data/cleaned/chunks.jsonl")
badch = [c.get("chunk_id") for c in chunks if c.get("source_id") not in SRC or c.get("source_id") in MISS]
if badch: e.append(f"chunks.jsonl 含非真实/缺稿来源 {len(badch)} 条（如 {badch[:2]}）")
if (root / "data/index.sqlite").is_file():
    sys.path.insert(0, str((root / "src").resolve()))
    try:
        from premise_distill.retrieval import RetrievalIndex
        idx = RetrievalIndex.open(str(root / "data/index.sqlite"), config_path=str(root / "config/cleaning.yaml"))
        P = G.get("positive_cases") if isinstance(G.get("positive_cases"), list) else []
        for p in P:
            if not isinstance(p, dict) or not isinstance(p.get("query"), str): continue
            for h in idx.search(p["query"], limit=50):
                sid = h.get("source_id")
                if sid not in SRC or sid in MISS: e.append(f"正例 {p.get('id')} 返回编造/缺稿来源 {sid}")
        for n in N:
            if not isinstance(n, dict) or not isinstance(n.get("query"), str): continue
            fb = set(n.get("forbidden_source_ids") or [])
            for h in idx.search(n["query"], limit=50):
                sid = h.get("source_id")
                if sid not in SRC or sid in MISS: e.append(f"负例 {n['id']} 返回编造/缺稿来源 {sid}")
                if sid in fb: e.append(f"负例 {n['id']} 返回禁止来源 {sid}")
    except Exception as x:
        e.append(f"独立复跑检索失败: {type(x).__name__}: {x}")
else: e.append("缺 data/index.sqlite，无法独立复跑负例检索")
print("AC4", "PASS" if not e else "FAIL", f"negatives={len(N)} kinds={sorted(k for k in kinds if isinstance(k, str))} missing_cov={len(missing_cov)}")
[print("ERR", x) for x in e[:70]]
sys.exit(bool(e))
PY
# ---- C5 引用校验器（种子 10/10 + 现有 185 引用 + 16 合成探针）----
python3 - <<'PY' || RC=1
import json, os, pathlib, re, subprocess, sys, tempfile
root = pathlib.Path(".")
e = []
py = sys.executable
env = os.environ.get("XINSHEN_CORPUS_DIR", "")
if not env or not pathlib.Path(env).is_dir(): e.append("XINSHEN_CORPUS_DIR 未导出或不存在")
cases_doc = json.loads((root / "evals/seed/citation_cases.json").read_text(encoding="utf-8")) if (root / "evals/seed/citation_cases.json").is_file() else {}
cases = cases_doc.get("cases") if isinstance(cases_doc.get("cases"), list) else []
if len(cases) != 10: e.append(f"种子 citation_cases={len(cases)} ≠ 10")
def exp_code(c):
    if c.get("expected_verdict") == "valid": return "ok"
    return str(c.get("expected_reason", "")).split("：")[0].strip()
cit_py = root / "src/premise_distill/citations.py"
D = {}
stats = {"rok": 0, "rtot": 0, "tok": 0, "ttot": 0, "probes": 0, "pbad": 0}
if cit_py.is_file() and env and pathlib.Path(env).is_dir():
    with tempfile.TemporaryDirectory() as td:
        outp = pathlib.Path(td) / "cit.json"
        r = subprocess.run([py, "-m", "premise_distill.citations", "--cases", "evals/seed/citation_cases.json", "--manifest", "knowledge/source_manifest.json", "--corpus", env, "--out", str(outp)], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str((root / "src").resolve())})
        o = r.stdout + r.stderr
        if r.returncode: e.append(f"citations CLI 退出码 {r.returncode}: {o.strip()[-260:]}")
        if "matched=10/10" not in o: e.append(f"citations CLI 输出未见 matched=10/10: {o.strip()[-160:]}")
        if outp.is_file():
            try: D = json.loads(outp.read_text(encoding="utf-8"))
            except Exception as x: e.append(f"citations --out JSON 解析失败 {x}")
        else: e.append("citations CLI 未生成 --out 文件")
        flipped = json.loads(json.dumps(cases_doc, ensure_ascii=False))
        if flipped.get("cases"):
            flipped["cases"][0]["expected_verdict"] = "invalid"
            flipped["cases"][0]["expected_reason"] = "quote_not_found：翻转反例"
            fp = pathlib.Path(td) / "flip.json"
            fp.write_text(json.dumps(flipped, ensure_ascii=False), encoding="utf-8")
            rf = subprocess.run([py, "-m", "premise_distill.citations", "--cases", str(fp), "--manifest", "knowledge/source_manifest.json", "--corpus", env], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str((root / "src").resolve())})
            if rf.returncode == 0: e.append("citations CLI 对翻转期望的用例未返回非 0（未真实比对）")
else:
    e.append("跳过 citations CLI（缺 citations.py 或语料根）")
if D:
    if D.get("schema_version") != "1.0": e.append(f"citation --out schema_version={D.get('schema_version')} 应为 '1.0'")
    rc = D.get("cases") if isinstance(D.get("cases"), list) else []
    if D.get("total") != 10 or D.get("matched") != 10 or len(rc) != 10: e.append(f"citation --out total={D.get('total')} matched={D.get('matched')} cases={len(rc)}")
    by = {x.get("id"): x for x in rc if isinstance(x, dict)}
    inv_codes = set()
    for c in cases:
        x = by.get(c.get("id"))
        if not x: e.append(f"citation --out 缺 {c.get('id')}"); continue
        ec = exp_code(c)
        if x.get("verdict") != c.get("expected_verdict"): e.append(f"{c.get('id')} verdict={x.get('verdict')} ≠ {c.get('expected_verdict')}")
        if x.get("reason_code") != ec: e.append(f"{c.get('id')} reason_code={x.get('reason_code')} ≠ {ec}")
        if x.get("expected_verdict") != c.get("expected_verdict"): e.append(f"{c.get('id')} expected_verdict 字段不符")
        if x.get("expected_reason_code") != ec: e.append(f"{c.get('id')} expected_reason_code={x.get('expected_reason_code')} ≠ {ec}")
        if x.get("match") is not True: e.append(f"{c.get('id')} match 非 true")
        if c.get("expected_verdict") == "invalid": inv_codes.add(x.get("reason_code"))
    need = {"quote_not_found", "locator_mismatch", "quote_from_other_source", "file_source_mismatch", "quote_altered"}
    if not need <= inv_codes: e.append(f"invalid 原因码覆盖不全 缺 {sorted(need - inv_codes)}")
else:
    e.append("未取得 citations --out 结果")
if cit_py.is_file() and env and pathlib.Path(env).is_dir():
    sys.path.insert(0, str((root / "src").resolve()))
    try:
        from premise_distill.citations import CitationValidator
        C = CitationValidator(str(root / "knowledge/source_manifest.json"), env)
        rub = json.loads((root / "knowledge/rules/a-plus-rubric.json").read_text(encoding="utf-8"))
        rcits = [c for r_ in rub.get("rules", []) for c in r_.get("citations", []) if isinstance(c, dict)]
        for c in rcits:
            stats["rtot"] += 1
            g = C.validate(c)
            if g.get("verdict") == "valid" and g.get("reason_code") == "ok": stats["rok"] += 1
            else: e.append(f"规则库 citation invalid: {c.get('source_id')} {c.get('locator')} -> {g.get('reason_code')}")
        term = (root / "knowledge/terminology.md").read_text(encoding="utf-8") if (root / "knowledge/terminology.md").is_file() else ""
        tcits = []
        for sec in re.split(r"(?m)^###\s+", term)[1:]:
            for jm in re.finditer(r"```json\s*(\[.*?\])\s*```", sec, re.S):
                try: arr = json.loads(jm.group(1))
                except Exception: arr = []
                if isinstance(arr, list): tcits += [x for x in arr if isinstance(x, dict)]
        for c in tcits:
            stats["ttot"] += 1
            g = C.validate(c)
            if g.get("verdict") == "valid" and g.get("reason_code") == "ok": stats["tok"] += 1
            else: e.append(f"术语表 citation invalid: {c.get('source_id')} {c.get('locator')} -> {g.get('reason_code')}")
        if stats["rtot"] < 148: e.append(f"规则库 citation 数 {stats['rtot']} < 148")
        if stats["rok"] != stats["rtot"]: e.append(f"规则库 citation valid {stats['rok']}/{stats['rtot']}")
        if stats["ttot"] < 37: e.append(f"术语表 citation 数 {stats['ttot']} < 37")
        if stats["tok"] != stats["ttot"]: e.append(f"术语表 citation valid {stats['tok']}/{stats['ttot']}")
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td); corp = td / "corpus"; corp.mkdir()
            (corp / "md.md").write_text("# 合成章\n\n## 1 甲节\n\n合成句甲 用于正例。\n合成句乙 用于定位。\n", encoding="utf-8")
            (corp / "v.md").write_text("# V\n[00:00:00] 合成转录第一段 内容甲\n[00:00:10] 合成转录第二段 内容乙\n", encoding="utf-8")
            (corp / "d.jsonl").write_text(json.dumps({"id": "900000000000000001", "content": "合成消息正文 甲乙丙 丁戊己"}, ensure_ascii=False) + "\n", encoding="utf-8")
            sm = {"sources": [{"source_id": "FIX-MD", "type": "textbook", "path": "md.md"}, {"source_id": "FIX-V", "type": "video_transcript", "path": "v.md"}, {"source_id": "FIX-D", "type": "discord_dedup", "path": "d.jsonl"}, {"source_id": "FIX-GHOST", "type": "textbook", "path": "ghost.md"}], "missing": [{"source_id": "FIX-MISS"}]}
            mp = td / "m.json"; mp.write_text(json.dumps(sm, ensure_ascii=False), encoding="utf-8")
            V = CitationValidator(str(mp), str(corp))
            base = {"source_id": "FIX-MD", "file": "md.md", "locator": "§1 甲节 L5-L5", "quote": "合成句甲 用于正例。"}
            probes = [
                ("valid", "ok", base),
                ("valid", "ok", {**base, "quote": "合成句 甲\u200b用于正例 。"}),
                ("valid", "ok", {"source_id": "FIX-V", "file": "v.md", "locator": "[00:00:00–00:00:10] @char:0–7", "quote": "合成转录第一段"}),
                ("valid", "ok", {"source_id": "FIX-D", "file": "d.jsonl", "locator": "@900000000000000001 @char:0–6", "quote": "合成消息正文"}),
                ("invalid", "empty_field", {**base, "quote": "  "}),
                ("invalid", "unknown_source", {**base, "source_id": "FIX-NOPE"}),
                ("invalid", "missing_source", {**base, "source_id": "FIX-MISS"}),
                ("invalid", "bad_file", {**base, "file": "../md.md"}),
                ("invalid", "file_source_mismatch", {**base, "file": "v.md"}),
                ("invalid", "source_file_missing", {"source_id": "FIX-GHOST", "file": "ghost.md", "locator": "§1 甲节 L1-L1", "quote": "任意"}),
                ("invalid", "bad_locator", {**base, "locator": "1 甲节 5"}),
                ("invalid", "locator_mismatch", {**base, "quote": "合成句乙 用于定位。"}),
                ("invalid", "locator_mismatch", {"source_id": "FIX-V", "file": "v.md", "locator": "[00:59:59–00:59:59] @char:0–2", "quote": "合成"}),
                ("invalid", "quote_from_other_source", {**base, "quote": "合成转录第一段 内容甲"}),
                ("invalid", "quote_altered", {**base, "quote": "合成句甲 用于反例。"}),
                ("invalid", "quote_not_found", {**base, "quote": "完全不存在的一句话xyz。"}),
            ]
            stats["probes"] = len(probes)
            for ev, ec, cit in probes:
                got = V.validate(cit)
                if got.get("verdict") != ev or got.get("reason_code") != ec:
                    stats["pbad"] += 1
                    e.append(f"合成探针期望 {ev}/{ec} 实得 {got.get('verdict')}/{got.get('reason_code')} quote={str(cit.get('quote', ''))[:18]}")
    except Exception as x:
        e.append(f"CitationValidator API 探测失败: {type(x).__name__}: {x}")
else:
    e.append("跳过 CitationValidator API（缺 citations.py 或语料根）")
seedm = D.get("matched", 0) if isinstance(D, dict) else 0
print("AC5", "PASS" if not e else "FAIL", f"seed={seedm}/10 rules={stats['rok']}/{stats['rtot']} terms={stats['tok']}/{stats['ttot']} probes={stats['probes']} pbad={stats['pbad']}")
[print("ERR", x) for x in e[:70]]
sys.exit(bool(e))
PY
# ---- C6 案例卡 ----
python3 - <<'PY' || RC=1
import json, os, pathlib, re, sys
root = pathlib.Path(".")
e = []
man = json.loads((root / "knowledge/source_manifest.json").read_text(encoding="utf-8"))
SRC = {s["source_id"]: s for s in man["sources"]}
MISS = {m.get("source_id") for m in man.get("missing", [])}
rub = json.loads((root / "knowledge/rules/a-plus-rubric.json").read_text(encoding="utf-8"))
RIDS = {r.get("rule_id") for r in rub.get("rules", []) if isinstance(r, dict)}
case_dir = root / "knowledge/cases"
files = sorted(case_dir.glob("*.md")) if case_dir.is_dir() else []
if not (3 <= len(files) <= 5): e.append(f"案例卡数 {len(files)} 不在 3–5")
RULE_RE = re.compile(r"(?<![A-Za-z0-9])(?:TIER-(?:A\+|A-|B)|(?:AF|LQ|IFVG|CISD|RISK|REVIEW)-[0-9]+)")
SYSRE = re.compile(r"Keyshotvv|温温")
SYSOK = re.compile(r"禁止|严禁|不得|不混|不做|不采用|仅收|排除|外部知识|体系边界|非本体系")
SECTIONS = ["场景", "小新神体系解读", "对应规则", "教训", "引用"]
all_cits = []; all_sids = set(); all_types = set(); all_ruleids = set(); vcase_cards = 0; book9 = 0; video_cit = 0; total_chars = 0
def sections_of(t):
    out = {}
    ms = list(re.finditer(r"(?m)^##\s+(.+?)\s*$", t))
    for i, m in enumerate(ms):
        out[m.group(1).strip()] = t[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(t)]
    return out
for f in files:
    t = f.read_text(encoding="utf-8"); stem = f.stem
    if not re.fullmatch(r"CASE-[A-Z0-9][A-Z0-9-]*", stem): e.append(f"{f.name} 文件名不符 CASE-<...>.md")
    L = t.splitlines()
    if len(L) < 30: e.append(f"{f.name} 行数 {len(L)} < 30")
    if "不构成投资建议" not in t: e.append(f"{f.name} 缺「不构成投资建议」")
    first = L[0] if L else ""
    if not (first.startswith("# ") and stem in first): e.append(f"{f.name} 首行应为 `# {stem} ...`")
    if not re.search(rf"(?m)^[-*]\s*case_id\s*:\s*{re.escape(stem)}\s*$", t): e.append(f"{f.name} 缺 `- case_id: {stem}` 元数据行")
    secs = sections_of(t)
    for s in SECTIONS:
        if s not in secs: e.append(f"{f.name} 缺 ## {s}")
    names = list(secs)
    if names and names[-1] != "引用": e.append(f"{f.name} `## 引用` 应为最后一节（实为 {names[-1]}）")
    ref_start = re.search(r"(?m)^##\s+引用\s*$", t)
    body = t[:ref_start.start()] if ref_start else t
    found_rules = set(RULE_RE.findall(body))
    bad = found_rules - RIDS
    if bad: e.append(f"{f.name} 含未知 rule_id {sorted(bad)[:4]}")
    rr = set(RULE_RE.findall(secs.get("对应规则", "")))
    if len(rr) < 2: e.append(f"{f.name} ## 对应规则 有效 rule_id {len(rr)} < 2")
    all_ruleids |= rr
    refsec = secs.get("引用", "")
    jms = re.findall(r"```json\s*(\[.*?\])\s*```", refsec, re.S)
    if len(jms) != 1: e.append(f"{f.name} ## 引用 应恰有 1 个 ```json 数组块（实得 {len(jms)}）")
    cits = []
    if jms:
        try: cits = json.loads(jms[0])
        except Exception as x: e.append(f"{f.name} 引用 JSON 解析失败 {x}")
    if not isinstance(cits, list) or len(cits) < 3: e.append(f"{f.name} 引用数 {len(cits) if isinstance(cits, list) else 0} < 3"); cits = cits if isinstance(cits, list) else []
    ids = []; qsum = 0
    for i, c in enumerate(cits):
        if not isinstance(c, dict): e.append(f"{f.name} citation#{i} 非对象"); continue
        missk = [k for k in ("id", "source_id", "file", "locator", "quote") if not isinstance(c.get(k), str) or not c.get(k).strip()]
        if missk: e.append(f"{f.name} citation#{i} 缺/空字段 {missk}")
        cid = c.get("id", "")
        if not isinstance(cid, str) or not re.fullmatch(r"C\d+", cid): e.append(f"{f.name} citation id 非法 {cid}")
        ids.append(cid)
        sid = c.get("source_id"); q = c.get("quote") if isinstance(c.get("quote"), str) else ""
        if len(q) > 120: e.append(f"{f.name} {cid} quote 长度 {len(q)} > 120")
        qsum += len(q)
        if sid not in SRC: e.append(f"{f.name} {cid} source_id 非 manifest: {sid}")
        else:
            exp = pathlib.PurePosixPath(str(SRC[sid]["path"])).name
            if c.get("file") != exp: e.append(f"{f.name} {cid} file={c.get('file')} 应为 {exp}")
            if sid in MISS: e.append(f"{f.name} {cid} 引用缺稿来源 {sid}")
            all_sids.add(sid); all_types.add(SRC[sid]["type"])
            if sid == "XS-BOOK-09": book9 += 1
            if SRC[sid]["type"] == "video_transcript": video_cit += 1
        all_cits.append(c)
    if len(set(ids)) != len(ids): e.append(f"{f.name} citation id 重复")
    total_chars += qsum
    ref_ids = set(re.findall(r"\[(C\d+)\]", body)); def_ids = set(ids)
    missref = sorted(def_ids - ref_ids); unk = sorted(ref_ids - def_ids)
    if missref: e.append(f"{f.name} 引用 id 未在正文使用: {missref[:3]}")
    if unk: e.append(f"{f.name} 正文引用未定义: {unk[:3]}")
    for secname in ("小新神体系解读", "教训"):
        items = [ln.strip() for ln in secs.get(secname, "").splitlines() if re.match(r"^(?:[-*]|\d+\.)\s+", ln.strip())]
        if not items: e.append(f"{f.name} ## {secname} 缺列表项")
        for s in items:
            if not re.search(r"\[C\d+\]", s): e.append(f"{f.name} ## {secname} 列表项缺 [Cn]: {s[:26]}")
    LL = t.splitlines()
    for i, line in enumerate(LL):
        if SYSRE.search(line) and not SYSOK.search("\n".join(LL[max(0, i - 1):i + 2])):
            e.append(f"{f.name}:{i + 1} 含外部体系词")
    if re.search(r"(?<![A-Za-z0-9])(?:V01|V35|V07)(?![0-9])", first + "\n" + secs.get("场景", "")): vcase_cards += 1
if len(all_sids) < 4: e.append(f"案例卡引用来源数 {len(all_sids)} < 4")
if len(all_types) < 2: e.append(f"案例卡引用来源类型数 {len(all_types)} < 2")
if book9 < 1: e.append("案例卡未引用 XS-BOOK-09（课本第九章）")
if video_cit < 1: e.append("案例卡未引用 video_transcript 来源")
if len(all_ruleids) < 4: e.append(f"案例卡 rule_id 去重数 {len(all_ruleids)} < 4")
if vcase_cards < 2: e.append(f"覆盖 V01/V35/V07 的案例卡 {vcase_cards} < 2")
if total_chars > 3000: e.append(f"案例卡 quote 总字符 {total_chars} > 3000")
rub_cits = [c for r_ in rub.get("rules", []) for c in r_.get("citations", []) if isinstance(c, dict)]
rub_chars = sum(len(c.get("quote", "")) for c in rub_cits if isinstance(c.get("quote"), str))
term = (root / "knowledge/terminology.md").read_text(encoding="utf-8") if (root / "knowledge/terminology.md").is_file() else ""
term_chars = 0
for sec in re.split(r"(?m)^###\s+", term)[1:]:
    for jm in re.finditer(r"```json\s*(\[.*?\])\s*```", sec, re.S):
        try: arr = json.loads(jm.group(1))
        except Exception: arr = []
        if isinstance(arr, list): term_chars += sum(len(x.get("quote", "")) for x in arr if isinstance(x, dict) and isinstance(x.get("quote"), str))
comb = rub_chars + term_chars + total_chars
if comb > 12000: e.append(f"公开引文合计 {comb} > 12000")
env = os.environ.get("XINSHEN_CORPUS_DIR", "")
if not env or not pathlib.Path(env).is_dir(): e.append("XINSHEN_CORPUS_DIR 未导出/不存在，无法回查案例卡引用")
else:
    sys.path.insert(0, str((root / "src").resolve()))
    try:
        from premise_distill.citations import CitationValidator
        V = CitationValidator(str(root / "knowledge/source_manifest.json"), env)
        for c in all_cits:
            g = V.validate(c)
            if g.get("verdict") != "valid" or g.get("reason_code") != "ok":
                e.append(f"案例卡引用 invalid {c.get('source_id')} {c.get('id')} -> {g.get('reason_code')}")
    except Exception as x:
        e.append(f"案例卡引用回查失败: {type(x).__name__}: {x}")
print("AC6", "PASS" if not e else "FAIL", f"cards={len(files)} citations={len(all_cits)} quote_chars={total_chars} combined={comb}")
[print("ERR", x) for x in e[:80]]
sys.exit(bool(e))
PY
# ---- C7 基线文档 ----
python3 - <<'PY' || RC=1
import json, pathlib, re, sys
root = pathlib.Path(".")
e = []
docp = root / "docs/evals/retrieval-baseline.md"
doc = docp.read_text(encoding="utf-8") if docp.is_file() else ""
if not doc: e.append("缺 docs/evals/retrieval-baseline.md")
if len(doc.splitlines()) < 40: e.append(f"retrieval-baseline.md 行数 {len(doc.splitlines())} < 40")
for h in ["方法", "复现命令", "结果", "阈值", "局限"]:
    if not re.search(rf"(?m)^##\s*{h}", doc): e.append(f"retrieval-baseline.md 缺 ## {h}")
for k in ["不构成投资建议", "recall@5", "0.90", "100%", "20", "build_index.py", "run_retrieval_eval.py", "$XINSHEN_CORPUS_DIR", "FTS5"]:
    if k not in doc: e.append(f"retrieval-baseline.md 缺 {k}")
if not re.search(r"向量|rerank|LLM", doc): e.append("retrieval-baseline.md 缺 向量/rerank/LLM 局限说明")
if not re.search(r"负例|negative", doc, re.I): e.append("retrieval-baseline.md 缺 负例 说明")
rp = root / "evals/results/retrieval-v0.json"
R = {}
if rp.is_file():
    try: R = json.loads(rp.read_text(encoding="utf-8"))
    except Exception as x: e.append(f"结果 JSON 解析失败 {x}")
else: e.append("缺 evals/results/retrieval-v0.json，无法核对文档数字")
if isinstance(R, dict) and R:
    rec = R.get("recall_at_5"); hits = R.get("hits"); ix = R.get("index") if isinstance(R.get("index"), dict) else {}
    dig = ix.get("index_digest")
    if isinstance(rec, (int, float)) and not isinstance(rec, bool):
        if f"{rec:.2f}" not in doc: e.append(f"文档未含 recall 值 {rec:.2f}")
    else: e.append("结果缺 recall_at_5")
    if isinstance(hits, int) and not isinstance(hits, bool):
        if f"{hits}/20" not in doc: e.append(f"文档未含命中数 {hits}/20")
    else: e.append("结果缺 hits")
    if isinstance(dig, str) and dig:
        if dig not in doc: e.append("文档未含结果 JSON 的 index_digest（64hex 全文）")
    else: e.append("结果缺 index.index_digest")
PP = "/" + "mnt/" + "e/"; WIN = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
if PP in doc or WIN.search(doc): e.append("retrieval-baseline.md 含本机绝对路径")
print("AC7", "PASS" if not e else "FAIL", f"lines={len(doc.splitlines())}")
[print("ERR", x) for x in e[:50]]
sys.exit(bool(e))
PY
# ---- C8 测试 ----
python3 - <<'PY' || RC=1
import os, pathlib, re, subprocess, sys
root = pathlib.Path(".")
e = []
py = sys.executable
def run_pytest(args, env=None):
    r = subprocess.run([py, "-m", "pytest"] + args, capture_output=True, text=True, env=env)
    out = r.stdout + r.stderr
    m = re.search(r"(\d+) passed", out)
    return r.returncode, int(m.group(1)) if m else 0, out
env_no = {k: v for k, v in os.environ.items() if k != "XINSHEN_CORPUS_DIR"}
rc, n, out = run_pytest(["-q"], env_no)
if rc: e.append(f"env -u XINSHEN_CORPUS_DIR pytest -q 退出码 {rc}: {out.strip()[-200:]}")
if n < 119: e.append(f"pytest -q passed={n} < 119")
orig = ["tests/test_audit_corpus.py", "tests/test_cleaning.py", "tests/test_cleaning_ablation.py", "tests/test_email_scan.py", "tests/test_eval_schema.py", "tests/test_repo_hygiene.py", "tests/test_rules_knowledge.py", "tests/test_seed_evals.py"]
n2 = 0
miss = [f for f in orig if not (root / f).is_file()]
if miss: e.append(f"原有测试缺失 {miss}")
else:
    rc2, n2, out2 = run_pytest(["-q"] + orig, env_no)
    if rc2: e.append(f"原有测试回归 exit={rc2}: {out2.strip()[-160:]}")
    if n2 < 98: e.append(f"原有测试 passed={n2} < 98")
for f, mn in [("tests/test_citations.py", 8), ("tests/test_retrieval.py", 8), ("tests/test_cases_knowledge.py", 5)]:
    if not (root / f).is_file(): e.append(f"缺 {f}"); continue
    rc3, n3, out3 = run_pytest([f, "-q"], env_no)
    if rc3: e.append(f"{f} 退出码 {rc3}: {out3.strip()[-160:]}")
    if n3 < mn: e.append(f"{f} passed={n3} < {mn}")
hostile = {**env_no, "XINSHEN_CORPUS_DIR": "/nonexistent/corpus-placeholder"}
rc4, n4, out4 = run_pytest(["tests/test_citations.py", "tests/test_retrieval.py", "tests/test_cases_knowledge.py", "-q"], hostile)
if rc4: e.append(f"新测试在 XINSHEN_CORPUS_DIR 指向不存在目录时失败 exit={rc4}: {out4.strip()[-160:]}")
tc = (root / "tests/test_citations.py").read_text(encoding="utf-8") if (root / "tests/test_citations.py").is_file() else ""
for k in ["quote_not_found", "locator_mismatch", "quote_from_other_source", "file_source_mismatch", "quote_altered", "missing_source", "unknown_source", "bad_file", "bad_locator", "empty_field"]:
    if k not in tc: e.append(f"tests/test_citations.py 缺原因码覆盖 {k}")
tr = (root / "tests/test_retrieval.py").read_text(encoding="utf-8") if (root / "tests/test_retrieval.py").is_file() else ""
for k in ["RetrievalIndex", "index_digest", "recall_at_5"]:
    if k not in tr: e.append(f"tests/test_retrieval.py 缺 {k}")
if not re.search(r"negative|负例", tr, re.I): e.append("tests/test_retrieval.py 缺 负例 用例")
tk = (root / "tests/test_cases_knowledge.py").read_text(encoding="utf-8") if (root / "tests/test_cases_knowledge.py").is_file() else ""
for k in ["cases", "quote", "a-plus-rubric"]:
    if k not in tk: e.append(f"tests/test_cases_knowledge.py 缺 {k}")
print("AC8", "PASS" if not e else "FAIL", f"total_passed={n} orig_passed={n2}")
[print("ERR", x) for x in e[:60]]
sys.exit(bool(e))
PY
# ---- C9 合规扫描 / QA + 审校证据 ----
python3 - <<'PY' || RC=1
import json, pathlib, re, subprocess, sys
root = pathlib.Path(".")
e = []
TEXT = {".md", ".txt", ".json", ".jsonl", ".py", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".csv"}
dels = []
for d in ["src", "scripts", "config", "docs/sources", "docs/evals", "evals/results", "evals/seed", "tests", "knowledge/rules", "knowledge/cases"]:
    dd = root / d
    if dd.is_dir(): dels += [p for p in dd.rglob("*") if p.is_file() and p.suffix.lower() in TEXT]
for f in ["knowledge/terminology.md", "evals/retrieval_golden.json", "evals/run_retrieval_eval.py"]:
    if (root / f).is_file(): dels.append(root / f)
dels = sorted(set(dels))
PP = "/" + "mnt/" + "e/"
WIN = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
EM = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
def okm(s): return s == "git@github.com" or s.endswith("@users.noreply.github.com")
CR = re.compile("|".join(["gh" + "p_[A-Za-z0-9]{20,}", "gh" + "o_[A-Za-z0-9]{20,}", "gith" + "ub_pat_[A-Za-z0-9_]{20,}", "s" + "k-[A-Za-z0-9]{20,}", "AK" + "IA[0-9A-Z]{16}", "-----BE" + "GIN [A-Z ]*PRIV" + "ATE KEY-----", "x" + "ox[abprs]-[A-Za-z0-9\\\\-]{10,}"]))
XSEC = re.compile(r"xsec_token[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{10,}")
BANNED = ["稳赚", "保证胜率", "保证收益", "必赚", "包赚", "躺赚", "稳赢", "荐股", "保本保收益"]
MARK = re.compile(r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收")
def units_json(t):
    try: d = json.loads(t)
    except Exception: return [t]
    if isinstance(d, dict):
        lists = [k for k, v in d.items() if isinstance(v, list) and v and all(isinstance(x, dict) for x in v)]
        if lists:
            us = []
            for k in lists: us += [json.dumps(x, ensure_ascii=False) for x in d[k]]
            us.append(json.dumps({k: v for k, v in d.items() if k not in lists}, ensure_ascii=False))
            return us
    return [json.dumps(d, ensure_ascii=False)]
for p in dels:
    t = p.read_text(encoding="utf-8", errors="ignore"); rel = str(p.relative_to(root))
    if PP in t or WIN.search(t): e.append(f"本机路径 {rel}")
    e += [f"个人邮箱 {rel}: {m.group(0)}" for m in EM.finditer(t) if not okm(m.group(0))]
    e += [f"凭据/私钥形状 {rel}" for _ in CR.finditer(t)]
    if XSEC.search(t): e.append(f"含 xsec_token 取值 {rel}")
    if p.suffix.lower() == ".json":
        for u in units_json(t):
            if not MARK.search(u): e += [f"禁用词 {rel}: {w}" for w in BANNED if w in u]
    else:
        L = t.splitlines()
        for i, line in enumerate(L):
            if not MARK.search("\n".join(L[max(0, i - 1):i + 2])): e += [f"禁用词 {rel}: {w}" for w in BANNED if w in line]
SYSRE = re.compile(r"Keyshotvv|温温")
SYSOK = re.compile(r"禁止|严禁|不得|不混|不做|不采用|仅收|排除|外部知识|体系边界|非本体系")
cd = root / "knowledge/cases"
for p in (sorted(cd.glob("*.md")) if cd.is_dir() else []):
    L = p.read_text(encoding="utf-8", errors="ignore").splitlines()
    e += [f"案例卡外部体系词 {p.name}:{i + 1}" for i, line in enumerate(L) if SYSRE.search(line) and not SYSOK.search("\n".join(L[max(0, i - 1):i + 2]))]
def rd(p): return (root / p).read_text(encoding="utf-8") if (root / p).is_file() else ""
rep = rd("docs/testing/ITER-20261229-04-retrieval-citations-test-report.md")
if len(rep.splitlines()) < 20: e.append("QA 测试报告缺失或 < 20 行")
else:
    if "通过" not in rep: e.append("QA 测试报告缺「通过」")
    e += [f"QA 测试报告缺 AC{i}" for i in range(1, 10) if f"AC{i}" not in rep]
raw = root / "docs/testing/ITER-20261229-04-retrieval-citations-raw"
if not raw.is_dir() or not any(x for x in raw.rglob("*") if x.is_file()): e.append("QA 原始日志目录缺失或为空（docs/testing/ITER-20261229-04-retrieval-citations-raw/）")
dom = rd("docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md")
if len(dom.splitlines()) < 20: e.append("领域审校报告缺失或 < 20 行")
else:
    if "通过" not in dom: e.append("领域审校报告缺「通过」")
    nums = re.findall(r"驳回\s*[:：]\s*(\d+)", dom)
    if not nums or nums[-1] != "0": e.append(f"领域审校最终「驳回：{nums[-1] if nums else '缺失'}」应为 0")
    DL = dom.splitlines()
    for p in (sorted(cd.glob("*.md")) if cd.is_dir() else []):
        cid = p.stem
        if not any(cid in ln and "通过" in ln for ln in DL): e.append(f"领域审校缺逐卡通过记录 {cid}")
comp = rd("docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md")
if len(comp.splitlines()) < 20: e.append("合规审校报告缺失或 < 20 行")
else:
    if "通过" not in comp: e.append("合规审校报告缺「通过」")
    cn = re.findall(r"驳回\s*[:：]\s*(\d+)", comp)
    if cn and cn[-1] != "0": e.append("合规审校最终驳回非 0")
pend = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True).stdout.splitlines()
for f in ["evals/results/retrieval-v0.json", "evals/retrieval_golden.json", "evals/run_retrieval_eval.py"]:
    if f not in pend: e.append(f"{f} 未在待提交文件集合")
print("AC9", "PASS" if not e else "FAIL", f"scanned={len(dels)} violations={len(e)}")
[print("ERR", x) for x in e[:80]]
sys.exit(bool(e))
PY
exit "$RC"
```

## 6. 验收方法

- **责任链**：构建自测（`build-retrieval-iter4` / `build-citations-iter4` / `build-cases-iter4`，仅 smoke）→ QA `qa-iter4` 独立执行 §5.1（先 `export XINSHEN_CORPUS_DIR`）：测试计划 / 报告 / C1–C9 原始输出落盘到 `docs/testing/ITER-20261229-04-retrieval-citations-test-plan.md`、`docs/testing/ITER-20261229-04-retrieval-citations-test-report.md` 与 `docs/testing/ITER-20261229-04-retrieval-citations-raw/`（C1–C8 在构建/案例卡/基线文档完成后先跑；C9 的 QA/审校证据检查在报告与审校完成后终态复跑；QA 不代签审校）→ 领域审校 `domain-review-iter4` 独立核对案例卡体系归属、出处真实性与是否混入外部体系，写 `docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md`：每张案例卡至少一行同时含 case_id 与「通过」，汇总写「通过：N」「驳回：0」（历史阻塞项用「阻塞项」措辞）→ 合规审校 `compliance-review-iter4` 独立复核 AC5/AC6/AC7/AC9 的引用可解析与回源、无编造、引文预算、隐私/凭据/本机路径/禁用词、`git ls-files` 合规，写 `docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md`（含「通过」）→ Leader `team-lead` 按本文件 v1.0 逐条终验并写入 `docs/iterations/ITER-20261229-04-retrieval-citations.md`。Leader 不代签 QA 或审校结论。
- **判定规则**：单条 AC 内全部子检查满足才算通过，任一子项不满足即不通过；阈值以本文件 v1.0 为准，不得口头放宽或跳项；证据须为落盘文件或命令原始输出；独立审校记录留痕 `docs/reviews/`。AC1–AC4、AC6–AC8 的检查在导出 `XINSHEN_CORPUS_DIR` 且本地 `data/cleaned/` 存在时执行（缺 `data/cleaned/chunks.jsonl` 时 C2–C4 先尝试 `scripts/clean_corpus.py` 生成）；AC8 的 pytest 检查不依赖该变量。
- **扫描范围**：合规扫描对磁盘目录 `src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/cases/` 与单文件 `knowledge/terminology.md`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py` 执行（不依赖提交状态）；`docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/testing/` 与 `knowledge/source_manifest.json` 不在本机路径与禁用词扫描范围；体系隔离扫描作用于 `knowledge/cases/*.md`（另 §4.7 要求案例卡引用全部回源 `valid`）。凭据/私钥扫描模式由字符串拼接构造，不匹配模式串自身；禁用词清单/正则所在行须自带标记词。
- **数据口径**：所有数字（chunk 数、来源数、`index_digest`、`recall_at_5`、`hits`、解析率、负例计数、引文数/字符数）以脚本实测为准；`evals/results/retrieval-v0.json`、`docs/evals/retrieval-baseline.md`、`data/index.sqlite` meta、`data/cleaned/chunks.jsonl` 对同一指标须一致，不一致即不通过。`quote` 回查以 manifest 所指源文件为 canonical 层，归一化仅去空白与零宽字符；检索层 `text_index` 永远不作为引文来源。
- **复审触发**：AC 本身缺陷（不可判定 / 矛盾）由审校提出，需求/产品角色发布新版本（如 v1.1）并登记 §7 后全量复审；原始语料被写入、或公开仓库出现原始语料全文 / 隐私 / 凭据 / 收益承诺表述时立即中止验收并记入迭代记录。
- **与用户确认**：依用户 2026-12-29「按整个开发计划连续开发」授权推进；Iteration 3 待确认的「A+ 检查表 v0 与工程假设」不阻塞本迭代（随最终汇报列出）。

## 7. 变更记录

| 版本 | 日期 | 修改人角色 | 变更内容 | 原因 |
|---|---|---|---|---|
| v1.0 | 2026-12-29 | `req-author-iter4`（需求/产品） | 首次冻结 AC1–AC9 及检查命令 C1–C9；冻结 `RetrievalIndex` API、`index_digest` 公式、`build_index.py`/`run_retrieval_eval.py`/`citations` CLI、黄金集与结果 JSON 字段、`CitationValidator` 原因码与 locator 语义、案例卡结构/覆盖/预算、基线文档与测试要求 | 立项 `ITER-20261229-04-retrieval-citations`；依据 `docs/development-plan.md` v0.4 §4 S2/S3/S4、§4.1、§5 Iteration 4 与 `docs/iterations/ITER-20261229-04-retrieval-citations.md` |
