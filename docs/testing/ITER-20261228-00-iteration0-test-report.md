# ITER-20261228-00-iteration0 测试报告（Iteration 0 初测 + 最终复测）

- 迭代 ID：`ITER-20261228-00-iteration0`
- 需求 ID：`REQ-20261228-00-iteration0`（冻结 AC v1.1，检查命令 C1–C11）
- 独立测试/QA：`qa-iter0`（非构建角色，未参与实现；只读检查，只写 `docs/testing/` 本迭代产物）
- 执行时间（UTC）：初测 2026-12-28T14:27:33Z — 14:27:44Z；最终复测 2026-12-28T14:36:16Z — 14:36:27Z
- 被测仓库/分支：`/mnt/e/XinShenTrades/premise-trading-distill`，`main`；初测 `HEAD = f61a2e39d7eb948b4deb08acd8d672dc22b58623`；最终复测 `HEAD = 22b974b586e325af79d4a386e0b80911be7a7d2f`
- 环境：Python 3.12.3；pytest 9.2.0；gh 2.45.0（已登录 `vincent-Lvys`）
- 测试计划：`docs/testing/ITER-20261228-00-iteration0-test-plan.md`
- 原始日志：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log`（初测全量 C1–C11，15,927 字节）；`docs/testing/ITER-20261228-00-iteration0-raw/post-qa-artifacts-check.log`（初测 QA 写出产物后的复检）；`docs/testing/ITER-20261228-00-iteration0-raw/final-snapshot.log`（初测 QA 产物就位后的终态快照）；`docs/testing/ITER-20261228-00-iteration0-raw/final-retest.log`（最终复测全量 C1–C11，15,908 字节）
- 结论：**初测未通过（8/11 通过，3/11 不通过/待复核）**；**最终复测（HEAD 22b974b）通过 11/11**（详见第 8 节）。初测不通过项为 AC1、AC7（仅 clean 子项：QA 未提交产物使工作区暂脏）与 AC11（ITER 占位未填 + 缺 2 份独立审校报告）；无实现缺陷证据，详见第 4 节。

## 1. 执行摘要

1. 按 REQ §5.1 在项目根目录原样执行 C1–C11（在写入任何 QA 文件之前执行，用以记录初始 clean 状态）。所有命令、原始 stdout/stderr 与退出码保存在 `docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log`。
2. 初始测试时点（HEAD `f61a2e3`，QA 写入前）：`git status --porcelain` 为空（`CLEAN`），本地 `HEAD` 与远程 `main` 一致（`PUSHED`），HEAD 的 GitHub Actions `ci.yml` run `52314940889` 为 `completed/success`。
3. 随后 QA 按 AC11 要求写出本测试计划、测试报告与原始日志到 `docs/testing/`（未执行任何 Git 写操作），工作区因此出现未跟踪的 QA 产物；复检结果见 `post-qa-artifacts-check.log`。AC1-④ 与 AC7-④ 的 clean 子项在 QA 产物被 Leader 提交并推送前暂不满足，如实判为不通过/待复核。
4. 未发现 AC1–AC10 的实现性缺陷；AC11 的失败来自当前阶段的留痕缺失（ITER 占位、`docs/reviews/` 尚无独立审校报告），需 Leader 与两名独立审校角色完成相应动作后复测。

## 2. 逐条 AC 结论总表

| AC | 结论 | 关键计数 / 退出码 | 证据（原始日志行号，`C1-C11-raw.log`） |
|---|---|---|---|
| AC1 | **不通过（待复核）** | C1-a exit 0（`true`/`main`/`PUBLIC main`/`vincent-Lvys 42958499`）；C1-b exit 0（`COMMITS 1`、`ERRORS []`）；C1-c 初测 `CLEAN` + `PUSHED f61a2e3…` exit 0；写入 QA 产物后工作区 DIRTY（仅 QA 未跟踪产物）→ clean 子项当前不满足 | L18–L56；post-qa-artifacts-check.log L6–L18；final-snapshot.log L6–L11 |
| AC2 | **通过**（当前 HEAD） | C2-a `CI_FILE_OK`、5/5 `OK`、`OK_INSTALL` exit 0；C2-b `CI_GREEN True` exit 0（run `52314940889`，`status=completed`，`conclusion=success`，`headSha=f61a2e3…`） | L58–L84 |
| AC3 | **通过** | C3-a `GITIGNORE_OK`、11 `IGNORED`、3 `OK_NOT_IGNORED`；C3-b LICENSE 2/2 + `OK_CC_BY`、README 9/9 + `OK_CORPUS_DISCLAIMER`、CHANGELOG 2/2 + `OK_CHANGELOG_STYLE`；C3-c `ERRORS []` exit 0 | L87–L168 |
| AC4 | **通过** | C4-a `AGENT_FILES 10`、`ROLES_OK 10 /10`、`ERRORS []` exit 0；C4-b `TEMPLATE_ROWS 6`、`ERRORS []` exit 0 | L171–L195 |
| AC5 | **通过** | `docs/requirements/README.md` 43 行、`docs/testing/README.md` 61 行；req 8/8 OK；test 9/9 OK | L198–L239 |
| AC6 | **通过** | `RUN_ALL_OK`；`SCHEMA_FILES ['eval_case.schema.json', 'eval_suite.schema.json']`、`ERRORS []`；`--suite` 命中 1 处（L124）；corpus 0、network 0；`EVAL_SCHEMA_EXIT=0` 且输出含 `schema` | L242–L265 |
| AC7 | **不通过（待复核）** | C7 fixture `SYNTHETIC_FILES ['synthetic-ledger.csv']`、`ERRORS []`；`PYTEST_EXIT=0`、`11 passed, 1 warning`；`TESTS_WITH_schema=2`、`ls-files=4`、`email=2`、`邮箱=2`；初测 `CLEAN_AFTER_PYTEST` exit 0；写入 QA 产物后工作区 DIRTY（仅 QA 未跟踪产物）→ clean 子项当前不满足 | L267–L294；post-qa-artifacts-check.log L6–L18；final-snapshot.log L6–L11 |
| AC8 | **通过** | C8-a `DOC_ERRORS []` exit 0；C8-b `vincent-Lvys 42958499` exit 0；C8-c §7 勾选人工核对通过（v0.4 已确认 `[x]`、Iteration 0 `[x]`） | L297–L320 |
| AC9 | **通过** | archive `sha256sum -c` 3/3 `OK` exit 0；历史 5/5 `UNCHANGED`、`ERRORS []` exit 0；`find` 输出 0 行；`OK no corpus tracked` | L322–L348 |
| AC10 | **通过** | `OK tracked names`；`SCANNED_FILES 39`、`HITS 0` exit 0；QA 产物自检 `SCANNED_FILES 4`、`HITS 0` exit 0（提交后需复扫） | L350–L362；post-qa-artifacts-check.log L36–L46 |
| AC11 | **不通过** | C11-a exit 1：`ITER_ERRORS` 4 项占位（`待独立测试`、`待实现完成后`、`待验收后据实填写`、`待 QA 报告`）；C11-b 初测 exit 1（缺 QA 产物 + `docs/reviews/` 0 份）；QA 产物写入后 C11-b 复跑 `EVIDENCE_ERRORS ['review files 0 < 2', 'reviews missing keyword: 结论', 'reviews missing keyword: 领域', 'reviews missing keyword: 合规']` exit 1；C11-c `git tag -l` 0 行 exit 0 | L365–L390；post-qa-artifacts-check.log L29–L33、L50–L54；final-snapshot.log L20–L24 |

## 3. 逐条 AC 详细结果

### AC1 — Git 初始化、远程与提交规范：**不通过（待复核）**

- C1-a（L21–L35，exit 0）：
  - `git rev-parse --is-inside-work-tree` → `true`
  - `git rev-parse --abbrev-ref HEAD` → `main`
  - `git remote get-url origin` → `git@github.com:vincent-Lvys/premise-trading-distill.git`（含 `github.com` 与 `vincent-Lvys/premise-trading-distill`）
  - `gh repo view ... --jq` → `PUBLIC main`
  - `gh api user --jq` → `vincent-Lvys 42958499`
- C1-b（L38–L42，exit 0）：`COMMITS 1`、`ERRORS []`。唯一非 merge 提交 `f61a2e3…` 的 author/committer 邮箱均为 `42958499+vincent-Lvys@users.noreply.github.com`，subject 为 `feat(skeleton): add project skeleton, team roles and eval scaffold [ITER-20261228-00-iteration0]`，符合 Conventional Commits + ITER 标签。
- C1-c（写入 QA 产物前，L44–L56）：`CLEAN`（exit 0）；`LOCAL=f61a2e39d7eb948b4deb08acd8d672dc22b58623`、`REMOTE=f61a2e39d7eb948b4deb08acd8d672dc22b58623` → `PUSHED f61a2e3…`（exit 0）；`git log --format='%an | %cn' | sort -u` → `vincent-Lvys | vincent-Lvys`（GitHub 登录名，非个人真实姓名，人工核对通过）。
- **不通过项与原因**：AC1 ④「验收时 `git status --porcelain` 为空」。QA 按 AC11 写出测试计划/报告/原始日志后，`git status --porcelain --untracked-files=all` 显示 4 个 `?? docs/testing/...` 未跟踪文件（`post-qa-artifacts-check.log` L13–L15、`final-snapshot.log` L8–L11），判定 `DIRTY`（`post-qa-artifacts-check.log` L18）；QA 不得执行 `git add/commit/push`，故当前时点工作区 DIRTY，clean 子项不满足。其余 C1-a/C1-b/C1-c 子项在 HEAD `f61a2e3` 上均通过。
- **所需动作（Leader）**：将本迭代全部最终产物（含 QA 产物、独立审校报告、更新后的 ITER 记录）提交并推送；之后复跑 C1-c（期望 `CLEAN` + `PUSHED <新 HEAD>`）。

### AC2 — CI 工作流与 Actions 绿灯：**通过（当前 HEAD）**

- C2-a（L61–L76，exit 0）：`CI_FILE_OK`；关键词 `push:`、`pytest`、`evals/run_all.py`、`--suite schema`、`ls-files` 5/5 `OK`；`OK_INSTALL`。
- C2-b（L79–L84，exit 0）：`HEAD f61a2e39d7eb948b4deb08acd8d672dc22b58623`；`RUNS_FOR_HEAD [{'conclusion': 'success', 'databaseId': 52314940889, 'headBranch': 'main', 'headSha': 'f61a2e39d7eb948b4deb08acd8d672dc22b58623', 'status': 'completed', 'url': 'https://github.com/vincent-Lvys/premise-trading-distill/actions/runs/52314940889'}]`；`CI_GREEN True`。
- 判定：当前 HEAD 的 ci.yml run 为 completed + success 且 headSha 匹配，满足 AC2。**注意**：最终提交生成新 HEAD 后，须按 REQ §5.1 复跑 C2-b，确认新 HEAD 的 ci.yml run 同样 completed + success。

### AC3 — 项目骨架文件：**通过**

- C3-a（L90–L123）：`GITIGNORE_OK`；11 个路径全部 `IGNORED`（`data/x`、`data/cleaned/x.jsonl`、`data/trades.csv`、`data/index.sqlite`、`data/raw.mp4`、`.env`、`x.key`、`x.pem`、`__pycache__/x.pyc`、`.pytest_cache/x`、`x.tmp`）；3 个路径全部 `OK_NOT_IGNORED`（`tests/fixtures/synthetic/x.csv`、`docs/testing/ITER-20261228-00-iteration0-test-plan.md`、`docs/testing/ITER-20261228-00-iteration0-raw/command.log`）。
- C3-b（L125–L160）：`LICENSE` 命中 `MIT License`、`Permission is hereby granted`（2/2）；`OK_CC_BY`；README 9/9 关键词 `OK`（`premise-trading-distill`、`v0`、`状态`、`不构成投资建议`、`pytest`、`evals/run_all.py`、`--suite schema`、`CI`、`语料`）+ `OK_CORPUS_DISCLAIMER`；CHANGELOG `Keep a Changelog` + `ITER-20261228-00-iteration0`（2/2）+ `OK_CHANGELOG_STYLE`。
- C3-c（L162–L168，exit 0）：`NAME premise-trading-distill`；`REQUIRES_PYTHON >=3.10`；`PYTEST_DEPS ['pytest>=8']`；`ERRORS []`。

### AC4 — 团队角色定义与最小团队配置模板：**通过**

- C4-a（L174–L189，exit 0）：`ROLE Leader -> ['leader.md']`、`需求/产品 -> ['requirements-product.md']`、`知识工程师 -> ['knowledge-engineer.md']`、`检索/评测工程师 -> ['retrieval-eval-engineer.md']`、`应用/后端工程师 -> ['app-backend-engineer.md']`、`前端/报告工程师 -> ['frontend-report-engineer.md']`、`测试/QA -> ['qa-engineer.md']`、`领域审校 -> ['domain-reviewer.md']`、`引用/合规审校 -> ['compliance-reviewer.md']`、`发布/运维 -> ['release-ops.md']`；`AGENT_FILES 10`；`ROLES_OK 10 /10`；`ERRORS []`。
- C4-b（L191–L195，exit 0）：`TEMPLATE_ROWS 6`（≥5）；模板章节关键词（`至少 5 个不同 agent`、`Leader`、`需求/产品`、`构建`、`测试/QA`、`独立审校`、`领域审校`、`引用/合规审校`、`不得兼任`、`Leader 不写实现`、`不代签`）全部命中；`ERRORS []`。

### AC5 — 需求/测试目录与模板：**通过**

- C5（L201–L239）：`docs/requirements/README.md` 存在，43 行（≥20）；`docs/testing/README.md` 存在，61 行（≥20）。req 关键词 8/8 `OK`；test 关键词 9/9 `OK`。

### AC6 — 评测骨架：**通过**

- C6（L245–L264）：`RUN_ALL_OK`；`SCHEMA_FILES ['eval_case.schema.json', 'eval_suite.schema.json']`、`ERRORS []`（exit 0）；`grep --suite` 命中 `evals/run_all.py:124`；`OK no corpus ref`；`OK no network import`；运行输出：
  ```text
  suite: schema
  schema_dir: evals/schema
  schema_files: ['eval_case.schema.json', 'eval_suite.schema.json']
  schema self-check OK (2 files)
  EVAL_SCHEMA_EXIT=0
  ```

### AC7 — 合成样例与基础测试：**不通过（待复核）**

- C7 fixture（L271–L274，exit 0）：`SYNTHETIC_FILES ['synthetic-ledger.csv']`；`ERRORS []`（无 `XinShenTrades` 或 `/mnt/e/` 引用）。
- pytest（L280–L287）：`11 passed, 1 warning in 0.37s`；`PYTEST_EXIT=0`（≥3 passed、failed=0、error=0）。warning 来自环境中的第三方插件 `anyio/pytest_plugin.py` 的弃用提示，与项目代码无关。
- 测试类别覆盖（L288–L291）：`TESTS_WITH_schema=2`、`TESTS_WITH_ls-files=4`、`TESTS_WITH_email=2`、`TESTS_WITH_邮箱=2`，三类均 ≥1。
- 初测 clean（L293）：`CLEAN_AFTER_PYTEST`（exit 0，缓存被 `.gitignore` 忽略）。
- **不通过项与原因**：AC7 ④「测试运行后 `git status --porcelain` 仍为空」。QA 写入产物后工作区 DIRTY，未跟踪文件仅为 QA 产出的 `docs/testing/` 文件（非 pytest 缓存）；当前时点 clean 子项不满足。其余 ①–③ 均通过。
- **所需动作（Leader）**：提交并推送 QA 产物后复跑 C7（重点 `CLEAN_AFTER_PYTEST`）；QA 将做全量复测。

### AC8 — 当前生效文档更正：**通过**

- C8-a（L300–L302，exit 0）：`DOC_ERRORS []`（15 个关键词、残留标记、禁用正则、计划首行 `v0.4`、状态行 `已确认`、`开始吧`、§7 勾选规则全部通过）。
- C8-b（L305–L307，exit 0）：`vincent-Lvys 42958499`。
- C8-c（L310–L320，人工核对 `qa-iter0`，2026-12-28）：`CLAUDE.md` §7 中「2026-12-28：用户回复『开始吧』，确认开发计划 `docs/development-plan.md` v0.4（已确认）」为 `[x]`；「2026-12-28：Iteration 0 …」为 `[x]`；未勾选项仅为 Iteration 1/2 与「仍需用户提供」，符合预期。抽查 `CLAUDE.md` L131–L132、L183–L184、L187 与 `docs/development-plan.md` L5/L9–L10/L14/L178/L283/L293 的更正说明与 `gh api user` 一致。

### AC9 — 历史文档与只读语料边界：**通过**

- C9-1（L325–L329，exit 0）：`docs/archive/development-plan-v0.1.md`、`v0.2`、`v0.3` 三份 `sha256sum -c` 均 `OK`。
- C9-2（L331–L338，exit 0）：5 份历史留痕全部 `UNCHANGED`（`ITER-20261227-00/01/02/03`、`REQ-20261227-03`）；`ERRORS []`。
- C9-3（L341–L344）：`find /mnt/e/XinShenTrades -type f -newermt '2026-12-28 00:00' -not -path '/mnt/e/XinShenTrades/premise-trading-distill/*' -print` 输出 0 行。
- C9-4（L345–L347）：`OK no corpus tracked`。

### AC10 — 仓库卫生、隐私与凭据安全：**通过**

- C10-1（L353–L355）：`OK tracked names`（无 `data/`、`.env`、密钥、原始语料/媒体、含 `@` 文件名）。
- C10-2（L357–L362，exit 0）：`SCANNED_FILES 39`、`HITS 0`（全部 git 追踪文本文件邮箱与凭据形状 0 命中；仅允许的 `git@github.com` 不出现于追踪文本也可接受）。
- QA 产物自检（`post-qa-artifacts-check.log` L36–L39，exit 0）：`docs/testing/` 下 4 个文件（含 `README.md` 与 QA 产物）按同一邮箱/凭据正则扫描 `SCANNED_FILES 4`、`HITS 0`；当前 git 追踪 39 个文件复扫仍 `HITS 0`（L43–L46）。待 Leader 提交 QA 产物后应复跑 C10 复核追踪范围扩大至 QA 产物。

### AC11 — 迭代留痕与验收证据：**不通过**

- C11-a（L368–L372，exit 1）：`ITER_ERRORS ['placeholder left: 待独立测试', 'placeholder left: 待实现完成后', 'placeholder left: 待验收后据实填写', 'placeholder left: 待 QA 报告']`；其余项通过：`SUB_AGENTS ['build-core-iter0', 'build-eval-iter0', 'build-roles-iter0', 'compliance-review-iter0', 'domain-review-iter0', 'qa-iter0', 'req-author-iter0']`（7 个不同子 agent ≥4）、`BUILDS ['build-core-iter0', 'build-eval-iter0', 'build-roles-iter0']`（QA 非 build）、9 字段齐、关键 agent 齐、含 `不代签`/`独立`、AC1–AC11 全覆盖。
  - 另记录 ITER 文本陈旧处（非 C11 正则失败，但建议 Leader 更新时一并修正）：`docs/iterations/ITER-20261228-00-iteration0.md` L59 写「AC 已冻结 v1.0」，REQ 当前为 v1.1；L66 写「12 个忽略路径」，AC3 v1.1 已更正为 11 个（11 个 `IGNORED` + 3 个 `OK_NOT_IGNORED`）。
- C11-b 初测（L375–L379，exit 1）：`EVIDENCE_ERRORS ['test plan missing/short', 'test report missing/short', 'raw logs missing/short: files=0 bytes=0', 'review files 0 < 2', 'reviews missing keyword: 结论', 'reviews missing keyword: 领域', 'reviews missing keyword: 合规']`。
  - QA 写出本计划、本报告与原始日志后复跑 C11-b（`post-qa-artifacts-check.log` L29–L33，exit 1）：`RAW_LOG_FILES ['docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log']`、`REVIEW_FILES []`、`EVIDENCE_ERRORS ['review files 0 < 2', 'reviews missing keyword: 结论', 'reviews missing keyword: 领域', 'reviews missing keyword: 合规']`。即 QA 产物三项（plan/report 均 ≥200 字节且含 AC1…AC11，报告含通过/不通过结论；原始日志 ≥200 字节）已满足；**仍缺 `docs/reviews/` 下 ≥2 份文件名含 `ITER-20261228-00` 的独立审校报告**（领域审校 `domain-review-iter0` + 引用/合规审校 `compliance-review-iter0`，每份含结论、合计含 `领域` 与 `合规`、含 `通过/不通过/驳回`），故 C11-b 仍不通过。全部 QA 产物就位后的终态快照见 `final-snapshot.log` L20–L24（`RAW_LOG_FILES` 列出 `C1-C11-raw.log` 与 `post-qa-artifacts-check.log`，`EVIDENCE_ERRORS` 同上 4 项）。
- C11-c（L382–L385，exit 0）：`git tag -l` 输出 0 行（`TAG_LINES=0`），无 tag/Release。
- **所需动作**：
  1. 独立审校 `domain-review-iter0`、`compliance-review-iter0` 各自出具 `docs/reviews/*ITER-20261228-00*.md` 报告（含结论/证据/日期/签名角色），Leader 不得代签；
  2. Leader 补齐 `docs/iterations/ITER-20261228-00-iteration0.md` 的「QA 测试报告摘要」「独立审校结果」「Leader 逐条验收」「失败 / 遗留」「产物路径」并清除全部占位；
  3. Leader 提交并推送最终产物后，QA/Leader 复跑 C1-c、C2-b、C7、C10、C11 复核。

## 4. 失败项清单与责任分工

| 编号 | 失败项 | 实际结果 | 原因 | 责任角色 / 所需动作 |
|---|---|---|---|---|
| F1 | AC1-④ clean（C1-c） | 初测 `CLEAN`；QA 写入产物后 DIRTY（未跟踪 `docs/testing/` 下 QA 产物） | QA 按 AC11 写出测试计划/报告/原始日志，且 QA 不得执行 Git 写操作 | Leader：提交并推送全部最终产物；随后复跑 C1-c |
| F2 | AC7-④ clean（C7） | 初测 `CLEAN_AFTER_PYTEST`；QA 写入产物后 DIRTY（仅 QA 未跟踪产物，pytest 缓存已被忽略） | 同 F1 | Leader：提交推送后复跑 C7 的 `CLEAN_AFTER_PYTEST` |
| F3 | AC11-a ITER 占位 | `ITER_ERRORS` 4 项占位 | ITER 记录尚未填写 QA/审校/验收/产物字段 | Leader：按 QA 报告与审校意见填写并清除占位 |
| F4 | AC11-b 审校报告 | `docs/reviews/` 0 份（<2） | 独立审校尚未出具报告 | `domain-review-iter0`、`compliance-review-iter0`：各出 1 份报告；Leader 不代签 |
| F5 | AC11-b QA 产物（已由 QA 解决） | 初测缺失；写入后存在：test-plan、test-report、raw log（≥200 字节、含 AC1…AC11、含通过/不通过） | 初测早于 QA 写入 | 无（已满足；提交后随仓库追踪） |

**说明**：F1/F2 并非实现缺陷，而是 QA 产物尚未提交导致的时点性状态；按 REQ §5.1/§6.4，需在最终提交后复跑 C1-c、C2-b（以及 C7/C10/C11）并由 Leader 记录复核结果。若 Leader 提交 QA 产物以外的内容导致 HEAD 变化，AC2 的 CI 绿灯也需对最终 HEAD 重新确认。

## 5. 未覆盖项与限制

1. 本报告是 QA **初测**报告（基线 HEAD `f61a2e3`，QA 产物写出前执行 C1–C11）；最终 `HEAD`（含 QA 产物、审校报告、更新后的 ITER）尚未生成，AC1-c/C2-b/AC7-clean/AC10 追踪范围/AC11 必须在最终提交后复测或由 Leader 按 REQ §5.1 终验复核并记录。
2. 审校结论（领域边界、合规引用、邮箱/凭据人工复核、投资建议措辞）由独立审校角色负责，不在 QA 本报告范围内；QA 不对其结论负责或代签。
3. C9 只读语料检查基于系统时钟与文件 mtime（`-newermt '2026-12-28 00:00'`），结果为 0 行；未对只读语料内容做深度 diff。
4. 未覆盖 Iteration 1–9 的功能/验收内容。
5. 未发现 AC 文本本身的不可判定/矛盾问题（REQ v1.1 AC3 计数口径与 C3-a 的 11 条路径一致）。

## 6. 独立性声明与 QA 签名

- 本报告由独立测试/QA 工程师 `qa-iter0` 出具；`qa-iter0` 未参与本迭代任何实现（非 `build-*`），未修改 `src/`、`evals/`、`tests/`、知识资产、冻结 AC、ITER 记录、审校报告或只读语料。
- 测试期间未执行 `git add`、`git commit`、`git push`、`git tag` 或任何 Git 写操作。
- QA 只对 AC1–AC11 的测试结果负责；**不代签** Leader 的逐条验收结论，也不代签独立审校结论。
- 签署：`qa-iter0`（独立测试/QA），2026-12-28。

## 7. 证据路径清单

- 测试计划：`docs/testing/ITER-20261228-00-iteration0-test-plan.md`
- 测试报告：`docs/testing/ITER-20261228-00-iteration0-test-report.md`
- 原始日志 1（初始全量 C1–C11）：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log`
- 原始日志 2（QA 产物写入后复检）：`docs/testing/ITER-20261228-00-iteration0-raw/post-qa-artifacts-check.log`
- 原始日志 3（全部 QA 产物就位后的终态快照）：`docs/testing/ITER-20261228-00-iteration0-raw/final-snapshot.log`
- 原始日志 4（最终复测全量 C1–C11，HEAD `22b974b`）：`docs/testing/ITER-20261228-00-iteration0-raw/final-retest.log`
- 被测产物：`.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml`、`.github/workflows/ci.yml`、`.claude/agents/`、`docs/requirements/README.md`、`docs/testing/README.md`、`evals/`、`tests/`、`tests/fixtures/synthetic/`、`CLAUDE.md`、`docs/development-plan.md`、`docs/archive/`、`docs/iterations/ITER-20261228-00-iteration0.md`、`docs/reviews/`、`docs/testing/ITER-20261228-00-iteration0-raw/`

## 8. 最终复测（HEAD 22b974b）

> 说明：第 1–7 节为 2026-12-28 初测（HEAD `f61a2e3`）的原始记录，按要求原样保留；本章为 Leader 完成最终文档提交并推送后的独立全量复测记录。

### 8.1 触发与执行信息

- 触发：Leader 通知最终文档提交已推送至 `main`，`HEAD = 22b974b586e325af79d4a386e0b80911be7a7d2f`（提交信息 `docs(iteration0): add QA evidence, independent reviews and acceptance record [ITER-20261228-00-iteration0]`），包含 QA 产物、`docs/reviews/` 两份独立审校报告（domain/compliance 均结论通过）与已实填并清除占位的 ITER 记录；GitHub Actions `ci.yml` run `52316659449` 已 completed + success。
- 执行时间（UTC）：2026-12-28T14:36:16Z — 2026-12-28T14:36:27Z；在写入本轮 QA 日志/更新本报告之前完整执行 C1–C11。
- 被测 HEAD：`22b974b586e325af79d4a386e0b80911be7a7d2f`，分支 `main`；本地 `HEAD` 与远程 `main` 一致；提交数 2（`f61a2e3`、`22b974b`），全部非 merge 提交符合提交规范。
- 执行前工作区：`CLEAN`（`git status --porcelain` 为空）；执行前 `git ls-files` 46 个追踪文件（含 QA 产物、2 份审校报告与实填后的 ITER 记录）。
- 环境：Python 3.12.3；pytest 9.2.0；gh 2.45.0（已登录 `vincent-Lvys`）。
- 原始日志：`docs/testing/ITER-20261228-00-iteration0-raw/final-retest.log`（15,908 字节，完整命令、原始输出与退出码；以下行号均指该文件）。

### 8.2 最终复测逐条结论（AC1–AC11）

| AC | 最终结论 | 关键计数 / 退出码（实际执行） | 证据（`final-retest.log` 行号） |
|---|---|---|---|
| AC1 | **通过** | C1-a exit 0：`true`、`main`、origin `git@github.com:vincent-Lvys/premise-trading-distill.git`、`PUBLIC main`、`vincent-Lvys 42958499`；C1-b exit 0：`COMMITS 2`、`ERRORS []`；C1-c exit 0：`CLEAN`、`LOCAL=REMOTE=22b974b586e325af79d4a386e0b80911be7a7d2f` → `PUSHED`、author/committer name 均为 `vincent-Lvys`（登录名，非真实姓名，人工核对通过） | L18–L56 |
| AC2 | **通过** | C2-a exit 0：`CI_FILE_OK`、5/5 关键词 `OK`、`OK_INSTALL`；C2-b exit 0：`HEAD 22b974b586e325af79d4a386e0b80911be7a7d2f`、`RUNS_FOR_HEAD [{'conclusion': 'success', 'databaseId': 52316659449, 'headBranch': 'main', 'headSha': '22b974b586e325af79d4a386e0b80911be7a7d2f', 'status': 'completed', 'url': 'https://github.com/vincent-Lvys/premise-trading-distill/actions/runs/52316659449'}]`、`CI_GREEN True` | L58–L84 |
| AC3 | **通过** | C3-a `GITIGNORE_OK`、11 个 `IGNORED`、3 个 `OK_NOT_IGNORED`；C3-b LICENSE 2/2 + `OK_CC_BY`、README 9/9 + `OK_CORPUS_DISCLAIMER`、CHANGELOG 2/2 + `OK_CHANGELOG_STYLE`；C3-c `ERRORS []` exit 0 | L87–L168 |
| AC4 | **通过** | C4-a `AGENT_FILES 10`、`ROLES_OK 10 /10`、`ERRORS []` exit 0；C4-b `TEMPLATE_ROWS 6`、`ERRORS []` exit 0 | L171–L195 |
| AC5 | **通过** | `docs/requirements/README.md` 43 行、`docs/testing/README.md` 61 行；req 8/8 OK；test 9/9 OK | L198–L239 |
| AC6 | **通过** | `RUN_ALL_OK`；`SCHEMA_FILES ['eval_case.schema.json', 'eval_suite.schema.json']`、`ERRORS []`；`--suite` 命中；`OK no corpus ref`、`OK no network import`；`EVAL_SCHEMA_EXIT=0` 且输出含 `schema` | L242–L264 |
| AC7 | **通过** | `SYNTHETIC_FILES ['synthetic-ledger.csv']`、`ERRORS []`；`PYTEST_EXIT=0`、`11 passed, 1 warning in 0.43s`；`TESTS_WITH_schema=2`、`ls-files=4`、`email=2`、`邮箱=2`；`CLEAN_AFTER_PYTEST` exit 0 | L267–L293 |
| AC8 | **通过** | C8-a `DOC_ERRORS []` exit 0；C8-b `vincent-Lvys 42958499` exit 0；C8-c §7 勾选人工核对通过（v0.4 已确认 `[x]`、Iteration 0 `[x]`） | L297–L320 |
| AC9 | **通过** | archive `sha256sum -c` 3/3 `OK` exit 0；历史 5/5 `UNCHANGED`、`ERRORS []` exit 0；`find` 输出 0 行；`OK no corpus tracked` | L322–L347 |
| AC10 | **通过** | `OK tracked names`；`SCANNED_FILES 46`（覆盖 QA 产物、2 份审校报告、实填后的 ITER 记录）、`HITS 0` exit 0 | L350–L360 |
| AC11 | **通过** | C11-a exit 0：`ITER_ERRORS []`（9 字段实填、无占位；`SUB_AGENTS` 7 个、`BUILDS` 3 个、QA 非 build、含不代签/独立、AC1–AC11 全覆盖）；C11-b exit 0：`RAW_LOG_FILES [C1-C11-raw.log, final-snapshot.log, post-qa-artifacts-check.log]`、`REVIEW_FILES ['ITER-20261228-00-compliance-review.md', 'ITER-20261228-00-domain-review.md']`、`EVIDENCE_ERRORS []`；C11-c exit 0：`TAG_LINES=0`（`git tag -l` 0 行） | L365–L385 |

### 8.3 最终结论与收尾说明

- **最终复测通过 11/11**（AC1–AC11 全部通过；被测 HEAD `22b974b586e325af79d4a386e0b80911be7a7d2f`，工作区干净、已推送、CI run `52316659449` completed+success）。
- 初测失败/待复核项 F1–F5 在最终复测中全部关闭：C1-c `CLEAN`+`PUSHED`（F1）、C7 `CLEAN_AFTER_PYTEST`（F2）、C11-a `ITER_ERRORS []`（F3）、C11-b 两份独立审校报告齐备且 `EVIDENCE_ERRORS []`（F4）、QA 产物已进入仓库追踪范围（F5）。
- **时点说明（如实记录）**：本章 11/11 判定对应被测 HEAD `22b974b`（QA 本轮写入之前）。QA 为留存复测证据新增 `docs/testing/ITER-20261228-00-iteration0-raw/final-retest.log` 并更新本报告后，工作区再次出现未提交改动（`?? ...final-retest.log` 与 ` M ...test-report.md`，仅 `docs/testing/` 下 QA 产物；QA 不执行 Git 写操作）。Leader 提交并推送本轮 QA 更新后，若 `HEAD` 变化，建议按 REQ §5.1/§6.4 对最新 `HEAD` 复跑 C1-c（`CLEAN` + `PUSHED`）与 C2-b（新 `HEAD` 的 ci.yml run `completed` + `success`）作最终确认。
- 独立性与不代签：本章仍由 `qa-iter0` 独立出具，未修改实现、AC、ITER、`docs/reviews/` 或其他文档；不代签 Leader 终验或独立审校结论。
- 签署：`qa-iter0`（独立测试/QA），2026-12-28。
