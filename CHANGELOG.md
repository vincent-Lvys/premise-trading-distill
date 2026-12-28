# Changelog

本文件记录本项目的所有重要变更。格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### Added

- **ITER-20261228-00-iteration0**（Iteration 0 — 项目骨架 + 团队 + 评测骨架）：
  - Git 仓库初始化（默认分支 `main`，远程 `vincent-Lvys/premise-trading-distill`）。
  - 项目骨架文件：`.gitignore`、`LICENSE`（代码 MIT；文档/知识卡 CC BY 4.0 说明）、`README.md`、`CHANGELOG.md`、`pyproject.toml`、`.github/workflows/ci.yml`。
  - 团队角色定义 `.claude/agents/*.md`（10 个角色）与最小团队配置模板（`.claude/agents/README.md`）。
  - 需求/测试目录模板：`docs/requirements/README.md`、`docs/testing/README.md`。
  - 评测骨架：`evals/schema/`、`evals/run_all.py`（支持 `--suite schema`）。
  - 合成样例占位与基础测试：`tests/fixtures/synthetic/`、`tests/`。
  - 迭代留痕：`docs/iterations/ITER-20261228-00-iteration0.md`、`docs/testing/` 测试计划/报告/原始日志、`docs/reviews/` 独立审校报告。

- **ITER-20261229-01-sources-audit**（Iteration 1 — 来源登记 + 语料审计 + 评测种子集）：
  - 来源清单 `knowledge/source_manifest.json`（109 条来源 + 5 条缺稿；只含元数据与 sha256，不含原文）与 `scripts/audit_corpus.py`（标准库只读可复现审计：65 文字稿 / 4,137 时间码段 / 13 课本 / 26 Notion / 18,799 Discord 去重 / 1,105,074 字符）。
  - 引用规范 `docs/sources/citation-conventions.md` 与审计报告 `docs/sources/corpus-audit-v0.md`。
  - 评测种子集 `evals/seed/`：检索 20、引用正反例 10、拒答 15、规则三态 9、合成交割单 6 行 + 记录层复盘 L0、教学问答 3；校验脚本 `scripts/validate_seed_evals.py` 与 `docs/evals/seed-notes.md`。
  - 测试 `tests/test_audit_corpus.py`、`tests/test_seed_evals.py`（全量 pytest 43 passed）。
  - 迭代留痕：`docs/requirements/REQ-20261229-01-sources-audit.md`（v1.2）、`docs/iterations/ITER-20261229-01-sources-audit.md`、`docs/testing/`、`docs/reviews/`。

- **ITER-20261229-02-cleaning-v0**（Iteration 2 — 语料清洗管线 v0）：
  - 确定性清洗包 `src/premise_distill/cleaning/`（解析 / 规范化 / 页眉页脚与模板清理 / 低信息标记 / 结构切片 / 确定性上下文头 / 双轨 `text_raw` + `text_index` / 令牌与 PII 掩码）与入口 `scripts/clean_corpus.py`、校验 `scripts/verify_cleaning.py`（determinism / provenance / accounting / hygiene / gaps / all）、配置 `config/cleaning.yaml`。
  - 最小 FTS5 `trigram` 索引与中文切词 `retrieval_smoke.py`、消融脚本 `scripts/eval_cleaning_retrieval.py`、实测结果 `evals/results/cleaning-v0.json`（20 条种子查询：raw recall@5 0.95、cleaned recall@5 1.00）。
  - 清洗实测：`input_units=23530` = indexed 17,115 + excluded 2,570 + duplicate 204 + merged 3,641；`chunks=18364`；`valid_quotes=5/5`；报告 `docs/sources/cleaning-report-v0.md` 七节（determinism / provenance / accounting / hygiene / ablation / tokenizer / gaps）、规范 `cleaning-spec-v0.md`、字段契约 `chunk-schema.md`。
  - 测试 `tests/test_cleaning.py`、`tests/test_cleaning_ablation.py`、合成 fixture `tests/fixtures/cleaning/`（13 文件 12,998 字节）；全量 pytest 85 passed（原有 43 无回归）；可选依赖 PyYAML（`pyproject.toml` + CI 安装）。
  - 迭代留痕：`docs/requirements/REQ-20261229-02-cleaning-v0.md`（v1.0）、`docs/iterations/ITER-20261229-02-cleaning-v0.md`（AC1–AC8 8/8 通过）、`docs/testing/`、`docs/reviews/`（领域与合规审校初审各 1 项阻塞，修复后复审通过）。

- **ITER-20261229-03-rules-v0**（Iteration 3 — 规则手册 v0）：
  - 机读规则库 `knowledge/rules/a-plus-rubric.json`：38 条规则（A+ 7 特征 AF-1..7、低质量 7 条 LQ-1..7、A+/A-/B 分档 TIER 3、IFVG 5、CISD 5、RISK 6、REVIEW 5），每条带 `citations[]`、三态 `verified/unverified/conflict`、强度 `硬性/建议/主观`、`decision_eligible`（verified 36 / unverified 1 / conflict 1）；148 条短引 100% 回查源文件（最大 68 字符、总 3,655 字符）；不造加权总分。
  - 阅读版手册 `knowledge/rules/a-plus-checklist.md`（72 行，含未核实分区）、`entry-models.md`（146 行）、`risk-and-review.md`（157 行）、术语表 `knowledge/terminology.md`（22 条术语、37 条引用、Micro/Macro Time 同义互指）、抽取报告 `docs/sources/rules-v0-report.md`（含 27 条旧稿引语核查：27 条精确命中 0/27、全部不可用，未进入 verified 引文）。
  - 校验脚本 `scripts/validate_rules.py`（标准库只读）与 `tests/test_rules_knowledge.py`（13 个合成测试）；全量 pytest 98 passed（原 85 无回归）；公开引文总字符 4,448 ≤ 12,000。
  - 迭代留痕：`docs/requirements/REQ-20261229-03-rules-v0.md`（v1.0）、`docs/iterations/ITER-20261229-03-rules-v0.md`（AC1–AC8 8/8 通过）、`docs/testing/`、`docs/reviews/rule-review-v0.md`（领域审校逐条 38/38 通过、驳回 0）、`docs/reviews/ITER-20261229-03-rules-v0-compliance-review.md`（合规审校通过）。

- **ITER-20261229-04-retrieval-citations**（Iteration 4 — 本地检索 + 引用校验 + 最小案例卡）：
  - 正式本地检索 `src/premise_distill/retrieval/`（`RetrievalIndex.build/open/search`：FTS5 trigram + `term_aliases` 双向扩展 + 短词 LIKE 兜底 + IDF 重排；只索引 `text_index`，不返回正文）与 `scripts/build_index.py`（`data/cleaned/chunks.jsonl` → 本地 gitignored `data/index.sqlite`，`index_digest=bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8`，18,364 chunks / 103 sources）。
  - 引用校验器 `src/premise_distill/citations.py`（`CitationValidator` + `python3 -m premise_distill.citations` CLI，只读 manifest 与 `$XINSHEN_CORPUS_DIR` canonical 原始层；13 步短路、11 个原因码）；种子 `evals/seed/citation_cases.json` 10/10 匹配（5 valid + 5 invalid 原因码全对），规则库 148 + 术语表 37 既有引用 185/185 valid/ok。
  - 检索黄金集 `evals/retrieval_golden.json`（20 正例 + 6 负例 RN-01..RN-06，覆盖 missing_source 4 个缺稿 ID、nonexistent_source `XS-V99`、off_topic、cross_system）、评测脚本 `evals/run_retrieval_eval.py`、受控结果 `evals/results/retrieval-v0.json` 与基线文档 `docs/evals/retrieval-baseline.md`（72 行）：`recall_at_5=1.0`（20/20 ≥ 0.90）、`percent_resolved=100.0`（1,300 命中 0 unresolved / 0 missing）、负例编造来源 0；两次评测输出逐字节一致。
  - 最小案例卡 4 张 `knowledge/cases/CASE-{V01,V05,V07,V35}.md`（共 72 条短引、1,585 字符，全部回源 valid/ok；与规则 3,655 + 术语 793 合计 6,033 ≤ 12,000；按领域审校初审 B-1/B-2/B-3 修订后复审 4/4 通过）。
  - 测试 `tests/test_citations.py`（16）、`tests/test_retrieval.py`（32）、`tests/test_cases_knowledge.py`（11，纯合成无 env 可跑）；全量 pytest 157 passed（原有 98 无回归）。
  - 迭代留痕：`docs/requirements/REQ-20261229-04-retrieval-citations.md`（v1.0，AC1–AC9）、`docs/iterations/ITER-20261229-04-retrieval-citations.md`（AC1–AC9 9/9 通过）、`docs/testing/`（测试计划/报告/`C1-C8-raw.log`/`C1-C9-final.log`）、`docs/reviews/ITER-20261229-04-retrieval-citations-domain-review.md`（初审不通过 3 阻塞 → 复审通过、驳回 0）、`docs/reviews/ITER-20261229-04-retrieval-citations-compliance-review.md`（通过、复审更新、驳回 0）。
