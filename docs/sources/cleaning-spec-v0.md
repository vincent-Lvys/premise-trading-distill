# 清洗管线规格 v0（Iteration 2 / S1）

> 范围：把 Iteration 1 的只读语料（L1：术语修复版文字稿 / 课本 / Notion / Discord 去重版 / 背景来源）确定性清洗为 L2 派生层 `data/cleaned/`。本文件只描述规则与契约；实测数字见 `docs/sources/cleaning-report-v0.md`，字段逐项定义见 `docs/sources/chunk-schema.md`。
>
> 本管线只用 Python 标准库 + PyYAML；无网络、无 LLM、无时间戳、无随机数；对语料严格只读。

## 1. 输入与输出

- 输入（只读，由 `$XINSHEN_CORPUS_DIR` 指向）：
  - `knowledge/source_manifest.json`（109 个来源：65 份修复文字稿、13 份课本、26 页 Notion、Discord 去重版、X 推文、B站动态、小红书笔记、官网 About 页）。
  - 去重映射 `distill_20261226/dedupe/duplicate_sessions.json`（4 对：V06→L03、V21→L15、V22→L16、V24→L19）。
  - 术语修复日志 `distill_20261226/repair_log.jsonl`（仅用于打 `asr_risk` 标记，不参与排除）。
- 输出（`--out`，默认 `data/cleaned/`，已 gitignore，不入库）：
  - `segments.jsonl`：每个原子输入单元一行（canonical 引用层）。
  - `chunks.jsonl`：每个检索单元一行（`text_index` 检索层）。
  - `excluded.jsonl`：每个被排除单元一行（`unit_id` + `locator` + `reason`，不静默丢数据）。
  - `manifest.json`：六个顶层整数计数（`input_units`/`indexed`/`excluded`/`duplicate`/`merged`/`chunks`），不含任何日期或时间戳。
- 入口命令：
  - `python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --out data/cleaned --config config/cleaning.yaml`
  - `python3 scripts/verify_cleaning.py --check all`（或 `--all`，依次运行 determinism、provenance、accounting、hygiene、gaps）。
  - 两个脚本都能在仓库根直接运行：自行把 `src/` 插入 `sys.path`，不依赖 `pip install`。

## 2. 双轨字段：text_raw 与 text_index

- `text_raw` 是**唯一可作 `quote` 的 canonical 层**：文字稿取时间码之后的原文（去首尾空白），课本/Notion/官网取源文件对应行的原样切片，Discord 取 `content` 原字段，X 取 `text` 原字段，B站/小红书取标题原文。管线绝不改写、补标点、翻译或润色 `text_raw`。
- `text_index` 是**检索层，永不作 quote**：NFKC 归一化、去零宽/控制字符、空白折叠；Markdown 去标题符号/列表符号/强调符号/图片与链接语法/分隔线；按 `config/cleaning.yaml` 的 `boilerplate` 正则剔除模板行（例如「加入社区」「本页内容为小新神本人原创」「子页面」「数据库视图」等）；对疑似邮箱做掩码（`[邮箱已脱敏]`，保留 `text_raw` 原样）；对分享链接里的令牌取值（小红书 `xsec` 参数）在 `text_index` 掩码为 `[令牌已脱敏]`（`text_raw` 保留原消息）；最后剔除五个固定页眉/元数据标记（`本地 Whisper`、`原始音频见`、`术语修复版`、`Notion page id:`、`app 链接:`），保证任何 chunk 的 `text_index` 0 命中。
- `context_header` 只出现在 chunk 的 `text_index` 前缀与 `context_header` 字段，**不进入 `text_raw`**；单单元 chunk 的 `text_raw` 必不含 `context_header`。
- 每个 segment 同时有 `text_raw` 与 `text_index`；每个 chunk 的 `text_index` 必以 `context_header` 开头。

## 3. 解析规则（逐来源）

- **文字稿（`video_transcript`）**：跳过文件头的标题/来源行，按行级 `^[hh:mm:ss]` 时间码切原子单元（本语料 4,137 段）；`locator = {file} [hh:mm:ss–hh:mm:ss] @char:0-{len(text_raw)}`；`flags` 记录 `doc_origin:transcript_fixed_v6`、`no_punct`（无标点）、`asr_risk`（该文件该时间码被术语修复日志触及）、`filler_heavy`（口语填充词密度高）、`pii_masked` 等。
- **课本（`textbook`）**：按 Markdown 标题层级（H1–H3）切块，标题栈拼成标题路径；`locator = {file} §{标题路径} L{起}-L{止}`（行号 1-based，闭区间，`text_raw` 即该行区间的原样切片）；块内尾部空行与 `---` 分隔线裁掉；超过 `max_chunk_chars` 的块在行边界切成多个单元（各自保留行号区间）；`flags` 标 `doc_origin:textbook_synthesis`（编者整理，不是原话）。
- **Notion（`notion_page`）**：跳过首行 `# 标题` 与 `- Notion page id:` / `- 链接:` / `- app 链接:` 元数据行（不产生单元，也不进入任何 `text_raw`）；标题前的导语块以页面标题为标题路径；其余按 H1–H3 切块，规则同课本；`flags` 标 `doc_origin:author_notion`（第三方 Prop Firm 手册改标 `doc_origin:third_party_manual`，不冒充小新神原话）；模板行只从 `text_index` 剔除并打 `boilerplate_removed`。
- **官网（`official_website`）**：按 Markdown 切块（本语料 1 单元），`doc_origin:official_website`。
- **Discord（`discord_dedup`）**：一条消息一个原子单元（`locator = @{message_id}`）；超过 `max_chunk_chars` 的长消息在句末/换行处切成多个单元，`locator = @{message_id} @char:{start}-{end}` 并打 `split_long_unit`；`text_index` 从 `content` 构造（去自定义表情、频道/用户提及、`@everyone`/`@here`、Markdown 强调），`text_raw` 保持 `content` 原样。
- **X（`x_tweets`）**：一条推文一个单元（`locator = @{tweet_id}`），`text_raw` 为 `text`，回复打 `x_reply`，日期由 `created_at` 解析后进 `context_header`。
- **B站动态（`bilibili_dynamics`）**：`text` 为 `null`、无正文，仅 `archive.title`；每条约单元 `locator = @{dynamic_id}`，`text_raw` = 标题，全部 `excluded`（`reason = metadata_only_no_text`，`flags` 含 `metadata_only`）。
- **小红书（`xiaohongshu_notes`）**：只有标题与链接，每条约单元 `locator = @{note_id}`，`text_raw` = 标题，全部 `excluded`（`reason = metadata_only_link_only`）；**链接令牌字段从不读取、不写入任何输出**。

## 4. 排除规则与去向（不静默丢数据）

- 每个输入单元恰有一个 `disposition`：`indexed`（单单元 chunk）、`merged`（多单元 chunk 的成员）、`excluded`（入 `excluded.jsonl`）、`duplicate`（重复场次的删减版）。
- 排除规则按顺序判定（命中即停）：
  1. 来源级强制排除：B站 `metadata_only_no_text`、小红书 `metadata_only_link_only`；
  2. `empty`：`text_raw` 去空白后为空；
  3. `low_info_url`：整条是纯 URL；
  4. `low_info_symbols`：整条只由符号/表情组成（`^[\W_]+$`）；
  5. `chitchat`：文字稿中命中 `chitchat_patterns`（抽奖、弹幕、试音、能听到、喂喂）的直播闲聊/设备测试片段；
  6. `too_short`：`text_index` 长度 < `min_chars`。
- 重复场次：`duplicate_sessions.json` 里 `cut` 一侧（V06/V21/V22/V24）的全部单元标 `duplicate`，`flags` 含 `duplicate_of:{full}` 与 `duplicate_cut`，保留在 `segments.jsonl`，不进入任何 chunk；`full` 一侧（L03/L15/L16/L19）正常参与切块。
- `excluded.jsonl` 的 `unit_id` 集合必须等于 `segments.jsonl` 中 `disposition=excluded` 的集合；排除项、重复项都不得出现在任何 chunk 的 `unit_ids` 里。
- 规则不确定的内容只打 `flags`（如 `asr_risk`、`filler_heavy`、`no_punct`），不排除。

## 5. 切块（chunk）规则

- 仅**同一文字稿文件的相邻候选单元**可合并：序号相邻、时间码间隔 ≤ `max_time_gap_seconds`、合并后正文（各单元 `text_index` 之和）≤ `max_chunk_chars`、每 chunk 至多 `max_segments_per_chunk`（=3）个单元；被排除/重复的单元会打断相邻关系，超长间隔不合并。
- 其余来源（课本/Notion/官网/Discord/X）一律「一单元一 chunk」（单单元 chunk）。
- 单单元 chunk：`text_raw`、`raw_hash` 与该 segment 完全一致；多单元 chunk：`text_raw = null`（禁止拼接伪连续原文），`raw_hash = "sha256:" + sha256("|".join(各 unit 的 raw_hash))`，`locator` 用首尾时间码 `{file} [首–尾] @char:0-{首单元长度}`。
- `raw_hash`：segment 为 `"sha256:" + sha256(text_raw 的 UTF-8)`；chunk 按上一条规则。
- `context_header` 形如 `【来源 {source_id}｜{标题}｜{章节路径或时间码或日期}】`；单单元 chunk 用单元的 header，多单元 chunk 用首尾时间码重建。

## 6. 配置（`config/cleaning.yaml`）

- 必含键：`min_chars`、`max_segments_per_chunk`（=3）、`max_chunk_chars`（≤1200）、`chitchat_patterns`、`boilerplate`、`term_aliases`。
- `term_aliases` 为映射，供检索查询扩展双向使用（`NQ`/`ES`/`OB`、`Micro`/`Macro Time`、`SSMT`/`SMT`、`Kill Zone` 等）；`cleaning` 管线本身不读它。
- 阈值全部是确定性常量：同输入 + 同配置 + 同 manifest 的输出逐字节一致。

## 7. 校验与确定性（determinism）

- `scripts/verify_cleaning.py` 五项检查：
  - `determinism`：重跑清洗两次到临时目录，输出树 SHA-256 一致、与 `data/cleaned/` 一致、`manifest.json` 无日期、运行前后语料文件哈希差异 0；
  - `provenance`：按 manifest 重新读取源文件，逐条回查每个 segment/chunk 的 `locator` 与 `text_raw`，并要求种子引文（valid 5 条）在 canonical `text_raw` 归一化后 100% 子串命中；
  - `accounting`：对账等式与 chunk 覆盖闭环（`input_units == len(segments) == indexed+excluded+duplicate+merged`）；
  - `hygiene`：chunk `text_index` 固定标记 0 命中（且语料中标记存在，非空转）、邮箱形状 0 命中、链接令牌取值形状 0 命中、公开交付物合规扫描 0 违规、fixture 约束、`data/` 被 gitignore；
  - `gaps`：报告 `## gaps` 节登记 6 项已知缺口。
- 确定性约定：按 manifest 顺序遍历来源与单元；JSON 以固定键序、`ensure_ascii=False`、LF 换行写出；`manifest.json` 只有整数；不写绝对路径、时间戳或随机数。
- `scripts/clean_corpus.py` 只写 `--out` 目录；`scripts/verify_cleaning.py` 的 determinism 只写系统临时目录；语料目录只读。
- 字段级契约见 `docs/sources/chunk-schema.md`；实测计数、消融与缺口登记见 `docs/sources/cleaning-report-v0.md`。
