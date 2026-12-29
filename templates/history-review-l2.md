# {{title}}

- 信息级别：{{info_level}}
- 行情数据：{{market_data_notice}}
- 行情来源：{{market_data_source_line}}
- 行情 as_of 规则：{{market_data_as_of_rule}}
- 期间：{{period_line}}
- 边界说明：{{info_level_notice}}
- 无法验证项：见下文《无法验证项》清单（L2 仅新增工程实现行情特征，规则判定与无法验证项沿用 L0 口径）。
- 免责声明：{{disclaimer}}

## 期间概览

{{summary_line}}

{{period_summary}}

## 行情覆盖与数据质量

{{market_data_coverage_table}}

## 行情特征（engineering_implementation）

{{market_data_features_table}}

### 区间极值 inclusive（含入场 bar 与出场 bar；MFE/MAE 近似上界）

{{market_data_inclusive_table}}

### 区间极值 interior（不含入场 bar 与出场 bar；MFE/MAE 严格下界）

{{market_data_interior_table}}

### 成交价与 1 分钟 bar 区间核对

{{market_data_fill_checks_table}}

### 行情特征边界与不可核项

{{market_data_limitations}}

## 时间线

{{timeline_table}}

## 规则对照

{{rule_comparison_table}}

## 做对 / 做错 / 待确认

### 做对（记录层事实）

{{did_right_list}}

### 做错（记录层缺陷）

{{did_wrong_list}}

### 待确认（L0 口径无法验证）

{{to_confirm_list}}

## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）

{{review_questions}}

## 无法验证项

{{unverifiable_list}}

## 下次检查表

{{next_checklist}}

## OHLCV（v0.2 接口）

{{ohlcv_section}}

## 免责声明

{{disclaimer}}

本报告仅供学习研究，不构成投资建议。
