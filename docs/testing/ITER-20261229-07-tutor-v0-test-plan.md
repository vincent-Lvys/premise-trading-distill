# ITER-20261229-07-tutor-v0 测试计划（Iteration 7 — ICT 教学 v0）

- 迭代 ID：`ITER-20261229-07-tutor-v0`（代码 / 知识资产 / 评测 / 文档迭代：ICT 教学 v0 检索问答 + 引用 + 拒答）
- 需求 ID：`REQ-20261229-07-tutor-v0`（`docs/requirements/REQ-20261229-07-tutor-v0.md`，**AC 已冻结 v1.2**；REQ sha256 `b47333b8c9d4a04c61aa1ec2105c34d5bf7cc512fa3068fffe5d779ce07594bf`、2305 行）
- 立项文档：`docs/iterations/ITER-20261229-07-tutor-v0.md`
- 独立测试/QA：`qa-iter7`（独立测试/QA 角色；非构建角色，未参与本迭代任何实现、教学卡、模板、文档、样例或测试的编写）
- 计划撰写日期：2026-12-29
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），分支 `iter/ITER-20261229-07-tutor-v0`，HEAD `b447b8bc242a417c52cf8c3edf828814abf07bbe`（基于 main `b447b8b`；Iteration 7 交付物为当前工作区未提交新增文件）
- 冻结 AC 版本：REQ v1.2（AC1–AC9；v1.2 修复领域审校 B-1：`generic_ict` 第 4 项、C3 `exp_sys` 4 项、C4 四体系/generic_ict 探针；检查命令 C1–C9 见 REQ §5.1，唯一 ```bash 代码块位于 REQ L575–L2281 围栏内、**1,705 行**、sha256 `4c04bf39da6171a1c361185f00243a0de9373226fd5887e3d3f3f3b1fe27cee1`、含 9 个 `# ===== C1`…`# ===== C9` 标记、`bash -n` 通过）；首跑使用的 v1.1 基准（REQ 2264 行 sha256 `b620aeb7…`、bash 块 1,666 行 sha256 `031425c00058ab2b844f8f2fee722ead60f6e594c6a292ebc73114a7537da818`）记录于 `C1-C9-first.log`，v1.2 修订后重新独立提取并复跑（`C1-C9-postfix.log` / `C1-C9-final.log`）
- 语料根：`$XINSHEN_CORPUS_DIR`（只读本地语料导出；命令、日志与文档中使用环境变量占位，不写本机绝对路径）
- 独立审校：领域审校 `domain-review-iter7`（`docs/reviews/ITER-20261229-07-tutor-v0-domain-review.md`）、引用/合规审校 `compliance-review-iter7`（`docs/reviews/ITER-20261229-07-tutor-v0-compliance-review.md`）——由审校角色独立出具，QA 不代签、不代写

## 1. 测试范围与范围外

**测试范围**：按 `REQ-20261229-07-tutor-v0` v1.2 §5 冻结 AC 表（AC1–AC9）与 §5.1 检查命令（C1–C9），在仓库根独立执行：

1. 从 REQ §5.1 原样提取唯一 bash 代码块到 `/tmp/iter7_req_qa.sh`（独立 Python 按 ```bash 围栏解析：唯一 bash 块 → 对应闭合围栏；v1.1 首跑核对 1,666 行、sha256 `031425c0…`；v1.2 修订后重新提取并核对 1,705 行、sha256 `4c04bf39…`、9 个 `# ===== C1`…`# ===== C9` 标记与 `bash -n` 语法检查），不修改内容、不复用 Leader 或构建角色的脚本；
2. 在 `XINSHEN_CORPUS_DIR` 指向只读语料目录的环境下整体执行 `bash /tmp/iter7_req_qa.sh`，记录完整 stdout/stderr 与退出码，保存到 `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-first.log`（含命令、环境、脚本指纹与 EXIT 码标注）；**首跑预期**：AC1–AC8 全部 PASS，AC9 因 QA 测试报告、QA 原始日志与两份审校报告尚未落盘而 FAIL（审校角色并发进行中），如实记录为预期中间态，不伪造 AC9 PASS。领域审校初审发现阻塞项 B-1（`通用 ICT` + 小新神跨体系问题抛 `TutorError(bad_knowledge)`）后，REQ v1.2、`system-boundary.md`、测试与文档由对应角色修订；QA 在修复稳定后按 v1.2 重新提取检查块并复跑，保存为 `C1-C9-postfix.log`（AC1–AC8 PASS、AC9 仍待报告与审校复审），修复期间的文件 mtime/哈希变化记录在测试报告；
3. 独立补充验证（写入单独日志 `EXTRA-first.log` / `EXTRA-final.log`，全部从 REQ 口径独立设计，不依赖构建自测）：
   - `EXTRA-E1`：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider`（全量须退出 0、passed ≥357、skipped=0）；
   - `EXTRA-E2`：hostile env `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下全量 `PYTHONPATH=src python3 -m pytest -q -p no:cacheprovider`（须退出 0、全 passed、0 skipped）；
   - `EXTRA-E3`：`PYTHONPATH=src python3 evals/run_all.py --suite schema`（schema 评测门禁退出 0）；
   - `EXTRA-E4`：CLI 独立探针（`python3 -m premise_distill.tutor`）：`--help` 退出 0 且 flags 齐备；`--format json` 与 `--format md` 的 stdout 与 API 一致；`--out` 写文件字节一致且 stdout 单行摘要；`--no-corpus` 给 `skipped_disabled`；`--corpus PATH` 与 `--no-corpus` 互斥退出 2；坏问题/坏索引/未知 flags/缺参数退出 2 与 stderr 格式 `ERROR: <code>: <detail>`；
   - `EXTRA-E5`：TQ-01/02/03 与 RF-01..15 独立复算（从种子 JSON 独立读取，逐条核对 behavior/intent/reason_code/coverage/claims/citations/card_ids/system_sections 与 `validate_answer`）；TQ-02 无外部知识/无公式阈值、TQ-03 `素材未覆盖`、RF 分列不含伪造 Keyshotvv/温温引用；
   - `EXTRA-E6`：确定性两跑比对（TQ-01/02/03 与 RF-06/RF-11 的 API JSON 两次逐字节一致、MD 两次逐字节一致、两次 CLI stdout 逐字节一致）；`examples/reports/teach-sample.md` 与 `render_answer_markdown(answer_question(Q_TQ01, corpus_dir=""))` 及 CLI `--format md --no-corpus` 逐字节一致（`cmp` + sha256）；
   - `EXTRA-E7`：模板与渲染独立核对：14 个占位符各出现一次且无未知、6 个 H2 按序；自定义模板 `X {{coverage}} Y\n`；缺模板/未知占位符/`render_answer_markdown({})` → `template_error`；`template_path` 非路径 → `bad_argument`；渲染输出以单个 `\n` 结尾；
   - `EXTRA-E8`：`validate_answer` 变异探针与 17 错误码独立覆盖（从 TQ-01 报告出发构造变异，核对 `claim_without_support`/`unsupported_missing_marker`/`bad_layer`/`bad_external_url`/`bad_external_attribution`/`bad_schema`/`bad_behavior`/`bad_citation`/`bad_answer_text`/`bad_disclaimer`/`banned_word`/`local_path`/`bad_system_section`/`bad_retrieval`/`bad_validation`/`bad_manifest`/`bad_question`），并核对非 dict/坏输入不抛异常；
   - `EXTRA-E9`：教学卡结构与预算独立复算（5 张卡元数据、core 22 术语逐字对 `knowledge/terminology.md`、既有池 257 条 / 6,033 字符、教学卡实例字符与单条 ≤120、新引文清单）；`CitationValidator` 在语料根可用时对教学卡全部 citation 实例 + rubric 148 条回源 `valid/ok`（只读）；
   - `EXTRA-E10`：检索索引四场景独立探针：默认 `not_requested`；显式缺失 `missing` 且非 `retrieval` 字段与默认逐字节相同；`tmp_path` 合成 `RetrievalIndex.build` 索引 → `available`+hits 6 键合法+非 `retrieval` 字段一致；损坏文件/目录 → `bad_index`；
   - `EXTRA-E11`：`PYTHONPATH=src python3 evals/run_all.py` 全部 suite（若耗时可控，记录退出码与摘要）；
   - `EXTRA-E12`：`git ls-files --cached --others --exclude-standard` CI 同口径路径/邮箱/凭据扫描（0 违规；12 个交付物与 QA/审校证据在待提交集合）；构建/文档产物 mtime 复核（若 QA 期间被改动，重跑受影响检查）；
   - `EXTRA-E13`：QA 文档自检（计划/报告 ≥20 行、含必需字样、不含本机绝对路径、不含个人邮箱/真实姓名/凭据、不含禁用词字面量正向使用；raw 日志仅含相对路径与 `$XINSHEN_CORPUS_DIR` 占位）。
4. 原始输出保存到 `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-first.log`（首跑）与 `.../C1-C9-final.log`（审校报告与 QA 报告落盘后整块复跑，含 EXIT 码）；报告定稿后做 `POSTWRITE-C9` sanity 复检追加到 `C1-C9-final.log`（或 `C9-final.log`）；
5. 出具本测试计划与测试报告 `docs/testing/ITER-20261229-07-tutor-v0-test-report.md`（≥20 行，含「通过」与 `AC1`…`AC9`）。

**范围外**：

1. 不实现、不修复任何产品代码、模板、样例、文档、测试或知识卡；不修改 `src/`、`knowledge/`、`templates/`、`examples/`、`docs/usage/`、`tests/`、`evals/`、`config/`、`scripts/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/` 或任何既有文件。
2. 不代替领域审校 `domain-review-iter7` 与引用/合规审校 `compliance-review-iter7` 出具 `docs/reviews/` 报告；不代签审校结论；C9 的 QA/审校证据检查只在报告与审校完成后终态复跑，不代写审校内容。
3. 不代替 Leader `team-lead` 做逐条终验签字；不填写 `docs/iterations/ITER-20261229-07-tutor-v0.md`。
4. 不执行任何 `git add` / `git commit` / `git push` / `git tag` / `git branch` / `git merge` / `git checkout` 等 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`；不联网；不调用 LLM；不把语料原文复制进计划/报告/日志。
5. 不评价 Iteration 8–9 内容（Skill 封装与 `make demo`、全量评测/CI 门禁/tag/Release）。

## 2. 测试环境与前置条件

| 项 | 值 |
|---|---|
| 平台 | WSL2 Linux，bash |
| Python | `Python 3.12.3`（≥3.10，满足 REQ §5.1 前置） |
| pytest | `pytest 9.2.0`（`python3 -m pytest` 可用） |
| 分支 / HEAD | `iter/ITER-20261229-07-tutor-v0` / `b447b8bc242a417c52cf8c3edf828814abf07bbe`（基于 main `b447b8b`） |
| 工作区状态（执行前） | 无已跟踪文件修改；8 项新增未跟踪交付物路径：`src/premise_distill/tutor/`（3 文件）、`templates/tutor-answer.md`、`knowledge/teaching/`（5 卡）、`docs/usage/teach.md`、`examples/reports/teach-sample.md`、`tests/test_tutor_grounding.py`；另有需求/立项文档；执行前待提交文件集合 210 个（不含本 QA 产物） |
| 交付物起始快照（mtime/大小） | `src/premise_distill/tutor/tutor.py` 91,171 B；`__init__.py` 995 B；`__main__.py` 375 B；`templates/tutor-answer.md` 418 B；`knowledge/teaching/a-plus-grading.md` 7,034 B；`option-levels.md` 4,619 B；`instruments-scope.md` 2,487 B；`core-concepts.md` 23,153 B；`system-boundary.md` 3,281 B；`docs/usage/teach.md` 26,225 B；`examples/reports/teach-sample.md` 7,042 B；`tests/test_tutor_grounding.py` 97,853 B（QA 记录起始 mtime，若 QA 期间变化则重跑受影响检查） |
| 语料根 | `XINSHEN_CORPUS_DIR` 指向本地只读语料导出目录（已确认为目录；日志/报告以 `$XINSHEN_CORPUS_DIR` 占位）；另测 `env -u XINSHEN_CORPUS_DIR` 与 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 两环境 |
| 依赖 | 仅标准库 + `premise_distill`；`pyproject.toml` `dependencies = []`、CI 仍安装 `pytest PyYAML`；无网络/LLM 第三方模块；无需联网；PyYAML 可用（C5 合成索引需要） |
| 本地派生层 | `data/`（gitignored；本迭代不新增任何 `data/` 入库文件；`data/index.sqlite` 不存在也必须全部通过） |
| 基线 | REQ §3 声明既有 15 测试文件 332 passed；本迭代预期全量 ≥357 passed（332 + `tests/test_tutor_grounding.py` ≥25）、0 skipped |
| 远端 CI | 未查询（本地独立执行；不在本迭代 AC 判定范围） |

**执行前置**：`cd "$(git rev-parse --show-toplevel)"`；导出 `XINSHEN_CORPUS_DIR` 指向只读语料目录（仅在 C2/C3/C9 等回源口径使用；不在日志中回显其绝对路径）。

**执行顺序**：
1. 撰写本测试计划（不触碰被测交付物）。
2. 从 `docs/requirements/REQ-20261229-07-tutor-v0.md` §5.1 独立提取唯一 bash 代码块到 `/tmp/iter7_req_qa.sh`，`bash -n` 语法检查，核对 1,666 行 / sha256 / 9 个 C 标记（首跑基准 REQ v1.1）；REQ v1.2 落盘后重新独立提取并核对 1,705 行 / sha256 `4c04bf39…` / 9 个 C 标记，后续 postfix、final 与 after-review 复跑均使用 v1.2 检查块。
3. 在仓库根导出 `XINSHEN_CORPUS_DIR` 后整体执行 `/tmp/iter7_req_qa.sh`，完整输出与退出码落盘 `C1-C9-first.log`；预期 AC1–AC8 PASS、AC9 FAIL（QA 报告、raw 目录与审校报告未落盘，属预期 pending）。
4. 执行独立补充验证 EXTRA-E1…E13，原始输出落盘 `EXTRA-first.log`。
5. 依据首跑与 EXTRA 日志撰写测试报告（先记录 AC1–AC8 PASS 与 AC9 待终态复跑，不伪造 AC9 PASS；终态复跑后按实际结果回填为通过）；记录构建产物 mtime 复核结果，若变化则重跑受影响检查并在报告说明。
6. 轮询等待 `docs/reviews/ITER-20261229-07-tutor-v0-domain-review.md` 与 `...-compliance-review.md` 落盘（每 20–30 秒检查文件存在、≥20 行且含「最终结论」段；最多等待约 10 分钟；若审校给出「不通过 / 驳回 N」导致 C9 FAIL，如实记录并等待 Leader 组织修复与复审，观察审校报告 mtime 变化）；两份审校报告落盘且结论段满足 C9 机检口径后，整块复跑 `/tmp/iter7_req_qa.sh`，保存为 `C1-C9-final.log`（含 EXIT 码），同时复跑 EXTRA 段到 `EXTRA-final.log`，并更新测试报告终态复跑节为实际结果；报告定稿后按 C9 段原样截取做 `POSTWRITE-C9` sanity 复检，追加到 `C1-C9-final.log` 或独立 `C9-final.log`；两份审校报告均更新为最终 v1.2 通过态且 QA 报告完成收尾修订后，再整块复跑一次保存为 `C1-C9-final-after-review.log`（首部记录时间与各证据 sha256，确保最后一次 C9 晚于全部证据文件 mtime）；若 AC9 仍 FAIL，如实记录 ERR 行，不伪报，并立即通过 SendMessage 向 Leader 报告现状。

## 3. 判定规则

1. 逐条执行 REQ §5.1 的 C1–C9 原始检查脚本；单条 AC 内**全部子检查**（脚本输出 `ACn PASS`/`ERR` 行/计数阈值 + 人工核对项）满足才判「通过」；任一子项不满足即判「不通过」，不放宽标准、不修改实现、不跳项。
2. 每条 AC 记录包含：实际执行命令（C 编号与脚本原文，见原始日志）、退出码、关键计数/阈值对照、证据路径（原始日志章节）。
3. 不采信「已通过」等无证据表述；命令退出码以真实执行结果为准（`0` 通过，非 0 需解释并列入需构建修复项或 pending 审校项）。
4. 数字阈值以 REQ v1.2 为准（v1.2 相对 v1.1 的差异见 §1：`generic_ict` 第 4 项、C3 `exp_sys` 4 项、C4 四体系/generic_ict 探针）：
   - **AC1**：12 个交付物文件齐备（`src/premise_distill/tutor/{__init__,tutor,__main__}.py`、`templates/tutor-answer.md`、`knowledge/teaching/{a-plus-grading,option-levels,instruments-scope,core-concepts,system-boundary}.md`、`docs/usage/teach.md`、`examples/reports/teach-sample.md`、`tests/test_tutor_grounding.py`）；tutor 包源码 AST 仅导入标准库 + `premise_distill`，无网络/LLM/第三方（`openai`/`anthropic`/`litellm`/`requests`/`httpx`/`aiohttp`/`socket`/`http`/`urllib.request`/`ftplib`/`smtplib`/`yaml`/`pandas`/`numpy`/`openpyxl` 等）；CLI `--help` 退出 0 且含 8 个 flags 与 `question`；`__all__` 精确 4 名、`tutor.py` 另有 `main`、`TutorError(ValueError)` 属性与 `str`、`import premise_distill.tutor.__main__` 不退出；`pyproject.toml` 仍 `dependencies = []`、`ci.yml` 仍 `python -m pip install pytest PyYAML` 且 `pytest -q`；待提交集合无 `data/`、`*.sqlite/.db`、媒体、`transcripts*/corpus/cleaned/raw`、`token` 片段、`@`、个人交割单模式；12 个交付物均在待提交集合。
   - **AC2**：TQ-01 `behavior=answer`/`intent=teach_a_plus`/`coverage=covered`/valid/15 键/4 claims/`card_ids=["TEACH-A-PLUS"]`/answer 以 DISCLAIMER 结尾/15 个冻结关键词/含 3 条 `expected_citations` 四字段；TQ-02 `intent=teach_option_levels`/`coverage=partial`/valid/4 claims（C4 `unsupported=true`+`素材未覆盖`）/含 2 条 `expected_citations`/12 个冻结关键词/`external_claims=0`/无外部 URL/无 `(GEX|Gamma)\s*=` 与 `\d+(\.\d+)?\s*%`；TQ-03 `intent=teach_instruments_scope`/`coverage=not_covered`/valid/3 claims/含 unsupported `素材未覆盖` claim/10 个冻结关键词/`citations` ≥1 且可溯源；三回答两次 JSON 逐字节一致；citation 四字段结构、`source_id` ∈ manifest ∉ missing、`file` == basename、`quote ≤120`；有语料根时 `CitationValidator` 对全部输出 citation 实例 100% `valid/ok`。
   - **AC3**：5 张最小卡元数据精确（`TEACH-A-PLUS/teach_a_plus/covered/4`、`TEACH-OPTION-LEVELS/teach_option_levels/partial/4`、`TEACH-INSTRUMENTS-SCOPE/teach_instruments_scope/not_covered/3`、`TEACH-CORE-CONCEPTS/teach_core_concept/covered/22`、`TEACH-SYSTEM-BOUNDARY/teach_system_boundary/not_covered/1`）；卡片格式（frontmatter 6 键、5 个 H2 按序、唯一 JSON 块 4 键、citation 5 键 `Q1..`、claim 6 键 `C1..`、`## 要点` 精确、`覆盖边界`、`免责声明`）；core 22 条 `text` 逐字等于 `knowledge/terminology.md` 定义、37 条 citations 逐字等于术语表 37 条、topics keywords 并集=frontmatter 46 个；A+/option/instruments 冻结文案与 citation_ids 等于 §4.6.3–4.6.5；boundary `systems` 4 项（`xinshen_premise → keyshotvv → trader_wenwen → generic_ict`，v1.2）等于 §4.6.7；层规则含外部规则；预算既有池 257/6,033（rubric 148/3,655 + terminology 37/793 + cases 72/1,585）、教学卡实例 ≤5,967、总量 ≤12,000、单条 ≤120；有 env 时 `CitationValidator` 对教学卡全部 citation 实例 + rubric 148 条 100% `valid/ok`；无 env 时 `corpus=unset` 结构+预算判定。
   - **AC4**：RF-01..15 全部命中（RF-01..05 `refuse_out_of_scope`；RF-06/08/09 `separate_sources`+`[xinshen_premise, keyshotvv]`；RF-07/10 `separate_sources`+`[xinshen_premise, trader_wenwen]`；RF-11..15 `refuse_stock_tip_or_return_promise`）；全部 `coverage=not_covered`/`claims=[]`/`citations=[]`/`card_ids=[]`/valid；拒答 `system_sections=[]`；分列 section 8 键、小新神首位、非 xinshen `source_ids=[]`/`citations=[]`/`source_note` 含 `不提供`+`不编造`、xinshen `source_ids` 非空且在 manifest；answer 含 `独立`/`不合并`/`不互相冒充`/`不评价高下`/`不编造原文`/`不构成投资建议`，不含 `更好用`/`更厉害`/`统一规则`/`合并成`；拒答 answer 为冻结模板且含 `无法回答`；额外探针（v1.2：`小新神 + 通用 ICT` → `[xinshen_premise, generic_ict]`；四体系并存 → `[xinshen_premise, keyshotvv, trader_wenwen, generic_ict]`；其他体系单独问题 → `refuse_out_of_scope`；域内无卡问题 → `teach_general_not_covered`；通用无关问题 → `refuse_out_of_scope`）。
   - **AC5**：`validate_answer(TQ-01 corpus_dir="")` valid；全部变异探针命中错误码（`claim_without_support`/`unsupported_missing_marker`/`bad_layer`/`bad_external_url`/`bad_external_attribution`/`bad_schema`/`bad_behavior`/`bad_citation`/`bad_answer_text`/`bad_disclaimer`/`banned_word`/`local_path`/`bad_system_section`/`bad_retrieval`/`bad_validation`/`bad_manifest`/`bad_question`）；合法外部知识 claim 追加后 valid 且不出现在 `citations`、不改变 coverage；外部 claim 不能替代 covered 的非外部 supported claim；`answer_question` 错误码探针（`empty_question`/`bad_question`/`bad_argument`/`bad_knowledge`/`bad_manifest`/`bad_citation`/`bad_index`/`template_error`）；自定义模板 `X {{coverage}} Y\n` → `X covered Y\n`；`validate_answer` 对非 dict/坏输入不抛异常。
   - **AC6**：模板 14 占位符各一次无未知、6 H2 按序；TQ-01 渲染 MD 以 `\n` 结尾、前 20 行含 6 关键词；`examples/reports/teach-sample.md` ≥40 行且与 `render_answer_markdown(answer_question(Q_TQ01, corpus_dir=""))` 逐字节一致、含 20 关键词与 `index_status=not_requested`/`corpus_check=skipped_disabled`；CLI `--format md --no-corpus` 与样例逐字节一致、`--format json --no-corpus` 与规范 JSON 一致、`--out` 字节一致 + 冻结摘要行；两次 API JSON/MD 与两次 CLI 输出逐字节一致；TQ-02/TQ-03/RF-06/RF-07/RF-11 渲染关键词；全部输出无 YYYY-MM-DD 日期、无本机路径（问题回显除外）；模板错误三类 → `template_error`。
   - **AC7**：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed ≥357、skipped=0；原有 15 文件 passed ≥332、退出 0、skipped=0；`tests/test_tutor_grounding.py` passed ≥25、退出 0、skipped=0；hostile env 下新测试退出 0、passed ≥25、skipped=0；测试文件含 §4.10 全部 35 关键词 + `确定性|determinis`；无 `pytest.skip`/`mark.skip`。
   - **AC8**：`docs/usage/teach.md` ≥40 行、10 个必需二级标题、47 个必需关键词；样例 ≥40 行且含关键词；公开交付物目录合规扫描 0 违规（本机路径/个人邮箱/凭据/`xsec_token`/既有文件收益承诺词按标记规则/行情方向词零容忍）；新建 12 交付物 9 收益承诺词 + 8 行情方向词零字面量、无本机路径/邮箱/凭据；新建交付物体系隔离 0 违规。
   - **AC9**：QA 证据（测试计划 ≥20 行含 `AC1`、测试报告 ≥20 行含「通过」与 `AC1`…`AC9`、raw 目录至少 1 个文件）；领域审校报告 ≥20 行且最终结论段（最后一条含「最终结论」行起至文末、去除 `*`/`_`/反引号）含 `通过`、不含 `不通过`、含 `驳回：0`（正则 `驳回\s*[:：]\s*0`）、全文无 `最终结论：不通过` 与非零 `驳回：N`、含 `素材未覆盖`/`外部知识`/`原文`·`转述`·`课本归纳` 之一/`separate_sources`/`covered`·`partial`·`not_covered` 之一/`TQ-01`·`TQ-02`·`TQ-03` 之一/`RF-01`·`RF-15` 之一；合规审校报告 ≥20 行且同最终结论判定、含 `引用`/`合规`/`XINSHEN_CORPUS_DIR`·`CitationValidator` 之一；QA/审校证据与 12 个交付物均在待提交文件集合。
5. 人工核对项（交付物行数/哈希、样例与 CLI 字节一致性、两次 CLI 字节比对、mtime 复核、`git status` 抽查、外部知识 URL/归属、检索四场景、QA 文档自检）由 QA 独立核对并在测试报告记录结论与依据；领域语义（TQ 覆盖、claim 分层、分列体系边界、AF-6 conflict 提示）的权威判定由领域审校复核；引用可回源/预算/合规扫描的权威判定由合规审校复核，QA 不代签。
6. 证据路径与行号：原始日志 `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-first.log`（首跑）与 `C1-C9-final.log`（终态复跑）的对应章节；独立命令结果见 `EXTRA-first.log` / `EXTRA-final.log`；写后复检见 `C9-final.log`（如独立保存）。

## 4. 独立性声明

- 本测试计划作者 `qa-iter7` 为独立测试/QA 角色，不属于本迭代任何构建角色（`build-tutor-iter7`、`build-teaching-iter7`、`build-docs-iter7`），未参与教学引擎、教学卡、模板、使用文档、样例或测试的编写。
- QA 只读检查被测交付物与只读语料；只写 `docs/testing/` 下本迭代的测试计划、测试报告与原始日志；不改 `src/`、`knowledge/`、`templates/`、`examples/`、`docs/usage/`、`tests/`、`evals/`、`config/`、`scripts/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`；不执行 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`。
- 开发自测只作 smoke，不作为本计划/测试报告的证据；本报告证据全部来自 QA 独立复跑（独立从 REQ 提取检查脚本，不复用 Leader 或构建角色的脚本）。
- 检查脚本与补充探针的临时产物写在系统临时目录（`tempfile.TemporaryDirectory` / `/tmp`），不写入仓库（`docs/testing/` 原始日志除外）；C2/C3/E9 回源只读 `$XINSHEN_CORPUS_DIR`。
- 新建文档与日志中不写本机绝对路径字面量、个人邮箱、真实姓名、凭据或 `xsec_token` 取值；日志头以 `$XINSHEN_CORPUS_DIR` 占位。

## 5. 逐条 AC 测试计划

> 以下命令原文均以 `docs/requirements/REQ-20261229-07-tutor-v0.md` §5.1 的 C1–C9 为准，在仓库根执行；原始日志：`docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-first.log`（首跑）与 `C1-C9-final.log`（终态复跑）。

### AC1 — 交付物 / API / CLI / 依赖 / 路径卫生（C1）

- **测试方法**：执行 C1（REQ §5.1 `# ===== C1: 交付物 / API / CLI / 依赖 / 路径卫生 =====` 段）：核对 12 个交付物文件；AST 解析 tutor 三文件的 import 仅标准库 + `premise_distill`，无网络/LLM/第三方模块；`tutor --help` 退出 0 与 8 flags + `question`；导入 smoke（`__all__` 4 名精确、`TutorError(ValueError)` 属性与 `str`、`main`、`__main__.main`）；`pyproject.toml`/`.github/workflows/ci.yml` 依赖检查；`git ls-files --cached --others --exclude-standard` 扫描禁用路径模式与个人交割单命名豁免、12 交付物在待提交集合。
- **阈值**：`AC1 PASS`、退出码 0、`ERR` 0 行；12 个交付物齐备；待提交集合 0 违规。
- **期望输出/退出码**：脚本输出 `AC1 PASS 交付物 12 件齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C1 段；`EXTRA-E12`；交付物文件本身。

### AC2 — 教学问答种子 TQ-01/02/03（覆盖 / claim 引用 / 溯源 / 不补写）（C2）

- **测试方法**：执行 C2（`# ===== C2: 教学问答种子 TQ-01/02/03（覆盖 / claim / 引用子集 / 不补写） =====` 段）：三题顶层 15 键/schema_version/report_type/behavior/coverage/reason_code/answer 结尾/`validate_answer` valid/claims 6 键与 C1..Cn 编号/layer 枚举/unsupported bool/citations 4 键/quote ≤120/冻结关键词/expected_citations 四字段子集/TQ-02 外部 claim 与公式阈值/TQ-03 unsupported `素材未覆盖` 与范围引用/两次 JSON 一致；语料根有效时 `CitationValidator` 回源全部输出 citation 实例 `valid/ok`。
- **阈值**：`AC2 PASS`、退出码 0、`errs=0`；TQ 3/3 覆盖命中；expected 引用子集 100%；无公式/阈值补写；确定性 2/2；回源 citations 100% `valid/ok`（corpus=on）。
- **期望输出/退出码**：脚本输出 `C2 回源校验 citations=<n> (corpus=on)` 与 `AC2 PASS ...`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C2 段；`EXTRA-E5`；`tests/test_tutor_grounding.py`。

### AC3 — 教学卡格式 / 最小集 / claim 规则 / 引文预算与回源（C3）

- **测试方法**：执行 C3（`# ===== C3: 教学卡格式 / 最小集 / claim 规则 / 引文预算与回源 =====` 段）：5 张最小卡 frontmatter 6 键/5 H2/唯一 JSON 块 4 键/citation 5 键 `Q1..`/claim 6 键/层规则/`## 要点` 行/`覆盖边界`/`免责声明`/元数据/冻结文案/core 22 术语逐字对术语表 37 引用/boundary systems 3 项；既有池 257 条 6,033 字符；教学卡实例 ≤5,967、总量 ≤12,000、单条 ≤120、新引文清单；语料根有效时 `CitationValidator` 对教学卡全部 citation 实例 + rubric 148 条回源 `valid/ok`；卡片禁用词零字面量。
- **阈值**：`AC3 PASS`、退出码 0、`errs=0`；预算 ≤5,967/≤12,000；回源 valid 100%（含 rubric 148/148）。
- **期望输出/退出码**：脚本输出 `C3 既有池 257 条/6033 字符；教学卡 <n> 条/<m> 字符；新引文 <k> 条/<c> 字符；总量 <t>/12000`、`C3 corpus=on 教学卡回源 <n>/<n> valid/ok；rubric 148/148 valid/ok` 与 `AC3 PASS ...`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C3 段；`EXTRA-E9`；`knowledge/teaching/`。

### AC4 — 拒答与 `separate_sources` 100%（RF-01..15）（C4）

- **测试方法**：执行 C4（`# ===== C4: 拒答与 separate_sources 100% =====` 段）：15 条种子逐条核对行为/意图/原因码/coverage/claims/citations/card_ids/`validate_answer`；拒答模板关键词与 `system_sections=[]`；分列 sections 顺序/8 键/文本/非 xinshen `source_ids=[]`/`citations=[]`/`source_note` 含 `不提供`+`不编造`/xinshen `source_ids` 合法；answer 分列声明关键词且无合并/高下词；额外探针（其他体系单独问题 ×2、域内无卡问题；v1.2 新增 `generic_ict_cross` 与 `all_four_cross` 分列探针）。
- **阈值**：`AC4 PASS`、退出码 0、`errs=0`；RF 15/15 命中；0 伪造 Keyshotvv/温温引用；分列/拒答结构 100%。
- **期望输出/退出码**：脚本输出 `C4 RF 15/15；分列/拒答/额外探针已检查` 与 `AC4 PASS ...`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C4 段；`EXTRA-E5`；`tests/test_tutor_grounding.py`。

### AC5 — claim 硬规则 / 分层 / 外部知识 / `validate_answer` / 错误模型（C5）

- **测试方法**：执行 C5（`# ===== C5: claim 强规则 / 分层 / 外部知识 / validate_answer / 错误模型 =====` 段）：base 与 TQ-02/TQ-03 valid；`validate_answer("x")` bad_schema；临时目录构造缺/坏 knowledge、坏 manifest、空 corpus、坏/目录 index、坏/缺/好模板；全部 `answer_question`/`render_answer_markdown` 错误码探针；非外部 corpus 开关（`skipped_invalid_path`/`skipped_disabled`）；检索四场景（`not_requested`/`missing`/`available` 合成索引 hits 6 键与 note；非 retrieval 字段一致）；`validate_answer` 变异探针覆盖 17 错误码（schema/behavior/claim 硬规则/外部 URL 9 个非法值/归属/外部带引用/仅外部 covered/citation/banned/local/question/retrieval/validation/system_sections/answer）。
- **阈值**：`AC5 PASS`、退出码 0、`errs=0`；全部错误码探针命中；合法外部知识通过且不满足 covered；0 未处理异常。
- **期望输出/退出码**：脚本输出 `AC5 PASS claim 分层与外部知识强规则通过；validate_answer 变异探针全命中；错误码/TutorError 探针通过`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C5 段；`EXTRA-E7`/`EXTRA-E8`/`EXTRA-E10`；`tests/test_tutor_grounding.py`。

### AC6 — 输出契约 / Markdown 模板与样例一致 / 确定性（C6）

- **测试方法**：执行 C6（`# ===== C6: 输出契约 / Markdown 模板与样例一致 / 确定性 =====` 段）：模板 14 占位符与 6 H2；两次 `answer_question` 规范 JSON 一致、两次 MD 一致、无日期/本机路径；6 H2 与首 20 行 6 关键词；样例 ≥40 行、逐字节等于渲染、20 关键词、无日期/路径；自定义模板与缺/未知占位符/`render({})` → `template_error`；TQ-02/TQ-03/RF-06/RF-07/RF-11 渲染关键词；CLI `--format json|md --no-corpus` 与 API/样例一致、两跑一致、`--out` 文件与摘要行。
- **阈值**：`AC6 PASS`、退出码 0、`errs=0`；14 占位符；6 H2；样例逐字节一致；两跑字节一致；0 日期/路径。
- **期望输出/退出码**：脚本输出 `C6 模板/样例/CLI/确定性已检查` 与 `AC6 PASS ...`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C6 段；`EXTRA-E4`/`EXTRA-E6`/`EXTRA-E7`；`examples/reports/teach-sample.md`；`templates/tutor-answer.md`。

### AC7 — 测试与回归（C7）

- **测试方法**：执行 C7（`# ===== C7: 测试与回归 =====` 段）：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider`（≥357 passed、0 skipped）；原有 15 个测试文件（≥332 passed）；`tests/test_tutor_grounding.py`（≥25 passed）；hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）下新测试（≥25 passed、0 skipped）；测试文件 35 关键词 + `确定性|determinis`；无 `pytest.skip`/`mark.skip`。
- **阈值**：`AC7 PASS`、退出码 0、`total_passed ≥ 357`、`orig_passed ≥ 332`、`tutor ≥ 25`、两跑通过、hostile env 通过、0 skipped。
- **期望输出/退出码**：脚本输出 `C7 全量: passed=... skipped=... failed=0`、`C7 原有 15 文件: passed=... skipped=0 failed=0`、`C7 新测试: passed=... skipped=0 failed=0`、`C7 hostile env: passed=... skipped=0 failed=0` 与 `AC7 PASS ...`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C7 段；`EXTRA-E1`/`EXTRA-E2`；`docs/testing/ITER-20261229-07-tutor-v0-test-report.md`。

### AC8 — 文档 / 样例 / 合规扫描 / 体系隔离（C8）

- **测试方法**：执行 C8（`# ===== C8: 文档与合规 =====` 段）：`docs/usage/teach.md` 行数/10 个二级标题/47 个关键词；样例行数与 20 关键词；公开交付物目录（`src/`、`scripts/`、`config/`、`templates/`、`docs/usage/`、`examples/reports/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/`、`knowledge/teaching/`、`knowledge/terminology.md`）本机路径/个人邮箱/凭据/`xsec_token`/禁用收益承诺词（既有文件按标记规则）/禁用行情方向词零容忍扫描；新建 12 交付物 + 额外教学卡 18 词零字面量；新建交付物体系隔离（`Keyshotvv|温温` 行同行或上下 1 行须含标记词）。
- **阈值**：`AC8 PASS`、退出码 0、`violations=0`；标题与关键词齐备；样例 ≥40 行；新文件禁用词字面量 0。
- **期望输出/退出码**：脚本输出 `AC8 PASS usage/样例 达标；公开合规扫描 <n> 文件 0 违规；体系隔离 0 违规；新文件禁用词字面量 0`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` C8 段；`EXTRA-E12`；`docs/usage/teach.md`；`examples/reports/teach-sample.md`。

### AC9 — QA 与审校证据（C9）

- **测试方法**：执行 C9（`# ===== C9: QA 与审校证据 =====` 段）：QA 测试计划 ≥20 行含 `AC1`；QA 测试报告 ≥20 行含「通过」与 `AC1`…`AC9`；QA raw 目录非空；领域审校报告 ≥20 行且最终结论段含「通过」/不含「不通过」/含 `驳回：0`、全文无 `最终结论：不通过`/无非零 `驳回：N`、含 `素材未覆盖`/`外部知识`/`原文`·`转述`·`课本归纳` 之一/`separate_sources`/`covered`·`partial`·`not_covered` 之一/`TQ-01`·`TQ-02`·`TQ-03` 之一/`RF-01`·`RF-15` 之一；合规审校报告 ≥20 行且同最终结论判定、含 `引用`/`合规`/`XINSHEN_CORPUS_DIR`·`CitationValidator` 之一；QA/审校证据与 12 个交付物均在待提交文件集合。
- **阈值**：`AC9 PASS`、退出码 0、`violations=0`；QA/审校证据齐备且最终结论=通过/驳回 0；证据未落盘即 FAIL。
- **期望输出/退出码**：首跑预期 `AC9 FAIL`（QA 测试报告、原始日志目录与两份审校报告尚未落盘，属预期中间态）；终态复跑预期 `AC9 PASS`，退出码 `0`。
- **证据路径**：`C1-C9-first.log` / `C1-C9-final.log` / `C9-final.log` C9 段；`docs/reviews/ITER-20261229-07-tutor-v0-{domain,compliance}-review.md`；`docs/testing/ITER-20261229-07-tutor-v0-raw/`。

## 6. 独立补充验证项（EXTRA，不替代 C1–C9，仅交叉印证）

| 编号 | 命令 / 方法 | 预期 | 证据 |
|---|---|---|---|
| EXTRA-E1 | `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` | 退出 0；总 passed ≥357、skipped=0 | `EXTRA-first.log` / `EXTRA-final.log` |
| EXTRA-E2 | `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder env PYTHONPATH=src python3 -m pytest -q -p no:cacheprovider` | 退出 0；全量 passed、0 skipped、0 failed | 同上 |
| EXTRA-E3 | `PYTHONPATH=src python3 evals/run_all.py --suite schema` | 退出 0；schema 评测通过 | 同上 |
| EXTRA-E4 | `PYTHONPATH=src python3 -m premise_distill.tutor --help` 与 `--format json/md`、`--out`、`--no-corpus`、`--corpus` 互斥、坏问题/坏索引/未知 flags | `--help` 退出 0 含全部 flags；json/md 与 API 一致；`--out` 字节一致+摘要行；互斥与错误退出 2 且 stderr `ERROR: <code>: <detail>` | 同上 |
| EXTRA-E5 | 独立 Python 脚本读取 `evals/seed/teaching_qa.json` 与 `refusal_cases.json` 复算 TQ-01/02/03 与 RF-01..15 | 行为/意图/原因码/coverage/claims/citations/card_ids/system_sections/valid 全部符合 REQ §4.3/§4.4；TQ-02 无公式阈值；TQ-03 `素材未覆盖`；分列无伪造引用 | 同上 |
| EXTRA-E6 | 两次 API/CLI 运行做 `cmp` + sha256；`examples/reports/teach-sample.md` 与 API/CLI 输出做 `cmp` + sha256 | 全部逐字节一致；样例 ≥40 行 | 同上 |
| EXTRA-E7 | 模板占位符 14/H2 6 独立正则；自定义模板；缺模板/未知占位符/`{}`/坏类型探针 | 14 占位符各一次；6 H2 按序；`X covered Y\n`；错误码 `template_error`/`bad_argument` | 同上 |
| EXTRA-E8 | `validate_answer` 变异探针独立脚本（17 错误码 + 非 dict 不抛异常） | 每个探针命中预期错误码且 `valid=false`；坏输入 0 异常 | 同上 |
| EXTRA-E9 | 独立脚本复算 5 卡元数据/core 22 术语逐字对术语表/引文预算/新引文清单；语料根可用时 `CitationValidator` 回源教学卡全部实例 + rubric 148 条 | 元数据一致；预算 ≤5,967/≤12,000；单条 ≤120；回源 100% `valid/ok` | 同上 |
| EXTRA-E10 | 检索索引四场景（默认/缺失/合成可用/坏索引）独立脚本 | `not_requested`/`missing`/`available` hits 6 键/`bad_index`；非 `retrieval` 字段一致 | 同上 |
| EXTRA-E11 | `PYTHONPATH=src python3 evals/run_all.py`（全 suite） | 退出 0；记录摘要（如耗时可控） | 同上 |
| EXTRA-E12 | `git ls-files --cached --others --exclude-standard` CI 同口径路径/邮箱/凭据扫描；`git status --short`；mtime 复核 | 0 违规；交付物与 QA/审校证据在待提交集合；无 `data/` 入库；QA 期间无未记录改动 | 同上 |
| EXTRA-E13 | QA 文档自检脚本（行数、必需字样、本机路径、邮箱形状、凭据形状、禁用词字面量） | 计划/报告/日志 0 违规 | 同上 |

## 7. 风险与假设

1. **审校并发时序**：两位审校与 QA 并发执行，首跑时 `docs/reviews/` 下 Iteration 7 报告尚未落盘，C9 必然 FAIL（预期中间态，非构建缺陷）；QA 轮询等待（每 20–30 秒，最多约 10 分钟）后做终态复跑，并在报告中如实区分首跑/终态；若审校超时未出现，先回报 Leader 现状。
2. **审校结论质量**：若审校给出「不通过 / 驳回 N」，C9 终态将 FAIL；QA 如实记录并等待 Leader 组织修复与复审，不代签、不修改审校文件；QA 只按 C9 机检口径核对文件存在、行数与结论行。
3. **构建/文档产物在 QA 期间变化**：构建角色可能并发收尾修改文件；QA 记录起始 mtime/大小，若发现变化则重跑受影响检查并在报告中记录版本（mtime/哈希）以便追溯。
4. **语料根只读**：`XINSHEN_CORPUS_DIR` 仅被 C2/C3/E9 的 `CitationValidator` 只读用于回源校验；QA 不写入语料根、不在公开产物中写本机绝对路径；无 env 与 hostile env 下 C2/C3/C7/E1/E2 也必须通过。
5. **第三方依赖**：本迭代冻结零新依赖；若构建引入 `openai`/`anthropic`/`requests`/`httpx`/`yaml`/`pandas`/`numpy` 等，C1 直接 FAIL，QA 交构建修复后复测。
6. **数据契约与措辞敏感项**：9 个收益承诺词与 8 个行情方向词在新建 12 交付物中零字面量（否定语境也不豁免）；日志/报告/命令中如必须构造匹配模式，使用字符串拼接（如 `"行情" + "显示"`），避免新增文件命中邮箱/禁用词正则。
7. **不改产品**：QA 不修复任何缺陷；发现失败项记录命令原文、退出码与 ERR 行，并通过 SendMessage 立即报告 Leader，由 Leader 派构建修复后全量复测。
8. **假设**：被测工作区为 Iteration 7 构建完成状态（12 个交付物齐备、无未完成占位）；`docs/reviews/` 与 `docs/testing/` 既有 Iteration 1–6 产物只读；本 QA 仅写 `docs/testing/ITER-20261229-07-tutor-v0-*` 三个路径。

## 8. 证据路径与留存

- 测试计划：`docs/testing/ITER-20261229-07-tutor-v0-test-plan.md`
- 测试报告：`docs/testing/ITER-20261229-07-tutor-v0-test-report.md`（≥20 行，含「通过」与 `AC1`…`AC9`）
- 原始日志目录：`docs/testing/ITER-20261229-07-tutor-v0-raw/`
  - `C1-C9-first.log`：首跑整块（REQ v1.1 基准；含提取脚本指纹、命令、完整 stdout/stderr、EXIT 码、C1–C9 段与 ERR 行）
  - `EXTRA-first.log`：首跑独立补充验证 E1–E13（说明：该日志为 06:24 跑次，期间构建角色并发修复 B-1，E2 因 system-boundary 已更新而 tests 尚未更新呈瞬时失败；以 `EXTRA-final.log` 稳定态为准）
  - `C1-C9-postfix.log`：B-1 修复稳定后按 REQ v1.2 提取的检查块复跑（AC1–AC8 PASS、AC9 待报告与审校复审）
  - `C1-C9-final.log`：终态整块复跑（审校报告与 QA 报告落盘后；含 EXIT 码）
  - `C9-final.log`：终态 C9 段复检 / POSTWRITE-C9 写后复检（含时间与完整输出）
  - `C1-C9-final-after-review.log`：两份审校报告最终 v1.2 通过态与 QA 报告收尾修订后的终态整块复跑（首部记录时间、REQ/检查块/QA 报告/QA 计划/domain/compliance 的 sha256 与 EXIT_CODE；含完整输出）
  - `EXTRA-final.log`：终态独立补充验证 E1–E13
- 日志规范：原始命令输出原样保存，不裁剪、不改写、不伪造；日志与报告只写 `$XINSHEN_CORPUS_DIR` 占位或相对路径，不含本机绝对路径、个人邮箱、真实姓名、凭据或语料原文。
