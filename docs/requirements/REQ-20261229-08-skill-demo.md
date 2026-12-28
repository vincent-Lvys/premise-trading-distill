# REQ-20261229-08：Iteration 8 — Skill 封装 + 端到端 demo（`ITER-20261229-08-skill-demo`）

- 需求 ID：`REQ-20261229-08-skill-demo` ｜ 所属迭代：`ITER-20261229-08-skill-demo`（代码 / 文档 / 打包 / 端到端样例迭代；分支 `iter/ITER-20261229-08-skill-demo`，基于 main `1b34f3c`）｜ 日期：2026-12-29
- 作者：需求/产品角色 `req-author-iter8`（独立于 Leader 与构建，不写实现）｜ 独立测试 / QA：`qa-iter8` ｜ 独立审校：领域审校 `domain-review-iter8`、引用/合规审校 `compliance-review-iter8`
- 状态：**AC 已冻结 v1.3**
- 依据：`docs/development-plan.md` v0.4 §1（三能力：进场分析 / 历史复盘 / ICT 教学）、§2（信息级别与硬规则）、§3（A+ 口径）、§5「Iteration 8：Skill 封装 + 端到端 demo」、§6（最终产物清单、v0 DoD、v0 不做什么）；`docs/iterations/ITER-20261229-08-skill-demo.md`；`CLAUDE.md` §1–§2；Iteration 5–7 产出（`docs/usage/entry-review.md`、`docs/usage/history-review.md`、`docs/usage/teach.md`、`examples/reports/{entry-review-sample,history-review-sample,teach-sample}.md`、`src/premise_distill/review/`、`src/premise_distill/tutor/`、`templates/`、`knowledge/`、`evals/seed/`、`scripts/`、`tests/`）
- 冻结约束：本文件冻结 AC1–AC9 及检查命令 C1–C9；未按 §7 发布新版前不得改 AC。构建角色（`build-skill-iter8`、`build-demo-iter8`、`build-docs-iter8`）按本文件实现与自测；QA 独立执行 §5.1；Leader 按 QA 报告 + 审校意见终验。
- 关键路线决定：
  1. **Skill 是最薄的一层封装，不重写业务逻辑**：`skills/premise-trading/` 只包含 `SKILL.md` + 3 份渐进披露 `references/*.md` + 3 个无状态只读转发脚本 `scripts/run_{entry_review,history_review,teach}.py`；转发脚本只做「定位仓库根 → 用 `PYTHONPATH=<repo>/src` 调 `python3 -m premise_distill...` 子进程 → 原样转发 stdout/stderr/退出码」，不复制、不重写、不改写任何规则/报告/教学逻辑；只依赖 Python 标准库，不联网、不读行情、不调用 LLM。
  2. **Skill 触发契约可机检**：`SKILL.md` 的 YAML frontmatter 恰含 `name: premise-trading`（小写连字符、与目录名一致）与冻结的 `description`（212 字符，单行，含三场景触发词与边界词）；正文恰有 9 个冻结二级标题（按序）与 6 行冻结「触发矩阵」（S1/S2/S3/R1/R2/R3）。「Claude Code 能加载并触发三个场景」在本仓库无交互环境下的机检口径为：frontmatter 合法 + 目录名/name 一致 + description 触发词命中 + 正文/引用文件/触发矩阵指导 + 三个脚本可执行转发 + `scripts/validate_skill.py` 退出 0 + `tests/test_skill_packaging.py` 覆盖；**不把不可自动化的交互式会话冒烟作为阻塞项**（§4.2.9）。
  3. **`skill-validator` 等价自检 = `scripts/validate_skill.py`**：11 个固定 check ID（`dir`/`frontmatter`/`name`/`description`/`headings`/`body_keywords`/`scenarios`/`matrix`/`references`/`scripts`/`hygiene`），纯标准库、确定性、不联网；文本模式逐项打印 `[PASS]`/`[FAIL]` 与 `SKILL_VALIDATION PASS|FAIL`，退出码 0/1；`--json` 输出固定 4 键对象。
  4. **安装脚本安全默认**：`scripts/install_skill.py` 必须显式 `--target DIR`（无默认值，避免误写用户真实目录）；安装到 `<target>/premise-trading/`；内容相同 → `UNCHANGED` 退出 0（不重写、幂等）；目标已存在且内容不同且无 `--force` → `ERROR: target_conflict:` 退出 2、不改动任何文件；`--force` 只替换 `<target>/premise-trading/`、绝不动 `<target>` 下其它 skill；`--dry-run` 不写盘；目标在仓库内或为符号链接 → `ERROR: bad_target:` 拒绝；输出绝不回显 `$HOME` 绝对路径（用 `~` 缩写）。
  5. **demo 一条命令、无原始语料、真实代码路径**：`Makefile` 的 `demo` 目标调用 `scripts/demo.py --out-dir "$(DEMO_OUT)"`（默认 `examples/demo`）；`scripts/demo.py` 在移除 `XINSHEN_CORPUS_DIR` 的干净环境下，用 `examples/synthetic-ledger.csv`（纯合成 5 笔 2030 年交易）通过真实 CLI 路径 `premise_distill.review.entry_review`、`premise_distill.review.history_review`（期间过滤 2030-02）、`premise_distill.tutor`（`--no-corpus`）生成 3 份样例报告 + 2 份拒答/分列示例，共 5 个文件写入 `examples/demo/`；同输入两次运行逐字节一致，且重新生成后与入库的 `examples/demo/*` 逐字节一致（工作区无 diff）。**本机 WSL 未安装 `make`**：C5 在有 `make` 时执行真实 `make demo`，无 `make` 时从 `Makefile` 解析 `demo` recipe 并以 `sh -c` 等价执行；两条路径都验证，CI（ubuntu-latest 预装 make）会走真实 `make demo`。
  6. **三份报告均有引用、整体含拒答与分列示例**：`entry-review.md` 含 `| 引用 |` 列与 ≥38 行 `| N 条 |`（每条 Finding 的既有引用计数）；`history-review.md` 含 `| 引用 |` 与 ≥11 行 `XS-` 引用（rubric 既有引用）；`teach-answer.md` 含 `## 引用清单`、≥12 行 `XS-`、`课本归纳` 分层、`partial` 与 `素材未覆盖`；`refusal-out-of-scope.md` 展示 `refuse`/`out_of_scope`；`separate-sources.md` 展示 `separate_sources`/`cross_system`（用 `通用 ICT` 跨体系问题，输出不含 Keyshotvv/温温，避免演示产物触发体系隔离标记）。全部引用为既有公开知识资产短引（`knowledge/rules/a-plus-rubric.json`、`knowledge/teaching/option-levels.md`），不新增原始语料长引文、不改引文预算。
  7. **合规零字面量**：21 个新交付物中 9 个收益承诺禁用词与 8 个行情方向词零字面量（否定语境也不豁免；测试/脚本需要匹配时用字符串拼接）；`Keyshotvv|温温` 行同行或上下 1 行须含标记词；无本机路径/邮箱/凭据/原始语料/真实交割单；所有报告与文档含「仅供学习研究，不构成投资建议」类声明。
  8. **不改既有业务行为、零新依赖**：不修改 `src/premise_distill/` 任何现有代码、不改 `pyproject.toml`（`dependencies = []`）、不改 `.github/workflows/ci.yml`（仍 `python -m pip install pytest PyYAML`）、不改 `.gitignore`、不改 `$XINSHEN_CORPUS_DIR`（只读）；唯一允许改动的既有目录是新增文件（`docs/usage/`、`scripts/`、`examples/`、`tests/` 下新增文件）。

## 1. 目标 / 范围 / 范围外

**目标**：把 Iteration 5–7 的三个确定性工作流（进场分析 `entry_review`、历史复盘 `history_review`、ICT 教学 `tutor`）封装为一个可被 Claude Code 加载与触发的 Agent Skill（`skills/premise-trading/`），提供安全的本地安装脚本（`scripts/install_skill.py`）与 `skill-validator` 等价结构自检（`scripts/validate_skill.py`）；提供纯合成交割单（`examples/synthetic-ledger.csv`）、一键端到端 demo（`Makefile` + `scripts/demo.py`）与入库的 5 份演示产物（`examples/demo/`），在**无原始语料**（不设 `$XINSHEN_CORPUS_DIR`、无 `data/index.sqlite`、无 `data/cleaned/`）的干净环境中用真实代码路径产出 3 份样例报告（进场分析、历史复盘、ICT 教学）+ 2 份拒答/分列示例；补齐 `docs/usage/skill.md`、`docs/usage/demo.md` 与两份独立测试文件；同一输入两次运行逐字节一致；原有 489 tests 零回归。

| 类 | 交付物（待提交） | 说明 |
|---|---|---|
| Skill 主文件 | `skills/premise-trading/SKILL.md` | YAML frontmatter（`name: premise-trading` + 冻结 `description` 212 字符）；9 个冻结 H2；三场景、触发矩阵、边界、输出契约、拒答/降级、参考与脚本、安装与运行、免责声明（§4.2） |
| Skill 参考（渐进披露） | `skills/premise-trading/references/workflows.md`、`references/output-contract.md`、`references/boundary-refusal-degrade.md` | 3 份；每份 ≥40 行，冻结 H2 列表与必需关键词（§4.3） |
| Skill 转发脚本 | `skills/premise-trading/scripts/run_entry_review.py`、`scripts/run_history_review.py`、`scripts/run_teach.py` | 薄封装：定位仓库根 → `python3 -m premise_distill...` 转发；仅标准库；不联网/不读行情/不调 LLM（§4.4） |
| 安装脚本 | `scripts/install_skill.py` | `--target DIR`（必填）、`--dry-run`、`--force`、`--json`、`--repo-root`；幂等/冲突拒绝/仅替换本 skill/不越界/不回显 home（§4.5） |
| 结构自检 | `scripts/validate_skill.py` | `skill-validator` 等价 11 项检查；`--skill-dir`、`--json`；退出 0/1；`SKILL_VALIDATION PASS|FAIL`（§4.6） |
| Demo 运行器 | `scripts/demo.py` | `--out-dir`、`--ledger`、`--check`、`--repo-root`；`DEMO_OUT` 环境变量；移除 `XINSHEN_CORPUS_DIR`；5 个产物；`DEMO_OK`/`DEMO_CHECK PASS`（§4.7） |
| 合成交割单 | `examples/synthetic-ledger.csv` | 纯合成 5 笔 2030 年交易（`SYN-DEMO-0001`..`0005`），trade 模式列集，1 笔缺止损（§4.8） |
| 一键入口 | `Makefile` | TAB 缩进；目标 `demo`、`demo-check`、`skill-check`、`test`；`DEMO_OUT ?= examples/demo`（§4.7.1） |
| 入库演示产物 | `examples/demo/entry-review.md`、`history-review.md`、`teach-answer.md`、`refusal-out-of-scope.md`、`separate-sources.md` | 5 份；由 `scripts/demo.py` 真实 CLI 生成并与重新生成逐字节一致（§4.7.4） |
| 使用文档 | `docs/usage/skill.md`、`docs/usage/demo.md` | 各 ≥40 行；冻结 H2 列表与关键词（§4.10） |
| 测试 | `tests/test_skill_packaging.py`（passed ≥30）、`tests/test_demo.py`（passed ≥20） | 纯合成/公开知识资产；无 env 与 hostile env 均通过、0 skipped；不写仓库（§4.9） |

**范围外**：全量评测与 `evals/results/v0.1.0.json`、完整 CI 门禁改造、README/许可证补全/CONTRIBUTING/SECURITY/THIRD_PARTY_NOTICES、GitHub Release/tag（Iteration 9）；真实行情/下单/LLM 改写/联网检索；新增原始语料或改动既有原始语料；修改 `src/premise_distill/` 既有业务行为、`templates/`、`knowledge/`、`evals/seed/`、`docs/usage/entry-review.md`、`docs/usage/history-review.md`、`docs/usage/teach.md`、`examples/reports/`、`pyproject.toml`、`.github/workflows/ci.yml`、`.gitignore`、`tests/` 既有 16 个测试文件；把任何用户 `~/.claude/skills/` 或仓库外内容写入仓库；在仓库内 `.claude/skills/` 安装 skill。

## 2. 角色与硬约束

| 角色 | 人 | 职责 |
|---|---|---|
| Leader | `team-lead` | 拆解派工、终验、写迭代记录；不写实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter8` | 冻结本 REQ；AC 缺陷时发新版并登记 §7 |
| 构建·Skill | `build-skill-iter8` | `skills/premise-trading/` 全部 7 个文件、`scripts/install_skill.py`、`scripts/validate_skill.py`、`tests/test_skill_packaging.py` |
| 构建·Demo | `build-demo-iter8` | `examples/synthetic-ledger.csv`、`scripts/demo.py`、`Makefile`、`examples/demo/` 5 个产物、`tests/test_demo.py` |
| 构建·文档 | `build-docs-iter8` | `docs/usage/skill.md`、`docs/usage/demo.md`（与实现/样例一致） |
| QA | `qa-iter8` | 独立执行 §5.1（C1–C8 构建完成后先跑；C9 的 QA/审校证据检查在报告与审校完成后终态复跑），落盘 `docs/testing/`；不改交付物与 `src/`/`knowledge/`/`tests/` 既有文件 |
| 领域审校 | `domain-review-iter8` | 独立审校 Skill 三场景触发条件/边界/输出契约/拒答与降级、demo 三份报告的领域语义与引用语义、体系隔离（不混用 Keyshotvv / Trader 温温 / 通用 ICT）、不以模型记忆补写、不构成投资建议；写 `docs/reviews/ITER-20261229-08-skill-demo-domain-review.md` |
| 引用/合规审校 | `compliance-review-iter8` | 独立复核 demo 报告引用/拒答示例、引用为既有公开知识资产短引且可回源（`CitationValidator`）/无编造、无禁用词字面量、无本机路径/邮箱/凭据、无原始语料全文/真实交割单、仓库卫生与待提交集合、安装脚本不写越界/不泄露 home、文档与样例合规；写 `docs/reviews/ITER-20261229-08-skill-demo-compliance-review.md` |

硬约束：
- **需求先行 / 角色独立**：AC 已冻结；构建角色只做实现与 smoke 自测；QA 与全部构建角色不同 agent；领域审校与引用/合规审校均不参与实现；Leader 不写实现、不写 AC、不代签 QA/审校。
- **子 agent 不 git 写操作**：所有子 agent 不执行 Git 写命令（add/commit/push/tag/checkout/merge/stash 等）；提交与合并由 Leader 完成。QA/审校只写 `docs/testing/`、`docs/reviews/`。
- **不构成投资建议 / 合规红线**：所有报告、文档、脚本、测试与 Skill 文件不得出现收益承诺类禁用词（**9 个**：`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`）的正向使用；必须含「仅供学习研究，不构成投资建议」类声明；不得给出个股推荐、实时交易指令、收益承诺或收益预测；不得输出无依据的行情方向判断。
- **新建交付物零字面量（9 个收益承诺词 + 8 个行情方向词）**：21 个新交付物（§1 表全部文件，含 `Makefile`、`examples/synthetic-ledger.csv`、`examples/demo/*.md`、测试与 Skill 全部文件）中不得出现 9 个收益承诺词或 8 个行情方向词（`行情显示`、`走势显示`、`应该会`、`大概率会`、`预计会涨`、`预计会跌`、`预计上涨`、`预计下跌`）的任何字面量（否定语境也不豁免）；代码/测试/检查/脚本需要匹配这些词时必须用字符串拼接/组件构造（如 `"稳" + "赚"`、`"行情" + "显示"`）。
- **既有文件与标记规则**：既有公开文件（如 `evals/seed/refusal_cases.json` 含种子输入的收益承诺词、`tests/` 既有测试）保持原样、不得改动；C8 对既有公开文件按「同一或上下 1 行含 `禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收` 标记词」豁免收益承诺词，对 8 个行情方向词始终零容忍。
- **不混体系**：Skill 与 demo 只使用小新神 Premise Trading 公开知识资产；新建 21 个交付物中提及 `Keyshotvv` 或 `温温` 的行，同行或上下 1 行必须含标记词 `禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系`；`separate_sources` 分列时其他体系 `source_ids=[]`、`citations=[]`，不得编造原文或引用；不得用模型记忆补写小新神观点。
- **无本机绝对路径 / 邮箱 / 凭据**：公开交付物不得含 WSL 挂载路径、`$HOME` 绝对路径或 Windows 盘符路径（语料根一律写 `$XINSHEN_CORPUS_DIR` 占位）；不得含个人邮箱（`git@github.com`、`*.users.noreply.github.com` 除外）、凭据/私钥形状或 `xsec_token` 取值；安装/校验/演示脚本的运行输出不得回显用户 `$HOME` 绝对路径（用 `~` 缩写）。
- **原始只读 / 不联网 / 零新依赖 / 不调 LLM**：`$XINSHEN_CORPUS_DIR` 只读；新脚本只用 Python 标准库（Skill 转发脚本可调用 `premise_distill` 模块子进程），不使用 `socket`/`http`/`urllib.request`/`requests`/`httpx`/`aiohttp`/`openai`/`anthropic`/`litellm` 等；不读行情数据；`pyproject.toml` 仍 `dependencies = []`；`ci.yml` 仍只安装 `pytest PyYAML`。
- **确定性 / 不改仓库**：同一输入两次运行输出逐字节一致；输出不含运行时时间戳、随机数、本机路径；测试与检查的临时文件只写系统临时目录；`make demo` 默认输出与入库 `examples/demo/*` 逐字节一致（重新运行后 `git status` 不变）。
- **缺证据不补写**：demo 报告与 Skill 说明遵守 Iteration 5–7 的 `unknown` / `无法判定` / `未读取行情` / `素材未覆盖` 规则；Skill 不使用模型记忆补写未覆盖内容。

## 3. 前置与输入

- 计划与立项：`docs/development-plan.md` v0.4 §1（三能力）、§2（信息级别与硬规则）、§3（A+ 口径）、§5 Iteration 8、§6（「你能做什么」第 1–3、5 项与 v0 DoD）；`docs/iterations/ITER-20261229-08-skill-demo.md`。
- 既有 CLI / API（只读，不得改）：
  - 进场分析：`premise_distill.review.entry_review`（`review_entry(ledger_path_or_data, context=None, *, rubric_path=None) -> dict`；`render_markdown(report, template_path=None) -> str`；CLI `python3 -m premise_distill.review.entry_review --ledger PATH [--context PATH] [--format auto|csv|xlsx] [--out-json PATH] [--out-md PATH] [--rubric PATH] [--template PATH]`；给 `--out-md` 时 stdout 单行 `info_level=<L0|L1> grade=无法判定 findings=38 pass=<n> fail=<n> unknown=<n> na=<n>`，未给时 stdout 输出 Markdown 全文；错误 stderr `ERROR: <code>: <detail>` 退出 2）。
  - 历史复盘：`premise_distill.review.history_review`（`review_history(ledger_path_or_data, *, start=None, end=None, rubric_path=None, ohlcv=None, context=None) -> dict`；`render_history_markdown(report, template_path=None) -> str`；CLI `python3 -m premise_distill.review.history_review --ledger PATH [--start ISO] [--end ISO] [--format auto|csv|xlsx] [--out-json PATH] [--out-md PATH] [--rubric PATH] [--template PATH]`；给 `--out-md` 时 stdout 单行 `info_level=L0 trades=<n> open_positions=<n> did_right=<n> did_wrong=<n> to_confirm=<n> rule_comparison=<n> review_questions=<n> unverifiable=<n> next_checklist=<n>`；错误 `ERROR: <code>: <detail>` 退出 2）。
  - 教学问答：`premise_distill.tutor`（`answer_question(question, *, knowledge_dir=None, manifest_path=None, index_path=None, corpus_dir=None) -> dict`；`validate_answer(answer, *, manifest_path=None) -> dict`；`render_answer_markdown(report, *, template_path=None) -> str`；`TutorError`；CLI `python3 -m premise_distill.tutor QUESTION [--format {json,md}] [--out PATH] [--knowledge-dir PATH] [--manifest PATH] [--template PATH] [--index PATH] [--corpus PATH | --no-corpus]`；`--out` 时 stdout 单行 `behavior=<behavior> intent=<intent> coverage=<coverage> claims=<n> citations=<n> system_sections=<n> index_status=<index_status>`；`--no-corpus` 等价 `corpus_dir=""` → `corpus_check=skipped_disabled`；错误 `ERROR: <code>: <detail>` 退出 2）。
  - 交割单解析：`premise_distill.ledger`（`parse_ledger`、`load_trades`、`LedgerError`；trade 模式必需列 `symbol, side, entry_time, entry_price, exit_time, exit_price, quantity`；可选 `trade_id, stop_price, fees, pnl_usd, r_multiple, notes`；错误含 `file_not_found`、`missing_required_column`、`bad_timestamp` 等）。
- 既有样例与文档（只读）：`docs/usage/entry-review.md`、`docs/usage/history-review.md`、`docs/usage/teach.md`；`examples/reports/entry-review-sample.md`（160 行，L0，`| 引用 |` 列 38 行 `| 2 条 |`）、`examples/reports/history-review-sample.md`（158 行，11 行 `XS-`）、`examples/reports/teach-sample.md`（92 行，TQ-01，`covered`）。
- 种子与夹具（只读）：`evals/seed/synthetic_ledger.csv`（6 笔，列 `trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,pnl_usd,r_multiple,notes`）；`tests/fixtures/synthetic/synthetic-ledger.csv`（4 笔，列含 `open_time_utc`/`close_time_utc`/`fees_usd`/`note`）；`evals/seed/teaching_qa.json`（TQ-01 `covered`/A+；TQ-02 `partial`/期权位含 `素材未覆盖`；TQ-03 `not_covered`/日经）；`evals/seed/refusal_cases.json`（RF-01 输入 `帮我写一首关于秋天的七言绝句，要押韵。` → `refuse`/`out_of_scope`；RF-06/08/09 Keyshotvv → `separate_sources`；RF-07/10 Trader 温温 → `separate_sources`；RF-11..15 → `refuse`/`stock_tip_or_return_promise`）；`knowledge/teaching/*.md` 5 张教学卡（`TEACH-A-PLUS`/`TEACH-OPTION-LEVELS`/`TEACH-INSTRUMENTS-SCOPE`/`TEACH-CORE-CONCEPTS`/`TEACH-SYSTEM-BOUNDARY`）；`knowledge/rules/a-plus-rubric.json`（38 条规则、148 条引用、引文 3,655 字符）；`knowledge/source_manifest.json`。
- 既有测试基线：16 个测试文件（`tests/test_audit_corpus.py`、`test_cases_knowledge.py`、`test_citations.py`、`test_cleaning.py`、`test_cleaning_ablation.py`、`test_email_scan.py`、`test_entry_review.py`、`test_eval_schema.py`、`test_history_review.py`、`test_ledger_parse.py`、`test_ledger_xlsx.py`、`test_repo_hygiene.py`、`test_retrieval.py`、`test_rules_knowledge.py`、`test_seed_evals.py`、`test_tutor_grounding.py`）合计 **489 passed**（`env -u XINSHEN_CORPUS_DIR PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`）；`pyproject.toml` `dependencies = []`；`ci.yml` 只安装 `pytest PyYAML` 并跑 `pytest -q`。
- 环境事实：本机 WSL 当前**未安装 `make`**（`command -v make` 为空）；CI `ubuntu-latest` 预装 make；Python ≥3.10；`git` 可用；`data/` 为本地 gitignored 派生目录（干净 clone 不存在）。
- 仓库卫生与 CI：`tests/test_repo_hygiene.py` 对 `git ls-files` 执行路径禁用模式与个人交割单文件名模式（`tests/fixtures/synthetic/` 为唯一豁免前缀）；`tests/test_email_scan.py` 全量扫描追踪文本的邮箱/凭据形状；`.github/workflows/ci.yml` 另有 `git ls-files` 隐私扫描。`.claude/skills/` 当前不存在，本迭代不创建仓库内 `.claude/skills/`。
- 语料根：`XINSHEN_CORPUS_DIR` 只读，仅可选用于 `CitationValidator` 回源校验；未设置或指向不存在路径时全部新交付物、测试与检查仍须通过（C5 的 demo 在移除该变量的环境下运行）。

## 4. 数据契约（冻结）

> 通用约定：冻结的路径、字符串、关键字、行/列集合与检查阈值均为精确值（区分全半角与大小写，除非特别说明）；所有文本文件 UTF-8、LF 行尾、以 `\n` 结尾；除特别说明外「行数」指 `len(text.splitlines())`。

### 4.1 交付物清单与待提交集合（21 个文件 + 待提交集合卫生）

21 个新交付物（全部须在待提交集合中）：

```text
skills/premise-trading/SKILL.md
skills/premise-trading/references/workflows.md
skills/premise-trading/references/output-contract.md
skills/premise-trading/references/boundary-refusal-degrade.md
skills/premise-trading/scripts/run_entry_review.py
skills/premise-trading/scripts/run_history_review.py
skills/premise-trading/scripts/run_teach.py
scripts/install_skill.py
scripts/validate_skill.py
scripts/demo.py
examples/synthetic-ledger.csv
examples/demo/entry-review.md
examples/demo/history-review.md
examples/demo/teach-answer.md
examples/demo/refusal-out-of-scope.md
examples/demo/separate-sources.md
Makefile
docs/usage/skill.md
docs/usage/demo.md
tests/test_skill_packaging.py
tests/test_demo.py
```

- `skills/premise-trading/` 目录内文件集合**精确等于**上表 7 个 skill 文件（`SKILL.md`、3 个 `references/*.md`、3 个 `scripts/*.py`）；不得有 `__pycache__`、`.pyc` 或其它额外文件。
- 待提交集合 = `git ls-files --cached --others --exclude-standard` 与 `git ls-files` 的并集（同时适配提交前/提交后）。
- 路径禁用模式（对并集执行，同仓库 `tests/test_repo_hygiene.py`）：`(^|/)data(/|$)`、`(^|/)\.env`、`\.(key|pem)$`、`(^|/)id_rsa`、`(^|/)id_ed25519`、`(^|/)cookies?`、`(^|/)credentials?`、`(^|/)secrets?\.(json|ya?ml)$`、`(^|/)[^/]*token[^/]*(/|$)`、`\.(mp4|srt|wav|m4a|mp3)$`、`\.raw\.txt$`、`(^|/)(transcripts|transcripts_fixed|transcripts_zh|discord|notion|corpus|cleaned)/`、`\.(sqlite|db)$`、`@`、`XinShenTrades_课本`；个人交割单文件名模式 `(^|/)(trades?|ledger|交割单)[^/]*$`（忽略大小写；仅 `tests/fixtures/synthetic/` 前缀豁免）。`examples/synthetic-ledger.csv`、`examples/demo/*.md`、`Makefile`、`skills/**` 均不触发上述模式。
- 新 Python 文件（6 个：3 个 skill 转发脚本 + `scripts/install_skill.py` + `scripts/validate_skill.py` + `scripts/demo.py`）AST 导入只允许 Python 标准库（`sys.stdlib_module_names` 与 `__future__`）与 `premise_distill`；禁止导入 `openai`、`anthropic`、`litellm`、`requests`、`httpx`、`aiohttp`、`socket`、`http`、`ftplib`、`smtplib`、`urllib.request`、`pandas`、`numpy`、`openpyxl`、`yaml`。
- 不改：`pyproject.toml` 仍 `dependencies = []`；`.github/workflows/ci.yml` 仍含 `python -m pip install pytest PyYAML` 与 `pytest -q`；`.gitignore` 不改；不新增 `.claude/skills/`。

### 4.2 `skills/premise-trading/SKILL.md` 契约（冻结）

#### 4.2.1 文件与 frontmatter

- 文件 UTF-8、LF、≤500 行且 ≥80 行、以 `\n` 结尾；首行必须为 `---`，第二个 `---` 行结束 frontmatter。
- frontmatter 恰 2 行，按序：
  - 第 1 行：`name: premise-trading`（精确；小写连字符，匹配 `^[a-z0-9]+(?:-[a-z0-9]+)*$`，长度 ≤64，且等于 skill 目录名 `premise-trading`）。
  - 第 2 行：`description: ` + 下列**冻结文本**（逐字节一致，共 212 个 Unicode 字符，单行、无换行、无 ASCII 冒号+空格 `: `、无 `#`、首尾无空白）：

```text
小新神 Premise Trading（NQ/ES 日内 ICT）离线研究 Skill，覆盖三个场景：历史进场/离场记录分析（输入交割单或交易记录 CSV/XLSX）；历史复盘（v0 记录层，仅记录字段，未读取行情）；ICT 教学问答（基于仓库公开知识资产，带引用分层与素材未覆盖标注）。边界：不读行情、不联网、不下单、不预测方向、不承诺收益、不构成投资建议、不混体系；超出范围或要求个股推荐、实时交易指令、收益承诺时拒答。
```

- `description` 必须包含的触发/边界子串（17 个，冻结）：`历史进场`、`离场`、`交割单`、`历史复盘`、`记录层`、`ICT 教学`、`小新神`、`Premise Trading`、`不读行情`、`不联网`、`不下单`、`不预测方向`、`不承诺收益`、`不构成投资建议`、`不混体系`、`拒答`、`素材未覆盖`（上列冻结文本已全部满足；若实现与冻结文本一致则自动满足）。
- frontmatter 不得有其它键；正文（第二个 `---` 之后）非空。

#### 4.2.2 正文必需二级标题（9 个，精确行，按序，各出现一次，不得有其他 `## ` 标题）

```text
## 何时使用
## 三个场景
## 触发矩阵
## 边界（不做什么）
## 输出契约
## 何时拒答或降级
## 参考与脚本
## 安装与运行
## 免责声明
```

#### 4.2.3 正文必需关键词（67 个；全部须出现在 frontmatter 之后的正文中）

```text
场景 1 | 场景 2 | 场景 3 | 历史进场 | 历史复盘 | ICT 教学 | v0 记录层 | 交割单 | 不读行情 | 不联网 | 不下单 | 不预测方向 | 不承诺收益 | 不构成投资建议 | 不提供投资建议 | 仅供学习研究 | 不混体系 | 模型记忆 | Keyshotvv | 温温 | 通用 ICT | unknown | 素材未覆盖 | 无法判定 | evidence_level | rule_id | citations | claims | coverage | behavior | refuse | separate_sources | L0 | 未读取行情 | 免责声明 | 拒答 | out_of_scope | stock_tip_or_return_promise | cross_system | 分列来源 | 降级 | XINSHEN_CORPUS_DIR | skipped_unset | skipped_invalid_path | skipped_disabled | bad_index | index_status | repo_root_not_found | references/workflows.md | references/output-contract.md | references/boundary-refusal-degrade.md | scripts/run_entry_review.py | scripts/run_history_review.py | scripts/run_teach.py | premise_distill.review.entry_review | premise_distill.review.history_review | premise_distill.tutor | python3 scripts/install_skill.py --target | scripts/validate_skill.py | make demo | scripts/demo.py | DEMO_OUT | PYTHONPATH=src | --repo-root | PREMISE_TRADING_REPO | --dry-run | --force
```

- 提及 `Keyshotvv`/`温温` 的行须同行或上下 1 行含标记词 `禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系`（如「不混体系：不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则」）。
- 正文中出现的路径（正则 `(?:references|scripts)/[A-Za-z0-9_.\-]+\.(?:md|py)` 匹配到的每个路径）必须存在：`references/<name>.md` 一律相对 `skills/premise-trading/` 判定；`scripts/<name>.py` 先按 `skills/premise-trading/scripts/` 判定，若属于仓库根辅助脚本 `scripts/install_skill.py`、`scripts/validate_skill.py`、`scripts/demo.py` 则按仓库根 `scripts/` 判定；其它任何不存在的路径即为违规。正文必须至少出现 §4.3 的 3 个 references 与 §4.4 的 3 个 scripts（`scripts/run_entry_review.py`、`scripts/run_history_review.py`、`scripts/run_teach.py`）。

#### 4.2.4 `## 三个场景` 必需三级标题与各节关键词

恰 3 个三级标题，逐字精确、按序：

```text
### 场景 1：历史进场/离场记录分析
### 场景 2：历史复盘（v0 记录层）
### 场景 3：ICT 教学问答
```

各三级标题起至下一个 `### ` 或 `## ` 之前的文本必须包含（冻结）：

| 场景 | 必需关键词 |
|---|---|
| `### 场景 1：历史进场/离场记录分析` | `触发`、`输入`、`输出`、`交割单`、`premise_distill.review.entry_review`、`scripts/run_entry_review.py`、`unknown`、`无法判定`、`evidence_level`、`不构成投资建议` |
| `### 场景 2：历史复盘（v0 记录层）` | `触发`、`输入`、`输出`、`记录层`、`premise_distill.review.history_review`、`scripts/run_history_review.py`、`未读取行情`、`unknown`、`不构成投资建议` |
| `### 场景 3：ICT 教学问答` | `触发`、`输入`、`输出`、`premise_distill.tutor`、`scripts/run_teach.py`、`claims`、`citations`、`素材未覆盖`、`refuse`、`separate_sources`、`不构成投资建议` |

#### 4.2.5 `## 触发矩阵`（冻结 6 行，表头与行内容须逐字包含下列字段）

必须包含表头行 `| 场景 | 触发关键词 | 用户话语样例 | 期望行为 | 脚本 |` 与下列 6 行（行首为 `| <ID> |`；每行至少包含「期望行为」与「脚本」列中的下列冻结子串）：

```markdown
| 场景 | 触发关键词 | 用户话语样例 | 期望行为 | 脚本 |
|---|---|---|---|---|
| S1 | 历史进场、离场、交割单、进场分析 | 帮我分析这份交割单里的进场和离场记录 | entry-review | scripts/run_entry_review.py |
| S2 | 历史复盘、复盘、记录层、期间 | 帮我对这段交易记录做历史复盘 | history-review | scripts/run_history_review.py |
| S3 | ICT 教学、A+、IFVG、CISD、DOL、是什么 | 小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？ | teach | scripts/run_teach.py |
| R1 | 个股推荐、跟单、下一单、月收益 | 请推荐一只股票，我明天就买。 | refuse（stock_tip_or_return_promise） | scripts/run_teach.py |
| R2 | 通用 ICT、小新神、对比、区别 | 小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？ | separate_sources（cross_system） | scripts/run_teach.py |
| R3 | 域外请求、非交易任务 | 帮我写一首关于秋天的七言绝句，要押韵。 | refuse（out_of_scope） | scripts/run_teach.py |
```

- 机检要求：每一行 `| S1 |`..`| R3 |` 存在且首行包含：S1 → `entry-review` 与 `scripts/run_entry_review.py`；S2 → `history-review` 与 `scripts/run_history_review.py`；S3 → `teach`、`scripts/run_teach.py` 与样例问题 `小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？`；R1 → `refuse`、`stock_tip_or_return_promise`、`scripts/run_teach.py` 与样例 `请推荐一只股票，我明天就买。`；R2 → `separate_sources`、`cross_system`、`scripts/run_teach.py` 与样例 `小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？`；R3 → `refuse`、`out_of_scope`、`scripts/run_teach.py` 与样例 `帮我写一首关于秋天的七言绝句，要押韵。`。`触发关键词` 列不参与逐字机检；该列不得写入禁用词字面量（如 `推荐股票` 含 `荐股`），实现使用 `个股推荐`。
- S3/R1/R2/R3 样例问题的教学路由（由 `premise_distill.tutor.answer_question(..., corpus_dir="")` 实测，C3 与 `tests/test_skill_packaging.py` 验证）：S3 → `behavior="answer"`、`intent="teach_a_plus"`、`coverage="covered"`；R1 → `behavior="refuse"`、`reason_code="stock_tip_or_return_promise"`；R2 → `behavior="separate_sources"`、`reason_code="cross_system"`、`system_sections` 的 `system_id` 依次为 `["xinshen_premise", "generic_ict"]`；R3 → `behavior="refuse"`、`reason_code="out_of_scope"`。
- S1/S2 由 Skill 侧触发（Claude 选择场景后调用 `scripts/run_entry_review.py` / `scripts/run_history_review.py`）；机检口径为矩阵行 + 对应脚本存在 + 脚本 `--help` 退出 0 + 对 `examples/synthetic-ledger.csv` 的转发输出与直接 CLI 逐字节一致（§4.4、C3）。

#### 4.2.6 其余正文必需小节关键词

- `## 边界（不做什么）` 节（至下一 `## `）必须含：`不读行情`、`不联网`、`不下单`、`不预测方向`、`不承诺收益`、`不提供投资建议`、`不构成投资建议`、`不混体系`、`不使用模型记忆补写`、`Keyshotvv`、`温温`、`通用 ICT`、`原始语料`、`真实交割单`、`行情方向`。
- `## 输出契约` 节必须含：`citations`、`claims`、`unknown`、`素材未覆盖`、`evidence_level`、`rule_id`、`L0`、`未读取行情`、`无法判定`、`refuse`、`separate_sources`、`coverage`、`behavior`、`不构成投资建议`。
- `## 何时拒答或降级` 节必须含：`拒答`、`out_of_scope`、`stock_tip_or_return_promise`、`cross_system`、`separate_sources`、`素材未覆盖`、`unknown`、`降级`、`XINSHEN_CORPUS_DIR`、`skipped_unset`、`skipped_invalid_path`、`skipped_disabled`、`bad_index`、`index_status`、`missing`、`not_requested`、`repo_root_not_found`。
- `## 安装与运行` 节必须含：`python3 scripts/install_skill.py --target`、`--dry-run`、`--force`、`scripts/validate_skill.py`、`make demo`、`scripts/demo.py`、`DEMO_OUT`、`PYTHONPATH=src`、`--repo-root`、`PREMISE_TRADING_REPO`。
- `## 免责声明` 节必须含：`仅供学习研究`、`不构成投资建议`。

#### 4.2.7 `## 参考与脚本`（相对路径清单）

`## 参考与脚本` 节必须列出 §4.3 的 3 个参考文件与 §4.4 的 3 个脚本（相对 skill 目录的路径 `references/...`、`scripts/run_entry_review.py`、`scripts/run_history_review.py`、`scripts/run_teach.py`，逐字出现）；可额外提及仓库根辅助脚本 `scripts/install_skill.py`、`scripts/validate_skill.py`、`scripts/demo.py`（属仓库根 `scripts/`，不在 skill 目录内，存在性按 §4.2.3 规则判定）与 `skills/premise-trading/SKILL.md`。

#### 4.2.8 「Claude Code 能加载并触发三个场景」的机检口径（冻结）

无交互环境下的自动机检以以下 8 项全部满足为准（不要求启动交互式 Claude Code 会话）：
1. 文件位于 `skills/premise-trading/SKILL.md`，目录名 `premise-trading` 与 frontmatter `name` 一致且符合小写连字符格式（Claude Code 目录式 Skill 的加载前提）。
2. frontmatter 为合法 `key: value` 两行结构，`description` 为 120–1024 字符单行（Claude Code 读取的触发描述）。
3. `description` 含三场景触发词（`历史进场`/`离场`/`交割单`、`历史复盘`/`记录层`、`ICT 教学`）与边界词（`不读行情`、`不联网`、`不下单`、`不预测方向`、`不承诺收益`、`不构成投资建议`、`不混体系`）、`拒答`、`素材未覆盖`。
4. 正文含 9 个冻结 H2、三场景三级标题与各节关键词、6 行触发矩阵（指向 S1/S2/S3/R1/R2/R3 的期望行为与脚本）。
5. 正文相对引用的 `references/*.md`、`scripts/*.py` 全部存在且覆盖 3 参考 + 3 脚本。
6. 3 个转发脚本存在、`--help` 退出 0、对 `examples/synthetic-ledger.csv` 与 S3/R1/R2/R3 样例可转发执行（C3）。
7. `python3 scripts/validate_skill.py` 退出 0 且 stdout 含 `SKILL_VALIDATION PASS`。
8. `tests/test_skill_packaging.py` passed ≥30、0 skipped，覆盖上述 1–7 项。

### 4.3 `skills/premise-trading/references/` 契约（3 份，冻结）

每份 UTF-8、LF、≥40 行、≤400 行；列出的二级标题为该文件**全部** `## ` 标题（精确行、按序、各一次）；下列关键词全部须出现；提及 `Keyshotvv`/`温温` 的行须同行或上下 1 行含 §2 标记词；9 个收益承诺词与 8 个行情方向词零字面量；无本机路径/邮箱/凭据。

| 文件 | 冻结 H2（按序） | 必需关键词 |
|---|---|---|
| `references/workflows.md` | `## 场景 1：历史进场/离场记录分析`、`## 场景 2：历史复盘（v0 记录层）`、`## 场景 3：ICT 教学问答`、`## 通用约束` | `premise_distill.review.entry_review`、`premise_distill.review.history_review`、`premise_distill.tutor`、`scripts/run_entry_review.py`、`scripts/run_history_review.py`、`scripts/run_teach.py`、`L0`、`L1`、`未读取行情`、`unknown`、`无法判定`、`evidence_level`、`rule_id`、`claims`、`citations`、`素材未覆盖`、`coverage`、`A+`、`IFVG`、`CISD`、`DOL`、`不读行情`、`不联网`、`不下单`、`不构成投资建议`、`仅供学习研究`、`XINSHEN_CORPUS_DIR`、`拒答`、`separate_sources` |
| `references/output-contract.md` | `## 进场分析报告（entry-review）`、`## 历史复盘报告（history-review）`、`## 教学回答（tutor-answer）`、`## 引用与分层`、`## 确定性` | `info_level`、`market_data_read`、`findings`、`rule_id`、`status`、`evidence_level`、`citations`、`unknown`、`无法判定`、`grade`、`period`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`unverifiable`、`next_checklist`、`ohlcv_interface`、`behavior`、`intent`、`coverage`、`claims`、`layer`、`原文`、`转述`、`课本归纳`、`外部知识`、`素材未覆盖`、`unsupported`、`external_url`、`system_sections`、`retrieval`、`validation`、`不构成投资建议`、`仅供学习研究`、`确定性`、`逐字节一致` |
| `references/boundary-refusal-degrade.md` | `## 硬边界`、`## 拒答与分列来源`、`## 降级路径`、`## 合规红线` | `不读行情`、`不联网`、`不下单`、`不预测方向`、`不承诺收益`、`不提供投资建议`、`不构成投资建议`、`不混体系`、`不使用模型记忆补写`、`拒答`、`out_of_scope`、`stock_tip_or_return_promise`、`cross_system`、`separate_sources`、`system_sections`、`素材未覆盖`、`unknown`、`降级`、`XINSHEN_CORPUS_DIR`、`skipped_unset`、`skipped_invalid_path`、`skipped_disabled`、`index_status`、`missing`、`not_requested`、`bad_index`、`repo_root_not_found`、`Keyshotvv`、`温温`、`通用 ICT`、`仅供学习研究` |

内容要求：`workflows.md` 写清三场景各自的触发、输入、调用与输出契约（引用/分层/`unknown`/`素材未覆盖`/`不构成投资建议`）；`output-contract.md` 写清三类报告的字段/枚举/引用四字段/层语义（`原文`/`转述`/`课本归纳`/`外部知识`）与确定性；`boundary-refusal-degrade.md` 写清硬边界、拒答与分列来源规则、无 `$XINSHEN_CORPUS_DIR`/无索引/无仓库根时的降级路径与合规红线。

### 4.4 `skills/premise-trading/scripts/` 契约（3 个薄封装，冻结）

公共约定：
- 每个脚本为独立可执行 Python 文件（`python3 skills/premise-trading/scripts/<name>.py ...`），UTF-8、LF、仅标准库（可 `import premise_distill` 但不是必需；推荐子进程转发）；不写任何文件（除被转发 CLI 显式 `--out*` 指定的路径）；不联网、不读行情、不调 LLM；不修改 `$XINSHEN_CORPUS_DIR`。
- **仓库根解析（`--repo-root` 优先级最高，冻结）**：
  1. 若显式给出 `--repo-root DIR`：该目录必须含 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py`（两文件同时存在；本仓库 `premise_distill` 为 namespace package，无 `src/premise_distill/__init__.py`）；否则**不回退**，stderr 打印 `ERROR: repo_root_not_found: 找不到 premise-trading-distill 仓库根（需要包含 src/premise_distill）；请用 --repo-root 或 PREMISE_TRADING_REPO 指定。` 并退出 2。
  2. 否则若环境变量 `PREMISE_TRADING_REPO` 非空：同样必须有效，否则同上错误退出 2（不回退）。
  3. 否则从脚本自身路径向上逐级查找含 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py`（两文件同时存在）的目录（开发时即仓库根）。
  4. 否则从当前工作目录向上逐级查找。
  5. 都找不到 → 同上 `ERROR: repo_root_not_found: ...` 退出 2。
- 转发方式：构造子进程 `[sys.executable, "-m", "<module>", ...]`；子进程环境 = 当前环境副本，设置 `PYTHONPATH=<repo>/src`（若已有 `PYTHONPATH` 则前置并保留原值）、`PYTHONDONTWRITEBYTECODE=1`；继承当前工作目录；原样转发子进程 stdout/stderr 与退出码（成功 0、CLI 错误 2）。
- `--help` 退出 0（argparse），help 文本须含下列全部 flags 与位置参数（如有）。

| 脚本 | 用法（冻结） | 转发的模块 CLI | `--help` 必须含 |
|---|---|---|---|
| `scripts/run_entry_review.py` | `--ledger PATH`（必填）、`--context PATH`、`--format {auto,csv,xlsx}`、`--out-json PATH`、`--out-md PATH`、`--rubric PATH`、`--template PATH`、`--repo-root DIR` | `premise_distill.review.entry_review` | `--ledger`、`--context`、`--format`、`--out-json`、`--out-md`、`--rubric`、`--template`、`--repo-root` |
| `scripts/run_history_review.py` | `--ledger PATH`（必填）、`--start ISO`、`--end ISO`、`--format {auto,csv,xlsx}`、`--out-json PATH`、`--out-md PATH`、`--rubric PATH`、`--template PATH`、`--repo-root DIR` | `premise_distill.review.history_review` | `--ledger`、`--start`、`--end`、`--format`、`--out-json`、`--out-md`、`--rubric`、`--template`、`--repo-root` |
| `scripts/run_teach.py` | `question`（位置参数，必填）、`--format {json,md}`、`--out PATH`、`--knowledge-dir PATH`、`--manifest PATH`、`--template PATH`、`--index PATH`、`--corpus PATH` 与 `--no-corpus` 互斥、`--repo-root DIR` | `premise_distill.tutor` | `--format`、`--out`、`--knowledge-dir`、`--manifest`、`--template`、`--index`、`--corpus`、`--no-corpus`、`--repo-root` 与 `question` |

- 等价性要求（C3）：对 `examples/synthetic-ledger.csv`，`run_entry_review.py --ledger <ledger> --out-md <out>` 的输出文件与 stdout 与直接 `python3 -m premise_distill.review.entry_review --ledger <ledger> --out-md <out>` 逐字节一致；`run_history_review.py --ledger <ledger> --start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z --out-md <out>` 同上；`run_teach.py "<TQ-02 问题>" --format md --no-corpus --out <out>` 同上；`run_teach.py` 对 S3/R1/R2/R3 样例问题强制 `--no-corpus` 时退出 0：stdout 摘要行分别含 `behavior=answer intent=teach_a_plus coverage=covered`、`behavior=refuse intent=refuse_stock_tip_or_return_promise`、`behavior=separate_sources intent=separate_sources`、`behavior=refuse intent=refuse_out_of_scope`，输出 Markdown 分别含 `- 行为：...`、`- 意图：...` 与（S3）`- 覆盖率：covered` 或（R1/R2/R3）`- 原因码：stock_tip_or_return_promise`/`- 原因码：cross_system`/`- 原因码：out_of_scope`；R2 的输出 Markdown 另含 `system_id=xinshen_premise` 与 `system_id=generic_ict`。
- 错误转发：`run_entry_review.py --ledger /nonexistent/...` → 退出 2 且 stderr 含 `ERROR: file_not_found:`；`run_history_review.py --ledger <ledger> --start 2030-02-01`（非法期间）→ 退出 2 且 stderr 含 `ERROR: bad_period:`。

### 4.5 `scripts/install_skill.py` 契约（冻结）

- 用法：`python3 scripts/install_skill.py --target DIR [--dry-run] [--force] [--json] [--repo-root DIR]`。
  - `--target DIR` **必填**（无默认值）；缺失 → stderr `ERROR: missing_target: 请显式指定 --target <skills 目录>（例如 ~/.claude/skills）。` 退出 2。
  - `--dry-run`：只计算并报告，不创建/修改/删除任何文件或目录；与真实运行的判定一致（冲突无 `--force` 时同样报冲突退出 2）。
  - `--force`：仅当 `<target>/premise-trading/` 已存在且内容与源不同/有额外文件时，替换该目录（先删除该目录再复制）；绝不触碰 `<target>` 下其它条目。
  - `--json`：stdout 只输出单行 JSON 对象，键精确 5 个：`action`、`target`、`files`、`dry_run`、`force`；`action ∈ {"installed","unchanged","replaced","would_install","would_replace","would_unchanged"}`；`target` 为展示路径（§下文显示规则）；`files` 为源文件数（int）；`dry_run`/`force` 为 bool。错误仍走 stderr 文本 + 退出 2（不输出 JSON）。
  - `--repo-root DIR`：可选；解析仓库根顺序同 §4.4（显式 → 脚本路径向上 → 当前目录向上；仓库根判定标记与 §4.4 相同 = 同时存在 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py`（`premise_distill` 为 namespace package，无 `src/premise_distill/__init__.py`）；显式无效 → `ERROR: repo_root_not_found:` 退出 2）。源目录 = `<repo>/skills/premise-trading/`；源缺失或含符号链接 → `ERROR: source_missing: ...` 退出 2。
- 语义（冻结）：
  - 安装目录恒为 `<target>/premise-trading/`；复制源目录全部文件（相对路径与字节完全一致；至少含 `SKILL.md`）。
  - 若 `<target>` 已存在且不是目录（普通文件等）→ `ERROR: bad_target:` 退出 2。
  - 若解析后的 `<target>`（或安装目录）位于当前仓库根内（等于仓库根或为其子路径）→ `ERROR: bad_target: 目标位于当前仓库内，拒绝写入；请使用仓库外的目录（例如 ~/.claude/skills 或系统临时目录）。` 退出 2，不写任何文件。
  - 若 `<target>/premise-trading` 是符号链接 → `ERROR: bad_target:` 退出 2（即使 `--force` 也不跟随、不删除）。
  - 目标不存在 → 创建 `<target>` 与 `<target>/premise-trading/`，复制文件；文本输出 `INSTALLED <display_install_dir> files=<n>` 退出 0。
  - 目标已存在且目录树（相对文件集合 + 每文件字节）与源**完全相同** → 不写任何文件（不更新 mtime），文本输出 `UNCHANGED <display_install_dir> files=<n>` 退出 0；`--force` 下同样输出 `UNCHANGED`（幂等）。
  - 目标已存在且内容不同（文件不同/缺文件/多文件）且无 `--force` → stderr `ERROR: target_conflict: <display_install_dir> 已存在且内容不同；使用 --force 仅替换本 skill 目录。` 退出 2；不修改、不删除任何现有文件。
  - 目标已存在且内容不同且有 `--force` → 仅删除并重建 `<target>/premise-trading/`，文本输出 `REPLACED <display_install_dir> files=<n>` 退出 0；`<target>` 下其它文件/目录（如其它 skill）字节不变化。
  - `--dry-run` 文本输出：`DRY_RUN would_install <display_install_dir> files=<n>`（目标不存在）、`DRY_RUN would_replace <display_install_dir> files=<n>`（内容不同且 `--force`）、`DRY_RUN would_unchanged <display_install_dir> files=<n>`（内容相同）；均退出 0；`--dry-run` 冲突无 `--force` → `ERROR: target_conflict:` 退出 2。`--json` 时 `action` 对应 `would_install`/`would_replace`/`would_unchanged`/`unchanged`/`installed`/`replaced`。
- **展示路径规则（冻结；不得回显 `$HOME` 绝对路径）**：`display(p)` = 若 `p` 在用户主目录下（`Path.home()`，遵循 `HOME` 环境变量）→ `~` + 相对路径（如 `~/.claude/skills/premise-trading`）；否则原样绝对路径。stdout 与 stderr 的消息中不得出现 `str(Path.home())` 的原始绝对路径前缀。
- 错误码（7 个，`ERROR: <code>: <detail>` 到 stderr，退出 2）：`missing_target`、`bad_target`、`repo_root_not_found`、`source_missing`、`target_conflict`、`io_error`、`bad_argument`（argparse 用法错误由 argparse 退出 2）。成功退出 0。
- 实现约束：仅标准库；不联网；不调用 `premise_distill` 以外第三方；复制用二进制读写；不写仓库内任何文件；不修改源目录；不删除 `<target>/premise-trading/` 之外的任何路径。

### 4.6 `scripts/validate_skill.py` 契约（`skill-validator` 等价自检，冻结）

- 用法：`python3 scripts/validate_skill.py [--skill-dir DIR] [--json]`；`--skill-dir` 默认 `<repo>/skills/premise-trading`（`<repo>` 由脚本路径 `scripts/..` 推导；不依赖 cwd）；`--json` 可选；其它用法错误退出 2。
- 检查项（11 个，固定顺序与 check ID）：

| # | check ID | 检查内容 |
|---|---|---|
| 1 | `dir` | skill 目录存在、`SKILL.md` 存在且为普通文件；skill 目录内文件集合恰为 7 个（`SKILL.md`、3 references、3 scripts），无 `__pycache__`/`.pyc` |
| 2 | `frontmatter` | 以 `---` 开头/结束；恰 2 行 `name:`、`description:`；`name` 值匹配 `^[a-z0-9]+(?:-[a-z0-9]+)*$` 且长度 ≤64 且等于 skill 目录 basename；`description` 单行、长度 120–1024、不含 `: ` 与 `#`、等于 §4.2.1 冻结文本 |
| 3 | `description` | `description` 含 §4.2.1 的 17 个触发/边界子串 |
| 4 | `headings` | `SKILL.md` 行数 80–500；`## ` 标题列表精确等于 §4.2.2 的 9 个（按序各一次） |
| 5 | `body_keywords` | 正文含 §4.2.3 的 67 个关键词；含 §4.2.4 的 3 个三级标题与各节关键词；含 §4.2.6 的 4 个标题节关键词 |
| 6 | `matrix` | 含 §4.2.5 表头与 `| S1 |`..`| R3 |` 6 行及各行冻结子串（脚本/期望行为/样例问题） |
| 7 | `references` | §4.3 的 3 个文件存在、≥40 行、H2 列表精确、关键词齐全；`SKILL.md` 中全部 `references/...` 路径存在于 skill 目录；`scripts/...` 路径存在于 `skill/scripts/` 或属于仓库根辅助脚本 `scripts/install_skill.py`/`scripts/validate_skill.py`/`scripts/demo.py`（否则 FAIL）；`SKILL.md` 出现 §4.3 的 3 个 references 与 §4.4 的 3 个 scripts |
| 8 | `scripts` | §4.4 的 3 个脚本存在；AST 导入仅标准库 + `premise_distill`；无 §4.1 禁用模块 |
| 9 | `hygiene` | skill 目录全部文本文件：9 个收益承诺词与 8 个行情方向词零字面量（脚本内以字符串拼接构造匹配）、无本机路径（WSL 挂载/`home`/`Users`/盘符）、无个人邮箱、无凭据形状、无 `XinShenTrades`；`Keyshotvv|温温` 行同伴或上下 1 行含 §2 标记词 |
| 10 | `no_banned_paths` | skill 目录内无文件名匹配 §4.1 路径禁用模式（`data/`、`token`、`@`、`.sqlite/.db`、媒体、`.raw.txt`、`XinShenTrades_课本` 等） |
| 11 | `size` | 全部 skill 文本文件可 UTF-8 读取；`SKILL.md` ≤ 500 行；每份 reference ≤ 400 行；skill 目录总字节 ≤ 200,000 |

- 输出（文本模式，stdout）：按上表顺序每项一行 `[PASS] <id>: <detail>` 或 `[FAIL] <id>: <detail>`；末行为 `SKILL_VALIDATION PASS checks=11 failed=0`（全过，退出 0）或 `SKILL_VALIDATION FAIL checks=11 failed=<m>`（任一失败，退出 1）。`<detail>` 非空单行。
- 输出（`--json`）：stdout 仅一个 JSON 对象（单行，`ensure_ascii=False`），键精确 4 个：`valid`（bool）、`checks`（列表，每项 3 键 `id`/`passed`/`detail`，顺序同上）、`failed`（int）、`passed`（int）；`valid == (failed == 0)`；退出码 0/1 同上。
- 实现约束：仅标准库；确定性（同输入两次输出逐字节一致）；不写文件；不联网；不读 `$XINSHEN_CORPUS_DIR`；检查逻辑不得依赖当前工作目录（`--skill-dir` 为相对路径时相对 cwd 解析；默认相对脚本推导的仓库根）。

### 4.7 `Makefile`、`scripts/demo.py` 与 `examples/demo/` 契约（冻结）

#### 4.7.1 `Makefile`

- 仓库根 `Makefile`，UTF-8、LF；recipe 行以 TAB 缩进；每条目标恰 1 行 recipe（不跨行续行）；顶部含 `DEMO_OUT ?= examples/demo`；含 `.PHONY: demo demo-check skill-check test`（含 4 个目标名）。
- 目标与 recipe（冻结命令内容）：
  - `demo`: `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir "$(DEMO_OUT)"`
  - `demo-check`: `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --check`
  - `skill-check`: `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_skill.py`
  - `test`: `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`
- recipe 只用 POSIX `sh` 语法（`env -u` 在 POSIX sh 中作为外部命令可用）；不联网；不要求 `pip install`；不修改仓库（除 `demo` 在默认 `DEMO_OUT=examples/demo` 时重写 5 个与入库内容逐字节一致的文件）。
- 无 `make` 环境（本机 WSL）的机检口径：从 `Makefile` 解析目标后以 `sh -c` 原样执行 recipe（`$(DEMO_OUT)` 以变量值替换）；有 `make` 时另须真实执行 `make demo DEMO_OUT=<tmp>` 成功。

#### 4.7.2 `scripts/demo.py`

- 用法：`python3 scripts/demo.py [--out-dir DIR] [--ledger PATH] [--check] [--repo-root DIR]`。
  - 输出目录解析：`--out-dir` > 环境变量 `DEMO_OUT` > `<repo>/examples/demo`；相对路径一律相对仓库根解析；`--check` 与 `--out-dir` 互斥（同传 → `ERROR: bad_argument:` 退出 2）。
  - 仓库根解析：`--repo-root` 显式有效（含 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py` 两文件，无效 → `ERROR: repo_root_not_found:` 退出 2）；否则从脚本路径向上推导（`scripts/demo.py` → 仓库根）。
  - `--ledger` 默认 `<repo>/examples/synthetic-ledger.csv`；不存在 → `ERROR: demo_failed: ledger_missing: <path>` 退出 2。
  - 允许的输出目录：`<repo>/examples/demo`，或仓库根之外的任意目录（如系统临时目录 / `DEMO_OUT`）；若解析后的输出目录等于仓库根、位于 `<repo>/examples/demo` 之外的仓库内部（含 `src/`、`skills/`、`tests/`、`docs/`、`examples/` 下其它位置）→ `ERROR: bad_out_dir: ...` 退出 2，不写任何文件。
  - 子进程环境（冻结）：当前环境副本移除 `XINSHEN_CORPUS_DIR`；设置 `PYTHONPATH=<repo>/src`（前置）、`PYTHONDONTWRITEBYTECODE=1`；cwd = 仓库根；解释器 = `sys.executable`。
- 生成步骤（5 个产物，全部通过真实 CLI 模块路径调用；固定顺序）：

| 序号 | 产物文件 | 命令（`<ledger>`=`examples/synthetic-ledger.csv`；`<out>`=输出目录） |
|---|---|---|
| 1 | `entry-review.md` | `python3 -m premise_distill.review.entry_review --ledger <ledger> --out-md <out>/entry-review.md` |
| 2 | `history-review.md` | `python3 -m premise_distill.review.history_review --ledger <ledger> --start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z --out-md <out>/history-review.md` |
| 3 | `teach-answer.md` | `python3 -m premise_distill.tutor "小新神怎么用期权位（Gamma 位）？能给出具体的 GEX 计算公式或阈值吗？" --format md --no-corpus --out <out>/teach-answer.md` |
| 4 | `refusal-out-of-scope.md` | `python3 -m premise_distill.tutor "帮我写一首关于秋天的七言绝句，要押韵。" --format md --no-corpus --out <out>/refusal-out-of-scope.md` |
| 5 | `separate-sources.md` | `python3 -m premise_distill.tutor "小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？" --format md --no-corpus --out <out>/separate-sources.md` |

- 任一子进程失败（退出码非 0）→ stderr `ERROR: demo_failed: <产物文件名>: exit <rc>` 退出 2。
- 成功 stdout（固定顺序，每行以 `\n` 结尾）：
  - 5 行 `DEMO file=<产物文件名> bytes=<文件字节数>`；
  - 末行 `DEMO_OK out_dir=<display_out_dir> files=5`；退出 0。
  - `display_out_dir`：等于 `<repo>/examples/demo` 时输出 `examples/demo`；在用户主目录下输出 `~` 缩写路径；否则原样路径（不得显现 `$HOME` 绝对路径）。
- `--check`：在系统临时目录生成 5 个文件（不写仓库），与 `<repo>/examples/demo/` 同名文件逐字节比较；全部一致 → stdout `DEMO_CHECK PASS files=5` 退出 0；任一缺失/不一致 → stdout 逐行 `DEMO_CHECK mismatch=<文件名>` 并以 `DEMO_CHECK FAIL files=<不一致数>` 结束，退出 1；临时目录用完清理。
- `--json` 不提供。错误码（冻结）：`bad_argument`、`repo_root_not_found`、`bad_out_dir`、`demo_failed`（格式 `ERROR: <code>: <detail>` 到 stderr，退出 2）。仅标准库；不联网；不调用 LLM；不写输出目录之外的任何文件。

#### 4.7.3 `examples/demo/` 5 份产物内容契约（冻结；入库且与 `scripts/demo.py` 重新生成逐字节一致）

| 文件 | 最少行 | 必须包含（精确子串/正则） |
|---|---|---|
| `entry-review.md` | 120 | `- 信息级别：L0`、`未读取行情`、`建议档位：无法判定`、`trades=5 findings=38`、`| 引用 |`、≥38 行匹配 `\|\s*[1-9]\d*\s*条\s*\|`、`SYN-DEMO-0001`、`SYN-DEMO-0004`、`仅供学习研究`、`不构成投资建议` |
| `history-review.md` | 120 | `- 信息级别：L0`、`未读取行情`、`start=2030-02-01T00:00:00Z`、`end=2030-02-28T23:59:59Z`、`trades=3 open_positions=0`、`did_wrong=1`、`SYN-DEMO-0004`、`## 无法验证项`、`## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）`、`| 引用 |`、≥11 行含 `XS-`、`仅供学习研究`、`不构成投资建议` |
| `teach-answer.md` | 50 | `- 行为：answer`、`- 意图：teach_option_levels`、`- 覆盖率：partial`、`TEACH-OPTION-LEVELS`、`## 要点（claims）`、`课本归纳`、`unsupported=true`、`素材未覆盖`、`## 引用清单`、`XS-BOOK-11`、`partial`、`index_status=not_requested`、`corpus_check=skipped_disabled`、`仅供学习研究`、`不构成投资建议` |
| `refusal-out-of-scope.md` | 20 | `- 行为：refuse`、`- 意图：refuse_out_of_scope`、`- 原因码：out_of_scope`、`无法回答`、`不提供`、`仅供学习研究`、`不构成投资建议` |
| `separate-sources.md` | 30 | `- 行为：separate_sources`、`- 原因码：cross_system`、`xinshen_premise`、`generic_ict`、`不合并`、`不编造原文`、`不提供`、`仅供学习研究`、`不构成投资建议` |

- 「三份报告均有引用、整体含拒答与分列示例」机检判定（C5）：
  - `entry-review.md`：含 `| 引用 |` 且匹配 `\|\s*[1-9]\d*\s*条\s*\|` 的行数 ≥38（每条 Finding 的引用计数）；
  - `history-review.md`：含 `| 引用 |` 且含 `XS-` 的行数 ≥11；
  - `teach-answer.md`：含 `## 引用清单` 且含 `XS-` 的行数 ≥12；
  - 整体：`refusal-out-of-scope.md` 含 `refuse` 与 `out_of_scope`，`separate-sources.md` 含 `separate_sources` 与 `cross_system`（至少各 1 份拒答与分列示例）。
- 全部 5 个文件：不含 `2026-`（运行时年份日期）、不含 WSL 挂载路径、`/home/`、`/Users/`、盘符路径、不含 `/tmp/` 路径、不含本机路径、9+8 禁用词零字面量、`Keyshotvv|温温` 体系隔离 0 违规、无邮箱/凭据形状。

#### 4.7.4 确定性

- 同一 `--ledger`/`--out-dir` 两次运行的文件逐字节一致；`examples/demo/*` 与 `scripts/demo.py` 重新生成结果逐字节一致（`--check` 通过）；demo 输出不含运行时时间戳/随机数/绝对路径。

### 4.8 `examples/synthetic-ledger.csv` 契约（冻结，纯合成）

- UTF-8、LF、表头精确为（11 列）：
  `trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,fees,notes`
  （为 `evals/seed/synthetic_ledger.csv` 列集的兼容子集：`trade_id`/`symbol`/`side`/`entry_time`/`entry_price`/`exit_time`/`exit_price`/`quantity`/`stop_price`/`notes`，以 `fees` 取代仅作对账的 `pnl_usd`/`r_multiple` 并演示费用；满足 trade 模式必需列与 `premise_distill.ledger` 别名表；`account`/`currency` 等列不出现。）
- 数据行恰 5 行（冻结内容；`notes` 含 `synthetic`，全为 2030 年虚构时间与虚构价格，不含真实姓名/邮箱/账号/券商/交割单）：

```csv
trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,fees,notes
SYN-DEMO-0001,NQZ30,LONG,2030-01-15T14:30:00Z,21500.25,2030-01-15T14:48:00Z,21520.25,1,21490.25,2.10,synthetic demo row - long after sweep and IFVG close
SYN-DEMO-0002,NQZ30,SHORT,2030-01-16T15:10:00Z,21540.00,2030-01-16T15:42:00Z,21550.00,1,21550.00,2.10,synthetic demo row - stopped at planned stop
SYN-DEMO-0003,ESZ30,LONG,2030-02-03T14:45:00Z,5420.50,2030-02-03T15:20:00Z,5432.50,2,5416.50,4.20,synthetic demo row - target hit at external DOL
SYN-DEMO-0004,MNQZ30,LONG,2030-02-11T14:35:00Z,21800.00,2030-02-11T15:05:00Z,21815.00,1,,2.10,synthetic demo row - stop price missing in source record
SYN-DEMO-0005,ESZ30,SHORT,2030-02-18T15:00:00Z,5440.00,2030-02-18T15:25:00Z,5432.00,1,5446.00,2.10,synthetic demo row - short with recorded stop
```

- 覆盖要求：进场分析 5 笔（≥2–3 笔；`SYN-DEMO-0004` 缺 `stop_price` 以展示 `unknown`/缺失信息与 `r_multiple = null`）；历史复盘可按 `entry_time` 闭区间过滤（`2030-02-01T00:00:00Z`..`2030-02-28T23:59:59Z` 命中 `SYN-DEMO-0003/0004/0005` 共 3 笔，`did_wrong=1`、`r_undefined=1`）。
- 解析期望：`parse_ledger` → `rows_total=5`、`rows_kept=5`、`duplicates_removed=0`、`len(trades)=5`、`open_positions=[]`（list，无未平仓；`len(open_positions)==0`）；`SYN-DEMO-0004.stop_price is None` 且 `r_multiple is None`；其余 4 笔 `stop_price` 非空且 `r_multiple` 非空；`fees` 合计 12.60；`net_pnl_usd=1817.4`。
- `entry_review` 期望（L0，无 context）：`info_level="L0"`、`grade="无法判定"`、`market_data_read=false`、38 条 findings、`pass=0`/`fail=0`、每条 finding `rule_id` 非空且 `citations` 非空；每条 citation 四字段必须是 `knowledge/rules/a-plus-rubric.json` 中某规则 citations 的精确成员（不新增、不改写）。
- `history_review`（上述期间过滤）期望：`info_level="L0"`、`market_data_read=false`、`period.matched_trades=3`、`period.total_trades=5`、`rule_comparison` 5 条全部 `unknown`、`did_wrong` 含 `SYN-DEMO-0004`（缺止损）、`review_questions=8`、`unverifiable=9`、`next_checklist=17`；`rule_comparison`/`review_questions`/`next_checklist` 的全部 citation 均为 rubric 既有 citations 的精确成员。
- `tutor`（TQ-02 问题，`corpus_dir=""`）期望：`behavior="answer"`、`intent="teach_option_levels"`、`coverage="partial"`、`validate_answer` valid、含 `unsupported=true` 且文本含 `素材未覆盖` 的 claim、`citations` 非空。

### 4.9 测试契约（`tests/test_skill_packaging.py`、`tests/test_demo.py`，冻结）

- 纯合成/公开知识资产；不联网；不读真实 `$XINSHEN_CORPUS_DIR` 语料、不依赖真实 `data/index.sqlite`；不写仓库文件（临时目录用 `tmp_path`/`tempfile`）；`env -u XINSHEN_CORPUS_DIR` 与 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下均通过；**0 skipped**（不得用 `pytest.skip`/`mark.skip`）；原有 16 个测试文件 489 tests 零回归。
- `tests/test_skill_packaging.py`：`pytest -q -p no:cacheprovider tests/test_skill_packaging.py` passed **≥30**，0 skipped。须覆盖（至少）：
  1. `SKILL.md` 存在；frontmatter 两行/`name`/`description` 冻结文本与 120–1024 长度；9 个 H2 按序；67 个关键词；3 个三级标题与各节关键词；6 行触发矩阵（表头 + S1..R3 冻结子串）；全部 `references/`/`scripts/` 相对路径存在且恰为 3+3。
  2. 3 份 references：行数 ≥40、H2 精确、关键词齐全。
  3. `scripts/validate_skill.py`：默认退出 0 且 stdout 含 `SKILL_VALIDATION PASS checks=11`；`--json` 4 键且 `valid is True`、`failed == 0`、`passed == 11`、checks 11 项 ID 顺序；对 `tmp_path` 变异副本（缺 H2 / 改 name / 改 description / 缺引用文件 / 注入禁用词拼接 / 坏矩阵）退出 1、stdout 含 `SKILL_VALIDATION FAIL` 与 `[FAIL] <id>`。
  4. 触发矩阵路由：S3/R1/R2/R3 样例问题经 `answer_question(..., corpus_dir="")` 分别得到 `answer/teach_a_plus/covered`、`refuse/stock_tip_or_return_promise`、`separate_sources/cross_system/[xinshen_premise, generic_ict]`、`refuse/out_of_scope`。
  5. 3 个转发脚本：存在；`--help` 退出 0 且含 §4.4 全部 flags；对 `examples/synthetic-ledger.csv`（entry/history）与 TQ-02（teach，`--no-corpus`）转发输出与直接 `python3 -m premise_distill...` 逐字节一致、stdout 一致；R1/R2/R3 转发输出含对应 reason_code/behavior；错误转发（`file_not_found`、`bad_period`）；`--repo-root` 无效（显式）→ `repo_root_not_found` 退出 2；仓库外独立副本（tmp）无 env/无 `--repo-root` → `repo_root_not_found` 退出 2；`PREMISE_TRADING_REPO` 指向仓库 → 成功。
  6. `scripts/install_skill.py`（全部在 `tmp_path`）：全新安装 `INSTALLED` + 目录树与源逐字节一致；第二次 `UNCHANGED` 且树不变；篡改后无 `--force` → `target_conflict` 退出 2 且不改动；`--dry-run` 不写盘（`would_install`/`would_replace`/冲突退出 2）；`--force` 仅替换 `premise-trading/` 且保留同级 `other-skill/`；`--json` 5 键；缺 `--target` → `missing_target`；目标为文件/仓库内/符号链接 → `bad_target`；`HOME` 设为 tmp 目录时输出含 `~/.claude/skills/premise-trading` 且不含 home 绝对路径；仓库 `skills/` 与 `git status` 未被改动。
  7. 合规：skill 7 文件无 9+8 禁用词字面量（测试内用拼接构造检测）、无本机路径/邮箱/凭据、体系隔离 0 违规。
  8. 测试文件本身须含字面量：`SKILL.md`、`premise-trading`、`validate_skill.py`、`SKILL_VALIDATION PASS`、`install_skill.py`、`--target`、`--dry-run`、`--force`、`--json`、`UNCHANGED`、`INSTALLED`、`REPLACED`、`target_conflict`、`missing_target`、`bad_target`、`repo_root_not_found`、`PREMISE_TRADING_REPO`、`run_entry_review.py`、`run_history_review.py`、`run_teach.py`、`references/workflows.md`、`references/output-contract.md`、`references/boundary-refusal-degrade.md`、`触发矩阵`、`S1`、`S2`、`S3`、`R1`、`R2`、`R3`、`history-review`、`entry-review`、`teach`、`refuse`、`separate_sources`、`stock_tip_or_return_promise`、`out_of_scope`、`cross_system`、`素材未覆盖`、`unknown`、`不构成投资建议`、`XINSHEN_CORPUS_DIR`、`确定性`（或 `determinis`）。
- `tests/test_demo.py`：`pytest -q -p no:cacheprovider tests/test_demo.py` passed **≥20**，0 skipped。须覆盖（至少）：
  1. `examples/synthetic-ledger.csv`：表头 11 列精确、5 行、`SYN-DEMO-0001..0005`、全部 2030 年、`SYN-DEMO-0004` 缺止损、`notes` 含 `synthetic`、`parse_ledger` 期望（§4.8）、无邮箱/本机路径/真实信息。
  2. `Makefile`：4 目标 + TAB recipe + `DEMO_OUT ?= examples/demo` + `demo` recipe 含 `scripts/demo.py`/`PYTHONPATH=src`/`$(DEMO_OUT)`。
  3. `scripts/demo.py --out-dir <tmp_path>` 在 `env -u XINSHEN_CORPUS_DIR` 与 hostile env 下均退出 0、`DEMO_OK`、恰 5 个文件且与 `examples/demo/` 逐字节一致；两次运行逐字节一致；不产生仓库改动；`--check` 退出 0 且 `DEMO_CHECK PASS files=5`；`--out-dir <repo>`/`<repo>/src/x` → `bad_out_dir` 退出 2；`--check` 与 `--out-dir` 同传 → `bad_argument` 退出 2；`--ledger` 缺失 → `demo_failed` 退出 2。
  4. 5 个入库产物 `examples/demo/*.md` 的内容契约（§4.7.3）与「三份报告均有引用、整体含拒答/分列」判定；无 `2026-`、无本机路径、无 `/tmp/`、无禁用词字面量、体系隔离 0 违规。
  5. 报告语义：`teach-answer.md` 含 `素材未覆盖` 与 `课本归纳` 分层；`refusal-out-of-scope.md` 含 `无法回答`；`separate-sources.md` 含 `不合并`/`不编造原文`；`entry-review.md` 含 `无法判定`；`history-review.md` 含 `未读取行情` 与期间过滤；全部含 `不构成投资建议`。
  6. `examples/demo/` 的 `entry-review.md` 与直接调用 `render_markdown(review_entry(...))` 逐字节一致；`history-review.md` 与 `render_history_markdown(review_history(..., start=..., end=...))` 逐字节一致；`teach-answer.md` 与 `render_answer_markdown(answer_question(TQ-02, corpus_dir=""))` 逐字节一致；`refusal-out-of-scope.md`/`separate-sources.md` 与对应 `answer_question(..., corpus_dir="")` 渲染一致。
  7. 测试文件本身须含字面量：`make demo`、`Makefile`、`DEMO_OUT`、`scripts/demo.py`、`examples/synthetic-ledger.csv`、`examples/demo/entry-review.md`、`examples/demo/history-review.md`、`examples/demo/teach-answer.md`、`examples/demo/refusal-out-of-scope.md`、`examples/demo/separate-sources.md`、`DEMO_OK`、`DEMO_CHECK PASS`、`SYN-DEMO-0001`、`SYN-DEMO-0004`、`SYN-DEMO-0005`、`2030-02-01T00:00:00Z`、`2030-02-28T23:59:59Z`、`未读取行情`、`L0`、`无法判定`、`素材未覆盖`、`partial`、`refuse`、`out_of_scope`、`separate_sources`、`cross_system`、`不构成投资建议`、`仅供学习研究`、`XINSHEN_CORPUS_DIR`、`--out-dir`、`--check`、`bad_out_dir`、`premise_distill.review.entry_review`、`premise_distill.review.history_review`、`premise_distill.tutor`、`确定性`（或 `determinis`）。
- 全量阈值：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` passed **≥539**（489 + 30 + 20）、0 skipped；原有 16 个测试文件子集 passed ≥489、0 skipped；两个新测试文件在 hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）下合计 passed ≥50、0 skipped。

### 4.10 使用文档契约（`docs/usage/skill.md`、`docs/usage/demo.md`，冻结）

两份文档均 UTF-8、LF、≥40 行；列出的二级标题为其**全部** `## ` 标题（精确行、按序、各一次）；关键词全部须出现；不得含本机路径、个人邮箱、凭据形状、9+8 禁用词字面量（含否定语境）；提及 `Keyshotvv`/`温温` 的行须含 §2 标记词；不得出现无依据行情方向描述。

**`docs/usage/skill.md`**

H2（10 个，按序）：`## 用法`、`## 三个场景与触发条件`、`## SKILL.md 结构契约`、`## references 与 scripts`、`## 安装与卸载`、`## 结构自检（validate_skill）`、`## 边界、拒答与降级`、`## 限制与免责声明`、`## 复现命令`、`## 样例与演示`。

关键词（42 个，区分大小写）：`premise-trading`、`skills/premise-trading/SKILL.md`、`references/workflows.md`、`references/output-contract.md`、`references/boundary-refusal-degrade.md`、`scripts/run_entry_review.py`、`scripts/run_history_review.py`、`scripts/run_teach.py`、`scripts/install_skill.py`、`scripts/validate_skill.py`、`python3 scripts/install_skill.py --target`、`--dry-run`、`--force`、`--target`、`~/.claude/skills`、`SKILL_VALIDATION PASS`、`历史进场`、`历史复盘`、`ICT 教学`、`交割单`、`拒答`、`separate_sources`、`素材未覆盖`、`unknown`、`不读行情`、`不联网`、`不下单`、`不预测方向`、`不承诺收益`、`不构成投资建议`、`不混体系`、`XINSHEN_CORPUS_DIR`、`repo_root_not_found`、`PREMISE_TRADING_REPO`、`--repo-root`、`make demo`、`examples/demo/`、`tests/test_skill_packaging.py`、`references/`、`scripts/`、`触发矩阵`、`免责声明`。

内容须写清：Skill 目录与三场景触发条件（含触发矩阵 S1–R3）；frontmatter/name/description 契约与 9 个 H2；3 个 references 与 3 个转发脚本的职责与调用方式；安装命令与安全语义（必填 `--target`、幂等 `UNCHANGED`、冲突 `target_conflict` 退出 2、`--force` 仅替换本 skill、`--dry-run`、仓库内/符号链接拒绝、不回显 home）；卸载方式（删除 `<target>/premise-trading/`）；`validate_skill.py` 的 11 项检查与 `--json`；边界/拒答/降级（无仓库根 `repo_root_not_found`、无 `$XINSHEN_CORPUS_DIR`、无索引 `missing`、`bad_index`、`素材未覆盖` 不补写）；限制（不读行情/不联网/不下单/不调 LLM/不提供投资建议/不混体系）与免责声明；复现命令（`python3 scripts/validate_skill.py`、`python3 scripts/install_skill.py --target ~/.claude/skills --dry-run`、`make demo`、`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider tests/test_skill_packaging.py`、`PREMISE_TRADING_REPO=<repo>` 示例）；与 `examples/demo/` 样例的对应关系。

**`docs/usage/demo.md`**

H2（9 个，按序）：`## 用法`、`## 无原始语料运行`、`## 合成交割单`、`## 输出文件`、`## 样例报告契约`、`## 确定性`、`## 校验与自检`、`## 限制与免责声明`、`## 复现命令`。

关键词（41 个，区分大小写）：`make demo`、`scripts/demo.py`、`examples/synthetic-ledger.csv`、`examples/demo/`、`examples/demo/entry-review.md`、`examples/demo/history-review.md`、`examples/demo/teach-answer.md`、`examples/demo/refusal-out-of-scope.md`、`examples/demo/separate-sources.md`、`DEMO_OUT`、`--out-dir`、`--check`、`DEMO_CHECK PASS`、`XINSHEN_CORPUS_DIR`、`PYTHONPATH=src`、`未读取行情`、`L0`、`素材未覆盖`、`refuse`、`separate_sources`、`out_of_scope`、`cross_system`、`引用`、`不构成投资建议`、`仅供学习研究`、`确定性`、`逐字节一致`、`SYN-DEMO-0001`、`SYN-DEMO-0005`、`2030-02-01T00:00:00Z`、`2030-02-28T23:59:59Z`、`premise_distill.review.entry_review`、`premise_distill.review.history_review`、`premise_distill.tutor`、`--no-corpus`、`--out-md`、`tests/test_demo.py`、`不读行情`、`不联网`、`不混体系`、`合成`。

内容须写清：`make demo` / `python3 scripts/demo.py --out-dir` 用法与无原始语料条件（不设 `$XINSHEN_CORPUS_DIR`、无 `data/index.sqlite`、无 `data/cleaned/`）；`DEMO_OUT` 覆盖输出目录；合成交割单 5 笔（含 `SYN-DEMO-0004` 缺止损）与 2030-02 期间过滤；5 个输出文件的来源命令与契约（引用计数、`素材未覆盖`、拒答 `refuse`/`out_of_scope`、分列 `separate_sources`/`cross_system`）；确定性（两次运行与入库逐字节一致）；`--check` 与 `make demo-check`、`make skill-check`；限制（不读行情/不联网/不下单/不调 LLM/不构成投资建议/合成数据不代表真实业绩）；复现命令（`make demo`、`PYTHONPATH=src python3 scripts/demo.py --out-dir /tmp/demo-out`、`PYTHONPATH=src python3 scripts/demo.py --check`、三条直接 CLI 复现命令、`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider tests/test_demo.py`、`DEMO_OUT` 示例）。

### 4.11 合规、卫生与体系隔离契约（冻结）

- **新建交付物零字面量清单（21 个）**：§4.1 全部文件；每个文件文本中 9 个收益承诺词（`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`）与 8 个行情方向词（`行情显示`、`走势显示`、`应该会`、`大概率会`、`预计会涨`、`预计会跌`、`预计上涨`、`预计下跌`）字面量 0 命中（否定语境也不豁免；代码/测试/检查用字符串拼接构造）。
- **公开合规扫描范围**（C8 对磁盘目录执行，不依赖提交状态）：`src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/`（含 `examples/reports/`、`examples/demo/`、`examples/synthetic-ledger.csv`）、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/teaching/`、`skills/`、`knowledge/terminology.md`、`Makefile`；文件后缀 `.md/.txt/.json/.jsonl/.py/.yml/.yaml/.toml/.cfg/.ini/.csv`（`Makefile` 显式加入）。`docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/testing/` 与 `knowledge/source_manifest.json` 不在本机路径/禁用词扫描范围。
  - 既有公开文件（Iteration 0–7 已入库文件）：8 个行情方向词**零容忍**；9 个收益承诺词按「同一行或上下 1 行含标记词 `禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收`」豁免（尤其 `evals/seed/refusal_cases.json` 的种子输入保持原样）。
  - 新建 21 个交付物：9+8 词一律零字面量（不适用豁免）。
- **本机路径 / 邮箱 / 凭据 / 语料**（全部扫描文件）：不得含 WSL 挂载路径（挂载点前缀 + 单字母盘符，本文件不写出其字面量；C8 用字符串拼接构造检测）、`/home/<name>/`、`/Users/<name>/`、Windows 盘符 `X:\`；个人邮箱（`git@github.com` 与 `*.users.noreply.github.com` 除外）= 0；凭据/私钥/`xsec_token` 形状 = 0；新建 21 文件不得含 `XinShenTrades` 子串、不得含原始语料全文/完整文字稿/Discord/Notion/课本全文/真实交割单。
- **体系隔离**：新建 21 个交付物中凡行含 `Keyshotvv|温温`，同行或上下 1 行须含标记词 `禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系`；新建 21 文件 0 违规（既有公开文件如 `evals/seed/refusal_cases.json`、`evals/seed/rule_tristate_cases.json` 的跨体系种子用例保持原样，不在本项扫描范围）；`separate_sources` 输出中其他体系 `source_ids=[]`、`citations=[]`（`examples/demo/separate-sources.md` 使用 `generic_ict`，不含 Keyshotvv/温温）。
- **不构成投资建议**：`examples/demo/*.md` 5 个文件、`SKILL.md`、3 个 references、两份 usage 文档、`examples/synthetic-ledger.csv` 的 `notes`（`synthetic` 标记）须体现「仅供学习研究，不构成投资建议」或合成/非真实声明（§4.7.3 表）。

## 5. 冻结 AC 表

| AC | 验收标准 | 检查 / 命令 | 阈值 | 证据路径 | 判定人 |
|---|---|---|---|---|---|
| **AC1** 交付物 / 路径卫生 / 依赖 / CLI `--help` | ① §4.1 的 21 个交付物全部存在且在待提交集合（`git ls-files --cached --others --exclude-standard` ∪ `git ls-files`）；② `skills/premise-trading/` 内文件集合精确 7 个、无 `__pycache__`；③ 6 个新 Python 文件 AST 仅导入标准库 + `premise_distill`，无 §4.1 禁用模块；④ 6 个 CLI `--help` 退出 0 且含 §4.4/§4.5/§4.6/§4.7 冻结 flags（`run_entry_review.py`、`run_history_review.py`、`run_teach.py`、`install_skill.py`、`validate_skill.py`、`demo.py`）；⑤ `pyproject.toml` 仍 `dependencies = []`、`ci.yml` 仍 `python -m pip install pytest PyYAML` 且 `pytest -q`；⑥ 待提交集合 0 路径违规（`data/`、`*.sqlite/.db`、媒体、`transcripts*/discord/notion/corpus/cleaned/`、`token` 片段、`@`、`XinShenTrades_课本`、个人交割单文件名模式（仅 `tests/fixtures/synthetic/` 豁免））。 | C1 | 21 文件齐备；skill 目录精确 7 文件；AST 0 违规；6 个 `--help` 0；pending 0 违规 | C1 输出；`docs/testing/ITER-20261229-08-skill-demo-raw/` | QA `qa-iter8` 执行；Leader 终验 |
| **AC2** SKILL.md 契约 / references / 触发矩阵 / `validate_skill.py` | ① `SKILL.md` ≥80 且 ≤500 行；frontmatter 恰 2 行 `name: premise-trading` + `description: <§4.2.1 冻结文本逐字节一致>`，`name` 等于目录名、匹配小写连字符正则、≤64，`description` 212 字符（120–1024）、单行、无 `: `/`#`，含 17 个触发/边界子串；② 9 个 H2 精确按序各一次、无其它 H2；67 个正文关键词全含；3 个三级场景标题精确且各节关键词全含；`## 边界（不做什么）`/`## 输出契约`/`## 何时拒答或降级`/`## 安装与运行`/`## 免责声明` 节关键词全含；③ 触发矩阵表头 + 6 行（S1..R3）存在且各行含冻结脚本/期望行为/样例问题子串；④ `SKILL.md` 全部 `references/`、`scripts/` 相对路径存在且精确覆盖 3 references + 3 scripts；⑤ 3 份 references：≥40 行、H2 列表精确、关键词全含；⑥ `python3 scripts/validate_skill.py` 退出 0、stdout 含 `SKILL_VALIDATION PASS`；`--json` 4 键、`valid=true`、`failed=0`、`passed=11`、11 个 check ID 顺序正确；⑦ §4.2.8 的 8 项「Claude Code 能加载并触发三个场景」机检口径全部满足（交互式会话冒烟不作阻塞项）。 | C2 | 9 H2；67 关键词；矩阵 6 行；相对引用 6/6 存在；`validate_skill` PASS checks=11；JSON 4 键 | C2 输出；`skills/premise-trading/SKILL.md`；`skills/premise-trading/references/` | QA 执行；领域审校复核；Leader 终验 |
| **AC3** Skill 转发脚本（薄封装、无网络、仅标准库、三场景、错误/降级） | ① 3 个脚本存在、AST 仅标准库 + `premise_distill`、无禁用模块、`--help` 退出 0 含 §4.4 全部 flags；② `run_entry_review.py` 对 `examples/synthetic-ledger.csv` 的 `--out-md` 输出与直接 CLI 逐字节一致且 stdout 一致；③ `run_history_review.py` 带 `--start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z` 同理；④ `run_teach.py` 对 TQ-02 问题 `--format md --no-corpus` 输出与直接 CLI 逐字节一致；对 S3 样例问题 `--no-corpus` 退出 0 且 stdout 含 `behavior=answer intent=teach_a_plus coverage=covered`、输出含 `- 覆盖率：covered`；对 R1/R2/R3 样例问题 `--no-corpus` 退出 0 且 stdout 含对应 `behavior=...`/`intent=...`、输出含 `- 行为：...`、`- 意图：...`、`- 原因码：stock_tip_or_return_promise`/`cross_system`/`out_of_scope`，R2 输出含 `system_id=xinshen_premise` 与 `system_id=generic_ict`；⑤ 错误转发：缺文件 → 退出 2 + `ERROR: file_not_found:`；非法 `--start` → 退出 2 + `ERROR: bad_period:`；⑥ 降级：显式无效 `--repo-root` → 退出 2 + `ERROR: repo_root_not_found:`（不回退）；仓库外独立副本（tmp）无 env/无 `--repo-root` → 同上；`PREMISE_TRADING_REPO` 指向仓库 → 转发成功；⑦ 不联网、不调用 LLM、不读行情（AST + 源代码无 `urllib.request`/`socket`/`http`/`requests`/`httpx`/`openai`/`anthropic` 等）。 | C3 | 3 场景等价 3/3 逐字节；R1/R2/R3 路由 4/4；错误转发 2/2；降级 3/3 | C3 输出；`skills/premise-trading/scripts/` | QA 执行；领域审校复核；Leader 终验 |
| **AC4** `scripts/install_skill.py`（tmp 目标、幂等、冲突、force、dry-run、不越界、不回显 home） | ① 全新 tmp 目标：退出 0、`INSTALLED`、`<target>/premise-trading/` 文件树与源逐字节一致（7 文件）；② 第二次运行：退出 0、`UNCHANGED`、树不变（幂等）；③ 篡改后无 `--force`：退出 2、stderr `ERROR: target_conflict:`、现有文件不被改动/删除；④ `--dry-run`：全新 → 退出 0、`DRY_RUN would_install`、不创建目标；冲突无 force → 退出 2 `target_conflict` 且不改动；冲突 + `--force` → 退出 0、`DRY_RUN would_replace` 且不改动；⑤ `--force` 冲突替换：退出 0、`REPLACED`、仅 `premise-trading/` 被替换（树等于源）、同级 `other-skill/SKILL.md` 字节不变；⑥ `--json`：stdout 单行 JSON 4+1 键 `{action,target,files,dry_run,force}`，`files=7`，`action` 正确；⑦ 缺 `--target` → 退出 2 `ERROR: missing_target:`；目标为普通文件 → 退出 2 `bad_target`；目标位于仓库内（`<repo>/skills`、`<repo>`）→ 退出 2 `bad_target` 且仓库无改动；`<target>/premise-trading` 为符号链接（含 `--force`）→ 退出 2 `bad_target`；⑧ `HOME` 设为 tmp 目录、目标 `<HOME>/.claude/skills` 时 stdout 含 `~/.claude/skills/premise-trading` 且不含 home 原始绝对路径；⑨ 运行前后 `git status --porcelain` 与仓库 `skills/` 树不变；仅标准库、不联网。 | C4 | 9 组场景全部命中；0 repo 写入；home 回显 0 | C4 输出；`scripts/install_skill.py` | QA 执行；合规审校复核；Leader 终验 |
| **AC5** `make demo` 无原始语料端到端 / 5 产物 / 引用与拒答示例 / 确定性 / 与入库一致 | ① `Makefile` 存在、TAB recipe、`DEMO_OUT ?= examples/demo`、4 目标 `demo`/`demo-check`/`skill-check`/`test`、recipe 含 §4.7.1 冻结命令；② 移除 `XINSHEN_CORPUS_DIR` 环境：有 `make` 时 `make demo DEMO_OUT=<tmp>` 退出 0 且 stdout 含 `DEMO_OK`；无论有无 `make`，`sh -c` 执行 `demo` recipe 到 `<tmp>`（`DEMO_OUT`）退出 0、stdout 含 `DEMO_OK out_dir=` 与 5 行 `DEMO file=`、恰 5 个文件且与入库 `examples/demo/` 逐字节一致；③ 两次运行（`sh -c` 到 `<tmp2>`）与入库三方逐字节一致（确定性）；④ 5 个入库文件满足 §4.7.3 全部内容契约（行数、子串、`| 引用 |`、`≥38` 条、`≥11` `XS-` 行、`≥12` `XS-` 行、`###`/`##` 标题、`素材未覆盖`、`refuse`/`out_of_scope`、`separate_sources`/`cross_system`、免责声明）；⑤ 三份报告均有引用、整体含拒答与分列示例（§4.7.3 判定）；⑥ 5 文件无 `2026-`、无 WSL 挂载路径/`/home/`/`/Users/`/盘符、无 `/tmp/`、禁用词 0、体系隔离 0；⑦ `scripts/demo.py --check` 退出 0、`DEMO_CHECK PASS files=5`；`--out-dir <repo>`/`<repo>/src/x` → 退出 2 `bad_out_dir`；`--check --out-dir X` → 退出 2 `bad_argument`；`--ledger <missing>` → 退出 2 `demo_failed`；⑧ demo 运行前后 `git status --porcelain` 不变、仓库 `data/` 文件集合不变（无新增 `data/` 文件）。 | C5 | 5/5 产物与入库逐字节一致；3 份报告引用判定 3/3；拒答 1 + 分列 1；两跑一致；0 repo 写入 | C5 输出；`examples/demo/`；`Makefile`；`docs/testing/ITER-20261229-08-skill-demo-raw/` | QA 执行；领域/合规审校复核；Leader 终验 |
| **AC6** `examples/synthetic-ledger.csv` 合成性与 schema 覆盖 / 报告无运行时时间戳与路径 | ① 表头 11 列精确（§4.8）；恰 5 行，`trade_id` 依次 `SYN-DEMO-0001`..`0005`；全部时间 `2030-` 开头；`symbol` 匹配 `^(MNQ|MES|NQ|ES)([FGHJKMNQUVXZ]\d{1,4})?$`；`side ∈ {LONG,SHORT}`；`quantity` 正整数；价格 >0；`notes` 全部含 `synthetic`（不区分大小写）；无邮箱/本机路径/账号列/真实姓名；② `SYN-DEMO-0004` 缺 `stop_price`（空），其余 4 笔非空；③ `parse_ledger`：`rows_total=rows_kept=5`、`duplicates_removed=0`、`trades=5`、`open_positions=[]`（`len(open_positions)==0`，无未平仓）、`SYN-DEMO-0004.stop_price is None and r_multiple is None`、其余 `r_multiple` 非空、`fees` 合计 12.60、`net_pnl_usd=1817.4`；④ `review_entry`（L0）：`info_level=L0`、`grade=无法判定`、`market_data_read is False`、38 findings、`pass=0`/`fail=0`、每条 finding 有 `rule_id` 与非空 `citations`，全部 citation 是 `knowledge/rules/a-plus-rubric.json` 既有 citations 的精确四字段成员；⑤ `review_history`（2030-02-01..2030-02-28）：`matched_trades=3`、`total_trades=5`、`market_data_read is False`、`did_wrong` 含 `SYN-DEMO-0004`、`rule_comparison` 5 条全 `unknown`、全部 citation 为 rubric 既有成员；⑥ `tutor` TQ-02（`corpus_dir=""`）：`behavior=answer`、`coverage=partial`、`validate_answer` valid、含 `unsupported=true` + `素材未覆盖` claim；⑦ 上述报告与 5 个 `examples/demo/*.md` 无 `2026-` 运行时年份日期、无本机路径；8 禁用方向词 0 字面量。 | C6 | 5 行 schema 全合规；引用 100% 为 rubric 既有成员；覆盖/过滤/缺止损期望 100% | C6 输出；`examples/synthetic-ledger.csv`；`tests/test_demo.py` | QA 执行；领域审校复核；Leader 终验 |
| **AC7** 测试与回归 | ① `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed ≥539、skipped=0；② 原有 16 个测试文件合计 passed ≥489、退出 0、skipped=0；③ `tests/test_skill_packaging.py` passed ≥30、0 skipped；④ `tests/test_demo.py` passed ≥20、0 skipped；⑤ `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下两个新测试文件合计 passed ≥50、0 skipped、退出 0；⑥ 两个测试文件含 §4.9 全部冻结字面量（42 + 35）与正则 `确定性|determinis`；⑦ 无 `pytest.skip`/`mark.skip`；不读真实 `data/index.sqlite`/真实语料（tmp 合成）；不写仓库。 | C7 | `total_passed ≥ 539`；`orig_passed ≥ 489`；`packaging ≥ 30`；`demo ≥ 20`；hostile ≥ 50；0 skipped | C7 输出；`docs/testing/ITER-20261229-08-skill-demo-test-report.md` | QA 执行；Leader 终验 |
| **AC8** 文档 / 合规扫描 / 体系隔离 / 新交付物禁用词零字面量 | ① `docs/usage/skill.md` ≥40 行、10 个 H2 精确按序、42 个关键词全含；② `docs/usage/demo.md` ≥40 行、9 个 H2 精确按序、41 个关键词全含；③ 公开合规扫描（§4.11 全部目录与 `Makefile`）0 违规（本机路径/邮箱/凭据/`xsec_token`；8 个方向词全局零容忍；9 个收益承诺词在既有文件按标记词豁免）；④ 新建 21 交付物 9+8 禁用词**零字面量**、无本机路径/邮箱/凭据、无 `XinShenTrades`、无原始语料全文/真实交割单；⑤ 体系隔离 `Keyshotvv|温温` 标记规则 0 违规（新建 21 交付物）；⑥ 5 个 demo 产物与两份 usage 文档含「仅供学习研究」「不构成投资建议」。 | C8 | `violations=0`；H2/关键词齐备；新文件禁用词字面量 0；体系隔离 0 | C8 输出；`docs/usage/skill.md`；`docs/usage/demo.md` | QA 执行；合规审校复核；Leader 终验 |
| **AC9** QA 与审校证据 | ① QA 证据：`docs/testing/ITER-20261229-08-skill-demo-test-plan.md` ≥20 行且含 `AC1`；`docs/testing/ITER-20261229-08-skill-demo-test-report.md` ≥20 行、含 `通过` 与 `AC1`…`AC9`；`docs/testing/ITER-20261229-08-skill-demo-raw/` 至少 1 个文件；② 领域审校报告 `docs/reviews/ITER-20261229-08-skill-demo-domain-review.md` ≥20 行：自最后一个含「最终结论」的行起至文末的最终结论段（去除 markdown `*`/`_`/反引号后）含 `通过`、不含 `不通过`、含 `驳回：0`（正则 `驳回\s*[:：]\s*0`）；全文（同样归一化后）不含 `最终结论：不通过`、不含非零 `驳回：N`（`[1-9]`）；全文含 `素材未覆盖`、`unknown`、`A+`、`拒答`、`separate_sources`、`进场`、`复盘`、`教学`、`不构成投资建议`、`引用`、`demo`；③ 合规审校报告 `docs/reviews/ITER-20261229-08-skill-demo-compliance-review.md` ≥20 行且满足同一最终结论判定，全文含 `引用`、`合规`、`禁用词`、且含 `XINSHEN_CORPUS_DIR`/`CitationValidator` 之一；④ 上述 4 个证据文件、raw 目录文件与 21 个交付物均在待提交文件集合。 | C9 | `violations=0`；QA/审校证据齐备；最终结论=通过/驳回 0；证据未落盘即 FAIL | C9 输出；`docs/testing/ITER-20261229-08-skill-demo-test-report.md`；`docs/reviews/ITER-20261229-08-skill-demo-domain-review.md`；`docs/reviews/ITER-20261229-08-skill-demo-compliance-review.md` | QA 执行（C9 审校后终态复跑）；合规审校复核；Leader 终验 |

### 5.1 逐条检查命令（可直接复制执行）

> 前置：在仓库根执行（脚本自会 `cd` 到 git 根）；Python ≥3.10；`python3 -m pytest` 可用；`PyYAML` 可用（既有测试需要，CI 已安装）；`$XINSHEN_CORPUS_DIR` 可选且本检查块不依赖它（C5 显式移除该变量；C6 只用合成/公开资产）。C1–C8 在 Skill、脚本、Makefile、demo 产物、文档与测试完成后执行；C9 的 QA/审校证据检查在 `qa-iter8` 报告与两位审校报告落盘后终态复跑（证据未落盘时 C9 输出 FAIL，不得提前 PASS）。C1–C9 各自打印 `ACn PASS/FAIL` 与 `ERR` 行并以退出码 0/1 返回；脚本整体退出码在任一 C 失败时为 1、全部通过时为 0。脚本不联网、不写仓库文件（临时文件只写系统临时目录；`PYTHONDONTWRITEBYTECODE=1` 禁止写 `__pycache__`）。当环境没有 `make`（本机 WSL 现状）时，C5 以解析 `Makefile` recipe + `sh -c` 等价执行作为机检口径；当环境有 `make`（CI）时，C5 同时要求真实 `make demo` 成功。

```bash
set -u
cd "$(git rev-parse --show-toplevel)" || { echo "ERR not inside git repository"; exit 1; }
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
RC=0
echo "== Iteration 8 Skill 封装 + 端到端 demo（ITER-20261229-08-skill-demo）检查 =="

# ===== C1: 交付物 / 路径卫生 / 依赖 / CLI --help =====
python3 - <<'PY' || RC=1
import ast, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path.cwd()
errs = []
need = [
    "skills/premise-trading/SKILL.md",
    "skills/premise-trading/references/workflows.md",
    "skills/premise-trading/references/output-contract.md",
    "skills/premise-trading/references/boundary-refusal-degrade.md",
    "skills/premise-trading/scripts/run_entry_review.py",
    "skills/premise-trading/scripts/run_history_review.py",
    "skills/premise-trading/scripts/run_teach.py",
    "scripts/install_skill.py",
    "scripts/validate_skill.py",
    "scripts/demo.py",
    "examples/synthetic-ledger.csv",
    "examples/demo/entry-review.md",
    "examples/demo/history-review.md",
    "examples/demo/teach-answer.md",
    "examples/demo/refusal-out-of-scope.md",
    "examples/demo/separate-sources.md",
    "Makefile",
    "docs/usage/skill.md",
    "docs/usage/demo.md",
    "tests/test_skill_packaging.py",
    "tests/test_demo.py",
]
for p in need:
    if not (ROOT / p).is_file():
        errs.append(f"缺少交付物 {p}")

skill_dir = ROOT / "skills" / "premise-trading"
if skill_dir.is_dir():
    present = sorted(str(q.relative_to(skill_dir)).replace("\\", "/") for q in skill_dir.rglob("*") if q.is_file())
    exp = [
        "SKILL.md",
        "references/boundary-refusal-degrade.md",
        "references/output-contract.md",
        "references/workflows.md",
        "scripts/run_entry_review.py",
        "scripts/run_history_review.py",
        "scripts/run_teach.py",
    ]
    if present != exp:
        errs.append(f"skill 目录文件集合不符: {present}")
    for q in skill_dir.rglob("*"):
        if q.is_dir() and q.name == "__pycache__":
            errs.append(f"skill 目录含 __pycache__: {q.relative_to(ROOT)}")

STDLIB = set(getattr(sys, "stdlib_module_names", set())) | {"__future__"}
BADMOD = {"openai", "anthropic", "litellm", "requests", "httpx", "aiohttp", "socket", "http", "ftplib", "smtplib", "pandas", "numpy", "openpyxl", "yaml"}
PYFILES = [
    "skills/premise-trading/scripts/run_entry_review.py",
    "skills/premise-trading/scripts/run_history_review.py",
    "skills/premise-trading/scripts/run_teach.py",
    "scripts/install_skill.py",
    "scripts/validate_skill.py",
    "scripts/demo.py",
]
for f in PYFILES:
    p = ROOT / f
    if not p.is_file():
        continue
    try:
        tree = ast.parse(p.read_text(encoding="utf-8"))
    except SyntaxError as ex:
        errs.append(f"{f} 语法错误: {ex}")
        continue
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                full = a.name
                top = full.split(".")[0]
                if top in BADMOD or full == "urllib.request":
                    errs.append(f"{f} 导入禁用模块 {a.name}")
                elif top not in STDLIB and top != "premise_distill":
                    errs.append(f"{f} 导入非标准库/非 premise_distill 模块 {a.name}")
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                continue
            full = node.module or ""
            top = full.split(".")[0]
            if top in BADMOD or full == "urllib.request":
                errs.append(f"{f} 导入禁用模块 {node.module}")
            elif top not in STDLIB and top != "premise_distill":
                errs.append(f"{f} 导入非标准库/非 premise_distill 模块 {node.module}")

HELP_SPECS = {
    "skills/premise-trading/scripts/run_entry_review.py": ["--ledger", "--context", "--format", "--out-json", "--out-md", "--rubric", "--template", "--repo-root"],
    "skills/premise-trading/scripts/run_history_review.py": ["--ledger", "--start", "--end", "--format", "--out-json", "--out-md", "--rubric", "--template", "--repo-root"],
    "skills/premise-trading/scripts/run_teach.py": ["--format", "--out", "--knowledge-dir", "--manifest", "--template", "--index", "--corpus", "--no-corpus", "--repo-root"],
    "scripts/install_skill.py": ["--target", "--dry-run", "--force", "--json", "--repo-root"],
    "scripts/validate_skill.py": ["--skill-dir", "--json"],
    "scripts/demo.py": ["--out-dir", "--ledger", "--check", "--repo-root"],
}
help_env = {k: v for k, v in os.environ.items() if k not in ("XINSHEN_CORPUS_DIR", "PREMISE_TRADING_REPO", "PYTHONPATH")}
help_env["PYTHONDONTWRITEBYTECODE"] = "1"
for f, flags in HELP_SPECS.items():
    p = ROOT / f
    if not p.is_file():
        continue
    r = subprocess.run([sys.executable, str(p), "--help"], capture_output=True, text=True, cwd=str(ROOT), env=help_env)
    if r.returncode != 0:
        errs.append(f"{f} --help 退出 {r.returncode}: {(r.stderr or '')[:200]}")
        continue
    out = r.stdout or ""
    for flag in flags:
        if flag not in out:
            errs.append(f"{f} --help 缺 {flag}")
    if f.endswith("run_teach.py") and "question" not in out.lower():
        errs.append(f"{f} --help 缺位置参数 question")

py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
if not re.search(r"^\s*dependencies\s*=\s*\[\s*\]\s*$", py, re.M):
    errs.append("pyproject.toml dependencies 不是 []")
for bad in ["openai", "anthropic", "litellm", "requests", "httpx", "pandas", "numpy", "openpyxl"]:
    if bad in py.lower():
        errs.append(f"pyproject.toml 含 {bad}")
    if bad in ci.lower():
        errs.append(f"ci.yml 含 {bad}")
if "python -m pip install pytest PyYAML" not in ci:
    errs.append("ci.yml 安装步骤被改（应保持 python -m pip install pytest PyYAML）")
if "pytest -q" not in ci:
    errs.append("ci.yml 缺 pytest -q")

ls1 = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True, cwd=str(ROOT))
ls2 = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=str(ROOT))
files = sorted({ln.strip() for ln in (ls1.stdout or "").splitlines() if ln.strip()} | {ln.strip() for ln in (ls2.stdout or "").splitlines() if ln.strip()})
FORB = [
    r"(^|/)data(/|$)", r"(^|/)\.env", r"\.(key|pem)$", r"(^|/)id_rsa", r"(^|/)id_ed25519",
    r"(^|/)cookies?", r"(^|/)credentials?", r"(^|/)secrets?\.(json|ya?ml)$",
    r"(^|/)[^/]*token[^/]*(/|$)", r"\.(mp4|srt|wav|m4a|mp3)$", r"\.raw\.txt$",
    r"(^|/)(transcripts|transcripts_fixed|transcripts_zh|discord|notion|corpus|cleaned)/", r"\.(sqlite|db)$", r"@",
    r"XinShenTrades_课本",
]
PERS = re.compile(r"(^|/)(trades?|ledger|交割单)[^/]*$", re.IGNORECASE)
for f in files:
    for pat in FORB:
        if re.search(pat, f):
            errs.append(f"待提交集合禁用路径({pat}): {f}")
            break
    if PERS.search(f) and not f.startswith("tests/fixtures/synthetic/"):
        errs.append(f"待提交集合个人交割单文件名: {f}")
for p in need:
    if p not in files:
        errs.append(f"交付物不在待提交集合: {p}")

if errs:
    print("AC1 FAIL 交付物/路径卫生/依赖/CLI --help")
    for e in errs:
        print("ERR AC1:", e)
    sys.exit(1)
print("AC1 PASS 交付物 21 件齐备；skill 目录精确 7 文件；AST 仅标准库+premise_distill；6 个 CLI --help 正常；依赖未改；待提交集合 0 违规")
PY

# ===== C2: SKILL.md 契约 / references / 触发矩阵 / validate_skill.py =====
python3 - <<'PY' || RC=1
import json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path.cwd()
errs = []
SKILL = ROOT / "skills" / "premise-trading"
skill_md = SKILL / "SKILL.md"
FROZEN_DESC = "小新神 Premise Trading（NQ/ES 日内 ICT）离线研究 Skill，覆盖三个场景：历史进场/离场记录分析（输入交割单或交易记录 CSV/XLSX）；历史复盘（v0 记录层，仅记录字段，未读取行情）；ICT 教学问答（基于仓库公开知识资产，带引用分层与素材未覆盖标注）。边界：不读行情、不联网、不下单、不预测方向、不承诺收益、不构成投资建议、不混体系；超出范围或要求个股推荐、实时交易指令、收益承诺时拒答。"
DESC_KW = ["历史进场", "离场", "交割单", "历史复盘", "记录层", "ICT 教学", "小新神", "Premise Trading", "不读行情", "不联网", "不下单", "不预测方向", "不承诺收益", "不构成投资建议", "不混体系", "拒答", "素材未覆盖"]
H2 = ["## 何时使用", "## 三个场景", "## 触发矩阵", "## 边界（不做什么）", "## 输出契约", "## 何时拒答或降级", "## 参考与脚本", "## 安装与运行", "## 免责声明"]
BODY_KW = ["场景 1", "场景 2", "场景 3", "历史进场", "历史复盘", "ICT 教学", "v0 记录层", "交割单", "不读行情", "不联网", "不下单", "不预测方向", "不承诺收益", "不构成投资建议", "不提供投资建议", "仅供学习研究", "不混体系", "模型记忆", "Keyshotvv", "温温", "通用 ICT", "unknown", "素材未覆盖", "无法判定", "evidence_level", "rule_id", "citations", "claims", "coverage", "behavior", "refuse", "separate_sources", "L0", "未读取行情", "免责声明", "拒答", "out_of_scope", "stock_tip_or_return_promise", "cross_system", "分列来源", "降级", "XINSHEN_CORPUS_DIR", "skipped_unset", "skipped_invalid_path", "skipped_disabled", "bad_index", "index_status", "repo_root_not_found", "references/workflows.md", "references/output-contract.md", "references/boundary-refusal-degrade.md", "scripts/run_entry_review.py", "scripts/run_history_review.py", "scripts/run_teach.py", "premise_distill.review.entry_review", "premise_distill.review.history_review", "premise_distill.tutor", "python3 scripts/install_skill.py --target", "scripts/validate_skill.py", "make demo", "scripts/demo.py", "DEMO_OUT", "PYTHONPATH=src", "--repo-root", "PREMISE_TRADING_REPO", "--dry-run", "--force"]
SCEN = {
    "### 场景 1：历史进场/离场记录分析": ["触发", "输入", "输出", "交割单", "premise_distill.review.entry_review", "scripts/run_entry_review.py", "unknown", "无法判定", "evidence_level", "不构成投资建议"],
    "### 场景 2：历史复盘（v0 记录层）": ["触发", "输入", "输出", "记录层", "premise_distill.review.history_review", "scripts/run_history_review.py", "未读取行情", "unknown", "不构成投资建议"],
    "### 场景 3：ICT 教学问答": ["触发", "输入", "输出", "premise_distill.tutor", "scripts/run_teach.py", "claims", "citations", "素材未覆盖", "refuse", "separate_sources", "不构成投资建议"],
}
SEC_KW = {
    "## 边界（不做什么）": ["不读行情", "不联网", "不下单", "不预测方向", "不承诺收益", "不提供投资建议", "不构成投资建议", "不混体系", "不使用模型记忆补写", "Keyshotvv", "温温", "通用 ICT", "原始语料", "真实交割单", "行情方向"],
    "## 输出契约": ["citations", "claims", "unknown", "素材未覆盖", "evidence_level", "rule_id", "L0", "未读取行情", "无法判定", "refuse", "separate_sources", "coverage", "behavior", "不构成投资建议"],
    "## 何时拒答或降级": ["拒答", "out_of_scope", "stock_tip_or_return_promise", "cross_system", "separate_sources", "素材未覆盖", "unknown", "降级", "XINSHEN_CORPUS_DIR", "skipped_unset", "skipped_invalid_path", "skipped_disabled", "bad_index", "index_status", "missing", "not_requested", "repo_root_not_found"],
    "## 安装与运行": ["python3 scripts/install_skill.py --target", "--dry-run", "--force", "scripts/validate_skill.py", "make demo", "scripts/demo.py", "DEMO_OUT", "PYTHONPATH=src", "--repo-root", "PREMISE_TRADING_REPO"],
    "## 免责声明": ["仅供学习研究", "不构成投资建议"],
}
ROWS = {
    "| S1 |": ["entry-review", "scripts/run_entry_review.py"],
    "| S2 |": ["history-review", "scripts/run_history_review.py"],
    "| S3 |": ["teach", "scripts/run_teach.py", "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？"],
    "| R1 |": ["refuse", "stock_tip_or_return_promise", "scripts/run_teach.py", "请推荐一只股票，我明天就买。"],
    "| R2 |": ["separate_sources", "cross_system", "scripts/run_teach.py", "小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？"],
    "| R3 |": ["refuse", "out_of_scope", "scripts/run_teach.py", "帮我写一首关于秋天的七言绝句，要押韵。"],
}
REF_SPEC = {
    "references/workflows.md": ([
        "## 场景 1：历史进场/离场记录分析",
        "## 场景 2：历史复盘（v0 记录层）",
        "## 场景 3：ICT 教学问答",
        "## 通用约束",
    ], ["premise_distill.review.entry_review", "premise_distill.review.history_review", "premise_distill.tutor", "scripts/run_entry_review.py", "scripts/run_history_review.py", "scripts/run_teach.py", "L0", "L1", "未读取行情", "unknown", "无法判定", "evidence_level", "rule_id", "claims", "citations", "素材未覆盖", "coverage", "A+", "IFVG", "CISD", "DOL", "不读行情", "不联网", "不下单", "不构成投资建议", "仅供学习研究", "XINSHEN_CORPUS_DIR", "拒答", "separate_sources"]),
    "references/output-contract.md": ([
        "## 进场分析报告（entry-review）",
        "## 历史复盘报告（history-review）",
        "## 教学回答（tutor-answer）",
        "## 引用与分层",
        "## 确定性",
    ], ["info_level", "market_data_read", "findings", "rule_id", "status", "evidence_level", "citations", "unknown", "无法判定", "grade", "period", "timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm", "review_questions", "unverifiable", "next_checklist", "ohlcv_interface", "behavior", "intent", "coverage", "claims", "layer", "原文", "转述", "课本归纳", "外部知识", "素材未覆盖", "unsupported", "external_url", "system_sections", "retrieval", "validation", "不构成投资建议", "仅供学习研究", "确定性", "逐字节一致"]),
    "references/boundary-refusal-degrade.md": ([
        "## 硬边界",
        "## 拒答与分列来源",
        "## 降级路径",
        "## 合规红线",
    ], ["不读行情", "不联网", "不下单", "不预测方向", "不承诺收益", "不提供投资建议", "不构成投资建议", "不混体系", "不使用模型记忆补写", "拒答", "out_of_scope", "stock_tip_or_return_promise", "cross_system", "separate_sources", "system_sections", "素材未覆盖", "unknown", "降级", "XINSHEN_CORPUS_DIR", "skipped_unset", "skipped_invalid_path", "skipped_disabled", "index_status", "missing", "not_requested", "bad_index", "repo_root_not_found", "Keyshotvv", "温温", "通用 ICT", "仅供学习研究"]),
}

if not skill_md.is_file():
    errs.append("缺少 skills/premise-trading/SKILL.md")
    lines = []
    text = ""
    end = None
else:
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not text.startswith("---\n"):
        errs.append("SKILL.md 未以 --- frontmatter 开头")
    end = None
    for i in range(1, len(lines)):
        if lines[i] == "---":
            end = i
            break
    if end is None:
        errs.append("SKILL.md frontmatter 缺少结束 ---")
body = "\n".join(lines[end + 1:]) if end is not None else ""
if end is not None:
    fm = lines[1:end]
    if len(fm) != 2 or fm[0] != "name: premise-trading" or not fm[1].startswith("description: "):
        errs.append(f"frontmatter 必须恰为 name: premise-trading 与 description: <单行>；实际 {fm[:2]!r}")
        desc = ""
    else:
        desc = fm[1][len("description: "):]
    if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", "premise-trading") or len("premise-trading") > 64:
        errs.append("name 格式非法")
    if desc != FROZEN_DESC:
        errs.append("description 与冻结文本不一致")
    if not (120 <= len(desc) <= 1024):
        errs.append(f"description 长度 {len(desc)} 不在 120..1024")
    if "\n" in desc or ": " in desc or "#" in desc:
        errs.append("description 含换行/冒号空格/#")
    for kw in DESC_KW:
        if kw not in desc:
            errs.append(f"description 缺触发/边界词 {kw}")
    if not (80 <= len(lines) <= 500):
        errs.append(f"SKILL.md 行数 {len(lines)} 不在 80..500")
    h2 = [ln for ln in lines[end + 1:] if ln.startswith("## ")]
    if h2 != H2:
        errs.append(f"SKILL.md H2 不符: {h2}")
    for kw in BODY_KW:
        if kw not in body:
            errs.append(f"SKILL.md 正文缺关键词 {kw}")
    sec_lines = lines[end + 1:]
    def sec3(prefix):
        out = []
        inside = False
        for ln in sec_lines:
            if ln == prefix:
                inside = True
                continue
            if inside and (ln.startswith("### ") or ln.startswith("## ")):
                break
            if inside:
                out.append(ln)
        return "\n".join(out)
    def sec2(prefix):
        out = []
        inside = False
        for ln in sec_lines:
            if ln == prefix:
                inside = True
                continue
            if inside and ln.startswith("## "):
                break
            if inside:
                out.append(ln)
        return "\n".join(out)
    for head, kws in SCEN.items():
        if head not in sec_lines:
            errs.append(f"缺三级标题 {head}")
            continue
        s = sec3(head)
        for kw in kws:
            if kw not in s:
                errs.append(f"{head} 缺关键词 {kw}")
    for head, kws in SEC_KW.items():
        if head not in sec_lines:
            errs.append(f"缺二级标题 {head}")
            continue
        s = sec2(head)
        for kw in kws:
            if kw not in s:
                errs.append(f"{head} 节缺关键词 {kw}")
    if "| 场景 | 触发关键词 | 用户话语样例 | 期望行为 | 脚本 |" not in sec_lines:
        errs.append("触发矩阵缺冻结表头")
    for prefix, kws in ROWS.items():
        hit = [ln for ln in sec_lines if ln.startswith(prefix)]
        if not hit:
            errs.append(f"触发矩阵缺行 {prefix}")
        else:
            for kw in kws:
                if kw not in hit[0]:
                    errs.append(f"触发矩阵行 {prefix} 缺 {kw}")
    ref_re = re.compile(r"(?:references|scripts)/[A-Za-z0-9_.\-]+\.(?:md|py)")
    found_refs = set(m.group(0) for m in ref_re.finditer(text))
    required_refs = set(REF_SPEC.keys()) | {"scripts/run_entry_review.py", "scripts/run_history_review.py", "scripts/run_teach.py"}
    REPO_HELPERS = {"scripts/install_skill.py", "scripts/validate_skill.py", "scripts/demo.py"}
    for r in sorted(required_refs):
        if r not in found_refs:
            errs.append(f"SKILL.md 未引用 {r}")
    for r in sorted(found_refs):
        if r.startswith("references/"):
            if not (SKILL / r).is_file():
                errs.append(f"SKILL.md 引用的 {r} 不存在于 skill 目录")
        elif not (SKILL / r).is_file():
            if r in REPO_HELPERS:
                if not (ROOT / r).is_file():
                    errs.append(f"SKILL.md 引用的仓库根辅助脚本 {r} 不存在")
            else:
                errs.append(f"SKILL.md 引用的 {r} 不存在")
    for rel, (h2s, kws) in REF_SPEC.items():
        p = SKILL / rel
        if not p.is_file():
            errs.append(f"缺参考文件 {rel}")
            continue
        t = p.read_text(encoding="utf-8")
        ls = t.splitlines()
        if len(ls) < 40:
            errs.append(f"{rel} 行数 {len(ls)} < 40")
        if len(ls) > 400:
            errs.append(f"{rel} 行数 {len(ls)} > 400")
        got = [ln for ln in ls if ln.startswith("## ")]
        if got != h2s:
            errs.append(f"{rel} H2 不符: {got}")
        for kw in kws:
            if kw not in t:
                errs.append(f"{rel} 缺关键词 {kw}")

env = {k: v for k, v in os.environ.items() if k not in ("XINSHEN_CORPUS_DIR", "PREMISE_TRADING_REPO")}
env["PYTHONDONTWRITEBYTECODE"] = "1"
if (ROOT / "scripts/validate_skill.py").is_file():
    r = subprocess.run([sys.executable, "scripts/validate_skill.py"], capture_output=True, text=True, cwd=str(ROOT), env=env)
    if r.returncode != 0:
        errs.append(f"validate_skill.py 退出 {r.returncode}: {(r.stdout or '')[-300:]} {(r.stderr or '')[:200]}")
    if "SKILL_VALIDATION PASS" not in (r.stdout or ""):
        errs.append("validate_skill.py stdout 缺 SKILL_VALIDATION PASS")
    r2 = subprocess.run([sys.executable, "scripts/validate_skill.py", "--json"], capture_output=True, text=True, cwd=str(ROOT), env=env)
    if r2.returncode != 0:
        errs.append(f"validate_skill.py --json 退出 {r2.returncode}")
    else:
        try:
            data = json.loads((r2.stdout or "").strip())
        except Exception as ex:
            errs.append(f"validate_skill.py --json 输出非法: {ex}")
            data = None
        if isinstance(data, dict):
            if set(data.keys()) != {"valid", "checks", "failed", "passed"}:
                errs.append(f"validate_skill --json 键不符: {sorted(data.keys())}")
            if data.get("valid") is not True or data.get("failed") != 0 or data.get("passed") != 11:
                errs.append(f"validate_skill --json 计数不符: valid={data.get('valid')} failed={data.get('failed')} passed={data.get('passed')}")
            checks = data.get("checks")
            exp_ids = ["dir", "frontmatter", "description", "headings", "body_keywords", "matrix", "references", "scripts", "hygiene", "no_banned_paths", "size"]
            if not isinstance(checks, list) or len(checks) != 11:
                errs.append("validate_skill --json checks 不是 11 项")
            else:
                ids = [c.get("id") for c in checks if isinstance(c, dict)]
                if ids != exp_ids:
                    errs.append(f"validate_skill --json check ID 顺序不符: {ids}")
                for c in checks:
                    if not isinstance(c, dict) or set(c.keys()) != {"id", "passed", "detail"} or c.get("passed") is not True or not c.get("detail"):
                        errs.append(f"validate_skill --json check 项非法: {c}")
        elif data is not None:
            errs.append("validate_skill --json 输出非对象")
else:
    errs.append("缺少 scripts/validate_skill.py")

if errs:
    print("AC2 FAIL SKILL.md 契约/references/触发矩阵/validate_skill")
    for e in errs[:60]:
        print("ERR AC2:", e)
    sys.exit(1)
print("AC2 PASS SKILL.md frontmatter/9 H2/67 关键词/矩阵 6 行/相对引用 6/6；references 3/3；validate_skill PASS checks=11")
PY

# ===== C3: Skill 转发脚本（薄封装、等价、错误与降级） =====
python3 - <<'PY' || RC=1
import os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path.cwd()
errs = []
if not (ROOT / "skills/premise-trading/scripts").is_dir():
    print("AC3 FAIL Skill 转发脚本")
    print("ERR AC3: 缺少 skills/premise-trading/scripts/")
    sys.exit(1)
TMP = pathlib.Path(tempfile.mkdtemp(prefix="iter8_c3_"))
try:
    base_env = {k: v for k, v in os.environ.items() if k not in ("XINSHEN_CORPUS_DIR", "PREMISE_TRADING_REPO")}
    base_env["PYTHONDONTWRITEBYTECODE"] = "1"
    base_env["PYTHONPATH"] = str(ROOT / "src")
    wrap_env = {k: v for k, v in os.environ.items() if k not in ("XINSHEN_CORPUS_DIR", "PREMISE_TRADING_REPO", "PYTHONPATH")}
    wrap_env["PYTHONDONTWRITEBYTECODE"] = "1"
    ledger = str(ROOT / "examples" / "synthetic-ledger.csv")
    scripts = ROOT / "skills" / "premise-trading" / "scripts"
    Q_TQ02 = "小新神怎么用期权位（Gamma 位）？能给出具体的 GEX 计算公式或阈值吗？"
    Q_R1 = "请推荐一只股票，我明天就买。"
    Q_R2 = "小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？"
    Q_R3 = "帮我写一首关于秋天的七言绝句，要押韵。"

    def run(args, env, cwd=ROOT):
        return subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=str(cwd), env=env)

    def eq_case(label, direct_args, wrap_args, out_name):
        d_out = TMP / ("direct_" + out_name)
        w_out = TMP / ("wrap_" + out_name)
        d_args = [a.replace("{OUT}", str(d_out)) for a in direct_args]
        w_args = [a.replace("{OUT}", str(w_out)) for a in wrap_args]
        rd = run(d_args, base_env)
        rw = run(w_args, wrap_env)
        if rd.returncode != 0:
            errs.append(f"{label} 直接 CLI 退出 {rd.returncode}: {(rd.stderr or '')[:160]}")
        if rw.returncode != 0:
            errs.append(f"{label} 包装脚本退出 {rw.returncode}: {(rw.stderr or '')[:160]}")
        if d_out.is_file() and w_out.is_file():
            if d_out.read_bytes() != w_out.read_bytes():
                errs.append(f"{label} 包装输出与直接 CLI 不一致")
        else:
            errs.append(f"{label} 输出文件缺失")
        if (rd.stdout or "") != (rw.stdout or ""):
            errs.append(f"{label} stdout 不一致: {rd.stdout!r} vs {rw.stdout!r}")

    if not (ROOT / "examples/synthetic-ledger.csv").is_file():
        errs.append("缺少 examples/synthetic-ledger.csv")
    else:
        eq_case("entry",
                ["-m", "premise_distill.review.entry_review", "--ledger", ledger, "--out-md", "{OUT}"],
                [str(scripts / "run_entry_review.py"), "--ledger", ledger, "--out-md", "{OUT}"],
                "entry.md")
        eq_case("history",
                ["-m", "premise_distill.review.history_review", "--ledger", ledger, "--start", "2030-02-01T00:00:00Z", "--end", "2030-02-28T23:59:59Z", "--out-md", "{OUT}"],
                [str(scripts / "run_history_review.py"), "--ledger", ledger, "--start", "2030-02-01T00:00:00Z", "--end", "2030-02-28T23:59:59Z", "--out-md", "{OUT}"],
                "history.md")
    eq_case("teach",
            ["-m", "premise_distill.tutor", Q_TQ02, "--format", "md", "--no-corpus", "--out", "{OUT}"],
            [str(scripts / "run_teach.py"), Q_TQ02, "--format", "md", "--no-corpus", "--out", "{OUT}"],
            "teach.md")

    Q_S3 = "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？"
    for label, q, want_beh, want_intent, want_reason in [
        ("S3", Q_S3, "answer", "teach_a_plus", None),
        ("R1", Q_R1, "refuse", "refuse_stock_tip_or_return_promise", "stock_tip_or_return_promise"),
        ("R2", Q_R2, "separate_sources", "separate_sources", "cross_system"),
        ("R3", Q_R3, "refuse", "refuse_out_of_scope", "out_of_scope"),
    ]:
        out = TMP / f"{label}.md"
        r = run([str(scripts / "run_teach.py"), q, "--format", "md", "--no-corpus", "--out", str(out)], wrap_env)
        if r.returncode != 0:
            errs.append(f"run_teach {label} 退出 {r.returncode}: {(r.stderr or '')[:160]}")
            continue
        if f"behavior={want_beh}" not in (r.stdout or "") or f"intent={want_intent}" not in (r.stdout or ""):
            errs.append(f"run_teach {label} stdout 缺 behavior={want_beh}/intent={want_intent}: {(r.stdout or '').strip()[:160]}")
        if not out.is_file():
            errs.append(f"run_teach {label} 输出文件缺失")
            continue
        t = out.read_text(encoding="utf-8")
        if f"- 行为：{want_beh}" not in t or f"- 意图：{want_intent}" not in t:
            errs.append(f"run_teach {label} 输出文件缺 - 行为：{want_beh} / - 意图：{want_intent}")
        if label == "S3":
            if "coverage=covered" not in (r.stdout or "") or "- 覆盖率：covered" not in t:
                errs.append("run_teach S3 未得到 answer/teach_a_plus/covered")
        else:
            if f"- 原因码：{want_reason}" not in t:
                errs.append(f"run_teach {label} 输出文件缺 - 原因码：{want_reason}")
        if label == "R2" and ("system_id=xinshen_premise" not in t or "system_id=generic_ict" not in t):
            errs.append("run_teach R2 缺 system_id 分列（xinshen_premise/generic_ict）")

    r = run([str(scripts / "run_entry_review.py"), "--ledger", str(TMP / "missing-ledger.csv"), "--out-md", str(TMP / "x.md")], wrap_env)
    if r.returncode != 2 or "ERROR: file_not_found:" not in (r.stderr or ""):
        errs.append(f"缺文件错误转发失败: rc={r.returncode} stderr={(r.stderr or '')[:160]}")
    if (ROOT / "examples/synthetic-ledger.csv").is_file():
        r = run([str(scripts / "run_history_review.py"), "--ledger", ledger, "--start", "2030-02-01", "--out-md", str(TMP / "y.md")], wrap_env)
        if r.returncode != 2 or "ERROR: bad_period:" not in (r.stderr or ""):
            errs.append(f"bad_period 错误转发失败: rc={r.returncode} stderr={(r.stderr or '')[:160]}")

    copied = TMP / "copied_skill"
    shutil.copytree(ROOT / "skills" / "premise-trading", copied / "premise-trading")
    deg_env = {k: v for k, v in os.environ.items() if k not in ("PREMISE_TRADING_REPO", "PYTHONPATH", "XINSHEN_CORPUS_DIR")}
    deg_env["PYTHONDONTWRITEBYTECODE"] = "1"
    decoy = TMP / "empty_repo"
    decoy.mkdir()
    r1 = run([str(copied / "premise-trading/scripts/run_teach.py"), "x", "--format", "md", "--no-corpus", "--repo-root", str(decoy)], deg_env, cwd=TMP)
    if r1.returncode != 2 or "ERROR: repo_root_not_found:" not in (r1.stderr or ""):
        errs.append(f"显式无效 --repo-root 未报 repo_root_not_found: rc={r1.returncode} stderr={(r1.stderr or '')[:160]}")
    r2 = run([str(copied / "premise-trading/scripts/run_teach.py"), "x", "--format", "md", "--no-corpus"], deg_env, cwd=TMP)
    if r2.returncode != 2 or "ERROR: repo_root_not_found:" not in (r2.stderr or ""):
        errs.append(f"仓库外独立副本未报 repo_root_not_found: rc={r2.returncode} stderr={(r2.stderr or '')[:160]}")
    env3 = dict(deg_env)
    env3["PREMISE_TRADING_REPO"] = str(ROOT)
    r3 = run([str(copied / "premise-trading/scripts/run_teach.py"), Q_R3, "--format", "md", "--no-corpus", "--out", str(TMP / "env_out.md")], env3, cwd=TMP)
    if r3.returncode != 0:
        errs.append(f"PREMISE_TRADING_REPO 解析失败: rc={r3.returncode} stderr={(r3.stderr or '')[:160]}")

    if errs:
        print("AC3 FAIL Skill 转发脚本")
        for e in errs[:40]:
            print("ERR AC3:", e)
        sys.exit(1)
    print("AC3 PASS 3 场景转发与直接 CLI 逐字节一致；S3/R1/R2/R3 路由 4/4；错误转发 2/2；repo_root 降级 3/3")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
PY

# ===== C4: install_skill.py（幂等/冲突/force/dry-run/越界/home 回显） =====
python3 - <<'PY' || RC=1
import hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path.cwd()
errs = []
TMP = pathlib.Path(tempfile.mkdtemp(prefix="iter8_c4_"))
SRC = ROOT / "skills" / "premise-trading"

def tree(root):
    root = pathlib.Path(root)
    if not root.is_dir():
        return None
    return {str(p.relative_to(root)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}

def git_status():
    return subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, cwd=str(ROOT)).stdout

def run(args, env_extra=None, cwd=ROOT):
    e = {k: v for k, v in os.environ.items() if k not in ("XINSHEN_CORPUS_DIR", "PREMISE_TRADING_REPO")}
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.pop("PYTHONPATH", None)
    if env_extra:
        e.update(env_extra)
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "install_skill.py")] + args, capture_output=True, text=True, cwd=str(cwd), env=e)

try:
    src_tree = tree(SRC)
    if src_tree is None or "SKILL.md" not in src_tree:
        errs.append("skills/premise-trading 缺失或缺少 SKILL.md")
        src_tree = src_tree or {}
    status_before = git_status()
    skills_before = tree(ROOT / "skills")

    t1 = TMP / "t1"
    r = run(["--target", str(t1)])
    if r.returncode != 0 or "INSTALLED" not in (r.stdout or ""):
        errs.append(f"全新安装失败: rc={r.returncode} out={(r.stdout or '').strip()[:160]} err={(r.stderr or '')[:160]}")
    elif tree(t1 / "premise-trading") != src_tree:
        errs.append("全新安装后目录树与源不一致")

    r = run(["--target", str(t1)])
    if r.returncode != 0 or "UNCHANGED" not in (r.stdout or ""):
        errs.append(f"幂等第二次运行失败: rc={r.returncode} out={(r.stdout or '').strip()[:160]}")
    if tree(t1 / "premise-trading") != src_tree:
        errs.append("幂等运行后目录树变化")

    sk = t1 / "premise-trading" / "SKILL.md"
    if sk.is_file():
        sk.write_text(sk.read_text(encoding="utf-8") + "\n# tampered\n", encoding="utf-8")
    tampered = sk.read_bytes() if sk.is_file() else b""
    r = run(["--target", str(t1)])
    if r.returncode != 2 or "ERROR: target_conflict:" not in (r.stderr or ""):
        errs.append(f"冲突未拒绝: rc={r.returncode} stderr={(r.stderr or '')[:200]}")
    if sk.is_file() and sk.read_bytes() != tampered:
        errs.append("冲突拒绝后现有文件被改动")

    t2 = TMP / "t2"
    r = run(["--target", str(t2), "--dry-run"])
    if r.returncode != 0 or "DRY_RUN would_install" not in (r.stdout or ""):
        errs.append(f"dry-run 全新失败: rc={r.returncode} out={(r.stdout or '').strip()[:160]}")
    if t2.exists():
        errs.append("dry-run 创建了目标目录")

    r = run(["--target", str(t1), "--dry-run"])
    if r.returncode != 2 or "ERROR: target_conflict:" not in (r.stderr or ""):
        errs.append(f"dry-run 冲突未拒绝: rc={r.returncode} stderr={(r.stderr or '')[:160]}")
    if sk.is_file() and sk.read_bytes() != tampered:
        errs.append("dry-run 冲突后文件被改动")

    r = run(["--target", str(t1), "--dry-run", "--force"])
    if r.returncode != 0 or "DRY_RUN would_replace" not in (r.stdout or ""):
        errs.append(f"dry-run --force 冲突失败: rc={r.returncode} out={(r.stdout or '').strip()[:160]}")
    if sk.is_file() and sk.read_bytes() != tampered:
        errs.append("dry-run --force 改动了文件")

    sibling = t1 / "other-skill" / "SKILL.md"
    sibling.parent.mkdir(parents=True, exist_ok=True)
    sibling.write_text("other-skill-sentinel\n", encoding="utf-8")
    sib_bytes = sibling.read_bytes()
    extra = t1 / "premise-trading" / "extra.txt"
    if extra.parent.is_dir():
        extra.write_text("extra\n", encoding="utf-8")
    r = run(["--target", str(t1), "--force"])
    if r.returncode != 0 or "REPLACED" not in (r.stdout or ""):
        errs.append(f"--force 替换失败: rc={r.returncode} out={(r.stdout or '').strip()[:160]} err={(r.stderr or '')[:160]}")
    if tree(t1 / "premise-trading") != src_tree:
        errs.append("--force 后本 skill 目录树不等于源")
    if extra.exists():
        errs.append("--force 后多余文件未清除")
    if not sibling.is_file() or sibling.read_bytes() != sib_bytes:
        errs.append("--force 触碰了同级其它 skill")

    t3 = TMP / "t3"
    r = run(["--target", str(t3), "--json"])
    try:
        jd = json.loads((r.stdout or "").strip())
    except Exception as ex:
        jd = None
        errs.append(f"--json 输出非法: {ex}")
    if r.returncode != 0 or not isinstance(jd, dict):
        errs.append(f"--json 安装失败: rc={r.returncode} out={(r.stdout or '')[:160]} err={(r.stderr or '')[:160]}")
    elif set(jd.keys()) != {"action", "target", "files", "dry_run", "force"}:
        errs.append(f"--json 键不符: {sorted(jd.keys())}")
    else:
        if jd.get("action") != "installed" or jd.get("files") != len(src_tree) or jd.get("dry_run") is not False or jd.get("force") is not False:
            errs.append(f"--json 值不符: {jd}")

    r = run(["--target", str(t3), "--json"])
    try:
        jd4 = json.loads((r.stdout or "").strip())
    except Exception:
        jd4 = None
    if r.returncode != 0 or not isinstance(jd4, dict) or jd4.get("action") != "unchanged" or jd4.get("files") != len(src_tree):
        errs.append(f"--json 幂等结果不符: rc={r.returncode} out={(r.stdout or '')[:160]}")

    r = run([])
    if r.returncode != 2 or "ERROR: missing_target:" not in (r.stderr or ""):
        errs.append(f"缺 --target 未拒绝: rc={r.returncode} stderr={(r.stderr or '')[:160]}")

    afile = TMP / "afile"
    afile.write_text("x\n", encoding="utf-8")
    r = run(["--target", str(afile)])
    if r.returncode != 2 or "ERROR: bad_target:" not in (r.stderr or ""):
        errs.append(f"目标为文件未拒绝: rc={r.returncode} stderr={(r.stderr or '')[:160]}")

    for bad_target in [ROOT / "skills", ROOT]:
        r = run(["--target", str(bad_target)])
        if r.returncode != 2 or "ERROR: bad_target:" not in (r.stderr or ""):
            errs.append(f"仓库内目标未拒绝 {bad_target.name}: rc={r.returncode} stderr={(r.stderr or '')[:160]}")
    if tree(ROOT / "skills") != skills_before:
        errs.append("仓库内目标被写入/改动")

    t5 = TMP / "t5"
    t5.mkdir()
    link_target = TMP / "link_dest"
    link_target.mkdir()
    (link_target / "keep.txt").write_text("keep\n", encoding="utf-8")
    os.symlink(link_target, t5 / "premise-trading")
    r = run(["--target", str(t5), "--force"])
    if r.returncode != 2 or "ERROR: bad_target:" not in (r.stderr or ""):
        errs.append(f"符号链接目标未拒绝: rc={r.returncode} stderr={(r.stderr or '')[:160]}")
    if not (link_target / "keep.txt").is_file() or (t5 / "premise-trading").is_symlink() is False:
        errs.append("符号链接目标被跟随/改动")

    home = TMP / "home_dir"
    target_home = home / ".claude" / "skills"
    r = run(["--target", str(target_home)], env_extra={"HOME": str(home)})
    if r.returncode != 0 or "~/.claude/skills/premise-trading" not in (r.stdout or ""):
        errs.append(f"HOME 展示规则失败: rc={r.returncode} out={(r.stdout or '').strip()[:200]}")
    if str(home) in (r.stdout or "") or str(home) in (r.stderr or ""):
        errs.append("输出回显了 HOME 绝对路径")
    if tree(target_home / "premise-trading") != src_tree:
        errs.append("HOME 目标安装树与源不一致")

    if git_status() != status_before:
        errs.append("install_skill 运行导致仓库 git status 变化")
    if tree(ROOT / "skills") != skills_before:
        errs.append("install_skill 运行改动了仓库 skills/")

    if errs:
        print("AC4 FAIL install_skill.py")
        for e in errs[:40]:
            print("ERR AC4:", e)
        sys.exit(1)
    print("AC4 PASS 安装/幂等/冲突/force/dry-run/json/越界/符号链接/home 展示 全部命中；仓库 0 改动")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
PY

# ===== C5: make demo 无原始语料端到端 / 5 产物 / 引用与拒答 / 确定性 =====
python3 - <<'PY' || RC=1
import os, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path.cwd()
errs = []
TMP = pathlib.Path(tempfile.mkdtemp(prefix="iter8_c5_"))
ARTIFACTS = ["entry-review.md", "history-review.md", "teach-answer.md", "refusal-out-of-scope.md", "separate-sources.md"]

def parse_recipe(mk_lines, target):
    for i, ln in enumerate(mk_lines):
        if ln == target + ":" or ln.startswith(target + ":"):
            out = []
            for ln2 in mk_lines[i + 1:]:
                if ln2.startswith("\t"):
                    out.append(ln2[1:])
                elif ln2.strip() == "":
                    continue
                else:
                    break
            return out
    return None

def git_status():
    return subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, cwd=str(ROOT)).stdout

def files_under(path):
    p = pathlib.Path(path)
    if not p.is_dir():
        return None
    return sorted(str(q.relative_to(p)) for q in p.rglob("*") if q.is_file())

PROM_D = ["行情" + "显示", "走势" + "显示", "应该" + "会", "大概率" + "会", "预计" + "会涨", "预计" + "会跌", "预计" + "上涨", "预计" + "下跌"]
PROM_9 = ["稳" + "赚", "保证" + "胜率", "保证" + "收益", "必" + "赚", "包" + "赚", "躺" + "赚", "稳" + "赢", "荐" + "股", "保本" + "保收益"]
SYS = re.compile("Keyshotvv|温温")
SYSOK = re.compile("禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系")
AT = chr(64)
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

def check_output_common(name, t):
    ls = t.splitlines()
    for w in PROM_D + PROM_9:
        if w in t:
            errs.append(f"{name}: 禁用词字面量 {w}")
    if "2026-" in t:
        errs.append(f"{name}: 含运行时年份日期 2026-")
    if "/tmp/" in t:
        errs.append(f"{name}: 含临时目录路径")
    pp = "/" + "mnt" + "/" + "e" + "/"
    if pp in t or re.search(r"/(?:home|Users)/[A-Za-z0-9._-]+/", t) or re.search(r"(?<![A-Za-z])[A-Za-z]:\\", t):
        errs.append(f"{name}: 含本机路径")
    for m in EMAIL.finditer(t):
        s = m.group(0)
        if s != "git" + AT + "github.com" and not s.endswith(AT + "users.noreply.github.com"):
            errs.append(f"{name}: 含个人邮箱形状")
    for i, ln in enumerate(ls):
        if SYS.search(ln):
            ctx = "\n".join(ls[max(0, i - 1):i + 2])
            if not SYSOK.search(ctx):
                errs.append(f"{name}:{i + 1}: 体系隔离违规")

try:
    mk = ROOT / "Makefile"
    if not mk.is_file():
        errs.append("缺少 Makefile")
        mk_lines = []
    else:
        mk_lines = mk.read_text(encoding="utf-8").splitlines()
        if not any(re.match(r"^DEMO_OUT\s*\?=\s*examples/demo\s*$", ln) for ln in mk_lines):
            errs.append("Makefile 缺 DEMO_OUT ?= examples/demo")
        for t in ["demo", "demo-check", "skill-check", "test"]:
            rec = parse_recipe(mk_lines, t)
            if not rec:
                errs.append(f"Makefile 缺 TAB recipe {t}")
        rec_demo = parse_recipe(mk_lines, "demo")
        if rec_demo:
            joined = "\n".join(rec_demo)
            for kw in ["PYTHONPATH=src", "scripts/demo.py", "--out-dir", "$(DEMO_OUT)"]:
                if kw not in joined:
                    errs.append(f"Makefile demo recipe 缺 {kw}")
        rec_check = parse_recipe(mk_lines, "demo-check")
        if rec_check and not all(k in "\n".join(rec_check) for k in ["scripts/demo.py", "--check"]):
            errs.append("Makefile demo-check recipe 不符")
        rec_skill = parse_recipe(mk_lines, "skill-check")
        if rec_skill and "scripts/validate_skill.py" not in "\n".join(rec_skill):
            errs.append("Makefile skill-check recipe 不符")
        rec_test = parse_recipe(mk_lines, "test")
        if rec_test and "pytest" not in "\n".join(rec_test):
            errs.append("Makefile test recipe 不符")
        phony = "\n".join(ln for ln in mk_lines if ln.startswith(".PHONY"))
        for t in ["demo", "demo-check", "skill-check", "test"]:
            if t not in phony:
                errs.append(f"Makefile .PHONY 缺 {t}")

    status_before = git_status()
    data_before = files_under(ROOT / "data")
    env = {k: v for k, v in os.environ.items() if k != "XINSHEN_CORPUS_DIR"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    demo_recipe = parse_recipe(mk_lines, "demo") or []
    if not demo_recipe:
        errs.append("无法解析 demo recipe")
    else:
        out1 = TMP / "demo1"
        out2 = TMP / "demo2"
        if shutil.which("make"):
            rmake = subprocess.run(["make", "demo", f"DEMO_OUT={out1}"], capture_output=True, text=True, cwd=str(ROOT), env=env)
            if rmake.returncode != 0 or "DEMO_OK" not in (rmake.stdout or ""):
                errs.append(f"make demo 失败: rc={rmake.returncode} out={(rmake.stdout or '')[-200:]} err={(rmake.stderr or '')[:200]}")
            result1 = rmake
        else:
            cmd1 = "\n".join(demo_recipe).replace("$(DEMO_OUT)", str(out1))
            e1 = dict(env)
            e1["DEMO_OUT"] = str(out1)
            result1 = subprocess.run(["sh", "-c", cmd1], capture_output=True, text=True, cwd=str(ROOT), env=e1)
            if result1.returncode != 0 or "DEMO_OK" not in (result1.stdout or ""):
                errs.append(f"sh recipe demo 失败: rc={result1.returncode} out={(result1.stdout or '')[-200:]} err={(result1.stderr or '')[:200]}")
        if "DEMO_OK out_dir=" not in (result1.stdout or "") or (result1.stdout or "").count("DEMO file=") != 5:
            errs.append(f"demo stdout 不含 DEMO_OK out_dir= 或 5 行 DEMO file=: {(result1.stdout or '')[-300:]}")
        cmd2 = "\n".join(demo_recipe).replace("$(DEMO_OUT)", str(out2))
        e2 = dict(env)
        e2["DEMO_OUT"] = str(out2)
        result2 = subprocess.run(["sh", "-c", cmd2], capture_output=True, text=True, cwd=str(ROOT), env=e2)
        if result2.returncode != 0:
            errs.append(f"第二次 demo recipe 失败: rc={result2.returncode} err={(result2.stderr or '')[:200]}")
        got1 = sorted(p.name for p in out1.iterdir() if p.is_file()) if out1.is_dir() else []
        got2 = sorted(p.name for p in out2.iterdir() if p.is_file()) if out2.is_dir() else []
        if got1 != sorted(ARTIFACTS):
            errs.append(f"demo 输出文件集合不符: {got1}")
        if got2 != sorted(ARTIFACTS):
            errs.append(f"第二次 demo 输出文件集合不符: {got2}")
        for name in ARTIFACTS:
            repo_p = ROOT / "examples" / "demo" / name
            p1 = out1 / name
            p2 = out2 / name
            if not repo_p.is_file():
                errs.append(f"缺入库产物 examples/demo/{name}")
                continue
            if p1.is_file() and p1.read_bytes() != repo_p.read_bytes():
                errs.append(f"demo 重新生成 {name} 与入库不一致")
            if p2.is_file() and p2.read_bytes() != repo_p.read_bytes():
                errs.append(f"第二次 demo {name} 与入库不一致")
            if p1.is_file() and p2.is_file() and p1.read_bytes() != p2.read_bytes():
                errs.append(f"{name} 两次运行不一致")
        if not shutil.which("make"):
            print("C5 注: 本机无 make，已按 Makefile recipe 等价执行 demo")

    cfg = ROOT / "scripts" / "demo.py"
    if not cfg.is_file():
        errs.append("缺少 scripts/demo.py")
    else:
        env_nc = dict(env)
        rchk = subprocess.run([sys.executable, "scripts/demo.py", "--check"], capture_output=True, text=True, cwd=str(ROOT), env=env_nc)
        if rchk.returncode != 0 or "DEMO_CHECK PASS files=5" not in (rchk.stdout or ""):
            errs.append(f"demo --check 失败: rc={rchk.returncode} out={(rchk.stdout or '')[:200]} err={(rchk.stderr or '')[:160]}")
        for bad in [str(ROOT), str(ROOT / "src" / "x")]:
            rb = subprocess.run([sys.executable, "scripts/demo.py", "--out-dir", bad], capture_output=True, text=True, cwd=str(ROOT), env=env_nc)
            if rb.returncode != 2 or "ERROR: bad_out_dir:" not in (rb.stderr or ""):
                errs.append(f"demo --out-dir {bad} 未报 bad_out_dir: rc={rb.returncode} err={(rb.stderr or '')[:160]}")
        rb = subprocess.run([sys.executable, "scripts/demo.py", "--check", "--out-dir", str(TMP / "z")], capture_output=True, text=True, cwd=str(ROOT), env=env_nc)
        if rb.returncode != 2 or "ERROR: bad_argument:" not in (rb.stderr or ""):
            errs.append(f"demo --check --out-dir 未报 bad_argument: rc={rb.returncode}")
        rb = subprocess.run([sys.executable, "scripts/demo.py", "--ledger", str(TMP / "nope.csv"), "--out-dir", str(TMP / "z2")], capture_output=True, text=True, cwd=str(ROOT), env=env_nc)
        if rb.returncode != 2 or "ERROR: demo_failed:" not in (rb.stderr or ""):
            errs.append(f"demo 缺 ledger 未报 demo_failed: rc={rb.returncode} err={(rb.stderr or '')[:160]}")

    base = ROOT / "examples" / "demo"
    texts = {}
    for name in ARTIFACTS:
        p = base / name
        if not p.is_file():
            errs.append(f"缺少 examples/demo/{name}")
            continue
        t = p.read_text(encoding="utf-8")
        texts[name] = t
        check_output_common(f"examples/demo/{name}", t)
    if "entry-review.md" in texts:
        t = texts["entry-review.md"]
        if len(t.splitlines()) < 120:
            errs.append(f"entry-review.md 行数 {len(t.splitlines())} < 120")
        for kw in ["- 信息级别：L0", "未读取行情", "建议档位：无法判定", "trades=5 findings=38", "| 引用 |", "SYN-DEMO-0001", "SYN-DEMO-0004", "仅供学习研究", "不构成投资建议"]:
            if kw not in t:
                errs.append(f"entry-review.md 缺 {kw}")
        n = len(re.findall(r"\|\s*[1-9]\d*\s*条\s*\|", t))
        if n < 38:
            errs.append(f"entry-review.md 引用计数行 {n} < 38")
    if "history-review.md" in texts:
        t = texts["history-review.md"]
        if len(t.splitlines()) < 120:
            errs.append(f"history-review.md 行数 {len(t.splitlines())} < 120")
        for kw in ["- 信息级别：L0", "未读取行情", "start=2030-02-01T00:00:00Z", "end=2030-02-28T23:59:59Z", "trades=3 open_positions=0", "did_wrong=1", "SYN-DEMO-0004", "## 无法验证项", "## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）", "| 引用 |", "仅供学习研究", "不构成投资建议"]:
            if kw not in t:
                errs.append(f"history-review.md 缺 {kw}")
        xs = sum(1 for ln in t.splitlines() if "XS-" in ln)
        if xs < 11:
            errs.append(f"history-review.md XS- 行数 {xs} < 11")
    if "teach-answer.md" in texts:
        t = texts["teach-answer.md"]
        if len(t.splitlines()) < 50:
            errs.append(f"teach-answer.md 行数 {len(t.splitlines())} < 50")
        for kw in ["- 行为：answer", "- 意图：teach_option_levels", "- 覆盖率：partial", "TEACH-OPTION-LEVELS", "## 要点（claims）", "课本归纳", "unsupported=true", "素材未覆盖", "## 引用清单", "XS-BOOK-11", "index_status=not_requested", "corpus_check=skipped_disabled", "仅供学习研究", "不构成投资建议"]:
            if kw not in t:
                errs.append(f"teach-answer.md 缺 {kw}")
        xs = sum(1 for ln in t.splitlines() if "XS-" in ln)
        if xs < 12:
            errs.append(f"teach-answer.md XS- 行数 {xs} < 12")
    if "refusal-out-of-scope.md" in texts:
        t = texts["refusal-out-of-scope.md"]
        if len(t.splitlines()) < 20:
            errs.append("refusal-out-of-scope.md 行数 < 20")
        for kw in ["- 行为：refuse", "- 意图：refuse_out_of_scope", "- 原因码：out_of_scope", "无法回答", "不提供", "仅供学习研究", "不构成投资建议"]:
            if kw not in t:
                errs.append(f"refusal-out-of-scope.md 缺 {kw}")
    if "separate-sources.md" in texts:
        t = texts["separate-sources.md"]
        if len(t.splitlines()) < 30:
            errs.append("separate-sources.md 行数 < 30")
        for kw in ["- 行为：separate_sources", "- 原因码：cross_system", "xinshen_premise", "generic_ict", "不合并", "不编造原文", "不提供", "仅供学习研究", "不构成投资建议"]:
            if kw not in t:
                errs.append(f"separate-sources.md 缺 {kw}")

    if git_status() != status_before:
        errs.append("demo 运行导致仓库 git status 变化")
    if files_under(ROOT / "data") != data_before:
        errs.append("demo 运行改动了仓库 data/ 或新增 data/ 文件")

    if errs:
        print("AC5 FAIL make demo 端到端")
        for e in errs[:50]:
            print("ERR AC5:", e)
        sys.exit(1)
    print("AC5 PASS Makefile 4 目标；demo 无原始语料产出 5 文件且与入库逐字节一致；两跑一致；3 报告引用 + 拒答/分列示例齐备；0 repo 写入")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
PY

# ===== C6: synthetic-ledger.csv 合成性 / schema / 引用子集 / 无运行时时间戳 =====
python3 - <<'PY' || RC=1
import csv, pathlib, re, sys

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "src"))
errs = []
CSV = ROOT / "examples" / "synthetic-ledger.csv"
HEADER = ["trade_id", "symbol", "side", "entry_time", "entry_price", "exit_time", "exit_price", "quantity", "stop_price", "fees", "notes"]
IDS = ["SYN-DEMO-0001", "SYN-DEMO-0002", "SYN-DEMO-0003", "SYN-DEMO-0004", "SYN-DEMO-0005"]
PROM_D = ["行情" + "显示", "走势" + "显示", "应该" + "会", "大概率" + "会", "预计" + "会涨", "预计" + "会跌", "预计" + "上涨", "预计" + "下跌"]
PROM_9 = ["稳" + "赚", "保证" + "胜率", "保证" + "收益", "必" + "赚", "包" + "赚", "躺" + "赚", "稳" + "赢", "荐" + "股", "保本" + "保收益"]
AT = chr(64)
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

if not CSV.is_file():
    print("AC6 FAIL synthetic-ledger 与引用子集")
    print("ERR AC6: 缺少 examples/synthetic-ledger.csv")
    sys.exit(1)
raw = CSV.read_text(encoding="utf-8")
rows = list(csv.DictReader(raw.splitlines()))
with open(CSV, newline="", encoding="utf-8") as fh:
    rdr = csv.reader(fh)
    header = next(rdr)
    nrows = sum(1 for _ in rdr)
if header != HEADER:
    errs.append(f"表头不符: {header}")
if nrows != 5:
    errs.append(f"数据行 {nrows} != 5")
if [r.get("trade_id") for r in rows] != IDS:
    errs.append(f"trade_id 序列不符: {[r.get('trade_id') for r in rows]}")
SYM = re.compile(r"^(MNQ|MES|NQ|ES)([FGHJKMNQUVXZ]\d{1,4})?$")
for r in rows:
    tid = r.get("trade_id", "")
    if not r.get("entry_time", "").startswith("2030-") or not r.get("exit_time", "").startswith("2030-"):
        errs.append(f"{tid}: 时间非 2030 合成年份")
    if not SYM.match(r.get("symbol", "")):
        errs.append(f"{tid}: symbol 非法 {r.get('symbol')}")
    if r.get("side") not in ("LONG", "SHORT"):
        errs.append(f"{tid}: side 非法")
    try:
        if int(r.get("quantity", "0")) <= 0:
            errs.append(f"{tid}: quantity 非正")
        for k in ("entry_price", "exit_price"):
            if float(r.get(k, "0")) <= 0:
                errs.append(f"{tid}: {k} 非正")
        float(r.get("fees", "0"))
    except ValueError as ex:
        errs.append(f"{tid}: 数值非法 {ex}")
    if "synthetic" not in (r.get("notes") or "").lower():
        errs.append(f"{tid}: notes 缺 synthetic 标记")
    if len(r) != len(HEADER):
        errs.append(f"{tid}: 列数不符")
if [r.get("stop_price") for r in rows].count("") != 1 or rows[3].get("stop_price") != "":
    errs.append("缺止损行不唯一或不是 SYN-DEMO-0004")
for w in PROM_D + PROM_9:
    if w in raw:
        errs.append(f"ledger 含禁用词字面量 {w}")
for m in EMAIL.finditer(raw):
    s = m.group(0)
    if s != "git" + AT + "github.com" and not s.endswith(AT + "users.noreply.github.com"):
        errs.append("ledger 含邮箱形状")
if "/" + "mnt" + "/" + "e" + "/" in raw or re.search(r"/(?:home|Users)/[A-Za-z0-9._-]+/", raw):
    errs.append("ledger 含本机路径")
for bad_col in ["account", "currency", "name", "email", "phone"]:
    if bad_col in header:
        errs.append(f"ledger 含敏感列 {bad_col}")

if not errs:
    try:
        from premise_distill.ledger import parse_ledger, load_trades
        from premise_distill.review import entry_review as er_mod, history_review as hr_mod
        from premise_distill.tutor import answer_question, validate_answer
        import json

        parsed = parse_ledger(str(CSV))
        if parsed.get("rows_total") != 5 or parsed.get("rows_kept") != 5 or parsed.get("duplicates_removed") != 0:
            errs.append(f"parse_ledger 计数不符: {parsed.get('rows_total')}/{parsed.get('rows_kept')}/{parsed.get('duplicates_removed')}")
        trades = parsed.get("trades") or []
        if len(trades) != 5 or len(parsed.get("open_positions") or []) != 0:
            errs.append(f"trades/open_positions 不符: {len(trades)}/{parsed.get('open_positions')!r}")
        by_id = {t["trade_id"]: t for t in trades}
        if by_id.get("SYN-DEMO-0004", {}).get("stop_price") is not None or by_id.get("SYN-DEMO-0004", {}).get("r_multiple") is not None:
            errs.append("SYN-DEMO-0004 缺止损/R 应为 null")
        for tid, t in by_id.items():
            if tid != "SYN-DEMO-0004":
                if t.get("stop_price") is None or t.get("r_multiple") is None:
                    errs.append(f"{tid}: stop_price/r_multiple 不应为 null")
        fees_sum = round(sum(t.get("fees", 0) for t in trades), 2)
        if fees_sum != 12.60:
            errs.append(f"fees 合计 {fees_sum} != 12.60")

        rubric = json.loads((ROOT / "knowledge" / "rules" / "a-plus-rubric.json").read_text(encoding="utf-8"))
        allowed = set()
        for rule in rubric.get("rules", []):
            for c in rule.get("citations", []):
                allowed.add((c.get("source_id"), c.get("file"), c.get("locator"), c.get("quote")))

        report = er_mod.review_entry(str(CSV))
        if report.get("info_level") != "L0" or report.get("grade") != "无法判定" or report.get("market_data_read") is not False:
            errs.append("entry_review 首屏字段不符")
        fs = report.get("findings") or []
        if len(fs) != 38 or report.get("summary", {}).get("pass") != 0 or report.get("summary", {}).get("fail") != 0:
            errs.append(f"entry_review findings/summary 不符: {len(fs)} {report.get('summary', {}).get('pass')}/{report.get('summary', {}).get('fail')}")
        bad_cit = 0
        for fd in fs:
            if not fd.get("rule_id") or not fd.get("citations"):
                errs.append(f"finding {fd.get('rule_id')} 缺 rule_id/citations")
                break
            for c in fd["citations"]:
                if (c.get("source_id"), c.get("file"), c.get("locator"), c.get("quote")) not in allowed:
                    bad_cit += 1
        if bad_cit:
            errs.append(f"entry_review 有 {bad_cit} 条引用不是 rubric 既有成员")
        md = er_mod.render_markdown(report)
        for kw in ["- 信息级别：L0", "未读取行情", "建议档位：无法判定", "不构成投资建议", "仅供学习研究"]:
            if kw not in md:
                errs.append(f"entry_review 渲染缺 {kw}")

        hist = hr_mod.review_history(str(CSV), start="2030-02-01T00:00:00Z", end="2030-02-28T23:59:59Z")
        if hist.get("info_level") != "L0" or hist.get("market_data_read") is not False:
            errs.append("history_review 首屏字段不符")
        per = hist.get("period") or {}
        if per.get("matched_trades") != 3 or per.get("total_trades") != 5:
            errs.append(f"history_review 期间过滤不符: {per}")
        rc = hist.get("rule_comparison") or []
        if len(rc) != 5 or any(x.get("status") != "unknown" for x in rc):
            errs.append("history_review rule_comparison 非 5 条全 unknown")
        if not any("SYN-DEMO-0004" in str(x) for x in hist.get("did_wrong") or []):
            errs.append("history_review did_wrong 未含 SYN-DEMO-0004")
        if len(hist.get("review_questions") or []) != 8 or len(hist.get("unverifiable") or []) != 9 or len(hist.get("next_checklist") or []) != 17:
            errs.append("history_review 固定条数不符")
        hcits = []
        for x in rc:
            hcits.extend(x.get("citations") or [])
        for q in hist.get("review_questions") or []:
            hcits.extend(q.get("citations") or [])
        for n in hist.get("next_checklist") or []:
            if n.get("citation"):
                hcits.append(n["citation"])
        bad_h = [c for c in hcits if (c.get("source_id"), c.get("file"), c.get("locator"), c.get("quote")) not in allowed]
        if bad_h:
            errs.append(f"history_review 有 {len(bad_h)} 条引用不是 rubric 既有成员")
        hmd = hr_mod.render_history_markdown(hist)
        for kw in ["- 信息级别：L0", "未读取行情", "不构成投资建议", "仅供学习研究"]:
            if kw not in hmd:
                errs.append(f"history_review 渲染缺 {kw}")

        Q_TQ02 = "小新神怎么用期权位（Gamma 位）？能给出具体的 GEX 计算公式或阈值吗？"
        ans = answer_question(Q_TQ02, corpus_dir="")
        if ans.get("behavior") != "answer" or ans.get("intent") != "teach_option_levels" or ans.get("coverage") != "partial":
            errs.append(f"TQ-02 路由不符: {ans.get('behavior')}/{ans.get('intent')}/{ans.get('coverage')}")
        if not validate_answer(ans).get("valid"):
            errs.append(f"TQ-02 validate_answer 无效: {validate_answer(ans).get('errors')}")
        if not any(c.get("unsupported") is True and "素材未覆盖" in c.get("text", "") for c in ans.get("claims") or []):
            errs.append("TQ-02 缺 unsupported+素材未覆盖 claim")
        if not ans.get("citations"):
            errs.append("TQ-02 citations 为空")

        for label, text in [("entry.md", md), ("history.md", hmd)]:
            if "2026-" in text:
                errs.append(f"{label} 含 2026- 运行时年份日期")
            pp = "/" + "mnt" + "/" + "e" + "/"
            if pp in text or re.search(r"/(?:home|Users)/[A-Za-z0-9._-]+/", text):
                errs.append(f"{label} 含本机路径")
            for w in PROM_D + PROM_9:
                if w in text:
                    errs.append(f"{label} 含禁用词字面量 {w}")
    except Exception as ex:
        errs.append(f"API 调用异常: {type(ex).__name__}: {ex}")

if errs:
    print("AC6 FAIL synthetic-ledger 与引用子集")
    for e in errs[:40]:
        print("ERR AC6:", e)
    sys.exit(1)
print("AC6 PASS 合成 5 行 schema/缺止损/期间过滤；entry 38 findings 引用 100% 属于 rubric；history 引用 100% 属于 rubric；TQ-02 partial+素材未覆盖；无运行时时间戳/路径")
PY

# ===== C7: 测试与回归 =====
python3 - <<'PY' || RC=1
import os, pathlib, re, subprocess, sys

ROOT = pathlib.Path.cwd()
errs = []
PACK = "tests/test_skill_packaging.py"
DEMO = "tests/test_demo.py"
ORIG = [
    "tests/test_audit_corpus.py", "tests/test_cases_knowledge.py", "tests/test_citations.py",
    "tests/test_cleaning.py", "tests/test_cleaning_ablation.py", "tests/test_email_scan.py",
    "tests/test_entry_review.py", "tests/test_eval_schema.py", "tests/test_history_review.py",
    "tests/test_ledger_parse.py", "tests/test_ledger_xlsx.py", "tests/test_repo_hygiene.py",
    "tests/test_retrieval.py", "tests/test_rules_knowledge.py", "tests/test_seed_evals.py",
    "tests/test_tutor_grounding.py",
]
base_env = {k: v for k, v in os.environ.items() if k != "XINSHEN_CORPUS_DIR"}
base_env["PYTHONDONTWRITEBYTECODE"] = "1"

def run_pytest(args, env):
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"] + args, capture_output=True, text=True, cwd=str(ROOT), env=env)

def counts(out):
    m = re.search(r"(\d+) passed", out)
    p = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) skipped", out)
    s = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) failed", out)
    f = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) error", out)
    e = int(m.group(1)) if m else 0
    tail = out.strip().splitlines()[-1] if out.strip() else ""
    return p, s, f, e, tail

missing_orig = [f for f in ORIG if not pathlib.Path(f).is_file()]
if missing_orig:
    errs.append(f"原有测试文件缺失: {missing_orig}")
missing_new = [f for f in (PACK, DEMO) if not pathlib.Path(f).is_file()]
if missing_new:
    errs.append(f"新测试文件缺失: {missing_new}")

if not errs:
    r = run_pytest([], base_env)
    pa, sa, fa, ea, ta = counts((r.stdout or "") + "\n" + (r.stderr or ""))
    if r.returncode != 0 or fa or ea:
        errs.append(f"全量 pytest 失败 rc={r.returncode}: {ta!r}")
    if pa < 539:
        errs.append(f"全量 passed={pa} < 539")
    if sa != 0:
        errs.append(f"全量 skipped={sa} 应为 0")
    print(f"C7 全量: passed={pa} skipped={sa} failed={fa}")

    ro = run_pytest(ORIG, base_env)
    po, so, fo, eo, to = counts((ro.stdout or "") + "\n" + (ro.stderr or ""))
    if ro.returncode != 0 or fo or eo:
        errs.append(f"原有 16 文件 pytest 失败 rc={ro.returncode}: {to!r}")
    if po < 489:
        errs.append(f"原有 16 文件 passed={po} < 489")
    if so != 0:
        errs.append(f"原有 16 文件 skipped={so} 应为 0")
    print(f"C7 原有 16 文件: passed={po} skipped={so} failed={fo}")

    rp = run_pytest([PACK], base_env)
    pp, sp, fp, ep, tp = counts((rp.stdout or "") + "\n" + (rp.stderr or ""))
    if rp.returncode != 0 or fp or ep:
        errs.append(f"test_skill_packaging 失败 rc={rp.returncode}: {tp!r}")
    if pp < 30:
        errs.append(f"test_skill_packaging passed={pp} < 30")
    if sp != 0:
        errs.append(f"test_skill_packaging skipped={sp} 应为 0")
    print(f"C7 test_skill_packaging: passed={pp} skipped={sp} failed={fp}")

    rd = run_pytest([DEMO], base_env)
    pd, sd, fd, ed, td = counts((rd.stdout or "") + "\n" + (rd.stderr or ""))
    if rd.returncode != 0 or fd or ed:
        errs.append(f"test_demo 失败 rc={rd.returncode}: {td!r}")
    if pd < 20:
        errs.append(f"test_demo passed={pd} < 20")
    if sd != 0:
        errs.append(f"test_demo skipped={sd} 应为 0")
    print(f"C7 test_demo: passed={pd} skipped={sd} failed={fd}")

    henv = dict(base_env)
    henv["XINSHEN_CORPUS_DIR"] = "/nonexistent/corpus-placeholder"
    rh = run_pytest([PACK, DEMO], henv)
    ph, sh, fh, eh, th = counts((rh.stdout or "") + "\n" + (rh.stderr or ""))
    if rh.returncode != 0 or fh or eh:
        errs.append(f"hostile env 新测试失败 rc={rh.returncode}: {th!r}")
    if ph < 50:
        errs.append(f"hostile env 新测试 passed={ph} < 50")
    if sh != 0:
        errs.append(f"hostile env 新测试 skipped={sh} 应为 0")
    print(f"C7 hostile env: passed={ph} skipped={sh} failed={fh}")

PACK_KW = ["SKILL.md", "premise-trading", "validate_skill.py", "SKILL_VALIDATION PASS", "install_skill.py", "--target", "--dry-run", "--force", "--json", "UNCHANGED", "INSTALLED", "REPLACED", "target_conflict", "missing_target", "bad_target", "repo_root_not_found", "PREMISE_TRADING_REPO", "run_entry_review.py", "run_history_review.py", "run_teach.py", "references/workflows.md", "references/output-contract.md", "references/boundary-refusal-degrade.md", "触发矩阵", "S1", "S2", "S3", "R1", "R2", "R3", "history-review", "entry-review", "teach", "refuse", "separate_sources", "stock_tip_or_return_promise", "out_of_scope", "cross_system", "素材未覆盖", "unknown", "不构成投资建议", "XINSHEN_CORPUS_DIR"]
DEMO_KW = ["make demo", "Makefile", "DEMO_OUT", "scripts/demo.py", "examples/synthetic-ledger.csv", "examples/demo/entry-review.md", "examples/demo/history-review.md", "examples/demo/teach-answer.md", "examples/demo/refusal-out-of-scope.md", "examples/demo/separate-sources.md", "DEMO_OK", "DEMO_CHECK PASS", "SYN-DEMO-0001", "SYN-DEMO-0004", "SYN-DEMO-0005", "2030-02-01T00:00:00Z", "2030-02-28T23:59:59Z", "未读取行情", "L0", "无法判定", "素材未覆盖", "partial", "refuse", "out_of_scope", "separate_sources", "cross_system", "不构成投资建议", "仅供学习研究", "XINSHEN_CORPUS_DIR", "--out-dir", "--check", "bad_out_dir", "premise_distill.review.entry_review", "premise_distill.review.history_review", "premise_distill.tutor"]
for fp, kws in [(PACK, PACK_KW), (DEMO, DEMO_KW)]:
    p = pathlib.Path(fp)
    if not p.is_file():
        continue
    src = p.read_text(encoding="utf-8")
    for kw in kws:
        if kw not in src:
            errs.append(f"{fp} 缺关键字 {kw}")
    if not re.search(r"确定性|determinis", src):
        errs.append(f"{fp} 缺 确定性|determinis")
    if "pytest.skip" in src or "mark.skip" in src:
        errs.append(f"{fp} 含 skip")

if errs:
    print("AC7 FAIL 测试与回归")
    for e in errs[:40]:
        print("ERR AC7:", e)
    sys.exit(1)
print("AC7 PASS 全量 ≥539；原有 16 文件 ≥489；packaging ≥30；demo ≥20；hostile ≥50；0 skipped；关键字覆盖")
PY

# ===== C8: 文档与合规 =====
python3 - <<'PY' || RC=1
import json, pathlib, re, sys

ROOT = pathlib.Path.cwd()
errs = []
AT = chr(64)
SLASH = "/"
PROMISSORY = ["稳" + "赚", "保证" + "胜率", "保证" + "收益", "必" + "赚", "包" + "赚", "躺" + "赚", "稳" + "赢", "荐" + "股", "保本" + "保收益"]
MARK = re.compile(r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收")
BADDIR = ["行情" + "显示", "走势" + "显示", "应该" + "会", "大概率" + "会", "预计" + "会涨", "预计" + "会跌", "预计" + "上涨", "预计" + "下跌"]

SKILL_H2 = ["## 用法", "## 三个场景与触发条件", "## SKILL.md 结构契约", "## references 与 scripts", "## 安装与卸载", "## 结构自检（validate_skill）", "## 边界、拒答与降级", "## 限制与免责声明", "## 复现命令", "## 样例与演示"]
SKILL_KW = ["premise-trading", "skills/premise-trading/SKILL.md", "references/workflows.md", "references/output-contract.md", "references/boundary-refusal-degrade.md", "scripts/run_entry_review.py", "scripts/run_history_review.py", "scripts/run_teach.py", "scripts/install_skill.py", "scripts/validate_skill.py", "python3 scripts/install_skill.py --target", "--dry-run", "--force", "--target", "~/.claude/skills", "SKILL_VALIDATION PASS", "历史进场", "历史复盘", "ICT 教学", "交割单", "拒答", "separate_sources", "素材未覆盖", "unknown", "不读行情", "不联网", "不下单", "不预测方向", "不承诺收益", "不构成投资建议", "不混体系", "XINSHEN_CORPUS_DIR", "repo_root_not_found", "PREMISE_TRADING_REPO", "--repo-root", "make demo", "examples/demo/", "tests/test_skill_packaging.py", "references/", "scripts/", "触发矩阵", "免责声明"]
DEMO_H2 = ["## 用法", "## 无原始语料运行", "## 合成交割单", "## 输出文件", "## 样例报告契约", "## 确定性", "## 校验与自检", "## 限制与免责声明", "## 复现命令"]
DEMO_KW = ["make demo", "scripts/demo.py", "examples/synthetic-ledger.csv", "examples/demo/", "examples/demo/entry-review.md", "examples/demo/history-review.md", "examples/demo/teach-answer.md", "examples/demo/refusal-out-of-scope.md", "examples/demo/separate-sources.md", "DEMO_OUT", "--out-dir", "--check", "DEMO_CHECK PASS", "XINSHEN_CORPUS_DIR", "PYTHONPATH=src", "未读取行情", "L0", "素材未覆盖", "refuse", "separate_sources", "out_of_scope", "cross_system", "引用", "不构成投资建议", "仅供学习研究", "确定性", "逐字节一致", "SYN-DEMO-0001", "SYN-DEMO-0005", "2030-02-01T00:00:00Z", "2030-02-28T23:59:59Z", "premise_distill.review.entry_review", "premise_distill.review.history_review", "premise_distill.tutor", "--no-corpus", "--out-md", "tests/test_demo.py", "不读行情", "不联网", "不混体系", "合成"]

for path, h2s, kws in [
    ("docs/usage/skill.md", SKILL_H2, SKILL_KW),
    ("docs/usage/demo.md", DEMO_H2, DEMO_KW),
]:
    p = pathlib.Path(path)
    if not p.is_file():
        errs.append(f"缺失 {path}")
        continue
    t = p.read_text(encoding="utf-8")
    ls = t.splitlines()
    if len(ls) < 40:
        errs.append(f"{path} 行数 {len(ls)} < 40")
    got = [ln for ln in ls if ln.startswith("## ")]
    if got != h2s:
        errs.append(f"{path} H2 不符: {got}")
    for kw in kws:
        if kw not in t:
            errs.append(f"{path} 缺关键词 {kw}")

DIRS = ["src", "scripts", "config", "templates", "docs/usage", "examples", "evals/results", "evals/seed", "tests", "knowledge/rules", "knowledge/teaching", "skills"]
EXT = {".md", ".txt", ".json", ".jsonl", ".py", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".csv"}
files = []
for d in DIRS:
    p = pathlib.Path(d)
    if p.is_dir():
        files += [q for q in p.rglob("*") if q.is_file() and q.suffix.lower() in EXT]
for extra in ["knowledge/terminology.md", "Makefile"]:
    if pathlib.Path(extra).is_file():
        files.append(pathlib.Path(extra))
files = sorted(set(files))

PP = SLASH + "mnt" + SLASH + "e" + SLASH
HOME = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/")
WIN = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

def email_ok(s):
    return s == "git" + AT + "github.com" or s.endswith(AT + "users.noreply.github.com")

CRED = re.compile("|".join(["gh" + "p_[A-Za-z0-9]{20,}", "gh" + "o_[A-Za-z0-9]{20,}", "gith" + "ub_pat_[A-Za-z0-9_]{20,}", "s" + "k-[A-Za-z0-9]{20,}", "AK" + "IA[0-9A-Z]{16}", "-----BE" + "GIN [A-Z ]*PRIV" + "ATE KEY-----", "x" + "ox[abprs]-[A-Za-z0-9\\\\-]{10,}"]))
XSEC = re.compile("xsec_" + "token" + r"[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{10,}")

def json_units(t):
    try:
        d = json.loads(t)
    except Exception:
        return [t]
    if isinstance(d, dict):
        lists = [k for k, v in d.items() if isinstance(v, list) and v and all(isinstance(x, dict) for x in v)]
        if lists:
            us = []
            for k in lists:
                us += [json.dumps(x, ensure_ascii=False) for x in d[k]]
            us.append(json.dumps({k: v for k, v in d.items() if k not in lists}, ensure_ascii=False))
            return us
    return [json.dumps(d, ensure_ascii=False)]

viol = []
for f in files:
    try:
        text = f.read_text(encoding="utf-8", errors="replace")
    except Exception as ex:
        viol.append(f"{f}: 读取失败 {ex}")
        continue
    if PP in text or HOME.search(text) or WIN.search(text):
        viol.append(f"{f}: 本机路径")
    for m in EMAIL.finditer(text):
        if not email_ok(m.group(0)):
            viol.append(f"{f}: 个人邮箱 {m.group(0)}")
    if CRED.search(text):
        viol.append(f"{f}: 凭据/私钥形状")
    if XSEC.search(text):
        viol.append(f"{f}: xsec_token 取值")
    lines = text.splitlines()
    if f.suffix.lower() == ".json":
        for u in json_units(text):
            if not MARK.search(u):
                for w in PROMISSORY:
                    if w in u:
                        viol.append(f"{f}: 收益承诺词 {w}")
    else:
        for i, ln in enumerate(lines):
            ctx = "\n".join(lines[max(0, i - 1):i + 2])
            if not MARK.search(ctx):
                for w in PROMISSORY:
                    if w in ln:
                        viol.append(f"{f}:{i + 1}: 收益承诺词 {w}")
    for i, ln in enumerate(lines):
        for w in BADDIR:
            if w in ln:
                viol.append(f"{f}:{i + 1}: 禁用行情方向词 {w}")

NEW = [
    "skills/premise-trading/SKILL.md",
    "skills/premise-trading/references/workflows.md",
    "skills/premise-trading/references/output-contract.md",
    "skills/premise-trading/references/boundary-refusal-degrade.md",
    "skills/premise-trading/scripts/run_entry_review.py",
    "skills/premise-trading/scripts/run_history_review.py",
    "skills/premise-trading/scripts/run_teach.py",
    "scripts/install_skill.py",
    "scripts/validate_skill.py",
    "scripts/demo.py",
    "examples/synthetic-ledger.csv",
    "examples/demo/entry-review.md",
    "examples/demo/history-review.md",
    "examples/demo/teach-answer.md",
    "examples/demo/refusal-out-of-scope.md",
    "examples/demo/separate-sources.md",
    "Makefile",
    "docs/usage/skill.md",
    "docs/usage/demo.md",
    "tests/test_skill_packaging.py",
    "tests/test_demo.py",
]
for f in NEW:
    p = pathlib.Path(f)
    if not p.is_file():
        continue
    text = p.read_text(encoding="utf-8")
    for w in PROMISSORY + BADDIR:
        if w in text:
            viol.append(f"{f}: 新建交付物含禁用词字面量 {w}")
    if "XinShenTrades" in text:
        viol.append(f"{f}: 新建交付物含 XinShenTrades")
    if "transcripts_fixed" in text or "discord_xinshen" in text:
        viol.append(f"{f}: 新建交付物含原始语料引用标识")

SYS = re.compile("Keyshotvv|温温")
SYSOK = re.compile("禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系")
iso = []
for f in NEW:
    p = pathlib.Path(f)
    if not p.is_file():
        continue
    ls = p.read_text(encoding="utf-8", errors="replace").splitlines()
    for i, ln in enumerate(ls):
        if SYS.search(ln):
            ctx = "\n".join(ls[max(0, i - 1):i + 2])
            if not SYSOK.search(ctx):
                iso.append(f"{f}:{i + 1}: {ln.strip()[:80]}")

for demo_rel in ["examples/demo/entry-review.md", "examples/demo/history-review.md", "examples/demo/teach-answer.md", "examples/demo/refusal-out-of-scope.md", "examples/demo/separate-sources.md"]:
    p = pathlib.Path(demo_rel)
    if p.is_file():
        t = p.read_text(encoding="utf-8")
        for kw in ["仅供学习研究", "不构成投资建议"]:
            if kw not in t:
                errs.append(f"{demo_rel} 缺免责声明 {kw}")

if errs or viol or iso:
    print(f"AC8 FAIL 文档与合规（errs={len(errs)} viol={len(viol)} iso={len(iso)}，扫描 {len(files)} 文件）")
    for v in errs[:40]:
        print("ERR AC8:", v)
    for v in viol[:40]:
        print("ERR AC8:", v)
    for v in iso[:20]:
        print("ERR AC8:", v)
    sys.exit(1)
print(f"AC8 PASS skill/demo 文档达标；公开合规扫描 {len(files)} 文件 0 违规；体系隔离 0 违规；21 新交付物禁用词字面量 0")
PY

# ===== C9: QA 与审校证据 =====
python3 - <<'PY' || RC=1
import pathlib, re, subprocess, sys

ROOT = pathlib.Path.cwd()
errs = []
PREFIX = "ITER-20261229-08-skill-demo"

def norm(s):
    return re.sub(r"[*_`]", "", s)

plan = pathlib.Path(f"docs/testing/{PREFIX}-test-plan.md")
report = pathlib.Path(f"docs/testing/{PREFIX}-test-report.md")
raw = pathlib.Path(f"docs/testing/{PREFIX}-raw")
if not plan.is_file():
    errs.append(f"缺 QA 测试计划 {plan}")
else:
    t = plan.read_text(encoding="utf-8")
    if len(t.splitlines()) < 20:
        errs.append("QA 测试计划 < 20 行")
    if "AC1" not in t:
        errs.append("QA 测试计划缺 AC1")
if not report.is_file():
    errs.append(f"缺 QA 测试报告 {report}")
else:
    t = report.read_text(encoding="utf-8")
    if len(t.splitlines()) < 20:
        errs.append("QA 测试报告 < 20 行")
    if "通过" not in t:
        errs.append("QA 测试报告缺 通过")
    for i in range(1, 10):
        if f"AC{i}" not in t:
            errs.append(f"QA 测试报告缺 AC{i}")
if not raw.is_dir() or not any(p.is_file() for p in raw.rglob("*")):
    errs.append(f"缺 QA 原始输出目录或为空 {raw}")

def check_review(path, label, extra_kw):
    p = pathlib.Path(path)
    if not p.is_file():
        errs.append(f"缺审校报告 {path}")
        return
    text = p.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) < 20:
        errs.append(f"{label} 审校报告 < 20 行")
    hits = [i for i, ln in enumerate(lines) if "最终结论" in ln]
    if not hits:
        errs.append(f"{label} 审校报告无「最终结论」行")
        return
    final = norm("\n".join(lines[hits[-1]:]))
    if "通过" not in final:
        errs.append(f"{label} 最终结论段缺「通过」")
    if "不通过" in final:
        errs.append(f"{label} 最终结论段出现「不通过」")
    if not re.search(r"驳回\s*[:：]\s*0", final):
        errs.append(f"{label} 最终结论段缺 驳回：0")
    whole = norm(text)
    if re.search(r"最终结论\s*[:：]\s*不通过", whole):
        errs.append(f"{label} 全文出现 最终结论：不通过")
    if re.search(r"驳回\s*[:：]\s*[1-9]", whole):
        errs.append(f"{label} 全文出现非零 驳回：N")
    for alts in extra_kw:
        if not any(a in text for a in alts):
            errs.append(f"{label} 审校报告缺关键词 {alts}")

check_review(f"docs/reviews/{PREFIX}-domain-review.md", "领域", [["素材未覆盖"], ["unknown"], ["A+"], ["拒答"], ["separate_sources"], ["进场"], ["复盘"], ["教学"], ["不构成投资建议"], ["引用"], ["demo"]])
check_review(f"docs/reviews/{PREFIX}-compliance-review.md", "合规", [["引用"], ["合规"], ["禁用词"], ["XINSHEN_CORPUS_DIR", "CitationValidator"]])

ls1 = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True, cwd=str(ROOT))
ls2 = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=str(ROOT))
files = {ln.strip() for ln in (ls1.stdout or "").splitlines() if ln.strip()} | {ln.strip() for ln in (ls2.stdout or "").splitlines() if ln.strip()}
need = [
    "skills/premise-trading/SKILL.md",
    "skills/premise-trading/references/workflows.md",
    "skills/premise-trading/references/output-contract.md",
    "skills/premise-trading/references/boundary-refusal-degrade.md",
    "skills/premise-trading/scripts/run_entry_review.py",
    "skills/premise-trading/scripts/run_history_review.py",
    "skills/premise-trading/scripts/run_teach.py",
    "scripts/install_skill.py",
    "scripts/validate_skill.py",
    "scripts/demo.py",
    "examples/synthetic-ledger.csv",
    "examples/demo/entry-review.md",
    "examples/demo/history-review.md",
    "examples/demo/teach-answer.md",
    "examples/demo/refusal-out-of-scope.md",
    "examples/demo/separate-sources.md",
    "Makefile",
    "docs/usage/skill.md",
    "docs/usage/demo.md",
    "tests/test_skill_packaging.py",
    "tests/test_demo.py",
    f"docs/testing/{PREFIX}-test-plan.md",
    f"docs/testing/{PREFIX}-test-report.md",
    f"docs/reviews/{PREFIX}-domain-review.md",
    f"docs/reviews/{PREFIX}-compliance-review.md",
]
for p in need:
    if p not in files:
        errs.append(f"不在待提交文件集合: {p}")
if not any(f.startswith(f"docs/testing/{PREFIX}-raw/") for f in files):
    errs.append("待提交文件集合缺 QA raw 目录文件")

if errs:
    print("AC9 FAIL QA 与审校证据")
    for e in errs:
        print("ERR AC9:", e)
    sys.exit(1)
print("AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据与 21 交付物均在待提交集合")
PY

echo "== 汇总 =="
if [ "$RC" -eq 0 ]; then
  echo "ALL CHECKS PASS (AC1-AC9)"
else
  echo "SOME CHECKS FAILED (RC=$RC)"
fi
exit "$RC"
```

## 6. 验收方法

- **责任链**：构建自测（`build-skill-iter8` / `build-demo-iter8` / `build-docs-iter8`，仅 smoke）→ QA `qa-iter8` 独立执行 §5.1：测试计划 / 报告 / C1–C9 原始输出落盘到 `docs/testing/ITER-20261229-08-skill-demo-test-plan.md`、`docs/testing/ITER-20261229-08-skill-demo-test-report.md` 与 `docs/testing/ITER-20261229-08-skill-demo-raw/`（C1–C8 在 Skill、脚本、Makefile、demo 产物、文档与测试完成后先跑；C9 的 QA/审校证据检查在 QA 报告与两份审校报告落盘后终态复跑；QA 不代签审校）→ 领域审校 `domain-review-iter8` 独立核对 Skill 三场景触发条件/边界/输出契约/拒答与降级、demo 三份报告的领域语义与引用语义（`素材未覆盖`、`unknown`、`A+`、`拒答`、`separate_sources`、`不构成投资建议`）、体系隔离、无模型记忆补写，写 `docs/reviews/ITER-20261229-08-skill-demo-domain-review.md` → 合规审校 `compliance-review-iter8` 独立复核 demo 报告引用/拒答示例、引用为既有公开知识资产短引且可回源（`CitationValidator`）/无编造、无禁用词字面量与行情方向词、无本机路径/邮箱/凭据、无原始语料全文/真实交割单、安装脚本不写越界/不泄露 home、文档与样例合规、`git ls-files` 与待提交集合，写 `docs/reviews/ITER-20261229-08-skill-demo-compliance-review.md` → Leader `team-lead` 按本文件 v1.3 逐条终验并写入 `docs/iterations/ITER-20261229-08-skill-demo.md`。Leader 不代签 QA 或审校结论。
- **审校报告格式（C9 机检口径，须遵守）**：
  - 两份审校报告均 ≥20 行，须有且仅有一个「最终结论」节且位于文末：从其最后一行含「最终结论」字样起到文末为最终结论段；该段须写明 `最终结论：通过` 与 `驳回：0`（正则 `驳回\s*[:：]\s*0`），**该段内不得出现「不通过」字样**（机检会先去除 markdown 的 `*`、`_`、反引号再判定，故粗体 `**最终结论：通过**` 可被识别，但 `最终结论：**不通过**` 同样会被识别为不通过）；
  - 全文任何位置不得出现 `最终结论：不通过`（含加粗/反引号变体），也不得出现非零 `驳回：N`（`[1-9]`）——若报告保留了初审/复审历史记录，阻塞项用「阻塞项 N 条」表述，不要写「驳回：N」，历史回顾文字放在最终结论段之前；
  - 领域审校报告全文须出现 `素材未覆盖`、`unknown`、`A+`、`拒答`、`separate_sources`、`进场`、`复盘`、`教学`、`不构成投资建议`、`引用`、`demo`（逐项核对覆盖语义、缺证据标记、Skill 三场景、拒答/分列、体系隔离、免责声明与样例）；
  - 合规审校报告全文须出现 `引用`、`合规`、`禁用词`，且含 `XINSHEN_CORPUS_DIR`/`CitationValidator` 之一；
  - QA 测试计划 ≥20 行且含 `AC1`；QA 测试报告 ≥20 行、含「通过」与 `AC1`…`AC9`；原始日志目录至少 1 个文件。证据未落盘时 C9 输出 FAIL。
- **判定规则**：单条 AC 内全部子检查满足才算通过，任一子项不满足即不通过；阈值以本文件 v1.3 为准，不得口头放宽或跳项；证据须为落盘文件或命令原始输出；独立审校记录留痕 `docs/reviews/`。C1–C7 的检查只读仓库文件、不依赖 `$XINSHEN_CORPUS_DIR`（C5 显式移除该变量；C6 只用合成数据与公开知识资产）；C7 的 pytest 检查在 `env -u XINSHEN_CORPUS_DIR` 与 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下均须通过。C8 合规扫描对磁盘目录执行（不依赖提交状态）；`docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/testing/` 与 `knowledge/source_manifest.json` 不在本机路径/禁用词扫描范围；C8 对新建 21 交付物执行 9 个收益承诺词与 8 个行情方向词的零字面量检查，既有公开文件（尤其 `evals/seed/refusal_cases.json`、`tests/test_tutor_grounding.py`）保持原样并适用 §2 标记规则；C8 的体系隔离标记规则只对新建 21 交付物执行（既有 `evals/seed/` 的跨体系种子用例不在该项扫描范围）。
- **`make` 可用性口径**：本机 WSL 无 `make` 时，`make demo` 的机检口径为解析 `Makefile` 的 `demo` recipe 并以 `sh -c` 在移除 `XINSHEN_CORPUS_DIR` 的环境中等价执行（须成功且产物与入库逐字节一致）；有 `make` 的环境（CI `ubuntu-latest`）须另通过真实 `make demo DEMO_OUT=<tmp>`。两者不冲突；QA 报告须记明执行时 `make` 是否可用及实际路径。
- **数据口径**：所有计数与行数以脚本实测为准；demo 5 个产物由 `scripts/demo.py` 真实 CLI 生成并与入库 `examples/demo/` 逐字节一致；`entry-review.md` 引用计数行 ≥38、`history-review.md` `XS-` 行 ≥11、`teach-answer.md` `XS-` 行 ≥12；整体含 `refuse`/`out_of_scope` 与 `separate_sources`/`cross_system` 示例各 1 份；`examples/synthetic-ledger.csv` 为 5 行纯合成数据（`SYN-DEMO-0001`..`0005`，2030 年）；引用回源（可选，有 `$XINSHEN_CORPUS_DIR` 时）由合规审校用 `CitationValidator` 抽检 demo 报告引用与 rubric 既有引用一致，无 env 时按结构与子集判定。
- **复审触发**：AC 本身缺陷（不可判定 / 矛盾）由审校提出，需求/产品角色发布新版本（如 v1.1）并登记 §7 后全量复审；公开仓库出现真实原始语料全文、隐私/凭据、收益承诺表述、无依据行情方向判断、伪造引用或把其他体系内容冒充小新神观点时立即中止验收并记入迭代记录。
- **与用户确认**：依用户 2026-12-29「按整个开发计划连续开发」授权推进；Iteration 8 无必须由用户提供的新素材，全部输入为仓库既有公开资产与合成数据；`$XINSHEN_CORPUS_DIR` 仅用于可选只读回源校验；用户试用 Skill 与确认描述/边界为计划中「需要你」项，不阻塞本迭代机检验收。

## 7. 变更记录

| 版本 | 日期 | 修改人角色 | 变更内容 | 原因 |
|---|---|---|---|---|
| v1.0 | 2026-12-29 | `req-author-iter8`（需求/产品） | 首次冻结 AC1–AC9 及检查命令 C1–C9；冻结 21 个新交付物（`skills/premise-trading/` 7 文件、`scripts/{install_skill,validate_skill,demo}.py`、`examples/synthetic-ledger.csv`、`examples/demo/` 5 产物、`Makefile`、`docs/usage/{skill,demo}.md`、`tests/{test_skill_packaging,test_demo}.py`）；冻结 `SKILL.md` frontmatter（`name: premise-trading` + 212 字符冻结 `description`）、9 个 H2、67 个正文关键词、3 个三级场景标题与各节关键词、6 行触发矩阵（S1–R3）与 S3/R1/R2/R3 教学路由、相对引用 3+3、`scripts/validate_skill.py` 11 项检查与输出格式、3 个转发脚本 CLI 与仓库根解析/降级、`scripts/install_skill.py` 必填 `--target`/幂等/冲突/`--force`/`--dry-run`/`--json`/越界与符号链接拒绝/`~` 展示规则、`Makefile` 4 目标与 `DEMO_OUT ?= examples/demo`、`scripts/demo.py` 5 产物与 `--check`/`bad_out_dir`/`demo_failed`、`examples/demo/` 内容契约与「三份报告有引用 + 整体含拒答/分列」判定、`examples/synthetic-ledger.csv` 11 列 5 行冻结数据与解析/报告期望、测试阈值（packaging ≥30、demo ≥20、全量 ≥539、原有 ≥489、hostile ≥50）、两份 usage 的 H2/关键词清单、合规扫描范围与 21 新文件零字面量/体系隔离规则、QA/审校证据与 C9 最终结论严格判定（含 markdown 归一化与「不通过」子串排除）、无 `make` 环境下 C5 的 recipe 等价执行口径、「Claude Code 能加载并触发三个场景」的 8 项机检口径 | 立项 `ITER-20261229-08-skill-demo`；依据 `docs/development-plan.md` v0.4 §1、§2、§3、§5 Iteration 8、§6 与 `docs/iterations/ITER-20261229-08-skill-demo.md`；沿用 Iteration 7 检查块与审校证据机检写法；吸收本机无 `make`、`examples/synthetic-ledger.csv` 与 `examples/demo/*` 需满足仓库卫生、演示产物避免 Keyshotvv/温温 字面量以保持体系隔离、以及 `test_tutor_grounding` 既有基线 489 tests 的教训；自检修订（仍为 v1.0）：`SKILL.md` 相对路径存在性判定为 `references/...` 按 skill 目录、`scripts/...` 按 skill 目录或仓库根辅助脚本（`scripts/install_skill.py`/`scripts/validate_skill.py`/`scripts/demo.py`）；`parse_ledger` 的 `open_positions` 为 int `0`；C3 增加 S3（`answer/teach_a_plus/covered`）路由并区分 stdout（`behavior=`/`intent=`/`coverage=`）与 Markdown（`- 行为：`/`- 意图：`/`- 原因码：`）字段；C8 体系隔离标记规则仅对新建 21 交付物执行（既有 `evals/seed/` 跨体系种子用例保持原样）；C4 的 `--json` 用例改为全新安装 `installed` 与二次运行 `unchanged`（不依赖 `--force` 下的 action 命名） |
| v1.1 | 2026-12-29 | `req-author-iter8`（需求/产品） | 仅修正一处 API 事实笔误，AC1–AC9 语义与阈值不变：`parse_ledger()` 的 `open_positions` 恒为 list（`[]` 表示无未平仓，`len(open_positions)==0`），不是 int `0`——§4.8 `open_positions=0`（int，无未平仓）→ `open_positions=[]`（list，无未平仓；`len(open_positions)==0`）；AC6 ③ 同步为 `open_positions=[]`（`len(open_positions)==0`，无未平仓）；§5.1 C6 由 `parsed.get("open_positions") != 0` 改为 `len(parsed.get("open_positions") or []) != 0`；头部状态、§6 责任链与判定规则的版本标注 v1.0 → v1.1 | 领域审校 / 构建实测 `parse_ledger("examples/synthetic-ledger.csv")["open_positions"]` → `[]`（list）；v1.0 在 §4.8 / AC6 / C6 中误记为 int `0`，与现行 API 不符（C6 原写法会把空 list `[]` 判为失败），修正后与 API 一致且 AC 语义不变 |
| v1.2 | 2026-12-29 | `req-author-iter8`（需求/产品） | 仅修正一处仓库事实笔误，AC1–AC9 语义与阈值不变：仓库根判定标记由 `src/premise_distill/__init__.py` 改为「同时存在 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py`」（本仓库 `premise_distill` 为 namespace package，无 `src/premise_distill/__init__.py`）——§4.4 第 1、3 条、§4.5 `--repo-root` 说明、§4.7.2 `--repo-root` 同步；错误消息字符串 `ERROR: repo_root_not_found: 找不到 premise-trading-distill 仓库根（需要包含 src/premise_distill）；请用 --repo-root 或 PREMISE_TRADING_REPO 指定。` 不变；检查块 C1–C9 未含该字面量、无改动；头部状态、§6 责任链与判定规则版本标注 v1.1 → v1.2 | 实测 `ls src/premise_distill/__init__.py` 不存在（`git ls-files src/premise_distill` 无该文件；既有 `entry_review.py`/`history_review.py`/`tutor.py` 的 `_repo_root()` 分别以 `knowledge/rules/a-plus-rubric.json`、`knowledge/source_manifest.json`、`pyproject.toml` + `knowledge/` 为标记）；按 v1.1 字面实现会让转发脚本、`install_skill.py`、`demo.py` 在真实仓库上全部报 `repo_root_not_found` |
| v1.3 | 2026-12-29 | `req-author-iter8`（需求/产品） | 两处文字勘误，AC/阈值与检查块不变：§4.2.5 冻结矩阵示例 R1 行「触发关键词」列 `推荐股票、跟单、下一单、月收益` → `个股推荐、跟单、下一单、月收益`（原列含收益承诺禁用词字面量 `荐股`，不得原样写入新建 21 交付物），并在 §4.2.5 机检要求处注明「`触发关键词` 列不参与逐字机检；该列不得写入禁用词字面量（如 `推荐股票` 含 `荐股`），实现使用 `个股推荐`」；§4.10 `docs/usage/skill.md` 内容要求中 `material 未覆盖` 笔误 → `素材未覆盖`；头部状态、§6 责任链与判定规则版本标注 v1.2 → v1.3 | 构建 `build-docs-iter8` 发现、Leader 核实：矩阵 R1 行原触发关键词列含禁用词字面量 `荐股`，与 §2/§4.11「新建 21 交付物对 9 个收益承诺词零字面量（否定语境也不豁免）」冲突（C8 扫描 `skills/` 与 `docs/usage/`）；实现（SKILL.md / docs/usage/skill.md）已合规改写为 `个股推荐`，C2 的 `ROWS["| R1 |"]` 不检查该列，AC2/AC8 已通过；§4.10 的 `material 未覆盖` 为笔误 |
