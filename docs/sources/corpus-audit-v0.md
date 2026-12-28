# 语料审计报告 v0（Corpus Audit v0）

- 文档 ID：`corpus-audit-v0`
- 日期：2026-12-29
- 审计对象：`$XINSHEN_CORPUS_DIR`（只读；本轮未写入、未移动、未修改任何语料文件）
- 审计脚本：`scripts/audit_corpus.py`（仅标准库、只读、不联网）
- 来源清单：`knowledge/source_manifest.json`
- 声明：本报告数字全部来自脚本实测，不手写；仅供学习研究，不构成投资建议。

## 1. 复现命令

```bash
export XINSHEN_CORPUS_DIR=<语料只读根目录>
python3 scripts/audit_corpus.py --json
# 或显式传参（与默认 env 输出一致）
python3 scripts/audit_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --json
```

- 未设置 `$XINSHEN_CORPUS_DIR` 且未传 `--corpus` 时脚本非 0 退出；
- 同一输入连续两次运行，stdout 字节一致（确定性）；
- 脚本无写操作、不导入网络模块，可对合成 fixture 运行（见 `tests/test_audit_corpus.py`）。

## 2. 实测结果（6 项）

| 指标（JSON 字段） | 实测值 | 口径 |
|---|---:|---|
| `transcripts` | 65 | `$XINSHEN_CORPUS_DIR/distill_20261226/transcripts_fixed/*.md` 文件数（不含同名 `.txt` 副本） |
| `segments` | 4,137 | 上述 65 份文字稿中行首 `[hh:mm:ss]` 时间码块总数 |
| `textbook_files` | 13 | `$XINSHEN_CORPUS_DIR/教学资料/课本/*.md`（01–12 章/附录 + 00 前言与目录；不含合订本与 `SOURCES.md`） |
| `notion_pages` | 26 | `$XINSHEN_CORPUS_DIR/other_platforms_20261226/notion/*.md` 页面数（不含 `notion_pages_index.json` 与非页面 README） |
| `discord_dedup` | 18,799 | `$XINSHEN_CORPUS_DIR/distill_20261226/dedupe/discord_xinshen_dedup.jsonl` 非空 JSONL 记录数 |
| `total_chars` | 1,105,074 | 时间码段正文 553,646 + 课本 md 全文 73,932 + Notion md 全文 99,892 + Discord `content` 377,604 = 1,105,074 |

`total_chars` 口径说明：文字稿只计时间码之后的段正文（不含时间码、页眉与空行；65 份 md 全文为 631,672 字符）；Discord 只计 `content` 字段，不计 `content_clean`；课本与 Notion 按源 md 全文计。

脚本 `--json` 实测输出：

```json
{"chars_breakdown": {"discord_content": 377604, "notion_md": 99892, "textbook_md": 73932, "transcript_segment_text": 553646}, "discord_dedup": 18799, "notion_pages": 26, "segments": 4137, "textbook_files": 13, "total_chars": 1105074, "transcripts": 65}
```

## 3. 缺稿登记（5 条，仅登记、不编造）

| `source_id` | `type` | 标题 | `status` | 原因 |
|---|---|---|---|---|
| `XS-L24` | `video_transcript` | 11/4 NQ实盘直播 \| 与最有纪律的小新神一起看盘 | `missing` | 预约直播场次无回放（duration=0），`transcripts_fixed` 未生成文字稿 |
| `XS-V08` | `video_transcript` | 7月9日 伦敦盘真仓多单持仓完整影片 学习如何完整的管理持仓 | `missing` | `transcripts_fixed` 无对应文字稿（V01–V07、V09–V43 在列） |
| `XS-S01` | `video_transcript` | #ict #trading #nq #trader | `missing` | Shorts 未生成文字稿 |
| `XS-S02` | `video_transcript` | 5手NQ做空追踪止损小赚出局 #trader#NQ #ict | `missing` | Shorts 未生成文字稿 |
| `XS-S03` | `video_transcript` | 10/29 NQ做多保本 #ict #trading #trader #nq | `missing` | Shorts 未生成文字稿 |

说明：`S01–S03` 为 Shorts；以上 5 条只在 `knowledge/source_manifest.json` 的 `missing` 数组登记，不在 `sources` 中，不得作为引用来源。

## 4. ASR 风险与已知缺口

- **ASR 风险**：文字稿为 Whisper small 中文语音识别 + v6 术语修复稿（65 份、4,137 段时间码）；修复只改术语/同音字/繁简/卡带折叠，时间码与段序未动。仍可能存在同音字、断句、无标点（约 94.4% 段无标点）与语义级乱句；引文存疑时回查 `$XINSHEN_CORPUS_DIR/distill_20261226/repair_report.md`、`repair_log.jsonl` 与 `$XINSHEN_CORPUS_DIR/transcripts_zh/` 原稿或视频，并标 `asr_risk`。
- **口语与书面写法**：小新神口语 `Micro` 与书面 `Macro Time` 同义，按来源保留写法，不混写。
- **课本为编者整理稿**：含旧稿引语（开发计划 §4.1 记录 27 条 `quote_outdated`，待 Iteration 2 回查）；未回源核实的归纳不得当 `quote`。
- **重复与去重**：上游记录 4 对 V/L 同场重复，L 为正本、V 作异文保留；Discord 使用去重版 `discord_xinshen_dedup.jsonl`（18,799 条），被移出 4,022 条在 `$XINSHEN_CORPUS_DIR/distill_20261226/dedupe/discord_removed.jsonl` 可回查（不计入本审计的 18,799 条）。
- **背景来源覆盖缺口**：X 仅 8 条推文（全量时间线需登录，未采）；Bilibili 动态 12 条均为视频投稿动态、`text=null` 无正文；小红书 24 条仅标题/链接/note id，正文需登录未采；官网仅 About 页 1 份。这些来源只作背景补充，不能作规则主证据。
- **未计入本审计的文件**：`transcripts_fixed/*.txt` 副本、`transcripts_zh/` 原稿、`$XINSHEN_CORPUS_DIR/教学资料/` 根目录的合订本与 `SOURCES.md`、`notion/notion_pages_index.json`、Discord 未去重原文件与 `discord_removed.jsonl`/`discord_duplicates.jsonl` 等。

## 5. 与来源清单的对应

- `knowledge/source_manifest.json` 共登记 109 条来源：65 条 `video_transcript`（`XS-L01`…`XS-L23`、`XS-V01`…`XS-V07`、`XS-V09`…`XS-V43`）、13 条 `textbook`（`XS-BOOK-01`…`XS-BOOK-13`）、26 条 `notion_page`（`XS-NOTION-01`…`XS-NOTION-26`）、1 条 `discord_dedup`（`XS-Discord`）、4 条背景来源（`XS-X`、`XS-BILIBILI`、`XS-XHS`、`XS-WEBSITE`），另有 5 条缺稿（见 §3）。
- 清单只含元数据（`source_id`、`type`、`title`、`path`、`sensitivity`、`citation_format`）与文件 `sha256` 哈希，不含原文；`path` 为语料根相对路径。
- `sensitivity` 口径：文字稿、课本、Discord 去重版为 `restricted`（受限内容，仅存元数据与哈希）；Notion 公开主页、X、Bilibili 动态、小红书链接登记、官网 About 为 `public`（来源公开可检索，但不代表可全文转载）。
- 6 项实测与开发计划 §4.1 / Iteration 1 基线一致（65 / 4,137 / 13 / 26 / 18,799 / 约 110 万字符）；Iteration 2 的清洗管线以本口径为准。

## 6. 结论与后续

- 本迭代只读扫描，未改变语料；审计脚本可对任意符合目录结构的语料根复现上述 6 项指标。
- 后续（Iteration 2）按本口径做确定性清洗与切片，并对 ASR 风险、旧稿引语与背景来源缺口逐项登记；引用规范见 `docs/sources/citation-conventions.md`。
