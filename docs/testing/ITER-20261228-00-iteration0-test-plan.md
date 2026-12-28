# ITER-20261228-00-iteration0 测试计划（Iteration 0）

- 迭代 ID：`ITER-20261228-00-iteration0`（代码/工程迭代）
- 需求 ID：`REQ-20261228-00-iteration0`（需求文档：`docs/requirements/REQ-20261228-00-iteration0.md`，**AC 已冻结 v1.1**）
- 测试/QA：`qa-iter0`（独立测试/QA 工程师；非构建角色，未参与本迭代任何实现）
- 计划撰写日期：2026-12-28
- 被测基线：本地 `main` 分支，初始测试 HEAD `f61a2e39d7eb948b4deb08acd8d672dc22b58623`（远程 `vincent-Lvys/premise-trading-distill`，public，默认分支 `main`）
- 冻结 AC 版本：REQ v1.1（AC1–AC11；检查命令 C1–C11 见 REQ §5.1）
- 项目根目录：`/mnt/e/XinShenTrades/premise-trading-distill`

## 1. 测试范围与范围外

**测试范围**：按 REQ-20261228-00-iteration0 §5 冻结 AC 表与 §5.1 检查命令 C1–C11，逐条独立执行 AC1–AC11 的全部子检查，保存真实命令、输出与退出码，出具本测试计划与测试报告（`docs/testing/ITER-20261228-00-iteration0-test-report.md`），原始日志保存在 `docs/testing/ITER-20261228-00-iteration0-raw/`。

**范围外**：

1. 不实现、不修复任何产品代码/文档/AC；不修改 `src/`、`evals/`、`tests/`、`docs/iterations/`、`docs/requirements/`、`docs/reviews/`、`CLAUDE.md`、`docs/development-plan.md` 等文件；不修改只读语料。
2. 不代替领域审校 `domain-review-iter0` 与引用/合规审校 `compliance-review-iter0` 出具 `docs/reviews/` 报告；不对审校结论代签。
3. 不代替 Leader 做逐条验收签字；不填写 `docs/iterations/ITER-20261228-00-iteration0.md`。
4. 不执行任何 `git add` / `git commit` / `git push` / `git tag` 等 Git 写操作；不伪造 CI 结果、不伪造命令输出。
5. 不评价 Iteration 1–9 的内容（本迭代范围外）。

## 2. 测试环境与前置条件

| 项 | 值 |
|---|---|
| 平台 | WSL2 Linux，bash |
| Python | `Python 3.12.3` |
| pytest | `pytest 9.2.0`（`python3 -m pytest` 可用，满足 `pyproject.toml` dev 依赖 `pytest>=8`） |
| GitHub CLI | `gh version 2.45.0`，已登录 `vincent-Lvys`（token scopes 含 `repo`、`workflow`） |
| Git 分支 / HEAD | `main` / `f61a2e39d7eb948b4deb08acd8d672dc22b58623`（测试前已推送，CI run `52314940889` 已完成的基线） |
| Git 身份 | 提交 author/committer `vincent-Lvys` / `42958499+vincent-Lvys@users.noreply.github.com` |
| 执行前工作区 | 干净（`git status --porcelain` 为空；`.pytest_cache/`、`tests/__pycache__/` 为忽略项） |

**前置确认**：QA 在执行 C1–C11 前确认 `python3 -m pytest` 可用、`gh` 已登录 `vincent-Lvys`、本地 `HEAD` 已推送且对应 ci.yml run 已完成；确认测试期间只读语料不被修改。测试执行顺序为：**先在不写入任何 QA 产物的情况下完整执行 C1–C11**（记录 clean 状态与初始失败项）→ 写原始日志/测试计划/测试报告到 `docs/testing/` → 复跑受 QA 产物影响的检查并如实记录 → 最终提交后由 QA 或 Leader 按 REQ §5.1/§6.4 复跑 C1-c、C2-b（及 C11）复核。

## 3. 判定规则

1. 逐条执行 REQ §5.1 的 C1–C11；单条 AC 内**全部子检查**（命令 + 阈值 + 人工核对项）满足才判「通过」；任一子项不满足即判「不通过」。
2. 每条 AC 的记录包含：实际命令（或 C 编号指向）、退出码、阈值/计数、证据路径（原始日志路径与行号/章节）；人工核对项记录核对人与日期。
3. 不采信「已通过」「审校通过」等无证据表述；不得跳项、不得口头放宽阈值；未通过的原因必须写明责任角色与所需动作。
4. AC1–AC11 全部通过（11/11）且无未关闭失败/遗留项才视为本迭代验收通过；任一条不通过 → 回退修复/补齐 → QA 全量复测 → Leader 重新逐条验收。
5. CI 结论只采信 GitHub Actions 对当前 `HEAD` 的 `ci.yml` run（`status=completed`、`conclusion=success`、`headSha==git rev-parse HEAD`）；不得以本地运行冒充 CI 结论。
6. QA 写出的未提交产物使工作区变脏时，`AC1-c` / `AC7` 的 clean 子项按「当前时点不满足」如实记录，并注明仅由 QA 产物造成、需 Leader 提交并推送后复测；不得写成已通过。

## 4. 独立性声明

- 本测试计划的作者 `qa-iter0` 为独立测试/QA 工程师，不属于任何构建角色（`build-core-iter0`、`build-roles-iter0`、`build-eval-iter0`），未参与本迭代任何代码、文档、角色定义、评测骨架或 fixture 的实现。
- QA 只读检查与被测对象有关的文件；只写 `docs/testing/` 下本迭代的测试计划、测试报告与原始日志；不改 `src/`、`evals/`、`tests/`、知识资产、冻结 AC、ITER 记录或审校报告；不执行 Git 写操作。
- 开发自测只作 smoke，不作为本计划/测试报告的证据；本报告证据全部来自 QA 独立复跑。

## 5. 逐条 AC 测试计划

> 本章逐条对应冻结 AC1–AC11；所有命令原文以 `docs/requirements/REQ-20261228-00-iteration0.md` §5.1（C1–C11）为准，在项目根目录执行。原始日志：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log`（初始全量 C1–C11 执行）；后续复检日志保存在同目录 `docs/testing/ITER-20261228-00-iteration0-raw/`。

### AC1 — Git 初始化、远程与提交规范（C1-a / C1-b / C1-c）

- **测试方法**：C1-a 检查 `git rev-parse --is-inside-work-tree`、当前分支、`origin` URL、`gh repo view`（visibility/default branch）、`gh api user`；C1-b 遍历 `git log --no-merges` 校验每个提交 author/committer 邮箱为 `42958499+vincent-Lvys@users.noreply.github.com`、subject 符合 Conventional Commits 且含 `[ITER-20261228-00-iteration0]`；C1-c 检查 `git status --porcelain` 为空、本地 `HEAD` 等于远程 `main` 最新 commit SHA，并打印 author/committer name 人工核对非个人真实姓名。
- **阈值**：`true`；`main`；origin URL 同时含 `github.com` 与 `vincent-Lvys/premise-trading-distill`；`PUBLIC main`；`vincent-Lvys 42958499`；`COMMITS ≥ 1` 且 `ERRORS []`（退出码 0）；`CLEAN`；`PUSHED`；name 人工核对非真实姓名。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C1-a/C1-b/C1-c 段；`.git/`、`gh repo view`/`gh api` 命令输出。
- **判定规则**：六项全部满足才通过；任一不满足（含工作区 DIRTY、未推送、提交身份/信息不合规）判不通过并记录实际值与原因。

### AC2 — CI 工作流与 Actions 绿灯（C2-a / C2-b）

- **测试方法**：C2-a 校验 `.github/workflows/ci.yml` 存在，含关键词 `push:`、`pytest`、`evals/run_all.py`、`--suite schema`、`ls-files` 及安装依赖正则 `pip3? install|uv sync|uv pip install`；C2-b 调 `gh run list --repo vincent-Lvys/premise-trading-distill --workflow ci.yml --limit 30 --json ...`，按 `headSha == git rev-parse HEAD` 匹配 run 并检查 `status=completed` 且 `conclusion=success`。
- **阈值**：`CI_FILE_OK`；5/5 关键词 `OK` 且 `OK_INSTALL`；`CI_GREEN True`（脚本退出码 0）。若 Actions 客观不可用须如实记录为不通过/遗留。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C2 段；`.github/workflows/ci.yml`；`gh run list` 输出的 run URL、headSha、conclusion；`docs/iterations/ITER-20261228-00-iteration0.md`「失败 / 遗留」。
- **判定规则**：文件/关键词/安装步骤全部命中且当前 HEAD 存在 completed+success 的 run 才通过；`headSha` 不匹配或进行中/失败均不通过。

### AC3 — 项目骨架文件（C3-a / C3-b / C3-c）

- **测试方法**：C3-a 用 `git check-ignore` 验证 11 个路径（`data/x`、`data/cleaned/x.jsonl`、`data/trades.csv`、`data/index.sqlite`、`data/raw.mp4`、`.env`、`x.key`、`x.pem`、`__pycache__/x.pyc`、`.pytest_cache/x`、`x.tmp`）被忽略，且 `tests/fixtures/synthetic/x.csv`、`docs/testing/ITER-20261228-00-iteration0-test-plan.md`、`docs/testing/ITER-20261228-00-iteration0-raw/command.log` 不被忽略；C3-b 校验 `LICENSE`（`MIT License`、`Permission is hereby granted`）、`CC BY 4.0`（`LICENSE*` 或 `README.md`）、`README.md` 9 个关键词与语料不入库正则、`CHANGELOG.md`（`Keep a Changelog`、`ITER-20261228-00-iteration0`、`Unreleased`/`Added` 风格）；C3-c 用 `tomllib` 解析 `pyproject.toml` 校验 `project.name`、`requires-python ≥ 3.10`、dev 依赖含 `pytest`、含 `[tool.pytest]` 配置。
- **阈值**：`GITIGNORE_OK`；11 个 `IGNORED` 且 3 个 `OK_NOT_IGNORED`；LICENSE 2/2 + `OK_CC_BY`；README 9/9 + `OK_CORPUS_DISCLAIMER`；CHANGELOG 2/2 + `OK_CHANGELOG_STYLE`；pyproject `ERRORS []`（退出码 0）。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C3 段；`.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml`。
- **判定规则**：C3-a/b/c 全部阈值满足才通过；`.gitignore` 11/3 计数、README 9/9、pyproject 解析任一不符即不通过。

### AC4 — 团队角色定义与最小团队配置模板（C4-a / C4-b）

- **测试方法**：C4-a 统计 `.claude/agents/*.md`（排除 `README.md`），检查每个文件有 H1 且含「职责」「典型产出」「硬边界」，并核对 10 个角色名出现在 H1 中：Leader、需求/产品、知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师、测试/QA、领域审校、引用/合规审校、发布/运维；C4-b 解析 `.claude/agents/README.md` 的「最小团队配置」章节，统计表格数据行并检查关键词（`至少 5 个不同 agent`、`Leader`、`需求/产品`、`构建`、`测试/QA`、`独立审校`、`领域审校`、`引用/合规审校`、`不得兼任`、`Leader 不写实现`、`不代签`）。
- **阈值**：`AGENT_FILES ≥ 10`；`ROLES_OK 10/10`；`ERRORS []`；`TEMPLATE_ROWS ≥ 5`；模板关键词缺失 0（`ERRORS []`，退出码 0）。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C4 段；`.claude/agents/*.md`、`.claude/agents/README.md`。
- **判定规则**：角色文件数、10 角色覆盖、三要素与模板行/关键词全部满足才通过。

### AC5 — 需求/测试目录与模板（C5）

- **测试方法**：检查 `docs/requirements/README.md`、`docs/testing/README.md` 存在且 `wc -l ≥ 20`；分别 `grep -qF` 校验 req 关键词 8 个（`REQ`、`AC`、`验收标准`、`阈值`、`证据路径`、`变更记录`、`模板`、`范围`）与 test 关键词 9 个（`测试计划`、`测试报告`、`原始日志`、`退出码`、`阈值`、`模板`、`独立`、`AC`、`docs/testing/`）。
- **阈值**：两文件 `EXISTS` 且行数均 ≥ 20；req 8/8 OK；test 9/9 OK；目录存在。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C5 段；`docs/requirements/README.md`、`docs/testing/README.md`。
- **判定规则**：存在性、行数、关键词全部满足才通过。

### AC6 — 评测骨架（C6）

- **测试方法**：校验 `evals/run_all.py` 存在；解析 `evals/schema/*.json` 要求 ≥2 个、可 `json` 解析且含 `$schema`、文件名分别含 `case` 与 `suite`；`grep` 检查 `run_all.py` 含 `--suite`、`evals/run_all.py` 与 schema 不含 `XinShenTrades`、`run_all.py` 不引用 `requests`/`urllib`/`httpx`/`socket`；实际运行 `python3 evals/run_all.py --suite schema` 并记录退出码与 stdout。
- **阈值**：`RUN_ALL_OK`；`SCHEMA_FILES ≥ 2` 且含 case+suite、`ERRORS []`；`--suite` 命中 ≥1；corpus ref 0 命中；network ref 0 命中；`EVAL_SCHEMA_EXIT=0` 且输出含 `schema`。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C6 段；`evals/schema/*.json`、`evals/run_all.py` 及运行输出。
- **判定规则**：schema 文件校验、源码扫描、实际运行全部满足才通过。

### AC7 — 合成样例与基础测试（C7）

- **测试方法**：校验 `tests/fixtures/synthetic/` 存在且含 ≥1 个 `.csv/.json/.jsonl/.yaml/.yml` 数据文件，扫描 fixtures 不含 `XinShenTrades` 或 `/mnt/e/` 路径；运行 `python3 -m pytest -q` 记录退出码与 `passed/failed/error` 计数；对 `tests/**/*.py` 统计含 `schema`、`ls-files`、`email`/`邮箱` 的文件数；最后检查 `git status --porcelain` 是否为空（缓存被忽略）。
- **阈值**：`SYNTHETIC_FILES` 非空且 `ERRORS []`；`PYTEST_EXIT=0` 且 `passed ≥ 3`、`failed=0`、`error=0`；`TESTS_WITH_schema`/`TESTS_WITH_ls-files`/`TESTS_WITH_email`（或 `邮箱`）均 ≥1；`CLEAN_AFTER_PYTEST`。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C7 段；`tests/fixtures/synthetic/`、`tests/`、pytest 输出。
- **判定规则**：fixture、pytest、测试类别覆盖、工作区状态全部满足才通过；若因 QA 未提交产物导致工作区暂脏，须如实记录为 clean 子项未满足并注明原因。

### AC8 — 当前生效文档更正（C8-a / C8-b / C8-c）

- **测试方法**：C8-a 对 `CLAUDE.md` 与 `docs/development-plan.md` 做关键词（15 个：`vincent-Lvys`、`42958499`、`DucklingDev`、`20486596`、`作废`、`更正`、`Chrome`、`浏览记录`、`2026-12-28`、`gh auth status`、`premise-trading-distill`、`public`、`默认分支`、`noreply`、`已确认`）、残留标记/禁用正则、计划首行含 `v0.4` 且不含 `待用户确认`、`- 状态：` 行含 `已确认` 不含 `待用户确认`、含 `开始吧`、`CLAUDE.md` §7「确认 v0.4」与「Iteration 0」为 `[x]` 且无未勾选残留等扫描；C8-b `gh api user` 确认账号；C8-c 打印 §7 勾选框人工核对。
- **阈值**：`DOC_ERRORS []`（退出码 0）；`gh api user` 输出 `vincent-Lvys 42958499`；§7 勾选人工核对一致。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C8 段；`CLAUDE.md` §4/§7、`docs/development-plan.md` 头部/§8/§9、`gh api user` 输出。
- **判定规则**：扫描无错误、账号一致、§7 勾选正确才通过；扫描范围仅限该两文件（历史留痕不纳入）。

### AC9 — 历史文档与只读语料边界（C9）

- **测试方法**：`sha256sum -c` 校验 `docs/archive/` 三份计划 sha256；用 Python 对比历史 5 份文件（4 份 `ITER-20261227-*` + `REQ-20261227-03`）sha256 基线，不一致时仅接受含 `更正` 的更正追加；`find /mnt/e/XinShenTrades -type f -newermt '2026-12-28 00:00' -not -path '/mnt/e/XinShenTrades/premise-trading-distill/*' -print` 检查项目外语料修改数；`git ls-files` 扫描语料/媒体路径。
- **阈值**：archive 3/3 `OK`；历史 5/5 为 `UNCHANGED` 或 `CORRECTION_APPENDED` 且 `ERRORS []`；`find` 输出 0 行；`OK no corpus tracked`。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C9 段；`docs/archive/`、历史文件 hash 输出、`find` 输出、`git ls-files` 输出。
- **判定规则**：三项 hash 校验、find 0 行、语料 0 追踪全部满足才通过。

### AC10 — 仓库卫生、隐私与凭据安全（C10）

- **测试方法**：C10-1 用 `git ls-files` 正则扫描禁止文件名（`data/`、`.env`、`*.key`、`*.pem`、`id_rsa*`、`id_ed25519*`、`cookies*`、`credentials*`/`secrets*`、`*token*`、媒体/原始语料、`transcripts*`/`discord`/`notion`/`corpus`、含 `@` 文件名）；C10-2 遍历全部 `git ls-files` 文本文件，用邮箱正则（排除 `git@github.com` 与 `users.noreply.github.com`）与凭据正则（`ghp_`/`github_pat_`/`PRIVATE KEY`/`AKIA`/`sk-` 长串）扫描。
- **阈值**：`OK tracked names`；`SCANNED_FILES ≥ 1`；`HITS 0`（退出码 0）。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C10 段；`git ls-files` 输出与扫描输出。
- **判定规则**：文件名扫描与内容扫描 0 命中才通过；扫描范围为全部 git 追踪文本文件（含 `docs/archive/`、历史文档、本 REQ）。

### AC11 — 迭代留痕与验收证据（C11-a / C11-b / C11-c）

- **测试方法**：C11-a 检查 `docs/iterations/ITER-20261228-00-iteration0.md` 的 9 个字段、关键 agent（`req-author-iter0`、`qa-iter0`、`domain-review-iter0`、`compliance-review-iter0`、`build-*`）、不同子 agent ≥4、QA 非 build、`不代签`、`独立`、无 6 类占位文本、AC1–AC11 全覆盖；C11-b 检查 `docs/testing/` 下 test-plan 与 test-report 存在且 ≥200 字节并含 AC1…AC11、报告含通过/不通过结论、至少 1 个原始日志文件（路径含 `ITER-20261228-00-iteration0` 且非 plan/report）总字节 ≥200、`docs/reviews/` 下 ≥2 份文件名含 `ITER-20261228-00` 的审校报告（含结论、领域、合规、通过/不通过/驳回）；C11-c 检查 `git tag -l` 为空。
- **阈值**：`ITER_ERRORS []`；`EVIDENCE_ERRORS []`；`git tag -l` 0 行。
- **证据路径**：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` C11 段及复检日志；`docs/iterations/ITER-20261228-00-iteration0.md`、`docs/testing/`、`docs/reviews/`、`git tag -l` 输出。
- **判定规则**：C11-a/b/c 全部 `ERRORS []` 且 0 tag 才通过；ITER 占位、审校报告不足、QA 产物缺失任一存在即不通过并写明责任角色。

## 6. 证据保存与复测安排

1. 原始日志：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log`（初始全量 C1–C11：完整命令、原始 stdout/stderr、退出码）；`docs/testing/ITER-20261228-00-iteration0-raw/post-qa-artifacts-check.log`（QA 写出产物后的工作区状态、C11-b 复跑、QA 产物邮箱/凭据自检）。
2. 测试报告：`docs/testing/ITER-20261228-00-iteration0-test-report.md`；逐条 AC1–AC11 给出通过/不通过、实际计数/退出码与原始日志位置。
3. 复测安排（按 REQ §5.1 前置与 §6.4）：
   - Leader 将 QA 测试计划/报告/原始日志、独立审校报告与 ITER 记录更新提交并推送后，QA（或按 REQ §5.1 由 Leader 终验复核并记录）复跑 **C1-c**（`CLEAN` + `PUSHED`）、**C2-b**（新 `HEAD` 的 CI run `completed+success`）、**C11**（ITER 9 字段无占位 + 审校报告齐备 + 无 tag）。
   - AC1/AC7 的 clean 子项与 AC11 的留痕子项在本报告当前时点判不通过/待复核；修复责任在 Leader/审校角色，不在 QA（QA 不改实现、不提交、不代写审校报告）。
   - 若构建角色修复任何实现缺陷，QA 全量复跑 C1–C11 并重新出具测试报告。

## 7. 风险与限制

1. **GitHub/CI 依赖**：C1-a、C1-c、C2-b、C8-b 依赖 `gh` 登录与网络；本机 `gh` 已登录 `vincent-Lvys`，CI 结论只取 Actions 实际 run。
2. **只读语料时间窗**：C9 的 `find -newermt '2026-12-28 00:00'` 依赖系统时钟与文件 mtime；若出现非零命中，QA 只记录不修改，交 Leader 在 ITER 说明。
3. **当前阶段文档缺失**：初始测试时 `docs/reviews/` 尚未生成、ITER 记录 QA/审校/验收字段为占位、`docs/testing/` 尚无 QA 产物（本计划/报告/日志由 QA 写入后部分满足），AC11 预计不通过；QA 写入后工作区因未提交产物暂脏，AC1-c/C7 的 clean 子项暂不满足，需最终提交后复测。
4. **AC 文本不可改**：如发现 AC 本身缺陷（不可判定/矛盾），QA 只记录并上报，由需求/产品角色按 REQ §7 修订，不自行放宽阈值。
5. 本计划与后续报告仅覆盖 Iteration 0 冻结 AC，不构成对 Iteration 1+ 的验证。
