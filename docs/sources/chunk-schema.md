# `data/cleaned/` 字段契约（chunk schema v0）

> 本文件逐字段说明 `data/cleaned/` 四个文件的必填字段、类型与不变量。契约来源：`docs/requirements/REQ-20261229-02-cleaning-v0.md` §4。清洗规则见 `docs/sources/cleaning-spec-v0.md`，实测计数见 `docs/sources/cleaning-report-v0.md`。
>
> 约定：行数 = 记录数；每行一个 JSON 对象（`json.dumps(..., ensure_ascii=False)`，LF 换行）；键序稳定；无时间戳、无本机绝对路径、无自增随机 ID。

## 1. `segments.jsonl`（一个原子输入单元 = 一行）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `unit_id` | string | 是 | 全局唯一；格式 `{source_id}#{5 位序号}`（如 `XS-V43#00001`、`XS-BOOK-05#00007`、`XS-Discord#00001`），按 manifest 来源顺序 + 源内顺序编号。 |
| `source_id` | string | 是 | 必须属于 `knowledge/source_manifest.json` 的 `sources[].source_id`（如 `XS-V43`、`XS-BOOK-05`、`XS-NOTION-15`、`XS-Discord`、`XS-X`、`XS-BILIBILI`、`XS-XHS`、`XS-WEBSITE`）。 |
| `file` | string | 是 | 源文件 basename（如 `V43.md`、`05_第五章_入场模型与A+分级.md`、`discord_xinshen_dedup.jsonl`）。 |
| `locator` | string | 是 | 可回查源文件的定位串：文字稿 `{file} [hh:mm:ss–hh:mm:ss] @char:start-end`；课本/Notion/官网 `{file} §<标题路径> L<起>-L<止>`；Discord `@<message_id>`（长消息切片为 `@<message_id> @char:start-end`）；X `@<tweet_id>`；B站 `@<dynamic_id>`；小红书 `@<note_id>`。 |
| `raw_hash` | string | 是 | `"sha256:" + sha256(text_raw 的 UTF-8 字节)`，固定 `^sha256:[0-9a-f]{64}$`。 |
| `text_raw` | string | 是 | **canonical 引用层**：源文件原样文本（不改写/不补标点/不翻译）；唯一可作 `quote` 的字段。可为空串（空单元会被排除）。 |
| `text_index` | string | 是 | **检索层**：NFKC + 零宽清除 + 空白折叠 + Markdown 去符号 + 模板行剔除 + 邮箱掩码 + 分享链接令牌值掩码 + 页眉标记清除；永不作 quote。 |
| `flags` | array[string] | 是 | 可空数组；规则/来源标记，如 `doc_origin:textbook_synthesis`、`doc_origin:author_notion`、`doc_origin:third_party_manual`、`doc_origin:transcript_fixed_v6`、`doc_origin:author_discord`、`doc_origin:author_x`、`doc_origin:official_website`、`doc_origin:platform_metadata`、`no_punct`、`asr_risk`、`filler_heavy`、`pii_masked`、`boilerplate_removed`、`split_long_unit`、`x_reply`、`metadata_only`、`duplicate_of:<full>`、`duplicate_cut`、`excluded:<reason>`。 |
| `disposition` | string | 是 | 恰好一个去向：`indexed`（单单元 chunk 的成员）、`merged`（多单元 chunk 的成员）、`excluded`（在 `excluded.jsonl` 有对应行）、`duplicate`（重复场次删减版，不进入 chunk）。 |

## 2. `chunks.jsonl`（一个检索单元 = 一行）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `chunk_id` | string | 是 | 全局唯一；格式 `{source_id}#c{5 位序号}`（如 `XS-V43#c00001`）。 |
| `source_id` | string | 是 | 同源 `segments.jsonl`；`unit_ids` 中所有单元必须同 `source_id` 且同 `file`（不跨来源合并）。 |
| `file` | string | 是 | 源文件 basename。 |
| `locator` | string | 是 | 单单元 = 该 unit 的 `locator`；多单元（仅文字稿）= `{file} [首时间码–尾时间码] @char:0-{首单元 text_raw 长度}`。 |
| `raw_hash` | string | 是 | 单单元 = 该 unit 的 `raw_hash`；多单元 = `"sha256:" + sha256("|".join(各 unit 的 raw_hash，按 unit_ids 顺序))`。 |
| `unit_ids` | array[string] | 是 | 非空；长度 1 或 2–3（`max_segments_per_chunk = 3`）；同一 unit 只被一个 chunk 覆盖。 |
| `text_raw` | string \| null | 是 | 单单元 = 该 unit 的 `text_raw`（且不含 `context_header`）；多单元 = `null`（禁止拼接伪连续原文）。 |
| `text_index` | string | 是 | 必以 `context_header` 开头：`context_header + "\n" + 正文`；正文为各单元 `text_index` 按 `unit_ids` 顺序以 `\n` 连接。 |
| `context_header` | string | 是 | 非空上下文头，形如 `【来源 {source_id}｜{标题}｜{章节/时间码/日期}】`；只出现在 `text_index` 前缀与字段本身，**不进入 `text_raw`**。 |
| `flags` | array[string] | 是 | 该 chunk 涉及单元的 `flags` 并集（排序去重）。 |

## 3. `excluded.jsonl`（一个被排除单元 = 一行）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `unit_id` | string | 是 | 对应 `segments.jsonl` 中 `disposition=excluded` 的单元。 |
| `source_id` | string | 是 | 同源 `source_id`。 |
| `locator` | string | 是 | 同该 segment 的 `locator`。 |
| `reason` | string | 是 | 非空排除原因：`empty`、`low_info_url`、`low_info_symbols`、`chitchat`、`too_short`、`metadata_only_no_text`、`metadata_only_link_only`。 |

## 4. `manifest.json`（聚合计数，顶层整数）

```json
{
  "input_units": 0,
  "indexed": 0,
  "excluded": 0,
  "duplicate": 0,
  "merged": 0,
  "chunks": 0
}
```

- 只有以上六个整数键；不含日期、时间戳、路径。
- 对账不变量：
  - `input_units == len(segments.jsonl) == indexed + excluded + duplicate + merged`；
  - 六个计数分别等于 `segments.jsonl` / `chunks.jsonl` / `excluded.jsonl` 的实际计数；
  - `excluded.jsonl` 行数 == `excluded`，其 `unit_id` 集合 == `disposition=excluded` 的单元集合；
  - 单单元 chunk 的单元 `disposition=indexed`，多单元 chunk 的单元 `disposition=merged`；
  - 全部 `indexed` + `merged` 单元被 `chunks.jsonl` 的 `unit_ids` 恰好覆盖一次；
  - `excluded` / `duplicate` 单元不出现在任何 `unit_ids` 中。

## 5. 示例（合成样例）

```json
{"unit_id": "FIX-T01#00001", "source_id": "FIX-T01", "file": "T01.md", "locator": "T01.md [00:00:05–00:00:05] @char:0-53", "raw_hash": "sha256:<64hex>", "text_raw": "大家好 ...", "text_index": "大家好 ...", "flags": ["doc_origin:transcript_fixed_v6", "no_punct"], "disposition": "merged"}
```

```json
{"chunk_id": "FIX-T01#c00001", "source_id": "FIX-T01", "file": "T01.md", "locator": "T01.md [00:00:05–00:01:00] @char:0-53", "raw_hash": "sha256:<64hex>", "unit_ids": ["FIX-T01#00001", "FIX-T01#00002", "FIX-T01#00003"], "text_raw": null, "text_index": "【来源 FIX-T01｜标题｜00:00:05–00:01:00】\n...", "context_header": "【来源 FIX-T01｜标题｜00:00:05–00:01:00】", "flags": ["doc_origin:transcript_fixed_v6", "no_punct"]}
```

```json
{"unit_id": "FIX-BILIBILI#00001", "source_id": "FIX-BILIBILI", "locator": "@300000000000000001", "reason": "metadata_only_no_text"}
```

- 回查口径：`scripts/verify_cleaning.py --check provenance` 会按 `source_id` 打开源文件，用 `locator` 重新取到原文切片并与 `text_raw` 归一化比对（100% 命中才通过）；`text_index` 永不用于 quote 匹配。
