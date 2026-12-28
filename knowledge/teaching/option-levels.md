---
card_id: TEACH-OPTION-LEVELS
title: 期权位（Gamma 位）的目标位与止损参考
intent: teach_option_levels
coverage: partial
keywords: 期权位, Gamma, GEX, Put Wall, Zero Gamma, OI 墙, 期权墙, Gamma 位
disclaimer: 本卡仅供学习研究，不构成投资建议。
---

## 概念

本卡记录小新神把期权位（Put Wall、Zero Gamma、OI 墙、期权墙）当作目标位与止损参考的用法，并标注《课本》对期权 / GEX 原理与计算的范围说明。

## 要点

- [课本归纳] 小新神只把期权位（Put Wall、Zero Gamma、OI 墙）当作目标位与止损参考，不是入场信号；V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考，V36 用 Zero Gamma 位置放止损、看期权墙作为目标。
- [课本归纳] 他自述是期权位新手、理解很浅显；看到墙或共振仍要等后续价格反应，不能因为出现墙就直接进场。
- [课本归纳] 《课本》写明期权 / GEX 本身的原理与计算不在本课本范围，只用文字记录他如何把期权位当目标与风控参考。
- [课本归纳] 期权/GEX 的原理、计算公式与具体阈值不在小新神语料范围内，素材未覆盖；不能用通用 GEX 知识补写成小新神的观点。

## 要点数据

```json
{
  "citations": [
    {
      "id": "Q1",
      "source_id": "XS-BOOK-11",
      "file": "11_第十一章_2026年11-12月增补.md",
      "locator": "§11.7 L309-L346",
      "quote": "V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考"
    },
    {
      "id": "Q2",
      "source_id": "XS-BOOK-11",
      "file": "11_第十一章_2026年11-12月增补.md",
      "locator": "§11.7 L309-L346",
      "quote": "V36 用 Zero Gamma 位置放止损、看期权墙作为目标"
    },
    {
      "id": "Q3",
      "source_id": "XS-BOOK-11",
      "file": "11_第十一章_2026年11-12月增补.md",
      "locator": "§11.7 L309-L346",
      "quote": "才刚用期权位没多久，不是高手"
    },
    {
      "id": "Q4",
      "source_id": "XS-BOOK-11",
      "file": "11_第十一章_2026年11-12月增补.md",
      "locator": "§11.7 L309-L346",
      "quote": "看到墙或共振不等于扣扳机，仍要等后续价格反应"
    },
    {
      "id": "Q5",
      "source_id": "XS-BOOK-11",
      "file": "11_第十一章_2026年11-12月增补.md",
      "locator": "§11.7 L309-L346",
      "quote": "期权 / GEX 本身的原理与计算不在本课本范围"
    },
    {
      "id": "Q6",
      "source_id": "XS-BOOK-11",
      "file": "11_第十一章_2026年11-12月增补.md",
      "locator": "§11.7 L309-L346",
      "quote": "本章只记录他如何把期权位当目标与风控参考"
    }
  ],
  "claims": [
    {
      "claim_id": "C1",
      "text": "小新神只把期权位（Put Wall、Zero Gamma、OI 墙）当作目标位与止损参考，不是入场信号；V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考，V36 用 Zero Gamma 位置放止损、看期权墙作为目标。",
      "layer": "课本归纳",
      "citation_ids": [
        "Q1",
        "Q2"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C2",
      "text": "他自述是期权位新手、理解很浅显；看到墙或共振仍要等后续价格反应，不能因为出现墙就直接进场。",
      "layer": "课本归纳",
      "citation_ids": [
        "Q3",
        "Q4"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C3",
      "text": "《课本》写明期权 / GEX 本身的原理与计算不在本课本范围，只用文字记录他如何把期权位当目标与风控参考。",
      "layer": "课本归纳",
      "citation_ids": [
        "Q5",
        "Q6"
      ],
      "unsupported": false,
      "external_url": null
    },
    {
      "claim_id": "C4",
      "text": "期权/GEX 的原理、计算公式与具体阈值不在小新神语料范围内，素材未覆盖；不能用通用 GEX 知识补写成小新神的观点。",
      "layer": "课本归纳",
      "citation_ids": [],
      "unsupported": true,
      "external_url": null
    }
  ],
  "topics": [],
  "systems": []
}
```

## 覆盖边界

覆盖：小新神对期权位（Put Wall、Zero Gamma、OI 墙）作为目标位与止损参考的用法。

素材未覆盖：期权/GEX 的原理、计算公式与具体阈值。本卡只记录目标位/止损参考用法，不提供公式或阈值，也不判断行情方向。

## 免责声明

本卡仅供学习研究，不构成投资建议。
