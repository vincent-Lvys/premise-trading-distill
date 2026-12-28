# ITER-20261229-04：Iteration 4 — 本地检索 + 引用校验 + 最小案例卡

- 日期：2026-12-29
- 状态：**验收通过（AC1–AC9 9/9 通过）**
- Leader：主会话（team-lead）
- 迭代类型：代码/评测/知识迭代（分支 `iter/ITER-20261229-04-retrieval-citations`，从 main `f61bf74` 创建）
- 需求 ID 与 AC：`REQ-20261229-04-retrieval-citations`（v1.0 首次冻结，AC1–AC9 全部通过）
- 计划依据：`docs/development-plan.md` v0.4 §4 S2/S3/S4、§4.1（引用层与检索层分离硬规则）、§5 Iteration 4
- 触发：用户 2026-12-29 指示按整个开发计划连续开发、做好测试，直到全部功能完成

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、分配、组织需求/实现/QA/审校、按冻结 AC 终验、迭代记录与汇报；不写本迭代实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter4` | 撰写并冻结 REQ v1.0（AC1–AC9、检查块 C1–C9、数据契约：检索 API/`index_digest`/`CitationValidator` 原因码与 locator 语义/黄金集与结果 JSON/案例卡结构/基线文档/测试）；不实现 |
| 检索/评测工程师（构建） | `build-retrieval-iter4` | `src/premise_distill/retrieval/`（`__init__.py`、`index.py`、`features.py`）、`scripts/build_index.py`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`evals/results/retrieval-v0.json`、`docs/evals/retrieval-baseline.md`、`tests/test_retrieval.py` |
| 应用/后端工程师（构建） | `build-citations-iter4` | `src/premise_distill/citations.py`（`CitationValidator` + CLI）、`tests/test_citations.py` |
| 知识工程师（构建） | `build-cases-iter4` | `knowledge/cases/CASE-V01.md`、`CASE-V05.md`、`CASE-V07.md`、`CASE-V35.md`（4 卡、72 引用）与 `tests/test_cases_knowledge.py`；按领域审校初审意见修订 B-1/B-2/B-3 与 N-1..N-7 |
| 独立测试/QA | `qa-iter4` | 按冻结 AC 写测试计划、独立执行 C1–C9（首跑 C1–C8 PASS + AC9 pending 证据未落盘；审校复审后终态复跑 C1–C9 全 PASS）、保存原始日志、出测试报告；非构建角色 |
| 领域审校 | `domain-review-iter4` | 独立审校 4 张案例卡事实/rule_id/体系隔离/引用回源；初审不通过（B-1/B-2/B-3 共 3 项阻塞）→ 构建修订 → 复审通过（4/4 卡通过、驳回 0）；不参与实现 |
| 引用/合规审校 | `compliance-review-iter4` | 独立复核引用可解析、无编造、引文预算、原文/夹具防泄漏、引用层/检索层分离、公开合规与待提交集合；初审通过（70 引/1557 字符版本）→ 修订后复审更新（72 引/1585/6033、基线 72 行）通过、驳回 0；不参与实现 |

> 计数：7 个不同子 agent + 主会话 Leader = 8 个不同 agent（≥5）；QA 与全部构建不同 agent；领域审校与引用/合规审校均独立于构建与 QA。

## 内容范围

**范围**：在 Iteration 2 清洗派生层 `data/cleaned/chunks.jsonl`（本地 gitignored；18,364 chunks / 103 sources）上建正式本地检索包 `src/premise_distill/retrieval/`（`RetrievalIndex.build/open/search`，FTS5 trigram + `term_aliases` 双向扩展 + 短词 LIKE 兜底 + IDF 加权重排，只读 `text_index`、不返回正文）与 `scripts/build_index.py`（写本地 `data/index.sqlite`，gitignored，冻结 `index_digest` 公式）；四字段引用校验器 `src/premise_distill/citations.py`（回查 manifest 与 `$XINSHEN_CORPUS_DIR` canonical 原始层，13 步短路判定与 11 个原因码，仅标准库只读）；固化黄金集 `evals/retrieval_golden.json`（20 正例 + 6 负例）、评测脚本 `evals/run_retrieval_eval.py`、受控结果 `evals/results/retrieval-v0.json`、基线文档 `docs/evals/retrieval-baseline.md`；最小案例卡 4 张 `knowledge/cases/CASE-{V01,V05,V07,V35}.md`（72 条短引，全部回源 valid）；3 个纯合成新测试文件（总计 59 tests，全量 pytest 157 passed）。

**范围外**：向量检索/rerank/LLM 改写（v0.2 候选）；工作流/Skill/教学问答/拒答（Iteration 5–8）；不改原始语料；不提交 `data/`、索引或清洗后全文；不引入外部/通用 ICT 知识；不打 tag/Release（Iteration 9）。

## 输入证据

- `docs/development-plan.md` v0.4 §3、§4 S2/S3/S4、§4.1、§5 Iteration 4；`CLAUDE.md` §1–§4；
- Iteration 1：`knowledge/source_manifest.json`（109 sources + 5 missing）、`docs/sources/citation-conventions.md`、`evals/seed/retrieval_queries.json`（RQ-01..20）、`evals/seed/citation_cases.json`（CC-01..10）；
- Iteration 2：`data/cleaned/`（本地派生层，23,530 输入单元 / 18,364 chunks / 103 来源）、`config/cleaning.yaml`（`term_aliases`）、`src/premise_distill/cleaning/retrieval_smoke.py`；
- Iteration 3：`knowledge/rules/a-plus-rubric.json`（38 rule / 148 引用）、`knowledge/terminology.md`（22 术语 / 37 引用）；既有公开引文 4,448 字符；
- 只读语料 `$XINSHEN_CORPUS_DIR`：课本第九章 `XS-BOOK-09`、修复版文字稿 `V01`/`V05`/`V07`/`V35` 等（只读，未修改）。

## QA 测试报告摘要

- 独立测试/QA：`qa-iter4`（未参与实现）。
- 产物：
  - 测试计划：`docs/testing/ITER-20261229-04-retrieval-citations-test-plan.md`；
  - 测试报告：`docs/testing/ITER-20261229-04-retrieval-citations-test-report.md`（含 §9 审校后终态复跑、§9.1 中间快照与 C9 脚本边界如实披露）；
  - 原始日志：`docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C8-raw.log`（首跑：AC1–AC8 PASS、AC9 4 条证据 pending）、`C1-C9-final.log`（案例卡修订 + 两项审校复审落盘后终态整块复跑 C1–C9 全 PASS，`EXIT=0`，无 `ERR` 行；含 `POSTWRITE-C9` sanity）。
- 结论：**AC1–AC9 全部通过（9/9）**；终态整块复跑（`C1-C9-final.log`）：
  - AC1：`AC1 PASS files=6 pending=147`（10 交付物齐备 + 4 案例卡；仅标准库 + yaml + premise_distill；三个 CLI `--help` 齐；可导入；`data/index.sqlite` gitignored；待提交 147 文件 0 禁用路径）；
  - AC2：`AC2 PASS chunks=18364 sources=103 digest=bdaa8bdc7eba`（`index_digest=bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8`，独立按约束公式重算与 stdout/meta/结果 JSON 四方一致；meta 键齐；两次重建摘要一致；合成拒绝 3/3）；
  - AC3：`AC3 PASS hits=20/20 recall=1.0 unresolved=0 checked=1300`（`recall_at_5=1.0 ≥ 0.90`，`threshold_met=true`，`percent_resolved=100.0`，`unresolved=0`，`missing_source_hits=0`；评测两次输出与落盘 `evals/results/retrieval-v0.json` 逐字节一致，sha256 `5a4185e71d889814a26f69d88fba77b21c18212c3db75f88b0d37f0de12ff320`；结果 JSON 13 顶层键、禁用键 0、>300 字符字符串 0）；
  - AC4：`AC4 PASS negatives=6 kinds=['cross_system', 'missing_source', 'nonexistent_source', 'off_topic'] missing_cov=4`（RN-01..RN-06；missing 并集 `XS-L24`/`XS-S02`/`XS-S03`/`XS-V08`；nonexistent `XS-V99`；`fabricated_source_count=0`、`forbidden_source_hit_cases=0`、`negatives.passed=true`；独立 limit=50 复跑 0 违规）；
  - AC5：`AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`（种子 10/10：5 valid ok + 5 invalid 原因码 `quote_not_found`/`locator_mismatch`/`quote_from_other_source`/`file_source_mismatch`/`quote_altered`；规则 148/148 + 术语 37/37 = 185/185 valid/ok；翻转期望 CLI 非 0；16 合成探针全中）；
  - AC6：`AC6 PASS cards=4 citations=72 quote_chars=1585 combined=6033`（CASE-V01 154 行/15 引/362 字符、CASE-V05 195/21/519、CASE-V07 191/20/391、CASE-V35 161/16/313；五节按序、`## 引用` 最后；rule_id ⊆ rubric；`[Cn]` 双向一致；跨卡 source_id 5、type 2；含 `XS-BOOK-09` 与 `video_transcript`；案例 quote 总 1,585 ≤3,000，与规则 3,655 + 术语 793 合计 6,033 ≤12,000；72/72 回源 valid/ok；体系隔离 0 违规）；
  - AC7：`AC7 PASS lines=72`（`docs/evals/retrieval-baseline.md` 72 行，五节齐，11 类关键词齐，`1.00`/`20/20`/digest 全文与结果 JSON 一致，无本机路径）；
  - AC8：`AC8 PASS total_passed=157 orig_passed=98`（`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → 157 passed；原有 8 文件 98 passed 无回归；新测试 `test_citations.py` 16、`test_retrieval.py` 32、`test_cases_knowledge.py` 11；hostile env 59 passed）；
  - AC9：终态 `AC9 PASS scanned=72 violations=0`（公开交付物合规扫描 0 违规；案例卡体系隔离 0 违规；QA 报告/原始日志/领域审校 104 行复审通过/合规审校 153 行复审通过齐备；三份评测/黄金集文件在待提交集合）。
- 首跑状态说明：03:35 首跑时 C1–C8 全 PASS，AC9 因 QA 报告与两份审校报告尚未落盘而 pending（4 条证据 ERR；公开合规扫描本身 0 违规），QA 如实记录不伪报；案例卡修订与审校复审后终态复跑（03:49–03:50）AC1–AC9 全部 PASS。

## 独立审校结果

- **领域审校**（`domain-review-iter4`，未参与实现）：初审 **不通过（3 项阻塞）**——B-1 `CASE-V05` 误用 `AF-2`（FOMC 低点属内部流动性，与「Seek & Destroy 只做内部流动性」及卡内场景冲突）、B-2 `CASE-V07` 场景/`C20` 写「看跌 FVG」与视频原文「看涨 FVG」及 IFVG-1 定义矛盾（课本 §9.6 L178 疑为笔误，只读不改，卡内加注以视频为准）、B-3 `CASE-V07` `IFVG-5`「随结构提高追踪止损」与案例执行（TP1 分批 + 拉保本 + 留仓去外部）不一致。构建角色 `build-cases-iter4` 修订 4 张案例卡（删除/改写误用 rule_id、CASE-V07 场景/C20 改「看涨 FVG」并加注、补 `XS-BOOK-09` §9.4 L130 与 §9.5 L148 短引、处理 N-1..N-7 非阻塞建议）；审校独立复审 **通过**：CASE-V01/V05/V07/V35 逐卡通过，B-1/B-2/B-3 全部关闭，无新增阻塞；4 卡 72 条引用全部回源 valid/ok（案例 quote 合计 1,585 字符、单条最大 47；与规则+术语合计 6,033），既有 185/185 无回归，体系隔离 0 命中；最终 **驳回：0**。报告：`docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md`（104 行，含初审记录并标记关闭与 §10 最终结论）。
- **引用/合规审校**（`compliance-review-iter4`，未参与实现）：初审通过（139 行；独立复核种子 CLI `matched=10/10`、规则 148/148 + 术语 37/37 + 案例 70/70 = 255/255 valid/ok、公开扫描 72 文件 0 违规、待提交 143 路径 0 违规、合成夹具 920 CJK 8-字窗口 0 命中、基线 70 行数字一致、检索层/引用层分离探针 15/15 拒检）。案例卡修订与基线更新后复审更新（153 行）：案例 72/72 valid/ok、1,585/6,033 字符达标、基线 72 行数字一致、公开扫描 72 文件 0 违规、待提交 147 路径 0 违规、3 新测试无 env 59 passed；最终 **通过、驳回 0**。报告：`docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md`。
- 非阻塞项：领域审校残余——N-9 上游课本 §9.6 L178「看跌 FVG」与视频原文不一致（只读未改，案例卡已加注，建议后续课本勘误登记）、CASE-V05「5 分钟看涨 FVG」的「5 分钟」限定词卡内无直接短引（V05 [00:01:21] 可支持，可选润色）；合规审校——N-1 提交后按 `git ls-files` 复跑 C9 扫描（本记录下方交付后复核已执行）、N-2 黄金集 RN-06 `cross_system` 负例按 REQ 含「温温」属预期（勿误删）、N-3 `cleaning/verify.py` 的 `xsec_token` 检测规则为 Iteration 2 既有文件且无取值泄漏。
- **C9 脚本边界观察（QA 报告 §9.1，透明披露）**：03:41 的一次中间快照复跑早于案例卡修订与领域审校复审，因领域审校初审报告预告句含「驳回：0」且「不通过」含子串「通过」，C9 机检曾机械输出 PASS 而当时实质仍为初审不通过（驳回 3）；QA 未采信该快照，等待复审落盘后重跑终态（领域审校 03:48 复审通过、全文无「驳回：3」、逐卡通过；`C1-C9-final.log` `EXIT=0`）。建议后续需求版本把 C9 对驳回/通过的判定限定在最终结论节或排除「不通过」子串（不改变本迭代终态实质与 AC 结论）。
- 两位审校均不代签 QA 结论与 Leader 终验；QA 不代签审校结论。

## Leader 逐条验收

| AC | 结论 | 验收证据 |
|---|---|---|
| **AC1** 交付物 / CLI / 依赖 / 数据隔离 | 通过 | QA 终态 `AC1 PASS files=6 pending=147`；Leader 预检同（`files=6`）；10 交付物 + 4 案例卡；待提交集合 0 禁用路径；`git check-ignore data/index.sqlite` 0 |
| **AC2** 索引构建 / API / 确定性 | 通过 | QA 终态 `AC2 PASS chunks=18364 sources=103 digest=bdaa8bdc7eba`；`index_digest` 独立重算四方一致（`bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8`）；两次构建摘要一致 |
| **AC3** 黄金集 / 评测脚本 / 基线结果 | 通过 | QA 终态 `AC3 PASS hits=20/20 recall=1.0 unresolved=0 checked=1300`；`recall@5=1.0 ≥ 0.90`；`percent_resolved=100.0`；两跑与落盘结果逐字节一致（sha256 `5a4185e7…`）；合规审校独立复核通过 |
| **AC4** 负例 / 不编造来源 | 通过 | QA 终态 `AC4 PASS negatives=6 kinds=[...] missing_cov=4`；`fabricated_source_count=0`、`forbidden_source_hit_cases=0`；独立 limit=50 复跑 0 违规；合规审校复核通过 |
| **AC5** 引用校验器 | 通过 | QA 终态 `AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`；合规审校独立复核 10/10、185/185、案件 72/72；领域审校确认 185/185 无回归 |
| **AC6** 案例卡 | 通过 | QA 终态 `AC6 PASS cards=4 citations=72 quote_chars=1585 combined=6033`；领域审校复审 4/4 通过、驳回 0、B-1/B-2/B-3 关闭；合规审校复审 72/72 valid/ok、预算与体系隔离达标 |
| **AC7** 基线文档 | 通过 | QA 终态 `AC7 PASS lines=72`；关键数字与结果 JSON 一致；领域/合规审校复核无绝对路径、无长引文、诚实说明局限 |
| **AC8** 测试 | 通过 | QA 终态 `AC8 PASS total_passed=157 orig_passed=98`；`env -u XINSHEN_CORPUS_DIR` 157 passed；hostile env 59 passed；原有 98 无回归 |
| **AC9** 合规扫描 / 审校证据 | 通过（终态） | QA 终态 `AC9 PASS scanned=72 violations=0`；QA 报告/原始日志/两份复审审校报告齐备（驳回 0）；首跑 pending 已如实记录；Leader 提交后复扫见下 |

## 失败 / 遗留

- 已关闭：领域审校初审 B-1（`CASE-V05` `AF-2` 误用 → 删 `AF-2` 改 `RISK-2` 并补 §9.4 L130 引）、B-2（`CASE-V07`「看跌 FVG」事实错误 → 改「看涨 FVG」、C20 换视频原话并加课本笔误注）、B-3（`IFVG-5` 表述与案例不一致 → 删除），复审 4/4 通过；N-1..N-8 非阻塞建议已处理；QA AC9 首跑 pending（证据文件未落盘）在审校复审与 QA 报告落盘后终态复跑通过。无未关闭失败项。
- 非阻塞遗留/观察：① 上游课本 §9.6 L178 疑笔误（只读未改，案例卡已加注，建议后续课本回填勘误登记）；② `CASE-V05`「5 分钟」限定词无直接短引（可选润色）；③ C9 检查脚本对审校「驳回/通过」判定在边界叙述句上偏宽（本迭代已用实质复审 + 终态复跑证真，建议后续 REQ 版本收紧）；④ 检索基线仅覆盖书面语料，不读行情/交割单（L0）也不做语义拒答（属 Iteration 5–8）；未打 tag/Release（属 Iteration 9）。

## 来源引用

- `docs/development-plan.md` v0.4 §4 S2/S3/S4、§4.1、§5 Iteration 4
- `CLAUDE.md` §1–§4
- `docs/requirements/REQ-20261229-04-retrieval-citations.md` v1.0 §4–§6、§5.1 C1–C9
- `docs/iterations/ITER-20261229-01-sources-audit.md`、`ITER-20261229-02-cleaning-v0.md`、`ITER-20261229-03-rules-v0.md`
- `docs/sources/citation-conventions.md`、`docs/sources/chunk-schema.md`、`docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`
- `knowledge/source_manifest.json`、`config/cleaning.yaml`、`evals/seed/retrieval_queries.json`、`evals/seed/citation_cases.json`
- QA/审校报告路径见上；语料只读根 `$XINSHEN_CORPUS_DIR`

## 产物路径

- `src/premise_distill/retrieval/`（`__init__.py`、`index.py`、`features.py`）、`scripts/build_index.py`
- `src/premise_distill/citations.py`
- `evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`evals/results/retrieval-v0.json`
- `docs/evals/retrieval-baseline.md`
- `knowledge/cases/CASE-V01.md`、`CASE-V05.md`、`CASE-V07.md`、`CASE-V35.md`
- `tests/test_citations.py`、`tests/test_retrieval.py`、`tests/test_cases_knowledge.py`
- `docs/testing/ITER-20261229-04-retrieval-citations-test-plan.md`、`docs/testing/ITER-20261229-04-retrieval-citations-test-report.md`、`docs/testing/ITER-20261229-04-retrieval-citations-raw/C1-C8-raw.log`、`C1-C9-final.log`
- `docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md`、`docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md`
- `docs/requirements/REQ-20261229-04-retrieval-citations.md`、`docs/iterations/ITER-20261229-04-retrieval-citations.md`
- 本地派生（gitignored，不提交）：`data/index.sqlite`、`data/cleaned/`

## 交付后复核（2026-12-29，Leader 提交后）

- 提交 `837a4af`（`feat(retrieval): add local retrieval, citation validator and case cards [ITER-20261229-04-retrieval-citations]`，25 文件 / +8,339 行）。
- 提交后在已提交工作区复跑 REQ §5.1：`REQ_EXIT=0`，AC1–AC9 全 PASS（`AC1 PASS files=6 pending=148`；`AC2 PASS chunks=18364 sources=103 digest=bdaa8bdc7eba`；`AC3 PASS hits=20/20 recall=1.0 unresolved=0 checked=1300`；`AC4 PASS negatives=6 kinds=['cross_system', 'missing_source', 'nonexistent_source', 'off_topic'] missing_cov=4`；`AC5 PASS seed=10/10 rules=148/148 terms=37/37 probes=16 pbad=0`；`AC6 PASS cards=4 citations=72 quote_chars=1585 combined=6033`；`AC7 PASS lines=72`；`AC8 PASS total_passed=157 orig_passed=98`；`AC9 PASS scanned=72 violations=0`）。
- 无环境变量 `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`：`157 passed`。
- CI 同口径 `git ls-files` 卫生/隐私扫描：`TRACKED 148 SCANNED 148 PROBLEMS 0`，exit 0。
- 结论：AC1–AC9 9/9 通过，可合并入 main。
