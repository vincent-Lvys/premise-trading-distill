# 输出契约（渐进披露参考）

本文件列出三类报告（进场分析 `entry-review`、历史复盘 `history-review`、教学回答 `tutor-answer`）的字段、枚举、引用分层与确定性要求。所有输出仅供学习研究，不构成投资建议。

## 进场分析报告（entry-review）

- 顶层字段：`schema_version`、`report_type`、`info_level`（`L0` 或 `L1`）、`market_data_read`（恒为 `false`）、`grade`（L0 时为「无法判定」）、`grade_reason`、`unverifiable`、`findings`、`trades`、`open_positions`、`summary`、`context`、`context_assessment`。
- 信息级别：`L0` 仅交割单记录层；`L1` 为传入 17 键用户上下文 JSON 且含非空值（用户自报，未验证）。v0 不支持 L2 行情层，报告声明未读取行情。
- `findings` 为 38 条规则的逐条判定；每条含 `rule_id`、`category`、`rule_strength`、`decision_eligible`、`status`、`evidence`、`evidence_level`、`citations`、`required_evidence`。
- `status` 取值：`pass`、`fail`、`unknown`、`na`；证据不足或未读取行情时为 `unknown`，不可判定项以「无法判定」表述。
- `evidence_level` 的取值说明记录/证据来源（如 `unverifiable`、`needs_human_judgment`、`not_applicable`、`recorded` 等）；不把用户自报当作已验证事实。
- `citations` 每项为四字段对象：`source_id`、`file`、`locator`、`quote`，全部来自规则库既有引用；不改写、不编造。
- `summary` 含 `findings`、`pass`、`fail`、`unknown`、`na` 计数；Markdown 给出 `--out-md` 时 stdout 打印单行摘要，否则输出 Markdown 全文。
- 免责声明字段说明「仅供学习研究，不构成投资建议」，报告首屏也含同义声明。

## 历史复盘报告（history-review）

- 顶层字段：`schema_version`、`report_type`、`info_level`、`market_data_read`（恒为 `false`）、`period`、`summary`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`next_checklist`、`unverifiable`、`ohlcv_interface`、`trades`、`open_positions`。
- `period`：`start`、`end`、`filter_field`（`entry_time`）、`inclusive`、`matched_trades`、`total_trades`、`matched_open_positions`、`total_open_positions`；期间过滤为闭区间。
- `timeline`：按记录时间排序的逐笔时间线；`rule_comparison`：复盘规则与记录层字段的对照，每条含 `rule_id`、`status`、`evidence_level`、`evidence`、`citations`；L0 下无法验证的规则为 `unknown`。
- `did_right` / `did_wrong` / `to_confirm`：只依据记录层字段的事后分类，不以盈亏倒推行为对错，不反推缺失字段（如缺 `stop_price` 时 `r_multiple` 保持 null 并记入 `did_wrong`）。
- `review_questions` 与 `next_checklist`：固定条目的复盘问题与下次检查表，引用均为规则库既有 `citations`。
- `unverifiable`：无法从记录层验证的项；`ohlcv_interface` 说明 v0 记录层未启用行情层（`supported=false`，预留 `OHLCVAdapter.get_bars` 与 `visible_bars` 防未来函数接口）。
- 报告声明「未读取行情」与「仅供学习研究，不构成投资建议」。

## 教学回答（tutor-answer）

- 顶层字段：`schema_version`、`report_type`、`question`、`behavior`、`intent`、`reason_code`、`coverage`、`answer`、`claims`、`citations`、`system_sections`、`card_ids`、`retrieval`、`validation`、`disclaimer`。
- `behavior`：`answer`、`refuse`、`separate_sources`；`intent` 标识问题路由（如 `teach_a_plus`、`teach_option_levels`、`refuse_out_of_scope`、`refuse_stock_tip_or_return_promise`、`separate_sources`）。
- `coverage`：`covered`、`partial`、`not_covered`；`partial` 表示部分要点超出教学卡覆盖，缺证据的 claim 标「素材未覆盖」且 `unsupported=true`。
- `claims` 每条含 `claim_id`、`text`、`layer`、`citations`、`unsupported`、`external_url`；`unsupported=true` 时 `layer` 只能是 `课本归纳`、`citations=[]`、`external_url=null`。
- `system_sections`：分列来源时的体系分节（`cross_system` 时依次含 `xinshen_premise` 与 `generic_ict`）；其他体系 `source_ids=[]`、`citations=[]`。
- `retrieval`：`index_requested`、`index_status`（`not_requested`/`missing`/`available`）、`index_used`、`hit_count`、`hits`、`note`；`validation`：`schema_ok`、`claims_checked`、`claims_with_citations`、`claims_unsupported`、`external_claims`、`corpus_check`（`checked`/`skipped_unset`/`skipped_invalid_path`/`skipped_disabled`）、`citations_checked`。
- `disclaimer` 与 Markdown 首屏含「仅供学习研究，不构成投资建议」。

## 引用与分层

- 引用对象四字段：`source_id`、`file`、`locator`、`quote`；`quote` 为公开知识资产的短引，必须可回源（有 `XINSHEN_CORPUS_DIR` 时由 `CitationValidator` 校验收敛；无该变量时按结构判定）。
- 四个引用分层：`原文`（逐字短引）、`转述`（对原文的忠实转述，不得冒充原文）、`课本归纳`（跨章节归纳，需带 `XS-BOOK` 引用）、`外部知识`（标注【外部知识】且不带 `citations`，`external_url` 可为空或指向外部来源）。
- 禁止编造引用；禁止用模型记忆补写小新神观点；缺证据时标 `素材未覆盖` 或 `unknown`。
- 跨体系问题只分列来源，不合并、不虚构其他体系的原文或引用。

## 确定性

- 同一输入两次运行输出逐字节一致；输出不含运行时时间戳、随机数或本机绝对路径。
- Markdown 渲染以 `\n` 结尾，模板占位符未变时渲染结果与入库样例逐字节一致。
- 报告中的计数、排序与枚举顺序均由输入记录决定，不受当前工作目录影响；不读取 `XINSHEN_CORPUS_DIR` 时结果保持可复现。
- 全部输出仅供学习研究，不构成投资建议。
