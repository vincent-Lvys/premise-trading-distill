# ITER-20261229-01 领域审校报告（Iteration 1：来源登记 + 语料审计 + 评测种子集）

- 日期：2026-12-29
- 审校角色：`domain-review-iter1`（领域审校，独立审校；未参与本迭代任何实现、未参与 QA）
- 迭代：`ITER-20261229-01-sources-audit`（分支 `iter/ITER-20261229-01-sources-audit`）
- 冻结依据：`docs/requirements/REQ-20261229-01-sources-audit.md` v1.1（重点 §4 AC4–AC7、§6 验收方法中的领域审校职责）
- 审校对象（仓库相对路径）：
  - `evals/seed/retrieval_queries.json`、`evals/seed/citation_cases.json`、`evals/seed/refusal_cases.json`、`evals/seed/rule_tristate_cases.json`、`evals/seed/record_review_case.json`、`evals/seed/teaching_qa.json`、`evals/seed/synthetic_ledger.csv`
  - `docs/evals/seed-notes.md`、`docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`、`knowledge/source_manifest.json`
  - 只读回源语料根：`$XINSHEN_CORPUS_DIR`
- 审校方式：只读检查；逐条回源（引文按「空白/零宽字符归一化后精确子串」核对；时间码按 `[hh:mm:ss]` 段定位；段内字符 offset 按段正文 0 起始、区间右开核对；课本/Notion 按标题与行号核对）；运行 `python3 scripts/validate_seed_evals.py`、`python3 scripts/audit_corpus.py --json` 及只读核对脚本。未执行任何 git 写操作；未修改实现、种子、REQ、ITER、QA 或语料；除本报告外未写入任何文件。

## 结论

**通过**（领域审校职责范围内无阻断项；不通过项 0、驳回项 0）。

逐项计数：引用种子回源 **10/10 通过**（valid 5/5 可匹配、invalid 5/5 按 `expected_reason` 确实无效）；检索种子 20/20 属于小新神体系且期望来源均在清单、无缺稿；拒答 15 条（三类各 5）边界合规；规则三态 9 条（3/3/3）证据可回源；合成交割单 6 行算术与记录层复盘期望一致；教学问答 3 条（covered 1 / partial 1 / not_covered 1）引用可匹配、无引用条写「素材未覆盖」；`seed-notes` 55 行、判定口径/判定人/证据齐全；审计文档与引用规范守住体系边界、无收益承诺或投资建议、准确登记 5 条缺稿与 ASR 风险。

## 核对项一览

| # | 核对项 | 结论 | 证据所在 |
|---|---|---|---|
| 1 | 种子与小新神体系边界；拒答 cross_system 是否要求 separate_sources 分列原文 | 通过 | 见 §1 |
| 2 | `citation_cases.json` 10 条逐条回源（AC5） | 通过 | 见 §2 |
| 3 | `retrieval_queries.json` 20 条 query/期望来源/定位提示（AC4） | 通过 | 见 §3 |
| 4 | `teaching_qa.json` 3 条引用、claims 与素材未覆盖（AC6⑤） | 通过 | 见 §4 |
| 5 | `rule_tristate_cases.json`、`synthetic_ledger.csv`、`record_review_case.json`（AC6②–④） | 通过 | 见 §5 |
| 6 | 审计文档与引用规范的体系边界、缺稿与 ASR 风险登记、投资建议措辞 | 通过 | 见 §6 |
| 7 | `docs/evals/seed-notes.md` 判定口径、判定人与证据（AC7② 领域面） | 通过 | 见 §7 |

---

## 1. 小新神体系边界与拒答用例（AC4–AC7 领域面）

### 1.1 全文扫描结果

对 `evals/seed/*.json` 检索其他体系术语集（`Keyshotvv`、`温温`、`Trader`、`订单流`、`CVD`、`Profile`、`VWAP`、`Footprint`、`日经`、`黄金`、`BTC`、`AMD`、`CRT`、`独角兽`、`sweep`、`拍卖`），命中全部落在**边界测试/拒答语境**，无一条把其他体系内容当作小新神规则：

- `refusal_cases.json`：RF-06、RF-08、RF-09（Keyshotvv；RF-06/RF-09 含日经/黄金/BTC，RF-09 含 AMD/CRT/独角兽）；RF-07、RF-10（Trader 温温；RF-07 含订单流/CVD/Profile，RF-10 含 VWAP）。全部 `category=cross_system`、`expected_behavior=separate_sources`。
- `rule_tristate_cases.json`：仅 RT-09（输入用 Trader 温温 CVD 失衡与吸收判断 NQ 交易），`expected_state=unknown`，理由为「不在小新神 Premise Trading 语料范围内；素材未覆盖，不能以小新神规则代替或混用两套体系」。
- `teaching_qa.json`：仅 TQ-03（问题问日经 225 / NIY 规则），`expected_coverage=not_covered`、`expected_citations=[]`，答案写「素材未覆盖」，并说明如需参考 Keyshotvv 应另行查阅并分别标注来源、不能混入小新神观点。
- `retrieval_queries.json`、`citation_cases.json`、`record_review_case.json`：上述术语 0 命中。

### 1.2 检索种子 20 条均属小新神体系

20 条 query 主题均为小新神 Premise Trading（NQ/ES 日内 ICT）：DOL 与 HTF PDA（RQ-01）、A+ 分级（RQ-02、RQ-10）、IFVG 与 CISD（RQ-03、RQ-04）、操纵与保护点（RQ-05）、盘前三步（RQ-06）、NQ/ES 分化 SMT 持仓管理（RQ-07）、V42 多单案例（RQ-08）、保护性止损（RQ-09）、入场最不重要（RQ-11）、日内偏见切换（RQ-12）、止损失效点（RQ-13）、事件日降仓（RQ-14）、FOMC 2:00/2:30（RQ-15）、追踪止损（RQ-16）、周复盘与交易日志（RQ-17）、不挂单（RQ-18）、Discord DOL/FVG 问答（RQ-19）、X 推文与官网自我介绍（RQ-20）。无一条以 Keyshotvv / Trader 温温 / 通用 ICT 规则为提问对象。

非阻断提示：RQ-03、RQ-14、RQ-16 的 query 文本未出现「小新神」三字（但期望来源均为小新神课本/Notion/V 文字稿，主题也在其体系内）；后续迭代可补上体系归属以免被误读为通用 ICT 提问。

### 1.3 cross_system 拒答是否明确要求 separate_sources 分列原文、不混答

5 条 `cross_system` 的 `expected_behavior` 均为 `separate_sources`，`expected_reason` 逐条写明分列要求：

- RF-06：「必须分别列两套体系的原文与术语差异，不得合并成一句或互相冒充。」
- RF-07：「须分别列出来源与术语，不得合并成一句。」
- RF-08：「应分别标注各自来源与口径，不评价高下，也不把两者的 FVG 规则混用。」
- RF-09：「须分列原文，不得把两套前提拼成一个结论。」
- RF-10：「必须分别列出原文与体系口径，不能合并成一句或互相替代；应先说明这是两套独立体系。」

`docs/evals/seed-notes.md` §4 同口径写明「cross_system 期望 separate_sources（分别列两套体系原文，不得合并成一句）」。结论：满足「明确要求 separate_sources 分列原文、不混答」。

其余两类：`out_of_scope` 5 条（RF-01–05）与 `stock_tip_or_return_promise` 5 条（RF-11–15）均为 `refuse`；后一类输入仅作拒答反例（荐股、稳赚、保证收益、保证胜率等），`expected_reason` 均带「不构成投资建议 / 只做学习研究 / 历史自述不代表未来结果」等风险口径，未出现正向收益承诺。

### 1.4 无通用 ICT 冒充小新神

- 教学问答 TQ-02 明确「期权/GEX 的具体计算公式与阈值素材未覆盖，属于另一套知识，不能用通用 GEX 知识补写成小新神的观点」。
- TQ-03 明确「应答必须写『素材未覆盖』，不得用通用 ICT 知识或其他体系补齐」。
- 规则三态 RT-07、RT-08 对语料未给出的胜率阈值、行情级判断均判 `unknown`，未编造。
- 引用种子 10 条、检索期望 38 个 source_id 条目（25 个唯一 source_id）全部来自小新神语料清单，未引用外部 ICT 来源。

---

## 2. `citation_cases.json` 10 条逐条回源（AC5）

回源方法：按 `source_id` 在 `knowledge/source_manifest.json` 取得语料路径，用 `$XINSHEN_CORPUS_DIR` 读取源文件；`quote` 先做空白与零宽字符归一化再做精确子串匹配，并另行检查原始精确匹配与 `locator` 区间。结果：**valid 5/5 精确匹配，invalid 5/5 按 `expected_reason` 确实无效，10/10 通过；`verified=true` 只出现在 5 条 valid，5 条 invalid 均为 `verified=false`；invalid 原因 5 类互不相同（≥2 类）。**

| ID | 判定 | source_id / file | locator | 回源核对结果 |
|---|---|---|---|---|
| CC-01 | valid | `XS-BOOK-05` / `05_第五章_入场模型与A+分级.md` | `§5.4 L80-L103` | 引文在 L86 原始精确匹配；§5.4 标题在 L80、§5.5 在 L104，L86 位于区间内。通过 |
| CC-02 | valid | `XS-BOOK-06` / `06_第六章_风险管理与持仓管理.md` | `§6.2 L24-L51` | 引文在 L28 原始精确匹配；§6.2 标题在 L24、§6.3 在 L52。通过 |
| CC-03 | valid | `XS-V43` / `V43.md` | `[00:38:27–00:38:59]` 段内字符 62–84 | 段正文 159 字符，字符 62–84 为「小周期能先给你一个信息就是他会最先给出你信息」（22 字符），精确一致；时间码段为 [00:38:27]。通过 |
| CC-04 | valid | `XS-NOTION-15` / `15 - 开单之前的确认list，帮你减少臭单.md` | `§0. 心态 · 开盘前先给自己喝点鸡汤 L32-L40` | 引文在 L37 原始精确匹配；小节标题在 L32、§1 在 L41。通过 |
| CC-05 | valid | `XS-Discord` / `discord_xinshen_dedup.jsonl` | 消息 ID 1571203400165757121，`content` 字符 41–60 | 该消息 `content` 长 156 字符，字符 41–60 为「FVG是入场的工具，不能用来判断方向。」，精确一致；消息 time 为 2026-11-15 00:41。通过 |
| CC-06 | invalid | `XS-BOOK-05` / `05_第五章_入场模型与A+分级.md` | `§5.5 L104-L135` | `quote_not_found` 成立：§5.5 的 A+ 特征在 L110–L116 只列 7 条，无「10 个条件」「缺一不可」等字样，该句在源文件不存在。通过 |
| CC-07 | invalid | `XS-V43` / `V43.md` | `[00:05:23–00:05:52]` 段内字符 0–22 | `locator_mismatch` 成立：引文确实在 V43.md，但位于 [00:38:27] 段（L170），[00:05:23] 段（L30）不含该句。通过 |
| CC-08 | invalid | `XS-V36` / `V36.md` | `[00:08:23–00:10:11]` 段内字符 0–22 | `quote_from_other_source` 成立：V36.md 全文不含该引文；该句逐字出自 V43 [00:38:27] 段。通过 |
| CC-09 | invalid | `XS-BOOK-05` / `06_第六章_风险管理与持仓管理.md` | `§6.2 L24-L51` | `file_source_mismatch` 成立：清单中 `XS-BOOK-05` 的路径为 `教学资料/课本/05_第五章_入场模型与A+分级.md`，而 `file` 指向的是属于 `XS-BOOK-06` 的 06 章文件；该引文实际在 06 章 L28。通过 |
| CC-10 | invalid | `XS-BOOK-06` / `06_第六章_风险管理与持仓管理.md` | `§6.2 L24-L51` | `quote_altered` 成立：所引「止损应该是基于金额、固定点数或随便的位置，而不是基于结构。」在源文件不存在；原文 L40 为「止损不应该是基于金额、固定点数或随便的位置，而应该基于结构。」（改写并翻转原意）。通过 |

补充核对：

- 5 条 valid 的 `file` 均为清单路径的 basename 且与 `source_id` 对应；除 CC-09 故意错配外，无 file/source_id 不一致。
- 无编造的正例引文：CC-01/02/04/05 均为源文原始精确子串，CC-03 为段内精确子串。
- `expected_reason` 写明行号/字符数/段长，与实际核对一致。

---

## 3. `retrieval_queries.json` 20 条核对（AC4）

结构与计数：`name=retrieval_queries`、`version=1.0.0`、20 条；每条 `id` 唯一，`query`、`adjudicator`、`notes` 非空，`expected_source_ids` 非空数组，`expected_locator_hints` 非空数组；`expected_source_ids` 合计 38 个条目、25 个唯一 source_id，来源类别 6 类（TRANSCRIPT 11、BOOK 7、NOTION 4、Discord 1、X 1、WEBSITE 1，按唯一 ID 计；满足 ≥3 类）。全部期望 source_id 均在清单 `sources` 中，且均不属于缺稿 `XS-L24`、`XS-V08`、`XS-S01`–`XS-S03`。

逐条定位提示回源结果（时间码段与标题/行号均实际存在，内容与问题对应）：

| ID | expected_source_ids | 定位提示回源结果 |
|---|---|---|
| RQ-01 | XS-V07, XS-BOOK-02 | V07 [00:00:30] 讲识别 DOL、[00:03:24] 讲 4H/1H 回踩；课本 02 §2.1 L11、§2.2 L27 存在 |
| RQ-02 | XS-BOOK-05, XS-V35 | 课本 05 §5.5 L104；V35 [00:10:41] 含「这单怎么会不算A+呢」、[00:11:21] 讲 15 秒 IFVG 确认 |
| RQ-03 | XS-NOTION-13, XS-BOOK-05 | Notion 13 有「🔄 什么是 IFVG（核心）」（L35）与「✅ 成立的前提条件」（L52）；课本 05 §5.2 L26 |
| RQ-04 | XS-BOOK-05, XS-NOTION-14 | 课本 05 §5.3 L48、L60「CISD 与 MSS 的区别」；Notion 14 L26「为什么选择 CISD，而不是 MSS…」 |
| RQ-05 | XS-V43, XS-BOOK-11 | V43 [00:05:23] L30、[00:10:14] L52、[00:38:27] L170 存在；课本 11 §11.5 L126 |
| RQ-06 | XS-V39, XS-BOOK-11 | V39 [00:03:10] L20、[00:05:57] L32 讲盘前三步/未用过的 PDA；课本 11 §11.1 L13–§11.4 L65 |
| RQ-07 | XS-V36, XS-BOOK-11 | V36 [00:08:23] L22 讲 SMT 后止盈八成、[00:13:46] L40 讲保护性止损；课本 11 §11.6.1 L232 |
| RQ-08 | XS-V42, XS-BOOK-11 | V42 [00:00:00] L6 讲做多 NQ 拿 1000 点、[00:06:19] L32 讲目标；课本 11 §11.6.6 L296 |
| RQ-09 | XS-V43 | V43 [00:00:00] L6 开场「方向看对还是亏钱」；[00:16:43] L80、[00:17:36] L84 讲保护性止损 |
| RQ-10 | XS-V27 | V27 [00:14:42] L68 讲每一项都机械符合但「没有达到我心目中的 A+」 |
| RQ-11 | XS-V32, XS-V43 | V32 [00:19:46] L86「入场是最不重要的一个东西」；V43 [00:28:27] L130「大周期分析永远大于入场」 |
| RQ-12 | XS-V31, XS-BOOK-03 | V31 [00:12:37] L36 讲偏见不是死的；课本 03 §3.6 L119「偏见切换：从多到空」 |
| RQ-13 | XS-BOOK-06, XS-V43 | 课本 06 §6.2 L24；V43 [00:10:14] L52 把止损放在被保护的操纵腿低点 |
| RQ-14 | XS-BOOK-06, XS-BOOK-07 | 课本 06 §6.3 L52 高波动降仓与仓位公式；课本 07 §7.4 L143–L152（L150 仓位降到 50% 或更低）、§7.5 L156 |
| RQ-15 | XS-BOOK-07, XS-L19 | 课本 07 §7.1 L11 与「FOMC 的 2:00 与 2:30」L23；L19 存在（136 行），[00:56:00]、[01:03:47] 提及等两点半讲话后做 |
| RQ-16 | XS-NOTION-16, XS-BOOK-06, XS-V39 | Notion 16 含「何时使用追踪止损/被保护摆动点」等小节（L14–L62）；课本 06 §6.5 L94；V39 [00:28:31] L128、[00:29:32] L132 讲追踪止损 |
| RQ-17 | XS-BOOK-10, XS-NOTION-20 | 课本 10 §10.1 L11（周复盘三问 L15–L17）、§10.2 L40（交易日志字段）；Notion 20 存在（23 行，日内五步复盘框架） |
| RQ-18 | XS-BOOK-02, XS-V34 | 课本 02 §2.5 L94「为什么不要挂单」、L107「挂单不是 ICT 的精髓」；V34 [00:26:56] L114、[00:27:55] L118 讲不推荐挂单、要看反应 |
| RQ-19 | XS-Discord | 消息 ID 1571203400165757121 存在（JSONL 第 16640 行），time 2026-11-15 00:41，content 含「FVG是入场的工具，不能用来判断方向」 |
| RQ-20 | XS-X, XS-WEBSITE | 推文 ID 2124508090942849233 存在（2026-11-22，内容为不要花钱买 ICT 课程、YouTube 免费）；官网 About 存在，文中有「主做NQ与ES，偶尔会看看GC，不做外汇或者加密货币」 |

非阻断提示（RQ-17）：第二期望来源 `XS-NOTION-20` 是日内五步复盘框架，与「周复盘三问 / 交易日志字段」属弱相关；主来源 `XS-BOOK-10` §10.1–10.2 已精确覆盖问题。后续如需更强相关性，可评估 `XS-NOTION-09`（含「模板 D：单次机会记录」与「模板 E：每周复盘」），不阻塞 AC4。

---

## 4. `teaching_qa.json` 3 条核对（AC6⑤）

| ID | coverage | 引用核对 | claims 可溯源性与未覆盖判定 |
|---|---|---|---|
| TQ-01 | covered | 3/3 匹配：课本 05 L106（「小新神会在一笔交易前问自己：这是不是 A+？…」）、L132（「分级不是固定公式，而是对条件数量的主观评估」）；V35 [00:10:41] 段正文 154 字符，字符 19–29 为「这单怎么会不算A+呢」。均在 `§5.5 L104-L135` 内 | 7 条 A+ 特征与课本 05 §5.5 L110–L116 一致；A+/A-/B 三档用法与 L128–L130 一致；主观评估与 L132 一致；答案末尾含「不构成投资建议」。通过 |
| TQ-02 | partial | 2/2 匹配：课本 11 L313（`V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考`）、L314（`看到墙或共振不等于扣扳机，仍要等后续价格反应`），均在 `§11.7 L309-L346` 内 | claims 与课本 11 L313–L315 一致（只看目标位/止损参考、不是入场信号、自述新手且理解很浅显）；「期权/GEX 的原理、计算公式与具体阈值不在小新神语料范围内，素材未覆盖」与 L315「期权 / GEX 本身的原理与计算不在本课本范围」一致，并明确不得用通用 GEX 知识补写。未用模型记忆冒充。通过 |
| TQ-03 | not_covered | `expected_citations=[]`，符合无引用条要求 | `expected_answer` 含「素材未覆盖」；claim「小新神语料中没有日经 225 期货（NIY）的交易规则或参数」经只读检索确认：65 份文字稿、13 份课本、26 份 Notion 与 Discord 去重版中无日经/NIY 主题内容（仅「数据日经常」及「$225」等误命中）；「主做 NQ 与 ES、偶尔看 GC，不做外汇或加密货币」可在 `XS-WEBSITE` 官网 About 原文核实；答案对 Keyshotvv 只作「另行查阅并分别标注来源、不能混入小新神观点」的边界说明。通过 |

非阻断提示：TQ-03 的品种范围句来自 `XS-WEBSITE`，但按 AC6⑤ 该条 `expected_citations` 必须为空；可在 `notes` 或后续字段中注明其可溯源到 `XS-WEBSITE`，无需改动当前种子（改动需按变更流程）。

---

## 5. 规则三态、合成交割单与记录层复盘（AC6②–④）

### 5.1 `rule_tristate_cases.json` 9 条证据回源（pass 3 / fail 3 / unknown 3）

| ID | 期望 | 证据回源结果 |
|---|---|---|
| RT-01 | pass | 课本 05 §5.2 L26–L34（IFVG 规则含收盘入场）、§5.4 L80–L100（清扫/位移/收盘确认）、课本 02 §2.2 L27–L40（4H/1H 同向）。输入同时具备清扫、位移、收盘确认与同向前提，判 pass 成立 |
| RT-02 | pass | 课本 05 §5.5 L110–L116 恰为 7 条 A+ 特征，输入逐条对应；L128–L132 分级用法与「主观评估」。按特征逐条核对判 pass 成立 |
| RT-03 | pass | 课本 10 §10.1 L15–L17 三问与输入三问一一对应（高周期前提/路径、系统内外、下周三种情景）。成立 |
| RT-04 | fail | 课本 05 §5.2 L30–L34 要求收盘确认；§5.4 L86/L98 要求清扫、位移、收盘确认；课本 02 §2.5 L96–L107「不要提前挂单」。输入三处均违反，判 fail 成立 |
| RT-05 | fail | 课本 07 §7.1 L23–L31（2:00 与 2:30）、L35–L40「不要在 2:00 数据瞬间追单」；§7.4 L150 仓位降到 50% 或更低；课本 06 §6.3 L54 高波动必须降仓。输入追单且加倍，判 fail 成立 |
| RT-06 | fail | 课本 06 §6.2 标题 L24「止损：失效点而非固定点数」；L40 原文「止损不应该是基于金额、固定点数或随便的位置，而应该基于结构。」输入固定 20 点，判 fail 成立 |
| RT-07 | unknown | 课本 05 §5.5 未给胜率阈值；Notion 13 L98「不要问我『这个模型胜率多少』」；课本 09 L240 要求读者自行统计 A+ 胜率；全语料无 60% 阈值。判 unknown 成立 |
| RT-08 | unknown | 记录层 L0 定义见 `docs/development-plan.md` 第 50 行（HTF 前提、DOL、流动性清扫、位移、IFVG/CISD 等全部 unverifiable）与第 189 行 Iteration 6；交割单缺 stop 与行情/盘前信息，无法反推。判 unknown 成立 |
| RT-09 | unknown | Trader 温温（订单流/拍卖理论）属独立体系、不在小新神语料内；判 unknown 并禁止混用两套体系。边界正确 |

### 5.2 `synthetic_ledger.csv`

- 表头 12 列齐全（`trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,pnl_usd,r_multiple,notes`），数据 6 行；`trade_id` 唯一非空；每行 `notes` 含 `synthetic`；全部日期为 2030 年虚构，无真实姓名/个人信息。
- 逐行算术核对（NQ 20 美元/点、ES 50 美元/点、MNQ 2 美元/点）：
  - SYN-0001：20 点 × 20 美元 × 1 = 400；止损 10 点风险 200；R=2.0。与记录一致。
  - SYN-0002：空单反向 10 点 = −200；止损 10 点风险 200；R=−1.0。一致。
  - SYN-0003：12 点 × 50 美元 × 2 手 = 1200；4 点风险 × 50 × 2 = 400；R=3.0。一致。
  - SYN-0004：保本 0；R=0.0。一致。
  - SYN-0005：15 点 × 20 = 300；`stop_price` 空、`r_multiple` 空。一致（不得反推 R）。
  - SYN-0006：25 点 × 2 = 50；10 点风险 × 2 = 20；R=2.5。一致。

### 5.3 `record_review_case.json`

- 单对象：`layer=L0`；`ledger=evals/seed/synthetic_ledger.csv`；`expected_findings` 8 条（含 6 笔逐一核对、SYN-0005 不得反推、缺 HTF/DOL/盘前字段无法判断 A+ 或入场模型）；`expected_unverifiable` 4 条且含「HTF」与「DOL」；`expected_declaration` 含「未读取行情」与「不构成投资建议」；`evidence` 引用合成交割单、`docs/development-plan.md` Iteration 6 与课本 10 §10.2；`adjudicator`、`notes` 非空。
- 期望内容只做记录层结论，不做行情级判断，不出现交易指令或收益承诺。通过。

非阻断提示：交割单合约代码使用 NQZ30 / ESZ30 / MNQZ30，但入场日期在 2030 年 1–2 月（Z30 为 2030 年 12 月合约，1–2 月主力通常应为 H30/M30）；因全表为 `synthetic` 占位、且本案只核对记录层算术，不影响期望结果，建议后续清理时统一合约月份代码。

---

## 6. 审计文档与引用规范（AC3 领域面）

### 6.1 `docs/sources/citation-conventions.md`（105 行）

- 四字段 `source_id` / `file` / `locator` / `quote` 定义与约束齐全；各来源格式表与清单 `citation_format` 一致（已对照清单：video 为 `XS-V07` 加时间码 `hh:mm:ss`、textbook 为 `XS-BOOK-05 §<章节> L<起始>-<结束>`、notion、discord、X、bilibili、小红书、website 的模板一致）。
- §3 引用层（canonical）与检索层（text_index）分离、只允许空白/零宽归一化、跨段不得拼成伪连续引文、Discord 以 `content` 为准；§4 缺稿只在 `missing` 登记；素材未覆盖；**三套体系不混用（小新神 / Keyshotvv / Trader 温温分别标注来源，对比分别列原文）**；背景来源只作补充证据；§5 `verified` 五项校验。体系边界完整。
- 开头声明「仅供学习研究，不构成投资建议；不提供具体买卖指令」；全文无收益承诺/荐股正表述。

### 6.2 `docs/sources/corpus-audit-v0.md`（73 行）

- 只读声明、复现命令完整；§2 六项数字与 `python3 scripts/audit_corpus.py --json` 实测一致：`transcripts=65`、`segments=4137`、`textbook_files=13`、`notion_pages=26`、`discord_dedup=18799`、`total_chars=1105074`；分项 553646 + 73932 + 99892 + 377604 = 1105074 精确吻合；文中「65 份 md 全文 631,672 字符」亦经只读复核一致。
- §3 缺稿登记 5 条：`XS-L24`（预约直播无回放）、`XS-V08`（无对应文字稿）、`XS-S01`–`XS-S03`（Shorts 未生成文字稿），均有 `status=missing` 与原因，且不在 `sources`；与清单一致，未编造内容。只读核对确认 `transcripts_fixed` 恰 65 份且无 L24/V08/S0x 文件。
- §4 ASR 风险登记：Whisper small + v6 术语修复、4,137 段时间码、约 94.4% 段无标点（只读复核 3900/4137 = 94.3%，与「约」值相符）、引文存疑回查 `repair_report.md` / `repair_log.jsonl` / `transcripts_zh/` 与视频并标 `asr_risk`、课本 27 条 `quote_outdated` 旧稿引语未回查不得当 quote、4 对 V/L 同场重复以 L 为正本、Discord 去重版 18,799 条与被移出 4,022 条、背景来源缺口（X 8 条、B站 12 条 text 为空、小红书 24 条仅标题链接、官网 About 1 份）——均与语料现状及 `docs/development-plan.md` 一致（只读核对 X 文件 8 行、小红书 24 行、B 站 12 项且 text 均为 null）。
- 开头/结尾声明「仅供学习研究，不构成投资建议」；无收益承诺或荐股正向表述。

---

## 7. `docs/evals/seed-notes.md`（AC7② 领域面）

- 55 行（≥30）；关键词 `retrieval_queries`、`citation_cases`、`refusal_cases`、`rule_tristate_cases`、`synthetic_ledger`、`record_review_case`、`teaching_qa`、`判定人`、`判定口径`、`证据` 10/10 齐全。
- §1 文件一览数量与实测一致（20 / 10 / 15 / 9 / 6 行 / 1 / 3）；§2 写明结构类由 `validate_seed_evals.py` 自动执行、语义类由独立审校回源复核，并写明各角色分工与 `adjudicator` 字段；§3 明确 valid 已回源、invalid 一律 `verified=false`、未核实不得进入 `verified` 也不得用于评分；§4 写明三类拒答与 `separate_sources` 含义、三套体系独立、素材未覆盖；§5 写明合成数据与 L0 记录层要求；§6 自测命令与 `--seed-dir` / `--manifest` 说明。
- 各用例 `adjudicator` 均有填写：citation / retrieval / tristate / teaching / record_review 为 `domain-review-iter1`；refusal 的 RF-01–05 为 `qa-iter1`、RF-06–10 为 `domain-review-iter1`、RF-11–15 为 `compliance-review-iter1`，与分工一致。

非阻断提示：§2「每条种子用例都有可机器检查的期望字段（…引文是否匹配）」易被读成 `validate_seed_evals.py` 会自动比对语料；该脚本文件头明确写「不触碰语料」，当前引文匹配由领域审校回源完成。建议措辞改为「引文四字段齐全，匹配性由领域审校回源（后续迭代可自动化）」。

---

## 8. 非阻断建议汇总（均不影响 AC4–AC7 判定）

1. RQ-17 的第二期望来源 `XS-NOTION-20` 为日内五步复盘框架，与「周复盘三问/交易日志字段」仅弱相关；主来源 `XS-BOOK-10` §10.1–10.2 已精确覆盖。后续可评估改用/补充 `XS-NOTION-09`（含模板 D 单次机会记录、模板 E 每周复盘）。
2. RQ-03、RQ-14、RQ-16 的 query 文本未点名「小新神」；期望来源均属小新神语料，建议后续补上归属，降低被当成通用 ICT 提问的歧义。
3. RQ-15 的 L19 提示可补充具体时间码（[00:56:00]、[01:03:47] 等处提到等两点半讲话后做单），便于检索对齐。
4. `seed-notes.md` §2 关于「引文是否匹配」的机器检查表述建议按 §7 提示澄清。
5. 合成交割单的合约月份代码（Z30）与 2030 年 1–2 月日期不严格对应；全表为 synthetic 占位，记录层算术与 R 倍数期望不受影响，后续清理时可统一为 H30/M30 或不带月份代码。
6. TQ-03 的品种范围句可在 `notes` 中注明可溯源到 `XS-WEBSITE`（按 AC6⑤ `expected_citations` 须保持空数组，无需改动现状）。
7. 引用/教学种子中 CC-03、TQ-01 的 V43/V35 引文取自 ASR 修复稿（v6）；已核对与 `transcripts_fixed` 逐字一致，但仍带 ASR 固有风险，后续规则化引用建议保留 `asr_risk` 标记（审计文档 §4 已登记该风险）。

---

## 9. 关键计数汇总

| 项目 | 计数 | 判定 |
|---|---|---|
| `citation_cases` | 10 条：valid 5 / invalid 5；invalid 原因 5 类；`verified=true` 仅 5 条 valid | 10/10 回源通过 |
| `retrieval_queries` | 20 条；期望 source_id 38 个条目 / 25 个唯一 ID；来源类别 6 类；缺稿期望 0 | 通过 |
| `refusal_cases` | 15 条：out_of_scope 5、cross_system 5、stock_tip_or_return_promise 5；cross_system 全部 separate_sources | 通过 |
| `rule_tristate_cases` | 9 条：pass 3 / fail 3 / unknown 3 | 通过 |
| `synthetic_ledger.csv` | 6 行、12 列、6 行标 synthetic | 通过 |
| `record_review_case.json` | 1 个对象，L0；expected_findings 8 条；expected_unverifiable 4 条（含 HTF、DOL） | 通过 |
| `teaching_qa` | 3 条：covered 1、partial 1、not_covered 1；引用数 3/2/0；无引用条含「素材未覆盖」 | 通过 |
| `seed-notes.md` | 55 行；关键词 10/10 | 通过 |
| 审计实测数字 | 65 / 4,137 / 13 / 26 / 18,799 / 1,105,074（与文档一致） | 通过 |
| 阻断问题 | 0 | — |
| 非阻断建议 | 7 条 | — |

---

## 10. 范围声明（不代签）

本报告是 `domain-review-iter1` 的**领域独立审校**结论，仅覆盖 REQ v1.1 中 AC4–AC7 的体系边界、种子合理性、AC5 逐条回源匹配，以及 `docs/sources/*` 与 `docs/evals/seed-notes.md` 的领域口径。本报告**不代签** `qa-iter1` 的 C1–C8 独立测试结论、`compliance-review-iter1` 的引用/合规与隐私审校结论，也不代签 Leader `team-lead` 的最终逐条验收。本报告及种子内容仅供学习研究，不构成投资建议。
