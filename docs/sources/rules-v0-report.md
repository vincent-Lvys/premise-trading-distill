# Premise Trading 规则库 v0 抽取报告

> 本报告记录 `ITER-20261229-03-rules-v0` 的抽取方法、统计与核查结论，仅供学习研究，不构成投资建议。文中所有数字均来自 2026-12-29 对 `knowledge/rules/a-plus-rubric.json`、`knowledge/terminology.md` 与只读语料的脚本实测，不是手写估算。

## 抽取方法

### 1. 语料与范围

- 语料根：`$XINSHEN_CORPUS_DIR`（只读）；Source ID 与路径以 `knowledge/source_manifest.json`（109 条 sources）为准。
- 规则库引文的主来源为三类：
  - 《课本》13 章（`XS-BOOK-01`…`XS-BOOK-13`，含第十一章 2026 年 11–12 月增补）；
  - Notion 公开学习主页 26 篇（`XS-NOTION-01`…`XS-NOTION-26`，作为本人书面权威）；
  - 修复版文字稿 v6（`distill_20261226/transcripts_fixed/`，`XS-V01`…`XS-V43` 与 `XS-L01`…`XS-L23`，缺 `XS-V08`）。
- 术语表另引 Discord 本人去重版 1 条（`XS-Discord`），用于核对口语与书面写法。
- 未使用 manifest 之外或与体系无关的素材；规则库与术语表不引用其他交易体系的来源。

### 2. 双抽取与交叉核对

- `knowledge/rules/a-plus-rubric.json`（38 条规则）与 `knowledge/rules/a-plus-checklist.md` 由 `build-rules-iter3a` 抽取（AF / LQ / TIER 及 IFVG / CISD / RISK / REVIEW 全量规则与 citations）。
- `knowledge/rules/entry-models.md`（IFVG、CISD 的阅读视图）、`knowledge/rules/risk-and-review.md`（RISK、REVIEW 的阅读视图）与 `knowledge/terminology.md` 由 `build-rules-iter3b` 独立成稿，再与 JSON 做 rule_id 双向对照：三份 MD 中出现的 rule_id 必须全部在 JSON 中，JSON 中每个 rule_id 必须至少在一份 MD 中出现；`a-plus-checklist.md` 按 `## 未核实` 标题划分可判定区与未核实区。
- 两路读数一致后，由 `scripts/validate_rules.py`（仅标准库、只读、无网络、不写文件）统一机检：JSON 结构、枚举、计数、rule_id 唯一、citation 四字段、quote 归一化回查、MD 交叉引用、checklist 分区、报告统计一致、术语表结构与引用、公开交付物合规与体系隔离。
- 规则状态三态与强度：`verified` / `unverified` / `conflict`；`decision_eligible == (status == "verified")`；`rule_strength` ∈ {硬性, 建议, 主观}；非 verified 条目一律标「不用于判定」，不进 checklist 可判定区；无 weight / score / score_total 等加权字段，不造加权总分。

### 3. 引文与回查口径

- 每条 citation 为四字段：`source_id`、`file`（manifest 路径的 basename）、`locator`、`quote`。`locator` 按 `docs/sources/citation-conventions.md`：文字稿为 `[hh:mm:ss–hh:mm:ss] @char:start–end`（偏移相对去掉时间戳前缀后的正文），课本/Notion 为 `§标题路径 L起-L止`，Discord 为 `@<message_id> @char:start–end`。
- 回查：对源文件与 `quote` 均去除空白与零宽字符（`\u200b\u200c\u200d\ufeff`）后，`quote` 必须是 `$XINSHEN_CORPUS_DIR/<manifest path>` 原文的精确子串；单条 `quote` ≤120 字符。
- 引文只做短引，不成段复制原文；同一句原文被多条规则引用时按各自 citation 计入字符数。

### 4. 旧稿引语核查方法

- 在《课本》13 份 Markdown 中匹配以引用块开头的行（正则 `^>\s*["“]`），得 27 条「旧稿直接引语」：01 章 3 条、03 章 1 条、06 章 1 条、08 章 3 条、10 章 2 条、11 章 17 条。
- 对每条旧稿引语做三步核查：① 去空白/零宽后与 `distill_20261226/transcripts_fixed/`（65 份 md + 65 份 txt，共 130 个文件）精确子串比对；② 与规则库 148 条、术语表 37 条 `quote` 做包含/重叠检查；③ 对照 `distill_20261226/repair_report.md` §「局限/课本引语未改」（第 256 行）的说明。

### 5. 复现命令

- 导出 `XINSHEN_CORPUS_DIR=<语料只读根>` 后在仓库根运行：`python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"`（全量，退出 0 为通过）、`python3 scripts/validate_rules.py --all`（与默认等价）、`python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR" --rules-only`（仅规则库，供合成 fixture 测试）、`python3 -m pytest tests/test_rules_knowledge.py -q`。

## 规则统计

以下为 `knowledge/rules/a-plus-rubric.json` 与 `knowledge/terminology.md` 的当前实测统计（全文唯一一个 JSON 统计块）：

```json
{
  "rules_total": 38,
  "verified": 36,
  "unverified": 1,
  "conflict": 1,
  "strength_counts": {"硬性": 17, "建议": 16, "主观": 5},
  "citations_total": 148,
  "quote_max_len": 68,
  "quote_total_chars": 3655,
  "terminology_terms": 22,
  "terminology_citations_total": 37,
  "terminology_quote_total_chars": 793,
  "public_quote_total_chars": 4448,
  "old_draft_quotes_checked": 27,
  "old_draft_quotes_unusable": 27
}
```

### 来源分布

- 按来源类型（148 条规则 citation）：`notion_page` 74、`video_transcript` 46、`textbook` 28。
- 按 `source_id`（25 个）：XS-NOTION-13 30、XS-BOOK-05 22、XS-NOTION-14 15、XS-V07 10、XS-NOTION-08 8、XS-V14 7、XS-NOTION-20 7、XS-NOTION-15 6、XS-V01 6、XS-NOTION-16 6、XS-V43 5、XS-V03 5、XS-BOOK-10 5、XS-V35 2、XS-L20 2、XS-NOTION-18 2、XS-V32 2、XS-V04 1、XS-V27 1、XS-L02 1、XS-L04 1、XS-BOOK-06 1、XS-V23 1、XS-V34 1、XS-V02 1。
- 按规则类别（rule_id 前缀）：AF（a_plus_feature）7、LQ（low_quality）7、TIER（tier）3、IFVG 5、CISD 5、RISK 6、REVIEW 5。
- 三态 × 强度：verified 36（硬性 17 / 建议 14 / 主观 5）；unverified 1（REVIEW-2，建议）；conflict 1（AF-6，建议）。
- 术语表：22 条术语（13 个必选：FVG、IFVG、CISD、DOL、HTF PDA、Kill Zone、SSMT、SMT、Micro、Macro Time、OB、NQ、ES；另 9 个补充：MSS、Liquidity Sweep、Displacement、CE、R、BE、Premise、TP1 / TP2、HTF / LTF），37 条 citation（textbook 20、notion_page 11、video_transcript 5、discord_dedup 1），合计 793 字符。

## 旧稿引语核查

- 核查对象：《课本》13 份 md 中以 `^>\s*["“]` 开头的 27 条旧稿直接引语（按章：01 章 3、03 章 1、06 章 1、08 章 3、10 章 2、11 章 17），合计 `old_draft_quotes_checked = 27`。
- 回源结果：27 条中去空白/零宽后与 `transcripts_fixed/`（130 个文件）精确命中的为 0 条；去标点后的松散部分匹配 4/27（01 章第 15/99/114 行、03 章第 133 行附近），仅部分字面相似，不构成逐字引语；与规则库 148 条、术语表 37 条 quote 的重叠均为 0。
- 依据：`distill_20261226/repair_report.md` 第 256 行写明「课本引语未改：`教学资料/课本/` 的 27 条直接引语仍按 `transcripts_zh/` 旧稿」，修复版文字稿 v6 未回填进课本。
- 结论：27 条旧稿引语全部**不可用**（`old_draft_quotes_unusable = 27`），在回源重核前按**未修复**处理；本轮未把任何一条旧稿引语写入规则库或术语表的 citation，因此也不存在据此产生 `verified` 规则的情形。规则库中无任何 `verified` 规则的 citation 带 `quote_outdated=true`（`quote_outdated` 仅允许出现在非 verified 条目上，且本轮未使用）。
- 后续动作：若要引用课本中的旧稿语句，需按 `repair_report.md` 的约定另开一轮，对照 `transcripts_fixed/` 回源或对照原视频后再改课本；本轮不动知识文档。

## 未核实与冲突

- 非 `verified` 的条目共 2 条（均 `decision_eligible=false`，均在 `a-plus-checklist.md` 的「## 未核实（不用于判定）」区单列，不进可判定区，正文均标「不用于判定」）：

| rule_id | 类别 | 强度 | status | 原因摘要 |
|---|---|---|---|---|
| AF-6 | a_plus_feature | 建议 | conflict | 来源口径冲突：课本 §5.5 与 V04 支持「前方没有明显的高周期反向 PDA」是 A+ 特征，V35 在上方有日线看跌 FVG 时仍称该单为 A+，并称阻力位不代表价格不会去 |
| REVIEW-2 | review | 建议 | unverified | 仅《课本》§10.1 编者归纳（引 XS-V34 / V01 / V02），修复版文字稿回源未见逐字「三问」表述，按未回源处理 |

- AF-6（`conflict=1`）：保留双方引文，不取平均、不删项、不用于判定。支持方引文为 XS-BOOK-05 §5.5「前方没有明显的高周期反向 PDA」、XS-V04「…上方有看跌的PDA…就算是有做多的setup也做不了ok」；反方引文为 XS-V35「它确实是阻力位,但不代表说价格就因为它的阻力,所以说直接不去了」与「这单怎么会不算A+呢?」。`notes` 已写明冲突原因，`required_evidence` 要求人工核对入场前方至目标的 HTF 反向 PDA 标注。
- REVIEW-2（`unverified=1`）：claim 为周复盘三问（上周高周期前提与路径、系统内外交易、下周三种情景）的三条引文均取自 XS-BOOK-10 §10.1（L15–L17），修复版文字稿中未找到逐字对应的「三问」表述，故标未核实；仅作学习提示，不用于判定。
- 其余 36 条规则均为 `verified`（硬性 17 / 建议 14 / 主观 5）；除上述 2 条外无其他未核实或冲突项，无「无冲突」字样情形（`conflict=1`，不适用）。

## 引文预算

- 单条 `quote` 上限：**120** 字符。实测规则库最大 68 字符（最小 4），术语表最大 47 字符（最小 5），全部 ≤120。
- 公开引文总预算：**12000** 字符。实测 `public_quote_total_chars = 4448`，即规则库 `quote_total_chars = 3655` + 术语表 `terminology_quote_total_chars = 793`；占预算 37.1%，剩余 7552 字符。
- 口径：按 Python `len(quote)` 计字符数，仅统计规则库 148 条 + 术语表 37 条，共 185 条短引；与 `## 规则统计` 的 JSON 统计块及校验脚本实测一致；未成段复制原文，同一原文被多处引用时按各 citation 分别计入。
- 复核命令：`python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` 会校验 `quote_max_len ≤ 120`、`public_quote_total_chars ≤ 12000` 及报告统计块逐项一致。
