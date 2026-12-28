# ITER-20261228-00：Iteration 0 — 项目骨架 + 团队 + 评测骨架

- 日期：2026-12-28
- 状态：**验收通过**（QA 初测后于 `22b974b` 最终复测 11/11 通过；领域审校与引用/合规审校均结论通过；Leader 逐条终验 AC1–AC11 通过；最终文档提交推送后由 Leader 复核 C1-c/C2-b 并记入交付汇报）
- Leader：主会话（team-lead）
- 迭代类型：代码/工程迭代
- 需求 ID：`REQ-20261228-00-iteration0`（需求文档：`docs/requirements/REQ-20261228-00-iteration0.md` v1.1，由需求/产品角色 `req-author-iter0` 撰写与冻结）
- 计划依据：`docs/development-plan.md` v0.4（用户 2026-12-28 回复「开始吧」确认；计划正文与 `CLAUDE.md` 中的 GitHub 账号信息在本迭代按实际授权结果更正）
- 触发：用户 2026-12-28 确认计划并指示开始；用户此前已确认 GitHub 账号并授权创建仓库

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、任务分配、组织需求/实现/QA/审校、按冻结 AC 终验签字、迭代记录与最终汇报；不写本迭代产品实现、不撰写或修改 AC、不代签 QA/审校结论 |
| 需求/产品 | `req-author-iter0`（Leader 之外的非实现者子 agent） | 撰写并冻结 `docs/requirements/REQ-20261228-00-iteration0.md`（v1.0 → v1.1）的范围、非目标与可判定 AC；不实现本迭代代码 |
| 应用/后端工程师（兼发布/运维） | `build-core-iter0` | Git 初始化与远程绑定、`.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml`、`.github/workflows/ci.yml` |
| 知识工程师 | `build-roles-iter0` | `.claude/agents/*.md` 10 个角色定义、`docs/requirements/README.md`、`docs/testing/README.md`、当前文档中的 GitHub 账号与计划状态更正 |
| 检索/评测工程师 | `build-eval-iter0` | `evals/schema/`、`evals/run_all.py`、`tests/fixtures/synthetic/` 合成占位与基础测试 |
| 独立测试/QA | `qa-iter0` | 按冻结 AC 写 `docs/testing/ITER-20261228-00-iteration0-test-plan.md` 与 `-test-report.md`，独立执行并保存原始日志到 `docs/testing/`；不改 `src/` 或知识资产；非构建角色 |
| 领域审校（小新神体系审校） | `domain-review-iter0` | 独立核对本迭代产物是否违反小新神体系边界、是否混入其他体系；留痕 `docs/reviews/ITER-20261228-00-domain-review.md`；不参与实现 |
| 引用/合规审校 | `compliance-review-iter0` | 独立核对凭据/个人邮箱/隐私/版权/投资建议措辞与引用规范；留痕 `docs/reviews/ITER-20261228-00-compliance-review.md`；不参与实现 |

> 计数口径：主会话 Leader 计 1 个 agent；本迭代实际使用 7 个不同子 agent（需求/产品 1、构建 3、独立测试/QA 1、独立审校 2），加上主会话 Leader 合计 8 个不同 agent，满足代码迭代最小团队配置（≥5 个不同 agent = 主会话 Leader + 至少 4 个不同子 agent）。同一 agent 不在同一迭代既实现又测试/审校。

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

## 需求 ID 与 AC

- 需求文档：`docs/requirements/REQ-20261228-00-iteration0.md`（作者：需求/产品角色 `req-author-iter0`；状态：**AC 已冻结 v1.1**，2026-12-28）。Leader 未撰写或修改 AC；完整 AC 表、检查命令 C1–C11、阈值与验收方法以该 REQ 为准。
- 概要（引用 REQ §5；若与 REQ 冲突以 REQ 为准）：

| AC | 验收标准概要 | 阈值/证据 |
|---|---|---|
| **AC1** | Git 初始化、远程与提交规范：`main` 分支；origin 指向 `vincent-Lvys/premise-trading-distill`；public/main；提交为 Conventional Commits + `[ITER-20261228-00-iteration0]`；GitHub noreply 身份；工作区干净且已推送 | C1-a/b/c；`CLEAN`、`PUSHED`、`ERRORS []` |
| **AC2** | CI 工作流与 Actions 绿灯：`.github/workflows/ci.yml` 含 push/安装/pytest/`evals/run_all.py --suite schema`/`ls-files`；最终 HEAD 的 ci.yml run 为 completed + success | C2-a/b；`CI_FILE_OK`、`CI_GREEN True` |
| **AC3** | 项目骨架文件：`.gitignore` 行为和 11 个忽略路径（11 个 `IGNORED` + 3 个 `OK_NOT_IGNORED`）；MIT + CC BY 4.0；README 关键词 9/9 与语料不入库声明；CHANGELOG 风格与 Iteration 0 条目；pyproject 可解析含 pytest 配置 | C3-a/b/c；命令输出 |
| **AC4** | 团队角色与最小团队模板：`.claude/agents/` ≥10 个角色定义覆盖 10 角色、含职责/典型产出/硬边界；`.claude/agents/README.md` 最小团队配置模板（表格数据行 ≥5 及关键词） | C4-a/b |
| **AC5** | 需求/测试目录与模板：`docs/requirements/README.md`、`docs/testing/README.md` 均 ≥20 行且关键词齐全 | C5 |
| **AC6** | 评测骨架：`evals/schema/` ≥2 个含 `$schema` 的 case+suite schema；`evals/run_all.py --suite schema` 退出 0 且输出含 schema；无只读语料路径/网络库 | C6 |
| **AC7** | 合成样例与基础测试：`tests/fixtures/synthetic/` 合成数据；`pytest` 退出 0、passed ≥3；测试覆盖 schema/ls-files/email；运行后工作区干净 | C7 |
| **AC8** | 当前生效文档更正（`CLAUDE.md`、`docs/development-plan.md`）：实际账号 `vincent-Lvys`/`42958499`、仓库 `vincent-Lvys/premise-trading-distill` public/main、旧候选 `DucklingDev`/`20486596` 作废更正说明、计划 v0.4 已确认（`开始吧`）、§7 勾选、无禁用残留 | C8-a/b/c；`DOC_ERRORS []` |
| **AC9** | 历史文档与只读语料边界：`docs/archive/` 3 份 sha256 不变；历史 5 份未改或仅更正；项目外语料 0 修改；`git ls-files` 无语料 | C9 |
| **AC10** | 仓库卫生、隐私与凭据安全：`git ls-files` 无 `data/`/`.env`/密钥/原始语料/含 `@` 文件名；全追踪文本个人邮箱 0、凭据/私钥形状 0 | C10；`HITS 0` |
| **AC11** | 迭代留痕与验收证据：ITER 9 字段实填无占位；≥4 个不同子 agent（合计 ≥5 个不同 agent）；QA 计划/报告/原始日志齐备；`docs/reviews/` ≥2 份（领域+合规）；Leader 逐条验收 AC1–AC11；无 tag/Release | C11-a/b/c；`ITER_ERRORS []`、`EVIDENCE_ERRORS []` |

## QA 测试报告摘要

- 独立测试/QA：`qa-iter0`（未参与实现，独立执行 C1–C11，仅写 `docs/testing/`）。
- 产物：
  - 测试计划：`docs/testing/ITER-20261228-00-iteration0-test-plan.md`（19,668 字节）；
  - 测试报告：`docs/testing/ITER-20261228-00-iteration0-test-report.md`（19,660 字节）；
  - 原始日志：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log`（15,927 字节）与 `docs/testing/ITER-20261228-00-iteration0-raw/post-qa-artifacts-check.log`。
- 初测时间与被测版本：2026-12-28T14:27:33Z–14:27:44Z（UTC），基线 HEAD `f61a2e39d7eb948b4deb08acd8d672dc22b58623`，`main`；Python 3.12.3、pytest 9.2.0、gh 2.45.0。
- 初测结论：**8/11 通过，3/11 不通过/待复核**；无实现缺陷证据，失败/待复核项均为产物尚未提交或留痕尚未完成的时点性状态：
  - AC1（C1-a/b 通过，C1-c 初测 `CLEAN` + `PUSHED`；QA 写入测试计划/报告/原始日志后工作区出现未跟踪 `docs/testing/` 文件，clean 子项暂不满足）；
  - AC7（fixture、pytest `11 passed, 1 warning`、测试类别关键词均通过，初测 `CLEAN_AFTER_PYTEST`；写入 QA 产物后 clean 子项暂不满足）；
  - AC11（C11-a 检出 ITER 4 项占位；C11-b 初测缺 QA 产物与 `docs/reviews/` 审校报告，QA 写入产物后仅缺 2 份独立审校报告；C11-c `git tag -l` 0 行通过）。
- 其余 AC2–AC6、AC8–AC10 初测通过；AC2 的 CI 结论对应当前 HEAD `f61a2e3` 的 run `52314940889`（`completed`/`success`，`https://github.com/vincent-Lvys/premise-trading-distill/actions/runs/52314940889`）。
- **最终复测（QA，2026-12-28T14:36:16Z–14:36:27Z，被测 HEAD `22b974b586e325af79d4a386e0b80911be7a7d2f`）**：独立全量复测 **11/11 通过**；完整命令、输出与退出码见 `docs/testing/ITER-20261228-00-iteration0-raw/final-retest.log`（15,908 字节）；测试报告第 8 节逐条记录。关键实测：C1-c `CLEAN` + `PUSHED 22b974b…`、`COMMITS 2`、`ERRORS []`；C2-b `CI_GREEN True`（run `52316659449`，`completed`/`success`，`headSha=22b974b…`）；C7 `PYTEST_EXIT=0`、`11 passed`、`CLEAN_AFTER_PYTEST`；C10 `SCANNED_FILES 46`、`HITS 0`（已覆盖 QA 产物、2 份审校报告与实填后的 ITER）；C11-a `ITER_ERRORS []`、C11-b `EVIDENCE_ERRORS []`、C11-c `TAG_LINES=0`。初测 F1–F5 全部关闭。
- 时点说明（如实记录）：QA 最终复测在被测 HEAD `22b974b` 上执行于写入本轮 `final-retest.log` 与更新测试报告之前，随后 QA 仅更新 `docs/testing/` 下报告与日志（不执行 Git 写操作）；这些 QA 更新与本记录更新由 Leader 作为最终文档提交推送，推送后按 REQ §5.1/§6.4 复核最新 HEAD 的 C1-c（`CLEAN` + `PUSHED`）、C2-b（新 HEAD 的 ci.yml run `completed` + `success`）、C7 clean、C10/C11。

## 独立审校结果

- **领域审校**（`domain-review-iter0`，2026-12-28，未参与实现，不代签其他角色结论）：
  - 报告：`docs/reviews/ITER-20261228-00-domain-review.md`；
  - 结论：**通过**（5 项核对全部通过）：① 未混入 Keyshotvv / Trader 温温 / 通用 ICT 体系，提及其他体系均为明确区分或禁止混用；② 无投资建议、收益承诺或稳赚/保证胜率类表述（相关词仅见于禁令文本），README 明确三能力尚未实现、现在不可用；③ 10 个角色定义与最小团队配置模板符合 Leader 不写实现/AC/不代签、QA 独立于构建、独立审校、≥5 个不同 agent 等规则且无逻辑矛盾；④ 明确当前为骨架、不造加权公式、未回源核实内容不进判定；⑤ 引用与溯源符合约定，抽查引用与《课本》原文一致，无编造引用。
- **引用/合规审校**（`compliance-review-iter0`，2026-12-28，未参与实现，不代签其他角色结论）：
  - 报告：`docs/reviews/ITER-20261228-00-compliance-review.md`；
  - 结论：**通过**（引用/合规审校范围）：① 追踪 39 文件 + 待提交 QA 5 文件共 44 文件邮箱/凭据扫描 `HITS 0`（8 处命中均为 AC10 允许的 git 协议地址例外或 GitHub noreply 域地址例外，无个人邮箱/真实姓名/凭据/私钥/Cookie）；② `git ls-files` 文件名卫生通过，无 `data/`/`.env`/密钥/原始语料/媒体/含 `@` 文件名，`data/` 被 `.gitignore` 忽略且未追踪；③ LICENSE MIT + CC BY 4.0 与 README 语料不入库声明齐全，无原文大段抄录；④ 未见投资建议/收益承诺，README/pyproject 有「不构成投资建议」声明；⑤ `docs/archive/` 3 份 sha256 3/3 OK，历史 5 份 5/5 UNCHANGED，只读语料 2026-12-28 后修改数 0；⑥ `gh auth status`/`gh api user`/`gh repo view` 与 `vincent-Lvys`（42958499）、`PUBLIC main` 一致，`DucklingDev` 在现行文档中均带作废/更正说明。
  - 合规审校附条件说明：审校时 ITER 尚有 5 处占位且 QA/审校文件未提交，须 Leader 清除占位、提交推送后复扫 C1-c、C2-b、C10、C11；该待办由本记录与最终提交落实。
  - 低级别观察项（非合规缺陷、不阻塞）：原始日志 `C1-C11-raw.log` 含第三方 pytest 插件告警输出的本机用户主目录路径（非邮箱/凭据/真实姓名）；追踪文档含本机绝对路径（含语料目录名），公开产物发布前按计划 §4.1 门禁 4 在 Iteration 2/9 替换为 `$XINSHEN_CORPUS_DIR`。
- 两位审校均未参与实现、只写各自报告；Leader 不代签其结论，仅汇总引用。

## Leader 逐条验收

> 判定依据：冻结 REQ `docs/requirements/REQ-20261228-00-iteration0.md` v1.1 的 AC1–AC11 与检查命令 C1–C11；QA 独立测试报告/原始日志；两份独立审校报告；Leader 终验复核。Leader 未撰写或修改 AC，不代签 QA/审校结论。

| AC | 验收结论 | 验收证据（命令/计数/人工核对） |
|---|---|---|
| **AC1** | **通过** | QA 最终复测（HEAD `22b974b`）：C1-a exit 0：`true` / `main` / origin `git@github.com:vincent-Lvys/premise-trading-distill.git` / `PUBLIC main` / `vincent-Lvys 42958499`；C1-b exit 0：`COMMITS 2`（`f61a2e3`、`22b974b`），全部 Conventional Commits + `[ITER-20261228-00-iteration0]`，author/committer 邮箱为 GitHub noreply，`ERRORS []`；C1-c exit 0：`CLEAN`、`LOCAL=REMOTE=22b974b…`、`PUSHED`；作者名 `vincent-Lvys`（登录名，非真实姓名）。最终文档提交仅追加 QA 复测日志/报告与 Leader 终验记录，推送后由 Leader 按 C1-c 复核最新 HEAD 干净且已推送。 |
| **AC2** | **通过** | C2-a：`CI_FILE_OK`、5 关键词 `OK`、`OK_INSTALL`；C2-b：首次 `f61a2e3` run `52314940889` 与 `22b974b` run `52316659449` 均为 `completed`/`success`（QA 最终复测 `CI_GREEN True`）；最终文档提交推送后由 Leader 复核最新 HEAD 的 ci.yml run 为 `completed` + `success` 并记入交付汇报。 |
| **AC3** | **通过** | C3-a：`GITIGNORE_OK`、11 个 `IGNORED`（`data/x`、`data/cleaned/x.jsonl`、`data/trades.csv`、`data/index.sqlite`、`data/raw.mp4`、`.env`、`x.key`、`x.pem`、`__pycache__/x.pyc`、`.pytest_cache/x`、`x.tmp`）、3 个 `OK_NOT_IGNORED`；C3-b：LICENSE MIT+CC BY 4.0、README 9/9+语料不入库声明、CHANGELOG Keep a Changelog+Iteration 0 条目；C3-c：pyproject 可解析、requires-python ≥3.10、pytest 依赖与 `[tool.pytest.ini_options]` 齐全，`ERRORS []`。 |
| **AC4** | **通过** | C4-a：`AGENT_FILES 10`、`ROLES_OK 10/10`、每文件职责/典型产出/硬边界齐全、`ERRORS []`；C4-b：`TEMPLATE_ROWS 6`（≥5）、最小团队配置关键词全部命中、`ERRORS []`。 |
| **AC5** | **通过** | `docs/requirements/README.md` 43 行、`docs/testing/README.md` 61 行（均 ≥20）；req 关键词 8/8、test 关键词 9/9。 |
| **AC6** | **通过** | C6：`RUN_ALL_OK`；`SCHEMA_FILES ['eval_case.schema.json', 'eval_suite.schema.json']` 含 `$schema` 且含 case+suite，`ERRORS []`；`--suite schema` 命中；eval 无只读语料引用、无网络库 import；`evals/run_all.py --suite schema` 退出 0 且输出含 `schema`。 |
| **AC7** | **通过** | QA 最终复测（HEAD `22b974b`）：C7 fixture `SYNTHETIC_FILES ['synthetic-ledger.csv']`、`ERRORS []`；`PYTEST_EXIT=0`、`11 passed, 1 warning`（≥3）；测试源码覆盖 schema（2）/ ls-files（4）/ email 与「邮箱」（2）三类；`CLEAN_AFTER_PYTEST` exit 0。 |
| **AC8** | **通过** | C8-a：15 个关键词齐全、无禁用残留、计划首行 `v0.4`/状态行 `已确认`/正文 `开始吧`、`CLAUDE.md` §7 确认计划 v0.4 与 Iteration 0 已 `[x]`，`DOC_ERRORS []`；C8-b：`gh api user` 输出 `vincent-Lvys 42958499`；C8-c：QA 与 Leader 人工核对 §7 勾选与更正说明一致。 |
| **AC9** | **通过** | C9-1：`docs/archive/` 3 份 `sha256sum -c` 3/3 OK；C9-2：历史 5 份 5/5 `UNCHANGED`、`ERRORS []`；C9-3：项目外 `/mnt/e/XinShenTrades/**` 2026-12-28 00:00 后修改数 0；C9-4：`git ls-files` 无语料追踪。 |
| **AC10** | **通过** | QA 最终复测：C10-1 `OK tracked names`；C10-2 `SCANNED_FILES 46`、`HITS 0`（已覆盖 QA 产物、两份独立审校报告与实填后的 ITER，退出码 0）；合规审校独立扫描 44 文件 `HITS 0`，仅 AC10 允许的 git 协议地址与 GitHub noreply 域地址例外。最终文档提交再纳入 QA 最终复测日志与报告更新，由 Leader 按 C10 复扫最终追踪范围。 |
| **AC11** | **通过** | QA 最终复测：C11-a exit 0、`ITER_ERRORS []`（9 字段实填、无占位；`req-author-iter0`/`qa-iter0`/`domain-review-iter0`/`compliance-review-iter0` 与 3 个 `build-*-iter0` 齐备；7 个不同子 agent、QA 非构建、含「不代签」「独立」、AC1–AC11 全覆盖）；C11-b exit 0、`EVIDENCE_ERRORS []`（QA 计划/报告 ≥200 字节且含 AC1…AC11，原始日志多份，`docs/reviews/` 2 份报告含结论与「领域」「合规」）；C11-c `TAG_LINES=0`。最终文档提交推送后由 Leader 复核 C11。 |

## 失败 / 遗留

- 初测所列 5 项（F1 AC1-c clean、F2 AC7 clean、F3 AC11 ITER 占位、F4 缺 `docs/reviews/` 独立审校报告、F5 QA 产物初测时缺失）均已在独立审校报告出具、ITER 实填、QA 产物与审校报告提交推送后关闭，并经 QA 最终复测（HEAD `22b974b`）确认 **11/11 通过**；**无未关闭的失败项**。
- 最终文档提交（含 QA 最终复测报告/日志与本记录更新）推送后，Leader 按 REQ §5.1/§6.4 复核最新 HEAD：C1-c `CLEAN` + `PUSHED`、C2-b 最新 HEAD 的 ci.yml run 为 `completed` + `success`、C7 `CLEAN_AFTER_PYTEST`、C10 `HITS 0`、C11 `ITER_ERRORS []`/`EVIDENCE_ERRORS []`/`TAG_LINES=0`，复核结果记入交付汇报；若任一项不满足则回退验收结论并重新修复复测。
- 保留的低级别观察项（不阻塞验收、非失败）：原始日志含第三方 pytest 插件输出本机用户主目录路径（非个人邮箱/凭据/真实姓名）；追踪文档含本机绝对路径，公开产物发布前在 Iteration 2/9 按计划 §4.1 门禁 4 替换为占位符；无 tag/Release（`git tag -l` 为空）。

## 来源引用

- `CLAUDE.md` §1–§5、§7
- `docs/development-plan.md` v0.4 §4、§4.1、§5（Iteration 0 行）、§8、§9
- `docs/requirements/REQ-20261228-00-iteration0.md` v1.1 §5、§5.1、§6
- 用户 2026-12-28「开始吧」；`gh auth status`/`gh api user`/`gh repo view` 实际授权核验记录（见「输入证据」）
- QA 证据：`docs/testing/ITER-20261228-00-iteration0-test-plan.md`、`docs/testing/ITER-20261228-00-iteration0-test-report.md`、`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log`、`docs/testing/ITER-20261228-00-iteration0-raw/post-qa-artifacts-check.log`、`docs/testing/ITER-20261228-00-iteration0-raw/final-snapshot.log`、`docs/testing/ITER-20261228-00-iteration0-raw/final-retest.log`
- 独立审校：`docs/reviews/ITER-20261228-00-domain-review.md`、`docs/reviews/ITER-20261228-00-compliance-review.md`

## 产物路径

- 项目骨架：`.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml`、`.github/workflows/ci.yml`
- 团队角色：`.claude/agents/leader.md`、`requirements-product.md`、`knowledge-engineer.md`、`retrieval-eval-engineer.md`、`app-backend-engineer.md`、`frontend-report-engineer.md`、`qa-engineer.md`、`domain-reviewer.md`、`compliance-reviewer.md`、`release-ops.md`、`.claude/agents/README.md`
- 需求与测试目录：`docs/requirements/README.md`、`docs/requirements/REQ-20261228-00-iteration0.md`、`docs/testing/README.md`
- 评测骨架：`evals/schema/eval_case.schema.json`、`evals/schema/eval_suite.schema.json`、`evals/run_all.py`
- 合成样例与测试：`tests/fixtures/synthetic/synthetic-ledger.csv`、`tests/test_eval_schema.py`、`tests/test_repo_hygiene.py`、`tests/test_email_scan.py`
- 当前文档更正：`CLAUDE.md`、`docs/development-plan.md`
- 历史文档（只读保留）：`docs/archive/development-plan-v0.1.md`、`development-plan-v0.2.md`、`development-plan-v0.3.md`、`docs/iterations/ITER-20261227-00..03*.md`、`docs/requirements/REQ-20261227-03-team-roles-github.md`
- QA 与审校留痕：`docs/testing/ITER-20261228-00-iteration0-test-plan.md`、`docs/testing/ITER-20261228-00-iteration0-test-report.md`、`docs/testing/ITER-20261228-00-iteration0-raw/`（`C1-C11-raw.log`、`post-qa-artifacts-check.log`、`final-snapshot.log`、`final-retest.log`）、`docs/reviews/ITER-20261228-00-domain-review.md`、`docs/reviews/ITER-20261228-00-compliance-review.md`
- 迭代记录：`docs/iterations/ITER-20261228-00-iteration0.md`
