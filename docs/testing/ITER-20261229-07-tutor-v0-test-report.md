# ITER-20261229-07-tutor-v0 测试报告（Iteration 7 — ICT 教学 v0）

- 角色：独立测试 / QA（`qa-iter7`，非构建角色）；只写 `docs/testing/` 下本迭代 QA 证据，不做任何 git 写操作；不修改实现、知识卡、模板、文档、样例、测试。
- 日期：2026-12-29（+0800）
- 分支 / HEAD：`iter/ITER-20261229-07-tutor-v0` / `b447b8bc242a417c52cf8c3edf828814abf07bbe`
- 需求基线：`docs/requirements/REQ-20261229-07-tutor-v0.md` v1.2（2305 行，sha256 `b47333b8c9d4a04c61aa1ec2105c34d5bf7cc512fa3068fffe5d779ce07594bf`）；首轮基线为 v1.1（2264 行，sha256 `b620aeb770ced15500fb26c03092ee1b065b83f8f4a3c915d968a5234417ac37`）。
- 检查块：QA 从 REQ §5.1 独立抽取唯一 ```bash 块并 `bash -n` 通过（不依赖构建者自述）：
  - v1.1：1666 行，sha256 `031425c00058ab2b844f8f2fee722ead60f6e594c6a292ebc73114a7537da818`
  - v1.2：1705 行，sha256 `4c04bf39da6171a1c361185f00243a0de9373226fd5887e3d3f3f3b1fe27cee1`
- 环境：WSL2 Linux；Python 3.12.3；pytest 9.2.0；语料目录由 `$XINSHEN_CORPUS_DIR` 指向本机只读导出目录（日志不记录其值）。
- 测试计划：`docs/testing/ITER-20261229-07-tutor-v0-test-plan.md`
- 原始证据目录：`docs/testing/ITER-20261229-07-tutor-v0-raw/`

## 1. 结论摘要

- 检查块首轮（REQ v1.1，06:16:47）：AC1–AC8 **通过**；AC9 失败（预期：测试报告与审校报告尚未落盘、且不在待提交集合）。
- 检查块修复后（REQ v1.2，06:26:36）：AC1–AC8 **通过**；AC9 失败（测试报告未写；领域审校报告仍为初审「不通过」/`驳回：1`）。
- 检查块终态（REQ v1.2，06:31:50，`C1-C9-final.log`）：**ALL CHECKS PASS（AC1–AC9）**，EXIT_CODE 0。领域审校报告已于 06:31:16 改写为「最终结论：通过；驳回：0。」；QA 测试报告已落盘并在待提交集合。
- 终态判定：**通过**（AC1–AC9 全部通过）。审校报告最终态后的终态复跑见 §4.5（`C1-C9-final-after-review.log`）；报告落盘后的复检见 §4.4。
- 发现并确认 1 条阻塞缺陷 B-1（`通用 ICT` + 小新神跨体系问题抛 `TutorError(bad_knowledge)` 崩溃，根因 REQ v1.1 §4.4/§4.2.5/§4.6.1 与 §4.6.7/§5.1 C3 矛盾；QA 在 E5 探针中独立发现，与领域审校初审 B-1 一致）。修复后（REQ v1.2 新增 `generic_ict` 体系、`system-boundary.md` 4 体系、测试同步、`tutor.py` 路由）QA 已复跑通过；领域审校已于 06:31:16 复审改写为「通过；驳回：0」（见 `docs/reviews/ITER-20261229-07-tutor-v0-domain-review.md`）。

## 2. 测试范围、方法与独立性

- 范围：REQ §5.1 检查块 C1–C9 全部条目；另做 E1–E13 独立补充验证（不替代 C1–C9，仅交叉印证）：全量 pytest（无环境变量 / 敌意环境）、`evals/run_all.py --suite schema` 与全部套件、CLI 38 项探针、TQ/RF 独立重算、确定性两跑比对、模板 26 项、`validate_answer` 152 项变异探针（17/17 错误码）、教学卡 1177 项（预算/结构/回源/冻结新引文）、检索索引 17 项、待提交集合 215 文件 CI 风格扫描、QA 文档自检。
- 独立性：检查块脚本由 QA 从需求原文抽取并比对 sha256；TQ/RF/预算/回源/确定性通过自写探针重算，不复用构建者测试结论；E5/E9/E12/E13 中 `CitationValidator` 对输出与卡片做真实回源（corpus=on 时 25/25、61/61、148/148 valid/ok）。
- 证据：每条结果均落盘于 raw 目录；日志中不记录 `$XINSHEN_CORPUS_DIR` 的值，未写入本机绝对路径与个人邮箱/凭据字面量。

## 3. 证据文件

| 文件 | 说明 |
|---|---|
| `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-first.log` | 首轮 C1–C9（REQ v1.1 检查块，1666 行，sha256 `031425c0…`），06:16:47 |
| `docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-first.log` | 首轮 EXTRA E1–E13（06:24:41 起），落在构建修复窗口内：E2 有 1 条瞬时失败（见 §7.2），E13 因报告未落盘失败（预期） |
| `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-postfix.log` | B-1 修复后 C1–C9（REQ v1.2 检查块，1705 行，sha256 `4c04bf39…`），06:26:36 |
| `docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-final.log` | 终态 EXTRA E1–E13（稳定态复跑，06:32:56 起，EXTRA_OVERALL_EXIT 0，见 §6） |
| `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-final.log` | 终态 C1–C9（REQ v1.2 检查块，06:31:50，ALL CHECKS PASS，EXIT_CODE 0，见 §4.3） |
| `docs/testing/ITER-20261229-07-tutor-v0-raw/C9-final.log` | 报告最终落盘后的全检查块复检（记录时间与全量输出，C9 ALL CHECKS PASS，见 §4.4） |
| `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-final-after-review.log` | 两份审校报告与 QA 报告均为最终 v1.2 通过态后的终态 C1–C9 复跑（首部记录时间、REQ/检查块/QA 计划/QA 报告/domain/compliance 的 sha256 与 EXIT_CODE；见 §4.5） |

## 4. C1–C9 检查块运行结果

### 4.1 首轮（C1-C9-first.log，REQ v1.1）

- 命令：`XINSHEN_CORPUS_DIR="$XINSHEN_CORPUS_DIR" bash /tmp/iter7_req_qa.sh`（cwd=仓库根；随机临时目录中的抽取脚本）。
- 结果：AC1 PASS、AC2 PASS、AC3 PASS、AC4 PASS、AC5 PASS、AC6 PASS、AC7 PASS、AC8 PASS；**AC9 FAIL**（缺测试报告、缺领域/合规审校报告，且三者不在待提交集合），EXIT_CODE 1。
- 关键数字：C2 citations=25 (corpus=on)；C3 既有 257 条/6033 字符，教学卡 61 条/1340 字符，新引文 10 条/259 字符，总量 7373/12000，61/61 valid/ok，rubric 148/148 valid/ok；C7 全量 484 passed、原有 332、新测试 152、hostile 152、0 skipped；C8 95 文件 0 违规。

### 4.2 修复后（C1-C9-postfix.log，REQ v1.2）

- 时间：06:26:36（+0800）；命令同上；抽取脚本 1705 行 sha256 `4c04bf39…`。
- 结果：AC1 PASS、AC2 PASS、AC3 PASS、AC4 PASS、AC5 PASS、AC6 PASS、AC7 PASS、AC8 PASS；**AC9 FAIL**（缺 QA 测试报告；领域审校报告最终结论段含「不通过」、缺 `驳回：0`、全文含 `最终结论：不通过` 与非零 `驳回：N`；测试报告不在待提交集合），EXIT_CODE 1。
- 关键数字：C2 citations=25 (corpus=on)；C3 既有 257/6033、教学 61/1340、新 10/259、总量 7373/12000，61/61 valid/ok，rubric 148/148 valid/ok；C7 全量 489 passed、原有 332、新测试 157、hostile 157、0 skipped；C8 95 文件 0 违规。
- v1.2 新增边界探针（C4）：`generic_ict_cross` 与 `all_four_cross` 均 PASS（4 体系分列：`xinshen_premise`、`keyshotvv`、`trader_wenwen`、`generic_ict`）。

### 4.3 终态（C1-C9-final.log，REQ v1.2）

- 时间：2026-12-29 06:31:50 +0800（date_utc 2026-12-28T22:31:50Z）；命令同上；抽取脚本 1705 行 sha256 `4c04bf39…`；REQ v1.2 2305 行 sha256 `b47333b8…`。
- 终态前提：`docs/testing/ITER-20261229-07-tutor-v0-test-report.md` 已落盘（06:30:00）；`docs/reviews/ITER-20261229-07-tutor-v0-domain-review.md` 于 06:31:16 改写为「最终结论：通过；驳回：0。」；`docs/reviews/ITER-20261229-07-tutor-v0-compliance-review.md` 在盘（C1-C9-final 时点为 06:19:35 的 v1.1 版，结论同为通过；随后于 06:34:59 与 06:37:43 复审更新为 v1.2，最终结论「通过；驳回：0」；见 §7.3 O-1）。
- 结果：**AC1 PASS、AC2 PASS、AC3 PASS、AC4 PASS、AC5 PASS、AC6 PASS、AC7 PASS、AC8 PASS、AC9 PASS**；汇总 `ALL CHECKS PASS (AC1-AC9)`；**EXIT_CODE 0**。
- 关键数字：C2 citations=25 (corpus=on)；C3 既有 257/6033、教学 61/1340、新 10/259、总量 7373/12000，61/61 valid/ok，rubric 148/148 valid/ok；C7 全量 489 passed、原有 332、新测试 157、hostile 157、0 skipped；C8 95 文件 0 违规；C9 确认 QA 计划/报告/raw 齐备、领域与合规审校最终结论通过/驳回：0、证据均在待提交集合。

### 4.4 报告落盘后 C9 复检（C9-final.log）

在报告修改（回填终态结果）完成后，以同一 REQ v1.2 检查块复跑一次并保存全量输出至 `docs/testing/ITER-20261229-07-tutor-v0-raw/C9-final.log`，以证明该文本状态下 C9 为 PASS。复检结果：**ALL CHECKS PASS (AC1-AC9)，EXIT_CODE 0**（时间、报告 sha256 与全量输出见该日志首部及正文；该日志首部记录的报告 sha256 为当次文本 `cac81639…`；其后报告经 O-1 收尾修订，最新终态复检见 §4.5）。

### 4.5 审校报告最终态后的终态复跑（C1-C9-final-after-review.log）

- 背景：`C1-C9-final.log`（06:31:50）与 `C9-final.log` 早于合规审校最终复审更新时间（06:37:43）；在两份审校报告均为最终 v1.2 通过态（domain 06:31:16、121 行；compliance 06:37:43、84 行 / 21,402 字节）且 QA 报告完成 O-1 收尾修订后，按同一 REQ v1.2 检查块（1705 行，sha256 `4c04bf39…`）再复跑一次，完整输出保存为 `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-final-after-review.log`。
- 日志首部记录：时间、HEAD、REQ v1.2 行数/sha256、检查块行数/sha256、QA 报告行数/sha256、QA 计划行数/sha256、领域/合规审校行数/sha256、`$XINSHEN_CORPUS_DIR` 占位说明；正文为 C1–C9 全量输出与 EXIT_CODE。
- 复跑结果：**ALL CHECKS PASS (AC1-AC9)，EXIT_CODE 0**（详见该日志正文与首部）。

## 5. 逐条 AC 结果

| AC | 结果（修复后） | 实际数字与证据 |
|---|---|---|
| AC1 交付物 / API / CLI / 依赖 / 路径卫生 | 通过 | 12 件交付物齐备；导入与 CLI 正常；依赖未变；待提交集合 0 违规（C1-C9-first.log、C1-C9-postfix.log）。E12：待提交 215 文件、扫描 214、problems=0、交付物 12/12 在内。E4：CLI 38/38（`--help`/`--format json|md`/`--out`/`--no-corpus` 与 `--corpus` 互斥 rc=2、`bad_index`/`bad_template`/`bad_knowledge`/`bad_manifest` rc=2、stderr `ERROR: <code>: <detail>`）。 |
| AC2 教学问答 TQ-01/02/03 | 通过 | TQ-01/02/03 覆盖命中；expected 引用子集齐全；TQ-02 无公式/阈值补写；TQ-03 含 `素材未覆盖` 且 unsupported 规则满足；确定性 2/2；C2 citations=25 (corpus=on) 25/25 valid/ok。E5：1253 项检查 0 errors（corpus=on 与 unset 两跑）。 |
| AC3 教学卡格式 / 最小集 / claim 规则 / 预算与回源 | 通过 | 5 张卡结构与元数据通过；预算 教学卡 61 条/1340 字符 ≤ 5967、总量 7373/12000，新引文 10 条/259 字符；corpus=on 回源 61/61 valid/ok；rubric 148/148 valid/ok；层规则通过；v1.2 `system-boundary.md` 4 体系（含 `generic_ict` 标签/品种/关键术语/来源说明逐字校验通过）。E9：1177 项检查 0 errors（corpus=on）、1175 项 0 errors（unset）、冻结新引文 10 条逐字一致。 |
| AC4 拒答与 `separate_sources` 100%（RF-01..15） | 通过 | RF 15/15 命中；0 伪造 Keyshotvv/温温引用；分列/拒答结构 100%；v1.2 新增 `generic_ict_cross` 路由 `[xinshen_premise, generic_ict]`、`all_four_cross` 4 段分列均 PASS。E5 独立探针：`小新神和通用 ICT 的 FVG 有什么区别？` → `separate_sources`、`[xinshen_premise, generic_ict]`、valid=True、generic_ict 段 `source_ids=[]`/`citations=[]`、source_note 含「不提供」「不编造」；四体系探针 → `[xinshen_premise, keyshotvv, trader_wenwen, generic_ict]`、valid=True。 |
| AC5 claim 硬规则 / 分层 / 外部知识 / `validate_answer` / 错误模型 | 通过 | claim 分层与外部知识强规则通过；`validate_answer` 变异探针全命中（E8：152 项，fails=0，17/17 错误码命中：`bad_answer_text`、`bad_behavior`、`bad_citation`、`bad_disclaimer`、`bad_external_attribution`、`bad_external_url`、`bad_layer`、`bad_manifest`、`bad_question`、`bad_retrieval`、`bad_schema`、`bad_system_section`、`bad_validation`、`banned_word`、`claim_without_support`、`local_path`、`unsupported_missing_marker`）；TutorError 探针经 E4 38/38 通过。 |
| AC6 输出契约 / 模板与样例一致 / 确定性 | 通过 | 模板 14 占位符、6 H2；`examples/reports/teach-sample.md` 逐字节一致（92 行 / 7042 字节，sha256 `551bcd3b631806a90ac287aac689af3bc046a25c0271096c53f603b6d371bad4`）；两跑输出字节一致；0 日期/路径字面量（E6 34/34、E7 26/26）。 |
| AC7 测试与回归 | 通过 | 修复后：全量 489 passed（≥357）、原有 15 文件 332 passed（≥332）、新测试 157 passed（≥25）、hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）157 passed、0 skipped、关键字覆盖通过。首轮：484 / 332 / 152 / hostile 152 / 0 skipped。 |
| AC8 文档 / 样例 / 合规扫描 / 体系隔离 | 通过 | usage 与样例达标；公开合规扫描 95 文件 0 违规；体系隔离 0 违规；新文件禁用词字面量 0；E12 pending 扫描 214 文件 problems=0；E11 `evals/run_all.py --suite schema` 通过（仓库 `evals` 当前仅 `schema` 套件）。 |
| AC9 QA 与审校证据 | 通过（终态） | 首轮 FAIL（缺测试报告与两份审校报告）；修复后 FAIL（缺测试报告 + 领域审校初审「不通过」/`驳回：1`）；终态 PASS（C1-C9-final.log，06:31:50）：QA 计划/报告/raw 齐备、领域审校最终结论「通过；驳回：0。」（06:31:16 改写）、合规审校「通过；驳回：0。」（06:34:59、06:37:43 复审更新至 v1.2，见 O-1）、证据均在待提交集合。报告落盘后复检 `C9-final.log`（时间见日志首部）同为 ALL CHECKS PASS、EXIT_CODE 0，见 §4.4。 |

## 6. 独立补充验证 E1–E13（EXTRA）

- E1 全量 pytest（`env -u XINSHEN_CORPUS_DIR`）：首轮 484 passed（EXTRA-first.log，06:24 运行早于修复落盘）；**终态 489 passed**（EXTRA-final.log，rc=0）。
- E2 hostile env pytest：EXTRA-first.log 出现 1 条瞬时失败 `test_real_card_frozen_content`（期望 3 体系、实际 4 体系含 `generic_ict`）——因 `knowledge/teaching/system-boundary.md` 于 06:25:08 先更新、`tests/test_tutor_grounding.py`（06:26:04 最终落盘）尚未同步；属于并发修复窗口的中间态，不是实现缺陷。**终态 489 passed、rc=0**（EXTRA-final.log）。
- E3 `evals/run_all.py --suite schema`：通过（2 个 schema 文件）。
- E4 CLI 38 项探针：38/38 passed。
- E5 TQ/RF 独立重算 + 额外探针：**终态 1258 项检查 0 errors**（corpus=on 与 corpus=unset 各一次；首轮 1253 项）；corpus=on 输出引用回源 25/25 valid/ok；v1.2 的 `generic_ict` 与四体系探针均通过（`separate_sources`、sections `['xinshen_premise','generic_ict']` 与 `['xinshen_premise','keyshotvv','trader_wenwen','generic_ict']`、valid=True、generic_ict 段 `source_ids=[]`/`citations=[]`、source_note 含「不提供」「不编造」）。
- E6 确定性两跑比对：34/34 passed。
- E7 模板渲染 26 项：26/26 passed。
- E8 `validate_answer` 变异探针：152 项，fails=0，17/17 错误码；说明：`intent_not_covered_mismatch` 等 3 条早期探针期望过强（实现按 REQ 只返回单一 `bad_answer_text`/`bad_behavior`），已改为符合 REQ 四元组一致性规则的 `coverage_not_covered_mismatch`、`card_ids_wrong_for_intent`、`mapping_intent_coverage_mismatch`；`manifest_no_sources` 从 `{"sources": []}` 改为缺键 `{"not_sources": []}`（空 list 视为存在 sources 列表、返回 `bad_citation`，`{"not_sources": []}` 才返回 `bad_manifest`），并记录 INFO：空 sources 列表 → `bad_citation`（非缺陷，符合 schema 语义）。
- E9 教学卡：**终态 1185 项（corpus=on）/1183 项（unset）0 errors**（首轮 1177/1175）；冻结新引文 10 条逐字一致；corpus=on 回源 61/61 + rubric 148/148 valid/ok；v1.2 `system-boundary.md` 4 体系及 `generic_ict` 字段逐字校验通过。
- E10 检索索引场景：17/17 passed（`not_requested`/`missing`/`available`/`bad_index`）。
- E11 `evals/run_all.py`：`SUITES: ['schema']`，schema self-check OK。
- E12 待提交集合扫描（终态）：219 文件、扫描 218（1 个二进制跳过）、problems=0、交付物 12/12 在待提交集合、4 份证据（计划/报告/领域审校/合规审校）在盘、raw_pending_files=5、`data_tracked_files=0`（首轮 215/214）。
- E13 QA 自检：首轮 FAIL（`report_exists` 预期缺报告；另 pytest 第三方插件弃用告警曾把本机用户路径带入日志，E1/E2 已加 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` 规避，仅使用内置 pytest，复扫 PP/home/win 均为 False）；**终态 PASS：issues=0**（`hygiene_scanned_files=7`，plan 203 行、report ≥20 行、AC1–AC9 齐全、raw_files=5）。

## 7. 缺陷、观察与处理

### 7.1 阻塞缺陷 B-1（已修复，领域审校复审确认闭环）

- 现象：跨体系问题含 `通用 ICT` + 小新神时，`answer_question` 抛 `TutorError(bad_knowledge)`（REQ v1.1 §4.4 冻结路由映射 `generic_ict` 分支，但 §4.6.7 当时只有 3 个体系、§5.1 C3 只验 3 个体系，`system-boundary.md` 缺 `generic_ict` 导致加载/校验失败）。
- 发现：QA 在修复前 E5 的额外探针中独立命中（`小新神和通用 ICT 的 FVG 有什么区别？`）；领域审校初审报告（06:21:57）同样列为阻塞项 B-1（`驳回：1`）。
- 修复：REQ 升至 v1.2（§4.6.7 增第 4 体系 `generic_ict`：`label=通用 ICT（非本体系参考）`、`instruments=本仓库未收录其品种口径与原文引用`、`source_ids=[]`、`source_note` 含「不提供原文引用，不编造原文」）；`knowledge/teaching/system-boundary.md` 更新为 4 体系（06:25:08，sha256 `2ab00b1a8a5d26e044aacb0457a9a62b8b4109decf732e02f96167147fc73242`）；`tests/test_tutor_grounding.py` 同步为 157 tests（06:26:04，sha256 `5bc72e1ca1be039abfcecf81bc201449809796f74f70d4084a983e07f6b0cc8e`）；`tutor.py` 路由在复跑时已支持（sha256 `03e2ce4451925ffe2e20a037ad13cd1e802f6212fc6a13ae1eb2c603c78346db`，未再变更）。
- 验证：C1–C9-postfix（REQ v1.2）AC1–AC8 全部通过；C4 `generic_ict_cross`/`all_four_cross` PASS；E5 探针断言通过；E9 4 体系字段逐字校验通过；pytest 489 passed（新测试 157）。领域审校终稿（06:31:16，121 行）复核 B-1 关闭；合规审校终稿（06:37:43，84 行）亦复核 B-1 闭环。

### 7.2 并发构建窗口的瞬时失败（非缺陷）

- EXTRA-first.log（06:24:41 起）落在 B-1 修复窗口：`system-boundary.md` 06:25:08 已更新、测试 06:26:04 才最终落盘，E2 `test_real_card_frozen_content` 瞬时失败 1 条；06:26:36 的 C1–C9-postfix 与稳定态 EXTRA-final 复跑已恢复全绿（见 §6）。

### 7.3 观察（非阻塞）

- O-1（已闭环）：合规审校报告初版落盘于 06:19:35（基于 REQ v1.1，结论「通过；驳回：0」）；`compliance-review-iter7` 已于 06:34:59 按 REQ v1.2 复核更新，并于 06:37:43 再次更新为最终版（84 行 / 21,402 字节，sha256 `781c395d9b8a090c1e3cc58012bdf45cef40b7d3442593d02c5fb9c9c97f0ab7`；扫描时点待提交 220 文件 / 219 文本 / 6 个 raw 日志；审校对象 v1.2，B-1 复核闭环，N-1/N-2/N-3 整改或完成闭环；最终结论「通过；驳回：0」）。该更新发生在 C1-C9-final（06:31:50）之后、C9-final 复检（06:37:31 起）期间：C1-C9-final 时 C9 校验的是 06:19:35 版（结论通过），C9-final 校验的是 v1.2 复审版（结论通过）；审校最终态后的复跑见 §4.5。合规复审仅保留非阻塞提示 O-1：领域审校终稿有 4 行含本机语料导出路径字面量（属 C8 扫描范围外，无邮箱/凭据/个人隐私），建议由领域审校或 Leader 在提交前按需统一为占位写法（QA 不修改）。
- O-2：领域审校报告终稿（06:31:16）保留非阻塞项 N-2、N-3、N-4；初审 N-1（迭代记录引用本机挂载路径字面量）已关闭。以审校角色最终文本为准，QA 不修改。
- O-3：合规审校初版中的同类非阻塞项（迭代记录本机路径、`teach.md` 版本标注）已按合规复审整改闭环（合规复审 N-1/N-2）；QA 不修改。
- O-4：QA 期间交付物 `docs/usage/teach.md`（06:20:16→06:25:01）、`docs/iterations/ITER-20261229-07-tutor-v0.md`（06:20:13）、REQ（06:23:57）、`system-boundary.md`（06:25:08）、测试（06:25:42→06:26:04）发生变更；QA 在确认稳定（约 06:26:31）后重新抽取 v1.2 检查块并复跑。终态复跑（06:31:50）与 EXTRA-final（06:32:56）期间及之后至报告落盘未见上述交付物再变更（E12 mtime_snapshot 与 §8 快照一致）；若终态后交付物再变更，本报告结论需重跑。

## 8. 最终交付物与审校证据快照（报告定稿时）

- `src/premise_distill/tutor/{__init__.py,__main__.py,tutor.py}`：995B / 375B / 91171B；sha256 `919a978e…` / `a7ccb20b…` / `03e2ce44…`
- `templates/tutor-answer.md`：418B，sha256 `d46de66e…`
- `knowledge/teaching/{a-plus-grading,option-levels,instruments-scope,core-concepts,system-boundary}.md`：7034B / 4619B / 2487B / 23153B / 4112B
- `docs/usage/teach.md`：26419B，sha256 `28be7d34…`
- `examples/reports/teach-sample.md`：7042B，sha256 `551bcd3b…`
- `tests/test_tutor_grounding.py`：107926B，sha256 `5bc72e1c…`
- `docs/requirements/REQ-20261229-07-tutor-v0.md`：208290B，sha256 `b47333b8…`
- 审校报告（最终 v1.2 通过态）：
  - `docs/reviews/ITER-20261229-07-tutor-v0-domain-review.md`：121 行 / 24,940 B，mtime 06:31:16，sha256 `6ef8a1642c7889c39b011e51bc6b9ab98f3c3fb41fd7ac4ffe0f8d20df23d669`，最终结论「通过；驳回：0」
  - `docs/reviews/ITER-20261229-07-tutor-v0-compliance-review.md`：84 行 / 21,402 B，mtime 06:37:43，sha256 `781c395d9b8a090c1e3cc58012bdf45cef40b7d3442593d02c5fb9c9c97f0ab7`，最终结论「通过；驳回：0」
- QA 测试计划与 QA 测试报告自身的行数/sha256（避免自引用）记录于 `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-final-after-review.log` 首部；raw 日志共 7 个（见 §3 表）。

## 9. 局限与未覆盖

- 语料回源依赖本机 `$XINSHEN_CORPUS_DIR` 只读导出目录（`data/` 不入库，`data_tracked_files=0`）；`corpus=on` 的回源数字（25/25、61/61、148/148）在该目录可用时复现，无该目录时降级为 unset 模式（结构/预算检查仍通过）。
- QA 不重新审阅领域语义（卡片内容正确性、路由语义）本身，仅验证其与 REQ v1.2 结构/预算/回源/冻结文本一致；语义审校以 `docs/reviews/ITER-20261229-07-tutor-v0-domain-review.md` 为准。
- EXTRA 探针脚本位于仓库外临时目录（不入库），结果以 raw 日志留痕；脚本本身不随交付物提交。
- 终态复跑后若任何交付物/审校报告再次变更，本报告结论仅对上述快照与时间点成立。
- CI 待提交集合扫描以 `git ls-files --cached --others --exclude-standard` 为准，不覆盖已忽略/未跟踪但被 ignore 的文件。

## 10. 最终结论

- 终态检查块（`C1-C9-final.log`，REQ v1.2 检查块 1705 行 sha256 `4c04bf39…`，06:31:50）：**AC1–AC9 全部通过**，汇总 `ALL CHECKS PASS (AC1-AC9)`，EXIT_CODE 0。
- 首轮（REQ v1.1）AC1–AC8 通过、AC9 失败（预期）；修复后（REQ v1.2）AC1–AC8 通过、AC9 因领域审校初审未改写而失败（预期）；领域审校 06:31:16 改写为「通过；驳回：0」、QA 报告落盘后，终态 AC9 通过。
- 阻塞缺陷 B-1（`generic_ict` 跨体系崩溃）已由 REQ v1.2 + `system-boundary.md` 4 体系 + 测试 157 + `tutor.py` 路由修复，经 C1–C9-postfix、C1–C9-final、EXTRA-final（E1/E2 489 passed、E5 1258 项、E9 1185 项、E8 152 项 17/17 错误码、E12 problems=0、E13 issues=0）复核通过；领域审校终稿（06:31:16，121 行）与合规审校终稿（06:37:43，84 行）均已复核闭环。
- 两份审校报告均为最终 v1.2 通过态：领域审校「通过；驳回：0」（06:31:16，121 行，sha256 `6ef8a164…`）；合规审校「通过；驳回：0」（06:37:43，84 行 / 21,402 字节，sha256 `781c395d…`）。合规复审仅保留非阻塞提示 O-1（领域审校终稿 4 行含本机语料导出路径字面量，属 C8 扫描范围外、无邮箱/凭据/个人隐私）及领域审校终稿非阻塞项 N-2、N-3、N-4。
- 审校报告最终态后的终态复跑 `C1-C9-final-after-review.log`（REQ v1.2 检查块 1705 行 sha256 `4c04bf39…`；时间与各证据 sha256 见日志首部）：**ALL CHECKS PASS (AC1-AC9)，EXIT_CODE 0**（见 §4.5）。
- **最终判定：通过**（AC1–AC9 全部通过；B-1 已关闭；保留非阻塞观察见上）。
