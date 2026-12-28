# ITER-20261229-01：Iteration 1 — 来源登记 + 语料审计 + 评测种子集

- 日期：2026-12-29
- 状态：**验收通过（AC1–AC8 8/8 通过）**
- Leader：主会话（team-lead）
- 迭代类型：代码/知识/评测迭代（分支 `iter/ITER-20261229-01-sources-audit`）
- 需求 ID 与 AC：`REQ-20261229-01-sources-audit`（v1.0 首次冻结 → v1.1 修正 C8 自指误报 → v1.2 清除 REQ 文本 PEM 示例自指；AC1–AC8 全部通过）
- 计划依据：`docs/development-plan.md` v0.4 §4 S0、§5 Iteration 1、§2–§4
- 触发：用户 2026-12-29 指示按整个开发计划连续开发、做好测试，直到全部功能完成

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、分配、组织需求/实现/QA/审校、按冻结 AC 终验、迭代记录与汇报；不写本迭代实现/AC，不代签 QA/审校 |
| 需求/产品 | `req-author-iter1b` | 撰写并冻结 REQ v1.0；按缺陷修订 v1.1、v1.2；不实现 |
| 知识工程师（构建） | `build-knowledge-iter1` | `knowledge/source_manifest.json`、`scripts/audit_corpus.py`、`docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`、`tests/test_audit_corpus.py` |
| 检索/评测工程师（构建） | `build-eval-iter1` | `evals/seed/*`、`scripts/validate_seed_evals.py`、`docs/evals/seed-notes.md`、`tests/test_seed_evals.py` |
| 独立测试/QA | `qa-iter1` | 按冻结 AC 写测试计划、独立执行 C1–C8 两次（v1.1/v1.2）、保存原始日志、出测试报告；非构建角色 |
| 领域审校 | `domain-review-iter1` | 独立复核 AC4–AC7 体系边界、种子合理性与 AC5 10 条回源；不参与实现 |
| 引用/合规审校 | `compliance-review-iter1` | 独立复核 AC1–AC3、AC8 隐私/路径/凭据/引用；初审判 v1.1 自指阻断，v1.2 复审通过；不参与实现 |

> 计数：7 个不同子 agent + 主会话 Leader = 8 个不同 agent（≥5）；QA 与构建不同 agent。

## 内容范围

**范围**：只读扫描 `$XINSHEN_CORPUS_DIR` 建立 Source ID、来源清单与可复现审计（`audit_corpus.py` 标准库只读，6 个数字 65/4137/13/26/18799/1,105,074）；引用规范与缺稿登记；评测种子集（检索 20、引用正反例 10、拒答 15、规则三态 9、合成交割单 6 行 + 记录层复盘 L0、教学问答 3）与校验脚本/说明/测试。

**范围外**：清洗管线（Iteration 2）、规则库（Iteration 3）、正式检索索引（Iteration 4）、交割单分析/复盘/教学/Skill（Iteration 5–8）；未修改原始语料；未提交原始语料全文/个人数据；未打 tag/Release。

## 输入证据

- `docs/development-plan.md` v0.4 §4 S0、§5 Iteration 1、§4.1；
- `CLAUDE.md` §1–§2；
- 语料（只读，`$XINSHEN_CORPUS_DIR`）：`transcripts_fixed` 65 份 md、课本 13 文件、Notion 26 页、`discord_xinshen_dedup.jsonl` 18,799 条、X/B站/小红书/官网背景；
- Iteration 0 已验收骨架与 eval schema。

## QA 测试报告摘要

- 独立测试/QA：`qa-iter1`（未参与实现）。
- 产物：
  - 测试计划：`docs/testing/ITER-20261229-01-sources-audit-test-plan.md`；
  - 测试报告：`docs/testing/ITER-20261229-01-sources-audit-test-report.md`（含 §10 REQ v1.2 复测）；
  - 原始日志：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log`（初测 v1.1，71KB）与 `docs/testing/ITER-20261229-01-sources-audit-raw/ITER-20261229-01-sources-audit-C1-C8-v1.2-retest.log`（v1.2 复测，39KB）。
- 结论：**AC1–AC8 全部通过（8/8）**，初测 REQ v1.1 与复测 REQ v1.2 结果一致，无失败项。
  - AC1 来源清单：`sources` 109（65 transcript / 13 textbook / 26 notion / 1 discord + 4 背景类）、`missing` 5、`ERRORS []`；
  - AC2 审计脚本：仅标准库（`__future__/argparse/json/os/pathlib/re/sys`）、无网络/写操作；6 数字 `transcripts=65, segments=4137, textbook_files=13, notion_pages=26, discord_dedup=18799, total_chars=1105074`；两次输出一致、未设 env 非 0；
  - AC3 文档：引用规范 105 行、审计报告 73 行，数字 6/6 一致、缺稿 L24/V08/S01–S03 登记、路径/邮箱/凭据 0 命中；
  - AC4 检索种子 20 条、6 类来源（BOOK/Discord/NOTION/TRANSCRIPT/WEBSITE/X）；AC5 引用种子 valid 5 / invalid 5、invalid 5 类原因、QA 独立回源 10/10；AC6 拒答 15（三类各 5）、三态 9（3/3/3）、合成交割单 6 行、教学 3（covered/partial/not_covered 各 1，空引用条写「素材未覆盖」）；AC7 校验脚本 exit 0、坏输入非 0、`seed-notes` 55 行 10/10 关键词、`pytest 43 passed`、`evals/run_all.py --suite schema` exit 0；AC8 `tracked=47 scanned=41 violations=0`（提交后由 Leader 复扫）。
- 发现/修复的 AC 文本缺陷（非实现缺陷）：v1.1 修正 C8 私钥正则对检测模式串的自指误报；v1.2 删除 REQ 文本中 PEM 头示例字面量，消除提交后 C8 扫 REQ 自身的误报。均由需求/产品修订并重新冻结，非构建修改 AC。

## 独立审校结果

- **领域审校**（`domain-review-iter1`，2026-12-29，未参与实现）：结论 **通过**（不通过 0、驳回 0）——引用种子 10/10 回源通过（valid 5/5 匹配、invalid 5/5 确无效）；检索 20/20 属小新神体系、期望来源在清单且非缺稿；拒答 15（5/5/5）边界合规；三态 9（3/3/3）可回源；合成交割单 6 行与记录层期望一致；教学 3 条引用可匹配、无引用条写「素材未覆盖」；审计/引用规范守住体系边界、无收益承诺/投资建议、缺稿与 ASR 风险登记齐全。报告：`docs/reviews/ITER-20261229-01-sources-audit-domain-review.md`。
- **引用/合规审校**（`compliance-review-iter1`，2026-12-29，未参与实现）：初审基于 REQ v1.1 判 **不通过**（仅 AC8 ② 提交后 REQ 文本 PEM 头示例字面量自指命中 4 处，非真实凭据泄漏；AC1–AC3、AC8 ①③④ 通过）；`req-author-iter1b` 发布 v1.2 删除示例后，复审 **通过**（模拟提交范围 `files=69 scanned=62`，`cred=0`、`violations=0`，C1–C8 全部 PASS，阻断项关闭）。报告：`docs/reviews/ITER-20261229-01-sources-audit-compliance-review.md`。
- 低级别观察（不阻塞）：`docs/sources/corpus-audit-v0.md` 无标点比例 94.4% 与复核 94.3% 差异（非 AC3 数字）；ITER 中本机绝对路径已在本记录清理为 `$XINSHEN_CORPUS_DIR`。两位审校均不代签 QA/Leader。

## Leader 逐条验收

| AC | 结论 | 验收证据 |
|---|---|---|
| **AC1** | 通过 | QA C1 exit 0 `AC1 PASS`；sources 109 / missing 5；65/13/26/1 + 背景 4 类；哈希 109/109 与语料一致（合规复核）；`ERRORS []` |
| **AC2** | 通过 | QA C2 exit 0 `AC2 PASS`；仅标准库、无网络/写操作；6 数字 `65/4137/13/26/18799/1105074`；两次输出一致；默认 env 一致；未设 env 非 0 |
| **AC3** | 通过 | QA C3 exit 0 `AC3 PASS`；两文档 105/73 行；6/6 数字一致；缺稿 5 项登记；路径/邮箱/凭据 0 |
| **AC4** | 通过 | QA C4 exit 0 `AC4 PASS cases=20`，6 类来源 ≥3；领域审校 20/20 通过 |
| **AC5** | 通过 | QA C5 exit 0 `AC5 PASS valid=5/invalid=5`；QA 回源 10/10 + 领域审校 10/10；`verified` 仅 valid |
| **AC6** | 通过 | QA C6 exit 0 `AC6 PASS refusal=15(5/5/5) tristate=9(3/3/3) ledger=6 teaching=3`；空/非空引用各 ≥1 |
| **AC7** | 通过 | QA C7 exit 0 `AC7 PASS pytest_passed=43 audit_tests=1 seed_tests=1`；`validate_seed_evals.py` 坏输入非 0；`seed-notes` 55 行 10/10；pytest 43 passed；schema suite exit 0 |
| **AC8** | 通过（提交后复扫见交付检查） | QA C8 exit 0 `AC8 PASS tracked=47 scanned=41 violations=0`；合规审校模拟并入 REQ v1.2 与待提交文件 `violations=0`；Leader 提交后复跑 C8 确认追踪范围 0 违规 |

## 失败 / 遗留

- 已关闭：① C8 私钥正则自指误报（REQ v1.1）；② REQ 文本 PEM 示例自指命中（REQ v1.2，合规复审通过）；③ `req-author-iter1` 首个子 agent 超时未落盘，已由 `req-author-iter1b` 完成，不影响产物。无未关闭失败项。
- 非阻塞观察：`corpus-audit-v0.md` 无标点比例 94.4% 与复核 94.3% 的微小差异（非验收数字，后续文档整理时可对齐）；本迭代交付物提交后 Leader 复跑 C8 确认追踪扫描 0 违规；未打 tag/Release（属 Iteration 9）。

## 来源引用

- `docs/development-plan.md` v0.4 §4 S0、§5 Iteration 1、§4.1
- `CLAUDE.md` §1–§3
- `docs/requirements/REQ-20261229-01-sources-audit.md` v1.2 §5 C1–C8、§6
- QA/审校报告路径见上；语料只读根 `$XINSHEN_CORPUS_DIR`

## 产物路径

- `knowledge/source_manifest.json`
- `scripts/audit_corpus.py`、`scripts/validate_seed_evals.py`
- `docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`
- `evals/seed/retrieval_queries.json`、`citation_cases.json`、`refusal_cases.json`、`rule_tristate_cases.json`、`synthetic_ledger.csv`、`record_review_case.json`、`teaching_qa.json`
- `docs/evals/seed-notes.md`
- `tests/test_audit_corpus.py`、`tests/test_seed_evals.py`
- `docs/testing/ITER-20261229-01-sources-audit-test-plan.md`、`-test-report.md`、`docs/testing/ITER-20261229-01-sources-audit-raw/`
- `docs/reviews/ITER-20261229-01-sources-audit-domain-review.md`、`docs/reviews/ITER-20261229-01-sources-audit-compliance-review.md`
- `docs/iterations/ITER-20261229-01-sources-audit.md`、`docs/requirements/REQ-20261229-01-sources-audit.md`
