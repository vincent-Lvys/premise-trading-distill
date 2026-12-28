# ITER-20261227-03：计划 v0.4（补齐需求/开发/测试角色 + GitHub 账号确认）

- 日期：2026-12-27
- 状态：**计划 v0.4 待用户确认；未写产品代码、未初始化 Git、未做 GitHub 远程操作**
- Leader：主会话（team-lead）
- 迭代类型：规划/文档迭代（无代码）
- 需求 ID：`REQ-20261227-03-team-roles-github`（需求文档：`docs/requirements/REQ-20261227-03-team-roles-github.md`）
- 触发：用户提问「需求、开发和测试角色呢？还有就是github账号不需要提供么？」

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 统筹、修订文档、组织审校、按冻结 AC 终验签字；不撰写或修改 AC、不代签审校结论 |
| 需求/产品 | `req-author`（general-purpose，Leader 之外的非实现者子 agent） | 独立撰写并冻结 `docs/requirements/REQ-20261227-03-team-roles-github.md` 的 AC1–AC6 与检查命令 C1–C6；未参与文档修订 |
| 角色矩阵前期预研 | `role-matrix-designer`（general-purpose，只读） | 提供角色矩阵初稿建议；不参与冻结 AC 撰写与审校 |
| 独立审校 | `role-github-reviewer`（Plan，只读独立审校） | 按冻结 AC 逐条核对并给出证据；未参与起草与修订 |
| 独立测试/QA | （裁剪） | 本迭代仅修改规则/计划文档，无可执行产品代码、无可运行测试对象；按 `CLAUDE.md` §3.3 允许无代码规划迭代裁 QA 并记明理由。替代控制：需求/产品（非实现者）先写并冻结 AC → 独立审校逐条核对 → Leader 终验签字 |

> 计数口径：主会话 Leader 计 1 个 agent；本迭代另有 `req-author`、`role-matrix-designer`、`role-github-reviewer` 3 个不同子 agent，合计 4 个不同 agent，满足无代码迭代下限（≥3 个不同 agent = 主会话 Leader + 至少 2 个不同子 agent）。

## 输入证据

- 用户 2026-12-27 需求（多角色 team agents + Leader 统筹、每次更新留痕、基于可溯源知识、开源计划）；用户最新两问：「需求、开发和测试角色呢？还有就是github账号不需要提供么？」
- 现行文档：`CLAUDE.md`、`docs/development-plan.md` v0.4、`docs/archive/development-plan-v0.3.md`、`docs/iterations/ITER-20261227-00..02*.md`
- 前序只读调研：`docs/references/data-cleaning-practices.md`
- 独立审校首轮报告（`role-github-reviewer`，2026-12-27）：5 项阻塞 + 6 项建议（见下「独立审校结果」）

## 冻结 AC（由需求/产品 `req-author` 撰写；完整定义见 REQ）

> 完整 AC、检查命令 C1–C6 与阈值见 `docs/requirements/REQ-20261227-03-team-roles-github.md` §5/§5.1；本节仅列概要，若与 REQ 冲突以 REQ 为准。

| AC | 验收标准概要 | 检查方法 / 阈值 | 证据路径 |
|---|---|---|---|
| **AC1** | 角色齐全与硬边界：`CLAUDE.md` §3.1 含 Leader、需求/产品、4 个构建角色、测试/QA、领域审校、引用/合规审校、发布/运维，职责/产出/硬边界齐全 | REQ C1：角色行计数 =10；硬边界关键词 15/15；人工逐行 10/10 | `CLAUDE.md` §3.1；本文件「参与角色」 |
| **AC2** | 标准 9 步与 AC 冻结：立项 → 需求/AC 冻结 → 证据采集 → 实现与自测 → 独立 QA → 独立审校 → Leader 验收 → 记录与提交 → 汇报；Leader 不得自写 AC；计划确认前留痕规则 | REQ C2：步骤计数 =9；标题 9/9 按序；关键词 17/17 与 12/12 | `CLAUDE.md` §3.2；`docs/development-plan.md` §5 表头 |
| **AC3** | 最小团队配置与计数口径：代码/知识/发布 ≥5 个不同 agent（Leader + ≥4 子 agent）；无代码规划迭代 ≥3 个不同 agent（Leader + ≥2 子 agent，AC 由 Leader 之外的非实现者撰写）；同一 agent 不得既实现又测试/审校 | REQ C3：两文件各 13 关键词 26/26；人工核对本文件参与角色可区分且无兼任 | `CLAUDE.md` §3.3；`docs/development-plan.md` §8 |
| **AC4** | 迭代记录 9 字段、门禁角色对应（QA 独立复跑、Leader 终验）、门禁 5 判定人为「Leader + 独立审校（复核检索/评测工程师产出的消融结果）」、现行文档无不存在的审校角色名残余、本文件引用 REQ 且无占位 | REQ C4：字段 18/18；门禁 5 行匹配 ≥1 且残余 0；REQ 路径命中 ≥1；禁止表述 0；占位 0 | `CLAUDE.md` §3.2 第 8 步；`docs/development-plan.md` §4.1/§5/§8；本文件 |
| **AC5** | GitHub 账号证据准确与安全：候选账号 `DucklingDev`（Chrome 浏览记录识别，待用户确认）；本机 `.gitconfig` 不能作为同一账号证据；不索要/保存密码/Token/Cookie；推送前用户本人登录或授权；无个人邮箱/凭据；本文件含更正说明 | REQ C5：禁用表述 0；三文件口径关键词 24/24；CLAUDE 细节 9/9；本文件更正说明 5/5；邮箱/凭据 0 | `CLAUDE.md` §4/§7；`docs/development-plan.md` 头部/§8/§9；本文件「GitHub 账号核实与更正说明」 |
| **AC6** | 文档一致性与留痕：归档 v0.3 存在；计划 v0.4；头部变更说明与正文一致；§2.4 引用 §3.3；目录树含 requirements/testing/reviews；留痕规则写入；无 `.git`、无产品代码、只读语料未改；本文件章节引用准确 | REQ C6：C6-a–C6-i 全部满足；反向 grep =0；文件系统检查 0 违规；人工核对章节引用 100% | `docs/archive/development-plan-v0.3.md`；`docs/development-plan.md` 头部；`CLAUDE.md` §2.4/§3.2/§5/§7；本文件 |

## GitHub 账号核实与更正说明

- **更正日期**：2026-12-27。
- **原表述**：本文件初稿与 `docs/iterations/ITER-20261227-00-planning.md` 曾称已用本机 Chrome 记录、Windows 本机 Git 配置与 GitHub API 完成账号核对并一致。**不准确，已更正**。
- **原因**：独立审校只读核查发现，本机 Windows `.gitconfig` 的 `user.name` 与候选账号不一致，不能作为同一账号的证据；GitHub API 仓库信息也不能证明本机账号归属。
- **更正后口径**：`DucklingDev` 仅为前序会话从本机 **Chrome 浏览记录**中识别到的**候选账号**（多次访问 `github.com/DucklingDev` 及其仓库页面）；账号与仓库 owner **待用户**本人确认。本机 Windows `.gitconfig` 不能作为同一账号的证据。
- **安全与授权**：**不需要用户提供密码/Token/Cookie**（不索要、不保存）；推送/创建远程仓库前需用户本人登录或授权（本机当前没有 `gh` CLI，届时由用户本人安装后执行 `gh auth login` 或选择其他本地授权方式）；仓库名默认 `premise-trading-distill`、可见性 public、代码 MIT、文档/知识卡 CC BY 4.0 均待用户确认；仓库不写个人邮箱（提交用 GitHub noreply）、真实姓名或凭据。
- **当前状态**：未建远程仓库、未推送、未做任何 GitHub 远程操作；未读取或保存任何凭据。

## 本次变更

1. 归档 v0.3：`docs/archive/development-plan-v0.3.md`（原 v0.3 副本）；更新 `docs/development-plan.md` 为 **v0.4**：头部版本/变更说明与审校修订条、§4.1 门禁 5 判定人与角色对应说明、§5 表头与 Iteration 0 行、§6 仓库内容清单、§8 团队与留痕（角色/计数口径/预 Git 留痕/GitHub 口径）、§9 第 3 条 GitHub 账号确认、§10 新增「自测冒充验收/自写 AC」风险行。
2. 更新 `CLAUDE.md`：状态行（v0.4）；§2.4 清洗迭代流程引用 §3.3 最小团队配置；§3.1 角色表新增需求/产品、测试/QA 并列硬边界（Leader 不写 AC、不代签；开发自测仅 smoke；QA 不改 `src/`、不由构建兼任）；§3.2 标准步骤改为 9 步（AC 冻结、独立 QA、独立审校分别留痕、Leader 验收、计划确认前留痕）；§3.3 最小团队配置（计数口径、≥5/≥3、防自写验收）；§4 GitHub 账号准确口径（候选账号、待用户确认、不索要/保存凭据、推送前本人授权、noreply）与计划确认前留痕；§5 目录树（`.claude/agents/`、`docs/requirements/`、`docs/testing/`、`docs/reviews/` 与节选说明）；§7 TODO。
3. 新增需求文档 `docs/requirements/REQ-20261227-03-team-roles-github.md`（由 `req-author` 以需求/产品角色独立撰写并冻结 AC1–AC6 + 检查命令 C1–C6）。
4. 更正 `docs/iterations/ITER-20261227-00-planning.md` 第 1 条 GitHub 账号表述并留更正说明。
5. 未写产品代码、未初始化 Git、未做 GitHub 远程操作、未改任何只读语料。

## 独立审校结果（`role-github-reviewer`）

**首轮（2026-12-27）**：结论 FAIL（有阻塞），5 项阻塞 + 6 项建议：

| # | 阻塞 | 处理 |
|---|---|---|
| 1 | GitHub 账号「本机 Windows `.gitconfig` 与 GitHub API 核对一致」与机器现状不符；须改为候选账号来自 Chrome 浏览记录、`.gitconfig` 不能作证据、账号待用户确认 | **已修**：`CLAUDE.md` §4、计划头部/§8/§9、`ITER-20261227-00-planning.md`、本文件统一更正；未写入任何个人邮箱 |
| 2 | 本迭代未指定需求/产品角色，AC 由 Leader 记录，存在自写 AC 缺口 | **已修**：`CLAUDE.md` §3.1–3.3 与计划 §8/§5 明确无代码迭代 AC 由 Leader 之外的非实现者 agent（需求/产品）撰写并冻结；新增 REQ 并由 `req-author` 撰写冻结 AC1–AC6 |
| 3 | `CLAUDE.md` §2.4 残留旧的「Leader + 清洗实现 + 独立审校」写法 | **已修**：改为引用 §3.3 最小团队配置（含需求/产品与独立测试/QA） |
| 4 | 计划变更记录不准确（称内容不变但 Iteration 0 已改、风险表在 §10 非 §7） | **已修**：计划头部变更说明按实际改动重写；本文件「本次变更」改为 §10 |
| 5 | §4.1 门禁 5 判定人写作一个未定义的审校角色名，易被读成构建角色自签 | **已修**：改为「Leader + 独立审校（复核检索/评测工程师产出的消融结果）」，说明同步更新；全文无该未定义角色名残余 |

**建议项处理**：① 补计数口径（CLAUDE §3.3、计划 §8）；② 补 Leader 写规划/规则/迭代记录例外（CLAUDE §3.1/§3.3、计划 §5/§8）；③ 补计划确认前留痕规则（CLAUDE §3.2 第 8 步/§4、计划 §8）；④ 补 1 人独立审校分两次留痕说明（CLAUDE §3.2 第 6 步、计划 §4 S3/§4.1/§8）；⑤ 目录树补 `docs/reviews/`、`.claude/agents/` 与节选说明、审校产出路径（CLAUDE §3.1/§5）；⑥ 本文件 AC 表补检查方法/阈值列并由需求/产品角色写 REQ。

**第二轮复审（2026-12-27，`role-github-reviewer`）**：结论 FAIL（尚不能判 PASS；非实质）。首轮 5 项阻塞全部解除，未发现新的实质矛盾；AC1、AC2、AC3、AC5 **通过**（C1-a=10、C1-b 15/15、C1-c 10/10；C2-a=9、C2-b 9/9、C2-c 17/17、C2-d 12/12；C3-a 26/26、C3-b 4 个不同 agent 且无兼任；C5-a 0、C5-b 24/24、C5-c 9/9、C5-d 5/5+人工 4/4、C5-e 0）。剩余 2 项轻微收尾：
- AC6 ③：计划头部变更说明漏列 §4 S3「1 人完成时两项检查分别留痕」与 §5 表头/§8「Leader 写规划/规则/迭代记录例外」（**已修**：`docs/development-plan.md` 头部变更说明已补列 §4 与上述条目；S1「复审」用语改「首轮独立审校」；S2 计划 §8 补 noreply；S3 Iteration 0 改「候选账号」；S4 `CLAUDE.md` §3.2 第 1 步注明 REQ 由需求/产品角色撰写与维护）。
- AC4 ⑤：本记录「独立审校结果」「Leader 验收」两节需按本轮报告补全（补全后满足）。

**第三轮复审（2026-12-27，`role-github-reviewer`）**：结论 **PASS（无阻塞）**。AC1–AC6 全部通过：AC1（C1-a=10、C1-b 15/15、C1-c 10/10）；AC2（C2-a=9、C2-b 9/9、C2-c 17/17、C2-d 12/12、顺序 100%）；AC3（C3-a 26/26、C3-b 4 个不同 agent 且无兼任）；AC4（C4-a 18/18、C4-b 门禁 5 行命中 plan:155 且残余 0、QA 2/2；C4-c REQ 路径 4 行、禁止表述 0、占位 0；⑤ 以 Leader 完成逐条签字并更新失败/遗留、下一步后满足）；AC5（C5-a 0、C5-b 24/24、C5-c 9/9、C5-d 5/5+人工 4/4、C5-e 0）；AC6（C6-a–C6-i 全部满足，C6-c 8/8 + 人工反向核对 100%）。首轮 5 项阻塞保持解除；第二轮 2 项收尾已处理；无新矛盾。

## Leader 验收

按冻结 AC（`docs/requirements/REQ-20261227-03-team-roles-github.md` §5）与独立审校第三轮 PASS 报告逐条验收：

- AC1 **通过**：10 个角色齐全，硬边界关键词 15/15，人工核对 10/10；
- AC2 **通过**：9 步按序，关键词 17/17 与 12/12；
- AC3 **通过**：最小团队配置与计数口径 26/26，本迭代 4 个不同 agent 且无兼任；
- AC4 **通过**：迭代记录字段 18/18，门禁 5 判定人已改且未定义角色名残余 0，REQ 引用与无占位（本记录已按审校报告实填）；无代码迭代裁 QA 已记明理由；
- AC5 **通过**：禁止表述 0，三文件口径 24/24，CLAUDE 细节 9/9，更正说明 5/5 + 人工 4/4，邮箱/凭据 0；
- AC6 **通过**：归档、版本、变更说明一致、§2.4/目录树/留痕规则、无 Git/无产品代码、只读语料未改、章节引用 100%。

结论：**AC1–AC6 全部通过**。签字：主会话 Leader（team-lead），2026-12-27。

## 失败 / 遗留

- 第二轮 AC6 ③ 头部遗漏已修并经第三轮复审确认；无未关闭的失败/遗留项。
- 用户尚未确认计划 v0.4；GitHub 候选账号 `DucklingDev` 与仓库名/可见性/许可证待用户确认；推送前需用户本人登录授权。

## 下一步

复审通过；等待用户确认计划 v0.4；确认后开始 Iteration 0（初始化 Git、项目骨架、`.claude/agents/*.md`、需求/测试模板、评测骨架、合成 fixtures）。
