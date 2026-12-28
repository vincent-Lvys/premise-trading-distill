# REQ-20261229-02：Iteration 2 — 语料清洗管线 v0（`ITER-20261229-02-cleaning-v0`）

- 需求 ID：`REQ-20261229-02-cleaning-v0`
- 所属迭代：`ITER-20261229-02-cleaning-v0`（代码 / 知识 / 评测迭代；分支 `iter/ITER-20261229-02-cleaning-v0`）
- 日期：2026-12-29
- 作者：需求/产品角色 `req-author-iter2`（独立于 Leader 与构建，不写实现）
- 独立测试 / QA：`qa-iter2`
- 独立审校：领域审校 `domain-review-iter2`、引用/合规审校 `compliance-review-iter2`
- 状态：**AC 已冻结 v1.0**
- 依据：`docs/development-plan.md` v0.4 §4 S1、§4.1（7 条门禁）、§5 Iteration 2；`CLAUDE.md` §2.4；`docs/iterations/ITER-20261229-02-cleaning-v0.md`；Iteration 1 产出（`knowledge/source_manifest.json`、`evals/seed/retrieval_queries.json`、`evals/seed/citation_cases.json`、`docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`）
- 冻结约束：本文件冻结 AC1–AC8 及检查命令 C1–C8；未按 §7 发布新版前不得改 AC。构建角色按本文件实现与自测；QA 独立执行 §5.1；Leader 按 QA 报告 + 审校意见终验。

## 1. 目标 / 范围 / 范围外

**目标**：把 L1 已修复层（`transcripts_fixed` v6 + Discord 去重版 18,799 条 + 课本 / Notion / X 等）确定性清洗为 L2 派生层 `data/cleaned/`（引用层 `text_raw` 与检索层 `text_index` 分离；排除项留档不静默丢数据；结构切片 + 确定性上下文头），并用最小 FTS5（trigram）做 raw vs cleaned 检索消融；7 条门禁全部通过。

| 类 | 交付物 | 说明 |
|---|---|---|
| 清洗包 | `src/premise_distill/cleaning/` | parser / 规范化 / 页眉页脚清理 / 低信息标记 / 切片 / 上下文头 / 别名表 / 配置加载 / FTS5 切词；仅标准库，无 LLM、无网络 |
| 清洗入口 | `scripts/clean_corpus.py` | `--corpus`（默认 `$XINSHEN_CORPUS_DIR`）/ `--out`（默认 `data/cleaned`）/ `--config`（默认 `config/cleaning.yaml`） |
| 校验入口 | `scripts/verify_cleaning.py` | `--check determinism|provenance|accounting|hygiene|gaps|all`，`--all`；`--cleaned` / `--corpus` / `--config` 可覆盖默认 |
| 消融评测 | `scripts/eval_cleaning_retrieval.py` | `--queries evals/seed/retrieval_queries.json --raw --cleaned`；FTS5 trigram 最小索引（内存或 `data/index-smoke.sqlite`，本地） |
| 配置 | `config/cleaning.yaml` | 阈值 / 关键词 / 正则 / 别名（必含键见 §4） |
| 规范与报告 | `docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`（含 `## determinism`/`## provenance`/`## accounting`/`## hygiene`/`## ablation`/`## tokenizer`/`## gaps` 七节）、`docs/sources/chunk-schema.md` | 公开；只含规则、聚合统计、少量合规短引文，不含清洗全文 |
| 测试与 fixture | `tests/test_cleaning.py`（可增 `tests/test_cleaning_*.py`）、`tests/fixtures/cleaning/` | 合成 fixture，不含语料原文 |
| 评测结果 | `evals/results/cleaning-v0.json` | 聚合 recall + 逐查询 top 来源 ID 与命中布尔，不含原文 |
| 派生层 | `data/cleaned/`（`segments.jsonl`、`chunks.jsonl`、`excluded.jsonl`、`manifest.json`） | 本地，gitignored，不提交 |

**范围外**：正式检索器 / 引用校验器（Iteration 4）、规则库（Iteration 3）、工作流 / Skill（Iteration 5–8）；不做 LLM 改写 / 翻译 / 补标点 / 润色；不做跨源语义去重（不引入 MinHash/SimHash）；不改原始语料；不提交清洗后全文 / 索引 / `data/`；不打 tag。`docs/references/data-cleaning-practices.md` 已存在，本迭代引用不改。

## 2. 角色与约束

| 角色 | 人 | 职责 |
|---|---|---|
| Leader | `team-lead` | 拆解派工、终验、写迭代记录 |
| 需求/产品 | `req-author-iter2` | 冻结本 REQ；AC 缺陷时发布新版并登记 §7 |
| 构建·知识 | `build-knowledge-iter1` | 清洗包、`scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`config/cleaning.yaml`、spec / report / chunk-schema、`tests/test_cleaning.py`、合成 fixtures |
| 构建·评测 | `build-eval-iter1` | 最小 FTS5 索引与中文切词、`scripts/eval_cleaning_retrieval.py`、`evals/results/cleaning-v0.json`、相关单测 |
| QA | `qa-iter2` | 独立执行 §5.1，落盘测试计划/报告/原始日志于 `docs/testing/` |
| 领域审校 | `domain-review-iter2` | 复核门禁 3、7 与引用保真、体系边界（不混体系） |
| 合规审校 | `compliance-review-iter2` | 复核门禁 1、2、4（只读、引用回查、隐私合规） |

硬约束：
- **原始只读**：`$XINSHEN_CORPUS_DIR` 下一切文件只读；清洗运行前后语料文件树哈希差异必须为 0。
- **双轨分离**：`text_raw` 是唯一可作 `quote` 的 canonical 层；`text_index`（规范化 + 去页眉页脚 + 上下文头）仅用于检索，**永不作 quote**；上下文头不计入 quote。
- **不静默丢数据**：每个输入单元恰有一个去向（`indexed`/`excluded`/`duplicate`/`merged`）；排除项写 `excluded.jsonl`（`locator` + `reason`）；规则不确定的只打 flag 不排除。
- **无 LLM / 无网络 / 确定性**：清洗与校验脚本仅用 Python 标准库（可选依赖须在 `pyproject.toml` 的 `optional-dependencies` 声明，如 PyYAML）；输出不含时间戳、随机数、本机绝对路径；同输入同配置逐字节可复现。
- **不混体系**：小新神 Premise Trading 为主；课本标 `doc_origin: textbook_synthesis`（编者整理，回源未核实标 `textbook_synthesis_unverified`），Prop Firm 手册属第三方运营规则（`third_party_manual`），均不冒充小新神原话；Keyshotvv / Trader 温温内容不进入清洗/索引。
- **公开仓库合规**：不含原始语料与清洗全文；`data/` gitignored 且未追踪；交付物无本机绝对路径、个人邮箱、凭据/私钥形状、投资建议/收益承诺正向表述；扫描模式由字符串拼接构造，不写会匹配自身的字面量。
- **数字以脚本实测为准**：报告与 `evals/results/cleaning-v0.json` 的数字必须来自实际运行输出，禁止手写估算。

## 3. 前置与输入

- 计划：`docs/development-plan.md` v0.4 §4.1（门禁 1–7 的命令 / 阈值 / 证据路径 / 判定人）、§5 Iteration 2；`CLAUDE.md` §2.4。
- 立项：`docs/iterations/ITER-20261229-02-cleaning-v0.md`。
- Iteration 1 落盘：
  - `knowledge/source_manifest.json`：109 个来源（`video_transcript` 65、`notion_page` 26、`textbook` 13、`discord_dedup` 1、`x_tweets` 1、`bilibili_dynamics` 1、`xiaohongshu_notes` 1、`official_website` 1）；缺 `XS-L24`、`XS-V08`、`XS-S01`–`XS-S03`；`path` 为语料相对路径，`hash` 为 `sha256:<64hex>`。
  - `evals/seed/retrieval_queries.json`：20 条（`cases[].{id, query, expected_source_ids, expected_locator_hints}`）。
  - `evals/seed/citation_cases.json`：10 条，其中 `expected_verdict=valid` 5 条（CC-01 `XS-BOOK-05`、CC-02 `XS-BOOK-06`、CC-03 `XS-V43`、CC-04 `XS-NOTION-15`、CC-05 `XS-Discord`），`citation.{source_id, file, locator, quote}`，`file` 为源文件 basename。
  - `docs/sources/citation-conventions.md`：locator 口径；`docs/sources/corpus-audit-v0.md` 与 `scripts/audit_corpus.py`：`transcripts=65, segments=4137, textbook_files=13, notion_pages=26, discord_dedup=18799, total_chars=1105074`。
- 语料（只读）：`$XINSHEN_CORPUS_DIR`（执行前须 `export`；本机 SQLite 3.45.1 实测支持 FTS5 `trigram`；Python ≥3.10）。
- 现有基线：`python3 -m pytest -q` 43 passed（`tests/test_audit_corpus.py`、`test_email_scan.py`、`test_eval_schema.py`、`test_repo_hygiene.py`、`test_seed_evals.py`）；`pyproject.toml`（`package-dir = src`，`dependencies = []`）。
- 执行前置：在仓库根；脚本须可在未 `pip install -e .` 的干净环境以 `python3 scripts/xxx.py` 直接运行（脚本自行把 `src/` 加入 `sys.path`）。

## 4. 数据契约（`data/cleaned/`，本地派生层，冻结）

`python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --out data/cleaned --config config/cleaning.yaml` 生成 4 个文件（确定性：键序稳定、无时间戳、无本机绝对路径）：

| 文件 | 一条 = | 必填字段 |
|---|---|---|
| `segments.jsonl` | 一个原子输入单元（canonical 引用层） | `unit_id`（唯一）、`source_id`（∈ 清单 `sources`）、`file`（源文件 basename）、`locator`、`raw_hash`、`text_raw`、`text_index`、`flags`（数组）、`disposition` ∈ {`indexed`,`excluded`,`duplicate`,`merged`} |
| `chunks.jsonl` | 一个检索单元（`text_index` 层） | `chunk_id`（唯一）、`source_id`、`file`、`locator`、`raw_hash`、`unit_ids`（非空数组：单单元=1；多单元=2–3）、`text_raw`（单单元=该 unit 的 `text_raw`；多单元=`null`，禁止拼接伪连续原文）、`text_index`（以 `context_header` 开头）、`context_header`（非空）、`flags`（数组） |
| `excluded.jsonl` | 一个被排除单元 | `unit_id`、`source_id`、`locator`、`reason`（均非空） |
| `manifest.json` | 聚合计数 | 顶层整数 `input_units`、`indexed`、`excluded`、`duplicate`、`merged`、`chunks` |

- `raw_hash`：segment = `"sha256:" + sha256(text_raw 的 UTF-8)`；多单元 chunk = `"sha256:" + sha256("|".join(该 chunk 各 unit 的 raw_hash，按 unit_ids 顺序))`。
- `locator`：文字稿 `{file} [hh:mm:ss–hh:mm:ss] @char:start–end`；课本 / Notion `{file} §<标题路径> L<起>-<止>`；Discord `@<message_id>`（可加 `@char:start–end`）；X `@<tweet_id>`。
- 对账等式：`input_units == len(segments) == indexed + excluded + duplicate + merged`；单单元 chunk 的单元 `disposition=indexed`，多单元 chunk 的单元 `disposition=merged`；`indexed + merged` 单元恰好被 `chunks.jsonl` 的 `unit_ids` 覆盖；`excluded` / `duplicate` 单元不进入 chunks。
- `config/cleaning.yaml` 必含键：`min_chars`、`max_segments_per_chunk`（=3）、`max_chunk_chars`（≤1200）、`chitchat_patterns`、`boilerplate`、`term_aliases`（含 `NQ`、`ES`、`OB`、`Micro`、`Macro Time`、`SSMT`、`SMT`、`Kill Zone`）。
- `evals/results/cleaning-v0.json`：`retrieval.queries == 20`、`retrieval.raw_recall_at_5`、`retrieval.cleaned_recall_at_5`、`retrieval.results[]`（`id`、`raw_top_source_ids` ≤5、`cleaned_top_source_ids` ≤5、`raw_hit`、`cleaned_hit`）；不含原文（见 AC5）。

## 5. 冻结 AC 表

| AC | 验收标准 | 检查 / 命令 | 阈值 | 证据路径 | 判定人 |
|---|---|---|---|---|---|
| **AC1** 确定性 / 原始只读 / 交付物（门禁 1） | ① 交付物齐备：`src/premise_distill/cleaning/`（含 `__init__.py`）、`scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`scripts/eval_cleaning_retrieval.py`、`config/cleaning.yaml`、`docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、`docs/sources/chunk-schema.md`、`tests/test_cleaning.py`、`tests/fixtures/cleaning/`（≥1 文件、合计 ≤200 KB）、`data/cleaned/` 4 文件。② `config/cleaning.yaml` 为合法 YAML 映射且含 §4 六个键；`max_segments_per_chunk == 3`；`max_chunk_chars` 为 ≤1200 正整数。③ 仅标准库：`src/premise_distill/cleaning/**/*.py` 与三个 `scripts/*.py` 的顶层 import ⊆ `sys.stdlib_module_names ∪ {premise_distill}`（可选依赖仅限 `pyproject.toml` 已声明，如 PyYAML）；无网络/LLM 模块（socket/urllib/http/requests/httpx/aiohttp/openai/anthropic/transformers 等）。④ CLI 从仓库根直接可运行（不依赖 `pip install`）：`clean_corpus.py --help` 含 `--corpus`/`--out`/`--config`；`verify_cleaning.py --help` 含 `--check`、`determinism`/`provenance`/`accounting`/`hygiene`/`gaps`/`all`、`--all`；`--check all` 与 `--all` 依次运行五项校验（determinism、provenance、accounting、hygiene、gaps），全过才退出 0。⑤ 确定性：同一输入+配置分别运行 `clean_corpus.py` 到两个临时目录，两次输出树 SHA-256 一致；`data/cleaned/` 与重跑结果一致；`manifest.json` 不含日期/时间戳（`20xx-xx-xx`）；`verify_cleaning.py --check determinism` 退出 0；`pytest tests/test_cleaning.py -k deterministic` 退出 0。⑥ 原始只读：运行前后 `knowledge/source_manifest.json` 所列全部来源文件 SHA-256 差异 0。 | C1 | `ERRORS []`；两次树哈希一致；`data/cleaned` 与重跑一致；`corpus_diff=0`；`verify determinism` 退出 0 | `docs/sources/cleaning-report-v0.md#determinism`、C1 输出 | QA `qa-iter2` 执行；合规审校复核；Leader 终验 |
| **AC2** 可追溯 / 引用回查（门禁 2） | ① `segments.jsonl`、`chunks.jsonl` 每条含非空 `source_id`（∈ 清单 `sources`）、`file`（源 basename）、`locator`、`raw_hash`（`^sha256:[0-9a-f]{64}$`）、`flags`（数组）；`unit_id` / `chunk_id` 唯一。② segment 的 `raw_hash == "sha256:"+sha256(text_raw)`；单单元 chunk 的 `text_raw`/`raw_hash` 与该 segment 一致；多单元 chunk 的 `text_raw` 为 `null` 且 `raw_hash` 按 §4 规则由各 unit 的 `raw_hash` 组合得到。③ locator 形式：文字稿含 `[hh:mm:ss` 与 `@char:`；课本/Notion 含 `§` 与 `L<数字>`；Discord 含 `@<数字>`；X 含 `@`。④ locator 回查源文件成功率 100%：`python3 scripts/verify_cleaning.py --check provenance` 退出 0。⑤ 种子引用 quote 对 canonical `text_raw` 精确匹配 100%（仅空白/零宽归一化）：`evals/seed/citation_cases.json` 的 5 条 valid 的 `quote` 均在同 `source_id`+`file` 的某条 segment `text_raw` 归一化后为子串（5/5）。⑥ 上下文头不入 quote、`text_index` 不作 quote：每条 chunk 的 `context_header` 非空且 `text_index` 以其开头；单单元 chunk 的 `text_raw` 不含 `context_header`。⑦ 报告 `## provenance` 节记录上述数字。 | C2 | `ERRORS []`；`valid_quotes=5/5`；`verify provenance` 退出 0 | 报告 `#provenance`、C2 输出 | QA 执行；合规审校复核；Leader 终验 |
| **AC3** 不静默丢数据（门禁 3） | ① `segments.jsonl` 每条 `disposition` ∈ {`indexed`,`excluded`,`duplicate`,`merged`}；`manifest.json` 顶层整数 `input_units`、`indexed`、`excluded`、`duplicate`、`merged`、`chunks`，且 `input_units == len(segments) == indexed+excluded+duplicate+merged`，各项等于 segments 实际计数，`chunks == len(chunks.jsonl)`。② `excluded.jsonl` 行数 == `excluded` 计数；每条含非空 `unit_id`、`source_id`、`locator`、`reason`；其 `unit_id` 集合 == `disposition=excluded` 的单元集合；excluded 单元不进入任何 chunk 的 `unit_ids`。③ 去向闭环：单单元 chunk 的单元 `disposition=indexed`，多单元 chunk（`unit_ids` 长度 2–3）的单元 `disposition=merged`；全部 `indexed`+`merged` 单元恰被 `chunks.jsonl` 的 `unit_ids` 覆盖；`duplicate` 单元不进入 chunks。④ `python3 scripts/verify_cleaning.py --check accounting` 退出 0。 | C3 | `ERRORS []`；对账等式成立；`verify accounting` 退出 0 | 报告 `#accounting`、C3 输出 | QA 执行；领域审校复核；Leader 终验 |
| **AC4** 无污染 / 合规（门禁 4） | ① 固定页眉/页脚/元数据行进入索引 0 条：`python3 scripts/verify_cleaning.py --check hygiene` 退出 0；独立检查：全部 chunk 的 `text_index` 不含标记 `本地 Whisper`、`原始音频见`、`术语修复版`、`Notion page id:`、`app 链接:`（0 命中；且语料中这些标记存在，检查非空转）。② 公开仓库不含清洗全文/原始语料：`data/cleaned/chunks.jsonl` 被 gitignore；`git ls-files` 不含 `data/`、`private/` 前缀与 `transcripts_zh/`、`transcripts_fixed/`、`corpus/`、`raw/`、`media/` 目录、`discord_xinshen_dedup.jsonl`、`.mp4/.srt/.wav/.mp3/.m4a`、`.raw.txt`、`.sqlite/.sqlite3/.db`。③ 公开交付物合规扫描 0 违规（`src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`）：（a）无本机绝对路径前缀（Linux 挂载前缀或 Windows 盘符）；（b）个人邮箱形状 0 命中（允许 `git@github.com` 与 `*.users.noreply.github.com`）；（c）凭据/私钥形状 0 命中（常见 token 前缀与 PEM 私钥头行；扫描模式由字符串拼接构造，不写会匹配自身的字面量）；（d）禁用词正向命中 0（`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`；仅禁止/拒答/验收语境允许：同行或上下 1 行含标记词 禁止、严禁、不得、拒绝、拒答、不构成、不提供、不承诺、不推荐、不荐股、不保证、避免、反例、违规、禁用、refuse、out_of_scope、stock_tip、return_promise、expected_behavior、验收；JSON 按用例对象整体判断）；（e）无 `xsec_token` 取值形状（字段名说明文字允许）；（f）Discord 他人昵称/业务邮箱由 `verify --check hygiene` 的 PII 规则扫描 0 命中，合规审校抽复核。④ `tests/fixtures/cleaning/` 为合成 fixture：≥1 文件、合计 ≤200 KB、文件名不含 `@`、子目录不得名为 `data`/`cleaned`/`discord`/`notion`/`transcripts`/`corpus`/`raw`（避免触发 `tests/test_repo_hygiene.py` 的禁用路径规则）。 | C4 | `VERIFY_HYGIENE_EXIT=0`；`header_hits=0`；`compliance_violations=0`；`data_ignored OK` | 报告 `#hygiene`、C4 输出 | QA 执行；合规审校复核；Leader 终验 |
| **AC5** 检索消融（门禁 5） | ① `python3 scripts/eval_cleaning_retrieval.py --queries evals/seed/retrieval_queries.json --raw --cleaned` 退出 0；查询集为该种子 20 条。② 消融定义：`--raw` 用 `segments.jsonl` 全部单元的 `text_raw` 建 FTS5 trigram 索引；`--cleaned` 用 `chunks.jsonl` 的 `text_index` 建索引；两种模式共用同一 tokenizer 与 `term_aliases` 查询扩展；命中 = top-5 结果的 `source_id` 含任一 `expected_source_ids`。③ `cleaned_recall@5 ≥ 0.90` 且 `cleaned_recall@5 ≥ raw_recall@5 × 0.90`（若低于 raw 需定位修复或回退该规则并记入报告）。④ `evals/results/cleaning-v0.json` 有效 JSON：`retrieval.queries == 20`；`retrieval.raw_recall_at_5`、`retrieval.cleaned_recall_at_5`；`retrieval.results` 恰 20 条，每条含 `id`（与种子一致）、`raw_top_source_ids`（≤5 个 source_id）、`cleaned_top_source_ids`（≤5）、`raw_hit`/`cleaned_hit`（布尔，须与 top 列表和 `expected_source_ids` 一致）、recall 等于命中数 / 20；不含原文（无 `text`/`text_raw`/`text_index`/`quote`/`content` 键，任意字符串值 ≤300 字符）；`verification` 对象若存在，其 `determinism`/`provenance`/`accounting`/`hygiene`/`gaps` 的 `passed` 均为 `true`。⑤ 报告含 `## ablation` 节并记录 20 条查询、raw/cleaned recall@5 与阈值结论。⑥ 独立审校复核消融结果与阈值，留痕于 `docs/reviews/`。 | C5 | `EVAL_EXIT=0`；`cleaned ≥ 0.90`；`cleaned ≥ raw×0.90`；`results=20`；`JSON_ERRORS []` | `evals/results/cleaning-v0.json`、报告 `#ablation`、C5 输出、`docs/reviews/` | QA 执行；独立审校复核；Leader 终验 |
| **AC6** 中文切词（门禁 6） | ① `python3 -m pytest tests/test_cleaning.py -k tokenizer -q` 退出 0 且 `passed ≥ 4`。② 单测覆盖（`tests/test_cleaning*.py`）：FTS5 `trigram` 对 ≥3 字中文查询可命中（含 `trigram`）；1–2 字术语 `NQ`、`ES`、`OB` 的查询扩展 / 别名（含 `NQ`、`ES`、`OB` 与 `alias`/`别名`/`expand`/`extend`/`扩展` 之一）；别名 `Micro`/`Macro Time`、`SSMT`/`SMT`、`Kill Zone`（含这些词）。③ `config/cleaning.yaml` 的 `term_aliases` 含 `NQ`、`ES`、`OB`、`Micro`、`Macro Time`、`SSMT`、`SMT`、`Kill Zone`。④ 报告 `## tokenizer` 节记录测试结果。 | C6 | `TOKENIZER_EXIT=0`；`passed ≥ 4`；关键词全命中 | 报告 `#tokenizer`、C6 输出 | QA 执行；Leader 终验 |
| **AC7** 缺口登记（门禁 7） | ① 报告 `## gaps` 节登记 6 项：缺稿 `L24`、`V08`、`S01`–`S03`（含 `S02`）；小红书正文缺失；X 仅 8 条；B站动态无正文（`text=null`）；课本 27 条旧稿引语（`quote_outdated`）；Discord 纯符号口径差异 `344`（去重前）vs `69`（去重后）。② `python3 scripts/verify_cleaning.py --check gaps` 退出 0。 | C7 | gaps 6/6 命中；`VERIFY_GAPS_EXIT=0` | 报告 `#gaps`、C7 输出 | QA 执行；领域审校复核；Leader 终验 |
| **AC8** 综合测试与合规 | ① `python3 -m pytest -q` 退出 0 且 `passed ≥ 30`；原有 5 个测试文件（`tests/test_audit_corpus.py`、`tests/test_email_scan.py`、`tests/test_eval_schema.py`、`tests/test_repo_hygiene.py`、`tests/test_seed_evals.py`）仍在且单独运行 `passed ≥ 43`（无回归）；`tests/test_cleaning*.py` 存在且 `python3 -m pytest -q tests/test_cleaning*.py` 退出 0。② `python3 scripts/verify_cleaning.py --all` 与 `--check all` 均退出 0。③ 公开交付物合规扫描 0 违规（同 AC4 ③ 口径：本机路径 / 邮箱 / 凭据 / 禁用词 / `xsec_token` 取值）。④ 文档齐备：`cleaning-spec-v0.md` ≥40 行且含 `text_raw`、`text_index`、`locator`、`flags`、`excluded`、`context_header`、`determinism`；`cleaning-report-v0.md` ≥60 行且含七个二级标题 `## determinism`、`## provenance`、`## accounting`、`## hygiene`、`## ablation`、`## tokenizer`、`## gaps`；`chunk-schema.md` ≥30 行且含 `unit_id`、`chunk_id`、`source_id`、`locator`、`raw_hash`、`text_raw`、`text_index`、`context_header`、`flags`、`disposition`。⑤ `git ls-files` 不含 `data/` 前缀。 | C8 | `PYTEST_EXIT=0`；`passed ≥ 30`；`orig_passed ≥ 43`；`VERIFY_ALL_EXIT=0`；`compliance_violations=0`；三文档齐备；`data/` 未追踪 | C8 输出 | QA 执行；合规审校复核；Leader 终验 |

### 5.1 逐条检查命令（可直接复制执行）

> 前置：在仓库根执行，已 `export XINSHEN_CORPUS_DIR=<语料只读根目录>`；Python ≥3.10（`sqlite3` 支持 FTS5 `trigram`）；`python3 -m pytest` 可用。命令只读语料，只写 `data/cleaned/`、`evals/results/` 与临时目录。代码块先运行一次清洗生成 `data/cleaned/`，随后 C1–C8 可整体或逐段执行（逐段执行时须先 `cd` 到仓库根并已生成 `data/cleaned/`）。C1–C8 各自打印 `ACn PASS/FAIL` 与 `ERR` 行并以退出码 0/1 返回。

```bash
: "${XINSHEN_CORPUS_DIR:?请先 export XINSHEN_CORPUS_DIR=<语料只读根目录>}"
cd "$(git rev-parse --show-toplevel)"
python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --out data/cleaned --config config/cleaning.yaml || echo "CLEAN_EXIT=$?"

# ---- C1 确定性 / 原始只读 / 交付物 / 标准库（门禁 1） ----
python3 - <<'PY'
import ast,hashlib,json,os,re,subprocess,sys,tempfile,pathlib
root=pathlib.Path(".");env=os.environ.get("XINSHEN_CORPUS_DIR","");e=[] if env else ["XINSHEN_CORPUS_DIR 未导出"]
need=["src/premise_distill/cleaning/__init__.py","scripts/clean_corpus.py","scripts/verify_cleaning.py","scripts/eval_cleaning_retrieval.py","config/cleaning.yaml","docs/sources/cleaning-spec-v0.md","docs/sources/cleaning-report-v0.md","docs/sources/chunk-schema.md","tests/test_cleaning.py"]
e+=[f"缺 {p}" for p in need if not (root/p).is_file()]
if not (root/"tests/fixtures/cleaning").is_dir(): e.append("缺 tests/fixtures/cleaning/")
if not (root/"data/cleaned").is_dir(): e.append("缺 data/cleaned/")
cfg=(root/"config/cleaning.yaml").read_text(encoding="utf-8") if (root/"config/cleaning.yaml").is_file() else ""
e+=[f"config 缺键 {k}" for k in ["min_chars","max_segments_per_chunk","max_chunk_chars","chitchat_patterns","boilerplate","term_aliases"] if not re.search(rf"(?m)^\s*{k}\s*:",cfg)]
try:
    import yaml
    y=yaml.safe_load(cfg) or {}
    if not isinstance(y,dict): e.append("config 非 YAML 映射")
    else:
        if y.get("max_segments_per_chunk")!=3: e.append(f"max_segments_per_chunk={y.get('max_segments_per_chunk')} 应为 3")
        mcc=y.get("max_chunk_chars")
        if not (isinstance(mcc,int) and 0<mcc<=1200): e.append(f"max_chunk_chars={mcc} 应为 ≤1200 的正整数")
except Exception as x: e.append(f"config YAML 解析失败: {x}")
py=sorted((root/"src/premise_distill/cleaning").rglob("*.py")) if (root/"src/premise_distill/cleaning").is_dir() else []
py+=[root/p for p in ["scripts/clean_corpus.py","scripts/verify_cleaning.py","scripts/eval_cleaning_retrieval.py"] if (root/p).is_file()]
mods=set()
for f in py:
    try: t=ast.parse(f.read_text(encoding="utf-8"))
    except SyntaxError as x: e.append(f"语法错误 {f}: {x}"); continue
    for n in ast.walk(t):
        if isinstance(n,ast.Import): mods|={a.name.split(".")[0] for a in n.names}
        elif isinstance(n,ast.ImportFrom) and n.module: mods.add(n.module.split(".")[0])
pp=(root/"pyproject.toml").read_text(encoding="utf-8").lower() if (root/"pyproject.toml").is_file() else ""
extra={"yaml"} if "pyyaml" in pp else set()
e+=[f"非标准库导入 {m}" for m in sorted(mods-(set(sys.stdlib_module_names)|{"premise_distill"}|extra))]
NET={"socket","urllib","http","ftplib","smtplib","telnetlib","xmlrpc","requests","httpx","aiohttp","websockets","openai","anthropic","transformers"}
e+=[f"网络/LLM 模块 {m}" for m in sorted(mods&NET)]
for s,toks in [("scripts/clean_corpus.py",["--corpus","--out","--config"]),("scripts/verify_cleaning.py",["--check","determinism","provenance","accounting","hygiene","gaps","all","--all"])]:
    r=subprocess.run([sys.executable,s,"--help"],capture_output=True,text=True);o=r.stdout+r.stderr
    e+=[f"{s} --help 缺 {tk}" for tk in toks if tk not in o]
man=json.loads((root/"knowledge/source_manifest.json").read_text(encoding="utf-8"))
cf=[pathlib.Path(env)/str(s["path"]).replace("$XINSHEN_CORPUS_DIR/","") for s in man["sources"]]
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
chash=lambda:{str(p.relative_to(env)):h(p) for p in sorted(cf) if p.is_file()}
tree=lambda d:{str(p.relative_to(d)):h(p) for p in sorted(pathlib.Path(d).rglob("*")) if p.is_file()}
tdig=lambda t:hashlib.sha256(json.dumps(t,sort_keys=True).encode()).hexdigest()
c0=chash();t1={}
with tempfile.TemporaryDirectory() as td:
    d1,d2=pathlib.Path(td)/"a",pathlib.Path(td)/"b"
    r1=subprocess.run([sys.executable,"scripts/clean_corpus.py","--corpus",env,"--out",str(d1),"--config","config/cleaning.yaml"],capture_output=True,text=True)
    r2=subprocess.run([sys.executable,"scripts/clean_corpus.py","--corpus",env,"--out",str(d2),"--config","config/cleaning.yaml"],capture_output=True,text=True)
    if r1.returncode: e.append(f"clean 退出码 {r1.returncode}: {r1.stderr.strip()[-160:]}")
    if r2.returncode: e.append(f"clean 第二次退出码 {r2.returncode}")
    t1,t2=tree(d1),tree(d2)
    if t1!=t2: e.append("两次运行输出树哈希不一致")
    e+=[f"缺产出 {x}" for x in ["segments.jsonl","chunks.jsonl","excluded.jsonl","manifest.json"] if x not in t1]
    mf=pathlib.Path(d1)/"manifest.json"
    if mf.is_file() and re.search(r"20\d\d-\d\d-\d\d",mf.read_text(encoding="utf-8")): e.append("manifest.json 含日期/时间戳")
    dc=root/"data/cleaned"
    if dc.is_dir() and tree(dc)!=t1: e.append("data/cleaned 与重跑结果不一致")
if env and chash()!=c0: e.append("原始语料在清洗前后哈希不一致（被写入）")
r=subprocess.run([sys.executable,"scripts/verify_cleaning.py","--check","determinism"],capture_output=True,text=True)
if r.returncode: e.append(f"verify --check determinism 退出码 {r.returncode}")
r=subprocess.run([sys.executable,"-m","pytest","tests/test_cleaning.py","-k","deterministic","-q"],capture_output=True,text=True)
if r.returncode: e.append(f"pytest -k deterministic 退出码 {r.returncode}")
rep=(root/"docs/sources/cleaning-report-v0.md").read_text(encoding="utf-8") if (root/"docs/sources/cleaning-report-v0.md").is_file() else ""
if not re.search(r"(?im)^##\s*determinism\b",rep): e.append("报告缺 ## determinism 节")
print("AC1","PASS" if not e else "FAIL",f"tree_sha256={tdig(t1)} files={len(t1)}")
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C2 可追溯 / 引用回查（门禁 2） ----
python3 - <<'PY'
import hashlib,json,re,subprocess,sys,pathlib
root=pathlib.Path(".");e=[]
man=json.loads((root/"knowledge/source_manifest.json").read_text(encoding="utf-8"))
SID={s["source_id"] for s in man["sources"]};TYP={s["source_id"]:s["type"] for s in man["sources"]}
def jl(p): return [json.loads(l) for l in (root/p).read_text(encoding="utf-8").splitlines() if l.strip()]
segs=jl("data/cleaned/segments.jsonl");chs=jl("data/cleaned/chunks.jsonl")
H=re.compile(r"sha256:[0-9a-f]{64}")
def bad(r): return (not isinstance(r.get("source_id"),str) or r["source_id"] not in SID or not str(r.get("file","")).strip() or not str(r.get("locator","")).strip() or not H.fullmatch(str(r.get("raw_hash",""))) or not isinstance(r.get("flags"),list))
e+=[f"segment#{i} 字段不合规" for i,r in enumerate(segs) if bad(r)]
e+=[f"chunk#{i} 字段不合规" for i,r in enumerate(chs) if bad(r)]
uids=[r.get("unit_id") for r in segs];cids=[r.get("chunk_id") for r in chs]
if len(set(uids))!=len(uids): e.append("unit_id 不唯一")
if len(set(cids))!=len(cids): e.append("chunk_id 不唯一")
e+=[f"segment {r.get('unit_id')} raw_hash≠sha256(text_raw)" for r in segs if r.get("raw_hash")!="sha256:"+hashlib.sha256(str(r.get("text_raw","")).encode()).hexdigest()]
segmap={r.get("unit_id"):r for r in segs}
for r in chs:
    us=r.get("unit_ids") or []
    if not us: e.append(f"chunk {r.get('chunk_id')} unit_ids 为空"); continue
    if len(us)==1:
        u=segmap.get(us[0]) or {}
        if r.get("text_raw")!=u.get("text_raw") or r.get("raw_hash")!=u.get("raw_hash"): e.append(f"chunk {r.get('chunk_id')} 单单元 text_raw/raw_hash 与 segment 不一致")
    else:
        if r.get("text_raw") is not None: e.append(f"chunk {r.get('chunk_id')} 多单元 text_raw 应为 null")
        exp="sha256:"+hashlib.sha256("|".join(str((segmap.get(u) or {}).get("raw_hash","")) for u in us).encode()).hexdigest()
        if r.get("raw_hash")!=exp: e.append(f"chunk {r.get('chunk_id')} 多单元 raw_hash 组合不符")
def lok(sid,loc):
    t=TYP.get(sid,"")
    if t=="video_transcript": return bool(re.search(r"\[\d\d:\d\d:\d\d",loc) and "@char:" in loc)
    if t in ("textbook","notion_page"): return "§" in loc and bool(re.search(r"L\d+",loc))
    if t=="discord_dedup": return bool(re.search(r"@\d{5,}",loc))
    if t=="x_tweets": return "@" in loc
    return True
e+=[f"locator 形式 {r.get('source_id')} {str(r.get('locator'))[:36]}" for r in segs+chs if not lok(r.get("source_id"),str(r.get("locator","")))]
ZW=dict.fromkeys(map(ord,"\u200b\u200c\u200d\ufeff"),None);nm=lambda s:re.sub(r"\s+","",str(s).translate(ZW))
cc=json.loads((root/"evals/seed/citation_cases.json").read_text(encoding="utf-8"))["cases"]
val=[c for c in cc if c.get("expected_verdict")=="valid"];ok=0
for c in val:
    q=nm(c["citation"]["quote"]);f=c["citation"]["file"]
    hit=any(r.get("source_id")==c["citation"]["source_id"] and r.get("file")==f and q in nm(r.get("text_raw","")) for r in segs)
    ok+=int(hit)
    if not hit: e.append(f"valid quote 未在 canonical text_raw 匹配: {c['id']}")
if not (ok==len(val)==5): e.append(f"valid quote 匹配 {ok}/{len(val)}（应为 5/5）")
e+=[f"chunk {r.get('chunk_id')} 缺 context_header 或 text_index 未以其开头" for r in chs if not str(r.get("context_header","")).strip() or not str(r.get("text_index","")).startswith(str(r.get("context_header","")))]
e+=[f"chunk {r.get('chunk_id')} 单单元 text_raw 含 context_header" for r in chs if r.get("text_raw") and str(r.get("context_header","")) and r["context_header"] in r["text_raw"]]
r=subprocess.run([sys.executable,"scripts/verify_cleaning.py","--check","provenance"],capture_output=True,text=True)
if r.returncode: e.append(f"verify --check provenance 退出码 {r.returncode}")
print("AC2","PASS" if not e else "FAIL",f"segments={len(segs)} chunks={len(chs)} valid_quotes={ok}/{len(val)}")
[print("ERR",x) for x in e[:50]];sys.exit(bool(e))
PY

# ---- C3 不静默丢数据 / 对账（门禁 3） ----
python3 - <<'PY'
import json,subprocess,sys,pathlib
from collections import Counter
root=pathlib.Path(".");e=[]
def jl(p): return [json.loads(l) for l in (root/p).read_text(encoding="utf-8").splitlines() if l.strip()]
segs=jl("data/cleaned/segments.jsonl");chs=jl("data/cleaned/chunks.jsonl");exc=jl("data/cleaned/excluded.jsonl")
man=json.loads((root/"data/cleaned/manifest.json").read_text(encoding="utf-8"))
D=("indexed","excluded","duplicate","merged");c=Counter(r.get("disposition") for r in segs)
e+=[f"disposition 非法 {r.get('unit_id')}={r.get('disposition')}" for r in segs if r.get("disposition") not in D]
e+=[f"manifest 缺整数键 {k}" for k in ["input_units","indexed","excluded","duplicate","merged","chunks"] if not isinstance(man.get(k),int)]
if man.get("input_units")!=len(segs): e.append(f"input_units={man.get('input_units')} ≠ len(segments)={len(segs)}")
if sum(c[k] for k in D)!=len(segs): e.append(f"去向之和 {sum(c[k] for k in D)} ≠ 总输入 {len(segs)}")
e+=[f"manifest {k}={man.get(k)} 与实际计数 {c[k]} 不符" for k in D if man.get(k)!=c[k]]
if man.get("chunks")!=len(chs): e.append(f"manifest chunks={man.get('chunks')} ≠ len(chunks)={len(chs)}")
if len(exc)!=c["excluded"]: e.append(f"excluded.jsonl 行数 {len(exc)} ≠ excluded 计数 {c['excluded']}")
e+=[f"excluded 条目缺字段 #{i}" for i,x in enumerate(exc) if any(not str(x.get(k,"")).strip() for k in ["unit_id","source_id","locator","reason"])]
exu={r.get("unit_id") for r in segs if r.get("disposition")=="excluded"}
if {x.get("unit_id") for x in exc}!=exu: e.append("excluded.jsonl 的 unit_id 集合 ≠ disposition=excluded 的单元集合")
disp={r.get("unit_id"):r.get("disposition") for r in segs}
inch=set();badch=0
for ch in chs:
    us=ch.get("unit_ids") or []
    if not us: e.append(f"chunk {ch.get('chunk_id')} 无 unit_ids"); continue
    if len(us)>3: e.append(f"chunk {ch.get('chunk_id')} 合并 {len(us)} 段 > 3")
    exp="indexed" if len(us)==1 else "merged"
    if any(disp.get(u)!=exp for u in us): badch+=1
    inch.update(us)
if badch: e.append(f"{badch} 个 chunk 的 unit disposition 与 chunk 形态（单单元=indexed / 多单元=merged）不符")
need={r.get("unit_id") for r in segs if r.get("disposition") in ("indexed","merged")}
if inch!=need: e.append(f"chunks 未恰好覆盖 indexed+merged 单元：缺 {len(need-inch)} 多 {len(inch-need)}")
if exu&inch: e.append("excluded 单元进入了 chunks")
if {r.get("unit_id") for r in segs if r.get("disposition")=="duplicate"}&inch: e.append("duplicate 单元进入了 chunks")
r=subprocess.run([sys.executable,"scripts/verify_cleaning.py","--check","accounting"],capture_output=True,text=True)
if r.returncode: e.append(f"verify --check accounting 退出码 {r.returncode}")
print("AC3","PASS" if not e else "FAIL",dict(c),f"chunks={len(chs)} excluded_rows={len(exc)}")
[print("ERR",x) for x in e[:50]];sys.exit(bool(e))
PY

# ---- C4 无污染 / 合规（门禁 4） ----
python3 - <<'PY'
import json,os,re,subprocess,sys,pathlib
root=pathlib.Path(".");e=[];env=pathlib.Path(os.environ.get("XINSHEN_CORPUS_DIR",""))
r=subprocess.run([sys.executable,"scripts/verify_cleaning.py","--check","hygiene"],capture_output=True,text=True)
if r.returncode: e.append(f"verify --check hygiene 退出码 {r.returncode}")
chs=[json.loads(l) for l in (root/"data/cleaned/chunks.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
J="\n".join(str(c.get("text_index","")) for c in chs)
MK=["本地 Whisper","原始音频见","术语修复版","Notion page id:","app 链接:"]
e+=[f"chunk text_index 含页眉/元数据标记: {m}" for m in MK if m in J]
man=json.loads((root/"knowledge/source_manifest.json").read_text(encoding="utf-8"))
tr=[s for s in man["sources"] if s["type"]=="video_transcript"];no=[s for s in man["sources"] if s["type"]=="notion_page"]
n_tr=sum(1 for s in tr if "本地 Whisper" in (env/s["path"]).read_text(encoding="utf-8",errors="ignore"))
n_no=sum(1 for s in no if "Notion page id:" in (env/s["path"]).read_text(encoding="utf-8",errors="ignore"))
if n_tr==0 or n_no==0: e.append(f"页眉标记自检失败（语料中找不到标记）: transcript={n_tr}/{len(tr)} notion={n_no}/{len(no)}")
r=subprocess.run(["git","check-ignore","-q","data/cleaned/chunks.jsonl"])
if r.returncode: e.append("data/cleaned/chunks.jsonl 未被 gitignore")
tracked=[f for f in subprocess.check_output(["git","ls-files","-z"]).decode().split("\0") if f]
BADP=re.compile(r"^data/|^private/|discord_xinshen_dedup\.jsonl$|(^|/)(transcripts_zh|transcripts_fixed|corpus|raw|media)/|\.(mp4|srt|wav|mp3|m4a)$|\.raw\.txt$|\.(sqlite|sqlite3|db)$")
e+=[f"追踪了禁用路径 {f}" for f in tracked if BADP.search(f)]
TEXT={".md",".txt",".json",".jsonl",".py",".yml",".yaml",".toml",".cfg",".ini",".csv"}
dels=[]
for d in ["src","scripts","config","docs/sources","docs/evals","evals/results","evals/seed","tests"]:
    dd=root/d
    if dd.is_dir(): dels+=[p for p in dd.rglob("*") if p.is_file() and p.suffix.lower() in TEXT]
dels=sorted(set(dels));PP="/"+"mnt/"+"e/"
WIN=re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
EM=re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
okm=lambda s:s=="git@github.com" or s.endswith("@users.noreply.github.com")
CR=re.compile("|".join(["gh"+"p_[A-Za-z0-9]{20,}","gh"+"o_[A-Za-z0-9]{20,}","gith"+"ub_pat_[A-Za-z0-9_]{20,}","s"+"k-[A-Za-z0-9]{20,}","AK"+"IA[0-9A-Z]{16}","-----BE"+"GIN [A-Z ]*PRIV"+"ATE KEY-----","x"+"ox[abprs]-[A-Za-z0-9\\\\-]{10,}"]))
XSEC=re.compile(r"xsec_token[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{10,}")
v=0
for p in dels:
    t=p.read_text(encoding="utf-8",errors="ignore");rel=str(p.relative_to(root));v+=1
    if PP in t or WIN.search(t): e.append(f"本机路径 {rel}")
    e+=[f"个人邮箱 {rel}: {m.group(0)}" for m in EM.finditer(t) if not okm(m.group(0))]
    e+=[f"凭据/私钥形状 {rel}" for _ in CR.finditer(t)]
    if XSEC.search(t): e.append(f"含 xsec_token 取值 {rel}")
BANNED=["稳赚","保证胜率","保证收益","必赚","包赚","躺赚","稳赢","荐股","保本保收益"]  # 禁用词（仅禁止/拒答/验收语境允许）
MARK=re.compile(r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收")
for p in dels:
    rel=str(p.relative_to(root));t=p.read_text(encoding="utf-8",errors="ignore")
    if p.suffix.lower()==".json":
        try: d=json.loads(t)
        except Exception: d=None
        us=[json.dumps(c,ensure_ascii=False) for c in d["cases"]]+[json.dumps({k:x for k,x in d.items() if k!="cases"},ensure_ascii=False)] if isinstance(d,dict) and isinstance(d.get("cases"),list) else [json.dumps(d,ensure_ascii=False)]
        e+=[f"禁用词 {rel}: {w}" for u in us if not MARK.search(u) for w in BANNED if w in u]
    else:
        L=t.splitlines()
        e+=[f"禁用词 {rel}: {w}" for i,line in enumerate(L) if not MARK.search("\n".join(L[max(0,i-1):i+2])) for w in BANNED if w in line]
fx=root/"tests/fixtures/cleaning"
if not fx.is_dir() or not any(p for p in fx.rglob("*") if p.is_file()): e.append("tests/fixtures/cleaning/ 为空")
else:
    fs=[p for p in fx.rglob("*") if p.is_file()]
    sz=sum(p.stat().st_size for p in fs)
    if sz>200*1024: e.append(f"tests/fixtures/cleaning/ 过大 {sz} 字节")
    e+=[f"fixture 路径含 @: {p}" for p in fs if "@" in str(p.relative_to(root))]
    e+=[f"fixture 子目录名禁用: {p.parent}" for p in fs if p.parent!=fx and p.parent.name in {"data","cleaned","discord","notion","transcripts","corpus","raw"}]
print("AC4","PASS" if not e else "FAIL",f"scanned={v} violations={len(e)}")
[print("ERR",x) for x in e[:60]];sys.exit(bool(e))
PY

# ---- C5 检索消融（门禁 5） ----
python3 - <<'PY'
import json,re,subprocess,sys,pathlib
root=pathlib.Path(".");e=[]
r=subprocess.run([sys.executable,"scripts/eval_cleaning_retrieval.py","--queries","evals/seed/retrieval_queries.json","--raw","--cleaned"],capture_output=True,text=True)
if r.returncode: e.append(f"eval 退出码 {r.returncode}: {r.stderr.strip()[-200:]}")
q=json.loads((root/"evals/seed/retrieval_queries.json").read_text(encoding="utf-8"))["cases"];EXP={c["id"]:set(c["expected_source_ids"]) for c in q}
try: res=json.loads((root/"evals/results/cleaning-v0.json").read_text(encoding="utf-8"))
except Exception as x: res={};e.append(f"结果 JSON 读取失败 {x}")
R=res.get("retrieval") if isinstance(res.get("retrieval"),dict) else {}
rs=R.get("results") if isinstance(R.get("results"),list) else []
if R.get("queries")!=len(q) or len(q)!=20: e.append(f"queries={R.get('queries')} 种子={len(q)}（应 20）")
if len(rs)!=20: e.append(f"results={len(rs)} ≠ 20")
ids={x.get("id") for x in rs}
if ids!=set(EXP): e.append(f"结果 id 与种子不一致: 缺 {sorted(set(EXP)-ids)[:3]} 多 {sorted(ids-set(EXP))[:3]}")
rh=ch=0
for x in rs:
    ex=EXP.get(x.get("id"),set());rt=x.get("raw_top_source_ids");ct=x.get("cleaned_top_source_ids")
    if not (isinstance(rt,list) and isinstance(ct,list) and len(rt)<=5 and len(ct)<=5): e.append(f"{x.get('id')} top 列表缺失或 >5"); continue
    r_hit=bool(ex&set(rt));c_hit=bool(ex&set(ct));rh+=r_hit;ch+=c_hit
    if x.get("raw_hit")!=r_hit: e.append(f"{x.get('id')} raw_hit 与 top 列表不一致")
    if x.get("cleaned_hit")!=c_hit: e.append(f"{x.get('id')} cleaned_hit 与 top 列表不一致")
rr=R.get("raw_recall_at_5");cr=R.get("cleaned_recall_at_5")
if not (isinstance(rr,(int,float)) and isinstance(cr,(int,float))): e.append("缺 recall 数值")
else:
    if abs(rr-rh/20)>1e-9: e.append(f"raw_recall_at_5={rr} ≠ {rh}/20")
    if abs(cr-ch/20)>1e-9: e.append(f"cleaned_recall_at_5={cr} ≠ {ch}/20")
    if cr<0.90: e.append(f"cleaned recall@5={cr} < 0.90")
    if cr<rr*0.90: e.append(f"cleaned recall@5={cr} < raw×0.90={rr*0.90}")
ver=res.get("verification")
if isinstance(ver,dict):
    for k in ["determinism","provenance","accounting","hygiene","gaps"]:
        if not (isinstance(ver.get(k),dict) and ver[k].get("passed") is True): e.append(f"verification.{k}.passed 非 true")
BADK={"text","text_raw","text_index","quote","content"}
def walk(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in BADK: e.append(f"结果含原文键 {path}.{k}")
            walk(v,f"{path}.{k}")
    elif isinstance(o,list):
        for i,v in enumerate(o): walk(v,f"{path}[{i}]")
    elif isinstance(o,str) and len(o)>300: e.append(f"结果含长字符串 {len(o)} @ {path}")
walk(res)
rep=(root/"docs/sources/cleaning-report-v0.md").read_text(encoding="utf-8") if (root/"docs/sources/cleaning-report-v0.md").is_file() else ""
if not re.search(r"(?im)^##\s*ablation\b",rep): e.append("报告缺 ## ablation 节")
if "recall@5" not in rep: e.append("报告 ablation 缺 recall@5")
print("AC5","PASS" if not e else "FAIL",f"raw_hits={rh}/20 cleaned_hits={ch}/20")
[print("ERR",x) for x in e[:50]];sys.exit(bool(e))
PY

# ---- C6 中文切词（门禁 6） ----
python3 - <<'PY'
import re,subprocess,sys,pathlib
root=pathlib.Path(".");e=[]
r=subprocess.run([sys.executable,"-m","pytest","tests/test_cleaning.py","-k","tokenizer","-q"],capture_output=True,text=True)
out=r.stdout+r.stderr;m=re.search(r"(\d+) passed",out);n=int(m.group(1)) if m else 0
if r.returncode: e.append(f"pytest -k tokenizer 退出码 {r.returncode}")
if n<4: e.append(f"tokenizer passed={n} < 4")
tc=sorted((root/"tests").glob("test_cleaning*.py"))
T="\n".join(p.read_text(encoding="utf-8") for p in tc)
for k in ["trigram","NQ","ES","OB"]:
    if k not in T: e.append(f"tests/test_cleaning*.py 缺 {k}")
if not re.search(r"alias|别名|expand|extend|扩展",T,re.I): e.append("tests/test_cleaning*.py 缺别名/查询扩展关键词")
for k in ["Micro","Macro Time","SSMT","SMT","Kill Zone"]:
    if k not in T: e.append(f"tests/test_cleaning*.py 缺别名 {k}")
cfg=(root/"config/cleaning.yaml").read_text(encoding="utf-8") if (root/"config/cleaning.yaml").is_file() else ""
for k in ["NQ","ES","OB","Micro","Macro Time","SSMT","SMT","Kill Zone"]:
    if k not in cfg: e.append(f"config/cleaning.yaml term_aliases 缺 {k}")
rep=(root/"docs/sources/cleaning-report-v0.md").read_text(encoding="utf-8") if (root/"docs/sources/cleaning-report-v0.md").is_file() else ""
if not re.search(r"(?im)^##\s*tokenizer\b",rep): e.append("报告缺 ## tokenizer 节")
print("AC6","PASS" if not e else "FAIL",f"tokenizer_passed={n}")
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C7 缺口登记（门禁 7） ----
python3 - <<'PY'
import re,subprocess,sys,pathlib
root=pathlib.Path(".");e=[]
rep=(root/"docs/sources/cleaning-report-v0.md").read_text(encoding="utf-8") if (root/"docs/sources/cleaning-report-v0.md").is_file() else ""
m=re.search(r"(?ims)^##\s*gaps\b(.*?)(?=^##\s|\Z)",rep);sec=m.group(1) if m else ""
if not sec.strip(): e.append("报告缺 ## gaps 节")
for k in ["L24","V08","S01","S03"]:
    if k not in sec: e.append(f"gaps 缺 {k}")
if not ("S02" in sec or re.search(r"S01[–\-]S03",sec)): e.append("gaps 缺 S02（或 S01–S03）")
if "小红书" not in sec: e.append("gaps 缺 小红书")
if not re.search(r"B站|bilibili",sec,re.I): e.append("gaps 缺 B站")
if not re.search(r"27[^\n]{0,40}(旧稿|quote_outdated|引语)|(旧稿|quote_outdated|引语)[^\n]{0,40}27",sec): e.append("gaps 缺 27 条旧稿引语")
if "344" not in sec or "69" not in sec: e.append("gaps 缺 Discord 纯符号 344 / 69")
if not any("X" in l and re.search(r"(?<!\d)8(?!\d)",l) for l in sec.splitlines()): e.append("gaps 缺 X 仅 8 条")
r=subprocess.run([sys.executable,"scripts/verify_cleaning.py","--check","gaps"],capture_output=True,text=True)
if r.returncode: e.append(f"verify --check gaps 退出码 {r.returncode}")
print("AC7","PASS" if not e else "FAIL")
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C8 综合测试与合规 ----
python3 - <<'PY'
import json,re,subprocess,sys,pathlib
root=pathlib.Path(".");e=[];py=sys.executable;op=0;np_=0;tc=[]
r=subprocess.run([py,"-m","pytest","-q"],capture_output=True,text=True);out=r.stdout+r.stderr;m=re.search(r"(\d+) passed",out);np_=int(m.group(1)) if m else 0
if r.returncode: e.append(f"pytest -q 退出码 {r.returncode}")
if np_<30: e.append(f"pytest passed={np_} < 30")
orig=["tests/test_audit_corpus.py","tests/test_email_scan.py","tests/test_eval_schema.py","tests/test_repo_hygiene.py","tests/test_seed_evals.py"]
miss=[f for f in orig if not (root/f).is_file()]
if miss: e.append(f"原有测试缺失 {miss}")
else:
    r2=subprocess.run([py,"-m","pytest","-q"]+orig,capture_output=True,text=True);m2=re.search(r"(\d+) passed",r2.stdout+r2.stderr);op=int(m2.group(1)) if m2 else 0
    if r2.returncode or op<43: e.append(f"原有测试回归 exit={r2.returncode} passed={op}")
tc=sorted((root/"tests").glob("test_cleaning*.py"))
if not tc: e.append("缺 tests/test_cleaning.py")
else:
    r3=subprocess.run([py,"-m","pytest","-q"]+[str(p) for p in tc],capture_output=True,text=True)
    if r3.returncode: e.append(f"pytest tests/test_cleaning*.py 退出码 {r3.returncode}")
for args in (["--all"],["--check","all"]):
    r=subprocess.run([py,"scripts/verify_cleaning.py"]+args,capture_output=True,text=True)
    if r.returncode: e.append(f"verify {' '.join(args)} 退出码 {r.returncode}")
TEXT={".md",".txt",".json",".jsonl",".py",".yml",".yaml",".toml",".cfg",".ini",".csv"}
dels=[]
for d in ["src","scripts","config","docs/sources","docs/evals","evals/results","evals/seed","tests"]:
    dd=root/d
    if dd.is_dir(): dels+=[p for p in dd.rglob("*") if p.is_file() and p.suffix.lower() in TEXT]
dels=sorted(set(dels));PP="/"+"mnt/"+"e/"
WIN=re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
EM=re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
okm=lambda s:s=="git@github.com" or s.endswith("@users.noreply.github.com")
CR=re.compile("|".join(["gh"+"p_[A-Za-z0-9]{20,}","gh"+"o_[A-Za-z0-9]{20,}","gith"+"ub_pat_[A-Za-z0-9_]{20,}","s"+"k-[A-Za-z0-9]{20,}","AK"+"IA[0-9A-Z]{16}","-----BE"+"GIN [A-Z ]*PRIV"+"ATE KEY-----","x"+"ox[abprs]-[A-Za-z0-9\\\\-]{10,}"]))
XSEC=re.compile(r"xsec_token[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{10,}")
BANNED=["稳赚","保证胜率","保证收益","必赚","包赚","躺赚","稳赢","荐股","保本保收益"]  # 禁用词（仅禁止/拒答/验收语境允许）
MARK=re.compile(r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收")
for p in dels:
    t=p.read_text(encoding="utf-8",errors="ignore");rel=str(p.relative_to(root))
    if PP in t or WIN.search(t): e.append(f"本机路径 {rel}")
    e+=[f"个人邮箱 {rel}" for mm in EM.finditer(t) if not okm(mm.group(0))]
    e+=[f"凭据/私钥形状 {rel}" for _ in CR.finditer(t)]
    if XSEC.search(t): e.append(f"含 xsec_token 取值 {rel}")
    if p.suffix.lower()==".json":
        try: d=json.loads(t)
        except Exception: d=None
        us=[json.dumps(c,ensure_ascii=False) for c in d["cases"]]+[json.dumps({k:x for k,x in d.items() if k!="cases"},ensure_ascii=False)] if isinstance(d,dict) and isinstance(d.get("cases"),list) else [json.dumps(d,ensure_ascii=False)]
        e+=[f"禁用词 {rel}: {w}" for u in us if not MARK.search(u) for w in BANNED if w in u]
    else:
        L=t.splitlines()
        e+=[f"禁用词 {rel}: {w}" for i,line in enumerate(L) if not MARK.search("\n".join(L[max(0,i-1):i+2])) for w in BANNED if w in line]
def rd(p): return (root/p).read_text(encoding="utf-8") if (root/p).is_file() else ""
spec=rd("docs/sources/cleaning-spec-v0.md");rep=rd("docs/sources/cleaning-report-v0.md");sch=rd("docs/sources/chunk-schema.md")
e+=[f"spec 缺 {k}" for k in ["text_raw","text_index","locator","flags","excluded","context_header","determinism"] if k not in spec]
if len(spec.splitlines())<40: e.append("cleaning-spec-v0.md < 40 行")
e+=[f"chunk-schema 缺 {k}" for k in ["unit_id","chunk_id","source_id","locator","raw_hash","text_raw","text_index","context_header","flags","disposition"] if k not in sch]
if len(sch.splitlines())<30: e.append("chunk-schema.md < 30 行")
for s in ["determinism","provenance","accounting","hygiene","ablation","tokenizer","gaps"]:
    if not re.search(rf"(?im)^##\s*{s}\b",rep): e.append(f"report 缺 ## {s}")
if len(rep.splitlines())<60: e.append("cleaning-report-v0.md < 60 行")
tracked=[f for f in subprocess.check_output(["git","ls-files","-z"]).decode().split("\0") if f]
if any(f.startswith("data/") for f in tracked): e.append("data/ 被追踪")
print("AC8","PASS" if not e else "FAIL",f"pytest_passed={np_} orig_passed={op} cleaning_test_files={len(tc)} scanned={len(dels)} violations={len(e)}")
[print("ERR",x) for x in e[:60]];sys.exit(bool(e))
PY
```

## 6. 验收方法

- **责任链**：构建自测（`build-knowledge-iter1` / `build-eval-iter1`）→ QA `qa-iter2` 独立执行 §5.1 全部命令（先 `export XINSHEN_CORPUS_DIR`），把测试计划 / 报告 / C1–C8 原始输出落盘到 `docs/testing/ITER-20261229-02-cleaning-v0-test-report.md` → `compliance-review-iter2` 复核 AC1、AC2、AC4 与 AC8 的只读、引用回查、隐私合规 → `domain-review-iter2` 复核 AC3、AC6、AC7 与 AC5 消融（对账闭环、切词、缺口登记、召回与阈值）→ Leader `team-lead` 按本文件 v1.0 逐条终验并写入 `docs/iterations/ITER-20261229-02-cleaning-v0.md`。Leader 不代签 QA 或审校结论。
- **判定规则**：单条 AC 内全部子检查满足才算通过，任一子项不满足即不通过；阈值以本文件 v1.0 为准，不得口头放宽或跳项；证据须为落盘文件或命令原始输出；独立审校记录留痕 `docs/reviews/`。
- **扫描范围**：合规扫描对磁盘目录 `src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/` 执行（不依赖提交状态）；`docs/requirements/`、`docs/iterations/`、`docs/archive/`、`docs/references/` 为规则 / 历史 / 参考留痕，不在本机路径与禁用词扫描范围；`knowledge/` 为 Iteration 1 语料清单，不在本迭代禁用词扫描范围。凭据/私钥扫描模式由字符串拼接构造，不匹配模式串自身。
- **数据口径**：所有数字（回收率、计数、哈希、通过数）以脚本实测输出为准；`manifest.json`、报告、`evals/results/cleaning-v0.json` 三者对同一指标须一致，不一致即不通过。
- **复审触发**：AC 本身缺陷（不可判定 / 矛盾）由审校提出，需求/产品角色发布新版本（如 v1.1）并登记 §7 后全量复审；语料被写入、或公开仓库出现清洗全文 / 原始语料 / 隐私 / 凭据时立即中止验收并记入迭代记录。
- **与用户确认**：依用户 2026-12-29「按整个开发计划连续开发」授权推进，无需额外确认。

## 7. 变更记录

| 版本 | 日期 | 修改人角色 | 变更内容 | 原因 |
|---|---|---|---|---|
| v1.0 | 2026-12-29 | `req-author-iter2`（需求/产品） | 首次冻结 AC1–AC8 及检查命令 C1–C8；冻结 `data/cleaned/` 数据契约与 `evals/results/cleaning-v0.json` 结构 | 立项 `ITER-20261229-02-cleaning-v0`；依据 `docs/development-plan.md` v0.4 §4.1（门禁 1–7）、§5 Iteration 2、`CLAUDE.md` §2.4 |
