# 历史复盘报告（history-review）

- 信息级别：L0
- 行情数据：未读取行情数据：本报告不对入场质量或行情走势做判断，HTF/DOL/清扫/位移/IFVG/CISD 等行情级证据均无法验证。
- 期间：start=— end=— filter_field=entry_time inclusive=true
- 边界说明：本报告信息级别为 L0：仅基于交割单记录层字段生成，未读取行情数据，所有行情级与复盘过程判断均无法验证。
- 无法验证项：见下文《无法验证项》清单（L0 记录层无法验证行情级证据）。
- 免责声明：本报告仅供学习研究，不构成投资建议；不承诺收益，不提供具体买卖指令；报告基于合成或用户提交的交割单记录与规则库生成，不代表未来结果。

## 期间概览

trades=6 open_positions=0 timeline_events=12 rule_comparison=5 pass=0 fail=0 unknown=5 na=0 did_right=5 did_wrong=1 to_confirm=18 review_questions=8 unverifiable=9 next_checklist=17 r_defined=5 r_undefined=1 fees_usd=0.00 net_pnl_usd=1750.00

- 期间：start=—，end=—，按 entry_time 闭区间过滤
- 交易笔数（期间内 / 全部）：6 / 6
- 未平仓持仓（期间内 / 全部）：0 / 0
- 时间线事件数：12
- 规则对照（REVIEW-1..5）：pass=0 fail=0 unknown=5 na=0
- 做对 / 做错 / 待确认：5 / 1 / 18
- 复盘问题：8；无法验证项：9；下次检查表：17
- R 已定义 / 未定义：5 / 1
- 费用合计（USD）：0.00；净已实现盈亏（USD）：1750.00

## 时间线

| time | event_type | trade_id | symbol | side | price | quantity | stop_price | pnl_usd | r_multiple | note |
|---|---|---|---|---|---|---|---|---|---|---|
| 2030-01-15T14:30:00Z | entry | SYN-0001 | NQZ30 | LONG | 21500.2500 | 1 | 21490.2500 | — | — | 入场（记录层加权均价） |
| 2030-01-15T14:48:00Z | exit | SYN-0001 | NQZ30 | LONG | 21520.2500 | 1 | 21490.2500 | 400.00 | 2.0000 | 出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R） |
| 2030-01-16T15:10:00Z | entry | SYN-0002 | NQZ30 | SHORT | 21540.0000 | 1 | 21550.0000 | — | — | 入场（记录层加权均价） |
| 2030-01-16T15:42:00Z | exit | SYN-0002 | NQZ30 | SHORT | 21550.0000 | 1 | 21550.0000 | -200.00 | -1.0000 | 出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R） |
| 2030-02-03T14:45:00Z | entry | SYN-0003 | ESZ30 | LONG | 5420.5000 | 2 | 5416.5000 | — | — | 入场（记录层加权均价） |
| 2030-02-03T15:20:00Z | exit | SYN-0003 | ESZ30 | LONG | 5432.5000 | 2 | 5416.5000 | 1200.00 | 3.0000 | 出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R） |
| 2030-02-04T15:00:00Z | entry | SYN-0004 | ESZ30 | SHORT | 5432.0000 | 1 | 5437.0000 | — | — | 入场（记录层加权均价） |
| 2030-02-04T15:25:00Z | exit | SYN-0004 | ESZ30 | SHORT | 5432.0000 | 1 | 5437.0000 | 0.00 | 0.0000 | 出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R） |
| 2030-02-11T14:35:00Z | entry | SYN-0005 | NQZ30 | LONG | 21800.0000 | 1 | — | — | — | 入场（记录层加权均价） |
| 2030-02-11T15:05:00Z | exit | SYN-0005 | NQZ30 | LONG | 21815.0000 | 1 | — | 300.00 | — | 出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R） |
| 2030-02-18T14:40:00Z | entry | SYN-0006 | MNQZ30 | LONG | 22000.0000 | 1 | 21990.0000 | — | — | 入场（记录层加权均价） |
| 2030-02-18T15:12:00Z | exit | SYN-0006 | MNQZ30 | LONG | 22025.0000 | 1 | 21990.0000 | 50.00 | 2.5000 | 出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R） |

## 规则对照

| rule_id | status | evidence_level | decision_eligible | evidence | 引用 |
|---|---|---|---|---|---|
| REVIEW-1 | unknown | unverifiable | true | 记录层（L0）仅含交割单字段，未读取行情，无法验证「每日复盘五步框架」是否完成；需补充：当日 9:30 图、BSL/SSL 与 HTF FVG 标注、操纵与模型记录、假想交易进场/止损/保本位、Delivery 评分。 | 2 条 |
| REVIEW-2 | unknown | unverifiable | false | 规则库标记 status=unverified、decision_eligible=false，不用于判定；记录层（L0）未读取行情，无法验证《课本》§10.1 周复盘三问的记录；仅作为 review_questions Q1–Q3 的问题结构引用。 | 2 条 |
| REVIEW-3 | unknown | unverifiable | true | 记录层（L0）仅含交割单字段，未读取行情，无法验证复盘是否基于价格实际反应而非给价格写剧本；需补充：复盘记录是否基于价格实际反应而非主观剧本。 | 2 条 |
| REVIEW-4 | unknown | unverifiable | true | 记录层（L0）仅含交割单字段，未读取行情，无法验证复盘文本是否写全《课本》§10.2 合格复盘最低要求；需补充：复盘文本含大周期偏见、小周期应用、入场理由、止损理由、情绪、改进项。 | 2 条 |
| REVIEW-5 | unknown | unverifiable | true | 记录层（L0）仅含交割单字段，未读取行情，无法验证过程与结果是否分开评价；不得以盈亏或 R 倍数倒推；需补充：交易日志、违规/偏离记录、规则内亏损样本。 | 2 条 |

## 做对 / 做错 / 待确认

### 做对（记录层事实）

- trade SYN-0001：已记录初始止损价，R 倍数可由代码按入场价与止损价计算（不采用记录 R，不反推）（evidence_level=computed）
- trade SYN-0002：已记录初始止损价，R 倍数可由代码按入场价与止损价计算（不采用记录 R，不反推）（evidence_level=computed）
- trade SYN-0003：已记录初始止损价，R 倍数可由代码按入场价与止损价计算（不采用记录 R，不反推）（evidence_level=computed）
- trade SYN-0004：已记录初始止损价，R 倍数可由代码按入场价与止损价计算（不采用记录 R，不反推）（evidence_level=computed）
- trade SYN-0006：已记录初始止损价，R 倍数可由代码按入场价与止损价计算（不采用记录 R，不反推）（evidence_level=computed）

### 做错（记录层缺陷）

- trade SYN-0005：缺少初始止损价，r_multiple 为 null（不得反推止损或 R）（evidence_level=recorded）

### 待确认（L0 无法验证）

- HTF 方向与偏见（4H/1H 同向）（evidence_level=unverifiable）：需补充：4H 与 1H 图表/盘前 HTF 偏见记录
- DOL（流动性目标）位置与距离（evidence_level=unverifiable）：需补充：外部 DOL 标注与现价距离/剩余空间
- 流动性清扫（evidence_level=unverifiable）：需补充：被清扫的流动性位置与清扫 K 线
- 位移（displacement）（evidence_level=unverifiable）：需补充：位移段 K 线与 FVG
- 入场模型（IFVG/CISD）与实体收盘确认（evidence_level=unverifiable）：需补充：入场周期 K 线收盘与 IFVG/CISD 确认位
- SMT（ES/NQ 相对强弱）（evidence_level=unverifiable）：需补充：ES/NQ 同步对比
- HTF PDA / 前方反向 PDA（evidence_level=unverifiable）：需补充：HTF PDA 标注与反向 PDA
- 盘前情景与计划执行（evidence_level=unverifiable）：需补充：盘前情景与计划记录
- 真实成交滑点与对账单级费用（evidence_level=unverifiable）：需补充：对账单与行情数据
- 每日复盘五步框架（流动性地图 → 开盘操纵 → 反转与进场模型 → 假想交易管理 → 结果与 Delivery 评分）是否完成（evidence_level=unverifiable）：需补充：当日 9:30 图、BSL/SSL 与 HTF FVG 标注、操纵与模型记录、假想交易进场/止损/保本位、Delivery 评分
- 复盘是否基于价格实际反应，而不是给价格写剧本（evidence_level=unverifiable）：需补充：复盘记录是否基于价格实际反应而非主观剧本
- 复盘文本是否写全《课本》§10.2 合格复盘最低要求（见 review_questions Q4–Q8）（evidence_level=unverifiable）：需补充：复盘文本含大周期偏见、小周期应用、入场理由、止损理由、情绪、改进项
- trade SYN-0001：是否系统内交易、是否按规则执行、过程与结果是否分开评价（evidence_level=unverifiable）：需补充：交易日志、违规/偏离记录、规则内亏损样本
- trade SYN-0002：是否系统内交易、是否按规则执行、过程与结果是否分开评价（evidence_level=unverifiable）：需补充：交易日志、违规/偏离记录、规则内亏损样本
- trade SYN-0003：是否系统内交易、是否按规则执行、过程与结果是否分开评价（evidence_level=unverifiable）：需补充：交易日志、违规/偏离记录、规则内亏损样本
- trade SYN-0004：是否系统内交易、是否按规则执行、过程与结果是否分开评价（evidence_level=unverifiable）：需补充：交易日志、违规/偏离记录、规则内亏损样本
- trade SYN-0005：是否系统内交易、是否按规则执行、过程与结果是否分开评价（evidence_level=unverifiable）：需补充：交易日志、违规/偏离记录、规则内亏损样本
- trade SYN-0006：是否系统内交易、是否按规则执行、过程与结果是否分开评价（evidence_level=unverifiable）：需补充：交易日志、违规/偏离记录、规则内亏损样本

## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）

- Q1（§10.1；source_rule_ids=REVIEW-2；status=to_confirm；evidence_level=unverifiable）：上周的高周期前提是什么？价格最终走了哪条路径？
  - 需补充：需用户补充周复盘记录：上周 HTF 前提与价格实际路径。
  - 引用：XS-BOOK-10｜§10.1 L15-L15｜上周的高周期前提是什么？
- Q2（§10.1；source_rule_ids=REVIEW-2；status=to_confirm；evidence_level=unverifiable）：哪些交易是系统内？哪些交易是系统外？系统外为何发生？
  - 需补充：需用户补充周复盘记录：系统内/系统外交易清单与系统外原因。
  - 引用：XS-BOOK-10｜§10.1 L16-L16｜哪些交易是系统内？哪些是系统外？
- Q3（§10.1；source_rule_ids=REVIEW-2；status=to_confirm；evidence_level=unverifiable）：下周的三种情景是什么？先扫上 / 先扫下各自怎么做？
  - 需补充：需用户补充下周三种情景计划与先扫上/先扫下的应对。
  - 引用：XS-BOOK-10｜§10.1 L17-L17｜下周的三种情景是什么？
- Q4（§10.2；source_rule_ids=REVIEW-4；status=to_confirm；evidence_level=unverifiable）：大周期分析：偏见是怎么建立的？
  - 需补充：需用户补充复盘文本：大周期偏见如何建立。
  - 引用：XS-V14｜[00:46:31] @char:23–46｜你需要包含进去自己的大周期的分析如何建立的偏见
  - 引用：XS-BOOK-10｜§10.2 L63-L63｜大周期分析：偏见是怎么建立的？
- Q5（§10.2；source_rule_ids=REVIEW-4；status=to_confirm；evidence_level=unverifiable）：你是如何把大周期偏见运用到小周期里面去的？
  - 需补充：需用户补充复盘文本：大周期偏见如何应用到小周期。
  - 引用：XS-V14｜[00:46:31] @char:59–75｜你是如何把它运用到小周期里面去的
- Q6（§10.2；source_rule_ids=REVIEW-4；status=to_confirm；evidence_level=unverifiable）：为什么在这个位置入场？
  - 需补充：需用户补充复盘文本：为何在此位置入场。
  - 引用：XS-BOOK-10｜§10.2 L65-L65｜为什么在这个位置入场？
- Q7（§10.2；source_rule_ids=REVIEW-4；status=to_confirm；evidence_level=unverifiable）：止损理由是什么？问题出在哪里？
  - 需补充：需用户补充复盘文本：止损理由与问题出在哪里。
  - 引用：XS-V14｜[00:46:31] @char:7–23｜你都不可能只是只是写着一两句话的
  - 引用：XS-V14｜[00:46:58] @char:90–102｜赚钱的单子不代表你做的好
- Q8（§10.2；source_rule_ids=REVIEW-4；status=to_confirm；evidence_level=unverifiable）：持仓过程中的情绪与管理如何？有没有可以改进的地方？
  - 需补充：需用户补充复盘文本：持仓过程中的情绪、管理与改进项。
  - 引用：XS-V14｜[00:46:58] @char:49–59｜有没有可以改进的地方
  - 引用：XS-V14｜[00:46:58] @char:36–47｜然后记录一下自己的情绪

## 无法验证项

- HTF 方向与偏见（4H/1H 同向）：交割单未记录该信息，且未读取行情，无法验证。（需补：4H 与 1H 图表/盘前 HTF 偏见记录）
- DOL（流动性目标）位置与距离：交割单未记录该信息，且未读取行情，无法验证。（需补：外部 DOL 标注与现价距离/剩余空间）
- 流动性清扫：交割单未记录该信息，且未读取行情，无法验证。（需补：被清扫的流动性位置与清扫 K 线）
- 位移（displacement）：交割单未记录该信息，且未读取行情，无法验证。（需补：位移段 K 线与 FVG）
- 入场模型（IFVG/CISD）与实体收盘确认：交割单未记录该信息，且未读取行情，无法验证。（需补：入场周期 K 线收盘与 IFVG/CISD 确认位）
- SMT（ES/NQ 相对强弱）：交割单未记录该信息，且未读取行情，无法验证。（需补：ES/NQ 同步对比）
- HTF PDA / 前方反向 PDA：交割单未记录该信息，且未读取行情，无法验证。（需补：HTF PDA 标注与反向 PDA）
- 盘前情景与计划执行：交割单未记录该信息，且未读取行情，无法验证。（需补：盘前情景与计划记录）
- 真实成交滑点与对账单级费用：交割单未记录该信息，且未读取行情，无法验证。（需补：对账单与行情数据）

## 下次检查表

- [ ] 补齐证据：HTF 方向与偏见（4H/1H 同向）（需：4H 与 1H 图表/盘前 HTF 偏见记录）
- [ ] 补齐证据：DOL（流动性目标）位置与距离（需：外部 DOL 标注与现价距离/剩余空间）
- [ ] 补齐证据：流动性清扫（需：被清扫的流动性位置与清扫 K 线）
- [ ] 补齐证据：位移（displacement）（需：位移段 K 线与 FVG）
- [ ] 补齐证据：入场模型（IFVG/CISD）与实体收盘确认（需：入场周期 K 线收盘与 IFVG/CISD 确认位）
- [ ] 补齐证据：SMT（ES/NQ 相对强弱）（需：ES/NQ 同步对比）
- [ ] 补齐证据：HTF PDA / 前方反向 PDA（需：HTF PDA 标注与反向 PDA）
- [ ] 补齐证据：盘前情景与计划执行（需：盘前情景与计划记录）
- [ ] 补齐证据：真实成交滑点与对账单级费用（需：对账单与行情数据）
- [ ] Q1：上周的高周期前提是什么？价格最终走了哪条路径？
- [ ] Q2：哪些交易是系统内？哪些交易是系统外？系统外为何发生？
- [ ] Q3：下周的三种情景是什么？先扫上 / 先扫下各自怎么做？
- [ ] Q4：大周期分析：偏见是怎么建立的？
- [ ] Q5：你是如何把大周期偏见运用到小周期里面去的？
- [ ] Q6：为什么在这个位置入场？
- [ ] Q7：止损理由是什么？问题出在哪里？
- [ ] Q8：持仓过程中的情绪与管理如何？有没有可以改进的地方？

## OHLCV（v0.2 接口）

- supported=false；version=v0.2；no_lookahead_required=true
- 接口：OHLCVAdapter.get_bars(symbol, start, end, *, as_of)；最小防未来函数函数：visible_bars(bars, as_of)（仅保留 timestamp <= as_of 的 bars）。
- v0 记录层复盘未启用 OHLCV 行情层（L2）：传入 ohlcv 会以 l2_not_supported 确定性拒绝；v0.2 开放行情层后必须只使用 timestamp <= as_of 的 bars（防未来函数）。

## 免责声明

本报告仅供学习研究，不构成投资建议；不承诺收益，不提供具体买卖指令；报告基于合成或用户提交的交割单记录与规则库生成，不代表未来结果。

本报告仅供学习研究，不构成投资建议。
