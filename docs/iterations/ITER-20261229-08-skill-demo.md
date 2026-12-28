# ITER-20261229-08：Iteration 8 — Skill 封装 + 端到端 demo

- 日期：2026-12-29
- 状态：**验收通过（AC1–AC9 9/9 通过）**
- Leader：主会话（team-lead）
- 迭代类型：代码/文档/打包/端到端样例迭代（分支 `iter/ITER-20261229-08-skill-demo`，从 main `1b34f3c` 创建）
- 需求 ID 与 AC：`REQ-20261229-08-skill-demo` v1.3（1994 行 / 187,555 字节，sha256 `f8449af2789f66537a0d9610ac3e4d80997631ac2e0740d5349e972ad7598f73`；v1.0→v1.1 `open_positions` 更正为 list `[]`→v1.2 仓库根标记改为两文件→v1.3 矩阵 R1 触发词合规改写与 `素材未覆盖` 笔误；唯一 bash 检查块 1,522 行 sha256 `7b1019a5a2670046a58766476238b4f086cfa29f4929c2a021b681685562d862`，自 v1.1 起未变），冻结 AC1–AC9
- 计划依据：`docs/development-plan.md` v0.4 §1（三能力：进场分析 / 历史复盘 / ICT 教学）、§2（信息级别与「素材未覆盖」）、§5 Iteration 8、§6 最终产物清单（「你能做什么」第 1–3、5 项与 v0 DoD）
- 触发：用户 2026-12-29 指示按整个开发计划连续开发、做好测试，直到全部功能完成

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、分配、组织需求/实现/QA/审校、按冻结 AC 终验、迭代记录与汇报；不写本迭代实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter8` | 撰写并冻结 REQ/AC：Skill 结构（`SKILL.md` frontmatter/正文/3 场景触发条件/边界/输出契约/拒答与降级）、`references/`、`scripts/`、`scripts/install_skill.py` 安装目标与语义、`examples/synthetic-ledger.csv`、`Makefile` demo 目标、样例报告文件与契约、文档与测试、合规规则、单 bash 检查块；不实现 |
| Skill 工程师（构建） | `build-skill-iter8` | `skills/premise-trading/SKILL.md`、`skills/premise-trading/references/`、`skills/premise-trading/scripts/`（仅标准库/仓库现有 API 与 CLI，不联网、不读行情、不调用 LLM）；`scripts/install_skill.py`（可安装到指定 `--target`，默认不破坏用户已有目录/支持 dry-run 或等价安全语义，由 REQ 冻结）；结构自检（`skill-validator` 等价，如 `scripts/validate_skill.py`）；`tests/test_skill_packaging.py` |
| Demo 工程师（构建） | `build-demo-iter8` | `examples/synthetic-ledger.csv`（纯合成夹具，非真实交割单）；`Makefile` 的 `demo` 目标与 demo 运行器（`scripts/demo.py` 或 `src/premise_distill/demo.py`，由 REQ 冻结）；无原始语料（不依赖 `$XINSHEN_CORPUS_DIR`、`data/index.sqlite`）产出 3 份合成样例报告并含引用/拒答示例；`tests/test_demo.py` |
| 文档/样例（构建） | `build-docs-iter8` | `docs/usage/skill.md`、`docs/usage/demo.md`（用法、触发场景、边界、安装、demo 复现命令、限制、免责声明；具体 H2/关键词由 REQ 冻结）；确保文档与实现/样例一致 |
| 独立测试/QA | `qa-iter8` | 按冻结 AC 写测试计划、独立提取并执行检查块、保存原始日志、出测试报告；非构建角色 |
| 领域审校 | `domain-review-iter8` | 独立审校 Skill 三场景触发条件/边界/输出契约/拒答与降级、demo 三份报告的领域语义与引用语义、体系隔离（不混用 Keyshotvv / Trader 温温 / 通用 ICT）、不以模型记忆补写、不构成投资建议；不参与实现 |
| 引用/合规审校 | `compliance-review-iter8` | 独立复核引文回源与预算（`CitationValidator`）、demo 报告引用/拒答示例、无编造引用、无禁用词字面量、无本机路径/邮箱/凭据、无原始语料全文/真实交割单/隐私、仓库卫生与待提交集合扫描、安装脚本不写越界/不泄露；不参与实现 |

> 计数：≥7 个不同子 agent + 主会话 Leader；QA 与全部构建不同 agent；领域审校与引用/合规审校均独立于构建与 QA。

## 内容范围

**范围**（`docs/development-plan.md` v0.4 §5 Iteration 8）：

1. Skill 封装 `skills/premise-trading/`：
   - `SKILL.md`：符合 Agent Skills / Claude Code Skill 约定（YAML frontmatter 含 `name`/`description`，描述覆盖三个明确定义场景的触发条件）；正文写清三个场景（①历史进场分析 ②历史复盘 v0 记录层 ③ICT 教学问答）、每个场景的触发条件/输入要求/输出契约/何时拒答或降级/何时标 `unknown`/`素材未覆盖`、边界（不读行情、不下单、不预测方向、不承诺收益、不提供投资建议、不混体系、不使用模型记忆补写）、与仓库内 CLI/API 的对应关系；引用的 `references/` 与 `scripts/` 相对路径必须存在。
   - `skills/premise-trading/references/`：渐进披露参考文档（至少覆盖三工作流口径、输出契约/字段、引用与分层规则、拒答/分列与降级、限制与免责声明，具体文件与必需关键词由 REQ 冻结）。
   - `skills/premise-trading/scripts/`：无状态只读辅助脚本（如调用仓库 `premise_distill.review.entry_review` / `history_review` / `tutor` 的薄封装或定位仓库根并转发 CLI；仅标准库；不联网、不读行情、不调用 LLM；失败时清晰报错/降级）。
   - `scripts/install_skill.py`：将 `skills/premise-trading/` 安装/复制到目标 skills 目录（如 `--target ~/.claude/skills` 或 `<project>/.claude/skills`，语义由 REQ 冻结）；`--dry-run`/`--force`/目标冲突处理/不覆盖非本 skill 文件/不删除他人目录/不联网；安装后目录结构完整、可重复执行幂等；只写目标目录，不在未授权时写仓库外真实位置（测试用 tmp 目录）。
   - `skill-validator` 结构检查等价自检：由 REQ 冻结的可执行检查（脚本 + 测试/检查块），覆盖 frontmatter 必填与长度/格式、`name` 与目录名一致、description 含三场景触发词、正文必需章节/关键词、引用的 references/scripts 文件存在、无禁用词/本机路径/邮箱/凭据/原始语料全文、三场景触发矩阵、边界/拒答/降级规则存在。
2. 端到端 demo：
   - `examples/synthetic-ledger.csv`：纯合成交割单（虚构 ID/时间/价格，明确 synthetic；覆盖进场分析/历史复盘所需字段与部分缺失/待确认情况；不含真实个人信息/真实交割单）。
   - `Makefile`（或 `premise-distill demo`，由 REQ 冻结；至少含 `demo` 目标）：在**无原始语料**（不设置 `XINSHEN_CORPUS_DIR`、不依赖 `data/index.sqlite`/`data/cleaned/`）的干净克隆上，一条命令用合成数据产出 3 份样例报告（进场分析、历史复盘、ICT 教学），并包含引用示例与拒答示例（拒答/分列示例可来自教学问答的拒答种子或通用拒答；具体文件数量、路径、名称、输出目录与是否入库由 REQ 冻结；若产出目录在仓库内需 gitignore 或与已提交样例一致以便重复运行不脏工作区，由 REQ 冻结）。
   - 三份样例报告必须来自真实代码路径（不是手写伪造输出），确定性（二次运行逐字节一致）、无时间戳/随机数/本机路径；引用为既有公开知识资产短引（预算不变、不新增原始语料长引文）；教学报告须展示有引用分层回答与拒答（或分列）示例，含免责声明；`unknown`/`素材未覆盖` 规则与 Iter5–7 一致。
3. 文档 `docs/usage/skill.md`、`docs/usage/demo.md`（用法、三场景、安装、复现命令、输出说明、边界与限制、免责声明；≥40 行、精确 H2 与关键词清单由 REQ 冻结），并与实现/样例逐字节/逐字段一致。
4. 测试（纯合成/公开知识资产、无 `$XINSHEN_CORPUS_DIR` 可跑、hostile env 通过、0 skipped）：Skill 结构/触发/引用路径/边界、安装脚本（tmp 目标、幂等、冲突/错误/不越界）、`make demo` 端到端（无原始语料）与三份报告契约/引用/拒答示例/确定性、文档关键词、合规扫描；原有 489 tests 零回归。

**范围外**：全量评测与 `evals/results/v0.1.0.json`、完整 CI 门禁改造、README/许可证补全/CONTRIBUTING/SECURITY/THIRD_PARTY_NOTICES、GitHub Release/tag（Iteration 9）；真实行情/下单/LLM 改写；新增原始语料；不改原始语料；不改已有 `src/` 业务行为（除非 REQ 冻结的必要最小兼容改动；优先只新增 skill/demo/scripts/docs/tests/Makefile）。

## 关键约束（Leader 预先告知，写入 REQ 冻结）

- **仓库卫生**：tracked 路径不得含 `data/` 目录段、`token` 片段、`@`、`.sqlite/.db`、媒体后缀、`.raw.txt`、`transcripts*/discord/notion/corpus/cleaned/` 目录段、`XinShenTrades_课本`；文件名末段不得以 `trade(s)`/`ledger`/`交割单` 开头（除 `tests/fixtures/synthetic/` 前缀）。本迭代新增路径 `skills/premise-trading/`、`scripts/install_skill.py`、`scripts/validate_skill.py`、`scripts/demo.py`、`examples/synthetic-ledger.csv`、`Makefile`、`docs/usage/skill.md`、`docs/usage/demo.md` 等须不触发；若 demo 产出目录被跟踪，其文件名亦须合规（如 `examples/demo/`）；临时输出目录放 gitignored 路径（如需可扩 `.gitignore`，但先由 REQ 冻结）。
- **合规**：新建公开文件（SKILL.md、references、scripts、Makefile、demo 代码/输出、usage、tests、install/validate 脚本）不得出现 9 个收益承诺类禁用词（`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`）与 8 个行情方向词（`行情显示`、`走势显示`、`应该会`、`大概率会`、`预计会涨`、`预计会跌`、`预计上涨`、`预计下跌`）字面量（否定语境也不豁免；需要匹配时用字符串拼接）；提及 `Keyshotvv`/`温温` 的行同行或上下 1 行须含 `禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系`；不写本机绝对路径（挂载根字面量，统一 `$XINSHEN_CORPUS_DIR` 指代）；无个人邮箱/真实姓名/Cookie/Token/密码/凭据；无原始语料全文/完整文字稿/Discord/Notion/课本全文/真实交割单；demo 数据纯合成；必须有「仅供学习研究，不构成投资建议」类声明。
- **引用**：公开引用只来自既有知识资产短引（rubric/terminology/cases/teaching 的既有引用，总量预算 7,373/12,000 不变、不新增原始语料长引文），或（若 REQ 允许）经 `CitationValidator` 回源 valid 的 canonical 精确子串；不得编造引用；demo 报告引用须可回源且与既有样例口径一致（无 `$XINSHEN_CORPUS_DIR` 时结构/子集仍可判定，corpus=on 时强校验）。
- **检查块**：REQ §5.1 单 bash 块，可在仓库根直接执行、不联网、不写仓库（/tmp 除外；`make demo` 若写仓库需在临时副本或可恢复/幂等，由 REQ 冻结），AC 编号 + `AC<n> PASS/FAIL` + `ERR` 行；含 QA/审校证据检查（同前：最终结论段机检严格匹配通过、不含不通过、含 `驳回：0`，全文无「最终结论：不通过」与非零「驳回：N」，证据未落盘/未入待提交集合即 FAIL）；检查块需同时适配提交前（`git ls-files --cached --others --exclude-standard`）与提交后（`git ls-files`）；corpus=unset 仍可判定核心项。
- **AGENTS 规则**：所有子 agent 不做 Git 写操作；QA 与审校输出分别写 `docs/testing/` 与 `docs/reviews/`；子 agent 只在各自负责路径写文件。

## 输入证据

- `docs/development-plan.md` v0.4 §1、§2、§5 Iteration 8、§6
- Iteration 5–7 产物：`docs/usage/entry-review.md`、`docs/usage/history-review.md`、`docs/usage/teach.md`、`examples/reports/{entry-review-sample,history-review-sample,teach-sample}.md`、`src/premise_distill/review/`、`src/premise_distill/tutor/`、`templates/`、`knowledge/teaching/`、`knowledge/cases/`、`knowledge/rules/`、`knowledge/terminology.md`
- `evals/seed/synthetic_ledger.csv`、`evals/seed/teaching_qa.json`、`evals/seed/refusal_cases.json`、`tests/fixtures/synthetic/synthetic-ledger.csv`、`evals/run_all.py`
- `src/premise_distill/citations.py`（`CitationValidator`）、`src/premise_distill/retrieval/index.py`
- `tests/test_repo_hygiene.py`、`.github/workflows/ci.yml`、Iteration 7 的 `docs/requirements/REQ-20261229-07-tutor-v0.md`（格式与检查块范本）

## QA 测试报告摘要

- 独立测试/QA：`qa-iter8`（未参与实现）。
- 产物：
  - 测试计划：`docs/testing/ITER-20261229-08-skill-demo-test-plan.md`（86 行 / 18,588 字节，sha256 `6c0790ff2d83e73f3cf767453bc84b7be1d94684a432458cee506b16b2b94f55`，含 `AC1`）；
  - 测试报告：`docs/testing/ITER-20261229-08-skill-demo-test-report.md`（103 行 / 18,902 字节，sha256 `269206c183abc01f8b188bed4504b52cb9134539d97bddf76f27fc7df7831ba5`，含 `通过` 与 `AC1`…`AC9`）；
  - 原始日志：`docs/testing/ITER-20261229-08-skill-demo-raw/` 5 个日志：`C1-C9-first.log`（31 行，REQ v1.3 首跑：AC1–AC8 PASS、AC9 FAIL 为 QA 报告与两份审校报告未落盘的预期中间态，EXIT_CODE=1）、`EXTRA-first.log`（15 行，E1–E13 13/13 PASS）、`C1-C9-final.log`（25 行，AC1–AC9 全 PASS、`ALL CHECKS PASS`、EXIT 0）、`EXTRA-final.log`（15 行，E1–E13 13/13 PASS）、`C1-C9-final-after-review.log`（30 行 / 2,659 字节，sha256 `2acf0bead93aa405…`，mtime 07:42:45，两份审校终稿与 QA 报告定稿 hash 齐备后终态复跑 AC1–AC9 全 PASS、EXIT 0，首部记录 REQ/QA 计划/QA 报告/领域审校/合规审校行数 + sha256）。
- REQ §5.1 冻结脚本指纹：QA 独立从 REQ v1.3 提取唯一 bash 块到 `/tmp/iter8_req_qa.sh`（1,522 行，sha256 `7b1019a5a2670046a58766476238b4f086cfa29f4929c2a021b681685562d862`，`bash -n` 退出 0）；Leader 提取 `/tmp/iter8_req.sh`（同指纹）。
- 结论：**AC1–AC9 全部通过（9/9）**；终态整块复跑（`C1-C9-final-after-review.log`，REQ v1.3）：
  - AC1：`AC1 PASS 交付物 21 件齐备；skill 目录精确 7 文件；AST 仅标准库+premise_distill；6 个 CLI --help 正常；依赖未改；待提交集合 0 违规`（21 交付物；`skills/premise-trading/` 精确 7 文件、无 `__pycache__`；6 个新 Python 文件 AST 仅标准库 + `premise_distill`；`pyproject.toml`/`ci.yml`/`.gitignore` 未改、零新依赖；待提交集合路径/邮箱/凭据 0 违规）；
  - AC2：`AC2 PASS SKILL.md frontmatter/9 H2/67 关键词/矩阵 6 行/相对引用 6/6；references 3/3；validate_skill PASS checks=11`（`SKILL.md` 115 行；frontmatter 恰 2 行，`name: premise-trading`，`description` 与冻结 212 字符文本逐字节一致；9 个 H2 精确按序；67 关键词；3 个三级场景标题；矩阵表头 + S1..R3 6 行，R1 触发词为合规改写后的 `个股推荐、跟单、下一单、月收益`；3 份 references 50/48/85 行；`SKILL_VALIDATION PASS checks=11 failed=0`；`--json` 4 键 `valid=true/failed=0/passed=11`；6 个变异副本均退出 1 且命中期望 `[FAIL] <id>`）；
  - AC3：`AC3 PASS 3 场景转发与直接 CLI 逐字节一致；S3/R1/R2/R3 路由 4/4；错误转发 2/2；repo_root 降级 3/3`（entry/history/TQ-02 输出与直接 CLI 及入库 demo 逐字节一致 3/3；S3→`answer/teach_a_plus/covered`、R1→`refuse/stock_tip_or_return_promise`、R2→`separate_sources/cross_system/[xinshen_premise, generic_ict]`、R3→`refuse/out_of_scope`；`file_not_found`/`bad_period` 退出 2；显式无效 `--repo-root`、仓库外独立副本 → `repo_root_not_found` 退出 2，`PREMISE_TRADING_REPO` 成功；E5 另测 5/5）；
  - AC4：`AC4 PASS 安装/幂等/冲突/force/dry-run/json/越界/符号链接/home 展示 全部命中；仓库 0 改动`（全新 tmp `INSTALLED` + 7 文件树逐字节等于源；二次 `UNCHANGED` 且 mtime 不变；篡改后无 `--force` → `target_conflict` 退出 2 且不改动；`--force` 仅替换 `<target>/premise-trading/`、同级 `other-skill/` 字节不变；`--dry-run` 不写盘；`--json` 5 键；缺 `--target` → `missing_target`；文件/仓库内/符号链接（含 `--force`）→ `bad_target`；`HOME` 为 tmp 时输出 `~` 缩写不回显 home 绝对路径；仓库 0 改动）；
  - AC5：`AC5 PASS Makefile 4 目标；demo 无原始语料产出 5 文件且与入库逐字节一致；两跑一致；3 报告引用 + 拒答/分列示例齐备；0 repo 写入`（本机无 make，按 Makefile recipe + `sh -c` 等价执行；无 `XINSHEN_CORPUS_DIR` 与 hostile env 两跑 + 入库 `examples/demo/` 三方逐字节一致 5/5；`DEMO_OK ... files=5`；`demo.py --check` → `DEMO_CHECK PASS files=5`；`entry-review.md` 159 行 / 38 行引用计数、`history-review.md` 146 行 / 11 行 `XS-`、`teach-answer.md` 70 行 / 12 行 `XS-` / `partial` / `素材未覆盖`、`refusal-out-of-scope.md` 37 行、`separate-sources.md` 51 行；错误路径 `bad_out_dir`/`bad_argument`/`demo_failed`/`repo_root_not_found` 命中；运行前后仓库与 `data/` 不变）；
  - AC6：`AC6 PASS 合成 5 行 schema/缺止损/期间过滤；entry 38 findings 引用 100% 属于 rubric；history 引用 100% 属于 rubric；TQ-02 partial+素材未覆盖；无运行时时间戳/路径`（`examples/synthetic-ledger.csv` 11 列 5 行 `SYN-DEMO-0001..0005` 全部 2030 年、`SYN-DEMO-0004` 缺止损唯一；`parse_ledger`：`rows_total=5`、`rows_kept=5`、`duplicates_removed=0`、`open_positions=[]`、`fees=12.60`、净已实现盈亏 1817.4（`trades[*].pnl_usd` 合计与 `review_entry.summary.net_pnl_usd` 一致）；`review_entry` L0、`grade=无法判定`、`market_data_read=false`、38 findings（0 pass / 0 fail / 32 unknown / 6 na）、76 引用全部为 rubric 既有四字段成员；`review_history` 2030-02 期间 3/5 笔、`rule_comparison` 5 条 `unknown`、`did_wrong` 含 `SYN-DEMO-0004`、41 条引用为 rubric 成员；`tutor` TQ-02 `answer/teach_option_levels/partial`、`unsupported=true` + `素材未覆盖`；5 个 `examples/demo/*.md` 与直接 API 渲染逐字节一致；E9 `CitationValidator` 只读回源 83/83 去重引用 valid/ok（实例 117，100%））；
  - AC7：`AC7 PASS 全量 ≥539；原有 16 文件 ≥489；packaging ≥30；demo ≥20；hostile ≥50；0 skipped；关键字覆盖`（`C7 全量: passed=586 skipped=0 failed=0`；`原有 16 文件: passed=489`；`test_skill_packaging: passed=56`；`test_demo: passed=41`；`hostile env: passed=97`；E1 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` 复跑 586；E3 `evals/run_all.py --suite schema` 通过；无 `pytest.skip`；测试不读真实语料/索引）；
  - AC8：`AC8 PASS skill/demo 文档达标；公开合规扫描 116 文件 0 违规；体系隔离 0 违规；21 新交付物禁用词字面量 0`（`docs/usage/skill.md` 264 行 / 10 个精确 H2 / 42 关键词；`docs/usage/demo.md` 165 行 / 9 个精确 H2 / 41 关键词；公开合规扫描 116 文件 0 违规；21 新交付物 9+8 禁用词零字面量、无本机路径/邮箱/凭据/`XinShenTrades`；体系隔离 `Keyshotvv|温温` 行 11 行全部带标记词 0 违规；5 demo 产物与两份 usage 均含「仅供学习研究」「不构成投资建议」；demo 产物 0 处 `2026-`，仅 `tests/test_demo.py` 2 处否定断言）；
  - AC9：终态 `AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据与 21 交付物均在待提交集合`。
- 首跑与终态：首跑（QA 报告与两份审校报告未落盘，AC9 预期失败并如实落盘）→ 领域审校报告落盘（07:30:59，通过；驳回：0）→ 合规审校报告落盘（07:35:11，通过；驳回：0）→ QA 报告落盘（07:40:33）→ 终态 `C1-C9-final.log` 与报告定稿后 `C1-C9-final-after-review.log` 均 `ALL CHECKS PASS (AC1-AC9)`、EXIT 0；无阻塞缺陷、无返工轮次。
- 独立补充：`env -u XINSHEN_CORPUS_DIR` 与 hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）全量 pytest 均 586 passed、两个新测试文件 hostile 97 passed、0 skipped；`evals/run_all.py --suite schema` 通过；`CitationValidator` 只读回源 83/83 去重引用 valid（实例 117）；待提交并集 252 文件 0 问题；E13 QA 证据自检 0 违规。

## 独立审校结果

- **领域审校**（`domain-review-iter8`，未参与实现）：**通过**（103 行 / 31,862 字节，sha256 `911445d177c7e32dcecdf6faa2c9bd7cc455c2e909480b51759e2d68c74a6bc6`；**驳回：0**，阻塞项 0，无需复审）。独立复验：REQ v1.3 指纹；21 交付物均在待提交集合、`skills/premise-trading/` 恰 7 文件无 `__pycache__`/`.pyc`；`validate_skill.py` 11 PASS + `--json` 4 键 + 独立变异命中 `[FAIL]`；`demo.py --check` → `DEMO_CHECK PASS files=5`，两跑与入库逐字节一致，Makefile recipe `sh -c` 等价执行一致；pytest packaging 56 / demo 41 / 合计 97、hostile 97、全量 586 passed / 0 skipped；转发脚本三场景逐字节一致、S3/R1/R2/R3 路由 4/4、错误 `file_not_found`/`bad_period`/`repo_root_not_found` rc=2、`PREMISE_TRADING_REPO` 成功、6 个 `--help` rc=0；`install_skill` 全场景（INSTALLED/UNCHANGED/target_conflict/REPLACED 仅换本 skill/dry-run/--json/missing_target/bad_target 含符号链接/HOME `~` 不回显）；demo 语义：entry L0、无法判定、38 findings（0/0/32/6）、38 行 `| N 条 |`、76/76 引用为 rubric 既有四字段成员；history L0、期间 3/5、`did_wrong=SYN-DEMO-0004`、`rule_comparison` 5 `unknown`、11 行 `XS-`、41/41 rubric 成员；teach `answer/teach_option_levels/partial`、4 claims（C4 `unsupported=true` + `素材未覆盖`）、6/6 引用与 option-levels 卡逐字一致、12 行 `XS-`；refusal `refuse`/`out_of_scope`；separate `separate_sources`/`cross_system`、`generic_ict` `source_ids=[]`/`citations=[]`、无 Keyshotvv/温温；5 产物均含「仅供学习研究」「不构成投资建议」，无 `2026-`、无真实数据；盈亏镜像探针：grade 仍「无法判定」、38 findings 状态不变、history `did_right`/`did_wrong` 不变（不以盈亏倒推）；21 文件 9+8 禁用词字面量 0、体系隔离 0 违规、无本机路径/邮箱/凭据；降级实测 `skipped_unset`/`skipped_invalid_path`/`skipped_disabled`/`bad_citation`（rc=2）/`missing`/`bad_index`（rc=2）与 references 一致。非阻塞观察 N-1..N-5：N-1 `SKILL.md`/`workflows.md`「可选列」为摘要列举（实际还认 `pnl_usd`/`r_multiple` 等别名）；N-2 `output-contract.md` 顶层字段清单省 `disclaimer`/`info_level_notice`/`market_data_notice`；N-3 `boundary-refusal-degrade.md`「交割单缺字段」宜区分必需列报错与可选字段 `unknown`；N-4 `docs/usage/skill.md` `evidence_level="user_reported"` 为摘要（仅对应字段非空时 13 条）；N-5 `teach-answer.md` 引文文件名含「2026年」但不匹配 `2026-`、非运行时日期。报告：`docs/reviews/ITER-20261229-08-skill-demo-domain-review.md`。
- **引用/合规审校**（`compliance-review-iter8`，未参与实现）：**通过**（100 行 / 24,815 字节，sha256 `8b340cd69bf06ef9feef5e746c8beab91f549a2c59781661283a5ea07a51d11a`；**驳回：0**，阻塞项 0，无需复审）。独立复核：引用回源：`XINSHEN_CORPUS_DIR` 未导出（corpus=unset）按结构 + 成员判定；另以只读本地语料根临时构造真实 `CitationValidator`：**441/441 `valid/ok`**（教学卡 61/61、既有池 257/257 = rubric 148/3,655 + terminology 37/793 + cases 72/1,585、demo 报告 123/123 = entry 76 + history 41 + teach 6）；新增/改写/编造 0 条；预算 7,373/12,000，单条最长 68/120；demo 引用 100% 为既有精确四字段成员；`teach-answer` `partial` + `unsupported=true` + `素材未覆盖`、C4 无公式/阈值；`refusal` `refuse`/`out_of_scope`；`separate` `generic_ict` `source_ids=[]`/`citations=[]` 且无 Keyshotvv/温温 字面量；禁用词：21 新建交付物 9+8 零字面量、公开扫描 116 文件 0 违规（既有 9 承诺词按标记豁免、8 方向词零命中）、矩阵 R1 为「个股推荐、跟单、下一单、月收益」；体系隔离 11 行全部带标记词、0 违规；待提交集合扫描时 249 文件（含审校报告；1 个既有 xlsx 夹具跳过文本扫描）路径 0 违规、CI 同口径邮箱 0/凭据 0、本机路径 0、`xsec` 0、`data/` 未跟踪、`pyproject.toml` `dependencies = []`、`ci.yml`/`.gitignore` 未改、无 `.claude/skills/`；`install_skill` 独立 16 组场景全命中（missing_target/installed 7 文件/unchanged mtime 不变/conflict 不改动/force 仅替换本 skill/dry-run 不写盘/json 5 键/bad_target 含仓库内与符号链接/HOME `~` 不泄露/0 仓库写入）；`docs/usage/skill.md` 264 行/10 H2/42 关键词、`demo.md` 165 行/9 H2/41 关键词；5 demo 产物与 API 渲染逐字节一致、`demo.py --check` → `DEMO_CHECK PASS files=5`、recipe 两跑一致、均含「仅供学习研究」「不构成投资建议」；全量 pytest 586 passed / 0 skipped（原有 489 零回归、packaging 56、demo 41、hostile 97）；6 新 Python 文件 AST 仅标准库；冻结检查块独立执行 AC1–AC8 全 PASS，C9 仅因 QA 测试报告尚未落盘而 FAIL（证据时序，非交付缺陷）。非阻塞观察 O-1..O-6：O-1 Iter8 的 ITER 第 48 行含一处本机挂载路径前缀字面量（`docs/iterations/` 在 C8 范围外），建议改 `$XINSHEN_CORPUS_DIR` 占位——**由 Leader 改为占位表述后闭环**；O-2 Iter7 领域审校报告既存 5 行路径字面量（范围外）；O-3 usage 的 `/tmp/` 示例与 `test_demo.py` 否定断言的 `2026-` 属契约允许；O-4 本机无 make，C5 按冻结 recipe 等价执行；O-5 测试 586 高于预估 584（无回归）；O-6 `src/scripts/tests` 本地忽略的 `__pycache__`（`skills/` 为 0，非待提交集合）。报告：`docs/reviews/ITER-20261229-08-skill-demo-compliance-review.md`。
- 两位审校均不代签 QA 结论与 Leader 终验；QA 不代签审校结论。本迭代无阻塞缺陷、无返工轮次，两位审校均一次通过（驳回 0）。

## Leader 逐条验收

| AC | 结论 | 验收证据 |
|---|---|---|
| **AC1** 交付物 / 路径卫生 / 依赖 / CLI `--help` | 通过 | QA 终态 `AC1 PASS 交付物 21 件齐备；skill 目录精确 7 文件；AST 仅标准库+premise_distill；6 个 CLI --help 正常；依赖未改；待提交集合 0 违规`；21 交付物齐备（`skills/premise-trading/` 7 文件、`scripts/{install_skill,validate_skill,demo}.py`、`examples/synthetic-ledger.csv`、`examples/demo/` 5 件、`Makefile`、`docs/usage/{skill,demo}.md`、`tests/{test_skill_packaging,test_demo}.py`）；零新依赖；待提交集合并集 252 文件 0 问题（CI 同口径扫描） |
| **AC2** SKILL.md 契约 / references / 触发矩阵 / `validate_skill.py` | 通过 | QA 终态 `AC2 PASS SKILL.md frontmatter/9 H2/67 关键词/矩阵 6 行/相对引用 6/6；references 3/3；validate_skill PASS checks=11`；`SKILL.md` 115 行；`--json` 4 键 `valid=true/failed=0/passed=11`；6 个变异副本均命中期望 `[FAIL] <id>`；领域审校与合规审校独立复验一致 |
| **AC3** 转发脚本（薄封装、无网络、仅标准库、三场景、错误/降级） | 通过 | QA 终态 `AC3 PASS 3 场景转发与直接 CLI 逐字节一致；S3/R1/R2/R3 路由 4/4；错误转发 2/2；repo_root 降级 3/3`；E5 另测 5/5；领域审校独立复核 S3/R1/R2/R3 路由与错误码；合规审校 AST 仅标准库、无网络/LLM 标识 |
| **AC4** `scripts/install_skill.py` | 通过 | QA 终态 `AC4 PASS 安装/幂等/冲突/force/dry-run/json/越界/符号链接/home 展示 全部命中；仓库 0 改动`；合规审校独立 16 组场景全命中（HOME `~` 不泄露、0 仓库写入）；领域审校独立复验一致 |
| **AC5** `make demo` 无原始语料端到端 / 5 产物 / 引用与拒答 / 确定性 / 与入库一致 | 通过 | QA 终态 `AC5 PASS Makefile 4 目标；demo 无原始语料产出 5 文件且与入库逐字节一致；两跑一致；3 报告引用 + 拒答/分列示例齐备；0 repo 写入`（本机无 make，按冻结 recipe 等价执行；CI 走真实 make）；E7/E12 两跑与入库逐字节一致；领域审校与合规审校独立复验一致 |
| **AC6** 合成交割单与 demo 报告契约 | 通过 | QA 终态 `AC6 PASS 合成 5 行 schema/缺止损/期间过滤；entry 38 findings 引用 100% 属于 rubric；history 引用 100% 属于 rubric；TQ-02 partial+素材未覆盖；无运行时时间戳/路径`；`CitationValidator` 只读回源 83/83 去重引用 valid（实例 117）；合规审校独立回源 441/441 `valid/ok`；领域审校盈亏镜像探针不改变档位/状态（不以盈亏倒推） |
| **AC7** 测试与回归 | 通过 | QA 终态 `AC7 PASS 全量 ≥539；原有 16 文件 ≥489；packaging ≥30；demo ≥20；hostile ≥50；0 skipped；关键字覆盖`；全量 586 passed（原有 489 + packaging 56 + demo 41）、hostile 97 passed、0 skipped；Leader 复跑 586 passed；CI schema 通过 |
| **AC8** 文档 / 合规扫描 / 体系隔离 / 新交付物禁用词零字面量 | 通过 | QA 终态 `AC8 PASS skill/demo 文档达标；公开合规扫描 116 文件 0 违规；体系隔离 0 违规；21 新交付物禁用词字面量 0`；`docs/usage/skill.md` 264 行/10 H2/42 关键词、`demo.md` 165 行/9 H2/41 关键词；合规审校独立扫描 116 文件 0 违规、待提交 249 文件 0 违规、体系隔离 0 违规 |
| **AC9** QA 与审校证据 | 通过（终态） | QA 终态 `AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据与 21 交付物均在待提交集合`；领域审校 103 行通过/驳回 0；合规审校 100 行通过/驳回 0；`C1-C9-final-after-review.log` 07:42:45 终态复跑 ALL PASS（证据 hash 见日志首部）；Leader 复跑 `ALL CHECKS PASS (AC1-AC9)`、EXIT 0 |

## 失败 / 遗留

- 已关闭：① **REQ 勘误 3 轮**（构建角色发现，`req-author-iter8` 发布，检查块自 v1.1 起未变 sha256 `7b1019a5…`）：v1.0→v1.1 `parse_ledger().open_positions` 更正为 list `[]`（§4.8/AC6/C6）；v1.1→v1.2 仓库根判定标记改为同时存在 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py`（原 `src/premise_distill/__init__.py` 不存在，namespace package）；v1.2→v1.3 §4.2.5 矩阵 R1 触发词 `推荐股票` 含禁用词字面量 → 改为 `个股推荐、跟单、下一单、月收益`，§4.10 `material 未覆盖` → `素材未覆盖`。② `build-skill-iter8` 按 v1.2/v1.3 统一严格两文件仓库根标记：4 个脚本 `_is_repo_root`、`boundary-refusal-degrade.md` 降级描述、`tests/test_skill_packaging.py` 新增 2 测试（packaging 54→56、全量 584→586）；QA/审校/Leader 终态均按修订后状态复验通过。③ 合规审校 O-1（Iter8 ITER 第 48 行挂载路径前缀字面量）由 Leader 改为 `$XINSHEN_CORPUS_DIR` 占位表述后闭环。④ QA 首跑 AC9 预期失败（证据未落盘）在 QA 报告与两份审校报告落盘后终态通过。
- 非阻塞遗留/观察：① 领域审校 N-1..N-5（可选列/顶层字段清单为摘要、必需列与可选字段措辞、L1 上下文摘要、`2026年` 引文文件名非 `2026-`）；② 合规审校 O-2..O-6（Iter7 领域审校报告 5 行路径字面量属范围外；usage `/tmp/` 示例与 `test_demo.py` 否定断言 `2026-` 合法；本机无 make → C5 recipe 等价执行、真实 `make demo` 由 CI 覆盖；全量 586 高于预估 584；本地忽略的 `__pycache__` 不在待提交集合且 `skills/` 为 0）；③ QA 观察 3：REQ §4.8 把 `net_pnl_usd=1817.4` 列在 `parse_ledger` 期望中，实际既有 `parse_ledger()` 无顶层 `net_pnl_usd` 键，该值由 `trades[*].pnl_usd` 合计与 `review_entry.summary.net_pnl_usd` 核对一致（既有 API 口径，非交付缺陷）；④ 全量评测与 `evals/results/v0.1.0.json`、完整 CI 门禁改造、README/LICENSE 补全/CONTRIBUTING/SECURITY/THIRD_PARTY_NOTICES、tag/Release 不在本迭代范围（Iteration 9）；未打 tag/Release。

## 来源引用

- `docs/development-plan.md` v0.4 §1、§2、§5 Iteration 8、§6
- `CLAUDE.md` 项目约定（可溯源、体系隔离、不构成投资建议）
- `docs/requirements/REQ-20261229-08-skill-demo.md` v1.3（v1.0→v1.1→v1.2→v1.3）§1–§6、§5.1 C1–C9
- `docs/iterations/ITER-20261229-03-rules-v0.md`、`ITER-20261229-04-retrieval-citations.md`、`ITER-20261229-05-ledger-entry-review.md`、`ITER-20261229-06-history-review.md`、`ITER-20261229-07-tutor-v0.md`
- `knowledge/rules/a-plus-rubric.json`、`knowledge/terminology.md`、`knowledge/cases/CASE-{V01,V05,V07,V35}.md`、`knowledge/teaching/*.md`、`knowledge/source_manifest.json`
- `evals/seed/teaching_qa.json`、`evals/seed/refusal_cases.json`、`evals/seed/synthetic_ledger.csv`、`evals/run_all.py`
- `src/premise_distill/citations.py`（`CitationValidator`）、`src/premise_distill/review/{entry_review,history_review}.py`、`src/premise_distill/tutor/tutor.py`、`src/premise_distill/ledger/`
- QA/审校报告路径见上；语料只读根 `$XINSHEN_CORPUS_DIR`

## 产物路径

- `skills/premise-trading/SKILL.md`（115 行 / 10,290 字节，sha256 `b4ac5479…`）、`references/workflows.md`（85 行 / 7,225 字节，sha256 `b1aff54d…`）、`references/output-contract.md`（48 行 / 5,934 字节，sha256 `429f88ff…`）、`references/boundary-refusal-degrade.md`（50 行 / 4,580 字节，sha256 `4dfeced4…`）
- `skills/premise-trading/scripts/run_entry_review.py`（114 行 / 4,207 字节，sha256 `258f8074…`）、`run_history_review.py`（116 行 / 4,380 字节，sha256 `0c8c59a1…`）、`run_teach.py`（123 行 / 4,523 字节，sha256 `02a03502…`）
- `scripts/install_skill.py`（269 行 / 10,059 字节，sha256 `e0059d54…`）、`scripts/validate_skill.py`（772 行 / 30,254 字节，sha256 `9812ad18…`）、`scripts/demo.py`（350 行 / 11,463 字节，sha256 `009c5503…`）
- `examples/synthetic-ledger.csv`（6 行 / 839 字节，sha256 `1be8d769…`）；`examples/demo/entry-review.md`（159 行 / 17,860 字节，sha256 `f74a4f99…`）、`history-review.md`（146 行 / 13,877 字节，sha256 `522c1113…`）、`teach-answer.md`（70 行 / 4,276 字节，sha256 `d867f209…`）、`refusal-out-of-scope.md`（37 行 / 992 字节，sha256 `55cb6c7a…`）、`separate-sources.md`（51 行 / 2,252 字节，sha256 `ff9bb8fd…`）
- `Makefile`（16 行 / 533 字节，sha256 `05819315…`）；`docs/usage/skill.md`（264 行 / 31,706 字节，sha256 `6c893497…`）、`docs/usage/demo.md`（165 行 / 19,149 字节，sha256 `0e707d7d…`）
- `tests/test_skill_packaging.py`（1,217 行 / 48,563 字节，sha256 `00db2e60…`，56 tests）、`tests/test_demo.py`（764 行 / 29,090 字节，sha256 `245d67a6…`，41 tests）
- `docs/testing/ITER-20261229-08-skill-demo-test-plan.md`（86 行，sha256 `6c0790ff…`）、`docs/testing/ITER-20261229-08-skill-demo-test-report.md`（103 行 / 18,902 字节，sha256 `269206c1…`）、`docs/testing/ITER-20261229-08-skill-demo-raw/`（5 日志）
- `docs/reviews/ITER-20261229-08-skill-demo-domain-review.md`（103 行 / 31,862 字节，sha256 `911445d1…`）、`docs/reviews/ITER-20261229-08-skill-demo-compliance-review.md`（100 行 / 24,815 字节，sha256 `8b340cd6…`）
- `docs/requirements/REQ-20261229-08-skill-demo.md`（v1.3，1,994 行 / 187,555 字节，sha256 `f8449af2…`；bash 块 1,522 行 sha256 `7b1019a5…`）、`docs/iterations/ITER-20261229-08-skill-demo.md`

## 交付后复核（2026-12-29，Leader 提交后）

- 提交 `8928234`（`feat(skill): add premise-trading skill packaging and demo [ITER-20261229-08-skill-demo]`，33 文件 / +7,581 行；作者 `vincent-Lvys <42958499+vincent-Lvys@users.noreply.github.com>`）。
- 提交后在已提交工作区复跑 REQ §5.1：`EXIT=0`，`ALL CHECKS PASS (AC1-AC9)`，AC1–AC9 全 PASS（`AC1 PASS 交付物 21 件齐备；skill 目录精确 7 文件；AST 仅标准库+premise_distill；6 个 CLI --help 正常；依赖未改；待提交集合 0 违规`；`AC2 PASS SKILL.md frontmatter/9 H2/67 关键词/矩阵 6 行/相对引用 6/6；references 3/3；validate_skill PASS checks=11`；`AC3 PASS 3 场景转发与直接 CLI 逐字节一致；S3/R1/R2/R3 路由 4/4；错误转发 2/2；repo_root 降级 3/3`；`AC4 PASS 安装/幂等/冲突/force/dry-run/json/越界/符号链接/home 展示 全部命中；仓库 0 改动`；`AC5 PASS Makefile 4 目标；demo 无原始语料产出 5 文件且与入库逐字节一致；两跑一致；3 报告引用 + 拒答/分列示例齐备；0 repo 写入`；`AC6 PASS 合成 5 行 schema/缺止损/期间过滤；entry 38 findings 引用 100% 属于 rubric；history 引用 100% 属于 rubric；TQ-02 partial+素材未覆盖；无运行时时间戳/路径`；`AC7 PASS 全量 ≥539；原有 16 文件 ≥489；packaging ≥30；demo ≥20；hostile ≥50；0 skipped；关键字覆盖`；`AC8 PASS skill/demo 文档达标；公开合规扫描 116 文件 0 违规；体系隔离 0 违规；21 新交付物禁用词字面量 0`；`AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据与 21 交付物均在待提交集合`）。
- 无环境变量 `env -u XINSHEN_CORPUS_DIR PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=src python3 -m pytest -q -p no:cacheprovider`：`586 passed`（0 skipped）。
- CI 同口径 `git ls-files` 卫生/隐私扫描：`TRACKED 253 SCANNED 252 PROBLEMS 0`，exit 0。
- 结论：AC1–AC9 9/9 通过，可合并入 main。
