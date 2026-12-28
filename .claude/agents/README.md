# 项目团队角色定义（`.claude/agents/`）

本目录定义 Premise Trading 知识蒸馏项目的正式开发角色（10 个），与 `CLAUDE.md` §3.1–§3.3 一致。每个 `*.md` 文件是一个 Claude Code 子 agent 定义；主会话担任当前迭代的 Leader，其他角色由子 agent 承担。

## 角色清单

| 角色 | 文件 | 类型 |
|---|---|---|
| Leader（统筹） | `leader.md` | 统筹（主会话或显式委派） |
| 需求/产品 | `requirements-product.md` | 需求（非实现者） |
| 知识工程师 | `knowledge-engineer.md` | 构建/开发 |
| 检索/评测工程师 | `retrieval-eval-engineer.md` | 构建/开发 |
| 应用/后端工程师 | `app-backend-engineer.md` | 构建/开发 |
| 前端/报告工程师 | `frontend-report-engineer.md` | 构建/开发（需要时） |
| 测试/QA 工程师 | `qa-engineer.md` | 独立测试 |
| 领域审校 | `domain-reviewer.md` | 独立审校 |
| 引用/合规审校 | `compliance-reviewer.md` | 独立审校 |
| 发布/运维工程师 | `release-ops.md` | 发布/运维 |

## 最小团队配置（代码迭代模板）

**计数口径**：主会话 Leader 计 1 个 agent；「不同 agent」指在迭代记录中可区分的不同会话/子 agent。代码/知识/发布迭代须**至少 5 个不同 agent**（= 主会话 Leader + 至少 4 个不同子 agent），按下表模板分工；**同一 agent 不得兼任**冲突角色（不得既实现又测试/审校）。

| 角色 | agent 类型 | 本迭代职责 | 硬边界 | 产出路径 |
|---|---|---|---|---|
| Leader（统筹） | 主会话（team-lead，计 1 个 agent） | 立项、分工、组织需求/实现/QA/审校、按冻结 AC 终验签字、迭代记录与汇报 | Leader 不写实现、不写 AC、不代签 QA/审校结论 | `docs/iterations/ITER-*.md` |
| 需求/产品 | 独立子 agent（非实现者，Leader 之外） | 撰写 `REQ-*.md`、冻结可判定 AC（命令/检查 + 阈值 + 证据路径） | 不实现、不签最终验收；AC 冻结后只能走变更记录 | `docs/requirements/REQ-*.md` |
| 构建（≥1 名：知识工程师 / 检索/评测工程师 / 应用/后端工程师 / 前端/报告工程师） | 独立子 agent | 按分工实现知识资产、清洗/索引/评测、后端/前端与报告；自测仅 smoke | 自测不算验收证据；不得自签验收；不得兼任测试/QA 或独立审校 | `knowledge/`、`src/`、`scripts/`、`evals/`、`tests/` 等 |
| 测试/QA | 独立子 agent（不得由构建角色兼任） | 按冻结 AC 写测试计划、独立执行、保存原始日志到 `docs/testing/`、出测试报告 | 不得修改 `src/` 或知识资产；不由构建兼任；不改 AC | `docs/testing/ITER-*-test-plan.md`、`ITER-*-test-report.md`、原始日志 |
| 独立审校（领域审校 + 引用/合规审校） | 独立子 agent（1 名分两次留痕，或分设 2 名；均不参与实现） | 领域审校核对小新神体系边界与规则出处；引用/合规审校核对引用可定位、隐私/版权/凭据与投资建议措辞 | 不参与实现；不得兼任构建；不代签 QA；两项检查分别留痕 | `docs/reviews/*.md` |
| 发布/运维（发布迭代） | 独立子 agent，或由 Leader 委派其他非实现 agent 承担 | Git 提交/tag/Release、CHANGELOG、CI 绿灯核验 | 不替代 QA 或独立审校；无 QA/审校与 Leader 签字不得发布 | 提交记录、`CHANGELOG.md`、tag/Release |

**禁止兼任**：同一 agent 不得在同一迭代里既实现又测试/审校；**Leader 不写实现**、不写 AC、**不代签** QA 或审校结论。`领域审校` 与 `引用/合规审校` 两项检查都必须做：可由 1 名独立审校分两次留痕，或分设 2 名；测试/QA 与构建角色不得为同一 agent。

**规划/调研等无代码迭代**：可裁测试/QA（须在迭代记录写明理由）；AC 仍须由 Leader 之外的 1 名非实现者 agent（需求/产品）撰写并冻结，独立审校逐条核对；下限为 Leader + 需求/产品（非实现者）+ 独立审校，**至少 3 个不同 agent**（= 主会话 Leader + 至少 2 个不同子 agent）。

## 使用约定

- 迭代记录 `docs/iterations/ITER-*.md` 的「参与角色」须列明每个角色对应的具体 agent；角色可在不同迭代间轮换复用，但每次迭代须留痕。
- 任务说明必须写全：目标、输入路径、引用要求、禁止事项、验收标准（AC）。
- 每个 agent 的产出须落到文件或在迭代记录中留摘要；不得只凭口头结论。
- 现有 `/mnt/e/期权内容/.claude/agents/` 下的知识库角色（xinshen-analyst、transcript-researcher 等）可在只读研究/审校时复用，不替代本项目正式角色。
- 角色职责与硬边界以根目录 `CLAUDE.md` §3.1（角色表）、§3.2（标准步骤）、§3.3（最小团队配置）为准；本目录文件与其同步维护。
