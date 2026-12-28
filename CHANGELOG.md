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
