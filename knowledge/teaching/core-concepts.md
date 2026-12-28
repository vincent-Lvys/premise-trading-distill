---
card_id: TEACH-CORE-CONCEPTS
title: 小新神 Premise Trading 核心概念（术语表）
intent: teach_core_concept
coverage: covered
keywords: FVG, 公允价值缺口, IFVG, 反向公允价值缺口, CISD, 交割状态改变, DOL, 流动性目标, HTF PDA, PDA, 高周期价格交割阵列, Kill Zone, Killzone, SSMT, SMT, 聪明钱技术, Micro, Micro time, Macro Time, Macro, OB, 订单块, NQ, ES, MSS, 市场结构转变, Liquidity Sweep, sweep, 流动性清扫, Displacement, 位移, CE, Consequent Encroachment, R 倍数, 风险单位, BE, 保本, Premise, TP1, TP2, Take Profit, HTF / LTF, HTF/LTF, HTF, LTF, 时间框架
disclaimer: 本卡仅供学习研究，不构成投资建议。
---

## 概念

本卡只按 knowledge/terminology.md 术语表整理小新神 Premise Trading 的 22 个术语定义与既有引用，不混入其他体系，不补充实盘参数。

## 要点

- [转述] 公允价值缺口（Fair Value Gap）：三根 K 线之间未成交的价格空档，代表速度与失衡；它是一段区间而不是一条线，位移之后常留下 FVG。
- [转述] 反向公允价值缺口（Inverse Fair Value Gap）：FVG 被一根 K 线以实体反向收盘穿过后角色互换（阻力变支撑、支撑变阻力）；只认收盘，不认插针。
- [转述] 交割状态改变（Change in State of Delivery）：价格以实体收盘收在最近一段操纵腿（连续同向收盘的第一根）开盘价的上方或下方，交割状态由空转多或多转空；只认收盘，不认影线。
- [转述] 流动性目标（Draw on Liquidity）：价格最可能去扫的流动性位置，是盘前判断方向与目标的上游。
- [转述] 高周期价格交割阵列（Higher Time Frame PD Array）：4H/1H 的 FVG、OB 等价格可能发生反应的大周期关键区域。
- [转述] ICT 术语中的高波动时间窗（如纽约开盘）；小新神自述没有在用 ICT Kill Zone，改用自写的 Micro（书面称 Macro Time）。
- [转述] 小新神对「SMT 之上再出现一次小 SMT」的叫法；他自述 SSMT 与 SMT 本质上没有区别，只是标成 1 和 2，不是独立入场信号。
- [转述] 聪明钱技术（Smart Money Technique）：NQ/ES 等高相关品种在同一位置的不同步（一个创新高/低、另一个没跟），是加分确认而非入场门票。
- [转述] 小新神口语称 Micro，与书面 Macro Time 同义：他自写的分时段指标/时间窗标记（替代 ICT Kill Zone），用于在图上标出每一段 Micro 时间。
- [转述] 小新神书面用语，与口语 Micro 同义：关键 macro 时间窗口的自动标记，是他自写指标中的一项。
- [转述] 订单块（Order Block）；小新神明确弱化 OB，认为同一段行情可以画出不同的 OB、边界不如 FVG 客观，只作可选背景，不作独立入场信号。
- [转述] 纳斯达克 100 E-mini 期货（NQ，微型合约 MNQ）；《课本》附录口径每点 20 / 2 美元（NQ 迷你 20 美元、MNQ 微型 2 美元）。
- [转述] 标普 500 E-mini 期货（ES，微型合约 MES）；《课本》附录口径每点 50 / 5 美元（ES 迷你 50 美元、MES 微型 5 美元）。
- [转述] 市场结构转变（Market Structure Shift）：摆动高低点被实体突破。
- [转述] 流动性清扫：价格短暂刺破前高/前低拿掉止损后反向，不是真突破。
- [转述] 位移：清扫后快速、有力度、同向的 K 线，常留下 FVG。
- [转述] 中点（Consequent Encroachment）：FVG 的 50% 中点，可作目标位。
- [转述] 风险单位（Risk Unit）：以初始止损为单位计算盈亏。
- [转述] 保本（Break Even）：把止损移到入场价。
- [转述] 前提：开盘前对价格位置、方向、目标的情景假设。
- [转述] 第一/第二目标（Take Profit 1 / 2）：TP1 看内部流动性，TP2 看外部 DOL。
- [转述] 高时间框架 / 低时间框架：大周期定方向，小周期找入场。

## 要点数据

```json
{
  "citations": [
    {
      "id": "Q1",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "三根 K 线之间未成交的价格空档，代表速度"
    },
    {
      "id": "Q2",
      "source_id": "XS-NOTION-13",
      "file": "13 - 交易模型——IFVG入场模型.md",
      "locator": "§什么是 FVG（先把地基打好） L21-L34",
      "quote": "FVG 是一段「区间」，不是一条线。"
    },
    {
      "id": "Q3",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "FVG 被实体反向突破后形成的反向结构"
    },
    {
      "id": "Q4",
      "source_id": "XS-NOTION-13",
      "file": "13 - 交易模型——IFVG入场模型.md",
      "locator": "§什么是 IFVG（核心） L35-L51",
      "quote": "FVG 被反向收盘穿过之后，角色发生互换"
    },
    {
      "id": "Q5",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "连续同向收盘被反向突破，趋势状态改变"
    },
    {
      "id": "Q6",
      "source_id": "XS-NOTION-14",
      "file": "14 - 交易模型——CISD入场模型.md",
      "locator": "§交易模型——CISD入场模型 L8-L20",
      "quote": "CISD 指的是价格原本的运行状态发生了转变，也就是由空转多，或者由多转空"
    },
    {
      "id": "Q7",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "价格最可能去扫的流动性位置"
    },
    {
      "id": "Q8",
      "source_id": "XS-NOTION-13",
      "file": "13 - 交易模型——IFVG入场模型.md",
      "locator": "§最后：「唯一」是有前提的 L91-L113",
      "quote": "哪里才是它真正要去拿的流动性(DOL)?"
    },
    {
      "id": "Q9",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "4H/1H 的 FVG、OB 等关键区域"
    },
    {
      "id": "Q10",
      "source_id": "XS-NOTION-14",
      "file": "14 - 交易模型——CISD入场模型.md",
      "locator": "§交易模型——CISD入场模型 L8-L20",
      "quote": "价格可能发生反应的大周期关键区域，比如1H FVG之类的 缩写就是PDA"
    },
    {
      "id": "Q11",
      "source_id": "XS-NOTION-13",
      "file": "13 - 交易模型——IFVG入场模型.md",
      "locator": "§最后：「唯一」是有前提的 L91-L113",
      "quote": "在纽约开盘、Killzone 这种有波动的时间窗做"
    },
    {
      "id": "Q12",
      "source_id": "XS-L07",
      "file": "L07.md",
      "locator": "[00:41:32–00:42:28] @char:83–97",
      "quote": "我没有在用Kill Zone"
    },
    {
      "id": "Q13",
      "source_id": "XS-L16",
      "file": "L16.md",
      "locator": "[01:30:23–01:31:38] @char:0–34",
      "quote": "SSMT和SMT本质上在我这边没有任何区别只是我也可以把它标成1和2"
    },
    {
      "id": "Q14",
      "source_id": "XS-L16",
      "file": "L16.md",
      "locator": "[01:26:34–01:27:05] @char:79–126",
      "quote": "我不知道具体的那个SSMT是什么但是我我教他那个SSMT是就是SMT之上的再出现的一次小SMT"
    },
    {
      "id": "Q15",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "NQ/ES 在同一位置的不同步"
    },
    {
      "id": "Q16",
      "source_id": "XS-NOTION-15",
      "file": "15 - 开单之前的确认list，帮你减少臭单.md",
      "locator": "§名词解释（老手可跳） L15-L31",
      "quote": "两个高相关的标的(NQ 和 ES),一个创了新高/低,另一个没跟。说明这一下可能是假的。"
    },
    {
      "id": "Q17",
      "source_id": "XS-L07",
      "file": "L07.md",
      "locator": "[00:41:32–00:42:28] @char:98–120",
      "quote": "我用的是Micro用的Micro是我自己写的"
    },
    {
      "id": "Q18",
      "source_id": "XS-L01",
      "file": "L01.md",
      "locator": "[01:43:06–01:43:37] @char:0–38",
      "quote": "Micro time就是我知道大家有些人他比较喜欢做那种Micro time"
    },
    {
      "id": "Q19",
      "source_id": "XS-Discord",
      "file": "discord_xinshen_dedup.jsonl",
      "locator": "@1514489293710819419 @char:348–376",
      "quote": "Macro Time — 关键 macro 窗口自动标记"
    },
    {
      "id": "Q20",
      "source_id": "XS-NOTION-18",
      "file": "18 - Prop Firm｜新手篇：从买号到第一笔出金.md",
      "locator": "§第 0 关：先看自己是不是到了买号的时候 L27-L39",
      "quote": "只在自己选定的银弹或 Macro 时间窗口找机会"
    },
    {
      "id": "Q21",
      "source_id": "XS-BOOK-04",
      "file": "04_第四章_PD_Array.md",
      "locator": "§4.5 为什么不用 OB L75-L84",
      "quote": "你可以在图上看到 OB，但不要把它当作独立入场信号"
    },
    {
      "id": "Q22",
      "source_id": "XS-BOOK-04",
      "file": "04_第四章_PD_Array.md",
      "locator": "§4.5 为什么不用 OB L75-L84",
      "quote": "小新神明确弱化 OB（订单块）"
    },
    {
      "id": "Q23",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "每点 20 / 2 美元"
    },
    {
      "id": "Q24",
      "source_id": "XS-BOOK-06",
      "file": "06_第六章_风险管理与持仓管理.md",
      "locator": "§6.3 仓位：高波动降仓 L52-L74",
      "quote": "NQ 迷你"
    },
    {
      "id": "Q25",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "每点 50 / 5 美元"
    },
    {
      "id": "Q26",
      "source_id": "XS-BOOK-06",
      "file": "06_第六章_风险管理与持仓管理.md",
      "locator": "§6.3 仓位：高波动降仓 L52-L74",
      "quote": "ES 迷你"
    },
    {
      "id": "Q27",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "摆动高低点被实体突破"
    },
    {
      "id": "Q28",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "突破前高/前低拿掉止损后反向"
    },
    {
      "id": "Q29",
      "source_id": "XS-NOTION-15",
      "file": "15 - 开单之前的确认list，帮你减少臭单.md",
      "locator": "§名词解释（老手可跳） L15-L31",
      "quote": "价格短暂刺破一个高点或低点,把那里的止损吃掉,然后掉头。"
    },
    {
      "id": "Q30",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "清扫后快速、有力度、同向的 K 线，常留下 FVG"
    },
    {
      "id": "Q31",
      "source_id": "XS-NOTION-15",
      "file": "15 - 开单之前的确认list，帮你减少臭单.md",
      "locator": "§名词解释（老手可跳） L15-L31",
      "quote": "一根或几根又大又急的K线朝一个方向猛冲。代表有真动能,不是磨蹭。"
    },
    {
      "id": "Q32",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "FVG 的 50% 中点，可作目标位"
    },
    {
      "id": "Q33",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "以初始止损为单位计算盈亏"
    },
    {
      "id": "Q34",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "把止损移到入场价"
    },
    {
      "id": "Q35",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "开盘前对价格位置、方向、目标的情景假设"
    },
    {
      "id": "Q36",
      "source_id": "XS-BOOK-12",
      "file": "12_附录.md",
      "locator": "§A 术语表 L3-L35",
      "quote": "内部流动性与外部 DOL"
    },
    {
      "id": "Q37",
      "source_id": "XS-NOTION-15",
      "file": "15 - 开单之前的确认list，帮你减少臭单.md",
      "locator": "§名词解释（老手可跳） L15-L31",
      "quote": "高时间框架 / 低时间框架。大周期定方向,小周期找入场。"
    }
  ],
  "claims": [
    {
      "claim_id": "C1",
      "text": "公允价值缺口（Fair Value Gap）：三根 K 线之间未成交的价格空档，代表速度与失衡；它是一段区间而不是一条线，位移之后常留下 FVG。",
      "layer": "转述",
      "citation_ids": [
        "Q1",
        "Q2"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C2",
      "text": "反向公允价值缺口（Inverse Fair Value Gap）：FVG 被一根 K 线以实体反向收盘穿过后角色互换（阻力变支撑、支撑变阻力）；只认收盘，不认插针。",
      "layer": "转述",
      "citation_ids": [
        "Q3",
        "Q4"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C3",
      "text": "交割状态改变（Change in State of Delivery）：价格以实体收盘收在最近一段操纵腿（连续同向收盘的第一根）开盘价的上方或下方，交割状态由空转多或多转空；只认收盘，不认影线。",
      "layer": "转述",
      "citation_ids": [
        "Q5",
        "Q6"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C4",
      "text": "流动性目标（Draw on Liquidity）：价格最可能去扫的流动性位置，是盘前判断方向与目标的上游。",
      "layer": "转述",
      "citation_ids": [
        "Q7",
        "Q8"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C5",
      "text": "高周期价格交割阵列（Higher Time Frame PD Array）：4H/1H 的 FVG、OB 等价格可能发生反应的大周期关键区域。",
      "layer": "转述",
      "citation_ids": [
        "Q9",
        "Q10"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C6",
      "text": "ICT 术语中的高波动时间窗（如纽约开盘）；小新神自述没有在用 ICT Kill Zone，改用自写的 Micro（书面称 Macro Time）。",
      "layer": "转述",
      "citation_ids": [
        "Q11",
        "Q12"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C7",
      "text": "小新神对「SMT 之上再出现一次小 SMT」的叫法；他自述 SSMT 与 SMT 本质上没有区别，只是标成 1 和 2，不是独立入场信号。",
      "layer": "转述",
      "citation_ids": [
        "Q13",
        "Q14"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C8",
      "text": "聪明钱技术（Smart Money Technique）：NQ/ES 等高相关品种在同一位置的不同步（一个创新高/低、另一个没跟），是加分确认而非入场门票。",
      "layer": "转述",
      "citation_ids": [
        "Q15",
        "Q16"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C9",
      "text": "小新神口语称 Micro，与书面 Macro Time 同义：他自写的分时段指标/时间窗标记（替代 ICT Kill Zone），用于在图上标出每一段 Micro 时间。",
      "layer": "转述",
      "citation_ids": [
        "Q17",
        "Q18"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C10",
      "text": "小新神书面用语，与口语 Micro 同义：关键 macro 时间窗口的自动标记，是他自写指标中的一项。",
      "layer": "转述",
      "citation_ids": [
        "Q19",
        "Q20"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C11",
      "text": "订单块（Order Block）；小新神明确弱化 OB，认为同一段行情可以画出不同的 OB、边界不如 FVG 客观，只作可选背景，不作独立入场信号。",
      "layer": "转述",
      "citation_ids": [
        "Q21",
        "Q22"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C12",
      "text": "纳斯达克 100 E-mini 期货（NQ，微型合约 MNQ）；《课本》附录口径每点 20 / 2 美元（NQ 迷你 20 美元、MNQ 微型 2 美元）。",
      "layer": "转述",
      "citation_ids": [
        "Q23",
        "Q24"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C13",
      "text": "标普 500 E-mini 期货（ES，微型合约 MES）；《课本》附录口径每点 50 / 5 美元（ES 迷你 50 美元、MES 微型 5 美元）。",
      "layer": "转述",
      "citation_ids": [
        "Q25",
        "Q26"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C14",
      "text": "市场结构转变（Market Structure Shift）：摆动高低点被实体突破。",
      "layer": "转述",
      "citation_ids": [
        "Q27"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C15",
      "text": "流动性清扫：价格短暂刺破前高/前低拿掉止损后反向，不是真突破。",
      "layer": "转述",
      "citation_ids": [
        "Q28",
        "Q29"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C16",
      "text": "位移：清扫后快速、有力度、同向的 K 线，常留下 FVG。",
      "layer": "转述",
      "citation_ids": [
        "Q30",
        "Q31"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C17",
      "text": "中点（Consequent Encroachment）：FVG 的 50% 中点，可作目标位。",
      "layer": "转述",
      "citation_ids": [
        "Q32"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C18",
      "text": "风险单位（Risk Unit）：以初始止损为单位计算盈亏。",
      "layer": "转述",
      "citation_ids": [
        "Q33"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C19",
      "text": "保本（Break Even）：把止损移到入场价。",
      "layer": "转述",
      "citation_ids": [
        "Q34"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C20",
      "text": "前提：开盘前对价格位置、方向、目标的情景假设。",
      "layer": "转述",
      "citation_ids": [
        "Q35"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C21",
      "text": "第一/第二目标（Take Profit 1 / 2）：TP1 看内部流动性，TP2 看外部 DOL。",
      "layer": "转述",
      "citation_ids": [
        "Q36"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C22",
      "text": "高时间框架 / 低时间框架：大周期定方向，小周期找入场。",
      "layer": "转述",
      "citation_ids": [
        "Q37"
      ],
      "unsupported": false,
      "external_url": null
    }
  ],
  "topics": [
    {
      "topic": "FVG",
      "keywords": [
        "FVG",
        "公允价值缺口"
      ],
      "claim_ids": [
        "C1"
      ]
    },
    {
      "topic": "IFVG",
      "keywords": [
        "IFVG",
        "反向公允价值缺口"
      ],
      "claim_ids": [
        "C2"
      ]
    },
    {
      "topic": "CISD",
      "keywords": [
        "CISD",
        "交割状态改变"
      ],
      "claim_ids": [
        "C3"
      ]
    },
    {
      "topic": "DOL",
      "keywords": [
        "DOL",
        "流动性目标"
      ],
      "claim_ids": [
        "C4"
      ]
    },
    {
      "topic": "HTF PDA",
      "keywords": [
        "HTF PDA",
        "PDA",
        "高周期价格交割阵列"
      ],
      "claim_ids": [
        "C5"
      ]
    },
    {
      "topic": "Kill Zone",
      "keywords": [
        "Kill Zone",
        "Killzone"
      ],
      "claim_ids": [
        "C6"
      ]
    },
    {
      "topic": "SSMT",
      "keywords": [
        "SSMT"
      ],
      "claim_ids": [
        "C7"
      ]
    },
    {
      "topic": "SMT",
      "keywords": [
        "SMT",
        "聪明钱技术"
      ],
      "claim_ids": [
        "C8"
      ]
    },
    {
      "topic": "Micro",
      "keywords": [
        "Micro",
        "Micro time"
      ],
      "claim_ids": [
        "C9"
      ]
    },
    {
      "topic": "Macro Time",
      "keywords": [
        "Macro Time",
        "Macro"
      ],
      "claim_ids": [
        "C10"
      ]
    },
    {
      "topic": "OB",
      "keywords": [
        "OB",
        "订单块"
      ],
      "claim_ids": [
        "C11"
      ]
    },
    {
      "topic": "NQ",
      "keywords": [
        "NQ"
      ],
      "claim_ids": [
        "C12"
      ]
    },
    {
      "topic": "ES",
      "keywords": [
        "ES"
      ],
      "claim_ids": [
        "C13"
      ]
    },
    {
      "topic": "MSS",
      "keywords": [
        "MSS",
        "市场结构转变"
      ],
      "claim_ids": [
        "C14"
      ]
    },
    {
      "topic": "Liquidity Sweep",
      "keywords": [
        "Liquidity Sweep",
        "sweep",
        "流动性清扫"
      ],
      "claim_ids": [
        "C15"
      ]
    },
    {
      "topic": "Displacement",
      "keywords": [
        "Displacement",
        "位移"
      ],
      "claim_ids": [
        "C16"
      ]
    },
    {
      "topic": "CE",
      "keywords": [
        "CE",
        "Consequent Encroachment"
      ],
      "claim_ids": [
        "C17"
      ]
    },
    {
      "topic": "R",
      "keywords": [
        "R 倍数",
        "风险单位"
      ],
      "claim_ids": [
        "C18"
      ]
    },
    {
      "topic": "BE",
      "keywords": [
        "BE",
        "保本"
      ],
      "claim_ids": [
        "C19"
      ]
    },
    {
      "topic": "Premise",
      "keywords": [
        "Premise"
      ],
      "claim_ids": [
        "C20"
      ]
    },
    {
      "topic": "TP1 / TP2",
      "keywords": [
        "TP1",
        "TP2",
        "Take Profit"
      ],
      "claim_ids": [
        "C21"
      ]
    },
    {
      "topic": "HTF / LTF",
      "keywords": [
        "HTF / LTF",
        "HTF/LTF",
        "HTF",
        "LTF",
        "时间框架"
      ],
      "claim_ids": [
        "C22"
      ]
    }
  ],
  "systems": []
}
```

## 覆盖边界

覆盖：22 个术语的定义与既有引用。不覆盖实盘参数、实时行情、跨体系比较。

## 免责声明

本卡仅供学习研究，不构成投资建议。
