# REQ-20261229-10：Iteration 10 — 历史复盘 L2（读取本地 OHLCV 行情）（`ITER-20261229-10-history-review-l2`）

- 需求 ID：`REQ-20261229-10-history-review-l2` ｜ 所属迭代：`ITER-20261229-10-history-review-l2`（代码 / 评测 / 文档迭代；分支 `iter/ITER-20261229-10-history-review-l2`，基于 main `6ee2dcf`）｜ 日期：2026-12-29
- 作者：需求/产品角色 `req-author-iter10`（独立于 Leader 与构建，不写实现）｜ 独立测试 / QA：`qa-iter10` ｜ 独立审校：领域审校 `domain-review-iter10`、引用/合规审校 `compliance-review-iter10`
- 状态：**AC 已冻结 v1.2**（v1.1 → v1.2：修正检查块 C7 2 处自身缺陷——`c7_eval` 调用 `evals/run_all.py --check` 缺 `--suite all`（`--suite` 为 argparse 必填）导致 rc=2；`files_scanned` 数字正则只认 `files_scanned=<n>` 漏掉第 149 行 `` `files_scanned` 138 `` 记号 → 放宽为 `files_scanned(?:=|\x60\s+)(\d+)` 并补 138 双记号残留断言；同步 AC7 与 §4.7/§1/路线决定 7 表述；其余不变。v1.0 → v1.1：仅修正冻结检查块 3 处自身缺陷——C3 `c3_parse` 别名/BOM 探针数据行列序、C3 `c3_import_order` 在 `except` 外引用 `e`、C7 顶层 `def test_` 基线数 50 → 31。见 §7）
- 依据：`docs/development-plan.md` v0.5 §1、§2（信息级别 L2：记录 + OHLCV）、§5 阶段四 Iteration 10、§9（用户 2026-12-29 确认与本地行情样例格式）、§10（L2 风险行）；`docs/iterations/ITER-20261229-10-history-review-l2.md`；`docs/requirements/REQ-20261229-06-history-review.md` v1.0（L0 报告契约、`OHLCVAdapter` 协议、`visible_bars`、`l2_not_supported`、`ohlcv_interface`）；`src/premise_distill/review/history_review.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md`；`knowledge/rules/a-plus-rubric.json`；`evals/run_all.py`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`；`tests/test_repo_hygiene.py`、`tests/test_email_scan.py`、`tests/test_release_docs.py`、`tests/test_eval_full.py`。
- 冻结约束：本文件冻结 AC1–AC9 及检查命令 C1–C9；未按 §7 发布新版前不得改 AC。构建角色按本文件实现与自测；QA 独立执行 §5.1；Leader 按 QA 报告 + 审校意见终验。
- 关键路线决定：
  1. **L0 不动、L2 叠加**：`review_history(..., ohlcv=None)` 的输出与 v0.1.0 逐字节一致（20 个顶层键、冻结文本、`ohlcv_interface.supported=false`、`market_data_read=false`、样例 158 行）；传入 `ohlcv=<适配器>` 时输出 L2 报告：21 个顶层键（20 个 L0 键同序 + 末尾追加 `market_data`）、`info_level="L2"`、`market_data_read=true`、L2 文本；`summary`/`period`/`rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`review_questions`/`next_checklist`/`unverifiable`/`timeline`/`trades`/`open_positions` 与同输入 L0 报告**逐字节相同**（不重分类、不按盈亏或行情倒推）。
  2. **`ohlcv` 入参口径**：`None` → L0；满足 `OHLCVAdapter` 协议（且 `get_bars` 可调用）的对象 → L2；其余任何非 `None` 值（`[]`、dict、`True`、`"csv"`、数字等）→ `HistoryReviewError(code="bad_ohlcv")`。`l2_not_supported` 仅作为历史/保留错误码写入文档与枚举，**不再抛出**。校验顺序冻结：① `context` → `bad_context` ② `ohlcv` 类型 → `bad_ohlcv` ③ rubric → `bad_rubric` ④ period → `bad_period` ⑤ ledger → `bad_ledger_data`/`LedgerError` ⑥ L2 适配器读取与特征组装 → `bad_ohlcv`（适配器/行情数据）/`bad_ledger_data`（L2 才检查的 fills 结构）。
  3. **防未来函数**：所有行情读取一律经 `visible_bars(bars, as_of)` 截断（`timestamp <= as_of`）；已平仓交易 `as_of = exit_time`（查询 `start=floor_min(entry_time)`、`end=as_of`）；未平仓持仓以 `start=floor_min(entry_time)`、`end=as_of=9999-12-31T23:59:59Z` 查询，`as_of` 取 `[floor_min(entry_time), 数据末]` 最后一根可见 bar 的 timestamp（无 bar 则 `as_of=null`）。适配器返回的 `timestamp > as_of` 的未来 bar **被过滤而非报错**（leaky adapter 探针：忽略 `as_of` 全量返回的适配器与正常适配器产生完全相同的 `market_data`）；截断探针：篡改/删除/追加 `as_of` 之后的 bar 不改变该笔任何输出。
  4. **行情特征只做工程实现、不倒推**：`market_data.label="engineering_implementation"`，每个特征带 `not_rule_citation` 冻结文本；不是规则判定、不是小新神原文引用；不新增/改写 `knowledge/rules/a-plus-rubric.json` 的任何引用；不输出 A+/A-/B 档位、方向判断、交易指令；`did_right`/`did_wrong`/`rule_comparison`/`to_confirm` 不因行情特征改为 `pass`/`fail`。
  5. **CSV 适配器只认格式、不认真实数据**：`CsvOHLCVAdapter` 仅用标准库 `csv` 解析本地文件；用户样例的列格式（`ts_event,open,high,low,close,volume`、UTC、1m bar 起始、未复权连续合约、缺口）只冻结为**格式口径**；仓库只用 2030 年合成 fixtures，不复制任何真实行情行、不含真实交割单、不写本机路径。
  6. **零新依赖**：仅 Python 标准库 + `premise_distill`；`pyproject.toml`、`.github/workflows/ci.yml`、`src/premise_distill/review/entry_review.py`、`evals/run_all.py`、`evals/seed/`、`knowledge/rules/a-plus-rubric.json`、`skills/`、`scripts/`、`src/premise_distill/ledger/` 不改；非发布迭代：不改版本号、不建 tag、不改 `ci.yml`。
  7. **评测结果刷新（非发布迭代的必要同步）**：合规套件的 `files_scanned` 随新增被扫描文件（`src`/`templates`/`tests`/`examples` 下共 7 个新文件，138 → 145）变化；既有测试 `tests/test_eval_full.py::test_suite_all_out_matches_committed` 与 `test_check_on_committed_passes` 要求 `evals/results/v0.1.0.json` 与新鲜 `--suite all --out` 逐字节一致。因此本迭代必须用真实 runner 重新生成 `evals/results/v0.1.0.json`（只允许 `suites.compliance.metrics.files_scanned` 变化，其余字段与 main 版相等），并同步 `docs/evals/eval-report-v0.1.md` 中 3 处 `files_scanned` 数字（2 处 `files_scanned=` + 1 处 `` `files_scanned` `` 记号，保持原记号形式）；不动 `ci.yml` 的 `cmp` 门禁。
  8. **既有测试最小授权修改**：`tests/test_history_review.py` 仅允许 3 处断言替换（删 3 行 + 增 3 行）——2 处 `assert excinfo.value.code == "l2_not_supported"`（第 861、869 行）改为 `assert excinfo.value.code == "bad_ohlcv"`，1 处 `assert "--ohlcv" not in help_result.stdout`（第 1252 行）改为 `assert "--ohlcv" in help_result.stdout`；pytest 用例数保持 50（顶层 `def test_` 31 个与 main 一致；50 个用例含 `@pytest.mark.parametrize` 展开；来源：main 上 `grep -c '^def test_' tests/test_history_review.py` = 31）。其余既有测试文件不改。
  9. **`review/__init__.py` 增量导出**：既有 `pkg.__all__` 恰 6 个名字与 `__dir__()` 不变；新增惰性 `__getattr__` 分支导出 `CsvOHLCVAdapter`（来自 `review.ohlcv`）、`visible_bars` 与 `OHLCVAdapter`（来自 `review.history_review`）。
  10. **`CHANGELOG.md` `[Unreleased]`**：新增 L2 的 `### Added` 条目（不含 `ITER-` token、不写版本号/日期），并在 `### Changed` 保留 `- （暂无）`，以满足既有 `tests/test_release_docs.py::test_changelog_unreleased_is_empty_placeholder`（断言 `[Unreleased]` 含 `### Added`、含字面量 `（暂无）`、不含 `ITER-`）。
  11. **检查块**：§5.1 为**唯一**一个 bash 代码块，可在仓库根直接执行，不联网、不写仓库文件（只写系统临时目录），逐条输出 `AC<n> PASS/FAIL` 与 `ERR AC<n>:` 行，同时适配提交前（`git ls-files --cached --others --exclude-standard`）与提交后；C9 审校最终结论判定严格匹配「最终结论」段并排除「不通过」子串与非零 `驳回：N`。

## 1. 目标 / 范围 / 范围外

**用户目标（原文）**：用户 2026-12-29 回复「需要，我做新神的蒸馏也是为了帮我做历史复盘」，确认启动「历史复盘 L2」迭代；用户此前已提供本地 NQ/ES 1 分钟行情 CSV 样例（只读、**不入库**、不含真实数值进仓库；列格式 `ts_event,open,high,low,close,volume`，UTC，`ts_event` 为 1m bar 起始；未复权连续合约，含 CME 每日维护时段缺口、半日市/休市与授权边界截断）。

**目标**：在 v0.1.0 的 L0 记录层复盘基础上开放 **L2（记录 + OHLCV 行情）**：实现本地 CSV 行情适配器 `CsvOHLCVAdapter`；`review_history(..., ohlcv=<适配器>)` 经 `visible_bars(as_of)` 读取行情，输出可核对的工程实现行情特征（`market_data`：窗口覆盖与缺口、成交价与 1 分钟 bar 区间核对、MFE/MAE 的 inclusive/interior 双口径与按合约乘数折算的美元、`no_data` 显式记录），算法一律标 `engineering_implementation`；L0 行为与输出保持不变；CLI 增加可重复 `--ohlcv ROOT=PATH`；新增 L2 模板、合成样例、合成 fixtures、测试与文档；防未来函数用截断探针与 leaky adapter 探针证明；不按盈亏或行情特征倒推做对/做错、不给档位/方向/指令；同一输入两次运行 JSON 与 Markdown 逐字节一致。

| 类 | 交付物 | 说明 |
|---|---|---|
| 行情适配器（新） | `src/premise_distill/review/ohlcv.py` | 公开名：`CsvOHLCVAdapter`、`DEFAULT_MULTIPLIERS`、`ROOT_SYMBOLS`、`symbol_root`；仅标准库；不得在模块顶层 import `history_review`（避免循环导入）；错误统一 `HistoryReviewError(code="bad_ohlcv")`（§4.3） |
| 复盘引擎（改） | `src/premise_distill/review/history_review.py` | `review_history(..., ohlcv=...)` 开放 L2；L2 文本常量；`market_data` 组装；`render_history_markdown` 按 `info_level=="L2"` 自动选 L2 模板；CLI `--ohlcv`；L0 路径逐字节不变（§4.1、§4.2、§4.4、§4.5） |
| 模块导出（改） | `src/premise_distill/review/__init__.py` | `__all__` 6 个名字不变；惰性 `__getattr__` 增量导出 `CsvOHLCVAdapter`、`OHLCVAdapter`、`visible_bars`（§4.1） |
| L2 模板（新） | `templates/history-review-l2.md` | 25 个占位符（17 个 L0 占位符 + 8 个 L2 占位符）；11 个 `##` 章节 + 7 个 `###` 小节；L0 模板 `templates/history-review.md` 不改（§4.5） |
| 合成 fixtures（新） | `tests/fixtures/synthetic/ohlcv_nq_synthetic.csv`、`ohlcv_es_synthetic.csv`、`ohlcv_mnq_synthetic.csv` | 2030 年纯合成 1 分钟 bars，三种支持的时间戳格式各一份，覆盖种子 6 笔交易的窗口并含至少 1 个缺口分钟；纯 ASCII，不含真实行情；文件名不以 `trade(s)`/`ledger`/`交割单` 开头（§4.6） |
| 测试（新） | `tests/test_history_review_l2.py` | 纯合成、`tmp_path`、不读 `$XINSHEN_CORPUS_DIR`、0 skipped；passed ≥ 25（§4.7） |
| 测试（最小授权改） | `tests/test_history_review.py` | 仅 3 处断言替换（2 处 `l2_not_supported` → `bad_ohlcv`、1 处 `--ohlcv` 断言；见路线决定 8）；pytest 用例数保持 50（顶层 `def test_` 31 个与 main 一致）；其余断言不变（§4.7） |
| L2 样例（新） | `examples/reports/history-review-l2-sample.md` | 由真实代码对种子 + 3 个合成 fixtures 生成，与 `render_history_markdown(review_history(SEED, ohlcv=CsvOHLCVAdapter(...)))` 逐字节一致；L0 样例 `examples/reports/history-review-sample.md` 不改（§4.6） |
| 使用文档（改） | `docs/usage/history-review.md` | 保留既有 7 个二级标题与 26 个关键词，新增 4 个 L2 二级标题与 L2 关键词；写明 L2 用法、CSV 格式、特征口径、边界与限制、复现命令（§4.7） |
| 变更日志（改） | `CHANGELOG.md` | `[Unreleased]`：`### Added` 写 L2 条目（不含 `ITER-`）；`### Changed` 保留 `- （暂无）`（§4.7） |
| 评测结果（改） | `evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md` | 用真实 runner 重新生成结果 JSON（仅 `files_scanned` 138→145 变化）；报告 3 处 `files_scanned` 数字（第 133/170 行 `files_scanned=` 记号 + 第 149 行 `` `files_scanned` `` 记号）按原记号形式同步为 artifact 值（§4.7、路线决定 7） |
| QA / 审校证据（他角色） | `docs/testing/ITER-20261229-10-history-review-l2-test-plan.md`、`-test-report.md`、`-raw/`；`docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md`、`-compliance-review.md` | 由 `qa-iter10`、`domain-review-iter10`、`compliance-review-iter10` 落盘；构建角色不代写（§6） |

**范围外**：L1 用户上下文（`context` 非 `None` 仍 `bad_context`）；真实行情数据入库或复制用户本地行情行；真实交割单入库；商业行情 API / 实时行情 / 联网 / LLM；Parquet / pandas / numpy / openpyxl / xlrd 等第三方依赖；tick 规则与撮合细节校验；跨品种（SMT）对比；已撤单/挂单触及分析（交割单无撤单字段）；事件窗口的开高低收/振幅/成交量摘要（本迭代冻结的窗口摘要为 `first_bar`/`last_bar`/`bars`/`minutes_span`/`missing_minutes` + `excursion`，其余行情摘要不在冻结范围）；语料未定义阈值与主观项（「位移强、快、连续」「流畅」等仍 `needs_human_judgment`/素材未覆盖）；打分/档位/交易指令/方向预测；修改 `entry_review.py` 行为、`evals/run_all.py`、`evals/seed/`、`knowledge/rules/a-plus-rubric.json`、`skills/`、`scripts/`、`src/premise_distill/ledger/`、`pyproject.toml`、`.github/workflows/ci.yml`；v0.2 其余候选（完整课程/概念图/题库、更多交割单格式、向量检索、Web 界面、LLM judge）。

## 2. 角色与硬约束

| 角色 | agent | 职责 |
|---|---|---|
| Leader | `team-lead` | 拆解派工、终验、写迭代记录；不写实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter10` | 冻结本 REQ；AC 缺陷时发新版并登记 §7 |
| 构建·复盘引擎 | `build-history-iter10` | `src/premise_distill/review/ohlcv.py`（新）、`src/premise_distill/review/history_review.py`、`src/premise_distill/review/__init__.py`、`templates/history-review-l2.md`、`tests/test_history_review_l2.py`、`tests/test_history_review.py`（仅授权 3 处断言替换：删 3 行 + 增 3 行）、3 个合成 CSV fixtures、`evals/results/v0.1.0.json` 刷新 |
| 构建·文档/样例 | `build-docs-iter10` | `examples/reports/history-review-l2-sample.md`（由真实代码生成并保持逐字节一致）、`docs/usage/history-review.md`、`CHANGELOG.md`、`docs/evals/eval-report-v0.1.md` 数字同步 |
| QA | `qa-iter10` | 独立执行 §5.1（C1–C8 在构建完成后先跑；C9 在 QA 报告与两位审校报告落盘后终态复跑），落盘 `docs/testing/`；不改 `src/`/`knowledge/`/`templates/`/`examples/`/`tests/`/`evals/` |
| 领域审校 | `domain-review-iter10` | 独立核对 L2 行情特征口径（工程实现 vs 语料规则、主观项、MFE/MAE inclusive 近似上界 / interior 严格下界双口径、窗口与 bar 边界、缺口与 `no_data`）、防未来函数（`visible_bars`/`as_of`/截断探针）、不按盈亏倒推、不输出档位/方向/指令、不混体系；写 `docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md` |
| 引用/合规审校 | `compliance-review-iter10` | 独立复核引用仍为 `knowledge/rules/a-plus-rubric.json` 既有条目（不新增/不改写）、行情特征标 `engineering_implementation` 不是引用、无收益承诺词/无依据方向词、无本机路径/邮箱/凭据、合成 fixtures 与样例不含真实行情/真实交割单、公开合规扫描与待提交集合合规；写 `docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md` |

硬约束：
- **需求先行 / 角色独立**：AC 已冻结；构建角色只做实现与 smoke 自测；QA 与全部构建角色不同 agent；两位审校均不参与实现；Leader 不写实现、不写 AC、不代签 QA/审校。
- **子 agent 不 git 写操作**：所有子 agent 不执行 Git 写命令（add/commit/branch/checkout/push/stash/tag 等）；提交与合并由 Leader 完成。QA/审校只写 `docs/testing/`、`docs/reviews/`；构建只改 §1 表内文件。
- **纯合成数据 / 不写真实行情**：不得读取、复制、改写任何真实行情 CSV、真实交割单或个人交易数据；全部测试数据为 2030 年虚构合成记录（种子 `evals/seed/synthetic_ledger.csv` 6 笔，或测试内 `tmp_path` 构造的 2030 年虚构记录与 2030 年合成 bars）；fixtures 数值为明显的合成占位值（可与种子价格同量级），不得与用户本地行情样本逐行相同；无姓名/账号/邮箱/手机号；不新增文件名匹配个人交割单模式的文件（`tests/fixtures/synthetic/` 为唯一豁免前缀）。
- **不构成投资建议 / 合规红线**：报告、模板、样例、文档、测试与代码注释不得出现收益承诺类禁用词的正向使用（禁用词清单：`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`；同一或上下 1 行含 `禁止`/`严禁`/`不得`/`拒绝`/`不构成`/`不提供`/`不承诺`/`不推荐`/`不保证`/`避免`/`反例`/`违规`/`禁用`/`验收` 等标记词允许）；报告、样例与文档必须含「仅供学习研究，不构成投资建议」类声明；不得用合成数据推断真实业绩。
- **禁用无依据行情描述（零容忍）**：报告 JSON/Markdown、模板、样例、使用文档、L2 模块源码、测试与 fixtures 中**完全禁止**出现 8 个禁用行情方向词的字面量（否定语境也不豁免；词表与 `REQ-20261229-06` §2 相同）。需要说明该限制时写「不判断行情方向」「不输出无依据的方向性描述」等；测试与检查块如须列举这些词，必须用字符串拼接构造，不得出现字面量。
- **不混体系**：行情特征只作工程实现事实证据，不是规则来源；规则与引用只来自小新神 Premise Trading 规则库 `knowledge/rules/a-plus-rubric.json` 的既有条目（四字段完全相等子集），本迭代不新增/不改写任何引用、不新增 rubric rule、不新增 `knowledge/` 文件；不得把其他体系或通用 ICT 的指标/阈值当作判定来源；否定语境的体系边界说明须带标记词。
- **无本机绝对路径 / 邮箱 / 凭据**：公开交付物（`src/`、`templates/`、`docs/usage/`、`examples/reports/`、`tests/`、`evals/results/`、`docs/evals/`、`CHANGELOG.md`）不得含 WSL 挂载路径、`$HOME` 路径或 Windows 盘符路径（语料根一律写 `$XINSHEN_CORPUS_DIR` 占位）；不得含个人邮箱（仓库邮件扫描器白名单中的 noreply 形态除外）或凭据/私钥形状；`market_data` 与报告 JSON/Markdown 不含任何文件路径。
- **`$XINSHEN_CORPUS_DIR` 只读 / 离线**：L2 引擎只读本地交割单、规则库与本地 CSV/适配器；只用 Python 标准库与 `premise_distill` 包内模块；不联网、不调用 LLM；`review_history`/`render_history_markdown`/`visible_bars`/`CsvOHLCVAdapter` 不读语料。
- **数据契约先行 / 确定性**：函数名、签名、CLI、输入输出 schema、错误码、枚举、排序、舍入、占位符与渲染格式以本文件 §4 为准；同一输入两次运行 JSON 与 Markdown 逐字节一致；输出不含运行时间戳、随机数、本机路径或临时目录；适配器缓存与文件读取不影响输出。
- **防未来函数（硬约束）**：任何进入特征计算的 bar 必须先经 `visible_bars(bars, as_of)`；不得用 `as_of` 之后的 bar（哪怕适配器返回）；截断探针与 leaky adapter 探针必须通过（AC4）。
- **缺证据不默认 pass/fail、不倒推**：行情特征与 `no_data` 不得改变 `rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`unverifiable` 的任何字段；缺 bar 记 `no_data` + 原因，不造数、不插值；不以 `pnl_usd`/`r_multiple` 或 MFE/MAE 倒推做对/做错或 A+ 档位。
- **技能边界**：本迭代不实现教学问答、不新增 Skill 脚本；`history_review.py` 可复用 `premise_distill.ledger.parse_ledger`，但不得修改 `entry_review.py` 任何行为。

## 3. 用户目标 → 需求 → AC 映射

| 用户目标 / 计划要点（来源） | 本 REQ 需求条目 | 对应 AC |
|---|---|---|
| 用户 2026-12-29：「需要，我做新神的蒸馏也是为了帮我做历史复盘」——历史复盘要能读本地行情、给出可核对的行情事实（`development-plan` v0.5 §9） | L2 报告（`info_level="L2"`、`market_data_read=true`、`market_data` 九键）+ L2 模板/样例/CLI `--ohlcv` | AC1、AC2、AC6 |
| 用户本地样例格式：`ts_event,open,high,low,close,volume`、UTC、1m bar 起始、未复权连续合约、含维护时段缺口（只读、不入库） | `CsvOHLCVAdapter` 列别名/三种 UTC 时间戳格式/整文件校验/缺口显式 `missing_minutes`；仓库仅用 2030 合成 fixtures | AC3、AC5、AC6 |
| 计划 §2 L2 行、§5 Iteration 10、§10 L2 风险行：防未来函数（每笔只可见 `as_of` 之前 bar） | `visible_bars(as_of)` 强制截断；闭式交易 `as_of=exit_time`；未平仓 `as_of=最后一根可见 bar`；截断探针 + leaky adapter 探针 + 调用参数录制探针 | AC4 |
| 计划 §5：成交价是否落在所在 1m bar 的 `[low, high]`（含越界标记）、MFE/MAE inclusive/interior 双口径（点位 + 按合约乘数美元）、成交后至出场/数据末的区间高低、缺口覆盖、`no_data` 显式 | `market_data.features`：`window`、`fill_bar_checks`、`excursion.inclusive/interior`、`status/no_data_reason`、`coverage`、`summary`；舍入与不钳制规则；乘数 MNQ 2 / NQ 20 / MES 5 / ES 50 | AC5 |
| 计划 §2/§5/§10：算法标 `engineering_implementation`，不是小新神原文规则；语料未定义阈值/主观项仍 `needs_human_judgment`/素材未覆盖；不得倒推 | `label`/`not_rule_citation`/`limitations` 冻结文本；L2 与同输入 L0 的 `rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`unverifiable`/`review_questions`/`next_checklist`/`timeline`/`summary`/`period` 逐字节相同；盈亏翻转探针 | AC2、AC5 |
| 计划 §5 L0 兼容（既有测试零回归） | L0 20 键/文本/`ohlcv_interface`/`market_data_read=false` 不变；L0 报告规范 JSON sha256 与 L0 样例 sha256 钉死；`tests/test_history_review.py` 仅 3 处断言替换（删 3 行 + 增 3 行） | AC2、AC6、AC7 |
| 计划 §5 CLI/模板/样例/文档同步 | `--ohlcv ROOT=PATH`（可重复）；`templates/history-review-l2.md`；`examples/reports/history-review-l2-sample.md`；`docs/usage/history-review.md` 增补；`CHANGELOG.md` `[Unreleased]`；评测结果刷新 | AC1、AC6、AC7、AC8 |
| 计划 §5 测试：`tests/test_history_review_l2.py` 纯合成 fixtures、`tmp_path`、无 `XINSHEN_CORPUS_DIR`、0 skipped | ≥25 测试；覆盖适配器校验、错误码、防未来函数、MFE/MAE 双口径、越界、缺口、未平仓窗口、确定性、CLI、L0 回归 | AC7 |
| Leader 约束：仓库卫生、合规、引用不新增、零新依赖、单 bash 检查块、QA/审校证据严格判定（`docs/iterations/ITER-20261229-10-history-review-l2.md`） | 零新依赖；引用子集；合规扫描 0 违规；单 bash 块 C1–C9；C9 严格最终结论判定 | AC1、AC8、AC9 |

## 4. 数据契约（冻结）

> 通用约定：§4.2–§4.4 列出的每个对象（L2 报告顶层、`ohlcv_interface`、`market_data`、`market_data.summary`、`market_data.coverage[]`、`market_data.features[]`、`window`、`fill_bar_checks[]`、`excursion`/`excursion.inclusive`/`excursion.interior`）的键集合与键顺序即为**精确冻结集合**：列出的键全部必填，**不得出现未列出的额外键**（`trades[]` 与 `open_positions[]` 的元素沿用 `parse_ledger` 字段，不在此限）。检查块对对象键集合与顺序做精确比较。
>
> L0 既有对象（`period`、`summary`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`next_checklist`、`unverifiable`）的键集合、文本与排序均沿用 `REQ-20261229-06` §4 与 v0.1.0 实现，**本迭代不改**。

### 4.1 公开 API、导出、CLI、错误码与校验顺序（冻结）

#### 4.1.1 模块与导出

- **新模块 `src/premise_distill/review/ohlcv.py`**：`__all__ = ["CsvOHLCVAdapter", "DEFAULT_MULTIPLIERS", "ROOT_SYMBOLS", "symbol_root"]`（恰 4 个名字，保持此顺序）。
  - `ROOT_SYMBOLS = ("NQ", "ES", "MNQ", "MES")`（tuple，顺序冻结）。
  - `DEFAULT_MULTIPLIERS = {"MNQ": 2.0, "NQ": 20.0, "MES": 5.0, "ES": 50.0}`（dict，数值与 `premise_distill.ledger.constants.MULTIPLIERS` 相等）。
  - `symbol_root(symbol) -> str | None`：纯函数；`symbol` 非 `str` 或空串 → `None`；否则取 `symbol.strip().upper()`，在 `ROOT_SYMBOLS` 中按**最长前缀**匹配（如 `"MNQZ30"` → `"MNQ"`、`"MESZ30"` → `"MES"`、`"NQ.c.0"` → `"NQ"`、`"NQZ30"` → `"NQ"`、`"ESZ30"` → `"ES"`、`"XYZ30"` → `None`）。
  - `CsvOHLCVAdapter`：见 §4.3；类属性 `source = "csv"`；实例属性 `roots`（`tuple[str, ...]`，已配置 root 升序）、`multipliers`（dict，4 个 root 全覆盖，默认值被构造参数覆盖）。
  - 该模块**不得在模块顶层 import `premise_distill.review.history_review`**（避免循环导入）；错误统一为 `HistoryReviewError(code="bad_ohlcv")`，可在函数内惰性导入 `HistoryReviewError`；`python3 -c "from premise_distill.review.ohlcv import CsvOHLCVAdapter, DEFAULT_MULTIPLIERS, ROOT_SYMBOLS, symbol_root"` 与 `python3 -c "from premise_distill.review import CsvOHLCVAdapter, OHLCVAdapter, visible_bars"` 均须在全新解释器中成功。
- **`src/premise_distill/review/history_review.py`**（改）：`__all__` 保持 6 个名字不变：`["review_history", "render_history_markdown", "HistoryReviewError", "visible_bars", "OHLCVAdapter", "main"]`。新增（或等价实现）：
  - L2 文本常量（见 §4.2 python 块）；`LABEL_ENGINEERING = "engineering_implementation"`；`NO_DATA_REASONS = ["root_unknown", "root_not_configured", "no_bars"]`（与 §4.4 python 块一致）；`AS_OF_RULE_TEXT`、`LIMITATIONS`（见 §4.4 python 块）；
  - 占位符：既有 `KNOWN_PLACEHOLDERS`（17 个）不变；新增 `L2_PLACEHOLDERS`（8 个，见 §4.5），渲染器接受两者并集（25 个）；
  - `review_history` 签名不变：`review_history(ledger_path_or_data, *, start=None, end=None, rubric_path=None, ohlcv=None, context=None) -> dict`；
  - `render_history_markdown(report, template_path=None) -> str` 签名不变；
  - CLI：`python3 -m premise_distill.review.history_review`，`main(argv=None) -> int`。
- **`src/premise_distill/review/__init__.py`**（最小改）：`__all__` 恰为既有 6 个名字（顺序不变）：
  `["review_entry", "render_markdown", "ReviewError", "review_history", "render_history_markdown", "HistoryReviewError"]`；`__dir__()` 仍返回 `sorted(__all__)`。惰性 `__getattr__` 增量支持：
  - `"CsvOHLCVAdapter"` → 从 `premise_distill.review.ohlcv` 取；
  - `"visible_bars"`、`"OHLCVAdapter"` → 从 `premise_distill.review.history_review` 取；
  - 既有 `review_entry`/`render_markdown`/`ReviewError` 的导出、对象身份与惰性行为不变；`__all__` 不追加上述新名字（保持既有测试 `test_package_exports_and_error_type` 通过）。

#### 4.1.2 `review_history` 的 `ohlcv` 入参、校验顺序与错误码（冻结）

- `ohlcv is None` → 走既有 L0 路径，输出与 v0.1.0 逐字节一致（20 键，不含 `market_data`）。
- `ohlcv` 非 `None`：若 `isinstance(ohlcv, OHLCVAdapter)` 且 `callable(getattr(ohlcv, "get_bars", None))` → L2 路径；否则 → `HistoryReviewError(code="bad_ohlcv")`（`[]`、`{}`、`{"symbol": "NQZ30", "bars": []}`、`True`、`False`、`0`、`"csv"`、`object()` 等一律如此）。
- **校验顺序（冻结）**：

| 步骤 | 条件 | 结果 |
|---|---|---|
| ① | `context is not None` | `HistoryReviewError(code="bad_context")` |
| ② | `ohlcv is not None` 且不是适配器（上述判定） | `HistoryReviewError(code="bad_ohlcv")`（**不得**再抛 `l2_not_supported`） |
| ③ | rubric 读取/校验失败 | `HistoryReviewError(code="bad_rubric")` |
| ④ | `start`/`end` 非规范 UTC / 非真实日历 / `start > end` | `HistoryReviewError(code="bad_period")` |
| ⑤ | ledger 解析/校验失败 | `HistoryReviewError(code="bad_ledger_data")` 或 `LedgerError` 原样传播（此步之前**不得**调用适配器） |
| ⑥ | L2 适配器读取、bars 校验、fills 校验、特征组装 | 适配器/行情数据问题 → `HistoryReviewError(code="bad_ohlcv")`；期间过滤后命中的 trade/open_position 的 fills 结构不合法 → `HistoryReviewError(code="bad_ledger_data")` |

- 组合语义（冻结）：`context={}` 且 `ohlcv=[]` → `bad_context`；`ohlcv=[]` 且 rubric 坏 → `bad_ohlcv`；`ohlcv=adapter` 且 rubric 坏 → `bad_rubric`；`ohlcv=[]` 且 `start="bad"` → `bad_ohlcv`；`ohlcv=adapter` 且 `start="bad"` → `bad_period`；坏 ledger + 任何适配器 → ledger 错误且适配器 `get_bars` 调用 0 次。
- 错误码枚举（`HistoryReviewError.code`，共 7 个，**不新增**）：`bad_context`、`l2_not_supported`（历史/保留，**`review_history` 不再抛出**）、`bad_period`、`bad_ledger_data`、`bad_rubric`、`template_error`、`bad_ohlcv`。`HistoryReviewError` 继承 `ValueError`，属性 `code`、`detail`，`str(err)` 含 `code` 与 `detail`（既有行为不变）。

#### 4.1.3 CLI（冻结）

- 现有参数全部保留且语义不变：`--ledger`（必填）、`--start`、`--end`、`--format {auto,csv,xlsx}`、`--out-json`、`--out-md`、`--rubric`、`--template`。
- 新增可重复参数：`--ohlcv ROOT=PATH`（`action="append"`，默认 `None`；`--help` 必须含 `--ohlcv` 与 `ROOT=PATH`，并说明 `ROOT ∈ {NQ, ES, MNQ, MES}`；`--help` 不得含 `--context`）。
  - 每个值按**第一个 `=`** 切分为 `ROOT` 与 `PATH`；`ROOT` 必须恰为 `NQ`/`ES`/`MNQ`/`MES` 之一（大写精确）；`PATH` 必须非空；缺少 `=`、空 `ROOT`、空 `PATH`、未知 `ROOT`、重复 `ROOT` 一律 → `HistoryReviewError(code="bad_ohlcv")`；
  - 合法时构造 `CsvOHLCVAdapter({ROOT: PATH, ...})` 并作为 `review_history(..., ohlcv=adapter)` 传入；`PATH` 相对当前工作目录解析（与 `--ledger`/`--rubric` 同口径）；
  - 未给 `--ohlcv` 时不得构造适配器、不得进入 L2 路径。
- 退出码与 stderr：成功 0；任何 `HistoryReviewError` / `LedgerError` → 退出码 2，stderr 打印单行 `ERROR: <code>: <detail>`（既有格式不变）；`--ohlcv` 解析错误打印 `ERROR: bad_ohlcv: ...` 且退出码 2；坏 CSV/不存在文件经 `bad_ohlcv` 同样退出 2。
- stdout：
  - 未给 `--out-md`：stdout 输出 Markdown 全文（L0 或 L2，取决于是否给 `--ohlcv`）；
  - 给了 `--out-md` 且 L0（未给 `--ohlcv`）：stdout 单行与 v0.1.0 逐字节相同：
    `info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17`（对种子输入）；
  - 给了 `--out-md` 且 L2（给了 `--ohlcv`）：stdout 单行，格式冻结为：
    `info_level=L2 trades=<n> open_positions=<n> did_right=<n> did_wrong=<n> to_confirm=<n> rule_comparison=<n> review_questions=<n> unverifiable=<n> next_checklist=<n> market_features=<m> market_computed=<c> market_no_data=<d>`
    其中 `market_features=market_data.summary.features_total`、`market_computed=market_data.summary.computed`、`market_no_data=market_data.summary.no_data`。样例命令的期望 stdout 见 §4.6。
- `--template` 显式给出时按给定模板渲染（L2 报告配 L0 模板也允许）；未给出且报告 `info_level=="L2"` 时自动选 `templates/history-review-l2.md`（§4.5）。

### 4.2 L2 报告顶层、冻结文本常量与 `ohlcv_interface`（冻结）

- L2 报告顶层键顺序：`list(l0_report.keys()) + ["market_data"]`（21 键）；`schema_version="1.0"`、`report_type="history-review"` 不变。
- 相对同输入 L0 报告，L2 **只**改这 5 个字段并新增 `market_data`：`info_level="L2"`、`info_level_notice=INFO_LEVEL_NOTICE_L2`、`market_data_read=true`、`market_data_notice=MARKET_DATA_NOTICE_L2`、`ohlcv_interface`（L2 版）；其余 13 个顶层字段（`schema_version`、`report_type`、`disclaimer`、`period`、`summary`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`next_checklist`、`unverifiable`、`trades`、`open_positions` 中除上述外的全部）与同输入 L0 报告规范 JSON（`json.dumps(v, ensure_ascii=False, sort_keys=True)`）**逐字节相等**。`disclaimer` 沿用既有 `DISCLAIMER_TEXT` 不变。
- L2 `ohlcv_interface`（6 键，顺序同 L0：`supported`、`version`、`no_lookahead_required`、`adapter_protocol`、`visible_bars_function`、`notice`）：
  - `supported=true`、`version="v0.2"`、`no_lookahead_required=true`；
  - `adapter_protocol="OHLCVAdapter.get_bars(symbol, start, end, *, as_of) -> list[dict]"`；
  - `visible_bars_function="premise_distill.review.history_review.visible_bars"`；
  - `notice=OHLCV_NOTICE_L2`。
- 冻结文本常量（逐字符相等；实现须与下列字符串完全相同）：

```python
INFO_LEVEL_NOTICE_L2 = "本报告信息级别为 L2：在 L0 记录层字段基础上，读取本地 OHLCV 行情并输出工程实现（engineering_implementation）行情特征；行情特征不代表规则判定，不改变 rule_comparison / did_right / did_wrong / to_confirm 状态，所有行情读取经 visible_bars(as_of) 截断（防未来函数），HTF/DOL/清扫/位移/IFVG/CISD 等仍需人工判断或素材未覆盖。"
MARKET_DATA_NOTICE_L2 = "已读取本地 OHLCV 行情（L2）：行情来源与覆盖见 market_data；行情特征仅作事实证据（engineering_implementation），不判断入场质量或行情方向，不输出交易指令，HTF/DOL/清扫/位移/IFVG/CISD 等仍需人工判断或素材未覆盖。"
OHLCV_NOTICE_L2 = "L2 已启用本地 OHLCV 行情读取（CsvOHLCVAdapter 或注入的 OHLCVAdapter 实现）：所有行情读取经 visible_bars(as_of=...) 截断（仅保留 timestamp <= as_of 的 bars，防未来函数）；行情特征标 engineering_implementation，不是规则引用。"
NOT_RULE_CITATION_TEXT = "工程实现特征：不是规则判定，不是小新神原文引用，不改变 rule_comparison / did_right / did_wrong / to_confirm 状态。"
LABEL_ENGINEERING = "engineering_implementation"
```

- 说明：L2 报告的 `rule_comparison`、`to_confirm` 等区块沿用 L0 冻结文本（其中含「未读取行情」「记录层（L0）」等字样）与 `unknown`/`unverifiable` 状态，**这是刻意冻结的 L0 兼容语义**——L2 只新增 `market_data` 与信息级别声明，不重写记录层判定文本；`info_level_notice`、`market_data_notice` 与 `market_data` 已明确声明「已读取行情」与口径差异。
- L0 报告规范 JSON 钉死：对 `evals/seed/synthetic_ledger.csv`，`review_history(SEED)` 的 `json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":"))` 的 sha256 必须为 `1e4587b9b56e5982d615fa7e1112ffd85c815d183f5ff99c919afce0b28f7e43`（v0.1.0 冻结值），`render_history_markdown` 输出 sha256 必须为 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`（158 行）。

### 4.3 `CsvOHLCVAdapter` 契约（冻结）

- **构造**：`CsvOHLCVAdapter(sources, *, symbol=None, multipliers=None)`；构造只校验配置形状，**不读取文件**（文件存在性/可读性/内容合法性在 `get_bars` 时校验，抛 `bad_ohlcv`）。
  - `sources` 两种形式（互斥）：
    1. **单文件形式**：`sources` 为 `str` 或 `os.PathLike`（`str(sources)` 非空）且 `symbol` 为非空 `str`；此时 `symbol_root(symbol)` 必须非 `None`，配置为 `{root: sources}`。`symbol` 缺失/空串/非 str/无法匹配 root → `bad_ohlcv`。
    2. **映射形式**：`sources` 为 `dict`，键必须恰为 `ROOT_SYMBOLS` 之一（大写精确，如 `"nq"`/`"XYZ"` → `bad_ohlcv`），映射非空；值为 `str` 或 `os.PathLike` 且非空；此时 `symbol` 必须为 `None`（同时给出 → `bad_ohlcv`）。
    - 其它类型（`None`、`int`、`list`、`set` 等）→ `bad_ohlcv`。
  - `multipliers`：`None` 或 `dict`；键必须 ∈ `ROOT_SYMBOLS`（可含未配置的 root）；值为 `int`/`float`（非 `bool`）、有限且 `> 0`；否则 `bad_ohlcv`。合并规则：`DEFAULT_MULTIPLIERS` 上按 key 覆盖。
  - 属性：`self.source == "csv"`（类属性）；`self.roots` 为已配置 root 升序 `tuple`（如 `("ES", "MNQ", "NQ")`）；`self.multipliers` 为 4 个 root 全覆盖的 `dict`（float 值）。
- **`get_bars(self, symbol, start, end, *, as_of) -> list[dict]`**（签名与 `OHLCVAdapter` 协议一致，`as_of` 为 KEYWORD_ONLY）：
  - 参数校验（全部 `bad_ohlcv`）：`symbol` 非空 `str` 且 `symbol_root(symbol)` 非 `None`；该 root 已在构造时配置（否则 `bad_ohlcv`）；`start`/`end`/`as_of` 均为规范 UTC 串 `YYYY-MM-DDTHH:MM:SSZ`（真实日历时间，规则同 `_is_canonical_utc`；**不要求**秒为 00）；`start <= end`（按字符串比较）。
  - 文件读取：按 root 读取构造时给出的路径（相对路径相对进程 cwd）；文件不存在/不可读/是目录/解码失败 → `bad_ohlcv`；UTF-8 解码，文件头 UTF-8 BOM（`\ufeff`）允许并忽略；换行接受 `\n` 与 `\r\n`。
  - CSV 格式：
    - 第一行为表头；用标准库 `csv` 解析；表头单元格两端空白去除、转小写后匹配；
    - 时间戳列别名：`ts_event`、`timestamp`、`datetime`——表头必须恰含其中一个（大小写不敏感）；含 0 个或多个别名 → `bad_ohlcv`；
    - 必需列：时间戳列 + `open`、`high`、`low`、`close`、`volume`；缺失任一 → `bad_ohlcv`；任一必需列名在表头重复（如 `open` 出现两次）→ `bad_ohlcv`；**额外列允许并被忽略**；列顺序任意；
    - 表头之后每行都是数据行：列数必须等于表头列数，否则 `bad_ohlcv`；空行（中间空行）→ `bad_ohlcv`；只有表头、0 数据行 → `bad_ohlcv`；空文件 → `bad_ohlcv`；
    - 时间戳单元格去两端空白后必须匹配三种格式之一：① `YYYY-MM-DDTHH:MM:SSZ` ② `YYYY-MM-DD HH:MM:SS+00:00` ③ `YYYY-MM-DDTHH:MM:SS+00:00`；即正则 `^(\d{4})-(\d{2})-(\d{2})(T| )(\d{2}):(\d{2}):(\d{2})(Z|\+00:00)$` 且不允许「空格 + Z」；日期时间必须是真实日历时间（含闰年；月 01–12、日合法、时 00–23、分 00–59、秒 00–59）；**秒必须为 `00`**（1 分钟 bar 起始时间；非 00 秒 → `bad_ohlcv`）；不允许小数秒、小写 `z`、`UTC` 后缀、其他时区偏移（如 `+01:00`、`-05:00`）或无时区；归一化为规范 UTC `YYYY-MM-DDTHH:MM:SSZ`；
    - 数值列 `open`、`high`、`low`、`close`、`volume` 去两端空白后必须可被 `float()` 解析且 `math.isfinite` 为真（空串、`nan`、`inf`、`-inf`、非数字 → `bad_ohlcv`）；`open`/`high`/`low`/`close` 必须 `> 0`；`volume` 必须 `>= 0`（允许 0，允许非整数）；
    - bar 一致性：`high >= max(open, close, low)` 且 `low <= min(open, close, high)`；否则 `bad_ohlcv`；
    - 时间戳必须**严格递增**（相邻两行 `ts[i] > ts[i-1]`；重复或倒序 → `bad_ohlcv`）；
    - **整文件校验**：无论查询窗口如何，文件中任意一行非法即 `bad_ohlcv`（不得只校验窗口内行）；错误 detail 须含可定位信息（如行号/字段名），且不得主动拼接本地绝对路径。
  - 过滤与返回：返回满足 `start <= timestamp <= end` 且 `timestamp <= as_of` 的 bars，按时间升序；每项为 `dict`，键与顺序恰为 `["timestamp", "open", "high", "low", "close", "volume"]`：`timestamp` 为规范 UTC 串，`open`/`high`/`low`/`close`/`volume` 为 `float`；无匹配 → `[]`。每次调用返回**新的 list 与新的 dict**（修改返回值不影响后续调用；允许缓存解析结果但不得共享可变对象）。
  - 所有错误一律 `HistoryReviewError(code="bad_ohlcv")`（`detail` 非空）；`str(err)` 含 `bad_ohlcv`。

### 4.4 `market_data` 结构、窗口、成交核对与 MFE/MAE 口径（冻结）

- `market_data`（9 键，顺序冻结）：`["enabled", "source", "label", "no_lookahead", "as_of_rule", "summary", "coverage", "limitations", "features"]`。
  - `enabled=true`；`source` = `"csv"` 当 `getattr(adapter, "source", None) == "csv"`，否则 `"adapter"`（不得写入任何路径）；`label=LABEL_ENGINEERING`；`no_lookahead=true`；`as_of_rule=AS_OF_RULE_TEXT`；`limitations=LIMITATIONS`（12 条，逐字符相等，顺序冻结）。
- `summary`（8 键，顺序冻结）：`["features_total", "computed", "no_data", "trades", "open_positions", "fill_checks_total", "fill_checks_bar_found", "fill_checks_in_range"]`。
  - `features_total = len(features)`；`computed = count(status=="computed")`；`no_data = count(status=="no_data")`；`trades = count(kind=="trade")`；`open_positions = count(kind=="open_position")`；`fill_checks_total` = 所有特征 `fill_bar_checks` 条数之和；`fill_checks_bar_found` = `bar_found is True` 的条数；`fill_checks_in_range` = `in_range is True` 的条数。
- `coverage`：数组；对 `features` 中出现过的每个**非 null root** 恰一条（按 `root` 字典序升序；`root is None` 的特征不产生覆盖项；无特征 → `[]`）。每项 8 键，顺序冻结：`["root", "symbols", "data_start", "data_end", "bars_used", "features", "computed", "no_data"]`：
  - `root`：root 字符串；`symbols`：该 root 下 `features` 中 distinct `symbol` 的升序列表；
  - `data_start` / `data_end`：该 root 下所有 `computed` 特征的 inclusive 窗口 bars 的最小/最大 timestamp（无 computed 特征 → 均为 `null`）；
  - `bars_used`：该 root 下所有 `computed` 特征 inclusive 窗口 bars 的 timestamp **去重并集**大小（无 → 0）；
  - `features`：该 root 的特征数；`computed`：其中 `status=="computed"` 数；`no_data`：其中 `status=="no_data"` 数。
  - `coverage` 只基于可见 bars（经 `visible_bars` 后）计算，永不使用 `as_of` 之后的 bar。
- `features`：数组；顺序冻结：先 `report["trades"]` 原顺序（`kind="trade"`），再 `report["open_positions"]` 原顺序（`kind="open_position"`）；特征数量与 `summary.trades + summary.open_positions` 相等。每个特征 19 键，顺序冻结：`["feature_id", "kind", "trade_id", "position_id", "symbol", "root", "side", "status", "no_data_reason", "as_of", "entry_time", "entry_price", "exit_time", "multiplier", "label", "not_rule_citation", "window", "fill_bar_checks", "excursion"]`：
  - `feature_id`：trade → `trade["trade_id"]`；open_position → `"OPEN-%03d"`（按期间过滤后 `open_positions` 的 1 起始序号，如 `"OPEN-001"`）；
  - `kind`：`"trade"` | `"open_position"`；`trade_id`：trade 为 trade_id，open_position 为 `null`；`position_id`：open_position 为 `feature_id`，trade 为 `null`；
  - `symbol`：标的字符串（原样）；`root`：`symbol_root(symbol)`（`null` 或 `NQ`/`ES`/`MNQ`/`MES`）；`side`：`"LONG"`/`"SHORT"`（账本原值）；`entry_time`：账本 `entry_time`；`entry_price`：账本 `entry_price`（float）；`exit_time`：trade 为 `exit_time`，open_position 为 `null`；
  - `multiplier`：root 已知时取 `adapter.multipliers[root]`（若 `adapter.multipliers` 为 dict 且含该 root）否则 `DEFAULT_MULTIPLIERS.get(root)`；root 为 `null` 时 `null`；若取值非有限正数 → `bad_ohlcv`；
  - `label = LABEL_ENGINEERING`；`not_rule_citation = NOT_RULE_CITATION_TEXT`；
  - `status`：`"computed"`（inclusive 窗口 bars ≥ 1）| `"no_data"`（inclusive 窗口 bars == 0）；
  - `no_data_reason`：`computed` → `null`；`no_data` → 三选一：`"root_unknown"`（`root is None`）、`"root_not_configured"`（适配器暴露 `roots` 且 root 不在其中）、`"no_bars"`（root 已配置/未知性不适用，但窗口内无可见 bar）；
  - `as_of`：trade **恒为** `exit_time`（即使 `no_data`）；open_position 为最后一根可见 bar 的 timestamp（窗口内无 bar/未调用适配器 → `null`）。
- **窗口与 `as_of` 规则（冻结）**：
  - 记 `floor_min(ts)` = 将规范 UTC `YYYY-MM-DDTHH:MM:SSZ` 的秒置 `00` 后的同分钟时间串（如 `2030-01-15T14:30:45Z` → `2030-01-15T14:30:00Z`）。
  - **trade**：`as_of = exit_time`；调用 `adapter.get_bars(symbol, start, end, as_of=as_of)`，其中 `start = floor_min(entry_time)`、`end = as_of`（每特征恰 1 次调用，`symbol`/`start`/`end` 位置参数，`as_of` 关键字参数）。`visible = visible_bars(bars, as_of)`；窗口 bars = `visible` 中 `floor_min(entry_time) <= ts` 的 bars（`ts <= as_of` 已由 `visible_bars` 保证）。
  - **open_position**：调用 `adapter.get_bars(symbol, start, end, as_of=as_of)`，其中 `start = floor_min(entry_time)`、`end = as_of = "9999-12-31T23:59:59Z"`（恰 1 次调用）；若返回 bars 非空，取最后一根（最大 timestamp）为 `derived_as_of`，`as_of = derived_as_of`；随后 `visible = visible_bars(bars, as_of)`；窗口 bars = `visible` 中 `floor_min(entry_time) <= ts` 的 bars。若返回 bars 为空 → `status="no_data"`、`no_data_reason="no_bars"`、`as_of=null`。
  - 未调用适配器：`root is None` → `no_data_reason="root_unknown"`；适配器有 `roots` 属性（`tuple`/`list`/`set`/`frozenset`，元素均为 str）且 root 不在其中 → `no_data_reason="root_not_configured"`；这两种情况调用次数为 0，`fill_bar_checks` 仍按 fills 生成（全部 `bar_found=false`）。
  - 适配器返回校验（`bad_ohlcv`）：`get_bars` 返回值必须是 `list`；每项必须是 `dict` 且含 `timestamp`、`open`、`high`、`low`、`close`、`volume`（额外键忽略）；`timestamp` 必须是规范 UTC 且**秒为 00** 的真实日历时间；OHLCV 为 `int`/`float`（非 `bool`）、有限、OHLC `> 0`、`volume >= 0`、`high >= max(open, close, low)`、`low <= min(open, close, high)`；时间戳严格递增。**允许** `timestamp > as_of` 或 `< start` 的合法 bar（由 `visible_bars` 与窗口下界过滤，见 AC4 的 leaky adapter 探针）。`get_bars` 抛出 `HistoryReviewError` 时原样传播；抛出其它异常 → 包装为 `HistoryReviewError(code="bad_ohlcv", ...)`。
  - 调用顺序：按 `features` 顺序逐个特征调用；某特征 `get_bars` 抛错即中止并抛出该错误（确定性）。
- **`window`**（5 键，顺序冻结：`["first_bar", "last_bar", "bars", "minutes_span", "missing_minutes"]`）：
  - 定义在 inclusive 窗口 bars 上：`first_bar` = 最小 timestamp，`last_bar` = 最大 timestamp，`bars = len(inclusive)`；
  - `minutes_span = (floor_min(as_of) - floor_min(entry_time)) 的整分钟数 + 1`（对 trade 的 `as_of=exit_time` 取 `floor_min(exit_time)`；对 open_position 取 `floor_min(as_of)`）；
  - `missing_minutes = minutes_span - bars`（不插值、不补 bar）；
  - `no_data` 特征：`{"first_bar": null, "last_bar": null, "bars": 0, "minutes_span": null, "missing_minutes": null}`；
  - 不变量：`computed` 特征 `window.bars >= 1` 且 `window.bars == excursion.inclusive.bars` 且 `window.first_bar <= window.last_bar <= as_of` 且 `missing_minutes >= 0`。
- **`fill_bar_checks`**（数组；对 trade 遍历 `trade["fills"]`，对 open_position 遍历 `open_position.get("fills", [])`，保持原顺序；每条 10 键，顺序冻结：`["fill_id", "action", "time", "price", "bar_timestamp", "bar_found", "bar_low", "bar_high", "in_range", "bar_range_position"]`）：
  - fills 结构校验（仅 L2、仅期间过滤后命中的 trade/open_position）：`fills` 必须是 list（trade 必填；open_position 缺省视为 `[]`，存在但非 list → `bad_ledger_data`）；每项必须是 dict，含 `fill_id`（`str` 或 `null`）、`action`（`str`）、`time`（规范 UTC 串）、`price`（数值，非 `bool`）；否则 `HistoryReviewError(code="bad_ledger_data")`；
  - `fill_id`/`action`/`time`/`price`：取自 fill（原值/float）；`bar_timestamp = floor_min(fill["time"])`；
  - `bar_found`：该特征的窗口 bars（inclusive）中是否存在 `timestamp == bar_timestamp` 的 bar；
  - 找到 → `bar_low`/`bar_high` 为 float，`in_range = (bar_low <= price <= bar_high)`（闭区间）；`bar_range_position = (Decimal(str(price)) - Decimal(str(bar_low))) / (Decimal(str(bar_high)) - Decimal(str(bar_low)))`（`Decimal(str(x))` 取 float 的十进制最短表示，**不得**先用 float 做减法再 `str()`），商 `quantize(Decimal("0.0001"), ROUND_HALF_UP)` 后转 float；`bar_high == bar_low`（一字 bar）时 `bar_range_position = null`（不除零）；**不钳制**：越界时 `bar_range_position < 0` 或 `> 1` 原样保留；
  - 未找到（含 `no_data` 特征、缺口分钟）→ `bar_low=null`、`bar_high=null`、`in_range=null`、`bar_range_position=null`；`bar_found=false`；
  - `fill_bar_checks` 为空数组当且仅当该特征关联的 fills 为空。
- **`excursion`**（`{"inclusive": E, "interior": E}`，顺序冻结；每个 `E` 7 键，顺序冻结：`["bars", "min_low", "max_high", "mfe_points", "mae_points", "mfe_usd", "mae_usd"]`）：
  - **inclusive 窗口**：`floor_min(entry_time) <= ts <= as_of` 的可见 bars（即 `window` 的 bars；对 trade 为含入场分钟 bar 与出场分钟 bar 的整段；对 open_position 为含入场分钟 bar 至最后一根 bar）；
  - **interior 窗口**：trade → `floor_min(entry_time) < ts < floor_min(as_of)`（不含入场分钟 bar 与出场分钟 bar；`floor_min(as_of) = floor_min(exit_time)`）；open_position → `floor_min(entry_time) < ts <= as_of`（不含入场分钟 bar，**保留**最后一根 bar，因为未平仓没有出场 bar）；
  - `bars` = 该窗口 bars 数；`bars == 0` → `min_low`/`max_high`/`mfe_points`/`mae_points`/`mfe_usd`/`mae_usd` 全为 `null`；`no_data` 特征两窗口均 `bars=0` 且 6 项为 `null`；
  - `bars >= 1`：`min_low = min(low)`、`max_high = max(high)`（float 原值）；以下一律先用 `Decimal(str(x))`（float 的十进制最短表示；**不得**先用 float 做减法再 `str()`）转为 `Decimal` 后再运算：
    - LONG：`mfe = Decimal(str(max_high)) - Decimal(str(entry_price))`，`mae = Decimal(str(entry_price)) - Decimal(str(min_low))`；
    - SHORT：`mfe = Decimal(str(entry_price)) - Decimal(str(min_low))`，`mae = Decimal(str(max_high)) - Decimal(str(entry_price))`；
    - **不在 0 处钳制**：有利方向为负时 `mfe_points` 可为负；不利方向为负时 `mae_points` 可为负；
    - `mfe_points`/`mae_points` = 未舍入 `mfe`/`mae` `quantize(Decimal("0.0001"), ROUND_HALF_UP)` 后转 float；
    - `mfe_usd`/`mae_usd` = **未舍入 `mfe`/`mae` × `Decimal(str(multiplier))`** 再 `quantize(Decimal("0.01"), ROUND_HALF_UP)` 后转 float（不得先舍入点数再乘乘数）；`multiplier is None` 时两者为 `null`（`computed` 特征不会出现此情况）。
- 冻结常量（逐字符相等）：

```python
AS_OF_RULE_TEXT = "每笔已平仓交易 as_of=exit_time，查询 start=floor_min(entry_time)、end=as_of；每个未平仓持仓先以 start=floor_min(entry_time)、end=as_of=9999-12-31T23:59:59Z 查询，取 [floor_min(entry_time), 数据末] 最后一根可见 bar 的 timestamp 作为该持仓 as_of（无 bar 则 as_of=null）；所有返回 bars 一律经 visible_bars(bars, as_of) 截断（仅保留 timestamp <= as_of 的 bars）；symbol 无法匹配 root 或 root 未配置时不调用适配器，记为 no_data。"
NO_DATA_REASONS = ["root_unknown", "root_not_configured", "no_bars"]
LIMITATIONS = ["行情特征为工程实现（engineering_implementation），不是小新神原文规则引用，也不是规则判定。", "HTF 方向与偏见、DOL、流动性清扫、位移、IFVG/CISD、SMT、HTF PDA、盘前情景等语料口径仍需人工判断或素材未覆盖，本报告不自动判定。", "MFE/MAE 的 inclusive 为近似上界（含入场 bar 与出场 bar 的整根高低），interior 为严格下界（不含入场 bar 与出场 bar）；两者都不是成交时点可实现的精确值。", "未复权连续合约：主力切换日可能产生价格跳空，MFE/MAE 与 bar 区间核对可能受换月影响。", "数据缺口不计入可核项：窗口内缺失的 1 分钟 bar 计入 missing_minutes，不插值、不补 bar；缺口分钟的成交 bar_found=false。", "本报告不按盈亏或行情特征倒推 did_right / did_wrong / to_confirm，不输出 A+/A-/B 档位或交易指令。", "成交量仅作展示，不做异常判定；不校验 tick 规则与撮合细节。", "真实成交滑点、盘前情景与计划执行仍需对账单与人工复盘，行情特征不替代对账单。", "行情来源为本地 CSV 或注入的适配器；本报告不联网、不调用 LLM，market_data 不含文件路径。", "不做跨品种（SMT）对比；每个 symbol 只按其 root 匹配行情数据。", "时间口径为 UTC；交易所时区、半日市与休市日历不做推断，仅以数据中的 bar 为准。", "行情特征只是历史事实的工程实现，不是对未来走势的判断，也不构成投资建议。"]
```

- 说明：`LIMITATIONS` 各条均以「不/不是/不做/未/仅」等限定语表述边界；其中第 12 条含「不构成投资建议」声明；不出现任何收益承诺词或禁用行情方向词字面量。

### 4.5 L2 Markdown 模板与渲染规则（冻结）

- 模板 `templates/history-review-l2.md` 使用 `{{name}}` 整词占位符（无逻辑/循环/条件）；占位符集合恰为 25 个 = 既有 17 个 L0 占位符（`KNOWN_PLACEHOLDERS` 不变：`title`、`info_level`、`market_data_notice`、`period_line`、`info_level_notice`、`disclaimer`、`summary_line`、`period_summary`、`timeline_table`、`rule_comparison_table`、`did_right_list`、`did_wrong_list`、`to_confirm_list`、`review_questions`、`unverifiable_list`、`next_checklist`、`ohlcv_section`）+ 8 个 L2 占位符（`L2_PLACEHOLDERS`，顺序冻结）：`market_data_source_line`、`market_data_as_of_rule`、`market_data_coverage_table`、`market_data_features_table`、`market_data_inclusive_table`、`market_data_interior_table`、`market_data_fill_checks_table`、`market_data_limitations`。模板中每个 `{{...}}` 必须属于这 25 个之一；未知占位符 → `HistoryReviewError(code="template_error")`。`{{disclaimer}}` 可出现多次；其余每个 L2 占位符至少出现 1 次；25 个占位符在模板中均至少出现 1 次。
- 模板结构（冻结骨架；`##`/`###` 章节文本精确、按序；11 个 `##` + 7 个 `###`）：

```text
# {{title}}

- 信息级别：{{info_level}}
- 行情数据：{{market_data_notice}}
- 行情来源：{{market_data_source_line}}
- 行情 as_of 规则：{{market_data_as_of_rule}}
- 期间：{{period_line}}
- 边界说明：{{info_level_notice}}
- 无法验证项：见下文《无法验证项》清单（L2 仅新增工程实现行情特征，规则判定与无法验证项沿用 L0 口径）。
- 免责声明：{{disclaimer}}

## 期间概览

{{summary_line}}

{{period_summary}}

## 行情覆盖与数据质量

{{market_data_coverage_table}}

## 行情特征（engineering_implementation）

{{market_data_features_table}}

### 区间极值 inclusive（含入场 bar 与出场 bar；MFE/MAE 近似上界）

{{market_data_inclusive_table}}

### 区间极值 interior（不含入场 bar 与出场 bar；MFE/MAE 严格下界）

{{market_data_interior_table}}

### 成交价与 1 分钟 bar 区间核对

{{market_data_fill_checks_table}}

### 行情特征边界与不可核项

{{market_data_limitations}}

## 时间线

{{timeline_table}}

## 规则对照

{{rule_comparison_table}}

## 做对 / 做错 / 待确认

### 做对（记录层事实）

{{did_right_list}}

### 做错（记录层缺陷）

{{did_wrong_list}}

### 待确认（L0 口径无法验证）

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

- 模板冻结标题清单：
  - 11 个 `##`（按序）：`## 期间概览`、`## 行情覆盖与数据质量`、`## 行情特征（engineering_implementation）`、`## 时间线`、`## 规则对照`、`## 做对 / 做错 / 待确认`、`## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）`、`## 无法验证项`、`## 下次检查表`、`## OHLCV（v0.2 接口）`、`## 免责声明`。
  - 7 个 `###`（按序）：`### 区间极值 inclusive（含入场 bar 与出场 bar；MFE/MAE 近似上界）`、`### 区间极值 interior（不含入场 bar 与出场 bar；MFE/MAE 严格下界）`、`### 成交价与 1 分钟 bar 区间核对`、`### 行情特征边界与不可核项`、`### 做对（记录层事实）`、`### 做错（记录层缺陷）`、`### 待确认（L0 口径无法验证）`。
- 首屏判定（机检）：渲染后前 20 行必须同时包含 `信息级别`、`L2`、`已读取`（`market_data_notice` 含「已读取本地 OHLCV 行情」）、`不构成投资建议`、`engineering_implementation`。
- 各 L2 占位符渲染格式（冻结；null 一律渲染为 `—`（U+2014）；价格与点位 4 位小数、美元 2 位小数，格式化规则同既有 `_fmt_price`/`_fmt_r`/`_fmt_money`/`_fmt_quantity`）：
  1. `{{market_data_source_line}}` = `source=<source>；label=<label>；no_lookahead=<true|false>；features_total=<n>；computed=<n>；no_data=<n>`（取自 `market_data.source`/`label`/`no_lookahead` 与 `market_data.summary`）。
  2. `{{market_data_as_of_rule}}` = `market_data.as_of_rule` 原样。
  3. `{{market_data_coverage_table}}`：`coverage` 为空 → `（无覆盖项）`；否则表头 `| root | symbols | data_start | data_end | bars_used | features | computed | no_data |`，分隔行 `|---|---|---|---|---|---|---|---|`，按 `coverage` 顺序每项一行，`symbols` 以 `, ` 连接，`data_start`/`data_end` 为 null 时 `—`。
  4. `{{market_data_features_table}}`：`features` 为空 → `（无行情特征）`；否则表头 `| feature_id | kind | symbol | side | status | no_data_reason | as_of | window_bars | minutes_span | missing_minutes | multiplier |`，分隔行 `|---|---|---|---|---|---|---|---|---|---|---|`，每特征一行：`no_data_reason`/`minutes_span`/`missing_minutes`/`multiplier` 为 null 时 `—`；`multiplier` 4 位小数（如 `20.0000`）。
  5. `{{market_data_inclusive_table}}`：`features` 为空 → `（无行情特征）`；否则表头 `| feature_id | bars | min_low | max_high | mfe_points | mae_points | mfe_usd | mae_usd |`，分隔行 `|---|---|---|---|---|---|---|---|`，每特征一行（`excursion.inclusive`）；`min_low`/`max_high` 4 位小数、`mfe_points`/`mae_points` 4 位小数、`mfe_usd`/`mae_usd` 2 位小数；null → `—`。
  6. `{{market_data_interior_table}}`：格式同 5，取 `excursion.interior`。
  7. `{{market_data_fill_checks_table}}`：全部特征均无 `fill_bar_checks` → `（无成交核对项）`；否则表头 `| feature_id | fill_id | action | time | price | bar_timestamp | bar_found | bar_low | bar_high | in_range | bar_range_position |`，分隔行 `|---|---|---|---|---|---|---|---|---|---|---|`，按特征顺序 + fill 顺序每项一行；`fill_id` null → `—`；`price`/`bar_low`/`bar_high`/`bar_range_position` 4 位小数；`bar_found` 渲染 `true`/`false`；`in_range` 为 null → `—`，否则 `true`/`false`；`bar_range_position` null → `—`。
  8. `{{market_data_limitations}}`：每条一行 `- <item>`（`limitations` 顺序）；空 → `（无）`。
- `render_history_markdown(report, template_path=None)` 行为（冻结）：
  - `template_path is None` 且 `isinstance(report, dict)` 且 `report.get("info_level") == "L2"` → 使用默认 L2 模板 `templates/history-review-l2.md`；否则使用默认 L0 模板 `templates/history-review.md`（L0 行为不变）。
  - `template_path` 显式给出 → 始终使用给定模板（L2 报告配 L0 模板允许；L2 报告配临时模板 `X {{info_level}} Y\n` → `X L2 Y\n`）。
  - 占位符白名单为 25 个；出现未知占位符 → `template_error`；模板缺失/不可读 → `template_error`。
  - 报告校验：基础 20 键与既有类型校验同 L0；当 `report.get("info_level") == "L2"` 时**必须**有 `market_data` 且为 `dict`，且其 9 键齐全、`summary` 为 dict 且 8 键齐全、`coverage` 为 list 且每项为 dict 且 8 键齐全、`limitations` 为 list、`features` 为 list，且每个 feature 为 dict、19 键齐全、`window` 为 dict 且 5 键齐全、`fill_bar_checks` 为 list 且每项 10 键齐全、`excursion` 为 dict 且 `inclusive`/`interior` 均为 dict 且各 7 键齐全；数值字段类型不符（`str` 当数值等）→ `template_error`。L2 报告缺 `market_data`、`market_data` 非 dict、缺键、子结构缺键/类型不符 → `template_error`。
  - 非 L2 报告（如 L0）使用含 L2 占位符的模板（如显式指定 L2 模板）→ `template_error`。
  - `{{ohlcv_section}}` 沿用既有 3 行渲染（对 L2 报告首行为 `- supported=true；version=v0.2；no_lookahead_required=true`，第 3 行为 `OHLCV_NOTICE_L2`）。
  - 渲染是纯函数：同一 report + 同一模板两次渲染逐字节一致；不写文件；输出必以 `\n` 结尾；不含运行时间、本机路径、临时目录。

### 4.6 合成 fixtures、L2 样例与 CLI 期望（冻结）

**合成 fixtures（3 个文件，新建；纯合成、2030 年、ASCII）**：

| 路径 | 表头（首行，精确） | 时间戳格式（全部行） | root |
|---|---|---|---|
| `tests/fixtures/synthetic/ohlcv_nq_synthetic.csv` | `ts_event,open,high,low,close,volume` | `YYYY-MM-DD HH:MM:SS+00:00` | NQ |
| `tests/fixtures/synthetic/ohlcv_es_synthetic.csv` | `ts_event,open,high,low,close,volume` | `YYYY-MM-DDTHH:MM:SSZ` | ES |
| `tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv` | `timestamp,open,high,low,close,volume` | `YYYY-MM-DDTHH:MM:SS+00:00` | MNQ |

- 全部行须满足 §4.3 CSV 校验（时间戳秒为 `00`、严格递增、OHLC 有限且 `> 0`、`high >= max(open, close, low)`、`low <= min(open, close, high)`、`volume >= 0`）；每文件数据行数 `>= 1` 且 `<= 400`；文件内容纯 ASCII（无中文、无 `@`、无本机绝对路径片段、无语料目录名 token）；数值为合成占位值，不得与用户本地真实行情逐行相同，不得含真实交割单信息。
- 覆盖要求（对应 `evals/seed/synthetic_ledger.csv` 6 笔交易）：
  - NQ 文件覆盖 `SYN-0001`（2030-01-15 14:30–14:48）、`SYN-0002`（2030-01-16 15:10–15:42）、`SYN-0005`（2030-02-11 14:35–15:05）的窗口；
  - ES 文件覆盖 `SYN-0003`（2030-02-03 14:45–15:20）、`SYN-0004`（2030-02-04 15:00–15:25）的窗口；
  - MNQ 文件覆盖 `SYN-0006`（2030-02-18 14:40–15:12）的窗口；
  - 「覆盖窗口」= 对 `[floor_min(entry_time), exit_time]` 内的**每一分钟**都有对应 bar（该分钟 bar 起始时间）**除**下述故意缺口；
  - **故意缺口**：3 个文件合计至少 1 个缺分钟、且每个窗口至多 1 个缺分钟；缺口分钟必须是窗口内部分钟（不是任何 fill 的 `floor_min(fill_time)`，即 12 个种子 fill 的分钟 bar 必须全部存在）；缺口使至少 1 个特征的 `window.missing_minutes >= 1`；
  - 允许包含窗口外相邻分钟 bar（可选，至多每窗口前后各 2 根）；不得包含其它 root 的 bar（单文件单 root）。
- 由 fixtures + 种子得到的 L2 报告锚点（冻结，供样例与检查块）：`market_data.summary = {"features_total": 6, "computed": 6, "no_data": 0, "trades": 6, "open_positions": 0, "fill_checks_total": 12, "fill_checks_bar_found": 12, "fill_checks_in_range": 12}`；`coverage` 的 root 依次为 `["ES", "MNQ", "NQ"]` 且每项 `bars_used >= 1`、`computed == features`、`no_data == 0`；6 个特征全部 `status="computed"`、`as_of == 对应 trade 的 exit_time`、`label="engineering_implementation"`；至少 1 个特征 `window.missing_minutes >= 1`；全部 12 个成交价落在对应分钟 bar 的 `[low, high]` 内。

**L2 样例报告 `examples/reports/history-review-l2-sample.md`**：

- 生成口径（唯一冻结）：`review_history("evals/seed/synthetic_ledger.csv", ohlcv=CsvOHLCVAdapter({"NQ": "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv", "ES": "tests/fixtures/synthetic/ohlcv_es_synthetic.csv", "MNQ": "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv"}))` 经 `render_history_markdown(report)`（自动选 L2 模板）的输出；必须与下列 CLI 输出逐字节一致：

```text
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger evals/seed/synthetic_ledger.csv \
  --ohlcv NQ=tests/fixtures/synthetic/ohlcv_nq_synthetic.csv \
  --ohlcv ES=tests/fixtures/synthetic/ohlcv_es_synthetic.csv \
  --ohlcv MNQ=tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv \
  --out-md examples/reports/history-review-l2-sample.md
```

- 上述 CLI 的 stdout 单行摘要（精确期望；`strip()` 后逐字节相等）：
  `info_level=L2 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17 market_features=6 market_computed=6 market_no_data=0`
- 样例要求：行数 `80 <= lines <= 600`、以 `\n` 结尾；与上述渲染输出逐字节相等；必须含 `信息级别`、`L2`、`已读取`、`不构成投资建议`、`engineering_implementation`、`inclusive`、`interior`、`mfe_points`、`mae_points`、`mfe_usd`、`mae_usd`、`in_range`、`bar_found`、`bar_range_position`、`missing_minutes`、`visible_bars`、`v0.2`、`SYN-0001`…`SYN-0006`、`REVIEW-1`…`REVIEW-5`、`Q1`、`Q8`、`§10.1`、`§10.2`、`—`；不得含 `2026-`、本机绝对路径片段或语料目录名 token。L0 样例 `examples/reports/history-review-sample.md` 不改（sha256、158 行）。
- CLI 其他期望（冻结）：
  - L0 无 `--ohlcv`、有 `--out-md`：stdout 与 v0.1.0 逐字节相同（见 §4.1.3）；
  - 带 `--ohlcv` 且带 `--start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z`（3 个 root）：退出 0；stdout 含 `trades=4` 与 `market_features=4`（`trades=4 open_positions=0` 的 4 笔为 SYN-0003..0006，对应 4 个特征：ES×2、MNQ×1、NQ×1）；
  - 带 `--ohlcv` 不给 `--out-md`：stdout 为 L2 Markdown 全文，等于上述 `render_history_markdown` 输出；
  - `--ohlcv` 格式错误（`NQ`、`NQ=`、`=path`、`XYZ=path`、重复 `NQ=a --ohlcv NQ=b`）→ 退出 2，stderr 含 `ERROR: bad_ohlcv:`；`--ohlcv NQ=<不存在或坏 CSV>` → 退出 2，stderr 含 `ERROR: bad_ohlcv:`。

### 4.7 L0 兼容、测试、文档、CHANGELOG、评测刷新与授权修改（冻结）

**L0 兼容**：`review_history(SEED)` 的 20 键、冻结文本、`ohlcv_interface`、`summary`、样例渲染与 v0.1.0 逐字节相同（规范 JSON sha256 与样例 sha256 见 §4.2）；`templates/history-review.md`（sha256 `a32476c8c9198ea05e0f31d75e97f07a9de501ae24c2bf1365c075e64351c065`，58 行，17 占位符）与 `examples/reports/history-review-sample.md`（sha256 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`，158 行）不改；CLI 无 `--ohlcv` 的输出不变。

**新增测试 `tests/test_history_review_l2.py`**（新建；`REPO_ROOT`/`SRC_DIR` + `sys.path.insert` 模式；纯合成；写入仅 `tmp_path`；不读 `$XINSHEN_CORPUS_DIR`；0 skipped；**passed ≥ 25**）须覆盖：
1. `CsvOHLCVAdapter` 构造（单文件/映射、`roots`、`source=="csv"`、`multipliers` 默认与覆盖、构造错误 `bad_ohlcv`、构造不读文件）；
2. CSV 解析：3 种时间戳格式与归一化、表头别名（`ts_event`/`timestamp`/`datetime`、大小写与空白）、BOM、额外列/乱序、平 bar、`volume=0`、过滤 `[start, end]` 与 `<= as_of`、返回新 list/dict；
3. 坏 CSV 确定性 `bad_ohlcv`：空文件、仅表头、缺列、重复列、时间戳列歧义、非 UTC/无时区/小数秒/非 00 秒/非法日历、重复与倒序时间戳、OHLC 非正/非有限/`high<low` 等、负 volume、列数不匹配、空行、窗口外非法行（整文件校验）、不存在/目录/非 UTF-8、`get_bars` 参数非法（坏 `start`/`end`/`as_of`、`start>end`、未配置 root、未知 symbol）；
4. `review_history(..., ohlcv=...)`：非适配器（`[]`/dict/`True` 等）→ `bad_ohlcv`（不再 `l2_not_supported`）、`context` 先于 `ohlcv`、`ohlcv` 先于 rubric、rubric 先于 period、period 先于 ledger、ledger 错误且适配器 0 次调用；L2 报告 21 键、`info_level="L2"`、`market_data_read=True`、L2 冻结文本、`ohlcv_interface`；L2 与同输入 L0 的 `summary`/`period`/`timeline`/`rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`review_questions`/`next_checklist`/`unverifiable`/`trades`/`open_positions` 相等；L0 回归（20 键、`market_data` 不在 L0）；
5. 防未来函数：截断探针（删除/篡改/追加 `as_of` 之后的 bar 不改变 `market_data`）、leaky adapter（忽略 `as_of` 全量返回 → `market_data` 与正常适配器相同）、录制适配器断言调用参数（trade：`start=floor_min(entry_time)`、`end=as_of=exit_time`；open_position：`start=floor_min(entry_time)`、`end=as_of="9999-12-31T23:59:59Z"`）、`visible_bars(as_of)` 行为与非法参数 `bad_ohlcv`、适配器返回非法结构/非递增/未来非法 bar → `bad_ohlcv`；
6. 行情特征：inclusive/interior 双口径（LONG 与 SHORT 的 MFE/MAE 公式）、`bars==0` → null、不在 0 处钳制（负 MFE/MAE）、ROUND_HALF_UP 舍入（点位 4 位/美元 2 位、先乘乘数后舍入）、乘数 NQ 20 / ES 50 / MNQ 2 / MES 5 与 `multipliers` 覆盖、点差/美元与手算一致；
7. 成交核对：`bar_found`、`in_range`（含闭区间边界）、`bar_range_position`（0/1/中间值/越界 `>1` 与 `<0` 不钳制/一字 bar 为 null）、缺口分钟 `bar_found=false` 且四字段 null、多 fill 顺序；
8. 窗口：`first_bar`/`last_bar`/`bars`/`minutes_span`/`missing_minutes`（含缺口、含 `entry_time`/`exit_time` 非 00 秒的 `floor_min` 行为、同分钟进出）、interior 定义（trade 不含入场/出场 bar；open_position 不含入场 bar、保留末根）；
9. `no_data`：`root_unknown`（root/multiplier 为 null、as_of 仍为 exit_time、适配器不调用）、`root_not_configured`（root 已知、适配器不调用、`roots` 属性）、`no_bars`（适配器调用但窗口无 bar；open_position 的 `as_of=null`）、`coverage`/`summary` 计数、`fill_bar_checks` 全 `bar_found=false`、`excursion` 两窗口 `bars=0` 且 6 项 null；
10. 未平仓：`feature_id=position_id="OPEN-001"`、`kind="open_position"`、`trade_id=null`、`exit_time=null`、`as_of=最后一根可见 bar`、含入场前 bar 不计入、多持仓 `OPEN-001`/`OPEN-002`；
11. 键集合/键序精确（`market_data` 9、`summary` 8、`coverage[]` 8、`features[]` 19、`window` 5、`fill_bar_checks[]` 10、`excursion` 2 + 7/7）与 `limitations` 12 条；`label`/`not_rule_citation`/`as_of_rule`；
12. 不倒推：盈亏翻转（仅 `pnl_usd` 变号）→ `did_right`/`did_wrong`/`to_confirm` 与 `market_data` 不变；缺止损交易配极端有利行情 → `did_wrong` 与 L0 相同；`rule_comparison` 全 `unknown`、`pass=0`/`fail=0`；
13. 模板/渲染：L2 模板 25 占位符与 11+7 标题、首屏 5 关键词、自动选 L2 模板、显式 L0 模板可渲染 L2 报告、临时模板 `X {{info_level}} Y` → `X L2 Y`、未知占位符/缺 `market_data`/坏 `market_data`/L0 报告配 L2 模板 → `template_error`、`—` 渲染；
14. 样例与 CLI：L2 样例与渲染逐字节一致、CLI `--ohlcv`（3 root）stdout 摘要精确行与 `--out-md` 字节一致、`--ohlcv` 格式错误/坏 CSV 退出 2 且 stderr 含 `ERROR: bad_ohlcv`、L0 `--out-md` stdout 不变、`--help` 含 `--ohlcv` 且不含 `--context`；
15. 确定性：两次 `review_history(..., ohlcv=...)` 规范 JSON 一致、两次 `render_history_markdown` 一致、两次 CLI `--out-json`/`--out-md` 字节一致；L2 JSON/MD 不含 `2026-`、本机绝对路径片段、语料目录名 token；
16. 禁用词：新测试文件与 L2 渲染产物中禁用收益承诺词与禁用行情方向词字面量 0 命中（词表以字符串拼接构造）。
- 文件内须出现字面量（机检）：`CsvOHLCVAdapter`、`review_history`、`render_history_markdown`、`HistoryReviewError`、`bad_ohlcv`、`visible_bars`、`as_of`、`no_data`、`root_unknown`、`root_not_configured`、`no_bars`、`inclusive`、`interior`、`mfe_points`、`mae_points`、`mfe_usd`、`mae_usd`、`bar_range_position`、`in_range`、`bar_found`、`missing_minutes`、`fill_bar_checks`、`engineering_implementation`、`market_data`、`L2`、`--ohlcv`、`ohlcv_nq_synthetic.csv`、`ohlcv_es_synthetic.csv`、`ohlcv_mnq_synthetic.csv`、`history-review-l2-sample.md`、`evals/seed/synthetic_ledger.csv`；并含正则 `确定性|determinis` 与 `防未来函数|未来函数|lookahead|截断`；禁用行情方向词与收益承诺词不得以字面量出现（须拼接构造）。

**既有测试 `tests/test_history_review.py` 的授权最小修改**（仅 3 处断言替换 = 删 3 行 + 增 3 行，其余字节不变；pytest 用例数保持 50，顶层 `def test_` 31 个与 main 一致）：
1. `test_ohlcv_interface_and_l1_l2_rejections` 中 `assert excinfo.value.code == "l2_not_supported"`（第 861 行循环内、第 869 行末尾，共 2 处）→ `assert excinfo.value.code == "bad_ohlcv"`；
2. `test_cli_errors_and_help` 中 `assert "--ohlcv" not in help_result.stdout`（第 1252 行）→ `assert "--ohlcv" in help_result.stdout`（`assert "--context" not in help_result.stdout` 保留）。
- 机检约束（C7）：`git diff --unified=0 main -- tests/test_history_review.py` 的删除行仅允许为「含 `assert` 且含 `l2_not_supported`」或「含 `--ohlcv` 且含 `not in help_result.stdout`」；新增行仅允许为「含 `assert` 且含 `bad_ohlcv`」或「含 `--ohlcv` 且含 `in help_result.stdout` 且不含 `not in`」；删除行数 ≤ 6、新增行数 ≤ 6；删除含 `l2_not_supported` 的行 ≥ 2、删除含 `--ohlcv` 的行 ≥ 1、新增含 `bad_ohlcv` 的行 ≥ 2、新增含 `--ohlcv` 的行 ≥ 1；顶层 `def test_` 数 == 31（与 main 一致：main 上 `grep -c '^def test_' tests/test_history_review.py` = 31；pytest 用例数 50 含 `@pytest.mark.parametrize` 展开）。

**使用文档 `docs/usage/history-review.md`**（改）：行数 ≥ 250；保留既有 7 个二级标题并按序：`## 用法`、`## 输入`、`## 报告结构`、`## L0 边界与无法验证项`、`## OHLCV 适配接口（v0.2）`、`## 限制`、`## 复现命令`；新增 4 个二级标题（文本精确，各出现 1 次，均位于 `## 限制` 之前或 `## 复现命令` 之前均可）：`## L2 用法（本地 OHLCV 行情）`、`## L2 输入：OHLCV CSV 与 CsvOHLCVAdapter`、`## L2 行情特征口径（engineering_implementation）`、`## L2 边界、限制与不可核项`；既有 26 个关键词全部保留：`不构成投资建议`、`未读取行情`、`L0`、`review_history`、`render_history_markdown`、`parse_ledger`、`§10.1`、`§10.2`、`REVIEW-2`、`REVIEW-4`、`OHLCV`、`防未来函数`、`XINSHEN_CORPUS_DIR`、`无法验证`、`visible_bars`、`HistoryReviewError`、`l2_not_supported`、`timeline`、`rule_comparison`、`did_right`、`did_wrong`、`to_confirm`、`review_questions`、`next_checklist`、`unverifiable`、`period`；新增关键词：`L2`、`CsvOHLCVAdapter`、`--ohlcv`、`ROOT=PATH`、`ts_event`、`+00:00`、`UTC`、`market_data`、`engineering_implementation`、`inclusive`、`interior`、`MFE`、`MAE`、`multiplier`、`MNQ`、`MES`、`bad_ohlcv`、`no_data`、`missing_minutes`、`fill_bar_checks`、`as_of`、`no_lookahead`、`bar_found`、`in_range`、`history-review-l2-sample.md`、`ohlcv_nq_synthetic.csv`、`ohlcv_es_synthetic.csv`、`ohlcv_mnq_synthetic.csv`、`evals/seed/synthetic_ledger.csv`、`不再抛出`；必须写明 `l2_not_supported` 不再抛出（保留为历史/保留错误码）且文档不得再出现「未启用 OHLCV 行情层」的现在时表述；复现命令须给出 L2 样例生成命令（l2sample）、L2 CLI 示例、测试命令（含 hostile env）；不得含本机绝对路径、个人邮箱、禁用词正向表述、禁用行情方向词字面量。

**`CHANGELOG.md`**（改，非发布）：`## [Unreleased]` 与 `## [0.1.0] - 2026-12-29` 两个标记保留且顺序不变；`[0.1.0]` 段与 main 版逐字节相同（不得改发布记录）；`[Unreleased]` 段须：含 `### Added`；含一条 L2 条目（含 `history-review`、`L2`、`CsvOHLCVAdapter`、`OHLCV` 关键词，写明未发布）；含字面量 `（暂无）`；不含 `ITER-` 子串；不含版本号日期标题（如 `## [0.2.0]`）。格式示例（可微调措辞，但上述机检项须满足）：

```text
## [Unreleased]

### Added

- 历史复盘（history-review）L2 增量（未发布）：本地 CSV OHLCV 适配器 `CsvOHLCVAdapter`（`src/premise_distill/review/ohlcv.py`）、`review_history(..., ohlcv=...)` L2 报告（`market_data`、防未来函数 `visible_bars(as_of)`、`engineering_implementation` 行情特征）、`templates/history-review-l2.md`、`examples/reports/history-review-l2-sample.md`、`tests/test_history_review_l2.py`、合成 OHLCV fixtures 与 CLI `--ohlcv ROOT=PATH`；L0 输出保持不变。

### Changed

- （暂无）
```

**评测结果刷新（非发布）**：
- `evals/results/v0.1.0.json` 必须等于 `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --out <临时文件>` 的输出字节（规范 JSON、`ok=true`、`summary.passed==429`、`summary.suites_failed==0`）；相对 main 版仅允许 `suites.compliance.metrics.files_scanned` 变化（预期 `138 → 145`：新增 `ohlcv.py`、L2 模板、L2 样例、L2 测试、3 个 CSV fixture 共 7 个被扫描文件；若新增被扫描文件数不同，以真实 runner 输出为准且必须 `>= 145`）；其余字段与 main 版深度相等；10 类合规违规计数全 0；`record_review` 指标不变（`info_level="L0"`、`markdown_lines=158`、`market_data_read=false`）；`determinism` 5 对全 true。
- `docs/evals/eval-report-v0.1.md`：把 3 处 `files_scanned` 数字（第 133、170 行 `files_scanned=138`、第 149 行 `` `files_scanned` 138 ``）替换为 artifact 的 `files_scanned=<n>`（保持原记号形式不变：2 处 `files_scanned=<n>` + 1 处 `` `files_scanned` <n> ``；不得残留 138，即 `files_scanned=138` 与 `` `files_scanned` 138 `` 均不得出现）；其余内容不变（既有 `tests/test_eval_full.py` 报告结构断言保持通过）。
- `evals/run_all.py`、`.github/workflows/ci.yml` 不改（CI 仍 `cmp -s evals/results/v0.1.0.json`）。

### 4.8 引用与合规（冻结）

- **引用**：L2 报告中的引用字段（`rule_comparison`、`review_questions`、`next_checklist` 的 `citations`）与同输入 L0 报告完全相同，仍为 `knowledge/rules/a-plus-rubric.json` 既有 148 条引用的四字段精确子集；不新增、不改写、不编造 locator/quote；`market_data` 内**不得**出现 `citations`、`source_id`、`rule_id`、`quote` 等引用字段；不新增 `knowledge/` 文件、不改 rubric、不改 `knowledge/source_manifest.json`；不引入其它体系或通用 ICT 规则作为判定来源。
- **公开合规扫描**（与 `evals/run_all.py::scan_compliance` 同口径，覆盖目录 `src`、`scripts`、`config`、`templates`、`docs/usage`、`docs/evals`、`docs/releases`、`examples`、`evals/results`、`evals/seed`、`tests`、`knowledge/rules`、`knowledge/teaching`、`skills` + 显式文件 `CHANGELOG.md` 等）：10 类违规全 0（收益承诺词按标记语境、行情方向词零容忍、本机路径、个人邮箱、凭据、新文件字面量、体系隔离、语料 token、哈希文件中文、免责声明）；新增文件（`ohlcv.py`、`templates/history-review-l2.md`、`examples/reports/history-review-l2-sample.md`、`tests/test_history_review_l2.py`、3 个 CSV fixtures、刷新后的 `evals/results/v0.1.0.json` 与 `docs/evals/eval-report-v0.1.md`）与改动文件（`history_review.py`、`review/__init__.py`、`docs/usage/history-review.md`、`CHANGELOG.md`、`evals/results/v0.1.0.json`）均 0 违规。
- **隐私 / 卫生**：新增与改动文件不含本机绝对路径片段（定义：`/`+`mnt/`、`/`+`home/`、`/`+`Users/`、Windows 盘符路径；下称「本机绝对路径片段」）、个人邮箱（仓库邮件扫描器白名单中的 noreply 形态除外）、凭据/私钥形状、`xsec_token` 取值；fixtures 为纯 ASCII；待提交文件集合不含 `data/`、媒体、`.raw.txt`、`transcripts*/discord/notion/corpus/cleaned/`、`token` 路径片段、`@`、`.sqlite/.db`；文件名匹配个人交割单模式的路径仅可位于 `tests/fixtures/synthetic/`；语料目录名 token 指 `XinShen` 与 `Trades` 连写的目录名（报告、样例、fixtures、新增文档与测试中不得出现）。
- **真实数据边界**：仓库中不出现任何真实行情行或真实交割单行；L2 样例与 fixtures 均为 2030 年合成数据；文档不得声称任何胜率/收益/方向判断。

## 5. 冻结 AC 表

| AC | 验收标准 | 检查 / 命令 | 阈值 | 证据路径 | 判定人 |
|---|---|---|---|---|---|
| **AC1** 交付物 / API / CLI / 依赖 / 路径卫生 / 未改动文件 | ① §1 表交付物齐备（`ohlcv.py`、`history_review.py`、`review/__init__.py`、`templates/history-review-l2.md`、`tests/test_history_review_l2.py`、`tests/test_history_review.py`、3 个 CSV fixtures、`examples/reports/history-review-l2-sample.md`、`docs/usage/history-review.md`、`CHANGELOG.md`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`；`templates/history-review.md` 与 `examples/reports/history-review-sample.md` 仍在）；② review 包源码仅导入标准库 + `premise_distill`，无网络/LLM/`openpyxl`/`pandas`/`xlrd`/`numpy`/`yaml`；`ohlcv.py` 顶层不导入 `history_review`；`ohlcv.__all__` 恰 4 名字、`ROOT_SYMBOLS`/`DEFAULT_MULTIPLIERS`/`symbol_root` 口径正确；③ 全新解释器先导入 `premise_distill.review.ohlcv` 与 `from premise_distill.review import CsvOHLCVAdapter, OHLCVAdapter, visible_bars` 均成功；`review_history`/`CsvOHLCVAdapter.__init__`/`CsvOHLCVAdapter.get_bars`/`render_history_markdown` 签名精确（§4.1）；`pkg.__all__` 仍为 6 名字、`pkg.__dir__()==sorted(pkg.__all__)`；`CsvOHLCVAdapter` 满足 `isinstance(..., OHLCVAdapter)`；④ `python3 -m premise_distill.review.history_review --help` 退出 0、含既有 8 个 flag 与 `--ohlcv`、`ROOT=PATH`，不含 `--context`；`entry_review --help` 仍含 `--ledger/--context/--out-json/--out-md` 且退出 0；⑤ `pyproject.toml` 仍 `dependencies = []` 且无禁用库；`ci.yml` 仍 `python -m pip install pytest PyYAML` 且无禁用库；`git diff main --name-only` 对 `pyproject.toml`、`.github/workflows/ci.yml`、`entry_review.py`、`templates/history-review.md`、`examples/reports/history-review-sample.md`、`knowledge/rules/a-plus-rubric.json`、`evals/seed`、`evals/run_all.py`、`skills`、`scripts`、`src/premise_distill/ledger` 为空；`tests/` 下 diff 仅允许 `tests/test_history_review.py`（及新文件）；⑥ 待提交文件集合（`git ls-files --cached --others --exclude-standard`，兼容提交前/后）无 `data/`、`.env`、密钥、媒体、`.raw.txt`、`transcripts*/discord/notion/corpus/cleaned/`、`token` 片段、`@`、`.sqlite/.db`；个人交割单文件名模式仅可位于 `tests/fixtures/synthetic/`；交付物均在待提交集合；3 个 CSV fixtures 纯 ASCII 且不含 `@`、本机绝对路径片段、语料目录名 token。 | C1 | 全部断言通过；`errs=0` | C1 输出；`docs/testing/ITER-20261229-10-history-review-l2-raw/` | QA `qa-iter10` 执行；Leader 终验 |
| **AC2** L2 报告契约与 L0 兼容（21 键 / 冻结文本 / `ohlcv_interface` / 不变量 / 校验顺序 / `l2_not_supported` 不再抛出） | ① `review_history(SEED)`：20 键同序、`info_level="L0"`、`market_data_read=false`、无 `market_data`；规范 JSON（`sort_keys=True, separators=(",",":")`）sha256 == `1e4587b9b56e5982d615fa7e1112ffd85c815d183f5ff99c919afce0b28f7e43`；`render_history_markdown` sha256 == `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`、158 行；② `review_history(SEED, ohlcv=CsvOHLCVAdapter({NQ,ES,MNQ 三 fixtures}))`：21 键（L0 20 键同序 + 末尾 `market_data`）；`schema_version="1.0"`、`report_type="history-review"`、`info_level="L2"`、`market_data_read=true`；`info_level_notice`/`market_data_notice`/`ohlcv_interface.notice` 与 §4.2 冻结文本逐字符相等；`disclaimer` 与 L0 相同；`ohlcv_interface` 6 键同序且 `supported=true`、`version="v0.2"`、`no_lookahead_required=true`、`adapter_protocol`/`visible_bars_function` 同 L0、`notice=OHLCV_NOTICE_L2`；③ 不变量：`disclaimer`/`period`/`summary`/`timeline`/`rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`review_questions`/`next_checklist`/`unverifiable`/`trades`/`open_positions` 的规范 JSON 与同输入 L0 报告逐字节相等；④ 校验顺序与错误码：`context={}`+`ohlcv=[]` → `bad_context`；`ohlcv` ∈ `[]`/`{}`/`{"symbol":"NQZ30","bars":[]}`/`True`/`False`/`0`/`"csv"`/`object()` → `bad_ohlcv`（且绝不等于 `l2_not_supported`）；`ohlcv=[]`+坏 rubric → `bad_ohlcv`；adapter+坏 rubric → `bad_rubric`；`ohlcv=[]`+`start="bad"` → `bad_ohlcv`；adapter+`start="bad"` → `bad_period`；坏 ledger 路径/`{"trades":"x"}`+录制适配器 → `LedgerError`/`bad_ledger_data` 且适配器调用 0 次；`HistoryReviewError` 仍为 `ValueError` 子类、`.code`/`.detail` 可用；⑤ L2 报告 JSON 与 Markdown 不含 `2026-`、本机绝对路径片段、语料目录名 token。 | C2 | 全部探针断言通过；`errs=0` | C2 输出；`tests/test_history_review_l2.py` | QA 执行；领域审校复核；Leader 终验 |
| **AC3** `CsvOHLCVAdapter` 输入契约与确定性错误 | ① 构造：单文件 `CsvOHLCVAdapter(path, symbol="NQZ30")` 与映射 `{"NQ": path}` 行为一致；`roots` 升序、`source=="csv"`、`multipliers` 默认 `{"MNQ":2.0,"NQ":20.0,"MES":5.0,"ES":50.0}` 且可被 `multipliers={"NQ":25.5}` 覆盖；构造不读文件（不存在的路径构造成功、`get_bars` 时 `bad_ohlcv`）；构造错误（`None`/`123`/`[]`/`{}`/空路径/非 str 路径/未知或小写 root/单文件缺 symbol/未知 symbol/映射+symbol 同给/坏 multipliers`{"NQ":0}`、`-1`、`True`、`"20"`、`nan`、未知键）全 `bad_ohlcv`；② 解析：三种时间戳格式 `T...Z`、`空格...+00:00`、`T...+00:00` 归一化为 `...Z`；表头别名 `ts_event`/`timestamp`/`datetime`、大小写与两端空白、乱序、额外列忽略、BOM 忽略；`high==low` 平 bar 与 `volume=0` 合法；`get_bars` 过滤 `start <= ts <= end` 且 `ts <= as_of`（闭区间边界含等号、`as_of` 非 00 秒有效）、升序；返回新 list 与新 dict、键与顺序恰 6 个、OHLCV 为 float；③ 坏文件全 `bad_ohlcv`：空文件、仅表头、缺必需列、无时间戳别名、时间戳列歧义、重复列、列数不匹配、中间空行、非法时间戳（naive、空格+Z、`+01:00`、小数秒、`14:30:30Z`、`2030-02-30`、`2030-13-01`、小写 `z`）、重复时间戳、倒序时间戳、OHLC 非正/非有限/非数字、`high < max(open,close,low)`、`low > min(open,close,high)`、负 volume、窗口外非法行（整文件校验）、不存在文件、目录、非 UTF-8；④ `get_bars` 参数非法（坏/非 str `start`/`end`/`as_of`、`start > end`、未知 symbol、空 symbol、未配置 root、非 str symbol）→ `bad_ohlcv`；⑤ 错误统一 `HistoryReviewError`、`code=="bad_ohlcv"`、`detail` 非空、`"bad_ohlcv" in str(err)`；全新解释器先导入 `review.ohlcv` 后构造错误仍为同一 `HistoryReviewError` 类（无循环导入）。 | C3 | 全部探针断言通过；`errs=0` | C3 输出；`tests/test_history_review_l2.py` | QA 执行；领域审校复核；Leader 终验 |
| **AC4** 防未来函数（截断探针 + leaky adapter + 调用参数 + 返回校验） | ① 截断探针（构造 1 笔 trade + 合成 CSV）：`as_of` 之后存在极端 bar（high 999/low 0.001 量级）的 CSV 与「篡改/追加/删除 `as_of` 之后 bar」的 CSV 以及「仅保留窗口内 bar」的 CSV，三者 `market_data` 规范 JSON 逐字节相同；`excursion.inclusive.max_high`、`min_low` 不受未来 bar 影响；`coverage.data_end <= 各特征 as_of`；② leaky adapter：忽略 `start`/`end`/`as_of` 全量返回 bars（含入场前 bar 与 `as_of` 后极端 bar，`source="csv"`）的适配器与正常 CSV 适配器的 `market_data` 规范 JSON 逐字节相同（未来 bar 被过滤而非报错）；无 `source` 属性的通用适配器 → `market_data.source == "adapter"`；③ 录制适配器断言每次调用恰 1 次、参数精确：trade 为 `(symbol, floor_min(entry_time), exit_time)` 且 `as_of=exit_time`；open_position 为 `(symbol, floor_min(entry_time), "9999-12-31T23:59:59Z")` 且 `as_of="9999-12-31T23:59:59Z"`；调用顺序 == 特征顺序；`root_unknown`/`root_not_configured` 时调用 0 次；④ 适配器返回校验（全 `bad_ohlcv`）：返回非 list/tuple、bar 非 dict、缺键、`timestamp` 非规范 UTC 或秒非 00、OHLC 非有限/非正、`high<low`、`volume<0`、时间戳重复或倒序、未来 bar 本身非法（`high<low`）；适配器抛其它异常 → `bad_ohlcv`；抛 `HistoryReviewError("bad_ohlcv", ...)` 原样传播；⑤ 静态：`src/premise_distill/review/history_review.py` 源码中 `visible_bars(` 出现 ≥ 2 次（定义 + L2 调用）；每个特征 `window.last_bar <= as_of`、每个 `fill_bar_checks[].bar_timestamp <= as_of`。 | C4 | 截断探针 0 差异；leaky 0 差异；调用参数 100% 匹配；非法返回 100% `bad_ohlcv` | C4 输出；`tests/test_history_review_l2.py` | QA 执行；领域审校复核；Leader 终验 |
| **AC5** 行情特征语义（窗口 / 成交核对 / MFE·MAE 双口径 / 乘数美元 / `no_data` / 未平仓 / 不倒推） | ① 受控合成探针（种子外 `tmp_path` 构造）：LONG 含 `as_of` 前后 bar → inclusive 5 bars / interior 3 bars、`mfe=max_high-entry`、`mae=entry-min_low`、×20 美元；SHORT → `mfe=entry-min_low`、`mae=max_high-entry`；interior 可为负且不钳制（`mae_points=-0.2`、`mfe_points=-6.0` 等）；缺口探针 `bars`/`minutes_span`/`missing_minutes=1`、缺口分钟 fill `bar_found=false` 四字段 null；平 bar `bar_range_position=null`、`in_range=true`；越界 fill `in_range=false` 且 `bar_range_position` 为 `2.0000`/`-1.0` 量级不钳制；ROUND_HALF_UP 探针（`0.00025`→`0.0003` 点、`×20`→`0.01` 美元；`0.00015`→`0.0002` 点、`×20`→`0.00` 美元）；ES 乘数 50、MNQ 乘数 2、`multipliers` 覆盖生效；非 00 秒 `entry_time`/`exit_time` 的 `floor_min` 行为与 interior 边界（trade 不含入场/出场分钟 bar）；② 键集合与键序精确：`market_data` 9、`summary` 8、`coverage[]` 8、`features[]` 19、`window` 5、`fill_bar_checks[]` 10、`excursion` 2 + `inclusive/interior` 各 7；`label=="engineering_implementation"`、`not_rule_citation==NOT_RULE_CITATION_TEXT`、`as_of_rule==AS_OF_RULE_TEXT`、`no_lookahead is True`、`enabled is True`、`limitations==LIMITATIONS`（12 条逐字符相等，合并文本含 `HTF`/`DOL`/`清扫`/`位移`/`IFVG`/`CISD`/`SMT`/`PDA`/`盘前`/`滑点`）；③ `summary`/`coverage` 计数与探针实测一致（`coverage` 仅含非 null root、按 root 升序；`bars_used` 为 distinct timestamp 并集；`data_start/data_end` 为 computed 特征窗口 bar 最小/最大）；④ `no_data`：`root_unknown`（`root=null`、`multiplier=null`、`as_of=exit_time`、不调用适配器）、`root_not_configured`（root 已知、`multiplier` 默认、不调用适配器）、`no_bars`（调用适配器、窗口无 bar；trade `as_of=exit_time`；open_position `as_of=null`）；三者 `window` 为 `null/null/0/null/null`、`excursion` 两窗口 `bars=0` 且 6 项 null、`fill_bar_checks` 全 `bar_found=false` 且低高/`in_range`/`bar_range_position` 为 null；⑤ 未平仓：`feature_id==position_id=="OPEN-001"`、`kind="open_position"`、`trade_id=null`、`exit_time=null`、`as_of=窗口最后一根可见 bar`、入场前 bar 不计入、inclusive 含入场 bar、interior 不含入场 bar但保留末根、多持仓 `OPEN-001`/`OPEN-002`；⑥ 特征顺序 = trades 原序 + open_positions 原序；⑦ 不倒推：仅 `pnl_usd` 变号 → `market_data`/`did_right`/`did_wrong`/`to_confirm` 不变；缺止损交易配极端有利行情 → `did_wrong` 与 L0 相同、`rule_comparison` 全 `unknown`（`pass=0`/`fail=0`）。 | C5 | 全部手算期望命中；键序 100% 精确；`limitations` 12 条一致；`errs=0` | C5 输出；`tests/test_history_review_l2.py` | QA 执行；领域审校复核；Leader 终验 |
| **AC6** 模板 / 样例 / CLI stdout / 确定性 | ① `templates/history-review.md` sha256 == `a32476c8c9198ea05e0f31d75e97f07a9de501ae24c2bf1365c075e64351c065`（58 行）；`examples/reports/history-review-sample.md` sha256 == `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`（158 行）；② `templates/history-review-l2.md` 占位符集合 == 25 个（17 + 8）且每项至少出现 1 次、无未知；11 个 `##` 标题按序、7 个 `###` 标题按序（§4.5 清单）；③ `render_history_markdown(l2)`（自动选 L2 模板）与 `render_history_markdown(l2, template_path=L2_TEMPLATE)` 逐字节相同；前 20 行含 `信息级别`、`L2`、`已读取`、`不构成投资建议`、`engineering_implementation`；含 `SYN-0001`…`SYN-0006`、`REVIEW-1`…`REVIEW-5`、`Q1`、`Q8`、`§10.1`、`§10.2`、`visible_bars`、`v0.2`、`inclusive`、`interior`、`mfe_points`、`mae_points`、`mfe_usd`、`mae_usd`、`in_range`、`bar_found`、`bar_range_position`、`missing_minutes`、`—`；以 `\n` 结尾；④ 自动选择与模板错误：L0 报告仍用 L0 模板（`== sample`）；`render_history_markdown(l2, template_path=L0_TEMPLATE)` 成功且含 9 个 L0 `##` 标题；`render_history_markdown(l2, tiny_template "X {{info_level}} Y\n") == "X L2 Y\n"`；未知占位符 `{{nope_xyz}}`（L0/L2 报告）、模板缺失、L2 报告删 `market_data`、`market_data` 非 dict、`market_data.features` 非 list、feature 缺键、`excursion.inclusive` 缺键、`fill_bar_checks` 项缺键、字段类型错 → `template_error`；L0 报告配 L2 模板（显式 `template_path`）→ `template_error`；⑤ 样例：`examples/reports/history-review-l2-sample.md` 存在、`80<=lines<=600`、以 `\n` 结尾、与 `render_history_markdown(review_history(SEED, ohlcv=CsvOHLCVAdapter({三 fixtures})))` 逐字节相等；含 `信息级别`、`L2`、`已读取`、`不构成投资建议`、`engineering_implementation`、`inclusive`、`interior`、`mfe_points`、`mae_points`、`in_range`、`bar_found`、`missing_minutes`、`visible_bars`、`SYN-0001`…`SYN-0006`、`REVIEW-1`…`REVIEW-5`、`Q1`、`Q8`、`§10.1`、`§10.2`、`—`、`防未来函数`；锚点：`summary` 8 值（6/6/0/6/0/12/12/12）、`coverage` root `["ES","MNQ","NQ"]`、≥1 特征 `missing_minutes>=1`、6 特征 `as_of==exit_time`；不含 `2026-`、本机绝对路径片段、语料目录名 token；⑥ CLI：L2 样例命令退出 0、stdout（strip 后）== 冻结 L2 摘要行（`info_level=L2 ... market_features=6 market_computed=6 market_no_data=0`）、`--out-md` 字节 == 样例；L0 `--out-md` stdout == v0.1.0 冻结行；带 `--ohlcv` 不给 `--out-md` → stdout == L2 渲染全文；带 `--ohlcv` + 2 月期间 → stdout 含 `trades=4` 与 `market_features=4`；`--ohlcv` 格式错误（`NQ`、`NQ=`、`=x`、`XYZ=x`、重复 `NQ`）退出 2 且 stderr 含 `ERROR: bad_ohlcv:`；`--ohlcv NQ=<坏 CSV>` 退出 2 且 stderr 含 `ERROR: bad_ohlcv:`；⑦ 确定性：两次 `review_history(..., ohlcv=...)` 规范 JSON 一致、两次 L2 渲染一致、两次 CLI（`--out-json`/`--out-md`）字节一致。 | C6 | 25 占位符；11+7 标题；首屏 5 关键词；样例逐字节一致；CLI 摘要行精确；两跑字节一致 | C6 输出；`templates/history-review-l2.md`；`examples/reports/history-review-l2-sample.md` | QA 执行；合规审校复核；Leader 终验 |
| **AC7** 测试与回归（pytest / hostile env / eval 套件 / artifact 刷新 / 授权 diff） | ① `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、`failed==0`、`skipped==0`、`passed >= 744`（基线 719 + ≥25），且 `passed == 669 + 50 + l2_passed`；② `tests/test_history_review.py` 单独运行退出 0、`passed == 50`、0 skipped；顶层 `def test_` 数 == 31（与 main 一致；pytest 用例数 50 来自 parametrize）；`git diff --unified=0 main -- tests/test_history_review.py` 仅 3 处断言替换（删 3 行 + 增 3 行；删除行仅 `assert`+`l2_not_supported` 或 `--ohlcv`+`not in help_result.stdout`；新增行仅 `assert`+`bad_ohlcv` 或 `--ohlcv`+`in help_result.stdout` 且不含 `not in`；删/增各 ≤6；删含 `l2_not_supported` ≥2、删含 `--ohlcv` ≥1、增含 `bad_ohlcv` ≥2、增含 `--ohlcv` ≥1）；③ `tests/test_history_review_l2.py` 单独运行退出 0、`passed >= 25`、0 skipped，含 §4.7 关键字与正则；④ hostile env `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下 `tests/test_history_review_l2.py`（≥25）与 `tests/test_history_review.py`（50）均退出 0、0 skipped；⑤ `tests/test_repo_hygiene.py tests/test_email_scan.py` 退出 0、`passed == 6`；⑥ `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all` 退出 0、末行匹配 `EVAL_ALL PASS suites=11 passed=\d+ failed=0`、无 `ERR ` 行；`--suite all --out <tmp>` 字节 == `evals/results/v0.1.0.json`；`--suite all --check evals/results/v0.1.0.json` 退出 0 且末行 `EVAL_CHECK PASS suites=11 suite=all`；⑦ artifact：`evals/results/v0.1.0.json` `ok is True`、`summary.passed==429`、`summary.suites_failed==0`、`suites.compliance.metrics.files_scanned >= 145`、10 类违规计数全 0、`suites.record_review.metrics.info_level=="L0"`/`markdown_lines==158`/`market_data_read is False`、`suites.determinism.metrics.pairs_checked==5` 且 5 对全 true；与 main 版 artifact 除 `suites.compliance.metrics.files_scanned` 外深度相等；`docs/evals/eval-report-v0.1.md` 的 3 处 `files_scanned` 数字（第 133、170 行 `files_scanned=<n>`、第 149 行 `` `files_scanned` <n> ``）均等于 artifact 的 `files_scanned`，且不残留 `files_scanned=138` 或 `` `files_scanned` 138 ``。 | C7 | `total_passed >= 744`；`history == 50`；`l2 >= 25`；hostile 通过；eval `EVAL_ALL PASS`；artifact 仅 `files_scanned` 变化 | C7 输出；`docs/testing/ITER-20261229-10-history-review-l2-test-report.md` | QA 执行；Leader 终验 |
| **AC8** 文档与合规（usage / CHANGELOG / 合规扫描 / 引用 / fixtures） | ① `docs/usage/history-review.md` ≥ 250 行；7 个既有 `##` 标题按序保留；4 个新 `##` 标题（§4.7 精确文本）齐全；26 个旧关键词 + 30 个新关键词齐全；含 `l2_not_supported` 与 `不再抛出`；不含 `未启用 OHLCV 行情层`；② `CHANGELOG.md`：`[0.1.0]` 段与 main 字节相同；`[Unreleased]` 段含 `### Added`、含 L2 条目（含 `history-review`/`L2`/`CsvOHLCVAdapter`/`OHLCV`）、含 `（暂无）`、不含 `ITER-`、无新版本标题；③ 公开合规扫描（§4.8 范围）0 违规：收益承诺词（标记语境除外）、行情方向词（零容忍）、本机路径、个人邮箱、凭据、新文件字面量、体系隔离、语料 token、哈希文件中文、免责声明；④ 新增/改动交付物（`ohlcv.py`、`history_review.py`、`review/__init__.py`、`templates/history-review-l2.md`、`examples/reports/history-review-l2-sample.md`、`tests/test_history_review_l2.py`、3 个 CSV fixtures、`docs/usage/history-review.md`、`CHANGELOG.md`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`）零违规；⑤ 引用：L2 报告 `rule_comparison`/`review_questions`/`next_checklist` 的 citations 与 L0 相同且为 rubric 既有引用子集；`market_data` 无 `citations`/`source_id`/`rule_id`/`quote` 键；rubric 与 `knowledge/` 无改动；⑥ fixtures 纯 ASCII、无 `@`/本机绝对路径片段/语料目录名 token、年份 2030、行数 ≤400、时间戳格式与表头符合 §4.6。 | C8 | `violations=0`；usage 行数与标题/关键词齐备；CHANGELOG 机检通过；fixtures 合规 | C8 输出；`docs/usage/history-review.md`；`CHANGELOG.md` | QA 执行；合规审校复核；Leader 终验 |
| **AC9** QA 与审校证据 | ① QA 证据：`docs/testing/ITER-20261229-10-history-review-l2-test-plan.md` ≥20 行且含 `AC1`；`docs/testing/ITER-20261229-10-history-review-l2-test-report.md` ≥20 行、含 `通过` 与 `AC1`…`AC9`；`docs/testing/ITER-20261229-10-history-review-l2-raw/` 至少 1 个文件；② 领域审校 `docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md` ≥20 行：自最后一个含「最终结论」的行起至文末的最终结论段（去除 markdown `*`/`_`/反引号后）含 `通过`、不含 `不通过`、含 `驳回：0`（正则 `驳回\s*[:：]\s*0`）；全文（同样归一化后）不含 `最终结论：不通过`、不含非零 `驳回：N`（`[1-9]`）；全文含 `L2`、`engineering_implementation`、`防未来函数`/`visible_bars`/`as_of` 之一、`MFE` 或 `MAE`、`inclusive`、`interior`、`倒推`；③ 合规审校 `docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md` ≥20 行且满足同一最终结论判定，全文含 `引用`、`合规`、`真实行情` 或 `合成`；④ 上述 QA/审校证据文件与 §1 表交付物均在待提交文件集合（`git ls-files --cached --others --exclude-standard`）。 | C9 | `violations=0`；QA/审校证据齐备且最终结论=通过/驳回 0；证据未落盘即 FAIL | C9 输出；`docs/testing/ITER-20261229-10-history-review-l2-test-report.md`；`docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md`；`docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md` | QA 执行（C9 审校后终态复跑）；合规审校复核；Leader 终验 |

### 5.1 单一 bash 检查块（AC1–AC9）

> 用法：在仓库根目录执行本代码块（保存为 `/tmp/req10_check.sh` 后 `bash /tmp/req10_check.sh`；脚本自行 `cd` 到 git 根）。纯只读：不写仓库内任何文件，临时文件仅写 `mktemp -d` 目录；离线；不依赖 `XINSHEN_CORPUS_DIR`。输出逐行 `ERR ...`（失败明细）、`AC<n> PASS` 或 `AC<n> FAIL errors=<k>`，末行 `ALL CHECKS PASS (AC1-AC9)` 或 `SOME CHECKS FAILED (RC=<n>)`，退出码 0 当且仅当 AC1–AC9 全 PASS。待提交文件集合用 `git ls-files --cached --others --exclude-standard`，同时兼容提交前（未 `git add` 的新文件）与提交后（已提交到分支）。

```bash
set -u
if ! command -v git >/dev/null 2>&1; then echo "ERR git not found"; exit 2; fi
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "ERR not a git repository"; exit 2; }
cd "$REPO_ROOT" || { echo "ERR cannot cd to repo root"; exit 2; }
export PYTHONPATH="$REPO_ROOT/src${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
RC=0
TMPD="$(mktemp -d 2>/dev/null || mktemp -d -t req10)"
export REQ10_TMPD="$TMPD"
cleanup() { rm -rf "$TMPD"; }
trap cleanup EXIT

cat > "$TMPD/req10_harness.py" <<'PY'
"""Iteration 10 REQ-20261229-10 检查块公共工具（stdlib only；只读仓库；临时文件只写 REQ10_TMPD）。"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(os.getcwd())
SRC = REPO / "src"
AT = chr(64)
MNT = "/" + "mnt" + "/"
HOME_DIR = "/" + "home" + "/"
USERS_DIR = "/" + "Users" + "/"
CORPUS_TOKEN = "XinShen" + "Trades"
CORPUS_TOKENS = [CORPUS_TOKEN, "transcripts" + "_fixed", "discord" + "_xinshen"]
LOCAL_MARKERS = [MNT, HOME_DIR, USERS_DIR, "C:" + "\\"]
PROMISE_WORDS = [
    "稳" + "赚",
    "保证" + "胜率",
    "保证" + "收益",
    "必" + "赚",
    "包" + "赚",
    "躺" + "赚",
    "稳" + "赢",
    "荐" + "股",
    "保本" + "保收益",
]
DIRECTION_WORDS = [
    "行情" + "显示",
    "走势" + "显示",
    "应该" + "会",
    "大概率" + "会",
    "预计" + "会涨",
    "预计" + "会跌",
    "预计" + "上涨",
    "预计" + "下跌",
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
ERRS: list = []


def err(msg):
    ERRS.append(str(msg))
    print("ERR " + str(msg))


def check(cond, msg):
    if not cond:
        err(msg)
    return bool(cond)


def eq(actual, expected, label):
    return check(actual == expected, "%s: expected=%r actual=%r" % (label, expected, actual))


def step(label, fn):
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        import traceback

        traceback.print_exc()
        err("%s: exception %r" % (label, exc))


def finish(ac):
    if ERRS:
        print("%s FAIL errors=%d" % (ac, len(ERRS)))
        sys.exit(1)
    print("%s PASS" % ac)
    sys.exit(0)


def tmpdir(name):
    base = Path(os.environ["REQ10_TMPD"])
    p = base / name
    p.mkdir(parents=True, exist_ok=True)
    return p


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def read_bytes(rel):
    return (REPO / rel).read_bytes()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def has_local_path(text):
    return any(m in text for m in LOCAL_MARKERS)


def has_corpus_token(text):
    return any(t in text for t in CORPUS_TOKENS)


def email_hits(text):
    hits = []
    for m in EMAIL_RE.findall(text):
        if m == "git" + AT + "github.com" or m.endswith(AT + "users.noreply.github.com"):
            continue
        hits.append(m)
    return hits


def banned_hits(text, words=None):
    words = PROMISE_WORDS + DIRECTION_WORDS if words is None else words
    return [w for w in words if w in text]


def env_for(extra=None, drop=()):
    env = dict(os.environ)
    pp = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(SRC) + (os.pathsep + pp if pp else "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for key in drop:
        env.pop(key, None)
    if extra:
        env.update(extra)
    return env


def run(args, *, env=None, cwd=None, timeout=900, text=True, input=None):
    return subprocess.run(
        args,
        capture_output=True,
        text=text,
        encoding="utf-8" if text else None,
        errors="replace" if text else None,
        cwd=str(cwd or REPO),
        env=env if env is not None else env_for(),
        timeout=timeout,
        input=input,
    )


def run_py(code, *, env=None, drop_xinshen=False, timeout=180, cwd=None):
    if drop_xinshen:
        extra = {"XINSHEN_CORPUS_DIR": "/nonexistent/corpus-placeholder"}
        env2 = env_for(extra=extra) if env is None else dict(env, **extra)
    else:
        env2 = env
    return run([sys.executable, "-c", code], env=env2, timeout=timeout, cwd=cwd)


def cli(*args, env=None, timeout=300):
    return run(
        [sys.executable, "-m", "premise_distill.review.history_review", *args],
        env=env,
        timeout=timeout,
    )


def _hre():
    from premise_distill.review.history_review import HistoryReviewError

    return HistoryReviewError


def code_of(fn):
    HRE = _hre()
    try:
        fn()
    except HRE as exc:
        return exc.code
    except Exception as exc:  # noqa: BLE001
        return "EXC:" + type(exc).__name__
    return "NO_ERROR"


def expect_bad_ohlcv(fn, label):
    HRE = _hre()
    try:
        fn()
    except HRE as exc:
        if exc.code != "bad_ohlcv" or not exc.detail or "bad_ohlcv" not in str(exc):
            err("%s: wrong error shape code=%r detail=%r" % (label, exc.code, exc.detail))
    except Exception as exc:  # noqa: BLE001
        err("%s: unexpected exception %r" % (label, exc))
    else:
        err("%s: did not raise HistoryReviewError" % label)


class RecordingAdapter:
    """Records get_bars calls; returns [] (or the configured bars filtered correctly)."""

    def __init__(self, roots=None, bars=None, source=None, multipliers=None):
        self.calls = []
        if roots is not None:
            self.roots = tuple(roots)
        if bars is not None:
            self.bars = [dict(b) for b in bars]
        if source is not None:
            self.source = source
        if multipliers is not None:
            self.multipliers = dict(multipliers)

    def get_bars(self, symbol, start, end, *, as_of):
        self.calls.append((symbol, start, end, as_of))
        bars = getattr(self, "bars", None)
        if bars is None:
            return []
        return [dict(b) for b in bars if start <= b["timestamp"] <= end and b["timestamp"] <= as_of]


class LeakyAdapter:
    """Ignores start/end/as_of and returns every configured bar (leaky-by-design probe)."""

    def __init__(self, bars, source=None, roots=None):
        self.bars = [dict(b) for b in bars]
        if source is not None:
            self.source = source
        if roots is not None:
            self.roots = tuple(roots)

    def get_bars(self, symbol, start, end, *, as_of):
        return [dict(b) for b in self.bars]


class StaticAdapter:
    """Returns the configured object as-is, or raises the configured exception."""

    def __init__(self, result=None, exc=None, source=None, roots=None):
        self.result = result
        self.exc = exc
        if source is not None:
            self.source = source
        if roots is not None:
            self.roots = tuple(roots)

    def get_bars(self, symbol, start, end, *, as_of):
        if self.exc is not None:
            raise self.exc
        return self.result


def bar(ts, o, h, l, c, v=10.0):
    return {"timestamp": ts, "open": float(o), "high": float(h), "low": float(l), "close": float(c), "volume": float(v)}


def make_fill(fill_id, action, time, price, quantity=1, fee=0.0, stop_price=None, source_row=0):
    return {
        "fill_id": fill_id,
        "action": action,
        "time": time,
        "price": float(price),
        "quantity": quantity,
        "fee": fee,
        "stop_price": stop_price,
        "source_row": source_row,
    }


def make_trade(trade_id, symbol, side, entry_time, exit_time, entry_price, exit_price, *, stop_price=99.0, fills=None, quantity=1, fees=0.0, pnl_usd=40.0, r_multiple=2.0, flags=None):
    return {
        "trade_id": trade_id,
        "symbol": symbol,
        "root": None,
        "side": side,
        "entry_time": entry_time,
        "exit_time": exit_time,
        "entry_price": float(entry_price),
        "exit_price": float(exit_price),
        "quantity": quantity,
        "stop_price": stop_price,
        "fees": fees,
        "pnl_usd": pnl_usd,
        "r_multiple": r_multiple,
        "fills": list(fills) if fills is not None else [],
        "flags": list(flags) if flags is not None else [],
    }


def make_open_position(symbol, side, entry_time, entry_price, *, stop_price=90.0, quantity=1, fills=None):
    return {
        "symbol": symbol,
        "side": side,
        "entry_time": entry_time,
        "entry_price": float(entry_price),
        "quantity": quantity,
        "stop_price": stop_price,
        "fills": list(fills) if fills is not None else [],
    }


def ledger(trades=None, open_positions=None):
    return {"trades": list(trades or []), "open_positions": list(open_positions or [])}
PY

python3 - <<'PY' || RC=1
import ast
import json
import os
import re
import sys

sys.path.insert(0, os.environ["REQ10_TMPD"])
import req10_harness as H

DELIVERABLES = [
    "src/premise_distill/review/ohlcv.py",
    "src/premise_distill/review/history_review.py",
    "src/premise_distill/review/__init__.py",
    "templates/history-review-l2.md",
    "templates/history-review.md",
    "tests/test_history_review_l2.py",
    "tests/test_history_review.py",
    "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv",
    "tests/fixtures/synthetic/ohlcv_es_synthetic.csv",
    "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv",
    "examples/reports/history-review-l2-sample.md",
    "examples/reports/history-review-sample.md",
    "docs/usage/history-review.md",
    "CHANGELOG.md",
    "evals/results/v0.1.0.json",
    "docs/evals/eval-report-v0.1.md",
]
UNCHANGED = [
    "pyproject.toml",
    ".github/workflows/ci.yml",
    "src/premise_distill/review/entry_review.py",
    "templates/history-review.md",
    "examples/reports/history-review-sample.md",
    "knowledge",
    "evals/seed",
    "evals/run_all.py",
    "skills",
    "scripts",
    "src/premise_distill/ledger",
]
FORBIDDEN_PATH_PATTERNS = [
    r"(^|/)data(/|$)",
    r"(^|/)\.env",
    r"\.(key|pem)$",
    r"(^|/)id_rsa",
    r"(^|/)id_ed25519",
    r"(^|/)cookies?",
    r"(^|/)credentials?",
    r"(^|/)secrets?\.(json|ya?ml)$",
    r"(^|/)[^/]*token[^/]*(/|$)",
    r"\.(mp4|srt|wav|m4a|mp3)$",
    r"\.raw\.txt$",
    r"(^|/)(transcripts|transcripts_fixed|transcripts_zh|discord|notion|corpus|cleaned)/",
    r"\.(sqlite|db)$",
]
PERSONAL_LEDGER = re.compile(r"(^|/)(trades?|ledger|交割单)[^/]*$", re.IGNORECASE)


def c1_deliverables():
    for rel in DELIVERABLES:
        p = H.REPO / rel
        H.check(p.is_file(), "deliverable missing: " + rel)
        H.check(p.is_file() and p.stat().st_size > 0, "deliverable empty: " + rel)
    r = H.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"])
    H.check(r.returncode == 0, "git ls-files failed rc=%s" % r.returncode)
    pending = set(x for x in r.stdout.splitlines() if x.strip())
    for rel in DELIVERABLES:
        H.check(rel in pending, "deliverable not in pending set: " + rel)
    for path in sorted(pending):
        for pat in FORBIDDEN_PATH_PATTERNS:
            if re.search(pat, path):
                H.err("pending path matches forbidden pattern %r: %s" % (pat, path))
        if H.AT in path:
            H.err("pending path contains at-sign: " + path)
        if PERSONAL_LEDGER.search(path) and not path.startswith("tests/fixtures/synthetic/"):
            H.err("personal-ledger-like pending path outside synthetic fixtures: " + path)


def c1_fixtures_hygiene():
    for rel in [
        "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv",
        "tests/fixtures/synthetic/ohlcv_es_synthetic.csv",
        "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv",
    ]:
        raw = H.read_bytes(rel)
        try:
            text = raw.decode("ascii")
        except UnicodeDecodeError:
            H.err("fixture not ASCII: " + rel)
            continue
        H.check(not H.has_local_path(text), "fixture has local path marker: " + rel)
        H.check(not H.has_corpus_token(text), "fixture has corpus token: " + rel)
        H.check(H.AT not in text, "fixture has at-sign: " + rel)
        H.check(not H.banned_hits(text), "fixture has banned literal: " + rel)
        H.check("2030-" in text, "fixture lacks 2030 dates: " + rel)


def c1_imports():
    stdlib = getattr(sys, "stdlib_module_names", None)
    banned_net = {"socket", "urllib", "http", "ftplib", "smtplib", "requests", "ssl"}
    for rel in [
        "src/premise_distill/review/ohlcv.py",
        "src/premise_distill/review/history_review.py",
        "src/premise_distill/review/__init__.py",
    ]:
        tree = ast.parse(H.read(rel), filename=rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if stdlib is not None and top not in stdlib and top != "premise_distill":
                        H.err("%s imports non-stdlib module %r" % (rel, alias.name))
                    if top in banned_net:
                        H.err("%s imports network module %r" % (rel, alias.name))
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    continue
                mod = node.module or ""
                top = mod.split(".")[0]
                if stdlib is not None and top not in stdlib and top != "premise_distill":
                    H.err("%s imports non-stdlib module %r" % (rel, mod))
                if top in banned_net:
                    H.err("%s imports network module %r" % (rel, mod))
    tree = ast.parse(H.read("src/premise_distill/review/ohlcv.py"))
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module and "history_review" in node.module:
            H.err("ohlcv.py imports history_review at module top-level")
        if isinstance(node, ast.Import):
            for alias in node.names:
                if "history_review" in alias.name:
                    H.err("ohlcv.py imports history_review at module top-level")
    H.check("history_review" in H.read("src/premise_distill/review/ohlcv.py"), "ohlcv.py never references history_review (lazy import expected)")


def c1_fresh_imports():
    r = H.run_py("import sys\nimport premise_distill.review.ohlcv\nprint('MOD', 'premise_distill.review.history_review' in sys.modules)\n")
    H.check(r.returncode == 0 and r.stdout.strip() == "MOD False", "importing premise_distill.review.ohlcv must not import history_review eagerly: %r %r" % (r.stdout[-200:], r.stderr[-400:]))

    r = H.run_py("from premise_distill.review.ohlcv import CsvOHLCVAdapter, DEFAULT_MULTIPLIERS, ROOT_SYMBOLS, symbol_root\nprint('OK', len(ROOT_SYMBOLS))\n")
    H.check(r.returncode == 0 and r.stdout.startswith("OK"), "fresh ohlcv-first import failed: %r %r" % (r.stdout[-200:], r.stderr[-500:]))

    code2 = (
        "import json\n"
        "import premise_distill.review as pkg\n"
        "from premise_distill.review import CsvOHLCVAdapter, OHLCVAdapter, visible_bars\n"
        "from premise_distill.review.ohlcv import CsvOHLCVAdapter as A2\n"
        "from premise_distill.review.history_review import visible_bars as V2\n"
        "out = {\n"
        "  'all': list(pkg.__all__),\n"
        "  'dir_ok': pkg.__dir__() == sorted(pkg.__all__),\n"
        "  'same_cls': CsvOHLCVAdapter is A2,\n"
        "  'same_vb': visible_bars is V2,\n"
        "  'adapter_ok': isinstance(CsvOHLCVAdapter({'NQ': 'nonexistent-lazy.csv'}), OHLCVAdapter),\n"
        "  'object_not_adapter': isinstance(object(), OHLCVAdapter),\n"
        "}\n"
        "print(json.dumps(out, ensure_ascii=False))\n"
    )
    r = H.run_py(code2)
    H.check(r.returncode == 0, "fresh pkg export import failed: %r" % (r.stderr[-800:],))
    if r.returncode != 0:
        return
    try:
        out = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception as exc:  # noqa: BLE001
        H.err("cannot parse fresh import json: %r (%r)" % (exc, r.stdout[-300:]))
        return
    H.eq(out.get("all"), ["review_entry", "render_markdown", "ReviewError", "review_history", "render_history_markdown", "HistoryReviewError"], "pkg.__all__")
    H.check(out.get("dir_ok") is True, "pkg.__dir__() != sorted(pkg.__all__)")
    H.check(out.get("same_cls") is True, "CsvOHLCVAdapter export identity mismatch")
    H.check(out.get("same_vb") is True, "visible_bars export identity mismatch")
    H.check(out.get("adapter_ok") is True, "CsvOHLCVAdapter is not OHLCVAdapter instance")
    H.check(out.get("object_not_adapter") is False, "object() unexpectedly is OHLCVAdapter")


def c1_signatures():
    code = r'''
import inspect, json
from premise_distill.review import review_history, render_history_markdown
from premise_distill.review.history_review import visible_bars, main as cli_main
from premise_distill.review.ohlcv import CsvOHLCVAdapter, DEFAULT_MULTIPLIERS, ROOT_SYMBOLS, symbol_root
import premise_distill.review.history_review as hr

def params(fn, skip_self=False):
    out = []
    for p in inspect.signature(fn).parameters.values():
        if skip_self and p.name == "self":
            continue
        out.append([p.name, p.kind.name, "<empty>" if p.default is inspect._empty else repr(p.default)])
    return out

out = {
    "review_history": params(review_history),
    "render_history_markdown": params(render_history_markdown),
    "visible_bars": params(visible_bars),
    "main": params(cli_main),
    "init": params(CsvOHLCVAdapter.__init__, True),
    "get_bars": params(CsvOHLCVAdapter.get_bars, True),
    "ohlcv_all": list(__import__("premise_distill.review.ohlcv", fromlist=["x"]).__all__),
    "hr_all": list(hr.__all__),
    "root_symbols": list(ROOT_SYMBOLS),
    "default_multipliers": {k: float(v) for k, v in DEFAULT_MULTIPLIERS.items()},
    "symbol_root": {s: symbol_root(s) for s in ["MNQZ30", "MESZ30", "NQZ30", "ESZ30", "NQ.c.0", " nqz30 ", "XYZ30", "", "NQ"]},
    "symbol_root_nonstr": symbol_root(123),
}
print(json.dumps(out, ensure_ascii=False))
'''
    r = H.run_py(code)
    H.check(r.returncode == 0, "signature introspect failed: %r" % (r.stderr[-1200:],))
    if r.returncode != 0:
        return
    out = json.loads(r.stdout.strip().splitlines()[-1])
    e = "<empty>"
    H.eq(out["review_history"], [
        ["ledger_path_or_data", "POSITIONAL_OR_KEYWORD", e],
        ["start", "KEYWORD_ONLY", "None"],
        ["end", "KEYWORD_ONLY", "None"],
        ["rubric_path", "KEYWORD_ONLY", "None"],
        ["ohlcv", "KEYWORD_ONLY", "None"],
        ["context", "KEYWORD_ONLY", "None"],
    ], "review_history signature")
    H.eq(out["render_history_markdown"], [
        ["report", "POSITIONAL_OR_KEYWORD", e],
        ["template_path", "POSITIONAL_OR_KEYWORD", "None"],
    ], "render_history_markdown signature")
    H.eq(out["visible_bars"], [
        ["bars", "POSITIONAL_OR_KEYWORD", e],
        ["as_of", "POSITIONAL_OR_KEYWORD", e],
    ], "visible_bars signature")
    H.eq(out["main"], [["argv", "POSITIONAL_OR_KEYWORD", "None"]], "main signature")
    H.eq(out["init"], [
        ["sources", "POSITIONAL_OR_KEYWORD", e],
        ["symbol", "KEYWORD_ONLY", "None"],
        ["multipliers", "KEYWORD_ONLY", "None"],
    ], "CsvOHLCVAdapter.__init__ signature")
    H.eq(out["get_bars"], [
        ["symbol", "POSITIONAL_OR_KEYWORD", e],
        ["start", "POSITIONAL_OR_KEYWORD", e],
        ["end", "POSITIONAL_OR_KEYWORD", e],
        ["as_of", "KEYWORD_ONLY", e],
    ], "CsvOHLCVAdapter.get_bars signature")
    H.eq(out["ohlcv_all"], ["CsvOHLCVAdapter", "DEFAULT_MULTIPLIERS", "ROOT_SYMBOLS", "symbol_root"], "ohlcv.__all__")
    H.eq(out["hr_all"], ["review_history", "render_history_markdown", "HistoryReviewError", "visible_bars", "OHLCVAdapter", "main"], "history_review.__all__")
    H.eq(out["root_symbols"], ["NQ", "ES", "MNQ", "MES"], "ROOT_SYMBOLS")
    H.eq(out["default_multipliers"], {"MNQ": 2.0, "NQ": 20.0, "MES": 5.0, "ES": 50.0}, "DEFAULT_MULTIPLIERS")
    H.eq(out["symbol_root"], {
        "MNQZ30": "MNQ",
        "MESZ30": "MES",
        "NQZ30": "NQ",
        "ESZ30": "ES",
        "NQ.c.0": "NQ",
        " nqz30 ": "NQ",
        "XYZ30": None,
        "": None,
        "NQ": "NQ",
    }, "symbol_root samples")
    H.check(out["symbol_root_nonstr"] is None, "symbol_root(123) must be None")


def c1_cli_help():
    r = H.run([sys.executable, "-m", "premise_distill.review.history_review", "--help"])
    H.check(r.returncode == 0, "history_review --help rc=%s" % r.returncode)
    for flag in ["--ledger", "--start", "--end", "--format", "--out-json", "--out-md", "--rubric", "--template", "--ohlcv"]:
        H.check(flag in r.stdout, "history_review --help missing " + flag)
    H.check("ROOT=PATH" in r.stdout, "history_review --help missing ROOT=PATH")
    H.check("--context" not in r.stdout, "history_review --help must not contain --context")
    for root in ["NQ", "ES", "MNQ", "MES"]:
        H.check(root in r.stdout, "history_review --help missing root " + root)
    r2 = H.run([sys.executable, "-m", "premise_distill.review.entry_review", "--help"])
    H.check(r2.returncode == 0, "entry_review --help rc=%s" % r2.returncode)
    for flag in ["--ledger", "--context", "--out-json", "--out-md"]:
        H.check(flag in r2.stdout, "entry_review --help missing " + flag)


def c1_deps():
    py = H.read("pyproject.toml")
    H.check(re.search(r"(?m)^dependencies\s*=\s*\[\s*\]\s*$", py) is not None, "pyproject dependencies is not an empty list")
    for bad in ["openpyxl", "pandas", "xlrd", "numpy", "requests"]:
        H.check(bad not in py, "pyproject mentions banned lib " + bad)
    ci = H.read(".github/workflows/ci.yml")
    H.check("python -m pip install pytest PyYAML" in ci, "ci.yml install line changed")
    for bad in ["openpyxl", "pandas", "xlrd", "numpy", "requests"]:
        H.check(bad not in ci, "ci.yml mentions banned lib " + bad)


def c1_unchanged():
    if H.run(["git", "rev-parse", "--verify", "--quiet", "main"]).returncode != 0:
        H.err("git ref main not found")
        return
    r = H.run(["git", "diff", "--name-only", "main", "--"])
    H.check(r.returncode == 0, "git diff main failed: " + r.stderr[-200:])
    changed = [x for x in r.stdout.splitlines() if x.strip()]
    for path in changed:
        for pref in UNCHANGED:
            base = pref.rstrip("/")
            if path == base or path.startswith(base + "/"):
                H.err("unchanged path modified vs main: " + path)
        if path.startswith("tests/") and path != "tests/test_history_review.py":
            in_main = H.run(["git", "cat-file", "-e", "main:" + path]).returncode == 0
            if in_main:
                H.err("tracked test file modified outside authorization: " + path)


def main():
    H.step("deliverables/pending", c1_deliverables)
    H.step("fixtures hygiene", c1_fixtures_hygiene)
    H.step("imports", c1_imports)
    H.step("fresh imports", c1_fresh_imports)
    H.step("signatures", c1_signatures)
    H.step("cli help", c1_cli_help)
    H.step("deps", c1_deps)
    H.step("unchanged", c1_unchanged)


try:
    main()
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    H.err("AC1 exception: %r" % (exc,))
H.finish("AC1")
PY

python3 - <<'PY' || RC=1
import copy
import os
import sys

sys.path.insert(0, os.environ["REQ10_TMPD"])
import req10_harness as H
from premise_distill.review import HistoryReviewError, render_history_markdown, review_history
from premise_distill.review.history_review import OHLCVAdapter, visible_bars
from premise_distill.review.ohlcv import CsvOHLCVAdapter
import premise_distill.review.history_review as hr

SEED = "evals/seed/synthetic_ledger.csv"
FIX = {
    "NQ": "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv",
    "ES": "tests/fixtures/synthetic/ohlcv_es_synthetic.csv",
    "MNQ": "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv",
}
L0_KEYS = [
    "schema_version", "report_type", "info_level", "info_level_notice",
    "market_data_read", "market_data_notice", "disclaimer", "period", "summary",
    "timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm",
    "review_questions", "next_checklist", "unverifiable", "ohlcv_interface",
    "trades", "open_positions",
]
INVARIANT_KEYS = [
    "schema_version", "report_type", "disclaimer", "period", "summary", "timeline",
    "rule_comparison", "did_right", "did_wrong", "to_confirm", "review_questions",
    "next_checklist", "unverifiable", "trades", "open_positions",
]
L0_CANON_SHA = "1e4587b9b56e5982d615fa7e1112ffd85c815d183f5ff99c919afce0b28f7e43"
L0_MD_SHA = "8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605"
# FROZEN-CONSTANTS-BEGIN
INFO_LEVEL_NOTICE_L2 = "本报告信息级别为 L2：在 L0 记录层字段基础上，读取本地 OHLCV 行情并输出工程实现（engineering_implementation）行情特征；行情特征不代表规则判定，不改变 rule_comparison / did_right / did_wrong / to_confirm 状态，所有行情读取经 visible_bars(as_of) 截断（防未来函数），HTF/DOL/清扫/位移/IFVG/CISD 等仍需人工判断或素材未覆盖。"
MARKET_DATA_NOTICE_L2 = "已读取本地 OHLCV 行情（L2）：行情来源与覆盖见 market_data；行情特征仅作事实证据（engineering_implementation），不判断入场质量或行情方向，不输出交易指令，HTF/DOL/清扫/位移/IFVG/CISD 等仍需人工判断或素材未覆盖。"
OHLCV_NOTICE_L2 = "L2 已启用本地 OHLCV 行情读取（CsvOHLCVAdapter 或注入的 OHLCVAdapter 实现）：所有行情读取经 visible_bars(as_of=...) 截断（仅保留 timestamp <= as_of 的 bars，防未来函数）；行情特征标 engineering_implementation，不是规则引用。"
NOT_RULE_CITATION_TEXT = "工程实现特征：不是规则判定，不是小新神原文引用，不改变 rule_comparison / did_right / did_wrong / to_confirm 状态。"
LABEL_ENGINEERING = "engineering_implementation"
# FROZEN-CONSTANTS-END
OHLCV_INTERFACE_KEYS = ["supported", "version", "no_lookahead_required", "adapter_protocol", "visible_bars_function", "notice"]


def c2_l0():
    r0 = review_history(SEED)
    H.eq(list(r0.keys()), L0_KEYS, "L0 keys/order")
    H.eq(r0["info_level"], "L0", "L0 info_level")
    H.check(r0["market_data_read"] is False, "L0 market_data_read must be False")
    H.check("market_data" not in r0, "L0 must not contain market_data")
    H.eq(H.sha256_text(H.canonical(r0)), L0_CANON_SHA, "L0 canonical json sha256")
    md0 = render_history_markdown(r0)
    H.eq(H.sha256_text(md0), L0_MD_SHA, "L0 markdown sha256")
    H.eq(md0.count("\n"), 158, "L0 markdown lines")
    return r0


def c2_l2(r0):
    adapter = CsvOHLCVAdapter(FIX)
    r2 = review_history(SEED, ohlcv=adapter)
    H.eq(list(r2.keys()), L0_KEYS + ["market_data"], "L2 keys/order")
    H.eq(r2["schema_version"], "1.0", "L2 schema_version")
    H.eq(r2["report_type"], "history-review", "L2 report_type")
    H.eq(r2["info_level"], "L2", "L2 info_level")
    H.check(r2["market_data_read"] is True, "L2 market_data_read must be True")
    H.eq(r2["info_level_notice"], INFO_LEVEL_NOTICE_L2, "L2 info_level_notice frozen text")
    H.eq(r2["market_data_notice"], MARKET_DATA_NOTICE_L2, "L2 market_data_notice frozen text")
    H.eq(r2["disclaimer"], r0["disclaimer"], "L2 disclaimer != L0 disclaimer")
    oi = r2["ohlcv_interface"]
    H.eq(list(oi.keys()), OHLCV_INTERFACE_KEYS, "L2 ohlcv_interface keys/order")
    H.check(oi["supported"] is True, "L2 ohlcv_interface.supported must be True")
    H.eq(oi["version"], "v0.2", "L2 ohlcv_interface.version")
    H.check(oi["no_lookahead_required"] is True, "L2 ohlcv_interface.no_lookahead_required must be True")
    H.eq(oi["adapter_protocol"], "OHLCVAdapter.get_bars(symbol, start, end, *, as_of) -> list[dict]", "L2 adapter_protocol")
    H.eq(oi["visible_bars_function"], "premise_distill.review.history_review.visible_bars", "L2 visible_bars_function")
    H.eq(oi["notice"], OHLCV_NOTICE_L2, "L2 ohlcv_interface.notice frozen text")
    for key in INVARIANT_KEYS:
        H.eq(H.canonical(r2[key]), H.canonical(r0[key]), "L2 invariant differs from L0: " + key)
    H.eq(hr.INFO_LEVEL_NOTICE_L2, INFO_LEVEL_NOTICE_L2, "module INFO_LEVEL_NOTICE_L2")
    H.eq(hr.MARKET_DATA_NOTICE_L2, MARKET_DATA_NOTICE_L2, "module MARKET_DATA_NOTICE_L2")
    H.eq(hr.OHLCV_NOTICE_L2, OHLCV_NOTICE_L2, "module OHLCV_NOTICE_L2")
    H.eq(hr.NOT_RULE_CITATION_TEXT, NOT_RULE_CITATION_TEXT, "module NOT_RULE_CITATION_TEXT")
    H.eq(hr.LABEL_ENGINEERING, LABEL_ENGINEERING, "module LABEL_ENGINEERING")
    H.eq(list(hr.NO_DATA_REASONS), ["root_unknown", "root_not_configured", "no_bars"], "module NO_DATA_REASONS")
    md2 = render_history_markdown(r2)
    for text in [INFO_LEVEL_NOTICE_L2, MARKET_DATA_NOTICE_L2, OHLCV_NOTICE_L2]:
        H.check(text in md2, "L2 markdown missing frozen text: " + text[:24])
    for blob, label in [(H.canonical(r2), "L2 json"), (md2, "L2 md")]:
        H.check("2026-" not in blob, label + " contains 2026-")
        H.check(not H.has_local_path(blob), label + " contains local path marker")
        H.check(not H.has_corpus_token(blob), label + " contains corpus token")


def c2_validation_order():
    tmp = H.tmpdir("c2")
    bad_rubric = tmp / "bad_rubric.json"
    bad_rubric.write_text("{not json", encoding="utf-8")
    adapter = CsvOHLCVAdapter(FIX)
    H.eq(H.code_of(lambda: review_history(SEED, context={}, ohlcv=[])), "bad_context", "context before ohlcv")
    for bad in ([], {}, {"symbol": "NQZ30", "bars": []}, True, False, 0, "csv", object()):
        c = H.code_of(lambda b=bad: review_history(SEED, ohlcv=b))
        H.check(c == "bad_ohlcv", "non-adapter ohlcv %r -> %r (want bad_ohlcv)" % (type(bad).__name__, c))
    H.eq(H.code_of(lambda: review_history(SEED, ohlcv=[], rubric_path=str(bad_rubric))), "bad_ohlcv", "ohlcv before rubric")
    H.eq(H.code_of(lambda: review_history(SEED, ohlcv=adapter, rubric_path=str(bad_rubric))), "bad_rubric", "bad rubric with adapter")
    H.eq(H.code_of(lambda: review_history(SEED, ohlcv=[], start="bad")), "bad_ohlcv", "ohlcv before period")
    H.eq(H.code_of(lambda: review_history(SEED, ohlcv=adapter, start="bad")), "bad_period", "bad period with adapter")
    H.eq(H.code_of(lambda: review_history(SEED, ohlcv=adapter, rubric_path=str(bad_rubric), start="bad")), "bad_rubric", "rubric before period")
    rec = H.RecordingAdapter()
    c = H.code_of(lambda: review_history(str(tmp / "nope-ledger.csv"), ohlcv=rec))
    H.check(c == "bad_ledger_data" or c == "EXC:LedgerError", "missing ledger code=%r" % c)
    H.eq(rec.calls, [], "adapter called before ledger validation (missing ledger)")
    rec2 = H.RecordingAdapter()
    c2 = H.code_of(lambda: review_history({"trades": "x"}, ohlcv=rec2))
    H.check(c2 == "bad_ledger_data" or c2 == "EXC:LedgerError", "bad ledger data code=%r" % c2)
    H.eq(rec2.calls, [], "adapter called before ledger validation (bad ledger data)")
    from premise_distill.ledger import LedgerError

    try:
        review_history(str(tmp / "nope-ledger.csv"), ohlcv=H.RecordingAdapter())
        H.err("missing ledger did not raise")
    except LedgerError:
        pass
    except HistoryReviewError as exc:
        H.check(exc.code == "bad_ledger_data", "missing ledger raised HistoryReviewError %r" % exc.code)
    H.check(issubclass(HistoryReviewError, ValueError), "HistoryReviewError not ValueError subclass")
    e = HistoryReviewError("bad_ohlcv", "detail-xyz")
    H.eq(e.code, "bad_ohlcv", "HistoryReviewError.code attr")
    H.eq(e.detail, "detail-xyz", "HistoryReviewError.detail attr")
    H.check("bad_ohlcv" in str(e) and "detail-xyz" in str(e), "HistoryReviewError str")


def main():
    r0 = None
    try:
        r0 = c2_l0()
    except Exception as exc:  # noqa: BLE001
        import traceback

        traceback.print_exc()
        H.err("AC2 L0 exception: %r" % (exc,))
    if r0 is not None:
        H.step("L2 contract", lambda: c2_l2(r0))
    H.step("validation order", c2_validation_order)


try:
    main()
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    H.err("AC2 exception: %r" % (exc,))
H.finish("AC2")
PY
python3 - <<'PY' || RC=1
import os
import re
import sys

sys.path.insert(0, os.environ["REQ10_TMPD"])
import req10_harness as H
from premise_distill.review.ohlcv import CsvOHLCVAdapter

TMP = H.tmpdir("c3")
HDR = "ts_event,open,high,low,close,volume"
ROWS_Z = [
    "2030-03-01T14:30:00Z,20000.0,20010.0,19990.0,20005.0,100",
    "2030-03-01T14:31:00Z,20005.0,20020.0,20000.0,20015.0,120",
    "2030-03-01T14:32:00Z,20015.0,20015.0,20015.0,20015.0,0",
]
S = "2030-03-01T14:30:00Z"
E = "2030-03-01T14:32:00Z"
EXP = [
    {"timestamp": "2030-03-01T14:30:00Z", "open": 20000.0, "high": 20010.0, "low": 19990.0, "close": 20005.0, "volume": 100.0},
    {"timestamp": "2030-03-01T14:31:00Z", "open": 20005.0, "high": 20020.0, "low": 20000.0, "close": 20015.0, "volume": 120.0},
    {"timestamp": "2030-03-01T14:32:00Z", "open": 20015.0, "high": 20015.0, "low": 20015.0, "close": 20015.0, "volume": 0.0},
]


def csv_text(rows=None, header=HDR):
    rows = ROWS_Z if rows is None else rows
    return header + "\n" + "\n".join(rows) + "\n"


def write_csv(name, text, binary=False):
    p = TMP / name
    if binary:
        p.write_bytes(text)
    else:
        p.write_text(text, encoding="utf-8")
    return str(p)


def c3_construct():
    nq = write_csv("nq_good.csv", csv_text())
    a = CsvOHLCVAdapter(nq, symbol="NQZ30")
    H.eq(a.source, "csv", "adapter.source")
    H.eq(a.roots, ("NQ",), "single-file roots")
    H.eq(a.multipliers, {"MNQ": 2.0, "NQ": 20.0, "MES": 5.0, "ES": 50.0}, "default multipliers")
    bars = a.get_bars("NQZ30", S, "2030-03-01T14:31:00Z", as_of="2030-03-01T14:31:00Z")
    H.eq(len(bars), 2, "single-file get_bars len")
    b = CsvOHLCVAdapter({"NQ": nq})
    H.eq(b.roots, ("NQ",), "mapping roots")
    H.eq(b.get_bars("NQZ30", S, E, as_of=E), a.get_bars("NQZ30", S, E, as_of=E), "single-file == mapping")
    c = CsvOHLCVAdapter({"NQ": nq, "ES": nq}, multipliers={"NQ": 25.5, "ES": 5})
    H.eq(c.roots, ("ES", "NQ"), "roots sorted")
    H.eq(c.multipliers, {"MNQ": 2.0, "NQ": 25.5, "MES": 5.0, "ES": 5.0}, "multipliers override")
    from pathlib import Path

    d = CsvOHLCVAdapter(Path(nq), symbol="nqz30")
    H.eq(d.roots, ("NQ",), "PathLike single-file + lowercase symbol")
    H.eq(d.get_bars("nqz30", S, E, as_of=E), b.get_bars("NQZ30", S, E, as_of=E), "get_bars lowercase symbol")
    ok = CsvOHLCVAdapter({"NQ": nq}, multipliers={"ES": 5})
    H.eq(ok.multipliers["ES"], 5.0, "multipliers for unconfigured root allowed")
    lazy = CsvOHLCVAdapter({"NQ": str(TMP / "no_such_file.csv")})
    H.eq(lazy.roots, ("NQ",), "lazy construct roots")
    H.expect_bad_ohlcv(lambda: lazy.get_bars("NQZ30", S, E, as_of=E), "missing file at get_bars")
    bads = [
        ("None", lambda: CsvOHLCVAdapter(None)),
        ("int", lambda: CsvOHLCVAdapter(123)),
        ("list", lambda: CsvOHLCVAdapter(["x"])),
        ("set", lambda: CsvOHLCVAdapter({"x"})),
        ("bool", lambda: CsvOHLCVAdapter(True)),
        ("bytes", lambda: CsvOHLCVAdapter(b"x")),
        ("empty dict", lambda: CsvOHLCVAdapter({})),
        ("empty single path", lambda: CsvOHLCVAdapter("", symbol="NQZ30")),
        ("single path without symbol", lambda: CsvOHLCVAdapter(nq)),
        ("single path empty symbol", lambda: CsvOHLCVAdapter(nq, symbol="")),
        ("single path unknown symbol", lambda: CsvOHLCVAdapter(nq, symbol="XYZ30")),
        ("single path int symbol", lambda: CsvOHLCVAdapter(nq, symbol=123)),
        ("lowercase root key", lambda: CsvOHLCVAdapter({"nq": nq})),
        ("unknown root key", lambda: CsvOHLCVAdapter({"XYZ": nq})),
        ("empty path value", lambda: CsvOHLCVAdapter({"NQ": ""})),
        ("int path value", lambda: CsvOHLCVAdapter({"NQ": 123})),
        ("mapping plus symbol", lambda: CsvOHLCVAdapter({"NQ": nq}, symbol="NQZ30")),
        ("multipliers not dict", lambda: CsvOHLCVAdapter({"NQ": nq}, multipliers=[("NQ", 20.0)])),
        ("multiplier 0", lambda: CsvOHLCVAdapter({"NQ": nq}, multipliers={"NQ": 0})),
        ("multiplier negative", lambda: CsvOHLCVAdapter({"NQ": nq}, multipliers={"NQ": -1.0})),
        ("multiplier bool", lambda: CsvOHLCVAdapter({"NQ": nq}, multipliers={"NQ": True})),
        ("multiplier str", lambda: CsvOHLCVAdapter({"NQ": nq}, multipliers={"NQ": "20"})),
        ("multiplier nan", lambda: CsvOHLCVAdapter({"NQ": nq}, multipliers={"NQ": float("nan")})),
        ("multiplier inf", lambda: CsvOHLCVAdapter({"NQ": nq}, multipliers={"NQ": float("inf")})),
        ("multiplier unknown key", lambda: CsvOHLCVAdapter({"NQ": nq}, multipliers={"XYZ": 1.0})),
    ]
    for label, fn in bads:
        H.expect_bad_ohlcv(fn, "constructor " + label)


def c3_parse():
    pa = write_csv("fmt_a.csv", csv_text())
    got_a = CsvOHLCVAdapter({"NQ": pa}).get_bars("NQZ30", S, E, as_of=E)
    H.eq(got_a, EXP, "format A (T...Z) parse")
    H.eq(list(got_a[0].keys()), ["timestamp", "open", "high", "low", "close", "volume"], "bar keys/order")
    H.check(type(got_a[0]["timestamp"]) is str, "bar timestamp must be str")
    for k in ["open", "high", "low", "close", "volume"]:
        H.check(type(got_a[0][k]) is float, "bar %s must be float" % k)
    rows_b = [r.replace("T", " ").replace("Z", "+00:00") for r in ROWS_Z]
    rows_c = [r.replace("Z", "+00:00") for r in ROWS_Z]
    pb = write_csv("fmt_b.csv", csv_text(rows_b))
    pc = write_csv("fmt_c.csv", csv_text(rows_c))
    H.eq(CsvOHLCVAdapter({"NQ": pb}).get_bars("NQZ30", S, E, as_of=E), EXP, "format B (space +00:00) parse")
    H.eq(CsvOHLCVAdapter({"NQ": pc}).get_bars("NQZ30", S, E, as_of=E), EXP, "format C (T +00:00) parse")
    txt = "\ufeff Close , HIGH,low, open ,  TimeStamp , Volume , extra\r\n"
    txt += "20005.0 , 20010.0 , 19990.0 , 20000.0 , 2030-03-01 14:30:00+00:00, 100 , x\r\n"
    pd = write_csv("alias_bom.csv", txt)
    got_d = CsvOHLCVAdapter({"NQ": pd}).get_bars("NQZ30", S, S, as_of=S)
    H.eq(got_d, [{"timestamp": "2030-03-01T14:30:00Z", "open": 20000.0, "high": 20010.0, "low": 19990.0, "close": 20005.0, "volume": 100.0}], "alias+BOM+CRLF+reorder+extra col")
    pe = write_csv("alias_datetime.csv", csv_text(["2030-03-01T14:30:00Z,10.0,11.0,9.0,10.5,7"], header="datetime,open,high,low,close,volume"))
    H.eq(CsvOHLCVAdapter({"NQ": pe}).get_bars("NQZ30", S, S, as_of=S), [{"timestamp": "2030-03-01T14:30:00Z", "open": 10.0, "high": 11.0, "low": 9.0, "close": 10.5, "volume": 7.0}], "datetime alias")
    pf = write_csv("flat.csv", csv_text(["2030-03-01T14:30:00Z,5,5,5,5,0"]))
    H.eq(CsvOHLCVAdapter({"NQ": pf}).get_bars("NQZ30", S, S, as_of=S), [{"timestamp": "2030-03-01T14:30:00Z", "open": 5.0, "high": 5.0, "low": 5.0, "close": 5.0, "volume": 0.0}], "flat bar + volume 0")
    ad = CsvOHLCVAdapter({"NQ": pa})
    H.eq(len(ad.get_bars("NQZ30", S, S, as_of=E)), 1, "start==end boundary")
    H.eq(len(ad.get_bars("NQZ30", "2030-03-01T14:31:00Z", E, as_of=E)), 2, "start inclusive boundary")
    H.eq(len(ad.get_bars("NQZ30", S, "2030-03-01T14:31:00Z", as_of=E)), 2, "end inclusive boundary")
    H.eq([b["timestamp"] for b in ad.get_bars("NQZ30", S, E, as_of="2030-03-01T14:31:30Z")], ["2030-03-01T14:30:00Z", "2030-03-01T14:31:00Z"], "as_of non-00 seconds filter")
    H.eq(ad.get_bars("NQZ30", "2030-03-01T15:00:00Z", "2030-03-01T15:01:00Z", as_of="2030-03-01T15:01:00Z"), [], "no bars in range -> []")
    x1 = ad.get_bars("NQZ30", S, E, as_of=E)
    x2 = ad.get_bars("NQZ30", S, E, as_of=E)
    H.check(x1 == x2 and x1 is not x2, "get_bars must return a fresh list")
    H.check(x1[0] is not x2[0], "get_bars must return fresh bar dicts")
    x1[0]["open"] = -1.0
    x1[0]["timestamp"] = "bogus"
    x1.append({"extra": 1})
    H.eq(ad.get_bars("NQZ30", S, E, as_of=E), EXP, "mutating returned bars must not affect later calls")


def c3_bad():
    ad = CsvOHLCVAdapter({"NQ": write_csv("fmt_a2.csv", csv_text())})
    cases = [
        ("empty file", ""),
        ("header only", HDR + "\n"),
        ("missing volume", "ts_event,open,high,low,close\n2030-03-01T14:30:00Z,1,2,1,1.5\n"),
        ("no ts alias", "time,open,high,low,close,volume\n2030-03-01T14:30:00Z,1,2,1,1.5,10\n"),
        ("two ts aliases", "ts_event,timestamp,open,high,low,close,volume\n2030-03-01T14:30:00Z,2030-03-01T14:30:00Z,1,2,1,1.5,10\n"),
        ("dup column", "ts_event,open,open,high,low,close,volume\n2030-03-01T14:30:00Z,1,1,2,1,1.5,10\n"),
        ("col count mismatch", HDR + "\n2030-03-01T14:30:00Z,1,2,1,1.5\n"),
        ("blank line", csv_text(["2030-03-01T14:30:00Z,1,2,1,1.5,10", "", "2030-03-01T14:31:00Z,1,2,1,1.5,10"])),
        ("naive ts", HDR + "\n2030-03-01T14:30:00,1,2,1,1.5,10\n"),
        ("space Z", HDR + "\n2030-03-01 14:30:00Z,1,2,1,1.5,10\n"),
        ("plus01", HDR + "\n2030-03-01T14:30:00+01:00,1,2,1,1.5,10\n"),
        ("fractional sec", HDR + "\n2030-03-01T14:30:00.000Z,1,2,1,1.5,10\n"),
        ("non-00 seconds", HDR + "\n2030-03-01T14:30:30Z,1,2,1,1.5,10\n"),
        ("feb 30", HDR + "\n2030-02-30T14:30:00Z,1,2,1,1.5,10\n"),
        ("month 13", HDR + "\n2030-13-01T14:30:00Z,1,2,1,1.5,10\n"),
        ("lowercase t/z", HDR + "\n2030-03-01t14:30:00z,1,2,1,1.5,10\n"),
        ("duplicate ts", csv_text(["2030-03-01T14:30:00Z,1,2,1,1.5,10", "2030-03-01T14:30:00Z,1,2,1,1.5,10"])),
        ("descending ts", csv_text(["2030-03-01T14:31:00Z,1,2,1,1.5,10", "2030-03-01T14:30:00Z,1,2,1,1.5,10"])),
        ("open 0", HDR + "\n2030-03-01T14:30:00Z,0,2,0.5,1.5,10\n"),
        ("high lt low", HDR + "\n2030-03-01T14:30:00Z,1,1.5,2,1.2,10\n"),
        ("high lt open", HDR + "\n2030-03-01T14:30:00Z,2,1.5,0.5,1.2,10\n"),
        ("low gt close", HDR + "\n2030-03-01T14:30:00Z,1,2,1.5,1.2,10\n"),
        ("nan close", HDR + "\n2030-03-01T14:30:00Z,1,2,0.5,nan,10\n"),
        ("inf high", HDR + "\n2030-03-01T14:30:00Z,1,inf,0.5,1.0,10\n"),
        ("text price", HDR + "\n2030-03-01T14:30:00Z,1,abc,0.5,1.0,10\n"),
        ("negative volume", HDR + "\n2030-03-01T14:30:00Z,1,2,0.5,1.5,-1\n"),
        ("nan volume", HDR + "\n2030-03-01T14:30:00Z,1,2,0.5,1.5,nan\n"),
        ("out-of-window invalid row", csv_text(["2030-03-01T14:30:00Z,1,2,0.5,1.5,10", "2030-03-02T14:30:00Z,1,1.0,2,1.2,10"])),
    ]
    for label, text in cases:
        p = write_csv("bad_" + re.sub(r"\W+", "_", label) + ".csv", text)
        H.expect_bad_ohlcv(lambda p=p: CsvOHLCVAdapter({"NQ": p}).get_bars("NQZ30", S, E, as_of=E), "bad csv: " + label)
    d = TMP / "is_a_dir"
    d.mkdir(exist_ok=True)
    H.expect_bad_ohlcv(lambda: CsvOHLCVAdapter({"NQ": str(d)}).get_bars("NQZ30", S, E, as_of=E), "bad csv: directory")
    pbin = write_csv("bad_nonutf8.csv", b"ts_event,open,high,low,close,volume\n2030-03-01T14:30:00Z,1,2,1,1.5,10\n\xff\xfe\x00\n", binary=True)
    H.expect_bad_ohlcv(lambda: CsvOHLCVAdapter({"NQ": pbin}).get_bars("NQZ30", S, E, as_of=E), "bad csv: non-UTF8")


def c3_args():
    nq = write_csv("nq_good_args.csv", csv_text())
    ad = CsvOHLCVAdapter({"NQ": nq})
    bads = [
        ("start naive", lambda: ad.get_bars("NQZ30", "2030-03-01T14:30:00", E, as_of=E)),
        ("start space-Z", lambda: ad.get_bars("NQZ30", "2030-03-01 14:30:00Z", E, as_of=E)),
        ("start empty", lambda: ad.get_bars("NQZ30", "", E, as_of=E)),
        ("start int", lambda: ad.get_bars("NQZ30", 123, E, as_of=E)),
        ("start None", lambda: ad.get_bars("NQZ30", None, E, as_of=E)),
        ("end +00:00", lambda: ad.get_bars("NQZ30", S, "2030-03-01T14:32:00+00:00", as_of=E)),
        ("as_of bad", lambda: ad.get_bars("NQZ30", S, E, as_of="bad")),
        ("as_of naive", lambda: ad.get_bars("NQZ30", S, E, as_of="2030-03-01T14:32:00")),
        ("as_of int", lambda: ad.get_bars("NQZ30", S, E, as_of=123)),
        ("as_of None", lambda: ad.get_bars("NQZ30", S, E, as_of=None)),
        ("start gt end", lambda: ad.get_bars("NQZ30", E, S, as_of=E)),
        ("unknown symbol", lambda: ad.get_bars("XYZ30", S, E, as_of=E)),
        ("empty symbol", lambda: ad.get_bars("", S, E, as_of=E)),
        ("int symbol", lambda: ad.get_bars(123, S, E, as_of=E)),
        ("root not configured", lambda: ad.get_bars("ESZ30", S, E, as_of=E)),
    ]
    for label, fn in bads:
        H.expect_bad_ohlcv(fn, "get_bars args: " + label)
    code = (
        "from premise_distill.review.ohlcv import CsvOHLCVAdapter\n"
        "a = CsvOHLCVAdapter({'NQ': 'no-such-file-xyz.csv'})\n"
        "try:\n"
        "    a.get_bars('NQZ30', '2030-03-01T14:30:00Z', '2030-03-01T14:32:00Z', '2030-03-01T14:32:00Z')\n"
        "except TypeError:\n"
        "    print('KWONLY')\n"
        "except Exception as e:\n"
        "    print('OTHER', type(e).__name__)\n"
        "else:\n"
        "    print('NOERR')\n"
    )
    r = H.run_py(code)
    H.check(r.stdout.strip().splitlines()[-1:] == ["KWONLY"], "get_bars as_of must be keyword-only: %r %r" % (r.stdout[-200:], r.stderr[-300:]))


def c3_import_order():
    code = (
        "import premise_distill.review.ohlcv as o\n"
        "try:\n"
        "    o.CsvOHLCVAdapter(None)\n"
        "except Exception as e:\n"
        "    print('C1', type(e).__name__, getattr(e, 'code', None))\n"
        "a = o.CsvOHLCVAdapter({'NQ': 'no-such-file-xyz.csv'})\n"
        "try:\n"
        "    a.get_bars('NQZ30', '2030-03-01T14:30:00Z', '2030-03-01T14:32:00Z', as_of='2030-03-01T14:32:00Z')\n"
        "except Exception as e:\n"
        "    err2 = e\n"
        "    print('C2', type(e).__name__, getattr(e, 'code', None))\n"
        "from premise_distill.review.history_review import HistoryReviewError as HRE\n"
        "print('SAME', isinstance(err2, HRE))\n"
    )
    r = H.run_py(code)
    lines = r.stdout.strip().splitlines()
    H.check(r.returncode == 0 and lines == ["C1 HistoryReviewError bad_ohlcv", "C2 HistoryReviewError bad_ohlcv", "SAME True"], "fresh ohlcv-first error identity: %r %r" % (r.stdout[-300:], r.stderr[-400:]))


def main():
    H.step("construct", c3_construct)
    H.step("parse", c3_parse)
    H.step("bad csv", c3_bad)
    H.step("args", c3_args)
    H.step("import order", c3_import_order)


try:
    main()
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    H.err("AC3 exception: %r" % (exc,))
H.finish("AC3")
PY

python3 - <<'PY' || RC=1
import copy
import os
import sys

sys.path.insert(0, os.environ["REQ10_TMPD"])
import req10_harness as H
from premise_distill.review import HistoryReviewError, render_history_markdown, review_history
from premise_distill.review.history_review import visible_bars
from premise_distill.review.ohlcv import CsvOHLCVAdapter

TMP = H.tmpdir("c4")
HDR = "ts_event,open,high,low,close,volume"


def row(b):
    return "%s,%s,%s,%s,%s,%s" % (b["timestamp"], b["open"], b["high"], b["low"], b["close"], b["volume"])


def write_csv(name, bars, header=HDR):
    p = TMP / name
    p.write_text(header + "\n" + "\n".join(row(b) for b in bars) + "\n", encoding="utf-8")
    return str(p)


T_LONG = H.make_trade(
    "T-LONG", "NQZ30", "LONG", "2030-04-01T14:30:00Z", "2030-04-01T14:32:00Z", 100.0, 102.0, stop_price=99.0,
    fills=[
        H.make_fill("T-LONG-E", "OPEN", "2030-04-01T14:30:00Z", 100.0),
        H.make_fill("T-LONG-X", "CLOSE", "2030-04-01T14:32:00Z", 102.0),
    ],
)
OP_NQ = H.make_open_position(
    "NQZ30", "LONG", "2030-04-01T14:30:00Z", 100.0, stop_price=95.0,
    fills=[H.make_fill("OPEN-001-E", "OPEN", "2030-04-01T14:30:00Z", 100.0)],
)
PRE_BARS = [H.bar("2030-04-01T14:25:00Z", 80, 81, 79, 80.5), H.bar("2030-04-01T14:29:00Z", 90, 91, 89, 90.5)]
WINDOW_BARS = [
    H.bar("2030-04-01T14:30:00Z", 100, 101, 99.5, 100.5),
    H.bar("2030-04-01T14:31:00Z", 100.5, 102, 100, 101.5),
    H.bar("2030-04-01T14:32:00Z", 101.5, 103, 101, 102),
]
FUTURE_BARS = [
    H.bar("2030-04-01T14:33:00Z", 102, 999, 0.001, 102.5),
    H.bar("2030-04-01T14:34:00Z", 102, 5000, 0.0001, 102.5),
    H.bar("2030-04-01T15:00:00Z", 102, 9999, 0.0001, 102.5),
]
TAMPERED_BARS = [
    H.bar("2030-04-01T14:33:00Z", 50, 60, 40, 55),
    H.bar("2030-04-01T14:34:00Z", 60, 70, 50, 65),
]


def good_bar(ts="2030-04-01T14:30:00Z"):
    return {"timestamp": ts, "open": 100.0, "high": 101.0, "low": 99.0, "close": 100.5, "volume": 10.0}


def c4_truncation():
    ledger = H.ledger([T_LONG], [])
    mds = {}
    for label, bars in [
        ("full", PRE_BARS + WINDOW_BARS + FUTURE_BARS),
        ("tampered", PRE_BARS + WINDOW_BARS + TAMPERED_BARS),
        ("trimmed", WINDOW_BARS),
    ]:
        p = write_csv("trunc_" + label + ".csv", bars)
        r = review_history(ledger, ohlcv=CsvOHLCVAdapter({"NQ": p}))
        mds[label] = r["market_data"]
    md = mds["full"]
    H.eq(H.canonical(mds["tampered"]), H.canonical(md), "tampered future bars changed market_data")
    H.eq(H.canonical(mds["trimmed"]), H.canonical(md), "trimmed csv changed market_data")
    f = md["features"][0]
    H.eq(f["status"], "computed", "trunc status")
    H.eq(f["as_of"], "2030-04-01T14:32:00Z", "trunc as_of")
    H.eq(f["window"], {"first_bar": "2030-04-01T14:30:00Z", "last_bar": "2030-04-01T14:32:00Z", "bars": 3, "minutes_span": 3, "missing_minutes": 0}, "trunc window")
    H.eq(f["excursion"]["inclusive"], {"bars": 3, "min_low": 99.5, "max_high": 103.0, "mfe_points": 3.0, "mae_points": 0.5, "mfe_usd": 60.0, "mae_usd": 10.0}, "trunc inclusive")
    H.eq(f["excursion"]["interior"], {"bars": 1, "min_low": 100.0, "max_high": 102.0, "mfe_points": 2.0, "mae_points": 0.0, "mfe_usd": 40.0, "mae_usd": 0.0}, "trunc interior")
    H.eq([c["bar_range_position"] for c in f["fill_bar_checks"]], [0.3333, 0.5], "trunc fill positions")
    H.check(f["window"]["last_bar"] <= f["as_of"], "window.last_bar <= as_of")
    for c in f["fill_bar_checks"]:
        H.check(c["bar_timestamp"] <= f["as_of"], "fill bar_timestamp <= as_of")
    cov = md["coverage"]
    H.eq(len(cov), 1, "trunc coverage len")
    H.check(cov[0]["data_end"] <= f["as_of"], "coverage.data_end <= as_of")
    H.eq(cov[0]["data_start"], "2030-04-01T14:30:00Z", "trunc coverage data_start (pre-entry bars excluded)")
    H.eq(cov[0]["bars_used"], 3, "trunc coverage bars_used")


def c4_leaky():
    ledger = H.ledger([T_LONG], [])
    all_bars = PRE_BARS + WINDOW_BARS + FUTURE_BARS
    r_csv = review_history(ledger, ohlcv=CsvOHLCVAdapter({"NQ": write_csv("leaky_trim.csv", WINDOW_BARS)}))
    r_leak = review_history(ledger, ohlcv=H.LeakyAdapter(all_bars, source="csv", roots=("NQ",)))
    H.eq(r_leak["market_data"]["source"], "csv", "leaky source csv")
    H.eq(H.canonical(r_leak["market_data"]), H.canonical(r_csv["market_data"]), "leaky adapter must equal trimmed CSV adapter market_data")
    r_gen = review_history(ledger, ohlcv=H.LeakyAdapter(all_bars, roots=("NQ",)))
    md_gen = r_gen["market_data"]
    H.eq(md_gen["source"], "adapter", "generic adapter without source -> adapter")
    md_copy = copy.deepcopy(md_gen)
    md_copy["source"] = "csv"
    H.eq(H.canonical(md_copy), H.canonical(r_csv["market_data"]), "generic leaky adapter market_data differs beyond source")


def c4_recording():
    rec = H.RecordingAdapter(roots=("NQ",))
    r = review_history(H.ledger([T_LONG], [OP_NQ]), ohlcv=rec)
    H.eq(rec.calls, [
        ("NQZ30", "2030-04-01T14:30:00Z", "2030-04-01T14:32:00Z", "2030-04-01T14:32:00Z"),
        ("NQZ30", "2030-04-01T14:30:00Z", "9999-12-31T23:59:59Z", "9999-12-31T23:59:59Z"),
    ], "recording adapter calls (trade then open position)")
    fs = r["market_data"]["features"]
    H.eq([f["feature_id"] for f in fs], ["T-LONG", "OPEN-001"], "recording features order")
    H.eq([f["status"] for f in fs], ["no_data", "no_data"], "recording empty bars -> no_data")
    H.eq([f["no_data_reason"] for f in fs], ["no_bars", "no_bars"], "recording no_data_reason")
    H.check(fs[1]["as_of"] is None, "recording open position no bars -> as_of null")
    t_sec = H.make_trade("T-SEC", "NQZ30", "LONG", "2030-04-01T14:30:45Z", "2030-04-01T14:33:10Z", 100.0, 102.0, stop_price=99.0, fills=[])
    rec2 = H.RecordingAdapter(roots=("NQ",))
    review_history(H.ledger([t_sec], []), ohlcv=rec2)
    H.eq(rec2.calls, [("NQZ30", "2030-04-01T14:30:00Z", "2030-04-01T14:33:10Z", "2030-04-01T14:33:10Z")], "recording floor_min(entry_time) / exit_time verbatim")
    t_xyz = H.make_trade("T-XYZ", "XYZ30", "LONG", "2030-04-01T14:30:00Z", "2030-04-01T14:32:00Z", 100.0, 101.0, fills=[])
    t_es = H.make_trade("T-ES", "ESZ30", "LONG", "2030-04-01T14:30:00Z", "2030-04-01T14:32:00Z", 100.0, 101.0, fills=[])
    rec3 = H.RecordingAdapter(roots=("NQ",), bars=[])
    r3 = review_history(H.ledger([t_xyz, t_es, T_LONG], []), ohlcv=rec3)
    H.eq(len(rec3.calls), 1, "recording: only configured-root trade calls adapter")
    H.eq(rec3.calls[0][0], "NQZ30", "recording call symbol")
    H.eq([f["no_data_reason"] for f in r3["market_data"]["features"]], ["root_unknown", "root_not_configured", "no_bars"], "recording no_data reasons")
    H.eq(r3["market_data"]["features"][0]["as_of"], "2030-04-01T14:32:00Z", "root_unknown trade as_of still exit_time")
    t_a = H.make_trade("T-A", "NQZ30", "LONG", "2030-04-02T14:30:00Z", "2030-04-02T14:31:00Z", 100.0, 101.0, fills=[])
    t_b = H.make_trade("T-B", "NQZ30", "LONG", "2030-04-02T15:00:00Z", "2030-04-02T15:01:00Z", 100.0, 101.0, fills=[])
    rec4 = H.RecordingAdapter(roots=("NQ",), bars=[])
    r4 = review_history(H.ledger([t_b, t_a], []), ohlcv=rec4)
    H.eq([c[1] for c in rec4.calls], ["2030-04-02T15:00:00Z", "2030-04-02T14:30:00Z"], "call order follows feature order (ledger order)")
    H.eq([f["feature_id"] for f in r4["market_data"]["features"]], ["T-B", "T-A"], "feature order follows ledger order")


def c4_adapter_returns():
    ledger = H.ledger([T_LONG], [])

    def arun(result=None, exc=None):
        return review_history(ledger, ohlcv=H.StaticAdapter(result=result, exc=exc, roots=("NQ",)))

    b1 = good_bar("2030-04-01T14:30:00Z")
    b2 = good_bar("2030-04-01T14:31:00Z")
    b3 = good_bar("2030-04-01T14:32:00Z")

    def variant(**kw):
        b = good_bar("2030-04-01T14:30:00Z")
        b.update(kw)
        return [b]

    bads = [
        ("result None", dict(result=None)),
        ("result dict", dict(result=b1)),
        ("result str", dict(result="x")),
        ("result tuple", dict(result=(b1,))),
        ("result list of str", dict(result=["x"])),
        ("bar non-dict", dict(result=[["2030-04-01T14:30:00Z", 1, 2, 1, 1.5, 10]])),
        ("bar missing volume", dict(result=[{k: v for k, v in b1.items() if k != "volume"}])),
        ("bar missing timestamp", dict(result=[{k: v for k, v in b1.items() if k != "timestamp"}])),
        ("timestamp sec 30", dict(result=variant(timestamp="2030-04-01T14:30:30Z"))),
        ("timestamp naive", dict(result=variant(timestamp="2030-04-01T14:30:00"))),
        ("timestamp +00:00", dict(result=variant(timestamp="2030-04-01T14:30:00+00:00"))),
        ("timestamp space-Z", dict(result=variant(timestamp="2030-04-01 14:30:00Z"))),
        ("high < low", dict(result=variant(high=98.0, low=99.0))),
        ("open 0", dict(result=variant(open=0.0))),
        ("negative volume", dict(result=variant(volume=-1.0))),
        ("bool volume", dict(result=variant(volume=True))),
        ("nan close", dict(result=variant(close=float("nan")))),
        ("inf high", dict(result=variant(high=float("inf")))),
        ("str price", dict(result=variant(open="100.0"))),
        ("unsorted", dict(result=[b2, b1])),
        ("duplicate ts", dict(result=[b1, good_bar("2030-04-01T14:30:00Z")])),
    ]
    for label, kw in bads:
        H.expect_bad_ohlcv(lambda kw=kw: arun(**kw), "adapter return: " + label)
    fut_bad = good_bar("2030-04-01T14:40:00Z")
    fut_bad["high"] = 90.0
    fut_bad["low"] = 95.0
    H.expect_bad_ohlcv(lambda: arun(result=[b1, b2, b3, fut_bad]), "adapter return: invalid future bar")
    H.expect_bad_ohlcv(lambda: arun(exc=RuntimeError("boom")), "adapter raising RuntimeError -> bad_ohlcv")
    try:
        arun(exc=HistoryReviewError("bad_ohlcv", "custom-ohlcv-xyz"))
        H.err("adapter raising HistoryReviewError(bad_ohlcv) did not propagate")
    except HistoryReviewError as exc:
        H.eq(exc.code, "bad_ohlcv", "propagated bad_ohlcv code")
        H.eq(exc.detail, "custom-ohlcv-xyz", "propagated bad_ohlcv detail")
    try:
        arun(exc=HistoryReviewError("bad_period", "custom-period-xyz"))
        H.err("adapter raising HistoryReviewError(bad_period) did not propagate")
    except HistoryReviewError as exc:
        H.eq(exc.code, "bad_period", "propagated bad_period code")
        H.eq(exc.detail, "custom-period-xyz", "propagated bad_period detail")


def c4_static():
    src = H.read("src/premise_distill/review/history_review.py")
    H.check(src.count("visible_bars(") >= 2, "history_review.py must contain 'visible_bars(' >= 2 times (def + L2 call)")
    bars = [
        H.bar("2030-04-01T14:30:00Z", 1, 2, 0.5, 1.5),
        H.bar("2030-04-01T14:31:00Z", 1.5, 2.5, 1, 2),
        H.bar("2030-04-01T14:32:00Z", 2, 3, 1.5, 2.5),
    ]
    vis = visible_bars(bars, "2030-04-01T14:31:00Z")
    H.eq([b["timestamp"] for b in vis], ["2030-04-01T14:30:00Z", "2030-04-01T14:31:00Z"], "visible_bars boundary equality included")
    H.check(vis is not bars, "visible_bars must return a new list")
    H.check(vis[0] is not bars[0], "visible_bars must return new bar dicts")
    H.eq(len(bars), 3, "visible_bars must not mutate input list")
    vis[0]["open"] = -5.0
    H.eq(bars[0]["open"], 1.0, "mutating visible_bars output must not affect input bars")
    H.eq(visible_bars(bars, "2030-04-01T14:29:00Z"), [], "visible_bars before all bars -> []")
    H.eq(len(visible_bars(bars, "2030-04-01T14:32:00Z")), 3, "visible_bars as_of equal last bar includes it")
    H.eq(len(visible_bars([], "2030-04-01T14:31:00Z")), 0, "visible_bars empty list")
    for label, fn in [
        ("bars not list", lambda: visible_bars("x", "2030-04-01T14:31:00Z")),
        ("bars None", lambda: visible_bars(None, "2030-04-01T14:31:00Z")),
        ("as_of naive", lambda: visible_bars(bars, "2030-04-01 14:31:00Z")),
        ("as_of not str", lambda: visible_bars(bars, 123)),
        ("as_of +00:00", lambda: visible_bars(bars, "2030-04-01T14:31:00+00:00")),
        ("bar not dict", lambda: visible_bars(["x"], "2030-04-01T14:31:00Z")),
        ("bar missing ts", lambda: visible_bars([{"open": 1.0}], "2030-04-01T14:31:00Z")),
        ("bar bad ts", lambda: visible_bars([{"timestamp": "2030-04-01 14:30:00Z"}], "2030-04-01T14:31:00Z")),
    ]:
        H.expect_bad_ohlcv(fn, "visible_bars: " + label)


def main():
    H.step("truncation probe", c4_truncation)
    H.step("leaky adapter", c4_leaky)
    H.step("recording adapter", c4_recording)
    H.step("adapter returns", c4_adapter_returns)
    H.step("visible_bars static + behavior", c4_static)


try:
    main()
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    H.err("AC4 exception: %r" % (exc,))
H.finish("AC4")
PY
python3 - <<'PY' || RC=1
import copy
import os
import sys

sys.path.insert(0, os.environ["REQ10_TMPD"])
import req10_harness as H
from premise_distill.review import review_history

# FROZEN-CONSTANTS-BEGIN
AS_OF_RULE_TEXT = "每笔已平仓交易 as_of=exit_time，查询 start=floor_min(entry_time)、end=as_of；每个未平仓持仓先以 start=floor_min(entry_time)、end=as_of=9999-12-31T23:59:59Z 查询，取 [floor_min(entry_time), 数据末] 最后一根可见 bar 的 timestamp 作为该持仓 as_of（无 bar 则 as_of=null）；所有返回 bars 一律经 visible_bars(bars, as_of) 截断（仅保留 timestamp <= as_of 的 bars）；symbol 无法匹配 root 或 root 未配置时不调用适配器，记为 no_data。"
NO_DATA_REASONS = ["root_unknown", "root_not_configured", "no_bars"]
LIMITATIONS = ["行情特征为工程实现（engineering_implementation），不是小新神原文规则引用，也不是规则判定。", "HTF 方向与偏见、DOL、流动性清扫、位移、IFVG/CISD、SMT、HTF PDA、盘前情景等语料口径仍需人工判断或素材未覆盖，本报告不自动判定。", "MFE/MAE 的 inclusive 为近似上界（含入场 bar 与出场 bar 的整根高低），interior 为严格下界（不含入场 bar 与出场 bar）；两者都不是成交时点可实现的精确值。", "未复权连续合约：主力切换日可能产生价格跳空，MFE/MAE 与 bar 区间核对可能受换月影响。", "数据缺口不计入可核项：窗口内缺失的 1 分钟 bar 计入 missing_minutes，不插值、不补 bar；缺口分钟的成交 bar_found=false。", "本报告不按盈亏或行情特征倒推 did_right / did_wrong / to_confirm，不输出 A+/A-/B 档位或交易指令。", "成交量仅作展示，不做异常判定；不校验 tick 规则与撮合细节。", "真实成交滑点、盘前情景与计划执行仍需对账单与人工复盘，行情特征不替代对账单。", "行情来源为本地 CSV 或注入的适配器；本报告不联网、不调用 LLM，market_data 不含文件路径。", "不做跨品种（SMT）对比；每个 symbol 只按其 root 匹配行情数据。", "时间口径为 UTC；交易所时区、半日市与休市日历不做推断，仅以数据中的 bar 为准。", "行情特征只是历史事实的工程实现，不是对未来走势的判断，也不构成投资建议。"]
# FROZEN-CONSTANTS-END

NOT_RULE_CITATION_TEXT = "工程实现特征：不是规则判定，不是小新神原文引用，不改变 rule_comparison / did_right / did_wrong / to_confirm 状态。"
MD_KEYS = ["enabled", "source", "label", "no_lookahead", "as_of_rule", "summary", "coverage", "limitations", "features"]
SUMMARY_KEYS = ["features_total", "computed", "no_data", "trades", "open_positions", "fill_checks_total", "fill_checks_bar_found", "fill_checks_in_range"]
COVERAGE_KEYS = ["root", "symbols", "data_start", "data_end", "bars_used", "features", "computed", "no_data"]
FEATURE_KEYS = ["feature_id", "kind", "trade_id", "position_id", "symbol", "root", "side", "status", "no_data_reason", "as_of", "entry_time", "entry_price", "exit_time", "multiplier", "label", "not_rule_citation", "window", "fill_bar_checks", "excursion"]
WINDOW_KEYS = ["first_bar", "last_bar", "bars", "minutes_span", "missing_minutes"]
FILL_CHECK_KEYS = ["fill_id", "action", "time", "price", "bar_timestamp", "bar_found", "bar_low", "bar_high", "in_range", "bar_range_position"]
EXC_KEYS = ["bars", "min_low", "max_high", "mfe_points", "mae_points", "mfe_usd", "mae_usd"]
NULL_EXC = {"bars": 0, "min_low": None, "max_high": None, "mfe_points": None, "mae_points": None, "mfe_usd": None, "mae_usd": None}
NO_DATA_WINDOW = {"first_bar": None, "last_bar": None, "bars": 0, "minutes_span": None, "missing_minutes": None}


def check_md_shape(md, label):
    H.eq(list(md.keys()), MD_KEYS, label + " market_data keys/order")
    H.eq(list(md["summary"].keys()), SUMMARY_KEYS, label + " summary keys/order")
    for i, c in enumerate(md["coverage"]):
        H.eq(list(c.keys()), COVERAGE_KEYS, label + " coverage[%d] keys/order" % i)
    for f in md["features"]:
        H.eq(list(f.keys()), FEATURE_KEYS, label + " feature keys/order")
        H.eq(list(f["window"].keys()), WINDOW_KEYS, label + " window keys/order")
        H.eq(list(f["excursion"].keys()), ["inclusive", "interior"], label + " excursion keys/order")
        H.eq(list(f["excursion"]["inclusive"].keys()), EXC_KEYS, label + " inclusive keys/order")
        H.eq(list(f["excursion"]["interior"].keys()), EXC_KEYS, label + " interior keys/order")
        for j, chk in enumerate(f["fill_bar_checks"]):
            H.eq(list(chk.keys()), FILL_CHECK_KEYS, label + " fill_bar_checks[%d] keys/order" % j)
    H.check(md["enabled"] is True, label + " enabled")
    H.check(md["no_lookahead"] is True, label + " no_lookahead")
    H.eq(md["label"], "engineering_implementation", label + " label")
    H.eq(md["as_of_rule"], AS_OF_RULE_TEXT, label + " as_of_rule")
    H.eq(md["limitations"], LIMITATIONS, label + " limitations")
    H.check(md["source"] in ("csv", "adapter"), label + " source")


def check_invariants(md, label):
    for f in md["features"]:
        if f["status"] == "computed":
            w = f["window"]
            H.check(w["bars"] >= 1, label + " computed window.bars >= 1")
            H.eq(w["bars"], f["excursion"]["inclusive"]["bars"], label + " window.bars == inclusive.bars")
            H.check(w["first_bar"] <= w["last_bar"] <= f["as_of"], label + " window ordering / <= as_of")
            H.check(w["missing_minutes"] >= 0, label + " missing_minutes >= 0")
            H.check(w["missing_minutes"] == w["minutes_span"] - w["bars"], label + " missing_minutes == span - bars")
        else:
            H.eq(f["status"], "no_data", label + " status")
            H.eq(f["window"], NO_DATA_WINDOW, label + " no_data window")
            for win in ("inclusive", "interior"):
                H.eq(f["excursion"][win], NULL_EXC, label + " no_data %s nulls" % win)
        for chk in f["fill_bar_checks"]:
            if f["as_of"] is not None:
                H.check(chk["bar_timestamp"] <= f["as_of"], label + " fill bar_timestamp <= as_of")
            if chk["bar_found"]:
                H.check(chk["in_range"] in (True, False), label + " bar_found -> in_range bool")
            else:
                H.check(chk["bar_low"] is None and chk["bar_high"] is None and chk["in_range"] is None and chk["bar_range_position"] is None, label + " bar_found false -> nulls")
        H.eq(f["label"], "engineering_implementation", label + " feature label")
        H.eq(f["not_rule_citation"], NOT_RULE_CITATION_TEXT, label + " not_rule_citation")


def check_frozen_texts():
    H.eq(len(LIMITATIONS), 12, "LIMITATIONS length")
    merged = "\n".join(LIMITATIONS + [AS_OF_RULE_TEXT, NOT_RULE_CITATION_TEXT])
    for kw in ["HTF", "DOL", "清扫", "位移", "IFVG", "CISD", "SMT", "PDA", "盘前", "滑点", "engineering_implementation", "inclusive", "interior", "不构成投资建议", "visible_bars", "as_of"]:
        H.check(kw in merged, "frozen texts missing keyword " + kw)


def run_probe(trades, opens, bars, *, multipliers=None, roots=("NQ", "ES", "MNQ", "MES"), source=None):
    ad = H.RecordingAdapter(roots=roots, bars=bars, multipliers=multipliers, source=source)
    return review_history(H.ledger(trades, opens), ohlcv=ad), ad


def p1_long():
    fills = [
        H.make_fill("T-LONG-E", "OPEN", "2030-05-01T14:30:00Z", 100.0),
        H.make_fill("T-LONG-X", "CLOSE", "2030-05-01T14:34:00Z", 103.0),
    ]
    t = H.make_trade("T-LONG", "NQZ30", "LONG", "2030-05-01T14:30:00Z", "2030-05-01T14:34:00Z", 100.0, 103.0, stop_price=99.0, fills=fills)
    bars = [
        H.bar("2030-05-01T14:25:00Z", 90, 91, 89, 90.5),
        H.bar("2030-05-01T14:29:00Z", 95, 96, 94, 95),
        H.bar("2030-05-01T14:30:00Z", 100, 101.0, 99.5, 100.5),
        H.bar("2030-05-01T14:31:00Z", 100.5, 102.0, 100.0, 101.5),
        H.bar("2030-05-01T14:32:00Z", 101.5, 103.0, 101.0, 102.5),
        H.bar("2030-05-01T14:33:00Z", 102.5, 102.8, 101.8, 102.0),
        H.bar("2030-05-01T14:34:00Z", 102.0, 104.5, 101.9, 103.0),
        H.bar("2030-05-01T14:35:00Z", 103, 200.0, 50.0, 103),
        H.bar("2030-05-01T14:40:00Z", 103, 300.0, 1.0, 103),
    ]
    r, ad = run_probe([t], [], bars)
    md = r["market_data"]
    check_md_shape(md, "P1")
    check_invariants(md, "P1")
    H.eq(len(md["features"]), 1, "P1 features len")
    f = md["features"][0]
    H.eq(f["feature_id"], "T-LONG", "P1 feature_id")
    H.eq(f["kind"], "trade", "P1 kind")
    H.eq(f["trade_id"], "T-LONG", "P1 trade_id")
    H.check(f["position_id"] is None, "P1 position_id null")
    H.eq(f["symbol"], "NQZ30", "P1 symbol")
    H.eq(f["root"], "NQ", "P1 root")
    H.eq(f["side"], "LONG", "P1 side")
    H.eq(f["status"], "computed", "P1 status")
    H.check(f["no_data_reason"] is None, "P1 no_data_reason null")
    H.eq(f["as_of"], "2030-05-01T14:34:00Z", "P1 as_of")
    H.eq(f["entry_time"], "2030-05-01T14:30:00Z", "P1 entry_time")
    H.eq(f["entry_price"], 100.0, "P1 entry_price")
    H.eq(f["exit_time"], "2030-05-01T14:34:00Z", "P1 exit_time")
    H.eq(f["multiplier"], 20.0, "P1 multiplier")
    H.eq(f["window"], {"first_bar": "2030-05-01T14:30:00Z", "last_bar": "2030-05-01T14:34:00Z", "bars": 5, "minutes_span": 5, "missing_minutes": 0}, "P1 window")
    H.eq(f["excursion"]["inclusive"], {"bars": 5, "min_low": 99.5, "max_high": 104.5, "mfe_points": 4.5, "mae_points": 0.5, "mfe_usd": 90.0, "mae_usd": 10.0}, "P1 inclusive")
    H.eq(f["excursion"]["interior"], {"bars": 3, "min_low": 100.0, "max_high": 103.0, "mfe_points": 3.0, "mae_points": 0.0, "mfe_usd": 60.0, "mae_usd": 0.0}, "P1 interior")
    H.eq(f["fill_bar_checks"], [
        {"fill_id": "T-LONG-E", "action": "OPEN", "time": "2030-05-01T14:30:00Z", "price": 100.0, "bar_timestamp": "2030-05-01T14:30:00Z", "bar_found": True, "bar_low": 99.5, "bar_high": 101.0, "in_range": True, "bar_range_position": 0.3333},
        {"fill_id": "T-LONG-X", "action": "CLOSE", "time": "2030-05-01T14:34:00Z", "price": 103.0, "bar_timestamp": "2030-05-01T14:34:00Z", "bar_found": True, "bar_low": 101.9, "bar_high": 104.5, "in_range": True, "bar_range_position": 0.4231},
    ], "P1 fill_bar_checks")
    H.eq(md["summary"], {"features_total": 1, "computed": 1, "no_data": 0, "trades": 1, "open_positions": 0, "fill_checks_total": 2, "fill_checks_bar_found": 2, "fill_checks_in_range": 2}, "P1 summary")
    H.eq(md["coverage"], [{"root": "NQ", "symbols": ["NQZ30"], "data_start": "2030-05-01T14:30:00Z", "data_end": "2030-05-01T14:34:00Z", "bars_used": 5, "features": 1, "computed": 1, "no_data": 0}], "P1 coverage")
    r_ov, _ = run_probe([t], [], bars, multipliers={"NQ": 10.0})
    f_ov = r_ov["market_data"]["features"][0]
    H.eq((f_ov["multiplier"], f_ov["excursion"]["inclusive"]["mfe_usd"], f_ov["excursion"]["inclusive"]["mae_usd"]), (10.0, 45.0, 5.0), "P1 multipliers override inclusive usd")
    H.eq((f_ov["excursion"]["interior"]["mfe_usd"], f_ov["excursion"]["interior"]["mae_usd"]), (30.0, 0.0), "P1 multipliers override interior usd")
    t_mes = copy.deepcopy(t)
    t_mes["trade_id"] = "T-MES"
    t_mes["symbol"] = "MESZ30"
    r_mes, _ = run_probe([t_mes], [], bars)
    f_mes = r_mes["market_data"]["features"][0]
    H.eq(f_mes["root"], "MES", "P1 MES root")
    H.eq(f_mes["multiplier"], 5.0, "P1 MES multiplier")
    H.eq((f_mes["excursion"]["inclusive"]["mfe_usd"], f_mes["excursion"]["inclusive"]["mae_usd"]), (22.5, 2.5), "P1 MES inclusive usd")
    r_leak = review_history(H.ledger([t], []), ohlcv=H.LeakyAdapter(bars, roots=("NQ",)))
    H.eq(H.canonical(r_leak["market_data"]), H.canonical(md), "P1 leaky adapter must equal truncated result")


def p2_short_gap():
    fills = [
        H.make_fill("T-SHORT-E", "OPEN", "2030-05-02T15:00:00Z", 100.0),
        H.make_fill("T-SHORT-X", "CLOSE", "2030-05-02T15:05:00Z", 98.0),
    ]
    t = H.make_trade("T-SHORT", "NQZ30", "SHORT", "2030-05-02T15:00:00Z", "2030-05-02T15:05:00Z", 100.0, 98.0, stop_price=101.0, fills=fills)
    bars = [
        H.bar("2030-05-02T15:00:00Z", 100, 100.2, 99.0, 99.5),
        H.bar("2030-05-02T15:01:00Z", 99.5, 99.8, 98.8, 99.0),
        H.bar("2030-05-02T15:03:00Z", 99.0, 99.5, 98.0, 98.5),
        H.bar("2030-05-02T15:04:00Z", 98.5, 99.0, 97.5, 98.0),
        H.bar("2030-05-02T15:05:00Z", 98.0, 98.6, 97.9, 98.0),
    ]
    r, _ = run_probe([t], [], bars)
    md = r["market_data"]
    check_md_shape(md, "P2")
    check_invariants(md, "P2")
    f = md["features"][0]
    H.eq(f["side"], "SHORT", "P2 side")
    H.eq(f["window"], {"first_bar": "2030-05-02T15:00:00Z", "last_bar": "2030-05-02T15:05:00Z", "bars": 5, "minutes_span": 6, "missing_minutes": 1}, "P2 window (gap)")
    H.eq(f["excursion"]["inclusive"], {"bars": 5, "min_low": 97.5, "max_high": 100.2, "mfe_points": 2.5, "mae_points": 0.2, "mfe_usd": 50.0, "mae_usd": 4.0}, "P2 inclusive (short)")
    H.eq(f["excursion"]["interior"], {"bars": 3, "min_low": 97.5, "max_high": 99.8, "mfe_points": 2.5, "mae_points": -0.2, "mfe_usd": 50.0, "mae_usd": -4.0}, "P2 interior (short, negative mae unclamped)")
    H.eq(f["fill_bar_checks"], [
        {"fill_id": "T-SHORT-E", "action": "OPEN", "time": "2030-05-02T15:00:00Z", "price": 100.0, "bar_timestamp": "2030-05-02T15:00:00Z", "bar_found": True, "bar_low": 99.0, "bar_high": 100.2, "in_range": True, "bar_range_position": 0.8333},
        {"fill_id": "T-SHORT-X", "action": "CLOSE", "time": "2030-05-02T15:05:00Z", "price": 98.0, "bar_timestamp": "2030-05-02T15:05:00Z", "bar_found": True, "bar_low": 97.9, "bar_high": 98.6, "in_range": True, "bar_range_position": 0.1429},
    ], "P2 fill_bar_checks")
    H.eq((md["summary"]["fill_checks_total"], md["summary"]["fill_checks_bar_found"], md["summary"]["fill_checks_in_range"]), (2, 2, 2), "P2 summary fill counts")


def p2b_gap_fill():
    fills = [
        H.make_fill("T-GAP-E", "OPEN", "2030-05-03T15:02:00Z", 98.0),
        H.make_fill("T-GAP-X", "CLOSE", "2030-05-03T15:03:00Z", 98.5),
    ]
    t = H.make_trade("T-GAP", "NQZ30", "LONG", "2030-05-03T15:02:00Z", "2030-05-03T15:03:00Z", 98.0, 98.5, stop_price=97.0, fills=fills)
    bars = [H.bar("2030-05-03T15:03:00Z", 98.2, 98.5, 97.5, 98.4)]
    r, _ = run_probe([t], [], bars)
    md = r["market_data"]
    check_md_shape(md, "P2b")
    check_invariants(md, "P2b")
    f = md["features"][0]
    H.eq(f["status"], "computed", "P2b status")
    H.eq(f["as_of"], "2030-05-03T15:03:00Z", "P2b as_of")
    H.eq(f["window"], {"first_bar": "2030-05-03T15:03:00Z", "last_bar": "2030-05-03T15:03:00Z", "bars": 1, "minutes_span": 2, "missing_minutes": 1}, "P2b window")
    H.eq(f["excursion"]["inclusive"], {"bars": 1, "min_low": 97.5, "max_high": 98.5, "mfe_points": 0.5, "mae_points": 0.5, "mfe_usd": 10.0, "mae_usd": 10.0}, "P2b inclusive")
    H.eq(f["excursion"]["interior"], NULL_EXC, "P2b interior 0 bars -> nulls")
    H.eq(f["fill_bar_checks"], [
        {"fill_id": "T-GAP-E", "action": "OPEN", "time": "2030-05-03T15:02:00Z", "price": 98.0, "bar_timestamp": "2030-05-03T15:02:00Z", "bar_found": False, "bar_low": None, "bar_high": None, "in_range": None, "bar_range_position": None},
        {"fill_id": "T-GAP-X", "action": "CLOSE", "time": "2030-05-03T15:03:00Z", "price": 98.5, "bar_timestamp": "2030-05-03T15:03:00Z", "bar_found": True, "bar_low": 97.5, "bar_high": 98.5, "in_range": True, "bar_range_position": 1.0},
    ], "P2b fill_bar_checks (gap minute bar_found=false)")
    H.eq((md["summary"]["fill_checks_total"], md["summary"]["fill_checks_bar_found"], md["summary"]["fill_checks_in_range"]), (2, 1, 1), "P2b summary fill counts")


def p3_flat_es():
    fills = [
        H.make_fill("T-FLAT-E", "OPEN", "2030-05-04T14:45:00Z", 5000.0),
        H.make_fill("T-FLAT-X", "CLOSE", "2030-05-04T14:47:00Z", 5002.0),
    ]
    t = H.make_trade("T-FLAT", "ESZ30", "LONG", "2030-05-04T14:45:00Z", "2030-05-04T14:47:00Z", 5000.0, 5002.0, stop_price=4998.0, fills=fills)
    bars = [
        H.bar("2030-05-04T14:44:00Z", 4990, 4995, 4985, 4990),
        H.bar("2030-05-04T14:45:00Z", 5000.0, 5001.0, 4999.0, 5000.5),
        H.bar("2030-05-04T14:46:00Z", 5000.5, 5002.0, 5000.0, 5001.5),
        H.bar("2030-05-04T14:47:00Z", 5002.0, 5002.0, 5002.0, 5002.0),
    ]
    r, _ = run_probe([t], [], bars)
    md = r["market_data"]
    check_md_shape(md, "P3")
    check_invariants(md, "P3")
    f = md["features"][0]
    H.eq(f["root"], "ES", "P3 root")
    H.eq(f["multiplier"], 50.0, "P3 ES multiplier")
    H.eq(f["window"], {"first_bar": "2030-05-04T14:45:00Z", "last_bar": "2030-05-04T14:47:00Z", "bars": 3, "minutes_span": 3, "missing_minutes": 0}, "P3 window")
    H.eq(f["excursion"]["inclusive"], {"bars": 3, "min_low": 4999.0, "max_high": 5002.0, "mfe_points": 2.0, "mae_points": 1.0, "mfe_usd": 100.0, "mae_usd": 50.0}, "P3 inclusive (ES x50)")
    H.eq(f["excursion"]["interior"], {"bars": 1, "min_low": 5000.0, "max_high": 5002.0, "mfe_points": 2.0, "mae_points": 0.0, "mfe_usd": 100.0, "mae_usd": 0.0}, "P3 interior")
    H.eq(f["fill_bar_checks"][0]["bar_range_position"], 0.5, "P3 open fill position")
    H.check(f["fill_bar_checks"][1]["bar_found"] is True, "P3 flat bar found")
    H.check(f["fill_bar_checks"][1]["in_range"] is True, "P3 flat bar in_range boundary")
    H.check(f["fill_bar_checks"][1]["bar_range_position"] is None, "P3 flat bar position must be null")
    H.eq(md["coverage"], [{"root": "ES", "symbols": ["ESZ30"], "data_start": "2030-05-04T14:45:00Z", "data_end": "2030-05-04T14:47:00Z", "bars_used": 3, "features": 1, "computed": 1, "no_data": 0}], "P3 coverage")


def p4_mnq_out_of_range():
    t_oor = H.make_trade(
        "T-OOR", "MNQZ30", "LONG", "2030-05-05T14:40:00Z", "2030-05-05T14:42:00Z", 15000.0, 15001.0, stop_price=14999.0,
        fills=[H.make_fill("T-OOR-E", "OPEN", "2030-05-05T14:40:00Z", 15002.0), H.make_fill("T-OOR-X", "CLOSE", "2030-05-05T14:42:00Z", 14998.9)],
    )
    bars_oor = [
        H.bar("2030-05-05T14:40:00Z", 15000, 15000.5, 14999.5, 15000.2),
        H.bar("2030-05-05T14:41:00Z", 15000.2, 15000.8, 15000.0, 15000.5),
        H.bar("2030-05-05T14:42:00Z", 15000.5, 15001.0, 15000.1, 15001.0),
    ]
    t_neg = H.make_trade(
        "T-NEG", "MNQZ30", "LONG", "2030-05-06T14:40:00Z", "2030-05-06T14:41:00Z", 15000.0, 14997.0, stop_price=14990.0,
        fills=[H.make_fill("T-NEG-E", "OPEN", "2030-05-06T14:40:00Z", 15000.0), H.make_fill("T-NEG-X", "CLOSE", "2030-05-06T14:41:00Z", 14997.0)],
    )
    bars_neg = [
        H.bar("2030-05-06T14:40:00Z", 14999.0, 14999.5, 14998.0, 14998.5),
        H.bar("2030-05-06T14:41:00Z", 14998.5, 14998.8, 14996.0, 14997.0),
    ]
    r, _ = run_probe([t_oor, t_neg], [], bars_oor + bars_neg)
    md = r["market_data"]
    check_md_shape(md, "P4")
    check_invariants(md, "P4")
    H.eq([f["feature_id"] for f in md["features"]], ["T-OOR", "T-NEG"], "P4 feature order")
    f_oor, f_neg = md["features"]
    H.eq(f_oor["multiplier"], 2.0, "P4 MNQ multiplier")
    H.eq(f_oor["excursion"]["inclusive"], {"bars": 3, "min_low": 14999.5, "max_high": 15001.0, "mfe_points": 1.0, "mae_points": 0.5, "mfe_usd": 2.0, "mae_usd": 1.0}, "P4 T-OOR inclusive (MNQ x2)")
    H.eq(f_oor["excursion"]["interior"], {"bars": 1, "min_low": 15000.0, "max_high": 15000.8, "mfe_points": 0.8, "mae_points": 0.0, "mfe_usd": 1.6, "mae_usd": 0.0}, "P4 T-OOR interior")
    H.eq(f_oor["fill_bar_checks"][0]["in_range"], False, "P4 T-OOR open above high -> in_range False")
    H.eq(f_oor["fill_bar_checks"][0]["bar_range_position"], 2.5, "P4 T-OOR position 2.5 unclamped")
    H.eq(f_oor["fill_bar_checks"][1]["in_range"], False, "P4 T-OOR close below low -> in_range False")
    H.eq(f_oor["fill_bar_checks"][1]["bar_range_position"], -1.3333, "P4 T-OOR position -1.3333 unclamped")
    H.eq(f_neg["excursion"]["inclusive"], {"bars": 2, "min_low": 14996.0, "max_high": 14999.5, "mfe_points": -0.5, "mae_points": 4.0, "mfe_usd": -1.0, "mae_usd": 8.0}, "P4 T-NEG inclusive (negative mfe unclamped)")
    H.eq(f_neg["excursion"]["interior"], NULL_EXC, "P4 T-NEG interior 0 bars -> nulls")
    H.eq(f_neg["window"], {"first_bar": "2030-05-06T14:40:00Z", "last_bar": "2030-05-06T14:41:00Z", "bars": 2, "minutes_span": 2, "missing_minutes": 0}, "P4 T-NEG window")
    H.eq(f_neg["fill_bar_checks"][0]["in_range"], False, "P4 T-NEG open above high -> in_range False")
    H.eq(f_neg["fill_bar_checks"][0]["bar_range_position"], 1.3333, "P4 T-NEG open position 1.3333")
    H.eq(f_neg["fill_bar_checks"][1]["in_range"], True, "P4 T-NEG close in range")
    H.eq(f_neg["fill_bar_checks"][1]["bar_range_position"], 0.3571, "P4 T-NEG close position 0.3571")
    H.eq(md["summary"], {"features_total": 2, "computed": 2, "no_data": 0, "trades": 2, "open_positions": 0, "fill_checks_total": 4, "fill_checks_bar_found": 4, "fill_checks_in_range": 1}, "P4 summary")
    H.eq(md["coverage"], [{"root": "MNQ", "symbols": ["MNQZ30"], "data_start": "2030-05-05T14:40:00Z", "data_end": "2030-05-06T14:41:00Z", "bars_used": 5, "features": 2, "computed": 2, "no_data": 0}], "P4 coverage")


def p5_rounding():
    fills = [
        H.make_fill("T-ROUND-E", "OPEN", "2030-05-07T14:30:00Z", 100.0),
        H.make_fill("T-ROUND-X", "CLOSE", "2030-05-07T14:31:00Z", 100.0),
    ]
    t = H.make_trade("T-ROUND", "NQZ30", "LONG", "2030-05-07T14:30:00Z", "2030-05-07T14:31:00Z", 100.0, 100.0, stop_price=99.0, fills=fills)
    bars = [
        {"timestamp": "2030-05-07T14:30:00Z", "open": 100.0, "high": 100.00025, "low": 99.99985, "close": 100.0, "volume": 10.0},
        {"timestamp": "2030-05-07T14:31:00Z", "open": 100.0, "high": 100.0001, "low": 99.9999, "close": 100.0, "volume": 10.0},
    ]
    r, _ = run_probe([t], [], bars)
    md = r["market_data"]
    check_md_shape(md, "P5")
    check_invariants(md, "P5")
    f = md["features"][0]
    H.eq(f["excursion"]["inclusive"]["bars"], 2, "P5 inclusive bars")
    H.eq(f["excursion"]["inclusive"]["mfe_points"], 0.0003, "P5 mfe_points ROUND_HALF_UP (Decimal 0.00025 -> 0.0003)")
    H.eq(f["excursion"]["inclusive"]["mae_points"], 0.0002, "P5 mae_points ROUND_HALF_UP (Decimal 0.00015 -> 0.0002)")
    H.eq(f["excursion"]["inclusive"]["mfe_usd"], 0.01, "P5 mfe_usd (0.00025*20=0.005 -> 0.01)")
    H.eq(f["excursion"]["inclusive"]["mae_usd"], 0.0, "P5 mae_usd (0.00015*20=0.003 -> 0.00)")
    H.eq(f["excursion"]["interior"], NULL_EXC, "P5 interior 0 bars -> nulls")
    H.eq(f["fill_bar_checks"][0]["bar_range_position"], 0.375, "P5 fill0 position 0.375")
    H.eq(f["fill_bar_checks"][1]["bar_range_position"], 0.5, "P5 fill1 position 0.5")


def p6_no_data():
    def tr(tid, sym):
        return H.make_trade(
            tid, sym, "LONG", "2030-06-01T14:30:00Z", "2030-06-01T14:32:00Z", 100.0, 101.0,
            fills=[H.make_fill(tid + "-E", "OPEN", "2030-06-01T14:30:00Z", 100.0), H.make_fill(tid + "-X", "CLOSE", "2030-06-01T14:32:00Z", 101.0)],
        )

    rec = H.RecordingAdapter(roots=("NQ",), bars=[])
    r = review_history(H.ledger([tr("T-XYZ", "XYZ30"), tr("T-ES", "ESZ30"), tr("T-NQ", "NQZ30")], []), ohlcv=rec)
    md = r["market_data"]
    check_md_shape(md, "P6")
    check_invariants(md, "P6")
    H.eq(len(rec.calls), 1, "P6 adapter calls (only configured-root trade)")
    H.eq(rec.calls[0], ("NQZ30", "2030-06-01T14:30:00Z", "2030-06-01T14:32:00Z", "2030-06-01T14:32:00Z"), "P6 call arg")
    fs = md["features"]
    H.eq([f["feature_id"] for f in fs], ["T-XYZ", "T-ES", "T-NQ"], "P6 feature ids")
    H.eq([f["status"] for f in fs], ["no_data"] * 3, "P6 statuses")
    H.eq([f["no_data_reason"] for f in fs], ["root_unknown", "root_not_configured", "no_bars"], "P6 reasons")
    H.eq([f["root"] for f in fs], [None, "ES", "NQ"], "P6 roots")
    H.eq([f["multiplier"] for f in fs], [None, 50.0, 20.0], "P6 multipliers")
    H.eq([f["as_of"] for f in fs], ["2030-06-01T14:32:00Z"] * 3, "P6 as_of == exit_time")
    for f in fs:
        H.eq(f["window"], NO_DATA_WINDOW, "P6 window " + f["feature_id"])
        H.eq(f["excursion"]["inclusive"], NULL_EXC, "P6 inclusive " + f["feature_id"])
        H.eq(f["excursion"]["interior"], NULL_EXC, "P6 interior " + f["feature_id"])
        H.eq(len(f["fill_bar_checks"]), 2, "P6 fill checks len " + f["feature_id"])
        for chk in f["fill_bar_checks"]:
            H.check(chk["bar_found"] is False and chk["bar_low"] is None and chk["bar_high"] is None and chk["in_range"] is None and chk["bar_range_position"] is None, "P6 fill check nulls")
    H.eq(fs[0]["fill_bar_checks"][0]["bar_timestamp"], "2030-06-01T14:30:00Z", "P6 bar_timestamp")
    H.eq(md["summary"], {"features_total": 3, "computed": 0, "no_data": 3, "trades": 3, "open_positions": 0, "fill_checks_total": 6, "fill_checks_bar_found": 0, "fill_checks_in_range": 0}, "P6 summary")
    H.eq(md["coverage"], [
        {"root": "ES", "symbols": ["ESZ30"], "data_start": None, "data_end": None, "bars_used": 0, "features": 1, "computed": 0, "no_data": 1},
        {"root": "NQ", "symbols": ["NQZ30"], "data_start": None, "data_end": None, "bars_used": 0, "features": 1, "computed": 0, "no_data": 1},
    ], "P6 coverage")


def p6b_open_no_bars():
    op = H.make_open_position(
        "NQZ30", "LONG", "2030-06-02T14:30:00Z", 10.0, stop_price=9.0,
        fills=[H.make_fill("OPEN-001-E", "OPEN", "2030-06-02T14:30:00Z", 10.0)],
    )
    bars = [H.bar("2030-06-02T14:00:00Z", 9, 9.5, 8.5, 9)]
    r, ad = run_probe([], [op], bars)
    md = r["market_data"]
    check_md_shape(md, "P6b")
    check_invariants(md, "P6b")
    f = md["features"][0]
    H.eq(f["feature_id"], "OPEN-001", "P6b feature_id")
    H.eq(f["position_id"], "OPEN-001", "P6b position_id")
    H.check(f["trade_id"] is None, "P6b trade_id null")
    H.check(f["exit_time"] is None, "P6b exit_time null")
    H.eq(f["status"], "no_data", "P6b status")
    H.eq(f["no_data_reason"], "no_bars", "P6b reason")
    H.check(f["as_of"] is None, "P6b as_of null")
    H.eq(f["window"], NO_DATA_WINDOW, "P6b window")
    H.eq(f["fill_bar_checks"][0]["bar_found"], False, "P6b fill bar_found false")
    H.eq(md["summary"], {"features_total": 1, "computed": 0, "no_data": 1, "trades": 0, "open_positions": 1, "fill_checks_total": 1, "fill_checks_bar_found": 0, "fill_checks_in_range": 0}, "P6b summary")
    H.eq(md["coverage"], [{"root": "NQ", "symbols": ["NQZ30"], "data_start": None, "data_end": None, "bars_used": 0, "features": 1, "computed": 0, "no_data": 1}], "P6b coverage")
    H.eq(len(ad.calls), 1, "P6b adapter call count")
    H.eq(ad.calls[0], ("NQZ30", "2030-06-02T14:30:00Z", "9999-12-31T23:59:59Z", "9999-12-31T23:59:59Z"), "P6b open-position call args")


def p7_open_positions():
    op1 = H.make_open_position(
        "NQZ30", "LONG", "2030-06-03T14:30:00Z", 100.0, stop_price=95.0,
        fills=[
            H.make_fill("OPEN-001-E", "OPEN", "2030-06-03T14:30:00Z", 100.0),
            H.make_fill("OPEN-001-A", "ADD", "2030-06-03T14:32:00Z", 101.0),
        ],
    )
    bars_nq = [
        H.bar("2030-06-03T14:20:00Z", 80, 85, 75, 80),
        H.bar("2030-06-03T14:29:00Z", 88, 90, 88, 89),
        H.bar("2030-06-03T14:30:00Z", 100, 102, 98, 101),
        H.bar("2030-06-03T14:31:00Z", 101, 103, 99, 102),
        H.bar("2030-06-03T14:32:00Z", 102, 104, 101, 103),
        H.bar("2030-06-03T14:33:00Z", 103, 105, 102, 104),
        H.bar("2030-06-03T14:34:00Z", 104, 106, 103, 105),
    ]
    r1, ad1 = run_probe([], [op1], bars_nq)
    md = r1["market_data"]
    check_md_shape(md, "P7")
    check_invariants(md, "P7")
    f = md["features"][0]
    H.eq(f["feature_id"], "OPEN-001", "P7 feature_id")
    H.eq(f["position_id"], "OPEN-001", "P7 position_id")
    H.eq(f["kind"], "open_position", "P7 kind")
    H.check(f["trade_id"] is None, "P7 trade_id null")
    H.check(f["exit_time"] is None, "P7 exit_time null")
    H.eq(f["symbol"], "NQZ30", "P7 symbol")
    H.eq(f["root"], "NQ", "P7 root")
    H.eq(f["side"], "LONG", "P7 side")
    H.eq(f["status"], "computed", "P7 status")
    H.eq(f["as_of"], "2030-06-03T14:34:00Z", "P7 as_of = last visible bar")
    H.eq(f["entry_time"], "2030-06-03T14:30:00Z", "P7 entry_time")
    H.eq(f["entry_price"], 100.0, "P7 entry_price")
    H.eq(f["multiplier"], 20.0, "P7 multiplier")
    H.eq(f["window"], {"first_bar": "2030-06-03T14:30:00Z", "last_bar": "2030-06-03T14:34:00Z", "bars": 5, "minutes_span": 5, "missing_minutes": 0}, "P7 window")
    H.eq(f["excursion"]["inclusive"], {"bars": 5, "min_low": 98.0, "max_high": 106.0, "mfe_points": 6.0, "mae_points": 2.0, "mfe_usd": 120.0, "mae_usd": 40.0}, "P7 inclusive")
    H.eq(f["excursion"]["interior"], {"bars": 4, "min_low": 99.0, "max_high": 106.0, "mfe_points": 6.0, "mae_points": 1.0, "mfe_usd": 120.0, "mae_usd": 20.0}, "P7 interior (excludes entry bar, keeps last bar)")
    H.eq(f["fill_bar_checks"], [
        {"fill_id": "OPEN-001-E", "action": "OPEN", "time": "2030-06-03T14:30:00Z", "price": 100.0, "bar_timestamp": "2030-06-03T14:30:00Z", "bar_found": True, "bar_low": 98.0, "bar_high": 102.0, "in_range": True, "bar_range_position": 0.5},
        {"fill_id": "OPEN-001-A", "action": "ADD", "time": "2030-06-03T14:32:00Z", "price": 101.0, "bar_timestamp": "2030-06-03T14:32:00Z", "bar_found": True, "bar_low": 101.0, "bar_high": 104.0, "in_range": True, "bar_range_position": 0.0},
    ], "P7 fill_bar_checks")
    H.eq(md["summary"], {"features_total": 1, "computed": 1, "no_data": 0, "trades": 0, "open_positions": 1, "fill_checks_total": 2, "fill_checks_bar_found": 2, "fill_checks_in_range": 2}, "P7 summary")
    H.eq(md["coverage"], [{"root": "NQ", "symbols": ["NQZ30"], "data_start": "2030-06-03T14:30:00Z", "data_end": "2030-06-03T14:34:00Z", "bars_used": 5, "features": 1, "computed": 1, "no_data": 0}], "P7 coverage")
    H.eq(ad1.calls, [("NQZ30", "2030-06-03T14:30:00Z", "9999-12-31T23:59:59Z", "9999-12-31T23:59:59Z")], "P7 call args")
    r_leak = review_history(H.ledger([], [op1]), ohlcv=H.LeakyAdapter(bars_nq, roots=("NQ",)))
    H.eq(H.canonical(r_leak["market_data"]), H.canonical(md), "P7 leaky adapter (pre-entry bars) must equal truncated result")
    op2 = H.make_open_position("ESZ30", "SHORT", "2030-06-03T14:30:00Z", 5000.0, stop_price=5005.0, fills=[])
    bars_es = [
        H.bar("2030-06-03T14:30:00Z", 5000, 5001, 4998, 4999.5),
        H.bar("2030-06-03T14:31:00Z", 4999.5, 5000, 4997, 4998),
    ]
    r2, ad2 = run_probe([], [op2], bars_es)
    md2 = r2["market_data"]
    check_md_shape(md2, "P7-ES")
    check_invariants(md2, "P7-ES")
    f2 = md2["features"][0]
    H.eq(f2["feature_id"], "OPEN-001", "P7-ES feature_id")
    H.eq(f2["side"], "SHORT", "P7-ES side")
    H.eq(f2["root"], "ES", "P7-ES root")
    H.eq(f2["multiplier"], 50.0, "P7-ES multiplier")
    H.eq(f2["as_of"], "2030-06-03T14:31:00Z", "P7-ES as_of")
    H.eq(f2["window"], {"first_bar": "2030-06-03T14:30:00Z", "last_bar": "2030-06-03T14:31:00Z", "bars": 2, "minutes_span": 2, "missing_minutes": 0}, "P7-ES window")
    H.eq(f2["excursion"]["inclusive"], {"bars": 2, "min_low": 4997.0, "max_high": 5001.0, "mfe_points": 3.0, "mae_points": 1.0, "mfe_usd": 150.0, "mae_usd": 50.0}, "P7-ES inclusive")
    H.eq(f2["excursion"]["interior"], {"bars": 1, "min_low": 4997.0, "max_high": 5000.0, "mfe_points": 3.0, "mae_points": 0.0, "mfe_usd": 150.0, "mae_usd": 0.0}, "P7-ES interior")
    H.eq(f2["fill_bar_checks"], [], "P7-ES no fills -> empty fill_bar_checks")
    H.eq(md2["summary"], {"features_total": 1, "computed": 1, "no_data": 0, "trades": 0, "open_positions": 1, "fill_checks_total": 0, "fill_checks_bar_found": 0, "fill_checks_in_range": 0}, "P7-ES summary")
    H.eq(ad2.calls, [("ESZ30", "2030-06-03T14:30:00Z", "9999-12-31T23:59:59Z", "9999-12-31T23:59:59Z")], "P7-ES call args")
    op1b = copy.deepcopy(op1)
    r3, _ = run_probe([], [op1, op1b], bars_nq)
    H.eq([f["feature_id"] for f in r3["market_data"]["features"]], ["OPEN-001", "OPEN-002"], "P7 open position feature ids/order")
    H.eq([f["position_id"] for f in r3["market_data"]["features"]], ["OPEN-001", "OPEN-002"], "P7 open position position_ids")
    H.check(all(f["trade_id"] is None for f in r3["market_data"]["features"]), "P7 open positions trade_id null")


def p7b_trade_seconds():
    fills = [
        H.make_fill("T-SEC-E", "OPEN", "2030-06-04T14:30:45Z", 100.0),
        H.make_fill("T-SEC-X", "CLOSE", "2030-06-04T14:33:20Z", 102.0),
    ]
    t = H.make_trade("T-SEC", "NQZ30", "LONG", "2030-06-04T14:30:45Z", "2030-06-04T14:33:20Z", 100.0, 102.0, stop_price=99.0, fills=fills)
    bars = [
        H.bar("2030-06-04T14:29:00Z", 99, 99.5, 98.5, 99),
        H.bar("2030-06-04T14:30:00Z", 99, 100.5, 99.0, 100.0),
        H.bar("2030-06-04T14:31:00Z", 100.0, 101.0, 99.5, 100.5),
        H.bar("2030-06-04T14:32:00Z", 100.5, 102.0, 100.0, 101.5),
        H.bar("2030-06-04T14:33:00Z", 101.5, 103.0, 101.0, 102.0),
        H.bar("2030-06-04T14:34:00Z", 102.0, 150.0, 50.0, 102.5),
    ]
    r, ad = run_probe([t], [], bars)
    md = r["market_data"]
    check_md_shape(md, "P7b")
    check_invariants(md, "P7b")
    f = md["features"][0]
    H.eq(f["as_of"], "2030-06-04T14:33:20Z", "P7b as_of = exit_time exact")
    H.eq(f["window"], {"first_bar": "2030-06-04T14:30:00Z", "last_bar": "2030-06-04T14:33:00Z", "bars": 4, "minutes_span": 4, "missing_minutes": 0}, "P7b window")
    H.eq(f["excursion"]["inclusive"], {"bars": 4, "min_low": 99.0, "max_high": 103.0, "mfe_points": 3.0, "mae_points": 1.0, "mfe_usd": 60.0, "mae_usd": 20.0}, "P7b inclusive")
    H.eq(f["excursion"]["interior"], {"bars": 2, "min_low": 99.5, "max_high": 102.0, "mfe_points": 2.0, "mae_points": 0.5, "mfe_usd": 40.0, "mae_usd": 10.0}, "P7b interior (floor_min boundaries, excludes entry & exit bar)")
    H.eq(f["fill_bar_checks"][0]["bar_timestamp"], "2030-06-04T14:30:00Z", "P7b open bar_timestamp floor_min")
    H.eq(f["fill_bar_checks"][0]["bar_range_position"], 0.6667, "P7b open position")
    H.eq(f["fill_bar_checks"][1]["bar_timestamp"], "2030-06-04T14:33:00Z", "P7b close bar_timestamp floor_min")
    H.eq(f["fill_bar_checks"][1]["bar_range_position"], 0.5, "P7b close position")
    H.eq(ad.calls[0], ("NQZ30", "2030-06-04T14:30:00Z", "2030-06-04T14:33:20Z", "2030-06-04T14:33:20Z"), "P7b call args")
    r_leak = review_history(H.ledger([t], []), ohlcv=H.LeakyAdapter(bars, roots=("NQ",)))
    H.eq(H.canonical(r_leak["market_data"]), H.canonical(md), "P7b leaky adapter differs (future 14:34 bar must be truncated by visible_bars)")


def p9_no_back_inference():
    bars = [
        H.bar("2030-05-08T14:30:00Z", 99, 100.5, 99.0, 100.0),
        H.bar("2030-05-08T14:31:00Z", 100, 101.0, 99.5, 100.5),
        H.bar("2030-05-08T14:32:00Z", 100.5, 102.0, 100.0, 101.5),
        H.bar("2030-05-08T14:33:00Z", 101.5, 103.0, 101.0, 102.0),
        H.bar("2030-05-08T14:34:00Z", 102.0, 104.5, 101.9, 103.0),
    ]
    fills = [H.make_fill("T-PNL-E", "OPEN", "2030-05-08T14:30:00Z", 100.0), H.make_fill("T-PNL-X", "CLOSE", "2030-05-08T14:34:00Z", 103.0)]
    t_pos = H.make_trade("T-PNL", "NQZ30", "LONG", "2030-05-08T14:30:00Z", "2030-05-08T14:34:00Z", 100.0, 103.0, stop_price=99.0, fills=fills, pnl_usd=60.0, r_multiple=3.0)
    t_neg = copy.deepcopy(t_pos)
    t_neg["pnl_usd"] = -999.0
    t_neg["r_multiple"] = -50.0
    r_pos, _ = run_probe([t_pos], [], bars)
    r_neg, _ = run_probe([t_neg], [], bars)
    for key in ["market_data", "did_right", "did_wrong", "to_confirm", "rule_comparison"]:
        H.eq(H.canonical(r_neg[key]), H.canonical(r_pos[key]), "P9 pnl flip changed " + key)
    fills_ns = [H.make_fill("T-NOSTOP-E", "OPEN", "2030-05-09T14:30:00Z", 100.0), H.make_fill("T-NOSTOP-X", "CLOSE", "2030-05-09T14:32:00Z", 103.0)]
    t_nostop = H.make_trade("T-NOSTOP", "NQZ30", "LONG", "2030-05-09T14:30:00Z", "2030-05-09T14:32:00Z", 100.0, 103.0, stop_price=None, fills=fills_ns, pnl_usd=60.0, r_multiple=None)
    t_stop = copy.deepcopy(t_nostop)
    t_stop["stop_price"] = 99.0
    t_stop["r_multiple"] = 3.0
    extreme = [
        H.bar("2030-05-09T14:30:00Z", 100, 150.0, 90.0, 140.0),
        H.bar("2030-05-09T14:31:00Z", 140, 200.0, 80.0, 150.0),
        H.bar("2030-05-09T14:32:00Z", 150, 300.0, 50.0, 160.0),
    ]
    l0_ns = review_history(H.ledger([t_nostop], []))
    l2_ns, _ = run_probe([t_nostop], [], extreme)
    H.eq(H.canonical(l2_ns["did_wrong"]), H.canonical(l0_ns["did_wrong"]), "P9 missing stop: did_wrong differs from L0 under extreme market")
    H.check(any((item.get("trade_id") or "") == "T-NOSTOP" for item in l2_ns["did_wrong"]), "P9 did_wrong must still list missing-stop trade T-NOSTOP")
    H.check(all(rc["status"] == "unknown" for rc in l2_ns["rule_comparison"]), "P9 rule_comparison statuses must all be unknown")
    H.eq((l2_ns["summary"]["pass"], l2_ns["summary"]["fail"]), (0, 0), "P9 pass/fail counts")
    f_ns = l2_ns["market_data"]["features"][0]
    H.eq(f_ns["excursion"]["inclusive"]["max_high"], 300.0, "P9 extreme market read (max_high)")
    H.eq(f_ns["excursion"]["inclusive"]["mfe_points"], 200.0, "P9 extreme market mfe")
    l2_stop, _ = run_probe([t_stop], [], extreme)
    H.check(all(rc["status"] == "unknown" for rc in l2_stop["rule_comparison"]), "P9 rule_comparison (with stop) all unknown")
    H.check(not any((item.get("trade_id") or "") == "T-NOSTOP" for item in l2_stop["did_wrong"]), "P9 did_wrong should not flag stop-present trade")


def main():
    H.step("frozen texts", check_frozen_texts)
    H.step("P1 long", p1_long)
    H.step("P2 short gap", p2_short_gap)
    H.step("P2b gap fill", p2b_gap_fill)
    H.step("P3 flat ES", p3_flat_es)
    H.step("P4 MNQ out-of-range", p4_mnq_out_of_range)
    H.step("P5 rounding", p5_rounding)
    H.step("P6 no_data", p6_no_data)
    H.step("P6b open no bars", p6b_open_no_bars)
    H.step("P7 open positions", p7_open_positions)
    H.step("P7b trade seconds", p7b_trade_seconds)
    H.step("P9 no back-inference", p9_no_back_inference)


try:
    main()
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    H.err("AC5 exception: %r" % (exc,))
H.finish("AC5")
PY
python3 - <<'PY' || RC=1
import copy
import json
import os
import re
import sys

sys.path.insert(0, os.environ["REQ10_TMPD"])
import req10_harness as H
from premise_distill.review import render_history_markdown, review_history
from premise_distill.review.ohlcv import CsvOHLCVAdapter

TMP = H.tmpdir("c6")
SEED = "evals/seed/synthetic_ledger.csv"
L0_TEMPLATE = "templates/history-review.md"
L2_TEMPLATE = "templates/history-review-l2.md"
L0_SAMPLE = "examples/reports/history-review-sample.md"
L2_SAMPLE = "examples/reports/history-review-l2-sample.md"
FIX = {
    "NQ": "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv",
    "ES": "tests/fixtures/synthetic/ohlcv_es_synthetic.csv",
    "MNQ": "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv",
}
L0_TEMPLATE_SHA = "a32476c8c9198ea05e0f31d75e97f07a9de501ae24c2bf1365c075e64351c065"
L0_SAMPLE_SHA = "8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605"
L0_H2 = [
    "## 期间概览",
    "## 时间线",
    "## 规则对照",
    "## 做对 / 做错 / 待确认",
    "## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）",
    "## 无法验证项",
    "## 下次检查表",
    "## OHLCV（v0.2 接口）",
    "## 免责声明",
]
L2_H2 = [
    "## 期间概览",
    "## 行情覆盖与数据质量",
    "## 行情特征（engineering_implementation）",
    "## 时间线",
    "## 规则对照",
    "## 做对 / 做错 / 待确认",
    "## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）",
    "## 无法验证项",
    "## 下次检查表",
    "## OHLCV（v0.2 接口）",
    "## 免责声明",
]
L2_H3 = [
    "### 区间极值 inclusive（含入场 bar 与出场 bar；MFE/MAE 近似上界）",
    "### 区间极值 interior（不含入场 bar 与出场 bar；MFE/MAE 严格下界）",
    "### 成交价与 1 分钟 bar 区间核对",
    "### 行情特征边界与不可核项",
    "### 做对（记录层事实）",
    "### 做错（记录层缺陷）",
    "### 待确认（L0 口径无法验证）",
]
L0_PLACEHOLDERS = [
    "title", "info_level", "market_data_notice", "period_line", "info_level_notice", "disclaimer",
    "summary_line", "period_summary", "timeline_table", "rule_comparison_table", "did_right_list",
    "did_wrong_list", "to_confirm_list", "review_questions", "unverifiable_list", "next_checklist",
    "ohlcv_section",
]
L2_PLACEHOLDERS = [
    "market_data_source_line", "market_data_as_of_rule", "market_data_coverage_table",
    "market_data_features_table", "market_data_inclusive_table", "market_data_interior_table",
    "market_data_fill_checks_table", "market_data_limitations",
]
L2_LINE = "info_level=L2 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17 market_features=6 market_computed=6 market_no_data=0"
L0_LINE = "info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17"
OHLCV_ARGS = ["--ohlcv", "NQ=" + FIX["NQ"], "--ohlcv", "ES=" + FIX["ES"], "--ohlcv", "MNQ=" + FIX["MNQ"]]
STATE = {}


def c6_templates():
    l0t = H.read(L0_TEMPLATE)
    H.eq(H.sha256_text(l0t), L0_TEMPLATE_SHA, "L0 template sha256")
    H.eq(l0t.count("\n"), 58, "L0 template lines")
    l0s = H.read_bytes(L0_SAMPLE)
    H.eq(H.sha256_bytes(l0s), L0_SAMPLE_SHA, "L0 sample sha256")
    H.eq(l0s.count(b"\n"), 158, "L0 sample lines")
    l2t = H.read(L2_TEMPLATE)
    found = re.findall(r"\{\{([A-Za-z0-9_]+)\}\}", l2t)
    names = set(found)
    all_names = set(L0_PLACEHOLDERS) | set(L2_PLACEHOLDERS)
    H.eq(len(L0_PLACEHOLDERS), 17, "L0 placeholder count")
    H.eq(len(L2_PLACEHOLDERS), 8, "L2 placeholder count")
    H.eq(len(all_names), 25, "25 placeholder names")
    H.eq(names, all_names, "L2 template placeholder set")
    H.eq(l2t.count("{{"), len(found), "L2 template stray '{{'")
    H.eq(l2t.count("}}"), len(found), "L2 template stray '}}'")
    for name in sorted(all_names):
        H.check(found.count(name) >= 1, "placeholder missing in template: " + name)
    lines = l2t.splitlines()
    H.eq([l for l in lines if l.startswith("## ")], L2_H2, "L2 template H2 list/order")
    H.eq([l for l in lines if l.startswith("### ")], L2_H3, "L2 template H3 list/order")
    H.check(l2t.endswith("\n"), "L2 template ends with newline")


def c6_render():
    r0 = review_history(SEED)
    r2 = review_history(SEED, ohlcv=CsvOHLCVAdapter(FIX))
    STATE["r0"], STATE["r2"] = r0, r2
    md_auto = render_history_markdown(r2)
    md_explicit = render_history_markdown(r2, template_path=L2_TEMPLATE)
    H.eq(md_auto, md_explicit, "auto L2 template != explicit L2 template")
    head = "\n".join(md_auto.splitlines()[:20])
    for kw in ["信息级别", "L2", "已读取", "不构成投资建议", "engineering_implementation"]:
        H.check(kw in head, "first 20 lines missing " + kw)
    for kw in (
        ["SYN-000%d" % i for i in range(1, 7)]
        + ["REVIEW-%d" % i for i in range(1, 6)]
        + ["Q1", "Q8", "§10.1", "§10.2", "visible_bars", "v0.2", "inclusive", "interior", "mfe_points", "mae_points", "mfe_usd", "mae_usd", "in_range", "bar_found", "bar_range_position", "missing_minutes", "—", "防未来函数"]
    ):
        H.check(kw in md_auto, "L2 render missing keyword " + kw)
    H.check(md_auto.endswith("\n"), "L2 render ends with newline")
    md_l0tpl = render_history_markdown(r2, template_path=L0_TEMPLATE)
    for h2 in L0_H2:
        H.check(h2 in md_l0tpl, "L2 report rendered with L0 template missing heading " + h2)
    tiny = TMP / "tiny.md"
    tiny.write_text("X {{info_level}} Y\n", encoding="utf-8")
    H.eq(render_history_markdown(r2, template_path=str(tiny)), "X L2 Y\n", "tiny template L2")
    H.eq(render_history_markdown(r0, template_path=str(tiny)), "X L0 Y\n", "tiny template L0")
    H.eq(render_history_markdown(r0), H.read(L0_SAMPLE), "L0 auto render != L0 sample")
    STATE["md_auto"] = md_auto


def c6_template_errors():
    r0, r2 = STATE["r0"], STATE["r2"]
    bad_unknown = TMP / "bad_unknown.md"
    bad_unknown.write_text("X {{nope_xyz}} Y\n", encoding="utf-8")
    H.eq(H.code_of(lambda: render_history_markdown(r2, template_path=str(bad_unknown))), "template_error", "unknown placeholder L2 report")
    H.eq(H.code_of(lambda: render_history_markdown(r0, template_path=str(bad_unknown))), "template_error", "unknown placeholder L0 report")
    H.eq(H.code_of(lambda: render_history_markdown(r2, template_path=str(TMP / "no_such_tpl.md"))), "template_error", "missing template")
    H.eq(H.code_of(lambda: render_history_markdown(r0, template_path=L2_TEMPLATE)), "template_error", "L0 report with L2 template")

    def mutate(fn):
        m = copy.deepcopy(r2)
        fn(m)
        return H.code_of(lambda: render_history_markdown(m, template_path=L2_TEMPLATE))

    cases = [
        ("missing market_data", lambda m: m.pop("market_data")),
        ("market_data non-dict", lambda m: m.__setitem__("market_data", [])),
        ("features non-list", lambda m: m["market_data"].__setitem__("features", {})),
        ("feature missing window", lambda m: m["market_data"]["features"][0].pop("window")),
        ("inclusive missing mfe_points", lambda m: m["market_data"]["features"][0]["excursion"]["inclusive"].pop("mfe_points")),
        ("fill check missing in_range", lambda m: m["market_data"]["features"][0]["fill_bar_checks"][0].pop("in_range")),
        ("window missing bars", lambda m: m["market_data"]["features"][0]["window"].pop("bars")),
        ("summary missing computed", lambda m: m["market_data"]["summary"].pop("computed")),
        ("mfe_points str", lambda m: m["market_data"]["features"][0]["excursion"]["inclusive"].__setitem__("mfe_points", "x")),
        ("summary computed str", lambda m: m["market_data"]["summary"].__setitem__("computed", "6")),
        ("multiplier str", lambda m: m["market_data"]["features"][0].__setitem__("multiplier", "20.0")),
        ("market_data missing limitations", lambda m: m["market_data"].pop("limitations")),
        ("coverage item missing bars_used", lambda m: m["market_data"]["coverage"][0].pop("bars_used")),
        ("coverage item non-dict", lambda m: m["market_data"].__setitem__("coverage", ["x"])),
    ]
    for label, fn in cases:
        H.eq(mutate(fn), "template_error", "mutation " + label)


def c6_sample():
    r2 = STATE["r2"]
    md_auto = STATE["md_auto"]
    raw = H.read_bytes(L2_SAMPLE)
    H.eq(raw, md_auto.encode("utf-8"), "L2 sample != render output")
    text = raw.decode("utf-8")
    n = text.count("\n")
    H.check(80 <= n <= 600, "L2 sample lines out of range: %d" % n)
    H.check(text.endswith("\n"), "L2 sample must end with newline")
    for kw in (
        ["信息级别", "L2", "已读取", "不构成投资建议", "engineering_implementation", "inclusive", "interior", "mfe_points", "mae_points", "in_range", "bar_found", "missing_minutes", "visible_bars", "防未来函数", "—", "Q1", "Q8", "§10.1", "§10.2"]
        + ["SYN-000%d" % i for i in range(1, 7)]
        + ["REVIEW-%d" % i for i in range(1, 6)]
    ):
        H.check(kw in text, "L2 sample missing keyword " + kw)
    md = r2["market_data"]
    H.eq(md["summary"], {"features_total": 6, "computed": 6, "no_data": 0, "trades": 6, "open_positions": 0, "fill_checks_total": 12, "fill_checks_bar_found": 12, "fill_checks_in_range": 12}, "L2 seed summary anchor")
    H.eq([c["root"] for c in md["coverage"]], ["ES", "MNQ", "NQ"], "L2 seed coverage roots")
    for c in md["coverage"]:
        H.check(c["bars_used"] >= 1, "coverage bars_used >= 1")
        H.eq(c["computed"], c["features"], "coverage computed == features")
        H.eq(c["no_data"], 0, "coverage no_data == 0")
    fs = md["features"]
    H.eq(len(fs), 6, "seed features len")
    H.eq([f["feature_id"] for f in fs], [t["trade_id"] for t in r2["trades"]], "seed features order == trades order")
    exit_of = {t["trade_id"]: t["exit_time"] for t in r2["trades"]}
    for f in fs:
        H.eq(f["status"], "computed", "seed feature status " + f["feature_id"])
        H.eq(f["as_of"], exit_of[f["feature_id"]], "seed as_of == exit_time " + f["feature_id"])
        H.eq(f["label"], "engineering_implementation", "seed label")
        H.check(f["window"]["missing_minutes"] <= 1, "seed missing_minutes <= 1 " + f["feature_id"])
        for chk in f["fill_bar_checks"]:
            H.check(chk["bar_found"] is True and chk["in_range"] is True, "seed fill must be found and in_range " + f["feature_id"])
    H.check(any(f["window"]["missing_minutes"] >= 1 for f in fs), "seed must contain >= 1 feature with missing_minutes >= 1")
    for blob, label in [(text, "L2 sample"), (H.canonical(r2), "L2 seed json")]:
        H.check("2026-" not in blob, label + " contains 2026-")
        H.check(not H.has_local_path(blob), label + " contains local path marker")
        H.check(not H.has_corpus_token(blob), label + " contains corpus token")
    STATE["raw_sample"] = raw


def c6_cli():
    md_auto = STATE["md_auto"]
    raw_sample = STATE["raw_sample"]
    out_md = TMP / "cli_l2_out.md"
    r = H.cli("--ledger", SEED, *OHLCV_ARGS, "--out-md", str(out_md))
    H.eq(r.returncode, 0, "L2 sample CLI rc (%s)" % r.stderr[-200:])
    H.eq(r.stdout.strip(), L2_LINE, "L2 CLI stdout summary line")
    H.eq(r.stderr.strip(), "", "L2 CLI stderr must be empty")
    H.eq(out_md.read_bytes(), raw_sample, "L2 CLI --out-md != sample")
    out_l0 = TMP / "cli_l0_out.md"
    r = H.cli("--ledger", SEED, "--out-md", str(out_l0))
    H.eq(r.returncode, 0, "L0 CLI rc")
    H.eq(r.stdout.strip(), L0_LINE, "L0 CLI stdout summary line")
    H.eq(out_l0.read_bytes(), H.read_bytes(L0_SAMPLE), "L0 CLI --out-md != L0 sample")
    r = H.cli("--ledger", SEED, *OHLCV_ARGS)
    H.eq(r.returncode, 0, "L2 CLI stdout md rc")
    H.eq(r.stdout, md_auto, "L2 CLI stdout without --out-md != rendered L2 md")
    out_feb = TMP / "cli_l2_feb.md"
    r = H.cli("--ledger", SEED, "--start", "2030-02-01T00:00:00Z", "--end", "2030-02-28T23:59:59Z", *OHLCV_ARGS, "--out-md", str(out_feb))
    H.eq(r.returncode, 0, "L2 Feb CLI rc (%s)" % r.stderr[-200:])
    H.check("trades=4 " in r.stdout, "L2 Feb stdout missing trades=4: %r" % r.stdout[:200])
    H.check("market_features=4 " in r.stdout, "L2 Feb stdout missing market_features=4: %r" % r.stdout[:200])
    H.check("market_no_data=0" in r.stdout, "L2 Feb stdout missing market_no_data=0")
    out_tpl = TMP / "cli_l2_l0tpl.md"
    r = H.cli("--ledger", SEED, *OHLCV_ARGS, "--template", L0_TEMPLATE, "--out-md", str(out_tpl))
    H.eq(r.returncode, 0, "L2 CLI with --template L0 rc (%s)" % r.stderr[-200:])
    H.check(r.stdout.startswith("info_level=L2 "), "L2 CLI with --template L0 stdout: %r" % r.stdout[:80])
    bad_specs = [
        ["--ohlcv", "NQ"],
        ["--ohlcv", "NQ="],
        ["--ohlcv", "=x.csv"],
        ["--ohlcv", "XYZ=x.csv"],
        ["--ohlcv", "NQ=" + FIX["NQ"], "--ohlcv", "NQ=" + FIX["NQ"]],
        ["--ohlcv", "nq=" + FIX["NQ"]],
        ["--ohlcv", "NQ=no_such_file_xyz.csv"],
    ]
    for spec in bad_specs:
        r = H.cli("--ledger", SEED, *spec)
        H.eq(r.returncode, 2, "bad --ohlcv rc for %r (%s)" % (spec, r.stderr[-200:]))
        H.check("ERROR: bad_ohlcv:" in r.stderr, "bad --ohlcv stderr for %r: %r" % (spec, r.stderr[-200:]))
    bad_csv = TMP / "cli_bad.csv"
    bad_csv.write_text("ts_event,open,high,low,close,volume\n2030-03-01T14:30:00Z,1,0.5,2,1.2,10\n", encoding="utf-8")
    r = H.cli("--ledger", SEED, "--ohlcv", "NQ=" + str(bad_csv))
    H.eq(r.returncode, 2, "bad CSV CLI rc")
    H.check("ERROR: bad_ohlcv:" in r.stderr, "bad CSV CLI stderr: %r" % r.stderr[-200:])


def c6_determinism():
    r2 = STATE["r2"]
    raw_sample = STATE["raw_sample"]
    a1 = review_history(SEED, ohlcv=CsvOHLCVAdapter(FIX))
    a2 = review_history(SEED, ohlcv=CsvOHLCVAdapter(FIX))
    H.eq(H.canonical(a1), H.canonical(a2), "two in-process L2 runs differ")
    H.eq(H.canonical(a1), H.canonical(r2), "fresh adapter L2 run != earlier run")
    H.eq(render_history_markdown(a1), render_history_markdown(a2), "two renders differ")
    j1, m1, j2, m2 = TMP / "det1.json", TMP / "det1.md", TMP / "det2.json", TMP / "det2.md"
    for j, m in [(j1, m1), (j2, m2)]:
        r = H.cli("--ledger", SEED, *OHLCV_ARGS, "--out-json", str(j), "--out-md", str(m))
        H.eq(r.returncode, 0, "determinism CLI rc")
    H.eq(j1.read_bytes(), j2.read_bytes(), "two CLI --out-json runs differ")
    H.eq(m1.read_bytes(), m2.read_bytes(), "two CLI --out-md runs differ")
    H.eq(m1.read_bytes(), raw_sample, "CLI --out-md != sample")
    H.eq(j1.read_text(encoding="utf-8"), json.dumps(a1, ensure_ascii=False, indent=2) + "\n", "CLI --out-json != json.dumps(report, indent=2)")


def main():
    H.step("templates", c6_templates)
    H.step("render", c6_render)
    H.step("template errors", c6_template_errors)
    H.step("sample", c6_sample)
    H.step("cli", c6_cli)
    H.step("determinism", c6_determinism)


try:
    main()
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    H.err("AC6 exception: %r" % (exc,))
H.finish("AC6")
PY

python3 - <<'PY' || RC=1
import json
import os
import re
import sys

sys.path.insert(0, os.environ["REQ10_TMPD"])
import req10_harness as H

TMP = H.tmpdir("c7")
DROP = ("XINSHEN_CORPUS_DIR",)


def pytest_counts(out):
    res = {"passed": 0, "failed": 0, "skipped": 0, "errors": 0}
    for key, pat in [
        ("passed", r"(\d+) passed"),
        ("failed", r"(\d+) failed"),
        ("skipped", r"(\d+) skipped"),
        ("errors", r"(\d+) errors?"),
    ]:
        m = re.search(pat, out)
        if m:
            res[key] = int(m.group(1))
    return res


def run_pytest(args, env):
    return H.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *args], env=env, timeout=900)


def c7_tests():
    env = H.env_for(drop=DROP)
    r = run_pytest([], env)
    H.eq(r.returncode, 0, "full pytest rc=%s tail=%r" % (r.returncode, r.stdout[-500:]))
    full = pytest_counts(r.stdout[-2000:])
    H.eq(full["failed"], 0, "full pytest failed count")
    H.eq(full["skipped"], 0, "full pytest skipped count")
    H.eq(full["errors"], 0, "full pytest errors count")
    H.check(full["passed"] >= 744, "full pytest passed=%d < 744" % full["passed"])
    r_h = run_pytest(["tests/test_history_review.py"], env)
    H.eq(r_h.returncode, 0, "history test rc=%s tail=%r" % (r_h.returncode, r_h.stdout[-400:]))
    hist = pytest_counts(r_h.stdout[-2000:])
    H.eq(hist["passed"], 50, "tests/test_history_review.py passed")
    H.eq(hist["skipped"], 0, "tests/test_history_review.py skipped")
    H.eq(hist["failed"], 0, "tests/test_history_review.py failed")
    H.eq(len(re.findall(r"(?m)^def test_", H.read("tests/test_history_review.py"))), 31, "tests/test_history_review.py top-level def test_ count (same as main)")
    r_l = run_pytest(["tests/test_history_review_l2.py"], env)
    H.eq(r_l.returncode, 0, "L2 test rc=%s tail=%r" % (r_l.returncode, r_l.stdout[-400:]))
    l2 = pytest_counts(r_l.stdout[-2000:])
    H.check(l2["passed"] >= 25, "tests/test_history_review_l2.py passed=%d < 25" % l2["passed"])
    H.eq(l2["skipped"], 0, "tests/test_history_review_l2.py skipped")
    H.eq(l2["failed"], 0, "tests/test_history_review_l2.py failed")
    H.eq(full["passed"], 669 + hist["passed"] + l2["passed"], "full passed != 669 + history + l2")
    src = H.read("tests/test_history_review_l2.py")
    for kw in [
        "CsvOHLCVAdapter", "review_history", "render_history_markdown", "HistoryReviewError", "bad_ohlcv",
        "visible_bars", "as_of", "no_data", "root_unknown", "root_not_configured", "no_bars", "inclusive",
        "interior", "mfe_points", "mae_points", "mfe_usd", "mae_usd", "bar_range_position", "in_range",
        "bar_found", "missing_minutes", "fill_bar_checks", "engineering_implementation", "market_data",
        "L2", "--ohlcv", "ohlcv_nq_synthetic.csv", "ohlcv_es_synthetic.csv", "ohlcv_mnq_synthetic.csv",
        "history-review-l2-sample.md", "evals/seed/synthetic_ledger.csv",
    ]:
        H.check(kw in src, "tests/test_history_review_l2.py missing literal " + kw)
    H.check(re.search(r"确定性|determinis", src) is not None, "L2 test missing 确定性/determinis")
    H.check(re.search(r"防未来函数|未来函数|lookahead|截断", src) is not None, "L2 test missing 防未来函数/lookahead/截断")
    H.eq(H.banned_hits(src), [], "L2 test contains banned literal words")
    env_h = H.env_for(extra={"XINSHEN_CORPUS_DIR": "/nonexistent/corpus-placeholder"}, drop=DROP)
    env_h["XINSHEN_CORPUS_DIR"] = "/nonexistent/corpus-placeholder"
    r_hh = run_pytest(["tests/test_history_review_l2.py", "tests/test_history_review.py"], env_h)
    H.eq(r_hh.returncode, 0, "hostile env pytest rc=%s tail=%r" % (r_hh.returncode, r_hh.stdout[-400:]))
    hh = pytest_counts(r_hh.stdout[-2000:])
    H.check(hh["passed"] >= 75, "hostile env passed=%d < 75" % hh["passed"])
    H.eq(hh["skipped"], 0, "hostile env skipped")
    H.eq(hh["failed"], 0, "hostile env failed")
    r_hy = run_pytest(["tests/test_repo_hygiene.py", "tests/test_email_scan.py"], env)
    H.eq(r_hy.returncode, 0, "hygiene+email pytest rc=%s tail=%r" % (r_hy.returncode, r_hy.stdout[-400:]))
    hy = pytest_counts(r_hy.stdout[-2000:])
    H.eq(hy["passed"], 6, "hygiene+email passed")
    H.eq(hy["skipped"], 0, "hygiene+email skipped")
    H.eq(hy["failed"], 0, "hygiene+email failed")
    H.check(len(H.run(["git", "rev-parse", "--verify", "--quiet", "main"]).stdout.strip()) > 0 or H.run(["git", "rev-parse", "--verify", "--quiet", "main"]).returncode == 0, "git main available")


def c7_authorized_diff():
    r = H.run(["git", "diff", "--unified=0", "main", "--", "tests/test_history_review.py"])
    H.eq(r.returncode, 0, "git diff test_history_review.py failed: " + r.stderr[-200:])
    removed, added = [], []
    for line in r.stdout.splitlines():
        if line.startswith("diff ") or line.startswith("index ") or line.startswith("@@") or line.startswith("--- a/") or line.startswith("+++ b/") or line.startswith("\\"):
            continue
        if line.startswith("-"):
            removed.append(line[1:])
        elif line.startswith("+"):
            added.append(line[1:])
    for l in removed:
        ok = ("assert" in l and "l2_not_supported" in l) or ("--ohlcv" in l and "not in help_result.stdout" in l)
        H.check(ok, "unauthorized removed line: %r" % l)
    for l in added:
        ok = ("assert" in l and "bad_ohlcv" in l) or ("--ohlcv" in l and "in help_result.stdout" in l and "not in" not in l)
        H.check(ok, "unauthorized added line: %r" % l)
    H.check(len(removed) <= 6, "removed lines > 6: %d" % len(removed))
    H.check(len(added) <= 6, "added lines > 6: %d" % len(added))
    H.check(sum(1 for l in removed if "l2_not_supported" in l) >= 2, "removed l2_not_supported lines < 2")
    H.check(sum(1 for l in removed if "--ohlcv" in l) >= 1, "removed --ohlcv lines < 1")
    H.check(sum(1 for l in added if "bad_ohlcv" in l) >= 2, "added bad_ohlcv lines < 2")
    H.check(sum(1 for l in added if "--ohlcv" in l) >= 1, "added --ohlcv lines < 1")


def c7_eval():
    env = H.env_for(drop=DROP, extra={"PYTHONDONTWRITEBYTECODE": "1"})
    r = H.run([sys.executable, "evals/run_all.py", "--suite", "all"], env=env, timeout=900)
    H.eq(r.returncode, 0, "eval --suite all rc=%s tail=%r" % (r.returncode, (r.stdout + "\n" + r.stderr)[-800:]))
    lines = [x for x in r.stdout.splitlines() if x.strip()]
    last = lines[-1] if lines else ""
    H.check(re.match(r"^EVAL_ALL PASS suites=11 passed=\d+ failed=0$", last) is not None, "eval last line: %r" % last)
    H.check(not any(x.startswith("ERR ") for x in r.stdout.splitlines()), "eval stdout contains ERR lines")
    out = TMP / "eval_out.json"
    r2 = H.run([sys.executable, "evals/run_all.py", "--suite", "all", "--out", str(out)], env=env, timeout=900)
    H.eq(r2.returncode, 0, "eval --out rc=%s" % r2.returncode)
    H.eq(out.read_bytes(), H.read_bytes("evals/results/v0.1.0.json"), "eval --out bytes != committed artifact")
    r3 = H.run([sys.executable, "evals/run_all.py", "--suite", "all", "--check", "evals/results/v0.1.0.json"], env=env, timeout=900)
    H.eq(r3.returncode, 0, "eval --check rc=%s tail=%r" % (r3.returncode, (r3.stdout + r3.stderr)[-400:]))
    lines3 = [x for x in r3.stdout.splitlines() if x.strip()]
    H.eq(lines3[-1] if lines3 else "", "EVAL_CHECK PASS suites=11 suite=all", "eval --check last line")
    doc = json.loads(H.read("evals/results/v0.1.0.json"))
    H.check(doc.get("ok") is True, "artifact ok != true")
    s = doc["summary"]
    H.eq(s.get("passed"), 429, "artifact summary.passed")
    H.eq(s.get("suites_failed"), 0, "artifact summary.suites_failed")
    H.eq(s.get("suites_total"), 11, "artifact summary.suites_total")
    comp = doc["suites"]["compliance"]["metrics"]
    fs = comp["files_scanned"]
    H.check(fs >= 145, "artifact files_scanned=%r < 145" % fs)
    for key in ["cjk_in_hash_files", "corpus_token_violations", "credential_violations", "direction_violations", "disclaimer_violations", "email_violations", "isolation_violations", "local_path_violations", "new_file_violations", "promise_violations"]:
        H.eq(comp.get(key), 0, "artifact compliance metric " + key)
    rr = doc["suites"]["record_review"]["metrics"]
    H.eq(rr.get("info_level"), "L0", "artifact record_review info_level")
    H.eq(rr.get("markdown_lines"), 158, "artifact record_review markdown_lines")
    H.check(rr.get("market_data_read") is False, "artifact record_review market_data_read must be false")
    H.eq(rr.get("citations_total"), 47, "artifact record_review citations_total")
    det = doc["suites"]["determinism"]["metrics"]
    H.eq(det.get("pairs_checked"), 5, "artifact determinism pairs_checked")
    for name, val in det.get("pairs", {}).items():
        H.check(val is True, "artifact determinism pair %s != true" % name)
    rg = H.run(["git", "show", "main:evals/results/v0.1.0.json"])
    H.eq(rg.returncode, 0, "git show main artifact failed")
    main_doc = json.loads(rg.stdout)
    diffs = []

    def walk(a, b, path):
        if isinstance(a, dict) and isinstance(b, dict):
            for k in sorted(set(a) | set(b)):
                if k not in a:
                    diffs.append((path + "/" + k, "<missing-in-main>", b[k]))
                elif k not in b:
                    diffs.append((path + "/" + k, a[k], "<missing-in-new>"))
                else:
                    walk(a[k], b[k], path + "/" + k)
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                diffs.append((path + " length", len(a), len(b)))
            else:
                for i, (x, y) in enumerate(zip(a, b)):
                    walk(x, y, "%s/%d" % (path, i))
        elif a != b:
            diffs.append((path, a, b))

    walk(main_doc, doc, "")
    H.eq(len(diffs), 1, "artifact diff vs main must be exactly 1 (files_scanned): %r" % (diffs[:10],))
    if len(diffs) == 1:
        H.eq(diffs[0][0], "/suites/compliance/metrics/files_scanned", "artifact diff path")
    rep = H.read("docs/evals/eval-report-v0.1.md")
    nums = re.findall(r"files_scanned(?:=|\x60\s+)(\d+)", rep)
    H.check(len(nums) >= 3, "eval report files_scanned=<n> count < 3: %r" % (nums,))
    H.check("files_scanned=138" not in rep, "eval report still contains files_scanned=138")
    H.check(re.search(r"files_scanned(?:=|\x60\s+)138", rep) is None, "eval report still contains files_scanned 138 (either notation)")
    H.check(all(n == str(fs) for n in nums), "eval report files_scanned numbers %r != artifact %r" % (nums, fs))


def main():
    H.step("pytest", c7_tests)
    H.step("authorized diff", c7_authorized_diff)
    H.step("eval + artifact", c7_eval)


try:
    main()
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    H.err("AC7 exception: %r" % (exc,))
H.finish("AC7")
PY

python3 - <<'PY' || RC=1
import importlib.util
import json
import math
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.environ["REQ10_TMPD"])
import req10_harness as H
from premise_distill.review import review_history
from premise_distill.review.ohlcv import CsvOHLCVAdapter

SEED = "evals/seed/synthetic_ledger.csv"
FIX = {
    "NQ": "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv",
    "ES": "tests/fixtures/synthetic/ohlcv_es_synthetic.csv",
    "MNQ": "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv",
}
OLD_USAGE_H2 = [
    "## 用法",
    "## 输入",
    "## 报告结构",
    "## L0 边界与无法验证项",
    "## OHLCV 适配接口（v0.2）",
    "## 限制",
    "## 复现命令",
]
NEW_USAGE_H2 = [
    "## L2 用法（本地 OHLCV 行情）",
    "## L2 输入：OHLCV CSV 与 CsvOHLCVAdapter",
    "## L2 行情特征口径（engineering_implementation）",
    "## L2 边界、限制与不可核项",
]
OLD_USAGE_KW = ["不构成投资建议", "未读取行情", "L0", "review_history", "render_history_markdown", "parse_ledger", "§10.1", "§10.2", "REVIEW-2", "REVIEW-4", "OHLCV", "防未来函数", "XINSHEN_CORPUS_DIR", "无法验证", "visible_bars", "HistoryReviewError", "l2_not_supported", "timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm", "review_questions", "next_checklist", "unverifiable", "period"]
NEW_USAGE_KW = ["L2", "CsvOHLCVAdapter", "--ohlcv", "ROOT=PATH", "ts_event", "+00:00", "UTC", "market_data", "engineering_implementation", "inclusive", "interior", "MFE", "MAE", "multiplier", "MNQ", "MES", "bad_ohlcv", "no_data", "missing_minutes", "fill_bar_checks", "as_of", "no_lookahead", "bar_found", "in_range", "history-review-l2-sample.md", "ohlcv_nq_synthetic.csv", "ohlcv_es_synthetic.csv", "ohlcv_mnq_synthetic.csv", "evals/seed/synthetic_ledger.csv", "不再抛出"]
FIXTURES = [
    ("NQ", "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv", "ts_event,open,high,low,close,volume", r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\+00:00$"),
    ("ES", "tests/fixtures/synthetic/ohlcv_es_synthetic.csv", "ts_event,open,high,low,close,volume", r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"),
    ("MNQ", "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv", "timestamp,open,high,low,close,volume", r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00$"),
]


def c8_scan():
    spec = importlib.util.spec_from_file_location("req10_eval_run_all", str(H.REPO / "evals" / "run_all.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    viol, files_scanned = mod.scan_compliance(str(H.REPO))
    total = 0
    for name, items in viol.items():
        if items:
            H.err("compliance violation[%s]=%r" % (name, items[:8]))
            total += len(items)
    H.eq(total, 0, "compliance violations total")
    H.check(files_scanned >= 145, "scan_compliance files_scanned=%d < 145" % files_scanned)
    doc = json.loads(H.read("evals/results/v0.1.0.json"))
    H.eq(doc["suites"]["compliance"]["metrics"]["files_scanned"], files_scanned, "scan_compliance files_scanned != artifact")
    # requested reference words for this AC
    for rel in ["docs/usage/history-review.md", "CHANGELOG.md", "tests/test_history_review_l2.py"]:
        txt = H.read(rel)
        H.check(not H.has_local_path(txt), rel + " contains local path marker")
        H.eq(H.email_hits(txt), [], rel + " contains email-shaped token")


def c8_usage():
    u = H.read("docs/usage/history-review.md")
    H.check(len(u.splitlines()) >= 250, "usage doc lines=%d < 250" % len(u.splitlines()))
    h2 = [l for l in u.splitlines() if l.startswith("## ")]
    pos = -1
    for old in OLD_USAGE_H2:
        nxt = None
        for i in range(pos + 1, len(h2)):
            if h2[i] == old:
                nxt = i
                break
        if nxt is None:
            H.err("usage doc missing old H2 in order: " + old)
        else:
            pos = nxt
    for new in NEW_USAGE_H2:
        H.eq(h2.count(new), 1, "usage doc new H2 count: " + new)
    if all(h in h2 for h in OLD_USAGE_H2):
        H.check(h2.index("## 限制") < h2.index("## 复现命令"), "usage doc 限制 must stay before 复现命令")
    for kw in OLD_USAGE_KW:
        H.check(kw in u, "usage doc missing old keyword " + kw)
    for kw in NEW_USAGE_KW:
        H.check(kw in u, "usage doc missing new keyword " + kw)
    H.check("不再抛出" in u, "usage doc missing 不再抛出")
    H.check("未启用 OHLCV 行情层" not in u, "usage doc contains 未启用 OHLCV 行情层")
    H.eq(H.banned_hits(u), [], "usage doc contains banned literal words")
    H.check(not H.has_local_path(u), "usage doc contains local path marker")
    H.eq(H.email_hits(u), [], "usage doc contains email-shaped token")


def c8_changelog():
    cl = H.read("CHANGELOG.md")
    rg = H.run(["git", "show", "main:CHANGELOG.md"])
    H.eq(rg.returncode, 0, "git show main:CHANGELOG.md failed")
    old = rg.stdout
    rel_title = "## [0.1.0] - 2026-12-29"
    H.check("## [Unreleased]" in cl, "CHANGELOG missing [Unreleased]")
    H.check(rel_title in cl, "CHANGELOG missing 0.1.0 heading")
    H.eq(re.findall(r"(?m)^## \[.*$", cl), ["## [Unreleased]", rel_title], "CHANGELOG H2 list")
    H.check(cl.index("## [Unreleased]") < cl.index(rel_title), "CHANGELOG [Unreleased] must precede [0.1.0]")
    H.check(rel_title in old, "main CHANGELOG missing 0.1.0 heading")
    H.eq(cl[cl.index(rel_title):], old[old.index(rel_title):], "CHANGELOG [0.1.0] section differs from main")
    unrel = cl[cl.index("## [Unreleased]"):cl.index(rel_title)]
    H.check("### Added" in unrel, "CHANGELOG [Unreleased] missing ### Added")
    H.check("（暂无）" in unrel, "CHANGELOG [Unreleased] missing （暂无）")
    for kw in ["history-review", "L2", "CsvOHLCVAdapter", "OHLCV"]:
        H.check(kw in unrel, "CHANGELOG [Unreleased] missing keyword " + kw)
    H.check("ITER-" not in unrel, "CHANGELOG [Unreleased] contains ITER-")
    H.check("## [0.2.0]" not in cl, "CHANGELOG contains ## [0.2.0]")


def c8_fixtures():
    for root, rel, header, ts_re in FIXTURES:
        raw = H.read_bytes(rel)
        try:
            text = raw.decode("ascii")
        except UnicodeDecodeError:
            H.err(rel + " is not pure ASCII")
            continue
        H.check("@" not in text, rel + " contains @")
        H.check(not H.has_local_path(text), rel + " contains local path marker")
        H.check(not H.has_corpus_token(text), rel + " contains corpus token")
        lines = text.splitlines()
        H.check(len(lines) >= 2, rel + " must have header + >= 1 data row")
        H.eq(lines[0], header, rel + " header")
        rows = lines[1:]
        H.check(1 <= len(rows) <= 400, rel + " data rows=%d out of 1..400" % len(rows))
        prev = None
        for i, line in enumerate(rows, 2):
            cells = line.split(",")
            if len(cells) != 6:
                H.err("%s line %d has %d columns" % (rel, i, len(cells)))
                continue
            ts = cells[0]
            if re.match(ts_re, ts) is None:
                H.err("%s line %d bad timestamp %r" % (rel, i, ts))
                continue
            if not ts.startswith("2030-"):
                H.err("%s line %d timestamp not in 2030: %r" % (rel, i, ts))
            if not (ts.endswith(":00Z") or ts.endswith(":00+00:00")):
                H.err("%s line %d seconds not 00: %r" % (rel, i, ts))
            date_part = ts[:10]
            try:
                datetime(int(date_part[0:4]), int(date_part[5:7]), int(date_part[8:10]))
            except ValueError:
                H.err("%s line %d invalid calendar date %r" % (rel, i, ts))
            norm = ts.replace(" ", "T").replace("+00:00", "Z")
            if prev is not None and not (norm > prev):
                H.err("%s line %d timestamp not strictly increasing" % (rel, i))
            prev = norm
            try:
                o, h, l, c, v = [float(x) for x in cells[1:]]
            except ValueError:
                H.err("%s line %d non-numeric OHLCV" % (rel, i))
                continue
            if not all(math.isfinite(x) for x in (o, h, l, c, v)):
                H.err("%s line %d non-finite OHLCV" % (rel, i))
            if not (o > 0 and h > 0 and l > 0 and c > 0):
                H.err("%s line %d OHLC not > 0" % (rel, i))
            if v < 0:
                H.err("%s line %d negative volume" % (rel, i))
            if h < max(o, c, l) or l > min(o, c, h):
                H.err("%s line %d inconsistent OHLC" % (rel, i))


def c8_citations():
    r0 = review_history(SEED)
    r2 = review_history(SEED, ohlcv=CsvOHLCVAdapter(FIX))
    for key in ["rule_comparison", "review_questions", "next_checklist"]:
        H.eq(H.canonical(r2[key]), H.canonical(r0[key]), "L2 citations block differs from L0: " + key)

    def collect_citations(x, out):
        if isinstance(x, dict):
            if isinstance(x.get("citations"), list):
                for c in x["citations"]:
                    out.append(c)
            for v in x.values():
                collect_citations(v, out)
        elif isinstance(x, list):
            for v in x:
                collect_citations(v, out)
        return out

    rubric = json.loads(H.read("knowledge/rules/a-plus-rubric.json"))
    rubric_set = set(H.canonical(c) for c in collect_citations(rubric, []))
    H.check(len(rubric_set) >= 100, "rubric citations set unexpectedly small: %d" % len(rubric_set))
    report_cits = []
    for key in ["rule_comparison", "review_questions", "next_checklist"]:
        for item in r2[key]:
            for c in item.get("citations", []):
                H.eq(sorted(c.keys()), ["file", "locator", "quote", "source_id"], "citation fields for " + key)
                report_cits.append(c)
    H.check(len(report_cits) >= 1, "no citations found in L2 report blocks")
    for c in report_cits:
        H.check(H.canonical(c) in rubric_set, "citation not in rubric: %r" % (c,))
    bad_keys = {"citations", "source_id", "rule_id", "quote"}

    def check_md_keys(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in bad_keys:
                    H.err("market_data contains forbidden key %s at %s" % (k, path))
                check_md_keys(v, path + "/" + k)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                check_md_keys(v, path + "/%d" % i)

    check_md_keys(r2["market_data"], "market_data")
    r = H.run(["git", "diff", "--name-only", "main", "--", "knowledge"])
    H.eq(r.stdout.strip(), "", "knowledge/ modified vs main")


def main():
    H.step("compliance scan", c8_scan)
    H.step("usage doc", c8_usage)
    H.step("changelog", c8_changelog)
    H.step("fixtures", c8_fixtures)
    H.step("citations", c8_citations)


try:
    main()
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    H.err("AC8 exception: %r" % (exc,))
H.finish("AC8")
PY

python3 - <<'PY' || RC=1
import os
import re
import sys

sys.path.insert(0, os.environ["REQ10_TMPD"])
import req10_harness as H

QA_PLAN = "docs/testing/ITER-20261229-10-history-review-l2-test-plan.md"
QA_REPORT = "docs/testing/ITER-20261229-10-history-review-l2-test-report.md"
QA_RAW = "docs/testing/ITER-20261229-10-history-review-l2-raw"
DOMAIN = "docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md"
COMPLIANCE = "docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md"
DELIVERABLES = [
    "src/premise_distill/review/ohlcv.py",
    "src/premise_distill/review/history_review.py",
    "src/premise_distill/review/__init__.py",
    "templates/history-review-l2.md",
    "templates/history-review.md",
    "tests/test_history_review_l2.py",
    "tests/test_history_review.py",
    "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv",
    "tests/fixtures/synthetic/ohlcv_es_synthetic.csv",
    "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv",
    "examples/reports/history-review-l2-sample.md",
    "examples/reports/history-review-sample.md",
    "docs/usage/history-review.md",
    "CHANGELOG.md",
    "evals/results/v0.1.0.json",
    "docs/evals/eval-report-v0.1.md",
]


def pending_set():
    r = H.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"])
    if r.returncode != 0:
        H.err("git ls-files failed: " + r.stderr[-200:])
        return set()
    return set(x.strip() for x in r.stdout.splitlines() if x.strip())


def check_verdict(rel, required_all, any_groups):
    path = H.REPO / rel
    if not path.is_file():
        H.err("missing review evidence: " + rel)
        return
    text = path.read_text(encoding="utf-8")
    H.check(len(text.splitlines()) >= 20, rel + " lines=%d < 20" % len(text.splitlines()))
    norm = re.sub(r"[*_`]", "", text)
    lines = norm.splitlines()
    idx = None
    for i, line in enumerate(lines):
        if "最终结论" in line:
            idx = i
    if idx is None:
        H.err(rel + " missing 最终结论 line")
    else:
        tail = "\n".join(lines[idx:])
        H.check("通过" in tail, rel + " final verdict tail missing 通过")
        H.check("不通过" not in tail, rel + " final verdict tail contains 不通过")
        H.check(re.search(r"驳回\s*[:：]\s*0", tail) is not None, rel + " final verdict tail missing 驳回：0")
    H.check(re.search(r"最终结论\s*[:：]\s*不通过", norm) is None, rel + " contains 最终结论：不通过")
    H.check(re.search(r"驳回\s*[:：]\s*[1-9]", norm) is None, rel + " contains non-zero 驳回")
    for w in required_all:
        H.check(w in text, rel + " missing required word " + w)
    for group in any_groups:
        H.check(any(w in text for w in group), rel + " missing any of " + "/".join(group))


def main():
    pending = pending_set()
    # QA plan
    p = H.REPO / QA_PLAN
    if p.is_file():
        t = p.read_text(encoding="utf-8")
        H.check(len(t.splitlines()) >= 20, "QA plan lines < 20")
        H.check("AC1" in t, "QA plan missing AC1")
    else:
        H.err("missing QA plan: " + QA_PLAN)
    # QA report
    p = H.REPO / QA_REPORT
    if p.is_file():
        t = p.read_text(encoding="utf-8")
        H.check(len(t.splitlines()) >= 20, "QA report lines < 20")
        H.check("通过" in t, "QA report missing 通过")
        for n in range(1, 10):
            H.check("AC%d" % n in t, "QA report missing AC%d" % n)
    else:
        H.err("missing QA report: " + QA_REPORT)
    # raw dir
    raw = H.REPO / QA_RAW
    raw_files = []
    if raw.is_dir():
        raw_files = [q for q in raw.rglob("*") if q.is_file()]
    H.check(len(raw_files) >= 1, "QA raw dir missing or empty: " + QA_RAW)
    # reviews
    check_verdict(DOMAIN, ["L2", "engineering_implementation", "inclusive", "interior", "倒推"], [["防未来函数", "visible_bars", "as_of"], ["MFE", "MAE"]])
    check_verdict(COMPLIANCE, ["引用", "合规"], [["真实行情", "合成"]])
    # pending set membership
    for rel in [QA_PLAN, QA_REPORT, DOMAIN, COMPLIANCE] + DELIVERABLES:
        if rel not in pending:
            H.err("not in pending file set: " + rel)
    if raw_files:
        rels = [q.relative_to(H.REPO).as_posix() for q in raw_files]
        H.check(any(r in pending for r in rels), "no QA raw file in pending set: %r" % (rels[:5],))


try:
    main()
except Exception as exc:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    H.err("AC9 exception: %r" % (exc,))
H.finish("AC9")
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

### 6.1 责任链与顺序

1. `build-history-iter10`（引擎/模板/新测试/fixtures）与 `build-docs-iter10`（样例/usage/CHANGELOG/评测报告数字）完成 §1 表内交付物并各自 smoke 自测后通知 Leader。构建角色不得代签 QA 或审校。
2. `qa-iter10` 独立执行 §5.1 检查块：把 §5.1 的唯一一个 bash 代码块原样保存为 `/tmp/req10_check.sh`，`bash /tmp/req10_check.sh`；把输出落盘到 `docs/testing/ITER-20261229-10-history-review-l2-raw/`，并写 `docs/testing/ITER-20261229-10-history-review-l2-test-plan.md` 与 `-test-report.md`。`qa-iter10` 不改 `src/`、`knowledge/`、`templates/`、`examples/`、`tests/`、`evals/`。
3. `domain-review-iter10` 与 `compliance-review-iter10` 独立复核（均不参与实现），分别写 `docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md`、`docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md`。
4. QA 报告与两份审校报告落盘后，`qa-iter10` 对最终状态复跑 §5.1 检查块（此时 C9 才可能 PASS），最终输出覆盖到 raw 目录。
5. Leader 终验：确认末行 `ALL CHECKS PASS (AC1-AC9)`、证据文件与待提交文件集合一致，再做 Git 提交与迭代记录。Leader 不代签 QA/审校。

### 6.2 如何运行检查块

- 从本文件 §5.1 复制唯一一个 bash 代码块到 `/tmp/req10_check.sh`（在仓库任意目录执行均可，脚本自行 `cd` 到 git 根）。不得改动块内任何字符后作为证据。
- 纯只读：除 `mktemp -d` 临时目录（退出时删除）外不写仓库内任何文件；不联网；不依赖 `XINSHEN_CORPUS_DIR`（pytest 子进程显式去掉该变量；hostile env 场景单独设置一个不存在的占位路径，见 AC7）。
- 输出：逐行 `ERR ...`（失败明细）；每个 AC 结束打印 `AC<n> PASS` 或 `AC<n> FAIL errors=<k>`；末行 `ALL CHECKS PASS (AC1-AC9)` 或 `SOME CHECKS FAILED (RC=<n>)`；退出码 0 当且仅当 AC1–AC9 全 PASS。
- 检查块只依赖 §4 冻结的公开名（`CsvOHLCVAdapter`、`OHLCVAdapter`、`visible_bars`、`review_history`、`render_history_markdown`、`main`、`HistoryReviewError` 等）与报告 JSON/Markdown、CLI 输出，不依赖实现私有名称或内部结构。
- C9 依赖 QA 报告与两份审校报告已落盘：在这些证据文件存在之前 C9 必然 FAIL，属于预期，不是构建缺陷；QA 终态复跑必须在 C9 证据落盘之后。

### 6.3 审校报告与最终结论格式

- 两份审校报告文末必须有独立一行最终结论，形如：`最终结论：通过；驳回：0（阻塞项 0 条）`。
- C9 判定规则（去除 markdown 的 `*`/`_`/反引号后）：从最后一个含「最终结论」的行起至文末，必须含 `通过`、不含 `不通过`，且匹配正则 `驳回\s*[:：]\s*0`；全文不得出现 `最终结论：不通过`，也不得出现非零的 `驳回：N`（N 为 `1`–`9` 开头）。
- 存在阻塞项时写 `最终结论：不通过；驳回：N（...）`（N ≥ 1）并逐条列出驳回项编号与对应 AC/§；修复后重新审校并重写报告，不得只改结论行。

### 6.4 判定规则

- AC1–AC9 全部 PASS 且证据落盘 → 审校「通过」，Leader 可提交。
- 任一 AC FAIL：审校报告写「不通过」并给出驳回项编号（对应 `ERR` 行或 AC 编号）；构建修复后由 QA 重跑；若属 AC 文本自身的缺陷（而非实现缺陷），只能由 `req-author-iter10` 出 REQ 新版并在 §7 登记，构建或 QA 不得自行放宽断言。
- 审校签字后任何交付物字节变化 → 原签字失效，必须重跑 §5.1 并重签。
- 「超出 §1 表范围的文件改动」视为 AC1 失败；「交付物缺件」视为对应 AC 失败。

### 6.5 数据规则

- 所有测试、fixtures 与样例只用 2030 年合成数据：`evals/seed/synthetic_ledger.csv` 六笔交易、`tests/fixtures/synthetic/` 下 3 个合成 OHLCV CSV、测试内 `tmp_path` 构造的 2030 年合成记录与 bars；不得读取或复制用户本地真实行情、真实交割单。
- 检查块只使用仓库内种子、合成 fixtures 与 `mktemp -d` 临时文件；不访问仓库外任何数据。

### 6.6 变更控制

- 本 REQ 的 AC（§5，含 §5.1 检查块）自 v1.0 冻结。任何修改由 `req-author-iter10` 在 §7 登记版本号、原因、受影响的 AC 与检查块 sha256 变化，并与 Leader 对齐后生效。
- 实现细节不属于 AC 缺陷：只要满足 §4 的公开契约与 §5 的断言，内部结构、缓存方式、错误 `detail` 文案（除 §4 冻结文本外）由构建自定。

## 7. 变更记录

| 版本 | 日期 | 变更 | 说明 |
|---|---|---|---|
| v1.0 | 2026-12-29 | 初始冻结 AC v1.0（AC1–AC9 + §5.1 单一 bash 检查块） | 首次发布。以下为冻结的关键口径决定。 |
| v1.1 | 2026-12-29 | 需求/产品 `req-author-iter10`：冻结检查块 3 处自身缺陷修正（C3 ×2、C7 ×1）+ 版本/变更记录；AC 阈值（744/50/25/6 等）与其余正文不变 | ① C3 `c3_parse` 别名+BOM 探针数据行按表头列序（Close, HIGH, low, open, TimeStamp, Volume, extra）重排为 `20005.0 , 20010.0 , 19990.0 , 20000.0 , 2030-03-01 14:30:00+00:00, 100 , x`，期望 dict 与断言标签 `alias+BOM+CRLF+reorder+extra col` 不变；② C3 `c3_import_order` 在第二个 `except Exception as e:` 块内 `err2 = e`，之后 `print('SAME', isinstance(err2, HRE))`（Python 3 会在 except 结束时删除 `e`）；③ C7 顶层 `def test_` 数断言 50 → 31（main 基线 `grep -c '^def test_' tests/test_history_review.py` = 31；pytest 用例数 50 保留，含 `@pytest.mark.parametrize` 展开），REQ 正文相关表述统一为「pytest 用例数保持 50（顶层 `def test_` 31 个与 main 一致）」。原因：`build-history-iter10` 自测报告、Leader 逐条复核确认的检查块自身缺陷。检查块新 sha256 `7126aeb843689c8dab96c578ce6ca424353144b79c85213be8db01e1eec72db7`、2660 行、138564 字节（v1.0：`c89dfbf15d91dc9b81f68e0bdb9ed8eb1f5852ad013acc7f998f6534ec493e8b`、2659 行、138511 字节）。 |
| v1.2 | 2026-12-29 | 需求/产品 `req-author-iter10`：冻结检查块 C7 2 处自身缺陷修正（A：`c7_eval` 的 `evals/run_all.py --check` 调用缺 `--suite all`；B2：`files_scanned` 数字正则放宽）+ AC7/§4.7/§1/路线决定 7 表述同步 + 版本/变更记录；其余不变 | **A**：`evals/run_all.py` 的 `--suite` 为 `required=True`（约 2804 行，冻结不可改），C7 `c7_eval` 原调用 `evals/run_all.py --check evals/results/v0.1.0.json` 缺 `--suite all` → argparse rc=2 usage 错误；修复为 `H.run([sys.executable, "evals/run_all.py", "--suite", "all", "--check", "evals/results/v0.1.0.json"], env=env, timeout=900)`（`rc==0` 与末行 `EVAL_CHECK PASS suites=11 suite=all` 断言不变），AC7 行文字改为 `--suite all --check evals/results/v0.1.0.json` 退出 0。**B2**：`docs/evals/eval-report-v0.1.md` 的 3 处 `files_scanned` 数字为 2 处 `files_scanned=138`（第 133、170 行）+ 1 处 `` `files_scanned` 138 ``（第 149 行，反引号+空格记号），原正则 `r"files_scanned=(\d+)"` 只匹配 2 处 → `len(nums) >= 3` 永假；改为 `r"files_scanned(?:=|\x60\s+)(\d+)"`（同时匹配两种记号，不匹配 `files_scanned_min=120` 与第 100 行 `` `files_scanned` 需 ≥ 120 ``；实测 main 命中 `['138','138','138']`、3 处改 145 的副本命中 `['145','145','145']`），保留 `len(nums) >= 3`、`"files_scanned=138" not in rep`、`all(n == str(fs) ...)`，并补 `re.search(r"files_scanned(?:=|\x60\s+)138", rep) is None` 断言；报告措辞不改（构建方 3 处数字原位替换为 145、保留原记号）。原因：`build-history-iter10` 报告、Leader 复核确认的检查块自身缺陷。检查块新 sha256 `2e120f0871a02641b7ab364775d9e85152e7d5ff4d708533a3bd2db5766d2795`、2661 行、138730 字节（v1.1：`7126aeb843689c8dab96c578ce6ca424353144b79c85213be8db01e1eec72db7`、2660 行、138564 字节）。 |

**v1.0 冻结的关键口径决定**

1. **`ohlcv` 参数**：`review_history(ledger, *, start=None, end=None, rubric_path=None, ohlcv=None, context=None)`。`ohlcv=None` → L0 路径逐字节不变（20 键、无 `market_data`）；`ohlcv` 为非 `None` 且不是可用适配器（`[]`/`{}`/`True`/`False`/`0`/`"csv"`/`object()` 等）→ `HistoryReviewError("bad_ohlcv")`；可用适配器 → L2（21 键 = L0 20 键同序 + 末尾 `market_data`，`info_level="L2"`、`market_data_read=true`）。错误码 `l2_not_supported` 保留为历史/保留码，不再抛出。
2. **校验顺序**：`bad_context` → `bad_ohlcv`（ohlcv 类型）→ `bad_rubric` → `bad_period` → ledger 校验；坏 ledger 且给录制适配器 → `LedgerError`/`bad_ledger_data` 且适配器调用 0 次（详见 §4.1）。
3. **适配器契约**：`OHLCVAdapter` Protocol 方法 `get_bars(self, symbol, start, end, *, as_of) -> list[dict]`；`src/premise_distill/review/ohlcv.py` 公开 `CsvOHLCVAdapter`、`DEFAULT_MULTIPLIERS`、`ROOT_SYMBOLS`、`symbol_root`（`__all__` 恰 4 名）；`DEFAULT_MULTIPLIERS = {"MNQ": 2.0, "NQ": 20.0, "MES": 5.0, "ES": 50.0}`，可由 `multipliers=` 覆盖；`source="csv"`；构造不读文件；所有错误 `HistoryReviewError(code="bad_ohlcv")`；`ohlcv.py` 顶层不导入 `history_review`。
4. **`market_data` 形状**：9 键 `["enabled", "source", "label", "no_lookahead", "as_of_rule", "summary", "coverage", "limitations", "features"]`；`summary` 8 键 `["features_total", "computed", "no_data", "trades", "open_positions", "fill_checks_total", "fill_checks_bar_found", "fill_checks_in_range"]`；`coverage[]` 8 键 `["root", "symbols", "data_start", "data_end", "bars_used", "features", "computed", "no_data"]`；`features[]` 19 键；`window` 5 键；`fill_bar_checks[]` 10 键；`excursion` 2 键 + `inclusive`/`interior` 各 7 键。
5. **MFE/MAE 双口径与舍入**：`inclusive` 含入场 bar 与出场 bar（近似上界），`interior` 不含两者（严格下界，可为负且不钳制）；LONG `mfe=max_high-entry`、`mae=entry-min_low`，SHORT 反向；全部运算先把每个操作数转 `Decimal(str(x))`（float 最短十进制表示）再相减/相除，最后 `quantize(Decimal("0.0001"), ROUND_HALF_UP)`（点位）或乘 `Decimal(str(multiplier))` 后 `quantize(Decimal("0.01"), ROUND_HALF_UP)`（美元）；**不得**先用 float 做减法再 `str()`；`bar_range_position = (Decimal(str(price)) - Decimal(str(bar_low))) / (Decimal(str(bar_high)) - Decimal(str(bar_low)))`，不钳制，平 bar 为 null。
6. **防未来函数**：一切进入特征计算的 bar 先经 `visible_bars(bars, as_of)`（`timestamp <= as_of` 闭区间、返回新 list 新 dict、不改入参）；trade 的窗口 `start=floor_min(entry_time)`、`end=as_of=exit_time`；open_position 的 `start=floor_min(entry_time)`、`end=as_of="9999-12-31T23:59:59Z"` 且 `as_of` 为窗口最后一根可见 bar；`as_of` 之后 bar 被过滤而非报错；适配器返回的非法 bar（含非法未来 bar）→ `bad_ohlcv`。
7. **不倒推**：行情特征与 `no_data` 不改变 `rule_comparison`/`did_right`/`did_wrong`/`to_confirm`/`unverifiable`/`review_questions`/`next_checklist` 的任何字段；缺 bar 记 `no_data` + 原因（`root_unknown`/`root_not_configured`/`no_bars`），不插值、不造数；不以 `pnl_usd`/`r_multiple`/MFE/MAE 倒推做对/做错或档位。
8. **L2 冻结文本**：`OHLCV_NOTICE_L2`、`INFO_LEVEL_NOTICE_L2`、`MARKET_DATA_NOTICE_L2`、`AS_OF_RULE_TEXT`、`NOT_RULE_CITATION_TEXT`、`LIMITATIONS`（12 条）以 §4.2/§4.4 代码块为准逐字符相等；L2 报告保留 L0 的 `disclaimer` 与 `ohlcv_interface` 既有字段，`ohlcv_interface.notice = OHLCV_NOTICE_L2`、`supported=true`、`version="v0.2"`、`no_lookahead_required=true`。
9. **L2 模板**：`templates/history-review-l2.md` 恰 25 个占位符（17 个 L0 占位符 + 8 个 L2 占位符 `market_data_source_line`、`market_data_as_of_rule`、`market_data_coverage_table`、`market_data_features_table`、`market_data_inclusive_table`、`market_data_interior_table`、`market_data_fill_checks_table`、`market_data_limitations`）；11 个 `##` 标题 + 7 个 `###` 标题按 §4.5 精确文本与顺序；`render_history_markdown` 在 `template_path is None` 且 `report["info_level"]=="L2"` 时自动选 L2 模板，显式 `template_path` 始终优先，L0 模板 `templates/history-review.md` 与 L0 样例逐字节不变。
10. **CLI**：新增 `--ohlcv ROOT=PATH`（可重复；`ROOT` 为根代码如 `NQ`/`ES`/`MNQ`）；L2 摘要行冻结为 `info_level=L2 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17 market_features=6 market_computed=6 market_no_data=0`；L0 摘要行保持 v0.1.0 冻结文本；带 `--ohlcv` 且无 `--out-md` 时 stdout 为 L2 渲染全文；`--ohlcv` 格式错误或坏 CSV → 退出码 2、stderr 含 `ERROR: bad_ohlcv:`。
11. **合成 fixtures 与样例**：`tests/fixtures/synthetic/ohlcv_nq_synthetic.csv`（`ts_event,...` 空格 `+00:00`）、`ohlcv_es_synthetic.csv`（`ts_event,...` `T...Z`）、`ohlcv_mnq_synthetic.csv`（`timestamp,...` `T...+00:00`）；2030 年、整分钟、纯 ASCII、≤400 行、严格升序；样例 `examples/reports/history-review-l2-sample.md` 由真实代码对种子 + 三 fixtures 生成，锚点为 `summary` 6/6/0/6/0/12/12/12、`coverage` root `["ES","MNQ","NQ"]`、每特征 `missing_minutes <= 1` 且至少一个 ≥ 1、6 个特征 `as_of==exit_time`。
12. **测试最小授权修改**：`tests/test_history_review.py` 仅 3 处断言替换（删 3 行 + 增 3 行）：2 处 `l2_not_supported` → `bad_ohlcv`（第 861、869 行），1 处 `--ohlcv not in` → `--ohlcv in`（第 1252 行）；pytest 用例数保持 50（顶层 `def test_` 31 个与 main 一致：main 上 `grep -c '^def test_' tests/test_history_review.py` = 31；50 含 `@pytest.mark.parametrize` 展开）。新测试 `tests/test_history_review_l2.py` 纯合成、`tmp_path`、0 skipped、passed ≥ 25。
13. **评测刷新（非发布迭代）**：`evals/results/v0.1.0.json` 由真实 runner 重生成，与 main 版唯一差异为 `suites.compliance.metrics.files_scanned` 138 → 145（新增 7 个被扫描文件：`ohlcv.py`、`history-review-l2.md`、`test_history_review_l2.py`、3 个 CSV fixtures、`history-review-l2-sample.md`）；`docs/evals/eval-report-v0.1.md` 中 `files_scanned=` 数字同步。`pyproject.toml`、`.github/workflows/ci.yml`、`evals/run_all.py`、`evals/seed`、`knowledge/` 不改；不新增版本号、不新增 eval 种子。

## 8. 遗留与说明

- **`l2_not_supported` 语义**：该错误码在 v0.1.0 表示「未启用 OHLCV 行情层」；本迭代起 `review_history(..., ohlcv=<非适配器>)` 抛 `bad_ohlcv`，`l2_not_supported` 不再由任何路径抛出（保留为历史码）；文档 `docs/usage/history-review.md` 按 AC8 须同时含 `l2_not_supported` 与 `不再抛出` 字样并写明替代关系。
- **L1 上下文不开放**：`context` 非 `None` 仍为 `bad_context`；本迭代只做 L2（行情层）。
- **L0 冻结文本在 L2 中的保留**：L2 报告沿用 L0 的 `disclaimer`、`ohlcv_interface.adapter_protocol`/`visible_bars_function` 等字段，且 L2 模板的 `## OHLCV（v0.2 接口）` 章节文本保留旧接口说明（含「未读取行情」字样的历史说明为 L0 字段原文）；判定以 §4.2 冻结文本为准，属有意设计，不是矛盾。
- **CSV 整文件校验**：`CsvOHLCVAdapter` 解析时校验整个文件（含窗口外行）；允许缓存解析结果，但不得让缓存或文件读取顺序影响输出（同一输入两次运行逐字节一致）。大文件性能非本迭代验收项（fixtures ≤ 400 行）。
- **合约口径**：fixtures 与特征计算按 `symbol_root` 取乘数，不处理连续合约换月、调整价、tick 规则或撮合；这些列入 `LIMITATIONS`，不属于特征输出。
- **不新增引用/知识**：L2 的行情特征是 `engineering_implementation` 工程事实，不是规则引用；`market_data` 内不得出现 `citations`/`source_id`/`rule_id`/`quote` 键；`rule_comparison`/`review_questions`/`next_checklist` 的引用与 L0 相同且仍为 `knowledge/rules/a-plus-rubric.json` 既有条目子集。
- **合成数据说明**：fixtures 与样例数值为明显的合成占位值（2030 年），与任何真实行情无关；若个别数值巧合与真实成交价相同，纯属偶然，不构成真实行情引用，也不得被替换为真实数据。
- **舍入口径**：`Decimal(str(x))` 操作数转换 + `ROUND_HALF_UP` 为唯一口径；禁止 float 相减后 `str()`（会产生 `0.00025` 类边界偏差）；`interior` 允许负值，不做 0 钳制。
- **检查块可执行性**：§5.1 检查块针对实现完成后的仓库状态编写；在构建落地前运行会大量 FAIL，属预期。检查块本身只读、可反复运行；任何对 §5.1 的修改必须走 §6.6 变更控制并记录新 sha256。
- **C9 文案严格性**：C9 要求审校报告最终结论满足 `通过` + `驳回：0` 的机检格式；请审校按 §6.3 的格式书写，避免在同一行或全文出现「不通过」以外的否定式最终结论表述导致误判。

