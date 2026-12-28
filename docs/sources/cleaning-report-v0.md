# 清洗报告 v0（Iteration 2 / `data/cleaned/` 实测）

> 本文件记录 `scripts/clean_corpus.py` 在只读语料（`$XINSHEN_CORPUS_DIR`）上的实测结果与 `scripts/verify_cleaning.py` 五项校验结论。所有数字来自实际运行输出，不手写估算；复现命令见各节。
>
> 输入：109 个 manifest 来源（65 文字稿 + 13 课本 + 26 Notion + Discord 去重版 + X + B站 + 小红书 + 官网）；输出：`data/cleaned/` 4 个文件（本地派生层，已 gitignore，不入库）。
>
> 汇总：`input_units=23530`，`indexed=17115`，`excluded=2570`，`duplicate=204`，`merged=3641`，`chunks=18364`。

## determinism

- 复现：`python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --out data/cleaned --config config/cleaning.yaml`；`python3 scripts/verify_cleaning.py --check determinism`。
- 同一输入 + 同一配置分别重跑到两个临时目录：两次输出树 SHA-256 一致；`data/cleaned/` 与重跑结果一致（4 个文件逐字节相同）；`tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2`。
- 原始只读：运行前后按 manifest 对全部来源文件做 SHA-256 快照，差异 `corpus_diff=0`（语料未被写入）。
- `manifest.json` 只有 6 个顶层整数键（`input_units`/`indexed`/`excluded`/`duplicate`/`merged`/`chunks`），不含日期/时间戳；所有输出不含本机绝对路径、随机数、运行时间。
- 输出规模：`segments.jsonl` 13,241,921 字节、`chunks.jsonl` 13,056,379 字节、`excluded.jsonl` 302,997 字节、`manifest.json` 124 字节（合计约 26.6 MB）。
- 确定性测试：`python3 -m pytest tests/test_cleaning.py -k deterministic -q` → 5 passed（4 个 determinism 测试：双跑树哈希一致、manifest 无日期、fixture 语料只读、unit/chunk 哈希与 ID 稳定；另有 1 个 tokenizer 短查询回退确定性测试名称含 deterministic）。
- 校验：`verify_cleaning.py --check determinism` 退出 0（PASS）。

## provenance

- 复现：`python3 scripts/verify_cleaning.py --check provenance`。
- 回查口径：按 `knowledge/source_manifest.json` 的 `source_id`/`path` 重新打开每个源文件；文字稿按 `[hh:mm:ss]` 重取该时间码原句，课本/Notion/官网按行号区间重切原文，Discord 按消息 id（及 `@char` 切片）重取 `content`，X/B站/小红书按 id 重取；与 `text_raw` 做「去空白 + 去零宽」归一化比对。全部 23,530 个 segment 与 18,364 个 chunk 的 `locator` 回查通过（100%），locator 形式检查 0 拒绝。
- segment 分布（按来源类型）：`video_transcript` 4,137、`textbook` 264、`notion_page` 271、`discord_dedup` 18,813、`x_tweets` 8、`bilibili_dynamics` 12、`xiaohongshu_notes` 24、`official_website` 1。
- `raw_hash`：每个 segment 满足 `raw_hash == "sha256:" + sha256(text_raw)`；单单元 chunk 的 `text_raw`/`raw_hash` 与 segment 完全一致（17,115 个）；多单元 chunk 的 `text_raw` 为 `null`，`raw_hash` 由各 unit `raw_hash` 以 `|` 连接后二次 sha256（1,249 个多单元 chunk：106 个 2 单元 + 1,143 个 3 单元）。
- 种子引用匹配：`evals/seed/citation_cases.json` 的 5 条 valid（CC-01 `XS-BOOK-05`、CC-02 `XS-BOOK-06`、CC-03 `XS-V43`、CC-04 `XS-NOTION-15`、CC-05 `XS-Discord`）在同 `source_id` + `file` 的 segment `text_raw` 归一化后 100% 子串命中（`valid_quotes=5/5`）。
- 双轨约束：每条 chunk 的 `context_header` 非空且 `text_index` 以其开头；单单元 chunk 的 `text_raw` 不含 `context_header`；`text_index` 仅作检索，不作 quote。
- 校验：`verify_cleaning.py --check provenance` 退出 0（PASS，`segments=23530 chunks=18364 valid_quotes=5/5`）。

## accounting

- 复现：`python3 scripts/verify_cleaning.py --check accounting`。
- 对账等式：`input_units (23530) == len(segments.jsonl) (23530) == indexed (17115) + excluded (2570) + duplicate (204) + merged (3641)`；`chunks == len(chunks.jsonl) == 18364`。
- 来源去向：文字稿 4,137 = merged 3,641 + indexed 195 + duplicate 204 + excluded 97；Discord 18,813 = indexed 16,380 + excluded 2,433；Notion 271 = indexed 269 + excluded 2；课本 264 = indexed 262 + excluded 2；X 8 = indexed 8；官网 1 = indexed 1；B站 12 = excluded 12；小红书 24 = excluded 24。
- 排除原因（合计 2,570，全部写入 `excluded.jsonl`）：`too_short` 2,317（Discord 2,310 + 文字稿 3 + 课本 2 + Notion 2）、`chitchat` 94（文字稿）、`low_info_symbols` 69（Discord）、`low_info_url` 54（Discord）、`metadata_only_link_only` 24（小红书）、`metadata_only_no_text` 12（B站）。
- 重复场次：`duplicate=204`，全部来自 4 对同场直播的删减版：`XS-V06` 91、`XS-V21` 60、`XS-V22` 21、`XS-V24` 32；`flags` 含 `duplicate_of:<full>` 与 `duplicate_cut`，保留在 `segments.jsonl`，不进入任何 chunk；正本 L03/L15/L16/L19 正常切块。
- 合并闭环：`merged` 的 3,641 个单元恰好组成 1,249 个多单元 chunk（每 chunk ≤ 3 单元）；`indexed` 的 17,115 个单元各成 1 个单单元 chunk；`chunks = 17115 + 1249 = 18364`。`indexed`+`merged` 单元被 `chunks.jsonl` 的 `unit_ids` 恰好覆盖一次；`excluded`/`duplicate` 单元不出现在任何 `unit_ids` 中。
- 长单元拆分：Discord 11 条超过 `max_chunk_chars` 的消息被切成 25 个 `@<id> @char:start-end` 单元（3 条各 3 段 + 8 条各 2 段 = 25 个 `split_long_unit` 单元；18,799 条消息 → 18,813 个 Discord segment，+14；源 `content` 长度 1,220–2,867 字符），拆后每个 chunk 正文 ≤ 1200 字符；全部 chunk 正文（`text_index` 去掉 `context_header` 前缀与换行后）最大 1,199、平均 53.1 字符，chunk `text_index` 合计 1,850,411 字符。
- 校验：`verify_cleaning.py --check accounting` 退出 0（PASS）。

## hygiene

- 复现：`python3 scripts/verify_cleaning.py --check hygiene`。
- 固定页眉/元数据标记：5 个标记（`本地 Whisper`、`原始音频见`、`术语修复版`、`Notion page id:`、`app 链接:`）在全部 chunk 的 `text_index` 中 0 命中；语料侧非空转自检通过——65/65 份文字稿含「本地 Whisper」「原始音频见」「术语修复版」，26/26 页 Notion 含「Notion page id:」「app 链接:」。解析时页眉行/元数据行不产生单元，正文里偶然出现的标记词也从 `text_index` 清除（`text_raw` 保留原样）。
- 模板行清理：`boilerplate_removed` 标记 96 个 segment（Notion 图片行、社区/频道模板行、版权行、子页面行等只从 `text_index` 剔除）。
- PII：`text_raw` 中邮箱形状共 5 处（Notion 第 23 页 2 个 segment 各 2 处 + Discord 1 条消息 1 处），`text_index` 中已替换为 `[邮箱已脱敏]`（`pii_masked` 标记 3 个 segment），全部 chunk 的 `text_index` 邮箱形状 0 命中；`text_raw` 保持原文不变。Discord context header 只用时间标签，不引入频道名/他人昵称。
- 链接令牌：小红书 24 条仅读取 `note_id`/`title`/`date`，令牌字段从不读取、不写入；Discord 有 6 条消息含小红书分享链接（`xsec` 参数），其取值在 `text_index` 中掩码为 `[令牌已脱敏]`（`text_raw` 保留原消息，同邮箱掩码口径）；全部 chunk 的 `text_index` 与公开交付物中链接令牌取值形状 0 命中（`text_raw` 属 canonical 引用层，原文不变）。
- 公开仓库合规扫描（`src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`）：扫描 48 个文本文件，违规 0（本机路径 0、个人邮箱形状 0、凭据/私钥形状 0、禁用词正向命中 0、链接令牌取值 0）。
- `data/` 隔离：`git check-ignore -q data/cleaned/chunks.jsonl` 退出 0；`git ls-files` 不含 `data/`、`private/`、语料/转写目录、`discord_xinshen_dedup.jsonl`、媒体或数据库文件。
- 合成 fixture：`tests/fixtures/cleaning/` 共 13 个文件、12,998 字节（≤ 200 KB），全部为自造合成内容。自检：按 8 字符滑窗对 109 个语料源文件比对（NFKC + 小写 + 去空白归一化），fixture 归一化文本 6,331 字符中 18 字符命中（0.28%），仅为测试去标记逻辑所必需的通用标记词 `本地 Whisper` 的 2 处命中（`T01.md`、`notion.md` 各 1 处，最长连续 9 字符），其余 11 个文件 0 命中；收紧为每窗 ≥3 个 CJK 字符口径为 0 命中。`tests/test_cleaning.py` 同口径自检 23,213 字符中 54 字符命中（0.23%，为 6 处 `本地 Whisper` 标记字面量，最长 9 字符；≥3 CJK 口径 0）。路径不含 `@`，无 `data`/`cleaned`/`discord`/`notion`/`transcripts`/`corpus`/`raw` 子目录。
- 校验：`verify_cleaning.py --check hygiene` 退出 0（PASS）。

## ablation

- 复现：`python3 scripts/eval_cleaning_retrieval.py --queries evals/seed/retrieval_queries.json --raw --cleaned`；结果落盘 `evals/results/cleaning-v0.json`（`retrieval.queries == 20`）。
- 消融定义：`--raw` 用 `segments.jsonl` 全部单元的 `text_raw` 建 FTS5 `trigram` 索引；`--cleaned` 用 `chunks.jsonl` 的 `text_index` 建索引；两者共用同一 tokenizer 与 `config/cleaning.yaml` 的 `term_aliases` 查询扩展；命中 = top-5 的 `source_id` 含任一 `expected_source_ids`。
- 实测结果（20 条查询）：`raw_recall_at_5 = 0.95`（19/20；未命中 RQ-12），`cleaned_recall_at_5 = 1.00`（20/20）。
- 阈值判定：`cleaned_recall@5 (1.00) ≥ 0.90` 通过；`cleaned_recall@5 (1.00) ≥ raw_recall@5 × 0.90 (0.855)` 通过。结论：清洗后 `recall@5` 相对 raw 不降反升（+1 条：RQ-12 在 cleaned 命中，raw 未命中），无需回退任何清洗规则。
- 归因说明：cleaned 命中提升来自 `context_header`（来源标题/章节路径/时间码）与相邻片段合并提供的上下文。保留口径：按查询级命中状态，raw 命中的 19 条查询在 cleaned 全部仍命中（19/19）；按「期望来源仍在 cleaned top-5」的严格集合口径为 18/19——唯一差异是 RQ-20 的期望来源 `XS-WEBSITE` 从 raw top-5 退出 cleaned top-5（同查询另一期望来源 `XS-X` 仍在、查询仍命中；`XS-WEBSITE` 的 1 个 chunk 仍在索引中，未被清洗删除），属 top-5 排名变化而非清洗删除。
- 结果文件只含 `id`、`raw_top_source_ids`、`cleaned_top_source_ids`、`raw_hit`、`cleaned_hit` 与 recall 数值，不含原文/引文文本。
- 独立审校复核留痕见 `docs/reviews/`（由审校角色补充）。

## tokenizer

- 复现：`python3 -m pytest tests/test_cleaning.py -k tokenizer -q` → 5 passed。
- 覆盖点：
  1. FTS5 `trigram` 对 ≥3 字中文查询可命中：`SmokeIndex` 建表 SQL 含 `tokenize='trigram'`，`build_match_query("流动性")` 生成带引号短语 `"流动性"` 并命中对应行；
  2. 1–2 字术语 `NQ`、`ES`、`OB` 的查询扩展/别名：`expand_query` 把 `NQ` 扩到「纳指 / 纳斯达克100 / Nasdaq」、`ES` 扩到「标普 / 标普500」、`OB` 扩到「订单块 / Order Block」，索引侧无字面 `NQ`/`ES`/`OB` 的文档仍经别名短语命中；
  3. 别名组 `Micro` / `Macro Time`（双向、互为别名）、`SSMT` / `SMT`（含「背离」）、`Kill Zone`（含 `Killzone`/`KZ`/「关键时段」）：`expand_query` 双向展开正确，`SmokeIndex` 检索各自命中；
  4. 短查询 LIKE 回退与确定性：2 字中文「背离」走 LIKE 回退命中，`OB` 走 LIKE 回退命中，重复检索结果一致且遵守 `limit`；
  5. 归一化：全角 `ＮＱ　与　ＥＳ` + 零宽字符归一化为 `NQ 与 ES 的 SMT`；4 字中文查询按 3 字滑窗生成短语；2 字查询返回空 MATCH 表达式交给 LIKE。
- 配置：`config/cleaning.yaml` 的 `term_aliases` 含 `NQ`、`ES`、`OB`、`Micro`、`Macro Time`、`SSMT`、`SMT`、`Kill Zone`（测试中直接加载该配置断言）。
- 报告节：`## tokenizer`（本节）。

## gaps

本迭代登记的已知缺口（6 项），均在清洗结果与下游引用中保留可见性：

1. **缺稿**：`L24`、`V08`、`S01`、`S02`、`S03`（`S01–S03`）在语料中无对应文件，已在 `knowledge/source_manifest.json` 的 `missing` 登记；清洗阶段没有输入，不产生单元，也不静默补造。`S01`、`S02`、`S03` 为同批缺失短片来源。
2. **小红书正文缺失**：`XS-XHS` 共 24 条笔记仅有标题与链接（正文需登录未采）；24 个单元全部 `excluded`（`reason=metadata_only_link_only`），检索索引 0 覆盖；链接令牌字段不入库、不输出。
3. **X 仅 8 条**：`XS-X` 仅检索到 8 条推文（全量需登录），8 个单元全部 `indexed`；样本量小，覆盖有限。
4. **B站动态无正文**：`XS-BILIBILI` 共 12 条动态，`text=null`，只有 `archive.title`；12 个单元全部 `excluded`（`reason=metadata_only_no_text`），仅作为来源登记。
5. **课本 27 条旧稿引语**：课本（`textbook_synthesis`）直接引语中有 27 条仍是旧稿（`quote_outdated` 口径，见 `docs/development-plan.md` §4.1）；本迭代只做清洗，不回改引语，`text_raw` 保持课本原样；下游引用前须回源核对，27 条旧稿引语在回查修复前不得直接当 `quote`。
6. **Discord 纯符号口径差异**：`344` 来自 `_distill_20261226/dedupe.py` 对**去重前** 22,821 条按 `clean_text` 后「仅 Unicode 表情/标点」判据的统计（`distill_20261226/dedupe/dedupe_stats.json` 字段 `kept_unicode_emoji_or_punct_only_messages`；`distill_20261226/README.md` 与 `dedupe_report.md` 称其为「去重版」，措辞不一）；`69` 既是去重版 `discord_xinshen_dedup.jsonl` 按 `^[\W_]+$` 的条数，也是 344 条的 distinct 种类数；本迭代 `low_info_symbols` 实测排除 69 条，与去重版 `^[\W_]+$` 口径一致（对去重前原始 `content` 按 `^[\W_]+$` 复算为 343 条，与 344 差 1 条，该条含一个 mention，`clean_text` 去提及后仅剩表情/标点）；清洗统一采用 69 条口径。
