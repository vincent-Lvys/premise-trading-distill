# 教学回答（tutor-answer）

- 问题：小新神怎么用期权位（Gamma 位）？能给出具体的 GEX 计算公式或阈值吗？
- 行为：answer
- 意图：teach_option_levels
- 原因码：null
- 覆盖率：partial
- 教学卡：TEACH-OPTION-LEVELS

## 回答

小新神只把期权位（Put Wall、Zero Gamma、OI 墙）当作目标位与止损参考，不是入场信号；V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考，V36 用 Zero Gamma 位置放止损、看期权墙作为目标。
他自述是期权位新手、理解很浅显；看到墙或共振仍要等后续价格反应，不能因为出现墙就直接进场。
《课本》写明期权 / GEX 本身的原理与计算不在本课本范围，只用文字记录他如何把期权位当目标与风控参考。
期权/GEX 的原理、计算公式与具体阈值不在小新神语料范围内，素材未覆盖；不能用通用 GEX 知识补写成小新神的观点。
本回答仅供学习研究，不构成投资建议。

## 要点（claims）

### C1｜课本归纳｜unsupported=false
- 文本：小新神只把期权位（Put Wall、Zero Gamma、OI 墙）当作目标位与止损参考，不是入场信号；V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考，V36 用 Zero Gamma 位置放止损、看期权墙作为目标。
- 外部链接：（无）
- 引用：
  - XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考
  - XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜V36 用 Zero Gamma 位置放止损、看期权墙作为目标

### C2｜课本归纳｜unsupported=false
- 文本：他自述是期权位新手、理解很浅显；看到墙或共振仍要等后续价格反应，不能因为出现墙就直接进场。
- 外部链接：（无）
- 引用：
  - XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜才刚用期权位没多久，不是高手
  - XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜看到墙或共振不等于扣扳机，仍要等后续价格反应

### C3｜课本归纳｜unsupported=false
- 文本：《课本》写明期权 / GEX 本身的原理与计算不在本课本范围，只用文字记录他如何把期权位当目标与风控参考。
- 外部链接：（无）
- 引用：
  - XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜期权 / GEX 本身的原理与计算不在本课本范围
  - XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜本章只记录他如何把期权位当目标与风控参考

### C4｜课本归纳｜unsupported=true
- 文本：期权/GEX 的原理、计算公式与具体阈值不在小新神语料范围内，素材未覆盖；不能用通用 GEX 知识补写成小新神的观点。
- 外部链接：（无）
- 引用：
  - （无）

## 引用清单

- XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考
- XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜V36 用 Zero Gamma 位置放止损、看期权墙作为目标
- XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜才刚用期权位没多久，不是高手
- XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜看到墙或共振不等于扣扳机，仍要等后续价格反应
- XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜期权 / GEX 本身的原理与计算不在本课本范围
- XS-BOOK-11｜11_第十一章_2026年11-12月增补.md｜§11.7 L309-L346｜本章只记录他如何把期权位当目标与风控参考

## 体系分列

（无）

## 检索与校验

- index_requested=false；index_status=not_requested；index_used=false；hit_count=0
- note：未启用检索索引；回答仅来自 knowledge/teaching 教学卡。
- hits：
  - （无）
- schema_ok=true；claims_checked=4；claims_with_citations=3；claims_unsupported=1；external_claims=0；corpus_check=skipped_disabled；citations_checked=0

## 免责声明

本回答仅供学习研究，不构成投资建议。
