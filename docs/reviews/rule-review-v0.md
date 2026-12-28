# 规则手册 v0 领域审校报告

- 迭代：`ITER-20261229-03-rules-v0`（分支 `iter/ITER-20261229-03-rules-v0`）
- 审校角色：`domain-review-iter3`（领域审校，独立复核）
- 审校日期：2026-12-29
- 审校对象：`knowledge/rules/a-plus-rubric.json`（v0.1.0，38 条规则）、`knowledge/rules/a-plus-checklist.md`、`knowledge/rules/entry-models.md`、`knowledge/rules/risk-and-review.md`、`knowledge/terminology.md`、`docs/sources/rules-v0-report.md`
- 审校依据：`docs/requirements/REQ-20261229-03-rules-v0.md` v1.0（§3 范围、§4 数据契约、§5 AC1–AC8）；`docs/development-plan.md` v0.4 §3（A+ 分级立场）
- 语料：`XINSHEN_CORPUS_DIR=/mnt/e/XinShenTrades`（只读；《课本》13 份、`distill_20261226/transcripts_fixed/` 65 份修复版文字稿、`transcripts_zh/` 原始稿、Notion 页面、`distill_20261226/repair_report.md`、`dedupe/discord_xinshen_dedup.jsonl`）
- 审校声明：本报告仅覆盖领域审校范围，不代签 QA（`qa-iter3`）的 C1–C8 执行结论，也不代签 Leader 终验。独立复核期间未修改规则库、术语表、其他文档、脚本、测试、REQ、QA 产物或语料，未执行 git 写操作；除本文件外未写入任何文件。本报告只引用短引与结论，不成段复制语料原文。

## 1. 审校范围与方法

- 逐条审阅 38 条规则（7 类）的 `claim`、`rule_strength`、`status`、`decision_eligible`、`citations`（148 条）与 `notes`，并审阅 3 份 Markdown 阅读视图、术语表（22 条、37 条引文）与报告。
- 独立回查（只读脚本，未依赖构建方自测结论）：按 REQ §4.1 口径只去 `\s+` 与零宽字符 `\u200b\u200c\u200d\ufeff`，逐条验证 `quote` 是否为 locator 指向源文本的精确子串；课本/Notion 按行号区间、文字稿按时间码段 + `@char` 偏移核验；回读每条引文的上下文（所在行、前后行或所在时间段前后文），判断语义是否被断章取义或改写。
- 独立重算统计：类别/状态/强度计数、引文条数与字符长度（Python `len`）、`public_quote_total_chars`、来源类型分布、术语表结构与必含术语；扫描打分字段、禁用词、体系隔离与免责声明。
- 旧稿引语：在《课本》13 份 Markdown 中按 `^>\s*["“]` 提取 27 条旧稿直接引语，对照 `distill_20261226/repair_report.md`（L256「课本引语未改」及 §14）确认其状态；在 `transcripts_fixed/`（65 份 md）与 `transcripts_zh/`（65 份）中做精确与近似匹配，并与规则库 148 条、术语表 37 条 quote 做包含/重合检查。
- 只读校验：`python3 scripts/validate_rules.py --corpus "/mnt/e/XinShenTrades"` 退出 0，输出 `validate_rules: OK rules=38 verified=36 citations=148 hits=148 terms=22 mode=all`。
- 单条判定标准（四项同时满足为「通过」）：① quote 在源文件 locator 处精确命中；② claim 各要素由所引引文及其所在上下文支持，无语义改写或断章取义；③ `status`/`rule_strength` 判定合理，`decision_eligible` 与三态一致；④ 与课本 §5.5/§5.6、§10.1/§10.2、Notion 13/14 等原文口径一致。

## 2. 逐条明细（38 条）

| rule_id | 类别 | status／strength | 独立结论 | 复核依据摘要 |
|---|---|---|---|---|
| AF-1 | A+ 特征 | verified／硬性 | 通过 | 课本 §5.5 L110；Notion 15 L59、L64；V07 [00:24:31]；quote 命中，4H 与 1H 同向、大周期定方向一致；verified／硬性合理 |
| AF-2 | A+ 特征 | verified／硬性 | 通过 | 课本 §5.5 L111；V43 [00:29:27] 两段；Notion 13 L103；目标外部 DOL、剩余空间与盈亏比均在上下文内；命中一致 |
| AF-3 | A+ 特征 | verified／硬性 | 通过 | 课本 §5.5 L112；V07 [00:05:47]；V03 [00:04:34]；Notion 13 L55；ASR「流动线」已在 notes 说明照录；命中一致 |
| AF-4 | A+ 特征 | verified／硬性 | 通过 | 课本 §5.5 L113；Notion 13 L56「猛」；V01 [00:04:57] 强位移；「留下 FVG」在 L59 及课本 §5.4 语境；命中一致 |
| AF-5 | A+ 特征 | verified／硬性 | 通过 | 课本 §5.5 L114；Notion 13 L42、Notion 14 L20 只认收盘确认；V01 [00:09:01]；命中一致 |
| AF-6 | A+ 特征 | conflict／建议 | 通过 | 三态处理正确：V35 [00:10:08]、[00:10:41] 在上方日线看跌 FVG 下仍称 A+，V04 [00:08:13] 称有看跌 PDA 时做多 setup 也做不了；双方引文均保留、notes 说明不取平均；decision_eligible=false，未进 checklist 可判定区，列入报告「未核实与冲突」 |
| AF-7 | A+ 特征 | verified／主观 | 通过 | 课本 §5.5 L116；V07 [00:23:30]；V27 [00:10:50] 走势磨蹭不做；Notion 15 L75；主观项在 checklist 仅提示人工判断 |
| LQ-1 | 低质量入场 | verified／主观 | 通过 | 课本 §5.6 L140；V03 [00:07:42]、[00:07:13] 连续强势 K 线完成 CISD；Notion 13 L56；主观项仅提示人工判断 |
| LQ-2 | 低质量入场 | verified／建议 | 通过 | 课本 §5.6 L141；Notion 13 L78 CE／盘整；V07 [00:22:59]；命中一致 |
| LQ-3 | 低质量入场 | verified／硬性 | 通过 | 课本 §5.6 L142；Notion 15 L51 先扫→再确认→才进；V03 [00:04:34]；Notion 13 L54；语义一致（「止损无保护依据」有课本 §11 L170 旁证，未引，见建议 3） |
| LQ-4 | 低质量入场 | verified／建议 | 通过 | 课本 §5.6 L143；V43 [00:31:00] 空间很小、[00:29:27] 空间/盈亏比；V07 [00:04:22]；命中一致 |
| LQ-5 | 低质量入场 | verified／硬性 | 通过 | 课本 §5.6 L144；Notion 15 L64、L65；V07 [00:04:22]；命中一致；与 TIER-A- 的优先级表述张力见建议 2 |
| LQ-6 | 低质量入场 | verified／硬性 | 通过 | 课本 §5.6 L145；L20 [01:00:58]；V14 [00:06:12] 数据公布即操纵；命中一致 |
| LQ-7 | 低质量入场 | verified／建议 | 通过 | 课本 §5.6 L146；V43 [00:32:56]；Notion 08 L18；命中一致 |
| TIER-A+ | 分档 | verified／主观 | 通过 | 课本 §5.5 L128、L132；Notion 18 L16 只做 A+ 机会；V07 [00:24:31]；「正常仓位」由课本 L128 支持；主观项人工判断 |
| TIER-A- | 分档 | verified／主观 | 通过 | 课本 §5.5 L129 降低仓位、目标内部流动性；V07 [00:04:22]、[00:04:50] 内部流动性快进快出；V32 [00:20:16]、L02 [01:01:40] 降仓佐证；主观项人工判断；与 LQ-5 张力见建议 2 |
| TIER-B | 分档 | verified／主观 | 通过 | 课本 §5.5 L130；Notion 18 L16 不做 B 级单；L04 [00:23:44]；主观项人工判断 |
| IFVG-1 | IFVG 入场 | verified／硬性 | 通过 | Notion 13 L37、L39、L42 实体收盘反向穿过、只认收盘；课本 §5.1 L17；命中一致 |
| IFVG-2 | IFVG 入场 | verified／建议 | 通过 | Notion 13 L54–L57 清扫、HTF PD array、有力 K 线、V 型；quote 命中，「进入 HTF PD array」在 L55 同句上下文内 |
| IFVG-3 | IFVG 入场 | verified／硬性 | 通过 | Notion 13 L66、L67 收盘当下就进、不等回踩；「代价／优点」在 L67 同句上下文内；命中一致 |
| IFVG-4 | IFVG 入场 | verified／硬性 | 通过 | Notion 13 L76–L78 摆动高低点止损、被触碰即假、CE／盘整降概率不手动止损；命中一致 |
| IFVG-5 | IFVG 入场 | verified／建议 | 通过 | Notion 13 L85–L89 内部→外部、2R、不分批、追踪；课本 §5.7 L158 TP1／TP2；「下一个反向 FVG」在 L87 上下文；命中一致 |
| CISD-1 | CISD 入场 | verified／硬性 | 通过 | Notion 14 L18–L20 实体收盘越过第一根开盘价、只认收盘；命中一致 |
| CISD-2 | CISD 入场 | verified／硬性 | 通过 | Notion 14 L13、L14 操纵腿与方向判定；命中一致 |
| CISD-3 | CISD 入场 | verified／建议 | 通过 | Notion 14 L40、L46 清扫→HTF PDA→LTF SMT→1m CISD 与 5m 选项；「更低时间框架确认」在 L41 上下文；命中一致 |
| CISD-4 | CISD 入场 | verified／建议 | 通过 | V01 [00:06:13]；Notion 14 L28 两次；课本 §5.3 L62；命中一致 |
| CISD-5 | CISD 入场 | verified／硬性 | 通过 | Notion 14 L50 两次；最近低点止损、高概率不应再被触碰；命中一致 |
| RISK-1 | 风险与持仓 | verified／硬性 | 通过 | Notion 08 L95、L96、L98 风险公式、向下取整、不缩短失效距离；V01 [00:00:26]；L22 风险前置；命中一致 |
| RISK-2 | 风险与持仓 | verified／硬性 | 通过 | Notion 13 L75、L76；课本 §6.2 L40 OB 止损；V23 [00:09:00]；V01 [00:09:27]；Notion 14 L50；结构位止损；命中一致 |
| RISK-3 | 风险与持仓 | verified／硬性 | 通过 | Notion 16 L32、L53 两次；仅在出现新的被保护摆动点后移动止损；命中一致 |
| RISK-4 | 风险与持仓 | verified／建议 | 通过 | Notion 16 L41–L43 追踪止损与直接止盈的取舍；命中一致 |
| RISK-5 | 风险与持仓 | verified／建议 | 通过 | Notion 13 L85、L88、L89；Notion 14 L51 两次；课本 §5.7 L158；2R 基准、1R 推保本、不分批；命中一致 |
| RISK-6 | 风险与持仓 | verified／建议 | 通过 | V03 [00:06:21] 高波动；V32 [00:20:16] 宽止损降仓；Notion 08 L26 失效后不扩大损失；命中一致 |
| REVIEW-1 | 复盘 | verified／建议 | 通过 | Notion 20 L7、L10、L11、L13、L18、L20、L23 五步复盘框架；命中一致 |
| REVIEW-2 | 复盘 | unverified／建议 | 通过 | 处理正确：课本 §10.1 L15–L17「三问」为编者归纳（出处 V34／V01／V02），独立检索修复版 V34、V01、V02 未见逐字三问原文；标 unverified 合理；decision_eligible=false；列入 checklist「未核实（不用于判定）」与报告「未核实与冲突」 |
| REVIEW-3 | 复盘 | verified／建议 | 通过 | V34 [00:00:27]；V02 [00:10:09]；看价格展示的剧本而非给价格写剧本；命中一致 |
| REVIEW-4 | 复盘 | verified／建议 | 通过 | V14 [00:46:31] 四段、[00:46:58] 三段（含止损理由与问题出在哪里）；课本 §10.2 L63、L65 最低要求；命中一致 |
| REVIEW-5 | 复盘 | verified／建议 | 通过 | Notion 08 L30 两次；V01 [00:11:22] 好单不等于赚钱；命中一致；与旧稿 01 章 L114 仅短片段重合且已核为修复版文字稿原文，非旧稿引用 |

## 3. 分组统计

| 分组 | 规则数 | 通过 | 驳回 |
|---|---|---|---|
| A+ 特征（AF-1..7） | 7 | 7 | 0 |
| 低质量入场（LQ-1..7） | 7 | 7 | 0 |
| 分档（TIER-A+、TIER-A-、TIER-B） | 3 | 3 | 0 |
| IFVG 入场（IFVG-1..5） | 5 | 5 | 0 |
| CISD 入场（CISD-1..5） | 5 | 5 | 0 |
| 风险与持仓（RISK-1..6） | 6 | 6 | 0 |
| 复盘（REVIEW-1..5） | 5 | 5 | 0 |
| **合计** | **38** | **38** | **0** |

- 按三态：`verified` 36 条（全部通过）；`unverified` 1 条（REVIEW-2，处理正确，通过）；`conflict` 1 条（AF-6，处理正确，通过）。
- 按强度：`硬性` 17 条、`建议` 16 条、`主观` 5 条（AF-7、LQ-1、TIER-A+、TIER-A-、TIER-B，均只提示人工判断）。
- 汇总：通过：38；驳回：0；阻塞项：0。

## 4. 专项核查结论

### 4.1 与《课本》§5.5／§5.6 及分档口径的对齐（无造加权总分）

- **AF-1..7** 按顺序对应课本 §5.5 L110–L116 的 7 条 A+ 特征：① 4H 与 1H 同向（串起来）；② 目标外部 DOL 有剩余空间（盈亏比）；③ 入场前干净的流动性清扫；④ 强、快、连续的位移；⑤ IFVG 或 CISD 收盘确认入场；⑥ 前方无明显高周期反向 PDA（冲突 → 不入可判定区）；⑦ 走势流畅、不磨蹭。语义与顺序一致，无增删改写。
- **LQ-1..7** 按顺序对应课本 §5.6 L140–L146 的 7 条低质量入场：① 磨蹭走势里的 CISD；② FVG 内停留过久／接近完全回补（越过 CE）；③ 没有流动性清扫直接进；④ 目标太远或太近（空间不足）；⑤ HTF 与 LTF 冲突；⑥ 新闻数据／开盘瞬间影线未稳定；⑦ 错过 setup 追单。语义一致。
- **分档**：TIER-A+（正常仓位、目标外部 DOL）、TIER-A-（降低仓位、目标内部流动性）、TIER-B（不做）对应课本 §5.5 L128–L130；「分档为主观评估、需人工判断」在 JSON notes 与 checklist「需人工判断项（主观）」中一致声明。
- **无造加权总分**：rubric 中 `weight`／`weights`／`score`／`total_score`／`weighted_score`／`weighted_total` 等打分字段命中 0；无总分字段；checklist 第 8 行明示「不造加权总分，不使用加权评分或自动打分」，第 71 行再次声明不输出加权总分；三份阅读视图的分档均标注主观、需人工判断。符合 `docs/development-plan.md` §3 立场。

### 4.2 claim／引文／三态／强度独立复核

- **回查命中**：规则引文 148/148 在 locator 指向文本中精确命中（课本/Notion 行号区间、文字稿时间码段 + `@char` 偏移）；术语表引文 37/37 精确命中（其中 5 条采用 `[hh:mm:ss–hh:mm:ss] @char:a–b` 区间 locator，按段首偏移独立核验仍精确命中）。无 locator 错位、无越界。
- **上下文语义**：对 V01／V02／V03／V04／V07／V14／V23／V27／V32／V34／V35／V43／L02／L04／L20 及 Notion 08／13／14／15／16／18／20、《课本》04／05／06／10／11／12 的对应段落回读，未发现断章取义、反义改写或把假设写成结论；ASR 异写（如「流动线」）照录并在 notes 说明。
- **三态判断**：
  - `verified` 36 条：均有修复版文字稿／Notion 书面权威／《课本》原文直接支持，无「仅课本编者综合而无可回源原文」的条目被标 verified；无 verified 条目的 quote 属于 27 条旧稿引语。
  - `unverified` 1 条（REVIEW-2）：§10.1「三问」只在课本编者归纳中出现，出处所引 V34／V01／V02 修复版文字稿中无逐字原文（独立检索确认）；标 unverified、`decision_eligible=false` 合理，且列入 checklist 文末「未核实（不用于判定）」与报告「未核实与冲突」。
  - `conflict` 1 条（AF-6）：V35 与 V04 两种口径的证据均完整保留（V35 两条、V04 一条、课本 L115 一条），notes 说明不取平均、不用于判定；`decision_eligible=false`，未进 checklist 可判定区，列入报告「未核实与冲突」。
- **`decision_eligible` 一致性**：36 条 verified 为 true、2 条非 verified 为 false，独立复算不一致 0；checklist 可判定区 16 行（AF-1..5、AF-7；LQ-1..7；TIER 3 条）均为 verified；`entry-models.md`、`risk-and-review.md` 所有条目均 verified（REVIEW-2 单列并标注不用于判定）。
- **主观项**：5 条主观项均有 verified 引文，但强度标 `主观`，在 checklist 只作「需人工判断项（主观）」提示，未转为自动打分或硬性门槛。
- **MD 阅读视图与 JSON 一致性**：独立解析 checklist 表格、entry-models、risk-and-review 的「短引」与 JSON `citations[].quote` 逐条比对，未发现错引；仅 REVIEW-2「三问」与 REVIEW-5 note「无法验证」两处为章节名／说明文字，非引文。

### 4.3 IFVG／CISD 与 RISK／REVIEW 覆盖

- **IFVG-1..5** 覆盖成立条件（IFVG-1）、前提与确认（IFVG-2）、入场时机（IFVG-3）、止损与失效（IFVG-4）、目标与持仓（IFVG-5），与 Notion 13 L37–L103、课本 §5.2 及 §5.7 一致。
- **CISD-1..5** 覆盖成立条件（CISD-1）、方向判定（CISD-2）、实操框架（CISD-3）、与 MSS 的区别（CISD-4）、止损与失效（CISD-5），与 Notion 14 L13–L51、课本 §5.3 一致。
- **RISK-1..6** 覆盖风险前置与仓位（RISK-1）、止损位置（RISK-2）、保本／移动止损时机（RISK-3）、追踪止损与直接止盈取舍（RISK-4）、目标与止盈管理（RISK-5，2R 基准／1R 推保本）、高波动与失效处理（RISK-6）。
- **REVIEW-1..5** 覆盖每日复盘五步（REVIEW-1）、§10.1 三问（REVIEW-2，未回源，不用于判定）、观看价格展示的剧本（REVIEW-3）、§10.2 最低要求（REVIEW-4）、过程与结果分开评价（REVIEW-5）。
- `entry-models.md`（146 行）与 `risk-and-review.md`（157 行）均含每条规则的短引、来源、状态、强度与「不构成投资建议」声明；非 verified 条目标注「不用于判定」。

### 4.4 术语表

- 共 **22** 条独立术语（≥15），13 个必含术语齐全：FVG、IFVG、CISD、DOL、HTF PDA、Kill Zone、SSMT、SMT、Micro、Macro Time、OB、NQ、ES；另含 MSS、Liquidity Sweep、Displacement、CE、R、BE、Premise、TP1／TP2、HTF／LTF 共 9 条。
- 37 条引文（课本 20、Notion 11、文字稿 5、Discord 1）全部精确命中；引文合计 793 字符、单条最长 47 字符（≤120）。
- 定义与《课本》附录 §A、§4.5 OB、Notion 13／14／15／16、§6.3 仓位表口径一致；无 Keyshotvv／温温内容；文件含「不构成投资建议」声明。
- **Micro／Macro Time**：两条独立 `###` 条目，定义互相注明「同义」并互指（Micro 条目写「与书面 Macro Time 同义」，Macro Time 条目写「与口语 Micro 同义」）；依据为 `repair_report.md` §14.3「口语说 Micro、书面写 Macro（Macro Time），指同一时间窗口概念」与 Discord 消息 `@1514489293710819419`（小新神自写指标「Macro Time — 关键 macro 窗口自动标记」）及 Notion 18「Macro 时间窗口」；交叉引用准确。

### 4.5 旧稿引语核查

- 《课本》13 份 Markdown 中以 `^>\s*["“]` 提取旧稿直接引语 **27 条**（01 章 3、03 章 1、06 章 1、08 章 3、10 章 2、11 章 17）；`distill_20261226/repair_report.md` L256「课本引语未改」与 §14.3 表明这些引语仍来自未修复旧稿（`transcripts_zh/`），应标 `quote_outdated`、不可作 verified 依据。
- 独立精确匹配（仅空白／零宽归一）：27 条旧稿引语在 `transcripts_fixed/` 65 份 md 中整句命中 **0/27**；在 `transcripts_zh/` 中整句命中同样 **0/27**（旧稿引语多为跨段拼合或 ASR 异写）。
- 与引用集关系：规则库 148 条 quote、术语表 37 条 quote 与 27 条旧稿引语做包含关系检查，重合 **0**；最长连续共同片段为 REVIEW-5 的 XS-V01 引文与 01 章 L114 旧稿的 9 字符（空白归一；去标点后 18 字符为旧稿行子串），但该引文已在修复版 `V01.md [00:11:22] @char:99–117` 精确命中，取自修复版文字稿而非旧稿。其余旧稿引语与修复版文字稿多为近似片段（16/27 存在 ≥10 字符最长公共连续片段，最大 25 字符，11 章 L57 与 V39），不构成逐字引语。
- 报告 `## 旧稿引语核查` 含 27、旧稿、quote_outdated、repair_report、不可用、未修复等要素；冻结统计 `old_draft_quotes_checked=27`、`old_draft_quotes_unusable=27`，与独立复核一致；**无 verified 规则使用旧稿引语**；`old_draft_quotes_unusable=27` 判定合理。
- 描述性差异（非阻塞）：报告「去标点后的松散部分匹配 4/27（01 章第 15/99/114 行、03 章第 133 行附近）」未写明匹配口径，按「去标点后整句为子串」独立复算为 3/27（08 章 L68→V02、11 章 L19／L59→V39），01／03 章那几行只有 10–13 字符近似；该句不影响精确命中 0/27 与 unusable=27 的结论（同合规审校 N-1）。

### 4.6 引文预算

- 规则库：148 条引文，单条最长 **68** 字符（≤120），引文合计 **3,655** 字符。
- 术语表：37 条引文，单条最长 47 字符，合计 **793** 字符。
- 公开引文合计 **4,448** 字符（≤12,000）；报告 JSON 记录的 `quote_max_len=68`、`quote_total_chars=3655`、`terminology_quote_total_chars=793`、`public_quote_total_chars=4448` 与独立复算一致；来源类型分布 Notion 74／文字稿 46／课本 28 一致。

### 4.7 体系边界与合规

- 规则库 25 个不同 `source_id`（XS-BOOK-05／06／10；XS-NOTION-08／13／14／15／16／18／20；XS-V01／02／03／04／07／14／23／27／32／34／35／43；XS-L02／04／20）与术语表 11 个 `source_id`（XS-BOOK-04／06／12；XS-NOTION-13／14／15／18；XS-L01／07／16；XS-Discord）全部属于小新神 manifest；未引用 Keyshotvv、Trader 温温或通用 ICT 资料。
- 未引用第三方 Prop Firm 运营手册；TIER-A+／TIER-B 引用的 `XS-NOTION-18` 为小新神本人「Prop Firm 系列 · 01」文章，仅用于「只做 A+ 机会，不做 B 级单」一句，已核页首署名与上下文。
- `knowledge/rules/*` 与 `knowledge/terminology.md` 中 Keyshotvv／温温 命中 0；六份文件（rubric、三份 MD、术语表、报告）均含「不构成投资建议」；禁用词（稳赚、保证胜率、保证收益、必赚、包赚、躺赚、稳赢、荐股、保本保收益、稳定盈利）命中 0；无收益承诺、无具体买卖指令；引文中的「胜率」仅出现在描述性否定语境（「挂单它的胜率是非常的低的」）。

## 5. 非阻塞建议

| 编号 | 级别 | 说明 | 建议 |
|---|---|---|---|
| D-1 | 非阻塞（报告表述） | 报告 `## 旧稿引语核查` 的「去标点后的松散部分匹配 4/27」未说明口径且不能逐项复现（见 4.5）；精确命中 0/27 与 unusable=27 结论不受影响 | 改写为「精确命中 0/27；去标点后仅 3/27 为整句子串（08 章 L68、11 章 L19／L59），其余为短片段近似」，冻结统计保持不变 |
| D-2 | 非阻塞（规则边界表述） | TIER-A-（「4H/1H 穿不起来、方向看不出来时，只做快的内部流动性机会」）与 LQ-5（「4H/1H 打架、方向不明时不做」，硬性）在同类情形下给出方向相反的指引；源话 V07 [00:04:22]–[00:04:50] 与课本 §4 L69「只做内部流动性或不做」本身就是二选一 | 在 checklist 或 notes 补一句优先级：直接冲突按硬性 LQ-5 不做；TIER-A- 仅适用于未直接冲突或使用者明确选择降级时，避免检查表给出两个方向的默认指引 |
| D-3 | 非阻塞（引文完整性） | 5 条规则的 claim 有部分要素由所引 source 行／文档上下文支持，但未被 quote 子串直接覆盖：IFVG-2「进入 HTF PD array」（L55 同句）、IFVG-3「代价／优点」（L67 同句）、IFVG-5「下一个反向 FVG」（L87）、CISD-3「再等更低时间框架进一步确认」（L41）、LQ-3「止损也无保护依据」（课本 §11 L170 未引）；TIER-A+「正常仓位」仅课本 §5.5 L128 有原文 | v0.1 补齐对应短引（每条 ≤120 字符，预算充足），LQ-3 建议增引课本 §11 L170；均为语义一致的上下文支持，不改变 verified 判定 |
| D-4 | 非阻塞（覆盖范围） | REQ §4.3 括注的「R 计算、事件日／Prop Firm 约束」覆盖有限：无独立 R 计算公式规则（RISK-5 只写 2R 基准／1R 推保本）；无 FOMC／CPI／NFP 事件日与 Prop Firm 规则的 RISK 条目（Notion 18 有止损线／风险预算原文、V04 [00:07:12] 有 FOMC 减仓）；第十一章的「同周期收盘确认」「不要带后视镜复盘」「9:45／10 点再看盘」等未入规则 | v0.1 评估补充 R 计算、事件日与 Prop Firm 约束条目，并考虑纳入第十一章增补；属覆盖增强，不影响 v0 已列条目的正确性 |
| D-5 | 非阻塞（locator 格式） | 规则引文用 REQ §4.1 单时间码格式 `[hh:mm:ss] @char:a–b`；术语表 5 条用 `[hh:mm:ss–hh:mm:ss] @char:a–b`（符合 `citation-conventions.md` 约定表，且独立核验均精确命中） | 统一两种写法或在 `citation-conventions.md` 注明两种均可，由校验脚本同时接受；不阻塞 |
| D-6 | 非阻塞（冲突备注） | AF-6 的 V04 原句把「上方看跌 PDA + 已发生 CISD + ES／NQ 走势分化」并列作为条件，notes 可写明这是复合条件；冲突结论与不用于判定不变 | notes 补一句「V04 为复合条件」即可，无需改三态 |

## 6. 最终结论

- **最终结论：通过**（2026-12-29，`domain-review-iter3`，领域审校范围）。
- 汇总：通过：38；驳回：0；阻塞项：0。
- 通过依据：38 条规则的 claim 与引文逐条回查命中（148/148）、上下文语义一致、三态／强度／`decision_eligible` 判定合理；AF-1..7、LQ-1..7、TIER 与课本 §5.5／§5.6 对齐且无加权总分；IFVG／CISD／RISK／REVIEW 覆盖成立条件、确认、失效、止损、仓位、R 倍数与 §10.1／§10.2；术语表 22 条含 13 个必含术语且 Micro／Macro Time 互指准确；27 条旧稿引语精确命中 0/27、与引用集重合 0、unusable=27 且无 verified 规则使用；公引文 4,448 字符 ≤12,000、单条最长 68 ≤120；体系边界与免责声明合规。
- 非阻塞建议 D-1..D-6 不改变上述结论；本报告不代签 QA 的 C1–C8 执行结论与 Leader 终验。

---

审校角色：`domain-review-iter3`　　日期：2026-12-29
