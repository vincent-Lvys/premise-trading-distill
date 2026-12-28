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
