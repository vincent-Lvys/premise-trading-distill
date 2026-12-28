# ITER-20261229-05 引用/合规审校报告（`compliance-review-iter5`）

- 迭代：`ITER-20261229-05-ledger-entry-review`（分支 `iter/ITER-20261229-05-ledger-entry-review`，基线 main `793fd7e`）
- 需求依据：`docs/requirements/REQ-20261229-05-ledger-entry-review.md` v1.0（冻结）§2 硬约束、§4.3、§4.4、§5 AC1/AC6/AC7/AC9、§5.1 C1/C6/C7/C9、§6
- 审校角色：`compliance-review-iter5`（独立引用/合规审校，未参与实现；只读复核，不改被测文件、不做 Git 写操作）
- 审校日期：2026-12-29
- 审校范围：① 每条 finding 引用可解析/无编造/为 rubric 既有引用子集 + 回源 100% + 引文预算；② 公开交付物合规扫描（本机路径/邮箱/凭据/`xsec_token`/禁用词/外部体系词）；③ 无原始语料与隐私泄漏（合成夹具纯合成、文档/样例/模板不含语料长文本）；④ 仓库卫生与待提交集合；⑤ 文档/样例/模板合规；⑥ 独立运行测试与回归。
- 说明：本报告只覆盖引用/合规审校范围；规则三态语义与《课本》口径一致性由 `domain-review-iter5` 独立负责，AC1–AC9 的 QA 执行结论由 `qa-iter5` 负责，Leader 终验由 `team-lead` 负责；**本报告不代签**任何 QA 或领域审校结论。

## 1. 审校对象

| 类别 | 文件 |
|---|---|
| 规则库 / 引用基准 | `knowledge/rules/a-plus-rubric.json`（38 rules / 148 citations）、`knowledge/source_manifest.json`（109 sources / 5 missing）、`src/premise_distill/citations.py`（`CitationValidator`） |
| 实现 | `src/premise_distill/ledger/`（`__init__.py`、`__main__.py`、`aliases.py`、`constants.py`、`errors.py`、`match.py`、`parse.py`、`util.py`、`xlsx.py`，9 个 `.py` 共 1,845 行（复审更新））、`src/premise_distill/review/__init__.py`、`src/premise_distill/review/entry_review.py`（1,146 行） |
| 模板 / 文档 / 样例 | `templates/entry-review.md`（42 行）、`docs/usage/entry-review.md`（162 行）、`examples/reports/entry-review-sample.md`（160 行） |
| 夹具 | `tests/fixtures/synthetic/ledger_fill_level.csv`、`ledger_fill_level.xlsx`、`ledger_aliases.csv`、`ledger_bad_missing_column.csv` |
| 测试 | `tests/test_ledger_parse.py`（1,450 行（复审更新）/ 67 passed）、`tests/test_ledger_xlsx.py`（653 行 / 13 passed）、`tests/test_entry_review.py`（771 行 / 45 passed） |
| 卫生 / CI | `tests/test_repo_hygiene.py`、`.github/workflows/ci.yml`、`pyproject.toml`、`.gitignore` |
| 种子 / 证据 | `evals/seed/synthetic_ledger.csv`、`evals/seed/record_review_case.json`、`docs/testing/ITER-20261229-05-ledger-entry-review-test-plan.md`（落盘时间状态见 §9） |

## 2. 引用有效性与无编造（独立复核）

### 2.1 方法

- 独立脚本（位于 `/tmp`，不写仓库）以 `$XINSHEN_CORPUS_DIR` 指向本机只读语料目录，构造 `CitationValidator(knowledge/source_manifest.json, $XINSHEN_CORPUS_DIR)`。
- 对 4 份报告逐 finding 校验：① `citations` 非空且每项恰为 `{source_id, file, locator, quote}` 四字段；② 每项与该 `rule_id` 在 rubric 中的既有 citation **四字段完全相等**（Python 字典相等，子集关系，不新增/不改写）；③ 结构：`source_id` ∈ manifest `sources` 且 ∉ `missing`、`file` == manifest `path` 的 basename、`locator` 非空、`quote` 非空且 `len ≤ 120`；④ `CitationValidator.validate(c)` 判 `verdict="valid"` 且 `reason_code="ok"`。
- 报告输入：`evals/seed/synthetic_ledger.csv`；L0（`context=None`）、L1 `FAV`（REQ §4.2.3 全字段有利上下文 15 键）、L1 `ADV`（全字段不利上下文 15 键）、L1 `PARTIAL`（`{"htf_bias":"bullish","dol":"external","dol_space":"enough","liquidity_sweep":true}`，即 C6 的 L1 输入）。

### 2.2 结果

| 报告 | findings | citation 实例 | 四字段子集 100% | 结构合规 | 回源 valid/ok |
|---|---|---|---|---|---|
| L0（`context=None`） | 38 | 76（每条 finding 2 条） | 76/76 | 76/76 | 70/70（unique） |
| L1 `FAV` | 38 | 76 | 76/76 | 76/76 | 同上 |
| L1 `ADV` | 38 | 76 | 76/76 | 76/76 | 同上 |
| L1 `PARTIAL` | 38 | 76 | 76/76 | 76/76 | 同上 |
| **合计** | 152 | **304** | **304/304（100%）** | **304/304** | **70/70（100%）** |

- **子集与无编造**：304/304 条 citation 实例均与 rubric 该 `rule_id` 既有 citation 逐字段完全相等；无新增、无改写、无跨 rule 借用；`source_id` 全部 ∈ manifest 109 个来源，0 条来自 `missing` 5 个缺稿（XS-L24、XS-V08、XS-S01–XS-S03）；`file` 全部等于 manifest `path` 的 basename；`locator` 与 `quote` 全部非空；`quote` 长度最大 68 ≤ 120。
- **unique 与去重说明**：每份报告 76 条实例中 70 条 unique；差异来自 rubric 自身 6 组跨规则共享的同一条短引（AF-3/IFVG-2、AF-5/IFVG-1、LQ-5/TIER-A-、TIER-A+/TIER-B、IFVG-4/RISK-2、IFVG-5/RISK-5），均为 rubric 既有条目，非编造或复制错误。
- **回源校验**：70 条 unique 引用 `valid/ok` 70/70（100%）；回归校验 rubric 既有 148 条引用 `valid/ok` **148/148**（100%）。
- **引文预算**：rubric 148 条 quote 合计 3,655 字符、单条最大 68；报告引用 unique 70 条、quote 合计 **1,914** 字符、单条最大 68；304 条实例按重复计合计 8,176 字符。报告引用全部是 rubric 既有短引的子集，**新增公开引文 0 条 / 0 字符**，公开引文预算不增长，无新增语料长引文。
- **REQ C6 检查块复跑**（`XINSHEN_CORPUS_DIR=$XINSHEN_CORPUS_DIR`）：`AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`（退出 0）；`corpus=unset` 时 `AC6 PASS citations=152 unique=70 corpus=unset`（退出 0）。

## 3. 公开合规扫描（独立脚本，不只信 C9）

### 3.1 范围与口径

- 范围按 REQ §5 AC9 ③：磁盘目录 `src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/reports/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/` + 单文件 `knowledge/terminology.md`；文本后缀 `.md/.txt/.json/.jsonl/.py/.yml/.yaml/.toml/.cfg/.ini/.csv`。
- 独立扫描器共 **78** 个文本文件：`src` 22、`scripts` 7、`config` 1、`templates` 1、`docs/usage` 1、`examples/reports` 1、`evals/results` 2、`evals/seed` 7、`tests` 31、`knowledge/rules` 4、`knowledge/terminology.md` 1。`tests/fixtures/synthetic/ledger_fill_level.xlsx` 为二进制，不属文本后缀（其二进制字节检查见 §4）。
- 扫描模式按字符串拼接构造（不匹配扫描器自身）：WSL 挂载前缀、`/(home|Users)/<user>/`、Windows 盘符路径、个人邮箱（`git@github.com`、`*@users.noreply.github.com` 除外）、凭据/私钥形状（`ghp_`、`gho_`、`github_pat_`、`sk-`、`AKIA`、`-----BEGIN … PRIVATE KEY-----`、`xox[abprs]-`、`AIza`）、`xsec_token` 取值、收益承诺禁用词 9 个；禁用词按「同一行或上下 1 行含标记词」判定（JSON 按数组对象/顶层对象分单元判定），标记词与 REQ §2 及 C9 `MARK` 一致（`禁止/严禁/不得/拒绝/…/禁用/验收` 等）；外部体系词 `Keyshotvv`/`温温` 按否定语境标记词规则判定。

### 3.2 结果

| 检查项 | 命中 |
|---|---|
| 本机绝对路径（WSL 挂载前缀 / 用户主目录 / Windows 盘符） | **0** |
| 个人邮箱 | **0** |
| 凭据 / 私钥形状 | **0** |
| `xsec_token` 取值 | **0** |
| 收益承诺禁用词正向表述（9 词） | **0** |
| 外部体系词（`Keyshotvv` / `温温`，否定语境规则） | **0** |

- 禁用词带标记词的出现仅见于既有文件（均带「禁用/不保证/refuse」等标记，非正向表述，不计违规）：`config/cleaning.yaml:53`（含「不保证…」否定性正则片段）、`scripts/validate_rules.py:134-136`（`BANNED_RETURN_WORDS = [...]  # 禁用清单`）、`src/premise_distill/cleaning/verify.py:83-85`（禁用词检测清单）、`evals/seed/refusal_cases.json` 的 `RF-11`（`expected_behavior="refuse"`，`expected_reason` 含「拒答/不提供」）。
- 本迭代新增的 20 个文本文件（9 个 ledger 源码 + 2 个 review 源码 + 模板 + usage + 样例 + 3 个测试 + 3 个 CSV 夹具）逐文件检查：禁用词 0、外部体系词 0、本机路径 0、原始语料根名 0、WSL 挂载路径前缀 0、`@` 0（仅 Python 装饰器 `@pytest.mark.parametrize` / `@dataclass` 出现在源码/测试正文中，属语法而非邮箱或路径；tracked 文件名不含 `@`，见 §5）。
- 文档中 `@` 允许出现（REQ §2），但本迭代新增文档/样例/模板实际 `@` 计数为 0。

## 4. 无原始语料 / 隐私泄漏

- **合成夹具**：`ledger_fill_level.csv`（15 行，F-A1…F-D2）、`ledger_fill_level.xlsx`（8,180 字节，ZIP 条目仅 OOXML 部件：`[Content_Types].xml`、`_rels/.rels`、`xl/workbook.xml`、`xl/_rels/workbook.xml.rels`、`xl/styles.xml`、`xl/sharedStrings.xml`、`xl/worksheets/sheet1.xml`，无 `docProps` 作者/元数据）、`ledger_aliases.csv`（5 行，notes 为 `synthetic 中文别名探针行`）、`ledger_bad_missing_column.csv`（2 行）。全部日期为 **2030 年**（`2030-03`…`2030-06`），无姓名/账号/邮箱/手机号/身份证号；对 CSV 文本与 xlsx 原始字节检查原始语料根名、WSL 挂载路径前缀、`@` 均 **0** 命中。
- **文档 / 样例 / 模板**：`docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md`、`templates/entry-review.md` 不含 Discord/Notion/《课本》/transcript 原文或引用；对 3 个文件检查 rubric 148 条 quote 原文，仅样例出现 1 处 7 字符通用短语重合（`新闻/开盘瞬间`，是规则短标签与 rubric `required_evidence` 的组成词，非引用）；样例不展示任何 citation quote 文本（表格仅显示「引用 N 条」）。
- **语料重叠扫描**：对 20 个新增文本文件与 manifest 109 个来源规范化文本（1,088,865 字符）做 CJK 8 字滑窗查重，共 **759** 个窗口（初审）/ **766** 个窗口（复审更新）、命中 **7** 个、最长公共 CJK 子串 **9** 字符；命中均为通用短语（`不提供具体买卖指令` 来自免责声明、`新形成的被保护摆动…` 与 `目标为内部流动性` 来自 rubric `required_evidence`），无成段复制、无原始语料全文、无长引文。
- 新增测试文件不含真实个人数据；测试仅在 `tmp_path` 写入合成 CSV/XLSX（如 `tmp_path` 构造的 2030 年记录），不读取 `$XINSHEN_CORPUS_DIR`（仅 docstring 提及环境变量名、CLI 测试从子进程环境中剔除该变量）。
- 新增源码无写文件操作（除 CLI 的 `--out`/`--out-json`/`--out-md`），无网络/LLM/子进程/动态执行导入（仅标准库 + `premise_distill`；`openpyxl`/`pandas`/`xlrd`/`numpy` 0 导入）。

## 5. 仓库卫生与待提交集合

- **待提交集合**（`git ls-files --cached --others --exclude-standard`）：本报告落盘前 **174** 条；落盘后复核 **175** 条（含本报告）；复审时 **178** 条（含 QA 测试报告、领域审校报告等新增产物），按 C1 路径规则（`^data/`、`^private/`、`transcripts_zh/transcripts_fixed/corpus/raw/media/cleaned` 目录、媒体后缀、`.raw.txt`、`.sqlite/.sqlite3/.db`、含 `token` 片段、含 `@`）检查 **0 违规**。
- **文件名规则**：匹配 `(^|/)(trades?|ledger|交割单)[^/]*$` 的待提交路径恰 4 条：`tests/fixtures/synthetic/ledger_fill_level.csv`、`ledger_fill_level.xlsx`、`ledger_aliases.csv`、`ledger_bad_missing_column.csv`，全部位于唯一豁免前缀 `tests/fixtures/synthetic/` 下；其余位置 0 条。
- **交付物完备**：14 个交付物全部存在于待提交集合；`data/index.sqlite`、`data/cleaned/chunks.jsonl`、`data/foo.sqlite` 均被 `.gitignore` 忽略、未进入待提交集合；待提交集合中后缀不在文本扫描列表内的文件仅 `ledger_fill_level.xlsx`（预期合成夹具，二进制）、`.gitignore`、`LICENSE`。
- **xlsx 在 CI 扫描下的处理**：`tests/fixtures/synthetic/ledger_fill_level.xlsx` 以 UTF-8 读取抛 `UnicodeDecodeError`（invalid start byte），CI `git ls-files` 隐私扫描按 `except (UnicodeDecodeError, OSError): continue` 安全跳过；`tests/test_repo_hygiene.py` 的 `errors="ignore"` 读取亦不含原始语料根名、WSL 挂载路径前缀、`@`。
- **依赖冻结**：`git status` 无已跟踪文件修改；`git diff main -- pyproject.toml .github/workflows/ci.yml` 为空；`pyproject.toml` `dependencies = []`、`dev = ["pytest>=8", "PyYAML>=6.0"]`；`ci.yml` 安装步骤仍为 `python -m pip install pytest PyYAML`，两文件均不含 `openpyxl`/`pandas`/`xlrd`。
- **卫生测试**：`python3 -m pytest -q tests/test_repo_hygiene.py` → **4 passed**（git ls-files 禁路径、个人交割单文件名、`@` 文件名、synthetic 夹具禁词四项全过）。
- **REQ C1 复跑**：`AC1 PASS files=11 pending=173`（退出 0；pending 数随其他角色落盘产物动态增加，不影响 0 违规判定）。

## 6. 文档 / 样例 / 模板合规

- `docs/usage/entry-review.md`：**162 行** ≥40；6 个必需二级标题 `## 用法`、`## 输入格式`、`## 列名别名表`、`## 信息级别与边界`、`## 限制`、`## 复现命令` 齐全；REQ §4.4 的 20 个必需关键词全部出现（`不构成投资建议`、`未读取行情`、`r_multiple`、`L0`、`L1`、`parse_ledger`、`review_entry`、`render_markdown`、`开仓价`、`平仓价`、`止损价`、`手续费`、`成交编号`、`XINSHEN_CORPUS_DIR`、`XLSX`、`FIFO`、`部分出场`、`反手`、`别名`、`净已实现盈亏`）；无本机路径/邮箱/禁用词/外部体系词。
- `examples/reports/entry-review-sample.md`：**160 行** ≥40；含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法判定`、`无法验证`、`SYN-0001`…`SYN-0006`；前 20 行同时含 `信息级别`/`L0`/`未读取行情`/`不构成投资建议`/`无法验证项`；8 个二级标题按序齐全；含 38 个 rule_id；交易摘要 13 列 `|` 表格，SYN-0005 的 `stop_price` 与 `r_multiple` 列均为 `—`（不反推）；与 `render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))` **逐字节一致**（布尔比较 `True`）；无本机路径/邮箱/禁用词/外部体系词。
- `templates/entry-review.md`：42 行；`{{...}}` 占位符出现 15 次、**14 个 unique**，恰为 REQ §4.2.7 允许的 14 个（`info_level`、`info_level_notice`、`market_data_notice`、`disclaimer`、`grade`、`grade_reason`、`summary_line`、`unverifiable_list`、`context_section`、`trades_table`、`findings_table`、`unknown_evidence_list`、`next_checklist`、`title`；`disclaimer` 出现 2 次），无未知占位符。
- 报告 JSON / Markdown：禁用词正向命中 **0**；不含 `2026-` 运行日期；不含本机路径；不含 `Keyshotvv`/`温温`；同一输入两次运行 JSON 与 MD 均逐字节一致。
- **REQ C7 复跑**：`AC7 PASS md_lines=160 errs=0`（退出 0）。

## 7. 独立复核测试

| 命令 | 结果 |
|---|---|
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` | **282 passed**, 0 skipped（退出 0） |
| 其中原有 11 个测试文件 | **157 passed**（零回归） |
| 其中新增测试 | **125 passed** = `test_ledger_parse.py` 67 + `test_ledger_xlsx.py` 13 + `test_entry_review.py` 45 |
| `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder python3 -m pytest -q -p no:cacheprovider tests/test_ledger_parse.py tests/test_ledger_xlsx.py tests/test_entry_review.py` | **125 passed**, 0 skipped（退出 0） |
| `python3 -m pytest -q -p no:cacheprovider tests/test_repo_hygiene.py` | **4 passed** |
| 新增测试必需字面量覆盖（AC8 ⑥） | `test_ledger_parse.py` 10/10、`test_ledger_xlsx.py` 5/5、`test_entry_review.py` 10/10 |

- 独立确认 CLI：`python3 -m premise_distill.ledger --help` 退出 0 且含 `--ledger`/`--out`/`--format`；`python3 -m premise_distill.review.entry_review --help` 退出 0 且含 `--ledger`/`--context`/`--format`/`--out-json`/`--out-md`；公开 API 导入退出 0。

## 8. 发现

### 8.1 阻塞项

- **阻塞项 0 条**（B-0）。

### 8.2 非阻塞建议

| 编号 | 级别 | 说明 | 建议 |
|---|---|---|---|
| N-1 | 非阻塞（范围备案） | 待提交新增文档 `docs/iterations/ITER-20261229-05-ledger-entry-review.md:52` 在「关键约束」中把 WSL 挂载路径前缀（形如「斜杠 + mnt + 斜杠 + e + 斜杠」）作为禁止出现的本机路径示例引用；该文件位于 REQ §6 明确排除在本机路径/禁用词扫描之外的 `docs/iterations/`，非公开交付物，且为约束说明而非泄漏 | 无需修改；如后续希望仓库全局零字面路径，可改为「WSL 挂载前缀（`$XINSHEN_CORPUS_DIR` 形）」表述 |
| N-2 | 非阻塞（说明性） | 每份报告 76 条 citation 实例对应 70 条 unique，因 rubric 自身 6 组规则共享同一条短引（AF-3/IFVG-2、AF-5/IFVG-1、LQ-5/TIER-A-、TIER-A+/TIER-B、IFVG-4/RISK-2、IFVG-5/RISK-5）；全部为 rubric 既有条目、非编造 | 无需修改；后续如调整 rubric 引用集合，应保持引用子集与 148/148 回源回归 |
| N-3 | 非阻塞（说明性） | 样例中 `新闻/开盘瞬间`（7 字符）与 rubric LQ-6 的某条 citation quote 巧合重合，源于规则短标签与 `required_evidence` 的通用词，并非复制 citation；样例 Markdown 不展示任何 citation quote 原文 | 无需修改；JSON 报告中的 citations 已在 §2 逐条回源 |
| N-4 | 非阻塞（既有文件备案） | `evals/seed/refusal_cases.json`（Iteration 1 既有）的 `RF-11` 是拒答测试用例，含禁用词但带 `refuse`/「拒答/不提供」标记，按 REQ §2 与 C9 `MARK` 规则允许；本次扫描 0 正向命中 | 保留该拒答用例；后续维护不要移除其 `expected_behavior="refuse"` 说明 |
| N-5 | 非阻塞（文档提示） | `docs/usage/entry-review.md:152` 的 `export XINSHEN_CORPUS_DIR=<只读语料目录>` 为占位符，直接粘贴到 bash 会把 `<` 解析为重定向 | 可改为带引号占位（如 `export XINSHEN_CORPUS_DIR="/path/to/readonly-corpus"`）以提升复制安全性 |

## 9. 审校限制与声明

- 本报告仅覆盖引用 / 合规审校范围（任务要点 1–6）；规则三态判定与《课本》/规则库一致性、L0/L1 语义边界由 `domain-review-iter5` 独立负责；QA 独立测试结论由 `qa-iter5` 负责；本报告不代签。
- 独立复核期间未修改任何实现、知识库、模板、文档、样例、测试、夹具、REQ、QA 或领域审校文件；未执行 Git 写操作；除本报告外未在仓库写入任何文件（临时脚本与输出均在 `/tmp`）；报告内不出现本机绝对路径，语料根以 `$XINSHEN_CORPUS_DIR` 指代。
- 回源口径：`CitationValidator` 严格按 `src/premise_distill/citations.py` 既定逻辑（去空白与零宽字符后精确子串、定位 locator 区域）；引文预算按 Python `len(quote)` 计。
- 统计口径：公开合规扫描 78 个文本文件（落盘时磁盘状态）；待提交集合按 `git ls-files --cached --others --exclude-standard` 计数（落盘前 174、落盘后含本报告 175）；测试数字为独立复跑结果。
- 时间点说明：初审落盘时，`docs/testing/ITER-20261229-05-ledger-entry-review-test-report.md` 与 `docs/reviews/ITER-20261229-05-ledger-entry-review-domain-review.md` 尚未落盘；复审时两者及 QA 原始日志均已落盘（属 QA 与领域审校角色产物），本报告不对其结论作判断，C9 的 QA/审校证据齐备性由 `qa-iter5` / Leader 终态复跑确认。

## 10. 复审更新（2026-12-29，领域审校 B-1 / N-1 修复后增量复核）

- **触发**：领域审校初审提出 B-1（等量反向 `OPEN` 语义：持仓 Q 时反向 `OPEN` 数量 q == Q 只平旧仓、不新开仓）与 N-1（`docs/usage/entry-review.md` 第 101 行 L1 `evidence_level` 表述）；构建角色已修复并回告：`src/premise_distill/ledger/match.py`（`fill.quantity <= position_qty` 时 `close_qty = fill.quantity`、`open_qty = 0`，`q == Q` 不开新仓，费用全额计入旧周期）、`tests/test_ledger_parse.py`（等量反手测试改写 + `unmatched_exit` 新断言）、`docs/usage/entry-review.md`（第 57 行反手口径、第 101 行 L1 `evidence_level` 表述）；`examples/reports/entry-review-sample.md` 未变（mtime 早于修复时间）。
- **复审对象与变更**：`match.py` 352 行（初审 351）、`test_ledger_parse.py` 1,450 行（初审 1,427）、`docs/usage/entry-review.md` 162 行（行数不变）；其余新增文件未见改动。对上述文件及全部新增 20 个文本文件重跑独立合规扫描与检查。
- **独立复核结果（变更后）**：
  - 文档：`docs/usage/entry-review.md` 仍 **162 行** ≥40；6 个必需二级标题齐全；REQ §4.4 的 20 个必需关键词齐全（0 缺失）；无本机路径/邮箱/凭据/禁用词正向/外部体系词；第 57 行反手口径与第 101 行 L1 `evidence_level` 表述已更新，语句中无禁用词、无外部体系词。
  - 样例：`examples/reports/entry-review-sample.md` **160 行**，与 `render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))` 仍**逐字节一致**（样例文件未改动）。
  - 模板：42 行，15 次占位符 / 14 个 unique，全部为允许占位符（未改动）。
  - 源码与测试合规扫描：78 个文本文件（范围同 §3）仍为 **0 违规**（本机路径 0、个人邮箱 0、凭据 0、`xsec_token` 取值 0、禁用词正向 0、外部体系词 0）；新增 20 个文本文件逐文件 0；`match.py` 仅导入标准库 + `premise_distill`（无新增依赖/网络/写文件）；新增测试仍仅在 `tmp_path` 写入合成数据、不读取 `$XINSHEN_CORPUS_DIR`。
  - 引用：修复未触及规则引擎与引用绑定；4 份报告（L0、L1 `FAV`、L1 `ADV`、L1 `PARTIAL`）复算仍为 152 个 finding / **304** 条 citation 实例、**304/304** 子集精确、unique **70** 条、回源 **70/70** `valid/ok`、rubric 回归 **148/148** `valid/ok`；报告 unique quote 1,914 字符、单条最大 68 ≤120；新增公开引文 0 条 / 0 字符；REQ C6 检查块复跑 `AC6 PASS citations=152 unique=70 corpus=on checked=70/70 rules=148/148`（退出 0）。
  - 语料重叠：更新后 20 个新增文件 CJK 8 字滑窗 **766** 窗（初审 759）、命中 **7**、最长公共子串 **9** 字符（均为通用短语），无原始语料长文本。
  - 仓库卫生：复审时待提交集合 **178** 条（较初审新增 QA 测试报告、领域审校报告等产物），0 违规；`ledger_*` 4 条仍在 `tests/fixtures/synthetic/`；14 个交付物齐全；`pyproject.toml` 与 `ci.yml` 未改动；REQ C1 复跑 `AC1 PASS files=11 pending=178`（退出 0）、C7 复跑 `AC7 PASS md_lines=160 errs=0`（退出 0）；`tests/test_repo_hygiene.py` **4 passed**。
  - 测试：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` → **282 passed**，0 skipped（原 157 + 新 125 = `test_ledger_parse.py` 67 + `test_ledger_xlsx.py` 13 + `test_entry_review.py` 45）；`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下新测试 **125 passed**，0 skipped；`tests/test_repo_hygiene.py` **4 passed**。
  - 发现：复审未新增阻塞项（阻塞项 0 条）；初审非阻塞建议 N-1–N-4 状态不变；N-5（`docs/usage/entry-review.md` 第 152 行 `export XINSHEN_CORPUS_DIR=<只读语料目录>` 占位符）在本次修复中未改动，仍为非阻塞文档提示。
- **复审结论**：引用/合规范围维持通过；本次变更未引入新的合规或引用问题。

## 11. 最终结论（含 2026-12-29 复审更新）

- **复审后最终结论：通过**（2026-12-29，`compliance-review-iter5`，引用/合规审校范围内；初审通过，B-1/N-1 修复后复审维持通过）。
- 独立复核关键数字（复审更新后）：L0 + L1 `FAV` + L1 `ADV`（+ 部分上下文）共 4 份报告、152 个 finding、**304** 条 citation 实例全部为 rubric 对应 rule 既有引用的精确四字段子集（304/304）；unique 引用 **70** 条，回源 **70/70** `valid/ok`（100%）；rubric 既有引用回归 **148/148** `valid/ok`（100%）；报告 unique quote **1,914** 字符、单条最大 68 ≤120，全部来自 rubric 既有 3,655 字符短引，**新增公开引文 0 条 / 0 字符**；公开合规扫描 **78** 个文本文件、**0** 违规（本机路径 0、个人邮箱 0、凭据 0、`xsec_token` 取值 0、禁用词正向 0、外部体系词 0）；待提交集合 **178** 条（复审时）0 违规，14 个交付物全部在列；合成夹具均 2030 年纯合成、无原始语料根名 / WSL 挂载路径前缀 / `@`、无隐私；语料重叠 766 窗 7 命中、最长 9 字符，无原始语料长文本；`docs/usage/entry-review.md` 162 行 / 6 个必需二级标题 / 20 个关键词齐全；样例 160 行且与代码渲染逐字节一致；模板 14 个允许占位符；独立测试 `env -u XINSHEN_CORPUS_DIR` **282 passed**（原 157 + 新 125）、hostile env 新测试 **125 passed**、`test_repo_hygiene` **4 passed**，0 skipped；C6/C1/C7 检查块均 PASS（C1 `pending=178`、C6 `checked=70/70 rules=148/148`）。
- 阻塞项：**0**；非阻塞建议 N-1–N-5（§8.2）均不改变上述合规通过结论（N-5 在本次修复中未改动）。
- 驳回：0
