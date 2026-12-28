# 小新神trades / Premise Trading 术语表（v0）

> 本术语表仅用于学习研究，不构成投资建议。术语与定义只取自小新神 Premise Trading 语料（《课本》、Notion 书面文本、修复版文字稿与 Discord 本人发言），不混入其他交易体系。每条术语附四字段引文（`source_id` / `file` / `locator` / `quote`）；`quote` 为源文件做空白与零宽字符归一化后的精确子串，单条不超过 120 字符。

## 使用说明

- 每条术语为 `### <术语>` 小节，含 `- term:`、`- definition:` 与一个 ```json citation 数组。
- `Micro` 与 `Macro Time` 分开列条：口语 `Micro` 与书面 `Macro Time` 同义，指同一类时间窗标记，不混写成别的概念。
- locator 口径遵循 `docs/sources/citation-conventions.md`：课本/Notion 为 `§标题路径 L起-L止`，文字稿为 `[hh:mm:ss–hh:mm:ss] @char:起–止`，Discord 为 `@<message_id> @char:起–止`。
- 术语按「核心概念 → 时间与工具 → 执行与风控」大致排序，不构成打分或加权顺序。

### FVG

- term: FVG
- definition: 公允价值缺口（Fair Value Gap）：三根 K 线之间未成交的价格空档，代表速度与失衡；它是一段区间而不是一条线，位移之后常留下 FVG。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "三根 K 线之间未成交的价格空档，代表速度"
  },
  {
    "source_id": "XS-NOTION-13",
    "file": "13 - 交易模型——IFVG入场模型.md",
    "locator": "§什么是 FVG（先把地基打好） L21-L34",
    "quote": "FVG 是一段「区间」，不是一条线。"
  }
]
```

### IFVG

- term: IFVG
- definition: 反向公允价值缺口（Inverse Fair Value Gap）：FVG 被一根 K 线以实体反向收盘穿过后角色互换（阻力变支撑、支撑变阻力）；只认收盘，不认插针。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "FVG 被实体反向突破后形成的反向结构"
  },
  {
    "source_id": "XS-NOTION-13",
    "file": "13 - 交易模型——IFVG入场模型.md",
    "locator": "§什么是 IFVG（核心） L35-L51",
    "quote": "FVG 被反向收盘穿过之后，角色发生互换"
  }
]
```

### CISD

- term: CISD
- definition: 交割状态改变（Change in State of Delivery）：价格以实体收盘收在最近一段操纵腿（连续同向收盘的第一根）开盘价的上方或下方，交割状态由空转多或多转空；只认收盘，不认影线。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "连续同向收盘被反向突破，趋势状态改变"
  },
  {
    "source_id": "XS-NOTION-14",
    "file": "14 - 交易模型——CISD入场模型.md",
    "locator": "§交易模型——CISD入场模型 L8-L20",
    "quote": "CISD 指的是价格原本的运行状态发生了转变，也就是由空转多，或者由多转空"
  }
]
```

### DOL

- term: DOL
- definition: 流动性目标（Draw on Liquidity）：价格最可能去扫的流动性位置，是盘前判断方向与目标的上游。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "价格最可能去扫的流动性位置"
  },
  {
    "source_id": "XS-NOTION-13",
    "file": "13 - 交易模型——IFVG入场模型.md",
    "locator": "§最后：「唯一」是有前提的 L91-L113",
    "quote": "哪里才是它真正要去拿的流动性(DOL)?"
  }
]
```

### HTF PDA

- term: HTF PDA
- definition: 高周期价格交割阵列（Higher Time Frame PD Array）：4H/1H 的 FVG、OB 等价格可能发生反应的大周期关键区域。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "4H/1H 的 FVG、OB 等关键区域"
  },
  {
    "source_id": "XS-NOTION-14",
    "file": "14 - 交易模型——CISD入场模型.md",
    "locator": "§交易模型——CISD入场模型 L8-L20",
    "quote": "价格可能发生反应的大周期关键区域，比如1H FVG之类的 缩写就是PDA"
  }
]
```

### Kill Zone

- term: Kill Zone
- definition: ICT 术语中的高波动时间窗（如纽约开盘）；小新神自述没有在用 ICT Kill Zone，改用自写的 Micro（书面称 Macro Time）。
- citations:

```json
[
  {
    "source_id": "XS-NOTION-13",
    "file": "13 - 交易模型——IFVG入场模型.md",
    "locator": "§最后：「唯一」是有前提的 L91-L113",
    "quote": "在纽约开盘、Killzone 这种有波动的时间窗做"
  },
  {
    "source_id": "XS-L07",
    "file": "L07.md",
    "locator": "[00:41:32–00:42:28] @char:83–97",
    "quote": "我没有在用Kill Zone"
  }
]
```

### SSMT

- term: SSMT
- definition: 小新神对「SMT 之上再出现一次小 SMT」的叫法；他自述 SSMT 与 SMT 本质上没有区别，只是标成 1 和 2，不是独立入场信号。
- citations:

```json
[
  {
    "source_id": "XS-L16",
    "file": "L16.md",
    "locator": "[01:30:23–01:31:38] @char:0–34",
    "quote": "SSMT和SMT本质上在我这边没有任何区别只是我也可以把它标成1和2"
  },
  {
    "source_id": "XS-L16",
    "file": "L16.md",
    "locator": "[01:26:34–01:27:05] @char:79–126",
    "quote": "我不知道具体的那个SSMT是什么但是我我教他那个SSMT是就是SMT之上的再出现的一次小SMT"
  }
]
```

### SMT

- term: SMT
- definition: 聪明钱技术（Smart Money Technique）：NQ/ES 等高相关品种在同一位置的不同步（一个创新高/低、另一个没跟），是加分确认而非入场门票。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "NQ/ES 在同一位置的不同步"
  },
  {
    "source_id": "XS-NOTION-15",
    "file": "15 - 开单之前的确认list，帮你减少臭单.md",
    "locator": "§名词解释（老手可跳） L15-L31",
    "quote": "两个高相关的标的(NQ 和 ES),一个创了新高/低,另一个没跟。说明这一下可能是假的。"
  }
]
```

### Micro

- term: Micro
- definition: 小新神口语称 Micro，与书面 Macro Time 同义：他自写的分时段指标/时间窗标记（替代 ICT Kill Zone），用于在图上标出每一段 Micro 时间。
- citations:

```json
[
  {
    "source_id": "XS-L07",
    "file": "L07.md",
    "locator": "[00:41:32–00:42:28] @char:98–120",
    "quote": "我用的是Micro用的Micro是我自己写的"
  },
  {
    "source_id": "XS-L01",
    "file": "L01.md",
    "locator": "[01:43:06–01:43:37] @char:0–38",
    "quote": "Micro time就是我知道大家有些人他比较喜欢做那种Micro time"
  }
]
```

### Macro Time

- term: Macro Time
- definition: 小新神书面用语，与口语 Micro 同义：关键 macro 时间窗口的自动标记，是他自写指标中的一项。
- citations:

```json
[
  {
    "source_id": "XS-Discord",
    "file": "discord_xinshen_dedup.jsonl",
    "locator": "@1514489293710819419 @char:348–376",
    "quote": "Macro Time — 关键 macro 窗口自动标记"
  },
  {
    "source_id": "XS-NOTION-18",
    "file": "18 - Prop Firm｜新手篇：从买号到第一笔出金.md",
    "locator": "§第 0 关：先看自己是不是到了买号的时候 L27-L39",
    "quote": "只在自己选定的银弹或 Macro 时间窗口找机会"
  }
]
```

### OB

- term: OB
- definition: 订单块（Order Block）；小新神明确弱化 OB，认为同一段行情可以画出不同的 OB、边界不如 FVG 客观，只作可选背景，不作独立入场信号。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-04",
    "file": "04_第四章_PD_Array.md",
    "locator": "§4.5 为什么不用 OB L75-L84",
    "quote": "你可以在图上看到 OB，但不要把它当作独立入场信号"
  },
  {
    "source_id": "XS-BOOK-04",
    "file": "04_第四章_PD_Array.md",
    "locator": "§4.5 为什么不用 OB L75-L84",
    "quote": "小新神明确弱化 OB（订单块）"
  }
]
```

### NQ

- term: NQ
- definition: 纳斯达克 100 E-mini 期货（NQ，微型合约 MNQ）；《课本》附录口径每点 20 / 2 美元（NQ 迷你 20 美元、MNQ 微型 2 美元）。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "每点 20 / 2 美元"
  },
  {
    "source_id": "XS-BOOK-06",
    "file": "06_第六章_风险管理与持仓管理.md",
    "locator": "§6.3 仓位：高波动降仓 L52-L74",
    "quote": "NQ 迷你"
  }
]
```

### ES

- term: ES
- definition: 标普 500 E-mini 期货（ES，微型合约 MES）；《课本》附录口径每点 50 / 5 美元（ES 迷你 50 美元、MES 微型 5 美元）。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "每点 50 / 5 美元"
  },
  {
    "source_id": "XS-BOOK-06",
    "file": "06_第六章_风险管理与持仓管理.md",
    "locator": "§6.3 仓位：高波动降仓 L52-L74",
    "quote": "ES 迷你"
  }
]
```

### MSS

- term: MSS
- definition: 市场结构转变（Market Structure Shift）：摆动高低点被实体突破。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "摆动高低点被实体突破"
  }
]
```

### Liquidity Sweep

- term: Liquidity Sweep
- definition: 流动性清扫：价格短暂刺破前高/前低拿掉止损后反向，不是真突破。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "突破前高/前低拿掉止损后反向"
  },
  {
    "source_id": "XS-NOTION-15",
    "file": "15 - 开单之前的确认list，帮你减少臭单.md",
    "locator": "§名词解释（老手可跳） L15-L31",
    "quote": "价格短暂刺破一个高点或低点,把那里的止损吃掉,然后掉头。"
  }
]
```

### Displacement

- term: Displacement
- definition: 位移：清扫后快速、有力度、同向的 K 线，常留下 FVG。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "清扫后快速、有力度、同向的 K 线，常留下 FVG"
  },
  {
    "source_id": "XS-NOTION-15",
    "file": "15 - 开单之前的确认list，帮你减少臭单.md",
    "locator": "§名词解释（老手可跳） L15-L31",
    "quote": "一根或几根又大又急的K线朝一个方向猛冲。代表有真动能,不是磨蹭。"
  }
]
```

### CE

- term: CE
- definition: 中点（Consequent Encroachment）：FVG 的 50% 中点，可作目标位。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "FVG 的 50% 中点，可作目标位"
  }
]
```

### R

- term: R
- definition: 风险单位（Risk Unit）：以初始止损为单位计算盈亏。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "以初始止损为单位计算盈亏"
  }
]
```

### BE

- term: BE
- definition: 保本（Break Even）：把止损移到入场价。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "把止损移到入场价"
  }
]
```

### Premise

- term: Premise
- definition: 前提：开盘前对价格位置、方向、目标的情景假设。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "开盘前对价格位置、方向、目标的情景假设"
  }
]
```

### TP1 / TP2

- term: TP1 / TP2
- definition: 第一/第二目标（Take Profit 1 / 2）：TP1 看内部流动性，TP2 看外部 DOL。
- citations:

```json
[
  {
    "source_id": "XS-BOOK-12",
    "file": "12_附录.md",
    "locator": "§A 术语表 L3-L35",
    "quote": "内部流动性与外部 DOL"
  }
]
```

### HTF / LTF

- term: HTF / LTF
- definition: 高时间框架 / 低时间框架：大周期定方向，小周期找入场。
- citations:

```json
[
  {
    "source_id": "XS-NOTION-15",
    "file": "15 - 开单之前的确认list，帮你减少臭单.md",
    "locator": "§名词解释（老手可跳） L15-L31",
    "quote": "高时间框架 / 低时间框架。大周期定方向,小周期找入场。"
  }
]
```
