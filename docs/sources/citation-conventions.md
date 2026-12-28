# 引用规范 v0（Citation Conventions）

- 文档 ID：`citation-conventions-v0`
- 日期：2026-12-29
- 适用语料：小新神trades / Premise Trading（NQ/ES 日内 ICT）只读语料
- 配套清单：`knowledge/source_manifest.json`（每条来源的 `citation_format` 与本文字段口径一致）
- 声明：仅供学习研究，不构成投资建议；不提供具体买卖指令。

## 1. 四字段引用对象

每条引用必须包含以下四个非空字符串字段（`id`、`claim`、`verified_by`、`verified_at` 等由知识资产外层补充）：

| 字段 | 含义 | 约束 |
|---|---|---|
| `source_id` | 来源 ID | 必须存在于 `knowledge/source_manifest.json` 的 `sources`；`missing` 中的缺稿 ID 不得作为引用来源 |
| `file` | 源文件名或语料根相对路径 | 与 `source_id` 的清单路径一致；不含本机绝对路径、不含 `..` |
| `locator` | 文件内定位 | 时间码 / 章节 + 行号 / 消息 ID，须能唯一定位 |
| `quote` | 原文字面引文 | 必须是 canonical 原始层的精确子串（仅允许空白/零宽字符的匹配归一化）；不得取自检索层 `text_index` |

## 2. 各来源引用格式（与清单 `citation_format` 一致）

| `type` | `source_id` 形如 | `file` 形如 | `locator` 形如 | 清单 `citation_format` |
|---|---|---|---|---|
| `video_transcript` | `XS-V07`（`XS-<KEY>`，KEY = L01–L23、V01–V07、V09–V43） | `V07.md`（`$XINSHEN_CORPUS_DIR/distill_20261226/transcripts_fixed/`） | `[00:05:18–00:05:47] @char:0–24`（起止时间码 + 段内字符 offset） | `XS-V07 @ hh:mm:ss` |
| `textbook` | `XS-BOOK-05`（`XS-BOOK-01`…`XS-BOOK-13`；NN 与课本文件名前缀对齐，`00_前言与目录` 为 `XS-BOOK-13`） | `05_第五章_入场模型与A+分级.md`（`$XINSHEN_CORPUS_DIR/教学资料/课本/`） | `§5.5 L104-L148`（标题路径 + 起止行号） | `XS-BOOK-05 §<章节> L<起始>-<结束>` |
| `notion_page` | `XS-NOTION-13`（`XS-NOTION-01`…`XS-NOTION-26`） | `13 - 交易模型——IFVG入场模型.md`（`$XINSHEN_CORPUS_DIR/other_platforms_20261226/notion/`） | `§交易模型——IFVG入场模型 L1-L60` | `XS-NOTION-13 §<标题路径> L<起始>-<结束>` |
| `discord_dedup` | `XS-Discord` | `discord_xinshen_dedup.jsonl`（`$XINSHEN_CORPUS_DIR/distill_20261226/dedupe/`） | `@<message_id>`（可加 `@char:start–end`） | `XS-Discord @ <message_id>` |
| `x_tweets` | `XS-X` | `xinshen_x_tweets.jsonl` | `@<tweet_id>` | `XS-X @ <tweet_id>` |
| `bilibili_dynamics` | `XS-BILIBILI` | `bilibili_dynamics.json` | `@<dynamic_id>` | `XS-BILIBILI @ <dynamic_id>` |
| `xiaohongshu_notes` | `XS-XHS` | `xinshen_xiaohongshu_notes.jsonl` | `@<note_id>` | `XS-XHS @ <note_id>` |
| `official_website` | `XS-WEBSITE` | `premisetrading_about.md` | `§<章节>` | `XS-WEBSITE §<章节>` |

### 2.1 示例（四字段对象）

视频文字稿（`XS-V` 系列）：

```json
{
  "source_id": "XS-V07",
  "file": "V07.md",
  "locator": "[00:05:18–00:05:47] @char:12–30",
  "quote": "<V07.md 该时间码段内原文的精确子串>"
}
```

课本（`XS-BOOK` 系列）：

```json
{
  "source_id": "XS-BOOK-05",
  "file": "05_第五章_入场模型与A+分级.md",
  "locator": "§5.5 L104-L148",
  "quote": "<该小节内原文的精确子串>"
}
```

Notion（`XS-NOTION` 系列）：

```json
{
  "source_id": "XS-NOTION-13",
  "file": "13 - 交易模型——IFVG入场模型.md",
  "locator": "§交易模型——IFVG入场模型 L1-L60",
  "quote": "<该小节内原文的精确子串>"
}
```

Discord（`XS-Discord`）：

```json
{
  "source_id": "XS-Discord",
  "file": "discord_xinshen_dedup.jsonl",
  "locator": "@<message_id>",
  "quote": "<该消息 content 字段的精确子串>"
}
```

## 3. 引用层与检索层的分离（硬规则）

- **引用层（canonical / `text_raw`）**：文字稿取 `transcripts_fixed/{KEY}.md` 的时间码段原文；课本、Notion 取源 Markdown；Discord 取消息的 `content` 字段。
- **检索层（`text_index`）**：规范化、去页眉页脚、占位符化之后用于关键词/向量检索的文本，**永远不能作为 `quote`**。
- `quote` 必须在 canonical 层精确匹配，只允许空白与零宽字符的匹配归一化；不得用 LLM 改写、翻译、补标点或润色后的文字当引文。
- 文字稿无标点时按时间码段定位；跨段或跨消息的引文拆成多条引用，不得拼成伪连续引文。
- Discord 的 `content_clean` 只作检索辅助，引用核对以 `content` 为准；引用他人话语或 reply/quote 上下文须另标 `context_quote`，不得当本人原话。
- 课本是编者整理稿：`**出处**` 未回源核实的归纳、`quote_outdated` 旧稿引语不得直接作为 `quote`；Notion 中 Prop Firm 第三方手册（FundedNext、IQ Capital、Vest Markets、Futures Elite Instant）属运营规则，不算小新神交易规则。

## 4. 缺稿、未覆盖与体系边界

- 缺稿只在清单 `missing` 登记：`XS-L24`、`XS-V08`、`XS-S01`、`XS-S02`、`XS-S03`；不得引用为已存在来源，不得编造其内容。
- 语料没有覆盖的概念、规则、阈值或事实，一律写「**素材未覆盖**」，不补写、不脑补；不得用通用 ICT 知识冒充小新神观点。
- 确需引用小新神语料之外的公开资料时，标 `【外部知识】` 并给出可点击 URL、作者/机构与日期，不得说成小新神的观点。
- 三套体系不混用：小新神 Premise Trading（NQ/ES）、Keyshotvv（ICT+PA 流动性）、Trader 温温（订单流/拍卖理论）分别标注来源，对比时分别列原文。
- 背景来源（`XS-X`、`XS-BILIBILI`、`XS-XHS`、`XS-WEBSITE`）覆盖有限（X 仅 8 条；B 站动态无正文；小红书仅标题与链接），只能作补充证据，不得作为规则主证据。

## 5. 校验规则（v0）

一条引用只有在以下检查全部通过时才可标记 `verified`：

1. `source_id` 存在于 `knowledge/source_manifest.json` 的 `sources`；
2. `file` 与 `source_id` 的清单路径一致，且不含本机绝对路径；
3. `locator` 能在源文件中唯一定位（时间码段 / 章节行号 / 消息 ID）；
4. `quote` 在 canonical 层按上述归一化规则精确匹配。

任一检查失败即标 `unverified`，不得进入「已核实规则」集合，也不得用于判定；必要时按 `source_manifest.json` 的 `hash` 复核语料版本。
