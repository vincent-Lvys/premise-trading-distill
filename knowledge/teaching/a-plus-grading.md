---
card_id: TEACH-A-PLUS
title: A+ 交易条件与三档分级
intent: teach_a_plus
coverage: covered
keywords: A+, A-, A+ 分级, 三档, 分级, B 及以下
disclaimer: 本卡仅供学习研究，不构成投资建议。
---

## 概念

本卡覆盖小新神 Premise Trading 的 A+ 条件、三档分级用法，以及规则库对 AF-6（前方没有明显的高周期反向 PDA）的 conflict 提示。内容只取自小新神公开知识资产。

## 要点

- [课本归纳] A+ 是多个条件同时对齐：HTF 前提清晰（4H/1H 同向）、目标外部 DOL 明确且距离合理、流动性清扫干净、位移强、快、连续、入场模型干净（IFVG/CISD 收盘确认）、前方没有明显的高周期反向 PDA、价格行为流畅不磨蹭。
- [课本归纳] 分级用法：A+ 正常仓位、目标外部 DOL；A- 降低仓位、目标内部流动性；B 及以下不做。
- [课本归纳] 分级不是固定公式，而是对条件数量的主观评估；实际使用时只做自己最有把握的那一档。
- [课本归纳] 注意：「前方没有明显的高周期反向 PDA」在规则库中标记为 conflict（AF-6，decision_eligible=false），存在反例；它只作提示，不能当作自动判定依据。

## 要点数据

```json
{
  "citations": [
    {
      "id": "Q1",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L104-L135",
      "quote": "小新神会在一笔交易前问自己：这是不是 A+？A+ 不是\"看起来很像\"，而是多个条件同时对齐。"
    },
    {
      "id": "Q2",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L110-L110",
      "quote": "HTF 前提清晰（4H/1H 同向）"
    },
    {
      "id": "Q3",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L111-L111",
      "quote": "目标外部 DOL 明确，且距离合理"
    },
    {
      "id": "Q4",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L112-L112",
      "quote": "流动性清扫干净"
    },
    {
      "id": "Q5",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L113-L113",
      "quote": "位移强、快、连续"
    },
    {
      "id": "Q6",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L114-L114",
      "quote": "入场模型干净（IFVG/CISD 收盘确认）"
    },
    {
      "id": "Q7",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L115-L115",
      "quote": "前方没有明显的高周期反向 PDA"
    },
    {
      "id": "Q8",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L116-L116",
      "quote": "价格行为流畅，不磨蹭"
    },
    {
      "id": "Q9",
      "source_id": "XS-V35",
      "file": "V35.md",
      "locator": "[00:10:41–00:11:21] @char:19–29",
      "quote": "这单怎么会不算A+呢"
    },
    {
      "id": "Q10",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L128-L128",
      "quote": "正常仓位，目标外部 DOL"
    },
    {
      "id": "Q11",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L129-L129",
      "quote": "降低仓位，目标内部流动性"
    },
    {
      "id": "Q12",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L130-L130",
      "quote": "**B 及以下**：不做。"
    },
    {
      "id": "Q13",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L104-L135",
      "quote": "分级不是固定公式，而是对条件数量的主观评估"
    },
    {
      "id": "Q14",
      "source_id": "XS-BOOK-05",
      "file": "05_第五章_入场模型与A+分级.md",
      "locator": "§5.5 L132-L132",
      "quote": "分级不是固定公式，而是对条件数量的主观评估；关键是**只做自己最有把握的那一档**。"
    },
    {
      "id": "Q15",
      "source_id": "XS-V35",
      "file": "V35.md",
      "locator": "[00:10:41] @char:19–30",
      "quote": "这单怎么会不算A+呢?"
    },
    {
      "id": "Q16",
      "source_id": "XS-V35",
      "file": "V35.md",
      "locator": "[00:10:08] @char:25–56",
      "quote": "它确实是阻力位,但不代表说价格就因为它的阻力,所以说直接不去了"
    },
    {
      "id": "Q17",
      "source_id": "XS-V04",
      "file": "V04.md",
      "locator": "[00:08:13] @char:45–113",
      "quote": "我们上方有看跌的PDA然后同时它也发生了CISD然后当时ES跟NQ的走势分化很严重所以说这种情况的话就算是有做多的setup也做不了ok"
    }
  ],
  "claims": [
    {
      "claim_id": "C1",
      "text": "A+ 是多个条件同时对齐：HTF 前提清晰（4H/1H 同向）、目标外部 DOL 明确且距离合理、流动性清扫干净、位移强、快、连续、入场模型干净（IFVG/CISD 收盘确认）、前方没有明显的高周期反向 PDA、价格行为流畅不磨蹭。",
      "layer": "课本归纳",
      "citation_ids": [
        "Q1",
        "Q2",
        "Q3",
        "Q4",
        "Q5",
        "Q6",
        "Q7",
        "Q8",
        "Q9"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C2",
      "text": "分级用法：A+ 正常仓位、目标外部 DOL；A- 降低仓位、目标内部流动性；B 及以下不做。",
      "layer": "课本归纳",
      "citation_ids": [
        "Q10",
        "Q11",
        "Q12"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C3",
      "text": "分级不是固定公式，而是对条件数量的主观评估；实际使用时只做自己最有把握的那一档。",
      "layer": "课本归纳",
      "citation_ids": [
        "Q13",
        "Q14"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C4",
      "text": "注意：「前方没有明显的高周期反向 PDA」在规则库中标记为 conflict（AF-6，decision_eligible=false），存在反例；它只作提示，不能当作自动判定依据。",
      "layer": "课本归纳",
      "citation_ids": [
        "Q15",
        "Q16",
        "Q7",
        "Q17"
      ],
      "unsupported": false,
      "external_url": null
    }
  ],
  "topics": [],
  "systems": []
}
```

## 覆盖边界

覆盖上述内容；不覆盖具体仓位数字、账户规模、实时行情判断、收益承诺。

## 免责声明

本卡仅供学习研究，不构成投资建议。
