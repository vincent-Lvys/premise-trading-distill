# ITER-20261229-06 引用/合规审校报告（`compliance-review-iter6`）

- 迭代：`ITER-20261229-06-history-review`（分支 `iter/ITER-20261229-06-history-review`，基线 main `90a8ce4`）
- 需求依据：`docs/requirements/REQ-20261229-06-history-review.md` v1.0（冻结）§2 硬约束、§4.10、§5 AC1/AC3/AC4/AC6/AC8/AC9、§5.1 C1/C3/C4/C6/C8/C9、§6
- 审校角色：`compliance-review-iter6`（独立引用/合规审校，未参与实现；只读复核，不改被测文件、不做 Git 写操作、不代签 QA 或领域审校结论）
- 审校日期：2026-12-29
- 审校范围：① 报告 `rule_comparison` / `review_questions` / `next_checklist` 全部引用的有效性、无编造、四字段子集、回源与引文预算；② 公开合规扫描（独立脚本：本机路径/个人邮箱/凭据/`xsec_token`/禁用收益承诺词/禁用行情方向词/外部体系词）；③ 无原始语料或隐私泄漏；④ 仓库卫生与待提交集合；⑤ 文档/样例/模板合规；⑥ 独立运行测试与 REQ §5.1 检查块复核。
- 说明：本报告只覆盖引用/合规审校范围；L0 边界与《课本》§10.1/§10.2 语义一致性由 `domain-review-iter6` 独立负责，AC1–AC9 的 QA 执行结论由 `qa-iter6` 负责，Leader 终验由 `team-lead` 负责。

## 1. 审校对象（只读）

| 类别 | 文件 / 规模 |
|---|---|
| 引用基准 | `knowledge/rules/a-plus-rubric.json`（38 rules / 148 citations / 128 条 unique quote / quote 合计 3,655 字符 / 单条最大 68）、`knowledge/source_manifest.json`（109 sources / 5 missing：XS-L24、XS-V08、XS-S01–XS-S03）、`src/premise_distill/citations.py`（`CitationValidator`） |
| 实现 | `src/premise_distill/review/history_review.py`（1,716 行）、`src/premise_distill/review/__init__.py`（41 行，增量导出 3 个新名字） |
| 模板 / 文档 / 样例 | `templates/history-review.md`（58 行）、`docs/usage/history-review.md`（214 行）、`examples/reports/history-review-sample.md`（158 行 / 15,802 字节） |
| 测试 / 卫生 / CI | `tests/test_history_review.py`（1,354 行 / 50 passed）、`tests/test_repo_hygiene.py`、`pyproject.toml`、`.github/workflows/ci.yml` |
| 种子 / 过程文档 | `evals/seed/synthetic_ledger.csv`（6 笔 2030 年合成交易）、`docs/requirements/REQ-20261229-06-history-review.md`、`docs/iterations/ITER-20261229-06-history-review.md` |

## 2. 引用有效性与无编造（独立复核）

### 2.1 方法

- 独立脚本（`/tmp` 内联执行，不写仓库）设置 `XINSHEN_CORPUS_DIR` 指向本机只读语料目录，构造 `CitationValidator("knowledge/source_manifest.json", $XINSHEN_CORPUS_DIR)`，输入 `review_history("evals/seed/synthetic_ledger.csv")` 的真实报告。
- 收集三处引用：`rule_comparison`（5 条规则）、`review_questions`（Q1–Q8）、`next_checklist`（`citation` 非 null 的项），逐条校验：① 恰为 `{source_id, file, locator, quote}` 四字段；② 与该 `rule_id` 在 rubric 中的既有 citation **四字段完全相等**（子集关系，不新增/不改写/不跨规则借用）；③ `rule_comparison` 恰为该 rule `citations[:2]`（顺序一致），`review_questions` 与 REQ §4.6 冻结表逐项一致，`next_checklist[9:]` 的 `citation` 等于对应 `review_questions[i].citations[0]`、`rule_id` 等于 `source_rule_ids[0]`；④ 结构：`source_id` ∈ manifest `sources` 且 ∉ `missing`、`file` == manifest `path` 的 basename、`locator`/`quote` 非空且 `len(quote) ≤ 120`；⑤ `CitationValidator.validate(c)` 判 `verdict="valid"` 且 `reason_code="ok"`；⑥ 回归校验 rubric 既有 148 条引用。

### 2.2 结果

| 报告区块 | citation 实例 | 四字段子集 | 结构合规 | 回源 valid/ok |
|---|---|---|---|---|
| `rule_comparison`（REVIEW-1..5，各 2 条） | 10 | 10/10 | 10/10 | 10/10 |
| `review_questions`（Q1–Q8：1/1/1/2/1/1/2/2） | 11 | 11/11 | 11/11 | 11/11 |
| `next_checklist`（Q1–Q8 各 1 条；第 1–9 项 citation=null） | 8 | 8/8 | 8/8 | 8/8 |
| **合计** | **29** | **29/29（100%）** | **29/29** | **29/29（100%）** |
| rubric 既有引用回归 | 148 | — | — | **148/148（100%）** |

- **unique 与引文预算**：29 条实例对应 **17** 条 unique 引用（17 条 unique quote，合计 **304** 字符、单条最大 **34** ≤120）；按实例计 quote 合计 486 字符、单条最大 34。17 条 unique quote 全部落在 rubric 既有的 128 条 quote（3,655 字符、单条最大 68）之内，**新增公开引文 0 条 / 0 字符**；`source_id` 全部 ∈ manifest 109 个来源、0 条来自 `missing` 5 个缺稿；`file` 全部等于 manifest `path` 的 basename；locator/quote 均非空。无编造、无改写、无编造 locator。
- **REQ C3 检查块独立复跑**：`C3 corpus=set 报告引用 29 条回源通过；rubric 引用 148/148 回源通过` + `AC3 PASS`（退出 0）。

### 2.3 Q1–Q8 引文与《课本》§10.1 / §10.2 原文核对

| 题 | section / rule | citation（source_id｜locator｜quote） | 与原文对照 |
|---|---|---|---|
| Q1 | §10.1 / REVIEW-2 | XS-BOOK-10｜§10.1 L15-L15｜上周的高周期前提是什么？ | `10_第十章_复盘与一致性.md` L15 原文「1. **上周的高周期前提是什么？** 价格最终走了哪条路径？」；问题文本完整覆盖 L15 两问，语义支持 |
| Q2 | §10.1 / REVIEW-2 | XS-BOOK-10｜§10.1 L16-L16｜哪些交易是系统内？哪些是系统外？ | 原文 L16「2. **哪些交易是系统内？哪些是系统外？** 系统外的交易为什么发生？」；语义支持（「为何发生」） |
| Q3 | §10.1 / REVIEW-2 | XS-BOOK-10｜§10.1 L17-L17｜下周的三种情景是什么？ | 原文 L17「3. **下周的三种情景是什么？** 如果先扫上/先扫下，各自怎么做？」；语义支持（「先扫上 / 先扫下」） |
| Q4 | §10.2 / REVIEW-4 | XS-V14｜[00:46:31] @char:23–46｜你需要包含进去自己的大周期的分析如何建立的偏见；XS-BOOK-10｜§10.2 L63-L63｜大周期分析：偏见是怎么建立的？ | V14 @ 00:46:31 原句在 char:23–46 区间内逐字命中；《课本》L63 原文即「1. 大周期分析：偏见是怎么建立的？」；语义支持 |
| Q5 | §10.2 / REVIEW-4 | XS-V14｜[00:46:31] @char:59–75｜你是如何把它运用到小周期里面去的 | 同一 V14 段内 char:59–75 逐字命中；语义支持「把大周期偏见运用到小周期」 |
| Q6 | §10.2 / REVIEW-4 | XS-BOOK-10｜§10.2 L65-L65｜为什么在这个位置入场？ | 《课本》L65 原文即「3. 为什么在这个位置入场？」；逐字一致 |
| Q7 | §10.2 / REVIEW-4 | XS-V14｜[00:46:31] @char:7–23｜你都不可能只是只是写着一两句话的；XS-V14｜[00:46:58] @char:90–102｜赚钱的单子不代表你做的好 | 两段均为 V14 原句逐字命中（`@char` 区间经 `CitationValidator` 回源 valid/ok）；对应 REVIEW-4「合格复盘最低要求（不能只写一两句）」与「过程与结果分开评价」语境；「止损理由/问题出在哪里」的表述在同一 V14 段 char:75 之后但不在冻结 quote 区间内（见 N-4，非阻塞） |
| Q8 | §10.2 / REVIEW-4 | XS-V14｜[00:46:58] @char:49–59｜有没有可以改进的地方；XS-V14｜[00:46:58] @char:36–47｜然后记录一下自己的情绪 | 同一 V14 段（00:46:58）char:49–59 与 char:36–47 逐字命中；分别支持「改进」与「情绪」两问；语义支持 |

- Q1–Q3 的 3 条引用均为 REVIEW-2 既有 citations；Q4–Q8 的 8 条引用均为 REVIEW-4 既有 citations；Q1–Q3 至少 1 条 locator 含 `§10.1`，Q4、Q6 至少 1 条 locator 含 `§10.2`（与 REQ §4.6 冻结表一致）。
- 报告只为题目输出问题、引用与 `needs`，不生成任何「答案」。

## 3. 公开合规扫描（独立脚本，不只信 C8）

### 3.1 范围与口径

- 范围按 REQ §5 AC8 ③：磁盘目录 `src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/reports/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/` + 单文件 `knowledge/terminology.md`；文本后缀 `.md/.txt/.json/.jsonl/.py/.yml/.yaml/.toml/.cfg/.ini/.csv`，共 **83** 个文本文件（排除 `__pycache__`/`.pytest_cache`）。
- 独立扫描模式按字符串拼接构造（避免自匹配）：WSL 挂载前缀、`/(home|Users)/<user>/`、Windows 盘符路径、个人邮箱（`git@github.com`、`*@users.noreply.github.com` 白名单）、凭据/私钥形状（`ghp_`/`gho_`/`github_pat_`/`sk-`/`AKIA`/`-----BEGIN … PRIVATE KEY-----`/`xox[abprs]-`/`AIza`）、`xsec_token` 取值、收益承诺禁用词 9 个、禁用行情方向词 8 个、外部体系词（Keyshotvv / 温温 / Trader 温温 / 通用 ICT / GEX 等）。
- 禁用行情方向词按 REQ §2 零容忍（否定语境也不豁免），在 8 个文件（报告 JSON、报告 Markdown、`history_review.py`、`review/__init__.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md`）逐文件字面量检查。

### 3.2 结果

| 检查项 | 命中 |
|---|---|
| 本机绝对路径（WSL 挂载 / 用户主目录 / Windows 盘符） | **0** |
| 个人邮箱 | **0** |
| 凭据 / 私钥形状 | **0** |
| `xsec_token` 取值 | **0** |
| 禁用行情方向词（8 词，8 个文件字面量） | **0** |
| 禁用收益承诺词正向表述（9 词，按 §2 标记规则） | **0 违规** |
| 外部体系词（6 个新增交付物，体系隔离） | **0 违规** |

- 禁用收益承诺词的字面量仅见于既有文件（Iteration 0–5）：`src/premise_distill/cleaning/verify.py:83-85`（禁用词检测清单）、`scripts/validate_rules.py:134-136`（`BANNED_RETURN_WORDS` 禁用清单）、`config/cleaning.yaml:53`（「不保证…」否定性正则）、`evals/seed/refusal_cases.json` 的拒答用例（`expected_behavior="refuse"` / `expected_reason` 含拒答、不提供）；按 REQ §2 标记规则与 C8 JSON 单元判定均非正向表述。本迭代 6 个新增交付物及生成的报告 JSON/MD **0** 命中。
- 外部体系词：6 个新增交付物中 `Keyshotvv`/`温温`/`GEX` 等 0 命中；`docs/usage/history-review.md:149` 出现 1 处「通用 ICT」，位于同行否定语境「不混用外部体系规则，不用通用 ICT 记忆补写」（含标记词「不混」），按 REQ §2 体系隔离标记规则允许（见 N-1）；模板、样例、源码、测试均无外部体系词。
- 待提交新增文件（含 `docs/usage/history-review.md`、`examples/reports/history-review-sample.md`、`templates/history-review.md` 与 3 个代码/测试文件）逐文件检查：本机路径 0、邮箱 0、凭据 0、禁用词正向 0、禁用行情方向词 0。
- **REQ C8 检查块独立复跑**：`AC8 PASS usage/样例 达标；公开合规扫描 83 文件 0 违规；体系隔离 0 违规`（退出 0），与独立扫描一致。

## 4. 无原始语料 / 隐私泄漏

- **合成数据**：`evals/seed/synthetic_ledger.csv` 6 笔均为 2030 年虚构记录（`notes` 均含 `synthetic placeholder row`），无姓名/账号/邮箱/手机号/真实交割单；样例与报告均由该种子生成。`tests/test_history_review.py` 仅使用该种子与 `tmp_path` 内联合成数据（2030 年，如 `2030-07-01`、`2030-03-01`），不读取 `$XINSHEN_CORPUS_DIR`（仅 docstring 提及变量名）。
- **语料重叠扫描**（独立）：对 6 个新增交付物 + 生成报告 JSON/MD 与 manifest 109 个来源规范化全文（约 108.9 万字符）做 CJK 8 字滑窗：合计 70,066 窗、命中 782 窗（多为 Markdown 表格分隔符、英文标识与 rubric 既有短引）。最长公共子串 34 字符，为 rubric REVIEW-5 既有 citation quote（「如果按规则止损，这次损失应进入样本，不必马上给模型增加一个过滤条件。」≤120）；排除 rubric 既有文本（quotes/claim/required_evidence）与表格分隔符后，其余最长重合 14 字符（`场模型（CISD/IFVG）`、manifest 文件名/章节名等通用片段）。无成段复制、无原始语料全文、无 Discord/Notion/《课本》全文。
- **文档/样例/模板**：`docs/usage/history-review.md`、`examples/reports/history-review-sample.md`、`templates/history-review.md` 未出现 citation quote 之外的长语料文本；样例中的引文仅为 Q1–Q8 冻结的 17 条短引（与 rubric 既有引用一致）。
- **代码/测试**：`history_review.py` 与 `review/__init__.py` 仅导入标准库 + `premise_distill`（AST 复核：`argparse/datetime/decimal/json/os/pathlib/re/sys/typing/__future__` 与 `premise_distill`；无 `openpyxl`/`pandas`/`xlrd`/`numpy`/网络/LLM 模块）；新增测试不写仓库文件（CLI 输出仅写 `tmp_path`）。

## 5. 仓库卫生与待提交集合

- **待提交集合**（`git ls-files --cached --others --exclude-standard`）：本报告落盘前 **192** 条；落盘后复核 **193** 条（含本报告）。按 C1 路径规则（`^data/`、`^private/`、`.sqlite/.db`、媒体后缀、`.raw.txt`、`transcripts*/corpus/cleaned/raw` 目录、含 `token` 片段、含 `@`）检查 **0 违规**。
- **文件名规则**：匹配 `(^|/)(trades?|ledger|交割单)[^/]*$` 的待提交路径恰 4 条：`tests/fixtures/synthetic/ledger_aliases.csv`、`ledger_bad_missing_column.csv`、`ledger_fill_level.csv`、`ledger_fill_level.xlsx`，全部位于唯一豁免前缀 `tests/fixtures/synthetic/` 下；其余位置 0 条。
- **交付物**：6 个交付物均在待提交集合；`pyproject.toml` 与 `.github/workflows/ci.yml` 相对 HEAD 无改动（`git diff --stat HEAD` 为空），无 `openpyxl`/`pandas`/`xlrd`，CI 仍为 `python -m pip install pytest PyYAML`；`src/premise_distill/review/__init__.py` 仍导出 `review_entry`/`render_markdown`/`ReviewError`（对象身份与 `entry_review` 中一致），`__all__` 恰 6 个名字，`__dir__()` 返回排序结果。
- `tests/test_repo_hygiene.py` **4 passed**；`tests/test_entry_review.py` + `tests/test_ledger_parse.py` + `tests/test_ledger_xlsx.py` 合计 **125 passed**（45 + 67 + 13），无回归。

## 6. 文档 / 样例 / 模板合规

- `docs/usage/history-review.md`：**214 行**（≥40）；7 个必需二级标题齐全（`## 用法`、`## 输入`、`## 报告结构`、`## L0 边界与无法验证项`、`## OHLCV 适配接口（v0.2）`、`## 限制`、`## 复现命令`）；REQ §4.10 的 26 个必需关键词齐全（0 缺失）；说明 OHLCV v0.2 接口（`OHLCVAdapter`/`visible_bars`/`防未来函数`/`as_of`）与「不提供买卖指令」「不承诺收益」「不判断行情方向」；含 `XINSHEN_CORPUS_DIR` 只读回源说明；无本机路径/邮箱/凭据/禁用词正向/禁用行情方向词字面量。
- `examples/reports/history-review-sample.md`：**158 行**（≥40），与 `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` **逐字节一致**（`sample.encode() == rendered.encode()`，15,802 字节）；含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证`、`SYN-0001`…`SYN-0006`、`§10.1`、`§10.2`、`REVIEW-2`、`REVIEW-4`、`Q1`…`Q8`、`OHLCV`、`v0.2`；不含 `2026-`。
- `templates/history-review.md`：**58 行**；占位符 18 次 / **17 个 unique**，集合恰为 REQ §4.9 允许的 17 个（`{{disclaimer}}` 出现 2 次），无未知占位符。
- 渲染首屏（前 20 行）同时含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证项`；9 个 `##` 二级标题与 3 个 `###` 三级标题齐全且按序；输出以 `\n` 结尾；报告 JSON/MD 不含 `2026-`、本机路径、临时目录。
- 确定性：两次 `review_history` 规范 JSON 逐字节一致、两次 `render_history_markdown` 一致；两次 CLI `--out-json`/`--out-md` 与该规范输出/样例一致（CLI stdout 摘要为 `info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17`）。

## 7. 独立测试与检查块复核

| 命令 / 检查 | 结果 |
|---|---|
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` | **332 passed**，0 skipped（1 warning） |
| `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder python3 -m pytest -q tests/test_history_review.py` | **50 passed**，0 skipped |
| `python3 -m pytest -q tests/test_repo_hygiene.py` | **4 passed** |
| `python3 -m pytest -q tests/test_entry_review.py tests/test_ledger_parse.py tests/test_ledger_xlsx.py` | **125 passed** |
| REQ §5.1 检查块（独立从 REQ 提取 1,512 行脚本，`XINSHEN_CORPUS_DIR` 只读导出）落盘前 | **AC1–AC8 PASS**；AC9 仅因缺本报告（`docs/reviews/ITER-20261229-06-history-review-compliance-review.md`）而未通过 |
| REQ §5.1 检查块落盘后复跑 | 见 §8 末行（本报告落盘后复核结果） |
| API/CLI smoke | `premise_distill.review` 6 个导出名字与对象身份正确；两个模块 `--help` 退出 0 且参数齐全；样例与渲染逐字节一致 |

## 8. 发现

### 8.1 阻塞项

- **阻塞项 0 条**（B-0）。引用有效、无编造，公开交付物合规扫描 0 违规，仓库卫生 0 违规，无原始语料或隐私泄漏，文档/样例/模板达标，测试与回归通过。

### 8.2 非阻塞项

| 编号 | 级别 | 说明 | 建议 |
|---|---|---|---|
| N-1 | 非阻塞（否定语境备案） | `docs/usage/history-review.md:149` 出现 1 处「通用 ICT」，位于同行否定边界句「不混用外部体系规则，不用通用 ICT 记忆补写」，按 REQ §2 标记规则允许；与既有 `docs/usage/entry-review.md:115` 表述一致；非新增判定来源 | 无需修改；后续修订保持同行否定语境 |
| N-2 | 非阻塞（文档提示） | `docs/usage/history-review.md:188` 的 `export XINSHEN_CORPUS_DIR=<只读语料目录>` 为占位符，直接粘贴到 bash 会把 `<` 解析为重定向 | 可改为带引号占位（如 `export XINSHEN_CORPUS_DIR="<只读语料目录>"`）以提升复制安全性 |
| N-3 | 非阻塞（说明性） | 报告 JSON/Markdown、样例与源码中出现 `@char:` 定位串（rubric 既有视频 locator 的冻结格式）以及测试/文档中的 `@pytest.mark.parametrize`、`@runtime_checkable` 语法；均非邮箱、非路径，待提交文件路径不含 `@`，邮箱正则 0 命中 | 无需修改；`@char:` 为 rubric 既有 locator 格式，不得改写 |
| N-4 | 非阻塞（语义说明） | Q7 的两条冻结引用（`你都不可能只是只是写着一两句话的`、`赚钱的单子不代表你做的好`）逐字来自 rubric REVIEW-4 既有 citations 与 V14 原文，支持「合格复盘最低要求」与「过程/结果分开」语境；「止损理由/问题出在哪里」的具体表述在同一 V14 段 char:75 之后但不在冻结 quote 区间内（REQ §4.6 冻结表已固定该题引用） | 无需修改；引用无编造，语义一致性由领域审校独立负责 |
| N-5 | 非阻塞（既有文件备案） | AC8 扫描范围内既有文件（`evals/seed/refusal_cases.json`、`rule_tristate_cases.json`、`teaching_qa.json`、`scripts/validate_rules.py`、`src/premise_distill/cleaning/verify.py`、`config/cleaning.yaml`、`docs/usage/entry-review.md`）含禁用词或外部体系词，均属拒答用例/校验清单/否定边界语境（Iteration 0–5 既有，非本迭代新增），C8 与独立扫描均判 0 违规 | 保留；后续维护不要移除其拒答/禁用标记 |

## 9. 审校限制与声明

- 本报告仅覆盖引用/合规审校范围（任务要点 1–6）；L0 边界与《课本》§10.1/§10.2 语义一致性由 `domain-review-iter6` 负责，QA 结论由 `qa-iter6` 负责，本报告不代签。
- 独立复核期间未修改任何实现、知识库、模板、文档、样例、测试、夹具、REQ、QA 或领域审校文件；未执行 Git 写操作；除本报告外未在仓库写入任何文件（临时脚本与输出均在 `/tmp`）；报告内不出现本机绝对路径，语料根以 `$XINSHEN_CORPUS_DIR` 指代，回源时只读指向本机语料目录。
- 回源口径：`CitationValidator` 严格按 `src/premise_distill/citations.py` 既定逻辑（去空白与零宽字符后精确子串、定位 locator 区域）；引文预算按 Python `len(quote)` 计。
- 统计口径：公开合规扫描 83 个文本文件（磁盘状态）；待提交集合按 `git ls-files --cached --others --exclude-standard` 计数（落盘前 192、落盘后含本报告 193）；测试数字为独立复跑结果。
- 时间点说明：初审落盘时 QA 测试计划/报告/raw 日志与领域审校报告均已落盘；本报告落盘后复跑 REQ §5.1 检查块，AC1–AC9 全部通过（AC9 的 QA/领域证据齐备性由 QA 与 Leader 终验确认，本报告不代签其结论）。

## 10. 最终结论

- **最终结论：通过**
- 驳回：0
- 独立复核关键数字：报告引用实例 **29** 条（`rule_comparison` 10 + `review_questions` 11 + `next_checklist` 8），unique 引用 **17** 条（unique quote 17 条、304 字符、单条最大 34 ≤120；实例合计 486 字符），四字段子集 **29/29**（100%），回源 `valid/ok` **29/29**（100%），rubric 既有引用回归 **148/148** `valid/ok`（100%），新增公开引文 **0** 条 / 0 字符；公开合规扫描 **83** 个文本文件 **0** 违规（本机路径 0、个人邮箱 0、凭据 0、`xsec_token` 取值 0、禁用行情方向词 0、禁用收益承诺词正向 0、外部体系词违规 0）；待提交集合 **193** 条（含本报告）0 违规，个人交割单模式路径 4 条均在 `tests/fixtures/synthetic/`；语料重叠最长 34 字符为 rubric 既有短引，无原始语料长文本；`docs/usage/history-review.md` 214 行 / 7 个二级标题 / 26 关键词齐全；样例 158 行且与渲染逐字节一致；模板 17 个允许占位符；独立测试 `env -u XINSHEN_CORPUS_DIR` **332 passed**（0 skipped）、hostile env `test_history_review.py` **50 passed**、`test_repo_hygiene.py` **4 passed**、既有回归 **125 passed**；REQ §5.1 检查块落盘后复跑 AC1–AC9 全部 PASS。
- 阻塞项：**0**；非阻塞项 N-1–N-5（§8.2）均不改变引用/合规范围通过结论。
