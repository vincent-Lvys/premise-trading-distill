# ITER-20261228-00：Iteration 0 — 项目骨架 + 团队 + 评测骨架

- 日期：2026-12-28
- 状态：进行中（Leader 已立项；AC 由需求/产品角色另写并冻结）
- Leader：主会话（team-lead）
- 迭代类型：代码/工程迭代
- 需求 ID：`REQ-20261228-00-iteration0`（需求文档：`docs/requirements/REQ-20261228-00-iteration0.md`，由需求/产品角色 `req-author-iter0` 撰写与冻结）
- 计划依据：`docs/development-plan.md` v0.4（用户 2026-12-28 回复「开始吧」确认；计划正文与 `CLAUDE.md` 中的 GitHub 账号信息在本迭代按实际授权结果更正）
- 触发：用户 2026-12-28 确认计划并指示开始；用户此前已确认 GitHub 账号并授权创建仓库

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、任务分配、组织需求/实现/QA/审校、按冻结 AC 终验签字、迭代记录与最终汇报；不写本迭代产品实现、不撰写或修改 AC、不代签 QA/审校结论 |
| 需求/产品 | `req-author-iter0`（Leader 之外的非实现者子 agent） | 撰写并冻结 `docs/requirements/REQ-20261228-00-iteration0.md` 的范围、非目标与可判定 AC；不实现本迭代代码 |
| 应用/后端工程师（兼发布/运维） | `build-core-iter0` | Git 初始化与远程绑定、`.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml`、`.github/workflows/ci.yml` |
| 知识工程师 | `build-roles-iter0` | `.claude/agents/*.md` 10 个角色定义、`docs/requirements/README.md`、`docs/testing/README.md`、当前文档中的 GitHub 账号与计划状态更正 |
| 检索/评测工程师 | `build-eval-iter0` | `evals/schema/`、`evals/run_all.py`、`tests/fixtures/synthetic/` 合成占位与基础测试 |
| 独立测试/QA | `qa-iter0` | 按冻结 AC 写 `docs/testing/ITER-20261228-00-iteration0-test-plan.md` 与 `-test-report.md`，独立执行并保存原始日志到 `docs/testing/`；不改 `src/` 或知识资产 |
| 领域审校（小新神体系审校） | `domain-review-iter0` | 独立核对本迭代产物是否违反小新神体系边界、是否混入其他体系；留痕 `docs/reviews/`；不参与实现 |
| 引用/合规审校 | `compliance-review-iter0` | 独立核对凭据/个人邮箱/隐私/版权/投资建议措辞与引用规范；留痕 `docs/reviews/`；不参与实现 |

> 计数口径：主会话 Leader 计 1 个 agent；本迭代计划使用 6 个不同子 agent（需求/产品 1、构建 3、独立测试/QA 1、独立审校 2），合计 7 个不同 agent，满足代码迭代最小团队配置（≥5 个不同 agent = 主会话 Leader + 至少 4 个不同子 agent）。同一 agent 不在同一迭代既实现又测试/审校。

## 范围 / 范围外

**范围**

1. 按 `docs/development-plan.md` §5 的 Iteration 0 行完成项目骨架：Git 初始化（分支 `main`、远程 `vincent-Lvys/premise-trading-distill`）、许可证、README、CHANGELOG、`pyproject.toml`、CI 工作流。
2. 正式团队角色落到 `.claude/agents/*.md`（10 个角色：Leader、需求/产品、知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师、测试/QA 工程师、领域审校、引用/合规审校、发布/运维），并包含最小团队配置（≥5 个不同 agent 的代码迭代）模板。
3. 需求/测试目录与模板：`docs/requirements/README.md`、`docs/testing/README.md`。
4. 评测骨架：`evals/schema/`、可在空集上运行的 `evals/run_all.py`（至少 `--suite schema` 可跑）。
5. 合成样例占位：`tests/fixtures/synthetic/`。
6. 当前生效文档更正：`CLAUDE.md`、`docs/development-plan.md` 中 GitHub 账号/仓库/计划状态改为实际授权结果（`vincent-Lvys/premise-trading-distill`，public），并记录旧候选 `DucklingDev` 作废的更正说明；`docs/archive/` 与历史迭代记录不改正文（历史记录保留，新迭代记录留更正说明）。
7. 提交并推送首个 commit 到 GitHub 远程仓库，确认 CI 绿灯（或在无法触发时记录真实原因并列为遗留项，不得伪造）。

**范围外**

1. 不实施 Iteration 1–9 的内容：不做来源登记/语料审计/评测种子集、不做语料清洗、不建知识规则库、不做检索器/规则引擎/教学/复盘/交割单解析。
2. 不读取或改写只读语料（`/mnt/e/XinShenTrades/**` 除本项目目录外）。
3. 不写入个人邮箱、真实姓名、密码/Token/Cookie、私钥或任何凭据；不把 `data/`、原始语料或 `data/cleaned/` 提交到 Git。
4. 不创建 Release/tag（v0.1.0 属于 Iteration 9）。

## 输入证据

- 用户 2026-12-28「开始吧」：确认开始（计划 v0.4）。用户此前确认 GitHub 登录账号，并指示「后续生成的代码都要上传到这上面去，新开一个项目」。
- 计划：`docs/development-plan.md` v0.4（§4 工序、§4.1 清洗、§5 Iteration 0 行、§8 团队与留痕、§9 待确认项）。
- 规则：`CLAUDE.md` §1–§5、§7。
- 既有规划记录：`docs/iterations/ITER-20261227-00..03*.md`、`docs/requirements/REQ-20261227-03-team-roles-github.md`。
- GitHub 实际授权核验（2026-12-28）：
  - `gh auth status` 显示已登录账号 `vincent-Lvys`（GitHub ID `42958499`），token scopes 含 `repo`、`workflow`、`admin:public_key`；
  - `gh api user` 返回 `login=vincent-Lvys`、`id=42958499`；用户确认其账号邮箱；
  - 旧候选 `DucklingDev`（ID `20486596`）是另一个账号，非本项目账号，作废；
  - 已创建远程仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`）；SSH 经 `ssh.github.com:443` 已验证 `Hi vincent-Lvys!`；git 提交身份使用 GitHub noreply 地址。

## 需求与冻结 AC

- 需求文档：`docs/requirements/REQ-20261228-00-iteration0.md`（作者：需求/产品角色 `req-author-iter0`；状态：**AC 已冻结 v1.0**，2026-12-28）。Leader 未撰写或修改 AC；完整 AC 表、检查命令 C1–C11、阈值与验收方法以该 REQ 为准。
- 概要（引用 REQ §5；若与 REQ 冲突以 REQ 为准）：

| AC | 验收标准概要 | 阈值/证据 |
|---|---|---|
| **AC1** | Git 初始化、远程与提交规范：`main` 分支；origin 指向 `vincent-Lvys/premise-trading-distill`；public/main；提交为 Conventional Commits + `[ITER-20261228-00-iteration0]`；GitHub noreply 身份；工作区干净且已推送 | C1-a/b/c；`CLEAN`、`PUSHED`、`ERRORS []` |
| **AC2** | CI 工作流与 Actions 绿灯：`.github/workflows/ci.yml` 含 push/安装/pytest/`evals/run_all.py --suite schema`/`ls-files`；最终 HEAD 的 ci.yml run 为 completed + success | C2-a/b；`CI_FILE_OK`、`CI_GREEN True` |
| **AC3** | 项目骨架文件：`.gitignore` 行为和 12 个忽略路径；MIT + CC BY 4.0；README 关键词 9/9 与语料不入库声明；CHANGELOG 风格与 Iteration 0 条目；pyproject 可解析含 pytest 配置 | C3-a/b/c；命令输出 |
| **AC4** | 团队角色与最小团队模板：`.claude/agents/` ≥10 个角色定义覆盖 10 角色、含职责/典型产出/硬边界；`.claude/agents/README.md` 最小团队配置模板（表格数据行 ≥5 及关键词） | C4-a/b |
| **AC5** | 需求/测试目录与模板：`docs/requirements/README.md`、`docs/testing/README.md` 均 ≥20 行且关键词齐全 | C5 |
| **AC6** | 评测骨架：`evals/schema/` ≥2 个含 `$schema` 的 case+suite schema；`evals/run_all.py --suite schema` 退出 0 且输出含 schema；无只读语料路径/网络库 | C6 |
| **AC7** | 合成样例与基础测试：`tests/fixtures/synthetic/` 合成数据；`pytest` 退出 0、passed ≥3；测试覆盖 schema/ls-files/email；运行后工作区干净 | C7 |
| **AC8** | 当前生效文档更正（`CLAUDE.md`、`docs/development-plan.md`）：实际账号 `vincent-Lvys`/`42958499`、仓库 `vincent-Lvys/premise-trading-distill` public/main、旧候选 `DucklingDev`/`20486596` 作废更正说明、计划 v0.4 已确认（`开始吧`）、§7 勾选、无禁用残留 | C8-a/b/c；`DOC_ERRORS []` |
| **AC9** | 历史文档与只读语料边界：`docs/archive/` 3 份 sha256 不变；历史 5 份未改或仅更正；项目外语料 0 修改；`git ls-files` 无语料 | C9 |
| **AC10** | 仓库卫生、隐私与凭据安全：`git ls-files` 无 `data/`/`.env`/密钥/原始语料/含 `@` 文件名；全追踪文本个人邮箱 0、凭据/私钥形状 0 | C10；`HITS 0` |
| **AC11** | 迭代留痕与验收证据：ITER 9 字段实填无占位；≥4 个不同子 agent（合计 ≥5 个不同 agent）；QA 计划/报告/原始日志齐备；`docs/reviews/` ≥2 份（领域+合规）；Leader 逐条验收 AC1–AC11；无 tag/Release | C11-a/b/c；`ITER_ERRORS []`、`EVIDENCE_ERRORS []` |

## QA 测试报告摘要

（待独立测试/QA `qa-iter0` 完成后按报告与原始日志填写。）

## 独立审校结果

（待领域审校 `domain-review-iter0` 与引用/合规审校 `compliance-review-iter0` 完成后按报告填写。）

## Leader 逐条验收

（待 QA 报告与独立审校意见齐备后逐条对照冻结 AC 签字。）

## 失败 / 遗留

（待验收后据实填写。）

## 来源引用

- `CLAUDE.md` §3.1–§3.3、§5
- `docs/development-plan.md` §5（Iteration 0）、§8
- 用户 2026-12-28「开始吧」；用户 GitHub 授权与仓库创建记录（见「输入证据」）

## 产物路径

（待实现完成后按实际文件清单填写。）
