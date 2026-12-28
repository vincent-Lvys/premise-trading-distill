# ITER-20261229-08-skill-demo 引用 / 合规审校报告

- 审校角色：`compliance-review-iter8`（独立引用/合规审校，不参与本迭代任何实现、Skill、demo、脚本、文档、测试的编写；只写本报告，未执行任何 Git 写操作）
- 日期：2026-12-29 ｜ 分支：`iter/ITER-20261229-08-skill-demo` ｜ 基线 / HEAD：`1b34f3c`（`git diff --stat` 与 `git diff --cached --stat` 均为空；`git status --porcelain` 仅 `??` 未跟踪新建）
- 审校对象：REQ-20261229-08-skill-demo **v1.3**（1,994 行 / 187,555 字节；sha256 `f8449af2789f66537a0d9610ac3e4d80997631ac2e0740d5349e972ad7598f73`；唯一 bash 检查块 1,522 行，sha256 `7b1019a5a2670046a58766476238b4f086cfa29f4929c2a021b681685562d862`）冻结的 21 个新建交付物：`skills/premise-trading/` 7 文件（`SKILL.md`、3 份 `references/*.md`、3 个 `scripts/run_{entry_review,history_review,teach}.py`）、`scripts/{install_skill,validate_skill,demo}.py`、`examples/synthetic-ledger.csv`、`examples/demo/` 5 产物、`Makefile`、`docs/usage/{skill,demo}.md`、`tests/{test_skill_packaging,test_demo}.py`；以及既有引文池、公开合规扫描范围、待提交文件集合与 QA / 领域审校落盘证据
- 语料环境：`XINSHEN_CORPUS_DIR` 未导出（**corpus=unset**）；按「结构与既有引用池成员」判定。另以只读本地语料根（由仓库上级目录在命令行临时传入，本报告不写其本机绝对路径字面量）构造真实 `CitationValidator` 对教学卡与 demo 报告全部 citation 实例逐条回源复核
- 方法：独立编写并运行 Python 校验脚本（/tmp 下，`PYTHONDONTWRITEBYTECODE=1`）、独立调用 API / CLI / 转发脚本 / 安装脚本 / `validate_skill.py` / `demo.py` / pytest；不采信构建自测或 QA 日志中的单独结论；对照 `tests/test_repo_hygiene.py`、`tests/test_email_scan.py`、`.github/workflows/ci.yml`、`knowledge/source_manifest.json`、`src/premise_distill/citations.py` 逐项复核
- 复审说明：独立审校未发现阻塞项；本报告为终态文本。本角色在自身检查期间未修改任何交付物或既有文件

## 1. 交付物清单、待提交集合与仓库卫生

- 21 个新建交付物全部存在（行数/字节：`SKILL.md` 115/10,290；`workflows.md` 85/7,225；`output-contract.md` 48/5,934；`boundary-refusal-degrade.md` 50/4,580；`run_entry_review.py` 114/4,207；`run_history_review.py` 116/4,380；`run_teach.py` 123/4,523；`install_skill.py` 269/10,059；`validate_skill.py` 772/30,254；`demo.py` 350/11,463；`synthetic-ledger.csv` 6/839；`entry-review.md` 159/17,860；`history-review.md` 146/13,877；`teach-answer.md` 70/4,276；`refusal-out-of-scope.md` 37/992；`separate-sources.md` 51/2,252；`Makefile` 16/533；`docs/usage/skill.md` 264/31,706；`docs/usage/demo.md` 165/19,149；`test_skill_packaging.py` 1,217/48,563；`test_demo.py` 764/29,090），全部 UTF-8、LF、以 `\n` 结尾、无 CR。
- 21/21 文件均在待提交集合（`git ls-files --cached --others --exclude-standard` ∪ `git ls-files`）；扫描时点并集 **248** 文件（221 tracked + 27 未跟踪新建 = 21 交付物 + REQ + ITER 记录 + 领域审校报告 + QA 测试计划 + 2 个 QA raw 日志）。
- `skills/premise-trading/` 文件集合精确等于 7 个 skill 文件（`SKILL.md`、`references/{boundary-refusal-degrade,output-contract,workflows}.md`、`scripts/run_{entry_review,history_review,teach}.py`）；`find skills -name '__pycache__' -o -name '*.pyc'` 为空（0）；`src/`、`scripts/`、`tests/` 下存在被 `.gitignore` 忽略的本地 `__pycache__`（非本审校产生，不在待提交集合、tracked=0）。
- 待提交集合路径禁用模式扫描（`data/`、`.env`、`*.key/*.pem`、`id_rsa/id_ed25519`、`cookies/credentials/secrets`、`*token*`、媒体、`.raw.txt`、`transcripts*/discord/notion/corpus/cleaned/`、`*.sqlite/*.db`、at 符号、`XinShenTrades_课本`、个人交割单文件名模式（仅 `tests/fixtures/synthetic/` 豁免））：**0 违规**；`tracked data/ files = 0`，本地 `data/`（`index.sqlite`、`cleaned/*`）被 `.gitignore` 忽略、不在待提交集合。
- `pyproject.toml` 仍 `dependencies = []`（仅 `[project.optional-dependencies]` 的既有 dev/cleaning 项）；`.github/workflows/ci.yml` 仍只安装 `pytest PyYAML` 且 `pytest -q`、隐私扫描步骤未改；`.gitignore` 未改；仓库内无 `.claude/skills/`（`.claude/` 仅既有 `agents/`）。
- 6 个新 Python 文件 AST 导入仅标准库与 `premise_distill`（不存在导入 `premise_distill`），无 `socket/http/urllib.request/requests/httpx/aiohttp/openai/anthropic/litellm/pandas/numpy/openpyxl/yaml` 等禁用模块：转发脚本 `argparse/os/pathlib/subprocess/sys`；`install_skill.py` `argparse/json/os/pathlib/shutil/sys`；`validate_skill.py` `argparse/ast/json/pathlib/re/sys`；`demo.py` `argparse/os/pathlib/subprocess/sys/tempfile`。

## 2. 引用回源与引文预算（`CitationValidator` 实测）

- 既有引文池（只读、未被改动，四字段精确统计）：`knowledge/rules/a-plus-rubric.json` **148 实例 / 3,655 字符**（128 条不同 quote，单条最长 68）；`knowledge/terminology.md` **37 / 793**；`knowledge/cases/*.md`（4 文件）**72 / 1,585**；合计 **257 实例 / 6,033 字符**。教学卡 5 张共 **61 实例 / 1,340 字符**（`a-plus-grading.md` 17/365、`core-concepts.md` 37/793、`instruments-scope.md` 1/27、`option-levels.md` 6/155、`system-boundary.md` 0）。公开引文总量 **318 实例 / 7,373 字符 ≤ 12,000**（既有 257 + 教学 61；按四字段去重 247 条），单条最长 **68 ≤ 120**，全部单行。
- 真实 `CitationValidator(knowledge/source_manifest.json, 只读本地语料根)` 逐条回源：教学卡 **61/61 valid/ok**（分卡 17/17、37/37、1/1、6/6、0/0）；既有池 rubric **148/148** + terminology **37/37** + cases **72/72**；demo 报告 **123/123**（`entry-review` 76、`history-review` 41、`teach-answer` 6）。合计 **441/441 `valid/ok`，失败 0**。
- demo 报告 citation 实例与结构（`corpus_dir=""` 独立重跑 API 复算）：`entry_review` 38 条 finding × 2 条引用 = **76 实例**（70 条不同 quote，2,044 字符，最长 68），逐条是 rubric 既有 citations 的精确四字段成员（非成员 0）；`history_review`（2030-02-01..2030-02-28）**41 实例**（`rule_comparison` 10、`review_questions` 11、`next_checklist` 8、`to_confirm` 12；17 条不同四字段，778 字符，最长 34），逐条为 rubric 精确成员（非成员 0）；`teach_answer` 顶层 **6 实例**（6 条不同，155 字符，最长 44），逐条为 `knowledge/teaching/option-levels.md` 既有 citations 的精确成员（非成员 0，亦为既有池成员）。所有 citation 均为精确 4 键 `source_id/file/locator/quote`。
- 新增/改写/编造引用：**0 条**。demo 报告全部引用均为既有公开知识资产短引的精确成员，未新增原始语料长引文，引文预算不变（7,373/12,000）。`examples/demo/history-review.md` 的 11 行 `XS-` 引用（`source_id｜locator｜quote` 形式）逐条命中 rubric 既有引用（11/11）；`examples/demo/teach-answer.md` 的 12 行 `XS-` 引用（`## 要点` 6 + `## 引用清单` 6，均 `XS-BOOK-11`）逐条命中 option-levels 教学卡 6 条既有引用（12/12，四字段精确）；`examples/demo/entry-review.md` 的 38 行引用计数均为 `2 条`，规则行顺序与 `review_entry` 报告 38 条 finding 的 `rule_id` 逐项一致；全 21 文件无其他 `XS-` 引文内容（`references/output-contract.md` 等的 `XS-BOOK` 仅为命名说明）。
- 结构核对：全部引用的 `source_id` 均在 manifest `sources`（109 个来源）且不在 `missing`（仍为 XS-L24/XS-V08/XS-S01..S03 共 5 个）；教学卡/既有池/输出 citation `quote` 非空、单行、≤120 字符。
- 降级与拒答：`teach-answer.md` 为 `behavior=answer` / `intent=teach_option_levels` / `coverage=partial`，`validate_answer` → `valid=true, errors=[]`；`C4` 为 `unsupported=true` + 文本含 `素材未覆盖` + `citations=[]`，未补写任何公式或阈值（全文无百分比阈值、无 GEX 数值公式）；`validation.corpus_check=skipped_disabled`、`citations_checked=0`；`refusal-out-of-scope.md` 为 `refuse` / `out_of_scope`、`claims=[]`、`citations=[]`、含「无法回答」「不提供」；`separate-sources.md` 为 `separate_sources` / `cross_system`，`xinshen_premise` 段 `citations=[]`，`generic_ict` 段 `source_ids=[]`、`citations=[]`、`source_note` 含「不提供」「不编造原文」（且含「不冒充」「非本体系」），全文无 Keyshotvv / 温温 字面量；无任何伪造 Keyshotvv / 温温 引用。

## 3. 禁用词零字面量与体系隔离

- 对 21 个新建交付物逐字面量扫描 REQ §2/§4.11 的 **9 个收益承诺词与 8 个行情方向词**（在独立脚本中以字符串拼接构造匹配，本报告不复写字面量）：**全部 0 命中**（不适用既有文件豁免，含否定语境亦零命中）。`SKILL.md` 触发矩阵 R1 行触发关键词列为「个股推荐、跟单、下一单、月收益」（合规改写）；21 文件均未出现 v1.0 原列的高风险旧字面量（「推荐+股票」拼接检测 0 命中）；`scripts/validate_skill.py` 与两份新测试如需匹配以组件拼接构造（如 `"预计" + "会涨"`），未形成字面量。
- 体系隔离：21 个新建交付物中提及 `Keyshotvv` 或 `温温` 的行共 **11 行**（`SKILL.md` L64；`references/workflows.md` L82；`references/boundary-refusal-degrade.md` L12/L49；`docs/usage/skill.md` L4/L83/L171/L181/L210；`docs/usage/demo.md` L4/L130），逐行检查同行或上下 1 行均含标记词（`不混`/`不采用`/`不做`/`不得`/`禁止`/`体系边界`），**违规 0**；其余 16 个文件 0 行（含 `separate-sources.md` 0 行）。`SKILL.md`、references 与两份 usage 中跨体系表述为「不采用…等其他体系的规则或术语作为本 Skill 的判定依据」「跨体系问题走分列来源」，无混用体系口径。
- 公开合规扫描（与 REQ §5.1 C8 同范围、同口径独立复算；磁盘目录 `src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/teaching/`、`skills/` 及 `knowledge/terminology.md`、`Makefile`，后缀 `.md/.txt/.json/.jsonl/.py/.yml/.yaml/.toml/.cfg/.ini/.csv`）：共 **116 个文件**；8 个行情方向词全局零命中；9 个收益承诺词对新建 21 文件零命中、对既有公开文件按同行/上下 1 行标记词豁免后零违规；本机路径、个人邮箱、凭据/私钥、xsec 取值形状均 **0 违规**（`violations=0`）。

## 4. 本机路径 / 邮箱 / 凭据 / 原始语料 / 真实隐私

- 公开扫描 116 文件 + 21 个新建交付物：WSL 挂载路径（以拼接构造检测）、`/home/<name>/`、`/Users/<name>/`、Windows 盘符路径 **0 命中**；个人邮箱形状 **0 命中**（唯一既有 GitHub noreply 地址属 CI 白名单，且不在 21 新建文件）；凭据/私钥/`xsec` 取值形状 **0 命中**。
- 21 个新建交付物：`XinShenTrades` 子串 **0**；`transcripts_fixed` / `discord_xinshen` 等原始语料标识 **0**；无原始语料全文、完整文字稿、Discord / Notion / 课本全文（最长引文 68 字符，demo 产物最长 44 字符）；无真实交割单。
- `examples/synthetic-ledger.csv`：表头精确 11 列，恰 5 行 `SYN-DEMO-0001`..`0005`，全部 `2030-` 虚构时间与虚构价格，`notes` 全部含 `synthetic`，无账号/真实姓名/券商/邮箱列；`SYN-DEMO-0004` 唯一缺 `stop_price`；`parse_ledger` 实测 `rows_total=rows_kept=5`、`duplicates_removed=0`、`trades=5`、`open_positions=[]`（`len==0`）、`SYN-DEMO-0004` 的 `stop_price is None` 且 `r_multiple is None`、其余 4 笔非空、`fees` 合计 12.60、净已实现盈亏 1817.40。
- demo 5 产物：无 `2026-` 运行时年份日期、无 `/tmp/`、无本机路径、无邮箱/凭据形状、无 9+8 禁用词字面量、体系隔离 0 违规；5 文件均含「仅供学习研究」「不构成投资建议」；两份 usage 文档同样含两处声明。`tests/test_demo.py` 内的 `2026-` 与 `/tmp/` 字符串仅用于「不得出现」的否定断言；两份 usage 文档中的 `/tmp/...` 为 REQ §4.10 明示的复现命令示例，不属 §4.7.3 对 5 个 demo 产物的限制。
- CI 同口径扫描（`git ls-files --cached --others --exclude-standard` ∪ `git ls-files`，248 文件中 247 个 UTF-8 文本，1 个既有 `.xlsx` 夹具跳过）：邮箱 **0**、凭据/私钥正则 **0**；扫描范围含 REQ v1.3、ITER 记录、领域审校报告、QA 测试计划、QA raw 日志与本报告（本报告落盘后亦为待提交文本，未写邮箱形状或凭据）。Iter8 的 QA raw 日志（`C1-C9-first.log` 31 行、`EXTRA-first.log` 15 行）、QA 测试计划（86 行）与领域审校报告（103 行）均 **0 邮箱 / 0 凭据 / 0 本机路径 / 0 xsec 取值**。

## 5. 安装脚本安全语义（独立实测）

在系统临时目录独立构造 16 组场景（均 `PYTHONDONTWRITEBYTECODE=1`，不写仓库）：

- `--target` 缺失 → 退出 2、stderr `ERROR: missing_target:`、stdout 空；`--json` 错误时不输出 JSON；`--repo-root` 指向无效目录 → 退出 2、`ERROR: repo_root_not_found:`。
- 全新 tmp 目标 → 退出 0、`INSTALLED <tmp>/premise-trading files=7`，安装树与源 7 文件逐字节一致（sha256 全等）。
- 第二次运行 → 退出 0、`UNCHANGED ... files=7`，文件树与 mtime 均未变化（幂等、不重写）。
- 篡改 `SKILL.md` 后无 `--force` → 退出 2、stderr `ERROR: target_conflict:`，目录树（含篡改内容）未被改动/删除；`--dry-run` 冲突无 `--force` 同样退出 2；`--dry-run --force` → 退出 0、`DRY_RUN would_replace ... files=7` 且不改动；`--json --dry-run --force`（篡改树）→ `action=would_replace`。
- `--force` 冲突替换 → 退出 0、`REPLACED ... files=7`，仅 `<target>/premise-trading/` 被重建为源树，同级 `other-skill/SKILL.md` 字节（sha256）不变且是 `<target>` 下唯一非本 skill 文件。
- `--dry-run` 全新 → 退出 0、`DRY_RUN would_install ... files=7` 且不创建目标目录。
- `--json`：stdout 单行，键精确 5 个 `{action,target,files,dry_run,force}`；`files=7`；全新 `installed`、二次 `unchanged`、dry-run 全新 `would_install`、dry-run 冲突+force `would_replace`、dry-run 相同 `would_unchanged`。
- 目标为普通文件 → 退出 2 `bad_target`；目标位于仓库内（`<repo>/skills`、`<repo>`、`<repo>/examples`）→ 退出 2 `bad_target` 且仓库文件 sha256 快照前后完全一致；`<target>/premise-trading` 为符号链接（含 `--force`）→ 退出 2 `bad_target`，不跟随、不删除、链接目标目录内容完好。
- `HOME` 设为 tmp 目录、目标 `<HOME>/.claude/skills`：文本输出 `INSTALLED ~/.claude/skills/premise-trading files=7`，`--json` 的 `target` 为 `~/.claude/skills/premise-trading`，stdout+stderr 不含 home 原始绝对路径（0 泄露）。
- 仓库 `skills/` 树 sha256 快照、源目录树与 `git status --porcelain` 运行前后完全一致（0 repo 写入）；仅标准库、无网络相关导入。

## 6. 文档与样例

- `docs/usage/skill.md`：**264 行 ≥40**；10 个冻结 H2 精确按序（`## 用法`、`## 三个场景与触发条件`、`## SKILL.md 结构契约`、`## references 与 scripts`、`## 安装与卸载`、`## 结构自检（validate_skill）`、`## 边界、拒答与降级`、`## 限制与免责声明`、`## 复现命令`、`## 样例与演示`）；42 个关键词 **0 缺**；含「仅供学习研究」「不构成投资建议」；安装/卸载/`validate_skill` 11 项/错误码/降级路径描述与实现一致（独立实测错误码与退出码吻合）。
- `docs/usage/demo.md`：**165 行 ≥40**；9 个冻结 H2 精确按序（`## 用法`、`## 无原始语料运行`、`## 合成交割单`、`## 输出文件`、`## 样例报告契约`、`## 确定性`、`## 校验与自检`、`## 限制与免责声明`、`## 复现命令`）；41 个关键词 **0 缺**；含「仅供学习研究」「不构成投资建议」；`Makefile` 4 目标、`DEMO_OUT`、`--check`、错误码描述与 `scripts/demo.py` 实现一致。
- 样例逐字节：`examples/demo/{entry-review,history-review,teach-answer,refusal-out-of-scope,separate-sources}.md` 与独立调用 `render_markdown(review_entry(...))`、`render_history_markdown(review_history(...))`、`render_answer_markdown(answer_question(..., corpus_dir=""))` 输出逐字节一致（5/5；sha256 `f74a4f99…`/`522c1113…`/`d867f209…`/`55cb6c7a…`/`ff9bb8fd…`）；按 `Makefile` `demo` recipe 以 `sh -c` 两次运行到两个临时目录，5 文件两跑一致且与入库 5 文件逐字节一致（`DEMO file=` 5 行 + `DEMO_OK out_dir=... files=5`）；`python3 scripts/demo.py --check` → `DEMO_CHECK PASS files=5` 退出 0。
- 内容契约（§4.7.3 逐项独立核对）：`entry-review.md` 159 行、38 行「N 条」计数（全为 2）、38 条规则行；`history-review.md` 146 行、11 行 `XS-`；`teach-answer.md` 70 行、12 行 `XS-`、`素材未覆盖` + `unsupported=true` + `课本归纳`；`refusal-out-of-scope.md` 37 行；`separate-sources.md` 51 行、`generic_ict` 无来源 ID 与引用。全部必需子串齐备；无无依据行情方向描述（仅有「不预测方向」「不判断行情方向」等否定表述）。
- `SKILL.md` 独立复核：frontmatter 恰 2 行，`name: premise-trading`，`description` 212 字符且与 REQ §4.2.1 冻结文本逐字节相等、17 个触发/边界子串齐全；9 个 H2 精确按序；67 个正文关键词 0 缺；3 个三级场景标题精确；3 份 references 行数 ≥40、H2 精确、关键词 0 缺（`workflows.md` 85 行、`output-contract.md` 48 行、`boundary-refusal-degrade.md` 50 行）；`scripts/validate_skill.py` 输出 11 项 `[PASS]` + `SKILL_VALIDATION PASS checks=11 failed=0`、`--json` 4 键 11 项顺序正确、跨 cwd 输出逐字节一致。
- 转发脚本独立复核：entry/history/TQ-02 三场景对 `examples/synthetic-ledger.csv` 的 `--out-md`/`--out` 输出与 stdout 同直接 `python3 -m premise_distill...` 逐字节一致（3/3）；S3/R1/R2/R3 路由输出与原因码/覆盖率/`system_id` 4/4 命中；缺文件 → `file_not_found` 退出 2、非法期间 → `bad_period` 退出 2、显式无效 `--repo-root` 与仓库外独立副本 → `repo_root_not_found` 退出 2 且不回退、`PREMISE_TRADING_REPO` 指向仓库 → 退出 0；3 脚本 `--help` 退出 0。

## 7. 测试与依赖

- 全量：`env -u XINSHEN_CORPUS_DIR PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=src python3 -m pytest -q -p no:cacheprovider` → **586 passed，0 skipped，0 failed**（44.01s）；其中原有 16 个测试文件 **489 passed**（零回归），`tests/test_skill_packaging.py` **56 passed**（≥30），`tests/test_demo.py` **41 passed**（≥20）；两新测试文件 hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）**97 passed / 0 skipped**；均高于 REQ 阈值（≥539 / 489 / 30 / 20 / 50）。
- 两个新测试文件无 `pytest.skip`/`mark.skip`/`skipif`；只使用 `tmp_path`/`tempfile`/`corpus_dir=""`/不存在占位路径，不读真实 `data/index.sqlite` 或真实 `$XINSHEN_CORPUS_DIR`；不写仓库。`tests/test_demo.py` 与 `tests/test_skill_packaging.py` 含 §4.9 全部冻结字面量与 `确定性`/`determinis` 覆盖。
- 依赖零新增：`pyproject.toml` `dependencies = []`；新脚本仅标准库（见 §1）；6 个 CLI `--help` 退出 0 且含冻结 flags；无网络/LLM/第三方模块导入。

## 8. 冻结检查块 C1–C9 独立执行与证据状态

- 本角色按 REQ §5.1 提取并独立执行唯一 bash 检查块（sha256 与冻结值一致，`env -u XINSHEN_CORPUS_DIR bash`）：**AC1–AC8 全部 PASS**（C1 交付物/路径卫生/依赖/`--help`；C2 SKILL.md/references/矩阵/`validate_skill`；C3 转发/路由/降级；C4 安装安全语义；C5 无 `make` 下 recipe 等价执行 demo 两跑一致、0 repo 写入；C6 合成 5 行/引用子集/无运行时时间戳；C7 `passed=586 skipped=0 failed=0`、原有 489、packaging 56、demo 41、hostile 97；C8 文档达标、公开扫描 116 文件 0 违规、体系隔离 0、21 新文件禁用词 0）；C5 输出「本机无 make，已按 Makefile recipe 等价执行 demo」。
- 该次执行时 **AC9 按预期失败（仅证据时序）**：缺 QA 测试报告 `docs/testing/ITER-20261229-08-skill-demo-test-report.md` 与本合规审校报告（领域审校报告已落盘并通过 C9 机检）；非交付物缺陷。本报告落盘后，需由 `qa-iter8` 按 §6 终态复跑 C9（并确认 QA 测试报告落盘且在待提交集合）。检查块执行前后 `git status --porcelain` 与 `git diff --stat` 均无变化，`skills/` 无 `__pycache__`/`.pyc`。

## 9. 非阻塞观察项

- **O-1**：`docs/iterations/ITER-20261229-08-skill-demo.md` L48 在「关键约束」复述中出现一处本机挂载路径前缀字面量（本报告不复写）。该文件属 `docs/iterations/`，在 REQ §4.11 / C8 本机路径扫描范围之外，不构成 AC 违规；建议 Leader 提交前改为 `$XINSHEN_CORPUS_DIR` 占位表述（与 Iteration 7 的 N-1 同类整改）。
- **O-2**：既有 `docs/reviews/ITER-20261229-07-tutor-v0-domain-review.md` 仍有 5 行本机语料路径字面量（Iter7 已记录为 O-1，属 `docs/reviews/`、C8 范围外，本迭代未改动）；无害且不影响本迭代合规结论。
- **O-3**：`docs/usage/skill.md` / `docs/usage/demo.md` 含 `/tmp/...` 示例路径，`tests/test_demo.py` 含 `2026-` 与 `/tmp/` 字符串仅用于否定断言；均符合 REQ §4.10 复现命令与 §4.9 测试要求，非违规，提示勿误判。
- **O-4**：本机无 `make`，C5 按 REQ 冻结口径以解析 `Makefile` recipe + `sh -c` 等价执行；CI（ubuntu-latest 预装 make）将另走真实 `make demo`，由 QA/CI 覆盖。
- **O-5**：全量测试实测 586 passed，高于 Leader 预估 584（新测试 56+41=97 项，多于最低阈值 50）；无回归、无 skipped。
- **O-6**：`src/`、`scripts/`、`tests/` 下存在本地忽略的 `__pycache__`（非待提交集合，`skills/` 为 0）；如需仓库磁盘完全洁净可由 Leader/QA 在终态前清理（不影响 git 状态与 C1/C8）。

## 审校意见摘要

- 引用回源：真实 `CitationValidator` 441/441 `valid/ok`（教学卡 61/61、既有池 257/257、demo 报告 123/123）；demo 引用 100% 为既有公开知识资产精确成员，新增/改写/编造 0 条；预算不变（7,373/12,000；单条最长 68/120）；`corpus=unset` 下结构与成员判定同样 100% 命中。
- 合规扫描：公开范围 116 文件 0 违规；待提交集合 248 文件路径 0 违规、邮箱 0、凭据 0、xsec 0；21 个新建交付物 9+8 禁用词零字面量、体系隔离 11 行全部带标记词 0 违规、无 `XinShenTrades`/原始语料/本机路径/真实隐私；`data/` 未被跟踪。
- 安装脚本：16 组独立场景全部命中（必填 `--target`、幂等 `UNCHANGED`、冲突拒绝且不改动、`--force` 仅替换本 skill、`--dry-run` 不写盘、`--json` 5 键、越界/文件/符号链接拒绝、`~` 回显不泄露、0 repo 写入）。
- 文档/样例/测试：两份 usage 行数/H2/关键词齐备；demo 5 产物与真实 API/CLI 逐字节一致、`--check` PASS、两跑一致；测试 586 passed / 0 skipped（原 489 零回归），依赖零新增。
- 证据状态：AC1–AC8 独立复核 PASS；AC9 待 QA 测试报告与本报告落盘后由 QA 终态复跑 C9；无阻塞项。

## 最终结论

最终结论：通过；驳回：0。

- 阻塞项：0 条；独立引用/合规审校未发现需构建修复或 REQ 改版的阻塞缺陷。
- 非阻塞观察：O-1（ITER 记录 L48 路径字面量，建议占位化）、O-2（Iter7 领域审校既存路径字面量，范围外）、O-3（usage/tests 中 `/tmp/` 与测试否定断言的 `2026-`，符合契约）、O-4（无 `make` 时 C5 recipe 等价执行）、O-5（测试 586 高于预估 584，无回归）、O-6（本地忽略的 `__pycache__`，`skills/` 为 0）。
- 合规审校意见：21 个新建交付物、既有引文池、demo 5 产物、文档、安装脚本与测试均满足 REQ-20261229-08-skill-demo v1.3 的引用、合规、禁用词与体系隔离要求；`CitationValidator` 回源 441/441 valid/ok；建议 QA 在 QA 测试报告与本报告落盘后终态复跑 C9。
