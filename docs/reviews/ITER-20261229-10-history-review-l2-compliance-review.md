# ITER-20261229-10-history-review-l2 引用 / 合规审校报告

- 审校角色：`compliance-review-iter10`（独立引用/合规审校，未参与本迭代任何需求、实现、模板、样例、测试、文档、评测或 QA 的编写；只写本报告；未执行任何 Git 写操作；未修改任何交付物或既有文件）
- 日期：2026-12-29 ｜ 分支：`iter/ITER-20261229-10-history-review-l2` ｜ 基线 main `6ee2dcf375058f26e6f43a696503cf9f500f7987` ｜ 审校时 HEAD：`6ee2dcf`（本迭代交付物为工作区 8 个已修改文件 + 新增未跟踪文件，尚未提交）
- 审校对象：REQ-20261229-10-history-review-l2 **v1.2 冻结**（3,226 行 / 260,542 字节 / sha256 `b39b4feb1725f96daeec63d58bd329a856442e9817c1caeaa23f41adf8c9a425`）冻结的 16 项交付物与 §4.8 引用/合规条款：`src/premise_distill/review/ohlcv.py`、`src/premise_distill/review/history_review.py`、`src/premise_distill/review/__init__.py`、`templates/history-review-l2.md`、`examples/reports/history-review-l2-sample.md`、`tests/test_history_review_l2.py`、`tests/test_history_review.py`（授权 3 处替换）、3 个合成 CSV fixtures、`docs/usage/history-review.md`、`CHANGELOG.md`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`docs/development-plan.md`（v0.5）、`docs/requirements/REQ-20261229-10-history-review-l2.md`、`docs/iterations/ITER-20261229-10-history-review-l2.md`；未改的 `templates/history-review.md`、`examples/reports/history-review-sample.md`；QA 证据 `docs/testing/ITER-20261229-10-history-review-l2-test-plan.md`、`-test-report.md`、`-raw/C1-C9-first.log`、`-raw/EXTRA-first.log`
- 语料环境：`XINSHEN_CORPUS_DIR` **未设置**（unset，未打印/探测任何仓库外语料目录）；引用核验按「结构 + 四字段精确子集」口径完成，不做语料回源；`knowledge/` 与 main 无 diff、rubric 与 main 字节相同（sha256 `02cdf9eca05d01d4462362b89296cac323a0f48447a7509991b61c7f3604b4e9`）
- 方法：独立编写并运行只读探针（仅写 `/tmp/comp10/`，`PYTHONDONTWRITEBYTECODE=1`）：`cite_probe.py`、`scan_all.py`、`pending_scan.py`、`render_probe.py`、`extra_probe.py`；独立运行 `evals/run_all.py` 与 `scan_compliance`；独立复跑 pytest；不采信构建自测、QA 日志或 Leader 预检的单独结论
- 边界声明：本审校不读取/复制任何仓库外真实行情或真实交割单；不复写禁用词、本机路径、邮箱或凭据字面量；全部合成数据核对仅使用仓库内 2030 年合成文件与 `tmp` 下临时输出

## 1. 引用复核（47/47 子集、L0≡L2、无新增/改写/编造）

- 独立探针 `/tmp/comp10/cite_probe.py`：对 `review_history("evals/seed/synthetic_ledger.csv")`（L0）与 `review_history(SEED, ohlcv=CsvOHLCVAdapter({NQ,ES,MNQ 三 fixtures}))`（L2）递归收集全部四字段引用对象与 `citations` 列表：
  - `rule_comparison`、`review_questions`、`next_checklist` 三个区块规范 JSON 与同输入 L0 **完全相同**（`True/True/True`）；
  - L0 引用实例 **47** 条、L2 引用实例 **47** 条，路径序列与取值逐项相等（`citation_paths_equal=True`、`citation_values_equal=True`）；去重后均为 **17** 条（`distinct_L2_citations=17`），L2 引用集合是 L0 的子集（`L2_subset_of_L0=True`）；
  - `knowledge/rules/a-plus-rubric.json` 独立解析：38 条 rule、**148** 条引用，全部恰含 `source_id/file/locator/quote` 四字段（`rubric_four_field_exact=True`）；L2 报告 47 条引用 **47/47** 为 rubric 既有 148 条的四字段精确成员（`L2_in_rubric_exact=47/47`，`bad=[]`），无新增、无改写、无编造 locator/quote；
  - 因 `XINSHEN_CORPUS_DIR` 未设置，未做语料回源；但 `git diff main --name-only -- knowledge` 为空、`src/premise_distill/citations.py` 无 diff、rubric sha256 与 `main` 相同，引用池本身未变；
  - `market_data` 递归键名检查：`citations`/`source_id`/`rule_id`/`quote` 命中 **0**（`market_data_forbidden_key_hits=[]`）；`market_data` 规范文本中对 `citations`/`source_id`/`rule_id`/`quote`/`locator` 五个词元均 **不出现**（`False×5`）；`market_data` 9 键中仅新增工程实现字段，每条 feature 均带 `not_rule_citation` 冻结文本，`label="engineering_implementation"`；
  - L2 样例 `examples/reports/history-review-l2-sample.md` 中的引用行（`  - 引用：` 与规则表「N 条」行）共 16 行，与 L0 样例 `examples/reports/history-review-sample.md` 的对应 16 行逐行相同（`sample_citation_lines_l2=16 l0=16 equal=True`）；
  - 全量 L2 报告顶层 21 键、`market_data.summary = 6/6/0/6/0/12/12/12`、`coverage` root `["ES","MNQ","NQ"]`、`missing_minutes` 最大 1、6 个特征 `as_of == exit_time`；L2 规范 JSON sha256 `564caed81e5b43b885012cf7c6df5a6bd666eb6fca99e26f41f4d3a9f01ed42c`（37,028 字节），L2 Markdown 233 行；L0 规范 JSON sha256 仍为 `1e4587b9…f7e43`、L0 Markdown sha256 仍为 `8ed907f2…f7605`（158 行）
- 结论：引用仍为 `knowledge/rules/a-plus-rubric.json` 既有条目四字段精确子集，未新增/改写/编造；`knowledge/`（含 rubric、`source_manifest.json`）无改动、无新增文件。

## 2. 公开合规扫描与评测 artifact

- `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite compliance` → `SUITE compliance ok=true passed=10 failed=0`，退出码 0。
- 直接调用 `evals.run_all.scan_compliance()`（只读）：`files_scanned=145`；10 类违规计数全部 **0**：`promise 0`、`direction 0`、`local_path 0`、`email 0`、`credential 0`、`new_file_literal 0`、`isolation 0`、`corpus_token 0`、`hash_only 0`、`disclaimer 0`；`total_violations=0`（≥ 120 阈值满足；138 → 145 与 7 个新增被扫描文件一致：`ohlcv.py`、L2 模板、L2 样例、L2 测试、3 个 CSV fixtures）。
- `evals/results/v0.1.0.json`（363 行 / 9,838 字节 / sha256 `047304a3ca156180cb4f81d2837df8641ace2101f04bac79bc19890749a56cbf`）与 `git show main:evals/results/v0.1.0.json` 独立深度 diff：**`diff_count=1`**，唯一差异 `/suites/compliance/metrics/files_scanned` 138 → 145；`ok=True`、`summary={passed:429, failed:0, suites_total:11, suites_passed:11, suites_failed:0}`；`record_review.metrics` 仍 `info_level="L0"`、`markdown_lines=158`、`market_data_read=False`；`determinism.metrics.pairs_checked=5` 且 5 对全 `True`、`byte_mismatches=0`、`local_path_hits=0`、`corpus_token_hits=0`；合规 11 个指标中除 `files_scanned=145` 外全 0。
- `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json` → `EVAL_CHECK PASS suites=11 suite=all`，退出码 0（独立复跑；未改写 artifact）。
- `docs/evals/eval-report-v0.1.md`：`files_scanned` 数字 **3 处均为 145**（L133 `files_scanned=145`、L149 `` `files_scanned` 145 ``、L170 `files_scanned=145`，原记号形式保持）；全文无 `138` 残留（`grep` 0 命中）；`git diff main` 仅这 3 行变化。

## 3. 禁用词、体系隔离与免责声明

- 独立扫描 20 个文件（7 个新增交付物 + 6 个修改交付物 + `docs/development-plan.md`、REQ、ITER、QA 计划/报告与 2 份 raw 日志）：
  - 9 个收益承诺类禁用词：按标记语境规则（同一或上下 1 行含禁止/不得/不构成/禁用等）正向使用 **0**；`tests/test_history_review_l2.py` 的 9 词表以字符串拼接构造（L174–L178），并用其断言 L2 渲染、模板、3 个 fixtures 与该测试源码自身 0 字面量命中（L2154–L2167）；
  - 8 个禁用行情方向词：**字面量零命中 0**，覆盖 `ohlcv.py`、`history_review.py`、`templates/history-review-l2.md`、`history-review-l2-sample.md`、`tests/test_history_review_l2.py`、`docs/usage/history-review.md`、`CHANGELOG.md`、`docs/evals/eval-report-v0.1.md`（注释/否定语境/测试均无字面量；测试表同样以拼接构造）；
  - 上述 20 文件中 `docs/development-plan.md` 既有行（main 已存在的 Iteration 6 计划行）以「不出现『…』类无依据描述」举例形式含 2 个方向词字面量，非本次改动行、非公开交付物、不在合规扫描范围（见 §8 N-2）；`docs/iterations/ITER-…md` 第 41 行在「不得出现…禁用词」的约束句内列出 9 词（禁止语境、非正向使用，见 §8 N-2）；
  - 体系隔离：20 个文件中出现 Keyshotvv / Trader 温温 / 通用 ICT 的仅 `docs/development-plan.md` 既有行（L193、L243、L276，均带「不混/不把…混入/不采用」标记）与 `docs/iterations/ITER-…md` L41（「不混用」标记）；L2 源码、模板、样例、usage、fixtures、测试中外部体系词命中 **0**；`history_review.py` / `ohlcv.py` 无其它体系指标或阈值；
  - 免责声明：L2 报告 `disclaimer` 含「仅供学习研究」「不构成投资建议」，与 L0 相同；L2 样例（L10、L233）、`templates/history-review-l2.md`（L84）、`docs/usage/history-review.md`、`ohlcv.py` 与 `history_review.py` 文档串、`docs/evals/eval-report-v0.1.md` 均含声明；`scan_compliance` 的 disclaimer 项 0 违规。
- 报告 JSON 与 Markdown 独立检查：不含 `2026-`、`/tmp`、`tests/`、`fixtures/`、`.csv`、WSL 挂载前缀、用户主目录前缀、macOS 用户目录前缀、Windows 盘符、语料目录 token；`market_data` 不含任何文件路径。

## 4. 隐私 / 仓库卫生 / 待提交集合

- 待提交集合（`git ls-files --cached --others --exclude-standard`）审校时点 **295** 文件（tracked 282 + 未跟踪 13；本报告落盘后 +1；领域审校报告由另一审校角色落盘）。
- 路径规则（C1 口径：`data/`、`.env`、`*.key/*.pem`、`id_rsa*`、`id_ed25519*`、`cookies*`、`credentials*`、`secrets?.json/yaml`、含 `token` 片段、媒体后缀、`.raw.txt`、`transcripts*/discord/notion/corpus/cleaned/` 目录段、`.sqlite/.db`、`@`、个人交割单文件名模式仅 `tests/fixtures/synthetic/` 豁免）：**0 违规**；`git ls-files -- data` 为 0（`data/` 未跟踪）；16 项交付物与 QA 证据均在待提交集合。
- 逐文件内容扫描（全量 295 文件，UTF-8 文本；无二进制异常）：非白名单邮箱 **0**、凭据/私钥/`xsec_token` 取值 **0**、非 UTF-8 **0**。
- 本迭代新增/修改交付物（7 新增 + 6 修改，共 13 文件）逐文件：本机路径片段 **0**、个人邮箱 **0**、凭据 **0**、语料目录 token **0**、`@` 仅见于测试的否定断言 `assert "@" not in text`（L1957）与引用 locator 的 `@char:` 片段（属既有 rubric 短引文本，非邮箱）；`ohlcv.py` 305 行、`history_review.py` 2692 行、`__init__.py` 52 行、L2 模板 84 行、L2 样例 233 行、L2 测试 2167 行均已扫描。
- 全量待提交集合命中的本机路径字面量分布在 48 个文件（172 行），均为 main 既有历史/范围外文档（`CLAUDE.md`、`.claude/agents/*`、`docs/archive/*`、既有 `docs/iterations|requirements|reviews|testing` 等）；其中属本迭代涉及文件的只有 2 个：`docs/development-plan.md`（仅 main 已有行，v0.5 新增行 `git diff main` 的 `+` 行 0 命中）与新增 QA 原始日志 `docs/testing/ITER-20261229-10-history-review-l2-raw/EXTRA-first.log`（见 §8 N-1，非交付物、不在合规扫描范围）。语料目录 token 在待提交集合 76 个文件中命中，本迭代涉及文件仅 `docs/development-plan.md`（main 已有行）与 REQ 第 858 行（§5.1 检查块内禁止路径段正则定义，非公开交付物；`XinShen`+`Trades` 连写在 REQ/ITER/plan 新增内容中 0 命中）。
- 语料/真实隐私：仓库与待提交集合无原始语料全文、完整文字稿、Discord/Notion 原文、课本全文、真实交割单或真实行情行。

## 5. 真实数据边界（合成 fixtures 与样例）

- 3 个合成 CSV fixtures 独立检查（纯 ASCII 解码通过、无 `@`、无本机路径、无语料 token、无 `2026-`、全部 `2030` 年）：
  - `ohlcv_nq_synthetic.csv`：83 行（1 表头 + **82** 数据行 ≤400），表头 `ts_event,open,high,low,close,volume`，时间戳 `YYYY-MM-DD HH:MM:SS+00:00`，窗口内缺口 3 处（每窗口 1 处），秒均 `00`；
  - `ohlcv_es_synthetic.csv`：63 行（1 + **62**），表头 `ts_event,open,high,low,close,volume`，时间戳 `YYYY-MM-DDTHH:MM:SSZ`，缺口 1 处；
  - `ohlcv_mnq_synthetic.csv`：34 行（1 + **33**），表头 `timestamp,open,high,low,close,volume`，时间戳 `YYYY-MM-DDTHH:MM:SS+00:00`，缺口 0 处；
  - 表头/时间戳格式与 REQ §4.6 冻结表逐项一致；数值为规则网格的合成占位值（NQ ~21500、ES ~5420、MNQ ~22000，OHLC 以 0.25/0.01 量级构造），非真实行情行；3 文件合计缺分钟 ≥1，与 `market_data` 中 `missing_minutes` 最大 1 一致；
- `examples/reports/history-review-l2-sample.md`：233 行（80–600）、以 `\n` 结尾、sha256 `ec3698f3c45e7df4b8b3e9076b675b5a5aa3e7a2cc36dcae610e07b7db4632ec`；由合成种子 + 3 个 fixtures 经真实 `review_history(..., ohlcv=CsvOHLCVAdapter(...))` + `render_history_markdown` 独立复算**逐字节相等**（`sample_bytes_equal_render=True`）；无 `2026-`；不含任何真实数据/本机路径/语料 token；首 20 行同时含 `信息级别`、`L2`、`已读取`、`不构成投资建议`、`engineering_implementation`；`docs/usage/history-review.md` 中 CSV 示例为 2030 年合成/格式示意（`2030-01-15 …`，价格 100.00–101.00 占位）。
- 说明：L2 样例/报告的 `rule_comparison`、`to_confirm`、`unverifiable` 区块仍含 L0 冻结文本的「未读取行情」「记录层（L0）」字样，而首屏、`info_level_notice`、`market_data_notice` 与 `market_data` 明确声明「已读取本地 OHLCV 行情（L2）」；这是 REQ §4.2 说明的刻意 L0 兼容语义（保证 13 个顶层字段与同输入 L0 逐字节相等），非「未启用行情层」现在时表述（见 §8 N-3）。
- 真实年份扫描：REQ、ITER 记录、`docs/development-plan.md` 中无 2020–2025 年日期（`grep` 0 命中）；`tests/test_history_review_l2.py` 除 3 处 `assert "2026-" not in …` 否定断言外无其它年份，数据年份为 2030（322 处）。

## 6. 文档与变更合规

- `docs/usage/history-review.md`：**392 行**（≥250）；7 个既有 `##` 标题按序保留（`## 用法`、`## 输入`、`## 报告结构`、`## L0 边界与无法验证项`、`## OHLCV 适配接口（v0.2）`、`## 限制`、`## 复现命令`）；4 个新 `##` 标题齐全且各出现 1 次（`## L2 用法（本地 OHLCV 行情）`、`## L2 输入：OHLCV CSV 与 CsvOHLCVAdapter`、`## L2 行情特征口径（engineering_implementation）`、`## L2 边界、限制与不可核项`）；26 个旧关键词 **0 缺失**、30 个新关键词 **0 缺失**；含 `l2_not_supported` 与「不再抛出」（L22、L148、L293 说明 `ohlcv` 非适配器/非 `None` 走 `bad_ohlcv`、`l2_not_supported` 仅历史/保留、不再抛出）；全文无「未启用 OHLCV 行情层」；无本机路径/邮箱/凭据/禁用词正向/方向词字面量；含「不构成投资建议」。
- `CHANGELOG.md`（108 行 / 30,109 字节 / sha256 `177f2091…`）：`## [Unreleased]` 在 `## [0.1.0] - 2026-12-29` 之前；`[Unreleased]` 含 `### Added` 的 L2 条目（含 `history-review`、`L2`、`CsvOHLCVAdapter`、`OHLCV`，写明「未发布」）、`### Changed` 保留 `- （暂无）`、不含 `ITER-`、无新版本标题；`[0.1.0]` 段与 `git show main:CHANGELOG.md` 的对应段**逐字节相同**（独立切片比较 `True`）；`git diff main` 仅 +4 行。
- `docs/development-plan.md`（v0.5，333 行）：`git diff main` 的 24 行改动均为 Iteration 10 范围/风险/用户确认记录，新增行独立扫描无本机路径、无语料 token、无禁用词字面量；新增内容记录「用户 2026-12-29 回复……确认启动历史复盘 L2」「用户已提供本地 NQ/ES 1 分钟行情 CSV 样例……原始行情文件只读、不入库；仓库只用合成 fixtures」（两处），即计划层记录了行情原始文件不入库的隐私边界。
- `templates/history-review-l2.md`：84 行；占位符去重恰 **25** 个（17 个 L0 + 8 个 L2；`{{disclaimer}}` 出现 2 次，共 26 处），无未知/缺失占位符；11 个 `##` + 7 个 `###` 标题数与冻结骨架一致；含「仅供学习研究，不构成投资建议」。
- 冻结的 L0 资产未改：`templates/history-review.md` sha256 `a32476c8c9198ea05e0f31d75e97f07a9de501ae24c2bf1365c075e64351c065`（58 行）、`examples/reports/history-review-sample.md` sha256 `8ed907f208a2678e09463ff9bee71b786edb924b6d5535a5cd7e7e0c1d7f7605`（158 行），与 REQ 冻结值一致。
- `tests/test_history_review.py` 相对 main 恰 3 处单行替换（2 处 `l2_not_supported` → `bad_ohlcv`，1 处 `--ohlcv` `not in` → `in`，删除/新增各 3 行），与授权一致；其余既有测试文件无改动。
- 未授权路径未改：`git diff main --name-only` 恰为 8 个已修改文件（`CHANGELOG.md`、`docs/development-plan.md`、`docs/evals/eval-report-v0.1.md`、`docs/usage/history-review.md`、`evals/results/v0.1.0.json`、`src/premise_distill/review/__init__.py`、`src/premise_distill/review/history_review.py`、`tests/test_history_review.py`）；`knowledge/`、`evals/seed/`、`evals/run_all.py`、`pyproject.toml`、`.github/workflows/ci.yml`、`src/premise_distill/review/entry_review.py`、`src/premise_distill/ledger/`、`skills/`、`scripts/` 均无 diff。
- L2 源码新增内容未引入新引用：`git diff main -- src/premise_distill/review/history_review.py` 的 `+` 行中无 rubric 式引文/locator（唯一疑似命中为 `ts[17:19]` 的切片表达式），无 `citation`/`source_id`/`rule_id`/`quote` 新增字段（仅冻结字段名 `not_rule_citation`）。

## 7. QA 证据复核（只读独立复跑）

- `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_repo_hygiene.py tests/test_email_scan.py` → **6 passed**, 0 failed, 0 skipped, 退出码 0（与 QA 报告 EXTRA-E2c 一致）。
- `… pytest -q -p no:cacheprovider tests/test_eval_full.py tests/test_release_docs.py` → **88 passed**, 0 failed, 0 skipped, 退出码 0（与 QA 报告 EXTRA-E2 合规相关面一致）。
- `… pytest -q -p no:cacheprovider tests/test_history_review_l2.py tests/test_history_review.py` → **80 passed**（L2 30 + L0 50）, 0 skipped, 退出码 0（额外复核）。
- QA 报告的合规结论（`files_scanned=145`、10 类违规全 0、16 个交付物独立扫描 0 命中、3 个 CSV 纯 ASCII、L2 样例/模板/fixtures 无 `2026-`、artifact 仅 `files_scanned` 138→145）与本次独立扫描结果**逐项一致**；QA 测试计划 187 行含 `AC1`，测试报告 240 行含「通过」与 `AC1`…`AC9`，raw 目录含 `C1-C9-first.log`（27 行）与 `EXTRA-first.log`（194 行）。
- 说明：QA 报告 §7 的终态复跑由 `qa-iter10` 在两位审校报告落盘后执行；本报告不代签 QA/Leader 结论，仅复核其合规相关数字与证据。

## 8. 非阻塞观察与建议

- **N-1（QA 原始日志的用户主目录路径，范围备案）**：`docs/testing/ITER-20261229-10-history-review-l2-raw/EXTRA-first.log` 保留的 5 次 pytest 运行 warnings summary 中原样出现用户站点路径（用户主目录前缀，共 10 行：L19–20、33–34、47–48、61–62、76–77），来源为 anyio pytest 插件的弃用告警输出，属 QA 子进程原始 stderr/stdout、非 QA 撰写内容；该文件属 `docs/testing/*-raw/` 原始日志证据（REQ 与 QA 报告要求「原始命令输出原样保存，不裁剪、不改写」），非 §2 / §4.8 列举的公开交付物、不在 `scan_compliance` 扫描范围，且 main 上既有 Iteration 0–6 的 raw 日志已存在同类输出先例，冻结 AC1–AC9 均不据此判违规。附带说明：QA 报告 §8「本报告与日志不写本机绝对路径」对该 raw 日志的告警段表述不够严谨（并非 QA 撰写所致）。建议（非阻塞）：终态复跑时 QA 可选择保留原样（与先例一致）或在提交前仅对该 warnings summary 段做脱敏并加注；本报告不复写该路径字面量。
- **N-2（既有/范围外文档的字面量，非本迭代交付物）**：① `docs/development-plan.md` 的 WSL 挂载前缀与语料目录 token 命中均为 main 既有行（v0.5 新增行 0 命中），该文件不在公开交付物与合规扫描范围；② `docs/requirements/REQ-20261229-10-history-review-l2.md` 第 858 行（§5.1 检查块内 `FORBIDDEN_PATH_PATTERNS` 正则）以字面量列出语料目录段名作为禁止路径模式，REQ 属冻结需求文档、不在扫描范围，`XinShen`+`Trades` 连写 token 在 REQ 中 0 命中；③ `docs/iterations/ITER-20261229-10-history-review-l2.md` 第 41 行在「不得出现……禁用词」的约束句内列出 9 个收益承诺词（禁止语境、非正向使用，按标记语境规则不构成违规），`docs/iterations/` 非公开交付物；④ `docs/development-plan.md` 既有 Iteration 6 计划行以「不出现『…』类无依据描述」的举例形式含 2 个方向词字面量，非本次改动、非 L2 报告/模板/样例/usage/源码/测试/fixtures。以上均建议维持现状或在后续迭代改为占位表述，不构成 AC/§4.8 违规。
- **N-3（L0 冻结文本兼容说明）**：L2 报告与样例的 `rule_comparison`/`to_confirm`/`unverifiable` 沿用 L0 冻结文本（含「未读取行情」「记录层（L0）」），与首屏/`info_level_notice`/`market_data_notice` 的「已读取本地 OHLCV 行情（L2）」并存；这是 REQ §4.2 明示的刻意兼容语义（保障与 L0 逐字节相等），`docs/usage/history-review.md` 无「未启用 OHLCV 行情层」现在时表述，非合规问题。
- **N-4（`files_scanned` 计数口径）**：`files_scanned=145` 仅统计 `scan_compliance` 的公开目录（`src`、`templates`、`tests`、`examples`、`evals/results`、`docs/usage`、`docs/evals`、`CHANGELOG.md` 等），不因新增 `docs/testing/`、`docs/reviews/`、`docs/requirements/`、`docs/iterations/` 证据文件而变化；该口径与 main 一致。

## 9. 审校意见摘要

- 引用：L2 报告 47 条引用实例 / 17 条去重，`rule_comparison`/`review_questions`/`next_checklist` 与同输入 L0 完全相同，47/47 为 `knowledge/rules/a-plus-rubric.json` 既有 148 条引用的四字段精确子集；`market_data` 无 `citations`/`source_id`/`rule_id`/`quote` 键；`knowledge/` 与 rubric 无 diff（`XINSHEN_CORPUS_DIR` 未设置，按结构/子集核验）。
- 合规扫描：`--suite compliance` 10/10 通过、`scan_compliance` `files_scanned=145`、10 类违规全 0；artifact 与 main 深度 diff 仅 `files_scanned` 138→145；评测报告 3 处 145、无 138 残留；`--suite all --check` 通过。
- 禁用词与声明：9 个收益承诺词正向使用 0（词表在测试中拼接构造）、8 个方向词字面量 0；体系隔离 0 违规；报告/样例/模板/usage/eval 报告均含「仅供学习研究，不构成投资建议」；L2 报告 JSON/MD 无 `2026-`、无路径、无语料 token。
- 隐私与真实数据：待提交集合 295 文件路径规则 0 违规、非白名单邮箱 0、凭据 0；13 个新增/修改交付物本机路径/邮箱/凭据/语料 token 均 0；fixtures 为纯 ASCII、2030 年、82/62/33 数据行、表头与时间戳格式符合 §4.6；L2 样例由合成种子 + fixtures 生成且与渲染逐字节一致（sha256 `ec3698f3…`）；无真实行情行/真实交割单。
- 文档与变更：usage 392 行、7+4 个二级标题、26+30 个关键词齐备、写明 `l2_not_supported` 不再抛出、无「未启用 OHLCV 行情层」；CHANGELOG `[Unreleased]` 合规且 `[0.1.0]` 与 main 逐字节相同、无 `ITER-`；计划 v0.5 记录用户确认与行情原始文件不入库；L0 模板/样例 sha256 与冻结值一致。
- QA 证据：独立复跑 `tests/test_repo_hygiene.py tests/test_email_scan.py` 6 passed、`tests/test_eval_full.py tests/test_release_docs.py` 88 passed、L2+L0 历史复盘测试 80 passed；QA 合规结论与独立扫描一致。
- 审校操作声明：未执行任何 Git 写操作；除本报告外未创建/修改任何文件；未读取/复制仓库外真实行情或真实交割单；独立探针仅写 `/tmp/comp10/`。

最终结论：通过；驳回：0（阻塞项 0 条）
