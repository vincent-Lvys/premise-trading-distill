# premise-trading-distill

把「小新神trades / ICT 小新神 / Premise Trading（NQ/ES 日内 ICT）」的语料与课本蒸馏成一个**可开源、可溯源、可复核**的分析 Skill / 工具包。

> 本项目仅用于学习与研究，**不构成投资建议**；不提供自动下单、不预测行情价格、不承诺任何交易结果。

## 状态

- 当前阶段：**Iteration 0 — 项目骨架 + 团队 + 评测骨架**（骨架搭建中，尚未发布可用功能）。
- 版本：`v0` 尚在搭建；当前仓库只有项目骨架、团队角色定义、需求/测试目录模板、评测骨架与合成样例占位。
- v0 规划的三个能力（**尚未实现，将在后续迭代交付**，现在不可用）：
  1. 历史进场/离场记录分析：交割单解析、字段标准化、A+ 条件核对（带引用）与问题清单；
  2. 历史复盘：记录层复盘报告（无行情数据时不假装看到盘面）；
  3. ICT 教学：基于本地检索的带引用问答、分层标注与拒答（素材未覆盖时明确标注）。
- 规则与结论一律要求可溯源；语料未覆盖的内容标注「素材未覆盖」；不混用其他体系的口径。

## 语料边界（重要）

- **原始语料不入库**：本仓库不收录、不提交、不包含任何原始视频、完整文字稿、Discord 消息原文、Notion 全文、课本全文或个人交易数据。
- 原始语料由使用者自备并仅以只读方式接入本地；`data/`、清洗派生层、索引与个人交割单等本地目录已被 `.gitignore` 忽略，不入库。
- 公开仓库只提交清洗/检索/评测脚本、规范文档、聚合统计与合成 fixtures（不含原文，也不含清洗后全文）。
- 短引文仅用于注明出处，权利归原作者所有；发布前执行隐私与版权合规检查。

## 安装与开发依赖

需要 Python 3.10+（`pyproject.toml` 声明 `requires-python = ">=3.10"`）。

```bash
python -m pip install pytest
```

Iteration 0 尚无 `src/` 包；`pyproject.toml` 的 `[project.optional-dependencies] dev` 中已声明 `pytest`，后续可用 `python -m pip install -e ".[dev]"` 安装。

## 测试与评测

```bash
python -m pytest -q
python evals/run_all.py --suite schema
```

- `pytest`：运行单元测试与仓库卫生检查（例如基于 `git ls-files` 确认无 `data/` 追踪、无个人邮箱等）。
- `python evals/run_all.py --suite schema`：评测骨架的 schema 自检，在无原始语料、无 `data/` 的全新 clone 上也可运行并以退出码 0 结束。

## CI

GitHub Actions 工作流位于 `.github/workflows/ci.yml`，在 `push` 与 `pull_request` 时运行：

1. 安装依赖（`python -m pip install pytest`）；
2. 运行 `python -m pytest -q`；
3. 运行 `python evals/run_all.py --suite schema`；
4. 基于 `git ls-files` 执行仓库卫生与隐私扫描（检查 `data/`、原始语料/转写、个人邮箱与凭据形状是否被追踪）。

## 许可证

- 代码：MIT，见 `LICENSE`。
- 文档与知识卡：CC BY 4.0（见 `LICENSE` 末尾说明）。
- 第三方短引文的权利归原作者。

## 目录结构

见 `CLAUDE.md` §5 与 `docs/development-plan.md`：`docs/`（计划、需求、迭代、测试、审校、来源）、`knowledge/`（知识资产，后续迭代）、`src/`（确定性工具，后续迭代）、`evals/`、`tests/`、`scripts/`、`.claude/agents/`（团队角色定义）。

## 免责声明

本项目所有内容与输出仅供学习研究，**不构成投资建议**；交易有风险，任何决策与后果由使用者自行承担。
