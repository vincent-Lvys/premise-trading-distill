# REQ-20261229-06：Iteration 6 — 历史复盘 v0（记录层）（`ITER-20261229-06-history-review`）

- 需求 ID：`REQ-20261229-06-history-review` ｜ 所属迭代：`ITER-20261229-06-history-review`（代码 / 评测 / 文档迭代；分支 `iter/ITER-20261229-06-history-review`，基于 main `90a8ce4`）｜ 日期：2026-12-29
- 作者：需求/产品角色 `req-author-iter6`（独立于 Leader 与构建，不写实现）｜ 独立测试 / QA：`qa-iter6` ｜ 独立审校：领域审校 `domain-review-iter6`、引用/合规审校 `compliance-review-iter6`
- 状态：**AC 已冻结 v1.0**
- 依据：`docs/development-plan.md` v0.4 §1（Finding / Citation 契约）、§2（信息级别 L0 记录层与硬规则）、§3（A+ 口径）、§5 Iteration 6、§6；`docs/iterations/ITER-20261229-06-history-review.md`；`CLAUDE.md` §1–§2；Iteration 1–5 产出（`evals/seed/synthetic_ledger.csv`、`evals/seed/record_review_case.json`、`knowledge/rules/a-plus-rubric.json`、`knowledge/rules/risk-and-review.md`、`knowledge/rules/a-plus-checklist.md`、`knowledge/source_manifest.json`、`src/premise_distill/ledger/`、`src/premise_distill/review/entry_review.py`、`src/premise_distill/citations.py`）
- 冻结约束：本文件冻结 AC1–AC9 及检查命令 C1–C9；未按 §7 发布新版前不得改 AC。构建角色按本文件实现与自测；QA 独立执行 §5.1；Leader 按 QA 报告 + 审校意见终验。
- 关键路线决定：
  1. **v0 只做 L0 记录层**：`review_history` 不接受 L1 用户上下文（`context` 非 `None` → `HistoryReviewError(code="bad_context")`），不接受 L2/OHLCV 行情输入（`ohlcv` 非 `None` → `HistoryReviewError(code="l2_not_supported")`）；显式拒绝，不得静默忽略。
  2. **OHLCV 适配接口先冻结、最小可测**：模块内冻结 `OHLCVAdapter`（`typing.Protocol`，`@runtime_checkable`，`get_bars(self, symbol, start, end, *, as_of)`）与真实实现、真实可测的防未来函数纯函数 `visible_bars(bars, as_of)`（只保留 `timestamp <= as_of` 的 bars）；v0.2 再接入行情层；测试骨架不得是空的 `pass`。
  3. **做对/做错/待确认只基于记录层事实**：`did_right`/`did_wrong` 只依据 `stop_price`/`r_multiple`/`flags` 等记录层字段，禁止以 `pnl_usd`/`r_multiple` 正负或大小倒推；同结构、盈亏翻转的输入三类集合必须完全相同；全部质量与过程判断进入 `to_confirm`。
  4. **复盘问题直接取 rubric 既有文本与引用**：`review_questions` Q1–Q8 覆盖《课本》§10.1 周复盘三问（REVIEW-2）与 §10.2 合格复盘最低要求（REVIEW-4）；引用为 rubric 既有 citations 的精确四字段子集，不新增、不改写、不编造 locator。
  5. **零新依赖**：仅标准库 + `premise_distill`（可导入 `premise_distill.ledger`）；`pyproject.toml` 与 `.github/workflows/ci.yml` 不改（CI 仍只安装 `pytest PyYAML`）。

## 1. 目标 / 范围 / 范围外

**目标**：用同一份交割单解析结果（`premise_distill.ledger.parse_ledger`，与 `entry_review` 相同输入口径）生成**记录层（L0）期间复盘报告**（JSON + Markdown）：按 `entry_time` 闭区间过滤期间；输出时间线、REVIEW-1..5 规则对照、做对 / 做错 / 待确认（只依据记录层事实，**不以盈亏倒推**）、覆盖《课本》§10.1 周复盘三问与 §10.2 合格复盘最低要求的 8 条复盘问题（附 rubric 既有引用）、固定的 9 项无法验证项、下次检查表，以及 OHLCV（L2，v0.2）适配接口与防未来函数的最小可测骨架。报告首屏声明「未读取行情」、信息级别 L0 与免责声明；不出现任何无依据的行情方向描述；同一输入两次运行 JSON 与 Markdown 逐字节一致。

| 类 | 交付物 | 说明 |
|---|---|---|
| 历史复盘模块 | `src/premise_distill/review/history_review.py` | 公开 API：`review_history`、`render_history_markdown`、`HistoryReviewError`、`visible_bars`、`OHLCVAdapter`、`main`；CLI `python3 -m premise_distill.review.history_review`；仅标准库 + `premise_distill`（§4.1） |
| 模块增量导出 | `src/premise_distill/review/__init__.py` | 追加导出 `review_history`、`render_history_markdown`、`HistoryReviewError`（惰性转出）；**不得破坏**既有 `review_entry`、`render_markdown`、`ReviewError` 导出与行为（§4.1.1） |
| 报告模板 | `templates/history-review.md` | 17 个冻结占位符 + 9 个二级章节 + 3 个三级小节（§4.9） |
| 测试 | `tests/test_history_review.py` | 纯合成、`tmp_path`；passed ≥15；无 `XINSHEN_CORPUS_DIR` 可跑、0 skipped；含 OHLCV 防未来函数测试骨架（§4.10） |
| 使用文档 | `docs/usage/history-review.md` | ≥40 行：用法、输入、报告结构、L0 边界与无法验证项、OHLCV v0.2 接口、限制、复现命令（§4.10） |
| 样例报告 | `examples/reports/history-review-sample.md` | 由真实代码对 `evals/seed/synthetic_ledger.csv` 生成，与 `render_history_markdown(review_history(...))` 逐字节一致（§4.10） |
| 本地派生（不入库） | — | 本迭代不新增任何 `data/` 派生文件；测试临时文件只写系统临时目录 |

**范围外**：ICT 教学（Iteration 7）、Skill 封装与 `make demo`（Iteration 8）、全量评测/CI 门禁/tag/Release（Iteration 9）；L1 用户上下文（v0 显式拒绝）、L2/OHLCV 行情实际读取与行情级计算（v0.2 实现，仅冻结接口与防未来函数最小函数）；不自动反推止损、不自动打分/加权总分、不输出 A+/A-/B 档位；不改 `entry_review.py` 与 Iteration 5 既有行为；不改原始语料（`$XINSHEN_CORPUS_DIR` 只读）；不提交任何真实交割单或个人交易数据；不改既有 REQ、迭代记录与审校文件；不改 `pyproject.toml` 依赖与 `ci.yml` 安装步骤。

## 2. 角色与硬约束

| 角色 | 人 | 职责 |
|---|---|---|
| Leader | `team-lead` | 拆解派工、终验、写迭代记录；不写实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter6` | 冻结本 REQ；AC 缺陷时发新版并登记 §7 |
| 构建·复盘引擎 | `build-history-iter6` | `src/premise_distill/review/history_review.py`、`src/premise_distill/review/__init__.py`（增量导出）、`templates/history-review.md`、`tests/test_history_review.py` |
| 构建·文档/样例 | `build-docs-iter6` | `docs/usage/history-review.md`、`examples/reports/history-review-sample.md`（由真实代码对种子生成并保持一致） |
| QA | `qa-iter6` | 独立执行 §5.1（C1–C8 构建完成后先跑；C9 的 QA/审校证据检查在报告与审校完成后终态复跑），落盘 `docs/testing/`；不改 `src/`/`knowledge/`/`templates/`/`examples/`/`tests/` |
| 领域审校 | `domain-review-iter6` | 独立核对 L0 边界（不出现行情判断、不按盈亏倒推做对/做错）、复盘问题结构与《课本》§10.1/§10.2 及规则库一致、引用语义正确、OHLCV 防未来函数骨架合理；写 `docs/reviews/ITER-20261229-06-history-review-domain-review.md` |
| 引用/合规审校 | `compliance-review-iter6` | 独立复核引用可解析/无编造/出自规则库既有引用、引文预算、无收益承诺禁用词、无无依据行情描述、无本机路径/邮箱/凭据、体系隔离、公开合规扫描与待提交集合、合成夹具无真实数据；写 `docs/reviews/ITER-20261229-06-history-review-compliance-review.md` |

硬约束：
- **需求先行 / 角色独立**：AC 已冻结；构建角色只做实现与 smoke 自测；QA 与全部构建角色不同 agent；领域审校与引用/合规审校均不参与实现；Leader 不写实现、不写 AC、不代签 QA/审校。
- **子 agent 不 git 写操作**：所有子 agent 不执行 Git 写命令（add/commit/push/tag 等）；提交与合并由 Leader 完成。QA/审校只写 `docs/testing/`、`docs/reviews/`。
- **不写真实交割单 / 纯合成数据**：不得读取、复制、改写任何真实交割单或个人交易数据；全部测试数据为合成（`evals/seed/synthetic_ledger.csv` 6 笔 2030 年虚构记录，或测试内 `tmp_path` 构造的 2030 年虚构记录），无姓名/账号/邮箱/手机号；不得新增文件名匹配个人交割单模式的文件（`tests/fixtures/synthetic/` 为唯一豁免前缀；本迭代不新增夹具）。
- **不构成投资建议 / 合规红线**：报告、模板、样例、文档、测试与代码注释不得出现收益承诺类禁用词的正向使用（禁用词清单：`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`；同一或上下 1 行含 `禁止`/`严禁`/`不得`/`拒绝`/`不构成`/`不提供`/`不承诺`/`不推荐`/`不保证`/`避免`/`反例`/`违规`/`禁用`/`验收` 等标记词允许）；报告、样例与文档必须含「仅供学习研究，不构成投资建议」类声明；不得用合成数据推断真实业绩。
- **禁用无依据行情描述（零容忍）**：报告 JSON/Markdown、模板、样例、使用文档、模块源码与测试中**完全禁止**出现以下 8 个禁用行情方向词的字面量（否定语境也不豁免）：`行情显示`、`走势显示`、`应该会`、`大概率会`、`预计会涨`、`预计会跌`、`预计上涨`、`预计下跌`。需要说明该限制时改写为「不判断行情方向」「不输出无依据的方向性描述」等；测试与检查块如须列举这些词，必须用字符串拼接构造（如 `"行情" + "显示"`），不得出现字面量。
- **不混体系**：规则与引用只来自小新神 Premise Trading 规则库（`knowledge/rules/a-plus-rubric.json`）；新增代码/文档/测试/样例不得把其他体系或通用 ICT 规则作为判定来源（允许否定语境说明边界：同行或上下 1 行含 `禁止`/`严禁`/`不得`/`不混`/`不做`/`不采用`/`排除`/`外部知识`/`体系边界`/`非本体系`）。
- **无本机绝对路径 / 邮箱 / 凭据**：公开交付物（`src/`、`templates/`、`docs/usage/`、`examples/reports/`、`tests/`、`evals/seed/`、`knowledge/rules/`）不得含 WSL 挂载路径、`$HOME` 路径或 Windows 盘符路径（语料根一律写 `$XINSHEN_CORPUS_DIR` 占位）；不得含个人邮箱（`git@github.com`、`*.users.noreply.github.com` 除外）或凭据/私钥形状。
- **原始只读 / 不联网**：`$XINSHEN_CORPUS_DIR` 下一切文件只读；复盘引擎只读本地文件、只用 Python 标准库与 `premise_distill` 包内模块，不联网、不调用 LLM；不得引入 `openpyxl`/`pandas`/`xlrd`/`numpy` 等第三方依赖；`review_history`/`render_history_markdown`/`visible_bars` 不读语料（仅 `CitationValidator` 在 QA/审校阶段按需回源校验既有引用）。
- **数据契约先行 / 确定性**：函数名、CLI、输入输出 schema、错误码、枚举、排序、舍入、占位符与渲染格式以本文件 §4 为准；同一输入两次运行 JSON 与 Markdown 逐字节一致，输出不含运行时间戳、随机数、本机路径或绝对临时路径。
- **缺证据不默认 pass/fail、不反推、不倒推**：缺证据输出 `unknown`/`to_confirm` + 需要补什么；缺止损 `r_multiple = null` 且不得反推；不得用盈亏结果倒推做对/做错或规则状态；`did_right`/`did_wrong` 判定不得读取 `pnl_usd` 的符号或大小。
- **技能边界**：本迭代不实现教学问答、Skill 封装；`history_review.py` 可复用 `premise_distill.ledger.parse_ledger`，但不得修改 `entry_review.py` 的任何行为。

## 3. 前置与输入

- 计划与立项：`docs/development-plan.md` v0.4 §1（`Finding { rule_id, status: pass|fail|unknown|na, evidence, evidence_level, citations[] }`、`Citation { source_id, file, locator, quote }`）、§2（L0 记录层能核/不能核清单与硬规则）、§3（A+ 口径、不造加权总分、主观项只提示需人工判断）、§5 Iteration 6、§6；`docs/iterations/ITER-20261229-06-history-review.md`。
- 种子与评测输入：
  - `evals/seed/synthetic_ledger.csv`（trade 模式，6 笔 2030 年合成交易：`trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,pnl_usd,r_multiple,notes`）。经 Iteration 5 `parse_ledger` 解析结果：`rows_total=rows_kept=6`、`duplicates_removed=0`、`fees` 全 0、`flags` 全 `[]`；6 笔为 SYN-0001（NQ LONG，2030-01-15，R=2.0/pnl=400）、SYN-0002（NQ SHORT，2030-01-16，R=-1.0/pnl=-200）、SYN-0003（ES LONG，2030-02-03，R=3.0/pnl=1200）、SYN-0004（ES SHORT，2030-02-04，R=0.0/pnl=0）、SYN-0005（NQ LONG，2030-02-11，`stop_price=null`、R=null、pnl=300）、SYN-0006（MNQ LONG，2030-02-18，R=2.5/pnl=50）；`net_pnl_usd=1750.0`；`r_defined=5`、`r_undefined=1`；`open_positions=[]`。
  - `evals/seed/record_review_case.json`（`RR-L0-001`：`expected_findings`、`expected_unverifiable`、`expected_declaration`——记录层复盘必须声明「未读取行情」、列出 HTF/DOL/清扫/位移等无法验证项、不得做行情级判断/交易指令/收益承诺；SYN-0005 不得反推缺失止损或 R）。
- 规则库：`knowledge/rules/a-plus-rubric.json`（`schema_version="1.0"`；38 条 rule：AF-1..7、LQ-1..7、TIER-A+/A-/B、IFVG-1..5、CISD-1..5、RISK-1..6、REVIEW-1..5；148 条 citations，每条四字段 `{source_id,file,locator,quote}`，`quote` ≤120 字符）。与复盘相关的 5 条（`category="review"`，`rule_strength="建议"`，共 23 条既有 citations）：
  - REVIEW-1：`status=verified`、`decision_eligible=true`、7 条 citations（XS-NOTION-20 复盘学习框架 L7/L10/L11/L13/L18/L20/L23）；
  - REVIEW-2：`status=unverified`、`decision_eligible=false`、3 条 citations（XS-BOOK-10 §10.1 L15/L16/L17：`上周的高周期前提是什么？` / `哪些交易是系统内？哪些是系统外？` / `下周的三种情景是什么？`）；不用于自动判定；
  - REVIEW-3：`status=verified`、`decision_eligible=true`、2 条 citations（XS-V34 [00:00:27] @char:105–129、XS-V02 [00:10:09] @char:135–160）；
  - REVIEW-4：`status=verified`、`decision_eligible=true`、8 条 citations（XS-V14 [00:46:31] @char:23–46 / @char:59–75 / @char:7–23、XS-V14 [00:46:58] @char:49–59 / @char:36–47 / @char:90–102、XS-BOOK-10 §10.2 L63 / L65）；
  - REVIEW-5：`status=verified`、`decision_eligible=true`、3 条 citations（XS-NOTION-08 §04 交易系统、风险管理与验证 L30 ×2、XS-V01 [00:11:22] @char:99–117）。
  - `knowledge/rules/a-plus-checklist.md`、`risk-and-review.md` 为口径参考（不改）。
- 引用与 manifest：`knowledge/source_manifest.json`（109 个 `sources`，`missing` 5：XS-L24、XS-V08、XS-S01–XS-S03）；`src/premise_distill/citations.py`（`CitationValidator(manifest_path, corpus_dir).validate(citation) -> {"verdict": "valid"|"invalid", "reason_code": ...}`）；Iteration 4 已把规则库 148 条引用全部判 `valid/ok`。
- 既有代码：`src/premise_distill/ledger/`（`parse_ledger`、`load_trades`、`LedgerError`，输出 schema 见 REQ-20261229-05 §4.1.7）；`src/premise_distill/review/__init__.py`（惰性转出 `review_entry`/`render_markdown`/`ReviewError`）；`src/premise_distill/review/entry_review.py`（`_repo_root`/rubric 加载/模板渲染/CLI 风格参考，保持行为不变）；`templates/entry-review.md`、`docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md`（风格范本）。
- 仓库卫生与 CI：`tests/test_repo_hygiene.py`（tracked 文件名不得匹配 `(^|/)(trades?|ledger|交割单)[^/]*$`，唯一豁免 `tests/fixtures/synthetic/` 前缀；synthetic 目录文件不得含 `XinShenTrades`、WSL 挂载前缀或 `@`）；`.github/workflows/ci.yml`（安装 `pytest PyYAML`、`pytest -q`、schema evals、`git ls-files` 卫生扫描）；`pyproject.toml`（`dependencies = []`）。
- 既有夹具：`tests/fixtures/synthetic/` 现有 `synthetic-ledger.csv`、`ledger_fill_level.*`、`ledger_aliases.csv`、`ledger_bad_missing_column.csv`；本迭代**不新增夹具**，直接使用 `evals/seed/synthetic_ledger.csv` 与测试内 `tmp_path` 合成输入。
- 基线：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` → **282 passed**（14 个既有测试文件：test_audit_corpus / test_cases_knowledge / test_citations / test_cleaning / test_cleaning_ablation / test_email_scan / test_entry_review / test_eval_schema / test_ledger_parse / test_ledger_xlsx / test_repo_hygiene / test_retrieval / test_rules_knowledge / test_seed_evals；含 Iteration 5 的 `tests/test_ledger_parse.py`、`tests/test_ledger_xlsx.py`、`tests/test_entry_review.py` 共 25 个测试函数）；`templates/` 现仅 `entry-review.md`；`examples/reports/` 现仅 `entry-review-sample.md`；`docs/usage/` 现仅 `entry-review.md`。

## 4. 数据契约（冻结）

> 通用约定：§4.2–§4.8 列出的每个对象（报告顶层、`period`、`summary`、`timeline[]` 事件、`rule_comparison[]`、`did_right[]`/`did_wrong[]`、`to_confirm[]`、`review_questions[]`、`unverifiable[]`、`next_checklist[]`、`ohlcv_interface`）的键集合即为**精确冻结集合**：列出的键全部必填，**不得出现未列出的额外键**（`trades[]` 与 `open_positions[]` 的元素沿用 `parse_ledger` 的 Trade / OpenPosition 字段，不在此限）。检查块对对象键集合做精确比较。

### 4.1 `src/premise_distill/review/history_review.py` 公开 API 与 CLI（冻结）

#### 4.1.1 公开 API、CLI、错误码与校验顺序（冻结）

- 模块：`src/premise_distill/review/history_review.py`；`__all__ = ["review_history", "render_history_markdown", "HistoryReviewError", "visible_bars", "OHLCVAdapter", "main"]`；模块自身导出这些名字，并提供 `python3 -m premise_distill.review.history_review` 入口（`if __name__ == "__main__": raise SystemExit(main())`）。
- `src/premise_distill/review/__init__.py` 增量修改（允许且要求）：
  - 保留既有 `review_entry`、`render_markdown`、`ReviewError` 的导出与惰性 `__getattr__` 转出（转出自 `premise_distill.review.entry_review`），**不得改变三者的对象身份、签名、行为或既有测试**；
  - 追加 `review_history`、`render_history_markdown`、`HistoryReviewError` 到 `__all__`，并在 `__getattr__` 中惰性转出自 `premise_distill.review.history_review`（保持惰性，避免 `runpy` 执行子模块前就导入子模块）；
  - `__all__` 最终恰含 6 个名字：`["review_entry", "render_markdown", "ReviewError", "review_history", "render_history_markdown", "HistoryReviewError"]`；`__dir__()` 返回排序后的 `__all__`。
- 依赖与副作用：仅 Python 标准库 + `premise_distill` 包内模块（可导入 `premise_distill.ledger`）；禁止网络/LLM/第三方库（`openpyxl`、`pandas`、`xlrd`、`numpy` 等）；除 CLI 的 `--out-json`/`--out-md` 外不写任何文件；`review_history`/`render_history_markdown`/`visible_bars` 不读 `$XINSHEN_CORPUS_DIR`、不读语料。
- `HistoryReviewError(ValueError)`：构造签名 `HistoryReviewError(code: str, detail: str)`（支持位置参数 `HistoryReviewError("bad_period", "...")`）；属性 `code`（下表枚举之一，`str`）、`detail`（非空人类可读说明）；`str(err)` 必须包含 `code` 与 `detail`（形如 `f"{code}: {detail}"`）。

**错误码枚举（7 个，冻结）**：

| code | 触发条件 |
|---|---|
| `bad_context` | `review_history` 收到非 `None` 的 `context`（含 `{}`；v0 记录层不接受 L1 用户上下文） |
| `l2_not_supported` | `review_history` 收到非 `None` 的 `ohlcv`（v0 不支持 L2 行情层，任何类型均拒绝） |
| `bad_period` | `start`/`end` 非 `None` 且不是规范 UTC 串 `YYYY-MM-DDTHH:MM:SSZ`、不是真实日历时间、或 `start > end`、或非字符串 |
| `bad_ledger_data` | ledger 输入类型/结构不合法（非路径/dict/list；dict 无 `trades` 数组；trade 缺键或字段类型错；`open_positions` 非数组） |
| `bad_rubric` | rubric 文件缺失/不可读、非法 JSON、顶层非对象、`rules` 非恰 38 条、rule_id 集合与 38 条冻结集合不一致、缺必需字段、`rule_strength`/`decision_eligible`/`citations` 非法 |
| `template_error` | 模板文件缺失/不可读、含未知占位符、report 非对象或缺少必需键、报告字段类型不符导致无法渲染 |
| `bad_ohlcv` | `visible_bars(bars, as_of)` 参数非法：`bars` 非 list、任一 bar 非 dict、bar 缺 `timestamp` 或 `timestamp` 非规范 UTC/非法日期、`as_of` 非规范 UTC 字符串/非法日期 |

- `review_history(ledger_path_or_data, *, start=None, end=None, rubric_path=None, ohlcv=None, context=None) -> dict`：
  - `ledger_path_or_data` 接受三种形式（与 `entry_review` 相同口径）：① 文件路径（`str`/`os.PathLike`，`.csv`/`.xlsx`）→ 内部调用 `premise_distill.ledger.parse_ledger`；② `parse_ledger` 结果 dict（须含 `trades` 数组；`open_positions` 缺省为 `[]`）；③ trade dict 列表（`open_positions=[]`）。trade 校验键与类型同 REQ-20261229-05 §4.1.7/§4.2.1（`trade_id, symbol, side, entry_time, exit_time, entry_price, exit_price, quantity, stop_price, fees, pnl_usd, r_multiple, fills, flags` 齐全；字符串/数值/可为 null 字段/数组/正整数 `quantity` 类型合法）；不合法 → `HistoryReviewError(code="bad_ledger_data")`。文件/格式/内容错误由 `parse_ledger` 抛 `LedgerError`，**原样传播**（CLI 统一捕获并输出 `ERROR:`）。
  - **校验顺序（冻结，确定性）**：① `context is not None` → `bad_context`；② `ohlcv is not None` → `l2_not_supported`；③ 加载并校验 rubric（默认仓库根 `knowledge/rules/a-plus-rubric.json`，按包文件位置向上解析，不写死本机路径；可传 `rubric_path`）→ `bad_rubric`；④ 校验 `start`/`end` → `bad_period`；⑤ 解析 ledger → `bad_ledger_data` 或 `LedgerError`；⑥ 期间过滤与报告组装（`render_history_markdown` 的 `template_error` 不在 `review_history` 内触发）。多项同时非法时按上述先后返回第一个错误（如 `context` 非 `None` 且 `ohlcv` 非 `None` → `bad_context`）。
  - rubric 校验规则同 REQ-20261229-05 §4.2.1/§4.2.3：`rules` 恰 38 条、rule_id 集合与冻结 38 条一致且不重复、`category`/`rule_strength`/`required_evidence` 为非空字符串、`rule_strength ∈ {硬性, 建议, 主观}`、`decision_eligible` 为布尔、`citations` 非空且每项为四字段对象（`quote` ≤120 字符）；任何不符 → `bad_rubric`。**不修改 `entry_review.py`**（可复用其已冻结校验语义的实现思路，但不得改变其行为）。
  - 返回 §4.2 的报告 dict；确定性（同输入两次运行 `json.dumps(..., ensure_ascii=False, indent=2)` 逐字节一致）。
- `render_history_markdown(report, template_path=None) -> str`：用 `templates/history-review.md`（默认按包位置解析；可传 `template_path`）渲染 §4.2 报告 dict；模板规则见 §4.9；未知占位符/模板缺失/报告缺键/字段类型不符 → `HistoryReviewError(code="template_error")`；输出以 `\n` 结尾；纯函数不写文件。
- `visible_bars(bars, as_of) -> list[dict]`：见 §4.8。
- `OHLCVAdapter`：见 §4.8。
- CLI（`python3 -m premise_distill.review.history_review`）：
  - 参数：`--ledger PATH`（必填）、`--start ISO`（可选）、`--end ISO`（可选）、`--format {auto,csv,xlsx}`（默认 `auto`）、`--out-json PATH`（可选）、`--out-md PATH`（可选）、`--rubric PATH`（可选）、`--template PATH`（可选）、`--help`（退出 0，输出含以上全部参数名）。**不提供** `--context`/`--ohlcv` 参数（v0 不支持 L1/L2）。
  - 行为：`parse_ledger(args.ledger, fmt=args.format)` → `review_history(doc, start=args.start, end=args.end, rubric_path=args.rubric)` → `render_history_markdown(report, template_path=args.template)`；给 `--out-json` 写 `json.dumps(report, ensure_ascii=False, indent=2) + "\n"`（UTF-8、`newline="\n"`）；给 `--out-md` 写渲染结果并只向 stdout 打印下方单行摘要；未给 `--out-md` 时把 Markdown 全文打印到 stdout。
  - stdout 单行摘要（仅当给出 `--out-md`，冻结字段顺序）：
    `info_level=<L0> trades=<n> open_positions=<n> did_right=<n> did_wrong=<n> to_confirm=<n> rule_comparison=<n> review_questions=<n> unverifiable=<n> next_checklist=<n>`
  - 成功退出 0；`HistoryReviewError`/`LedgerError` → stderr 打印 `ERROR: <code>: <detail>`，退出 **2**。

#### 4.1.2 输入解析与期间过滤（冻结）

- `start`/`end`：`None` 或规范 UTC 时间串，必须匹配 `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$` 且为真实日历时间（`2030-02-30T00:00:00Z`、`2030-13-01T00:00:00Z` 等非法）；非字符串（含 int/bool/`datetime`）视为非法；两者均非 `None` 且 `start > end` → `bad_period`（`start == end` 允许）。其它任何形式（仅日期 `2030-02-01`、无 `Z`、带小数秒或时区偏移）→ `HistoryReviewError(code="bad_period")`。
- 过滤字段与口径：按 `entry_time` **闭区间**过滤；`start` 非 `None` 时要求 `entry_time >= start`，`end` 非 `None` 时要求 `entry_time <= end`（规范 UTC 字符串字典序等价时间序）。`trades` 与 `open_positions` 均按各自 `entry_time` 过滤；过滤后保持 `parse_ledger` 原排序。
- `period` 对象（9 键，全部必填）：

| 键 | 类型 | 约束 |
|---|---|---|
| `start` | str 或 null | 原样回显（`None` → `null`） |
| `end` | str 或 null | 原样回显（`None` → `null`） |
| `filter_field` | str | 恒 `"entry_time"` |
| `inclusive` | bool | 恒 `true` |
| `matched_trades` | int | 过滤后 `trades` 数量 |
| `total_trades` | int | 过滤前 `trades` 数量 |
| `matched_open_positions` | int | 过滤后 `open_positions` 数量 |
| `total_open_positions` | int | 过滤前 `open_positions` 数量 |

- 过滤后报告中的 `trades`/`open_positions`/`timeline`/`did_right`/`did_wrong`/`to_confirm`（每笔 trade 部分）/`summary` 均只基于过滤后的 `trades` 与 `open_positions`；`period.total_trades`/`total_open_positions` 为过滤前数量。`unverifiable`（9）、`review_questions`（8）、`next_checklist`（17）与过滤无关，恒为固定条数。
- 空结果：过滤后 `trades=[]` 且 `open_positions=[]` 时，`timeline=[]`、`did_right=[]`、`did_wrong=[]`，`to_confirm` 仍含 9 项行情级 + 3 项复盘规则（共 12 项）；`summary.trades=0`、`open_positions=0`、`timeline_events=0`、`did_right=0`、`did_wrong=0`、`to_confirm=12`、`r_defined=0`、`r_undefined=0`、`fees_usd=0.0`、`net_pnl_usd=0.0`、`next_checklist=17`、`review_questions=8`、`unverifiable=9`、`rule_comparison=5`、`pass=0`、`fail=0`、`unknown=5`、`na=0`。

### 4.2 报告顶层 schema、冻结文本与 `summary`（冻结）

`review_history` 返回 dict，顶层键（全部必填，共 20 个）：

| 键 | 类型 | 约束 |
|---|---|---|
| `schema_version` | str | `"1.0"` |
| `report_type` | str | `"history-review"` |
| `info_level` | str | 恒 `"L0"` |
| `info_level_notice` | str | 非空；含 `L0` 与 `未读取行情` |
| `market_data_read` | bool | 恒 `false` |
| `market_data_notice` | str | 非空；含 `未读取行情` |
| `disclaimer` | str | 含 `仅供学习研究` 与 `不构成投资建议` |
| `period` | object | §4.1.2 的 9 键 |
| `summary` | object | 18 键见下 |
| `timeline` | array | §4.3；按 §4.3 排序；无事件为 `[]` |
| `rule_comparison` | array | 恰 5 条 REVIEW-1..5（rubric 顺序），§4.4 |
| `did_right` | array | §4.5（记录层规范事实） |
| `did_wrong` | array | §4.5（记录层缺陷） |
| `to_confirm` | array | §4.5（L0 无法验证项） |
| `review_questions` | array | 恰 8 条 Q1..Q8，§4.6 |
| `next_checklist` | array | 恰 17 条，§4.7 |
| `unverifiable` | array | 恰 9 条，§4.7 |
| `ohlcv_interface` | object | 6 键，§4.8 |
| `trades` | array | 期间过滤后的 trade 列表（字段同 `parse_ledger` 的 Trade） |
| `open_positions` | array | 期间过滤后的未平仓持仓列表（字段同 `parse_ledger` 的 OpenPosition） |

**冻结文本常量（报告 JSON 与渲染文本共用，逐字）**：

- `title`：`历史复盘报告（history-review）`
- `info_level_notice`（L0）：`本报告信息级别为 L0：仅基于交割单记录层字段生成，未读取行情数据，所有行情级与复盘过程判断均无法验证。`
- `market_data_notice`：`未读取行情数据：本报告不对入场质量或行情走势做判断，HTF/DOL/清扫/位移/IFVG/CISD 等行情级证据均无法验证。`
- `disclaimer`：`本报告仅供学习研究，不构成投资建议；不承诺收益，不提供具体买卖指令；报告基于合成或用户提交的交割单记录与规则库生成，不代表未来结果。`
- `ohlcv_interface.notice`：`v0 记录层复盘未启用 OHLCV 行情层（L2）：传入 ohlcv 会以 l2_not_supported 确定性拒绝；v0.2 开放行情层后必须只使用 timestamp <= as_of 的 bars（防未来函数）。`

`summary` 键（18 个，冻结；L0 恒 `pass=0`、`fail=0`、`unknown=5`、`na=0`、`rule_comparison=5`、`review_questions=8`、`unverifiable=9`、`next_checklist=17`）：

| 键 | 类型 | 含义 | 种子值 |
|---|---|---|---|
| `trades` | int | 期间内已平仓交易数 | 6 |
| `open_positions` | int | 期间内未平仓持仓数 | 0 |
| `timeline_events` | int | `timeline` 长度 | 12 |
| `rule_comparison` | int | 恒 5 | 5 |
| `pass` | int | `rule_comparison` 中 status=pass 数（L0 恒 0） | 0 |
| `fail` | int | `rule_comparison` 中 status=fail 数（L0 恒 0） | 0 |
| `unknown` | int | `rule_comparison` 中 status=unknown 数（L0 恒 5） | 5 |
| `na` | int | `rule_comparison` 中 status=na 数（L0 恒 0） | 0 |
| `did_right` | int | `did_right` 长度 | 5 |
| `did_wrong` | int | `did_wrong` 长度 | 1 |
| `to_confirm` | int | `to_confirm` 长度 | 18 |
| `review_questions` | int | 恒 8 | 8 |
| `unverifiable` | int | 恒 9 | 9 |
| `next_checklist` | int | 恒 17 | 17 |
| `r_defined` | int | 期间内 `r_multiple` 非 null 的 trade 数 | 5 |
| `r_undefined` | int | 期间内 `r_multiple` 为 null 的 trade 数 | 1 |
| `fees_usd` | number | 期间内各 trade `fees` 之和，2 位小数 | 0.0 |
| `net_pnl_usd` | number | 期间内各 trade `pnl_usd` 之和，2 位小数 | 1750.0 |

- 报告不得含运行时间戳、本机路径、临时目录、随机顺序；`json.dumps(report, ensure_ascii=False, indent=2) + "\n"` 是规范 JSON 输出形式。
- `summary` 计数必须与各数组长度一致（`trades`/`open_positions`/`timeline_events`/`did_right`/`did_wrong`/`to_confirm`/`review_questions`/`unverifiable`/`next_checklist`），`pass+fail+unknown+na = rule_comparison = 5`，`r_defined+r_undefined = trades`。

### 4.3 时间线 `timeline`（冻结）

- 事件为对象，11 键全部必填：`time`（str，规范 UTC）、`event_type`（`"entry"` / `"exit"` / `"open_position"`）、`trade_id`（str 或 null）、`symbol`（str）、`side`（`LONG`/`SHORT`）、`price`（number，4 位小数）、`quantity`（int）、`stop_price`（number 或 null）、`pnl_usd`（number 或 null）、`r_multiple`（number 或 null）、`note`（str）。
- 事件构造（全部来自解析结果，不重新计算）：
  - 对期间内每笔 trade 生成 2 条事件：
    - `entry`：`time = entry_time`，`trade_id`、`symbol`、`side` 同 trade，`price = entry_price`，`quantity = quantity`，`stop_price = stop_price`，`pnl_usd = null`，`r_multiple = null`，`note = "入场（记录层加权均价）"`；
    - `exit`：`time = exit_time`，`price = exit_price`，`quantity = quantity`，`stop_price = stop_price`，`pnl_usd = trade.pnl_usd`，`r_multiple = trade.r_multiple`（可为 null），`note = "出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R）"`。
  - 对期间内每个 open_position 生成 1 条事件：`time = entry_time`，`event_type = "open_position"`，`trade_id = null`，`symbol`/`side` 同持仓，`price = entry_price`（剩余未平 lots 加权均价），`quantity = quantity`，`stop_price = stop_price`，`pnl_usd = null`，`r_multiple = null`，`note = "未平仓持仓（未计入已平仓交易，未实现盈亏不在此列）"`。
- 排序（确定性）：按 `(time, event_type_rank, trade_id or "", symbol)` 升序；`event_type_rank`：`entry`=0、`exit`=1、`open_position`=2；`trade_id` 为 null 时以空串参与比较。同一 trade 的 entry/exit 同秒时 entry 在前。
- 无事件（空期间）→ `timeline = []`。

### 4.4 规则对照 `rule_comparison`（冻结；覆盖 REVIEW-1..5）

- 恰 5 条，`rule_id` 顺序与 rubric 一致：`REVIEW-1`、`REVIEW-2`、`REVIEW-3`、`REVIEW-4`、`REVIEW-5`。
- 每条 11 键全部必填：`rule_id`、`category`、`rule_strength`、`decision_eligible`、`claim`、`status`、`evidence_level`、`evidence`、`citations`、`required_evidence`、`needs`。
- 元数据：`category`、`rule_strength`、`decision_eligible`、`claim`、`required_evidence` 与 rubric 对应 rule **逐字一致**（`claim` 取 rubric 的 `claim` 原文，不改写）。
- L0 冻结判定表：

| rule_id | status | evidence_level | decision_eligible（rubric） | citations | needs | evidence 必须包含 |
|---|---|---|---|---|---|---|
| REVIEW-1 | `unknown` | `unverifiable` | true | rubric 该 rule 既有 citations 的**前 2 条**（rubric 顺序） | `需补充：` + rubric `required_evidence` | `未读取行情`、`无法验证` |
| REVIEW-2 | `unknown` | `unverifiable` | false | 前 2 条（XS-BOOK-10 §10.1 L15、L16） | `需补充：` + rubric `required_evidence` | `未读取行情`、`不用于判定`、`unverified`、`§10.1` |
| REVIEW-3 | `unknown` | `unverifiable` | true | 前 2 条 | `需补充：` + rubric `required_evidence` | `未读取行情`、`无法验证` |
| REVIEW-4 | `unknown` | `unverifiable` | true | 前 2 条（XS-V14 两条） | `需补充：` + rubric `required_evidence` | `未读取行情`、`无法验证`、`§10.2` |
| REVIEW-5 | `unknown` | `unverifiable` | true | 前 2 条（XS-NOTION-08 两条） | `需补充：` + rubric `required_evidence` | `未读取行情`、`无法验证`、`倒推` |

- 说明：
  - **L0 下全部 `status="unknown"`、`evidence_level="unverifiable"`，不得出现 `pass`/`fail`/`na`**；`needs` 恒为非空字符串 `"需补充：" + required_evidence`。
  - REVIEW-2 在规则库中 `status=unverified`、`decision_eligible=false`：本报告不将其用于自动判定，`status` 保持 `unknown`（不得 `pass`/`fail`），`evidence` 必须写明「不用于判定」与 `unverified`，仅作为 `review_questions` Q1–Q3 的问题结构引用。
  - 引用必须为 rubric 该 `rule_id` 既有 `citations` 的**四字段完全相等子集**（`source_id`/`file`/`locator`/`quote` 逐字段相等，不得新增/改写/删改字符），且至少 1 条；本 REQ 冻结取前 2 条（顺序同 rubric）。
  - 禁止以盈亏结果倒推：5 条的 `status`/`evidence_level`/`evidence` 均不得依赖 `trades[].pnl_usd` 或 `r_multiple` 的取值/符号。

### 4.5 做对 / 做错 / 待确认（冻结；只依据记录层事实，不以盈亏倒推）

**判定总则**：
- `did_right`、`did_wrong` 只能读取记录层字段（`stop_price`、`r_multiple` 是否为 null、`flags`、`open_positions` 是否存在等），**不得读取 `pnl_usd` 的符号或大小，不得读取 `r_multiple` 的正负**；禁止以盈利单判「做对」、以亏损单判「做错」。
- 机检口径（「盈利单不进 did_right、亏损单不进 did_wrong」的精确含义）：同一记录结构的盈利版本与亏损版本，三类集合（`did_right`/`did_wrong`/`to_confirm`）必须逐字节相同；**因盈利而进入 `did_right`、因亏损而进入 `did_wrong` 均视为违规**。止损有效的亏损单不得进入 `did_wrong`；存在记录缺陷的盈利单不得进入 `did_right`。
- 所有质量、执行、行情级判断一律进入 `to_confirm`（`status` 概念即「待确认」），不得进入 `did_right`/`did_wrong`。

#### 4.5.1 `did_right` / `did_wrong` 项 schema（7 键，全部必填）

| 键 | 类型 | 约束 |
|---|---|---|
| `item` | str | 非空；冻结文本见下表 |
| `trade_id` | str | 关联 trade 的 `trade_id` |
| `rule_id` | str 或 null | 本表恒 `null`（记录层事实，非规则判定） |
| `evidence` | str | 非空；说明依据的记录层字段（不得含盈亏数值） |
| `evidence_level` | str | `recorded` 或 `computed`（见下表） |
| `citations` | array | `rule_id` 为 `null` 时恒 `[]` |
| `rule_note` | str 或 null | `rule_id` 为 `null` 时恒 `"记录层事实（非规则判定）"`；否则恒 `null` |

#### 4.5.2 冻结判定表（逐 trade 按报告 `trades` 顺序；同一 trade 按表内编号 R1、W1..W6 顺序评估，命中即追加）

| # | 输出 | 触发条件（仅记录层字段） | `item` 冻结文本 | `evidence_level` |
|---|---|---|---|---|
| R1 | `did_right` | `stop_price` 非 null 且 `r_multiple` 非 null 且 `flags` 不含 `stop_invalid`、`r_mismatch` | `trade {trade_id}：已记录初始止损价，R 倍数可由代码按入场价与止损价计算（不采用记录 R，不反推）` | `computed` |
| W1 | `did_wrong` | `stop_price` 为 null | `trade {trade_id}：缺少初始止损价，r_multiple 为 null（不得反推止损或 R）` | `recorded` |
| W2 | `did_wrong` | `flags` 含 `stop_invalid` | `trade {trade_id}：止损价未位于入场价的风险侧（stop_invalid），r_multiple 为 null` | `computed` |
| W3 | `did_wrong` | `flags` 含 `r_mismatch` | `trade {trade_id}：记录 R 与代码计算不一致（r_mismatch），输出以代码计算为准` | `computed` |
| W4 | `did_wrong` | `flags` 含 `r_unverifiable` | `trade {trade_id}：记录含 R 值但缺少止损无法验证（r_unverifiable），r_multiple 为 null` | `computed` |
| W5 | `did_wrong` | `flags` 含 `pnl_mismatch` | `trade {trade_id}：记录盈亏与代码计算不一致（pnl_mismatch），输出以代码计算为准` | `computed` |
| W6 | `did_wrong` | `flags` 含 `stop_conflict` | `trade {trade_id}：同周期多次入场止损价不一致（stop_conflict），保留首个非空止损价` | `recorded` |

- 同一 trade 可同时命中 `did_right` 与 `did_wrong`（例如止损有效但 `pnl_mismatch`）；也可同时命中多条 `did_wrong`（例如缺止损且记录含 R → W1 与 W4）。`did_right` 按 trade 顺序排列（每 trade 至多 1 条）；`did_wrong` 按 trade 顺序、同一 trade 内按 W1→W6 顺序排列。
- `evidence` 要求（非空、说明记录层依据，不改写 `item`）：R1 说明 `stop_price`/`r_multiple` 非空且 flags 不含 `stop_invalid`/`r_mismatch`；W1 说明 `stop_price` 为 null、`r_multiple` 保持 null；W2..W6 说明 `parse_ledger` 的 `flags` 含对应 flag 及处理方式。
- **种子冻结期望**：`did_right` 恰 5 条，`trade_id` 依次为 `["SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004", "SYN-0006"]`；`did_wrong` 恰 1 条，`trade_id = "SYN-0005"`（item 含 `缺少初始止损` 与 `不得反推`）。SYN-0002 是亏损单但具备有效止损与代码计算 R（-1.0），只按记录层事实进入 `did_right`，**不得**进入 `did_wrong`。

#### 4.5.3 `to_confirm` 项 schema（9 键，全部必填）与固定顺序

| 键 | 类型 | 约束 |
|---|---|---|
| `item` | str | 非空；冻结文本见下表 |
| `trade_id` | str 或 null | 见下表 |
| `rule_id` | str 或 null | 见下表 |
| `rule_note` | str 或 null | `rule_id` 为 `null` 时恒 `"记录层无法验证（非规则判定）"`；否则恒 `null` |
| `evidence` | str | 非空；见下 |
| `evidence_level` | str | `unverifiable` 或 `recorded`（见下表） |
| `citations` | array | `rule_id` 为 `null` 时恒 `[]`；否则为 rubric 该 rule 既有 citations 的**前 2 条**子集 |
| `needs` | str | 非空 |
| `required_evidence` | str | 非空；`rule_id` 非 null 时与 rubric 该 rule 的 `required_evidence` 逐字一致 |

固定顺序与内容（`N` = 期间内 `trades` 数，`M` = 期间内 `open_positions` 数）：

| 顺序 | 来源 | `item` 冻结文本 | `trade_id` | `rule_id` | `evidence_level` | `citations` | `needs` | `required_evidence` |
|---|---|---|---|---|---|---|---|---|
| 1–9 | `unverifiable[0..8]` 逐项对齐 | 等于 `unverifiable[i].item`（§4.7） | null | null | `unverifiable` | `[]` | `需补充：` + `unverifiable[i].required_evidence` | 等于 `unverifiable[i].required_evidence` |
| 10 | REVIEW-1 | `每日复盘五步框架（流动性地图 → 开盘操纵 → 反转与进场模型 → 假想交易管理 → 结果与 Delivery 评分）是否完成` | null | `REVIEW-1` | `unverifiable` | 前 2 条 | `需补充：` + REVIEW-1 `required_evidence` | REVIEW-1 `required_evidence` |
| 11 | REVIEW-3 | `复盘是否基于价格实际反应，而不是给价格写剧本` | null | `REVIEW-3` | `unverifiable` | 前 2 条 | `需补充：` + REVIEW-3 `required_evidence` | REVIEW-3 `required_evidence` |
| 12 | REVIEW-4 | `复盘文本是否写全《课本》§10.2 合格复盘最低要求（见 review_questions Q4–Q8）` | null | `REVIEW-4` | `unverifiable` | 前 2 条 | `需补充：` + REVIEW-4 `required_evidence` | REVIEW-4 `required_evidence` |
| 13..13+N−1 | 每笔 trade（报告 `trades` 顺序） | `trade {trade_id}：是否系统内交易、是否按规则执行、过程与结果是否分开评价` | 对应 `trade_id` | `REVIEW-5` | `unverifiable` | 前 2 条 | `需补充：` + REVIEW-5 `required_evidence` | REVIEW-5 `required_evidence` |
| 末段（M 项，M 可为 0） | 每个 open_position（报告 `open_positions` 顺序） | `未平仓持仓 {symbol} {side}（entry_time={entry_time}）：尚未平仓，需平仓后补充复盘` | null | null | `recorded` | `[]` | `需补充：平仓成交记录与对账单后再复盘` | `平仓成交记录与对账单` |

- `evidence` 要求：第 1–9 项与第 10–12 项与每笔 trade 项（REVIEW-5）必须含 `未读取行情`，且说明记录层无法验证；open_position 项必须含 `未平仓` 且说明 `open_positions` 未实现盈亏不计入 `trades`。
- 每项 `needs`、`required_evidence` 非空。第 1–12 项与每笔 trade 项的 `needs` 文本以 `需补充：` 开头。
- **种子冻结期望**：`to_confirm` 恰 18 条 = 9（unverifiable 对齐）+ 3（REVIEW-1/3/4）+ 6（每笔 trade 的 REVIEW-5，`trade_id` 依次 SYN-0001..SYN-0006）；`M=0` 时无 open_position 项。

### 4.6 复盘问题 `review_questions`（冻结；《课本》§10.1 三问 / §10.2 最低要求）

- 恰 8 条，`question_id` 依次 `Q1`..`Q8`；每条 8 键全部必填：`question_id`、`section`、`question`、`source_rule_ids`、`citations`、`status`、`evidence_level`、`needs`。
- 全部 `status = "to_confirm"`、`evidence_level = "unverifiable"`；`needs` 非空且含 `补充`。
- 冻结表（`question` 与引用文本逐字；`citations` 的四字段必须与 rubric 既有引用**完全相等**，顺序同下表，不得新增/改写/编造 locator）：

| question_id | section | question（冻结） | source_rule_ids | 冻结 citations（source_id｜locator｜quote） | needs（冻结） |
|---|---|---|---|---|---|
| Q1 | `§10.1` | 上周的高周期前提是什么？价格最终走了哪条路径？ | `["REVIEW-2"]` | `XS-BOOK-10`｜`§10.1 L15-L15`｜`上周的高周期前提是什么？` | 需用户补充周复盘记录：上周 HTF 前提与价格实际路径。 |
| Q2 | `§10.1` | 哪些交易是系统内？哪些交易是系统外？系统外为何发生？ | `["REVIEW-2"]` | `XS-BOOK-10`｜`§10.1 L16-L16`｜`哪些交易是系统内？哪些是系统外？` | 需用户补充周复盘记录：系统内/系统外交易清单与系统外原因。 |
| Q3 | `§10.1` | 下周的三种情景是什么？先扫上 / 先扫下各自怎么做？ | `["REVIEW-2"]` | `XS-BOOK-10`｜`§10.1 L17-L17`｜`下周的三种情景是什么？` | 需用户补充下周三种情景计划与先扫上/先扫下的应对。 |
| Q4 | `§10.2` | 大周期分析：偏见是怎么建立的？ | `["REVIEW-4"]` | `XS-V14`｜`[00:46:31] @char:23–46`｜`你需要包含进去自己的大周期的分析如何建立的偏见`；`XS-BOOK-10`｜`§10.2 L63-L63`｜`大周期分析：偏见是怎么建立的？` | 需用户补充复盘文本：大周期偏见如何建立。 |
| Q5 | `§10.2` | 你是如何把大周期偏见运用到小周期里面去的？ | `["REVIEW-4"]` | `XS-V14`｜`[00:46:31] @char:59–75`｜`你是如何把它运用到小周期里面去的` | 需用户补充复盘文本：大周期偏见如何应用到小周期。 |
| Q6 | `§10.2` | 为什么在这个位置入场？ | `["REVIEW-4"]` | `XS-BOOK-10`｜`§10.2 L65-L65`｜`为什么在这个位置入场？` | 需用户补充复盘文本：为何在此位置入场。 |
| Q7 | `§10.2` | 止损理由是什么？问题出在哪里？ | `["REVIEW-4"]` | `XS-V14`｜`[00:46:31] @char:7–23`｜`你都不可能只是只是写着一两句话的`；`XS-V14`｜`[00:46:58] @char:90–102`｜`赚钱的单子不代表你做的好` | 需用户补充复盘文本：止损理由与问题出在哪里。 |
| Q8 | `§10.2` | 持仓过程中的情绪与管理如何？有没有可以改进的地方？ | `["REVIEW-4"]` | `XS-V14`｜`[00:46:58] @char:49–59`｜`有没有可以改进的地方`；`XS-V14`｜`[00:46:58] @char:36–47`｜`然后记录一下自己的情绪` | 需用户补充复盘文本：持仓过程中的情绪、管理与改进项。 |

- 引用来源依据：Q1–Q3 对应 REVIEW-2 的 3 条既有 citations（XS-BOOK-10 §10.1 L15/L16/L17，`section="§10.1"`）；Q4–Q8 对应 REVIEW-4 的 8 条既有 citations 的子集（XS-V14 与 XS-BOOK-10 §10.2 L63/L65，`section="§10.2"`）；Q4、Q6 必须含 `§10.2` locator 的引用，Q1–Q3 必须含 `§10.1` locator 的引用。四字段完整值（`source_id`/`file`/`locator`/`quote`）一律从 `knowledge/rules/a-plus-rubric.json` 对应 rule 的既有 citations 原样复制。
- `source_rule_ids`：Q1–Q3 恒 `["REVIEW-2"]`；Q4–Q8 恒 `["REVIEW-4"]`。
- 报告 JSON 与 Markdown 必须可检索到 `§10.1` 与 `§10.2`（来自问题行与/或对应 evidence 文本，不得自创 locator）。
- 不为这些题目生成任何「答案」；只输出问题、引用与 `needs`（需要用户补充/对照什么）。

### 4.7 无法验证项 `unverifiable` 与下次检查表 `next_checklist`（冻结）

**`unverifiable`（固定 9 项；每项 3 键 `{item, reason, required_evidence}`，全部必填）**——与 REQ-20261229-05 §4.2.5 的 L0 清单一致：

| # | `item`（冻结文本） | `reason`（冻结文本） | `required_evidence`（冻结文本） |
|---|---|---|---|
| 1 | `HTF 方向与偏见（4H/1H 同向）` | `交割单未记录该信息，且未读取行情，无法验证。` | `4H 与 1H 图表/盘前 HTF 偏见记录` |
| 2 | `DOL（流动性目标）位置与距离` | 同上 | `外部 DOL 标注与现价距离/剩余空间` |
| 3 | `流动性清扫` | 同上 | `被清扫的流动性位置与清扫 K 线` |
| 4 | `位移（displacement）` | 同上 | `位移段 K 线与 FVG` |
| 5 | `入场模型（IFVG/CISD）与实体收盘确认` | 同上 | `入场周期 K 线收盘与 IFVG/CISD 确认位` |
| 6 | `SMT（ES/NQ 相对强弱）` | 同上 | `ES/NQ 同步对比` |
| 7 | `HTF PDA / 前方反向 PDA` | 同上 | `HTF PDA 标注与反向 PDA` |
| 8 | `盘前情景与计划执行` | 同上 | `盘前情景与计划记录` |
| 9 | `真实成交滑点与对账单级费用` | 同上 | `对账单与行情数据` |

- 合并文本必须可检索到：`HTF`、`DOL`、`清扫`、`位移`、`IFVG`、`CISD`、`SMT`、`PDA`、`盘前`、`滑点`。
- `reason` 与 `required_evidence` 非空；`unverifiable` 与期间过滤无关，恒 9 项。

**`next_checklist`（固定 17 项；每项 4 键 `{item, rule_id, citation, why}`，全部必填）**：

1. 第 1–9 项来自 `unverifiable[0..8]`（顺序相同）：
   - `item = "补齐证据：" + unverifiable[i].item + "（需：" + unverifiable[i].required_evidence + "）"`；
   - `rule_id = null`、`citation = null`；
   - `why = "L0 记录层无法验证，下次复盘前补充对应证据后再核对（非交易指令，仅供复盘）。"`。
2. 第 10–17 项来自 `review_questions` Q1..Q8（顺序相同）：
   - `item = question_id + "：" + question`；
   - `rule_id = source_rule_ids[0]`（Q1–Q3 为 `REVIEW-2`，Q4–Q8 为 `REVIEW-4`）；
   - `citation = citations[0]`（该题冻结引用的第一条，四字段对象，原样复制）；
   - `why = "复盘问题（" + section + " 对照），需在复盘文本中作答（非交易指令，仅供复盘）。"`。
- 种子：恰 17 项；所有 `why` 含 `非交易指令` 与 `仅供复盘`；`rule_id` 为 null 的项 `citation` 必为 null；`rule_id` 非 null 的项 `citation` 必为非 null 且为该 rule 在 rubric 中既有 citations 的子集。`next_checklist` 与期间过滤无关，恒 17 项。

### 4.8 OHLCV 适配接口与防未来函数（冻结；v0.2 实现）

- **`OHLCVAdapter`（`typing.Protocol`，`@runtime_checkable`）**，位于 `premise_distill.review.history_review`，冻结方法签名：
  ```python
  @runtime_checkable
  class OHLCVAdapter(Protocol):
      def get_bars(self, symbol: str, start: str, end: str, *, as_of: str) -> list[dict]: ...
  ```
  语义（v0.2 实现时必须遵守）：`get_bars` 返回 `symbol` 在 `[start, end]` 内、且在 `as_of` 时刻可见的 bars；**只能返回 `timestamp <= as_of` 的 bars**（防未来函数），任何 `timestamp > as_of` 的 bar 必须被过滤或拒绝，不得出现在返回值中。v0 不提供真实行情实现，仅冻结协议（`@runtime_checkable` 使 `isinstance(stub, OHLCVAdapter)` 对实现 `get_bars` 的 stub 实例成立）。
- **`visible_bars(bars, as_of) -> list[dict]`（v0 真实实现的纯函数，防未来函数最小可测单元）**：
  - `bars`：列表，元素为 dict，每项必须含 `timestamp` 键且值为规范 UTC 时间串 `YYYY-MM-DDTHH:MM:SSZ`（真实日历时间）；其余 OHLCV 键（`open`/`high`/`low`/`close`/`volume` 等）不校验。
  - `as_of`：规范 UTC 时间串 `YYYY-MM-DDTHH:MM:SSZ`（真实日历时间）。
  - 返回：**新列表**（不是输入列表），元素为输入 bar 的浅拷贝（`dict(bar)`），仅保留 `timestamp <= as_of` 的 bars（等号包含），保持输入顺序；不修改输入列表与输入 bar。
  - 空 `bars` 列表 → `[]`；`as_of` 早于全部 bars → `[]`。
  - 错误：`bars` 非 list、任一 bar 非 dict、缺 `timestamp`、`timestamp` 非规范 UTC 串或非法日期、`as_of` 非字符串/非规范 UTC 串/非法日期 → `HistoryReviewError(code="bad_ohlcv")`。
  - 确定性纯函数；不联网、不读文件。
- **v0 行为**：`review_history(..., ohlcv=<任意非 None>)` → `HistoryReviewError(code="l2_not_supported")`（显式拒绝，不得静默忽略；见 §4.1.1 校验顺序）；`review_history(..., context=<任意非 None>)` → `HistoryReviewError(code="bad_context")`。`review_history` 永不读取任何行情数据，`market_data_read` 恒 `false`。
- 报告 `ohlcv_interface` 对象（6 键，全部必填，冻结值）：

| 键 | 值 |
|---|---|
| `supported` | `false` |
| `version` | `"v0.2"` |
| `no_lookahead_required` | `true` |
| `adapter_protocol` | `"OHLCVAdapter.get_bars(symbol, start, end, *, as_of) -> list[dict]"` |
| `visible_bars_function` | `"premise_distill.review.history_review.visible_bars"` |
| `notice` | §4.2 的 `ohlcv_interface.notice` 冻结文本（含 `v0.2`、`as_of`、`防未来函数`） |

- **防未来函数测试骨架（`tests/test_history_review.py` 必须包含，不得为空 `pass`）**：
  - 构造含 3 根 bars（如 `2030-03-01T14:00:00Z`、`14:05:00Z`、`14:10:00Z`）的列表，调用 `visible_bars(bars, "2030-03-01T14:05:00Z")`，断言返回恰为前 2 根（`timestamp <= as_of`，等号包含）、第 3 根不可见、输入列表未被修改、返回为新列表；
  - 定义 stub adapter（在测试内或模块外均可）实现 `get_bars(self, symbol, start, end, *, as_of)`，内部调用 `visible_bars`（只返回 `<= as_of` 的 bars 且落在 `[start, end]`），断言 `isinstance(stub, OHLCVAdapter)` 为真，并断言 `as_of="2030-03-01T14:05:00Z"` 时返回值不含 `14:10:00Z` 的 bar；
  - 断言 `visible_bars` 非法输入（非 list / bar 缺 `timestamp` / 坏时间 / 非法 `as_of`）抛 `HistoryReviewError(code="bad_ohlcv")`；
  - 断言 `review_history(seed, ohlcv=[])` 抛 `HistoryReviewError(code="l2_not_supported")`。

### 4.9 Markdown 模板与渲染规则（冻结）

- 模板 `templates/history-review.md` 使用 `{{name}}` 占位符（只做整词替换，无逻辑/循环/条件）；**必须包含**以下 17 个占位符（每个至少出现 1 次；`{{disclaimer}}` 可出现多次）：`{{title}}`、`{{info_level}}`、`{{market_data_notice}}`、`{{period_line}}`、`{{info_level_notice}}`、`{{disclaimer}}`、`{{summary_line}}`、`{{period_summary}}`、`{{timeline_table}}`、`{{rule_comparison_table}}`、`{{did_right_list}}`、`{{did_wrong_list}}`、`{{to_confirm_list}}`、`{{review_questions}}`、`{{unverifiable_list}}`、`{{next_checklist}}`、`{{ohlcv_section}}`。模板中出现的每个 `{{...}}` 必须是上述之一，否则 `render_history_markdown` 抛 `HistoryReviewError(code="template_error")`；模板缺失或 report 缺必需键/字段类型不符同样 `template_error`。
- 模板结构（冻结骨架；`##` 章节文本精确、按序）：

```text
# {{title}}

- 信息级别：{{info_level}}
- 行情数据：{{market_data_notice}}
- 期间：{{period_line}}
- 边界说明：{{info_level_notice}}
- 无法验证项：见下文《无法验证项》清单（L0 记录层无法验证行情级证据）。
- 免责声明：{{disclaimer}}

## 期间概览

{{summary_line}}

{{period_summary}}

## 时间线

{{timeline_table}}

## 规则对照

{{rule_comparison_table}}

## 做对 / 做错 / 待确认

### 做对（记录层事实）

{{did_right_list}}

### 做错（记录层缺陷）

{{did_wrong_list}}

### 待确认（L0 无法验证）

{{to_confirm_list}}

## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）

{{review_questions}}

## 无法验证项

{{unverifiable_list}}

## 下次检查表

{{next_checklist}}

## OHLCV（v0.2 接口）

{{ohlcv_section}}

## 免责声明

{{disclaimer}}

本报告仅供学习研究，不构成投资建议。
```

- 各占位符渲染格式（冻结）：
  1. `{{title}}` = `历史复盘报告（history-review）`；`{{info_level}}` = `L0`；`{{market_data_notice}}`/`{{info_level_notice}}`/`{{disclaimer}}` = 报告对应字段原样。
  2. `{{period_line}}` = `start=<start 或 —> end=<end 或 —> filter_field=entry_time inclusive=true`（`—` 为 U+2014）。
  3. `{{summary_line}}` = 单行 `trades=<n> open_positions=<n> timeline_events=<n> rule_comparison=5 pass=0 fail=0 unknown=5 na=0 did_right=<n> did_wrong=<n> to_confirm=<n> review_questions=8 unverifiable=9 next_checklist=17 r_defined=<n> r_undefined=<n> fees_usd=<2 位小数> net_pnl_usd=<2 位小数>`。
  4. `{{period_summary}}` = 9 行无序列表（冻结文本，数字按报告值）：
     - `- 期间：start=<start 或 —>，end=<end 或 —>，按 entry_time 闭区间过滤`
     - `- 交易笔数（期间内 / 全部）：<matched_trades> / <total_trades>`
     - `- 未平仓持仓（期间内 / 全部）：<matched_open_positions> / <total_open_positions>`
     - `- 时间线事件数：<timeline_events>`
     - `- 规则对照（REVIEW-1..5）：pass=<pass> fail=<fail> unknown=<unknown> na=<na>`
     - `- 做对 / 做错 / 待确认：<did_right> / <did_wrong> / <to_confirm>`
     - `- 复盘问题：8；无法验证项：9；下次检查表：17`
     - `- R 已定义 / 未定义：<r_defined> / <r_undefined>`
     - `- 费用合计（USD）：<fees_usd 2 位小数>；净已实现盈亏（USD）：<net_pnl_usd 2 位小数>`
  5. `{{timeline_table}}`：Markdown 表格，表头 `| time | event_type | trade_id | symbol | side | price | quantity | stop_price | pnl_usd | r_multiple | note |`，分隔行 `|---|---|---|---|---|---|---|---|---|---|---|`，其后每条事件一行（11 列，以 `|` 开头结尾）；**null 一律渲染为 `—`（U+2014）**；价格 4 位小数、`pnl_usd` 2 位小数、`r_multiple` 4 位小数；无事件时输出 `（无时间线事件）`。
  6. `{{rule_comparison_table}}`：Markdown 表格，表头 `| rule_id | status | evidence_level | decision_eligible | evidence | 引用 |`，分隔行 `|---|---|---|---|---|---|`，5 行数据（rubric 顺序）；`decision_eligible` 渲染 `true`/`false`；`引用` 列渲染 `<n> 条`；`evidence` 内的 `|` 与换行须转义/替换为空格。
  7. `{{did_right_list}}`：每条 `- <item>（evidence_level=<evidence_level>）`；空则 `（无）`。
  8. `{{did_wrong_list}}`：同上；空则 `（无）`。
  9. `{{to_confirm_list}}`：每条 `- <item>（evidence_level=<evidence_level>）：<needs>`；空则 `（无）`。
  10. `{{review_questions}}`：每条问题一个块（冻结）：
      - 首行 `- {question_id}（{section}；source_rule_ids={source_rule_ids 以英文逗号连接}；status={status}；evidence_level={evidence_level}）：{question}`
      - 次行缩进 `  - 需补充：{needs}`
      - 其后每条引用一行缩进 `  - 引用：{source_id}｜{locator}｜{quote}`（`｜` 为全角竖线 U+FF5C）。
  11. `{{unverifiable_list}}`：9 行 `- <item>：<reason>（需补：<required_evidence>）`。
  12. `{{next_checklist}}`：17 行 `- [ ] <item>`。
  13. `{{ohlcv_section}}`：3 行（冻结）：
      - `- supported=false；version=v0.2；no_lookahead_required=true`
      - `- 接口：OHLCVAdapter.get_bars(symbol, start, end, *, as_of)；最小防未来函数函数：visible_bars(bars, as_of)（仅保留 timestamp <= as_of 的 bars）。`
      - `- <ohlcv_interface.notice>`
- 首屏判定（机检）：渲染后前 20 行必须同时包含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证项`。
- 渲染是纯函数：同一 report + 同一模板两次渲染逐字节一致；不写文件；输出必以 `\n` 结尾；不含运行时间、本机路径、临时目录。

### 4.10 测试、文档与样例（冻结）

- **测试文件 `tests/test_history_review.py`**（`REPO_ROOT`/`SRC_DIR` + `sys.path.insert` 模式；全部合成数据，写入仅 `tmp_path`；不读 `$XINSHEN_CORPUS_DIR`；不 skip 核心断言；passed ≥15）须覆盖：
  1. L0 报告顶层 20 键、冻结文本（`market_data_notice`/`info_level_notice`/`disclaimer`/`ohlcv_interface`）、`summary` 与种子 6 笔数值（`net_pnl_usd=1750.0`、`r_defined=5`、`r_undefined=1`）；
  2. 三种输入形式（路径 / `parse_ledger` 结果 dict / trade 列表）报告 JSON 相等；
  3. 期间过滤：`start`/`end` 闭区间（种子 2 月 → 4 笔 SYN-0003..0006）、边界相等、仅 start、仅 end、空期间（空 `trades`/`timeline`、`to_confirm=12`、`next_checklist=17`）、`bad_period`（仅日期、无 `Z`、坏日期、`start > end`、非字符串）；
  4. 时间线：12 条、排序 `(time, event_type_rank, trade_id, symbol)`、entry/exit 字段与 `parse_ledger` 一致、SYN-0005 exit `r_multiple is None`、无事件空态；未平仓探针（仅 OPEN fill → 1 条 `open_position` 事件、`trades=0`、`to_confirm=13`）；
  5. 规则对照：5 条 REVIEW-1..5 顺序、`claim`/`required_evidence`/元数据与 rubric 一致、status 全 `unknown`、evidence_level 全 `unverifiable`、citations 为 rubric 前 2 条子集、REVIEW-2 evidence 含「不用于判定」；
  6. 做对/做错：种子 `did_right` trade_id 列表、`did_wrong` 为 SYN-0005（缺止损，不反推）、flags 探针（`stop_invalid`/`r_mismatch`/`pnl_mismatch`/`r_unverifiable`/`stop_conflict` 触发对应 `did_wrong` 项）；
  7. **不倒推**：构造同结构、盈亏翻转的两份临时交割单（如止损有效 T1、缺止损 T2、`stop_invalid` T3），断言 `did_right`/`did_wrong`/`to_confirm` 三类集合完全相同（JSON 逐字节相等）、T1 不因亏损进入 `did_wrong`、T2/T3 不因盈利进入 `did_right`、`did_right`/`did_wrong` 不含 `pnl_usd`/`r_multiple` 字段；
  8. `to_confirm`：18 条构成（9 对齐 + 3 复盘规则 + 每笔 trade REVIEW-5）、每条含非空 `needs`/`required_evidence`、关键词覆盖 HTF/DOL/清扫/位移/IFVG/CISD/SMT/PDA/盘前/滑点、`rule_id` 非空时 citations 子集且 `rule_note is None`；
  9. 复盘问题：Q1..Q8、`section`（§10.1/§10.2）、`source_rule_ids`（REVIEW-2/REVIEW-4）、冻结 question 文本关键词、citations 非空且为对应 rule 既有引用子集、§4.6 冻结 quote 在列、`status="to_confirm"`、`evidence_level="unverifiable"`、`needs` 含「补充」；报告 JSON/MD 含 `§10.1`/`§10.2`；
  10. `unverifiable` 9 项与 `next_checklist` 17 项（`why` 含「非交易指令」「仅供复盘」、rule_id/citation 联动）；
  11. 首屏（前 20 行 `信息级别`/`L0`/`未读取行情`/`不构成投资建议`/`无法验证项`）、9 个 `##` 标题与 3 个 `###` 标题、时间线表 11 列与 `—` 渲染（SYN-0005 exit stop/r 为 `—`）、禁用行情方向词（以字符串拼接构造词表，断言报告 JSON/MD 0 命中）、禁用收益承诺词（以既有「禁用」标记方式列词表）；
  12. 模板：17 个占位符齐备且无未知、临时模板 `X {{info_level}} Y` → `X L0 Y`、未知占位符/模板缺失/报告缺键 → `template_error`；
  13. 确定性：两次 `review_history` 规范 JSON 一致、两次 `render_history_markdown` 一致、两次 CLI `--out-json`/`--out-md` 字节一致；
  14. CLI：`--out-json`/`--out-md` 退出 0 与 stdout 摘要、`--start`/`--end` 过滤、坏 ledger 退出 2 且 stderr 含 `ERROR:` 与 `missing_required_column`/`file_not_found`、坏 period 退出 2 且含 `bad_period`、`--help` 退出 0；
  15. 错误处理：`bad_context`（`{}`、含字段 dict）、`l2_not_supported`（`ohlcv=[]`/dict/bool）、`bad_ledger_data`（`{"trades": "x"}`、缺键 trade、int 输入）、`bad_rubric`（坏 JSON、37 条、缺失文件）、`bad_period`、`bad_ohlcv`；
  16. 样例一致性：`render_history_markdown(review_history(seed))` 与 `examples/reports/history-review-sample.md` 逐字节一致、样例 ≥40 行；
  17. OHLCV：`visible_bars` 防未来函数（`<= as_of` 等号包含、未来 bar 不可见、返回新列表不改输入、空/早于全部 → `[]`）、非法参数 `bad_ohlcv`、`OHLCVAdapter` 可导入可 `isinstance`、stub adapter `get_bars(..., as_of=...)` 不含未来 bars（见 §4.8）。
  - 文件内须出现字面量：`review_history`、`render_history_markdown`、`HistoryReviewError`、`visible_bars`、`info_level`、`rule_comparison`、`review_questions`、`did_right`、`did_wrong`、`to_confirm`、`§10.1`、`§10.2`、`REVIEW-2`、`REVIEW-4`、`citations`、`l2_not_supported`；并含正则 `确定性|determinis` 与 `防未来函数|未来函数|lookahead|as_of` 之一；禁用行情方向词不得以字面量出现（须拼接构造）。
- **`docs/usage/history-review.md`**（≥40 行；必需二级标题：`## 用法`、`## 输入`、`## 报告结构`、`## L0 边界与无法验证项`、`## OHLCV 适配接口（v0.2）`、`## 限制`、`## 复现命令`；必须出现：`不构成投资建议`、`未读取行情`、`L0`、`review_history`、`render_history_markdown`、`parse_ledger`、`§10.1`、`§10.2`、`REVIEW-2`、`REVIEW-4`、`OHLCV`、`防未来函数`、`XINSHEN_CORPUS_DIR`、`无法验证`、`visible_bars`、`HistoryReviewError`、`l2_not_supported`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`next_checklist`、`unverifiable`、`period`）：写清用法与 API/CLI、输入形式与期间过滤、报告 JSON/Markdown 结构（时间线/规则对照/做对·做错·待确认/复盘问题 §10.1·§10.2/无法验证项/下次检查表/OHLCV 接口）、L0 边界与 9 项无法验证项、`visible_bars` 与 `OHLCVAdapter` 的 v0.2 口径、限制（无 L1/L2、不反推、不倒推、不判断行情方向）、复现命令（`PYTHONPATH=src python3 -m premise_distill.review.history_review --ledger evals/seed/synthetic_ledger.csv`、样例生成、测试命令）以及「引用回源需 `XINSHEN_CORPUS_DIR`（只读，仅用于校验规则库既有引用，不读行情）」；不得含本机绝对路径、个人邮箱、禁用词正向表述、禁用行情方向词字面量。
- **`examples/reports/history-review-sample.md`**（≥40 行）：必须由真实代码对 `evals/seed/synthetic_ledger.csv`（L0，无 period/no context）生成，内容与 `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))` **逐字节一致**；含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证`、`SYN-0001`…`SYN-0006`、`§10.1`、`§10.2`、`REVIEW-2`、`REVIEW-4`、`Q1`…`Q8`、`OHLCV`、`v0.2`；不得含本机路径/邮箱/禁用词正向表述/禁用行情方向词字面量。

## 5. 冻结 AC 表

| AC | 验收标准 | 检查 / 命令 | 阈值 | 证据路径 | 判定人 |
|---|---|---|---|---|---|
| **AC1** 交付物 / API / CLI / 依赖 / 路径卫生 | ① §1 表 6 个交付物文件齐备（`src/premise_distill/review/history_review.py`、`src/premise_distill/review/__init__.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md`）；② review 包源码仅导入标准库 + `premise_distill`，无网络/LLM/`openpyxl`/`pandas`/`xlrd`/`numpy`；③ `python3 -m premise_distill.review.history_review --help` 含 `--ledger`/`--start`/`--end`/`--format`/`--out-json`/`--out-md`/`--rubric`/`--template` 且退出 0；既有 `python3 -m premise_distill.review.entry_review --help` 仍含 `--ledger`/`--context`/`--out-json`/`--out-md` 且退出 0；④ `from premise_distill.review import review_entry, render_markdown, ReviewError, review_history, render_history_markdown, HistoryReviewError` 与 `from premise_distill.review.history_review import review_history, render_history_markdown, HistoryReviewError, visible_bars, OHLCVAdapter, main` 与 `from premise_distill.review.entry_review import review_entry, render_markdown, ReviewError` 均成功；⑤ `pyproject.toml` 与 `.github/workflows/ci.yml` 不含 `openpyxl`/`pandas`/`xlrd`，`ci.yml` 仍为 `python -m pip install pytest PyYAML`；⑥ 待提交文件集合（`git ls-files --cached --others --exclude-standard`）无 `data/`、`private/`、`*.sqlite/.db`、媒体、`transcripts*/corpus/cleaned/raw` 目录、含 `token` 片段、含 `@`；文件名匹配 `(^|/)(trades?|ledger|交割单)[^/]*$` 的路径仅可位于 `tests/fixtures/synthetic/`；6 个交付物均在待提交集合。 | C1 | `files` 齐备；0 违规；`pending` 0 违规 | C1 输出；`docs/testing/ITER-20261229-06-history-review-raw/` | QA `qa-iter6` 执行；Leader 终验 |
| **AC2** 复盘报告契约（L0 声明 / 顶层键 / summary / 时间线 / 规则对照 / 做对·做错·待确认 / 下次检查表 / unverifiable / period 过滤 / 三种输入形式 / 错误码 / CLI） | ① `review_history("evals/seed/synthetic_ledger.csv")`：20 个顶层键齐全；`schema_version="1.0"`、`report_type="history-review"`、`info_level="L0"`、`market_data_read=false`、`market_data_notice` 与 `info_level_notice` 含 `未读取行情`（后者含 `L0`）、`disclaimer` 含 `仅供学习研究` 与 `不构成投资建议`；② `period` 9 键，种子值 `(null, null, "entry_time", true, 6, 6, 0, 0)`；`summary` 18 键，种子值 `trades=6 open_positions=0 timeline_events=12 rule_comparison=5 pass=0 fail=0 unknown=5 na=0 did_right=5 did_wrong=1 to_confirm=18 review_questions=8 unverifiable=9 next_checklist=17 r_defined=5 r_undefined=1 fees_usd=0.0 net_pnl_usd=1750.0`；③ 三种输入形式（路径 / `parse_ledger` 结果 / trade 列表）报告 JSON 相等；④ `timeline` 12 条、按 `(time, event_type_rank, trade_id, symbol)` 排序、11 键齐全、每笔 trade 有 entry/exit 且价格/数量/止损/pnl/R 与解析结果一致、`entry` 的 `pnl_usd`/`r_multiple` 为 null、SYN-0005 exit `r_multiple=null`；⑤ `rule_comparison` 恰 5 条 REVIEW-1..5（rubric 顺序）、11 键齐全、`category`/`rule_strength`/`decision_eligible`/`claim`/`required_evidence` 与 rubric 逐字一致、status 全 `unknown`、evidence_level 全 `unverifiable`、`needs` 非空且以 `需补充：` 开头、citations 非空且为 rubric 该 rule 既有引用子集、REVIEW-2 evidence 含 `不用于判定`/`unverified`/`§10.1`、REVIEW-4 evidence 含 `§10.2`、REVIEW-5 evidence 含 `倒推`、全部 evidence 含 `未读取行情` 与（`无法验证` 或 `不用于判定`）；⑥ `did_right` 5 项（trade_id 依次 `SYN-0001, SYN-0002, SYN-0003, SYN-0004, SYN-0006`）、`did_wrong` 1 项（`SYN-0005`，item 含 `缺少初始止损` 与 `不得反推`），7 键齐全，`rule_id=null`、`citations=[]`、`rule_note="记录层事实（非规则判定）"`，`evidence_level ∈ {recorded, computed}`；⑦ `to_confirm` 18 项：前 9 项与 `unverifiable` 逐项对齐（`item`/`required_evidence` 相等、`evidence_level="unverifiable"`、`rule_id=null`、`citations=[]`），第 10–12 项 `rule_id` 依次 `REVIEW-1`/`REVIEW-3`/`REVIEW-4`，第 13–18 项 `rule_id="REVIEW-5"` 且 `trade_id` 对应 6 笔 trade，绑定规则的项 `rule_note=null` 且 citations 为 rubric 子集，全部 9 键齐全且 `needs`/`required_evidence` 非空，前 12 项 evidence 含 `未读取行情`；⑧ `unverifiable` 恰 9 项、3 键齐全、item 文本与本 REQ §4.7 表一致、合并文本含 `HTF`/`DOL`/`清扫`/`位移`/`IFVG`/`CISD`/`SMT`/`PDA`/`盘前`/`滑点`；⑨ `next_checklist` 恰 17 项、4 键齐全、全部 `why` 含 `非交易指令` 与 `仅供复盘`、第 10–17 项 `rule_id ∈ {REVIEW-2, REVIEW-4}` 且 `citation` 为 rubric 子集、第 1–9 项 `rule_id=null` 且 `citation=null`；⑩ `ohlcv_interface` 6 键（`supported=false`、`version="v0.2"`、`no_lookahead_required=true`、`adapter_protocol` 含 `get_bars`、`visible_bars_function` 含 `visible_bars`、`notice` 含 `v0.2` 与 `防未来函数`/`as_of`）；⑪ `trades`/`open_positions` 与 `parse_ledger(seed)` 相等；⑫ period 过滤：2 月段（`start=2030-02-01T00:00:00Z`、`end=2030-02-28T23:59:59Z`）→ trades=SYN-0003..0006（4 笔）、`period.matched_trades=4`/`total_trades=6`、`summary`（trades=4、timeline_events=8、did_right=3、did_wrong=1、to_confirm=16、r_defined=3、r_undefined=1、net_pnl_usd=1550.0）、timeline 8 条；闭区间边界（`start=end=2030-01-16T15:10:00Z`）→ 1 笔 SYN-0002；仅 start（`2030-02-01` 起）→ 4 笔；仅 end（`2030-01-31T23:59:59Z` 止）→ SYN-0001/0002；空期间（`start=2031-01-01T00:00:00Z`）→ `trades=[]`、`timeline=[]`、`did_right=[]`、`did_wrong=[]`、`to_confirm=12`、`next_checklist=17`、`review_questions=8`、`unverifiable=9`；未平仓探针（仅 OPEN fill）→ `trades=[]`、`open_positions` 1 项、timeline 1 条 `open_position`（`trade_id=null`）、`to_confirm=13`（末项 `evidence_level="recorded"`）；⑬ 错误码：非法 period（仅日期/无 `Z`/坏日期/`start>end`/非字符串）→ `bad_period`；`ohlcv` 非 None → `l2_not_supported`；`context` 非 None（含 `{}`）→ `bad_context`；坏 ledger 数据 → `bad_ledger_data`；不存在路径 → `LedgerError(file_not_found)`；坏 rubric（坏 JSON / 37 条 / 缺失）→ `bad_rubric`；⑭ CLI：`--ledger seed --out-json --out-md` 退出 0、stdout 含 `info_level=L0`/`trades=6`/`did_right=5`/`did_wrong=1`/`to_confirm=18`/`review_questions=8`/`unverifiable=9`、`--out-json` 等于规范 JSON、`--out-md` 等于样例；`--start/--end` 过滤生效；坏 ledger 退出 2 且 stderr 含 `ERROR:` 与 `missing_required_column`；坏 period 退出 2 且含 `bad_period`。 | C2 | 全部探针断言通过；`errs=0` | C2 输出；`tests/test_history_review.py` | QA 执行；Leader 终验 |
| **AC3** 复盘问题 §10.1 / §10.2 对照（引用子集 + 结构 + 回源） | ① `review_questions` 恰 8 条 Q1..Q8、8 键齐全；Q1–Q3 `section="§10.1"` 且 `source_rule_ids=["REVIEW-2"]`；Q4–Q8 `section="§10.2"` 且 `source_rule_ids=["REVIEW-4"]`；② 全部 `status="to_confirm"`、`evidence_level="unverifiable"`、`needs` 非空且含 `补充`；③ 问题文本含冻结要点关键词（Q1 高周期前提/路径；Q2 系统内/系统外/为何发生；Q3 三种情景；Q4 大周期/偏见；Q5 小周期；Q6 位置入场；Q7 止损理由/问题出在哪里；Q8 情绪/改进）；④ 每题 `citations` 非空、每项为四字段对象且四字段完全等于对应 rule 在 rubric 中的既有 citation（子集关系，不得新增/改写）；每题含 §4.6 冻结的引用 quote（Q1 `上周的高周期前提是什么？`、Q2 `哪些交易是系统内？哪些是系统外？`、Q3 `下周的三种情景是什么？`、Q4 `大周期分析：偏见是怎么建立的？`、Q5 `你是如何把它运用到小周期里面去的`、Q6 `为什么在这个位置入场？`、Q7 `你都不可能只是只是写着一两句话的`、Q8 `有没有可以改进的地方` 与 `然后记录一下自己的情绪`）；Q1–Q3 至少 1 条 citation 的 locator 含 `§10.1`；Q4、Q6 至少 1 条 citation 的 locator 含 `§10.2`；⑤ 结构：`source_id` ∈ manifest `sources` 且 ∉ `missing`；`file` == manifest `path` 的 basename；`locator` 非空；`quote` 非空且长度 ≤120；⑥ 报告 JSON 与 Markdown 均含 `§10.1`、`§10.2`；Markdown 含 `Q1`..`Q8`、`REVIEW-2`、`REVIEW-4`；⑦ 有 `$XINSHEN_CORPUS_DIR` 且为目录时：`CitationValidator(manifest, corpus).validate(c)` 对报告（`rule_comparison` + `review_questions` + `next_checklist`）全部引用判 `verdict="valid"` 且 `reason_code="ok"`（100%），并回归校验 rubric 既有 148 条引用 148/148 `valid/ok`；无 env 时跳过回源并在输出中标注 `corpus=unset`（结构 + 子集仍须通过）。 | C3 | 8 题结构与 §10.1/§10.2 覆盖 100%；子集 100%；有 env 时回源 valid 100%（148/148 回归） | C3 输出；`docs/testing/ITER-20261229-06-history-review-raw/` | QA 执行；合规审校复核；Leader 终验 |
| **AC4** 不反推 / 不倒推与 L0 边界 | ① `rule_comparison` 5 条 status 全 `unknown`、无 `pass`/`fail`、evidence_level 全 `unverifiable`，`summary.pass=0`、`summary.fail=0`；② `market_data_read=false`；③ `did_right`/`did_wrong` 的 `evidence_level ∈ {recorded, computed}`、项内不含 `pnl_usd`/`r_multiple` 字段；种子亏损单 SYN-0002 不在 `did_wrong`、盈利单 SYN-0001/0003/0004/0006 不在 `did_wrong`；④ **盈亏翻转对照**（同结构 3 笔：T1 止损有效、T2 缺止损、T3 止损在错误侧；全盈利版 vs 全亏损版）：`did_right`/`did_wrong`/`to_confirm` 三类集合逐字节相同（`sort_keys=True` JSON 相等）；两版 `did_right` trade_id 均为 `["T1"]`、`did_wrong` 均为 `["T2", "T3"]`；T1 的亏损版不在 `did_wrong`；T2/T3 的盈利版不在 `did_right`；⑤ `to_confirm` 覆盖 9 项行情级/计划级无法验证项（合并文本含 `HTF`/`DOL`/`清扫`/`位移`/`IFVG`/`CISD`/`SMT`/`PDA`/`盘前`/`滑点`）且每项 `needs`/`required_evidence` 非空；⑥ `unverifiable` 9 项齐全；⑦ 禁用行情方向词（`行情显示`、`走势显示`、`应该会`、`大概率会`、`预计会涨`、`预计会跌`、`预计上涨`、`预计下跌`）在报告 JSON、报告 Markdown、`src/premise_distill/review/history_review.py`、`src/premise_distill/review/__init__.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md` 中字面量 0 命中。 | C4 | 翻转对照三类集合 0 差异；`pass=0 fail=0`；禁用行情词 0 命中 | C4 输出；`docs/testing/ITER-20261229-06-history-review-raw/` | QA 执行；领域审校复核；Leader 终验 |
| **AC5** OHLCV 适配接口与防未来函数骨架 | ① `review_history(seed, ohlcv=[])`、`ohlcv={"symbol": "NQZ30", "bars": []}`、`ohlcv=True` 均抛 `HistoryReviewError(code="l2_not_supported")`；`context={}` 与 `context={"notes": "x"}` 抛 `bad_context`；`context` 非 None 且 `ohlcv` 非 None 时先报 `bad_context`；② 报告 `market_data_read=false`；`ohlcv_interface` 6 键（`supported=false`、`version="v0.2"`、`no_lookahead_required=true`、notice 含 `v0.2` 与 `防未来函数`/`as_of`）；③ `visible_bars(bars, as_of)`：3 根 bars（14:00/14:05/14:10）在 `as_of=14:05:00Z` 时返回前 2 根（含等号）、第 3 根不可见、输入列表长度不变、返回新列表；`as_of=14:09:59Z` 返回 2 根且无 `> as_of` 的 bar；`as_of` 早于全部 → `[]`；空 bars → `[]`；非法参数（bars 非 list、bar 非 dict、缺 `timestamp`、坏 timestamp、坏 `as_of`、非法日期）→ `HistoryReviewError(code="bad_ohlcv")`；④ `OHLCVAdapter` 存在 `get_bars`，参数 `symbol`/`start`/`end`/`as_of` 齐全且 `as_of` 为 `KEYWORD_ONLY`；stub adapter（用 `visible_bars` 实现 `get_bars`）实例 `isinstance(stub, OHLCVAdapter)` 为真，调用 `get_bars(..., as_of=14:05:00Z)` 返回不含未来 bar（`14:10:00Z` 不可见）；⑤ `tests/test_history_review.py` 含非空防未来函数测试骨架（不得以 `pass` 占位，C7 关键字检查覆盖 `visible_bars`/`as_of` 或 `防未来函数`）；文档说明 v0.2（AC8）。 | C5 | 拒绝 3 类输入；`visible_bars` 未来 bar 0 泄漏；协议与 stub 断言通过 | C5 输出；`tests/test_history_review.py` | QA 执行；领域审校复核；Leader 终验 |
| **AC6** Markdown 模板与样例一致（占位符 / 结构 / 首屏 / 确定性） | ① 模板 `templates/history-review.md` 占位符集合恰为 §4.9 的 17 个（全部出现、无未知）；② `render_history_markdown(review_history(seed))` 以 `\n` 结尾，前 20 行同时含 `信息级别`、`L0`、`未读取行情`、`不构成投资建议`、`无法验证项`；③ 9 个 `##` 二级标题按序齐全（`## 期间概览`、`## 时间线`、`## 规则对照`、`## 做对 / 做错 / 待确认`、`## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）`、`## 无法验证项`、`## 下次检查表`、`## OHLCV（v0.2 接口）`、`## 免责声明`），3 个 `###` 三级标题齐全（`### 做对（记录层事实）`、`### 做错（记录层缺陷）`、`### 待确认（L0 无法验证）`）；④ 渲染文本含 `SYN-0001`…`SYN-0006`、`REVIEW-1`..`REVIEW-5`、`Q1`..`Q8`、`§10.1`、`§10.2`、`visible_bars`、`v0.2`；⑤ 时间线表为 11 列 `|` 表格：SYN-0001 entry 行 stop_price 列 `21490.2500` 且 pnl/r 列为 `—`；SYN-0001 exit 行 price `21520.2500`、pnl `400.00`、r `2.0000`；SYN-0005 exit 行 stop_price 与 r_multiple 两列均为 `—`（不得反推 R 数字）、pnl 列 `300.00`；⑥ `examples/reports/history-review-sample.md` ≥40 行，与渲染输出逐字节相等，含 `未读取行情`/`L0`/`不构成投资建议`/`无法验证`/`信息级别`/`SYN-0001`…`SYN-0006`/`§10.1`/`§10.2`/`REVIEW-2`/`REVIEW-4`/`Q1`/`Q8`/`OHLCV`/`v0.2`；⑦ 报告 JSON/MD 不含 `2026-` 与本机绝对路径；⑧ 临时模板 `X {{info_level}} Y\n` → `X L0 Y\n`；未知占位符 `{{nope_xyz}}`、模板缺失、`render_history_markdown({})` → `HistoryReviewError(code="template_error")`；⑨ 确定性：两次 `review_history` 规范 JSON 逐字节一致、两次 `render_history_markdown` 逐字节一致、两次 CLI `--out-json`/`--out-md` 输出字节一致。 | C6 | 17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 `—`；两跑字节一致 | C6 输出；`examples/reports/history-review-sample.md`；`templates/history-review.md` | QA 执行；合规审校复核；Leader 终验 |
| **AC7** 测试与回归 | ① `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed ≥297（282 + ≥15）、skipped=0；② 原有 14 个测试文件合计 passed ≥282、退出 0、skipped=0；③ `tests/test_history_review.py` passed ≥15、退出 0、skipped=0；④ `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下 `tests/test_history_review.py` 退出 0、passed ≥15、skipped=0；⑤ 关键字覆盖：测试文件含 `review_history`/`render_history_markdown`/`HistoryReviewError`/`visible_bars`/`info_level`/`rule_comparison`/`review_questions`/`did_right`/`did_wrong`/`to_confirm`/`§10.1`/`§10.2`/`REVIEW-2`/`REVIEW-4`/`citations`/`l2_not_supported`，且含正则 `确定性|determinis` 与 `防未来函数|未来函数|lookahead|as_of`。 | C7 | `total_passed ≥ 297`；`orig_passed ≥ 282`；`history ≥ 15`；两跑通过；hostile env 通过；0 skipped | C7 输出；`docs/testing/ITER-20261229-06-history-review-test-report.md` | QA 执行；Leader 终验 |
| **AC8** 文档与合规 | ① `docs/usage/history-review.md` ≥40 行，7 个必需二级标题齐全（`用法`、`输入`、`报告结构`、`L0 边界与无法验证项`、`OHLCV 适配接口（v0.2）`、`限制`、`复现命令`），26 个必需关键词齐全（§4.10）；② `examples/reports/history-review-sample.md` ≥40 行且含 `不构成投资建议`、`未读取行情`、`信息级别`、`L0`、`无法验证`、`§10.1`、`§10.2`、`REVIEW-2`、`REVIEW-4`、`OHLCV`、`v0.2`、`SYN-0001`…`SYN-0006`；③ 公开交付物合规扫描 0 违规（范围：`src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/reports/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/` 与 `knowledge/terminology.md`；本机路径/个人邮箱/凭据/`xsec_token`/禁用收益承诺词按 §2 标记规则/禁用行情方向词零容忍）；④ 新增文件（`history_review.py`、`review/__init__.py`、`templates/history-review.md`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md`、`tests/test_history_review.py`）体系隔离 0 违规；⑤ 新增交付物无本机路径/邮箱/凭据/禁用收益承诺词正向/禁用行情方向词字面量。 | C8 | `violations=0`；标题与关键词齐备；样例 ≥40 行 | C8 输出；`docs/usage/history-review.md`；`examples/reports/history-review-sample.md` | QA 执行；合规审校复核；Leader 终验 |
| **AC9** QA 与审校证据 | ① QA 证据：`docs/testing/ITER-20261229-06-history-review-test-plan.md` ≥20 行且含 `AC1`；`docs/testing/ITER-20261229-06-history-review-test-report.md` ≥20 行、含 `通过` 与 `AC1`…`AC9`；`docs/testing/ITER-20261229-06-history-review-raw/` 至少 1 个文件；② 领域审校报告 `docs/reviews/ITER-20261229-06-history-review-domain-review.md` ≥20 行：自最后一个含「最终结论」的行起至文末的最终结论段（去除 markdown `*`/`_`/反引号后）含 `通过`、不含 `不通过`、含 `驳回：0`（正则 `驳回\s*[:：]\s*0`）；全文（同样归一化后）不含 `最终结论：不通过`、不含非零 `驳回：N`（`[1-9]`）；全文含 `L0`、`无法验证` 或 `unverifiable`、`REVIEW-2`、`REVIEW-4`、`防未来函数`/`visible_bars`/`as_of`、`倒推`；③ 合规审校报告 `docs/reviews/ITER-20261229-06-history-review-compliance-review.md` ≥20 行且满足同一最终结论判定，全文含 `引用` 与 `合规`；④ 上述 QA/审校证据文件与 6 个交付物均在待提交文件集合。 | C9 | `violations=0`；QA/审校证据齐备且最终结论=通过/驳回 0；证据未落盘即 FAIL | C9 输出；`docs/testing/ITER-20261229-06-history-review-test-report.md`；`docs/reviews/ITER-20261229-06-history-review-domain-review.md`；`docs/reviews/ITER-20261229-06-history-review-compliance-review.md` | QA 执行（C9 审校后终态复跑）；合规审校复核；Leader 终验 |

### 5.1 逐条检查命令（可直接复制执行）

> 前置：在仓库根执行（脚本自会 `cd` 到 git 根）；Python ≥3.10；`python3 -m pytest` 可用；`$XINSHEN_CORPUS_DIR` 可选（C3 在已导出且为目录时回源校验报告引用；未导出时 C3 标注 `corpus=unset` 并以结构+子集校验判定）。C1–C8 在构建、模板、文档与样例完成后执行；C9 的 QA/审校证据检查在 `qa-iter6` 报告与两位审校报告落盘后终态复跑（证据未落盘时 C9 输出 FAIL，不得提前 PASS）。C1–C9 各自打印 `ACn PASS/FAIL` 与 `ERR` 行并以退出码 0/1 返回；脚本整体退出码在任一 C 失败时为 1、全部通过时为 0。脚本不联网、不写仓库文件（仅临时目录）。

```bash
set -u
cd "$(git rev-parse --show-toplevel)" || { echo "ERR not inside git repository"; exit 1; }
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
RC=0
echo "== Iteration 6 历史复盘 v0（ITER-20261229-06-history-review）检查 =="

# ===== C1: 交付物 / API / CLI / 依赖 / 路径卫生 =====
python3 - <<'PY' || RC=1
import ast, pathlib, re, subprocess, sys

ROOT = pathlib.Path.cwd()
errs = []
need = [
    "src/premise_distill/review/history_review.py",
    "src/premise_distill/review/__init__.py",
    "templates/history-review.md",
    "tests/test_history_review.py",
    "docs/usage/history-review.md",
    "examples/reports/history-review-sample.md",
]
for p in need:
    if not (ROOT / p).is_file():
        errs.append(f"缺少交付物 {p}")

STDLIB = set(getattr(sys, "stdlib_module_names", set())) | {"__future__"}
BADMOD = {"openpyxl", "pandas", "xlrd", "numpy", "requests", "httpx", "aiohttp", "socket", "http", "urllib", "ftplib", "smtplib", "openai", "anthropic", "litellm"}
for f in ("src/premise_distill/review/history_review.py", "src/premise_distill/review/__init__.py"):
    p = ROOT / f
    if not p.is_file():
        continue
    try:
        tree = ast.parse(p.read_text(encoding="utf-8"))
    except SyntaxError as ex:
        errs.append(f"{f} 语法错误: {ex}")
        continue
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                top = a.name.split(".")[0]
                if top in BADMOD:
                    errs.append(f"{f} 导入禁用模块 {a.name}")
                elif top not in STDLIB and top != "premise_distill":
                    errs.append(f"{f} 导入非标准库/非 premise_distill 模块 {a.name}")
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                continue
            top = (node.module or "").split(".")[0]
            if top in BADMOD:
                errs.append(f"{f} 导入禁用模块 {node.module}")
            elif top not in STDLIB and top != "premise_distill":
                errs.append(f"{f} 导入非标准库/非 premise_distill 模块 {node.module}")


def run(args):
    return subprocess.run([sys.executable, "-m"] + args, capture_output=True, text=True, cwd=str(ROOT))


r = run(["premise_distill.review.history_review", "--help"])
if r.returncode != 0:
    errs.append(f"history_review --help 退出 {r.returncode}: {(r.stderr or '')[:200]}")
for flag in ["--ledger", "--start", "--end", "--format", "--out-json", "--out-md", "--rubric", "--template"]:
    if flag not in (r.stdout or ""):
        errs.append(f"history_review --help 缺 {flag}")
r2 = run(["premise_distill.review.entry_review", "--help"])
if r2.returncode != 0:
    errs.append(f"entry_review --help 退出 {r2.returncode}: {(r2.stderr or '')[:200]}")
for flag in ["--ledger", "--context", "--out-json", "--out-md"]:
    if flag not in (r2.stdout or ""):
        errs.append(f"entry_review --help 缺 {flag}")

smoke = r'''
import premise_distill.review as pkg
from premise_distill.review import review_entry, render_markdown, ReviewError
from premise_distill.review import review_history, render_history_markdown, HistoryReviewError
from premise_distill.review.history_review import review_history as rh, render_history_markdown as rm, HistoryReviewError as HE, visible_bars, OHLCVAdapter, main
from premise_distill.review.entry_review import review_entry as re_, render_markdown as rm_, ReviewError as RE
need = ["review_entry", "render_markdown", "ReviewError", "review_history", "render_history_markdown", "HistoryReviewError"]
missing = [n for n in need if n not in pkg.__all__]
assert not missing, f"__all__ 缺 {missing}"
assert callable(review_history) and callable(render_history_markdown)
ex = HistoryReviewError("bad_period", "detail-x")
assert isinstance(ex, ValueError) and ex.code == "bad_period" and ex.detail == "detail-x"
assert "bad_period" in str(ex) and "detail-x" in str(ex)
assert HE is HistoryReviewError and rh is review_history and rm is render_history_markdown and callable(main)
print("SMOKE_OK")
'''
rs = subprocess.run([sys.executable, "-c", smoke], capture_output=True, text=True, cwd=str(ROOT))
if rs.returncode != 0 or "SMOKE_OK" not in (rs.stdout or ""):
    errs.append(f"导入 smoke 失败: {(rs.stderr or rs.stdout or '').strip()[-300:]}")

py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
for bad in ["openpyxl", "pandas", "xlrd"]:
    if bad in py:
        errs.append(f"pyproject.toml 含 {bad}")
    if bad in ci:
        errs.append(f"ci.yml 含 {bad}")
if "python -m pip install pytest PyYAML" not in ci:
    errs.append("ci.yml 安装步骤被改（应保持 python -m pip install pytest PyYAML）")

ls = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True, cwd=str(ROOT))
files = [ln.strip() for ln in (ls.stdout or "").splitlines() if ln.strip()]
FORB = [
    r"(^|/)data(/|$)", r"(^|/)\.env", r"\.(key|pem)$", r"(^|/)id_rsa", r"(^|/)id_ed25519",
    r"(^|/)cookies?", r"(^|/)credentials?", r"(^|/)secrets?\.(json|ya?ml)$",
    r"(^|/)[^/]*token[^/]*(/|$)", r"\.(mp4|srt|wav|m4a|mp3)$", r"\.raw\.txt$",
    r"(^|/)(transcripts|transcripts_fixed|transcripts_zh|discord|notion|corpus|cleaned)/", r"\.(sqlite|db)$", r"@",
]
PERS = re.compile(r"(^|/)(trades?|ledger|交割单)[^/]*$", re.IGNORECASE)
for f in files:
    for pat in FORB:
        if re.search(pat, f):
            errs.append(f"待提交集合禁用路径({pat}): {f}")
            break
    if PERS.search(f) and not f.startswith("tests/fixtures/synthetic/"):
        errs.append(f"待提交集合个人交割单文件名: {f}")
for p in need:
    if p not in files:
        errs.append(f"交付物不在待提交集合: {p}")

if errs:
    print("AC1 FAIL 交付物/API/CLI/依赖/路径卫生")
    for e in errs:
        print("ERR AC1:", e)
    sys.exit(1)
print("AC1 PASS 交付物 6 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规")
PY

# ===== C2: 复盘报告契约 =====
python3 - <<'PY' || RC=1
import json, pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path.cwd()
SEED = "evals/seed/synthetic_ledger.csv"
errs = []
from premise_distill.ledger import LedgerError, parse_ledger
from premise_distill.review import HistoryReviewError, review_history

TOP = ["schema_version", "report_type", "info_level", "info_level_notice", "market_data_read",
       "market_data_notice", "disclaimer", "period", "summary", "timeline", "rule_comparison",
       "did_right", "did_wrong", "to_confirm", "review_questions", "next_checklist",
       "unverifiable", "ohlcv_interface", "trades", "open_positions"]
SUMMARY = ["trades", "open_positions", "timeline_events", "rule_comparison", "pass", "fail",
           "unknown", "na", "did_right", "did_wrong", "to_confirm", "review_questions",
           "unverifiable", "next_checklist", "r_defined", "r_undefined", "fees_usd", "net_pnl_usd"]
PERIOD = ["start", "end", "filter_field", "inclusive", "matched_trades", "total_trades",
          "matched_open_positions", "total_open_positions"]
CIT = ("source_id", "file", "locator", "quote")


def vlist(lst):
    return [x.get("trade_id") for x in (lst or [])]


def try_err(code, fn):
    try:
        fn()
    except HistoryReviewError as ex:
        if ex.code != code:
            errs.append(f"期望错误码 {code}，得到 {ex.code}")
    except Exception as ex:
        errs.append(f"期望 HistoryReviewError({code})，得到 {type(ex).__name__}: {ex}")
    else:
        errs.append(f"期望抛 HistoryReviewError({code})，但未抛")


def run(args):
    return subprocess.run([sys.executable, "-m"] + args, capture_output=True, text=True, cwd=str(ROOT))


def cit_ok(c, pool):
    return isinstance(c, dict) and any(all(c.get(k) == p.get(k) for k in CIT) for p in pool)


rub = json.loads(pathlib.Path("knowledge/rules/a-plus-rubric.json").read_text(encoding="utf-8"))
rr = {r["rule_id"]: r for r in rub["rules"]}
doc = parse_ledger(SEED)

R0 = review_history(SEED)
json0 = json.dumps(R0, ensure_ascii=False, indent=2)
if json.dumps(R0, ensure_ascii=False) != json.dumps(json.loads(json0), ensure_ascii=False):
    errs.append("报告 JSON 无法往返")

# ① 顶层与 L0 声明
for k in TOP:
    if k not in R0:
        errs.append(f"缺顶层键 {k}")
extra = sorted(set(R0) - set(TOP))
if extra:
    errs.append(f"多出顶层键 {extra}")
if R0.get("schema_version") != "1.0":
    errs.append("schema_version != 1.0")
if R0.get("report_type") != "history-review":
    errs.append("report_type != history-review")
if R0.get("info_level") != "L0":
    errs.append("info_level != L0")
if R0.get("market_data_read") is not False:
    errs.append("market_data_read 应为 false")
if "未读取行情" not in str(R0.get("market_data_notice", "")):
    errs.append("market_data_notice 缺 未读取行情")
if "未读取行情" not in str(R0.get("info_level_notice", "")) or "L0" not in str(R0.get("info_level_notice", "")):
    errs.append("info_level_notice 缺 L0/未读取行情")
disc = str(R0.get("disclaimer", ""))
if "仅供学习研究" not in disc or "不构成投资建议" not in disc:
    errs.append("disclaimer 缺 仅供学习研究/不构成投资建议")

# ② period 与 summary
per = R0.get("period") or {}
if set(per) != set(PERIOD):
    errs.append(f"period 键不符: {sorted(per)}")
tup = (per.get("start"), per.get("end"), per.get("filter_field"), per.get("inclusive"),
       per.get("matched_trades"), per.get("total_trades"), per.get("matched_open_positions"), per.get("total_open_positions"))
if tup != (None, None, "entry_time", True, 6, 6, 0, 0):
    errs.append(f"period 种子值不符: {tup}")
sf = R0.get("summary") or {}
if set(sf) != set(SUMMARY):
    errs.append(f"summary 键不符: {sorted(sf)}")
exp = {"trades": 6, "open_positions": 0, "timeline_events": 12, "rule_comparison": 5, "pass": 0, "fail": 0,
       "unknown": 5, "na": 0, "did_right": 5, "did_wrong": 1, "to_confirm": 18, "review_questions": 8,
       "unverifiable": 9, "next_checklist": 17, "r_defined": 5, "r_undefined": 1}
for k, v in exp.items():
    if sf.get(k) != v:
        errs.append(f"summary.{k}={sf.get(k)!r} 应为 {v}")
if abs(float(sf.get("fees_usd", -1)) - 0.0) > 1e-9:
    errs.append(f"summary.fees_usd={sf.get('fees_usd')} 应为 0.0")
if abs(float(sf.get("net_pnl_usd", -1)) - 1750.0) > 1e-9:
    errs.append(f"summary.net_pnl_usd={sf.get('net_pnl_usd')} 应为 1750.0")

# ③ 三种输入形式
jcanon = lambda r: json.dumps(r, ensure_ascii=False, sort_keys=True)
if jcanon(review_history(doc)) != jcanon(R0):
    errs.append("输入形式 parse_ledger dict 的报告与路径输入不一致")
if jcanon(review_history(doc["trades"])) != jcanon(R0):
    errs.append("输入形式 trade list 的报告与路径输入不一致")

# ④ timeline
tl = R0.get("timeline") or []
if len(tl) != 12:
    errs.append(f"timeline 长度 {len(tl)} 应为 12")
TU = ["time", "event_type", "trade_id", "symbol", "side", "price", "quantity", "stop_price", "pnl_usd", "r_multiple", "note"]
for i, ev in enumerate(tl):
    if not isinstance(ev, dict) or set(ev) != set(TU):
        errs.append(f"timeline[{i}] 键不符: {sorted(ev) if isinstance(ev, dict) else type(ev).__name__}")
rank = {"entry": 0, "exit": 1, "open_position": 2}
keys = [(str(e.get("time")), rank.get(e.get("event_type"), 9), e.get("trade_id") or "", e.get("symbol") or "") for e in tl if isinstance(e, dict)]
if keys != sorted(keys):
    errs.append("timeline 未按 (time, rank, trade_id, symbol) 排序")
by_tid = {}
for e in tl:
    if isinstance(e, dict):
        by_tid.setdefault(e.get("trade_id"), {})[e.get("event_type")] = e
for t in R0.get("trades") or []:
    evs = by_tid.get(t.get("trade_id"), {})
    en, ex = evs.get("entry"), evs.get("exit")
    if not en or not ex:
        errs.append(f"{t.get('trade_id')} 缺 entry/exit 时间线事件")
        continue
    if en.get("time") != t.get("entry_time") or ex.get("time") != t.get("exit_time"):
        errs.append(f"{t.get('trade_id')} 时间线时间不符")
    if en.get("price") != t.get("entry_price") or ex.get("price") != t.get("exit_price"):
        errs.append(f"{t.get('trade_id')} 时间线价格不符")
    if en.get("pnl_usd") is not None or en.get("r_multiple") is not None:
        errs.append(f"{t.get('trade_id')} entry 的 pnl_usd/r_multiple 应为 null")
    if ex.get("pnl_usd") != t.get("pnl_usd") or ex.get("r_multiple") != t.get("r_multiple"):
        errs.append(f"{t.get('trade_id')} exit 的 pnl_usd/r_multiple 与 trade 不符")
    if en.get("quantity") != t.get("quantity") or ex.get("quantity") != t.get("quantity"):
        errs.append(f"{t.get('trade_id')} quantity 不符")
if (by_tid.get("SYN-0005", {}).get("exit") or {}).get("r_multiple") is not None:
    errs.append("SYN-0005 exit r_multiple 应为 null")

# ⑤ rule_comparison
rc = R0.get("rule_comparison") or []
want_ids = ["REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5"]
if [x.get("rule_id") for x in rc] != want_ids:
    errs.append(f"rule_comparison rule_id 顺序: {[x.get('rule_id') for x in rc]}")
RCK = ["rule_id", "category", "rule_strength", "decision_eligible", "claim", "status", "evidence_level", "evidence", "citations", "required_evidence", "needs"]
for x in rc:
    rid = x.get("rule_id")
    if set(x) != set(RCK):
        errs.append(f"{rid} 键不符: {sorted(x)}")
    r = rr.get(rid, {})
    for k in ("category", "rule_strength", "decision_eligible", "claim", "required_evidence"):
        if x.get(k) != r.get(k):
            errs.append(f"{rid}.{k} 与 rubric 不一致")
    if x.get("status") != "unknown":
        errs.append(f"{rid}.status={x.get('status')} 应为 unknown")
    if x.get("evidence_level") != "unverifiable":
        errs.append(f"{rid}.evidence_level 应为 unverifiable")
    if not str(x.get("needs", "")).startswith("需补充："):
        errs.append(f"{rid}.needs 应以 需补充： 开头")
    cs = x.get("citations") or []
    if not cs or not all(cit_ok(c, r.get("citations", [])) for c in cs):
        errs.append(f"{rid}.citations 不是 rubric 既有引用子集")
    if cs != r.get("citations", [])[:2]:
        errs.append(f"{rid}.citations 应为 rubric 前 2 条")
    ev = str(x.get("evidence", ""))
    if "未读取行情" not in ev:
        errs.append(f"{rid}.evidence 缺 未读取行情")
    if "无法验证" not in ev and "不用于判定" not in ev:
        errs.append(f"{rid}.evidence 缺 无法验证/不用于判定")
    if rid == "REVIEW-2" and ("不用于判定" not in ev or "unverified" not in ev or "§10.1" not in ev):
        errs.append("REVIEW-2.evidence 缺 不用于判定/unverified/§10.1")
    if rid == "REVIEW-4" and "§10.2" not in ev:
        errs.append("REVIEW-4.evidence 缺 §10.2")
    if rid == "REVIEW-5" and "倒推" not in ev:
        errs.append("REVIEW-5.evidence 缺 倒推")

# ⑥ did_right / did_wrong
dr = R0.get("did_right") or []
dw = R0.get("did_wrong") or []
if vlist(dr) != ["SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004", "SYN-0006"]:
    errs.append(f"did_right trade_id: {vlist(dr)}")
if vlist(dw) != ["SYN-0005"]:
    errs.append(f"did_wrong trade_id: {vlist(dw)}")
if dw and ("缺少初始止损" not in str(dw[0].get("item", "")) or "不得反推" not in str(dw[0].get("item", ""))):
    errs.append("did_wrong SYN-0005 item 缺 缺少初始止损/不得反推")
DRK = ["item", "trade_id", "rule_id", "evidence", "evidence_level", "citations", "rule_note"]
for lst, nm in ((dr, "did_right"), (dw, "did_wrong")):
    for it in lst:
        if set(it) != set(DRK):
            errs.append(f"{nm} 项键不符: {sorted(it)}")
        if it.get("rule_id") is not None:
            errs.append(f"{nm}.rule_id 应为 null")
        if it.get("citations") != []:
            errs.append(f"{nm}.citations 应为 []")
        if it.get("rule_note") != "记录层事实（非规则判定）":
            errs.append(f"{nm}.rule_note 不符: {it.get('rule_note')!r}")
        if it.get("evidence_level") not in ("recorded", "computed"):
            errs.append(f"{nm}.evidence_level 非法: {it.get('evidence_level')!r}")
        if not str(it.get("item", "")) or not str(it.get("evidence", "")):
            errs.append(f"{nm}.item/evidence 为空")
        if "pnl_usd" in it or "r_multiple" in it:
            errs.append(f"{nm} 项不应含 pnl_usd/r_multiple 字段")

# ⑦ to_confirm
tc = R0.get("to_confirm") or []
un = R0.get("unverifiable") or []
TCK = ["item", "trade_id", "rule_id", "rule_note", "evidence", "evidence_level", "citations", "needs", "required_evidence"]
if len(tc) != 18:
    errs.append(f"to_confirm 长度 {len(tc)} 应为 18")
if len(un) != 9:
    errs.append(f"unverifiable 长度 {len(un)} 应为 9")
for i, it in enumerate(tc):
    if set(it) != set(TCK):
        errs.append(f"to_confirm[{i}] 键不符: {sorted(it)}")
        continue
    if not str(it.get("needs", "")) or not str(it.get("required_evidence", "")):
        errs.append(f"to_confirm[{i}] needs/required_evidence 为空")
    if not str(it.get("evidence", "")):
        errs.append(f"to_confirm[{i}] evidence 为空")
    if "未读取行情" not in str(it.get("evidence", "")):
        errs.append(f"to_confirm[{i}].evidence 缺 未读取行情")
    rid = it.get("rule_id")
    if rid is None:
        if it.get("citations") != []:
            errs.append(f"to_confirm[{i}] rule_id=null 但 citations 非空")
        if it.get("rule_note") != "记录层无法验证（非规则判定）":
            errs.append(f"to_confirm[{i}] rule_note 不符: {it.get('rule_note')!r}")
    else:
        if it.get("rule_note") is not None:
            errs.append(f"to_confirm[{i}] rule_id 非 null 时 rule_note 应为 null")
        cs = it.get("citations") or []
        if len(cs) != 2 or not all(cit_ok(c, rr.get(rid, {}).get("citations", [])) for c in cs):
            errs.append(f"to_confirm[{i}] citations 应为 rubric 前 2 条子集")
        if it.get("required_evidence") != rr.get(rid, {}).get("required_evidence"):
            errs.append(f"to_confirm[{i}] required_evidence 与 rubric 不一致")
for i in range(9):
    if i >= len(tc) or i >= len(un):
        break
    a, b = tc[i], un[i]
    if a.get("item") != b.get("item"):
        errs.append(f"to_confirm[{i}].item 应与 unverifiable[{i}].item 一致")
    if a.get("required_evidence") != b.get("required_evidence"):
        errs.append(f"to_confirm[{i}].required_evidence 应对齐 unverifiable[{i}]")
    if a.get("rule_id") is not None or a.get("evidence_level") != "unverifiable":
        errs.append(f"to_confirm[{i}] 应为 rule_id=null / evidence_level=unverifiable")
    if a.get("trade_id") is not None:
        errs.append(f"to_confirm[{i}].trade_id 应为 null")
if len(tc) >= 12 and [tc[i].get("rule_id") for i in (9, 10, 11)] != ["REVIEW-1", "REVIEW-3", "REVIEW-4"]:
    errs.append(f"to_confirm[9..11].rule_id: {[tc[i].get('rule_id') for i in (9, 10, 11)]}")
if len(tc) == 18:
    if [x.get("rule_id") for x in tc[12:]] != ["REVIEW-5"] * 6:
        errs.append("to_confirm[12..17] 应为 6 条 REVIEW-5")
    if [x.get("trade_id") for x in tc[12:]] != ["SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006"]:
        errs.append(f"to_confirm[12..17].trade_id: {[x.get('trade_id') for x in tc[12:]]}")
for i in (9, 10, 11):
    if i < len(tc) and tc[i].get("evidence_level") != "unverifiable":
        errs.append(f"to_confirm[{i}].evidence_level 应为 unverifiable")

# ⑧ unverifiable
UK = ["item", "reason", "required_evidence"]
merged_un = " ".join(str(u.get("item", "")) for u in un)
for kw in ["HTF", "DOL", "清扫", "位移", "IFVG", "CISD", "SMT", "PDA", "盘前", "滑点"]:
    if kw not in merged_un:
        errs.append(f"unverifiable 缺关键词 {kw}")
for i, u in enumerate(un):
    if set(u) != set(UK):
        errs.append(f"unverifiable[{i}] 键不符: {sorted(u)}")
    if not str(u.get("item", "")) or not str(u.get("reason", "")) or not str(u.get("required_evidence", "")):
        errs.append(f"unverifiable[{i}] 字段为空")
    if "未读取行情" not in str(u.get("reason", "")):
        errs.append(f"unverifiable[{i}].reason 缺 未读取行情")

# ⑨ next_checklist
nc = R0.get("next_checklist") or []
NK = ["item", "rule_id", "citation", "why"]
if len(nc) != 17:
    errs.append(f"next_checklist 长度 {len(nc)} 应为 17")
for i, it in enumerate(nc):
    if set(it) != set(NK):
        errs.append(f"next_checklist[{i}] 键不符: {sorted(it)}")
        continue
    why = str(it.get("why", ""))
    if "非交易指令" not in why or "仅供复盘" not in why:
        errs.append(f"next_checklist[{i}].why 缺 非交易指令/仅供复盘")
    rid = it.get("rule_id")
    if i < 9:
        if rid is not None or it.get("citation") is not None:
            errs.append(f"next_checklist[{i}] 应为 rule_id=null / citation=null")
    else:
        if rid not in ("REVIEW-2", "REVIEW-4"):
            errs.append(f"next_checklist[{i}].rule_id={rid}")
        elif not cit_ok(it.get("citation"), rr.get(rid, {}).get("citations", [])):
            errs.append(f"next_checklist[{i}].citation 非 rubric 既有引用")
if len(nc) == 17:
    if [x.get("rule_id") for x in nc[9:]] != ["REVIEW-2"] * 3 + ["REVIEW-4"] * 5:
        errs.append(f"next_checklist[9..16].rule_id: {[x.get('rule_id') for x in nc[9:]]}")
    if [str(x.get("item", ""))[:3] for x in nc[9:]] != ["Q1：", "Q2：", "Q3：", "Q4：", "Q5：", "Q6：", "Q7：", "Q8："]:
        errs.append("next_checklist[9..16].item 应以 Q1：..Q8： 开头")

# ⑩ ohlcv_interface
oi = R0.get("ohlcv_interface") or {}
OIK = ["supported", "version", "no_lookahead_required", "adapter_protocol", "visible_bars_function", "notice"]
if set(oi) != set(OIK):
    errs.append(f"ohlcv_interface 键不符: {sorted(oi)}")
if oi.get("supported") is not False or oi.get("version") != "v0.2" or oi.get("no_lookahead_required") is not True:
    errs.append("ohlcv_interface supported/version/no_lookahead_required 不符")
if "get_bars" not in str(oi.get("adapter_protocol", "")):
    errs.append("adapter_protocol 缺 get_bars")
if "visible_bars" not in str(oi.get("visible_bars_function", "")):
    errs.append("visible_bars_function 缺 visible_bars")
nt = str(oi.get("notice", ""))
if "v0.2" not in nt or "防未来函数" not in nt or "as_of" not in nt:
    errs.append("ohlcv_interface.notice 缺 v0.2/防未来函数/as_of")

# ⑪ trades / open_positions 与 parse_ledger 一致
if R0.get("trades") != doc.get("trades"):
    errs.append("报告 trades 与 parse_ledger 不一致")
if R0.get("open_positions") != doc.get("open_positions"):
    errs.append("报告 open_positions 与 parse_ledger 不一致")

# ⑫ period 过滤探针
Rf = review_history(SEED, start="2030-02-01T00:00:00Z", end="2030-02-28T23:59:59Z")
pf = Rf.get("period") or {}
if vlist(Rf.get("trades")) != ["SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006"]:
    errs.append(f"2月过滤 trades: {vlist(Rf.get('trades'))}")
if (pf.get("matched_trades"), pf.get("total_trades"), pf.get("matched_open_positions"), pf.get("total_open_positions")) != (4, 6, 0, 0):
    errs.append(f"2月过滤 period 计数: {pf}")
if pf.get("start") != "2030-02-01T00:00:00Z" or pf.get("end") != "2030-02-28T23:59:59Z":
    errs.append("2月过滤 period start/end 回显不符")
sff = Rf.get("summary") or {}
for k, v in {"trades": 4, "timeline_events": 8, "did_right": 3, "did_wrong": 1, "to_confirm": 16, "r_defined": 3, "r_undefined": 1, "next_checklist": 17, "review_questions": 8, "unverifiable": 9}.items():
    if sff.get(k) != v:
        errs.append(f"2月过滤 summary.{k}={sff.get(k)} 应为 {v}")
if abs(float(sff.get("net_pnl_usd", -1)) - 1550.0) > 1e-9:
    errs.append(f"2月过滤 net_pnl_usd={sff.get('net_pnl_usd')} 应为 1550.0")
if len(Rf.get("timeline") or []) != 8:
    errs.append("2月过滤 timeline 应为 8 条")
if vlist(Rf.get("did_right")) != ["SYN-0003", "SYN-0004", "SYN-0006"]:
    errs.append(f"2月过滤 did_right: {vlist(Rf.get('did_right'))}")
Rb = review_history(SEED, start="2030-01-16T15:10:00Z", end="2030-01-16T15:10:00Z")
if vlist(Rb.get("trades")) != ["SYN-0002"]:
    errs.append(f"闭区间边界应恰命中 SYN-0002: {vlist(Rb.get('trades'))}")
Rs = review_history(SEED, start="2030-02-01T00:00:00Z")
if vlist(Rs.get("trades")) != ["SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006"]:
    errs.append(f"仅 start 过滤: {vlist(Rs.get('trades'))}")
Re_ = review_history(SEED, end="2030-01-31T23:59:59Z")
if vlist(Re_.get("trades")) != ["SYN-0001", "SYN-0002"]:
    errs.append(f"仅 end 过滤: {vlist(Re_.get('trades'))}")
Rz = review_history(SEED, start="2031-01-01T00:00:00Z")
if Rz.get("trades") != [] or Rz.get("timeline") != [] or Rz.get("did_right") != [] or Rz.get("did_wrong") != []:
    errs.append("空期间 trades/timeline/did_right/did_wrong 应为 []")
sz = Rz.get("summary") or {}
for k, v in {"trades": 0, "open_positions": 0, "timeline_events": 0, "did_right": 0, "did_wrong": 0, "to_confirm": 12, "review_questions": 8, "unverifiable": 9, "next_checklist": 17, "r_defined": 0, "r_undefined": 0, "pass": 0, "fail": 0, "unknown": 5, "na": 0}.items():
    if sz.get(k) != v:
        errs.append(f"空期间 summary.{k}={sz.get(k)} 应为 {v}")
if abs(float(sz.get("net_pnl_usd", -1))) > 1e-9:
    errs.append("空期间 summary.net_pnl_usd 应为 0.0")
if len(Rz.get("to_confirm") or []) != 12:
    errs.append(f"空期间 to_confirm 长度 {len(Rz.get('to_confirm') or [])} 应为 12")
if len(Rz.get("next_checklist") or []) != 17 or len(Rz.get("review_questions") or []) != 8 or len(Rz.get("unverifiable") or []) != 9:
    errs.append("空期间 review_questions/unverifiable/next_checklist 应恒为 8/9/17")

# ⑫b 未平仓探针
with tempfile.TemporaryDirectory() as td:
    tdp = pathlib.Path(td)
    op = tdp / "open_probe.csv"
    op.write_text("fill_id,symbol,side,action,time,price,quantity,fee,stop_price\nO1,NQZ30,LONG,OPEN,2030-06-01T14:00:00Z,21000.00,1,0,20990.00\n", encoding="utf-8")
    Ro = review_history(str(op))
    if len(Ro.get("open_positions") or []) != 1:
        errs.append(f"未平仓探针 open_positions={len(Ro.get('open_positions') or [])} 应为 1")
    if Ro.get("trades") != []:
        errs.append(f"未平仓探针 trades 应为 []（得 {len(Ro.get('trades') or [])}）")
    tlo = Ro.get("timeline") or []
    if len(tlo) != 1 or tlo[0].get("event_type") != "open_position" or tlo[0].get("trade_id") is not None:
        errs.append("未平仓探针 timeline 应为 1 条 open_position 且 trade_id=null")
    tco = Ro.get("to_confirm") or []
    if len(tco) != 13:
        errs.append(f"未平仓探针 to_confirm={len(tco)} 应为 13")
    if tco and (tco[-1].get("evidence_level") != "recorded" or tco[-1].get("rule_id") is not None):
        errs.append("未平仓探针 to_confirm 末项应为 recorded / rule_id=null")
    so = Ro.get("summary") or {}
    for k, v in {"trades": 0, "open_positions": 1, "timeline_events": 1, "did_right": 0, "did_wrong": 0, "to_confirm": 13, "r_defined": 0, "r_undefined": 0}.items():
        if so.get(k) != v:
            errs.append(f"未平仓探针 summary.{k}={so.get(k)} 应为 {v}")

# ⑬ 错误码
with tempfile.TemporaryDirectory() as td:
    tdp = pathlib.Path(td)
    badcsv = tdp / "bad.csv"
    badcsv.write_text("foo,bar\n1,2\n", encoding="utf-8")
    try_err("bad_period", lambda: review_history(SEED, start="2030-02-01"))
    try_err("bad_period", lambda: review_history(SEED, end="2030-02-01T00:00:00"))
    try_err("bad_period", lambda: review_history(SEED, start="2030-02-30T00:00:00Z"))
    try_err("bad_period", lambda: review_history(SEED, start="2030-03-01T00:00:00Z", end="2030-02-01T00:00:00Z"))
    try_err("bad_period", lambda: review_history(SEED, start=12345))
    try_err("l2_not_supported", lambda: review_history(SEED, ohlcv=[]))
    try_err("l2_not_supported", lambda: review_history(SEED, ohlcv={"symbol": "NQZ30", "bars": []}))
    try_err("bad_context", lambda: review_history(SEED, context={}))
    try_err("bad_ledger_data", lambda: review_history({"trades": "x"}))
    try_err("bad_ledger_data", lambda: review_history([{"trade_id": "X"}]))
    try_err("bad_ledger_data", lambda: review_history(123))
    try:
        review_history(str(tdp / "nope.csv"))
    except LedgerError as ex:
        if ex.code != "file_not_found":
            errs.append(f"不存在路径应为 LedgerError(file_not_found)，得到 {ex.code}")
    except Exception as ex:
        errs.append(f"不存在路径应为 LedgerError(file_not_found)，得到 {type(ex).__name__}")
    else:
        errs.append("不存在路径应抛 LedgerError")
    try:
        review_history(str(badcsv))
    except LedgerError as ex:
        if ex.code != "missing_required_column":
            errs.append(f"缺列 CSV 应为 LedgerError(missing_required_column)，得到 {ex.code}")
    except Exception as ex:
        errs.append(f"缺列 CSV 应为 LedgerError，得到 {type(ex).__name__}")
    else:
        errs.append("缺列 CSV 应抛 LedgerError")
    badrb = tdp / "bad_rubric.json"
    badrb.write_text("{not json", encoding="utf-8")
    try_err("bad_rubric", lambda: review_history(SEED, rubric_path=str(badrb)))
    shortrb = tdp / "short_rubric.json"
    shortrb.write_text(json.dumps({"rules": rub["rules"][:37]}), encoding="utf-8")
    try_err("bad_rubric", lambda: review_history(SEED, rubric_path=str(shortrb)))
    try_err("bad_rubric", lambda: review_history(SEED, rubric_path=str(tdp / "missing_rubric.json")))

    # ⑭ CLI
    oj = tdp / "r.json"
    om = tdp / "r.md"
    rcl = run(["premise_distill.review.history_review", "--ledger", SEED, "--out-json", str(oj), "--out-md", str(om)])
    if rcl.returncode != 0:
        errs.append(f"CLI 正常运行退出 {rcl.returncode}: {(rcl.stderr or '')[:200]}")
    else:
        out = rcl.stdout or ""
        for kw in ["info_level=L0", "trades=6", "did_right=5", "did_wrong=1", "to_confirm=18", "review_questions=8", "unverifiable=9", "next_checklist=17"]:
            if kw not in out:
                errs.append(f"CLI stdout 摘要缺 {kw}")
        if oj.read_text(encoding="utf-8") != json0 + "\n":
            errs.append("CLI --out-json 与规范 JSON 不一致")
        sample = ROOT / "examples/reports/history-review-sample.md"
        if sample.is_file() and om.read_text(encoding="utf-8") != sample.read_text(encoding="utf-8"):
            errs.append("CLI --out-md 与样例不一致")
    rcf = run(["premise_distill.review.history_review", "--ledger", SEED, "--start", "2030-02-01T00:00:00Z", "--end", "2030-02-28T23:59:59Z"])
    if rcf.returncode != 0 or "trades=4" not in (rcf.stdout or ""):
        errs.append(f"CLI --start/--end 过滤失败: rc={rcf.returncode} out={(rcf.stdout or '')[:100]}")
    rcb = run(["premise_distill.review.history_review", "--ledger", str(badcsv)])
    if rcb.returncode != 2 or "ERROR:" not in (rcb.stderr or "") or "missing_required_column" not in (rcb.stderr or ""):
        errs.append(f"CLI 坏 ledger 行为不符: rc={rcb.returncode} err={(rcb.stderr or '')[:200]}")
    rcp = run(["premise_distill.review.history_review", "--ledger", SEED, "--start", "2030-02-01"])
    if rcp.returncode != 2 or "ERROR:" not in (rcp.stderr or "") or "bad_period" not in (rcp.stderr or ""):
        errs.append(f"CLI 坏 period 行为不符: rc={rcp.returncode} err={(rcp.stderr or '')[:200]}")
    rcn = run(["premise_distill.review.history_review", "--ledger", str(tdp / "nope.csv")])
    if rcn.returncode != 2 or "ERROR:" not in (rcn.stderr or "") or "file_not_found" not in (rcn.stderr or ""):
        errs.append(f"CLI 不存在文件行为不符: rc={rcn.returncode} err={(rcn.stderr or '')[:200]}")

if errs:
    print("AC2 FAIL 复盘报告契约")
    for e in errs:
        print("ERR AC2:", e)
    sys.exit(1)
print("AC2 PASS 顶层 20 键/L0 声明/summary/时间线/规则对照/做对·做错·待确认/期间过滤/三输入/错误码/CLI 全部通过")
PY

# ===== C3: 复盘问题 §10.1 / §10.2 对照与引用子集 =====
python3 - <<'PY' || RC=1
import json, os, pathlib, sys

ROOT = pathlib.Path.cwd()
errs = []
from premise_distill.review import render_history_markdown, review_history

rub = json.loads(pathlib.Path("knowledge/rules/a-plus-rubric.json").read_text(encoding="utf-8"))
rr = {r["rule_id"]: r for r in rub["rules"]}
manifest = json.loads(pathlib.Path("knowledge/source_manifest.json").read_text(encoding="utf-8"))
sources = {s["source_id"]: s for s in manifest.get("sources", [])}
missing = {m.get("source_id") for m in manifest.get("missing", [])}
CIT = ("source_id", "file", "locator", "quote")


def cit_eq(a, b):
    return isinstance(a, dict) and all(a.get(k) == b.get(k) for k in CIT)


R = review_history("evals/seed/synthetic_ledger.csv")
md = render_history_markdown(R)
qs = R.get("review_questions") or []
if [q.get("question_id") for q in qs] != [f"Q{i}" for i in range(1, 9)]:
    errs.append(f"review_questions question_id: {[q.get('question_id') for q in qs]}")
QK = ["question_id", "section", "question", "source_rule_ids", "citations", "status", "evidence_level", "needs"]
kw_map = {
    "Q1": ["高周期前提", "路径"],
    "Q2": ["系统内", "系统外", "为何发生"],
    "Q3": ["三种情景"],
    "Q4": ["大周期", "偏见"],
    "Q5": ["小周期"],
    "Q6": ["位置入场"],
    "Q7": ["止损理由", "问题出在哪里"],
    "Q8": ["情绪", "改进"],
}
quote_map = {
    "Q1": ["上周的高周期前提是什么？"],
    "Q2": ["哪些交易是系统内？哪些是系统外？"],
    "Q3": ["下周的三种情景是什么？"],
    "Q4": ["大周期分析：偏见是怎么建立的？"],
    "Q5": ["你是如何把它运用到小周期里面去的"],
    "Q6": ["为什么在这个位置入场？"],
    "Q7": ["你都不可能只是只是写着一两句话的"],
    "Q8": ["有没有可以改进的地方", "然后记录一下自己的情绪"],
}
pool_map = {"§10.1": rr["REVIEW-2"]["citations"], "§10.2": rr["REVIEW-4"]["citations"]}
for q in qs:
    qid = q.get("question_id")
    if set(q) != set(QK):
        errs.append(f"{qid} 键不符: {sorted(q)}")
        continue
    exp_sec = "§10.1" if qid in ("Q1", "Q2", "Q3") else "§10.2"
    exp_rule = ["REVIEW-2"] if qid in ("Q1", "Q2", "Q3") else ["REVIEW-4"]
    if q.get("section") != exp_sec:
        errs.append(f"{qid}.section={q.get('section')} 应为 {exp_sec}")
    if q.get("source_rule_ids") != exp_rule:
        errs.append(f"{qid}.source_rule_ids={q.get('source_rule_ids')} 应为 {exp_rule}")
    if q.get("status") != "to_confirm":
        errs.append(f"{qid}.status 应为 to_confirm")
    if q.get("evidence_level") != "unverifiable":
        errs.append(f"{qid}.evidence_level 应为 unverifiable")
    if "补充" not in str(q.get("needs", "")):
        errs.append(f"{qid}.needs 缺 补充")
    qtext = str(q.get("question", ""))
    for kw in kw_map.get(qid, []):
        if kw not in qtext:
            errs.append(f"{qid}.question 缺关键词 {kw}")
    cs = q.get("citations") or []
    if not cs:
        errs.append(f"{qid}.citations 为空")
    pool = pool_map[exp_sec]
    for c in cs:
        if not isinstance(c, dict) or set(c) != set(CIT):
            errs.append(f"{qid} citation 四字段不合法: {c}")
            continue
        if not any(cit_eq(c, p) for p in pool):
            errs.append(f"{qid} citation 非 rubric {exp_rule[0]} 既有引用子集: {c.get('source_id')} {c.get('locator')}")
        sid = c.get("source_id")
        if sid in missing:
            errs.append(f"{qid} 引用落在 missing 源: {sid}")
        if sid not in sources:
            errs.append(f"{qid} source_id 不在 manifest: {sid}")
        elif c.get("file") != pathlib.Path(sources[sid].get("path", "")).name:
            errs.append(f"{qid} citation.file 与 manifest basename 不符: {sid}")
        if not str(c.get("locator", "")).strip():
            errs.append(f"{qid} locator 为空")
        if not str(c.get("quote", "")).strip() or len(str(c.get("quote", ""))) > 120:
            errs.append(f"{qid} quote 为空或超 120 字符")
    for qt in quote_map.get(qid, []):
        if not any(qt in str(c.get("quote", "")) for c in cs if isinstance(c, dict)):
            errs.append(f"{qid} citations 缺冻结 quote: {qt}")
    if qid in ("Q1", "Q2", "Q3") and not any("§10.1" in str(c.get("locator", "")) for c in cs if isinstance(c, dict)):
        errs.append(f"{qid} citations 缺 §10.1 locator")
    if qid in ("Q4", "Q6") and not any("§10.2" in str(c.get("locator", "")) for c in cs if isinstance(c, dict)):
        errs.append(f"{qid} citations 缺 §10.2 locator")

# 报告（rule_comparison + review_questions + next_checklist）引用集合
report_cits = []
for x in R.get("rule_comparison") or []:
    for c in x.get("citations") or []:
        report_cits.append(("rule_comparison:" + str(x.get("rule_id")), c))
for q in qs:
    for c in q.get("citations") or []:
        report_cits.append(("review_questions:" + str(q.get("question_id")), c))
for i, it in enumerate(R.get("next_checklist") or []):
    if it.get("citation") is not None:
        report_cits.append((f"next_checklist[{i}]", it.get("citation")))
if len(report_cits) < 21:
    errs.append(f"报告引用条数过少: {len(report_cits)}")

# JSON / Markdown 覆盖
js = json.dumps(R, ensure_ascii=False)
for kw in ["§10.1", "§10.2"]:
    if kw not in js:
        errs.append(f"报告 JSON 缺 {kw}")
    if kw not in md:
        errs.append(f"报告 Markdown 缺 {kw}")
for kw in ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "REVIEW-2", "REVIEW-4"]:
    if kw not in md:
        errs.append(f"报告 Markdown 缺 {kw}")

# 回源（可选：$XINSHEN_CORPUS_DIR 已导出且为目录）
corpus = os.environ.get("XINSHEN_CORPUS_DIR", "")
if corpus and pathlib.Path(corpus).is_dir():
    from premise_distill.citations import CitationValidator
    cv = CitationValidator("knowledge/source_manifest.json", corpus)
    bad = []
    for where, c in report_cits:
        res = cv.validate(c)
        if res.get("verdict") != "valid" or res.get("reason_code") != "ok":
            bad.append(f"{where}: {res.get('verdict')}/{res.get('reason_code')}")
    if bad:
        errs.append(f"报告引用回源无效 {len(bad)} 条: {bad[:5]}")
    rub_bad = []
    n_rub = 0
    for r in rub["rules"]:
        for c in r.get("citations", []):
            n_rub += 1
            res = cv.validate(c)
            if res.get("verdict") != "valid" or res.get("reason_code") != "ok":
                rub_bad.append(f"{r['rule_id']} {c.get('source_id')} {c.get('locator')}: {res.get('verdict')}/{res.get('reason_code')}")
    if n_rub != 148:
        errs.append(f"rubric 引用总数 {n_rub} != 148")
    if rub_bad:
        errs.append(f"rubric 引用回源无效 {len(rub_bad)}/148: {rub_bad[:5]}")
    print(f"C3 corpus=set 报告引用 {len(report_cits)} 条回源通过；rubric 引用 {n_rub}/148 回源通过")
else:
    print("C3 corpus=unset（以结构+子集校验判定）")

if errs:
    print("AC3 FAIL 复盘问题 §10.1/§10.2 对照")
    for e in errs:
        print("ERR AC3:", e)
    sys.exit(1)
print("AC3 PASS Q1–Q8 覆盖 §10.1/§10.2；source_rule_ids REVIEW-2/REVIEW-4；引用四字段为 rubric 既有引用子集")
PY

# ===== C4: 不反推 / 不倒推与 L0 边界 =====
python3 - <<'PY' || RC=1
import json, pathlib, sys, tempfile

ROOT = pathlib.Path.cwd()
SEED = "evals/seed/synthetic_ledger.csv"
errs = []
from premise_distill.review import render_history_markdown, review_history

R = review_history(SEED)
md = render_history_markdown(R)

# ① rule_comparison 全 unknown / 无 pass/fail；② market_data_read
rc = R.get("rule_comparison") or []
if len(rc) != 5:
    errs.append(f"rule_comparison 长度 {len(rc)} 应为 5")
for x in rc:
    if x.get("status") != "unknown":
        errs.append(f"{x.get('rule_id')}.status={x.get('status')} 应为 unknown")
    if x.get("status") in ("pass", "fail"):
        errs.append(f"{x.get('rule_id')} 出现 pass/fail")
    if x.get("evidence_level") != "unverifiable":
        errs.append(f"{x.get('rule_id')}.evidence_level 应为 unverifiable")
sf = R.get("summary") or {}
if sf.get("pass") != 0 or sf.get("fail") != 0:
    errs.append(f"summary pass/fail 应为 0: {sf.get('pass')}/{sf.get('fail')}")
if R.get("market_data_read") is not False:
    errs.append("market_data_read 应为 false")

# ③ 种子：亏损单不进 did_wrong、盈利单不进 did_wrong；记录层 evidence_level
dr_ids = [x.get("trade_id") for x in (R.get("did_right") or [])]
dw_ids = [x.get("trade_id") for x in (R.get("did_wrong") or [])]
if "SYN-0002" in dw_ids:
    errs.append("亏损单 SYN-0002 不应进入 did_wrong")
for tid in ("SYN-0001", "SYN-0003", "SYN-0004", "SYN-0006"):
    if tid in dw_ids:
        errs.append(f"盈利单 {tid} 不应进入 did_wrong")
for lst, nm in ((R.get("did_right") or [], "did_right"), (R.get("did_wrong") or [], "did_wrong")):
    for it in lst:
        if it.get("evidence_level") not in ("recorded", "computed"):
            errs.append(f"{nm}.evidence_level 非记录层: {it.get('evidence_level')}")
        if "pnl_usd" in it or "r_multiple" in it:
            errs.append(f"{nm} 项不应含 pnl_usd/r_multiple 字段")

# ④ 盈亏翻转对照（同结构 3 笔：T1 止损有效、T2 缺止损、T3 止损在错误侧）
def make_csv(path, sign):
    prof = sign > 0
    exit_px = 20010.0 if prof else 19990.0
    r1 = 1.0 if prof else -1.0
    pnl = 200 if prof else -200
    lines = [
        "trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,pnl_usd,r_multiple",
        f"T1,NQZ30,LONG,2030-07-01T14:00:00Z,20000.00,2030-07-01T14:10:00Z,{exit_px:.2f},1,19990.00,{pnl},{r1}",
        f"T2,NQZ30,LONG,2030-07-02T14:00:00Z,20000.00,2030-07-02T14:10:00Z,{exit_px:.2f},1,,{pnl},",
        f"T3,NQZ30,LONG,2030-07-03T14:00:00Z,20000.00,2030-07-03T14:10:00Z,{exit_px:.2f},1,20010.00,{pnl},",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def cls(Rx):
    return {
        "did_right": [(x.get("item"), x.get("evidence_level")) for x in Rx.get("did_right") or []],
        "did_wrong": [(x.get("item"), x.get("evidence_level")) for x in Rx.get("did_wrong") or []],
        "to_confirm": [(x.get("item"), x.get("trade_id"), x.get("rule_id"), x.get("evidence_level"), x.get("required_evidence")) for x in Rx.get("to_confirm") or []],
    }


with tempfile.TemporaryDirectory() as td:
    tdp = pathlib.Path(td)
    pa, pb = tdp / "win.csv", tdp / "loss.csv"
    make_csv(pa, 1)
    make_csv(pb, -1)
    Rw, Rl = review_history(str(pa)), review_history(str(pb))
    if json.dumps(cls(Rw), ensure_ascii=False, sort_keys=True) != json.dumps(cls(Rl), ensure_ascii=False, sort_keys=True):
        errs.append("盈亏翻转对照：did_right/did_wrong/to_confirm 三类集合不一致")
    for Rx, nm in ((Rw, "盈利版"), (Rl, "亏损版")):
        ids_dr = [x.get("trade_id") for x in Rx.get("did_right") or []]
        ids_dw = [x.get("trade_id") for x in Rx.get("did_wrong") or []]
        if ids_dr != ["T1"]:
            errs.append(f"{nm} did_right 应为 ['T1']，得到 {ids_dr}")
        if ids_dw != ["T2", "T3"]:
            errs.append(f"{nm} did_wrong 应为 ['T2', 'T3']，得到 {ids_dw}")
    if "T1" in [x.get("trade_id") for x in Rl.get("did_wrong") or []]:
        errs.append("止损有效的亏损单 T1 不应进入 did_wrong")
    for bad in ("T2", "T3"):
        if bad in [x.get("trade_id") for x in Rw.get("did_right") or []]:
            errs.append(f"记录缺陷的盈利单 {bad} 不应进入 did_right")

# ⑤ to_confirm 覆盖 9 项无法验证项；⑥ unverifiable 9 项
un = R.get("unverifiable") or []
tc = R.get("to_confirm") or []
if len(un) != 9:
    errs.append(f"unverifiable 长度 {len(un)} 应为 9")
tc_text = " ".join(str(x.get("item", "")) for x in tc[:9])
for kw in ["HTF", "DOL", "清扫", "位移", "IFVG", "CISD", "SMT", "PDA", "盘前", "滑点"]:
    if kw not in tc_text:
        errs.append(f"to_confirm 前 9 项缺关键词 {kw}")
for i, it in enumerate(tc[:9]):
    if not str(it.get("needs", "")) or not str(it.get("required_evidence", "")):
        errs.append(f"to_confirm[{i}] needs/required_evidence 为空")
    if it.get("evidence_level") != "unverifiable":
        errs.append(f"to_confirm[{i}].evidence_level 应为 unverifiable")

# ⑦ 禁用行情方向词（零容忍；以字符串拼接构造词表）
BADDIR = ["行情" + "显示", "走势" + "显示", "应该" + "会", "大概率" + "会", "预计" + "会涨", "预计" + "会跌", "预计" + "上涨", "预计" + "下跌"]
blobs = {"<report-json>": json.dumps(R, ensure_ascii=False), "<report-md>": md}
for f in [
    "src/premise_distill/review/history_review.py",
    "src/premise_distill/review/__init__.py",
    "templates/history-review.md",
    "tests/test_history_review.py",
    "docs/usage/history-review.md",
    "examples/reports/history-review-sample.md",
]:
    p = pathlib.Path(f)
    if p.is_file():
        blobs[f] = p.read_text(encoding="utf-8")
    else:
        errs.append(f"扫描文件缺失: {f}")
for name, text in blobs.items():
    for w in BADDIR:
        if w in text:
            errs.append(f"禁用行情方向词命中 {name}: {w}")

if errs:
    print("AC4 FAIL 不反推/不倒推与 L0 边界")
    for e in errs:
        print("ERR AC4:", e)
    sys.exit(1)
print("AC4 PASS rule_comparison 全 unknown；盈亏翻转三类集合一致；禁用行情方向词 0 命中")
PY

# ===== C5: OHLCV 适配接口与防未来函数骨架 =====
python3 - <<'PY' || RC=1
import inspect, json, pathlib, sys

ROOT = pathlib.Path.cwd()
SEED = "evals/seed/synthetic_ledger.csv"
errs = []
from premise_distill.review import HistoryReviewError, review_history
from premise_distill.review.history_review import OHLCVAdapter, visible_bars


def try_code(code, fn):
    try:
        fn()
    except HistoryReviewError as ex:
        if ex.code != code:
            errs.append(f"期望错误码 {code}，得到 {ex.code}")
    except Exception as ex:
        errs.append(f"期望 HistoryReviewError({code})，得到 {type(ex).__name__}: {ex}")
    else:
        errs.append(f"期望抛 HistoryReviewError({code})，但未抛")


try_code("l2_not_supported", lambda: review_history(SEED, ohlcv=[]))
try_code("l2_not_supported", lambda: review_history(SEED, ohlcv={"symbol": "NQZ30", "bars": []}))
try_code("l2_not_supported", lambda: review_history(SEED, ohlcv=True))
try_code("bad_context", lambda: review_history(SEED, context={}))
try_code("bad_context", lambda: review_history(SEED, context={"notes": "x"}))
try_code("bad_context", lambda: review_history(SEED, context={}, ohlcv=[]))

R = review_history(SEED)
if R.get("market_data_read") is not False:
    errs.append("market_data_read 应为 false")
oi = R.get("ohlcv_interface") or {}
if oi.get("supported") is not False or oi.get("version") != "v0.2" or oi.get("no_lookahead_required") is not True:
    errs.append("ohlcv_interface 核心字段不符")
nt = str(oi.get("notice", ""))
if "v0.2" not in nt or "防未来函数" not in nt or "as_of" not in nt:
    errs.append("ohlcv_interface.notice 缺 v0.2/防未来函数/as_of")

bars = [
    {"timestamp": "2030-03-01T14:00:00Z", "open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 10},
    {"timestamp": "2030-03-01T14:05:00Z", "open": 1.5, "high": 2.5, "low": 1.0, "close": 2.0, "volume": 12},
    {"timestamp": "2030-03-01T14:10:00Z", "open": 2.0, "high": 3.0, "low": 1.5, "close": 2.5, "volume": 15},
]
before = json.dumps(bars, sort_keys=True)
v1 = visible_bars(bars, "2030-03-01T14:05:00Z")
if [b.get("timestamp") for b in v1] != ["2030-03-01T14:00:00Z", "2030-03-01T14:05:00Z"]:
    errs.append(f"visible_bars(14:05) 应返回前 2 根（等号包含），得到 {[b.get('timestamp') for b in v1]}")
if any(str(b.get("timestamp", "")) > "2030-03-01T14:05:00Z" for b in v1):
    errs.append("visible_bars 泄漏未来 bar")
if json.dumps(bars, sort_keys=True) != before:
    errs.append("visible_bars 修改了输入 bars")
if v1 is bars:
    errs.append("visible_bars 应返回新列表")
v2 = visible_bars(bars, "2030-03-01T14:09:59Z")
if len(v2) != 2 or any(str(b["timestamp"]) > "2030-03-01T14:09:59Z" for b in v2):
    errs.append("visible_bars(14:09:59) 应返回 2 根且无未来 bar")
if visible_bars(bars, "2030-03-01T13:59:59Z") != []:
    errs.append("as_of 早于全部 bars 应返回 []")
if visible_bars([], "2030-03-01T14:05:00Z") != []:
    errs.append("空 bars 应返回 []")
if len(visible_bars(bars, "2030-03-01T14:10:00Z")) != 3:
    errs.append("as_of 等于最后一根应返回 3 根")

for bad_args in (
    ("not-a-list", "2030-03-01T14:05:00Z"),
    ([{"open": 1.0}], "2030-03-01T14:05:00Z"),
    ([{"timestamp": "2030-03-01 14:05:00"}], "2030-03-01T14:05:00Z"),
    ([{"timestamp": "2030-02-30T14:05:00Z"}], "2030-03-01T14:05:00Z"),
    (bars, "2030-03-01"),
    (bars, "not-a-time"),
    (bars, 123),
):
    try_code("bad_ohlcv", lambda a=bad_args: visible_bars(a[0], a[1]))

if not getattr(OHLCVAdapter, "_is_protocol", False):
    errs.append("OHLCVAdapter 应为 typing.Protocol")
if not getattr(OHLCVAdapter, "_is_runtime_protocol", False):
    errs.append("OHLCVAdapter 应为 @runtime_checkable")
if not hasattr(OHLCVAdapter, "get_bars"):
    errs.append("OHLCVAdapter 缺 get_bars")
sig = inspect.signature(OHLCVAdapter.get_bars)
params = list(sig.parameters)
if params[:4] != ["self", "symbol", "start", "end"]:
    errs.append(f"get_bars 参数顺序: {params}")
if "as_of" not in sig.parameters or sig.parameters["as_of"].kind != inspect.Parameter.KEYWORD_ONLY:
    errs.append("get_bars 的 as_of 应为 keyword-only")


class StubAdapter:
    def __init__(self, all_bars):
        self._bars = all_bars

    def get_bars(self, symbol, start, end, *, as_of):
        return [b for b in visible_bars(self._bars, as_of) if start <= b["timestamp"] <= end]


stub = StubAdapter(bars)
if not isinstance(stub, OHLCVAdapter):
    errs.append("stub adapter isinstance(OHLCVAdapter) 应为真")
got = stub.get_bars("NQZ30", "2030-03-01T14:00:00Z", "2030-03-01T14:15:00Z", as_of="2030-03-01T14:05:00Z")
if any(str(b["timestamp"]) > "2030-03-01T14:05:00Z" for b in got):
    errs.append("stub adapter 返回了未来 bar")
if [b["timestamp"] for b in got] != ["2030-03-01T14:00:00Z", "2030-03-01T14:05:00Z"]:
    errs.append(f"stub adapter 返回 {[b.get('timestamp') for b in got]}")

if errs:
    print("AC5 FAIL OHLCV 适配接口与防未来函数骨架")
    for e in errs:
        print("ERR AC5:", e)
    sys.exit(1)
print("AC5 PASS l2_not_supported/bad_context 正确；ohlcv_interface v0.2；visible_bars 未来 bar 0 泄漏；OHLCVAdapter 协议与 stub 断言通过")
PY

# ===== C6: Markdown 模板与样例一致 / 首屏 / 确定性 =====
python3 - <<'PY' || RC=1
import json, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path.cwd()
SEED = "evals/seed/synthetic_ledger.csv"
errs = []
from premise_distill.review import HistoryReviewError, render_history_markdown, review_history

R0 = review_history(SEED)
md = render_history_markdown(R0)
TPL = pathlib.Path("templates/history-review.md")
SAMPLE = pathlib.Path("examples/reports/history-review-sample.md")

PH = ["title", "info_level", "market_data_notice", "period_line", "info_level_notice", "disclaimer",
      "summary_line", "period_summary", "timeline_table", "rule_comparison_table",
      "did_right_list", "did_wrong_list", "to_confirm_list", "review_questions",
      "unverifiable_list", "next_checklist", "ohlcv_section"]
if not TPL.is_file():
    errs.append("模板缺失 templates/history-review.md")
else:
    tpl = TPL.read_text(encoding="utf-8")
    found = set(re.findall(r"\{\{([^{}]*)\}\}", tpl))
    unknown = sorted(found - set(PH))
    missing_ph = sorted(set(PH) - found)
    if unknown:
        errs.append(f"模板含未知占位符: {unknown}")
    if missing_ph:
        errs.append(f"模板缺占位符: {missing_ph}")

if not md.endswith("\n"):
    errs.append("渲染输出未以换行结尾")
head20 = "\n".join(md.splitlines()[:20])
for kw in ["信息级别", "L0", "未读取行情", "不构成投资建议", "无法验证项"]:
    if kw not in head20:
        errs.append(f"渲染前 20 行缺 {kw}")

H2 = ["## 期间概览", "## 时间线", "## 规则对照", "## 做对 / 做错 / 待确认",
      "## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）", "## 无法验证项", "## 下次检查表",
      "## OHLCV（v0.2 接口）", "## 免责声明"]
lines = md.splitlines()
pos = []
for h in H2:
    idx = [i for i, ln in enumerate(lines) if ln.strip() == h]
    if not idx:
        errs.append(f"渲染缺二级标题: {h}")
    else:
        pos.append(idx[0])
if len(pos) == len(H2) and pos != sorted(pos):
    errs.append("二级标题顺序不符")
for h in ["### 做对（记录层事实）", "### 做错（记录层缺陷）", "### 待确认（L0 无法验证）"]:
    if not any(ln.strip() == h for ln in lines):
        errs.append(f"渲染缺三级标题: {h}")
for kw in ["SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006",
           "REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5",
           "Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "§10.1", "§10.2", "visible_bars", "v0.2"]:
    if kw not in md:
        errs.append(f"渲染文本缺 {kw}")

tbl_hdr = "| time | event_type | trade_id | symbol | side | price | quantity | stop_price | pnl_usd | r_multiple | note |"
if tbl_hdr not in md:
    errs.append("时间线表头 11 列不符")


def row_for(time_, et, tid):
    for ln in lines:
        if ln.startswith("| ") and f"| {time_} | {et} | {tid} |" in ln:
            return [c.strip() for c in ln.strip().strip("|").split("|")]
    return None


r_en1 = row_for("2030-01-15T14:30:00Z", "entry", "SYN-0001")
r_ex1 = row_for("2030-01-15T14:48:00Z", "exit", "SYN-0001")
r_ex5 = row_for("2030-02-11T15:05:00Z", "exit", "SYN-0005")
if not r_en1 or len(r_en1) != 11:
    errs.append(f"SYN-0001 entry 行缺失或列数不符: {r_en1}")
else:
    if r_en1[5] != "21500.2500" or r_en1[7] != "21490.2500":
        errs.append(f"SYN-0001 entry price/stop 不符: {r_en1[5]}/{r_en1[7]}")
    if r_en1[8] != "—" or r_en1[9] != "—":
        errs.append(f"SYN-0001 entry pnl/r 应渲染为 —: {r_en1[8]}/{r_en1[9]}")
if not r_ex1 or len(r_ex1) != 11:
    errs.append(f"SYN-0001 exit 行缺失或列数不符: {r_ex1}")
else:
    if r_ex1[5] != "21520.2500" or r_ex1[8] != "400.00" or r_ex1[9] != "2.0000":
        errs.append(f"SYN-0001 exit price/pnl/r 不符: {r_ex1[5]}/{r_ex1[8]}/{r_ex1[9]}")
if not r_ex5 or len(r_ex5) != 11:
    errs.append(f"SYN-0005 exit 行缺失或列数不符: {r_ex5}")
else:
    if r_ex5[7] != "—" or r_ex5[9] != "—":
        errs.append(f"SYN-0005 exit stop_price/r_multiple 应渲染为 —（不得反推 R）: {r_ex5[7]}/{r_ex5[9]}")
    if r_ex5[8] != "300.00":
        errs.append(f"SYN-0005 exit pnl 应为 300.00: {r_ex5[8]}")

if not SAMPLE.is_file():
    errs.append("样例缺失 examples/reports/history-review-sample.md")
else:
    stext = SAMPLE.read_text(encoding="utf-8")
    if stext != md:
        errs.append("样例与 render_history_markdown(review_history(seed)) 不逐字节一致")
    if len(stext.splitlines()) < 40:
        errs.append(f"样例行数 {len(stext.splitlines())} < 40")
    for kw in ["未读取行情", "L0", "不构成投资建议", "无法验证", "信息级别", "§10.1", "§10.2", "REVIEW-2", "REVIEW-4", "Q1", "Q8", "OHLCV", "v0.2"] + [f"SYN-000{i}" for i in range(1, 7)]:
        if kw not in stext:
            errs.append(f"样例缺 {kw}")

js = json.dumps(R0, ensure_ascii=False)
for name, text in (("json", js), ("md", md)):
    if "2026-" in text:
        errs.append(f"报告 {name} 含 2026- 时间戳")
    if ("/" + "mnt" + "/") in text or ("/" + "home" + "/") in text or ("C:" + chr(92)) in text:
        errs.append(f"报告 {name} 含本机路径")

with tempfile.TemporaryDirectory() as td:
    tdp = pathlib.Path(td)
    t1 = tdp / "t1.md"
    t1.write_text("X {{info_level}} Y\n", encoding="utf-8")
    out = render_history_markdown(R0, template_path=str(t1))
    if out != "X L0 Y\n":
        errs.append(f"临时模板渲染结果不符: {out!r}")
    t2 = tdp / "t2.md"
    t2.write_text("{{nope_xyz}}\n", encoding="utf-8")
    try:
        render_history_markdown(R0, template_path=str(t2))
        errs.append("未知占位符应抛 template_error")
    except HistoryReviewError as ex:
        if ex.code != "template_error":
            errs.append(f"未知占位符错误码 {ex.code} 应为 template_error")
    try:
        render_history_markdown(R0, template_path=str(tdp / "missing.md"))
        errs.append("模板缺失应抛 template_error")
    except HistoryReviewError as ex:
        if ex.code != "template_error":
            errs.append(f"模板缺失错误码 {ex.code} 应为 template_error")
    try:
        render_history_markdown({})
        errs.append("render_history_markdown({}) 应抛 template_error")
    except HistoryReviewError as ex:
        if ex.code != "template_error":
            errs.append(f"空报告错误码 {ex.code} 应为 template_error")

    R1 = review_history(SEED)
    if json.dumps(R1, ensure_ascii=False, indent=2) != json.dumps(R0, ensure_ascii=False, indent=2):
        errs.append("两次 review_history 规范 JSON 不一致")
    if render_history_markdown(R1) != md:
        errs.append("两次渲染不一致")
    outs = []
    for i in (1, 2):
        oj = tdp / f"o{i}.json"
        om = tdp / f"o{i}.md"
        r = subprocess.run([sys.executable, "-m", "premise_distill.review.history_review", "--ledger", SEED, "--out-json", str(oj), "--out-md", str(om)], capture_output=True, text=True, cwd=str(ROOT))
        if r.returncode != 0:
            errs.append(f"CLI 第 {i} 次退出 {r.returncode}: {(r.stderr or '')[:200]}")
        outs.append((oj.read_bytes() if oj.is_file() else b"", om.read_bytes() if om.is_file() else b""))
    if outs[0] != outs[1]:
        errs.append("CLI 两次 --out-json/--out-md 字节不一致")

if errs:
    print("AC6 FAIL Markdown 模板与样例一致")
    for e in errs:
        print("ERR AC6:", e)
    sys.exit(1)
print("AC6 PASS 17 占位符；9+3 标题；首屏 5 关键词；样例逐字节一致；null 渲染 —；确定性两跑一致")
PY

# ===== C7: 测试与回归 =====
python3 - <<'PY' || RC=1
import os, pathlib, re, subprocess, sys

ROOT = pathlib.Path.cwd()
errs = []
HIST = ["tests/test_history_review.py"]
ORIG = [
    "tests/test_audit_corpus.py", "tests/test_cases_knowledge.py", "tests/test_citations.py",
    "tests/test_cleaning.py", "tests/test_cleaning_ablation.py", "tests/test_email_scan.py",
    "tests/test_entry_review.py", "tests/test_eval_schema.py", "tests/test_ledger_parse.py",
    "tests/test_ledger_xlsx.py", "tests/test_repo_hygiene.py", "tests/test_retrieval.py",
    "tests/test_rules_knowledge.py", "tests/test_seed_evals.py",
]
base_env = {k: v for k, v in os.environ.items() if k != "XINSHEN_CORPUS_DIR"}


def run_pytest(args, env):
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"] + args, capture_output=True, text=True, cwd=str(ROOT), env=env)


def counts(out):
    m = re.search(r"(\d+) passed", out)
    p = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) skipped", out)
    s = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) failed", out)
    f = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) error", out)
    e = int(m.group(1)) if m else 0
    tail = out.strip().splitlines()[-1] if out.strip() else ""
    return p, s, f, e, tail


missing_orig = [f for f in ORIG if not pathlib.Path(f).is_file()]
if missing_orig:
    errs.append(f"原有测试文件缺失: {missing_orig}")
if not pathlib.Path(HIST[0]).is_file():
    errs.append("tests/test_history_review.py 缺失")

r = run_pytest([], base_env)
pa, sa, fa, ea, ta = counts((r.stdout or "") + "\n" + (r.stderr or ""))
if r.returncode != 0 or fa or ea:
    errs.append(f"全量 pytest 失败 rc={r.returncode}: {ta!r}")
if pa < 297:
    errs.append(f"全量 passed={pa} < 297")
if sa != 0:
    errs.append(f"全量 skipped={sa} 应为 0")
print(f"C7 全量: passed={pa} skipped={sa} failed={fa}")

ro = run_pytest(ORIG, base_env)
po, so, fo, eo, to = counts((ro.stdout or "") + "\n" + (ro.stderr or ""))
if ro.returncode != 0 or fo or eo:
    errs.append(f"原有 14 文件 pytest 失败 rc={ro.returncode}: {to!r}")
if po < 282:
    errs.append(f"原有 14 文件 passed={po} < 282")
if so != 0:
    errs.append(f"原有 14 文件 skipped={so} 应为 0")
print(f"C7 原有 14 文件: passed={po} skipped={so} failed={fo}")

rh = run_pytest(HIST, base_env)
ph, sh, fh, eh, th = counts((rh.stdout or "") + "\n" + (rh.stderr or ""))
if rh.returncode != 0 or fh or eh:
    errs.append(f"新测试失败 rc={rh.returncode}: {th!r}")
if ph < 15:
    errs.append(f"新测试 passed={ph} < 15")
if sh != 0:
    errs.append(f"新测试 skipped={sh} 应为 0")
print(f"C7 新测试: passed={ph} skipped={sh} failed={fh}")

henv = dict(base_env)
henv["XINSHEN_CORPUS_DIR"] = "/nonexistent/corpus-placeholder"
rh2 = run_pytest(HIST, henv)
ph2, sh2, fh2, eh2, th2 = counts((rh2.stdout or "") + "\n" + (rh2.stderr or ""))
if rh2.returncode != 0 or fh2 or eh2:
    errs.append(f"hostile env 新测试失败 rc={rh2.returncode}: {th2!r}")
if ph2 < 15:
    errs.append(f"hostile env 新测试 passed={ph2} < 15")
if sh2 != 0:
    errs.append(f"hostile env 新测试 skipped={sh2} 应为 0")
print(f"C7 hostile env: passed={ph2} skipped={sh2} failed={fh2}")

hp = pathlib.Path(HIST[0])
if hp.is_file():
    src = hp.read_text(encoding="utf-8")
    for kw in ["review_history", "render_history_markdown", "HistoryReviewError", "visible_bars", "info_level",
               "rule_comparison", "review_questions", "did_right", "did_wrong", "to_confirm", "§10.1", "§10.2",
               "REVIEW-2", "REVIEW-4", "citations", "l2_not_supported"]:
        if kw not in src:
            errs.append(f"测试文件缺关键字 {kw}")
    if not re.search(r"确定性|determinis", src):
        errs.append("测试文件缺 确定性|determinis")
    if not re.search(r"防未来函数|未来函数|lookahead|as_of", src):
        errs.append("测试文件缺 防未来函数|未来函数|lookahead|as_of")

if errs:
    print("AC7 FAIL 测试与回归")
    for e in errs:
        print("ERR AC7:", e)
    sys.exit(1)
print("AC7 PASS 全量 ≥297；原有 ≥282；新测试 ≥15 且 hostile env 通过；0 skipped；关键字覆盖")
PY

# ===== C8: 文档与合规 =====
python3 - <<'PY' || RC=1
import json, pathlib, re, sys

ROOT = pathlib.Path.cwd()
errs = []
AT = chr(64)
SLASH = "/"

usage_p = pathlib.Path("docs/usage/history-review.md")
if not usage_p.is_file():
    errs.append("缺失 docs/usage/history-review.md")
else:
    ut = usage_p.read_text(encoding="utf-8")
    ulines = ut.splitlines()
    if len(ulines) < 40:
        errs.append(f"usage 行数 {len(ulines)} < 40")
    for h in ["用法", "输入", "报告结构", "L0 边界与无法验证项", "OHLCV 适配接口（v0.2）", "限制", "复现命令"]:
        if not any(ln.strip() == f"## {h}" for ln in ulines):
            errs.append(f"usage 缺二级标题 ## {h}")
    for kw in ["不构成投资建议", "未读取行情", "L0", "review_history", "render_history_markdown", "parse_ledger", "§10.1", "§10.2", "REVIEW-2", "REVIEW-4", "OHLCV", "防未来函数", "XINSHEN_CORPUS_DIR", "无法验证", "visible_bars", "HistoryReviewError", "l2_not_supported", "timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm", "review_questions", "next_checklist", "unverifiable", "period"]:
        if kw not in ut:
            errs.append(f"usage 缺关键词 {kw}")

sp = pathlib.Path("examples/reports/history-review-sample.md")
if not sp.is_file():
    errs.append("缺失样例 examples/reports/history-review-sample.md")
else:
    st = sp.read_text(encoding="utf-8")
    if len(st.splitlines()) < 40:
        errs.append(f"样例行数 {len(st.splitlines())} < 40")
    for kw in ["不构成投资建议", "未读取行情", "信息级别", "L0", "无法验证", "§10.1", "§10.2", "REVIEW-2", "REVIEW-4", "OHLCV", "v0.2"] + [f"SYN-000{i}" for i in range(1, 7)]:
        if kw not in st:
            errs.append(f"样例缺关键词 {kw}")

DIRS = ["src", "scripts", "config", "templates", "docs/usage", "examples/reports", "evals/results", "evals/seed", "tests", "knowledge/rules"]
EXT = {".md", ".txt", ".json", ".jsonl", ".py", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".csv"}
files = []
for d in DIRS:
    p = pathlib.Path(d)
    if p.is_dir():
        files += [q for q in p.rglob("*") if q.is_file() and q.suffix.lower() in EXT]
if pathlib.Path("knowledge/terminology.md").is_file():
    files.append(pathlib.Path("knowledge/terminology.md"))
files = sorted(set(files))

PP = SLASH + "mnt" + SLASH + "e" + SLASH
HOME = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/")
WIN = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


def email_ok(s):
    return s == "git" + AT + "github.com" or s.endswith(AT + "users.noreply.github.com")


CRED = re.compile("|".join(["gh" + "p_[A-Za-z0-9]{20,}", "gh" + "o_[A-Za-z0-9]{20,}", "gith" + "ub_pat_[A-Za-z0-9_]{20,}", "s" + "k-[A-Za-z0-9]{20,}", "AK" + "IA[0-9A-Z]{16}", "-----BE" + "GIN [A-Z ]*PRIV" + "ATE KEY-----", "x" + "ox[abprs]-[A-Za-z0-9\\\\-]{10,}"]))
XSEC = re.compile("xsec_" + "token" + r"[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{10,}")
PROMISSORY = ["稳" + "赚", "保证" + "胜率", "保证" + "收益", "必" + "赚", "包" + "赚", "躺" + "赚", "稳" + "赢", "荐" + "股", "保本" + "保收益"]
MARK = re.compile(r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收")
BADDIR = ["行情" + "显示", "走势" + "显示", "应该" + "会", "大概率" + "会", "预计" + "会涨", "预计" + "会跌", "预计" + "上涨", "预计" + "下跌"]


def json_units(t):
    try:
        d = json.loads(t)
    except Exception:
        return [t]
    if isinstance(d, dict):
        lists = [k for k, v in d.items() if isinstance(v, list) and v and all(isinstance(x, dict) for x in v)]
        if lists:
            us = []
            for k in lists:
                us += [json.dumps(x, ensure_ascii=False) for x in d[k]]
            us.append(json.dumps({k: v for k, v in d.items() if k not in lists}, ensure_ascii=False))
            return us
    return [json.dumps(d, ensure_ascii=False)]


viol = []
for f in files:
    try:
        text = f.read_text(encoding="utf-8", errors="replace")
    except Exception as ex:
        viol.append(f"{f}: 读取失败 {ex}")
        continue
    if PP in text or HOME.search(text) or WIN.search(text):
        viol.append(f"{f}: 本机路径")
    for m in EMAIL.finditer(text):
        if not email_ok(m.group(0)):
            viol.append(f"{f}: 个人邮箱 {m.group(0)}")
    if CRED.search(text):
        viol.append(f"{f}: 凭据/私钥形状")
    if XSEC.search(text):
        viol.append(f"{f}: xsec_token 取值")
    lines = text.splitlines()
    if f.suffix.lower() == ".json":
        for u in json_units(text):
            if not MARK.search(u):
                for w in PROMISSORY:
                    if w in u:
                        viol.append(f"{f}: 收益承诺词 {w}")
    else:
        for i, ln in enumerate(lines):
            ctx = "\n".join(lines[max(0, i - 1):i + 2])
            if not MARK.search(ctx):
                for w in PROMISSORY:
                    if w in ln:
                        viol.append(f"{f}:{i + 1}: 收益承诺词 {w}")
    for i, ln in enumerate(lines):
        for w in BADDIR:
            if w in ln:
                viol.append(f"{f}:{i + 1}: 禁用行情方向词 {w}")

NEW = ["src/premise_distill/review/history_review.py", "src/premise_distill/review/__init__.py", "templates/history-review.md",
       "docs/usage/history-review.md", "examples/reports/history-review-sample.md", "tests/test_history_review.py"]
SYS = re.compile("Keyshotvv|温温")
SYSOK = re.compile("禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系")
iso = []
for f in NEW:
    p = pathlib.Path(f)
    if not p.is_file():
        continue
    ls = p.read_text(encoding="utf-8").splitlines()
    for i, ln in enumerate(ls):
        if SYS.search(ln):
            ctx = "\n".join(ls[max(0, i - 1):i + 2])
            if not SYSOK.search(ctx):
                iso.append(f"{f}:{i + 1}: {ln.strip()[:60]}")

if errs or viol or iso:
    print(f"AC8 FAIL 文档与合规（errs={len(errs)} viol={len(viol)} iso={len(iso)}，扫描 {len(files)} 文件）")
    for v in errs[:40]:
        print("ERR AC8:", v)
    for v in viol[:40]:
        print("ERR AC8:", v)
    for v in iso[:20]:
        print("ERR AC8:", v)
    sys.exit(1)
print(f"AC8 PASS usage/样例 达标；公开合规扫描 {len(files)} 文件 0 违规；体系隔离 0 违规")
PY

# ===== C9: QA 与审校证据 =====
python3 - <<'PY' || RC=1
import pathlib, re, subprocess, sys

ROOT = pathlib.Path.cwd()
errs = []
PREFIX = "ITER-20261229-06-history-review"


def norm(s):
    return re.sub(r"[*_`]", "", s)


plan = pathlib.Path(f"docs/testing/{PREFIX}-test-plan.md")
report = pathlib.Path(f"docs/testing/{PREFIX}-test-report.md")
raw = pathlib.Path(f"docs/testing/{PREFIX}-raw")
if not plan.is_file():
    errs.append(f"缺 QA 测试计划 {plan}")
else:
    t = plan.read_text(encoding="utf-8")
    if len(t.splitlines()) < 20:
        errs.append("QA 测试计划 < 20 行")
    if "AC1" not in t:
        errs.append("QA 测试计划缺 AC1")
if not report.is_file():
    errs.append(f"缺 QA 测试报告 {report}")
else:
    t = report.read_text(encoding="utf-8")
    if len(t.splitlines()) < 20:
        errs.append("QA 测试报告 < 20 行")
    if "通过" not in t:
        errs.append("QA 测试报告缺 通过")
    for i in range(1, 10):
        if f"AC{i}" not in t:
            errs.append(f"QA 测试报告缺 AC{i}")
if not raw.is_dir() or not any(p.is_file() for p in raw.rglob("*")):
    errs.append(f"缺 QA 原始输出目录或为空 {raw}")


def check_review(path, label, extra_kw):
    p = pathlib.Path(path)
    if not p.is_file():
        errs.append(f"缺审校报告 {path}")
        return
    text = p.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) < 20:
        errs.append(f"{label} 审校报告 < 20 行")
    hits = [i for i, ln in enumerate(lines) if "最终结论" in ln]
    if not hits:
        errs.append(f"{label} 审校报告无「最终结论」行")
        return
    final = norm("\n".join(lines[hits[-1]:]))
    if "通过" not in final:
        errs.append(f"{label} 最终结论段缺「通过」")
    if "不通过" in final:
        errs.append(f"{label} 最终结论段出现「不通过」")
    if not re.search(r"驳回\s*[:：]\s*0", final):
        errs.append(f"{label} 最终结论段缺 驳回：0")
    whole = norm(text)
    if re.search(r"最终结论\s*[:：]\s*不通过", whole):
        errs.append(f"{label} 全文出现 最终结论：不通过")
    if re.search(r"驳回\s*[:：]\s*[1-9]", whole):
        errs.append(f"{label} 全文出现非零 驳回：N")
    for alts in extra_kw:
        if not any(a in text for a in alts):
            errs.append(f"{label} 审校报告缺关键词 {alts}")


check_review(f"docs/reviews/{PREFIX}-domain-review.md", "领域", [["L0"], ["无法验证", "unverifiable"], ["REVIEW-2"], ["REVIEW-4"], ["防未来函数", "visible_bars", "as_of"], ["倒推"]])
check_review(f"docs/reviews/{PREFIX}-compliance-review.md", "合规", [["引用"], ["合规"]])

ls = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True, cwd=str(ROOT))
files = {ln.strip() for ln in (ls.stdout or "").splitlines() if ln.strip()}
need = [
    "src/premise_distill/review/history_review.py", "src/premise_distill/review/__init__.py",
    "templates/history-review.md", "tests/test_history_review.py", "docs/usage/history-review.md",
    "examples/reports/history-review-sample.md",
    f"docs/testing/{PREFIX}-test-plan.md", f"docs/testing/{PREFIX}-test-report.md",
    f"docs/reviews/{PREFIX}-domain-review.md", f"docs/reviews/{PREFIX}-compliance-review.md",
]
for p in need:
    if p not in files:
        errs.append(f"不在待提交文件集合: {p}")
if not any(f.startswith(f"docs/testing/{PREFIX}-raw/") for f in files):
    errs.append("待提交文件集合缺 QA raw 目录文件")

if errs:
    print("AC9 FAIL QA 与审校证据")
    for e in errs:
        print("ERR AC9:", e)
    sys.exit(1)
print("AC9 PASS QA 计划/报告/raw 齐备；领域与合规审校最终结论 通过/驳回：0；证据均在待提交集合")
PY

echo "== 汇总 =="
if [ "$RC" -eq 0 ]; then
  echo "ALL CHECKS PASS (AC1-AC9)"
else
  echo "SOME CHECKS FAILED (RC=$RC)"
fi
exit "$RC"
```

## 6. 验收方法

- **责任链**：构建自测（`build-history-iter6` / `build-docs-iter6`，仅 smoke）→ QA `qa-iter6` 独立执行 §5.1：测试计划 / 报告 / C1–C9 原始输出落盘到 `docs/testing/ITER-20261229-06-history-review-test-plan.md`、`docs/testing/ITER-20261229-06-history-review-test-report.md` 与 `docs/testing/ITER-20261229-06-history-review-raw/`（C1–C8 在构建、模板、文档与样例完成后先跑；C9 的 QA/审校证据检查在 QA 报告与两份审校报告落盘后终态复跑；QA 不代签审校）→ 领域审校 `domain-review-iter6` 独立核对 L0 边界（无行情判断、不以盈亏倒推做对/做错、主观项不自动 pass）、复盘问题结构与《课本》§10.1/§10.2 及规则库一致、引用语义正确、OHLCV 防未来函数骨架合理，写 `docs/reviews/ITER-20261229-06-history-review-domain-review.md` → 合规审校 `compliance-review-iter6` 独立复核每条引用为规则库既有引用子集且可回源、无编造、引文预算、无本机路径/邮箱/凭据/禁用收益承诺词/禁用行情方向词、合成数据无隐私、`git ls-files` 与待提交集合合规，写 `docs/reviews/ITER-20261229-06-history-review-compliance-review.md` → Leader `team-lead` 按本文件 v1.0 逐条终验并写入 `docs/iterations/ITER-20261229-06-history-review.md`。Leader 不代签 QA 或审校结论。
- **审校报告格式（C9 机检口径，须遵守）**：
  - 两份审校报告均 ≥20 行，须有且仅有一个「最终结论」节且位于文末：从其最后一行含「最终结论」字样起到文末为最终结论段；该段须写明 `最终结论：通过` 与 `驳回：0`（正则 `驳回\s*[:：]\s*0`），**该段内不得出现「不通过」字样**（机检会先去除 markdown 的 `*`、`_`、反引号再判定，故粗体 `**最终结论：通过**` 可被识别，但 `最终结论：**不通过**` 同样会被识别为不通过）；
  - 全文任何位置不得出现 `最终结论：不通过`（含加粗/反引号变体），也不得出现非零 `驳回：N`（`[1-9]`）——若报告保留了初审/复审历史记录，阻塞项用「阻塞项 N 条」表述，不要写「驳回：N」，历史回顾文字放在最终结论段之前；
  - 领域审校报告全文须出现 `L0`、`无法验证` 或 `unverifiable`、`REVIEW-2`、`REVIEW-4`、`防未来函数`/`visible_bars`/`as_of`、`倒推`（逐项核对信息级别边界、复盘问题结构与课本 §10.1/§10.2 对照、OHLCV 防未来函数骨架、不按盈亏倒推）；
  - 合规审校报告全文须出现 `引用` 与 `合规`；
  - QA 测试计划 ≥20 行且含 `AC1`；QA 测试报告 ≥20 行、含「通过」与 `AC1`…`AC9`；原始日志目录至少 1 个文件。证据未落盘时 C9 输出 FAIL。
- **判定规则**：单条 AC 内全部子检查满足才算通过，任一子项不满足即不通过；阈值以本文件 v1.0 为准，不得口头放宽或跳项；证据须为落盘文件或命令原始输出；独立审校记录留痕 `docs/reviews/`。AC1–AC7 的检查只读仓库文件、不依赖 `$XINSHEN_CORPUS_DIR`（C3 在该变量存在且为目录时额外回源校验报告引用与规则库既有引用）；AC7 的 pytest 检查在 `env -u XINSHEN_CORPUS_DIR` 与 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下均须通过。C8 合规扫描对磁盘目录执行（不依赖提交状态）；`docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/testing/` 与 `knowledge/source_manifest.json` 不在本机路径/禁用词扫描范围。
- **数据口径**：所有数字（交易笔数、R、pnl、fees、summary 计数、`did_right`/`did_wrong`/`to_confirm` 条数、复盘问题与引用条数）以脚本实测为准；`evals/seed/synthetic_ledger.csv` 与 `evals/seed/record_review_case.json` 的期望（SYN-0001 R=2.0/pnl=400、SYN-0002 R=-1.0/pnl=-200、SYN-0003 R=3.0/pnl=1200、SYN-0004 R=0.0/pnl=0、SYN-0005 R=null/pnl=300、SYN-0006 R=2.5/pnl=50；缺止损不得反推；必须声明未读取行情并列出无法验证项）必须同时体现在报告 JSON、Markdown 与 `examples/reports/history-review-sample.md` 中；产物对同一指标不一致即不通过。`did_right`/`did_wrong`/`to_confirm` 的判定只依据本文件 §4.5 冻结表，不以盈亏或 R 倒推。
- **复审触发**：AC 本身缺陷（不可判定 / 矛盾）由审校提出，需求/产品角色发布新版本（如 v1.1）并登记 §7 后全量复审；公开仓库出现真实交割单 / 原始语料全文 / 隐私 / 凭据 / 收益承诺表述 / 行情方向性判断时立即中止验收并记入迭代记录。
- **与用户确认**：依用户 2026-12-29「按整个开发计划连续开发」授权推进；Iteration 6 计划中「提供 1–3 笔首批复盘交易/区间」为可选人工输入（未提供时以合成 `evals/seed/synthetic_ledger.csv` 与测试内 `tmp_path` 合成输入为准，随最终汇报列出）。

## 7. 变更记录

| 版本 | 日期 | 修改人角色 | 变更内容 | 原因 |
|---|---|---|---|---|
| v1.0 | 2026-12-29 | `req-author-iter6`（需求/产品） | 首次冻结 AC1–AC9 及检查命令 C1–C9；冻结 `history_review` 公开 API（`review_history`/`render_history_markdown`/`HistoryReviewError`/`visible_bars`/`OHLCVAdapter`）与 CLI、7 个错误码与校验顺序、期间过滤（`entry_time` 闭区间）、报告顶层 20 键与 `summary` 18 键、冻结文本、`timeline` 11 键事件与排序、`rule_comparison`（REVIEW-1..5）11 键与 L0 判定表、`did_right`/`did_wrong` 记录层判定表（不以盈亏倒推、翻转对照）、`to_confirm` 9 键与固定 18 项构成、`review_questions` Q1–Q8（《课本》§10.1 三问 / §10.2 最低要求，冻结引用子集）、`unverifiable` 9 项、`next_checklist` 17 项、OHLCV 适配接口与 `visible_bars` 防未来函数、`templates/history-review.md` 17 占位符与 9 个二级章节、测试/文档/样例要求、QA/审校证据与 C9 最终结论严格判定（含 markdown 粗体归一化与「不通过」子串排除） | 立项 `ITER-20261229-06-history-review`；依据 `docs/development-plan.md` v0.4 §1、§2、§3、§5 Iteration 6、§6 与 `docs/iterations/ITER-20261229-06-history-review.md`；吸收 Iteration 5 C9「审校结论子串误判」教训并加固粗体变体匹配；冻结「禁用行情方向词」零容忍词表 |
