# ITER-20261228-00 领域审校报告（Iteration 0）

- 日期：2026-12-28
- 审校角色：`domain-review-iter0`（领域审校，独立审校；未参与本迭代任何实现）
- 迭代：`ITER-20261228-00-iteration0`
- 冻结依据：`docs/requirements/REQ-20261228-00-iteration0.md` v1.1（§4.1 角色与流程约束、§5 冻结 AC1–AC11、§6「验收方法」1 中的领域审校职责）
- 审校对象：`/mnt/e/XinShenTrades/premise-trading-distill` 下 Iteration 0 全部产物：提交 `f61a2e3…` 的 39 个追踪文件，以及当前工作区中尚未提交的 `docs/testing/` QA 产物（测试计划、测试报告、原始日志）
- 审校方式：只读审阅（逐文件阅读 + 关键词全文检索 + 归档与历史文件 sha256 复核）；未执行任何 git 写操作；除本报告 `docs/reviews/ITER-20261228-00-domain-review.md` 外未改动任何文件

## 结论

**通过**。

理由摘要：Iteration 0 产物（项目骨架 + 团队角色 + 评测骨架 + QA 留痕）在本次领域审校的 5 项核对中均守住小新神trades / Premise Trading（NQ/ES 日内 ICT）体系边界：

1. **体系边界**：未混入 Keyshotvv（ICT+PA 流动性，日经/黄金/BTC/商品、四形态等）或 Trader 温温（订单流/AMT/Profile/CVD/VWAP 等）体系，也未把通用 ICT 观点冒充小新神观点；所有对其他体系的提及都用于「明确区分 / 禁止混用」。
2. **措辞与能力表述**：未出现投资建议、收益承诺或「稳赚」「保证胜率」类表述（相关词仅出现在禁令文本中）；README 明确三个能力「尚未实现、现在不可用」，未把清洗 / 复盘 / 教学写成已实现或可用。
3. **角色与团队模板**：10 个角色定义与最小团队配置模板完整体现 Leader 不写实现 / 不写 AC / 不代签、QA 独立于构建、独立审校（领域审校 + 引用/合规审校）、最小团队 ≥5 个不同 agent，且未发现逻辑矛盾。
4. **A+ / 规则判定边界**：文档明确当前只是骨架、不造加权总分、未回源核实的内容不进判定、主观项需人工判断。
5. **引用与溯源**：符合「文件 §章节 / 时间码」约定与「素材未覆盖」写法；抽查 `docs/development-plan.md` §3 引用的《课本》§5.5 / §5.6 / §10.2 与只读《课本》原文一致，未发现编造引用；历史归档与历史留痕文件 sha256 与冻结基线一致。

**范围声明**：本「通过」仅覆盖领域审校职责（小新神体系边界、投资建议 / 收益承诺措辞、未实现能力表述、角色 / 模板规则、A+ 与引用边界）。本报告**不代签** `compliance-review-iter0`（引用/合规审校）的结论、`qa-iter0`（独立测试/QA）的测试结论，也不代签 Leader `team-lead` 的逐条验收结论。本迭代整体验收仍以引用/合规审校报告、QA 复测与 Leader 逐条签字为准。

## 核对项与结论一览

| # | 核对项（对应 REQ §6 领域审校职责） | 结论 | 证据所在 |
|---|---|---|---|
| 1 | 是否守住小新神体系边界、是否混入 Keyshotvv / 温温 / 通用 ICT | 通过 | 见本文 §1 |
| 2 | 是否出现投资建议 / 收益承诺 / 稳赚类表述；是否把未实现能力写成已实现 | 通过 | 见本文 §2 |
| 3 | 角色定义与最小团队配置模板规则及一致性 | 通过 | 见本文 §3 |
| 4 | A+ / 规则判定边界是否明确（骨架、不造加权公式、未回源核实不进判定） | 通过 | 见本文 §4 |
| 5 | 引用与溯源约定（章节 / 时间码、素材未覆盖、不编造引用） | 通过 | 见本文 §5 |

---

## 1. 小新神体系边界（Keyshotvv / Trader 温温 / 通用 ICT）— 结论：通过

**项目定位与反混用规则**

- `README.md:3`：项目定位为「小新神trades / ICT 小新神 / Premise Trading（NQ/ES 日内 ICT）」；`CLAUDE.md:11` 同口径；`pyproject.toml:8` 描述「Premise Trading（小新神体系）……v0 搭建中，不构成投资建议」。
- `CLAUDE.md:25`（§1.5 三套体系不混用）：逐一点名「小新神trades（Premise Trading / ICT，NQ/ES 日内）、Keyshotvv（ICT+PA 流动性，日经/黄金/BTC/商品）、Trader 温温（订单流/AMT/Profile/CVD）是独立体系；不得混用术语、合并成一句或互相冒充。需要对比时分别列原文。」
- `CLAUDE.md:22`（§1.2）：不得补写、不得脑补、不得用通用 ICT 知识冒充小新神观点。
- `CLAUDE.md:84`（§3.1 角色表「领域审校」）：逐条核对是否混入 Keyshotvv/温温或其他外部 ICT 口径。
- `CLAUDE.md:121`（§3.3）：Leader 必须做对抗性检查，尤其防止把通用 ICT/模型记忆当小新神规则。

**角色定义中的体系隔离约束**

- `.claude/agents/knowledge-engineer.md:19`：「`knowledge/rules/` 只收小新神语料；Keyshotvv、Trader 温温、通用 ICT、参考项目与外部实现放在 `docs/references/`，不得进入规则库或判定。」
- `.claude/agents/knowledge-engineer.md:33`：不把模型记忆或通用 ICT 知识冒充小新神观点；语料未覆盖处只能写「素材未覆盖」。
- `.claude/agents/domain-reviewer.md:3` 与 `:14`：明确把「是否混入 Keyshotvv（ICT+PA 流动性）、Trader 温温（订单流/AMT/Profile/CVD）或通用 ICT / 外部参考项目口径」列为领域审校职责。
- `.claude/agents/leader.md:18`：对抗性检查防「把通用 ICT / 模型记忆当成小新神规则」。

**计划与流程文档中的区隔**

- `docs/development-plan.md:77`（§3 第 5 条）：`knowledge/rules/` 只收小新神语料；参考项目、通用 ICT、`smart-money-concepts` 等外部实现放在 `docs/references/`，不得进入规则库或判定。
- `docs/development-plan.md:141`（§4.1）：外部参考不属于小新神语料，不进入清洗/索引/规则库；只做调研记录与许可说明。
- `docs/development-plan.md:190`（Iteration 7）：对超纲/混体系（Keyshotvv/温温/荐股）问题 100% 拒答或分列原文；不得以模型记忆补写小新神观点。
- `docs/development-plan.md:232`（v0 不做什么）：不把 Keyshotvv / Trader 温温 / 通用 ICT 口径混入小新神规则。

**全文检索复核（只读）**

- 对 `README.md`、`CLAUDE.md`、`docs/development-plan.md`、`.claude/agents/*.md`、`docs/requirements/README.md`、`docs/testing/README.md`、`evals/`、`tests/` 检索词集 `Keyshotvv|温温|订单流|CVD|VWAP|Profile|AMT|GEX|Gamma|Max Pain|期权|日经|黄金|BTC|独角兽|AMD|CRT|sweep|订单块|四形态`，命中仅为：
  - 上述「禁止混用 / 区分」语句（`CLAUDE.md:25,84,121`；`.claude/agents/knowledge-engineer.md:19`；`.claude/agents/domain-reviewer.md:3,14`；`docs/development-plan.md:190,232`；`docs/requirements/REQ-20261228-00-iteration0.md:565`）；
  - 两处非体系语义的误命中：路径名「/mnt/e/期权内容/」（`.claude/agents/README.md:42`、`CLAUDE.md:122`）与「黄金集」（`CLAUDE.md:80,158`、`docs/development-plan.md:223`、`.claude/agents/retrieval-eval-engineer.md:3,16,32`，指评测黄金集而非黄金品种）。
- `README.md`、`evals/schema/*.json`、`tests/fixtures/synthetic/*`、`tests/*.py` 中上述检索词 0 命中。

**评测骨架与合成样例**

- `evals/schema/eval_case.schema.json:15-28`：`kind` 枚举为 `citation / citation_negative / retrieval / refusal / rule / ledger / review / teaching`，仅对应本项目三项能力与规则/交割单/复盘/教学场景，无其他体系类别。
- `evals/schema/eval_suite.schema.json:22-26`：套件仅引用 `eval_case.schema.json`；`evals/run_all.py:1-6,88-111` 仅做 schema 自检，无领域内容。
- `tests/fixtures/synthetic/synthetic-ledger.csv:1-5`：品种为 `NQZ30` / `ESZ30`（合成到期代码与 2030 年日期），与小新神 NQ/ES 日内品种一致；`note` 列写明 `synthetic placeholder row`；无 Keyshotvv 品种（日经/黄金/BTC/商品）、无温温口径、无真实个人数据或语料原文。

**外部工作区角色复用的边界**

- `.claude/agents/README.md:42` 与 `CLAUDE.md:122` 允许在只读研究/审校时复用 `/mnt/e/期权内容/.claude/agents/` 下的知识库角色（如 `xinshen-analyst`、`transcript-researcher`），但明确「不替代本项目正式角色」。本项目 10 个正式角色文件均只服务小新神体系，未引入其他体系角色。该表述本身不构成混用；实际复用时的限定见「遗留 / 建议」第 6 条。

## 2. 投资建议、收益承诺与「未实现能力」表述 — 结论：通过

**免责声明与禁止性规则**

- `README.md:5`：「本项目仅用于学习与研究，**不构成投资建议**；不提供自动下单、不预测行情价格、不承诺任何交易结果。」
- `README.md:65`：免责声明「本项目所有内容与输出仅供学习研究，**不构成投资建议**；交易有风险，任何决策与后果由使用者自行承担。」
- `CLAUDE.md:28`（§1.8）：不得出现「稳赚」「保证胜率」类表述；不接券商下单 API、不自动下单、不预测盘中价格；不给具体买卖指令，只做规则对照、复盘与教学。
- `CLAUDE.md:177`（§6.3）：ICT 教学「不提供投资建议，不承诺收益」。
- `docs/development-plan.md:28`：「**不是**模型微调，**不是**自动交易，**不是**预测行情或投资建议。」；`:228`（v0 不做什么）同样声明。

**角色硬边界覆盖（逐文件）**

- `.claude/agents/app-backend-engineer.md:31`（不接券商下单 API、不自动下单、不预测价格、不提供投资建议；不出现「稳赚」「保证胜率」类表述）；`.claude/agents/frontend-report-engineer.md:29-30`（不展示未实现能力或假数据；无行情数据时不得假装看到盘面；不提供投资建议）；`.claude/agents/leader.md:34`、`qa-engineer.md:33`、`requirements-product.md:32`、`knowledge-engineer.md:35`、`retrieval-eval-engineer.md:35`、`release-ops.md:32`、`domain-reviewer.md:17,31`、`compliance-reviewer.md:16,31` 均写明不提供投资建议（其中引用/合规审校另行核对禁用词与声明，见 `compliance-reviewer.md:16`）。

**关键词扫描**

- 「稳赚 / 保证胜率」全仓库只出现在禁令语境：`CLAUDE.md:28`、`.claude/agents/app-backend-engineer.md:31`、`.claude/agents/frontend-report-engineer.md:30`、`.claude/agents/domain-reviewer.md:17`、`.claude/agents/compliance-reviewer.md:16`、`docs/development-plan.md:188`、`docs/requirements/REQ-20261228-00-iteration0.md:73,84,565`。未发现荐股、喊单、具体买卖指令、收益承诺或目标价类文本。

**未实现能力未被写成已实现 / 可用**

- `README.md:9`：「当前阶段：**Iteration 0 — 项目骨架 + 团队 + 评测骨架**（骨架搭建中，尚未发布可用功能）」。
- `README.md:10-11`：「版本：`v0` 尚在搭建；当前仓库只有项目骨架、团队角色定义、需求/测试目录模板、评测骨架与合成样例占位」「v0 规划的三个能力（**尚未实现，将在后续迭代交付，现在不可用**）」。
- `README.md:32`：「Iteration 0 尚无 `src/` 包」；`README.md:42` 对 `evals/run_all.py` 的描述与实际一致（仅 schema 自检）。
- `pyproject.toml:8`：「……骨架（v0 搭建中，不构成投资建议）」。
- `CLAUDE.md:7`：「当前状态：**计划已确认，Iteration 0 进行中**」。
- `docs/development-plan.md:178`（Iteration 0 行）与 `:179-181,188-191,197`（三个能力对应的 Iteration 5–8 与发布 Iteration 9 仍为后续步骤）。
- 现有追踪文件（`git ls-files`，39 个）中无 `src/`、`knowledge/`、`scripts/`、`skills/` 交付物；`evals/run_all.py:1-6` 自述「Iteration 0 ships the schema self-check only」。
- 说明：`CLAUDE.md:184` §7 将「Iteration 0：初始化 Git 仓库、项目骨架……」勾为 `[x]`，系冻结 AC8③ 的明确要求（`docs/requirements/REQ-20261228-00-iteration0.md:114`），该条目仅指本迭代骨架交付物，未声称三能力 / 清洗 / 复盘 / 教学已实现；`docs/development-plan.md:30`「v0 必须全部可用」是对 v0 整体目标的规划表述（对应 Iteration 5–9），不是现状声明。

## 3. 角色定义与最小团队配置模板 — 结论：通过

**10 个角色定义文件齐备（H1 角色名）**

- `.claude/agents/leader.md:8`（Leader（统筹））、`.claude/agents/requirements-product.md:8`（需求/产品工程师）、`.claude/agents/knowledge-engineer.md:8`（知识工程师（构建/开发））、`.claude/agents/retrieval-eval-engineer.md:8`（检索/评测工程师（构建/开发））、`.claude/agents/app-backend-engineer.md:8`（应用/后端工程师（构建/开发））、`.claude/agents/frontend-report-engineer.md:8`（前端/报告工程师（构建/开发，需要时））、`.claude/agents/qa-engineer.md:8`（测试/QA 工程师（独立测试））、`.claude/agents/domain-reviewer.md:8`（领域审校（小新神体系审校，独立））、`.claude/agents/compliance-reviewer.md:8`（引用/合规审校（独立））、`.claude/agents/release-ops.md:8`（发布/运维工程师）。
- 每个文件均含「职责」「典型产出」「硬边界」三节（例如 `leader.md:12,21,27`；`qa-engineer.md:12,20,26`；`domain-reviewer.md:12,20,25`；`compliance-reviewer.md:12,20,25`；其余 6 个文件同构，已逐文件核对）。

**Leader 不写实现 / 不写 AC / 不代签**

- `.claude/agents/leader.md:29`（不写本迭代产品实现：不写 `src/`、`knowledge/`、`evals/`、`tests/`、脚本等；不代替构建角色提交代码）；`:30`（不撰写或修改验收标准；AC 只能由 Leader 之外的需求/产品角色或非实现者 agent 撰写并冻结）；`:31`（不代签 QA 测试结论、领域审校结论或引用/合规审校结论）；`:32`（不得以「汇总」为由自写 AC、自签验收、跳过独立测试或独立审校；不得口头放宽阈值）。
- `.claude/agents/requirements-product.md:28-29`（不实现本迭代代码/知识资产/脚本/评测/测试；不签最终验收；不替 QA 或独立审校出结论）；`:33`（不代替 Leader 做迭代终验签字）。
- `CLAUDE.md:77-78`（§3.1 Leader 与需求/产品硬边界）一致。

**QA 独立于构建**

- `.claude/agents/qa-engineer.md:28`（不得由本迭代任何构建角色兼任）；`:29`（不得修改 `src/` 或知识资产，只写 `docs/testing/` 下计划/报告/原始日志）；`:31-32`（不得用开发自测冒充当独立测试；不伪造输出或 CI 结果；不签 Leader 终验、不代签独立审校结论）。
- `.claude/agents/README.md:29`（测试/QA 为独立子 agent，不得由构建角色兼任）、`:33`（测试/QA 与构建角色不得为同一 agent）；`docs/testing/README.md:7-10`（独立、不改产品、不改 AC、开发自测只作 smoke）。
- `CLAUDE.md:83`（§3.1 测试/QA 硬边界）一致。

**独立审校（领域审校 + 引用/合规审校）**

- `.claude/agents/domain-reviewer.md:27-31` 与 `.claude/agents/compliance-reviewer.md:27-31`：均「不参与本迭代实现」，只写 `docs/reviews/` 报告；互不代替（`domain-reviewer.md:29`、`compliance-reviewer.md:29`）；不代签 QA 测试结论、不签 Leader 终验（各自 `:30`）；结论必须有证据。
- `.claude/agents/README.md:30`（独立审校行：领域审校 + 引用/合规审校，1 名分两次留痕或分设 2 名，均不参与实现）、`:33`（「`领域审校` 与 `引用/合规审校` 两项检查都必须做……分别留痕」）。
- `CLAUDE.md:84-85`（§3.1 两审校角色行）、`:97`（§3.2 第 6 步独立审校）、`docs/development-plan.md:93,164`（S3 双签与门禁判定人说明）一致。

**最小团队配置 ≥5 个不同 agent**

- `.claude/agents/README.md:22`：「代码/知识/发布迭代须**至少 5 个不同 agent**（= 主会话 Leader + 至少 4 个不同子 agent）」并给出计数口径。
- `.claude/agents/README.md:24-31`：「最小团队配置（代码迭代模板）」表格共 6 个数据行（Leader、需求/产品、构建、测试/QA、独立审校、发布/运维），覆盖全部要求角色；`:33` 列明「禁止兼任 / Leader 不写实现 / 不代签 / 领域审校与引用/合规审校两项检查都必须做」；`:35` 给出无代码迭代下限（≥3 个不同 agent）。
- `CLAUDE.md:112-114`（§3.3 计数口径与最小团队配置）、`docs/development-plan.md:275-277`（§8 同规则）与本模板一致，未发现矛盾。

**Iteration 0 实际分工与独立性留痕（与本模板一致）**

- `docs/iterations/ITER-20261228-00-iteration0.md:13-24`：列出 Leader（team-lead）、需求/产品 `req-author-iter0`、构建 `build-core-iter0` / `build-roles-iter0` / `build-eval-iter0`、独立测试/QA `qa-iter0`、领域审校 `domain-review-iter0`、引用/合规审校 `compliance-review-iter0`，共 7 个不同 agent；QA 与构建不同 agent。
- `docs/testing/ITER-20261228-00-iteration0-test-plan.md:5,48-50` 与 `docs/testing/ITER-20261228-00-iteration0-test-report.md:5,145-148`：QA 独立性声明（未参与实现、只写 `docs/testing/`、不执行 git 写操作、不代签 Leader 或审校结论）。
- `docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log:370-371`：`SUB_AGENTS` 7 个（含 `qa-iter0`、`domain-review-iter0`、`compliance-review-iter0`），`BUILDS` 仅 `build-*`（QA 不在构建列表）。

**非阻断观察（不构成逻辑矛盾）**

- 投资建议措辞核对在 `domain-reviewer.md:17`（领域侧：投资建议、收益承诺）与 `compliance-reviewer.md:16`（投资建议与措辞：禁用词与声明）均有表述，`domain-reviewer.md:29` 括注又将「投资建议措辞的合规扫描」归引用/合规审校；`CLAUDE.md:84-85`、`docs/requirements/REQ-20261228-00-iteration0.md:84,565` 分别向两角色赋予相关职责，属双覆盖而非互相矛盾。建议见「遗留 / 建议」第 3 条。

## 4. A+ / 规则判定边界 — 结论：通过

**当前只是骨架、尚无规则实现或规则库**

- `README.md:9-11`（骨架搭建中；三个能力尚未实现、现在不可用）；`CLAUDE.md:7`（Iteration 0 进行中）；`docs/development-plan.md:178`（Iteration 0 交付物仅骨架/角色/模板/评测骨架/合成样例）。
- 当前追踪文件（39 个）无 `knowledge/`、`src/` 目录与任何规则 JSON/知识卡；`evals/run_all.py:88-111` 只做 schema 自检。

**不造加权公式（A+ 分级来自语料原文而非自创公式）**

- `docs/development-plan.md:66-69`：引《课本》§5.5 的 7 条 A+ 特征与「分级不是固定公式，而是对条件数量的主观评估；关键是只做自己最有把握的那一档」；随后 `:69` 明确「因此系统**不造加权总分**；只输出：条件核对表（每条含 `rule_id` / 原文短引 / 来源 / `rule_strength: 硬性|建议|主观` / `required_evidence`）+ 低质量项 + 证据缺口 + 建议档位 + 「需人工判断」项」。
- `docs/development-plan.md:76`（主观项标 `subjective`，只提示「需人工判断」，不自动打分）；`:182`（Iteration 3 验收：`unverified` 条目不用于判定）。
- `.claude/agents/app-backend-engineer.md:16`（规则引擎三态 + 规则 ID + 证据级别 + 引用；缺证据不默认 pass/fail；不造加权总分；主观项标 `needs_human_judgment`）；`.claude/agents/domain-reviewer.md:16`（核对不造加权总分公式；主观项标 `needs_human_judgment`；分值档位与规则来源一致）。

**未回源核实内容不进判定**

- `CLAUDE.md:49`（§2.2）：「无法溯源的条目状态必须是 `unverified` / `missing`，不得进入「已核实规则」集合，也不得用于评分判定。」
- `docs/development-plan.md:74`（§3 规则抽取第 2 条）：课本「出处」块引用到的视频需回源核对；只有课本归纳、回源未核实的标 `textbook_synthesis_unverified`，**不进入判定**，除非补核或用户确认。
- `docs/development-plan.md:77`（§3 第 5 条）：`knowledge/rules/` 只收小新神语料；参考项目、通用 ICT、`smart-money-concepts` 等外部实现不得进入规则库或判定。
- `.claude/agents/knowledge-engineer.md:17`（未核实条目标 `unverified` / `missing`，不进入「已核实规则」集合、不用于判定；冲突保留 `conflict`，不取平均）；`:19`（体系隔离）。

**三态 / 缺证据 / 数字与规则分离**

- `docs/development-plan.md:40`：`Finding { rule_id, status: pass|fail|unknown|na, evidence, evidence_level, citations[] }`；`:54-60`（缺证据不默认 `pass` 或 `fail`，输出 `unknown` + 需要补什么证据；信息不足输出 `grade: 无法判定`，不硬判 A+ 或非 A+；禁止用盈亏结果倒推 A+；没有止损字段时 `r_multiple = null`，不得反推；R 值只在「入场价 + 初始止损」都存在时由确定性代码计算）。
- `CLAUDE.md:170-171`（§6.1：A+ 判定只能使用带出处的 A+ 规则表；不允许反推盘中价、编造止损/计划、把未知信息当默认值、用盈亏结果倒推 A+）；`CLAUDE.md:29`（§1.9 数字与规则分离，缺少原始止损/计划信息时留空或标「未知」，不得反推编造）。

**语料原文对照（只读核验，未修改语料）**

- `/mnt/e/XinShenTrades/教学资料/课本/05_第五章_入场模型与A+分级.md:110-116`（A+ 7 条特征）、`:128-130`（A+ / A- / B 及以下分档）、`:132`（「分级不是固定公式……只做自己最有把握的那一档」）、`:136-148`（低质量入场清单 7 条），以及 `/mnt/e/XinShenTrades/教学资料/课本/10_第十章_复盘与一致性.md:74`（「过程评分比盈亏重要」），与 `docs/development-plan.md:58,66-69,189` 的引用一致，未见编造或改写原意。

**非阻断措辞观察**

- `.claude/agents/app-backend-engineer.md:16` 写「三态（pass / fail / unknown / na）」：名称「三态」与所列出 4 个枚举值不一致（枚举本身与 `docs/development-plan.md:40` 一致）。属命名精度问题，不影响「缺证据输出 unknown、不造公式、主观项人工判断」的判定边界。建议见「遗留 / 建议」第 4 条。

## 5. 引用与溯源约定 — 结论：通过

**规范本身**

- `CLAUDE.md:43-49`（§2.2 引用格式）：课本/文档用 `《课本》第5章 5.5` 或 `文件名 §章节`；文字稿原话用 `文件名.txt [00:12:30]`；Discord 用 `XS-Discord` 加消息 ID、`XS-V07` 加时间码格式（原文见 `CLAUDE.md:47`，依 `教学资料/课本/SOURCES.md` 规范）；每条知识资产必须含 `id`、`claim`、`citations[]`（`source_id`、`file`、`locator`、`quote`、`verified_by`、`verified_at`）；无法溯源的条目状态必须是 `unverified` / `missing`，不得进入「已核实规则」集合，也不得用于评分判定。
- `CLAUDE.md:51-56`（§2.3 证据优先级：课本 → 修复版文字稿 → Discord/Notion/X → 外部资料仅标【外部知识】）；`CLAUDE.md:63`（`text_raw` 是唯一可作 quote 的层，`text_index` 永远不作引文）；`CLAUDE.md:23`（外部知识必须显式标注）。
- `docs/development-plan.md:145-148`（引用层与检索层分离硬规则、locator 格式、跨段引文拆成多条 `Citation`）；`:73-75`（规则抽取引用核验要求）。
- 「素材未覆盖」写法：`CLAUDE.md:22`（不知道就写「素材未覆盖」）、`:176`；`README.md:14-15`；`docs/development-plan.md:36,190,309`；`.claude/agents/knowledge-engineer.md:33`。

**Iteration 0 产物自身引用抽查（文件 §章节 指向有效）**

- `README.md:61` 指向 `CLAUDE.md` §5（`CLAUDE.md:137-164` 存在）与 `docs/development-plan.md`（存在）。
- `.claude/agents/README.md:3,43` 指向 `CLAUDE.md` §3.1–§3.3（`CLAUDE.md:73-122` 存在且内容一致）；`.claude/agents/leader.md:25` 指向 `CLAUDE.md` §3.1、§3.3（一致）。
- `docs/iterations/ITER-20261228-00-iteration0.md:94-96`「来源引用」指向 `CLAUDE.md` §3.1–§3.3、§5，`docs/development-plan.md` §5、§8 与用户 2026-12-28「开始吧」——均存在、可核对。
- `docs/requirements/REQ-20261228-00-iteration0.md:14-19` 依据与溯源所列 `docs/development-plan.md` §5/§8/§9、`CLAUDE.md` §1/§2.2/§3/§4/§5/§7、`docs/iterations/ITER-20261228-00-iteration0.md` 均存在且章节对应。
- `docs/development-plan.md:58,66-69,189` 的《课本》§10.2、§5.5、§5.6、§10.1 引用与只读课本原文一致（见 §4 语料原文对照）。
- 未发现编造的 Source ID、时间码或不存在的章节引用；`evals/schema/*.json` 的 `$id` 使用 `example.org` 占位域名，属 schema 标识而非来源引用，不构成编造来源。
- 历史留痕与归档只读：我独立复核 `docs/archive/development-plan-v0.1.md`、`-v0.2.md`、`-v0.3.md` 的 sha256 均为冻结基线值（与 `docs/requirements/REQ-20261228-00-iteration0.md:412-416` 一致）；`docs/iterations/ITER-20261227-00..03-*.md` 与 `docs/requirements/REQ-20261227-03-team-roles-github.md` 5 份 sha256 均与基线一致（与 REQ:420-426 一致），未改动正文。

**发现的小瑕疵（非领域阻断）**

- `docs/iterations/ITER-20261228-00-iteration0.md:59` 写「AC 已冻结 v1.0」，而 REQ 当前为 v1.1（`docs/requirements/REQ-20261228-00-iteration0.md:596`）；`:66` 写「12 个忽略路径」，而 REQ v1.1 / AC3 为 11 个路径（REQ:109,187-194）。`docs/testing/ITER-20261228-00-iteration0-test-report.md:114` 已记录同样问题，待 Leader 更新 ITER 时修正。
- `docs/iterations/ITER-20261228-00-iteration0.md:78,82,86,90,100` 仍为占位（QA 测试报告摘要、独立审校结果、Leader 逐条验收、失败/遗留、产物路径），属终验前由 Leader 填写的预期状态（QA 测试报告:116-121 已列所需动作）。

---

## 独立性声明

- 本人 `domain-review-iter0` 为本迭代**独立审校**（领域审校），未参与 Iteration 0 任何实现或测试：非构建角色（非 `build-core-iter0` / `build-roles-iter0` / `build-eval-iter0`），非 `req-author-iter0`，非 `qa-iter0`，亦非 `compliance-review-iter0`。
- 本轮仅做只读审阅：阅读项目文件、运行只读关键词检索与 sha256 校验；未执行任何 git 写操作（未 add / commit / push / tag）；未修改任何实现、AC、ITER、QA、审校或只读语料文件；本次唯一写入为本报告 `docs/reviews/ITER-20261228-00-domain-review.md`。
- **不代签**：本报告不代签 `qa-iter0` 的测试结论、`compliance-review-iter0` 的引用/合规审校结论，也不代签 Leader `team-lead` 的逐条验收结论。本报告的「通过」仅就上述 5 项领域审校内容作出。
- 本报告不含任何个人邮箱地址、凭据、密钥或真实姓名；涉及提交身份时统一表述为「GitHub noreply 地址」。

## 遗留 / 建议

以下均不构成领域审校的阻断项（本报告结论为通过），供 Leader 与其他角色在终验/后续迭代处理：

1. **（非领域，交 Leader）ITER 记录陈旧与占位**：`docs/iterations/ITER-20261228-00-iteration0.md:59` 的「AC 已冻结 v1.0」、`:66` 的「12 个忽略路径」与 REQ v1.1 不一致；`:78,82,86,90,100` 占位待填。请 Leader 在终验前按 REQ v1.1 更新口径并清除占位（QA 测试报告:114,116-121 已列）。
2. **（非领域，交 Leader）CHANGELOG 描述与最终提交一致性**：`CHANGELOG.md:16` 已把「`docs/testing/` 测试计划/报告/原始日志、`docs/reviews/` 独立审校报告」列为 Iteration 0 产物，但当前提交 `f61a2e3` 未包含这些文件（QA 产物未跟踪，审校报告待本报告与引用/合规审校报告生成）。最终提交须包含这些文件后再复核该行描述属实。
3. **（建议，角色文档）投资建议措辞核对的主责表述**：`domain-reviewer.md:17` 与 `compliance-reviewer.md:16` 均含投资建议/收益承诺措辞核对，`domain-reviewer.md:29` 括注又把「投资建议措辞的合规扫描」划归引用/合规审校，属双覆盖但主责边界略含糊。建议后续迭代明确：领域侧核「是否把观点/收益承诺说成小新神规则或承诺、是否把未实现能力写成已实现」，合规侧核「禁用词与不构成投资建议声明」，并保持分别留痕。
4. **（建议，角色文档）「三态（pass / fail / unknown / na）」命名**：`.claude/agents/app-backend-engineer.md:16` 建议改为「四值枚举（pass/fail/unknown/na；核心三态 + na）」或与 `docs/development-plan.md:40` 统一表述，消除「三态列四值」的命名歧义；不影响当前判定边界。
5. **（建议，README）目录结构描述**：`README.md:61` 列出的 `docs/`（审校、来源）与 `scripts/` 等目录当前尚未创建（`knowledge/`、`src/` 已注明「后续迭代」）；建议对未创建目录统一注明「后续迭代创建」或补占位 README，避免读者误认为已存在。
6. **（提示，流程）外部工作区角色的复用边界**：`.claude/agents/README.md:42` 与 `CLAUDE.md:122` 允许只读复用 `/mnt/e/期权内容/.claude/agents/` 的知识库角色（该工作区含 Keyshotvv / 温温 / GEX 等多体系分析师角色）。建议实际复用任务中限定只调用小新神视角角色（如 `xinshen-analyst`），并在复用产出中继续适用本项目「三套体系不混用」「素材未覆盖」「引用必须可定位」规则，不把其他体系角色带出的口径写入本项目知识资产。
7. **（后续迭代核对点）** 本轮为骨架，尚无 `knowledge/rules/`、`src/` 与任何 A+ 规则文件；「不造加权总分」「未回源核实不进判定」「`unverified` 不用于判定」等边界目前只存在于规则 / 计划 / 角色文本。须在 Iteration 3（规则手册 v0）由领域审校按实际规则 JSON 与知识卡逐条复核（对照 REQ §5 Iteration 3 验收）。
8. **（复审触发）** 按 `docs/requirements/REQ-20261228-00-iteration0.md:586-587`，若后续修改涉及 `README.md`、角色定义、开发计划、评测 schema 或新增知识资产，请重新触发领域审校并更新本报告或出具复审结论。

---

**审校签名**：`domain-review-iter0`（领域审校，独立审校），2026-12-28
