# premise-trading-distill

> 当前版本 `v0.1.0`（2026-12-29 发布）。小新神 Premise Trading / ICT 实盘公开语料的蒸馏工具包：可开源、可溯源、可复核。全部内容仅供学习研究，不构成投资建议。

## 项目简介

`premise-trading-distill` 把小新神（Premise Trading / ICT 实盘，NQ/ES 日内）的公开语料与《课本》蒸馏为一个可开源、可溯源、可复核的工具包：

- **可开源**：仓库只包含代码、Skill、规范文档、评测种子、聚合统计与合成样例；**原始语料不入库**。
- **可溯源**：规则、案例与教学回答的每条引用都带 `source_id` / `file` / `locator` / `quote` 四字段，并可用 `CitationValidator` 回源校验。
- **可复核**：三个能力均为确定性纯函数（同一输入两次输出逐字节一致），配套 11 个评测门禁套件与 CI 门禁。

当前版本为 `v0.1.0`：三个能力均已交付并在 v0.1.0 可用；本工具**不读行情、不联网、不下单、不预测方向、不承诺收益**，不是投资顾问，也不提供任何交易指令。

## 三个能力

| 场景 | 输入 | 输出 |
|---|---|---|
| 历史进场/离场记录分析 | 交割单或交易记录 CSV/XLSX（NQ/MNQ/ES/MES），可选 17 键 L1 用户上下文 JSON | 进场分析报告（JSON/Markdown）：38 条规则 Finding、9 项固定无法验证项、引用与问题清单 |
| 历史复盘 | 交割单路径与可选期间（`--start` / `--end`） | 记录层（L0）复盘报告：时间线、规则对照、做对/做错/待确认、复盘问题与下一步清单；声明「未读取行情」 |
| ICT 教学 | 自然语言问题 | 带引用分层的教学回答：`behavior` / `coverage` / `claims` / `citations`；未覆盖标 `素材未覆盖`，越界请求拒答或分列来源 |

三个能力均已交付并在 v0.1.0 可用。它们只做记录层与公开知识资产的分析：**不读行情、不联网、不下单、不预测方向、不承诺收益**；无法从记录判定或素材未覆盖时标注 `unknown` / `素材未覆盖`，不凭模型记忆补写。

## 当前状态

`v0.1.0` 的发布内容概要：

- 三个能力：`premise_distill.ledger` + `premise_distill.review.entry_review`（历史进场/离场记录分析）、`premise_distill.review.history_review`（历史复盘 v0 记录层）、`premise_distill.tutor`（ICT 教学 v0）；
- Skill 封装 `skills/premise-trading/`（7 文件）与安装/校验脚本 `scripts/install_skill.py`、`scripts/validate_skill.py`；
- 端到端 `合成` demo：`make demo` 生成 `examples/demo/` 5 个产物；
- 全量评测：`evals/run_all.py` 的 11 个门禁套件（合计 429 项检查），结果 `evals/results/v0.1.0.json` 与报告 `docs/evals/eval-report-v0.1.md`；
- CI 门禁、全历史 + n-gram 指纹扫描与开源发布材料（`README.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`docs/releases/v0.1.0.md`）。

评测与测试结果摘要（详见 `docs/evals/eval-report-v0.1.md` 与 `evals/results/v0.1.0.json`）：

- 检索回放 `recall@5` = 1.00（阈值 0.90；20 正例 + 6 负例）；
- 引用结构可解析 100%（10 条种子 + 318 条知识资产引用 = 328 项，`corpus=unset` 结构校验；可选 `citations_corpus` 套件回源校验 328/328）；
- 拒答 15/15 满足契约（`coverage=not_covered`、0 引用；字面 `素材未覆盖` 作用于教学边界答案 TQ-02、TQ-03 与域内未覆盖回答）；
- 规则三态 13/13（9 条种子 + 4 项引擎探针）；
- 禁用词 0（9 个收益承诺词 + 8 个行情方向词零字面量）；
- 引文预算 7,373 / 12,000 字符，单条 ≤120 字符、实测最大 68 字符；
- 全量 `pytest` ≥650 项（既有 586 项零回归 + Iteration 9 新增 4 个测试文件 ≥64 项）。

## 快速开始

依赖 Python ≥3.10；运行时无第三方依赖（`pyproject.toml` 中 `dependencies = []`），测试与可选的本地清洗路径需要 `pytest` 与 `PyYAML`（`python3 -m pip install pytest PyYAML`）。

```bash
# 安装测试依赖
python3 -m pip install pytest PyYAML

# 运行全量测试（等价于 make test）
pytest
# 或
make test

# 运行 11 个全量评测门禁套件（无原始语料、无 data/ 也可运行）
python3 evals/run_all.py --suite all

# 生成端到端 demo 的 5 个产物到 examples/demo/（合成交割单，不需要原始语料）
make demo
```

说明：

- `python3 evals/run_all.py --suite all` 末行输出 `EVAL_ALL PASS suites=11 passed=429 failed=0`；加 `--check evals/results/v0.1.0.json` 可逐字节比对入库结果；加 `--out <路径>` 可写出结果 JSON。
- 本机没有 `make` 时，可直接执行 `Makefile` 中对应 recipe 的等价命令，例如 `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir examples/demo`。
- `make demo` 的 5 个产物为 `examples/demo/entry-review.md`、`examples/demo/history-review.md`、`examples/demo/teach-answer.md`、`examples/demo/refusal-out-of-scope.md`、`examples/demo/separate-sources.md`。
- 三个能力的直接用法见 `docs/usage/entry-review.md`、`docs/usage/history-review.md`、`docs/usage/teach.md`、`docs/usage/skill.md`、`docs/usage/demo.md`。

## 安装 Skill

`skills/premise-trading/SKILL.md` 是 Claude Code 目录式 Skill 入口。安装脚本只写 `<target>/premise-trading/`，不写入仓库，重复执行幂等（内容未变时输出 `UNCHANGED`）：

```bash
# 必填 --target；--dry-run 只报告不写盘；--force 仅替换本 skill 目录
python3 scripts/install_skill.py --target ~/.claude/skills
python3 scripts/install_skill.py --target ~/.claude/skills --dry-run
python3 scripts/install_skill.py --target ~/.claude/skills --force
```

安装后 Claude Code 读取 `skills/premise-trading/SKILL.md` 的 `description` 与正文触发条件，按三个场景触发：历史进场/离场记录分析、历史复盘、ICT 教学；越界请求（个股推荐、实时交易指令、收益承诺、域外任务、跨体系对比）按拒答或分列来源处理。结构自检：`python3 scripts/validate_skill.py`（通过时输出 `SKILL_VALIDATION PASS checks=11 failed=0`）。Skill 需在完整仓库（含 `src/premise_distill/`、`knowledge/`、`templates/`）上运行。

## 可选：接入真实语料

本仓库不包含原始语料。如需在本地使用自己合法持有的语料，通过环境变量 `XINSHEN_CORPUS_DIR` 只读接入（`data/` 已被 `.gitignore` 忽略，不提交、不随仓库分发）：

```bash
export XINSHEN_CORPUS_DIR=/path/to/your/corpus
# 1) 清洗：生成 data/cleaned/（引用层 + 检索层 + 排除项 + 清洗报告）
python3 scripts/clean_corpus.py
# 2) 建索引：生成 data/index.sqlite（本地 FTS5 索引）
python3 scripts/build_index.py
# 3) 可选：对知识资产引用逐条回源校验（未设置或无效时打印 SKIP 并退出 0）
python3 evals/run_all.py --suite citations_corpus
```

- `scripts/clean_corpus.py` 与 `scripts/build_index.py` 为确定性、只读输入的本地脚本；`data/cleaned/` 与 `data/index.sqlite` 只存在于本地，不入库。
- `CitationValidator`（`premise_distill.citations`）在拥有原始语料时按 manifest 回源校验 `source_id` / `file` / `locator` / `quote`；未设置 `XINSHEN_CORPUS_DIR` 时评测自动降级为结构校验或 `SKIP`。
- 本地有 `data/index.sqlite` 与 `data/cleaned/` 时，可运行 `python3 evals/run_all.py --suite retrieval_live` 做实时索引重跑；否则该可选套件打印 `SKIP` 并退出 0。

## 目录结构

| 路径 | 内容 |
|---|---|
| `src/premise_distill/` | 确定性工具包：`cleaning`、`ledger`、`retrieval`、`citations`、`review`（`entry_review`、`history_review`）、`tutor` |
| `knowledge/` | 公开知识资产：`rules/`（38 条规则的 `a-plus-rubric.json` 与阅读版手册）、`terminology.md`、`cases/`（4 张案例卡）、`teaching/`（5 张教学卡）、`source_manifest.json`、`corpus_fingerprints.json`（只存哈希的 n-gram 指纹） |
| `evals/` | 种子与评测：`seed/`、`retrieval_golden.json`、`run_all.py`、`results/`（`retrieval-v0.json`、`cleaning-v0.json`、`v0.1.0.json`） |
| `scripts/` | 入口脚本：`clean_corpus.py`、`build_index.py`、`demo.py`、`install_skill.py`、`validate_skill.py`、`scan_history.py`、`build_leakage_fingerprints.py` 等 |
| `skills/premise-trading/` | Skill 封装（7 文件）：`SKILL.md`、`references/`、`scripts/` |
| `examples/` | `demo/` 5 个端到端产物、`reports/` 样例报告、`synthetic-ledger.csv`（`合成` 数据） |
| `tests/` | 单元测试、合成 fixtures 与合规/发布文档测试 |
| `docs/` | 计划、`requirements/`（需求）、`iterations/`（迭代记录）、`testing/`（QA）、`reviews/`（审校）、`usage/`（使用说明）、`evals/`（评测报告）、`releases/`（发布说明） |
| `.github/workflows/ci.yml` | GitHub Actions 完整门禁 |
| `Makefile` | 本地入口：`demo`、`demo-check`、`skill-check`、`test`、`eval`、`eval-check`、`scan-history` |
| `knowledge/corpus_fingerprints.json` | 仅含 SHA-256 前缀 24 hex 的 n-gram 指纹（8,494 条，不可逆、不含原文） |

## 评测与门禁

全量评测由 `evals/run_all.py` 提供，纯 Python 标准库、离线、不读原始语料、不读 `data/`、不写仓库；11 个门禁套件按固定顺序运行：

| 套件 | 检查内容 |
|---|---|
| `schema` | 评测 schema 自检（2 项） |
| `citations` | 10 条引用种子 + 318 条知识资产引用（148 规则 + 37 术语 + 72 案例 + 61 教学）的结构与预算校验（328 项） |
| `retrieval` | 回放 `evals/results/retrieval-v0.json` 基线：20 正例 + 6 负例、`recall@5`（26 项） |
| `refusal` | 15 条拒答/分列种子契约（15/15） |
| `tristate` | 9 条规则三态种子 + 4 项引擎探针（13 项） |
| `teaching` | TQ-01..TQ-03 教学回答覆盖度、claims 与引用（3 项） |
| `record_review` | 历史复盘 v0 记录层关键指标（10 项） |
| `entry_review` | 进场分析 L0 关键指标：38 findings、0/0/32/6、160 行（10 项） |
| `demo` | `examples/demo/` 5 产物 sha256 与 `scripts/demo.py --check`（7 项） |
| `compliance` | 公开合规扫描 10 类零违规（10 项） |
| `determinism` | 5 对同输入两次输出逐字节一致（5 项） |

- 结果与报告：`evals/results/v0.1.0.json`（确定性、不含时间戳/本机路径/原文）与 `docs/evals/eval-report-v0.1.md`（逐套件表与 JSON 逐行一致）。
- 门禁阈值：引用可解析率 100%、编造来源 0、`recall@5` ≥ 0.90、拒答契约 100%（15/15）、规则三态一致率 100%（13/13）、同输入逐字节一致、禁用词 0、引文预算 7,373 / 12,000 字符、单条 ≤120 字符（实测最大 68）。
- 全历史与指纹：`scripts/scan_history.py` 只读扫描全部历史提交与当前待提交文件（路径、邮箱、凭据、n-gram 指纹、提交信息），使用 `knowledge/corpus_fingerprints.json` 的 8,494 条 24-hex 哈希指纹（shingle 120 字符 / stride 96，只存哈希、不含原文）。
- gitleaks：CI 使用固定版本 gitleaks v8.18.4（校验和验证后解压）执行 `detect --config .gitleaks.toml --log-opts="--all" --exit-code 1`，要求 0 命中；`.gitleaks.toml` 仅对 2 个既有 Iter7 原始 QA 日志中的公开产物摘要做精确窄豁免，其余默认规则全域生效。
- CI 步骤：`Run pytest` → `Run schema evals` → `Run full eval gate`（输出与入库 `v0.1.0.json` 逐字节 `cmp`）→ `Clean clone demo and tests`（干净克隆、无 `data/`、`env -u XINSHEN_CORPUS_DIR make demo` / `make demo-check` / `make test` / 全量 eval `cmp`）→ 卫生与隐私扫描（`git ls-files`）→ `History scan`（`scripts/scan_history.py`）→ `Install gitleaks` + `Run gitleaks`。
- 本地无 `make` / 无 `gitleaks` 的等价口径：按 `Makefile` recipe 用 `sh -c` 等价执行（`demo`、`demo-check`、`eval-check`、`scan-history`）；gitleaks 以标准库凭据扫描对待提交文件兜底，CI 真跑 gitleaks 的证据记入迭代记录。
- 评测输入全部为公开知识资产、评测种子与 `合成` 数据（`evals/seed/synthetic_ledger.csv`、`examples/synthetic-ledger.csv`）；不读取原始语料、不联网、不调用 LLM。

## 边界、隐私与语料不入库

- 不读行情、不联网、不下单、不预测方向、不承诺收益；所有输出仅供学习研究，不构成投资建议。
- 不混体系：不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则、原文或引用；跨体系问题只做分列来源，其他体系 `source_ids=[]`、`citations=[]`，不编造原文。
- 原始语料不入库：不包含原始视频/音频/字幕、完整文字稿、Discord 原文、Notion 全文、课本全文或真实个人交割单；只保留哈希指纹（不可逆，无法还原原文）。
- 不收录个人邮箱、真实姓名、Cookie、Token、密码等凭据；短引文仅用于署名与研究，权利归原作者（见 `THIRD_PARTY_NOTICES.md`）。
- 仓库中的 demo 与测试数据全部为合成数据（`合成` 交割单使用 2030 年虚构时间与价格），不代表真实业绩。
- `data/cleaned/`、`data/index.sqlite` 等本地派生目录已被 `.gitignore` 忽略，不提交、不随仓库分发。

## 许可证

- 代码：`MIT`，见 `LICENSE`。
- 文档与知识卡（`docs/`、`knowledge/` 下的 Markdown 与知识资产）：`CC BY 4.0`，见 `LICENSE` 末尾说明。
- 第三方短引文的权利归原作者，详见 `THIRD_PARTY_NOTICES.md`。
- 变更历史见 `CHANGELOG.md`；版本 `v0.1.0` 的发布说明见 `docs/releases/v0.1.0.md`。

## 贡献与安全

- 贡献流程、提交规范（Conventional Commits + `[ITER-...]`）、需求/QA/审校与合规红线见 `CONTRIBUTING.md`。
- 安全漏洞请按 `SECURITY.md` 通过 GitHub Security Advisories 私密报告，不要在公开 issue/PR 披露细节或凭据。
- CI 门禁与 `tests/`（原有 586 项 + Iteration 9 新增 4 个测试文件）共同约束仓库卫生、隐私、合规与确定性。

## 免责声明

本项目所有内容、代码、文档与输出**仅供学习研究**，**不构成投资建议**，也不构成任何交易邀约或收益承诺。历史自述与公开内容不代表未来结果，交易存在亏损风险；任何决策与后果由使用者自行承担。素材未覆盖或记录无法判定的内容会明确标注 `素材未覆盖` / `unknown`，不做无依据补写。
