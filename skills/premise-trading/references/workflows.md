# 三个工作流口径（渐进披露参考）

本文件说明 `premise-trading` Skill 三个场景各自的触发、输入、调用与输出口径。全部输出仅供学习研究，不构成投资建议；本 Skill 不读行情、不联网、不下单，也不调用任何 LLM。规则口径只来自小新神 Premise Trading 公开知识资产，不混体系。

## 场景 1：历史进场/离场记录分析

**触发**：用户提供交割单或交易记录（CSV/XLSX），要求按小新神 Premise Trading 规则库逐条对照进场与离场记录；样例话语见 `SKILL.md` 触发矩阵 S1 行。

**输入**：

- 交割单路径（`--ledger PATH`，CSV 或 XLSX，`--format auto|csv|xlsx`）。
- trade 模式必需列：`symbol, side, entry_time, entry_price, exit_time, exit_price, quantity`；可选列：`trade_id, stop_price, fees, notes`。
- 可选 L1 用户上下文 JSON（`--context PATH`，17 键对象；不传即 L0）。

**调用**：

- Python API：`premise_distill.review.entry_review`（`review_entry(ledger_path_or_data, context=None, *, rubric_path=None)`；渲染用 `render_markdown(report, template_path=None)`）。
- CLI：`python3 -m premise_distill.review.entry_review --ledger PATH --out-md PATH [--out-json PATH]`。
- Skill 转发脚本：`scripts/run_entry_review.py`（仅定位仓库根并转发子进程，参数与 CLI 一致，另加 `--repo-root DIR`）。

**输出契约**：

- 信息级别：不传上下文为 `L0`（仅记录层）；传入非空上下文为 `L1`（用户自报，未验证）。
- 报告含 `info_level`、`market_data_read=false`、`grade`（L0 时为「无法判定」）、38 条 `findings`；每条 Finding 有 `rule_id`、`status`（`pass`/`fail`/`unknown`/`na`）、`evidence_level` 与 `citations`。
- 记录缺失或无法验证时，`status` 为 `unknown` 并写清所需证据；不反推缺失字段（例如缺 `stop_price` 时 `r_multiple` 保持 null）。
- 报告含「未读取行情」提示与「仅供学习研究，不构成投资建议」声明。
- 错误：`ERROR: <code>: <detail>` 到 stderr，退出码 2（如 `file_not_found`、`missing_required_column`、`bad_timestamp`）。
- 拒答与降级：记录缺失或无法验证时标 `unknown`，不以盈亏倒推；域外请求或要求实时交易指令、收益承诺时拒答。

## 场景 2：历史复盘（v0 记录层）

**触发**：用户要求对某段期间的交易记录做历史复盘；样例话语见 `SKILL.md` 触发矩阵 S2 行。v0 为记录层复盘，不读行情。

**输入**：

- 交割单路径（`--ledger PATH`）；可选 `--start ISO` 与 `--end ISO`（规范 UTC，如 `2030-02-01T00:00:00Z`，按 `entry_time` 闭区间过滤）。
- 可选 `--rubric PATH`、`--template PATH`。

**调用**：

- Python API：`premise_distill.review.history_review`（`review_history(ledger_path_or_data, *, start=None, end=None, rubric_path=None, ohlcv=None, context=None)`；渲染用 `render_history_markdown(report, template_path=None)`）。
- CLI：`python3 -m premise_distill.review.history_review --ledger PATH [--start ISO] [--end ISO] --out-md PATH`。
- Skill 转发脚本：`scripts/run_history_review.py`（参数与 CLI 一致，另加 `--repo-root DIR`）。

**输出契约**：

- 顶层含 `info_level`（v0 为 `L0`）、`market_data_read=false`、`period`（`start`/`end`/`matched_trades`/`total_trades` 等）、`summary`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`next_checklist`、`unverifiable`、`ohlcv_interface`。
- 报告明确声明 `未读取行情`：v0 不启用行情层（L2），`rule_comparison` 在 L0 下为 `unknown`，且不从盈亏倒推行为对错。
- 期间非法（如 `--start 2030-02-01` 非规范格式）→ `ERROR: bad_period:` 退出 2。
- 拒答与降级：无法从记录层验证的项标 `unknown`，不读取行情补写；域外请求按拒答处理。
- 报告含「仅供学习研究，不构成投资建议」声明。

## 场景 3：ICT 教学问答

**触发**：用户询问小新神 Premise Trading 体系的概念、规则或术语（如 `A+`、`IFVG`、`CISD`、`DOL`）；样例话语见 `SKILL.md` 触发矩阵 S3 行。拒答与跨体系对比见 R1–R3 行。

**输入**：

- 自然语言问题文本（位置参数）。
- 可选 `--format json|md`、`--out PATH`、`--knowledge-dir PATH`、`--manifest PATH`、`--index PATH`、`--template PATH`。
- 语料回源校验：`--corpus PATH` 与 `--no-corpus` 互斥；未设置 `XINSHEN_CORPUS_DIR` 时语料校验降级为 `skipped_unset`，不阻塞回答。

**调用**：

- Python API：`premise_distill.tutor`（`answer_question(question, *, knowledge_dir=None, manifest_path=None, index_path=None, corpus_dir=None)`；`validate_answer(answer)`；`render_answer_markdown(report)`）。
- CLI：`python3 -m premise_distill.tutor QUESTION --format md --no-corpus --out PATH`。
- Skill 转发脚本：`scripts/run_teach.py`（参数与 CLI 一致，另加 `--repo-root DIR`）。

**输出契约**：

- 顶层含 `behavior`（`answer`/`refuse`/`separate_sources`）、`intent`、`reason_code`、`coverage`（`covered`/`partial`/`not_covered`）、`claims`、`citations`、`system_sections`、`retrieval`、`validation`。
- 每条 claim 有 `layer`（`原文`/`转述`/`课本归纳`/`外部知识`）、`citations`、`unsupported`；未覆盖内容标 `素材未覆盖` 且 `unsupported=true`，不以模型记忆补写。
- 跨体系对比走 `separate_sources`（分列来源），其他体系 `source_ids=[]`、`citations=[]`，不编造原文；超出范围或索要个股推荐、实时指令、收益承诺时 `refuse` 并给 `reason_code`（`out_of_scope` / `stock_tip_or_return_promise`）。
- 回答含「仅供学习研究，不构成投资建议」声明。
- 拒答与降级：未设置 `XINSHEN_CORPUS_DIR` 时 `corpus_check=skipped_unset`；索引缺失时 `index_status=missing`；缺证据标 `素材未覆盖`，不补写；`refuse`/`separate_sources` 详见 `references/boundary-refusal-degrade.md`。

## 通用约束

- 三个转发脚本只做「定位仓库根 → 以 `PYTHONPATH=<repo>/src` 调用 `python3 -m ...` → 原样转发 stdout/stderr/退出码」，不复制、不重写业务规则。
- 仓库根解析：显式 `--repo-root` > 环境变量 `PREMISE_TRADING_REPO` > 脚本路径向上 > 当前目录向上；显式指定无效时报 `ERROR: repo_root_not_found:` 并以退出码 2 结束，不回退。
- 全程不读行情、不联网、不下单；除 CLI 显式 `--out*` 指定的路径外不写任何文件。
- 不混体系：不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则；本 Skill 与三个工作流只使用小新神 Premise Trading 公开知识资产。
- 拒答与降级优先级：先判 `refuse`（`out_of_scope`、`stock_tip_or_return_promise`），再判 `separate_sources`（`cross_system`），最后才进入正常回答；证据不足时标 `unknown` / `素材未覆盖`。
- 语料根 `XINSHEN_CORPUS_DIR` 为只读可选输入，仅用于回源校验；未设置或无效时三个场景仍可运行。
- 所有报告与回答仅供学习研究，不构成投资建议。
