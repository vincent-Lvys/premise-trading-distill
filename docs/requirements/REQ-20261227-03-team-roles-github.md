# REQ-20261227-03：团队角色补齐与 GitHub 账号确认（ITER-20261227-03）

- 需求 ID：`REQ-20261227-03-team-roles-github`
- 所属迭代：`ITER-20261227-03-team-roles-github`（规划/文档迭代，无代码）
- 日期：2026-12-27
- 作者：需求/产品角色 `req-author`（Leader 之外的非实现者子 agent；角色矩阵前期预研由 `role-matrix-designer` 完成）
- 独立审校：`role-github-reviewer`（独立审校角色；不参与本需求撰写与文档起草）
- 状态：**AC 已冻结（v1.0），待用户确认计划 v0.4**
- 适用范围：`/mnt/e/XinShenTrades/premise-trading-distill` 下的 `CLAUDE.md`、`docs/development-plan.md`（v0.4）、`docs/iterations/ITER-20261227-03-team-roles-github.md`、`docs/archive/development-plan-v0.3.md`（归档）与本文件
- 最高规则：`CLAUDE.md`；本需求与其冲突时，以用户当次明确指示与 `CLAUDE.md` 为准

**依据与溯源**：

- 用户提问（2026-12-27，经主会话转述）：「需求、开发和测试角色呢？还有就是github账号不需要提供么？」
- 用户既有硬性要求：每个开发/更新迭代必须由多角色 team agents + 1 名 Leader 统筹；每次更新留痕；结论基于可溯源知识。
- 独立审校 `role-github-reviewer` 复审指出的缺口（回复内容见 `docs/iterations/ITER-20261227-03-team-roles-github.md`「独立审校结果」）：无代码迭代 AC 应由 Leader 之外的非实现者 agent 撰写并冻结、最小团队配置缺计数口径、计划确认前留痕规则、Gate 5 判定人不得写不存在的「检索/评测审校」、GitHub 账号证据表述过度。
- 现行文档：`CLAUDE.md` §2.4/§3/§4/§5/§7、`docs/development-plan.md` v0.4、`docs/iterations/ITER-20261227-03-team-roles-github.md`、`docs/archive/development-plan-v0.3.md`。
- 本机只读核实（2026-12-27）：项目根目录创建于 20:29（父目录 `/mnt/e/XinShenTrades` mtime）；项目目录外 `/mnt/e/XinShenTrades` 最新文件 mtime 为 19:59；`/mnt/e/XinShenTrades/premise-trading-distill/.git` 不存在；项目内除 `.md` 外无其他文件。本节时间数据用于 AC6 的检查窗口。

---

## 1. 需求标识

| 字段 | 值 |
|---|---|
| 需求 ID | `REQ-20261227-03-team-roles-github` |
| 所属迭代 | `ITER-20261227-03-team-roles-github` |
| 日期 | 2026-12-27 |
| 作者（需求/产品角色） | `req-author`（非实现者子 agent，Leader 之外；角色矩阵前期预研 `role-matrix-designer`） |
| 独立审校角色 | `role-github-reviewer`（未参与起草） |
| 状态 | 已冻结（AC v1.0）；待用户确认计划 v0.4 |
| 计划确认前留痕 | `docs/iterations/ITER-20261227-03-team-roles-github.md` + `CLAUDE.md` §7；`CHANGELOG.md` 与 `git commit` 自 Iteration 0 起执行 |

---

## 2. 用户问题与目标

| 来源 | 用户原话 / 要求 | 目标（可交付的最终状态） | 对应 AC |
|---|---|---|---|
| 用户问题 1（2026-12-27） | 「需求、开发和测试角色呢？」 | 在 `CLAUDE.md` §3.1 角色表补齐并写明：需求/产品、4 个构建角色（知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师）、独立测试/QA 工程师、Leader、领域审校、引用/合规审校、发布/运维，并给出每个角色的硬边界；`CLAUDE.md` §3.2 给出 9 步标准流程并明确「AC 先写先冻、冻结后开发不得修改」；`CLAUDE.md` §3.3 与计划 §8 给出最小团队配置与 agent 计数口径；防「自测冒充验收」「自写 AC」「Leader 代签」 | AC1、AC2、AC3 |
| 用户问题 2（2026-12-27） | 「还有就是github账号不需要提供么？」 | 明确：不需要用户提供密码/Token/Cookie；`DucklingDev` 只是前序会话从本机 Chrome 浏览记录识别到的**候选账号**，本机 Windows `.gitconfig` 的 `user.name` 不能作为同一账号证据；账号与仓库 owner 由用户本人确认；推送/创建远程仓库前由用户本人登录/授权（本机当前无 `gh` CLI，届时由用户本人安装后执行 `gh auth login` 或选择其他本地授权方式）；仓库名默认 `premise-trading-distill`、public、代码 MIT、文档/知识卡 CC BY 4.0 待用户确认；文档更正并留更正说明 | AC5 |
| 用户既有硬性要求 | 每个开发/更新迭代必须多角色 team agents + Leader 统筹、每次更新留痕、基于可溯源知识 | 无代码规划迭代同样执行多角色：AC 由 Leader 之外的 1 名非实现者 agent（需求/产品角色）撰写并冻结、独立审校逐条核对；最小团队 ≥3 个不同 agent（主会话 Leader + 至少 2 个不同子 agent）；迭代记录列全字段（需求 ID 与 AC、角色分工、输入证据、QA 测试报告摘要、独立审校结果、Leader 逐条验收、失败/遗留、来源引用、产物路径）；计划确认前以 `docs/iterations/ITER-*.md` + `CLAUDE.md` §7 留痕；旧版 v0.3 归档、计划升 v0.4、变更说明与正文一致 | AC2、AC3、AC4、AC6 |

---

## 3. 范围 / 非目标

**范围（本迭代只改规则与计划文档）**

1. `CLAUDE.md`：§2.4（清洗迭代流程引用 §3.3 最小团队配置）、§3.1 角色表与硬边界、§3.2 标准 9 步与 AC 冻结、§3.3 最小团队配置与计数口径、§4 GitHub 账号条款、§5 目录树（含 `docs/requirements/`、`docs/testing/`、`docs/reviews/`）、§7 当前阶段与待办。
2. `docs/development-plan.md`（v0.4）：头部版本与变更说明、§4.1 门禁表与角色对应说明（含门禁 5 判定人）、§5 表头与 Iteration 0、§8 团队与留痕、§9 需用户确认项、§10 风险表；并归档旧版 `docs/archive/development-plan-v0.3.md`。
3. `docs/iterations/ITER-20261227-03-team-roles-github.md`：角色分配、引用的冻结 AC（本文件）、GitHub 账号口径与更正说明、独立审校结果、Leader 逐条验收、失败/遗留、变更记录。
4. `docs/requirements/REQ-20261227-03-team-roles-github.md`（本文件）：冻结 AC 与验收方法。

**非目标（本迭代不做）**

1. 不写任何产品代码或知识资产（不创建 `src/`、`knowledge/`、`skills/`、`evals/`、`tests/`、`scripts/`、`pyproject.toml`、`CHANGELOG.md`、`.github/` 等）。
2. 不初始化 Git（不创建 `.git/`）、不做 `git init/add/commit/tag`、不创建远程仓库、不推送、不做任何 GitHub 远程或 API 操作。
3. 不修改 `/mnt/e/XinShenTrades` 下任何只读语料（课本、文字稿、Discord、Notion、refs 等）；不修改 `docs/archive/` 中的历史归档。
4. 不向用户索要或保存密码/Token/Cookie；不在任何文档写入个人邮箱、真实姓名、凭据或私钥。
5. 不实施 Iteration 0–9 的内容；不替用户决定仓库名、可见性、许可证（只列为默认值 + 待用户确认）。
6. 不重新设计 `CLAUDE.md` §1 绝对原则、§6 三个能力验收口径与计划 §1–§3、§4.1 清洗方案正文（除非为与角色/留痕条款一致性所必需）。

---

## 4. 角色与流程约束

1. **本迭代角色与最小团队（实际配置）**
   - 主会话 Leader（team-lead）：统筹、文档修订汇总、按冻结 AC 与审校意见终验签字；**不撰写或修改 AC、不代签审校结论**（规划/文档迭代的计划/规则/迭代记录汇总撰写属 §3.3 例外）。
   - 需求/产品角色 `req-author`（Leader 之外的非实现者子 agent）：撰写并冻结本 REQ 的 AC1–AC6 与检查命令 C1–C6；不实现本迭代文档/知识资产。
   - 独立审校 `role-github-reviewer`：逐条核对 AC1–AC6 并给出「通过/不通过」与证据；未参与本需求撰写与文档修订。
   - 计数：主会话 Leader 计 1 个 agent + 2 个不同子 agent（需求/产品 `req-author`、独立审校 `role-github-reviewer`）= **3 个不同 agent**，满足无代码迭代下限（≥3 个不同 agent = 主会话 Leader + 至少 2 个不同子 agent）。前期角色矩阵预研由 `role-matrix-designer` 完成（独立于本 REQ 撰写与审校），须在 ITER-03「参与角色」逐名列明。
2. **裁剪独立测试/QA 的理由（须写入 ITER-03）**：本迭代只修改规则与计划文档（`CLAUDE.md`、计划、迭代记录、归档），**无可执行产品代码、无可运行测试对象**；按 `CLAUDE.md` §3.3 允许规划/调研等无代码迭代裁测试/QA。替代控制：AC 由非实现者先写并冻结 → 独立审校逐条核对 → Leader 终验签字；验收命令为文档级 `grep` / `test` / `find` / `awk` 检查与人工逐条核对（见 §5.1），不因裁 QA 而降低证据要求。
3. **硬约束**
   - 需求/产品角色不实现本迭代代码/知识资产、不签最终验收；AC 冻结后开发不得自行修改，AC 变更只能走 §7 变更记录。
   - Leader 不写 AC、不代签 QA/审校结论；Leader 只按冻结 AC + 独立审校证据签字。
   - 独立审校不参与实现或起草；同一 agent 不得在同一迭代里既实现又测试/审校。
   - 本迭代不写产品代码、不初始化 Git、不做 GitHub 远程操作、不改只读语料。
   - 验收结论必须可溯源：每条 AC 附命令输出/退出码/命中数/文件行号或人工核对记录，不接受「已通过」「审校通过」等无证据表述。

---

## 5. 冻结 AC 表

> **执行约定**：以下命令均在项目根目录 `/mnt/e/XinShenTrades/premise-trading-distill` 执行；命令块见 §5.1（C1–C6）。
> **扫描范围约定**：「禁用词残余」类检查只扫描现行生效文档（`CLAUDE.md`、`docs/development-plan.md`、`docs/iterations/ITER-*.md`）；`docs/archive/`（历史归档，保持原样）与 `docs/requirements/REQ-20261227-03-team-roles-github.md`（为定义 AC 而引用被禁词）不纳入禁用词扫描。其余检查覆盖全项目。
> **判定人**：AC1–AC6 均由独立审校 `role-github-reviewer` 逐条核对并给结论，Leader 终验签字（不代签审校结论）。

| AC 编号 | 验收标准（目标最终状态，可判定） | 检查方法 / 命令 | 阈值 | 证据路径 |
|---|---|---|---|---|
| **AC1** 角色齐全与硬边界 | `CLAUDE.md` §3.1 角色表逐行包含 10 个角色：Leader（统筹）、需求/产品、知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师、测试/QA 工程师、领域审校（小新神体系审校）、引用/合规审校、发布/运维；每个角色「职责 / 典型产出 / 硬边界」三列均非空，且硬边界写明：Leader 不写本迭代产品实现、不撰写或修改 AC、不代签 QA/审校结论；需求/产品不实现本迭代代码/知识资产、不签最终验收、AC 冻结后开发不得自行修改（无代码规划/调研迭代由 Leader 之外的非实现者 agent 担任此角色）；4 个构建角色自测仅为提交前提、不算验收证据、不得自签验收；测试/QA 不得修改 `src/` 或知识资产、不得由本迭代任何构建角色兼任；领域审校与引用/合规审校不参与本迭代实现；发布/运维为发布迭代必须、不替代 QA/审校；表下说明写明「开发」= 4 个构建角色、「测试」= 独立测试/QA 工程师、两者不可互相替代验收结论 | §5.1 C1：C1-a 角色行计数；C1-b 硬边界关键词逐项（`grep -qF` 循环）；C1-c 人工逐行核对职责/典型产出/硬边界 | C1-a 输出 = 10；C1-b 15/15 OK（MISSING = 0）；C1-c 人工核对 10/10 角色通过（100%），无空列、无语义缺失 | `CLAUDE.md` §3.1（角色表 + 表下说明）；`docs/iterations/ITER-20261227-03-team-roles-github.md`「参与角色」/「角色矩阵」 |
| **AC2** 标准步骤与 AC 冻结 | `CLAUDE.md` §3.2 为且仅为 9 个带编号步骤，顺序：立项 → 需求与 AC 冻结 → 证据采集 → 并行实现与自测 → 独立测试（QA）→ 独立审校 → Leader 验收 → 记录与提交 → 向用户汇报；第 2 步写明 AC 由需求/产品角色（无代码迭代为 Leader 之外的非实现者 agent）先写并冻结、Leader 不得自行撰写或修改 AC、开发不得自行改 AC、AC 变更走需求变更记录；第 7 步写明 Leader 不代签测试/审校结论；第 8 步列全 9 个迭代记录字段（需求 ID 与 AC、角色分配、输入证据、QA 测试报告摘要、独立审校结果、Leader 逐条验收、失败/遗留项、来源引用、产物路径）并写明「计划确认前（Git 尚未初始化）的规划迭代以 `docs/iterations/ITER-*.md` + `CLAUDE.md` §7 留痕；`CHANGELOG.md` 与 `git commit` 自 Iteration 0 起执行」；`docs/development-plan.md` §5 表头引用块写明 Leader 统筹 + 需求/产品先写并冻结 AC + 多角色构建角色并行实现（自测仅 smoke）+ 独立测试/QA 执行 + 独立审校（领域 + 引用/合规）+ Leader 逐条 AC 验收签字 + 迭代记录 + CHANGELOG + git commit，且写明 AC 冻结后开发不得修改、QA 不得由本迭代任何构建角色兼任、Leader 不写实现、不写 AC、不代签 QA/审校结论、无代码迭代可裁测试/QA 须写明理由、验收统一写成「命令/检查 + 阈值 + 证据路径 + 判定人」 | §5.1 C2：C2-a 步骤计数；C2-b 步骤标题按序；C2-c `CLAUDE.md` 关键词；C2-d 计划 §5 表头关键词 | C2-a = 9；C2-b 9/9 标题按序匹配；C2-c 17/17 OK；C2-d 12/12 OK（MISSING = 0）；人工核对步骤顺序 100% | `CLAUDE.md` §3.2；`docs/development-plan.md` §5 表头（Iteration 0 之前的两段引用块） |
| **AC3** 最小团队配置与 agent 计数口径 | `CLAUDE.md` §3.3 与 `docs/development-plan.md` §8 均写明：① 计数口径——主会话 Leader 计 1 个 agent，「不同 agent」= 迭代记录中可区分的不同会话/子 agent；② 代码/知识/发布迭代——Leader + 需求/产品 + 至少 1 名构建角色 + 独立测试/QA + 独立审校（领域与引用/合规两项检查均须做，可由 1 名独立审校分两次完成或分设 2 名）；至少 5 个不同 agent（= 主会话 Leader + 至少 4 个不同子 agent）；发布迭代加发布/运维；同一 agent 不得在同一迭代里既实现又测试/审校；Leader 不写实现、不写 AC；③ 规划/调研等无代码迭代——可裁测试/QA（须在迭代记录写明理由），AC 仍须由 Leader 之外的 1 名非实现者 agent（需求/产品角色）撰写并冻结，独立审校逐条核对，下限 Leader + 需求/产品（非实现者）+ 独立审校，至少 3 个不同 agent（= 主会话 Leader + 至少 2 个不同子 agent）；④ ITER-03 本身满足下限：主会话 Leader + `req-author`（需求/产品）+ `role-github-reviewer`（独立审校）= 3 个不同 agent（另有前期角色矩阵预研 `role-matrix-designer`），且审校者未参与起草/修订 | §5.1 C3：C3-a 两文件各 13 个关键词循环；C3-b 人工核对 ITER-03 角色清单、agent 区分与独立性 | C3-a 26/26 OK（MISSING = 0）；C3-b 人工核对 3/3 角色可区分、无既实现又审校（100%）；ITER-03 列出的不同 agent 数 ≥ 3 | `CLAUDE.md` §3.3；`docs/development-plan.md` §8；`docs/iterations/ITER-20261227-03-team-roles-github.md`「参与角色」 |
| **AC4** 迭代记录字段与门禁角色对应 | ① `CLAUDE.md` §3.2 第 8 步与 `docs/development-plan.md` §8 均列全迭代记录 9 字段（需求 ID 与 AC、角色分配/角色分工、输入证据、QA 测试报告摘要、独立审校结果、Leader 逐条验收、失败/遗留、来源引用、产物路径）；② 计划 §4.1 门禁表「判定人」为签字责任人，其下角色对应说明写明：独立测试/QA 按冻结 AC 独立复跑全部门禁命令、原始日志存 `docs/testing/` 并出测试报告；Leader 按 QA 报告 + 审校意见终验签字；领域审校与引用/合规审校由未参与实现的独立审校承担（1 人分两次检查须分别留痕）；门禁 5 由检索/评测工程师产出消融结果、独立审校复核、QA 独立复跑；QA 与构建角色不得为同一 agent；③ 计划 §4.1 门禁 5（检索消融）判定人 = 「Leader + 独立审校」，并注明「复核检索/评测工程师产出的消融结果」；④ `CLAUDE.md`、`docs/development-plan.md`、`docs/iterations/ITER-*.md` 中不得残留不存在的「检索/评测审校」角色；⑤ ITER-03「需求与冻结 AC」一节引用本 REQ 路径 `docs/requirements/REQ-20261227-03-team-roles-github.md`，写明 AC 由 Leader 之外的需求/产品角色撰写并冻结、由独立审校逐条核对（若保留 AC 概要，须与本 REQ 的 AC1–AC6 一致），不得出现把 Leader 写成 AC 撰写/记录人的表述（如「非实现者/Leader」「Leader 在变更前记录」）；验收时「独立审校结果」「Leader 验收」为实填结果、无「待…回填」占位 | §5.1 C4：C4-a 迭代记录字段两文件各 9 关键词；C4-b 门禁 5 判定人行 + 残余扫描 + QA 说明；C4-c ITER-03 AC 归属引用 + 禁止表述 + 占位扫描 | C4-a 18/18 OK；C4-b 门禁 5 行匹配 ≥ 1、残留「检索/评测审校」= 0（列出的每个文件均为 0）、QA 说明两条短语 2/2 命中；C4-c REQ 路径命中 ≥ 1、AC 归属/审校词命中 ≥ 1、禁止表述 = 0 行、占位 = 0 行 | `CLAUDE.md` §3.2 第 8 步；`docs/development-plan.md` §4.1/§5/§8；`docs/iterations/ITER-20261227-03-team-roles-github.md` |
| **AC5** GitHub 账号证据准确性与安全口径 | ① 现行生效文档（`CLAUDE.md`、`docs/development-plan.md`、`docs/iterations/ITER-*.md`）不得再把 Windows `.gitconfig` 与 GitHub API 当作「交叉确认/一致」的证据，也不得把 `.gitconfig` 的 `user.name` 当作与 `DucklingDev` 同一账号的证据；② 三份文件均写明：`DucklingDev` 是前序会话从本机 Chrome 浏览记录识别到的**候选账号**，账号与仓库 owner 待用户本人确认；③ 三份文件均写明：不需要/不索要/不保存密码、Token、Cookie；推送/创建远程仓库前需用户本人登录或授权（本机当前没有 `gh` CLI，届时由用户本人安装后执行 `gh auth login` 或选择其他本地授权方式）；仓库名默认 `premise-trading-distill`、public、代码 MIT、文档/知识卡 CC BY 4.0 均待用户确认；仓库不写个人邮箱（提交用 GitHub noreply 地址）、真实姓名或凭据；④ ITER-03 含**更正说明**：写明此前「`.gitconfig` 与 GitHub API 交叉确认/一致」的表述不准确并已更正，包含原表述、更正后口径（候选账号 + 待用户确认）、更正日期与原因；⑤ 全项目 `.md` 无个人邮箱、无凭据/私钥形状字符串；⑥ 未做任何 GitHub 远程操作（未建远程仓库、未推送），本机未保存任何 GitHub 凭据 | §5.1 C5：C5-a 禁止性表述扫描；C5-b 三文件 8 关键词循环；C5-c `CLAUDE.md` §4 细节 9 关键词；C5-d ITER-03 更正说明关键词 + 人工核对 4 项；C5-e 邮箱/凭据扫描 | C5-a = 0 行；C5-b 24/24 OK；C5-c 9/9 OK；C5-d 含「更正」≥ 1 行且 5/5 细节 OK、人工核对更正说明 4/4 项（原表述/新口径/日期/原因）；C5-e = 0 行 | `CLAUDE.md` §4/§7；`docs/development-plan.md` 头部变更说明/§8/§9；`docs/iterations/ITER-20261227-03-team-roles-github.md`「GitHub 账号核实与授权口径」+「更正说明」 |
| **AC6** 文档一致性与留痕 | ① 归档：`docs/archive/development-plan-v0.3.md` 存在，首行为 `# 开发计划 v0.3（含语料清洗工序，待用户确认）`，为旧版 v0.3 原文；② 计划版本：`docs/development-plan.md` 首行含「开发计划 v0.4」、状态为待用户确认、「上一版」指向 `docs/archive/development-plan-v0.3.md`，不得残留把 v0.3 当当前版本的表述；③ 计划头部变更说明与正文一致：头部声明的更新项均在正文有对应内容（需求/产品、计数口径两档、候选账号口径、门禁 5 判定人「Leader + 独立审校」、计划确认前留痕规则、`docs/reviews/` 审校产物路径、§2.4 清理），且正文实际改动均能在头部变更说明中找到对应条目（含审校修订条）；④ `CLAUDE.md` §2.4「清洗迭代流程」引用 §3.3 最小团队配置并写明需求/产品与独立测试/QA；⑤ `CLAUDE.md` §5 目录树含 `docs/requirements/`、`docs/testing/`、`docs/reviews/`（若 `docs/reviews/` 未列入目录树，须在 §5 目录节选或计划 §6/§8 中明确说明审校产物路径；三处合并覆盖 3/3）；⑥ 计划确认前留痕规则写入 `CLAUDE.md` §3.2 第 8 步，且 `docs/development-plan.md` §5 表头或 §8 同样写明，与「CHANGELOG 与 git commit 自 Iteration 0 起执行」不矛盾；⑦ 未写产品代码、未初始化 Git：无 `.git/`；项目根目录仅 `CLAUDE.md` 与 `docs/`；项目内除 `.md` 外无其他文件；⑧ 只读语料未改：项目目录外 `/mnt/e/XinShenTrades/**` 在本次迭代窗口（2026-12-27 20:00 起，早于项目创建 20:29）内被修改的文件数 = 0；⑨ ITER-03 记录存在且「本次变更」中每个 `§` 引用均指向存在的章节且描述与实际改动一致（人工逐条核对 100%）；ITER-03 引用本 REQ 路径 | §5.1 C6：C6-a 归档；C6-b 版本；C6-c 头部与正文一致；C6-d §2.4 引用 §3.3；C6-e 目录树；C6-f 留痕规则；C6-g 无 Git/无产品代码；C6-h 语料只读；C6-i ITER-03 引用与章节引用核对 | C6-a〜C6-i 全部满足；grep 反向计数 = 0；文件系统检查 0 违规；人工核对 ITER-03 章节引用 100% 通过 | `docs/archive/development-plan-v0.3.md`；`docs/development-plan.md` 头部；`CLAUDE.md` §2.4/§3.2/§5/§7；`docs/iterations/ITER-20261227-03-team-roles-github.md`；项目根目录列表；`find` 输出 |

### 5.1 逐条检查命令（可直接复制执行）

```bash
cd /mnt/e/XinShenTrades/premise-trading-distill

# ========== C1（AC1）==========
# C1-a 角色行计数：期望输出 10
grep -cE '^\| \*\*(Leader（统筹）|需求/产品|知识工程师|检索/评测工程师|应用/后端工程师|前端/报告工程师|测试/QA 工程师|领域审校（小新神体系审校）|引用/合规审校|发布/运维)\*\*' CLAUDE.md

# C1-b 硬边界关键词：期望 15 行全部 OK、MISSING 0
for k in '不写本迭代产品实现' '不撰写或修改 AC' '不代签 QA/审校结论' \
         '不实现本迭代代码/知识资产' '不签最终验收' 'AC 冻结后开发不得自行修改' \
         '自测仅为提交前提，不算验收证据' '不得自签验收' \
         '不得修改 `src/` 或知识资产' '不得由本迭代任何构建角色兼任' \
         '不参与本迭代实现' '发布迭代必须' '不替代 QA/审校' \
         '统指知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师' \
         '不可互相替代验收结论'; do
  if grep -qF -- "$k" CLAUDE.md; then echo "OK  $k"; else echo "MISSING  $k"; fi
done

# C1-c 人工核对：打开 CLAUDE.md §3.1，逐个角色核对「职责/典型产出/硬边界」三列非空且语义符合 AC1，记录 10 行结论（通过/不通过 + 行号）

# ========== C2（AC2）==========
# C2-a §3.2 编号步骤数：期望 9
awk '/^### 3\.2 /{f=1;next} /^### 3\.3 /{f=0} f' CLAUDE.md | grep -cE '^[0-9]+\. \*\*'

# C2-b 步骤标题顺序：期望依次为 立项 / 需求与 AC 冻结 / 证据采集 / 并行实现与自测 / 独立测试（QA） / 独立审校 / Leader 验收 / 记录与提交 / 向用户汇报
awk '/^### 3\.2 /{f=1;next} /^### 3\.3 /{f=0} f' CLAUDE.md | grep -oE '^[0-9]+\. \*\*[^*]+\*\*'

# C2-c CLAUDE.md §3.2 关键词：期望 17/17 OK
for k in 'Leader 不得自行撰写或修改 AC' '开发不得自行改 AC' '需求变更记录' \
         '无代码迭代中为 Leader 之外的非实现者 agent' 'Leader 不代签测试/审校结论' \
         '需求 ID 与 AC' '角色分配' '输入证据' 'QA 测试报告摘要' '独立审校结果' \
         'Leader 逐条验收' '失败/遗留项' '来源引用' '产物路径' \
         '计划确认前（Git 尚未初始化）' 'CHANGELOG.md' '自 Iteration 0 起执行'; do
  if grep -qF -- "$k" CLAUDE.md; then echo "OK  $k"; else echo "MISSING  $k"; fi
done

# C2-d 计划 §5 表头关键词：期望 12/12 OK
for k in 'Leader 统筹' '需求/产品先写并冻结 AC' '独立测试/QA 执行' '独立审校（领域 + 引用/合规）' \
         'Leader 逐条 AC 验收签字' 'AC 冻结后开发不得修改' 'QA 不得由本迭代任何构建角色兼任' \
         'Leader 不写实现、不写 AC、不代签 QA/审校结论' '规划/调研等无代码迭代可裁' '须写明理由' \
         '命令/检查 + 阈值 + 证据路径 + 判定人' '自测仅 smoke'; do
  if grep -qF -- "$k" docs/development-plan.md; then echo "OK  $k"; else echo "MISSING  $k"; fi
done

# ========== C3（AC3）==========
# C3-a 最小团队配置与计数口径关键词（CLAUDE.md §3.3 与 plan §8 两侧）：期望 26/26 OK
for f in CLAUDE.md docs/development-plan.md; do
  for k in '主会话 Leader 计 1 个 agent' '至少 4 个不同子 agent' '至少 2 个不同子 agent' \
           '至少 5 个不同 agent' '至少 3 个不同 agent' '不得在同一迭代里既实现又测试/审校' \
           'Leader 不写实现、不写 AC' 'Leader 之外的 1 名非实现者 agent' '可裁测试/QA' '写明理由' \
           '两项检查均须做' '分两次完成' '发布迭代加发布/运维'; do
    if grep -qF -- "$k" "$f"; then echo "OK  $f  $k"; else echo "MISSING  $f  $k"; fi
  done
done

# C3-b 人工核对：打开 ITER-03「参与角色」，确认列出 主会话 Leader、req-author（需求/产品）、role-github-reviewer（独立审校）= 3 个不同 agent（另有前期角色矩阵预研 role-matrix-designer）；role-github-reviewer 未参与撰写/修订

# ========== C4（AC4）==========
# C4-a 迭代记录 9 字段（CLAUDE.md）：期望 9/9 OK
for k in '需求 ID 与 AC' '角色分配' '输入证据' 'QA 测试报告摘要' '独立审校结果' \
         'Leader 逐条验收' '失败/遗留项' '来源引用' '产物路径'; do
  if grep -qF -- "$k" CLAUDE.md; then echo "OK  CLAUDE.md  $k"; else echo "MISSING  CLAUDE.md  $k"; fi
done
# C4-a 迭代记录 9 字段（plan §8）：期望 9/9 OK
for k in '需求 ID 与冻结 AC' '角色分工' '输入证据' 'QA 测试报告摘要' '独立审校结果' \
         'Leader 逐条验收' '失败/遗留' '来源引用' '产物路径'; do
  if grep -qF -- "$k" docs/development-plan.md; then echo "OK  plan  $k"; else echo "MISSING  plan  $k"; fi
done

# C4-b 门禁 5 判定人行：期望 1 行
grep -nE '^\| 5 \|.*Leader \+ 独立审校（复核检索/评测工程师产出的消融结果） \|$' docs/development-plan.md
# C4-b 「检索/评测审校」残余：期望列出的每个文件计数均为 0
grep -c '检索/评测审校' CLAUDE.md docs/development-plan.md docs/iterations/ITER-*.md
# C4-b QA 角色对应说明：期望两条短语 2/2 命中
for k in '独立复跑全部门禁命令' 'QA 与构建角色不得为同一 agent'; do
  if grep -qF -- "$k" docs/development-plan.md; then echo "OK  $k"; else echo "MISSING  $k"; fi
done

# C4-c ITER-03 引用本 REQ：期望 ≥1 行
grep -n 'REQ-20261227-03-team-roles-github\.md' docs/iterations/ITER-20261227-03-team-roles-github.md
# C4-c ITER-03 AC 归属与审校：期望 ≥1 行
grep -nE '需求/产品|撰写并冻结|逐条核对' docs/iterations/ITER-20261227-03-team-roles-github.md
# C4-c 禁止表述：期望 0 行
grep -nE '非实现者/Leader|Leader 在变更前记录|Leader 撰写 AC|Leader 记录 AC' docs/iterations/ITER-20261227-03-team-roles-github.md
# C4-c 占位：期望 0 行（验收时）
grep -nE '待.*回填|待独立审校确认' docs/iterations/ITER-20261227-03-team-roles-github.md

# ========== C5（AC5）==========
# C5-a 禁止性表述（现行生效文档）：期望 0 行
grep -rnE '交叉确认|交叉一致|API 交叉|\.gitconfig 与 GitHub API' CLAUDE.md docs/development-plan.md docs/iterations/ITER-*.md

# C5-b 三文件必含口径：期望 24/24 OK
for f in CLAUDE.md docs/development-plan.md docs/iterations/ITER-20261227-03-team-roles-github.md; do
  for k in 'DucklingDev' '候选' '待用户' '密码/Token/Cookie' '用户本人' 'premise-trading-distill' 'MIT' 'CC BY 4.0'; do
    if grep -qF -- "$k" "$f"; then echo "OK  $f  $k"; else echo "MISSING  $f  $k"; fi
  done
done

# C5-c CLAUDE.md §4 细节：期望 9/9 OK
for k in 'Chrome 浏览记录' '不能作为' '同一账号' '账号与仓库 owner' '用户本人登录或授权' \
         'gh auth login' '没有 `gh` CLI' '个人邮箱' 'noreply'; do
  if grep -qF -- "$k" CLAUDE.md; then echo "OK  $k"; else echo "MISSING  $k"; fi
done

# C5-d ITER-03 更正说明：期望 ≥1 行含「更正」；5 个细节关键词期望 5/5 OK
grep -n '更正' docs/iterations/ITER-20261227-03-team-roles-github.md
for k in 'Chrome 浏览记录' '候选' '不能作为' '同一账号' '待用户'; do
  if grep -qF -- "$k" docs/iterations/ITER-20261227-03-team-roles-github.md; then echo "OK  $k"; else echo "MISSING  $k"; fi
done
# 人工核对更正说明：原表述 / 更正后口径 / 更正日期 / 原因 四项齐全（4/4）

# C5-e 个人邮箱与凭据扫描（全项目 .md）：期望 0 行
grep -rnE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' --include='*.md' .
grep -rnE 'ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----' --include='*.md' .

# ========== C6（AC6）==========
# C6-a 归档 v0.3：期望 EXISTS + 首行为 v0.3 标题
test -f docs/archive/development-plan-v0.3.md && echo EXISTS
head -1 docs/archive/development-plan-v0.3.md

# C6-b 计划版本：期望首行含「开发计划 v0.4」；非归档/非历史说明的 v0.3 行 = 0
head -1 docs/development-plan.md
grep -n 'v0\.3' docs/development-plan.md | grep -vE 'docs/archive/development-plan-v0\.3\.md|v0\.3 已吸收' | wc -l
grep -nE '本计划（v0\.3|v0\.3 草案|当前.*v0\.3' docs/development-plan.md

# C6-c 计划头部变更说明与正文一致：期望 8/8 OK
for k in '需求/产品' '主会话 Leader 计 1 个 agent' '至少 4 个不同子 agent' '至少 2 个不同子 agent' \
         '候选账号' 'Leader + 独立审校' '计划确认前（Git 尚未初始化）' 'docs/reviews/'; do
  if grep -qF -- "$k" docs/development-plan.md; then echo "OK  plan  $k"; else echo "MISSING  plan  $k"; fi
done
# 反向核对（人工）：正文改动项（§2.4/§3.1/§3.2/§3.3/§4/§5/§7、计划头部/§4.1/§5/§6/§8/§9/§10）均能在头部变更说明找到条目

# C6-d CLAUDE.md §2.4 引用 §3.3：期望 ≥1 与 ≥1
awk '/^### 2\.4 /{f=1} /^## 3\./{f=0} f' CLAUDE.md | grep -c '§3\.3'
awk '/^### 2\.4 /{f=1} /^## 3\./{f=0} f' CLAUDE.md | grep -cE '需求/产品.*独立测试/QA'

# C6-e CLAUDE.md §5 目录树：期望三行各 ≥1
awk '/^## 5\. /{f=1} /^## 6\./{f=0} f' CLAUDE.md | grep -c 'requirements/'
awk '/^## 5\. /{f=1} /^## 6\./{f=0} f' CLAUDE.md | grep -c 'testing/'
awk '/^## 5\. /{f=1} /^## 6\./{f=0} f' CLAUDE.md | grep -c 'reviews/'

# C6-f 计划确认前留痕规则：期望两文件各 ≥1
grep -c '计划确认前（Git 尚未初始化）' CLAUDE.md docs/development-plan.md
grep -c '自 Iteration 0 起执行' CLAUDE.md docs/development-plan.md

# C6-g 无 Git、无产品代码：期望 NO_GIT；根目录仅 CLAUDE.md 与 docs；非 .md 文件 0 行
test ! -d .git && echo NO_GIT
find . -maxdepth 1 -mindepth 1 -printf '%f\n' | sort
find . -type f -not -name '*.md' -print

# C6-h 只读语料未改：期望 0 行（窗口起点 2026-12-27 20:00，早于项目创建 20:29；项目外最新语料 mtime 19:59）
find /mnt/e/XinShenTrades -type f -newermt '2026-12-27 20:00' -not -path '/mnt/e/XinShenTrades/premise-trading-distill/*' -print

# C6-i ITER-03 引用本 REQ：期望 ≥1 行
grep -n 'REQ-20261227-03-team-roles-github\.md' docs/iterations/ITER-20261227-03-team-roles-github.md
# 人工核对：提取 ITER-03「本次变更」中的全部 § 引用，逐个核对目标文件章节标题存在且描述与实际改动一致（100% 通过，记录行号）
```

---

## 6. 验收方法

1. **责任链**
   - 需求/产品角色：冻结本需求（v1.0）与其 AC；验收过程中不改写 AC 文本。
   - Leader：组织文档修订与自检，按 §5.1 逐条执行命令并保存命令、退出码、输出摘要；**不代签审校结论**。
   - 独立审校 `role-github-reviewer`：独立执行/复核 §5.1 的 C1–C6 与人工核对项，对 AC1–AC6 逐条给出「通过 / 不通过」+ 证据（命令输出摘要、文件行号、核对记录）；审校不采信 Leader 自检作为唯一证据。
   - Leader 终验：按冻结 AC + 独立审校逐条结论签字；将「独立审校结果」「Leader 验收」回填 `docs/iterations/ITER-20261227-03-team-roles-github.md`，去掉占位。
2. **判定规则**
   - 单条 AC 内的全部子检查（命令 + 人工核对项）均满足才判「通过」；缺一项即「不通过」。
   - 6 条 AC 全部通过（6/6 = 100%）且无未关闭的失败/遗留项，方视为本迭代验收通过。
   - 任一条不通过 → 回退修改（修改者不得改动 AC 文本）→ 独立审校全量复审（不只复查失败项）→ 直至 6/6 通过；失败/遗留写入 ITER-03「失败/遗留」，未关闭不得合入/提交。
3. **证据要求**
   - 每条 AC 须附可复现证据：命令 + 退出码 + 计数/命中行号（grep 命中数、文件存在、find 输出）或人工核对记录（核对人、日期、逐项结论、文件行号）。
   - 不接受「已检查」「审校通过」等无证据表述；阈值以本表为准，不得口头放宽。
4. **扫描范围与时间窗**
   - 禁用词/残余类检查只扫现行生效文档（`CLAUDE.md`、`docs/development-plan.md`、`docs/iterations/ITER-*.md`）；`docs/archive/` 与 `docs/requirements/REQ-20261227-03-team-roles-github.md` 不纳入禁用词扫描。
   - 只读语料未改检查以 2026-12-27 20:00 为窗口起点（项目 20:29 创建，项目外语料最新 mtime 19:59）；若出现非零命中，须逐条定位并在 ITER-03 说明是否为本迭代造成。
5. **与用户确认的关系**
   - 本迭代验收通过仅代表规则/计划文档满足冻结 AC，**不替代用户对计划 v0.4 及仓库名/可见性/许可证/GitHub 账号的确认**；计划经用户确认后才进入 Iteration 0。
6. **复审触发**
   - 独立审校或 Leader 任一方发现任一条不通过即触发回退与全量复审；复审结论同样写入 ITER-03。

---

## 7. 变更记录

| 版本 | 日期 | 修改人角色 | 变更内容 | 原因 |
|---|---|---|---|---|
| v1.0 | 2026-12-27 | 需求/产品角色 `req-author` | 首次撰写并冻结 AC1–AC6 及检查命令 C1–C6 | 响应用户两问（需求/开发/测试角色；GitHub 账号）与独立审校指出的缺口，作为 ITER-20261227-03 的冻结 AC |

- AC 冻结后，任何修改只能由**需求/产品角色**执行并在此表记录：版本号 + 日期 + 原因 + 修改内容；开发角色与 Leader 不得自行修改 AC（`CLAUDE.md` §3.1/§3.2）。
- 若验收中发现 AC 本身有缺陷（无法判定、自相矛盾、与用户当次指示冲突），由独立审校提出、需求/产品角色修订版本（v1.1…）并重新冻结，随后按新版本全量复审；不得在验收记录中口头放宽阈值。
- 需求变更若影响范围或文档结构，Leader 须同步更新 `docs/iterations/ITER-20261227-03-team-roles-github.md`，并在复审中复核。
