# REQ-20261228-00：Iteration 0 — 项目骨架 + 团队 + 评测骨架（ITER-20261228-00-iteration0）

- 需求 ID：`REQ-20261228-00-iteration0`
- 所属迭代：`ITER-20261228-00-iteration0`（代码/工程迭代）
- 日期：2026-12-28
- 作者：需求/产品角色 `req-author-iter0`（Leader 之外的非实现者子 agent）
- 独立测试/QA：`qa-iter0`（不参与实现；不改 `src/` 或知识资产）
- 独立审校：领域审校 `domain-review-iter0`、引用/合规审校 `compliance-review-iter0`（均不参与实现）
- 状态：**AC 已冻结（v1.1）**
- 适用范围：`/mnt/e/XinShenTrades/premise-trading-distill` 全部 Iteration 0 产物，以及 GitHub 远程仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`）
- 最高规则：`CLAUDE.md`；本需求与其冲突时，以用户当次明确指示与 `CLAUDE.md` 为准
- 冻结约束：本文件由需求/产品角色撰写并冻结；Leader 与构建角色不得修改 AC（`CLAUDE.md` §3.1/§3.2）；AC 变更只能按 §7 变更记录执行

**依据与溯源**：

- 用户 2026-12-28 回复「开始吧」：确认 `docs/development-plan.md` v0.4 并指示开始；用户此前确认 GitHub 登录账号 `vincent-Lvys` 并授权创建 public 仓库、指示「后续生成的代码都要上传到这上面去，新开一个项目」。
- 计划：`docs/development-plan.md` v0.4 §5 Iteration 0 行、§8（团队与留痕）、§9（确认项）；`CLAUDE.md` §1（绝对原则）、§2.2（引用格式）、§3（团队与迭代流程）、§4（Git/开源）、§5（目录结构）、§7（当前阶段与待办）。
- 立项记录：`docs/iterations/ITER-20261228-00-iteration0.md`（范围/范围外、角色、输入证据）；其中 2026-12-28 GitHub 授权核验：`gh auth status` / `gh api user` 返回登录账号 `vincent-Lvys`（GitHub ID `42958499`）；旧候选 `DucklingDev`（ID `20486596`）是另一个账号、非本项目账号、作废；远程仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`）；提交身份使用 GitHub noreply 地址。
- 模板参考：`docs/requirements/REQ-20261227-03-team-roles-github.md`（AC 表 + §5.1 可复制检查命令 + 验收方法 + 变更记录）。

---

## 1. 需求标识

| 字段 | 值 |
|---|---|
| 需求 ID | `REQ-20261228-00-iteration0` |
| 所属迭代 | `ITER-20261228-00-iteration0`（代码/工程迭代） |
| 日期 | 2026-12-28 |
| 作者（需求/产品角色） | `req-author-iter0`（非实现者子 agent，Leader 之外） |
| 独立测试/QA | `qa-iter0` |
| 独立审校 | `domain-review-iter0`（领域审校）、`compliance-review-iter0`（引用/合规审校） |
| 状态 | AC 已冻结（v1.1） |
| 开始授权 | 用户 2026-12-28「开始吧」确认计划 v0.4；用户已确认 GitHub 账号 `vincent-Lvys` 并授权创建/推送 public 仓库 |

---

## 2. 用户目标与来源映射

| 来源 | 要求 | 目标最终状态 | 对应 AC |
|---|---|---|---|
| 计划 §5 Iteration 0 行 + 用户「开始吧」 | Git 初始化、仓库骨架、CI；`pytest` 通过；`python evals/run_all.py --suite schema` 可跑；CI 绿灯 | Git 仓库 `main` 分支、远程 `vincent-Lvys/premise-trading-distill`、Conventional Commits + ITER 号 + noreply 身份；`.gitignore`/`LICENSE`/`README.md`/`CHANGELOG.md`/`pyproject.toml`/`.github/workflows/ci.yml`；推送并 CI 绿灯 | AC1、AC2、AC3 |
| 计划 §5 Iteration 0 行 + `CLAUDE.md` §3 | 正式团队角色落到 `.claude/agents/`（10 角色）；最小团队配置（≥5 个不同 agent 的代码迭代）可执行模板 | `.claude/agents/*.md` 覆盖 10 角色且职责/典型产出/硬边界齐全；`.claude/agents/README.md` 含最小团队配置模板 | AC4 |
| 计划 §5 Iteration 0 行 | 需求/测试目录与模板：`docs/requirements/`、`docs/testing/` | 两份 README 说明目录用途与模板（REQ/AC 模板、QA 测试计划/报告/原始日志规范） | AC5 |
| 计划 §5 Iteration 0 行 | 评测 schema 与空集可跑的 `run_all.py` | `evals/schema/`（case + suite JSON Schema）；`evals/run_all.py --suite schema` 无原始语料可跑、退出码 0、不读只读语料 | AC6 |
| 计划 §5 Iteration 0 行 | 合成样例占位与基础测试 | `tests/fixtures/synthetic/` 合成占位；`pytest` 通过；测试覆盖 schema 校验、无 `data/` 追踪、无个人邮箱 | AC7 |
| 用户 2026-12-28 授权结果 + ITER 输入证据 | `CLAUDE.md`、`docs/development-plan.md` 中 GitHub 候选账号/仓库 owner/计划「待用户确认」/仓库名表述更正为实际结果并留更正说明；`CLAUDE.md` §7 TODO 更新 | 两文件使用 `vincent-Lvys`（`42958499`）/`vincent-Lvys/premise-trading-distill`（public、`main`）；旧候选 `DucklingDev`（`20486596`）作废更正说明；计划已确认（「开始吧」）；§7 勾选 | AC8 |
| 计划 §5 Iteration 0 行 + `CLAUDE.md` §1.6/§1.7 | 历史留痕与只读语料边界；`docs/archive/` 不改；不得复制语料进仓库 | 归档 hash 不变；历史记录未改或仅末尾更正；项目外语料 0 修改；`git ls-files` 无语料文件 | AC9 |
| `CLAUDE.md` §1.7、§4 + 用户安全要求 | 不放个人邮箱、凭据、隐私；`data/` 不追踪；扫描 0 命中 | `git ls-files` 无 `data/`/`.env`/密钥/原始语料/个人数据；全仓库文本邮箱与凭据形状 0 命中 | AC10 |
| `CLAUDE.md` §3.1–§3.3 + ITER 立项 | 代码迭代最小团队配置 ≥5 个不同 agent、QA 独立于构建、Leader 不写实现/AC/不代签；QA 报告/原始日志入 `docs/testing/`，审校报告入 `docs/reviews/`，ITER 记录 9 字段实填 | ITER 9 字段实填；角色可区分且独立；QA 计划/报告/原始日志齐备；≥2 份独立审校报告；Leader 逐条验收 AC1–AC11；无 tag/Release | AC11 |

---

## 3. 范围 / 非目标

**范围（Iteration 0 交付物）**

1. Git 初始化（`main`、远程 `vincent-Lvys/premise-trading-distill`）、首个 commit（Conventional Commits + `[ITER-20261228-00-iteration0]`、GitHub noreply 身份）、推送、GitHub Actions CI 绿灯。
2. 骨架文件：`.gitignore`、`LICENSE`（代码 MIT；文档/知识卡 CC BY 4.0 说明）、`README.md`、`CHANGELOG.md`（Keep a Changelog，含 Iteration 0 条目）、`pyproject.toml`、`.github/workflows/ci.yml`（安装依赖、`pytest`、`python evals/run_all.py --suite schema`、`git ls-files` 卫生/隐私检查）。
3. 团队角色：`.claude/agents/*.md` 覆盖 10 个角色（Leader、需求/产品、知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师、测试/QA 工程师、领域审校、引用/合规审校、发布/运维），每个文件含角色职责、典型产出、硬边界；`.claude/agents/README.md` 含「最小团队配置（≥5 个不同 agent 的代码迭代）可执行模板」。
4. 需求/测试模板：`docs/requirements/README.md`、`docs/testing/README.md`。
5. 评测骨架：`evals/schema/`（评测用例 + 套件 JSON Schema）、`evals/run_all.py`（无原始语料可运行，支持 `--suite schema` 并退出码 0，不读只读语料）。
6. 合成样例与基础测试：`tests/fixtures/synthetic/` 合成交割单/记录占位（不含真实个人数据或语料原文）；`pytest` 通过且覆盖 schema 校验、仓库卫生（无 `data/` 追踪）、无个人邮箱。
7. 当前生效文档更正：`CLAUDE.md` 与 `docs/development-plan.md` 按实际授权结果更正 GitHub 账号/仓库/计划状态，并保留旧候选作废的更正说明；`CLAUDE.md` §7 TODO 更新。
8. 迭代留痕：`docs/testing/`（QA 测试计划、测试报告、原始日志）、`docs/reviews/`（领域审校 + 引用/合规审校报告）、`docs/iterations/ITER-20261228-00-iteration0.md`（9 字段实填、Leader 逐条验收）。

**非目标（本迭代不做）**

1. 不实施 Iteration 1–9 的内容：不做来源登记/语料审计/评测种子集、不做语料清洗、不建知识规则库、不做检索器/规则引擎/教学/复盘/交割单解析。
2. 不读取或改写只读语料（`/mnt/e/XinShenTrades/**` 除本项目目录外）；不把只读语料复制进仓库。
3. 不写入个人邮箱、真实姓名、密码/Token/Cookie、私钥或任何凭据；不把 `data/`、`data/cleaned/`、原始语料或隐私文件提交到 Git。
4. 不创建 tag / GitHub Release（v0.1.0 属 Iteration 9）；不删改 `docs/archive/`；历史迭代记录/REQ-03 正文不改（可选末尾追加更正说明）。
5. 不提供投资建议；README 等对外文本不得出现「稳赚」「保证胜率」类表述。

---

## 4. 角色与流程约束

1. **本迭代实际角色（满足 `CLAUDE.md` §3.3 代码迭代最小团队配置）**
   - Leader（统筹）：主会话 `team-lead`；立项、分工、组织 QA/审校、按冻结 AC 终验签字、维护迭代记录与 CHANGELOG；**不写本迭代产品实现、不撰写或修改 AC、不代签 QA/审校结论**。
   - 需求/产品：`req-author-iter0`（Leader 之外的非实现者子 agent）；撰写并冻结本 REQ 与 AC1–AC11、检查命令 C1–C11；不实现本迭代代码/产物。
   - 构建角色（3 名，均不签验收）：`build-core-iter0`（应用/后端兼发布/运维：Git、骨架、CI）、`build-roles-iter0`（知识工程师：角色定义、需求/测试 README、文档更正）、`build-eval-iter0`（检索/评测工程师：评测骨架、合成 fixture、基础测试）。
   - 独立测试/QA：`qa-iter0`；写测试计划、独立执行 C1–C11、保存原始日志到 `docs/testing/`、出测试报告；**不改 `src/` 或知识资产，不由构建角色兼任**。
   - 独立审校：`domain-review-iter0`（领域审校：小新神体系边界、是否混入其他体系、是否出现投资建议/收益承诺措辞）与 `compliance-review-iter0`（引用/合规审校：个人邮箱/凭据/隐私/版权、引用与来源、`git ls-files` 与扫描证据）；均不参与实现，报告入 `docs/reviews/`。
   - 计数：主会话 Leader 计 1 个 agent；子 agent 6 个（需求/产品 1、构建 3、QA 1、独立审校 2），合计 **7 个不同 agent**，满足「≥5 个不同 agent（主会话 Leader + 至少 4 个不同子 agent）」；同一 agent 不在同一迭代既实现又测试/审校。
2. **硬约束**
   - AC 由需求/产品先写并冻结；冻结后开发不得自行修改，变更只能走 §7 变更记录由需求/产品角色发布新版本。
   - QA 不得由任何构建角色兼任；开发自测只作 smoke，不算验收证据。
   - Leader 不写实现、不写 AC、不代签 QA/审校结论；只按冻结 AC + QA 报告 + 独立审校意见逐条签字。
   - 独立审校不参与实现；领域审校与引用/合规审校分别留痕（本迭代为 2 名独立 agent，各出 1 份报告）。
   - 验收结论必须可溯源：每条 AC 附命令 + 退出码 + 阈值/计数 + 证据路径（或人工核对记录），不接受「已通过」「审校通过」等无证据表述。
   - 不得伪造 CI 绿灯、不得用本地运行冒充 GitHub Actions 结果、不得把未通过项写成通过。

---

## 5. 冻结 AC 表

> **执行约定**：以下命令均在项目根目录 `/mnt/e/XinShenTrades/premise-trading-distill` 执行；命令块见 §5.1（C1–C11）。
> **前置条件**：QA 执行前须按 `README.md`/`pyproject.toml` 安装 dev 依赖使 `python3 -m pytest` 可用、确认 `gh` 已登录 `vincent-Lvys`、本地 `HEAD` 已推送且对应 CI run 已完成；最终验收以包含测试报告、审校报告与迭代记录的**最终 `HEAD`** 为准（QA 在最终提交前完成的检查须在最终提交后由 QA 复核 C1-c/C2-b，或由 Leader 终验复核并记录）。
> **扫描范围约定**：
> - 个人邮箱/凭据扫描（AC10）覆盖全部 git 追踪文本文件（含 `docs/archive/`、历史文档、本 REQ）。
> - 当前 GitHub 账号口径/DucklingDev 措辞检查（AC8）**仅**适用于 `CLAUDE.md` 与 `docs/development-plan.md`；`docs/archive/`、`docs/iterations/ITER-20261227-*`、`docs/requirements/REQ-20261227-03-*` 属历史留痕，允许保留旧候选 `DucklingDev` 作为历史记录或代码更正说明，不纳入 AC8 当前口径扫描。
> **判定人**：AC1–AC11 由独立测试/QA `qa-iter0` 逐条执行并记录原始证据；领域审校 `domain-review-iter0` 与引用/合规审校 `compliance-review-iter0` 独立复核并出报告；Leader `team-lead` 逐条终验签字（不代签 QA/审校结论）。

| AC 编号 | 验收标准（目标最终状态，可判定） | 检查方法 / 命令 | 阈值 | 证据路径 |
|---|---|---|---|---|
| **AC1** Git 初始化、远程与提交规范 | ① 根目录为 Git 仓库、当前分支 `main`；`origin` 指向 `github.com` 下的 `vincent-Lvys/premise-trading-distill`（SSH 或 HTTPS 等价形式，URL 含 `github.com` 与 `vincent-Lvys/premise-trading-distill`）；GitHub 仓库 `visibility=public`、默认分支 `main`；`gh api user` 为 `vincent-Lvys`（ID `42958499`）。② ≥1 个非 merge 提交；每个非 merge 提交 subject 符合 Conventional Commits（type ∈ feat/fix/docs/chore/ci/build/test/refactor/style/perf，可选 scope）且含 `[ITER-20261228-00-iteration0]`（根提交必须含）。③ 全部提交 author 与 committer 邮箱均为 GitHub noreply（`42958499+vincent-Lvys` 加 GitHub noreply 域），不得出现个人邮箱；提交身份 name 不得为个人真实姓名。④ 验收时 `git status --porcelain` 为空。⑤ 本地 `HEAD` 已推送：远程 `main` 最新 commit SHA = `git rev-parse HEAD`。 | §5.1 C1-a（分支/remote/repo/user）、C1-b（提交规范与 noreply 身份）、C1-c（工作区干净与已推送） | `true`；`main`；origin URL 同时含 `github.com` 与 `vincent-Lvys/premise-trading-distill`；`PUBLIC main`；`vincent-Lvys 42958499`；`COMMITS ≥ 1` 且 `ERRORS []`；`CLEAN`；`PUSHED` | `.git/`、`git log` 输出、`gh repo view`/`gh api` 输出；`docs/iterations/ITER-20261228-00-iteration0.md`「输入证据」「Leader 逐条验收」 |
| **AC2** CI 工作流与 Actions 绿灯 | ① `.github/workflows/ci.yml` 存在，触发含 `push`，步骤含：安装依赖（`pip install` 或 `uv` 安装 dev 依赖）、运行 `pytest`、运行 `python evals/run_all.py --suite schema`、基于 `git ls-files` 的仓库卫生/隐私检查（覆盖 `data/`、原始语料、个人邮箱/凭据）。② GitHub Actions 对最终 `HEAD` 存在已完成的 `ci.yml` run：`status=completed`、`conclusion=success`、`headSha` 等于 `git rev-parse HEAD`。③ 若 Actions 客观无法运行或未产生 run：须在 `docs/iterations/ITER-20261228-00-iteration0.md`「失败 / 遗留」如实记录原因与证据，AC2 记为不通过/遗留；不得伪造绿灯、不得用本地运行冒充 CI 结果。 | §5.1 C2-a（工作流文件与步骤关键词）、C2-b（`gh run list --workflow ci.yml` 按 `headSha` 匹配） | `CI_FILE_OK`；关键词 `push:`/`pytest`/`evals/run_all.py`/`--suite schema`/`ls-files` 5/5 OK 且 `OK_INSTALL`；`CI_GREEN True`（或如实记为不通过/遗留） | `.github/workflows/ci.yml`；`gh run list` 输出（含 run URL、headSha、conclusion）；ITER「失败 / 遗留」 |
| **AC3** 项目骨架文件 | ① `.gitignore` 覆盖 `data/`（含 `data/cleaned/`）、`.env`、`*.key`、`*.pem`、原始语料（`.mp4`/`.srt`/`.raw.txt` 或 `transcripts*`/`corpus*`）、缓存（`__pycache__/`、`.pytest_cache/`）、索引/派生库（`*.sqlite`/`*.db` 或 `index*`）、临时文件（`*.tmp`/`*.swp`/`*.bak`）、个人交割单（`trades*`/`ledger*`/`交割单` 等）；`git check-ignore` 验证 C3-a 列出的 11 个路径被忽略，且 `tests/fixtures/synthetic/x.csv`、`docs/testing/` 下测试计划与原始日志路径不被忽略。② `LICENSE` 为 MIT 全文（含 `MIT License` 与 `Permission is hereby granted`）；`CC BY 4.0`（文档/知识卡许可说明）出现在 `LICENSE*` 或 `README.md`。③ `README.md` 含：`premise-trading-distill` 简介、`v0` 与 `状态`（当前 v0 规划/完成状态）、`不构成投资建议`、`pytest`/`evals/run_all.py`/`--suite schema`/`CI` 安装测试说明、语料不入库声明（正则命中）。④ `CHANGELOG.md` 为 Keep a Changelog 风格（含 `Keep a Changelog`，含 `Unreleased` 或 `Added`/`新增` 标题），含 `ITER-20261228-00-iteration0` 的 Iteration 0 条目。⑤ `pyproject.toml` 可 TOML 解析：`[project]` 含 `name`、`requires-python`（≥3.10），dev 依赖含 `pytest`，含 `[tool.pytest]` 配置。 | §5.1 C3-a（`.gitignore` 行为）、C3-b（LICENSE/README/CHANGELOG 内容）、C3-c（`pyproject.toml` 解析） | `GITIGNORE_OK`；11 个 `IGNORED` 且 3 个 `OK_NOT_IGNORED`；LICENSE 2/2 + `OK_CC_BY`；README 关键词 9/9 + `OK_CORPUS_DISCLAIMER`；CHANGELOG 2/2 + `OK_CHANGELOG_STYLE`；pyproject `ERRORS []` | `.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml` 及命令输出 |
| **AC4** 团队角色定义与最小团队配置模板 | ① `.claude/agents/` 下 ≥10 个角色定义 `.md` 文件（`README.md` 不计入）；每个文件含一级标题 `# ...` 且标题包含对应角色名，正文均含「职责」「典型产出」「硬边界」三要素。② 10 个角色全部覆盖（H1）：Leader（统筹）、需求/产品、知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师、测试/QA 工程师、领域审校、引用/合规审校、发布/运维。③ `.claude/agents/README.md` 存在，含「最小团队配置」章节并给出可执行模板：表格数据行 ≥5（Leader + 需求/产品 + 构建 + 独立测试/QA + 独立审校），模板文字含 `至少 5 个不同 agent`、`不得兼任`（同一 agent 不得兼任构建与 QA/审校）、`Leader 不写实现`、`不代签`，并覆盖 `领域审校` 与 `引用/合规审校`。 | §5.1 C4-a（角色文件/覆盖率）、C4-b（README 模板章节与表格） | `AGENT_FILES ≥ 10`；`ROLES_OK 10/10`；`ERRORS []`；`TEMPLATE_ROWS ≥ 5`；模板关键词全部命中 | `.claude/agents/*.md`、`.claude/agents/README.md` |
| **AC5** 需求/测试目录与模板 | ① `docs/requirements/README.md` 存在且 ≥20 行，说明目录用途与 REQ/AC 模板要素：含 `REQ`、`AC`、`验收标准`、`阈值`、`证据路径`、`变更记录`、`模板`、`范围`。② `docs/testing/README.md` 存在且 ≥20 行，说明目录用途与 QA 测试计划/测试报告/原始日志规范：含 `测试计划`、`测试报告`、`原始日志`、`退出码`、`阈值`、`模板`、`独立`、`AC`、`docs/testing/`；写明 QA 独立于构建、不改 `src/` 或知识资产。③ 目录 `docs/requirements/`、`docs/testing/` 存在。 | §5.1 C5（存在性、行数、关键词） | 两文件存在且行数均 ≥20；req 关键词 8/8 OK；test 关键词 9/9 OK | `docs/requirements/README.md`、`docs/testing/README.md` |
| **AC6** 评测骨架 | ① `evals/schema/` 至少 2 个合法 JSON Schema 文件（`*.json`，可被 `json` 解析且含 `$schema`），文件名分别含 `case` 与 `suite`（覆盖评测用例与评测套件）。② `evals/run_all.py` 存在，源码含 `--suite`；在无原始语料、无 `data/` 的仓库状态下执行 `python3 evals/run_all.py --suite schema` 退出码 0，标准输出含 schema 自检信息（含 `schema` 字样）。③ `evals/run_all.py` 与 `evals/schema/*.json` 不含 `XinShenTrades` 语料路径；`evals/run_all.py` 不引用网络库（`requests`/`urllib`/`httpx`/`socket`）。 | §5.1 C6（schema 校验、源码扫描、实际运行） | `RUN_ALL_OK`；`SCHEMA_FILES ≥ 2` 且含 case+suite、`ERRORS []`；`--suite` 命中 ≥1；corpus ref 0 命中；network ref 0 命中；`EVAL_SCHEMA_EXIT=0` 且输出含 `schema` | `evals/schema/*.json`、`evals/run_all.py` 及运行输出 |
| **AC7** 合成样例与基础测试 | ① `tests/fixtures/synthetic/` 存在，含 ≥1 个合成数据文件（`.csv/.json/.jsonl/.yaml/.yml`）；内容为合成占位，不含真实个人交易数据、个人邮箱、语料原文或 `XinShenTrades`/`/mnt/e/` 路径字符串。② `python3 -m pytest -q` 退出码 0，passed ≥3、failed=0、error=0。③ 测试源码（`tests/**/*.py`）覆盖三类且各 ≥1 个文件命中：schema 校验（`schema`）、基于 `git ls-files` 的仓库卫生（无 `data/` 追踪）（`ls-files`）、个人邮箱扫描（`email` 或 `邮箱`）。④ 测试运行后 `git status --porcelain` 仍为空（缓存被 `.gitignore` 忽略）。 | §5.1 C7（fixture 检查、pytest 运行、测试关键词、工作区状态） | `ERRORS []` 且 `SYNTHETIC_FILES` 非空；`PYTEST_EXIT=0` 且输出 `passed ≥ 3`；`TESTS_WITH_schema`/`TESTS_WITH_ls-files`/`TESTS_WITH_email`（或 `邮箱`）均 ≥1；`CLEAN_AFTER_PYTEST` | `tests/fixtures/synthetic/`、`tests/`、pytest 输出 |
| **AC8** 当前生效文档更正 | ① `CLAUDE.md` 与 `docs/development-plan.md` 均反映实际授权结果：`vincent-Lvys`（ID `42958499`）、仓库 `vincent-Lvys/premise-trading-distill`（`public`、默认分支 `main`）、提交用 `noreply`；旧候选 `DucklingDev`（ID `20486596`）是另一账号、`作废`；含更正说明：原候选、新账号、更正日期 `2026-12-28`、原因（前序会话按本机 `Chrome` 浏览记录推测有误，实际以 `gh auth status` 与用户确认为准）；两文件均含 `已确认`。② 计划：首行含 `v0.4` 且不含 `待用户确认`；`- 状态：` 行含 `已确认` 且不含 `待用户确认`；文件含 `开始吧`（用户 2026-12-28 确认）。③ `CLAUDE.md` §7：「确认开发计划（v0.4）」为 `[x]` 且无未勾选残留；「Iteration 0」条目为 `[x]`。④ 残留清理（两文件）：含 `DucklingDev` 或 `候选账号` 的行必须同时含 `作废`/`旧候选`/`原候选`/`更正`/`非本项目` 之一；不得出现 `DucklingDev/premise-trading-distill`、`待用户确认计划`、`确认前不写产品代码`、`规划确认前阶段`、`账号与仓库 owner 均待`、`候选账号与名称待确认`，不得出现 `待用户(本人)?确认` 同时修饰 `开发计划`/`v0.4`/`账号`/`仓库`/`owner`/`许可证`/`可见性` 的行。⑤ `gh api user` 为 `vincent-Lvys 42958499`，与文档一致。 | §5.1 C8-a（文档关键词/残留扫描/§7 勾选）、C8-b（`gh api user`）、C8-c（§7 勾选打印人工核对） | `DOC_ERRORS []`；`vincent-Lvys 42958499` | `CLAUDE.md` §4/§7、`docs/development-plan.md` 头部/§8/§9、`gh api user` 输出、ITER 更正说明 |
| **AC9** 历史文档与只读语料边界 | ① `docs/archive/` 三份归档（v0.1/v0.2/v0.3）sha256 与冻结基线一致，未改。② 历史留痕 5 份（`ITER-20261227-00/01/02/03`、`REQ-20261227-03`）每份 sha256 与基线一致，或仅在末尾追加含 `更正` 的更正说明（原正文不改，审校人工复核）。③ 项目外 `/mnt/e/XinShenTrades/**` 自 2026-12-28 00:00 起被修改文件数 = 0。④ `git ls-files` 不含 `.mp4`/`.srt`/`.wav`/`.m4a`/`.mp3`/`.raw.txt`，不含 `transcripts*`/`discord*`/`notion*`/`cleaned/` 语料目录，不含 `XinShenTrades_课本`。 | §5.1 C9（archive hash、历史文件 hash/更正、find 时间窗、`git ls-files` 语料扫描） | archive `sha256sum -c` 3/3 OK；历史 5/5 为 `UNCHANGED` 或 `CORRECTION_APPENDED` 且 `ERRORS []`；find 输出 0 行；`OK no corpus tracked` | `docs/archive/`、历史文件 hash 输出、`find` 输出、`git ls-files` 输出 |
| **AC10** 仓库卫生、隐私与凭据安全 | ① `git ls-files` 不含 `data/`（含 `data/cleaned/`）、`.env*`、`*.key`、`*.pem`、`id_rsa*`/`id_ed25519*`、`cookies*`、`credentials*`/`secrets*`/`*token*` 文件、个人交割单、媒体/原始语料、含 `@` 的文件名。② 全部追踪文本文件：个人邮箱形状 0 命中（扫描排除 GitHub 公共 SSH 地址前缀与 GitHub noreply 域地址，二者非个人邮箱）；凭据/私钥形状（`ghp_`/`github_pat_`/`PRIVATE KEY`/`AKIA`/`sk-` 后接长串）0 命中。 | §5.1 C10（`git ls-files` 文件名扫描、追踪文本内容扫描） | `OK tracked names`；`SCANNED_FILES ≥ 1`；`HITS = 0` | `git ls-files` 输出、扫描输出 |
| **AC11** 迭代留痕与验收证据 | ① `docs/iterations/ITER-20261228-00-iteration0.md` 含并实填 9 字段：需求 ID 与 AC（引用 `REQ-20261228-00-iteration0`）、角色分配（参与角色）、输入证据、QA 测试报告摘要、独立审校结果、Leader 逐条验收、失败/遗留、来源引用、产物路径；无「待…回填/待独立测试/待独立审校/待实现完成后/待验收后据实填写/待 QA 报告」占位。② 角色与独立性：列出 Leader（`team-lead`）、需求/产品 `req-author-iter0`、≥1 个构建 `build-*-iter0`、独立测试/QA `qa-iter0`、领域审校 `domain-review-iter0`、引用/合规审校 `compliance-review-iter0`；不同子 agent ≥4（合计 ≥5 个不同 agent）；QA 与构建不同 agent；记录含 `不代签` 与独立性表述。③ QA 产物：`docs/testing/ITER-20261228-00-iteration0-test-plan.md` 与 `docs/testing/ITER-20261228-00-iteration0-test-report.md` 存在（各 ≥200 字节）且均含 `AC1`…`AC11`；报告含通过/不通过结论；`docs/testing/` 下至少 1 个原始日志文件（路径含 `ITER-20261228-00-iteration0` 且非 plan/report）总字节 ≥200。④ 独立审校：`docs/reviews/` 下 ≥2 份文件名含 `ITER-20261228-00` 的报告（领域审校 + 引用/合规审校），每份含结论，合计含 `领域` 与 `合规`。⑤ Leader 逐条验收覆盖 `AC1`…`AC11` 全部；`git tag -l` 为空（不创建 tag/Release）。 | §5.1 C11-a（ITER 字段/角色/占位/AC 覆盖）、C11-b（QA 与审校产物）、C11-c（tag） | `ITER_ERRORS []`；`EVIDENCE_ERRORS []`；`git tag -l` 0 行 | `docs/iterations/ITER-20261228-00-iteration0.md`、`docs/testing/`、`docs/reviews/`、`git tag -l` 输出 |

### 5.1 逐条检查命令（可直接复制执行）

> 前置：在项目根目录执行；QA 先按 `README.md` 安装 dev 依赖（使 `python3 -m pytest` 可用）并确认 remote 已推送；`gh` 已登录 `vincent-Lvys`。**最终验收以包含测试报告/审校报告/迭代记录的最终 `HEAD` 为准**：若 QA 执行时尚未提交最终文档，须在最终提交后复跑 C1-c、C2-b，并由 Leader 终验复核。

```bash
cd /mnt/e/XinShenTrades/premise-trading-distill

# ========== C1（AC1）==========
# C1-a 分支 / remote / 远程仓库可见性与默认分支 / GitHub 账号：
#   期望: true / main / URL 含 github.com 与 vincent-Lvys/premise-trading-distill / PUBLIC main / vincent-Lvys 42958499
git rev-parse --is-inside-work-tree
git rev-parse --abbrev-ref HEAD
git remote get-url origin
gh repo view vincent-Lvys/premise-trading-distill --json visibility,defaultBranchRef --jq '.visibility + " " + .defaultBranchRef.name'
gh api user --jq '.login + " " + (.id|tostring)'

# C1-b 提交规范 + noreply 身份：期望 COMMITS >= 1 且 ERRORS []
python3 - <<'PY'
import re, subprocess, sys
at = chr(64)
expected = '42958499+vincent-Lvys' + at + 'users.noreply.github.com'
fmt = '%H%x09%ae%x09%ce%x09%s'
out = subprocess.check_output(['git', 'log', '--no-merges', '--format=' + fmt], text=True, encoding='utf-8').strip()
rows = [l.split('\t', 3) for l in out.splitlines() if l]
errs = []
if not rows:
    errs.append('no commits')
pat = re.compile(r'^(feat|fix|docs|chore|ci|build|test|refactor|style|perf)(\([^)]+\))?: .*\[ITER-20261228-00-iteration0\]')
for sha, ae, ce, subj in rows:
    if ae != expected or ce != expected:
        errs.append(f'{sha[:7]} identity email mismatch')
    if not pat.match(subj):
        errs.append(f'{sha[:7]} subject not Conventional Commits + ITER tag: {subj}')
print('COMMITS', len(rows))
print('ERRORS', errs)
sys.exit(1 if errs else 0)
PY

# C1-c 工作区干净 + 已推送：期望 CLEAN 与 PUSHED；打印提交 author/committer name 供人工核对非个人真实姓名
test -z "$(git status --porcelain)" && echo CLEAN || { echo DIRTY; git status --porcelain; }
LOCAL=$(git rev-parse HEAD)
REMOTE=$(gh api repos/vincent-Lvys/premise-trading-distill/commits/main --jq .sha)
[ "$LOCAL" = "$REMOTE" ] && echo "PUSHED $LOCAL" || echo "NOT_PUSHED local=$LOCAL remote=$REMOTE"
git log --format='%an | %cn' | sort -u

# ========== C2（AC2）==========
# C2-a CI 工作流文件与步骤：期望 CI_FILE_OK；5 个关键词 OK；OK_INSTALL
test -f .github/workflows/ci.yml && echo CI_FILE_OK
for k in 'push:' 'pytest' 'evals/run_all.py' '--suite schema' 'ls-files'; do
  if grep -qF -- "$k" .github/workflows/ci.yml; then echo "OK  $k"; else echo "MISSING  $k"; fi
done
grep -qE 'pip3? install|uv sync|uv pip install' .github/workflows/ci.yml && echo OK_INSTALL || echo MISSING_INSTALL

# C2-b Actions 对最终 HEAD 的 run：期望 CI_GREEN True（若 Actions 客观不可用，如实记录为不通过/遗留）
python3 - <<'PY'
import json, subprocess, sys
head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True, encoding='utf-8').strip()
out = subprocess.check_output(['gh', 'run', 'list', '--repo', 'vincent-Lvys/premise-trading-distill', '--workflow', 'ci.yml', '--limit', '30', '--json', 'conclusion,headSha,status,databaseId,url,headBranch'], text=True, encoding='utf-8')
runs = json.loads(out)
match = [r for r in runs if r.get('headSha') == head]
ok = any(r.get('status') == 'completed' and r.get('conclusion') == 'success' for r in match)
print('HEAD', head)
print('RUNS_FOR_HEAD', match)
print('CI_GREEN', ok)
sys.exit(0 if ok else 1)
PY

# ========== C3（AC3）==========
# C3-a .gitignore 行为：期望 GITIGNORE_OK；11 个 IGNORED；3 个 OK_NOT_IGNORED
test -f .gitignore && echo GITIGNORE_OK
for p in data/x data/cleaned/x.jsonl data/trades.csv data/index.sqlite data/raw.mp4 .env x.key x.pem __pycache__/x.pyc .pytest_cache/x x.tmp; do
  if git check-ignore -q "$p"; then echo "IGNORED  $p"; else echo "NOT_IGNORED  $p"; fi
done
for p in tests/fixtures/synthetic/x.csv docs/testing/ITER-20261228-00-iteration0-test-plan.md docs/testing/ITER-20261228-00-iteration0-raw/command.log; do
  if git check-ignore -q "$p"; then echo "BAD_IGNORED  $p"; else echo "OK_NOT_IGNORED  $p"; fi
done

# C3-b LICENSE / README / CHANGELOG：期望全部 OK
for k in 'MIT License' 'Permission is hereby granted'; do grep -qF -- "$k" LICENSE && echo "OK LICENSE $k" || echo "MISSING LICENSE $k"; done
grep -lF 'CC BY 4.0' LICENSE* README.md 2>/dev/null | head -1 | grep -q . && echo OK_CC_BY || echo MISSING_CC_BY
for k in 'premise-trading-distill' 'v0' '状态' '不构成投资建议' 'pytest' 'evals/run_all.py' '--suite schema' 'CI' '语料'; do grep -qF -- "$k" README.md && echo "OK README $k" || echo "MISSING README $k"; done
grep -qE '(不入库|不提交|不包含|不收录|不进入).*语料|语料.*(不入库|不提交|不包含|不收录|不进入)' README.md && echo OK_CORPUS_DISCLAIMER || echo MISSING_CORPUS_DISCLAIMER
for k in 'Keep a Changelog' 'ITER-20261228-00-iteration0'; do grep -qF -- "$k" CHANGELOG.md && echo "OK CHANGELOG $k" || echo "MISSING CHANGELOG $k"; done
grep -qE '^## \[?Unreleased\]?|^### (Added|新增)' CHANGELOG.md && echo OK_CHANGELOG_STYLE || echo MISSING_CHANGELOG_STYLE

# C3-c pyproject.toml 解析：期望 ERRORS []
python3 - <<'PY'
import re, sys, tomllib
from pathlib import Path
errs = []
try:
    d = tomllib.loads(Path('pyproject.toml').read_text(encoding='utf-8'))
except Exception as e:
    print('TOML_ERROR', e); sys.exit(1)
proj = d.get('project', {})
if not proj.get('name'): errs.append('project.name')
rp = str(proj.get('requires-python', ''))
if not re.search(r'3\.(1[0-9])', rp): errs.append('requires-python >= 3.10: ' + rp)
deps = []
for v in (proj.get('optional-dependencies') or {}).values():
    deps += list(v)
for v in (d.get('dependency-groups') or {}).values():
    if isinstance(v, list): deps += v
if not any('pytest' in str(x) for x in deps): errs.append('pytest dev dependency')
if 'pytest' not in (d.get('tool') or {}): errs.append('[tool.pytest.ini_options]')
print('NAME', proj.get('name'))
print('REQUIRES_PYTHON', rp)
print('PYTEST_DEPS', [str(x) for x in deps if 'pytest' in str(x)])
print('ERRORS', errs)
sys.exit(1 if errs else 0)
PY

# ========== C4（AC4）==========
# C4-a 角色文件与 10 角色覆盖：期望 AGENT_FILES >= 10；ROLES_OK 10 /10；ERRORS []
python3 - <<'PY'
import re, sys
from pathlib import Path
d = Path('.claude/agents')
files = sorted(p for p in d.glob('*.md') if p.name.lower() != 'readme.md') if d.is_dir() else []
roles = ['Leader', '需求/产品', '知识工程师', '检索/评测工程师', '应用/后端工程师', '前端/报告工程师', '测试/QA', '领域审校', '引用/合规审校', '发布/运维']
errs = []
if len(files) < 10: errs.append(f'agent files {len(files)} < 10')
h1 = {}
for p in files:
    t = p.read_text(encoding='utf-8')
    m = re.search(r'^#\s+(.+)$', t, re.M)
    h1[p.name] = m.group(1).strip() if m else ''
    if not m: errs.append(f'{p.name} no H1')
    for k in ['职责', '典型产出', '硬边界']:
        if k not in t: errs.append(f'{p.name} missing {k}')
covered = 0
for r in roles:
    hits = [name for name, h in h1.items() if r in h]
    if hits:
        covered += 1
        print('ROLE', r, '->', hits)
    else:
        errs.append('role not in any H1: ' + r)
print('AGENT_FILES', len(files))
print('ROLES_OK', covered, '/10')
print('ERRORS', errs)
sys.exit(1 if errs else 0)
PY

# C4-b 最小团队配置模板：期望 TEMPLATE_ROWS >= 5；ERRORS []
python3 - <<'PY'
import re, sys
from pathlib import Path
p = Path('.claude/agents/README.md')
if not p.exists():
    print('MISSING .claude/agents/README.md'); sys.exit(1)
t = p.read_text(encoding='utf-8')
lines = t.splitlines()
start = None; lvl = 0
for i, l in enumerate(lines):
    m = re.match(r'^(#{1,6})\s', l)
    if m and '最小团队配置' in l:
        start = i; lvl = len(m.group(1)); break
errs = []
if start is None:
    errs.append('no 最小团队配置 heading'); section = t
else:
    end = len(lines)
    for j in range(start + 1, len(lines)):
        m = re.match(r'^(#{1,6})\s', lines[j])
        if m and len(m.group(1)) <= lvl:
            end = j; break
    section = '\n'.join(lines[start:end])
rows = [l.strip() for l in section.splitlines() if l.strip().startswith('|')]
rows = [l for l in rows if not re.match(r'^\|[\s:|-]+\|?$', l)]
data_rows = len(rows) - 1 if rows else 0
if data_rows < 5: errs.append(f'template table data rows {data_rows} < 5')
for k in ['至少 5 个不同 agent', 'Leader', '需求/产品', '构建', '测试/QA', '独立审校', '领域审校', '引用/合规审校', '不得兼任', 'Leader 不写实现', '不代签']:
    if k not in section: errs.append('missing ' + k)
print('TEMPLATE_ROWS', data_rows)
print('ERRORS', errs)
sys.exit(1 if errs else 0)
PY

# ========== C5（AC5）==========
# 期望: 两文件 EXISTS 且行数 >= 20；req 关键词 8/8 OK；test 关键词 9/9 OK
for f in docs/requirements/README.md docs/testing/README.md; do
  if test -f "$f"; then echo "EXISTS $f $(wc -l < "$f") lines"; else echo "MISSING $f"; fi
done
for k in 'REQ' 'AC' '验收标准' '阈值' '证据路径' '变更记录' '模板' '范围'; do grep -qF -- "$k" docs/requirements/README.md && echo "OK req $k" || echo "MISSING req $k"; done
for k in '测试计划' '测试报告' '原始日志' '退出码' '阈值' '模板' '独立' 'AC' 'docs/testing/'; do grep -qF -- "$k" docs/testing/README.md && echo "OK test $k" || echo "MISSING test $k"; done

# ========== C6（AC6）==========
# 期望: RUN_ALL_OK；SCHEMA_FILES >= 2 且含 case+suite；ERRORS []；corpus/network 0 命中；EVAL_SCHEMA_EXIT=0 且输出含 schema
test -f evals/run_all.py && echo RUN_ALL_OK
python3 - <<'PY'
import json, sys
from pathlib import Path
d = Path('evals/schema')
files = sorted(d.glob('*.json')) if d.is_dir() else []
errs = []
if len(files) < 2: errs.append(f'schema json files {len(files)} < 2')
names = [p.name.lower() for p in files]
if not any('case' in n for n in names): errs.append('no case schema')
if not any('suite' in n for n in names): errs.append('no suite schema')
for p in files:
    try:
        j = json.loads(p.read_text(encoding='utf-8'))
    except Exception as e:
        errs.append(f'{p.name} invalid json: {e}'); continue
    if '$schema' not in j: errs.append(f'{p.name} missing $schema')
print('SCHEMA_FILES', [p.name for p in files])
print('ERRORS', errs)
sys.exit(1 if errs else 0)
PY
grep -nF -- '--suite' evals/run_all.py | head -3
grep -rnF 'XinShenTrades' evals/run_all.py evals/schema || echo "OK no corpus ref"
grep -nE '\b(requests|urllib|httpx|socket)\b' evals/run_all.py || echo "OK no network import"
python3 evals/run_all.py --suite schema; echo "EVAL_SCHEMA_EXIT=$?"

# ========== C7（AC7）==========
# 期望: SYNTHETIC_FILES 非空且 ERRORS []；PYTEST_EXIT=0 且 passed >= 3；三类测试关键词均 >= 1；CLEAN_AFTER_PYTEST
python3 - <<'PY'
import sys
from pathlib import Path
d = Path('tests/fixtures/synthetic')
files = [p for p in d.rglob('*') if p.is_file()] if d.is_dir() else []
data = [p for p in files if p.suffix.lower() in {'.csv', '.json', '.jsonl', '.yaml', '.yml'}]
errs = []
if not d.is_dir(): errs.append('synthetic dir missing')
if not data: errs.append('no synthetic data file')
for p in files:
    t = p.read_text(encoding='utf-8', errors='ignore')
    if 'XinShenTrades' in t or '/mnt/e/' in t:
        errs.append('corpus path ref: ' + str(p))
print('SYNTHETIC_FILES', [str(p.relative_to(d)) for p in files])
print('ERRORS', errs)
sys.exit(1 if errs else 0)
PY
python3 -m pytest -q; echo "PYTEST_EXIT=$?"
for k in schema ls-files email 邮箱; do
  n=$(grep -rli -- "$k" tests --include='*.py' 2>/dev/null | wc -l)
  echo "TESTS_WITH_$k=$n"
done
test -z "$(git status --porcelain)" && echo CLEAN_AFTER_PYTEST || { echo DIRTY_AFTER_PYTEST; git status --porcelain; }

# ========== C8（AC8）==========
# C8-a 文档更正与残留扫描：期望 DOC_ERRORS []
python3 - <<'PY'
import re, sys
from pathlib import Path
files = ['CLAUDE.md', 'docs/development-plan.md']
need = ['vincent-Lvys', '42958499', 'DucklingDev', '20486596', '作废', '更正', 'Chrome', '浏览记录', '2026-12-28', 'gh auth status', 'premise-trading-distill', 'public', '默认分支', 'noreply', '已确认']
markers = ['作废', '旧候选', '原候选', '更正', '非本项目']
forbidden = [r'DucklingDev/premise-trading-distill', r'待用户确认计划', r'确认前不写产品代码', r'规划确认前阶段', r'账号与仓库\s*owner\s*均待', r'候选账号与名称待确认']
errs = []
texts = {}
for f in files:
    t = Path(f).read_text(encoding='utf-8'); texts[f] = t
    for k in need:
        if k not in t: errs.append(f'{f} missing keyword: {k}')
    for i, line in enumerate(t.splitlines(), 1):
        if 'DucklingDev' in line or '候选账号' in line:
            if not any(m in line for m in markers):
                errs.append(f'{f}:{i} candidate mention without correction marker')
        for pat in forbidden:
            if re.search(pat, line): errs.append(f'{f}:{i} forbidden: {pat}')
        if re.search(r'待用户(本人)?确认', line) and re.search(r'开发计划|v0\.4|账号|仓库|owner|许可证|可见性', line):
            errs.append(f'{f}:{i} pending confirmation wording')
plan_lines = texts['docs/development-plan.md'].splitlines()
if 'v0.4' not in plan_lines[0] or '待用户确认' in plan_lines[0]:
    errs.append('plan first line wrong')
status = [l for l in plan_lines if l.strip().startswith('- 状态：')]
if not status or '已确认' not in status[0] or '待用户确认' in status[0]:
    errs.append('plan status line wrong')
if '开始吧' not in texts['docs/development-plan.md']:
    errs.append('plan missing 开始吧')
claude = texts['CLAUDE.md']
m = re.search(r'^##\s+7\..*?$(.*?)(?=^##\s+\d+\.|\Z)', claude, re.M | re.S)
sec7 = m.group(1) if m else ''
if not sec7:
    errs.append('CLAUDE.md §7 not found')
else:
    if not re.search(r'^- \[x\].*(确认.*v0\.4|v0\.4.*确认)', sec7, re.M): errs.append('§7 plan confirmation not [x]')
    if re.search(r'^- \[ \].*(确认.*计划|用户确认开发计划)', sec7, re.M): errs.append('§7 plan confirmation still unchecked')
    if not re.search(r'^- \[x\].*Iteration 0', sec7, re.M): errs.append('§7 Iteration 0 not [x]')
print('DOC_ERRORS', errs)
sys.exit(1 if errs else 0)
PY

# C8-b 实际 GitHub 账号：期望 vincent-Lvys 42958499
gh api user --jq '.login + " " + (.id|tostring)'

# C8-c CLAUDE.md §7 勾选打印（人工核对）
awk '/^## 7\. /{f=1} f' CLAUDE.md | grep -nE '^- \[[ x]\]'

# ========== C9（AC9）==========
# 期望: 3 个 archive OK；历史 5/5 UNCHANGED 或 CORRECTION_APPENDED 且 ERRORS []；find 0 行；OK no corpus tracked
sha256sum -c <<'EOF'
d8cbf8d2cd31ec3963acd7eea75a37429f9673640a1b94896e83e11964a28f23  docs/archive/development-plan-v0.1.md
0eaede3bed7d117b6f02491c09cd868804f869d1b0ff6836561176484387f400  docs/archive/development-plan-v0.2.md
f234a572555af97109fe02be80e0f67598d633310bcb09761510c44493629e30  docs/archive/development-plan-v0.3.md
EOF
python3 - <<'PY'
import hashlib, sys
from pathlib import Path
base = {
 'docs/iterations/ITER-20261227-00-planning.md': '622c9f2df662d87e5d7678397d52bced27dcc9aee03e58baa0483e0522c8f406',
 'docs/iterations/ITER-20261227-01-plan-v0.2.md': '82a1de40bab15f3ff01111ee0fd51a1254aba63b7e42ffc311f6ac0dba4a88c7',
 'docs/iterations/ITER-20261227-02-corpus-cleaning-plan.md': 'a3210bb25e10a94bdd6ea60a4b45ef1be540ada6a116c40a84b713dda4ed2ee1',
 'docs/iterations/ITER-20261227-03-team-roles-github.md': 'a0911df0ed09e75b15ac8408295c58abb388760e3398c4997612df62793ce35f',
 'docs/requirements/REQ-20261227-03-team-roles-github.md': '4f2fac9e82d5ffe2696ab04adca679be8585c642475d4bf64d6c27d67cf6069a',
}
errs = []
for f, h in base.items():
    cur = hashlib.sha256(Path(f).read_bytes()).hexdigest()
    if cur == h:
        print('UNCHANGED', f)
    else:
        t = Path(f).read_text(encoding='utf-8')
        if '更正' in t:
            print('CORRECTION_APPENDED', f)
        else:
            errs.append(f'{f} changed without 更正 note')
print('ERRORS', errs)
sys.exit(1 if errs else 0)
PY
find /mnt/e/XinShenTrades -type f -newermt '2026-12-28 00:00' -not -path '/mnt/e/XinShenTrades/premise-trading-distill/*' -print
echo "--- corpus-above (expected 0 lines) ---"
git ls-files | grep -Ei '(^|/)(data|transcripts|transcripts_fixed|transcripts_zh|discord|notion|cleaned)/|\.(mp4|srt|wav|m4a|mp3)$|\.raw\.txt$|XinShenTrades_课本' || echo "OK no corpus tracked"

# ========== C10（AC10）==========
# 期望: OK tracked names；SCANNED_FILES >= 1；HITS 0
git ls-files | grep -Ei '(^|/)data(/|$)|(^|/)(\.env|.*\.key|.*\.pem|id_rsa.*|id_ed25519.*|cookies?.*|credentials?.*|secrets?\.(json|ya?ml)|.*token.*)(/|$)|\.(mp4|srt|wav|m4a|mp3)$|\.raw\.txt$|(^|/)(transcripts|transcripts_fixed|transcripts_zh|discord|notion|corpus)/|@' || echo "OK tracked names"
python3 - <<'PY'
import re, subprocess, sys
files = subprocess.check_output(['git', 'ls-files'], text=True, encoding='utf-8').splitlines()
email = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
cred = re.compile(r'ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]+PRIVATE KEY-----|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{20,}')
allowed = {'git' + chr(64) + 'github.com'}
hits = []
for f in files:
    try:
        t = open(f, 'r', encoding='utf-8').read()
    except Exception:
        continue
    for i, line in enumerate(t.splitlines(), 1):
        for m in email.finditer(line):
            addr = m.group(0)
            if addr in allowed or addr.endswith('users.noreply.github.com'):
                continue
            hits.append(f'{f}:{i}:EMAIL')
        if cred.search(line): hits.append(f'{f}:{i}:CRED')
print('SCANNED_FILES', len(files))
print('HITS', len(hits))
print('\n'.join(hits[:20]))
sys.exit(1 if hits else 0)
PY

# ========== C11（AC11）==========
# C11-a 迭代记录 9 字段 / 角色 / 占位 / AC 覆盖：期望 ITER_ERRORS []
python3 - <<'PY'
import re, sys
from pathlib import Path
p = Path('docs/iterations/ITER-20261228-00-iteration0.md')
t = p.read_text(encoding='utf-8')
errs = []
fields = {
 '需求 ID 与 AC': r'REQ-20261228-00-iteration0',
 '角色分配': r'参与角色|角色分配',
 '输入证据': r'输入证据',
 'QA 测试报告摘要': r'QA 测试报告摘要',
 '独立审校结果': r'独立审校结果',
 'Leader 逐条验收': r'Leader 逐条验收',
 '失败/遗留': r'失败\s*/\s*遗留',
 '来源引用': r'来源引用',
 '产物路径': r'产物路径',
}
for name, pat in fields.items():
    if not re.search(pat, t): errs.append('missing field: ' + name)
for a in ['req-author-iter0', 'qa-iter0', 'domain-review-iter0', 'compliance-review-iter0']:
    if a not in t: errs.append('missing agent: ' + a)
builds = sorted(set(re.findall(r'build-[a-z0-9-]+', t)))
if not builds: errs.append('missing build agent')
subs = set(re.findall(r'[a-z][a-z0-9-]*-iter0', t))
if len(subs) < 4: errs.append(f'distinct sub-agents {len(subs)} < 4: {sorted(subs)}')
if 'qa-iter0' in builds: errs.append('qa is build')
if not re.search(r'不代签', t): errs.append('missing 不代签')
if not re.search(r'独立', t): errs.append('missing 独立')
for pat in [r'待.*回填', r'待独立测试', r'待独立审校', r'待实现完成后', r'待验收后据实填写', r'待 QA 报告']:
    if re.search(pat, t): errs.append('placeholder left: ' + pat)
missing_ac = [f'AC{i}' for i in range(1, 12) if f'AC{i}' not in t]
if missing_ac: errs.append('missing AC: ' + ','.join(missing_ac))
print('SUB_AGENTS', sorted(subs))
print('BUILDS', builds)
print('ITER_ERRORS', errs)
sys.exit(1 if errs else 0)
PY

# C11-b QA 产物与独立审校报告：期望 EVIDENCE_ERRORS []
python3 - <<'PY'
import re, sys
from pathlib import Path
errs = []
tp = Path('docs/testing/ITER-20261228-00-iteration0-test-plan.md')
tr = Path('docs/testing/ITER-20261228-00-iteration0-test-report.md')
for p, name in ((tp, 'test plan'), (tr, 'test report')):
    if not p.exists() or p.stat().st_size < 200:
        errs.append(name + ' missing/short')
    else:
        t = p.read_text(encoding='utf-8')
        missing = [f'AC{i}' for i in range(1, 12) if f'AC{i}' not in t]
        if missing: errs.append(name + ' missing ACs: ' + ','.join(missing))
if tr.exists() and not re.search(r'通过|不通过|PASS|FAIL', tr.read_text(encoding='utf-8')):
    errs.append('test report lacks verdict')
raw = []
if Path('docs/testing').is_dir():
    for p in Path('docs/testing').rglob('*'):
        if p.is_file() and 'ITER-20261228-00-iteration0' in str(p) and p.name not in (tp.name, tr.name):
            raw.append(p)
raw_bytes = sum(p.stat().st_size for p in raw)
if not raw or raw_bytes < 200:
    errs.append(f'raw logs missing/short: files={len(raw)} bytes={raw_bytes}')
reviews = [p for p in Path('docs/reviews').glob('*ITER-20261228-00*.md')] if Path('docs/reviews').is_dir() else []
if len(reviews) < 2:
    errs.append(f'review files {len(reviews)} < 2')
rev_text = '\n'.join(p.read_text(encoding='utf-8') for p in reviews)
for k in ['结论', '领域', '合规']:
    if k not in rev_text: errs.append('reviews missing keyword: ' + k)
for p in reviews:
    if not re.search(r'通过|不通过|驳回', p.read_text(encoding='utf-8')):
        errs.append(p.name + ' lacks verdict')
print('RAW_LOG_FILES', [str(p) for p in raw])
print('REVIEW_FILES', [p.name for p in reviews])
print('EVIDENCE_ERRORS', errs)
sys.exit(1 if errs else 0)
PY

# C11-c 不创建 tag/Release：期望 0 行
git tag -l
```

---

## 6. 验收方法

1. **责任链**
   - 需求/产品 `req-author-iter0`：撰写并冻结本需求（v1.1）与 AC1–AC11、C1–C11；验收过程中不改写 AC 文本。
   - Leader `team-lead`：组织构建、确认最终提交并推送、组织 QA 与独立审校；**不写本迭代实现、不写 AC、不代签 QA/审校结论**；按冻结 AC + QA 测试报告 + 独立审校意见逐条对照签字，回填 `docs/iterations/ITER-20261228-00-iteration0.md`「Leader 逐条验收」与「失败 / 遗留」，去掉占位。
   - 构建角色 `build-core-iter0`、`build-roles-iter0`、`build-eval-iter0`：按分工实现并做 smoke 自测（自测只作提交前提，不算验收证据，不得自签验收）。
   - 独立测试/QA `qa-iter0`：先写 `docs/testing/ITER-20261228-00-iteration0-test-plan.md`；在最终提交/推送后独立执行 C1–C11，保存命令、退出码与原始输出到 `docs/testing/`（原始日志路径须含 `ITER-20261228-00-iteration0`）；出具 `docs/testing/ITER-20261228-00-iteration0-test-report.md`，对 AC1–AC11 逐条给出通过/不通过与证据位置；**不得修改 `src/` 或知识资产**；发现缺陷交构建修复后全量复测。
   - 领域审校 `domain-review-iter0`：独立核对是否守住小新神体系边界（本迭代为骨架，重点：README/角色模板/示例是否混入 Keyshotvv/温温/通用 ICT 口径、是否出现投资建议或收益承诺、是否把未实现能力写成已实现），出 `docs/reviews/` 报告（含结论、证据、日期）。
   - 引用/合规审校 `compliance-review-iter0`：独立核对个人邮箱/凭据/隐私/版权/投资建议措辞、来源与引用、`git ls-files` 与全仓库扫描、`data/` 未追踪、历史文档处理，出 `docs/reviews/` 报告（含结论、证据、日期）。
   - 两位审校均未参与实现；Leader 不代签。
2. **判定规则**
   - 单条 AC 内全部子检查（命令 + 阈值 + 人工核对项）满足才判「通过」；任一子项不满足即「不通过」。
   - AC1–AC11 全部通过（11/11 = 100%）且无未关闭的失败/遗留项，方视为本迭代验收通过。
   - 任一条不通过 → 回退修复（修复者不得改动 AC 文本）→ QA 全量复测 → 相关审校复核 → Leader 重新逐条验收，直至 11/11 通过；失败/遗留写入 ITER「失败 / 遗留」，未关闭不得声称验收通过。
   - **CI 客观限制**：若 GitHub Actions 客观无法运行或未产生对应 run，AC2 不得记为通过，须在 ITER「失败 / 遗留」如实记录原因与证据（如 run 列表为空、Actions 报错）；不得伪造绿灯、不得以本地 `pytest`/`evals` 结果替代 CI 结论；Leader 不得把本迭代汇报为全部通过。
   - 验收中发现 AC 本身缺陷（不可判定、自相矛盾、与用户当次指示冲突）：由需求/产品角色按 §7 修订版本（v1.1…）并重新冻结，随后全量复审；不得在验收记录中口头放宽阈值。
3. **证据要求**
   - 每条 AC 须附：命令 + 退出码 + 阈值/计数（或人工核对记录：核对人、日期、逐项结论、文件行号）+ 证据路径。
   - QA 原始日志须包含完整命令与其退出码/输出；测试报告须逐条对应 AC1–AC11。
   - 不接受「已检查」「审校通过」「基本满足」等无证据表述；阈值以本表为准，不得口头放宽或跳项。
4. **扫描范围与时间窗**
   - 个人邮箱/凭据扫描（AC10）覆盖全部 git 追踪文本文件（含 `docs/archive/`、历史文档、本 REQ）。
   - 当前 GitHub 账号/DucklingDev 措辞检查（AC8）仅限 `CLAUDE.md` 与 `docs/development-plan.md`；`docs/archive/`、`docs/iterations/ITER-20261227-*`、`docs/requirements/REQ-20261227-03-*` 属历史留痕，允许保留旧候选 `DucklingDev` 作为历史记录或更正说明，不纳入 AC8 当前口径扫描。
   - 只读语料时间窗：`/mnt/e/XinShenTrades` 项目外文件在 2026-12-28 00:00 后被修改数应为 0（AC 冻结前只读核验为 0）；若出现非零命中，须逐条定位并在 ITER 说明是否为本迭代造成。
   - GitHub / CI 检查前 QA 须确认 `HEAD` 已推送、对应 run 已完成；进行中的 run 不计为成功。若 QA 在最终文档提交前已执行检查，最终提交后须由 QA 复跑 C1-c/C2-b 或由 Leader 终验复核并把结果记入 ITER。
5. **与用户确认的关系**
   - 本迭代已获用户 2026-12-28「开始吧」授权开始；用户已确认 GitHub 登录账号 `vincent-Lvys`（ID `42958499`）并授权创建/推送 public 仓库 `vincent-Lvys/premise-trading-distill`；旧候选 `DucklingDev`（ID `20486596`）作废（以 `gh auth status`/`gh api user` 与用户确认为准）。
   - 本 AC 仅覆盖 Iteration 0 范围；验收通过不替代用户对 Iteration 1+ 的确认，也不改变后续待用户确认项（样例交割单、首批测试区间、A+ 检查表 v0 等）；不改变「不提供投资建议」边界。
6. **复审触发**
   - 独立审校、QA 或 Leader 任一方发现任一条不通过即触发回退与复测；复审结论同样写入 ITER 与审校报告。

---

## 7. 变更记录

| 版本 | 日期 | 修改人角色 | 变更内容 | 原因 |
|---|---|---|---|---|
| v1.0 | 2026-12-28 | 需求/产品角色 `req-author-iter0` | 首次撰写并冻结 AC1–AC11 及检查命令 C1–C11（11 组） | 依据用户 2026-12-28「开始吧」确认、计划 v0.4 §5 Iteration 0 行与 `ITER-20261228-00-iteration0.md` 立项记录，作为 Iteration 0 的冻结 AC |
| v1.1 | 2026-12-28 | 需求/产品角色 `req-author-iter0` | 仅修正 AC3 路径计数口径：AC3 验收标准与阈值、§5.1 C3-a 注释中的「12 个路径 / 12 个 `IGNORED`」统一为 C3-a 实际检查的 11 个路径（11 个 `IGNORED` + 3 个 `OK_NOT_IGNORED`）；未改 C3-a 路径列表与其他 AC；同步冻结状态为 v1.1（头部、§1、§6） | 核阅发现 AC3 文字计数与 C3-a 命令列表（11 条路径）不一致，属撰写口径笔误；构建角色按 C3-a 实跑为 11 个 `IGNORED`、3 个 `OK_NOT_IGNORED`，故只对齐文档口径、不新增实现检查要求 |

- AC 冻结后，任何修改只能由**需求/产品角色**执行并在此表记录：版本号 + 日期 + 原因 + 修改内容；构建角色与 Leader 不得自行修改 AC（`CLAUDE.md` §3.1/§3.2）。
- 若验收中发现 AC 本身有缺陷（无法判定、自相矛盾、与用户当次指示冲突），由独立审校提出、需求/产品角色修订版本（v1.1…）并重新冻结，随后按新版本全量复审；不得在验收记录中口头放宽阈值。
- 需求变更若影响范围或文档结构，Leader 须同步更新 `docs/iterations/ITER-20261228-00-iteration0.md`，并在复审中复核。
