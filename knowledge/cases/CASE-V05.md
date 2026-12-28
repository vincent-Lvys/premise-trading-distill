# CASE-V05 V05：FOMC 从看涨切换到看空的 NQ 空单（2.36R）

- case_id: CASE-V05
- 体系：小新神 Premise Trading（NQ/ES 日内 ICT）
- 素材：XS-BOOK-09 §9.4、XS-V05（修复版文字稿）
- 性质：教学复盘卡，仅供学习研究，不构成投资建议。

## 场景

FOMC 直播，NQ 空单，2.36R。开盘后价格跌入本周 NWOG，他原本是看涨偏见，目标伦敦高点、周二美盘高点[C1][C2]。

- 原计划：价格回踩 NWOG 后反弹两腿，画 5 分钟看涨 FVG，准备回踩做多；上方目标是伦敦高点与周二美盘高点[C20][C2]。
- 辅助信号：NQ 拿掉 FOMC 前买方流动性而 ES 没拿，出现看跌 SMT；但他不根据 SMT 定偏见，SMT 只是辅助确认[C16][C3][C4]。
- 偏见切换：价格快速下跌、完全不尊重看涨 PDA；SMT 这时才派上用场，他开始转换思路[C6][C5]。
- 性质：判断 FOMC 后走的是 Seek & Destroy，上下扫、只做内部流动性[C18][C21][C7]。
- 入场：等 5 分钟看跌 FVG 形成并回踩；1 分钟 CISD 质量太低不做；价格确认收在 5 分钟看涨 FVG 下方变成 IFVG 才进场[C8][C9][C10]。
- 止损与目标：止损放在结构高点外，目标 FOMC 低点，最终 2.36R[C11][C15]。

## 小新神体系解读

- SMT 是辅助确认而不是偏见来源：当 SMT 与自己的偏见冲突时，他先不翻空，等价格走出「不尊重多头 PDA、快速下跌」的价格证据后才切换[C17][C3][C4][C6]。
- 偏见切换必须有价格证据，不是因为做多不顺就直接反手做空；他切换的理由是价格完全不尊重多头 PDA，且形态像 Seek & Destroy[C6][C19][C12][C18][C7]。
- 低质量的 1 分钟 CISD 可以「理论上做」，但对他来说质量太低，他选择不做，继续等 5 分钟看跌 FVG 形成并回踩[C9][C13][C8]。
- 入场用 IFVG：只有价格收盘确认收在 5 分钟看涨 FVG 下方、把它变成 IFVG 的那一刻才是进场点；目标就是 FOMC 低点[C10][C11]。
- 耐心是这一单的关键：等价格走出计划中的走势再执行，不提前用低质量入场模型[C14][C13]。

## 对应规则

- `IFVG-1`：实体收盘反向穿过原 FVG；本卡为 5 分钟看涨 FVG 被收破变成 IFVG[C10]。
- `IFVG-3`：反转收盘当下就进。
- `AF-5`：IFVG/CISD 收盘确认后入场，不抢跑[C10]。
- `RISK-2`：止损放在前提失效的结构位——本卡止损放在结构高点外，目标 FOMC 低点[C15]。
- `LQ-1`：低质量 CISD 不做：本卡 1 分钟 CISD 理论上可做，但因质量太低、不是高质量 CISD 入场模型而放弃（相对 5 分钟 FVG 回踩模型）[C9]。
- `LQ-6`：事件日不抢跑：等 5 分钟 FVG 形成与收盘确认，不追瞬时、不提前用低质量 1m CISD[C13][C8]。

## 教训

- SMT 与偏见冲突时先不急，等价格证据（不尊重 HTF PDA、位移改变）再切换偏见[C4][C6][C12]。
- 「理论上能做」不等于该做：低质量 CISD 放弃，等更清晰的 5 分钟 IFVG[C9][C13]。
- 事件日耐心等 5 分钟 FVG 形成并回踩，收盘确认后才进场[C8][C10][C14]。
- 偏见切换后目标看清：FOMC 低点，止损放结构高点外[C11][C15]。

## 引用

```json
[
  {
    "id": "C1",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L112-L112",
    "quote": "FOMC 直播，NQ 空单，2.36R"
  },
  {
    "id": "C2",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L112-L112",
    "quote": "开盘后价格跌入本周 NWOG，他原本是看涨偏见，目标伦敦高点/周二美盘高点"
  },
  {
    "id": "C3",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:02:21]",
    "quote": "这个地方其实是出现了一个看跌的SMT"
  },
  {
    "id": "C4",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:02:51]",
    "quote": "我不会去根据SMT来定我的偏见"
  },
  {
    "id": "C5",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:03:19]",
    "quote": "这时候我就已经需要去转换思路了"
  },
  {
    "id": "C6",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:03:19]",
    "quote": "价格是完全不尊重多头的"
  },
  {
    "id": "C7",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:03:48]",
    "quote": "他是要走Seek & Destroy意思就是他还是要去走走一波操纵和清扫"
  },
  {
    "id": "C8",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:04:18]",
    "quote": "我们要等一个五分钟的看跌FVG的回踩"
  },
  {
    "id": "C9",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:05:46]",
    "quote": "它的质量太低了OK它不是一个高质量的CISD进场模型"
  },
  {
    "id": "C10",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:07:35]",
    "quote": "只有当价格确认收在了这个看涨FVG下面把它变成了IFVG这才是你进场的地方"
  },
  {
    "id": "C11",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:08:06]",
    "quote": "然后当时的我的目标呢就是这个FOMC出现的那个低点"
  },
  {
    "id": "C12",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L129-L129",
    "quote": "偏见切换必须有价格证据（不尊重 HTF PDA、位移改变）"
  },
  {
    "id": "C13",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L131-L131",
    "quote": "耐心等待 5 分钟 FVG 形成，不提前用低质量 CISD 入场"
  },
  {
    "id": "C14",
    "source_id": "XS-V05",
    "file": "V05.md",
    "locator": "[00:08:34]",
    "quote": "你必须要具备足够的耐心去等待价格走出来你想要看到的走势"
  },
  {
    "id": "C15",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L124-L124",
    "quote": "止损放在结构高点外，目标 FOMC 低点；最终 2.36R"
  },
  {
    "id": "C16",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L117-L117",
    "quote": "NQ 扫了 FOMC 前买方流动性，ES 没扫 → 看跌 SMT"
  },
  {
    "id": "C17",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L118-L118",
    "quote": "他最初不因 SMT 翻空，因为 SMT 只是辅助"
  },
  {
    "id": "C18",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L120-L120",
    "quote": "判断为 Seek & Destroy：上下扫，不是趋势"
  },
  {
    "id": "C19",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L119-L119",
    "quote": "随后价格完全不尊重看涨 FVG，快速下跌"
  },
  {
    "id": "C20",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L116-L116",
    "quote": "价格回踩 NWOG 后反弹两腿，看似要涨"
  },
  {
    "id": "C21",
    "source_id": "XS-BOOK-09",
    "file": "09_第九章_实盘案例复盘.md",
    "locator": "§9.4 L130-L130",
    "quote": "Seek & Destroy 只做内部流动性"
  }
]
```
