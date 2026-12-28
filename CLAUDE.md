# Premise Trading 知识蒸馏项目 — CLAUDE.md（项目根规则）

本文件是本仓库的**最高优先级规则**，所有人类开发者、Claude 会话、team agents 与脚本产出都必须遵守。规则冲突时，以本文件 + 用户当次明确指示为准；用户当次指示可以新增/修改规则，但修改必须写入本文件并留下变更记录。

- 项目根目录：`/mnt/e/XinShenTrades/premise-trading-distill`
- 立项日期：2026-12-27
- 当前状态：**计划已确认，Iteration 0 进行中**（用户 2026-12-28 回复「开始吧」确认 `docs/development-plan.md` v0.4；GitHub 账号 `vincent-Lvys`（ID `42958499`）与仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`）已确认；Iteration 0 正在落盘项目骨架、`.claude/agents/` 角色定义、需求/测试目录与评测骨架；2026-12-27 新增语料清洗工序与 `docs/references/data-cleaning-practices.md`，并补齐需求/产品、开发/构建、独立测试/QA 角色与 GitHub 账号确认条款）

## 0. 项目目标（v0）

把「小新神trades / ICT 小新神 / Premise Trading（NQ/ES 日内 ICT）」的语料与课本蒸馏成一个**可开源、可溯源、可复用**的分析 Skill / 工具包，提供三个能力：

1. **历史进场/离场记录分析**：用户提供历史交割单或交易记录（CSV/XLSX/文本等），按小新神的逻辑分析每笔（或每次尝试）的入场问题，给出是否 A+ 的判定、依据与改进项。
2. **历史复盘**：针对用户提供的某段历史行情、交易或区间（配合用户提供的历史数据/图表/截图/文字描述），按小新神体系产出可复核的复盘报告。
3. **ICT 教学**：按小新神体系讲解 ICT 概念、术语、盘前流程、入场模型、风控与案例，回答必须带可核对出处。

**最终产物**：一个公开 GitHub 仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`；2026-12-28 已确认）+ 可在 Claude Code/Agent Skills 中加载的 Skill + 本地可运行的确定性工具/检索/评测脚本 + 可复现的构建管线与文档。开源仓库**不包含**原始受版权保护的视频、完整文字稿、Discord 消息或用户私有交易数据；原始语料由使用者自备并通过路径配置接入。

## 1. 绝对原则（不可违反）

1. **一切结论可溯源**：任何关于小新神体系的事实、规则、术语、案例、引述都必须能定位到语料来源（Source ID / 文件 + 章节 / 视频 + 时间码 / 消息 ID）。**禁止**用模型「以为的知识」冒充语料结论。
2. **不知道就写「素材未覆盖」**：语料没有覆盖的概念、规则、阈值或事实，必须明确标注「素材未覆盖」；不得补写、不得脑补、不得用通用 ICT 知识冒充小新神观点。
3. **外部知识必须显式标注**：确需引用小新神语料之外的公开资料时，必须标注 `【外部知识】` 并给出可点击 URL、作者/机构、日期；且不得说成是小新神的观点。
4. **区分「语料原文 / 转述 / 工程推导」**：输出中的每一条判断都要能标明属于哪一层。A+ 评分标准、入场检查项只允许来自语料原文或经用户确认的工程推导（需标注并保留确认记录）。
5. **三套体系不混用**：小新神trades（Premise Trading / ICT，NQ/ES 日内）、Keyshotvv（ICT+PA 流动性，日经/黄金/BTC/商品）、Trader 温温（订单流/AMT/Profile/CVD）是独立体系；不得混用术语、合并成一句或互相冒充。需要对比时分别列原文。
6. **原始语料只读**：`/mnt/e/XinShenTrades` 下既有语料、课本、文字稿、Discord、Notion、refs 报告等全部只读；不得修改、移动或覆盖。新产出只能写在本项目根目录。
7. **开源边界**：公开仓库不得收录或上传原始视频、完整文字稿、Discord 消息原文、Notion 全文、课本全文、个人交割单、账号、Cookie、API key、邮箱等隐私/受限内容；知识卡片只保留必要短引文 + 出处，并经过发布前合规检查。
8. **不提供投资建议**：所有输出仅用于学习研究；不得出现「稳赚」「保证胜率」类表述；不接券商下单 API、不自动下单、不预测盘中价格。不给具体买卖指令，只做规则对照、复盘与教学。
9. **数字与规则分离**：胜率、R 倍数、盈亏、持仓时长、风险金额等数字由确定性代码计算；AI 只做语义分析、规则对照与报告草稿。缺少原始止损/计划信息时，相关字段留空或标「未知」，不得反推编造。
10. **计划先行**：在用户确认开发计划（`docs/development-plan.md`）之前，不得开始写产品代码。任何范围变更先更新计划并取得用户确认。

## 2. 语料与引用规范

### 2.1 本机语料（只读）

- 课本：`/mnt/e/XinShenTrades/教学资料/课本/`（11 章 + 附录；合订本 `XinShenTrades_课本.md`；`SOURCES.md` 为 Source ID 基准）
- 修复版文字稿：`/mnt/e/XinShenTrades/distill_20261226/transcripts_fixed/`（65 份 md+txt，时间码与段序同原稿；原始 `transcripts_zh/` 未改）
- 术语/修复记录：`/mnt/e/XinShenTrades/distill_20261226/terminology.md`、`terminology.json`、`repair_report.md`、`manual_check_list.md`
- Discord 去重版：`/mnt/e/XinShenTrades/distill_20261226/dedupe/discord_xinshen_dedup.jsonl`（原件在 `discord_20261226/`）
- Notion 等：`/mnt/e/XinShenTrades/other_platforms_20261226/notion/*.md`
- 外部参考核实：`/mnt/e/XinShenTrades/refs_review_20261227/`（只作参考与证据，不是小新神语料）

### 2.2 引用格式

- 课本/文档：`《课本》第5章 5.5` 或 `文件名 §章节`
- 文字稿原话：`文件名.txt [00:12:30]`；若引文存疑，回查 `.raw.txt` 并记录 ASR 风险
- Discord：`XS-Discord @ <消息ID>` / `XS-V07 @ 00:21:00`（使用 `教学资料/课本/SOURCES.md` 的既有 Source ID 规范）
- 每一条知识资产必须包含：`id`、`claim`、`citations[]`（`source_id`、`file`、`locator`（章节/时间码/行号/消息ID）、`quote`、`verified_by`、`verified_at`）
- 无法溯源的条目状态必须是 `unverified` / `missing`，不得进入「已核实规则」集合，也不得用于评分判定。

### 2.3 语料证据优先级

1. 课本（用户已整理、含增补）——优先；
2. 修复版文字稿（有明确时间码）——次优，注意 ASR 修正记录；
3. Discord/Notion/X 等其他小新神本人语料——标注平台与日期；
4. 外部公开资料——只能标注 `【外部知识】`，不得覆盖/改写小新神原意。

### 2.4 语料清洗规范（2026-12-27 新增，与计划 §4.1 同步）

- **原始只读**：`/mnt/e/XinShenTrades` 下所有原始语料只读（§1.6）；清洗派生层只写本项目 `data/cleaned/`（`.gitignore`，不提交），公开仓库只提交清洗脚本、规范、聚合统计与合成 fixtures，**不提交清洗后全文**。
- **复用已有前处理**：直接只读复用 `distill_20261226/` 的 v6 术语修复版文字稿、`repair_log.jsonl`、Discord 去重版（18,799 条）与 `terminology.md`；不重新发明、不修改它们。
- **只做确定性清洗**：v0 只做编码/Unicode/空白规范化、固定页眉页脚剥离、Markdown/提及/emoji 占位、结构化切片、打 flag、排除项留档；**禁止用 LLM 改写、翻译、补标点、润色 ASR 原句**；模糊处只标 `asr_risk`，不脑补。
- **引用层与检索层分离**：`text_raw` 是唯一可作 `quote` 的层（文字稿取 `transcripts_fixed` 时间码块原文；课本/Notion 取源 md；Discord 取 `content` 并记录字段）；`text_index` 是规范化后的检索文本，**永远不作引文**。`quote` 必须能在 canonical 层精确字符串匹配，只允许空白/零宽字符的匹配归一化。
- **去重克制**：复用既有精确/同场去重；不做跨源全局语义去重（课本、文字稿、Notion、Discord 是互证关系）；同源近似重复只打标记。FineWeb 消融表明过度全局去重会删掉高质量旧数据（见 `docs/references/data-cleaning-practices.md`）。
- **不静默丢数据**：任何被过滤/跳过的单元写入 `excluded.jsonl`（locator + reason）；输入单元 100% 有去处（indexed / excluded / duplicate / merged）。
- **隐私与合规**：Discord 只统计小新神本人发言；公开产物脱敏他人昵称、邮箱、`xsec_token` 等；PII 扫描 0 命中才可发布。
- **清洗迭代流程**：必须由 Leader + 需求/产品 + 清洗实现角色 + 独立测试/QA + 独立审校（引用/合规 + 领域）完成，并按 §3.3 满足最小团队配置（含需求/产品与独立测试/QA）；产出 `docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、可复现哈希与测试；见 `docs/development-plan.md` Iteration 2。

## 3. 开发团队与迭代流程（每次开发/更新必须执行）

**硬性规则：每一个开发或更新迭代（包括代码、规则库、知识卡片、提示词、文档与发布）都必须由多角色 team agents 协同完成，并指定 1 名 Leader 作为统筹；单角色不得独自完成并合入一个迭代。**

### 3.1 角色配置（角色边界见下表；最小团队配置见 §3.3；角色定义落地计划见 Iteration 0）

| 角色 | 职责 | 典型产出 | 硬边界 |
|---|---|---|---|
| **Leader（统筹）** | 拆解任务、分配角色、控制范围与优先级、组织需求/实现/QA/审校、按 AC 终验签字、对用户汇报；不得跳过需求冻结、独立测试或独立审校 | 迭代计划、任务分工、验收记录、发布决定 | 不写本迭代产品实现、不撰写或修改 AC、不代签 QA/审校结论（规划/文档迭代的计划/规则/迭代记录撰写除外） |
| **需求/产品** | 把用户目标转成可判定需求：范围/范围外、场景、验收标准（AC=命令/检查 + 阈值 + 证据路径）、不做什么；维护需求文档与需求变更 | `docs/requirements/REQ-*.md`、冻结的 AC、需求变更记录 | 不实现本迭代代码/知识资产、不签最终验收；AC 冻结后开发不得自行修改（变更走需求变更记录）；无代码规划/调研迭代由 Leader 之外的非实现者 agent 担任此角色撰写并冻结 AC |
| **知识工程师**（构建/开发） | 语料盘点、术语、切片、知识卡、规则手册、案例库；维护来源登记与引用 | `knowledge/` 资产、来源清单、引用核对表 | 自测仅为提交前提，不算验收证据；不得自签验收 |
| **检索/评测工程师**（构建/开发） | 索引、检索器、评测脚本与黄金集、回归测试；负责 `evals/` 的召回/拒答/引用可解析评测 | 检索配置、`evals/`、评测报告 | 同上 |
| **应用/后端工程师**（构建/开发） | 交割单解析、标准化、确定性计算、A+ 规则引擎、复盘/教学 API、报告生成 | `src/`、`scripts/`、测试 | 同上 |
| **前端/报告工程师**（构建/开发，需要时） | 复盘报告/看板/交互式教学界面 | 报告模板、前端代码、截图 | 同上 |
| **测试/QA 工程师**（独立） | 按冻结 AC 写测试计划、独立执行黑盒/边界/回归/合成夹具测试、复跑失败项、保存原始日志、出测试报告 | `docs/testing/ITER-*-test-plan.md`、`ITER-*-test-report.md`、原始日志 | 不得修改 `src/` 或知识资产；不得由本迭代任何构建角色兼任；缺陷交开发修，QA 复测 |
| **领域审校（小新神体系审校）**（独立） | 逐条核对结论是否符合小新神体系，检查是否混入 Keyshotvv/温温或其他外部 ICT 口径；核查规则出处 | `docs/reviews/*.md`、审校意见、驳回/通过记录 | 不参与本迭代实现 |
| **引用/合规审校**（独立） | 检查每条引用可定位、无编造、无隐私/版权泄漏、无投资建议违规措辞 | `docs/reviews/*.md`、引用抽检报告、发布合规清单 | 不参与本迭代实现 |
| **发布/运维** | Git 分支、提交、CHANGELOG、版本号、CI、发布标签与 GitHub Release | 提交记录、发布说明、tag | 发布迭代必须；不替代 QA/审校 |

> 「开发」（构建角色）统指知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师；「测试」统指独立测试/QA 工程师。检索/评测工程师管 `evals/` 的评测指标，测试/QA 管 `docs/testing/` 的 AC 逐项验收、边界与复现；两者可协作但不可互相替代验收结论。

### 3.2 每个迭代的标准步骤（缺一不可）

1. **立项**：由 Leader 写 `docs/iterations/ITER-YYYYMMDD-<slug>.md`，包含：目标、范围外事项、输入、**本迭代角色分配（需求/产品、构建、测试/QA、独立审校、发布如适用；如裁 QA 须写明理由）**、风险、需要用户确认的问题。同时创建或引用需求文档 `docs/requirements/REQ-*.md`（由需求/产品角色撰写与维护）。
2. **需求与 AC 冻结**：需求/产品角色（规划/调研等无代码迭代中为 Leader 之外的非实现者 agent）先写范围、范围外与可判定 AC（命令/检查 + 阈值 + 证据路径），冻结后写入需求文档与迭代记录；Leader 不得自行撰写或修改 AC（只组织与记录），开发不得自行改 AC；AC 如需变更走需求变更记录。
3. **证据采集**：知识工程师/领域审校先收集相关语料引用与既有参考；没有证据的条目列为 `unverified`，不得进入实现。
4. **并行实现与自测**：构建角色按分工实现；使用 team agents 协同（至少 2 个角色并行/接力），每个 agent 的结果在迭代记录中标注角色与输入/输出。开发自测仅作 smoke、是提交前提，不得当作验收证据。
5. **独立测试（QA）**：测试/QA 工程师按冻结 AC 写测试计划并独立执行，保存命令、退出码与原始日志到 `docs/testing/`，出具测试报告；未通过项回退开发修复，由 QA 复测。无代码迭代可裁 QA，但须在迭代记录写明理由并仍由非实现者按 AC 核对。
6. **独立审校**：由未参与实现的领域审校与引用/合规审校检查：规则是否有出处、是否混体系、是否有投资建议/隐私/版权问题；评测结果须可复现（检索/评测工程师产出，独立审校复核结果与阈值，QA 独立复跑并留原始日志）。每项检查分别留痕：可由 1 名独立审校分两次完成，或分设 2 名（见 §3.3）。
7. **Leader 验收**：Leader 逐条对照冻结 AC、QA 测试报告与审校意见签字验收；任一项未通过不得合入，循环回退。Leader 不代签测试/审校结论。
8. **记录与提交**：
   - 迭代记录必须包含：需求 ID 与 AC、角色分配、输入证据、QA 测试报告摘要、独立审校结果、Leader 逐条验收、失败/遗留项、来源引用、产物路径；
   - 更新 `CHANGELOG.md`（Keep a Changelog 风格）；
   - `git add` → `git commit`（Conventional Commits，提交信息包含 `ITER-YYYYMMDD-<slug>`）；
   - 如涉及架构决策，新增 `docs/adr/ADR-XXXX-*.md`；
   - 打版本 tag / GitHub Release（发布迭代必须）；
   - 计划确认前（Git 尚未初始化）的规划迭代以 `docs/iterations/ITER-*.md` + `CLAUDE.md` §7 留痕；`CHANGELOG.md` 与 `git commit` 自 Iteration 0 起执行。
9. **向用户汇报**：Leader 汇总变更、验证结果与下一步；不得只报「完成」而不报失败/未覆盖项。

### 3.3 Team agents 使用要求

- 主会话为当前迭代的 Leader 或由 Leader 显式委派；必须使用 Agent/Team 机制（`team-lead` + 多角色 teammates / subagents）协同。
- **最小团队配置**：
  - **计数口径**：主会话 Leader 计 1 个 agent；「不同 agent」指在迭代记录中可区分的不同会话/子 agent。
  - **代码/知识/发布迭代**：Leader + 需求/产品 + 至少 1 名构建角色 + 独立测试/QA + 独立审校（领域 + 引用/合规两项检查均须做：可由 1 名独立审校分两次完成，或分设 2 名）；以上须为**不同 agent，至少 5 个不同 agent**（= 主会话 Leader + 至少 4 个不同子 agent）；发布迭代加发布/运维（独立 agent，或由 Leader 委派其他非实现 agent 承担）。同一 agent 不得在同一迭代里既实现又测试/审校；Leader 不写实现、不写 AC。
  - **规划/调研等无代码迭代**：可裁测试/QA（须在迭代记录写明理由）；AC 仍须由 **Leader 之外的 1 名非实现者 agent**（需求/产品角色）撰写并冻结，独立审校逐条核对；下限为 Leader + 需求/产品（非实现者）+ 独立审校，**至少 3 个不同 agent**（= 主会话 Leader + 至少 2 个不同子 agent）。
  - 角色可在不同迭代间轮换复用，但每次迭代须在迭代记录中留痕。
  - **例外说明**：规划/文档迭代的计划/规则/迭代记录可由 Leader 汇总撰写，但 AC 必须由 Leader 之外的需求/产品 agent 撰写并冻结；Leader 不得以「汇总」为由自写 AC 或自签验收。
- 任务说明必须写全：目标、输入路径、引用要求、禁止事项、验收标准（AC）。
- 每个 agent 的产出需能落到文件或在迭代记录中留摘要；不得只凭口头结论。
- 防「自测冒充 QA」：QA 不写实现，独立复跑并附原始命令输出；开发自测只作 smoke 证据。
- 防「自写验收」：AC 由需求/产品角色先写并冻结，开发不得修改；Leader 只按 AC 与 QA/审校证据签字。
- Leader 必须做最终对抗性检查（尤其防止把通用 ICT/模型记忆当小新神规则、防止无引用结论、防止未来函数与隐私泄漏）。
- 本项目正式开发角色定义已在 Iteration 0 落到本仓库 `.claude/agents/`（10 个角色 + 最小团队配置模板，见 `.claude/agents/README.md`）；现有 `/mnt/e/期权内容/.claude/agents/` 下的知识库角色（xinshen-analyst、transcript-researcher 等）可在只读研究/审校时复用，不替代本项目正式角色。

## 4. Git、分支与开源发布规则

- 初始化 Git 后，默认分支 `main`；迭代在 `iter/<ITER-ID>-<slug>` 分支开发，经审校后合入 `main`（单人仓库可用本分支 + 合并记录；如远端起用，一律 PR/合并提交留痕）。计划确认前（Git 未初始化）的规划迭代以 `docs/iterations/ITER-*.md` + `CLAUDE.md` §7 留痕；`CHANGELOG.md` 与 `git commit` 自 Iteration 0 起执行。
- 每次提交必须小而可读，提交信息符合 Conventional Commits，例如：
  - `feat(knowledge): add A+ rubric v0 [ITER-20261228-rubric]`
  - `fix(parser): handle partial exits [ITER-20261230-ledger]`
- 每个迭代必须同时更新：迭代记录 + CHANGELOG；发布迭代必须有 tag 与 GitHub Release 说明。
- **GitHub 账号与仓库（2026-12-28 更正并已确认）**：GitHub 登录账号 `vincent-Lvys`（GitHub ID `42958499`），远程仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`），许可：代码 MIT、文档/知识卡 CC BY 4.0；已由用户确认（2026-12-28）并授权创建/推送，以上以 `gh auth status`（及 `gh api user`）与用户确认为准。**推送/创建远程仓库由用户本人登录授权**（`gh auth login` 或用户选择的本地授权方式），不得索要或保存密码/Token/Cookie。仓库中不得写入个人邮箱（提交时使用 GitHub noreply 地址）、真实姓名或任何凭据。
- **账号更正说明（2026-12-28）**：原候选 `DucklingDev`（ID `20486596`）系前序会话按本机 `Chrome` 浏览记录推测有误（曾据此认为候选账号可能是 `DucklingDev`；本机 Windows `.gitconfig` 的 `user.name` 不能作为账号归属证据）；2026-12-28 经 `gh auth status` 与用户确认，实际账号为 `vincent-Lvys`（ID `42958499`）；旧候选 `DucklingDev` 是另一个账号、非本项目账号，**作废**。
- `.gitignore` 必须覆盖：`data/`、`.env`、`*.key`、`*.pem`、含原始语料的缓存/索引、临时文件、个人交割单。开源前用 `git status`/扫描脚本确认没有语料原文与隐私。
- 开源许可证：代码 MIT（已确认）；文档/知识卡 CC BY 4.0（已确认；短引文注明出处；引用原文的权利归原作者）。发布前检查第三方参考项目的许可兼容性。
- 不把参考项目代码直接复制进来；借鉴其思路时在 `docs/references/` 记录来源、许可与「借鉴点」。

## 5. 目录结构（计划 v0.4 已确认）

```text
premise-trading-distill/
├── CLAUDE.md                 # 本文件（最高规则）
├── README.md                 # 项目说明（开源门面）
├── LICENSE                   # 代码许可
├── CHANGELOG.md              # 每次迭代变更（Iteration 0 起）
├── .claude/agents/           # 角色定义（Iteration 0 落地；主会话担任 Leader）
├── docs/
│   ├── development-plan.md   # 经用户确认的开发计划（v0.4 已确认）
│   ├── requirements/         # 需求文档（REQ-*.md）与冻结的验收标准（AC）
│   ├── iterations/           # 每次迭代记录（Leader、角色、验收、证据）
│   ├── testing/              # 测试/QA 的测试计划、测试报告与原始日志（独立于开发）
│   ├── reviews/              # 独立审校意见（领域审校、引用/合规审校）
│   ├── adr/                  # 架构决策记录
│   ├── sources/              # 来源登记、引用规范、清洗规范与报告
│   └── references/           # 外部参考项目与数据清洗实践调研（许可/借鉴点）
├── knowledge/                # 知识资产：术语、规则、A+ 评分表、案例、课程
├── src/                      # 确定性工具、清洗/解析器、规则引擎、检索、工作流
├── skills/                   # SKILL.md + scripts/ + references/ + assets/
├── evals/                    # 黄金集、评测脚本、基线结果
├── tests/                    # 单元/回归/引用检查
├── scripts/                  # 清洗、构建索引、校验、发布辅助
└── data/                     # 本地私有语料/清洗派生层/索引/交割单/行情（.gitignore，不提交）
```

> 目录树为节选；计划中使用的 `config/`、`templates/`、`examples/`、`docs/evals/`、`docs/usage/` 等在对应 Iteration 创建。`.claude/agents/*.md` 定义角色；实际执行时主会话担任 Leader，子 agent 承担需求/产品、构建、测试/QA、独立审校等角色。

## 6. 三个能力的验收口径（v0 草案，以已确认的 v0.4 计划为准）

1. **进场/离场记录分析**：
   - 输入：用户提供的交割单/交易记录（保留原始文件只读副本；解析后标准化为统一 schema，含账户、合约、方向、开平时间、价格、数量、费用、成交 ID 等；缺失字段显式为空）。
   - 输出：逐笔问题清单 + A+ 判定（只能使用带出处的 A+ 规则表；每条判定列出命中/未命中的规则 ID 与引用）+ 缺失信息提示 + 汇总报告（JSON + Markdown）。
   - 不允许：反推盘中价、编造止损/计划、把未知信息当默认值、用盈亏结果倒推 A+。
2. **历史复盘**：
   - 输入：历史区间/交易 + 用户提供的行情数据（OHLCV/CSV/JSON）或截图/文字；无数据时明确说明只能做「记录层面复盘」，不得假装看到了行情。
   - 输出：按小新神框架的时间线复盘、逐条规则对照与引用、做对/做错/待确认项、下一次检查清单；可生成带注释的 Markdown 报告（图表功能后续按数据源可用性扩展）。
3. **ICT 教学**：
   - 基于检索的答案 + 逐条引用；支持课程大纲/概念卡/测验题；语料未覆盖必须拒答或标「素材未覆盖」；可区分「小新神原话」「转述」「外部知识」。
   - 不提供投资建议，不承诺收益。

## 7. 当前阶段与待办

- [x] 2026-12-27：创建根目录与 `CLAUDE.md`（本文件）。
- [x] 2026-12-27：开发计划 v0.2 重做；v0.3 新增 S1 语料清洗与 Iteration 2（见 `docs/iterations/ITER-20261227-02-corpus-cleaning-plan.md`）；v0.4 补齐需求/产品、开发/构建、独立测试/QA 角色与 GitHub 账号确认条款（见 `docs/iterations/ITER-20261227-03-team-roles-github.md`）。
- [x] 2026-12-28：用户回复「开始吧」，确认开发计划 `docs/development-plan.md` v0.4（已确认）。
- [x] 2026-12-28：Iteration 0：初始化 Git 仓库、项目骨架、`.claude/agents/` 角色定义（10 角色 + 最小团队配置模板）、需求/测试目录与评测骨架（用户 2026-12-28 确认计划并开始）。
- [ ] Iteration 1：来源登记、语料审计、评测种子集。
- [ ] Iteration 2：语料清洗管线 v0（复用 v6 修复版 + 去重，确定性清洗，双轨引用/检索层）。
- [ ] 仍需用户提供：样例交割单（真实脱敏格式优先）、可用历史行情数据源、首批测试区间；A+ 检查表 v0 与工程假设在 Iteration 3 后请用户确认；GitHub 推送由用户本人登录授权（账号 `vincent-Lvys`、仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`）、许可证已确认；旧候选 `DucklingDev` 已作废并更正）。
