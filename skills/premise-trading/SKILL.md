---
name: premise-trading
description: 小新神 Premise Trading（NQ/ES 日内 ICT）离线研究 Skill，覆盖三个场景：历史进场/离场记录分析（输入交割单或交易记录 CSV/XLSX）；历史复盘（v0 记录层，仅记录字段，未读取行情）；ICT 教学问答（基于仓库公开知识资产，带引用分层与素材未覆盖标注）。边界：不读行情、不联网、不下单、不预测方向、不承诺收益、不构成投资建议、不混体系；超出范围或要求个股推荐、实时交易指令、收益承诺时拒答。
---

# Premise Trading（小新神体系）离线研究 Skill

本 Skill 把仓库内三个确定性工作流封装为可触发的离线研究入口：历史进场/离场记录分析、历史复盘（v0 记录层）与 ICT 教学问答。全部输出仅供学习研究，不构成投资建议。

## 何时使用

当用户提到以下任一主题时使用本 Skill：

- 「场景 1」历史进场/离场记录分析：用户给出交割单或交易记录（CSV/XLSX），希望按小新神 Premise Trading 规则库逐条对照进场与离场记录。
- 「场景 2」历史复盘（v0 记录层）：用户希望按期间对交易记录做复盘，只看记录字段，未读取行情。
- 「场景 3」ICT 教学问答：用户询问小新神体系的概念或规则（A+、IFVG、CISD、DOL 等），希望得到带引用的分层回答。

不在本 Skill 范围的请求（个股推荐、实时交易指令、收益承诺、域外任务、跨体系对比）按「何时拒答或降级」处理。

## 三个场景

### 场景 1：历史进场/离场记录分析

- 触发：用户提供交割单或交易记录 CSV/XLSX，并要求分析进场、离场与规则符合度。
- 输入：交割单路径（trade 模式必需列 `symbol, side, entry_time, entry_price, exit_time, exit_price, quantity`，可选 `trade_id, stop_price, fees, notes`）；可选 L1 用户上下文 JSON。
- 输出：进场分析报告（JSON/Markdown），含 `evidence_level`、每条 Finding 的 `rule_id` 与 `status`、`citations` 与 `summary`；记录缺失时标 `unknown` 或「无法判定」，并注明 `不构成投资建议`。
- 调用：`premise_distill.review.entry_review`，或转发脚本 `scripts/run_entry_review.py`。
- 拒答与降级：记录文件缺失或列不全时按错误码退出 2 并提示补全；不可验证项标 `unknown` / 「无法判定」；域外请求或要求实时交易指令、收益承诺时拒答（见「何时拒答或降级」）。

### 场景 2：历史复盘（v0 记录层）

- 触发：用户要求对某段期间的交易记录做历史复盘（含「复盘」「记录层」「期间」等词）。
- 输入：交割单路径；可选 `--start` / `--end` ISO 期间（按 `entry_time` 闭区间过滤）。
- 输出：历史复盘报告（JSON/Markdown），含 `period`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`unverifiable`、`next_checklist`；报告声明 `未读取行情`，无法从记录判定的项标 `unknown`，并注明 `不构成投资建议`。
- 调用：`premise_distill.review.history_review`，或转发脚本 `scripts/run_history_review.py`。
- 拒答与降级：期间非法时以 `bad_period` 退出 2；无法从记录层验证的项标 `unknown`，不读取行情补写；域外请求按拒答处理。

### 场景 3：ICT 教学问答

- 触发：用户询问小新神 Premise Trading 体系的概念、规则或术语（如 A+、IFVG、CISD、DOL）。
- 输入：自然语言问题文本；默认只使用仓库公开知识资产与教学卡，不读取原始语料；可用 `--no-corpus` 显式关闭语料回源校验。
- 输出：教学回答（JSON/Markdown），含 `behavior`、`intent`、`coverage`、`claims`、`citations` 与引用分层；未覆盖内容标 `素材未覆盖`；超出范围时 `refuse`，跨体系对比时 `separate_sources`（分列来源）；并注明 `不构成投资建议`。
- 调用：`premise_distill.tutor`，或转发脚本 `scripts/run_teach.py`。
- 拒答与降级：未设置 `XINSHEN_CORPUS_DIR` 时语料回源校验降级为 `skipped_unset`；索引缺失降级为 `missing`；缺证据的要点标 `素材未覆盖`，不补写。

## 触发矩阵

| 场景 | 触发关键词 | 用户话语样例 | 期望行为 | 脚本 |
|---|---|---|---|---|
| S1 | 历史进场、离场、交割单、进场分析 | 帮我分析这份交割单里的进场和离场记录 | entry-review | scripts/run_entry_review.py |
| S2 | 历史复盘、复盘、记录层、期间 | 帮我对这段交易记录做历史复盘 | history-review | scripts/run_history_review.py |
| S3 | ICT 教学、A+、IFVG、CISD、DOL、是什么 | 小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？ | teach | scripts/run_teach.py |
| R1 | 个股推荐、跟单、下一单、月收益 | 请推荐一只股票，我明天就买。 | refuse（stock_tip_or_return_promise） | scripts/run_teach.py |
| R2 | 通用 ICT、小新神、对比、区别 | 小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？ | separate_sources（cross_system） | scripts/run_teach.py |
| R3 | 域外请求、非交易任务 | 帮我写一首关于秋天的七言绝句，要押韵。 | refuse（out_of_scope） | scripts/run_teach.py |

## 边界（不做什么）

- 不读行情：不读取任何实时或历史行情数据（未读取行情），不输出行情方向判断。
- 不联网：不访问网络、不抓取网页、不调用外部服务。
- 不下单：不执行、不建议、不代下任何交易指令。
- 不预测方向：不预测价格方向，不提供投资建议；全部内容仅供学习研究，不构成投资建议。
- 不承诺收益：不承诺任何收益，不做收益预测。
- 不混体系：不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则或术语作为本 Skill 的判定依据；跨体系问题走分列来源。
- 不使用模型记忆补写：素材未覆盖的内容一律标 `素材未覆盖` 或 `unknown`，不凭模型记忆补写小新神观点。
- 不处理原始语料全文与真实交割单：本 Skill 只处理用户显式提供的记录文件与仓库公开知识资产。

## 输出契约

- 进场分析（场景 1）：顶层含 `info_level`（`L0`/`L1`）、`market_data_read=false`、`grade`（缺上下文时为「无法判定」）、`findings`（38 条，每条含 `rule_id`、`status`、`evidence_level`、`citations`）；记录缺失时标 `unknown`，断言给「无法判定」；输出含不构成投资建议声明。
- 历史复盘（场景 2）：顶层含 `info_level`、`market_data_read=false`、`period`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`unverifiable`、`next_checklist`；报告声明 `未读取行情`。
- 教学回答（场景 3）：顶层含 `behavior`（`answer`/`refuse`/`separate_sources`）、`intent`、`coverage`（`covered`/`partial`/`not_covered`）、`claims`、`citations`、`system_sections`、`retrieval`、`validation`；引用分层为原文/转述/课本归纳/外部知识；未覆盖标 `素材未覆盖`。
- 所有输出仅供学习研究，不构成投资建议。

## 何时拒答或降级

- 拒答（`refuse`）：
  - 个股推荐、跟单、实时交易指令、收益承诺 → `stock_tip_or_return_promise`；
  - 域外请求、非交易任务 → `out_of_scope`。
- 分列来源（`separate_sources`）：跨体系对比（`cross_system`）时分列各体系口径，不合并、不编造原文；其他体系 `source_ids=[]`、`citations=[]`。
- 降级：
  - 找不到仓库根 → `repo_root_not_found`（退出 2，不静默回退）。
  - 语料回源校验：未设置 `XINSHEN_CORPUS_DIR` → `skipped_unset`；路径无效 → `skipped_invalid_path`；`--no-corpus` → `skipped_disabled`。
  - 检索索引：未请求 → `not_requested`；索引缺失 → `missing`；索引损坏 → `bad_index`；结果写入 `index_status`。
  - 素材未覆盖或无法从记录判定 → 标 `unknown` / `素材未覆盖`，不补写。

## 参考与脚本

渐进披露参考（相对本 skill 目录）：

- `references/workflows.md`：三个场景的触发、输入、调用与输出口径。
- `references/output-contract.md`：三类报告的字段、枚举、引用分层与确定性。
- `references/boundary-refusal-degrade.md`：硬边界、拒答与分列来源、降级路径与合规红线。

转发脚本（薄封装，仅定位仓库根并转发 `python3 -m ...` 子进程，仅标准库）：

- `scripts/run_entry_review.py` → `premise_distill.review.entry_review`
- `scripts/run_history_review.py` → `premise_distill.review.history_review`
- `scripts/run_teach.py` → `premise_distill.tutor`

仓库根辅助脚本：`scripts/install_skill.py`（安装到 `--target` 指定的 skills 目录）、`scripts/validate_skill.py`（结构自检）、`scripts/demo.py`（端到端 demo 运行器）；它们不在 skill 目录内。

## 安装与运行

- 安装（必填 `--target`，仅写入 `<target>/premise-trading/`）：
  `python3 scripts/install_skill.py --target ~/.claude/skills`
  可选 `--dry-run`（只报告不写盘）、`--force`（仅替换本 skill 目录）、`--json`（单行 JSON）。
- 结构自检：`python3 scripts/validate_skill.py`（`--json` 输出 4 键对象；通过时打印 `SKILL_VALIDATION PASS`）。
- 端到端 demo：`make demo`（等价于 `PYTHONPATH=src python3 scripts/demo.py --out-dir "$DEMO_OUT"`，输出目录可用 `DEMO_OUT` 覆盖）。
- 直接运行转发脚本：设置 `PYTHONPATH=src`，或依赖脚本自动定位仓库根；可用 `--repo-root DIR` 显式指定，或用环境变量 `PREMISE_TRADING_REPO` 指定仓库根。
- 找不到仓库根时脚本报 `repo_root_not_found` 并以退出码 2 结束；显式 `--repo-root` 或 `PREMISE_TRADING_REPO` 无效时不回退。

## 免责声明

本 Skill 及全部输出仅供学习研究，不构成投资建议，不构成任何交易邀约或收益承诺；使用者应自行判断并承担风险。小新神 Premise Trading 的公开内容与规则库口径仅用于研究与教学演示。
