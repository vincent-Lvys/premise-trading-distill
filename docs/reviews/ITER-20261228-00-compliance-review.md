# ITER-20261228-00-iteration0 引用/合规独立审校报告

- 报告日期：2026-12-28
- 审校角色：`compliance-review-iter0`（引用/合规审校；独立于构建角色与 QA，未参与本迭代任何实现）
- 迭代 / 需求：`ITER-20261228-00-iteration0` / `REQ-20261228-00-iteration0`（v1.1 冻结 AC；依据 REQ §6 验收方法第 1 项「引用/合规审校」职责、AC9、AC10 及 REQ §5.1 扫描范围约定）
- 审校对象：`/mnt/e/XinShenTrades/premise-trading-distill` 工作区（39 个 git 追踪文件 + 5 个未跟踪的 QA 产物文件 = 44 个文本文件，另含本报告自身）与 GitHub 远程仓库 `vincent-Lvys/premise-trading-distill`（只读核对）
- 审校方式：只读命令与扫描（`git` / `gh` / `grep` / Python 标准库）；只写入本报告；未执行任何 git 写操作，未修改任何实现、AC、ITER、QA 或语料文件。
- 结论：**通过**（引用/合规审校范围；理由与证据见第 1–3 节；流程性待办见第 4–5 节）

## 1. 结论与理由

**引用/合规审校范围结论：通过。** 逐项核对结果如下，均由独立复跑的命令/扫描输出支撑（详见第 3 节）：

1. **隐私 / 凭据 / 个人邮箱（AC10 ②）**：对 44 个文本文件（39 个追踪文件 + 5 个待提交 QA 产物）执行邮箱形状与凭据形状扫描，结果 `SCANNED_FILES 44`、`HITS 0`、退出码 0。包含允许例外在内的邮箱形状命中合计 8 处，经逐条核对全部属 AC10 明文豁免的两类地址（git 协议地址例外 5 处、GitHub noreply 域地址例外 3 处；全部位于未追踪的 QA 产物中），**无个人邮箱、无真实姓名、无 token/password/secret/API key/私钥/Cookie 形状**。
2. **仓库卫生（AC10 ①）**：`git ls-files` 文件名扫描输出 `OK tracked names`（退出码 0），无 `data/`、`.env*`、`*.key`/`*.pem`、`id_rsa*`/`id_ed25519*`、`cookies*`、`credentials*`/`secrets*`/`*token*`、个人交割单、媒体/原始语料/转写文件、含 at 符号（U+0040）的文件名；工作区不存在 `data/` 目录，且 `git check-ignore -v data/x data/cleaned/x.jsonl` 命中 `.gitignore:2:/data/`。
3. **版权 / 语料边界（AC9 ④ 及 README/LICENSE/.gitignore）**：`LICENSE` 为 MIT 全文（L1–L21）并附文档/知识卡 CC BY 4.0 说明（L25–L35）及第三方短引文权利声明（L34–L35）；`README.md` L17–L22 明确「原始语料不入库」、不收录/不提交/不包含原始视频、完整文字稿、Discord 消息原文、Notion 全文、课本全文或个人交易数据；`git ls-files` 语料扫描输出 `OK no corpus tracked`；未发现原文大段抄录；外部参考资料均带 URL 与许可记录（`docs/references/data-cleaning-practices.md` L54–L65）；未复制参考项目代码。
4. **投资建议 / 收益承诺措辞**：`README.md` L5、L65 与 `pyproject.toml` L8 均有「不构成投资建议」声明；禁用词（稳赚、保证胜率等）原始命中全部位于禁止性规则、角色边界或验收标准语境（如 `CLAUDE.md` L28、`.claude/agents/app-backend-engineer.md` L31、`docs/development-plan.md` L188/L190），剔除否定/禁止语境后扫描结果 `NO_POSITIVE_PROMISE_WORDING`（0 命中）；角色定义、合成 fixture、eval schema、QA 报告均无收益承诺或具体买卖指令。
5. **历史文档处理（AC9 ①②③）**：`docs/archive/` 3 份归档 sha256 与 REQ C9 基线一致（`sha256sum -c` 3/3 `OK`，退出码 0）；5 份历史留痕文件 sha256 与基线一致（5/5 `UNCHANGED`，`ERRORS []`，退出码 0）；项目外 `/mnt/e/XinShenTrades/**` 自 2026-12-28 00:00 起被修改文件数 = 0（`find` 输出 0 行）。
6. **账号 / 仓库表述核对**：`gh auth status` 显示已登录账号 `vincent-Lvys`（退出码 0）；`gh api user` 输出 `vincent-Lvys 42958499`；`gh repo view` 输出 `PUBLIC main`；远程 `main` 最新 commit SHA 与本地 `HEAD` 一致（`f61a2e39d7eb948b4deb08acd8d672dc22b58623`）；提交 author/committer 名为 `vincent-Lvys`、邮箱为 GitHub noreply 域地址，与 AC1-b 期望一致；旧候选 `DucklingDev`（ID `20486596`）在 `CLAUDE.md` 与 `docs/development-plan.md` 的每一处出现均同时带「作废/旧候选/原候选/更正/非本项目」标记（脚本核对 `BAD_LINES []`），仅在 `docs/archive/` 与 2026-12-27 历史留痕中保留为历史记录（REQ §5.1 扫描范围约定允许）。

**附条件说明（不影响本合规审校结论，但影响 AC11 最终验收）**：

- 审校时 `docs/iterations/ITER-20261228-00-iteration0.md` 仍有 5 处占位/待填字段（L78、L82、L86、L90、L100：QA 测试报告摘要、独立审校结果、Leader 逐条验收、失败/遗留、产物路径），且 5 个 QA 产物文件与审校报告尚未被 Leader 提交/推送（`git ls-files` 仍为 39 个文件）。
- 按 AC11 与 REQ §5.1 前置条件，最终验收前须由 Leader 清除 ITER 占位、填写独立审校结果与逐条验收记录、提交并推送全部最终产物，随后复扫 C1-c（`CLEAN` + `PUSHED`）、C2-b（新 `HEAD` 的 CI run `completed` + `success`）、C10（追踪范围扩大到 QA 产物与审校报告）与 C11。**该项属 Leader 流程待办，非合规缺陷**：合规审校本身通过，最终验收前需 Leader 清除 ITER 占位并完成最终提交复扫。
- 本报告只代表**引用/合规审校**结论，不代签领域审校、QA 测试结论与 Leader 终验结论。

## 2. 审校依据、独立性与不代签声明

- **依据**：`REQ-20261228-00-iteration0` v1.1 §6 验收方法第 1 项（引用/合规审校职责：独立核对个人邮箱/凭据/隐私/版权/投资建议措辞、来源与引用、`git ls-files` 与全仓库扫描、`data/` 未追踪、历史文档处理，出 `docs/reviews/` 报告）、AC9、AC10、§5.1 扫描范围与时间窗约定；`CLAUDE.md` §1.6/§1.7/§1.8、§4；`docs/development-plan.md` §4.1/§8。
- **独立性声明**：`compliance-review-iter0` 未参与本迭代任何实现（非 `build-*`、非 `req-author-iter0`、非 `qa-iter0`、非 Leader），未撰写或修改任何实现文件、冻结 AC、ITER 记录、QA 产物、历史文档或只读语料；本次审校全部为只读检查，未执行 `git add` / `git commit` / `git push` / `git tag` 或任何远程写操作；唯一写入为本报告 `docs/reviews/ITER-20261228-00-compliance-review.md`。
- **不代签声明**：本报告仅出具「引用/合规审校」结论；不代签领域审校 `domain-review-iter0` 的体系边界审校结论，不代签独立测试/QA `qa-iter0` 的 AC1–AC11 测试结论，不代替 Leader `team-lead` 做逐条验收签字。文中引用的 QA 报告数字仅作为交叉核对参考，不作为本报告的证据来源。
- **扫描口径**：邮箱形状与凭据形状正则取自 REQ §5.1 C10（邮箱地址形状正则在报告与命令中以 `chr(64)` 拼接构造，不在本文件中出现地址字面量；允许例外为 git 协议地址与 GitHub noreply 域地址）；扫描范围同时覆盖当前 `git ls-files` 的 39 个追踪文件与 `git ls-files --others --exclude-standard` 的 5 个待提交 QA 产物，合计 44 个文本文件，另对本报告自身做同等自查（见第 6 节）。

## 3. 逐项核对与证据

### 3.1 隐私 / 凭据 / 个人邮箱（AC10 ②）

命令与结果（在项目根目录 `/mnt/e/XinShenTrades/premise-trading-distill` 执行）：

```text
$ python3 - <<'PY'   # 与 REQ §5.1 C10 等价的邮箱/凭据形状扫描（含未跟踪 QA 产物）
TRACKED 39 UNTRACKED 5 SCANNED_FILES 44 HITS 0
SCAN_EXIT=0
```

- 追踪文件单独扫描：`SCANNED_FILES 39`、`HITS 0`，退出码 0（与 QA 报告 C10-2 一致，本审校独立复跑）。
- 待提交 QA 产物（5 个文件）纳入扫描后仍 `HITS 0`。
- 凭据/私钥形状（`ghp_` 前缀长串、GitHub PAT 前缀长串、PEM 私钥头形状、`AKIA` 前缀形状、`sk-` 前缀长串）0 命中；仓库内未出现 `gh auth status` 的 token 值（`gh` 输出自身已掩码，且未被写入仓库）。
- 含允许例外的邮箱形状命中合计 8 处，逐条核对如下（均非个人邮箱）：
  - git 协议地址例外 5 处：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` L8（说明文字）、L29（`origin` URL 输出）；`docs/testing/ITER-20261228-00-iteration0-test-plan.md` L121（扫描口径说明）；`docs/testing/ITER-20261228-00-iteration0-test-report.md` L43（`origin` URL 记录）、L108（扫描口径说明）。
  - GitHub noreply 域地址例外 3 处：`docs/testing/ITER-20261228-00-iteration0-test-plan.md` L32、L58；`docs/testing/ITER-20261228-00-iteration0-test-report.md` L46。
- 本地用户主目录路径：`docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` L278–L279 含 pytest 第三方插件（`anyio/pytest_plugin.py`）弃用告警输出的本机用户主目录路径（系统账户名）。该内容不是邮箱、不是凭据、不是真实姓名，不触发 AC10 正则；属低敏感度隐私卫生观察项（见第 4 节 #3）。
- 个人真实姓名 / 其他个人邮箱：0 命中（扫描与人工抽查；提交身份为 GitHub 登录名 `vincent-Lvys`，非真实姓名）。

### 3.2 仓库卫生（AC10 ① / AC9 ④）

```text
$ git ls-files | grep -Ei '(^|/)data(/|$)|(^|/)(\.env|.*\.key|.*\.pem|id_rsa.*|id_ed25519.*|cookies?.*|credentials?.*|secrets?\.(json|ya?ml)|.*token.*)(/|$)|\.(mp4|srt|wav|m4a|mp3)$|\.raw\.txt$|(^|/)(transcripts|transcripts_fixed|transcripts_zh|discord|notion|corpus)/|AT_SIGN' || echo "OK tracked names"
OK tracked names
EXIT=0

# 注：命令块中的 AT_SIGN 为 at 符号（U+0040）的占位写法（避免在报告中写入地址形状字面量），
# 实际执行时与 REQ §5.1 C10 文件名正则的 at 符号分支等价。

$ ls -ld data
ls: cannot access 'data': No such file or directory

$ git check-ignore -v data/x data/cleaned/x.jsonl
.gitignore:2:/data/	data/x
.gitignore:2:/data/	data/cleaned/x.jsonl

$ git ls-files | grep -Ei '(^|/)(data|transcripts|transcripts_fixed|transcripts_zh|discord|notion|cleaned)/|\.(mp4|srt|wav|m4a|mp3)$|\.raw\.txt$|XinShenTrades_课本' || echo "OK no corpus tracked"
OK no corpus tracked
```

- 追踪文件清单共 39 个：根目录 7 个（`.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml`、`CLAUDE.md`、`.github/workflows/ci.yml`）、`.claude/agents/` 11 个（10 角色 + `README.md`）、`docs/` 14 个、`evals/` 3 个、`tests/` 4 个；无任何 `data/`、凭据、媒体、语料或含 at 符号文件名。
- `.gitignore` 覆盖 `data/`（含 `data/cleaned/` 经目录规则忽略）、`.env*`、`*.key`、`*.pem`、`id_rsa*`、`id_ed25519*`、`cookies*`、`credentials*`、`secrets*`、`/corpus/`、`/transcripts*`、`/discord/`、`/notion/`、`*.mp4`/`*.srt`/`*.wav`/`*.m4a`/`*.mp3`/`*.raw.txt`、`*.sqlite`/`*.db`、`/trades*`/`/ledger*`/`/交割单*`、缓存与临时文件（`.gitignore` L1–L62）。
- 说明：5 个 QA 产物当前为未跟踪状态，尚未进入 `git ls-files`；本报告已将它们纳入同口径扫描（44 个文件，0 命中）。Leader 提交后须按 REQ §5.1 复跑 C10 复核追踪范围。

### 3.3 版权 / 语料边界（AC9 ④ + LICENSE / README / .gitignore / 参考来源）

| 检查项 | 证据 | 结论 |
|---|---|---|
| 代码许可 MIT 全文 | `LICENSE` L1–L21（`MIT License`、`Permission is hereby granted` 等） | 符合 |
| 文档/知识卡 CC BY 4.0 说明 | `LICENSE` L25–L35；`README.md` L53–L57 | 符合 |
| 第三方短引文权利说明 | `LICENSE` L34–L35；`README.md` L22 | 符合 |
| 原始语料不入库声明 | `README.md` L17–L22（「原始语料不入库」；不收录/不提交/不包含原始视频、完整文字稿、Discord 消息原文、Notion 全文、课本全文或个人交易数据） | 符合 |
| 语料文件未追踪 | `git ls-files` 语料扫描 `OK no corpus tracked`；`data/` 不存在且被忽略 | 符合 |
| 原文大段抄录 | 转写时间码格式扫描仅命中 `CLAUDE.md` L46 的引用格式示例；块引用均为项目自述文本（最长约 270 字符）；无课文/文字稿/Discord/Notion 大段原文 | 未发现 |
| 外部参考资料来源可溯源 | `docs/references/data-cleaning-practices.md` L54–L65 逐项记录来源 URL、许可（Apache-2.0 / CC BY 4.0 / 未标注等）与借鉴点/不采用项；`docs/development-plan.md` §7 同样列出 | 符合 |
| 参考项目代码复制 | 仓库内仅有自写代码（`evals/run_all.py`、`tests/*.py`、CI 脚本）；`docs/development-plan.md` §4 声明不复制参考项目代码 | 未发现 |
| 来源引用可溯源 | 本迭代为骨架，无知识卡/规则条目；`README.md`、`CLAUDE.md`、`docs/development-plan.md`、REQ/ITER 均以章节号（如 `CLAUDE.md` §3、计划 §5）或文件路径互引；无编造外部来源 | 符合 |

观察项（低，非违规）：追踪文档（如 `CLAUDE.md` L5/L36–L41/L131、`docs/development-plan.md`、`docs/testing/*`）含本机绝对路径 `/mnt/e/XinShenTrades/...`，其中包含语料目录名；这些是项目文档而非语料文件，不违反 AC9/AC10。`docs/development-plan.md` §4.1 清洗门禁 4 已要求在公开产物发布前替换为 `$XINSHEN_CORPUS_DIR` 占位符，建议 Iteration 2/9 发布前统一处理（见第 4 节 #4）。

### 3.4 投资建议 / 收益承诺措辞

```text
$ grep -rnE '稳赚|保证胜率|稳赢|包赚|必赚|躺赚|收益承诺|保本保收益|荐股|带单|喊单|保证收益|无风险|目标价|买入信号|卖出信号|建议买入|建议卖出|必涨|必跌' --exclude-dir=.git . | grep -vE '不得|不出现|禁止|无投资建议|0 命中|是否出现|不提供投资建议|不承诺|不构成投资建议|不得出现'
（无输出）
$ ... || echo "NO_POSITIVE_PROMISE_WORDING"
NO_POSITIVE_PROMISE_WORDING
```

- 原始命中逐条人工核对，全部为「禁止/检查/验收标准」语境：`CLAUDE.md` L28；`.claude/agents/app-backend-engineer.md` L31；`.claude/agents/frontend-report-engineer.md` L30；`.claude/agents/compliance-reviewer.md` L16；`.claude/agents/domain-reviewer.md` L3、L17；`docs/development-plan.md` L188、L190（及归档 v0.2/v0.3 对应行）；`REQ-20261228-00-iteration0.md` L73、L84、L565。无任何正向收益承诺、荐股或具体买卖指令。
- 免责声明：`README.md` L5（「仅用于学习与研究，**不构成投资建议**；不提供自动下单、不预测行情价格、不承诺任何交易结果」）、L65（「不构成投资建议；交易有风险，任何决策与后果由使用者自行承担」）；`pyproject.toml` L8 描述含「不构成投资建议」；`README.md` L10–L14 如实写明三个能力「尚未实现，将在后续迭代交付，现在不可用」，未把未实现能力写成已实现。
- 合成 fixture：`tests/fixtures/synthetic/synthetic-ledger.csv` 为 2030 年虚构合约与 `synthetic placeholder row` 标注的占位数据，无真实个人数据、无交易建议。
- eval 骨架：`evals/schema/eval_case.schema.json`、`eval_suite.schema.json` 为中性结构定义，无投资建议或收益承诺；`evals/run_all.py` 仅做 schema 自检。
- 角色定义：10 个角色文件的硬边界均含「不提供投资建议」或「不得出现稳赚/保证胜率类表述」「不接下单 API / 不自动下单」等约束；无任何角色被要求给出买卖建议。
- QA 产物：`docs/testing/` 测试计划/报告/原始日志仅引用禁用词作为扫描与验收标准，无收益承诺措辞。

### 3.5 历史文档处理（AC9 ①②③）

```text
$ sha256sum -c <<'EOF'   # docs/archive 3 份基线来自 REQ §5.1 C9
docs/archive/development-plan-v0.1.md: OK
docs/archive/development-plan-v0.2.md: OK
docs/archive/development-plan-v0.3.md: OK
EXIT=0

$ python3 - <<'PY'   # 历史 5 份 sha256 与 REQ C9 基线对比
UNCHANGED docs/iterations/ITER-20261227-00-planning.md
UNCHANGED docs/iterations/ITER-20261227-01-plan-v0.2.md
UNCHANGED docs/iterations/ITER-20261227-02-corpus-cleaning-plan.md
UNCHANGED docs/iterations/ITER-20261227-03-team-roles-github.md
UNCHANGED docs/requirements/REQ-20261227-03-team-roles-github.md
ERRORS []
HIST_EXIT=0

$ find /mnt/e/XinShenTrades -type f -newermt '2026-12-28 00:00' -not -path '/mnt/e/XinShenTrades/premise-trading-distill/*' | wc -l
FIND_COUNT=0
```

- `docs/archive/` 3 份归档未改（sha256 逐字节一致）。
- 5 份历史留痕文件均为 `UNCHANGED`（未追加更正说明，也不需要）；历史文件中保留的 `DucklingDev` 属历史记录，REQ §5.1 明确不纳入 AC8 当前口径扫描。
- 项目外只读语料目录自 2026-12-28 00:00 起修改文件数 = 0（未发现本迭代造成任何修改）。
- 当前生效文档（`CLAUDE.md`、`docs/development-plan.md`）中 `DucklingDev` 每行均带更正标记（`CLAUDE.md` L132、L187；`docs/development-plan.md` L10、L14、L178、L217、L283、L293；脚本核对 `BAD_LINES []`），且独立复跑 C8-a 得 `DOC_ERRORS []`（退出码 0）。

### 3.6 账号 / 仓库表述核对

```text
$ gh auth status
github.com
  Logged in to github.com account vincent-Lvys
  Active account: true
  Token scopes: 'admin:public_key', 'gist', 'read:org', 'repo', 'workflow'
EXIT=0

$ gh api user --jq '.login + " " + (.id|tostring)'
vincent-Lvys 42958499
EXIT=0

$ gh repo view vincent-Lvys/premise-trading-distill --json visibility,defaultBranchRef --jq '.visibility + " " + .defaultBranchRef.name'
PUBLIC main

$ gh api repos/vincent-Lvys/premise-trading-distill/commits/main --jq .sha
f61a2e39d7eb948b4deb08acd8d672dc22b58623
$ git rev-parse HEAD
f61a2e39d7eb948b4deb08acd8d672dc22b58623

$ git rev-list --count HEAD
1
$ git tag -l | wc -l
0
$ gh api repos/vincent-Lvys/premise-trading-distill/tags --jq 'length'
0

$ gh run list --repo vincent-Lvys/premise-trading-distill --workflow ci.yml --limit 5 --json databaseId,headSha,status,conclusion,url
[{"conclusion":"success","databaseId":52314940889,"headSha":"f61a2e39d7eb948b4deb08acd8d672dc22b58623","status":"completed","url":"https://github.com/vincent-Lvys/premise-trading-distill/actions/runs/52314940889"}]
```

- `gh auth status` / `gh api user` 返回 `vincent-Lvys`（ID `42958499`），与 `CLAUDE.md` L131/L187、`docs/development-plan.md` L10/L14/L283/L293、REQ 头部及 ITER「输入证据」表述一致；仓库为 public、默认分支 `main`；本地 `HEAD` 已推送（远程 `main` SHA 一致）；无本地/远程 tag 或 Release。
- 提交身份：`git log -1 --format=fuller` 显示 author/committer 名均为 `vincent-Lvys`（GitHub 登录名，非真实姓名），邮箱均为 GitHub noreply 域地址；唯一提交 subject 为 `feat(skeleton): add project skeleton, team roles and eval scaffold [ITER-20261228-00-iteration0]`。
- 旧候选 `DucklingDev`（ID `20486596`）已在当前口径中逐行标注「作废/旧候选/原候选/更正/非本项目」，且未出现在任何当前口径的禁用残留中（`DOC_ERRORS []`）。

### 3.7 迭代留痕 / 团队合规（AC11 相关交叉核对，非本审校签字范围）

- **角色与独立性**：`docs/iterations/ITER-20261228-00-iteration0.md` L13–L24 列明 Leader（`team-lead`）、需求/产品 `req-author-iter0`、构建 `build-core-iter0` / `build-roles-iter0` / `build-eval-iter0`、独立测试/QA `qa-iter0`、领域审校 `domain-review-iter0`、引用/合规审校 `compliance-review-iter0`，共 7 个不同 agent（≥5），QA 未兼任构建，含「不代签」「独立」表述；L15/L22 明确各审校独立于实现。
- **QA 独立性**：`qa-iter0` 仅写入 `docs/testing/` 下 5 个未跟踪文件（test-plan 19,668 字节、test-report 20,952 字节、`C1-C11-raw.log` 15,927 字节、`post-qa-artifacts-check.log` 2,567 字节、`final-snapshot.log` 1,374 字节），未执行 git 写操作（HEAD 仍为 `f61a2e3…`，`git status` 仅显示 `?? docs/testing/...`）；测试报告 L145–L148 含独立性与不代签声明。
- **迭代记录状态**：ITER 9 字段标题齐全（需求 ID 与 AC、参与角色、输入证据、QA 测试报告摘要、独立审校结果、Leader 逐条验收、失败/遗留、来源引用、产物路径），但「QA 测试报告摘要」「独立审校结果」「Leader 逐条验收」「失败 / 遗留」「产物路径」5 处仍为占位（L78、L82、L86、L90、L100），且 L4 状态为「进行中」、L59 写「AC 已冻结 v1.0」（REQ 当前为 v1.1）、L66 写「12 个忽略路径」（AC3 v1.1 已对齐为 11 个路径）——**待 Leader 更新并清除占位**。
- **审校报告**：本审校开始时 `docs/reviews/` 目录不存在（0 份审校报告）；本报告写入后为 1 份（引用/合规审校）；领域审校报告由 `domain-review-iter0` 另行出具（本报告不代签、不代写）。
- **git 写操作**：本审校未执行任何 git 写操作；当前无 tag/Release。

## 4. 发现的问题与观察项

**合规硬性违规：0 项。** 未发现个人邮箱、凭据/私钥、真实姓名、`data/` 追踪、语料追踪、版权侵犯、投资建议/收益承诺措辞或历史文档/只读语料被改。

| 编号 | 级别 | 位置 | 描述 | 建议 |
|---|---|---|---|---|
| 1 | 流程待办（非合规缺陷） | `docs/iterations/ITER-20261228-00-iteration0.md` L78、L82、L86、L90、L100 | 5 处占位待 Leader 按 QA 报告与两份独立审校报告填写；AC11 要求最终无占位 | Leader 逐条验收时填写「QA 测试报告摘要」「独立审校结果」「Leader 逐条验收」「失败 / 遗留」「产物路径」并清除占位；提交后复扫 C11 |
| 2 | 流程待办（非合规缺陷） | `docs/testing/*`（5 个未跟踪文件）、`docs/reviews/`（本报告等） | QA 产物与审校报告尚未 commit/push；当前 `git ls-files` 仍为 39 个文件 | Leader 提交并推送全部最终产物后复跑 C1-c（`CLEAN` + `PUSHED`）、C2-b（新 HEAD 的 CI run）、C10（追踪范围含 QA 产物与审校报告）、C11 |
| 3 | 低（隐私卫生建议） | `docs/testing/ITER-20261228-00-iteration0-raw/C1-C11-raw.log` L278–L279 | pytest 第三方插件 anyio 弃用告警输出含本机用户主目录路径（系统账户名）；不是邮箱/凭据/真实姓名，不触发 AC10 正则 | 建议 Leader 提交前酌情脱敏（替换为占位路径并注明脱敏方式，不得改变命令/输出语义与退出码）；不脱敏也可接受（低敏感度） |
| 4 | 低（文档清洁建议） | `CLAUDE.md` L5/L36–L41/L131、`docs/development-plan.md`、`docs/testing/*` 等 | 追踪文档含本机绝对路径 `/mnt/e/XinShenTrades/...`（含语料目录名）；非语料文件，不违反 AC9/AC10；计划 §4.1 门禁 4 要求公开产物发布前以占位符替换 | Iteration 2 清洗产物与 Iteration 9 公开发布前统一替换为 `$XINSHEN_CORPUS_DIR`；Iteration 0 不阻塞 |
| 5 | 低（文档一致性建议） | `docs/iterations/ITER-20261228-00-iteration0.md` L4、L59、L66 | ITER 仍写「进行中」「AC 已冻结 v1.0」「12 个忽略路径」，与 REQ v1.1（11 条路径 + 3 条 `OK_NOT_IGNORED`）不一致（与 QA 报告 §3 AC11 的记录一致） | Leader 更新 ITER 时同步改为 REQ v1.1 口径与 11 条路径表述 |
| 6 | 提示（审校分工） | `docs/reviews/` | 当前仅有本引用/合规审校报告；领域审校报告由 `domain-review-iter0` 独立出具 | 待领域审校报告落盘后，C11-b 的「≥2 份审校报告」方可满足；本报告不代签领域结论 |

## 5. 遗留与复审建议

1. **必须由 Leader 完成的收尾（AC11/AC1/AC7/AC2 复核）**：清除 ITER 占位并回填（含引用本报告结论与证据路径、更新 AC 版本/路径口径）→ 提交并推送 `docs/testing/`、`docs/reviews/`、更新后的 ITER → 复扫 C1-c、C2-b、C7、C10、C11，并将最终 `HEAD` 的复扫结果记入 ITER 与 QA 复测记录。
2. **提交后复扫提醒**：本报告的 `HITS 0` 结论覆盖 39 个追踪文件 + 5 个待提交 QA 产物；本报告与领域审校报告、更新后的 ITER 提交后，追踪范围将扩大，须由 QA 或 Leader 按 REQ §5.1 C10 复跑确认最终 `HEAD` 仍 `HITS 0`（无新增个人邮箱/凭据形状）。
3. **发布前（非 Iteration 0 阻塞）**：Iteration 2/9 公开发布前按计划 §4.1 门禁 4 与 §5 Iteration 9 要求，统一处理本地绝对路径占位符、执行全历史扫描（含 n-gram 指纹）与 gitleaks 检查；若届时同意，可同时清理本报告 #3 的本地用户主目录路径。
4. **复审触发**：若 Leader 修复/更新任何内容导致本报告审校对象变化（如 ITER 更新不涉及合规扫描对象则无需复审；若 `docs/testing/` 或 `docs/reviews/` 内容被改写、或新增非文档文件被追踪，则须触发引用/合规复核并留痕）。

## 6. 本报告自身合规自查

- 本报告写入后，按与 REQ §5.1 C10 等价的正则（邮箱地址形状正则以 `chr(64)` 拼接构造、凭据/私钥形状正则、排除 git 协议地址与 GitHub noreply 域地址例外）对报告自身及全部追踪/待提交文件复扫，结果：`SCANNED_FILES 45`（含本报告）、`HITS 0`、退出码 0（见提交前复扫记录；本报告正文不含地址字面量、不含 at 符号（U+0040）、不含 token/密钥样式长串、不含真实姓名）。
- 本报告长度 > 200 字节，包含「结论」「通过」「2026-12-28」「`compliance-review-iter0`」「合规」「引用」「独立审校」「不代签」「遗留」「建议」及命令/输出证据。
- 报告文件名 `ITER-20261228-00-compliance-review.md` 含 `ITER-20261228-00`，满足 C11-b 对审校报告文件名的要求（与领域审校报告合计 ≥2 份）。

## 7. 签署

- 审校角色：`compliance-review-iter0`（引用/合规审校，独立于构建角色与 QA，未参与实现）
- 日期：2026-12-28
- 结论：**通过**（引用/合规审校范围；前置说明：最终验收前需 Leader 清除 ITER 占位并完成最终提交复扫；本报告不代签领域审校、QA 与 Leader 终验结论）
