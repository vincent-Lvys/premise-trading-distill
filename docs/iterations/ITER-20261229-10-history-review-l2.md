# ITER-20261229-10：Iteration 10 — 历史复盘 L2（读取本地 OHLCV 行情）

- 日期：2026-12-29
- 状态：**已完成（立项 → 需求冻结 v1.2 → 实现 → 独立 QA 终态 AC1–AC9 全 PASS → 独立领域/合规审校通过 → Leader 逐条验收通过）**
- Leader：主会话（team-lead）
- 迭代类型：代码/评测/文档迭代（分支 `iter/ITER-20261229-10-history-review-l2`，从 main `6ee2dcf` 创建）
- 需求 ID 与 AC：`REQ-20261229-10-history-review-l2` v1.2（AC1–AC9 已冻结；版本沿革 v1.0 → v1.1 → v1.2 见 REQ §7；REQ 3,226 行 / 260,542 字节 / sha256 `b39b4feb…`；§5.1 检查块 2,661 行 / 138,730 字节 / sha256 `2e120f08…`）
- 计划依据：`docs/development-plan.md` v0.5 §1、§2（L2：记录 + OHLCV）、§5 阶段四 Iteration 10、§10（L2 风险行）
- 触发：用户 2026-12-29 回复「需要，我做新神的蒸馏也是为了帮我做历史复盘」，确认启动「历史复盘 L2」迭代；此前用户已提供本地 NQ/ES 1 分钟行情 CSV 样例

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、分配、组织需求/实现/QA/审校、按冻结 AC 终验、迭代记录与汇报；不写本迭代实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter10` | 撰写并冻结 REQ v1.0（L2 输入契约、OHLCV CSV 适配器与校验口径、防未来函数规则、行情特征口径与标注、报告结构增量、错误码、L0 兼容性、CLI、测试与单 bash 检查块）；不实现 |
| 构建·复盘引擎 | `build-history-iter10` | `src/premise_distill/review/history_review.py`（及/或新 `ohlcv.py`）、`templates/history-review.md`、`tests/test_history_review_l2.py`（纯合成 fixtures，不读 `$XINSHEN_CORPUS_DIR`） |
| 构建·文档/样例 | `build-docs-iter10` | `docs/usage/history-review.md`（增补 L2 用法与边界）、`examples/reports/` L2 合成样例（由真实代码生成并逐字节一致） |
| 独立测试/QA | `qa-iter10` | 按冻结 AC 写测试计划、独立执行检查块、保存原始日志、出测试报告；非构建角色 |
| 领域审校 | `domain-review-iter10` | 独立审校 L2 行情特征口径（工程实现 vs 语料规则、主观项、MFE/MAE 双口径、事件窗口边界）、防未来函数、不按盈亏倒推、不混体系、不假精确；不参与实现 |
| 引用/合规审校 | `compliance-review-iter10` | 独立复核引用可解析/无编造、无投资建议禁用词、无本机路径/邮箱/凭据、无真实行情/真实交割单入库、公开合规扫描与待提交集合；不参与实现 |

> 计数：≥6 个不同子 agent + 主会话 Leader（≥5）；QA 与全部构建不同 agent；领域审校与引用/合规审校均独立于构建与 QA。

## 内容范围

**范围**（`docs/development-plan.md` v0.5 §5 阶段四 Iteration 10）：

1. **本地 CSV `OHLCVAdapter` 实现**：实现 v0.1.0 已冻结的 `OHLCVAdapter` 协议（`get_bars(self, symbol, start, end, *, as_of)`）的本地 CSV 适配器（用户提供的样例列为 `ts_event,open,high,low,close,volume`，UTC，`ts_event` 为 1m bar 起始时间；支持合理列名别名）；输入校验：必需列、UTC 时区/时间戳解析、时间戳严格递增与去重、价格为正且 high ≥ max(open,close,low)、low ≤ min(open,close,high)、时间粒度为 1 分钟（口径由 REQ 冻结）、合约规格/乘数（MNQ $2/点、NQ $20/点、ES $50/点、MES $5/点）与 tick 校验（口径由 REQ 冻结）、数据缺口与覆盖不完整时显式标注；坏行情抛确定性错误（错误码由 REQ 冻结）。
2. **`review_history(..., ohlcv=...)` 开放 L2**：传入 `ohlcv`（适配器 + 品种/合约参数，具体签名由 REQ 冻结）时生成 L2 报告：`info_level="L2"`、`market_data_read=true`、首屏声明信息级别与行情来源/覆盖区间；行情读取一律经 `visible_bars(as_of=...)`：每笔成交的可见窗口截止于该笔的 `as_of`（如出场时间/该笔最后成交时间），未平仓只可见数据末尾或报告截止时刻；**防未来函数**：截断探针（篡改/追加 `as_of` 之后的 bar 不影响该笔任何输出）。
3. **行情特征（工程实现，标 `engineering_implementation`）**：按语料定义或明确标注的工程实现计算可核对特征（例如：成交价是否落在所在 1m bar 的 `[low, high]` 区间（含越界标记）、每笔持仓窗口的 MFE/MAE（inclusive 近似上界 / interior 严格下界双口径，附点位与按合约乘数的美元）、成交后至出场/数据末的区间高低、已撤单是否在其存活窗口后被触及、事件窗口内行情摘要（开高低收、振幅、成交量、K 线数、缺口覆盖）；最终条目与阈值由 REQ 冻结）；语料未定义的指标/阈值与主观项（「位移强、快、连续」「流畅」）仍标 `needs_human_judgment` 或「素材未覆盖」；不得把工程实现冒充小新神原文规则，不得用行情特征倒推「做对/做错」或 A+ 档位。
4. **L0 兼容**：不传 `ohlcv` 时行为与 v0.1.0 一致（L0 报告契约不变；既有 332 tests 零回归；L2 新增字段不得改变 L0 输出）。
5. **CLI、模板、样例与文档**：CLI 增加 `--ohlcv` 等参数（口径由 REQ 冻结）；模板增量占位符/区块（如 L2 区块），L0 渲染不变；`examples/reports/` 增加 L2 合成样例；`docs/usage/history-review.md` 增补 L2 用法、输入格式、边界、无法验证项与限制。
6. **测试**：新增 `tests/test_history_review_l2.py`（纯合成 fixtures、`tmp_path`、无 `XINSHEN_CORPUS_DIR` 可跑、0 skipped）；覆盖适配器校验、错误码、防未来函数截断探针、MFE/MAE 双口径与边界、成交价越界、缺口覆盖、未平仓窗口、确定性两跑逐字节一致、CLI、L0 回归。

**范围外**：L1 用户上下文（`context` 非 `None` 仍按 v0.1.0 规则处理，由 REQ 冻结）；真实行情数据入库；真实交割单入库；商业行情 API/实时行情/联网；Parquet 或第三方依赖（零新依赖，仅标准库 + `premise_distill`，除非 REQ 明确批准）；原语料与课本全文入库；修改 `entry_review.py` 既有行为；打分/档位/交易建议；v0.2 其余候选（完整课程/概念图/题库、更多交割单格式、向量检索、Web 界面、LLM judge）。

## 关键约束（Leader 预先告知，写入 REQ 冻结）

- **仓库卫生**：tracked 路径不得含 `data/` 目录段、`token` 片段、`@`、`.sqlite/.db`、媒体后缀、`.raw.txt`、`transcripts*/discord/notion/corpus/cleaned/` 目录段；文件名末段不得以 `trade(s)`/`ledger`/`交割单` 开头（除合成 fixture 前缀）。新增行情 fixture 放 `tests/fixtures/synthetic/` 并使用合成数据（不得复制用户本地真实行情或真实交割单）。
- **合规**：公开文档/样例/渲染文本/测试不得出现收益承诺类禁用词（`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`）的正向使用；不得出现无依据的行情方向预测词；必须有「仅供学习研究，不构成投资建议」类声明；不混用 Keyshotvv / Trader 温温 / 通用 ICT；无本机绝对路径；无个人邮箱或凭据。
- **引用**：引用仍取自 `knowledge/rules/a-plus-rubric.json` 既有条目（四字段完全相等子集）；行情特征标 `engineering_implementation`（不是引用、不是小新神原话）；不新增/改写引文。
- **防未来函数**：任何行情读取必须经 `visible_bars(as_of=...)`；每笔/每条特征只可用其 `as_of` 之前 bar；测试用截断探针证明未来 bar 不影响结果。
- **零新依赖**：仅标准库 + `premise_distill`；除非 REQ 明确批准，`pyproject.toml`/`ci.yml` 不改。
- **检查块**：REQ §5.1 单 bash 块，可在仓库根直接执行、不联网、不写仓库（/tmp 除外），AC 编号 + `AC<n> PASS/FAIL` + `ERR` 行，含 QA/审校证据检查（审校最终结论判定严格匹配最终结论段并排除「不通过」子串；证据未落盘即 FAIL；不得留非零 `驳回：N` 误判空间），同时适配提交前（未 tracked 待提交集合）与提交后（`git ls-files`）。
- **AGENTS 规则**：所有子 agent 不做 Git 写操作；QA 与审校输出分别写 `docs/testing/` 与 `docs/reviews/`。

## 输入证据

- `docs/development-plan.md` v0.5 §1、§2、§5 阶段四 Iteration 10、§10
- `docs/requirements/REQ-20261229-06-history-review.md` v1.0（L0 报告契约、`OHLCVAdapter` 协议、`visible_bars`、`l2_not_supported`、`ohlcv_interface`）
- `src/premise_distill/review/history_review.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md`
- `knowledge/rules/a-plus-rubric.json`、`src/premise_distill/citations.py`、`tests/test_repo_hygiene.py`、`.github/workflows/ci.yml`
- 用户提供的本地行情样例（只读、不入库）：NQ/ES 1 分钟 CSV，列 `ts_event,open,high,low,close,volume`，UTC，`ts_event` 为 1m bar 起始；未复权连续合约；含 CME 每日维护时段缺口、半日市、休市与授权边界截断

## QA 测试报告摘要

- 独立 QA：`qa-iter10`（未参与实现；只写 `docs/testing/` 本迭代产物；未做 Git 写操作；未读仓库外真实行情/交割单）。
- 测试计划：`docs/testing/ITER-20261229-10-history-review-l2-test-plan.md`（187 行 / 32,780 字节 / sha256 `25c23f611c8f3980…`，先于首跑撰写，含 `AC1`）。
- 测试报告：`docs/testing/ITER-20261229-10-history-review-l2-test-report.md`（终版 258 行 / 43,545 字节 / sha256 `9b70de4f2e4c6ad7…`；保留首版 AC1–AC8 PASS、AC9 预期 pending 的事实，§7 记终态复跑与写后复检）。
- 冻结输入复核：REQ 3,226 行 / 260,542 字节 / sha256 `b39b4feb…`；独立从 REQ 提取 §5.1 唯一 bash 块到 `/tmp/req10_check.sh`：2,661 行 / 138,730 字节 / sha256 `2e120f08…`、`bash -n` 通过、未改一字。
- 首跑（`C1-C9-first.log`，27 行 / 1,356 字节 / sha256 `4bfa2a9e39550864…`，exit_code=1）：**AC1–AC8 PASS**；**AC9 FAIL errors=6**——6 条 ERR 全部为 QA 测试报告与两份审校报告尚未落盘/未进待提交集合的预期中间态（非构建缺陷；QA 未伪造通过）。首跑独立补充 `EXTRA-first.log`（194 行 / 13,251 字节 / sha256 `31e148d41be48c35…`）EXTRA-E1–E6 全过。
- 审校落盘后终态复跑（`C1-C9-final.log`，22 行 / 1,159 字节 / sha256 `d7b074b87e72c20d…`，exit_code=0）：**AC1–AC9 PASS**，无 ERR 行，末行 `ALL CHECKS PASS (AC1-AC9)`；AC1–AC8 输出/计数与首跑逐字一致，AC9 的 6 条 ERR 全部消除。
- 终态独立补充（`EXTRA-final.log`，194 行 / 13,251 字节 / sha256 `e379e80e2d13befb…`）：
  - E1 全量 pytest（`env -u XINSHEN_CORPUS_DIR`）：**749 passed, 1 warning, 0 skipped**（阈值 ≥744；669 + 50 + 30 = 749）；
  - E2：`tests/test_history_review.py` 50 passed；`tests/test_history_review_l2.py` 30 passed；`tests/test_repo_hygiene.py tests/test_email_scan.py` 6 passed；hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）两历史测试 80 passed；
  - E3 独立探针 32 项全 PASS：截断探针与 leaky adapter `market_data` 规范 JSON 一致（len=4299，sha256 前 16 位 `e1efd2fc7c3cc867`）；LONG/SHORT inclusive/interior 手算 MFE/MAE 逐项命中（含 SHORT interior 负 MFE 不钳制）；坏 CSV / `ohlcv` 5 类非适配器全 `bad_ohlcv`（绝非 `l2_not_supported`）；L0 规范 JSON sha256 `1e4587b9…` 与 L0 样例 `8ed907f2…` 不变；
  - E4 CLI：L2 样例命令 stdout 精确匹配冻结摘要行、`--out-md` 与 `examples/reports/history-review-l2-sample.md` `cmp` 0（233 行 / sha256 `ec3698f3…`）；两跑 JSON/MD 字节一致；7 类坏 `--ohlcv` 全 exit 2 + `ERROR: bad_ohlcv:`；
  - E5：`evals/results/v0.1.0.json` 与 main 深度 diff 仅 `suites.compliance.metrics.files_scanned` 138→145；`--suite all --check` exit 0 `EVAL_CHECK PASS suites=11 suite=all`；
  - E6：`--suite compliance` `ok=true passed=10 failed=0`；`scan_compliance` `files_scanned=145`、10 类违规全 0；16 个交付物独立扫描 0 命中。
- 写后复检（POSTWRITE-C9）：报告写定后整块重跑冻结检查块两次，均 exit 0、AC1–AC9 全 PASS、末行 `ALL CHECKS PASS (AC1-AC9)`——`C1-C9-final-postwrite.log`（21 行 / 1,049 字节 / sha256 `ee3284514a78ef36…`）与 `C1-C9-final-postwrite-2.log`（21 行 / 1,055 字节 / sha256 `ec345e77a985b1f1…`，对应终版报告 sha256 `9b70de4f…`）。
- QA 原始日志目录 `docs/testing/ITER-20261229-10-history-review-l2-raw/` 现有 6 个文件（见「产物路径」）；QA 报告未代签审校结论。

## 独立审校结果

两位审校均独立于需求/实现/QA，不写代码、不改交付物、不做 Git 写操作，仅写各自报告；均未读取仓库外真实行情或真实交割单。

| 审校 | 报告 | 行数 / 字节 / sha256 | 最终结论 |
|---|---|---|---|
| 领域审校 `domain-review-iter10` | `docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md` | 87 行 / 17,550 字节 / `0ee2a964377da001…` | **通过；驳回：0（阻塞项 0 条）** |
| 引用/合规审校 `compliance-review-iter10` | `docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md` | 96 行 / 24,701 字节 / `b559f167a10301fa…` | **通过；驳回：0（阻塞项 0 条）** |

**领域审校要点（全部符合）**：

- L2 信息级别与领域准确性：21 键、`info_level="L2"`、`market_data_read=true`、`market_data` 9 键、`label="engineering_implementation"`、`not_rule_citation`/`as_of_rule`/`limitations`（12 条）与 REQ 冻结文本逐字符相等；`rule_comparison` 全 `unknown`（pass=0/fail=0）；`market_data` 无 `rule_id`/`quote`/`citations`/`source_id`；无档位/方向/指令；主观项仍需人工判断或素材未覆盖。
- 防未来函数：所有行情经 `visible_bars(as_of)`；trade `as_of=exit_time`、open_position 取窗口最后一根可见 bar 的 `as_of`；独立截断探针（完整/仅窗口/篡改未来/删除未来 4 变体 CSV）`market_data` 规范 JSON 完全一致；leaky adapter 一致；录制适配器调用参数精确；`coverage.data_end <= as_of`。
- 行情特征口径：独立手算 LONG NQ（inclusive 6 bars min 97/max 104，MFE 4.0/MAE 3.0 点 → 80.00/60.00 美元；interior 4 bars → 60.00/60.00）、SHORT ES（inclusive MFE 20/MAE 10 → 1000.00/500.00；interior MFE −1.0 点 → −50.00 美元不钳制）、舍入 `0.00025→0.0003` 点 / 0.01 美元、`0.00015→0.0002` 点 / 0.00 美元、缺口 `missing_minutes=1`、平 bar `bar_range_position=null`、越界 2.0/−0.5 不钳制、MES=5 与乘数覆盖 7.5 生效、`no_data` 三原因、未平仓 `OPEN-001/002` interior 保留末根——与实现逐项一致。
- 不倒推、不假精确：pnl 变号 → `market_data` 与 `did_right`/`did_wrong`/`to_confirm`/`rule_comparison` 不变；缺止损交易 + 极端有利行情 → `did_wrong` 同 L0、`rule_comparison` 全 `unknown`；L0 规范 JSON `1e4587b9…`、L0 样例 `8ed907f2…`、L0 模板 `a32476c8…` 不变。
- 样本/文档/数值一致、体系边界（无 Keyshotvv/温温/AMT/CVD/VWAP/Footprint 等术语；rubric/knowledge 未改）、QA 证据复核一致；独立跑冻结检查块得 AC1–AC8 PASS（其报告落盘前 AC9 为预期中间态）。

**合规审校要点（全部符合）**：

- 引用：L2 与同输入 L0 的 `rule_comparison`/`review_questions`/`next_checklist` 规范 JSON 相同；47 条引用实例（17 条去重）47/47 为 `knowledge/rules/a-plus-rubric.json` 既有 148 条引用的四字段精确子集；`market_data` 递归无 `citations`/`source_id`/`rule_id`/`quote` 键；`knowledge/` 与 rubric 无 diff；L2 样例引用行与 L0 样例 16 行逐行相同（`XINSHEN_CORPUS_DIR` 未设置，按结构/子集核验，未做语料回源）。
- 合规扫描：`--suite compliance` `ok=true passed=10 failed=0`；`scan_compliance` `files_scanned=145`、10 类违规全 0；artifact 与 main 深度 diff 仅 `files_scanned` 138→145；评测报告 3 处 `files_scanned` 均为 145、无 138 残留；`--suite all --check` 通过。
- 禁用词/体系隔离/声明：9 个收益承诺词正向使用 0（测试以字符串拼接构造）、8 个方向词字面量 0、体系隔离 0 违规；L2 报告/样例/模板/usage/eval 报告均含「仅供学习研究，不构成投资建议」；L2 报告 JSON/MD 无 `2026-`、无本机路径、无语料 token。
- 隐私/卫生/真实数据：审校时点待提交集合 295 文件路径规则 0 违规、非白名单邮箱 0、凭据 0；13 个新增/修改交付物 0 命中；3 个 CSV fixtures 纯 ASCII、全 2030 年、数据行 82/62/33、表头与时间戳格式符合 §4.6；L2 样例由合成种子 + fixtures 生成、与独立渲染逐字节一致（sha256 `ec3698f3…`，233 行）；无真实行情行/真实交割单。
- 文档与变更：usage 392 行、7 旧 + 4 新 `##`、26 旧 + 30 新关键词齐备、写明 `l2_not_supported` 不再抛出、无「未启用 OHLCV 行情层」；CHANGELOG `[Unreleased]` 合规、`[0.1.0]` 与 main 逐字节相同；L0 模板/样例 sha256 仍为 `a32476c8…` / `8ed907f2…`；`tests/test_history_review.py` 仅授权 3 行替换。
- QA 证据复核：独立复跑 hygiene+email 6 passed、eval_full+release_docs 88 passed、L2+L0 80 passed，均 0 skipped；与 QA 报告一致。

**非阻塞观察（不影响通过）**：

- 领域审校 N-1：L2 报告的 `rule_comparison`/`to_confirm`/`unverifiable` 沿用 L0 冻结文本（含「未读取行情」字样），与首屏「已读取行情（L2）」并存；属 REQ §4.2 有意冻结以保 L0 兼容，建议后续版本在保持 L0 字节兼容前提下调整 L2 措辞。
- 领域审校 N-2：`python3 -m` 下 `CsvOHLCVAdapter` 惰性导入的 `HistoryReviewError` 被 `__main__` 视为不同类而包装，detail 降级为「适配器 get_bars 抛出异常 HistoryReviewError」；退出码 2 与 `ERROR: bad_ohlcv:` 前缀符合冻结契约，库模式下原样传播；建议后续统一模块导入或按 `code` 属性识别。
- 领域审校 N-3：dict 账本 `entry_time`/`exit_time` 为非规范 UTC 且使用自定义适配器时 `_minutes_between` 抛裸 `ValueError`（继承 L0 仅校验 str 的既有口径）；`CsvOHLCVAdapter` 下为 `bad_ohlcv`；建议后续在 L2 入口校验或包装为 `bad_ledger_data`。
- 合规审校 N-1：QA 原始日志 `EXTRA-first.log` 保留的 pytest/anyio 插件告警段原样带入用户站点路径（用户主目录前缀，10 行）；属原始日志证据、非公开交付物、不在 `scan_compliance` 范围，main 上既有 Iteration 0–6 raw 日志有同类先例；不改写原始日志，备案。
- 合规审校 N-2：既有/范围外文档字面量（`docs/development-plan.md` main 既有行、REQ §5.1 检查块 `FORBIDDEN_PATH_PATTERNS` 正则字面量、本迭代记录约束句在禁止语境列举 9 词等），非本迭代公开交付物、不在扫描范围。
- 合规审校 N-3：L0 冻结文本兼容说明（同领域 N-1）。
- 合规审校 N-4：`files_scanned=145` 口径仅统计公开目录，不含 `docs/testing|reviews|requirements|iterations` 证据目录（与 main 一致）。

## Leader 逐条验收

Leader 在提交前于工作区（分支 `iter/ITER-20261229-10-history-review-l2`，基线 `6ee2dcf`）独立重提取 REQ v1.2 §5.1 检查块（`/tmp/req10_check_leader.sh`，2,661 行 / 138,730 字节 / sha256 `2e120f08…`）并运行：`EXIT=0`、`AC1 PASS`…`AC9 PASS`、末行 `ALL CHECKS PASS (AC1-AC9)`。逐条验收如下：

| AC | 结论 | 验收证据 |
|---|---|---|
| **AC1** 交付物 / API / CLI / 依赖 / 路径卫生 / 未改动文件 | 通过 | QA 终态 C1 `AC1 PASS`；Leader 复跑 `AC1 PASS`；§1 表交付物齐备且在待提交集合；`review` 源码仅标准库 + `premise_distill`，`ohlcv.py` 顶层不导入 `history_review`；签名/`__all__`/`isinstance` 精确；两 CLI `--help`；`pyproject.toml`/`ci.yml`/`entry_review.py`/`templates/history-review.md`/`examples/reports/history-review-sample.md`/`knowledge/`/`evals/seed`/`evals/run_all.py`/`skills`/`scripts`/`ledger` 无 diff；`tests/` diff 仅授权 3 行；待提交集合 0 违规 |
| **AC2** L2 报告契约与 L0 兼容 | 通过 | 终态 `AC2 PASS`；L0 规范 JSON sha256 `1e4587b9…`、L0 渲染 sha256 `8ed907f2…`（158 行）；L2 21 键（L0 20 键同序 + `market_data`），冻结文本逐字符相等，`ohlcv_interface` 6 键 `supported=true`；13 字段与 L0 逐字节相等；校验顺序与错误码（`bad_context`→`bad_ohlcv`→`bad_rubric`→`bad_period`→`LedgerError`/`bad_ledger_data`→L2 组装）全过；`l2_not_supported` 保留但不再抛出 |
| **AC3** `CsvOHLCVAdapter` 输入契约与确定性错误 | 通过 | 终态 `AC3 PASS`；单文件/映射、`roots` 升序、`source=="csv"`、默认乘数 `MNQ 2 / NQ 20 / MES 5 / ES 50` 与覆盖；构造不读文件；三种时间戳格式与表头别名、BOM/CRLF/乱序/额外列；坏文件与非法参数全 `bad_ohlcv`；全新解释器导入顺序一致（无循环导入） |
| **AC4** 防未来函数 | 通过 | 终态 `AC4 PASS`；截断探针 0 差异、leaky adapter 0 差异（QA EXTRA-E3 32 项、领域审校独立探针一致，`market_data` len=4299、sha256 前 16 位 `e1efd2fc7c3cc867`）；录制适配器调用参数 100% 匹配（trade `(symbol, floor_min(entry_time), exit_time)`、open_position `(…, "9999-12-31T23:59:59Z")`）；`root_unknown`/`root_not_configured` 0 次调用；非法返回 100% `bad_ohlcv`；`visible_bars(` ≥2 次 |
| **AC5** 行情特征语义 | 通过 | 终态 `AC5 PASS`；LONG/SHORT 手算 inclusive/interior 命中（含负 MFE/MAE 不钳制、ROUND_HALF_UP 边界）；乘数美元；`no_data` 三原因；未平仓 `OPEN-001`/`OPEN-002`；键集合与键序 100% 精确；`limitations` 12 条逐字符相等；不倒推（pnl 变号与缺止损 + 极端行情探针 `did_wrong`/`rule_comparison` 不变） |
| **AC6** 模板 / 样例 / CLI stdout / 确定性 | 通过 | 终态 `AC6 PASS`；L0 模板/样例 sha256 `a32476c8…`/`8ed907f2…` 不变；L2 模板 25 占位符（17+8）、11 个 `##` + 7 个 `###` 按序；L2 样例与 `render_history_markdown(review_history(SEED, ohlcv=CsvOHLCVAdapter(…)))` 逐字节一致（233 行 / sha256 `ec3698f3…`），锚点 6/6/0/6/0/12/12/12、roots `["ES","MNQ","NQ"]`、`missing_minutes=[1,0,0,0,0,0]`；CLI 摘要行冻结；`--ohlcv` 错误 7 类 exit 2；两跑字节一致 |
| **AC7** 测试与回归 | 通过 | 终态 `AC7 PASS`；全量 `749 passed / 0 skipped`（669 + 50 + 30）；`tests/test_history_review.py` 50 passed（顶层 `def test_` 31 与 main 一致；diff 仅 3 行授权替换）；`tests/test_history_review_l2.py` 30 passed；hostile 80 passed；hygiene+email 6 passed；`EVAL_ALL PASS suites=11 passed=429 failed=0`；artifact 仅 `files_scanned` 138→145；eval 报告 3 处 145 |
| **AC8** 文档与合规 | 通过 | 终态 `AC8 PASS`；usage 392 行、7 旧 + 4 新 `##`、26 旧 + 30 新关键词、含 `l2_not_supported` 与「不再抛出」、无「未启用 OHLCV 行情层」；CHANGELOG `[Unreleased]` 合规、`[0.1.0]` 与 main 逐字节相同、无 `ITER-`；合规扫描 `files_scanned=145` 10 类 0 违规；引用 47/47 子集；fixtures 纯 ASCII 2030 年 ≤400 行 |
| **AC9** QA 与审校证据 | 通过（终态） | 终态 `AC9 PASS`；QA 计划 187 行、报告 258 行（含「通过」与 AC1…AC9）、raw 目录 6 文件；领域审校 87 行 / 合规审校 96 行均「通过；驳回：0」，C9 机检（行数、最终结论段、无「不通过」、无 `最终结论：不通过`、无非零 `驳回：N`、必含词）全过；QA/审校证据与 16 个交付物均在待提交集合；Leader 提交前复跑 `AC9 PASS` |

## 失败 / 遗留

- 已关闭（迭代内）：
  1. **REQ v1.0 检查块缺陷 → v1.1 / v1.2**（由需求/产品角色 `req-author-iter10` 发布新版，REQ §7 变更记录）：v1.1 修 C3 `c3_parse` alias+BOM 探针数据行与表头列序错位（改为按表头列序）、C3 `c3_import_order` 在 `except` 块外引用异常变量（块内保留 `err2`）、C7 顶层 `def test_` 计数期望 50→31（pytest 用例数 50 来自 parametrize，正文表述同步）；v1.2 修 C7 `c7_eval` 缺 `--suite all`（`--suite` required）+ `files_scanned` 正则只认 `=` 记号（改 `files_scanned(?:=|\x60\s+)(\d+)` 并加 138 残留断言），同步 AC7/§4.7/§1/路线决定 7。Leader 每版重新提取检查块核对 `sha256`；v1.2 冻结为 `b39b4feb…` / 检查块 `2e120f08…`。
  2. **构建初期 `test_l2_sample_and_cli` 失败**：L2 合成样例属 `build-docs-iter10` 交付物尚未生成 → 样例生成后通过（80 passed）。
  3. **全量 pytest 4 个失败（eval artifact 相关）**：`build-history-iter10` 刷新 `evals/results/v0.1.0.json` 与 `docs/evals/eval-report-v0.1.md` 3 处数字后全量 **749 passed / 0 skipped**（artifact 与 main 深度 diff 仅 `files_scanned` 138→145）。
  4. **QA 首跑 AC9 FAIL errors=6（预期 pending）**：6 条 ERR 全为 QA 测试报告与两份审校报告未落盘/未进待提交集合；报告与审校落盘后终态复跑 `AC9 PASS`（`C1-C9-final.log`），AC1–AC8 与首跑逐字一致。
  5. **QA 报告终版字节变化**：报告写定后做两次 POSTWRITE-C9 整块复检，均 exit 0、AC1–AC9 全 PASS（`C1-C9-final-postwrite.log` / `C1-C9-final-postwrite-2.log`；终版 sha256 `9b70de4f…` 以 `-2.log` 头部为准）。
- 非阻塞遗留/观察：
  - 领域审校 N-1（L2 报告 `rule_comparison`/`to_confirm`/`unverifiable` 沿用 L0 冻结文本「未读取行情」，与首屏 L2 声明并存；REQ §4.2 有意冻结；建议后续版本在保 L0 字节兼容前提下调整 L2 措辞）；
  - 领域审校 N-2（`python3 -m` 下 `CsvOHLCVAdapter` 惰性导入的 `HistoryReviewError` 被 `__main__` 视为不同类而包装致 detail 降级，退出码 2 与 `ERROR: bad_ohlcv:` 前缀仍符合契约，库模式原样传播；建议后续统一模块导入或按 `code` 属性识别）；
  - 领域审校 N-3（dict 账本 `entry_time`/`exit_time` 非规范 UTC + 自定义适配器时 `_minutes_between` 抛裸 `ValueError`，继承 L0 既有口径；`CsvOHLCVAdapter` 下为 `bad_ohlcv`；建议后续在 L2 入口校验或包装为 `bad_ledger_data`）；
  - 合规审校 N-1（QA raw `EXTRA-first.log` 的 anyio 插件 pytest 告警段原样带入用户站点路径 10 行；原始日志证据、非公开交付物、不在 `scan_compliance` 范围，main 既有 Iteration 0–6 raw 日志有同类先例；QA 报告 §8 对该告警段的表述略不严谨；原样保留备案）；
  - 合规审校 N-2（既有/范围外文档字面量：`docs/development-plan.md` main 既有行、REQ §5.1 `FORBIDDEN_PATH_PATTERNS` 正则字面量、本迭代记录约束句在禁止语境列举 9 词等；非公开交付物/不在扫描范围）；
  - 合规审校 N-3（L0 冻结文本兼容说明，同领域 N-1）；
  - 合规审校 N-4（`files_scanned=145` 口径不含 `docs/testing|reviews|requirements|iterations` 证据目录，与 main 一致）；
  - 本迭代非发布迭代：不升版本、不动 `CHANGELOG` 已发布段、不打 tag；`CHANGELOG [Unreleased]` 已列入 L2 条目。

## 来源引用

- `docs/development-plan.md` v0.5 §2、§5 阶段四 Iteration 10、§10
- `CLAUDE.md` 项目约定（可溯源、体系隔离、不构成投资建议）
- `docs/requirements/REQ-20261229-10-history-review-l2.md` v1.2 §1–§8、§5.1 C1–C9（版本沿革 v1.0 → v1.1 → v1.2 见 §7）
- `docs/requirements/REQ-20261229-06-history-review.md` v1.0 §4–§6
- `docs/iterations/ITER-20261229-06-history-review.md`
- `docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md`、`docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md`
- `docs/testing/ITER-20261229-10-history-review-l2-test-plan.md`、`docs/testing/ITER-20261229-10-history-review-l2-test-report.md` 与 `-raw/` 6 份日志
- `knowledge/rules/a-plus-rubric.json`、`src/premise_distill/citations.py`
- 语料只读根 `$XINSHEN_CORPUS_DIR`

## 产物路径

- 修改（8）：
  - `src/premise_distill/review/history_review.py`（1,716 → 2,692 行 / 112,082 字节，sha256 `225e14211d275497…`；+1006/−30）
  - `src/premise_distill/review/__init__.py`（41 → 52 行 / 1,576 字节，sha256 `d2c4761690b32fe6…`；`__all__` 仍 6 名，惰性导出 `CsvOHLCVAdapter`/`visible_bars`/`OHLCVAdapter`）
  - `docs/usage/history-review.md`（214 → 392 行 / 56,633 字节，sha256 `aed379672c555fd3…`；7 旧 + 4 新 `##`）
  - `CHANGELOG.md`（108 行 / 30,109 字节，sha256 `177f20918cb2a013…`；`[Unreleased]` 增 L2 条目 +4 行，`[0.1.0]` 段不变）
  - `docs/evals/eval-report-v0.1.md`（231 行 / 16,637 字节，sha256 `2c034550cde9cd1f…`；3 处 `files_scanned` 138→145）
  - `evals/results/v0.1.0.json`（363 行 / 9,838 字节，sha256 `047304a3ca156180…`；与 main 深度 diff 仅 `suites.compliance.metrics.files_scanned` 138→145）
  - `tests/test_history_review.py`（1,354 行 / 54,469 字节，sha256 `70350c965b8b52d8…`；恰 3 行授权替换 +3/−3；顶层 `def test_` 31、pytest 50）
  - `docs/development-plan.md`（v0.4 → v0.5；333 行 / 59,875 字节，sha256 `2da459178986c8a8…`；记录用户确认与本地行情样例口径，注明原始行情不入库）
- 新增（19）：
  - `src/premise_distill/review/ohlcv.py`（305 行 / 11,997 字节，sha256 `8878a1bb583779e2…`）
  - `templates/history-review-l2.md`（84 行 / 1,596 字节，sha256 `e6fd30b3aad81945…`；25 占位符、11 `##` + 7 `###`）
  - `tests/test_history_review_l2.py`（2,167 行 / 94,029 字节，sha256 `d6abfbfc7301052f…`；30 顶层 `def test_` / 30 pytest 用例）
  - `tests/fixtures/synthetic/ohlcv_nq_synthetic.csv`（83 行 / 5,530 字节，sha256 `67deafa44d2e2f4d…`）
  - `tests/fixtures/synthetic/ohlcv_es_synthetic.csv`（63 行 / 3,632 字节，sha256 `a66297cb756e05dd…`）
  - `tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv`（34 行 / 2,248 字节，sha256 `56ddfab1b52c07d6…`）
  - `examples/reports/history-review-l2-sample.md`（233 行 / 23,075 字节，sha256 `ec3698f3c45e7df4…`）
  - `docs/requirements/REQ-20261229-10-history-review-l2.md`（v1.2，3,226 行 / 260,542 字节，sha256 `b39b4feb1725f96d…`；§5.1 检查块 2,661 行 / 138,730 字节，sha256 `2e120f0871a02641…`）
  - `docs/iterations/ITER-20261229-10-history-review-l2.md`（本文件）
  - QA 证据：`docs/testing/ITER-20261229-10-history-review-l2-test-plan.md`（187 行 / 32,780 字节，sha256 `25c23f611c8f3980…`）、`docs/testing/ITER-20261229-10-history-review-l2-test-report.md`（258 行 / 43,545 字节，sha256 `9b70de4f2e4c6ad7…`）、`docs/testing/ITER-20261229-10-history-review-l2-raw/` 6 日志——`C1-C9-first.log`（27 行 / 1,356 字节，sha256 `4bfa2a9e39550864…`，exit 1）、`EXTRA-first.log`（194 行 / 13,251 字节，sha256 `31e148d41be48c35…`）、`C1-C9-final.log`（22 行 / 1,159 字节，sha256 `d7b074b87e72c20d…`，exit 0）、`EXTRA-final.log`（194 行 / 13,251 字节，sha256 `e379e80e2d13befb…`）、`C1-C9-final-postwrite.log`（21 行 / 1,049 字节，sha256 `ee3284514a78ef36…`，exit 0）、`C1-C9-final-postwrite-2.log`（21 行 / 1,055 字节，sha256 `ec345e77a985b1f1…`，exit 0）
  - 审校证据：`docs/reviews/ITER-20261229-10-history-review-l2-domain-review.md`（87 行 / 17,550 字节，sha256 `0ee2a964377da001…`）、`docs/reviews/ITER-20261229-10-history-review-l2-compliance-review.md`（96 行 / 24,701 字节，sha256 `b559f167a10301fa…`）
- 不可变校验：`templates/history-review.md`（58 行，sha256 `a32476c8c9198ea0…`，无 diff）、`examples/reports/history-review-sample.md`（158 行，sha256 `8ed907f208a2678e…`，无 diff）、`knowledge/rules/a-plus-rubric.json` 无 diff。

## 交付后复核（2026-12-29，Leader 提交后）

- 分支提交（分支 `iter/ITER-20261229-10-history-review-l2`，基线 main `6ee2dcf`）：
  - `5fc96655e36037f5051308372fcff4f0e638ce30` — `feat(review): add history review L2 local OHLCV market analysis [ITER-20261229-10-history-review-l2]`（17 文件 / +7,664 行 / −109 行：引擎 2 文件 + `ohlcv.py`、L2 模板、L2 测试、3 fixtures、L2 样例、usage、CHANGELOG、eval artifact、eval 报告、development-plan v0.5、REQ v1.2、本迭代记录）。
  - `b846c866cee4d55122077b6e94779205fbf08aea` — `docs(iter): add QA and review evidence [ITER-20261229-10-history-review-l2]`（10 文件 / +1,107 行：QA 计划/报告、raw 6 日志、领域审校、合规审校）。
  - 作者/提交者均为 `vincent-Lvys <42958499+vincent-Lvys@users.noreply.github.com>`。
- 提交后在已提交工作区（`git status --short` 为空）复跑 REQ v1.2 §5.1 检查块（`/tmp/req10_check_leader.sh`，sha256 `2e120f08…`）：`EXIT=0`、AC1–AC9 全 PASS、末行 `ALL CHECKS PASS (AC1-AC9)`（输出 11 行 / 120 字节，sha256 `23d6acb293277aa7…`，与提交前 Leader 复跑输出哈希一致）。
- 结论：AC1–AC9 9/9 通过，可合并入 main。
- 合并：`git checkout main`（`main` = `6ee2dcf`，与 `origin/main` 一致）→ `git merge --no-ff iter/ITER-20261229-10-history-review-l2 -m "Merge branch 'iter/ITER-20261229-10-history-review-l2' into main [ITER-20261229-10-history-review-l2]"` → 合并提交 `592ac44e02cf26f2c21f606cad5be3fdb46857df`（27 文件 / +8,780 行 / −109 行；含 §1 表全部交付物 + REQ + 迭代记录 + QA/审校证据）。
- 合并后 main（`592ac44`，干净工作树）复跑 REQ v1.2 §5.1 检查块（同一 `/tmp/req10_check_leader.sh`，sha256 `2e120f08…`）：`EXIT=1`、`SOME CHECKS FAILED (RC=1)`，AC1–AC6、AC8、AC9 PASS，**AC7 FAIL errors=5**（`removed l2_not_supported lines < 2`、`removed --ohlcv lines < 1`、`added bad_ohlcv lines < 2`、`added --ohlcv lines < 1`、`artifact diff vs main must be exactly 1 (files_scanned): []: expected=1 actual=0`；输出 20 行 / sha256 `780fd77773044866…`）。
  - 原因：REQ v1.2 检查块 C7 以分支名 `main` 为 diff 基线（`git diff --unified=0 main -- tests/test_history_review.py`、`git show main:evals/results/v0.1.0.json`）；在迭代分支上 `main` 指基线 `6ee2dcf`，AC7 PASS；合并入 main 后 `main` 即合并提交本身，diff 为空，上述 5 条基线相关断言失败。其余 AC 在该状态下不受影响（AC1 的「未改动文件」、AC8 的 CHANGELOG `[0.1.0]` 比对与 `knowledge/` diff 均以「与 main 无差异」通过；AC7 的 pytest / eval / artifact 内容断言本身全部通过）。
  - 定性：冻结检查块「基线绑定分支名」的已知局限（REQ §5.1 说明其兼容「提交前」与「提交后（已提交到分支）」，未承诺合并入 main 后的复跑）；不属于交付物缺陷——AC7 的测试/artifact 断言在分支态已全部通过（QA `C1-C9-final.log` 与 Leader 提交后复跑 `EXIT=0`、`ALL CHECKS PASS (AC1-AC9)`）。参照 Iteration 9 的 REQ v1.5 修订（检查块基线固定为基线提交），后续如需在 main 上复跑检查块，可由需求/产品角色发 REQ 新版把基线固定为 `6ee2dcf`；本迭代不改已冻结的 REQ v1.2。
- main 推送与 CI：`git push origin main`（`6ee2dcf..ae6af25`；含分支提交 `5fc9665`/`b846c86`/`61b2b57`、合并提交 `592ac44` 与本记录提交 `ae6af25`）；main 上 CI run **52557437871**（push，head `ae6af25`，2026-12-29T15:54:13Z 触发，URL https://github.com/vincent-Lvys/premise-trading-distill/actions/runs/52557437871 ）结论 **success**：`Run pytest` `749 passed in 79.56s`；`Run full eval gate` `EVAL_ALL PASS suites=11 passed=429 failed=0`；`Clean clone demo and tests` `DEMO_CHECK PASS files=5`；仓库卫生扫描 `SCANNED_FILES 300`、`PROBLEMS 0`；历史扫描 `HISTORY_SCAN commits=42 blobs=350 blobs_skipped=2 paths=301 current_files=300 fingerprints=8494 fingerprint_hits=0 path_violations=0 email_violations=0 credential_violations=0 commit_message_violations=0` 与 `HISTORY_SCAN PASS`；gitleaks `32 commits scanned.`、`no leaks found`。
- 说明：本迭代为功能迭代（非发布迭代），不升版本、不打 tag、不建 Release；`CHANGELOG [Unreleased]` 已含 L2 条目。
