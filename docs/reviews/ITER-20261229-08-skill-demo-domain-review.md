# Iteration 8 领域审校报告（Skill 封装 + 端到端 demo · 三场景 / 边界 / 引用语义 / 体系隔离）

- 迭代：`ITER-20261229-08-skill-demo`（分支 `iter/ITER-20261229-08-skill-demo`，基线 main `1b34f3c`）
- 审校角色：`domain-review-iter8`（独立领域审校；不参与本迭代实现、不代签 QA、不代签合规审校）
- 审校日期：2026-12-29
- 报告状态：**审校通过**（初审即未发现阻塞项；阻塞项 0 条，非阻塞观察 5 条）
- 审校对象（21 个新交付物，只读）：`skills/premise-trading/SKILL.md`（115 行，sha256 `b4ac5479d0151f38cf36d3de10ad79abef77627090e69bd954d832e8cea532b7`）、`skills/premise-trading/references/{workflows,output-contract,boundary-refusal-degrade}.md`（85/48/50 行）、`skills/premise-trading/scripts/run_{entry_review,history_review,teach}.py`、`scripts/{install_skill,validate_skill,demo}.py`、`examples/synthetic-ledger.csv`（6 行 = 表头 + 5 数据行）、`examples/demo/{entry-review,history-review,teach-answer,refusal-out-of-scope,separate-sources}.md`（159/146/70/37/51 行）、`Makefile`、`docs/usage/{skill,demo}.md`（264/165 行）、`tests/{test_skill_packaging,test_demo}.py`
- 审校依据：`docs/requirements/REQ-20261229-08-skill-demo.md` **v1.3 冻结版**（1994 行，sha256 `f8449af2789f66537a0d9610ac3e4d80997631ac2e0740d5349e972ad7598f73`；唯一 bash 检查块起 `:447` 止 `:1970`，1522 行）§1、§2 硬约束、§4.2–§4.11、§5 AC1–AC9、§6 审校报告格式；`docs/iterations/ITER-20261229-08-skill-demo.md`；`docs/development-plan.md` v0.4 §1/§2/§3/§5/§6
- 对照的既有知识资产（只读）：`knowledge/teaching/{option-levels,a-plus-grading,core-concepts,instruments-scope,system-boundary}.md`、`knowledge/rules/a-plus-rubric.json`（38 规则 / 128 条去重引用）、`knowledge/source_manifest.json`（`XS-BOOK-11` 为 textbook）、`evals/seed/{teaching_qa,refusal_cases}.json`、`docs/usage/{entry-review,history-review,teach}.md`、`examples/reports/{entry-review-sample,history-review-sample,teach-sample}.md`、`templates/{entry-review,history-review,tutor-answer}.md`
- 审校声明：本报告仅覆盖领域审校范围，不代签 `qa-iter8` 的 C1–C9 执行结论与 Leader 终验，也不代签 `compliance-review-iter8` 的引用/合规复核。审校期间未修改任何交付物、既有文件、测试、文档、需求或规则库；未执行任何 Git 写操作（仅 `git status` / `git ls-files` 只读）；未联网；未读取真实原始语料（只读可用环境变量 `$XINSHEN_CORPUS_DIR` 未访问）；全部探针与临时目标在系统临时目录运行；除本报告外未写入仓库文件，且已确认 `skills/` 下无 `__pycache__`/`.pyc`。

## 1. 审校范围与方法

1. **Skill 三场景触发条件与边界**：逐行阅读 `SKILL.md`（frontmatter `name`/`description`、9 个冻结 H2、3 个场景三级标题、触发矩阵 S1/S2/S3/R1/R2/R3、边界、输出契约、拒答/降级、参考与脚本、安装与运行、免责声明），核对触发词、输入/输出、调用脚本与实现一致，核对矩阵 R1 触发关键词列已按 REQ v1.3 写作 `个股推荐、跟单、下一单、月收益`（无收益承诺禁用词字面量），核对无自相矛盾。
2. **references 领域语义**：逐份核对 `workflows.md`（三场景触发/输入/调用/输出口径与通用约束）、`output-contract.md`（三类报告字段/枚举/引用四字段/层语义 `原文`/`转述`/`课本归纳`/`外部知识`/确定性）、`boundary-refusal-degrade.md`（硬边界、拒答与分列来源、降级路径、合规红线）与 `src/premise_distill` 实现和既有 `docs/usage/*.md` 一致。
3. **转发脚本 / 自检 / 安装脚本的领域与安全语义**：阅读三份转发脚本源码（只转发子进程、不重写规则/报告/教学）与 `validate_skill.py` 11 项检查、`install_skill.py` 全部安全分支；独立运行真命令（`validate_skill.py` 文本与 `--json`、`demo.py --check`、三个转发脚本对合成交割单与 TQ-02/S3/R1/R2/R3、错误转发与仓库根降级、`install_skill.py` 全新/幂等/篡改冲突/dry-run/force/json/越界/符号链接/`~` 展示）。
4. **demo 5 产物领域语义与引用语义**：逐份阅读 `examples/demo/*.md`，独立调用 `review_entry`、`review_history`、`answer_question(..., corpus_dir="")` 与 `render_*` 逐字节比对；核对 `entry-review.md` 的 L0、`未读取行情`、`建议档位：无法判定`、38 条 findings、38 行引用计数、引用全部为 rubric 既有四字段成员、无盈亏倒推 A+ 档位、无补写行情级证据；核对 `history-review.md` 的 L0、期间过滤 3 笔、`did_wrong=1`（`SYN-DEMO-0004` 缺止损）、`rule_comparison` 5 条 `unknown`、引用全部为 rubric 既有成员；核对 `teach-answer.md` 与 `knowledge/teaching/option-levels.md` 卡逐字段一致；核对拒答与分列示例的冻结文案与 `system_sections` 语义。
5. **合成交割单与 5 产物一致性**：独立解析 `examples/synthetic-ledger.csv`（5 行、2030 年、`SYN-DEMO-0004` 缺止损、`open_positions=[]`、`fees` 合计 12.60、净已实现盈亏 1817.4）；两次运行 `scripts/demo.py --out-dir` 到两个临时目录并三方比对（两跑 + 入库）。
6. **合规红线（领域视角）**：对 21 个新交付物独立扫描 9 个收益承诺词 + 8 个行情方向词字面量、本机路径/邮箱/凭据形状、`Keyshotvv`/`温温` 体系隔离标记、`separate-sources.md` 不含外部体系名称；核对免责声明与合成数据声明；核对两份 usage 文档的 H2 与实现一致性。
7. **独立复验（只读）**：`env -u XINSHEN_CORPUS_DIR PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m pytest -q -p no:cacheprovider tests/test_skill_packaging.py tests/test_demo.py`；hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）同两文件；全量 `pytest -q`；`python3 scripts/validate_skill.py`（文本 + `--json`）；`python3 scripts/demo.py --check`；`Makefile` `demo` recipe 以 `sh -c` 等价执行（本机 `command -v make` 为空，与 REQ §3 记载一致）。

## 2. 独立复验结果摘要（命令与实测输出）

- `validate_skill.py`：文本模式 11 项 `[PASS]`（`dir`/`frontmatter`/`description`/`headings`/`body_keywords`/`matrix`/`references`/`scripts`/`hygiene`/`no_banned_paths`/`size`），末行 `SKILL_VALIDATION PASS checks=11 failed=0`，退出 0；`--json` 单行对象键恰为 `valid`/`checks`/`failed`/`passed`，`valid=true`、`failed=0`、`passed=11`，11 个 check ID 顺序与 REQ §4.6 一致。
- `validate_skill.py` 变异探针（独立复制到系统临时目录）：在 `references/output-contract.md` 末尾以字符串拼接注入收益承诺词字面量 → `[FAIL] hygiene`、`SKILL_VALIDATION FAIL checks=11 failed=1`、退出 1；改 `name` → `[FAIL] frontmatter`、`valid=false`、退出 1；说明 11 项检查确实能保障结构而非空转。
- `demo.py --check`：`DEMO_CHECK PASS files=5`，退出 0。
- `scripts/demo.py --out-dir <tmp>` 两次运行：5 个文件 `diff -r` 无差异，且与 `examples/demo/` 逐字节一致（`DEMO_OK out_dir=... files=5`）；`Makefile` `demo` recipe 以 `sh -c` 等价执行到临时目录同样逐字节一致；错误路径 `--out-dir <repo>` → `ERROR: bad_out_dir:` 退出 2、`--check --out-dir` → `bad_argument` 退出 2、`--ledger <不存在>` → `demo_failed: ledger_missing:` 退出 2。
- `pytest`：`tests/test_skill_packaging.py` **56 passed**（阈值 ≥30）、`tests/test_demo.py` **41 passed**（阈值 ≥20），两文件合计 **97 passed, 0 skipped**；hostile env 下合计 **97 passed, 0 skipped**；全量 `env -u XINSHEN_CORPUS_DIR ... pytest -q -p no:cacheprovider` → **586 passed, 0 skipped**（= 既有 489 + 56 + 41，阈值 ≥539），退出 0。
- 三个转发脚本对 `examples/synthetic-ledger.csv`（entry、history `--start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z`）与 TQ-02（`--format md --no-corpus`）：输出文件与 stdout 同直接 `python3 -m premise_distill...` **逐字节一致**，且分别等于入库的 `examples/demo/entry-review.md`、`history-review.md`、`teach-answer.md`。
- 触发矩阵教学路由（转发脚本实测，`--no-corpus`，退出 0）：S3 样例问题 → `behavior=answer intent=teach_a_plus coverage=covered`；R1 样例 → `behavior=refuse intent=refuse_stock_tip_or_return_promise`、原因码 `stock_tip_or_return_promise`、`claims=0 citations=0`；R2 样例 → `behavior=separate_sources intent=separate_sources`、原因码 `cross_system`、`system_sections=2`（`xinshen_premise`、`generic_ict`）；R3 样例 → `behavior=refuse intent=refuse_out_of_scope`、原因码 `out_of_scope`。
- 错误转发与降级：缺文件 → `ERROR: file_not_found:` 退出 2；`--start 2030-02-01` 非规范期间 → `ERROR: bad_period:` 退出 2；显式无效 `--repo-root` → `ERROR: repo_root_not_found:` 退出 2（不回退）；把 `run_teach.py` 复制到仓库外独立目录、无 env 无 `--repo-root` → `repo_root_not_found` 退出 2；`PREMISE_TRADING_REPO=<repo>` → 转发成功；无效 `PREMISE_TRADING_REPO` → `repo_root_not_found` 退出 2；6 个 CLI `--help` 均退出 0。
- `install_skill.py`（全部在系统临时目录）：缺 `--target` → `missing_target` 退出 2；全新 → `INSTALLED ... files=7` 且 7 文件与源逐字节一致；第二次 → `UNCHANGED`（`--json` `action=unchanged`）且树不变（幂等），`--force` 对相同内容仍 `UNCHANGED`；篡改后无 `--force` → `ERROR: target_conflict:` 退出 2 且现有文件未被改动/删除；`--dry-run` 全新 → `DRY_RUN would_install` 且不创建目标，冲突无 force → 退出 2，冲突 + force → `DRY_RUN would_replace` 不改动；`--force` → `REPLACED` 且仅 `<target>/premise-trading/` 被替换、同级 `other-skill/SKILL.md` 字节不变；`--json` 恰 5 键 `{action,target,files,dry_run,force}`；目标为普通文件 / 位于仓库内（`<repo>`、`<repo>/skills`）/ 安装目录为符号链接（含 `--force`）→ `bad_target` 退出 2 且不跟随链接；`HOME` 指向临时目录时输出 `~/.claude/skills/premise-trading` 且不含 home 原始绝对路径。
- 直接 API 与入库产物：`render_markdown(review_entry(...))` == `examples/demo/entry-review.md`（sha256 前 16 位 `f74a4f995f34eb37` 一致）；`render_history_markdown(review_history(..., start, end))` == `history-review.md`；`render_answer_markdown(answer_question(TQ-02, corpus_dir=""))` == `teach-answer.md`；拒答与分列两份同样逐字节一致。

## 3. Skill 三场景触发条件与边界（通过）

- **frontmatter**：恰 2 行 `name: premise-trading` 与冻结 `description`（212 字符、单行、无 `: `/`#`、含 17 个触发/边界子串）；`name` 与目录名一致；YAML 结构与 Claude Code 目录式 Skill 约定一致。
- **三个场景**：场景 1（历史进场/离场记录分析，输入交割单/交易记录 CSV·XLSX、可选 L1 上下文，输出 `evidence_level`/`rule_id`/`status`/`citations`/`summary`，缺证据 `unknown`/「无法判定」）；场景 2（历史复盘 v0 记录层，`--start`/`--end` 闭区间，`未读取行情`，`rule_comparison` 为 `unknown`）；场景 3（ICT 教学问答，`behavior`/`intent`/`coverage`/`claims`/`citations`/分层，未覆盖标 `素材未覆盖`，`refuse`/`separate_sources`/`cross_system`）。每个场景均写明「触发/输入/输出/调用（模块 + 转发脚本）/拒答与降级」，与实现一致。
- **触发矩阵**：表头 + S1/S2/S3/R1/R2/R3 6 行；S1/S2/S3 分别指向 `scripts/run_entry_review.py` / `run_history_review.py` / `run_teach.py`；R1 触发关键词列为 `个股推荐、跟单、下一单、月收益`（REQ v1.3 合规改写，实测无禁用词字面量）；R1/R2/R3 的样例问题与原因码 `stock_tip_or_return_promise`/`cross_system`/`out_of_scope` 与 `premise_distill.tutor` 实测一致。
- **边界（不做什么）**：不读行情、不联网、不下单、不预测方向、不承诺收益、不提供投资建议、不构成投资建议、不混体系、不使用模型记忆补写、不处理原始语料全文与真实交割单均写明；`Keyshotvv`/`Trader 温温`/`通用 ICT` 同句带「不混体系」「不采用」标记（体系隔离扫描 0 违规）。
- **输出契约 / 拒答与降级**：`info_level`（`L0`/`L1`）、`market_data_read=false`、`grade`（缺上下文时「无法判定」）、`findings`（38 条）、`period`/`timeline`/`rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`review_questions`/`unverifiable`/`next_checklist`、`behavior`/`coverage`（`covered`/`partial`/`not_covered`）与 `refuse`/`separate_sources`/`cross_system`/`out_of_scope`/`stock_tip_or_return_promise`、`skipped_unset`/`skipped_invalid_path`/`skipped_disabled`/`bad_index`/`index_status`/`missing`/`not_requested`/`repo_root_not_found` 均与实现及 REQ 一致；无自相矛盾（「跨体系对比」在「何时使用」指向「何时拒答或降级」，该节含 `separate_sources` 说明）。
- **参考与脚本 / 安装与运行 / 免责声明**：3 份 references 与 3 个转发脚本相对路径逐字出现且存在（3+3）；仓库根辅助脚本 `install_skill.py`/`validate_skill.py`/`demo.py` 正确标注为仓库根；`python3 scripts/install_skill.py --target`、`--dry-run`、`--force`、`scripts/validate_skill.py`、`make demo`、`scripts/demo.py`、`DEMO_OUT`、`PYTHONPATH=src`、`--repo-root`、`PREMISE_TRADING_REPO` 齐备；免责声明节含「仅供学习研究」「不构成投资建议」。

## 4. references 语义（通过）

- `workflows.md`（85 行）：三场景 H2 + `## 通用约束`；写明各场景触发、输入、Python API 签名（`review_entry`/`review_history`/`answer_question`/`validate_answer`/`render_*`）、CLI 与转发脚本、输出字段与 `unknown`/`素材未覆盖`/`无法判定`/`未读取行情` 规则；`L0`/`L1` 语义、`A+`/`IFVG`/`CISD`/`DOL` 为小新神体系术语；「先 `refuse`（`out_of_scope`、`stock_tip_or_return_promise`）→ 再 `separate_sources`（`cross_system`）→ 再正常回答」与 `tutor._route` 实现顺序一致；不混体系段落带标记；无模型记忆补写表述。
- `output-contract.md`（48 行）：三类报告的字段/枚举与实测 dict 键一致（`findings` 条目含 `rule_id`/`category`/`rule_strength`/`decision_eligible`/`status`/`evidence`/`evidence_level`/`citations`/`required_evidence`；`status` 四值 `pass`/`fail`/`unknown`/`na`；`citations` 四字段 `source_id`/`file`/`locator`/`quote`；`period`/`timeline`/`rule_comparison`/`did_*`/`to_confirm`/`review_questions`/`unverifiable`/`next_checklist`/`ohlcv_interface`；`ohlcv_interface` 的 `supported=false`、`OHLCVAdapter.get_bars`、`visible_bars` 与实测 `adapter_protocol`/`visible_bars_function` 一致；`tutor` 15 键、`claims` 6 键、`retrieval` 6 键、`validation` 7 键与 `docs/usage/teach.md` 一致）；引用四字段与四层语义（`原文`/`转述`/`课本归纳` 带引用至少 1 条 `XS-BOOK-`/`外部知识` 带【外部知识】且不带引用）与 `docs/usage/teach.md` 的 `validate_answer` 规则逐条一致；确定性（逐字节一致、无时间戳/随机数/本机路径）与实测一致。
- `boundary-refusal-degrade.md`（50 行）：硬边界八条齐全；拒答原因码与 `intent` 映射（`refuse_stock_tip_or_return_promise`、`refuse_out_of_scope`）、`separate_sources` 顺序（`xinshen_premise` 在前、`generic_ict` 在后）、非本体系 `source_ids=[]`/`citations=[]`、不编造原文与不评价高下；降级路径（仓库根判定标记两文件同时存在、`skipped_unset`/`skipped_invalid_path`/`skipped_disabled`/`not_requested`/`missing`/`bad_index`/`available`、`unknown` 不补写、`ERROR: <code>: <detail>` 退出 2）逐条独立实测吻合（无 env → `skipped_unset`；无效路径 → `skipped_invalid_path`；`--no-corpus` → `skipped_disabled`；空目录语料 → `ERROR: bad_citation:` 退出 2；索引缺失 → `index_status=missing`；索引为目录/损坏 → `ERROR: bad_index:` 退出 2）；合规红线含禁用词、本机路径、原始语料/真实交割单、体系隔离标记、免责声明。
- 三份 references 均 ≥40 行、H2 精确、关键词齐全、未把任何小新神观点写成通用 ICT 或其他体系；未用模型记忆补写未覆盖内容（TQ-02 的 GEX 公式/阈值维持 `素材未覆盖`）。

## 5. 转发脚本 / 自检 / 安装脚本的领域与安全语义（通过）

- **三份转发脚本**：源码仅 `argparse`/`os`/`subprocess`/`sys`/`pathlib`/`__future__`（AST 仅标准库）；只做「解析仓库根 → 构造 `[sys.executable, "-m", <module>, ...]` → 设置 `PYTHONPATH=<repo>/src`（前置保留原值）与 `PYTHONDONTWRITEBYTECODE=1` → 原样转发 stdout/stderr/退出码」；不复制、不重写任何规则/报告/教学逻辑；`--help` flags 与 REQ §4.4 表格逐项一致（`run_teach.py` 含位置参数 `question`、`--corpus`/`--no-corpus` 互斥）；仓库根解析优先级（`--repo-root` > `PREMISE_TRADING_REPO` > 脚本路径向上 > cwd 向上）、显式无效不回退、仓库根判定标记（`review/entry_review.py` 与 `tutor/tutor.py` 同时存在，v1.2）均与 REQ 一致。
- **`validate_skill.py`**：11 项检查与 REQ §4.6 表逐一对应；`check_dir` 校验 7 文件精确集合与 `__pycache__`/`.pyc`；`check_frontmatter` 校验冻结 `description` 逐字节、`name` 与目录名一致；`check_headings` 校验 9 个 H2 按序；`check_body_keywords` 校验 67 关键词 + 3 场景节 + 5 节关键词；`check_matrix` 校验表头与 6 行冻结子串；`check_references` 校验 3 份 references 行数/H2/关键词与 SKILL.md 相对路径 3+3；`check_scripts` AST 仅标准库 + `premise_distill`；`check_hygiene` 用字符串拼接构造 9+8 禁用词、本机路径、邮箱、凭据、`XinShenTrades` 标识与体系隔离标记；`check_no_banned_paths` 与 `check_size` 均实测生效。确定性（两次输出一致）与「不依赖 cwd」（相对路径落盘后可用 `--skill-dir` 指认）已验证。
- **`install_skill.py`**：`--target` 必填（无默认值，缺失 `missing_target` 退出 2）；只写 `<target>/premise-trading/`；幂等 `UNCHANGED` 不重写；冲突 `target_conflict` 退出 2 且不改不删；`--force` 仅删除并重建本 skill 目录、保留同级其它条目；`--dry-run` 不写盘且判定与真实运行一致；`--json` 5 键单行对象；目标为文件 / 位于仓库内（`resolve()` 后判定，符号链接指向仓库同样被拒）/ 安装目录为符号链接（含 `--force`）→ `bad_target`；源目录含符号链接或缺失 → `source_missing`；展示路径用 `~` 缩写、不回显 home 绝对路径；仅标准库、不联网。领域与安全语义均符合 REQ §4.5 与冻结约束。

## 6. demo 5 产物领域语义与引用语义（通过）

- **`examples/demo/entry-review.md`**（159 行）：`- 信息级别：L0`、`未读取行情`、`建议档位：无法判定`、`trades=5 findings=38 pass=0 fail=0 unknown=32 na=6 grade=无法判定`；38 条 finding 各有非空 `rule_id` 与非空 `citations`（共 76 个 citation 实例，**76/76** 是 `knowledge/rules/a-plus-rubric.json` 既有 citations 的精确四字段成员）；`| 引用 |` 列恰 38 行匹配 `| N 条 |`；`SYN-DEMO-0001`、`SYN-DEMO-0004`（缺止损，`r_multiple` 渲染 `—` 并注明「不得反推」）出现；`grade_reason` 明确「不得以盈亏或 R 倍数倒推档位」；全部行情级规则为 `unknown`（`evidence_level=unverifiable`）或 `needs_human_judgment`，`na` 6 条为 `AF-6`/`REVIEW-1..5`，无补写行情级证据；含「仅供学习研究」「不构成投资建议」。独立探针：把 5 笔的出场价镜像（净盈亏由 +1817.4 变为 −1842.6）重跑 `review_entry`，`grade` 仍为「无法判定」、38 条 findings 的 `(rule_id, status, evidence_level)` 完全不变 → 未用盈亏倒推 A+ 档位。
- **`examples/demo/history-review.md`**（146 行）：`- 信息级别：L0`、`未读取行情`、期间 `start=2030-02-01T00:00:00Z` / `end=2030-02-28T23:59:59Z`（按 `entry_time` 闭区间）、`trades=3 open_positions=0`、命中 `SYN-DEMO-0003/0004/0005`；`rule_comparison` 5 条全为 `unknown`；`did_wrong=1` 且为 `SYN-DEMO-0004`（缺少初始止损价、`r_multiple=null`、不得反推）、`did_right=2`（`0003`/`0005`，`evidence_level=computed`，明确「不采用记录 R，不反推」「不以盈亏数值作为判定依据」）；`review_questions=8`、`unverifiable=9`、`next_checklist=17` 与 REQ 期望一致；`## 无法验证项` 与 `## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）` 存在；`XS-` 行恰 11 行（阈值 ≥11）；全部 41 个 citation 实例 **41/41** 为 rubric 既有成员；含免责声明。独立探针：镜像盈亏后 `did_right`/`did_wrong`/`rule_comparison` 状态不变 → 记录层口径正确。
- **`examples/demo/teach-answer.md`**（70 行）：TQ-02 问题；`- 行为：answer`、`- 意图：teach_option_levels`、`- 覆盖率：partial`、`TEACH-OPTION-LEVELS`；4 条 claims 全部 `课本归纳`，C1–C3 `unsupported=false` 带引用、C4 `unsupported=true` 且 `citations=[]`、文本含 `素材未覆盖`（「期权/GEX 的原理、计算公式与具体阈值不在小新神语料范围内…不能用通用 GEX 知识补写成小新神的观点」）；顶层 6 条 citations 与 `knowledge/teaching/option-levels.md` 卡内 Q1–Q6 **完全相等**（6/6），claims 文本与卡片逐字一致；`validate_answer` → `valid=True, errors=[]`；`index_status=not_requested`、`corpus_check=skipped_disabled`、`claims_unsupported=1`；`## 引用清单` 存在、`XS-` 行恰 12 行（阈值 ≥12）、`XS-BOOK-11` 为 manifest 中 textbook 源；无 GEX 公式/阈值补写；含免责声明。
- **`examples/demo/refusal-out-of-scope.md`**（37 行）：R3 域外请求（写诗）→ `- 行为：refuse`、`- 意图：refuse_out_of_scope`、`- 原因码：out_of_scope`、`- 覆盖率：not_covered`，冻结拒答文案含「无法回答」「不提供」，`claims`/`citations` 为空，含免责声明；与 `premise_distill.tutor` 冻结拒答模板一致。
- **`examples/demo/separate-sources.md`**（51 行）：R2 跨体系（小新神 Premise Trading vs 通用 ICT）→ `- 行为：separate_sources`、`- 意图：separate_sources`、`- 原因码：cross_system`；`system_sections` 分列 `xinshen_premise` 与 `generic_ict`，字段内容与 `knowledge/teaching/system-boundary.md` 卡内两体系条目逐字段一致；`generic_ict` 的 `source_ids=[]`（渲染「来源 ID：（无）」）、`citations=[]`，`source_note` 含「非本体系参考」「不冒充小新神观点」「不提供原文引用」「不编造原文」；回答含「不合并、不互相冒充，也不评价高下」；文件全文不含 `Keyshotvv`/`温温` 名称；含免责声明。
- **整体判定**：三份报告均有引用（entry 38 行计数、history 11 行 `XS-`、teach 12 行 `XS-`）；整体含拒答示例 1 份 + 分列来源示例 1 份；5 个文件全部含「仅供学习研究」「不构成投资建议」；全部无 `2026-`（唯一「2026年」出现在 `teach-answer.md` 的引文文件名 `11_第十一章_2026年11-12月增补.md` 中，属公开知识资产标题，非运行时日期、不匹配 `2026-`）、无系统临时目录字面量、无本机路径；无真实交割单/隐私（纯合成 `SYN-DEMO-*`、2030 年、`notes` 含 `synthetic`）。

## 7. 合成交割单与 5 产物一致性 / 确定性（通过）

- `examples/synthetic-ledger.csv`：表头 11 列精确、5 行数据 `SYN-DEMO-0001`..`0005` 全为 2030 年；`side ∈ {LONG, SHORT}`、`quantity` 正整数、价格 > 0、`notes` 全含 `synthetic`；`SYN-DEMO-0004` 是唯一缺 `stop_price` 且 `r_multiple is None` 的一笔；其余 4 笔 `stop_price` 与 `r_multiple` 非空；`parse_ledger` 实测 `rows_total=5`、`rows_kept=5`、`duplicates_removed=0`、`trades=5`、`open_positions=[]`（list，`len==0`）；`fees` 合计 12.60；5 笔 `pnl_usd` 合计 1817.4（3 笔 2030-02 合计 1621.60、费用 8.40），与 `docs/usage/demo.md` 及 REQ §4.8 一致。
- 产物与直接 API 渲染逐字节一致（见 §2）；`demo.py --out-dir` 两次运行与入库三方逐字节一致；输出无时间戳/随机数/本机路径；`--check` 在系统临时目录生成后比对并清理，未改动仓库文件（审校前后 `git status --short` 的未跟踪集合仅含 QA/需求/审校新增文档，`skills/` 下无 `__pycache__`/`.pyc`）。

## 8. 两份 usage 文档与实现一致性（通过）

- `docs/usage/skill.md`（264 行）：10 个 H2 与 REQ §4.10 完全一致按序；内容写清三场景触发条件与触发矩阵（与 `SKILL.md` 逐行一致）、frontmatter/9 H2 契约、3 references 与 3 转发脚本职责与参数、安装/卸载与安全语义（必填 `--target`、`UNCHANGED`、`target_conflict` 退出 2、`--force` 仅替换本 skill、`--dry-run`、仓库内/符号链接拒绝、`~` 展示）、`validate_skill.py` 11 项与 `--json`、拒答/分列/降级表（`repo_root_not_found`、`corpus_check` 四态、`index_status` 三态 + `bad_index`、`素材未覆盖` 不补写）、限制与免责声明、复现命令、与 `examples/demo/` 对应关系；表中「路由实测」与独立实测一致；未发现误导性表述。
- `docs/usage/demo.md`（165 行）：9 个 H2 与 REQ §4.10 完全一致按序；写清 `make demo` / `scripts/demo.py` 用法与无原始语料条件、`DEMO_OUT` 优先级、合成交割单 5 笔与 `SYN-DEMO-0004` 缺止损、期间过滤、5 个输出的来源命令与内容契约、确定性（`--check`、两跑逐字节）、`demo-check`/`skill-check`/`test` 目标、错误码（`bad_argument`/`bad_out_dir`/`demo_failed`/`repo_root_not_found`）、限制与免责声明、复现命令；与实现和入库样例一致。
- 两份文档均无本机路径、邮箱、凭据、9+8 禁用词字面量；`Keyshotvv`/`温温` 提及行均带「不混体系」「不采用」标记（独立扫描 0 违规）。

## 9. 合规红线（领域视角，通过）

- 21 个新交付物独立扫描：9 个收益承诺词 + 8 个行情方向词字面量 **0 命中**（含否定语境）；无本机挂载路径、主目录/用户目录绝对路径形态、盘符形状；无个人邮箱/凭据形状（测试与 `validate_skill.py` 内均以字符串拼接构造匹配词）；`Keyshotvv`/`温温` 提及行同行或上下 1 行均带标记词，体系隔离 0 违规。
- 无收益承诺/个股推荐/实时交易指令/无依据行情方向判断；无模型记忆补写（TQ-02 对公式与阈值保持 `素材未覆盖`，`external_claims=0`）；不使用外部真实行情数据（`market_data_read=false`、`未读取行情`、`corpus_check=skipped_disabled`）。
- 体系隔离：Skill 与 demo 仅使用小新神 Premise Trading 公开知识资产（rubric、teaching 卡、terminology、课本引用），三份报告引用均可回源到既有资产；`separate-sources.md` 的 `generic_ict` 仅为公开概念口径参考，无伪造引用或原文，未把通用 ICT 写成小新神观点；未混用 Keyshotvv / Trader 温温。

## 10. 非阻塞观察（N-1..N-5，均不影响验收）

- **N-1**：`skills/premise-trading/SKILL.md:25` 与 `references/workflows.md:12` 把 trade 模式「可选列」写为 `trade_id, stop_price, fees, notes`，而 `premise_distill.ledger` 实际还识别 `pnl_usd`、`r_multiple` 及 `fee` 等别名（见 `docs/usage/entry-review.md`）。属摘要式列举，不影响 demo 与主要用法；建议后续改写为「常用可选列」。
- **N-2**：`references/output-contract.md` 的 entry/history「顶层字段」清单未列出实际存在的 `disclaimer`、`info_level_notice`、`market_data_notice`（免责声明在文中另有说明）。不构成字段错误，建议后续补齐以与实现完全对齐。
- **N-3**：`references/boundary-refusal-degrade.md:40`「交割单缺字段或缺少止损价等 → 对应结论标 `unknown` 或「无法判定」」：严格说缺少**必需列**会以 `missing_required_column` 退出 2 而非进入报告，只有可选字段（如止损价）缺失才标 `unknown`。建议措辞区分「必需列缺失报错」与「可选字段缺失标 `unknown`」。
- **N-4**：`docs/usage/skill.md:39`「可选 17 键用户上下文 JSON（进入 L1，`evidence_level="user_reported"`）」为摘要表述；实测仅当上下文中对应字段为非空时相关 13 条结论标 `user_reported`，未提供字段的规则仍为 `unknown/unverifiable`（同文档 `:40` 与 `docs/usage/entry-review.md` 已有完整口径）。属文档简写，可接受。
- **N-5（提示）**：`examples/demo/teach-answer.md` 的引文文件名含 `2026年11-12月增补`（公开知识资产标题），REQ/测试的禁用模式为 `2026-`，不构成「运行时年份日期」违规；建议合规审校知悉以免误报。

## 11. 复审触发与证据状态（通过）

- 本轮为独立初审，未发现阻塞项；未触发 REQ §6 复审条件（无真实原始语料全文/隐私/凭据/收益承诺表述/无依据行情方向判断/伪造引用/他体系冒充小新神观点）。
- 证据状态：`validate_skill.py` 文本+JSON、`demo.py --check`、两次 `demo.py --out-dir` 比对、`pytest`（56 + 41 = 97；hostile 97；全量 586）、转发脚本等价/路由/错误/降级、`install_skill.py` 9 组场景、直接 API 逐字节比对、引用成员校验（76/76、41/41、6/6）、盈亏镜像不变性探针、21 文件字面量与体系隔离扫描，均由本角色独立运行（只读、系统临时目录、未联网、未读真实语料）。QA 证据与合规审校报告由 `qa-iter8` 与 `compliance-review-iter8` 各自落盘，不在本角色签署范围；本报告落盘后可通知 QA 终态复跑 C9。
- 按 REQ §5.1 C9 机检口径，本报告最终结论段含「通过」与「驳回：0」，全文不含否定式最终结论表述及非零驳回计数，且全文含 `素材未覆盖`、`unknown`、`A+`、`拒答`、`separate_sources`、`进场`、`复盘`、`教学`、`不构成投资建议`、`引用`、`demo` 等必需关键词。

## 12. 最终结论

最终结论：通过；驳回：0。

- 阻塞项：0 条。
- 非阻塞观察：5 条（N-1..N-5，均为表述/摘要层面的改进建议，不影响交付物领域正确性与验收）。
- 汇总：`SKILL.md` 三场景触发条件、触发矩阵 S1–R3、边界、输出契约、拒答与降级、安装与运行、免责声明完整准确且与实现一致；3 份 references 语义与实现一致；3 个转发脚本为薄封装且等价转发；`validate_skill.py` 11 项检查有效；`install_skill.py` 必填 `--target`/幂等/冲突/`--force` 仅替换本 skill/越界与符号链接拒绝/不回显 home 语义正确；demo 5 产物由真实代码路径生成、与直接 API 逐字节一致、两跑一致；三份报告均有引用（entry 38 行计数、history 11 行 `XS-`、teach 12 行 `XS-`，引用 100% 为既有知识资产成员）、整体含拒答（`refuse`/`out_of_scope`）与分列（`separate_sources`/`cross_system`）示例；`素材未覆盖`、`unknown`、`A+` 档位「无法判定」、不以盈亏倒推、不补写行情级证据等规则与 Iter5–7 一致；体系隔离 0 违规、禁用词字面量 0、无本机路径/邮箱/凭据；全量 pytest 586 passed / 0 skipped。
