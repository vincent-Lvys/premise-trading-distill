# 进场分析报告（entry-review）

- 信息级别：L0
- 行情数据：未读取行情数据：本报告不对入场质量做行情级判断，HTF/DOL/清扫/位移/IFVG/CISD 等行情级证据均无法验证。
- 建议档位：无法判定
- 档位说明：A+/A-/B 分档属于主观评估，需要人工判断；本报告未读取行情，关键条件缺少行情级证据（L1 上下文亦仅为用户自报、未验证），不得以盈亏或 R 倍数倒推档位。
- 说明：本报告信息级别为 L0：仅基于交割单记录层字段生成，未读取行情数据，所有行情级规则均无法验证。
- 免责声明：本报告仅供学习研究，不构成投资建议；不承诺收益，不提供具体买卖指令。报告基于合成或用户提交的交割单记录与规则库生成，不代表未来结果。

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

## 摘要

trades=6 findings=38 pass=0 fail=0 unknown=32 na=6 grade=无法判定

## 交易摘要

| trade_id | symbol | side | entry_time | exit_time | entry_price | exit_price | quantity | stop_price | fees | pnl_usd | r_multiple | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SYN-0001 | NQZ30 | LONG | 2030-01-15T14:30:00Z | 2030-01-15T14:48:00Z | 21500.2500 | 21520.2500 | 1 | 21490.2500 | 0.00 | 400.00 | 2.0000 | — |
| SYN-0002 | NQZ30 | SHORT | 2030-01-16T15:10:00Z | 2030-01-16T15:42:00Z | 21540.0000 | 21550.0000 | 1 | 21550.0000 | 0.00 | -200.00 | -1.0000 | — |
| SYN-0003 | ESZ30 | LONG | 2030-02-03T14:45:00Z | 2030-02-03T15:20:00Z | 5420.5000 | 5432.5000 | 2 | 5416.5000 | 0.00 | 1200.00 | 3.0000 | — |
| SYN-0004 | ESZ30 | SHORT | 2030-02-04T15:00:00Z | 2030-02-04T15:25:00Z | 5432.0000 | 5432.0000 | 1 | 5437.0000 | 0.00 | 0.00 | 0.0000 | — |
| SYN-0005 | NQZ30 | LONG | 2030-02-11T14:35:00Z | 2030-02-11T15:05:00Z | 21800.0000 | 21815.0000 | 1 | — | 0.00 | 300.00 | — | — |
| SYN-0006 | MNQZ30 | LONG | 2030-02-18T14:40:00Z | 2030-02-18T15:12:00Z | 22000.0000 | 22025.0000 | 1 | 21990.0000 | 0.00 | 50.00 | 2.5000 | — |

注：交易 SYN-0005 缺少初始止损（stop_price 渲染为 —）或风险距离无效，r_multiple 渲染为 —，不得反推。

## 规则三态核对表

| rule_id | status | evidence_level | evidence | 引用 |
|---|---|---|---|---|
| AF-1 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「HTF 方向与偏见（4H/1H 同向）」；需补充：4H 与 1H 图表各一张（标注方向与 HTF PDA）；盘前 HTF 偏见记录。 | 2 条 |
| AF-2 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「DOL 目标与剩余空间」；需补充：目标 DOL（外部流动性）标注与现价距离；TP1/TP2 或 R 空间测算。 | 2 条 |
| AF-3 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「入场前流动性清扫」；需补充：被清扫的流动性位置（前高/前低、时段高低点）与清扫 K 线。 | 2 条 |
| AF-4 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「清扫后强位移」；需补充：位移段 K 线截图；清扫后形成的 FVG 标注。 | 2 条 |
| AF-5 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「入场模型（IFVG/CISD）与实体收盘确认」；需补充：1m/5m 入场周期 K 线收盘截图；IFVG/CISD 确认位与收盘时间。 | 2 条 |
| AF-6 | na | not_applicable | 规则库标记 status=conflict，decision_eligible=false，不用于判定，也不适用于本次进场分析。 | 2 条 |
| AF-7 | unknown | needs_human_judgment | 主观规则，需人工判断「入场前价格行为流畅度」；引擎不自动判 pass 或 fail。 | 2 条 |
| LQ-1 | unknown | needs_human_judgment | 主观规则，需人工判断「CISD 前 K 线序列与位移质量」；引擎不自动判 pass 或 fail。 | 2 条 |
| LQ-2 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「FVG 内停留与回补」；需补充：FVG 内停留时长与回补比例；收盘是否越过 CE。 | 2 条 |
| LQ-3 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「入场前清扫/操纵腿」；需补充：清扫是否发生的标注；入场前是否存在操纵腿。 | 2 条 |
| LQ-4 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「DOL 剩余空间是否过近或过远」；需补充：目标 DOL 距离与剩余空间；TP1/TP2 层级（内部/外部）。 | 2 条 |
| LQ-5 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「HTF/LTF 方向是否反向」；需补充：4H/1H 方向对照；是否存在 HTF/LTF 反向。 | 2 条 |
| LQ-6 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「新闻/开盘瞬间追单」；需补充：事件时间表与 K 线是否收盘确认；开盘后 15 分钟内下单记录。 | 2 条 |
| LQ-7 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「错过 setup 后追单」；需补充：入场价与计划入场价偏离度；是否属于错过后的追单。 | 2 条 |
| TIER-A+ | unknown | needs_human_judgment | 主观规则，需人工判断「A+ 档位评估」；引擎不自动判 pass 或 fail。 | 2 条 |
| TIER-A- | unknown | needs_human_judgment | 主观规则，需人工判断「A- 档位评估」；引擎不自动判 pass 或 fail。 | 2 条 |
| TIER-B | unknown | needs_human_judgment | 主观规则，需人工判断「B 档及其以下评估」；引擎不自动判 pass 或 fail。 | 2 条 |
| IFVG-1 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「反向收盘形成 IFVG」；需补充：原 FVG 边界、反向收盘 K 线与收盘价。 | 2 条 |
| IFVG-2 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「IFVG 前置条件（清扫/HTF PDA/位移）」；需补充：清扫位置、HTF PDA、位移 K 线实体、是否 V 型。 | 2 条 |
| IFVG-3 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「IFVG 收盘确认与回踩入场」；需补充：IFVG 收盘确认时点与入场价；是否等待回踩。 | 2 条 |
| IFVG-4 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「IFVG 止损与 CE 位置」；需补充：反转前摆动高/低点；止损价；CE 位置与收盘价。 | 2 条 |
| IFVG-5 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「IFVG 目标与 2R 基准」；需补充：目标位（内部/外部流动性）与 2R 基准；是否分批/追踪。 | 2 条 |
| CISD-1 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「CISD 关键 K 线开盘价与收盘实体」；需补充：关键 K 线开盘价、收盘 K 线实体位置。 | 2 条 |
| CISD-2 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「CISD 操纵腿与 HTF PDA」；需补充：操纵腿起点/终点与 HTF PDA；收盘实体位置。 | 2 条 |
| CISD-3 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「CISD 清扫/HTF PDA/LTF SMT 进场点」；需补充：清扫/HTF PDA、LTF SMT、1m/5m CISD 进场点。 | 2 条 |
| CISD-4 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「CISD 与 MSS 的对比确认」；需补充：CISD 与 MSS 的对比标注；额外确认条件。 | 2 条 |
| CISD-5 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「CISD 止损位与失效条件」；需补充：止损位（最近低点/结构位）与失效条件。 | 2 条 |
| RISK-1 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「开单前止损与风险预算/仓位计算」；需补充：账户风险预算、止损距离、每点价值、成本与计算出的合约数。 | 2 条 |
| RISK-2 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「止损是否放在结构失效位」；需补充：结构高低点/OB、止损价与失效逻辑。 | 2 条 |
| RISK-3 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「是否无新结构位移动止损/保本」；需补充：新形成的被保护摆动高/低点、止损调整记录。 | 2 条 |
| RISK-4 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「当日波幅与距 DOL 剩余空间/时间」；需补充：当日已走波幅、距 DOL 剩余空间、当前时间。 | 2 条 |
| RISK-5 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「TP1/TP2 与 2R 基准、保本触发位」；需补充：TP1/TP2、2R 基准、保本触发位、是否分批。 | 2 条 |
| RISK-6 | unknown | unverifiable | 记录层（L0）仅含交割单字段，未读取行情，无法验证「波动/止损点数与仓位调整记录」；需补充：波动/止损点数、仓位调整记录、失效后的处理。 | 2 条 |
| REVIEW-1 | na | not_applicable | 复盘流程规则，不适用于单笔进场分析（「当日盘前/盘中复盘流程」需完整复盘记录）。 | 2 条 |
| REVIEW-2 | na | not_applicable | 规则库标记 status=unverified，decision_eligible=false，不用于判定，也不适用于本次进场分析。 | 2 条 |
| REVIEW-3 | na | not_applicable | 复盘流程规则，不适用于单笔进场分析（「复盘是否基于价格实际反应」需完整复盘记录）。 | 2 条 |
| REVIEW-4 | na | not_applicable | 复盘流程规则，不适用于单笔进场分析（「复盘文本要素」需完整复盘记录）。 | 2 条 |
| REVIEW-5 | na | not_applicable | 复盘流程规则，不适用于单笔进场分析（「交易日志与违规记录」需完整复盘记录）。 | 2 条 |

## 需补充证据

- AF-1（unverifiable）：需补充：4H 与 1H 图表各一张（标注方向与 HTF PDA）；盘前 HTF 偏见记录
- AF-2（unverifiable）：需补充：目标 DOL（外部流动性）标注与现价距离；TP1/TP2 或 R 空间测算
- AF-3（unverifiable）：需补充：被清扫的流动性位置（前高/前低、时段高低点）与清扫 K 线
- AF-4（unverifiable）：需补充：位移段 K 线截图；清扫后形成的 FVG 标注
- AF-5（unverifiable）：需补充：1m/5m 入场周期 K 线收盘截图；IFVG/CISD 确认位与收盘时间
- AF-7（needs_human_judgment）：需人工判断并补充：入场前一段价格行为（K 线节奏、回踩深度）截图；流畅度需人工判断
- LQ-1（needs_human_judgment）：需人工判断并补充：CISD 前的 K 线序列与位移质量；需人工判断是否磨蹭
- LQ-2（unverifiable）：需补充：FVG 内停留时长与回补比例；收盘是否越过 CE
- LQ-3（unverifiable）：需补充：清扫是否发生的标注；入场前是否存在操纵腿
- LQ-4（unverifiable）：需补充：目标 DOL 距离与剩余空间；TP1/TP2 层级（内部/外部）
- LQ-5（unverifiable）：需补充：4H/1H 方向对照；是否存在 HTF/LTF 反向
- LQ-6（unverifiable）：需补充：事件时间表与 K 线是否收盘确认；开盘后 15 分钟内下单记录
- LQ-7（unverifiable）：需补充：入场价与计划入场价偏离度；是否属于错过后的追单
- TIER-A+（needs_human_judgment）：需人工判断并补充：AF 条件核对结果；目标层级（外部 DOL）；仓位计划
- TIER-A-（needs_human_judgment）：需人工判断并补充：4H/1H 对齐度；仓位调整记录；目标为内部流动性的依据
- TIER-B（needs_human_judgment）：需人工判断并补充：条件核对结果低于 A- 的记录；是否放弃交易
- IFVG-1（unverifiable）：需补充：原 FVG 边界、反向收盘 K 线与收盘价
- IFVG-2（unverifiable）：需补充：清扫位置、HTF PDA、位移 K 线实体、是否 V 型
- IFVG-3（unverifiable）：需补充：IFVG 收盘确认时点与入场价；是否等待回踩
- IFVG-4（unverifiable）：需补充：反转前摆动高/低点；止损价；CE 位置与收盘价
- IFVG-5（unverifiable）：需补充：目标位（内部/外部流动性）与 2R 基准；是否分批/追踪
- CISD-1（unverifiable）：需补充：关键 K 线开盘价、收盘 K 线实体位置
- CISD-2（unverifiable）：需补充：操纵腿起点/终点与 HTF PDA；收盘实体位置
- CISD-3（unverifiable）：需补充：清扫/HTF PDA、LTF SMT、1m/5m CISD 进场点
- CISD-4（unverifiable）：需补充：CISD 与 MSS 的对比标注；额外确认条件
- CISD-5（unverifiable）：需补充：止损位（最近低点/结构位）与失效条件
- RISK-1（unverifiable）：需补充：账户风险预算、止损距离、每点价值、成本与计算出的合约数
- RISK-2（unverifiable）：需补充：结构高低点/OB、止损价与失效逻辑
- RISK-3（unverifiable）：需补充：新形成的被保护摆动高/低点、止损调整记录
- RISK-4（unverifiable）：需补充：当日已走波幅、距 DOL 剩余空间、当前时间
- RISK-5（unverifiable）：需补充：TP1/TP2、2R 基准、保本触发位、是否分批
- RISK-6（unverifiable）：需补充：波动/止损点数、仓位调整记录、失效后的处理

## 下次检查表

- [ ] AF-1：4H 与 1H 图表各一张（标注方向与 HTF PDA）；盘前 HTF 偏见记录
- [ ] AF-2：目标 DOL（外部流动性）标注与现价距离；TP1/TP2 或 R 空间测算
- [ ] AF-3：被清扫的流动性位置（前高/前低、时段高低点）与清扫 K 线
- [ ] AF-4：位移段 K 线截图；清扫后形成的 FVG 标注
- [ ] AF-5：1m/5m 入场周期 K 线收盘截图；IFVG/CISD 确认位与收盘时间
- [ ] AF-7：入场前一段价格行为（K 线节奏、回踩深度）截图；流畅度需人工判断
- [ ] LQ-1：CISD 前的 K 线序列与位移质量；需人工判断是否磨蹭
- [ ] LQ-2：FVG 内停留时长与回补比例；收盘是否越过 CE
- [ ] LQ-3：清扫是否发生的标注；入场前是否存在操纵腿
- [ ] LQ-4：目标 DOL 距离与剩余空间；TP1/TP2 层级（内部/外部）
- [ ] LQ-5：4H/1H 方向对照；是否存在 HTF/LTF 反向
- [ ] LQ-6：事件时间表与 K 线是否收盘确认；开盘后 15 分钟内下单记录
- [ ] LQ-7：入场价与计划入场价偏离度；是否属于错过后的追单
- [ ] TIER-A+：AF 条件核对结果；目标层级（外部 DOL）；仓位计划
- [ ] TIER-A-：4H/1H 对齐度；仓位调整记录；目标为内部流动性的依据
- [ ] TIER-B：条件核对结果低于 A- 的记录；是否放弃交易
- [ ] IFVG-1：原 FVG 边界、反向收盘 K 线与收盘价
- [ ] IFVG-2：清扫位置、HTF PDA、位移 K 线实体、是否 V 型
- [ ] IFVG-3：IFVG 收盘确认时点与入场价；是否等待回踩
- [ ] IFVG-4：反转前摆动高/低点；止损价；CE 位置与收盘价
- [ ] IFVG-5：目标位（内部/外部流动性）与 2R 基准；是否分批/追踪
- [ ] CISD-1：关键 K 线开盘价、收盘 K 线实体位置
- [ ] CISD-2：操纵腿起点/终点与 HTF PDA；收盘实体位置
- [ ] CISD-3：清扫/HTF PDA、LTF SMT、1m/5m CISD 进场点
- [ ] CISD-4：CISD 与 MSS 的对比标注；额外确认条件
- [ ] CISD-5：止损位（最近低点/结构位）与失效条件
- [ ] RISK-1：账户风险预算、止损距离、每点价值、成本与计算出的合约数
- [ ] RISK-2：结构高低点/OB、止损价与失效逻辑
- [ ] RISK-3：新形成的被保护摆动高/低点、止损调整记录
- [ ] RISK-4：当日已走波幅、距 DOL 剩余空间、当前时间
- [ ] RISK-5：TP1/TP2、2R 基准、保本触发位、是否分批
- [ ] RISK-6：波动/止损点数、仓位调整记录、失效后的处理

## 用户上下文（L1）

未提供用户上下文（L0）。

## 免责声明

本报告仅供学习研究，不构成投资建议；不承诺收益，不提供具体买卖指令。报告基于合成或用户提交的交割单记录与规则库生成，不代表未来结果。

本报告仅供学习研究，不构成投资建议。
