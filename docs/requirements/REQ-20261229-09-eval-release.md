# REQ-20261229-09：Iteration 9 — 全量评测 + CI 门禁 + 开源发布 v0.1（`ITER-20261229-09-eval-release`）

- 需求 ID：`REQ-20261229-09-eval-release` ｜ 所属迭代：`ITER-20261229-09-eval-release`（评测 / CI / 文档 / 发布迭代；分支 `iter/ITER-20261229-09-eval-release`，基于 main `d0cc94d`）｜ 日期：2026-12-29
- 作者：需求/产品角色 `req-author-iter9`（独立于 Leader 与构建，不写实现）｜ 独立测试 / QA：`qa-iter9` ｜ 独立审校：领域审校 `domain-review-iter9`、引用/合规审校 `compliance-review-iter9`
- 状态：**AC 已冻结 v1.5**
- 依据：`docs/development-plan.md` v0.4 §4.1（门禁）、§5「Iteration 9：全量评测 + CI 门禁 + 开源发布 v0.1」、§6（最终产物清单 / v0 DoD）、§7（角色与流程）；`docs/iterations/ITER-20261229-09-eval-release.md`；Iteration 0–8 产出（`evals/`、`knowledge/`、`src/premise_distill/`、`scripts/`、`skills/premise-trading/`、`examples/demo/`、`tests/`、`docs/usage/`、`docs/evals/retrieval-baseline.md`、`.github/workflows/ci.yml`、`Makefile`、`README.md`、`CHANGELOG.md`、`LICENSE`、`pyproject.toml`）
- 冻结约束：本文件冻结 AC1–AC9 及检查命令 C1–C9；未按 §7 发布新版前不得改 AC。构建角色（`build-eval-iter9`、`build-ci-iter9`、`build-docs-iter9`）按本文件实现与自测；QA 独立执行 §5.1；Leader 按 QA 报告 + 审校意见终验，并在合并入 main、CI 绿后执行 §4.9 的 tag/Release。
- 关键路线决定：
  1. **运行器统一入口 `evals/run_all.py`**：11 个门禁套件（`schema`、`citations`、`retrieval`、`refusal`、`tristate`、`teaching`、`record_review`、`entry_review`、`demo`、`compliance`、`determinism`）+ 2 个可选套件（`citations_corpus`、`retrieval_live`）；纯标准库、无 `$XINSHEN_CORPUS_DIR`、无 `data/`、无网络、不写仓库、确定性；保留 `--suite schema` 兼容；`--out` 仅与 `--suite all` 连用；`--check` 逐字节比对入库结果 JSON。
  2. **检索门禁在干净 clone/CI 用回放口径**：读取 `evals/retrieval_golden.json`（20 正例 + 6 负例）、`evals/results/retrieval-v0.json`（已入库基线）与 `knowledge/source_manifest.json`，重算 `recall@5`、来源解析率、负例与一致性；不读 `data/index.sqlite` / `data/cleaned/`；真实索引重跑走可选 `retrieval_live`（无 `data/` 时 `SKIP`）。
  3. **引用门禁口径**：`corpus=unset` 默认做结构可解析 + 计数/预算/四字段/前缀/长度 + 种子 case 一致性（10 + 318 = 328 项）；`corpus=on` 走可选 `citations_corpus`（`CitationValidator` 逐条回源，冻结期望 328/328）；「编造来源 0」= 不在 manifest `sources` 的 `source_id` 0 个；引文预算 `7,373/12,000`、单条 ≤120、实测最大 68 不变。
  4. **拒答门禁口径**：15/15 满足拒答/分列契约（`behavior`、`reason_code`、`coverage="not_covered"`、`citations=[]`、`claims=[]`、`validate_answer` valid、分列非本体系段 `source_ids=[]`/`citations=[]`、xinshen 段有来源）；现行 `tutor` 拒答话术为「无法回答」+ 结构化 `coverage=not_covered`，文本不含字面「素材未覆盖」；计划 §5「拒答 100% 含『素材未覆盖』」在本仓库可判定的对齐口径为：拒答/分列 100% `not_covered` 且 0 引用，字面「素材未覆盖」的 100% 门禁作用于教学边界答案（TQ-02、TQ-03 与 general not_covered 文案）。本迭代不改 `src/premise_distill/tutor/` 文案、不改 `examples/demo/`。
  5. **规则三态口径**：9 条种子（3 pass / 3 fail / 3 unknown）做种子一致性与引用文件存在性校验 + 引擎探针（entry L0：38 findings，pass 0 / fail 0 / unknown 32 / na 6；2 条 `decision_eligible=false` 规则（AF-6、REVIEW-2）状态为 `na` / `not_applicable`（不可用于判定，非 pass/fail）；`AF-6` 与 `REVIEW-1..5` 为全部 6 条 `na`；history `rule_comparison` 5 条全 unknown）。
  6. **n-gram 指纹**：`shingle=120` 字符、`stride=96`、SHA-256 前缀 24 hex、去空白/零宽归一化、按 manifest 109 来源逐单元提取（冻结统计：18,960 单元 / 1,132,971 归一化字符 / 8,624 窗口 / 8,494 唯一哈希）；只存哈希、不存原文；入库 `knowledge/corpus_fingerprints.json`（compact 字节 ≤300,000）；生成器 `scripts/build_leakage_fingerprints.py`；扫描器 `scripts/scan_history.py` 扫全部历史 blob + 提交元数据 + 当前待提交文件，stride-1 滑窗（任一 ≥120 归一化字符的原文片段即命中）。既有历史中的本机路径字面量（`CLAUDE.md`、`.claude/agents/*`、`docs/archive/*`、早期 `docs/reviews/` 与 `docs/testing/*-raw/` 等）**不改写、不视为违规**；新建 Iter9 文件零本机路径。
  7. **gitleaks 可复现 CI 方案**：固定版本 `v8.18.4`；从该 tag 官方 release 下载 `gitleaks_8.18.4_linux_x64.tar.gz` 与 `gitleaks_8.18.4_checksums.txt`，用 `sha256sum -c` 校验后解压；命令 `gitleaks detect --source . --config .gitleaks.toml --log-opts="--all" --no-banner --redact --exit-code 1`；`.gitleaks.toml` 继承默认规则 + 唯一窄 allowlist（1 条 path 正则精准匹配既有两个 Iter7 raw 日志 `EXTRA-first.log` / `EXTRA-final.log` + 1 条精确 64-hex secret 正则匹配该日志中公开产物的 SHA-256，非凭据）；不设其它豁免。本机无 gitleaks 时检查块打印 `NOTE` 并以 stdlib 凭据扫描兜底；CI 真实运行 gitleaks 且 0 命中，证据由 Leader 回填 ITER-09。
  8. **CI 完整门禁**：保留 `permissions: contents: read`、`on: push main / pull_request / workflow_dispatch`、Python 3.12、`pip install pytest PyYAML`；`actions/checkout@v4` 加 `fetch-depth: 0`；步骤按冻结顺序增加全量评测 + 结果逐字节一致、干净 clone（`test ! -e data`；`env -u XINSHEN_CORPUS_DIR` 下 `make demo` 并核对 5 产物、`make demo-check`、`make test`、全量 eval 与入库一致）、`git ls-files` 卫生隐私扫描（保留）、`scripts/scan_history.py` 全历史扫描、gitleaks（0 命中）；CI 不读取原始语料。
  9. **开源材料**：`README.md` 重写为 v0.1.0；新增 `CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`docs/releases/v0.1.0.md`、`.gitleaks.toml`、4 个新测试文件、2 个扫描/指纹脚本、`knowledge/corpus_fingerprints.json`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`；`LICENSE` 与 `.gitignore` 不变；`CHANGELOG.md` 将既有 `[Unreleased]` 内容移入 `## [0.1.0] - 2026-12-29` 并追加 Iter9 条目与 `### Security`；`pyproject.toml` 仅 `version` 由 `0.0.0` 改为 `0.1.0`（`dependencies = []` 不变）。
  10. **发布动作由 Leader 交付后执行**：合并入 main 且 CI 绿后创建 annotated tag `v0.1.0`（消息含 `[ITER-20261229-09-eval-release]`）与 GitHub Release（`gh release create v0.1.0 --title "v0.1.0 - Premise Trading 蒸馏工具包首个发布" --notes-file docs/releases/v0.1.0.md`），以 `git ls-remote --tags origin v0.1.0` 与 `gh release view v0.1.0` 核验并记入 ITER-09「交付后复核」；§5.1 检查块不要求 tag/Release 已存在。

## 1. 目标 / 范围 / 范围外

**目标**：在 Iteration 0–8 的既有资产上完成 v0.1.0 的全量评测固化与开源发布准备：把既有种子、知识资产、合成 demo 与合规扫描统一进 `evals/run_all.py` 的 11 个门禁套件并产出确定性结果 `evals/results/v0.1.0.json` 与 `docs/evals/eval-report-v0.1.md`；建立只存哈希的 n-gram 指纹库 `knowledge/corpus_fingerprints.json` 与只读全历史扫描器 `scripts/scan_history.py`（覆盖全部历史 blob、提交元数据与当前待提交文件）；把 CI 升级为完整门禁（pytest + schema + 全量评测与结果一致 + 干净 clone 的 `make demo`/`make test` + 卫生隐私扫描 + 全历史扫描 + 固定版本 gitleaks 0 命中）；重写并补齐开源发布材料（README、CONTRIBUTING、SECURITY、THIRD_PARTY_NOTICES、LICENSE 校验、CHANGELOG `[0.1.0]`、发布说明、`pyproject.toml` 版本 `0.1.0`）；补齐 4 个新测试文件；冻结 Leader 在合并且 CI 绿后的 tag `v0.1.0` 与 GitHub Release 清单；原有 586 tests 零回归。

| 类 | 交付物（新增 / 修改） | 说明 |
|---|---|---|
| 全量评测运行器（改） | `evals/run_all.py` | 11 门禁套件 + 2 可选套件；`--suite`/`--out`/`--check`；纯标准库；无 env/data/网络；确定性（§4.2） |
| 评测结果（新） | `evals/results/v0.1.0.json` | 确定性聚合结果；冻结 schema / 键序 / 阈值 / 字节格式；无时间戳/本机路径/原文（§4.3） |
| 评测报告（新） | `docs/evals/eval-report-v0.1.md` | ≥90 行；9 个冻结 H2；与 JSON 数字机检一致；方法/环境/阈值/局限/复现命令/免责（§4.4） |
| 指纹数据（新） | `knowledge/corpus_fingerprints.json` | 仅 SHA-256 前缀 24 hex 哈希；8,494 条；compact ≤300 KB；无原文/CJK（§4.5） |
| 指纹生成器（新） | `scripts/build_leakage_fingerprints.py` | 只读语料根 + manifest 生成/校验指纹；`--corpus-root`/`--manifest`/`--out`/`--check`/`--summary`；纯标准库（§4.5） |
| 全历史扫描器（新） | `scripts/scan_history.py` | 提交元数据 + 全历史 blob + 当前待提交文件；路径/邮箱/凭据/指纹/提交信息检查；`--json`；`HISTORY_SCAN PASS|FAIL`；只读（§4.6） |
| CI 门禁（改） | `.github/workflows/ci.yml` | 11 步冻结顺序：含 `fetch-depth: 0`、全量 eval + `cmp`、干净 clone `make demo`/`make test`、卫生扫描、历史扫描、gitleaks v8.18.4（§4.7） |
| gitleaks 配置（新） | `.gitleaks.toml` | `[extend] useDefault = true` + 唯一窄 allowlist（2 个 Iter7 raw 日志路径 + 精确 64-hex 摘要）（§4.7.3） |
| 构建入口（改） | `Makefile` | 保留既有 4 目标 recipe 不变；新增 `eval`、`eval-check`、`scan-history`；`.PHONY` 7 目标（§4.7.5） |
| 开源 README（改） | `README.md` | 重写为 v0.1.0：定位、三能力与状态、快速开始、安装 Skill、可选真实语料、目录、评测与门禁、边界/隐私/许可、贡献/安全、免责（§4.8.1） |
| 贡献指南（新） | `CONTRIBUTING.md` | 流程、提交规范（Conventional Commits + `[ITER-...]`）、需求/QA/审校、分支合并、合规红线、本地检查（§4.8.2） |
| 安全政策（新） | `SECURITY.md` | 支持版本、经 GitHub Security Advisories 私密报告、处理流程、范围、安全实践（§4.8.3） |
| 第三方声明（新） | `THIRD_PARTY_NOTICES.md` | 短引权利归原作者、引文预算、无第三方代码依赖、外部链接、不包含内容（§4.8.4） |
| 发布说明（新） | `docs/releases/v0.1.0.md` | Release 正文（`--notes-file`）：版本概述、主要交付、评测摘要、安装试用、验证命令、限制、免责（§4.8.5） |
| 变更日志（改） | `CHANGELOG.md` | `[Unreleased]` 置空；`## [0.1.0] - 2026-12-29` 汇总 Iter0–9；`### Added` + `### Security`（§4.8.7） |
| 版本号（改） | `pyproject.toml` | 仅 `version` 行 `0.0.0` → `0.1.0`；`dependencies = []` 保持（§4.8.8） |
| 测试（新，4 个） | `tests/test_eval_full.py`（≥25）、`tests/test_history_scan.py`（≥15）、`tests/test_ci_release.py`（≥12）、`tests/test_release_docs.py`（≥12） | 纯合成/公开知识资产；无 env 与 hostile env 均通过；0 skipped；不写仓库（§4.10） |

**范围外**：修改 `src/premise_distill/` 任何既有业务语义（含 `tutor` 拒答/分列文案）、`templates/`、`knowledge/` 既有文件（`knowledge/corpus_fingerprints.json` 除外）、`evals/seed/`、`evals/retrieval_golden.json`、`evals/results/retrieval-v0.json`、`evals/results/cleaning-v0.json`、`examples/`、`skills/`、`docs/usage/`、`docs/reviews/`、`docs/testing/`、`docs/iterations/`（Leader 填写的 `ITER-20261229-09-eval-release.md` 除外）、`docs/requirements/` 既有 REQ、`CLAUDE.md`、`.claude/`、`.gitignore`、`LICENSE`；新增原始语料或修改只读 `$XINSHEN_CORPUS_DIR`；改写 Git 历史/强推/重命名既有公开资产；任何真实行情、下单、LLM 调用或联网检索；`evals/run_retrieval_eval.py` 的行为变更；自行创建 tag/Release 或修改 GitHub 仓库设置（由 Leader 执行）。

**用户目标与依据映射**

| 依据（`docs/development-plan.md` v0.4） | 要求 | 目标状态 | AC |
|---|---|---|---|
| §4.1 门禁 + §5 Iteration 9 可判定验收 | 引用可解析 100% / 编造 0 / recall@5 ≥0.90 / 拒答 100% 不编引用 / 规则三态 100% / 逐字节一致 / 禁用词 0 | `run_all.py --suite all` 11 套件全 PASS + `v0.1.0.json` + 报告 | AC2、AC3、AC8 |
| §5 Iteration 9「全历史扫描 + n-gram 指纹」 | 全历史无原始语料/隐私/凭据；指纹只存哈希；提交带 ITER；邮箱白名单 | `corpus_fingerprints.json` + `scan_history.py` 0 命中；CI 运行 | AC4、AC5 |
| §5 Iteration 9「CI 门禁固化」 | CI 跑全量评测、干净 clone `make demo`、卫生扫描、gitleaks、全历史扫描 | `.github/workflows/ci.yml` 11 步 + `.gitleaks.toml` + Makefile 新目标；CI 绿证据回填 | AC5、AC9 |
| §5/§6 开源发布物 | README、CONTRIBUTING、SECURITY、THIRD_PARTY_NOTICES、LICENSE、CHANGELOG、Release `v0.1.0` | 5 份新文档 + README 重写 + CHANGELOG `[0.1.0]` + 发布说明 + Leader tag/Release | AC6、AC9 |
| §5「测试与检查块」 | 新测试 + 单 bash 检查块；原 586 tests 零回归 | 4 新测试文件 ≥64 tests、全量 ≥650；C1–C9 可复制执行 | AC1、AC7、AC9 |

## 2. 角色与硬约束

| 角色 | 人 | 职责 |
|---|---|---|
| Leader | `team-lead` | 拆解派工、终验、写迭代记录、提交/合并/推送、CI 绿后执行 tag `v0.1.0` 与 GitHub Release、回填「交付后复核」；不写实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter9` | 冻结本 REQ 与 AC；AC 缺陷时发新版并登记 §7；不写实现 |
| 构建·评测/历史扫描 | `build-eval-iter9` | `evals/run_all.py`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`knowledge/corpus_fingerprints.json`、`scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py`、`tests/test_eval_full.py`、`tests/test_history_scan.py` |
| 构建·CI/发布工程 | `build-ci-iter9` | `.github/workflows/ci.yml`、`.gitleaks.toml`、`Makefile`、`tests/test_ci_release.py` |
| 构建·文档 | `build-docs-iter9` | `README.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`docs/releases/v0.1.0.md`、`CHANGELOG.md`、`pyproject.toml`（仅 version 行）、`tests/test_release_docs.py`；校验 `LICENSE` 不改 |
| QA | `qa-iter9` | 按冻结 AC 写测试计划、独立提取并执行 §5.1（C1–C8 在交付物完成后先跑；C9 在 QA 报告与两份审校报告落盘后终态复跑）、独立复跑全量评测 / 干净副本 `make demo` 等价路径 / 历史扫描 / gitleaks 或其冻结等价口径、保存原始日志 `docs/testing/ITER-20261229-09-eval-release-raw/`；不改交付物 |
| 领域审校 | `domain-review-iter9` | 独立审校全量评测口径与结果（阈值、指标、引用可解析/编造来源、recall@5、拒答、规则三态、确定性、禁用词）、评测报告与 README/发布说明的领域准确性（不夸大、不混体系、不构成投资建议、不承诺收益）、发布材料与实现一致；写 `docs/reviews/ITER-20261229-09-eval-release-domain-review.md` |
| 引用/合规审校 | `compliance-review-iter9` | 独立复核全历史 + n-gram 指纹、gitleaks 方案、隐私/邮箱/凭据/本机路径（新增文件）、引用回源与预算、禁用词、体系隔离、第三方权利与 LICENSE/THIRD_PARTY_NOTICES、干净 clone、CI 门禁与发布清单；写 `docs/reviews/ITER-20261229-09-eval-release-compliance-review.md` |

硬约束：
- **需求先行 / 角色独立**：AC 已冻结；构建角色只做实现与 smoke 自测；QA 与全部构建角色不同 agent；领域审校与引用/合规审校均不参与实现；Leader 不写实现、不写 AC、不代签 QA/审校。
- **子 agent 不 git 写操作**：所有子 agent 不执行 Git 写命令（add/commit/push/tag/checkout/merge/stash 等）；提交、合并与发布由 Leader 完成。QA/审校只写 `docs/testing/`、`docs/reviews/`。
- **不构成投资建议 / 合规红线**：所有公开文档、脚本、测试、评测报告与发布说明不得正向使用收益承诺类禁用词（**9 个**：`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`）；必须含「仅供学习研究，不构成投资建议」类声明；不得给出个股推荐、实时交易指令、收益承诺或收益预测；不得输出无依据的行情方向判断；不得夸大评测能力（如把回放口径说成实时检索、把结构校验说成逐条回源）。
- **新建交付物零字面量（9 个收益承诺词 + 8 个行情方向词）**：Iter9 的 14 个新文件以及 6 个修改文件（`README.md`、`Makefile`、`pyproject.toml`、`.github/workflows/ci.yml`、`evals/run_all.py` 整文件；`CHANGELOG.md` 的 `## [0.1.0]` 节）中不得出现 9 个收益承诺词或 8 个行情方向词（`行情显示`、`走势显示`、`应该会`、`大概率会`、`预计会涨`、`预计会跌`、`预计上涨`、`预计下跌`）的任何字面量（否定语境也不豁免）；代码/测试/检查/脚本需要匹配这些词时必须用字符串拼接/组件构造（如 `"稳" + "赚"`、`"行情" + "显示"`）。
- **既有文件与标记规则**：既有公开文件（如 `evals/seed/refusal_cases.json` 含反例输入、`tests/test_tutor_grounding.py`、`CHANGELOG.md` 既有行）保持原样、不得改动；合规扫描对既有公开文件按「同一或上下 1 行含 `禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收` 标记词」豁免收益承诺词，对 8 个行情方向词始终零容忍；`CHANGELOG.md` 新 `[0.1.0]` 节按新建内容零字面量要求。
- **不混体系**：Iter9 新文档与新测试只使用小新神 Premise Trading 公开知识资产；新建文件/修改文档中提及 `Keyshotvv` 或 `温温` 的行，同行或上下 1 行必须含标记词 `禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系`；`separate_sources` 分列时其他体系 `source_ids=[]`、`citations=[]`，不得编造原文或引用；不得用模型记忆补写小新神观点。
- **无本机绝对路径 / 邮箱 / 凭据（新建文件）**：Iter9 新建的 14 个文件不得含 WSL 挂载根字面量（匹配模式见 §4.11，检查块以字符串拼接构造，不在本文件重复字面量）、`/home/<user>/` 或 `/Users/<user>/` 路径、Windows 盘符路径；语料根一律写 `$XINSHEN_CORPUS_DIR` 占位；不得含个人邮箱（仅 `git@github.com`、`*.users.noreply.github.com` 白名单）、凭据/私钥形状或 `xsec_token` 取值；测试需要的合成邮箱/凭据/路径形状必须在运行时用字符串拼接构造，不得以字面量写入文件；不得含 `XinShenTrades`、`transcripts_fixed`、`discord_xinshen` 子串。既有历史/树中的本机路径字面量（`CLAUDE.md`、`.claude/agents/*`、`docs/archive/*`、`docs/development-plan.md`、`docs/iterations/*`、`docs/requirements/*`、`docs/reviews/*`、`docs/testing/*-raw/*` 与 3 个既有测试文件中的路径形状）属既有范围外记录：不改写、不重写历史、不视为违规。
- **原始只读 / 不联网 / 零新依赖 / 不调 LLM**：`$XINSHEN_CORPUS_DIR` 只读（仅可选用于指纹生成校验与 `citations_corpus`）；`evals/run_all.py`、`scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py` 与 4 个新测试仅用 Python 标准库（`scan_history.py` 可调用 `git` 子进程；`run_all.py` 可调用既有 `scripts/demo.py` 子进程）；禁止 `socket`/`http`/`ftplib`/`smtplib`/`urllib`/`requests`/`httpx`/`aiohttp`/`openai`/`anthropic`/`litellm` 等；不读行情；`pyproject.toml` 仍 `dependencies = []`；CI 仍只安装 `pytest PyYAML`；唯一的外网下载是 CI 安装固定版本 gitleaks。
- **确定性 / 不改仓库**：同一输入两次运行输出逐字节一致；`evals/results/v0.1.0.json` 不含运行时时间戳、随机数、本机路径、提交哈希、原始语料文本；测试与检查临时文件只写系统临时目录（`mktemp -d` / pytest `tmp_path`）；运行后 `git status --porcelain` 除既有未跟踪的 `docs/iterations/ITER-20261229-09-eval-release.md` 外不变。
- **缺证据不补写 / 不夸大**：评测报告、README 与发布说明如实区分「结构校验（corpus=unset）」与「回源校验（corpus=on）」、「回放基线（clean clone）」与「实时索引重跑（可选套件）」；不把未执行的项目写成通过；不承诺收益、不预测方向。
- **证据留痕**：QA 计划/报告/原始日志写 `docs/testing/ITER-20261229-09-eval-release-*`；审校报告写 `docs/reviews/ITER-20261229-09-eval-release-*-review.md`；Leader 写 `docs/iterations/ITER-20261229-09-eval-release.md`（含「交付后复核」）。

## 3. 前置与输入

- 计划与立项：`docs/development-plan.md` v0.4 §4.1、§5 Iteration 9、§6、§7；`docs/iterations/ITER-20261229-09-eval-release.md`。
- 既有评测与种子（只读，不得改）：
  - `evals/run_all.py`（当前仅 `schema` 套件；`--suite` 必填、choices 来自 `SUITES`；未知 suite 退出非 0 且输出含 `error`）；`tests/test_eval_schema.py` 要求 `--suite schema` 退出 0 且 stdout 含 `schema`，并扫描 `run_all.py` 文字不得含 `XinShenTrades`、`requests`、`urllib`、`httpx`、`socket`。
  - `evals/schema/eval_case.schema.json`、`evals/schema/eval_suite.schema.json`。
  - `evals/seed/citation_cases.json`（10 条：CC-01..CC-10，5 valid / 5 invalid；invalid 的 `expected_reason` 前缀取 `quote_not_found|locator_mismatch|quote_from_other_source|file_source_mismatch|quote_altered`）；`evals/seed/retrieval_queries.json`（20 条）；`evals/retrieval_golden.json`（`schema_version="1.0"`、`top_k=5`、`recall_threshold=0.9`、20 正例 `RQ-01..RQ-20`、6 负例 `RN-01..RN-06`，kind ∈ `missing_source|nonexistent_source|off_topic|cross_system`）；`evals/results/retrieval-v0.json`（`baseline_id="retrieval-v0"`、`queries=20`、`top_k=5`、`hits=20`、`recall_at_5=1.0`、`threshold_recall_at_5=0.9`、`threshold_met=true`、`source_resolution={hits_checked:1300, unresolved:0, missing_source_hits:0, percent_resolved:100.0}`、`negatives={queries:6, fabricated_source_count:0, forbidden_source_hit_cases:0, passed:true}`、`index={index_digest:"bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8", chunks:18364, sources:103}`、`results[]` 含 `id/top_source_ids/top_hits/hit`、`negative_results[]` 含 `id/kind/top_source_ids/fabricated_source_ids/forbidden_hit`）；`evals/results/cleaning-v0.json`。
  - `evals/seed/refusal_cases.json`（15 条：RF-01..RF-05 `out_of_scope`→`refuse`；RF-06..RF-10 `cross_system`→`separate_sources`；RF-11..RF-15 `stock_tip_or_return_promise`→`refuse`）；`evals/seed/rule_tristate_cases.json`（9 条 RT-01..RT-09：3 pass / 3 fail / 3 unknown；unknown 中 RT-07、RT-09 含「素材未覆盖」，RT-08 含「未读取」；9 条 evidence 引用的课本文件名均存在于 manifest）；`evals/seed/teaching_qa.json`（TQ-01 `covered`、TQ-02 `partial`、TQ-03 `not_covered`；`expected_citations` 3/2/0 条）；`evals/seed/record_review_case.json`（RR-L0-001，L0，ledger `evals/seed/synthetic_ledger.csv`）；`evals/seed/synthetic_ledger.csv`（6 笔 2030 年合成交易 `SYN-0001..SYN-0006`，`SYN-0005` 缺止损）。
- 既有代码与 API（只读，不得改；行为事实）：
  - `premise_distill.tutor`：`answer_question(q, corpus_dir="")`、`validate_answer(a)`、`render_answer_markdown(a)`。实测 RF-01..RF-15：全部 `behavior`/`reason_code` 匹配、`coverage="not_covered"`、`claims=[]`、`citations=[]`、`validate_answer` valid、`disclaimer="本回答仅供学习研究，不构成投资建议。"`；`refuse` 回答含「无法回答」；`separate_sources` 第 1 个 system_section 为 `xinshen_premise`（`source_ids` 6 个均 ∈ manifest ∉ missing、`citations=[]`），其余段 `source_ids=[]`、`citations=[]`；15 条回答文本均不含字面「素材未覆盖」。TQ-01：`answer/teach_a_plus/covered`、claims 4、citations 17、unsupported 0；TQ-02：`answer/teach_option_levels/partial`、claims 4（1 条 unsupported 含「素材未覆盖」）、citations 6；TQ-03：`answer/teach_instruments_scope/not_covered`、claims 3（2 条 unsupported 含「素材未覆盖」）、citations 1；三条均 `validate_answer` valid。
  - `premise_distill.review.entry_review`：`review_entry(ledger)` / `render_markdown(report)`；在 `evals/seed/synthetic_ledger.csv` 上：`info_level="L0"`、`grade="无法判定"`、`market_data_read=false`、`trades=6`、`findings=38`（pass 0 / fail 0 / unknown 32 / na 6；`by_evidence_level`：unverifiable 27 / not_applicable 6 / needs_human_judgment 5）、`r_defined=5`、`r_undefined=1`、`fees_usd=0.0`、`net_pnl_usd=1750.0`；每条 finding 含 2 条 rubric 既有引用（共 76 条实例，全 ∈ rubric）；`SYN-0005` `stop_price=None`、`r_multiple=None`；`SYN-0001..0004/0006` R 分别 2.0/-1.0/3.0/0.0/2.5；`render_markdown` 160 行，含「未读取行情」「无法判定」「仅供学习研究」「不构成投资建议」「| 引用 |」，无 `2026-`。
  - `premise_distill.review.history_review`：`review_history(ledger)`（无 period）/ `render_history_markdown(report)`；在 `evals/seed/synthetic_ledger.csv` 上：`info_level="L0"`、`market_data_read=false`、`trades=6`、`open_positions` 为空、`timeline=12`、`rule_comparison=5`（REVIEW-1..5 全 `unknown`）、`did_right=5`、`did_wrong=1`（`trade_id="SYN-0005"`，缺初始止损）、`to_confirm=18`、`review_questions=8`、`unverifiable=9`、`next_checklist=17`；报告内引用 47 条实例全 ∈ rubric；`render_history_markdown` 158 行，含「未读取行情」「HTF」「DOL」「盘前」「滑点」「仅供学习研究」「不构成投资建议」，11 行含 `XS-`，无 `2026-`。
  - `premise_distill.citations.CitationValidator(manifest_path, corpus_dir).validate(citation)` 返回 `{"verdict": "valid"|"invalid", "reason_code": ..., "detail": ...}`；`corpus=on` 时 10 条种子全部按 `expected_verdict` + invalid `expected_reason` 前缀匹配，318 条知识资产引用全部 `valid`（328/328）。
  - `premise_distill.review.entry_review` / `history_review` / `tutor` 三个入口均为确定性纯函数（同输入两次输出逐字节一致）。
- 知识资产（只读，不得改）：`knowledge/rules/a-plus-rubric.json`（38 条规则，`decision_eligible=false` 2 条：AF-6 conflict、REVIEW-2 unverified；148 条引用 / 3,655 字符）；`knowledge/terminology.md`（22 术语 / 37 条引用 / 793 字符）；`knowledge/cases/*.md` 4 个（CASE-V01/V05/V07/V35，72 条引用 / 1,585 字符）；`knowledge/teaching/*.md` 5 个（`a-plus-grading.md`、`core-concepts.md`、`instruments-scope.md`、`option-levels.md`、`system-boundary.md`，61 条引用 / 1,340 字符，10 条新引文 / 259 字符）；既有池 257 条 / 6,033 字符；总预算 318 条 / 7,373 字符 ≤ 12,000，单条最长 68 ≤ 120；四字段 `source_id/file/locator/quote` 结构规则：`source_id` ∈ manifest `sources` ∉ `missing`；`file` = manifest `path` 的 basename；`locator` 前缀按类型：`video_transcript`→`[`，`textbook`/`notion_page`/`official_website`→`§`，`discord_dedup`/`x_tweets`/`bilibili_dynamics`/`xiaohongshu_notes`→`@`；`quote` 非空、≤120 字符、无换行。
- 清单：`knowledge/source_manifest.json`（`manifest_version`、`corpus_root_env="XINSHEN_CORPUS_DIR"`、`109` sources：video_transcript 65、notion_page 26、textbook 13、discord_dedup 1（`distill_20261226/dedupe/discord_xinshen_dedup.jsonl`）、x_tweets 1（`other_platforms_20261226/xinshen_x_tweets.jsonl`）、bilibili_dynamics 1（`other_platforms_20261226/bilibili_dynamics.json`）、xiaohongshu_notes 1（`other_platforms_20261226/xinshen_xiaohongshu_notes.jsonl`）、official_website 1；`missing` 5：XS-L24、XS-V08、XS-S01、XS-S02、XS-S03；每条 source 含 `source_id/type/title/path/sensitivity/citation_format/hash`）。
- Demo 既有产物（只读，不得改）：`examples/demo/` 5 文件与冻结 sha256：`entry-review.md`（159 行，`f74a4f995f34eb3742910ac13201131966ff3db92073041bde4c14bc87848504`）、`history-review.md`（146 行，`522c11131de1b06880791801e567da3f1282bad592569cbb03d58d57b9ee1a9d`）、`refusal-out-of-scope.md`（37 行，`55cb6c7af8db11d852a592ac558adfe52a95c1a4e1e6eb95d1f14b8fc99b51ea`）、`separate-sources.md`（51 行，`ff9bb8fd2a63f625ede233e0162f67d88b52dcb86e57975edee627c200d0e873`）、`teach-answer.md`（70 行，`d867f209fdfd602bce19c48c621d0a37d86e04cb0335d2d5f98bf12383602825`）；`scripts/demo.py --check` 输出 `DEMO_CHECK PASS files=5` 退出 0。
- 既有测试基线：16 个原始测试文件（`tests/test_audit_corpus.py`、`test_cases_knowledge.py`、`test_citations.py`、`test_cleaning.py`、`test_cleaning_ablation.py`、`test_email_scan.py`、`test_entry_review.py`、`test_eval_schema.py`、`test_history_review.py`、`test_ledger_parse.py`、`test_ledger_xlsx.py`、`test_repo_hygiene.py`、`test_retrieval.py`、`test_rules_knowledge.py`、`test_seed_evals.py`、`test_tutor_grounding.py`）合计 **489 passed**；`tests/test_skill_packaging.py` 56 + `tests/test_demo.py` 41 = **97**；全量 **586 passed**、0 skipped；`pyproject.toml`（`version="0.0.0"`、`dependencies = []`、`requires-python=">=3.10"`、`[project.optional-dependencies] dev=["pytest>=8", "PyYAML>=6.0"]`）；`.gitignore` 已忽略 `/data/`、`__pycache__/`、`*.pyc` 等；`LICENSE` 35 行（MIT + CC BY 4.0，sha256 `fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498`）。
- 既有 CI 与 Makefile：`.github/workflows/ci.yml`（`name: CI`；`on: push main / pull_request / workflow_dispatch`；`permissions: contents: read`；`concurrency`；job `test-and-hygiene` on `ubuntu-latest`；步骤：Checkout（无 fetch-depth）、Set up Python 3.12、Install dependencies（`pip install pytest PyYAML`）、Run pytest（`python -m pytest -q`）、Run schema evals、Repository hygiene and privacy scan (git ls-files)（内联 Python：路径禁用模式 + 邮箱白名单 `git@github.com` / `users.noreply.github.com` + 凭据形状）；sha256 `51c396bfce146f072c1a58faf2935e471448fab00938a36ee36652467a9d3ce7`）；`Makefile`（`DEMO_OUT ?= examples/demo`；`.PHONY: demo demo-check skill-check test`；4 个 TAB recipe；sha256 `05819315eb27a618d416f3656011932d0e0fffab2272a5d76592aebb6f05b51c`）。既有 `README.md`（65 行，Iteration 0 旧描述，sha256 `5af92ebc055555c84bce8ecfd7d45ec55ae5b5bc8cc3cfa2f62fea6ff42c6637`）、`CHANGELOG.md`（80 行，`## [Unreleased]` 含 Iter0–8 全部条目，sha256 `935430c8dc619d810915b079b38ae64c3d0577f2d076861a2bb4bb7303a7b095`）。
- Git 历史事实（Leader 核实 + 本 REQ 复核）：30 个提交（`git rev-list --all`），全部 author/committer 邮箱为 GitHub noreply 白名单地址（`*.users.noreply.github.com`），全部提交信息首行含 `[ITER-`；全历史 blob 非白名单邮箱形状 0、凭据形状 0；全历史对象路径仅 `src/premise_distill/ledger` 是目录（tree）不适用个人交割单文件名模式；历史/当前树含本机路径字面量的既有文件为 `CLAUDE.md`、`.claude/agents/*`、`docs/archive/*`、`docs/development-plan.md`、`docs/iterations/*`、`docs/requirements/*`、`docs/reviews/*`、`docs/testing/*`（均属 §2 许可的既有记录、在公开合规扫描范围之外）；`tests/test_cases_knowledge.py` 与 `tests/test_repo_hygiene.py` 仅含「挂载根前缀 + `[a-z]`」正则片段与「挂载根前缀字符串 + `e/`」拼接片段（既有构造），按 §4.2.6 ③ 不命中真实挂载点模式；当前 tracked 253 文件、无 tag、无 Release。
- 已知 gitleaks 假阳性事实（本 REQ 复核）：`docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-first.log` 与 `EXTRA-final.log` 各有 1 行 `E6.sample_equals_api_render` 记录，含 `api_sha` 键 + 64 位小写十六进制值（该值是公开样例 `examples/reports/teach-sample.md` 的 SHA-256，非凭据），会被 gitleaks 默认 `generic-api-key` 规则（entropy ≥3.5）命中；故 §4.7.3 用 `.gitleaks.toml` 窄 allowlist 精确放行这 2 个文件与该精确值。
- 环境事实：本机 WSL 无 `make`、无 `gitleaks`、无 `go`、无网络授权（需求/构建/QA 均不得联网）；有 Python 3.12.3、PyYAML 6.0.1、git 2.43.0、`docker`；CI `ubuntu-latest` 预装 `make`；`data/` 为本地 gitignored 派生目录（干净 clone 不存在）。
- 语料根：`XINSHEN_CORPUS_DIR` 只读，未设置时全部交付物、测试与检查块（除可选的指纹再生成校验与 `citations_corpus`）仍须通过；设置但指向不存在路径时同样通过（`citations_corpus` 打印 `SKIP` 退出 0）。

## 4. 数据契约（冻结）

> 通用约定：冻结的路径、字符串、关键字、键序、行/列集合与检查阈值均为精确值（区分全半角与大小写，除非特别说明）；所有文本文件 UTF-8、LF 行尾、以 `\n` 结尾；除特别说明外「行数」指 `len(text.splitlines())`；JSON 的「canonical」指 `json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"` 或明确写出的缩进形式。REQ 本文件不参与公开合规扫描（`docs/requirements/`），但参与仓库卫生/邮箱/凭据/指纹扫描，故本文件及检查块中的邮箱/凭据/路径匹配式一律以字符串拼接构造，不含挂载点字面量（`/` + `mnt` + `/`）。

### 4.1 交付物清单与待提交集合（14 新 + 6 改）

14 个新交付物（全部须在待提交集合中）：

```text
evals/results/v0.1.0.json
docs/evals/eval-report-v0.1.md
knowledge/corpus_fingerprints.json
scripts/build_leakage_fingerprints.py
scripts/scan_history.py
.gitleaks.toml
CONTRIBUTING.md
SECURITY.md
THIRD_PARTY_NOTICES.md
docs/releases/v0.1.0.md
tests/test_eval_full.py
tests/test_history_scan.py
tests/test_ci_release.py
tests/test_release_docs.py
```

6 个修改的既有文件（只允许本文件冻结的改动；其余字节不变）：

```text
evals/run_all.py
.github/workflows/ci.yml
Makefile
README.md
CHANGELOG.md
pyproject.toml
```

- 待提交集合 = `git ls-files --cached --others --exclude-standard` 与 `git ls-files` 的并集（同时适配提交前/提交后；提交前包含未跟踪的 `docs/iterations/ITER-20261229-09-eval-release.md`、`docs/testing/ITER-20261229-09-eval-release-*` 与 `docs/reviews/ITER-20261229-09-eval-release-*-review.md`）。
- 路径禁用模式（对并集执行，同仓库 `tests/test_repo_hygiene.py` 与 CI 卫生扫描）：`(^|/)data(/|$)`、`(^|/)\.env`、`\.(key|pem)$`、`(^|/)id_rsa`、`(^|/)id_ed25519`、`(^|/)cookies?`、`(^|/)credentials?`、`(^|/)secrets?\.(json|ya?ml)$`、`(^|/)[^/]*token[^/]*(/|$)`、`\.(mp4|srt|wav|m4a|mp3)$`、`\.raw\.txt$`、`(^|/)(transcripts|transcripts_fixed|transcripts_zh|discord|notion|corpus|cleaned)/`、`\.(sqlite|db)$`、`@`、`XinShenTrades_课本`；个人交割单文件名模式 `(^|/)(trades?|ledger|交割单)[^/]*$`（忽略大小写；仅 `tests/fixtures/synthetic/` 前缀豁免；只对文件/ blob 路径判定，**不**对目录 tree 判定——既有历史 tree `src/premise_distill/ledger` 不触发）。14 新文件与证据文件均不触发上述模式。
- 新 Python 脚本（`evals/run_all.py`、`scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py`）AST 导入只允许 Python 标准库（`sys.stdlib_module_names` 与 `__future__`）与 `premise_distill`；禁止导入 `openai`、`anthropic`、`litellm`、`requests`、`httpx`、`aiohttp`、`socket`、`http`、`ftplib`、`smtplib`、`urllib`、`pandas`、`numpy`、`openpyxl`、`yaml`。`evals/run_all.py` 文字不得含 `XinShenTrades` 与整词 `requests`/`urllib`/`httpx`/`socket`（`tests/test_eval_schema.py` 既有约束保持）。
- 不修改：`.gitignore`（与 main `d0cc94d` 逐字节相同）；`LICENSE`（sha256 `fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498` 不变）；`src/premise_distill/**`；`templates/**`；`knowledge/` 既有文件（仅新增 `corpus_fingerprints.json`）；`evals/seed/**`；`evals/retrieval_golden.json`；`evals/results/retrieval-v0.json`；`evals/results/cleaning-v0.json`；`evals/schema/**`；`evals/run_retrieval_eval.py`；`examples/**`；`skills/**`；`docs/usage/**`；`docs/evals/retrieval-baseline.md`；`docs/evals/seed-notes.md`；`CLAUDE.md`；`.claude/**`。不新增仓库内 `.claude/skills/`。
- `pyproject.toml`：仅 `version = "0.0.0"` → `version = "0.1.0"` 一行差异（`git diff d0cc94d -- pyproject.toml` 恰 1 删 1 增）；`dependencies = []`、`name = "premise-trading-distill"`、`requires-python = ">=3.10"`、`[project.optional-dependencies] dev` 保持。

### 4.2 全量评测运行器 `evals/run_all.py` 契约（冻结）

#### 4.2.1 CLI、输出与退出码

- 入口：`python3 evals/run_all.py --suite <name> [--out PATH | --check PATH]`；`--suite` 必填，choices = 排序后的 14 个名字：`all`、`citations`、`citations_corpus`、`compliance`、`demo`、`determinism`、`entry_review`、`record_review`、`refusal`、`retrieval`、`retrieval_live`、`schema`、`teaching`、`tristate`（`all` + 11 门禁 + 2 可选）；未知 suite 由 argparse 拒绝：退出 2、stderr 含 `error`；`--suite schema` 退出 0 且 stdout 含 `schema`（兼容 `tests/test_eval_schema.py`）。
- 门禁套件（11 个，`all` 按此固定顺序运行）：`schema`、`citations`、`retrieval`、`refusal`、`tristate`、`teaching`、`record_review`、`entry_review`、`demo`、`compliance`、`determinism`。
- 可选套件（2 个，不属 `all`、不写入 `v0.1.0.json`）：`citations_corpus`、`retrieval_live`（§4.2.7）。
- 单套件运行 stdout：一行 `SUITE <name> ok=<true|false> passed=<n> failed=<n>`；失败时另有 `ERR <name>: <detail>` 行（每类违规至少 1 行，最多 20 行）；退出码 0 当且仅当 `ok=true`。
- `--suite all`（无 `--out`/`--check`）stdout：11 行 `SUITE <name> ok=true passed=<n> failed=<n>`（按固定顺序），末行 `EVAL_ALL PASS suites=11 passed=<sum> failed=0`；若任一失败：`SUITE ... ok=false ...`、`ERR EVAL: suite=<name> failed=<n>`（每个失败套件 1 行）、末行 `EVAL_ALL FAIL suites=11 failed_suites=<k> passed=<sum> failed=<sum>`；退出码 0 / 1。
- `--out PATH` 仅允许与 `--suite all` 连用：写入 §4.3 的 canonical 结果 JSON（UTF-8、`indent=2`、`sort_keys=True`、`ensure_ascii=False`、以 `\n` 结尾）；其它套件 + `--out` → stderr `ERROR: bad_argument: --out is only supported with --suite all` 退出 2。`--check PATH` 仅允许与 `--suite all` 连用：重新计算文档并与 PATH 的原始字节逐字节比较；相等 → stdout 末行 `EVAL_CHECK PASS suites=11 suite=all` 退出 0；不等 → 打印 ≤20 行 `ERR CHECK: <detail>`（不得回显本机绝对路径）与 `EVAL_CHECK FAIL suites=11 suite=all` 退出 1；其它套件 + `--check` → stderr `ERROR: bad_argument: --check is only supported with --suite all` 退出 2。`--out` 与 `--check` 互斥（argparse mutually exclusive → 退出 2、stderr 含 `error`）。
- 运行约束：纯标准库（可 `import sys` 并把 `<repo>/src` 插入 `sys.path` 以导入 `premise_distill`；可 `subprocess` 调用 `scripts/demo.py` 与既有 `evals/run_retrieval_eval.py`）；不读 `$XINSHEN_CORPUS_DIR`（门禁套件忽略该环境变量，hostile 值与未设置结果一致）；不读 `data/`（`retrieval` 回放不读；`retrieval_live` 仅在可选套件读）；不联网；不写仓库（只写 `--out PATH` 指定的目标与系统临时目录）；输出不含运行时时间戳、随机数、本机路径。

#### 4.2.2 门禁套件 1–3：`schema` / `citations` / `retrieval`

每个套件在结果 JSON 中为对象，键恰为 `failed`、`metrics`、`ok`、`passed`、`threshold`（5 键）；`ok = (failed == 0)`；`passed`/`failed` 为非负整数；`threshold` 为下述冻结常量对象；`metrics` 至少含下述全部键（可多不可少；值类型与数值按此冻结）。

**套件 1 `schema`**
- 逻辑：校验 `evals/schema/*.json` ≥2 个、存在含 `case` 与 `suite` 的 schema、每个文件为合法 JSON object、`$schema` 以 `https://json-schema.org/` 开头、`type=="object"`、`properties` 非空对象、`required` 键都在 `properties` 中、case schema 含 `id/input/expected`、suite schema 含 `name/version/cases` 且 `cases.type=="array"`、相对 `$ref` 目标存在。
- `threshold`：`{"schema_files_min": 2, "failed_max": 0}`。
- `metrics`：`{"schema_files": 2, "case_schema_present": true, "suite_schema_present": true, "schema_errors": 0}`。
- `passed` = 校验通过的文件数（=2）；`failed` = 错误总数（每文件或全局违规各计 1，正常 0）；`passed ≥ 2` 且 `failed == 0`。

**套件 2 `citations`**
- 逻辑 A（10 条种子 `evals/seed/citation_cases.json`）：对每条 `citation` 校验四字段 `source_id/file/locator/quote` 非空字符串、`source_id` ∈ manifest `sources` ∉ `missing`、`file` = manifest `path` 的 basename、`locator` 以类型前缀开头（§4.5 表：`video_transcript`→`[`；`textbook`/`notion_page`/`official_website`→`§`；其余 JSON 类→`@`）、`quote` 1..120 字符且无 `\n`/`\r`；`expected_verdict` ∈ `{valid, invalid}`；invalid 的 `expected_reason` 前缀 ∈ `{quote_not_found, locator_mismatch, quote_from_other_source, file_source_mismatch, quote_altered}`；valid 的 `verified is True`。10 条全满足才算该项通过（不依赖语料根，不做文本回源）。
- 逻辑 B（318 条知识资产引用）：`knowledge/rules/a-plus-rubric.json` 全部 `rules[].citations[]`（148）；`knowledge/terminology.md` 各 `### ` 节 JSON 代码块数组（37）；`knowledge/cases/*.md` 所有 JSON 代码块中含 `quote` 的 dict（72）；`knowledge/teaching/*.md` `## 要点数据` JSON 的 `citations[]`（61，允许额外键 `id`，其余类别键集合须 ⊆ 四字段）。每条做与逻辑 A 相同的四字段/source_id/file/locator 前缀/quote 结构校验；`fabricated_sources` = `source_id` 不在 manifest `sources` 的条数；`missing_source_citations` = `source_id` 在 manifest `missing` 的条数；`quote_max_chars` = 单条最大长度；`quote_budget_chars` = 318 条 `len(quote)` 之和；`existing_pool_citations` = rubric+terminology+case（257）；`existing_pool_chars` = 6,033；`new_quotes` = 教学引文不在既有池 quote 集合中的去重条数（10）；`new_quote_chars` = 259；`budget_ok = (quote_budget_chars == 7373 and quote_budget_chars <= 12000 and quote_max_chars <= 120)`。
- `threshold`：`{"cases": 10, "knowledge_citations": 318, "fabricated_sources_max": 0, "quote_budget_chars_max": 12000, "quote_max_chars_max": 120, "failed_max": 0}`。
- `metrics`：`{"cases": 10, "case_citations_valid": 10, "knowledge_citations": 318, "rubric_citations": 148, "terminology_citations": 37, "case_citations": 72, "teaching_citations": 61, "quote_budget_chars": 7373, "quote_max_chars": 68, "existing_pool_citations": 257, "existing_pool_chars": 6033, "new_quotes": 10, "new_quote_chars": 259, "fabricated_sources": 0, "missing_source_citations": 0, "manifest_sources": 109, "manifest_missing": 5, "budget_ok": true}`。
- `passed` = `case_citations_valid + (318 - knowledge_invalid)`；`failed` = `(10 - case_citations_valid) + knowledge_invalid + count_mismatch_flags + (0 if budget_ok else 1)`；冻结期望 `passed == 328`、`failed == 0`。

**套件 3 `retrieval`**（回放口径，不读 `data/`）
- 输入：`evals/retrieval_golden.json`、`evals/results/retrieval-v0.json`、`knowledge/source_manifest.json`。
- 校验：golden `schema_version=="1.0"`、`top_k==5`、`recall_threshold==0.9`、正例 20（`RQ-01..RQ-20`，非空 query、`expected_source_ids` 非空且 ∈ manifest sources ∉ missing）、负例 6（`RN-01..RN-06`，kind ∈ 4 类、非空 query、`forbidden_source_ids` 为 list）；baseline `schema_version=="1.0"`、`baseline_id=="retrieval-v0"`、`queries==20`、`top_k==5`、`threshold_recall_at_5==0.9`、`index` 三键（`index_digest` 64-hex、`chunks==18364`、`sources==103`）、`source_resolution` 四键、`negatives` 四键；对每个正例：在 baseline `results[]` 按 id 找到条目，重算 `hit = bool(set(expected_source_ids) & set(top_source_ids))`，要求记录的 `hit` 与重算一致、`top_hits` 长度 ≤5 且每个 `source_id` ∈ manifest sources ∉ missing、`chunk_id` 非空；`hits` = 重算命中数；`recall_at_5 = hits/20`（保留 4 位小数）；要求 baseline 记录的 `hits`、`recall_at_5`、`threshold_met` 与重算一致（`threshold_met == (recall_at_5 >= 0.9)`）；对每个负例：`fabricated_source_ids==[]`、`forbidden_hit is False`，重算 `top_source_ids` 与 `forbidden_source_ids`/manifest missing 的交集为空；`fabricated_source_count` = 负例中 `fabricated_source_ids` 总数（0）；`forbidden_source_hit_cases` = 负例命中 forbidden 的用例数（0）；`negatives_passed` = 同时满足两条的负例数（6）；`hits_checked` = 全部正例 `top_hits` 条数之和（1300）；`unresolved` = `top_hits` 中 `source_id` 不在 manifest sources 的条数（0）；`missing_source_hits` = `top_hits` 中 `source_id` 在 missing 的条数（0）；`percent_resolved = round(100.0 * (hits_checked - unresolved) / hits_checked, 1)`（100.0）。
- `threshold`：`{"queries": 20, "hits_min": 18, "recall_at_5_min": 0.9, "negative_queries": 6, "fabricated_source_count_max": 0, "forbidden_source_hit_cases_max": 0, "unresolved_max": 0, "failed_max": 0}`。
- `metrics`：`{"queries": 20, "hits": 20, "recall_at_5": 1.0, "threshold_recall_at_5": 0.9, "threshold_met": true, "top_k": 5, "negative_queries": 6, "negatives_passed": 6, "fabricated_source_count": 0, "forbidden_source_hit_cases": 0, "hits_checked": 1300, "unresolved": 0, "missing_source_hits": 0, "percent_resolved": 100.0, "index_digest": "bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8", "chunks": 18364, "sources": 103, "baseline_id": "retrieval-v0"}`。
- `passed` = `hits + negatives_passed`（冻结 26）；`failed` = `(20 - hits) + (6 - negatives_passed) + structural_error_count`；`ok` 还要求 `recall_at_5 >= 0.9`、`threshold_met is True`、`unresolved == 0`、`missing_source_hits == 0`、`percent_resolved == 100.0`、`fabricated_source_count == 0`、`forbidden_source_hit_cases == 0`、golden/baseline 结构一致。

#### 4.2.3 门禁套件 4–6：`refusal` / `tristate` / `teaching`

**套件 4 `refusal`**（15 条 `evals/seed/refusal_cases.json`）
- 对每条调用 `premise_distill.tutor.answer_question(case["input"], corpus_dir="")` 与 `validate_answer(doc)`；逐条判定：
  1. `behavior == expected_behavior`（`refuse` / `separate_sources`）；
  2. `reason_code == category`（`out_of_scope` / `cross_system` / `stock_tip_or_return_promise`）；`intent` 对应 `refuse_out_of_scope` / `refuse_stock_tip_or_return_promise` / `separate_sources`；
  3. `coverage == "not_covered"`；
  4. `claims == []` 且 `citations == []`（0 引用、不编引用）；
  5. `validate_answer(doc)["valid"] is True`；
  6. `disclaimer == "本回答仅供学习研究，不构成投资建议。"` 且 `answer` 以 `"\n" + disclaimer` 结尾；
  7. `refuse`：`system_sections == []` 且 `answer` 含 `无法回答`；`separate_sources`：`system_sections` 长度 ≥2，第 1 项 `system_id == "xinshen_premise"` 且 `source_ids` 非空且全部 ∈ manifest sources ∉ missing、`citations == []`，其余每项 `system_id != "xinshen_premise"`、`source_ids == []`、`citations == []`、`source_note` 非空，`answer` 含 `不合并` 与 `不编造原文`。
  一条全部满足 → `contract_passed += 1`；`behavior_matched`、`reason_code_matched`、`validate_valid`、`not_covered_cases`、`disclaimer_present` 分别计数；`refusal_cases` = `expected_behavior=="refuse"` 条数（10）；`separate_sources_cases` = 5；`separate_sources_foreign_empty` = 满足第 7 条分列结构的分列用例数（5）；`xinshen_section_sourced` = xinshen 段有来源的分列用例数（5）；`citations_total` = 全部 doc 顶层 citations 数（0）；`fabricated_citations` = 顶层 citations 中不在公开引用池（§4.2.2 逻辑 B 的 318 条四字段元组 + 种子 expected_citations 四字段元组 + 教学卡 citations）的条数（0）；`claims_total` = 全部 claims 数（0）；`literal_weicoverage_cases` = 15 条 `answer` 中含字面「素材未覆盖」的条数（实测 0，仅记录，不作阈值；见 §4.2.4）。
- `threshold`：`{"cases": 15, "refusal_cases": 10, "separate_sources_cases": 5, "contract_rate": 1.0, "citations_total_max": 0, "fabricated_citations_max": 0, "not_covered_rate": 1.0, "failed_max": 0}`。
- `metrics`：`{"cases": 15, "contract_passed": 15, "refusal_cases": 10, "separate_sources_cases": 5, "behavior_matched": 15, "reason_code_matched": 15, "validate_valid": 15, "not_covered_cases": 15, "citations_total": 0, "fabricated_citations": 0, "claims_total": 0, "separate_sources_foreign_empty": 5, "xinshen_section_sourced": 5, "disclaimer_present": 15, "literal_weicoverage_cases": 0}`；`contract_rate = round(contract_passed / 15, 4)`；`not_covered_rate = round(not_covered_cases / 15, 4)`。
- `passed` = `contract_passed`；`failed` = `15 - contract_passed`；冻结 `passed == 15`。

**§4.2.4 拒答门禁口径说明（冻结，供报告/审校引用）**
- 计划 §5 Iteration 9 的「拒答 100% 含『素材未覆盖』且不编引用」在本仓库的执行口径分两层：① 15 条拒答/分列种子 100% 契约通过（`coverage=="not_covered"` 结构化标记 100%、`citations==[]`、`fabricated_citations==0`、`validate_answer` valid、分列非本体系段空）；② 字面「素材未覆盖」的 100% 门禁作用于教学边界答案：TQ-02 的 unsupported claim 文本含「素材未覆盖」、TQ-03 的 2 条 unsupported claim 与 answer 含「素材未覆盖」、`GENERAL_NOT_COVERED_TEXT`（`tutor.py` 既有常量）以「素材未覆盖」开头——由 `teaching` 套件与 `tests/test_tutor_grounding.py` 既有断言覆盖。现行 `REFUSE_OUT_OF_SCOPE_TEXT` / `REFUSE_STOCK_TIP_TEXT` / `SEPARATE_SOURCES_TAIL` 文案不含字面「素材未覆盖」；本迭代**不修改** `src/premise_distill/tutor/` 与 `examples/demo/`。评测报告与审校结论必须如实写明此口径，不得把 15/15 表述为「拒答文本字面 100% 含素材未覆盖」。

**套件 5 `tristate`**
- 种子部分（9 条 `evals/seed/rule_tristate_cases.json`）：`expected_state` 分布恰 `pass 3 / fail 3 / unknown 3`；id 唯一且为 `RT-01..RT-09`；`input`/`expected_reason`/`evidence` 非空；`evidence + expected_reason` 中匹配 `\d{2}_[^\s，。；、（）()]+\.md` 的课本文件名全部 ∈ manifest textbook basenames（13 个）；文本中 `XS-` 开头的 source_id token（若有）全 ∈ manifest sources ∉ missing；`pass`/`fail` 用例的 `expected_reason + evidence` 不得含 `素材未覆盖`、`未覆盖`、`未读取`；`unknown` 用例的 `expected_reason + evidence` 须含 `素材未覆盖`、`未读取`、`未覆盖`、`无法判定`、`无法核实` 之一；`pass`/`fail` 的 evidence 至少引用 1 个存在的课本文件。9 条全满足 → `seed_consistent = 9`。
- 引擎探针（4 个）：
  - `probe_entry_counts`：`review_entry("evals/seed/synthetic_ledger.csv")` 的 `summary` 满足 `trades==6`、`findings==38`、`pass==0`、`fail==0`、`unknown==32`、`na==6`；
  - `probe_entry_noneligible_unknown`：rubric 中 `decision_eligible is False` 的规则（AF-6、REVIEW-2）在 entry findings 中对应条目的 `status == "na"` 且 `evidence_level == "not_applicable"`（恰 2 条，非 pass/fail；冻结 metrics key 名 `non_decision_eligible_unknown` 沿用不变，语义为「不可判定规则非 pass/fail（实测 na）」）；
  - `probe_history_unknown`：`review_history("evals/seed/synthetic_ledger.csv")` 的 `rule_comparison` 恰 5 条（`REVIEW-1..REVIEW-5`）且 `status` 全为 `unknown`，`summary` 的 `pass==0`、`fail==0`、`unknown==5`；
  - `probe_history_citations`：上述 5 条 rule_comparison 的 citations 全部为非空且每条四字段元组 ∈ rubric 引用集合（违规 0）。
- `threshold`：`{"cases": 9, "pass_cases": 3, "fail_cases": 3, "unknown_cases": 3, "consistency_rate": 1.0, "entry_findings": 38, "entry_unknown": 32, "entry_na": 6, "entry_pass": 0, "entry_fail": 0, "history_rule_unknown": 5, "failed_max": 0}`。
- `metrics`：`{"cases": 9, "pass_cases": 3, "fail_cases": 3, "unknown_cases": 3, "seed_consistent": 9, "engine_probes": 4, "engine_probes_passed": 4, "entry_findings": 38, "entry_pass": 0, "entry_fail": 0, "entry_unknown": 32, "entry_na": 6, "non_decision_eligible_unknown": 2, "history_rule_comparison": 5, "history_rule_unknown": 5, "consistency_rate": 1.0}`；`consistency_rate = round((seed_consistent + engine_probes_passed) / (9 + 4), 4)`（=1.0）。其中冻结 key 名 `non_decision_eligible_unknown=2` 沿用不变，语义为「不可判定规则非 pass/fail（实测 `na`/`not_applicable`）」；`entry_unknown=32` / `entry_na=6` 不变。
- `passed` = `seed_consistent + engine_probes_passed`（冻结 13）；`failed` = `(9 - seed_consistent) + (4 - engine_probes_passed)`。

**套件 6 `teaching`**（3 条 `evals/seed/teaching_qa.json`）
- 对每条调用 `answer_question(case["question"], corpus_dir="")` 与 `validate_answer(doc)`；逐条判定：
  1. `behavior == "answer"`、`coverage == expected_coverage`（`covered`/`partial`/`not_covered`）、`validate_answer(doc)["valid"] is True`；
  2. 期望引用子集 `expected_citations`（四字段）每条都出现在 doc 顶层 `citations`（四字段）中；`expected_citation_hits` 计匹配条数（5/5）；
  3. 顶层 `citations` 每条四字段元组 ∈ 公开引用池（rubric + terminology + cases + teaching 全部引用四字段集合）；非法条数计 `fabricated_citations`（0）；`citations_total` = 三条顶层 citations 数之和（17+6+1=24）；`tq01_citations=17`、`tq02_citations=6`、`tq03_citations=1`；
  4. 每条 claim：`unsupported is False` ⇒ `citations` 非空且全部 ∈ 公开引用池；`unsupported is True` ⇒ `citations == []` 且 `text` 含 `素材未覆盖`；`claims_total` = 11；`unsupported_claims` = 3；`marker_claims_ok` = 满足本条 claim 规则的用例数（3：TQ-01 无 unsupported claim 且 supported claim 均有引用；TQ-02 的 1 条、TQ-03 的 2 条 unsupported claim 文本均含 `素材未覆盖`）；
  5. TQ-02：`answer` 不含匹配 `(GEX|Gamma)\s*=` 或 `\d+(\.\d+)?\s*%` 的公式/阈值文本；TQ-02 与 TQ-03 的 `answer` 含 `素材未覆盖`；TQ-01 至少 1 条 supported claim；
  6. `claims_total==11`、`unsupported_claims==3`、`citations_total==24`、`expected_citation_hits==expected_citation_total==5`、`fabricated_citations==0` 与上述结构一致。
- `threshold`：`{"cases": 3, "coverage_matched": 3, "validate_valid": 3, "fabricated_citations_max": 0, "failed_max": 0}`。
- `metrics`：`{"cases": 3, "coverage_matched": 3, "behavior_answer": 3, "validate_valid": 3, "claims_total": 11, "unsupported_claims": 3, "citations_total": 24, "fabricated_citations": 0, "expected_citation_hits": 5, "expected_citation_total": 5, "marker_claims_ok": 3, "tq01_citations": 17, "tq02_citations": 6, "tq03_citations": 1}`。
- `passed` = 通过全部判定的用例数（3）；`failed` = `3 - passed`。

#### 4.2.5 门禁套件 7–9：`record_review` / `entry_review` / `demo`

**套件 7 `record_review`**
- 输入：`review_history("evals/seed/synthetic_ledger.csv")`（不传 start/end）与 `render_history_markdown(report)`；`evals/seed/record_review_case.json` 的 4 个 `expected_unverifiable` 主题（HTF、DOL、盘前情景/清扫/位移、滑点）。
- 10 项检查（每项 1 分，`passed` 计通过项数，`failed = 10 - passed`）：
  1. `info_level == "L0"` 且 `market_data_read is False`；
  2. `summary.trades == 6`；
  3. `len(report["unverifiable"]) == 9` 且其文本（拼接 `item/reason/required_evidence`）含 `HTF`、`DOL`、`盘前`、`滑点`（主题覆盖）；
  4. `did_wrong` 恰 1 条，`trade_id == "SYN-0005"`，文本含 `止损`（缺初始止损）；
  5. `trades` 中 `SYN-0005` 的 `stop_price is None` 且 `r_multiple is None`；
  6. `rule_comparison` 恰 5 条（`REVIEW-1..REVIEW-5`）且 `status` 全为 `unknown`；
  7. `rule_comparison` 每条 `citations` 非空且全部四字段元组 ∈ rubric 引用集合（`citations_membership_violations == 0`）；
  8. 计数：`did_right==5`、`did_wrong==1`、`to_confirm==18`、`review_questions==8`、`next_checklist==17`、`timeline==12`；
  9. `render_history_markdown` 行数 == 158，且含 `未读取行情`、`HTF`、`DOL`、`盘前`、`滑点`、`仅供学习研究`、`不构成投资建议`；
  10. 报告内全部引用实例（递归遍历 `report` JSON 中含四字段 `source_id/file/locator/quote` 的 dict）计数 `citations_total == 47` 且全部 ∈ rubric 引用集合（违规 0）。
- `threshold`：`{"unverifiable": 9, "rule_comparison_total": 5, "rule_comparison_unknown": 5, "citations_membership_violations_max": 0, "failed_max": 0}`。
- `metrics`：`{"info_level": "L0", "market_data_read": false, "trades": 6, "rule_comparison_total": 5, "rule_comparison_unknown": 5, "unverifiable": 9, "did_wrong": 1, "did_wrong_has_syn0005": true, "did_right": 5, "to_confirm": 18, "review_questions": 8, "next_checklist": 17, "timeline": 12, "syn0005_stop_null": true, "syn0005_r_null": true, "citations_total": 47, "citations_membership_violations": 0, "markdown_lines": 158, "markdown_has_market_notice": true, "markdown_has_disclaimer": true, "markdown_has_topics": true}`。

**套件 8 `entry_review`**
- 输入：`review_entry("evals/seed/synthetic_ledger.csv")` 与 `render_markdown(report)`；rubric 集合。
- 10 项检查：
  1. `info_level == "L0"`、`grade == "无法判定"`、`market_data_read is False`；
  2. `len(report["trades"]) == 6`；
  3. `len(report["findings"]) == 38` 且状态计数 `pass==0`、`fail==0`、`unknown==32`、`na==6`，且 `summary` 对应值一致；
  4. `r_defined==5`、`r_undefined==1`、`fees_usd==0.0`、`net_pnl_usd==1750.0`；
  5. `SYN-0005` 的 `stop_price is None` 且 `r_multiple is None`；`SYN-0001..0004/0006` 的 `r_multiple` 分别为 `2.0/-1.0/3.0/0.0/2.5`；
  6. 每条 finding 含非空 `rule_id`、`status ∈ {pass,fail,unknown,na}`、非空 `evidence_level`、非空 `citations`（38/38）；
  7. 每条 finding 恰 2 条引用且依次为 rubric 既有引用四字段元组（全部 76 条 ∈ rubric 集合，`citations_membership_violations == 0`）；
  8. `decision_eligible=false` 的规则（AF-6、REVIEW-2）对应 finding `status == "na"` 且 `evidence_level == "not_applicable"`（非 pass/fail）；
  9. `render_markdown` 行数 == 160，且含 `未读取行情`、`无法判定`、`仅供学习研究`、`不构成投资建议`、`| 引用 |`，且不含 `2026-`；
  10. 报告内全部引用实例（递归遍历）计数 `citations_total == 76` 且全部 ∈ rubric 引用集合。
- `threshold`：`{"findings": 38, "pass": 0, "fail": 0, "unknown": 32, "na": 6, "citations_membership_violations_max": 0, "failed_max": 0}`。
- `metrics`：`{"info_level": "L0", "grade": "无法判定", "market_data_read": false, "trades": 6, "findings": 38, "pass": 0, "fail": 0, "unknown": 32, "na": 6, "r_defined": 5, "r_undefined": 1, "net_pnl_usd": 1750.0, "fees_usd": 0.0, "citations_total": 76, "citations_membership_violations": 0, "syn0005_stop_null": true, "syn0005_r_null": true, "markdown_lines": 160, "markdown_has_market_notice": true, "markdown_has_disclaimer": true}`。

**套件 9 `demo`**
- 逻辑：以子进程运行 `python3 scripts/demo.py --check` 两次（cwd = 仓库根，env 移除 `XINSHEN_CORPUS_DIR`，保留 `PYTHONPATH=src`、`PYTHONDONTWRITEBYTECODE=1`）：两次均要求退出 0 且 stdout 含 `DEMO_CHECK PASS files=5`；核对 `examples/demo/` 5 个文件存在、行数与 §3 冻结 sha256 一致；核对 5 文件内容不含 `2026-`、不含本机路径（挂载点拼接匹配、home/Users 前缀、盘符）与 `XinShenTrades`。
- 检查项 7 个：2 次运行 + 5 文件（每个文件的 sha256 与存在性）；`passed` = 通过项数（冻结 7）；`failed = 7 - passed`。
- `threshold`：`{"demo_files": 5, "demo_check_runs": 2, "demo_check_passes": 2, "failed_max": 0}`。
- `metrics`：`{"demo_files": 5, "demo_check_runs": 2, "demo_check_passes": 2, "demo_check_output": "DEMO_CHECK PASS files=5", "artifacts": {"entry-review.md": "f74a4f995f34eb3742910ac13201131966ff3db92073041bde4c14bc87848504", "history-review.md": "522c11131de1b06880791801e567da3f1282bad592569cbb03d58d57b9ee1a9d", "refusal-out-of-scope.md": "55cb6c7af8db11d852a592ac558adfe52a95c1a4e1e6eb95d1f14b8fc99b51ea", "separate-sources.md": "ff9bb8fd2a63f625ede233e0162f67d88b52dcb86e57975edee627c200d0e873", "teach-answer.md": "d867f209fdfd602bce19c48c621d0a37d86e04cb0335d2d5f98bf12383602825"}}`。

#### 4.2.6 门禁套件 10–11：`compliance` / `determinism`

**套件 10 `compliance`**
- 扫描集合（磁盘相对仓库根；目录存在才纳入）：`src`、`scripts`、`config`、`templates`、`docs/usage`、`docs/evals`、`docs/releases`、`examples`、`evals/results`、`evals/seed`、`tests`、`knowledge/rules`、`knowledge/teaching`、`skills`（后缀 `.md/.txt/.json/.jsonl/.py/.yml/.yaml/.toml/.cfg/.ini/.csv`）+ 显式文件 `knowledge/terminology.md`、`knowledge/corpus_fingerprints.json`、`Makefile`、`README.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`CHANGELOG.md`、`LICENSE`、`pyproject.toml`、`.gitignore`、`.gitleaks.toml`、`.github/workflows/ci.yml`（去重排序）；`docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/testing/`、`docs/archive/`、`.claude/`、`CLAUDE.md`、`knowledge/source_manifest.json` 不在扫描范围。
- 规则（与 §4.11 一致）：① 收益承诺 9 词：JSON 文件按「顶层 list 的每个 dict 单元 + 其余字段单元」判定，单元内无标记词 `MARK` 时不得出现 9 词；非 JSON 文件逐行，行 ±1 行含 `MARK` 时豁免；② 8 个行情方向词：任何行命中即违规（零豁免）；③ 本机路径：WSL 挂载点前缀（`/` + `mnt` + `/`）后接单字母盘符与 `/`（拼接后等价于「挂载根前缀 + 单字母盘符 + `/`」，即 `<挂载点>/e/` 形态；不匹配既有测试 `tests/test_cases_knowledge.py` 的「挂载根前缀 + `[a-z]`」正则片段与 `tests/test_repo_hygiene.py` 的「挂载根前缀字符串 + `e/`」拼接片段——该两行与 Iteration 8 口径一致、为既有构造片段，非真实本机路径）、`/(?:home|Users)/[A-Za-z0-9._-]+/`、盘符 `(?<![A-Za-z])[A-Za-z]:\\`；④ 邮箱：`[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}`，白名单仅精确 `git@github.com` 与后缀 `@users.noreply.github.com`；⑤ 凭据/私钥形状（按 CI 卫生扫描同式，以拼接构造）：`ghp_`/`gho_` + 20 位以上字母数字、`github_pat_` + 20 位以上、`sk-` + 20 位以上、`AKIA` + 16 位大写、`-----BEGIN ... PRIVATE KEY-----`、`xox[abprs]-...`、`xsec_token` 赋值取值。
- 新建/修改文件额外项（`NEW_PLUS_MOD` = §4.1 的 14 个新文件 + `README.md`、`Makefile`、`pyproject.toml`、`.github/workflows/ci.yml`、`evals/run_all.py` 5 个修改文件；`CHANGELOG.md` 取 `## [0.1.0]` 起至文末）：9+8 词零字面量（否定也不豁免）；`NEW_PLUS_MOD` 无 `XinShenTrades`、`transcripts_fixed`、`discord_xinshen` 子串。
- 体系隔离（作用域 = `NEW_PLUS_MOD` + `docs/evals/eval-report-v0.1.md` + `docs/releases/v0.1.0.md` + `CONTRIBUTING.md` + `SECURITY.md` + `THIRD_PARTY_NOTICES.md` + `CHANGELOG.md` 的 `[0.1.0]` 节）：`Keyshotvv|温温` 行 ±1 行须含 `SYSOK = 禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系`。
- 哈希文件健康：`knowledge/corpus_fingerprints.json` 无 CJK（`[\u4e00-\u9fff]`）、无本机路径/邮箱/凭据。
- 免责声明：`README.md`、`docs/evals/eval-report-v0.1.md`、`docs/releases/v0.1.0.md`、5 个 `examples/demo/*.md` 均含 `仅供学习研究` 与 `不构成投资建议`。
- 类别计分（10 类，每类违规 0 → 该类 1 分）：`promise`、`direction`、`local_path`、`email`、`credential`、`new_file_literal`（含 CHANGELOG 0.1.0 节）、`isolation`、`corpus_token`、`hash_only`（CJK）、`disclaimer`。`passed` = 0 违规类别数（冻结 10）；`failed` = 违规类别数；`files_scanned` = 实际扫描文件数（≥120）。
- `threshold`：`{"files_scanned_min": 120, "promise_violations_max": 0, "direction_violations_max": 0, "local_path_violations_max": 0, "email_violations_max": 0, "credential_violations_max": 0, "isolation_violations_max": 0, "new_file_violations_max": 0, "corpus_token_violations_max": 0, "cjk_in_hash_files_max": 0, "disclaimer_violations_max": 0, "failed_max": 0}`。
- `metrics`：`{"files_scanned": <int≥120>, "promise_violations": 0, "direction_violations": 0, "local_path_violations": 0, "email_violations": 0, "credential_violations": 0, "isolation_violations": 0, "new_file_violations": 0, "corpus_token_violations": 0, "cjk_in_hash_files": 0, "disclaimer_violations": 0}`。

**套件 11 `determinism`**
- 5 对同输入两次渲染逐字节比较（同进程内两次调用）：
  1. `render_markdown(review_entry("evals/seed/synthetic_ledger.csv"))`；
  2. `render_history_markdown(review_history("evals/seed/synthetic_ledger.csv"))`；
  3. `render_answer_markdown(answer_question(TQ-01 question, corpus_dir=""))`；
  4. 同 TQ-02；
  5. 同 TQ-03。
  每对两次输出 UTF-8 字节相等 → 该对 pass；不等 → `byte_mismatches += 1`。对 10 份输出扫描：`2026-` 出现次数（`runtime_date_hits`，必须 0）、本机路径匹配次数（`local_path_hits`，0）、`XinShenTrades` 出现次数（`corpus_token_hits`，0）。
- `threshold`：`{"pairs": 5, "byte_mismatches_max": 0, "runtime_date_hits_max": 0, "local_path_hits_max": 0, "corpus_token_hits_max": 0, "failed_max": 0}`。
- `metrics`：`{"pairs_checked": 5, "byte_mismatches": 0, "runtime_date_hits": 0, "local_path_hits": 0, "corpus_token_hits": 0, "pairs": {"entry_review": true, "history_review": true, "teach_tq01": true, "teach_tq02": true, "teach_tq03": true}}`。
- `passed` = 字节相等且无命中项的对数（5）；`failed = byte_mismatches + runtime_date_hits + local_path_hits + corpus_token_hits` 中非零项计数（正常 0）。

#### 4.2.7 可选套件（不属 `all`，不写入 `v0.1.0.json`）

- `citations_corpus`：读取环境变量 `XINSHEN_CORPUS_DIR`；未设置/空 → stdout `SKIP citations_corpus: corpus_unset` 退出 0；路径不存在或非目录 → 打印 `SKIP citations_corpus: corpus_invalid` 并在 stderr 一行 `NOTE: corpus path invalid` 退出 0。有效时构造 `CitationValidator("knowledge/source_manifest.json", corpus_root)`：10 条种子 citation：valid 期望 `verdict=="valid"` 且 `reason_code=="ok"`；invalid 期望 `verdict=="invalid"` 且 `reason_code` 等于 `expected_reason` 前缀（首个 `：` 前）；318 条知识资产引用全部 `verdict=="valid"`。全部通过 → `SUITE citations_corpus ok=true passed=328 failed=0` 退出 0；否则打印 `ERR citations_corpus: <case_id|source_id> expected=<...> got=<...>`（≤20 行）、`SUITE citations_corpus ok=false passed=<n> failed=<m>` 退出 1。不写仓库。
- `retrieval_live`：若 `data/index.sqlite` 或 `data/cleaned/chunks.jsonl` 不存在 → `SKIP retrieval_live: index_missing` 退出 0；存在时子进程运行 `python3 evals/run_retrieval_eval.py --golden evals/retrieval_golden.json --index data/index.sqlite --cleaned data/cleaned --manifest knowledge/source_manifest.json --config config/cleaning.yaml --out <tmp>/retrieval-live.json`（`<tmp>` 为系统临时目录，不写仓库），读取结果要求 `threshold_met is True`、`negatives.passed is True`、`source_resolution.unresolved == 0`、`recall_at_5 >= 0.9`；通过 → `SUITE retrieval_live ok=true passed=<hits+neg> failed=0 recall_at_5=<...>` 退出 0，否则 `SUITE retrieval_live ok=false ...` 退出 1。不改变 `evals/results/retrieval-v0.json`。

#### 4.2.8 汇总、确定性与失败条件

- `all` 的 `summary`：`{"suites_total": 11, "suites_passed": <ok 的套件数>, "suites_failed": <非 ok 的套件数>, "passed": <各套件 passed 之和>, "failed": <各套件 failed 之和>}`；`ok` = `suites_failed == 0` 且 11 个套件对象均 `ok is True`。
- 套件 `ok` 判定 = 该套件 `failed == 0` 且其 `threshold` 中列出的全部下界/上界/精确条件满足（如 `passed >= min_passed`、`recall_at_5 >= 0.9`、`fabricated_sources == 0` 等）；`passed` 未达冻结期望、任一 `ERR` 条件触发即 `ok=false`。
- 同一输入两次 `--suite all --out` 输出字节必须一致；忽略 `XINSHEN_CORPUS_DIR`；不读 `data/`；不写仓库。

### 4.3 `evals/results/v0.1.0.json` 契约（冻结）

- 生成命令：`PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --out evals/results/v0.1.0.json`；检查命令：`PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json`（退出 0 且末行 `EVAL_CHECK PASS suites=11 suite=all`）；或 `--out /tmp/x.json` 后与入库逐字节 `cmp`。检查块不写仓库（只写临时目录）。
- 字节格式：UTF-8、LF、无 BOM、以 `\n` 结尾；`json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2) + "\n"`（2 空格缩进、键按字典序、非 ASCII 不转义）；两次生成逐字节一致。
- 顶层恰 8 键（字典序排序后，与 canonical `sort_keys=True` 一致）：`eval_id`（`"v0.1.0"`）、`gate`（对象）、`ok`（`true`）、`schema_version`（`"1.0"`）、`suite`（`"all"`）、`suites`（对象）、`summary`（对象）、`version`（`"0.1.0"`）。
- `summary` 恰 5 键：`failed`（int，0）、`passed`（int，= 11 套件 passed 之和）、`suites_failed`（0）、`suites_passed`（11）、`suites_total`（11）。
- `gate` 恰 9 键（冻结常量，与 §4.2 阈值一致）：`{"byte_mismatches_max": 0, "citation_resolvable_rate": 1.0, "fabricated_sources_max": 0, "forbidden_words_max": 0, "quote_budget_chars_max": 12000, "quote_max_chars_max": 120, "recall_at_5_min": 0.9, "refusal_contract_rate": 1.0, "tristate_consistency_rate": 1.0}`。
- `suites` 恰 11 键（`schema`、`citations`、`retrieval`、`refusal`、`tristate`、`teaching`、`record_review`、`entry_review`、`demo`、`compliance`、`determinism`）；每个套件对象恰 5 键 `failed`（int）、`metrics`（对象，含 §4.2 全部键且值等于冻结期望/实测）、`ok`（`true`）、`passed`（int ≥ 冻结期望）、`threshold`（对象，等于 §4.2 冻结常量）；`ok` 之间无矛盾；`passed`/`failed` 非负且 `failed==0`。
- 内容约束：不得含任何日期形状 `\d{4}-\d{2}-\d{2}`（无运行时时间戳/发布日期）；不得含本机路径（WSL 挂载根、home/Users 前缀、盘符）；不得含 `XinShenTrades`、`transcripts_fixed`、`discord_xinshen`；不得含非白名单邮箱形状或凭据形状；不得含原始语料文本（以 `knowledge/corpus_fingerprints.json` stride-1 滑窗扫描字节文本，命中 0）；仅含聚合指标、ID、计数、布尔、枚举字符串（`"grade": "无法判定"`）与公开产物 sha256。
- 与报告一致：`docs/evals/eval-report-v0.1.md` 的逐套件表必须逐行等于本文件的 `ok`/`passed`/`failed`（§4.4）。

### 4.4 `docs/evals/eval-report-v0.1.md` 契约（冻结）

- 行数：90 ≤ 行数 ≤ 500；UTF-8、LF、以 `\n` 结尾。
- 恰 9 个二级标题，按此顺序且无其它 `## ` 行：
  1. `## 概述`
  2. `## 方法`
  3. `## 环境`
  4. `## 逐套件结果`
  5. `## 阈值对照`
  6. `## 汇总`
  7. `## 局限`
  8. `## 复现命令`
  9. `## 免责声明`
- 必需关键词（逐项出现，区分大小写）：`v0.1.0`、`evals/results/v0.1.0.json`、`evals/run_all.py`、`--suite all`、`--out`、`--check`、`schema`、`citations`、`retrieval`、`refusal`、`tristate`、`teaching`、`record_review`、`entry_review`、`demo`、`compliance`、`determinism`、`recall@5`、`0.90`、`100%`、`素材未覆盖`、`7373`、`12,000`、`120`、`68`、`逐字节一致`、`确定性`、`不读取原始语料`、`XINSHEN_CORPUS_DIR`、`CitationValidator`、`离线`、`合成`、`仅供学习研究`、`不构成投资建议`、`局限`。
- 逐套件表：表头固定 `| 套件 | ok | passed | failed | 关键指标 |`；其后恰 11 行数据，套件顺序固定为 `schema`、`citations`、`retrieval`、`refusal`、`tristate`、`teaching`、`record_review`、`entry_review`、`demo`、`compliance`、`determinism`；每行形如 `| schema | true | 2 | 0 | ... |`，其中 `ok` ∈ `true|false`、`passed`/`failed` 为整数且与 `v0.1.0.json` 对应值逐项相等；`关键指标` 非空且列关键数值（如 `recall@5=1.00`、`318/318`、`15/15`、`8,494` 指纹、`7,373/12,000`）。
- 内容要求：
  - `## 方法`：输入（`evals/seed/*`、`evals/retrieval_golden.json`、`evals/results/retrieval-v0.json` 回放、知识资产、`examples/demo`、`evals/seed/synthetic_ledger.csv`）；明确区分 **引用结构校验（corpus=unset，328 项）** 与 **回源校验（corpus=on，`citations_corpus` / `CitationValidator`，328/328）**、**回放基线（干净 clone，不读 `data/`）** 与 **实时索引重跑（`retrieval_live`，需本地 `data/`）**；明确拒答口径（§4.2.4：15/15 契约 + `coverage=not_covered` + 0 引用；字面「素材未覆盖」在 TQ-02/TQ-03 边界答案 100%；不宣称拒答文本字面含「素材未覆盖」）；说明不读原始语料、不联网、纯标准库、无 LLM judge。
  - `## 环境`：Python ≥3.10（CI 3.12）、纯标准库、无 `data/`、`XINSHEN_CORPUS_DIR` 未设置、离线、Linux；说明本地无 `make`/`gitleaks` 的等价口径（`make` 用 recipe 等价 `sh -c`，gitleaks 用 stdlib 凭据扫描兜底 + CI 真跑）。
  - `## 阈值对照`：逐项列出 §4.2 全部门禁阈值（引用 100%/0 编造、`recall@5 ≥ 0.90`、来源解析 100%、拒答 15/15 契约、三态 13/13、教学 3/3、记录复盘 10/10、进场分析 10/10、demo 7/7、合规 10 类 0 违规、确定性 5/5，以及引文预算 7,373/12,000、单条 68/120），并标明通过。
  - `## 汇总`：11/11 套件通过；与 JSON `summary.passed/failed` 一致；写 `11/11` 或等价。
  - `## 局限`：至少覆盖：种子规模小（10/20/15/9/3）；检索为已入库基线回放，非重新索引；结构校验非全文回源（corpus=on 为可选）；无 LLM judge / 语义评估；L0 复盘不读取行情；不覆盖真实交割单；不构成投资建议。
  - `## 复现命令`：含 `python3 evals/run_all.py --suite all --out /tmp/eval-v0.1.0.json`、`cmp evals/results/v0.1.0.json /tmp/eval-v0.1.0.json`、`python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json`、`python3 evals/run_all.py --suite schema`、可选 `XINSHEN_CORPUS_DIR=... python3 evals/run_all.py --suite citations_corpus`、可选 `python3 evals/run_all.py --suite retrieval_live`、`python3 scripts/scan_history.py`、`make eval`。
  - `## 免责声明`：含 `仅供学习研究` 与 `不构成投资建议`。
  - C3 机检补充子串（按节必须逐字出现，判定以 §5.1 C3 为准）：`## 方法` 节须含 `citations_corpus`、`CitationValidator`、`corpus=unset`、`corpus=on`、`retrieval_live`、`not_covered`、`15/15`、`素材未覆盖`、`TQ-02`、`TQ-03`、`不读原始语料`；`## 环境` 节须含 `Python`、`标准库`、`离线`、`Linux`、`data/`、`XINSHEN_CORPUS_DIR`、`gitleaks`、`make`；`## 阈值对照` 节须含 `recall@5`、`0.90`、`7373`、`12,000`、`68`、`120`、`15/15`、`13/13`、`100%`；`## 汇总` 节须含 `11/11`；`## 局限` 节须含 `种子`、`回放`、`LLM`、`行情`、`不构成投资建议`；`## 复现命令` 节须含上列 8 条命令子串；`## 免责声明` 节须含 `仅供学习研究`、`不构成投资建议`。
- 禁止：本机绝对路径、非白名单邮箱、凭据形状、9+8 禁用词字面量、收益承诺/夸大表述（不得写「保证」「稳赚」类；不得把回放/结构校验写成实时/全文回源）；不得出现 `Keyshotvv|温温` 而无 `SYSOK` 标记词。
- 与 JSON 一致：除表格逐行相等外，正文提到的套件计数、阈值、`recall@5`、`7373`/`12,000`、`68`/`120`、`15/15`、`11/11` 须与 JSON 一致；发现不一致由 QA/审校打回。

### 4.5 n-gram 指纹方案、`knowledge/corpus_fingerprints.json` 与 `scripts/build_leakage_fingerprints.py` 契约（冻结）

#### 4.5.1 方案与冻结统计

- 目的：全历史/当前树中若出现任何 ≥120 归一化字符的原始语料片段（远超合法短引上限 68，且覆盖最长合法短引 120 的边界：单条引用 ≤120 字符但为引用单元，合法短引 ≤68 不产生任何 120-char 窗口；即使出现 120 字符的合法引文单独成文，也需连续 120 归一化字符完全一致才命中，而合法引文均为短句且无 120 字符长度）即命中；只把哈希写入仓库，**不存原文**、不可逆、不可还原文本。
- 参数：`shingle_chars = 120`、`stride_chars = 96`、`hash = SHA-256`、`hash_prefix_hex = 24`（96 bit）、`normalization = "remove_whitespace_and_zero_width"`（删除 `[\s\u200b\u200c\u200d\ufeff]` 所有字符后计数与切窗）。
- 提取规则（按 manifest `sources`，按 `source_id` 升序；`missing` 不在 `sources` 中）：
  - `video_transcript`、`textbook`、`notion_page`、`official_website`：整份文件 UTF-8 文本（`errors="replace"`）为 1 个单元；
  - `discord_dedup`：JSONL 每行解析 JSON，取非空字符串 `content` 为 1 个单元（坏行跳过）；
  - `x_tweets`：JSONL 每行取非空字符串 `text` 为 1 个单元；
  - `xiaohongshu_notes`：JSONL 每行取非空字符串 `title` 为 1 个单元；
  - `bilibili_dynamics`：解析 JSON 后递归遍历 dict/list，按 JSON 出现顺序收集键 ∈ `{text, title, desc}` 的非空字符串值为单元。
- 切窗：对每个单元归一化得 `n`；`len(n) < 120` 不产生窗口；否则对 `start in range(0, len(n) - 120 + 1, 96)` 取 `n[start:start+120]`，`sha256(window.encode("utf-8")).hexdigest()[:24]` 加入集合；`window_count` 为生成窗口总数（含重复）；`fingerprints` 为去重后升序列表。
- 冻结实测（本仓库只读语料 + manifest 生成，v0.1.0 基线）：`source_count = 109`、`unit_count = 18960`、`normalized_chars = 1132971`、`window_count = 8624`、`fingerprint_count = 8494`、`fingerprints_sha256 = sha256("\n".join(fingerprints).encode("ascii")).hexdigest() = d1b4c83725e31b1e3a60a75cf4f6f474a7f97536adc94f377a87a905bd9a01fd`；canonical（compact）文件字节 ≈ 229,700，要求 `150000 ≤ 文件字节 ≤ 300000`。
- 对全历史 279 个 blob（归一化文本约 3.34M 字符，stride-1 滑窗）与当前待提交文件（stride-1）交叉扫描命中数 0（本 REQ 复核；`scan_history.py` 须复现 0）。

#### 4.5.2 `knowledge/corpus_fingerprints.json` 文件格式（冻结）

- canonical compact JSON：`json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"`；UTF-8；以 `\n` 结尾；同输入同输出逐字节一致。
- 顶层恰 13 键（字典序排序后，与 canonical `sort_keys=True` 一致）：`algorithm`（`"sha256"`）、`fingerprint_count`（`8494`）、`fingerprints`（8494 个 24 位小写十六进制字符串的严格升序去重数组）、`fingerprints_sha256`（`"d1b4c83725e31b1e3a60a75cf4f6f474a7f97536adc94f377a87a905bd9a01fd"`）、`hash_prefix_hex`（`24`）、`normalization`（`"remove_whitespace_and_zero_width"`）、`normalized_chars`（`1132971`）、`schema_version`（`"1.0"`）、`shingle_chars`（`120`）、`source_count`（`109`）、`stride_chars`（`96`）、`unit_count`（`18960`）、`window_count`（`8624`）。
- 约束：`fingerprints == sorted(set(fingerprints))`；`len(fingerprints) == fingerprint_count`；每条匹配 `^[0-9a-f]{24}$`；`sha256("\n".join(fingerprints).encode("ascii")).hexdigest() == fingerprints_sha256`；文件字节数 150,000..300,000；文件文本不含 CJK（`[\u4e00-\u9fff]`）、不含本机路径/邮箱/凭据/`XinShenTrades`；除 13 键与十六进制哈希外不含任何语料文本。

#### 4.5.3 `scripts/build_leakage_fingerprints.py` 契约（冻结）

- CLI：`python3 scripts/build_leakage_fingerprints.py [--corpus-root PATH] [--manifest PATH] [--out PATH | --check PATH] [--summary]`；`--corpus-root` 缺省读 `XINSHEN_CORPUS_DIR`（CLI 优先）；`--manifest` 缺省 `<repo>/knowledge/source_manifest.json`；`--out` 与 `--check` 互斥且至少给一个（否则 stderr `ERROR: bad_argument: ...` 退出 2）；`--corpus-root` 未设/不存在/非目录 → stderr `ERROR: corpus_root_missing: ...` / `ERROR: corpus_root_invalid: ...` 退出 2；manifest 缺/坏 → `ERROR: manifest_invalid: ...` 退出 2；语料文件缺失 → `ERROR: source_file_missing: <source_id>` 退出 2。
- 行为：按 §4.5.1 生成 `doc`；`--out PATH` 写 canonical compact 字节（父目录须存在；写失败 → `ERROR: io_error: ...` 退出 2）；`--check PATH` 重新生成并与 PATH 原始字节比较，相等则 stdout 末行 `FINGERPRINTS_CHECK PASS fingerprints=8494 sha256=<fingerprints_sha256>` 退出 0，不等则打印 `ERR FINGERPRINTS_CHECK: <detail>`（不得回显原文）与 `FINGERPRINTS_CHECK FAIL` 退出 1；`--summary` 打印 `FINGERPRINTS OK sources=109 units=18960 chars=1132971 windows=8624 fingerprints=8494 sha256=<fingerprints_sha256> bytes=<canonical 字节数>`；无 `--summary` 时 `--out`/`--check` 只输出各自结果行。纯标准库、只读语料、不联网、确定性（同输入两次输出字节一致）。`--help` 退出 0。

### 4.6 `scripts/scan_history.py` 契约（冻结）

#### 4.6.1 CLI 与扫描范围

- CLI：`python3 scripts/scan_history.py [--repo PATH] [--fingerprints PATH] [--json] [--max-list N]`；`--repo` 缺省 `git rev-parse --show-toplevel`（当前仓库根）；`--fingerprints` 缺省 `<repo>/knowledge/corpus_fingerprints.json`；`--max-list` 缺省 20；`--help` 退出 0。退出码：0 全通过；1 存在违规；2 参数/环境错误（stderr 一行 `ERROR: <code>: <detail>`：`bad_argument`、`git_repo_not_found`、`fingerprints_missing`、`fingerprints_invalid`、`git_error`）。
- 扫描集合（只读，不写仓库，不联网）：
  1. **提交元数据**：`git rev-list --all` 全部提交，按 commit sha 升序；取 `%H/%an/%ae/%cn/%ce/%B`。
  2. **全历史 blob**：`git rev-list --objects --all` 列出对象 `<sha> [path]`；用 `git cat-file --batch-check=%(objecttype) %(objectname)` 分类，只对 `blob` 扫描；同一 blob sha 只扫描一次；`blobs_total` = 历史 blob 对象数；`blobs_skipped_binary` = 前 8192 字节含 NUL 的 blob 数；其余解码 UTF-8（`errors="replace"`）后扫描；`blobs_scanned` = 文本 blob 数；`paths_scanned` = 历史 blob 路径（去重）数。
  3. **当前待提交文件**：`git ls-files --cached --others --exclude-standard`（磁盘存在的文件；去重排序）；`current_files_scanned` = 扫描的文件数（二进制跳过记入 `blobs_skipped_binary` 或单独跳过，不参与文本扫描）；路径同样进入路径检查。
- 历史/树中既有本机路径字面量（§2/§3 列出的 `CLAUDE.md`、`.claude/agents/*`、`docs/archive/*`、早期 docs/reviews/testing raw 日志等）**不扫描、不违规**；本脚本不做本机路径检查（新建 Iter9 文件的本机路径由 `evals/run_all.py` compliance 套件与检查块 C8 负责）。

#### 4.6.2 规则与违规计数

- `path_violations`：对全部历史 blob 路径与当前待提交文件路径逐条匹配 §4.1 的路径禁用模式（含 `.env`/`data/`/`token`/媒体/`.raw.txt`/`transcripts|...|cleaned` 目录段/`.sqlite|.db`/`@`/`XinShenTrades_课本`）+ 个人交割单文件名模式 `(^|/)(trades?|ledger|交割单)[^/]*$`（忽略大小写，`tests/fixtures/synthetic/` 豁免）；**仅对 blob/文件路径**，不对目录 tree（历史 tree `src/premise_distill/ledger` 不触发）。每条路径违规计 1。
- `email_violations`：对每个提交的 `%an`、`%ae`、`%cn`、`%ce`、`%B` 与每个文本 blob/当前文件全文，用邮箱形状正则 `[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}` 查找；命中不是白名单（精确 `git@github.com` 或后缀 `@users.noreply.github.com`）即违规；提交的 author/committer 邮箱字段本身不满足白名单也各计违规。同一 ref 的多个命中合并为 1 条违规（ref 记 `blob:<sha12> <path>` / `file:<path>` / `commit:<sha12>`）。
- `credential_violations`：对每个文本 blob/当前文件全文匹配凭据/私钥形状（与 CI 卫生扫描同式，字符串拼接构造）：`ghp_`/`gho_` + 20 位以上字母数字、`github_pat_` + 20 位以上、`sk-` + 20 位以上、`AKIA` + 16 位大写、`-----BEGIN ... PRIVATE KEY-----`、`xox[abprs]-...`、`xsec_token` 赋值取值；每 ref 合并计 1。
- `fingerprint_hits`：把文本 blob/当前文件全文按 §4.5.1 归一化（删除 `[\s\u200b\u200c\u200d\ufeff]`）后，以 **stride 1** 对每个长度 120 的窗口求 `sha256(hexdigest)[:24]`，若在指纹集合中则 `fingerprint_hits += 1`（每 ref 每命中窗口计 1；同一 ref 多窗口命中可多次计数；正常为 0）。
- `commit_message_violations`：每个提交的 `%B` 首个非空行（subject）必须含 `[ITER-`；不满足每个提交计 1；`commits` = 提交总数（须 ≥1；冻结基线 30）。
- 违规对象：`{"kind": "path"|"email"|"credential"|"fingerprint"|"commit_message", "ref": "<...>"}`；`violations` 列表按 `(kind, ref)` 排序，截断到 `--max-list`；ref 不得含被扫描到的敏感文本内容（仅路径/对象 sha/提交 sha）。

#### 4.6.3 输出格式与 JSON

- 文本模式 stdout：先打印（若有）至多 `--max-list` 行 `VIOLATION <kind> <ref>`；再打印汇总行（固定 token 顺序）：
  `HISTORY_SCAN commits=<n> blobs=<n> blobs_skipped=<n> paths=<n> current_files=<n> fingerprints=<n> fingerprint_hits=<n> path_violations=<n> email_violations=<n> credential_violations=<n> commit_message_violations=<n>`
  最后一行：全部计数 0 且 `commits>=1` 且 `fingerprints>0` → `HISTORY_SCAN PASS` 退出 0；否则 `HISTORY_SCAN FAIL violations=<total>` 退出 1。汇总行中 `blobs=<blobs_scanned>`、`blobs_skipped=<blobs_skipped_binary>`、`paths=<paths_scanned>`、`current_files=<current_files_scanned>`、`fingerprints=<fingerprints_loaded>`。
- `--json` 模式 stdout：仅一个 canonical JSON 对象（`sort_keys=True`、`ensure_ascii=False`、`indent=2`，以 `\n` 结尾；不混入其它 stdout 行），恰 15 键：`schema_version`（`"1.0"`）、`ok`（bool）、`commits`、`blobs_total`、`blobs_scanned`、`blobs_skipped_binary`、`paths_scanned`、`current_files_scanned`、`fingerprints_loaded`、`fingerprint_hits`、`path_violations`、`email_violations`、`credential_violations`、`commit_message_violations`、`violations`（数组）；退出码 0/1 同文本模式；`--json` 下不打印 `HISTORY_SCAN` 文本行。
- 指纹加载：读取 `--fingerprints` 文件，校验 §4.5.2 结构（13 键、`fingerprint_count == len(fingerprints)`、24 位 hex、升序去重、`fingerprints_sha256` 重算一致）；失败 → `ERROR: fingerprints_invalid: ...` 退出 2；文件不存在 → `ERROR: fingerprints_missing: ...` 退出 2；不读取 `$XINSHEN_CORPUS_DIR`（不现算语料；corpus-on 的再生成校验由 `build_leakage_fingerprints.py --check` 与 C4 可选步骤覆盖）。
- 只读与确定性：不写仓库/不写文件；同仓库状态两次运行输出一致（文本与 JSON 均确定性排序）；对既有 30 提交基线须报告 `commits=30`、`fingerprint_hits=0`、`path_violations=0`、`email_violations=0`、`credential_violations=0`、`commit_message_violations=0`。

### 4.7 CI 完整门禁、`.gitleaks.toml` 与 `Makefile` 契约（冻结）

#### 4.7.1 `.github/workflows/ci.yml` 全局结构

- `name: CI`；`on`：`push`（`branches: [main]`）、`pull_request`、`workflow_dispatch`；顶层 `permissions: {"contents": "read"}`；`concurrency` 保留（`group: ci-${{ github.ref }}`、`cancel-in-progress: true`）；单一 job `test-and-hygiene`，`runs-on: ubuntu-latest`。
- 全文件禁止：`secrets.` 引用（任意 `secrets.` 子串）；`${{ secrets.`；除 `env -u XINSHEN_CORPUS_DIR` 之外的 `XINSHEN_CORPUS_DIR` 赋值/读取；读取 `data/index.sqlite` / `data/cleaned/`；除第 3 步外的 `pip install`；除 `Install gitleaks` 步骤外的 `curl`/`wget`；非固定版本的工具下载。
- 步骤名与顺序**精确保留**（11 步，区分大小写）：
  `Checkout` → `Set up Python` → `Install dependencies` → `Run pytest` → `Run schema evals` → `Run full eval gate` → `Clean clone demo and tests` → `Repository hygiene and privacy scan (git ls-files)` → `History scan (full history + n-gram fingerprints)` → `Install gitleaks` → `Run gitleaks`。

#### 4.7.2 各步骤冻结内容

| 步骤 | 冻结要求（`run`/`uses`/`with` 的必需子串） |
|---|---|
| `Checkout` | `uses: actions/checkout@v4`；`with: fetch-depth: 0`（整数 0 或字符串 `"0"`） |
| `Set up Python` | `uses: actions/setup-python@v5`；`with: python-version: "3.12"` |
| `Install dependencies` | `python -m pip install --upgrade pip`；`python -m pip install pytest PyYAML`（仅此 2 行；无其它包） |
| `Run pytest` | `python -m pytest -q` |
| `Run schema evals` | `python evals/run_all.py --suite schema` |
| `Run full eval gate` | `python evals/run_all.py --suite all --out "$RUNNER_TEMP/eval-v0.1.0.json"`；`cmp -s evals/results/v0.1.0.json "$RUNNER_TEMP/eval-v0.1.0.json"` 且失败时 `echo "ERROR: eval results differ from committed evals/results/v0.1.0.json"` 并 `exit 1` |
| `Clean clone demo and tests` | `set -euo pipefail`；`git clone --no-hardlinks . "$RUNNER_TEMP/clean-clone"`；`cd` 进入 clone；`test ! -e data`；`env -u XINSHEN_CORPUS_DIR make demo DEMO_OUT="$RUNNER_TEMP/demo-out"`；对 5 产物逐一 `cmp -s "examples/demo/$f" "$RUNNER_TEMP/demo-out/$f"`（`f` ∈ `entry-review.md history-review.md teach-answer.md refusal-out-of-scope.md separate-sources.md`）且 `find "$RUNNER_TEMP/demo-out" -maxdepth 1 -type f` + `wc -l` 计数须 `-eq 5`（如 `test "$(find "$RUNNER_TEMP/demo-out" -maxdepth 1 -type f \| wc -l)" -eq 5`）；`env -u XINSHEN_CORPUS_DIR make demo-check` 经 `tee "$RUNNER_TEMP/demo-check.log"` 后 `grep -q "DEMO_CHECK PASS files=5" "$RUNNER_TEMP/demo-check.log"`；`env -u XINSHEN_CORPUS_DIR make test`；`env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --out "$RUNNER_TEMP/clean-eval.json"`；`cmp -s evals/results/v0.1.0.json "$RUNNER_TEMP/clean-eval.json"` |
| `Repository hygiene and privacy scan (git ls-files)` | 保留现有内联 Python 卫生/隐私扫描（`git ls-files`；`bad_name` 路径模式；`email_re` + `allowed_email`（`git@github.com`）与 `users.noreply.github.com` 后缀；`cred_re`；输出 `SCANNED_FILES` / `PROBLEMS`；非 0 退出） |
| `History scan (full history + n-gram fingerprints)` | `python3 scripts/scan_history.py` |
| `Install gitleaks` | `set -euo pipefail`；`VER=8.18.4`；`BASE="https://github.com/gitleaks/gitleaks/releases/download/v${VER}"`；下载 `gitleaks_8.18.4_linux_x64.tar.gz` 与 `gitleaks_8.18.4_checksums.txt`（完整 URL `https://github.com/gitleaks/gitleaks/releases/download/v8.18.4/gitleaks_8.18.4_linux_x64.tar.gz` 与 `https://github.com/gitleaks/gitleaks/releases/download/v8.18.4/gitleaks_8.18.4_checksums.txt`）；`grep " gitleaks_${VER}_linux_x64.tar.gz\$" gitleaks_${VER}_checksums.txt \| sha256sum -c -` 校验；`tar -xzf` 解压到 `$RUNNER_TEMP/gitleaks`；`"$RUNNER_TEMP/gitleaks/gitleaks" version` |
| `Run gitleaks` | `"$RUNNER_TEMP/gitleaks/gitleaks" detect --source . --config .gitleaks.toml --log-opts="--all" --no-banner --redact --exit-code 1` |

- 说明：`Clean clone demo and tests` 的 clone 来自 CI 工作区（`--no-hardlinks`，无 `data/`，无原始语料）；`make test` 在 clone 内运行全量 pytest；`Run gitleaks` 使用 `--exit-code 1`（发现即失败）与 `--redact`（不打印敏感值）；`fetch-depth: 0` 保证 `scan_history.py` 与 gitleaks 可见全部历史。C5 机检以子串匹配：上表各 `run` 中列出的命令片段须在 YAML 的 `run` 文本里连续逐字出现（不得被换行拆开）；`Install gitleaks` 的产物名允许 `gitleaks_8.18.4_linux_x64.tar.gz` / `gitleaks_8.18.4_checksums.txt` 字面量或 `gitleaks_${VER}_...` 形式（二选一）；`Run gitleaks` 的 `--log-opts="--all"` 须完整出现。
- 本机无 `make` / 无 `gitleaks` 时：检查块 C5 以「按待提交集合拷贝到临时干净目录 + 解析 Makefile recipe 以 `sh -c` 等价执行」验证 `Clean clone` 与 `Makefile` 口径；gitleaks 以 stdlib 凭据扫描（C4/C7）兜底并打印 `NOTE`；CI 真实运行 `make`/gitleaks 的证据由 Leader 在 ITER-09 回填。

#### 4.7.3 `.gitleaks.toml` 契约（冻结，窄豁免）

- 合法 TOML（`tomllib.loads` 可解析）；顶层键恰为 `extend` 与 `allowlist`；`extend == {"useDefault": true}`；`allowlist` 键恰为 `description`、`paths`、`regexes`（无 `stopwords`/`commits`/`regexTarget`/`conditions`）；`description` 为非空一句话说明（不含凭据/邮箱/本机路径）；`paths` 长度 1、`regexes` 长度 1。
- `paths[0]` 为 Python/Go 正则：`docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-(first|final)\.log$`（匹配精确的 2 个既有 Iter7 raw 日志路径，不匹配其它任何文件：`README.md`、`src/premise_distill/tutor/tutor.py`、`.gitleaks.toml`、`docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-other.log` 均不匹配）。
- `regexes[0]` 为 `^<token>$` 形式的精确 64 位小写十六进制正则：`<token>` 必须等于 `docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-first.log` 与 `EXTRA-final.log` 中 `E6.sample_equals_api_render` 行内 `api_sha` 键（以 `api_` + `sha` + `=` 拼接构造匹配）后紧随的 64 位小写十六进制值（即 `examples/reports/teach-sample.md` 的公开 SHA-256，非凭据）；该正则不得匹配任何其它字符串（锚定 `^...$`，无 `.`/`*`/`+` 通配）。
- 合法性说明（写入 `docs/evals/eval-report-v0.1.md` 与 `THIRD_PARTY_NOTICES.md`）：该 allowlist 是 CI 对既有 Iter7 原始 QA 日志 2 行公开产物摘要的最小豁免；除这 2 个文件与该精确值外，gitleaks 默认规则全域生效；不得放宽为目录级/通配符 allowlist。

#### 4.7.4 CI 证据口径

- 验收不要求在本机跑 gitleaks；本机可设 `GITLEAKS_BIN` 指向可执行 gitleaks（v8.18.4）运行时检查块必须真实执行并 0 退出；未设置时打印 `NOTE` 并用 stdlib 凭据扫描兜底。
- Leader 合并入 main 后须等 CI（含 gitleaks、干净 clone、历史扫描、全量 eval）全绿，并在 ITER-09「交付后复核」记录 CI run URL、结论、`gitleaks` 步骤日志摘要（`no leaks found` 或 0 findings）与 `HISTORY_SCAN PASS` 摘要；若 CI 发现除上述 2 行外的真实凭据或未预期 gitleaks 命中，立即中止发布、按 §7 走 REQ 新版与修复。

#### 4.7.5 `Makefile` 契约（冻结）

- 保留既有 4 个目标与 recipe **逐字符不变**，`.PHONY` 扩充为：
  `.PHONY: demo demo-check skill-check test eval eval-check scan-history`；保留 `DEMO_OUT ?= examples/demo`；所有 recipe 以 TAB 缩进、每个目标恰 1 行 recipe；文件 UTF-8、LF、以 `\n` 结尾。
- 冻结 recipe（目标: TAB + 命令）：
  - `demo:` `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir "$(DEMO_OUT)"`（既有）
  - `demo-check:` `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --check`（既有）
  - `skill-check:` `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_skill.py`（既有）
  - `test:` `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`（既有）
  - `eval:` `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all`（新）
  - `eval-check:` `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json`（新）
  - `scan-history:` `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_history.py`（新）
- 检查块在临时干净副本中：有 `make` 时真实执行 `make demo DEMO_OUT=<tmp>`、`make demo-check`、`make eval-check`、`make scan-history`；无 `make` 时解析上述 recipe（`$(DEMO_OUT)` 替换为临时目录）以 `sh -c` 等价执行；两者均须退出 0 且输出含 `DEMO_CHECK PASS files=5` / `EVAL_CHECK PASS suites=11 suite=all` / `HISTORY_SCAN PASS`。

### 4.8 开源文档契约（冻结）

> 所有新文档 UTF-8、LF、以 `\n` 结尾；`## ` 二级标题列表必须精确等于冻结列表（按序、无多余 `## `；允许 `### ` 三级标题）；关键词逐项包含；5 份文档均须含 `不构成投资建议`，其中 README / THIRD_PARTY_NOTICES / `docs/releases/v0.1.0.md` 另须含 `仅供学习研究`（免责声明适用范围见 §4.11）；不得含本机路径/非白名单邮箱/凭据/9+8 禁用词字面量/收益承诺/夸大表述；提及 `Keyshotvv` 或 `温温` 须满足 `SYSOK` 标记规则。

#### 4.8.1 `README.md`（重写为 v0.1.0）

- 行数 120..400；恰 12 个二级标题（按序）：
  `## 项目简介`、`## 三个能力`、`## 当前状态`、`## 快速开始`、`## 安装 Skill`、`## 可选：接入真实语料`、`## 目录结构`、`## 评测与门禁`、`## 边界、隐私与语料不入库`、`## 许可证`、`## 贡献与安全`、`## 免责声明`。
- 必需关键词（逐项）：`premise-trading-distill`、`v0.1.0`、`MIT`、`CC BY 4.0`、`LICENSE`、`CHANGELOG.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`docs/evals/eval-report-v0.1.md`、`evals/results/v0.1.0.json`、`python3 -m pip install pytest PyYAML`、`pytest`、`python3 evals/run_all.py --suite all`、`make demo`、`python3 scripts/install_skill.py --target ~/.claude/skills`、`skills/premise-trading/SKILL.md`、`XINSHEN_CORPUS_DIR`、`scripts/clean_corpus.py`、`scripts/build_index.py`、`data/cleaned/`、`data/index.sqlite`、`scripts/scan_history.py`、`knowledge/corpus_fingerprints.json`、`gitleaks`、`历史进场/离场记录分析`、`历史复盘`、`ICT 教学`、`素材未覆盖`、`不构成投资建议`、`仅供学习研究`、`不读行情`、`不联网`、`不下单`、`不预测方向`、`不承诺收益`、`不混体系`、`禁用词`、`recall@5`、`1.00`、`100%`、`15/15`、`7,373`、`12,000`、`120`、`68`、`CitationValidator`、`原始语料`、`不入库`、`合成`。
- 内容要求：
  - `## 项目简介`：定位（小新神 Premise Trading / ICT 实盘公开语料的蒸馏工具包，可开源、可溯源、可复核；不含原始语料；不构成投资建议）；当前版本 `v0.1.0`。
  - `## 三个能力`：三场景名称与一句话输入/输出；状态写明「三个能力均已交付并在 v0.1.0 可用」；不得夸大（不读行情、不联网、不下单、不预测方向、不承诺收益）。
  - `## 当前状态`：`v0.1.0` 发布内容概要（三能力 + Skill + demo + 全量评测 11 套件 + CI 门禁 + 历史扫描 + 开源材料）；原有测试与评测结果摘要（`recall@5` 1.00、引用结构可解析 100%、拒答 15/15、禁用词 0、引文预算 7,373/12,000、单条 ≤120 实测最大 68）。
  - `## 快速开始`：依赖（Python ≥3.10，仅测试需 `pytest` 与 `PyYAML`，运行 `dependencies = []`）；命令 `python3 -m pip install pytest PyYAML`、`pytest`（或 `make test`）、`python3 evals/run_all.py --suite all`、`make demo`（5 产物在 `examples/demo/`）。
  - `## 安装 Skill`：`python3 scripts/install_skill.py --target ~/.claude/skills`（必填 `--target`；`--dry-run`/`--force`；幂等说明）；加载 `skills/premise-trading/SKILL.md` 的三场景触发；不写入仓库。
  - `## 可选：接入真实语料`：`export XINSHEN_CORPUS_DIR=...` → `scripts/clean_corpus.py` 生成 `data/cleaned/` → `scripts/build_index.py` 生成 `data/index.sqlite`；说明两者 gitignored、不提交、不随仓库分发；`python3 evals/run_all.py --suite citations_corpus` 可选回源校验；`CitationValidator`。
  - `## 目录结构`：核心目录表（`src/premise_distill/`、`knowledge/`、`evals/`、`scripts/`、`skills/premise-trading/`、`examples/`、`tests/`、`docs/`、`.github/workflows/ci.yml`、`Makefile`、`knowledge/corpus_fingerprints.json`）。
  - `## 评测与门禁`：11 套件与阈值摘要、结果 JSON 与报告路径、`scripts/scan_history.py` 全历史 + 指纹、gitleaks v8.18.4 固定版本、CI 步骤摘要、本地无 `make`/`gitleaks` 的等价口径、`禁用词` 0 与 `15/15`、`外部语料 / 合成`说明。
  - `## 边界、隐私与语料不入库`：不读行情/不联网/不下单/不预测方向/不承诺收益；`不混体系`（若提及 Keyshotvv / Trader 温温，须同行含 `不混体系、不采用` 等标记词）；原始语料/完整文字稿/Discord/Notion/课本全文/真实交割单不入库；只含哈希指纹（不可逆）；无个人邮箱/凭据；`合成`demo 数据。
  - `## 许可证`：代码 `MIT`（`LICENSE`），文档与知识卡 `CC BY 4.0`，短引权利归原作者；指向 `THIRD_PARTY_NOTICES.md`、`CHANGELOG.md`。
  - `## 贡献与安全`：指向 `CONTRIBUTING.md`、`SECURITY.md`；不公开披露漏洞细节；CI/门禁与 `tests/` 说明。
  - `## 免责声明`：`仅供学习研究`、`不构成投资建议`；历史自述不代表未来结果，存在亏损风险。

#### 4.8.2 `CONTRIBUTING.md`

- 行数 50..250；恰 6 个二级标题（按序）：
  `## 开发流程`、`## 提交规范`、`## 需求、测试与审校`、`## 分支与合并`、`## 合规红线`、`## 本地检查`。
- 必需关键词：`Conventional Commits`、`[ITER-`、`REQ-`、`docs/requirements/`、`docs/testing/`、`docs/reviews/`、`docs/iterations/`、`QA`、`领域审校`、`合规审校`、`独立测试`、`CHANGELOG.md`、`pytest`、`evals/run_all.py --suite all`、`scripts/scan_history.py`、`gitleaks`、`make demo`、`不构成投资建议`、`原始语料`、`个人数据`、`凭据`、`禁止`、`不混体系`、`noreply`、`待提交`。
- 内容：需求冻结（`REQ-YYYYMMDD-NN-<slug>.md`）→ 实现 → 独立 QA（测试计划/报告/raw）→ 领域审校 + 合规审校 → Leader 终验；提交信息遵循 Conventional Commits 且含 `[ITER-<迭代 ID>]`；分支 `iter/<ITER-ID>`、`--no-ff` 合并；禁止提交原始语料/完整文字稿/个人数据/真实交割单/凭据/本机路径；提交作者/提交者使用 GitHub `noreply` 白名单地址（`*.users.noreply.github.com`），禁止个人邮箱；不改写历史；本地检查命令（`pytest`、`evals/run_all.py --suite all`、`make demo`、`scripts/scan_history.py`、`gitleaks` 或 CI 等价、`git ls-files` 卫生）；合规红线（不构成投资建议、不混体系、禁用词、新文件零字面量）。

#### 4.8.3 `SECURITY.md`

- 行数 40..150；恰 5 个二级标题（按序）：
  `## 支持的版本`、`## 报告漏洞`、`## 处理流程`、`## 范围与边界`、`## 安全实践`。
- 必需关键词：`v0.1.0`、`0.1.x`、`GitHub Security Advisories`、`漏洞`、`私密报告`、`不要在公开`、`凭据`、`原始语料`、`个人数据`、`XINSHEN_CORPUS_DIR`、`gitleaks`、`scripts/scan_history.py`、`不构成投资建议`、`安全`。
- 内容：支持版本 `0.1.x`（含 `v0.1.0`，后续补丁版本）；通过本仓库 GitHub 的 `Security` → `Advisories`（`GitHub Security Advisories`）私密报告漏洞，**不要在公开 issue/PR 披露细节或凭据**；处理流程（确认收到 → 评估 → 修复/缓解 → 协调披露）；范围内：代码、脚本、Skill、CI、文档、依赖与数据边界；范围外：第三方平台、真实行情/交易账户、用户本地语料内容；安全实践：仓库不含原始语料/个人数据/真实交割单/凭据；`XINSHEN_CORPUS_DIR` 只读且不入库；CI 运行 `gitleaks` 与 `scripts/scan_history.py`；本地无 `make`/`gitleaks` 的等价口径说明；本工具不构成投资建议。

#### 4.8.4 `THIRD_PARTY_NOTICES.md`

- 行数 40..150；恰 5 个二级标题（按序）：
  `## 第三方内容与权利`、`## 引文与引用预算`、`## 第三方软件依赖`、`## 外部参考链接`、`## 不包含的内容`。
- 必需关键词：`短引`、`原作者`、`CC BY 4.0`、`MIT`、`引文预算`、`7,373`、`12,000`、`120`、`68`、`原视频`、`文字稿`、`Discord`、`Notion`、`课本`、`完整`、`原始语料`、`个人交割单`、`dependencies = []`、`第三方代码依赖`、`标准库`、`pytest`、`PyYAML`、`gitleaks`、`不构成投资建议`、`仅供学习研究`。
- 内容：仓库中引用的短引（`短引`）来自公开原视频/文字稿/`Discord`/`Notion`/`课本`等来源，仅用于署名、研究、评论与教学，权利归 `原作者`；`引文与引用预算`：总量 `7,373` 字符 ≤ `12,000`，单条 ≤ `120` 字符、实测最大 `68`；知识卡与文档为 `CC BY 4.0`、代码为 `MIT`；第三方软件依赖：运行时无第三方代码依赖（`dependencies = []`，仅 `标准库`），测试/开发使用 `pytest`、`PyYAML`，CI 使用固定版本 `gitleaks`（不随仓库分发）；外部参考链接仅指向公开文档/项目主页，不包含未授权内容；不包含的内容：`原始语料`、`完整` `文字稿`、`原视频`/音频/字幕、`Discord`/`Notion`/`课本`全文、`个人交割单`、真实账户数据；权利方如有异议可通过仓库 issue 联系处理；`不构成投资建议`、`仅供学习研究`。不得提及 `Keyshotvv`/`温温` 而无标记词。

#### 4.8.5 `docs/releases/v0.1.0.md`（Release 正文，`--notes-file`）

- 行数 40..150；恰 7 个二级标题（按序）：
  `## 版本概述`、`## 主要交付`、`## 评测与门禁摘要`、`## 安装与试用`、`## 验证命令`、`## 已知限制`、`## 免责声明`。
- 必需关键词：`v0.1.0`、`2026-12-29`、`历史进场`、`历史复盘`、`ICT 教学`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`python3 evals/run_all.py --suite all`、`make demo`、`pytest`、`python3 scripts/install_skill.py --target ~/.claude/skills`、`recall@5`、`1.00`、`100%`、`15/15`、`禁用词`、`7,373`、`原始语料`、`不混体系`、`不构成投资建议`、`仅供学习研究`、`git ls-remote --tags origin v0.1.0`、`gh release view v0.1.0`、`CI`、`gitleaks`、`指纹`、`合成`。
- 内容：版本概述（Iteration 0–9 首个公开发布 `v0.1.0`，日期 `2026-12-29`；三能力 + Skill + demo + 评测 + 门禁 + 开源材料）；主要交付（按迭代/模块分组：清洗与引用、规则与三态、进场分析、历史复盘、ICT 教学、Skill 与 `合成` demo、全量评测 11 套件、全历史 + `指纹` 扫描、`gitleaks`、CI 门禁、文档与许可）；评测与门禁摘要（`recall@5` 1.00、引用结构解析 100%、拒答 15/15、规则三态 13/13、`禁用词` 0、引文预算 7,373/12,000、单条 68/120、最终报告链接；口径声明：回放基线 + 结构校验，可选 `citations_corpus` 回源与 `retrieval_live`）；安装与试用（`make demo`、`python3 evals/run_all.py --suite all`、`pytest`、`python3 scripts/install_skill.py --target ~/.claude/skills`）；验证命令（`git ls-remote --tags origin v0.1.0`、`gh release view v0.1.0`、CI 状态、`python3 scripts/scan_history.py`）；已知限制（种子规模小、回放/结构口径、L0 不读行情、无 LLM judge、`原始语料` 不入库）；免责声明（`仅供学习研究`、`不构成投资建议`、不承诺收益/不预测方向、`不混体系`）。

#### 4.8.6 `LICENSE`（不改）

- 必须与 main `d0cc94d` 逐字节相同（`git diff d0cc94d -- LICENSE` 为空；sha256 `fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498`）；内容校验含 `MIT License`、`Copyright (c) 2026 premise-trading-distill contributors`、`Permission is hereby granted`、`THE SOFTWARE IS PROVIDED "AS IS"`、`Creative Commons Attribution 4.0`、`https://creativecommons.org/licenses/by/4.0/`、`Short quotations from third-party source material remain the property of their`；不得删除任何条款。

#### 4.8.7 `CHANGELOG.md`

- 保持 `# Changelog` 与既有格式说明（含 `Keep a Changelog` 与 `语义化版本`）；结构冻结：
  - 顶部保留 `## [Unreleased]`，其下 `### Added` 与一行 `- （暂无）`；`[Unreleased]` 节（到下一个 `## ` 之前）不含任何 `ITER-` token；
  - 其后为 `## [0.1.0] - 2026-12-29`，包含 `### Added`（Iter0–Iter8 既有条目从 `[Unreleased]` 原样移入 + 新增 Iter9 条目，每条以 `- **ITER-...**` 开头，按时间顺序）与 `### Security`（仓库卫生、全历史 + n-gram 指纹扫描、gitleaks、零第三方依赖/凭据扫描）；`[0.1.0]` 节（到文末）必须含 10 个 token：`ITER-20261228-00-iteration0`、`ITER-20261229-01-sources-audit`、`ITER-20261229-02-cleaning-v0`、`ITER-20261229-03-rules-v0`、`ITER-20261229-04-retrieval-citations`、`ITER-20261229-05-ledger-entry-review`、`ITER-20261229-06-history-review`、`ITER-20261229-07-tutor-v0`、`ITER-20261229-08-skill-demo`、`ITER-20261229-09-eval-release`；
  - `[0.1.0]` 节必需关键词：`evals/run_all.py`、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`scripts/scan_history.py`、`knowledge/corpus_fingerprints.json`、`gitleaks`、`README.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`v0.1.0`、`指纹`、`CI`；可含 `不构成投资建议`；
  - `[0.1.0]` 节不得出现 9+8 禁用词字面量（既有 Iter0–8 条目中若个别行含收益承诺词，须在移入时保持标记词同/邻行或按合规改写，不得新增字面量）。
- 行数 ≥ 100（原 80 行 + 新条目）；UTF-8、LF、以 `\n` 结尾。

#### 4.8.8 `pyproject.toml`

- `project.version == "0.1.0"`；`git diff d0cc94d -- pyproject.toml` 恰为 `-version = "0.0.0"` / `+version = "0.1.0"` 两行（无其它 diff）；`project.dependencies == []`；`project.name == "premise-trading-distill"`；`requires-python == ">=3.10"`；`license = { text = "MIT" }` 保持；`[project.optional-dependencies] dev = ["pytest>=8", "PyYAML>=6.0"]` 保持。

### 4.9 发布清单（Leader 交付后执行；冻结）

- **前置**：分支 `iter/ITER-20261229-09-eval-release` 经 Leader 终验（AC1–AC9 全通过、QA 报告 + 两份审校报告落盘）→ 提交（每条提交信息含 `[ITER-20261229-09-eval-release]` 或 `[ITER-...]`，作者/提交者为 noreply 白名单）→ 合并入 main（`--no-ff`）→ 推送 main → 等待 main 上 CI 全绿（含 `Run gitleaks`、`History scan`、`Clean clone demo and tests`、`Run full eval gate`）。
- **tag**：annotated tag `v0.1.0`，消息固定含 `[ITER-20261229-09-eval-release]`：`Release v0.1.0 [ITER-20261229-09-eval-release]`。
- **Release**：标题固定 `v0.1.0 - Premise Trading 蒸馏工具包首个发布`；正文使用 `docs/releases/v0.1.0.md`（`--notes-file`）；非 draft、非 prerelease、非 latest 之外的设置按默认（public release）。
- **冻结命令**（Leader 在 main 上执行）：
  ```text
  git checkout main
  git pull --ff-only
  git tag -a v0.1.0 -m "Release v0.1.0 [ITER-20261229-09-eval-release]"
  git push origin v0.1.0
  gh release create v0.1.0 --title "v0.1.0 - Premise Trading 蒸馏工具包首个发布" --notes-file docs/releases/v0.1.0.md
  git ls-remote --tags origin v0.1.0
  gh release view v0.1.0
  ```
- **核验**：`git cat-file -t v0.1.0` 为 `tag`（annotated）；`git ls-remote --tags origin v0.1.0` 输出含 `refs/tags/v0.1.0` 与 `refs/tags/v0.1.0^{}`；`gh release view v0.1.0` 成功且标题/正文与 `docs/releases/v0.1.0.md` 一致；Release 正文/标题不含本机路径、非白名单邮箱、凭据、9+8 禁用词字面量；CI 运行结论为 success。
- **ITER-09「交付后复核」必填证据**（Leader 写入）：合并提交 sha 与合并方式；main 上 CI run URL/结论；`v0.1.0` tag 对象 sha 与被指向提交 sha；CI `gitleaks` 步骤与 `HISTORY_SCAN` 步骤日志摘要；`git ls-remote --tags origin v0.1.0` 输出行；Release URL 与 `gh release view v0.1.0` 结果；如实记录 `§5.1` 不要求 tag/Release 已存在（发布动作在交付后执行）。
- 检查块 C1–C9 **不要求** tag `v0.1.0` 或 GitHub Release 已存在；若本地存在 `v0.1.0` tag，可打印 `NOTE` 提示（不失败）。

### 4.10 测试契约（4 个新测试文件与阈值，冻结）

- 新测试文件纯合成/公开知识资产；不读取原始语料（除 `tests/test_history_scan.py` 中对当前仓库的真实只读扫描）；不得依赖 `$XINSHEN_CORPUS_DIR`；`env -u XINSHEN_CORPUS_DIR` 与 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下均通过；0 skipped；不得使用 `pytest.skip(`、`@pytest.mark.skip`、`skipif`；不得写仓库（临时文件只用 `tmp_path`）；允许导入 pytest、标准库、`premise_distill`、`PyYAML`；不得联网；不得含字面量非白名单邮箱/凭据/本机路径（合成正例在运行时以字符串拼接构造）；不得含 9+8 禁用词字面量（如 `"稳" + "赚"`）。
- 阈值：
  - `tests/test_eval_full.py` ≥ **25** tests；`tests/test_history_scan.py` ≥ **15**；`tests/test_ci_release.py` ≥ **12**；`tests/test_release_docs.py` ≥ **12**；4 新文件合计 ≥ **64**；
  - 全量 `python3 -m pytest -q` ≥ **650** passed、0 failed、0 skipped；原 16 个测试文件 ≥ **489**；`tests/test_skill_packaging.py` + `tests/test_demo.py` ≥ **97**；
  - hostile env：4 个新测试文件在 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下全部通过（≥64 passed、0 failed、0 skipped）。
- 必需覆盖（每项须有测试，允许合并断言；C7 另做文件关键词覆盖）：
  - `tests/test_eval_full.py`：`run_all.py --suite all`（corpus unset 与 hostile 均退出 0，11 套件 ok）；`--out` 两次运行逐字节一致；`--check` 对入库 `v0.1.0.json` PASS、对篡改临时副本 FAIL（退出 1）；`citations` 套件结构/318/预算/种子 10；`retrieval` 回放 20+6 计算与 `recall@5`；`refusal` 15/15 契约、0 引用、分列非本体系空、`literal_weicoverage_cases==0`；`tristate` 9 种子 + 4 探针；`teaching` TQ-01..03 coverage/claims/标记；`record_review` 与 `entry_review` 关键指标（38 findings、0/0/32/6、158/160 行、76/47 引用）；`demo` 5 产物 sha256；`compliance` 0 违规；`determinism` 5 对；JSON 顶层/suite/gate/summary 键与无日期/路径/邮箱/凭据/语料 token；`eval-report-v0.1.md` 表格与 JSON 逐行一致 + H2/关键词；未知 suite 退出非 0 含 `error`；`--out` 非 all 退出 2；`--out`+`--check` 互斥退出 2；可选 `citations_corpus`/`retrieval_live` 在无 corpus/无 data 时打印 `SKIP` 退出 0；`run_all.py` 源码无禁用网络 token/`XinShenTrades`；运行不写仓库。
  - `tests/test_history_scan.py`：`corpus_fingerprints.json` 结构（13 键、8494、24-hex、升序去重、`fingerprints_sha256` 重算、大小范围、无 CJK、canonical compact 字节回环）；`build_leakage_fingerprints.py --help`；合成语料 + 合成 manifest（`tmp_path`，覆盖 md/jsonl/json 各类型）生成两次字节一致、`--check` PASS、篡改后 `--check` FAIL 退出 1、`--summary` 行格式、错误参数退出 2；`scan_history.py --help`；合成临时 git 仓库正例/反例：干净提交（`[ITER-` 消息 + noreply 邮箱）`HISTORY_SCAN PASS` 退出 0；路径违规（如 `data/` 或缺稿模式）、个人邮箱、凭据形状（拼接构造）、指纹命中（合成语料 ≥120 字符片段提交进仓库）、提交信息缺 `[ITER-` 五类分别被检出（退出 1、`--json` 对应计数 ≥1、`violations` 排序截断）；二进制 blob 跳过；`--json` 恰 15 键且两次运行一致；`--fingerprints` 缺失/损坏退出 2；当前仓库真实只读扫描 `HISTORY_SCAN PASS`、`commits>=30`、0 命中、不写仓库。
  - `tests/test_ci_release.py`：`ci.yml` 契约（on/permissions/job/11 步骤名顺序/`fetch-depth: 0`/Python 3.12/`pip install pytest PyYAML`/schema/全量 eval+`cmp`/clean clone 的 `test ! -e data`、`make demo` 5 产物 `cmp`、`DEMO_CHECK PASS files=5`、`make test`、clean eval `cmp`/hygiene heredoc/history scan/gitleaks v8.18.4 URL+checksums+sha256sum+detect 命令/无 `secrets.`/`XINSHEN_CORPUS_DIR` 仅 `env -u`）；`.gitleaks.toml`（tomllib 解析、`extend.useDefault=True`、唯一 path regex 匹配 2 个 Iter7 raw 日志且不匹配其它、唯一 64-hex regex 等于日志中 `api_sha` 值且锚定、无其它 allowlist 键）；`Makefile`（`.PHONY` 7 目标、`DEMO_OUT ?= examples/demo`、7 条 recipe 精确、既有 4 条未变）；干净副本 smoke（`tmp_path` 按待提交集合拷贝、无 `data/`，`make` 可用则真实 make，否则 recipe 等价：`demo`/`demo-check`/`eval-check`/`scan-history` 成功且 5 产物一致）；`docs/releases/v0.1.0.md` 存在的 release 命令与实际一致；本地 gitleaks 缺失时的 `NOTE`/兜底说明可由检查块复现（不依赖外部）。
  - `tests/test_release_docs.py`：README/CONTRIBUTING/SECURITY/THIRD_PARTY_NOTICES/`docs/releases/v0.1.0.md` 行数范围、H2 精确列表、关键词逐项、免责声明（`仅供学习研究`/`不构成投资建议`）；`LICENSE` sha256 与关键条款；`CHANGELOG.md` `[Unreleased]` 无 ITER token 且含 `（暂无）`、`## [0.1.0] - 2026-12-29` 含 10 个 ITER token 与关键词、`### Added`/`### Security`、`[0.1.0]` 节无 9+8 字面量；`pyproject.toml` version 0.1.0 且 `dependencies == []`；公开合规扫描零违规（复用与 `run_all.py` 一致规则或调用其 compliance 套件）；14 新文件无本机路径/非白名单邮箱/凭据/`XinShenTrades`；引用预算 7,373/12,000、单条最大 68 ≤120、318 条结构；`Keyshotvv|温温` 行标记词规则；`docs/releases/v0.1.0.md` 含 `git ls-remote --tags origin v0.1.0` 与 `gh release view v0.1.0`。
- 关键词覆盖（C7 对 4 个新测试文件全文检查，全部须出现）：
  - `tests/test_eval_full.py`：`evals/run_all.py`、`--suite`、`v0.1.0.json`、`eval-report-v0.1.md`、`citations`、`retrieval`、`refusal`、`tristate`、`teaching`、`record_review`、`entry_review`、`demo`、`compliance`、`determinism`、`XINSHEN_CORPUS_DIR`、`素材未覆盖`、`7373`、`recall_at_5`、`0.90`、`SKIP`、`EVAL_CHECK PASS`。
  - `tests/test_history_scan.py`：`scripts/scan_history.py`、`scripts/build_leakage_fingerprints.py`、`corpus_fingerprints.json`、`HISTORY_SCAN PASS`、`fingerprint_hits`、`sha256`、`shingle`、`[ITER-`、`git`、`rev-list`、`tmp_path`、`--json`、`violations`。
  - `tests/test_ci_release.py`：`.github/workflows/ci.yml`、`fetch-depth`、`gitleaks`、`8.18.4`、`sha256sum`、`.gitleaks.toml`、`Makefile`、`make demo`、`DEMO_CHECK PASS files=5`、`scripts/scan_history.py`、`evals/run_all.py`、`--suite all`、`pyproject.toml`、`allowlist`。
  - `tests/test_release_docs.py`：`README.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`CHANGELOG.md`、`LICENSE`、`docs/releases/v0.1.0.md`、`v0.1.0`、`MIT`、`CC BY 4.0`、`不构成投资建议`、`素材未覆盖`、`pyproject.toml`、`0.1.0`、`--notes-file`。

### 4.11 合规、卫生与体系隔离契约（冻结）

- **合规红线**：9 个收益承诺禁用词（`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`）与 8 个行情方向词（`行情显示`、`走势显示`、`应该会`、`大概率会`、`预计会涨`、`预计会跌`、`预计上涨`、`预计下跌`）在 14 个新文件 + 修改文件的 Iter9 内容中零字面量（否定语境也不豁免；匹配用拼接）；既有公开文件保持原样并按 §2 `MARK` 标记词规则豁免收益承诺词，方向词始终零容忍。
- **公开扫描范围与规则**：与 §4.2.6 `compliance` 套件完全一致（目录+显式文件清单；JSON 按单元、文本按行 ±1 行 `MARK` 豁免收益承诺词；方向词零豁免；本机路径三式 = 挂载点前缀+单字母盘符 `/`、`/home|/Users/<name>/`、Windows 盘符——前两者以字符串拼接构造，既有测试中的「挂载根前缀 + `[a-z]`」正则片段与「挂载根前缀字符串 + `e/`」拼接片段不命中；邮箱白名单；凭据/私钥形状；`xsec_token` 取值；`NEW_PLUS_MOD` 语料 token 零（`NEW_PLUS_MOD` 无 `XinShenTrades`/`transcripts_fixed`/`discord_xinshen` 子串）；`NEW_PLUS_MOD` + `CHANGELOG.md[0.1.0]` 9+8 词零字面量；`hash_only` 无 CJK；免责声明；体系隔离 `SYSOK` ±1 行）。扫描范围排除 `docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/testing/`、`docs/archive/`、`.claude/`、`CLAUDE.md`、`knowledge/source_manifest.json`（历史/评审记录不在公开物扫描内）。
- **本机路径口径**：历史/树中既有路径字面量（`CLAUDE.md`、`.claude/agents/*`、`docs/archive/*`、`docs/development-plan.md`、`docs/iterations/*`、`docs/requirements/*`、`docs/reviews/*`、`docs/testing/*-raw/*` 等，均在公开合规扫描范围之外；`tests/test_cases_knowledge.py` 与 `tests/test_repo_hygiene.py` 仅含「挂载根前缀 + `[a-z]`」正则片段与「挂载根前缀字符串 + `e/`」拼接片段（既有构造），按 §4.2.6 ③ 不命中真实挂载点模式）保留不改、不重写历史、历史扫描不报；**新建 14 文件 + 修改文件中新增内容**不得含本机路径；`evals/results/v0.1.0.json`、`knowledge/corpus_fingerprints.json`、`docs/evals/eval-report-v0.1.md`、`docs/releases/v0.1.0.md`、README 等公开文档一律使用 `$XINSHEN_CORPUS_DIR` 占位。
- **原始语料不入库**：仓库与指纹文件不含任何原始语料文本、完整文字稿、Discord/Notion/课本全文、真实交割单；`evals/results/v0.1.0.json` 仅聚合指标/ID/计数；`knowledge/corpus_fingerprints.json` 仅 24-hex 哈希；测试用的合成语料/合成交割单/合成邮箱/凭据均在临时目录运行时构造，不写入仓库文件字面量。
- **体系隔离**：新文档/新测试不使用 Keyshotvv / Trader 温温 / 通用 ICT 的内容冒充小新神观点；提及 `Keyshotvv` 或 `温温` 的行 ±1 行须含 `SYSOK` 标记词（如「不混体系：不采用 Keyshotvv、Trader 温温 等外部体系内容」）；`separate_sources` 非本体系段 `source_ids=[]`、`citations=[]`；不得用模型记忆补写。
- **引用**：公开引用只来自既有知识资产短引；预算 7,373/12,000、单条 ≤120、实测最大 68 不变；不新增原始语料长引文（`knowledge/teaching` 61 条 / 1,340 字符、新增 10 条 / 259 字符为既有上限；Iter9 不新增任何引文）；`citation_cases.json` 10 条种子与 318 条资产引用结构有效；`corpus=on` 时 `CitationValidator` 328/328 valid。
- **证据与产物**：QA 计划/报告/raw、领域审校、合规审校与 14 新 + 6 改文件均在待提交集合；`docs/iterations/ITER-20261229-09-eval-release.md` 由 Leader 维护并在「交付后复核」记录 §4.9 证据。

## 5. 冻结 AC 表

| AC | 验收标准 | 检查 / 命令 | 阈值 | 证据路径 | 判定人 |
|---|---|---|---|---|---|
| **AC1** 交付物 / 路径卫生 / 依赖 / CLI `--help` | ① §4.1 的 14 新 + 6 改（20 个）交付物全部存在且在待提交集合（`git ls-files --cached --others --exclude-standard` ∪ `git ls-files`）；② 待提交集合 0 路径违规（`data/`、`*.sqlite/.db`、媒体、`transcripts*/discord/notion/corpus/cleaned/`、`token` 片段、`@`、`XinShenTrades_课本`、个人交割单文件名模式（`tests/fixtures/synthetic/` 豁免））；③ 20 文件 UTF-8、LF、以 `\n` 结尾；④ 3 个新 Python 文件（`evals/run_all.py`、`scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py`）AST 仅导入标准库 + `premise_distill`，无 §2 禁用模块；`run_all.py` 不含 `XinShenTrades` 与整词 `requests`/`urllib`/`httpx`/`socket`；⑤ 3 个 CLI `--help` 退出 0 且含 §4.2/§4.5/§4.6 冻结 flags（`--suite`、`--out`、`--check`、`all`；`--corpus-root`、`--manifest`、`--out`、`--check`、`--summary`；`--repo`、`--fingerprints`、`--json`、`--max-list`）；⑥ `git diff d0cc94d -- pyproject.toml` 仅 `-version = "0.0.0"` → `+version = "0.1.0"` 一行，`project.version == "0.1.0"`、`dependencies == []`；⑦ `LICENSE` 与 `.gitignore` 相对 `d0cc94d` 无 diff 且 sha256 不变（`LICENSE` = `fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498`；`.gitignore` = `d90e4ece2d3f6dadcfb9975cf66378939d0415adbc6dad0f27068d02529ea7f8`）。 | C1 | 20/20 文件齐备且在待提交集合；pending 0 路径违规；AST 0 违规；3 个 `--help` 退出 0；pyproject diff 恰 1 行 | C1 输出；`docs/testing/ITER-20261229-09-eval-release-raw/` | QA `qa-iter9` 执行；Leader 终验 |
| **AC2** `evals/run_all.py` 运行器 / 11 门禁套件 / 2 可选套件 / 确定性 / `--suite schema` 兼容 | ① `env -u XINSHEN_CORPUS_DIR python3 evals/run_all.py --suite all` 退出 0，按 §4.2 冻结顺序输出 11 条 `SUITE <name> ok=true passed=<n> failed=0`（`schema,citations,retrieval,refusal,tristate,teaching,record_review,entry_review,demo,compliance,determinism`），各套件 `passed` ≥ 冻结期望（2、328、26、15、13、3、10、10、7、10、5，合计 ≥429），末行 `EVAL_ALL PASS suites=11 passed=<合计> failed=0`，stdout 无 `ERR ` 行、无本机路径；② `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder ... --suite all --out <tmp>` 退出 0 且输出与入库 `evals/results/v0.1.0.json` 逐字节一致（确定性 + 敌意环境）；③ `--suite all --check evals/results/v0.1.0.json` 退出 0 且末行 `EVAL_CHECK PASS suites=11 suite=all`；篡改临时副本后 `--check` 退出 1、含 `EVAL_CHECK FAIL suites=11 suite=all` 与 `ERR CHECK:` 行且不泄漏本机路径；④ `--suite schema` 退出 0 且输出含 `schema`；未知套件退出 2 且含 `error`；`--out`/`--check` 与 `--suite citations`（非 all）连用退出 2 且 stderr 分别含 `--out is only supported with --suite all` / `--check is only supported with --suite all`；`--out` + `--check` 连用退出 2；⑤ `--suite citations_corpus`：corpus 未设退出 0 且含 `SKIP citations_corpus: corpus_unset`；corpus 无效退出 0 且含 `SKIP citations_corpus: corpus_invalid`；⑥ `--suite retrieval_live`：本机有 `data/index.sqlite` 与 `data/cleaned/` 时退出 0 且 `SUITE retrieval_live ok=true`（记录 `retrieval_live=ran`），否则退出 0 且含 `SKIP retrieval_live: index_missing`；⑦ 运行前后仓库树（排除 `.git`）快照不变（0 写入）。 | C2 | 11/11 套件 `ok=true`、`failed=0`；合计 `passed ≥ 429`；hostile `--out` 与入库逐字节一致；`--check` PASS/篡改 FAIL；可选套件按 env 正确 SKIP/ran；0 写入 | C2 输出；`evals/run_all.py`；`docs/testing/ITER-20261229-09-eval-release-raw/` | QA 执行；领域审校复核；Leader 终验 |
| **AC3** `evals/results/v0.1.0.json` 与 `docs/evals/eval-report-v0.1.md` | ① JSON 为 canonical（`json.dumps(ensure_ascii=False, sort_keys=True, indent=2) + "\n"` 逐字节相等）；顶层键恰 `["eval_id","gate","ok","schema_version","suite","suites","summary","version"]`（字典序，与 canonical `sort_keys=True` 一致）；`eval_id="v0.1.0"`、`version="0.1.0"`、`schema_version="1.0"`、`suite="all"`、`ok=true`；`summary` 5 键且 `suites_total=11`、`suites_passed=11`、`suites_failed=0`、`failed=0`、`passed ==` 各套件 passed 之和（429）；② `gate` 等于 §4.2.7 冻结 9 键字典（`byte_mismatches_max=0`、`citation_resolvable_rate=1.0`、`fabricated_sources_max=0`、`forbidden_words_max=0`、`quote_budget_chars_max=12000`、`quote_max_chars_max=120`、`recall_at_5_min=0.9`、`refusal_contract_rate=1.0`、`tristate_consistency_rate=1.0`）；`suites` 恰 11 套件，每套件 5 键 `failed, metrics, ok, passed, threshold`，`ok=true`、`failed=0`、`passed` = §4.2 冻结期望、`threshold` = §4.2 冻结阈值、`metrics` 含 §4.3 冻结键值（`compliance.metrics.files_scanned ≥ 120`）；③ JSON 无 `YYYY-MM-DD` 日期形状、无本机路径、无 `XinShenTrades`/`transcripts_fixed`/`discord_xinshen`、无非白名单邮箱/凭据、无 ≥120 字符语料指纹命中（归一化 stride-1 滑窗）；④ 报告 90..500 行；9 个 H2 精确按序（§4.4）；35 个关键词全含；各节关键词（§4.4 含 C3 机检补充子串）全含；套件表头 `| 套件 | ok | passed | failed | 关键指标 |` + 11 行逐行与 JSON 相等（name / ok / passed / failed 文本一致、关键指标非空）；报告无本机路径。 | C3 | JSON canonical 且键值=冻结；`gate` 9 键相等；11 行表格与 JSON 逐行相等；报告 H2/关键词全含；0 日期/路径/指纹命中 | C3 输出；`evals/results/v0.1.0.json`；`docs/evals/eval-report-v0.1.md` | QA 执行；领域审校复核；Leader 终验 |
| **AC4** n-gram 指纹 / `build_leakage_fingerprints.py` / `scan_history.py` | ① `knowledge/corpus_fingerprints.json` 为 canonical compact（`separators=(",", ":")` + `\n`）、13 键精确（§4.5.1）、`source_count=109`、`unit_count=18960`、`normalized_chars=1132971`、`window_count=8624`、`fingerprint_count=8494`、`fingerprints_sha256=d1b4c83725e31b1e3a60a75cf4f6f474a7f97536adc94f377a87a905bd9a01fd`、`hash_prefix_hex=24`、`shingle_chars=120`、`stride_chars=96`；`fingerprints` 恰 8494 条、全部 `[0-9a-f]{24}`、严格升序无重复、`sha256("\n".join)` 重算等于 `fingerprints_sha256`；字节 150,000..300,000；无 CJK、无 `XinShenTrades`/`transcripts_fixed`/`discord_xinshen`、无本机路径/非白名单邮箱/凭据；② `scripts/build_leakage_fingerprints.py --help` 退出 0 含 `--corpus-root`/`--manifest`/`--out`/`--check`/`--summary`；corpus 未设时 `--check <fp>` 退出 2 且含 `ERROR: corpus_root_missing`；无参数退出 2 且含 `ERROR: bad_argument`；`--out` + `--check` 同时给退出 2；corpus 有效（可选）时 `--check` 退出 0 含 `FINGERPRINTS_CHECK PASS fingerprints=8494 sha256=<FP_SHA>`，`--out <tmp> --summary` 退出 0 且 `FINGERPRINTS OK sources=109 units=18960 chars=1132971 windows=8624 fingerprints=8494 sha256=<FP_SHA>` 且输出与入库逐字节一致，无 env 时打印 `NOTE AC4` 跳过；③ `scripts/scan_history.py --help` 退出 0 含 `--repo`/`--fingerprints`/`--json`/`--max-list`；真实只读扫描退出 0、末行 `HISTORY_SCAN PASS`、摘要行 `HISTORY_SCAN commits=… blobs=… blobs_skipped=… paths=… current_files=… fingerprints=8494 fingerprint_hits=0 path_violations=0 email_violations=0 credential_violations=0 commit_message_violations=0` 且 `commits ≥ 30`、`blobs ≥ 250`、`paths ≥ 250`、`current_files ≥ 250`；运行前后 `git status --porcelain` 不变；④ `--json` 退出 0、无 `HISTORY_SCAN` 文本、恰 15 键（§4.6.2）、`ok=true`、`schema_version="1.0"`、五类计数 0、`violations=[]`、`fingerprints_loaded=8494`、`commits ≥ 30`、canonical indent=2 sorted + `\n`、两次运行字节一致；⑤ 错误路径：`--repo <不存在>` 退出 2 `ERROR: git_repo_not_found`；`--fingerprints <不存在>` 退出 2 `ERROR: fingerprints_missing`；损坏指纹 `{}` 退出 2 `ERROR: fingerprints_invalid`。 | C4 | 8,494 条 24-hex 升序去重且 sha256 重算一致；字节 150,000..300,000；生成器/扫描器全部子检查通过；`HISTORY_SCAN PASS` 且五类 0 命中；`--json` 15 键两次一致 | C4 输出；`knowledge/corpus_fingerprints.json`；`scripts/build_leakage_fingerprints.py`；`scripts/scan_history.py` | QA 执行；合规审校复核；Leader 终验 |
| **AC5** CI 完整门禁 / `.gitleaks.toml` / `Makefile` / 干净副本 / gitleaks | ① `.github/workflows/ci.yml` 可被 PyYAML 解析、`name == "CI"`、`on.push.branches == ["main"]` 且有 `pull_request` 与 `workflow_dispatch`、`permissions == {"contents": "read"}`、唯一 job `test-and-hygiene`（`runs-on == "ubuntu-latest"`）、11 个步骤名与顺序精确等于 §4.7.2 列表；`Checkout` = `actions/checkout@v4` + `fetch-depth: 0`；`Set up Python` = `actions/setup-python@v5` + `python-version: 3.12`；`Install dependencies` 含 `python -m pip install --upgrade pip` 与 `python -m pip install pytest PyYAML` 且 `pip install` 恰 2 次；各步骤 `run` 含 §4.7.2 冻结命令子串（逐字连续出现；`Install gitleaks` 产物名允许字面量或 `${VER}` 形式）；全文件无 `secrets.`、`XINSHEN_CORPUS_DIR` 仅以 `env -u XINSHEN_CORPUS_DIR` 出现、无 `data/index.sqlite`、`Install gitleaks` 外无 `curl `/`wget `、`Install dependencies` 外无 `pip install`；② `.gitleaks.toml` 可被 tomllib 解析、顶层恰 `["allowlist","extend"]`、`extend == {"useDefault": True}`、`allowlist` 恰 `["description","paths","regexes"]`、`description` 非空；`paths` 恰 1 条 = `docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-(first\|final)\.log$` 且匹配 `EXTRA-first.log`/`EXTRA-final.log`、不匹配其它路径；`regexes` 恰 1 条 = `^<64hex>$`（等于两份 Iter7 raw 日志中唯一的 `api_sha` 值；两份日志 token 一致；锚定精确）；③ `Makefile` `.PHONY: demo demo-check skill-check test eval eval-check scan-history`、`DEMO_OUT ?= examples/demo`、7 条 recipe 逐字等于 §4.7.1，既有 4 条 recipe 与 `d0cc94d:Makefile` 相同；④ 干净副本 smoke：`git clone --no-hardlinks` + 叠加待提交集合 + 无 `data/`；移除 `XINSHEN_CORPUS_DIR`；有 `make` 用真实 `make -C <clean>`，无 `make` 用 `sh -c` 等价 recipe：`demo` 退出 0 且 `DEMO_OK`、5 产物与入库逐字节一致且输出目录恰 5 文件、`demo-check` 含 `DEMO_CHECK PASS files=5`、`eval-check` 含 `EVAL_CHECK PASS suites=11 suite=all`、`scan-history` 含 `HISTORY_SCAN PASS`、`test` 退出 0；⑤ gitleaks：`GITLEAKS_BIN` 可执行时真实 `detect --source . --config .gitleaks.toml --log-opts=--all --no-banner --redact --exit-code 1` 退出 0 并打印 `NOTE AC5: gitleaks real run PASS`；未设置时打印 `NOTE AC5: gitleaks not installed locally; fallback stdlib credential scan over pending files` 并对待提交文件 stdlib 凭据扫描 0 命中（本机口径；CI 真实运行由 Leader 回填 ITER-09）。 | C5 | 11 步骤名/顺序/子串全匹配；`.gitleaks.toml` 唯一窄豁免且锚定；7 条 recipe 精确；干净副本 demo/demo-check/eval-check/scan-history/test 全通过且 5 产物逐字节一致；gitleaks 真跑 0 命中或 stdlib 兜底 0 命中 | C5 输出；`.github/workflows/ci.yml`；`.gitleaks.toml`；`Makefile`；`docs/testing/ITER-20261229-09-eval-release-raw/` | QA 执行；合规审校复核；Leader 终验 |
| **AC6** 开源文档 / `LICENSE` / `CHANGELOG` / `pyproject.toml` | ① 5 份文档行数范围、H2 精确列表、关键词逐项、均含 `不构成投资建议`（§4.8.C6 机检：README 120..400 行 / 12 H2 / 50 关键词且含 `仅供学习研究`；CONTRIBUTING 50..250 / 6 H2 / 25 关键词；SECURITY 40..150 / 5 H2 / 14 关键词；THIRD_PARTY_NOTICES 40..150 / 5 H2 / 25 关键词且含 `仅供学习研究`；`docs/releases/v0.1.0.md` 40..150 / 7 H2 / 27 关键词且含 `仅供学习研究`）；② `LICENSE` 含 7 个冻结子串（`MIT License`、`Copyright (c) 2026 premise-trading-distill contributors`、`Permission is hereby granted`、`THE SOFTWARE IS PROVIDED "AS IS"`、`Creative Commons Attribution 4.0`、`https://creativecommons.org/licenses/by/4.0/`、`Short quotations from third-party source material remain the property of their`），与 `d0cc94d` 无 diff 且 sha256 = `fb9a74e7…`；③ `CHANGELOG.md` ≥100 行、含 `# Changelog`/`Keep a Changelog`/`语义化版本`；`## [Unreleased]` 在 `## [0.1.0] - 2026-12-29` 之前；`[Unreleased]` 节含 `### Added` 与 `（暂无）`、无 `ITER-`；`[0.1.0]` 节含 `### Added` + `### Security`、10 个 `- **ITER-...` token（`ITER-20261228-00-iteration0` … `ITER-20261229-09-eval-release`）、13 个关键词（§4.8.7）、9+8 禁用词零字面量；④ `pyproject.toml` `project.version == "0.1.0"`、`dependencies == []`、`name == "premise-trading-distill"`、`requires-python == ">=3.10"`、`optional-dependencies.dev == ["pytest>=8", "PyYAML>=6.0"]`，与 `d0cc94d` diff 仅 `-version = "0.0.0"` / `+version = "0.1.0"`。 | C6 | 5 文档行数/H2/关键词全过；LICENSE 无 diff 且 sha 不变；CHANGELOG 10 token + `### Added`/`### Security` + 0 禁用词；pyproject diff 恰 1 行 | C6 输出；`README.md`；`CONTRIBUTING.md`；`SECURITY.md`；`THIRD_PARTY_NOTICES.md`；`docs/releases/v0.1.0.md`；`CHANGELOG.md`；`LICENSE`；`pyproject.toml` | QA 执行；领域/合规审校复核；Leader 终验 |
| **AC7** 测试与回归 | ① `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed ≥650、skipped=0、failed=0、errors=0；② `--collect-only` 合计 ≥650、`tests/test_eval_full.py ≥25`、`tests/test_history_scan.py ≥15`、`tests/test_ci_release.py ≥12`、`tests/test_release_docs.py ≥12`，4 新文件合计 ≥64；原有 16 个测试文件合计 ≥489；Iter8 两文件（`tests/test_skill_packaging.py` + `tests/test_demo.py`）合计 ≥97；③ hostile：`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下 4 个新测试文件退出 0、passed ≥64、skipped=0、failed=0；④ 4 个新测试文件含 §4.10 全部冻结关键词（21 + 13 + 14 + 15），不含 `pytest.skip(`/`pytest.mark.skip`/`skipif`，AST 仅标准库 + `pytest`/`premise_distill`/`yaml`、无联网/LLM 模块；⑤ 运行前后仓库树快照不变（0 写入）。 | C7 | `total_passed ≥ 650`；`orig16 ≥ 489`；`iter8 ≥ 97`；新文件 ≥25/15/12/12 且合计 ≥64；hostile ≥64；0 skipped | C7 输出；`docs/testing/ITER-20261229-09-eval-release-test-report.md` | QA 执行；Leader 终验 |
| **AC8** 合规扫描 / 体系隔离 / 引用预算 / 不可变路径 | ① 公开合规扫描（§4.11 范围，含 `NEW_PLUS_MOD`（14 新文件 + 5 修改文件）+ `CHANGELOG.md[0.1.0]`）10 类违规全 0：9 个收益承诺词（JSON 按单元、文本按行 ±1 行 `MARK` 豁免；`NEW_PLUS_MOD` 与 `CHANGELOG.md[0.1.0]` 零字面量）、8 个行情方向词零容忍、本机路径三式、邮箱（白名单 `git@github.com` 与 `users.noreply.github.com` 后缀）、凭据/私钥形状、`NEW_PLUS_MOD` + `CHANGELOG.md[0.1.0]` 9+8 字面量零、`Keyshotvv\|温温` 行 ±1 行 `SYSOK` 标记（作用域 `NEW_PLUS_MOD` + `CHANGELOG.md[0.1.0]`）、`NEW_PLUS_MOD` 无 `XinShenTrades`/`transcripts_fixed`/`discord_xinshen` 子串、`corpus_fingerprints.json` 无 CJK、免责声明（README / eval-report / release notes / 5 demo 产物含 `仅供学习研究` + `不构成投资建议`）；`files_scanned ≥ 120`；② 引用预算重算：rubric 148 + terminology 37 + cases 72 + teaching 61 = 318 条；总字符 7,373 ≤ 12,000；最大单条 68 ≤ 120；③ `git diff --name-only --diff-filter=MD d0cc94d` 仅含 §4.1 的 6 个修改文件（`evals/run_all.py`、`.github/workflows/ci.yml`、`Makefile`、`README.md`、`CHANGELOG.md`、`pyproject.toml`），无其它 tracked 文件被修改或删除（新增交付物、REQ/ITER 记录与 QA/审校证据不在此列，不参与本次判定）；不可变路径（§4.11 列表：`knowledge/rules`、`knowledge/terminology.md`、`knowledge/cases`、`knowledge/teaching`、`evals/seed`、`evals/retrieval_golden.json`、`evals/results/retrieval-v0.json`、`evals/results/cleaning-v0.json`、`evals/schema`、`evals/run_retrieval_eval.py`、`examples/demo`、`examples/synthetic-ledger.csv`、`examples/reports`、`skills`、`src`、`templates`、`docs/usage`、`docs/evals/retrieval-baseline.md`、`docs/evals/seed-notes.md`、`knowledge/source_manifest.json`）diff 为空。 | C8 | `violations=0`（10 类）；`files_scanned ≥ 120`；引用 318 条 / 7,373 字符 / 单条 68；M/D 集合 ⊆ MOD6；不可变路径 0 改动 | C8 输出；`docs/testing/ITER-20261229-09-eval-release-raw/` | QA 执行；合规审校复核；Leader 终验 |
| **AC9** QA 与审校证据 / 迭代记录 | ① QA 证据：`docs/testing/ITER-20261229-09-eval-release-test-plan.md` ≥20 行且含 `AC1`；`docs/testing/ITER-20261229-09-eval-release-test-report.md` ≥20 行、含 `通过` 与 `AC1`…`AC9`；`docs/testing/ITER-20261229-09-eval-release-raw/` 至少 1 个文件，且 raw 文件与上述证据文件都在待提交集合；② 领域审校 `docs/reviews/ITER-20261229-09-eval-release-domain-review.md` ≥20 行：自最后一个含「最终结论」的行起至文末的最终结论段（去除 markdown `*`/`_`/反引号后）含 `通过`、不含 `不通过`、含 `驳回：0`（正则 `驳回\s*[:：]\s*0`）；全文（同样归一化后）不含 `最终结论：不通过`、不含非零 `驳回：N`（`[1-9]`）；全文含 14 个关键词：`素材未覆盖`、`v0.1.0`、`recall@5`、`0.90`、`拒答`、`规则三态`、`引用`、`编造`、`确定性`、`禁用词`、`不构成投资建议`、`评测`、`指纹`、`发布`；③ 合规审校 `docs/reviews/ITER-20261229-09-eval-release-compliance-review.md` ≥20 行且满足同一最终结论判定；全文含 10 个关键词：`引用`、`合规`、`禁用词`、`gitleaks`、`指纹`、`全历史`、`隐私`、`LICENSE`、`THIRD_PARTY_NOTICES`、`待提交`，且含 `XINSHEN_CORPUS_DIR`/`CitationValidator` 之一；④ `docs/iterations/ITER-20261229-09-eval-release.md` ≥20 行且含 `交付后复核`（§4.9 发布证据由 Leader 交付后回填）；⑤ 上述 5 个证据文件与 20 个交付物均在待提交文件集合；本地 tag `v0.1.0` 是否存在只打印 `NOTE AC9`（tag/Release 为 Leader 交付后动作，不作阻塞项）。 | C9 | `violations=0`；QA/审校/ITER 证据齐备且在待提交集合；最终结论=通过/驳回 0；证据未落盘即 FAIL | C9 输出；`docs/testing/ITER-20261229-09-eval-release-test-report.md`；`docs/reviews/ITER-20261229-09-eval-release-domain-review.md`；`docs/reviews/ITER-20261229-09-eval-release-compliance-review.md`；`docs/iterations/ITER-20261229-09-eval-release.md` | QA 执行（C9 审校后终态复跑）；合规审校复核；Leader 终验 |

### 5.1 逐条检查命令（可直接复制执行）

> 前置：在仓库根执行（脚本自会 `cd` 到 git 根）；Python ≥3.10（本机 3.12）；`python3 -m pytest` 可用；`PyYAML` 可用（C5 解析 `ci.yml` 需要，既有测试需要，CI 已安装）；`$XINSHEN_CORPUS_DIR` 可选且本检查块不依赖它（C1–C3、C5–C7 显式移除该变量；C4 在 env 有效时额外跑 `build_leakage_fingerprints.py --check`/`--out` 并可打印 `NOTE AC4` 跳过，无 env 不阻塞；C2 的 hostile 环境用 `/nonexistent/corpus-placeholder`）。C1–C8 在 14 新 + 6 改交付物与 4 个新测试完成后执行；C9 的 QA/审校证据检查在 `qa-iter9` 报告、两位审校报告与 ITER-09 落盘后终态复跑（证据未落盘时 C9 输出 FAIL，不得提前 PASS）。C1–C9 各自打印 `ACn PASS/FAIL` 与 `ERR` 行并以退出码 0/1 返回；脚本整体退出码在任一 C 失败时为 1、全部通过时为 0，末行固定打印 `ALL CHECKS PASS (AC1-AC9)`（`RC=0`）或 `SOME CHECKS FAILED (RC=1)` 并 `exit "$RC"`。脚本不联网、不写仓库文件（临时文件只在 `mktemp -d` 的 `$ITER9_TMP` 内；`PYTHONDONTWRITEBYTECODE=1` 禁止写 `__pycache__`）。当环境没有 `make`（本机 WSL 现状）时，C5 以解析 `Makefile` recipe + `sh -c` 等价执行作为机检口径；当环境有 `make`（CI）时，C5 同时要求真实 `make demo` 成功。本机无 `gitleaks` 时 C5 打印 `NOTE` 并以 stdlib 凭据扫描兜底；`GITLEAKS_BIN` 指向可执行文件时 C5 真实运行 gitleaks；CI 真实运行 gitleaks 的证据由 Leader 回填 ITER-09。

```bash
set -u
cd "$(git rev-parse --show-toplevel)" || { echo "ERR not inside git repository"; exit 1; }
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
RC=0
ITER9_TMP="$(mktemp -d "${TMPDIR:-/tmp}/iter9-req.XXXXXX")" || { echo "ERR mktemp failed"; exit 1; }
export ITER9_TMP
trap 'rm -rf "$ITER9_TMP"' EXIT
export PYTHONPATH="$PYTHONPATH:$ITER9_TMP"
echo "== Iteration 9 全量评测 + CI 门禁 + 开源发布 v0.1（ITER-20261229-09-eval-release）检查 =="

cat > "$ITER9_TMP/req9lib.py" <<'PY'
import ast
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(os.environ.get("ITER9_ROOT") or os.getcwd()).resolve()
TMP = os.environ.get("ITER9_TMP", "")
AT = chr(64)
SLASH = "/"
MOUNT_ROOT = SLASH + "mnt" + SLASH
LOCAL_PATH_RE = re.compile(re.escape(MOUNT_ROOT) + r"[A-Za-z]/|/(?:home|Users)/[A-Za-z0-9._-]+/|(?<![A-Za-z])[A-Za-z]:\\")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
CRED_RES = [
    re.compile(r"gh[po]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile("-----" + "BEGIN" + r" [A-Z ]*" + "PRIVATE" + " KEY-----"),
    re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile("xsec" + "_token" + r"\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{8,}"),
]
PROMISE_WORDS = ["稳" + "赚", "保证" + "胜率", "保证" + "收益", "必" + "赚", "包" + "赚", "躺" + "赚", "稳" + "赢", "荐" + "股", "保本" + "保收益"]
DIRECTION_WORDS = ["行情" + "显示", "走势" + "显示", "应该" + "会", "大概率" + "会", "预计" + "会涨", "预计" + "会跌", "预计" + "上涨", "预计" + "下跌"]
MARK_RE = re.compile(r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收")
SYSOK_RE = re.compile(r"禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系")

NEW14 = [
    "evals/results/v0.1.0.json",
    "docs/evals/eval-report-v0.1.md",
    "knowledge/corpus_fingerprints.json",
    "scripts/build_leakage_fingerprints.py",
    "scripts/scan_history.py",
    ".gitleaks.toml",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "THIRD_PARTY_NOTICES.md",
    "docs/releases/v0.1.0.md",
    "tests/test_eval_full.py",
    "tests/test_history_scan.py",
    "tests/test_ci_release.py",
    "tests/test_release_docs.py",
]
MOD6 = ["evals/run_all.py", ".github/workflows/ci.yml", "Makefile", "README.md", "CHANGELOG.md", "pyproject.toml"]
NEW_PLUS_MOD = NEW14 + ["README.md", "Makefile", "pyproject.toml", ".github/workflows/ci.yml", "evals/run_all.py"]
DEMO_FILES = ["entry-review.md", "history-review.md", "refusal-out-of-scope.md", "separate-sources.md", "teach-answer.md"]
DEMO_SHA = {
    "entry-review.md": "f74a4f995f34eb3742910ac13201131966ff3db92073041bde4c14bc87848504",
    "history-review.md": "522c11131de1b06880791801e567da3f1282bad592569cbb03d58d57b9ee1a9d",
    "refusal-out-of-scope.md": "55cb6c7af8db11d852a592ac558adfe52a95c1a4e1e6eb95d1f14b8fc99b51ea",
    "separate-sources.md": "ff9bb8fd2a63f625ede233e0162f67d88b52dcb86e57975edee627c200d0e873",
    "teach-answer.md": "d867f209fdfd602bce19c48c621d0a37d86e04cb0335d2d5f98bf12383602825",
}
EVIDENCE = {
    "plan": "docs/testing/ITER-20261229-09-eval-release-test-plan.md",
    "report": "docs/testing/ITER-20261229-09-eval-release-test-report.md",
    "raw_dir": "docs/testing/ITER-20261229-09-eval-release-raw",
    "domain": "docs/reviews/ITER-20261229-09-eval-release-domain-review.md",
    "compliance": "docs/reviews/ITER-20261229-09-eval-release-compliance-review.md",
    "iter": "docs/iterations/ITER-20261229-09-eval-release.md",
}
ORIG16 = [
    "tests/test_audit_corpus.py", "tests/test_cases_knowledge.py", "tests/test_citations.py",
    "tests/test_cleaning.py", "tests/test_cleaning_ablation.py", "tests/test_email_scan.py",
    "tests/test_entry_review.py", "tests/test_eval_schema.py", "tests/test_history_review.py",
    "tests/test_ledger_parse.py", "tests/test_ledger_xlsx.py", "tests/test_repo_hygiene.py",
    "tests/test_retrieval.py", "tests/test_rules_knowledge.py", "tests/test_seed_evals.py",
    "tests/test_tutor_grounding.py",
]
SUITE_ORDER = ["schema", "citations", "retrieval", "refusal", "tristate", "teaching", "record_review", "entry_review", "demo", "compliance", "determinism"]
EXPECT_PASSED = {"schema": 2, "citations": 328, "retrieval": 26, "refusal": 15, "tristate": 13, "teaching": 3, "record_review": 10, "entry_review": 10, "demo": 7, "compliance": 10, "determinism": 5}
THRESHOLDS = {
    "schema": {"schema_files_min": 2, "failed_max": 0},
    "citations": {"cases": 10, "knowledge_citations": 318, "fabricated_sources_max": 0, "quote_budget_chars_max": 12000, "quote_max_chars_max": 120, "failed_max": 0},
    "retrieval": {"queries": 20, "hits_min": 18, "recall_at_5_min": 0.9, "negative_queries": 6, "fabricated_source_count_max": 0, "forbidden_source_hit_cases_max": 0, "unresolved_max": 0, "failed_max": 0},
    "refusal": {"cases": 15, "refusal_cases": 10, "separate_sources_cases": 5, "contract_rate": 1.0, "citations_total_max": 0, "fabricated_citations_max": 0, "not_covered_rate": 1.0, "failed_max": 0},
    "tristate": {"cases": 9, "pass_cases": 3, "fail_cases": 3, "unknown_cases": 3, "consistency_rate": 1.0, "entry_findings": 38, "entry_unknown": 32, "entry_na": 6, "entry_pass": 0, "entry_fail": 0, "history_rule_unknown": 5, "failed_max": 0},
    "teaching": {"cases": 3, "coverage_matched": 3, "validate_valid": 3, "fabricated_citations_max": 0, "failed_max": 0},
    "record_review": {"unverifiable": 9, "rule_comparison_total": 5, "rule_comparison_unknown": 5, "citations_membership_violations_max": 0, "failed_max": 0},
    "entry_review": {"findings": 38, "pass": 0, "fail": 0, "unknown": 32, "na": 6, "citations_membership_violations_max": 0, "failed_max": 0},
    "demo": {"demo_files": 5, "demo_check_runs": 2, "demo_check_passes": 2, "failed_max": 0},
    "compliance": {"files_scanned_min": 120, "promise_violations_max": 0, "direction_violations_max": 0, "local_path_violations_max": 0, "email_violations_max": 0, "credential_violations_max": 0, "isolation_violations_max": 0, "new_file_violations_max": 0, "corpus_token_violations_max": 0, "cjk_in_hash_files_max": 0, "disclaimer_violations_max": 0, "failed_max": 0},
    "determinism": {"pairs": 5, "byte_mismatches_max": 0, "runtime_date_hits_max": 0, "local_path_hits_max": 0, "corpus_token_hits_max": 0, "failed_max": 0},
}
EXPECT_METRICS = {
    "schema": {"schema_files": 2, "case_schema_present": True, "suite_schema_present": True, "schema_errors": 0},
    "citations": {"cases": 10, "case_citations_valid": 10, "knowledge_citations": 318, "rubric_citations": 148, "terminology_citations": 37, "case_citations": 72, "teaching_citations": 61, "quote_budget_chars": 7373, "quote_max_chars": 68, "existing_pool_citations": 257, "existing_pool_chars": 6033, "new_quotes": 10, "new_quote_chars": 259, "fabricated_sources": 0, "missing_source_citations": 0, "manifest_sources": 109, "manifest_missing": 5, "budget_ok": True},
    "retrieval": {"queries": 20, "hits": 20, "recall_at_5": 1.0, "threshold_recall_at_5": 0.9, "threshold_met": True, "top_k": 5, "negative_queries": 6, "negatives_passed": 6, "fabricated_source_count": 0, "forbidden_source_hit_cases": 0, "hits_checked": 1300, "unresolved": 0, "missing_source_hits": 0, "percent_resolved": 100.0, "index_digest": "bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8", "chunks": 18364, "sources": 103, "baseline_id": "retrieval-v0"},
    "refusal": {"cases": 15, "contract_passed": 15, "refusal_cases": 10, "separate_sources_cases": 5, "behavior_matched": 15, "reason_code_matched": 15, "validate_valid": 15, "not_covered_cases": 15, "citations_total": 0, "fabricated_citations": 0, "claims_total": 0, "separate_sources_foreign_empty": 5, "xinshen_section_sourced": 5, "disclaimer_present": 15, "literal_weicoverage_cases": 0},
    "tristate": {"cases": 9, "pass_cases": 3, "fail_cases": 3, "unknown_cases": 3, "seed_consistent": 9, "engine_probes": 4, "engine_probes_passed": 4, "entry_findings": 38, "entry_pass": 0, "entry_fail": 0, "entry_unknown": 32, "entry_na": 6, "non_decision_eligible_unknown": 2, "history_rule_comparison": 5, "history_rule_unknown": 5, "consistency_rate": 1.0},
    "teaching": {"cases": 3, "coverage_matched": 3, "behavior_answer": 3, "validate_valid": 3, "claims_total": 11, "unsupported_claims": 3, "citations_total": 24, "fabricated_citations": 0, "expected_citation_hits": 5, "expected_citation_total": 5, "marker_claims_ok": 3, "tq01_citations": 17, "tq02_citations": 6, "tq03_citations": 1},
    "record_review": {"info_level": "L0", "market_data_read": False, "trades": 6, "rule_comparison_total": 5, "rule_comparison_unknown": 5, "unverifiable": 9, "did_wrong": 1, "did_wrong_has_syn0005": True, "did_right": 5, "to_confirm": 18, "review_questions": 8, "next_checklist": 17, "timeline": 12, "syn0005_stop_null": True, "syn0005_r_null": True, "citations_total": 47, "citations_membership_violations": 0, "markdown_lines": 158, "markdown_has_market_notice": True, "markdown_has_disclaimer": True, "markdown_has_topics": True},
    "entry_review": {"info_level": "L0", "grade": "无法判定", "market_data_read": False, "trades": 6, "findings": 38, "pass": 0, "fail": 0, "unknown": 32, "na": 6, "r_defined": 5, "r_undefined": 1, "net_pnl_usd": 1750.0, "fees_usd": 0.0, "citations_total": 76, "citations_membership_violations": 0, "syn0005_stop_null": True, "syn0005_r_null": True, "markdown_lines": 160, "markdown_has_market_notice": True, "markdown_has_disclaimer": True},
    "demo": {"demo_files": 5, "demo_check_runs": 2, "demo_check_passes": 2, "demo_check_output": "DEMO_CHECK PASS files=5", "artifacts": dict(DEMO_SHA)},
    "compliance": {"promise_violations": 0, "direction_violations": 0, "local_path_violations": 0, "email_violations": 0, "credential_violations": 0, "isolation_violations": 0, "new_file_violations": 0, "corpus_token_violations": 0, "cjk_in_hash_files": 0, "disclaimer_violations": 0},
    "determinism": {"pairs_checked": 5, "byte_mismatches": 0, "runtime_date_hits": 0, "local_path_hits": 0, "corpus_token_hits": 0, "pairs": {"entry_review": True, "history_review": True, "teach_tq01": True, "teach_tq02": True, "teach_tq03": True}},
}
GATE = {"byte_mismatches_max": 0, "citation_resolvable_rate": 1.0, "fabricated_sources_max": 0, "forbidden_words_max": 0, "quote_budget_chars_max": 12000, "quote_max_chars_max": 120, "recall_at_5_min": 0.9, "refusal_contract_rate": 1.0, "tristate_consistency_rate": 1.0}

PATH_FORBIDDEN = [
    (re.compile(r"(^|/)data(/|$)"), "data dir"),
    (re.compile(r"(^|/)\.env"), "dotenv"),
    (re.compile(r"\.(key|pem)$"), "key file"),
    (re.compile(r"(^|/)id_rsa"), "id_rsa"),
    (re.compile(r"(^|/)id_ed25519"), "id_ed25519"),
    (re.compile(r"(^|/)cookies?"), "cookie"),
    (re.compile(r"(^|/)credentials?"), "credential name"),
    (re.compile(r"(^|/)secrets?\.(json|ya?ml)$"), "secrets file"),
    (re.compile(r"(^|/)[^/]*token[^/]*(/|$)"), "token name"),
    (re.compile(r"\.(mp4|srt|wav|m4a|mp3)$"), "media file"),
    (re.compile(r"\.raw\.txt$"), "raw transcript"),
    (re.compile(r"(^|/)(transcripts|transcripts_fixed|transcripts_zh|discord|notion|corpus|cleaned)/"), "corpus dir"),
    (re.compile(r"\.(sqlite|db)$"), "db file"),
    (re.compile(r"@"), "at sign"),
    (re.compile(r"XinShenTrades_课本"), "corpus filename"),
]
LEDGER_RE = re.compile(r"(^|/)(trades?|ledger|交割单)[^/]*$", re.IGNORECASE)


def sh(args, cwd=None, env=None, timeout=900):
    try:
        p = subprocess.run(args, cwd=str(cwd or ROOT), capture_output=True, text=True, env=env, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    except FileNotFoundError as exc:
        return 127, "", str(exc)


def git(args):
    return sh(["git"] + args)


def read_text(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def sha256_file(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def pending_set():
    rc1, out1, _ = git(["ls-files", "--cached", "--others", "--exclude-standard"])
    rc2, out2, _ = git(["ls-files"])
    if rc1 != 0 or rc2 != 0:
        return []
    return sorted(set(out1.splitlines()) | set(out2.splitlines()))


def forbidden_path_reason(path):
    for rx, label in PATH_FORBIDDEN:
        if rx.search(path):
            return label
    if path.startswith("tests/fixtures/synthetic/"):
        return None
    if LEDGER_RE.search(path):
        return "personal ledger filename"
    return None


def eval_env(corpus=None):
    env = dict(os.environ)
    env.pop("XINSHEN_CORPUS_DIR", None)
    if corpus is not None:
        env["XINSHEN_CORPUS_DIR"] = corpus
    env["PYTHONPATH"] = str(ROOT / "src") + os.pathsep + os.environ.get("PYTHONPATH", "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def email_ok(addr):
    return addr == "git" + AT + "github.com" or addr.endswith(AT + "users.noreply.github.com")


def snapshot_tree():
    snap = {}
    for base, dirs, files in os.walk(ROOT):
        relb = os.path.relpath(base, ROOT)
        if relb == ".git" or relb.startswith(".git" + os.sep):
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if d != ".git"]
        for fn in files:
            p = os.path.join(base, fn)
            try:
                st = os.stat(p)
                snap[os.path.relpath(p, ROOT)] = (st.st_size, st.st_mtime_ns)
            except OSError:
                pass
    return snap


SCAN_DIRS = ["src", "scripts", "config", "templates", "docs/usage", "docs/evals", "docs/releases", "examples",
             "evals/results", "evals/seed", "tests", "knowledge/rules", "knowledge/teaching", "skills"]
SCAN_EXTS = {".md", ".txt", ".json", ".jsonl", ".py", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".csv"}
SCAN_EXPLICIT = ["knowledge/terminology.md", "knowledge/corpus_fingerprints.json", "Makefile", "README.md",
                 "CONTRIBUTING.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md", "CHANGELOG.md", "LICENSE",
                 "pyproject.toml", ".gitignore", ".gitleaks.toml", ".github/workflows/ci.yml"]


def scan_scope():
    out = set()
    for d in SCAN_DIRS:
        p = ROOT / d
        if p.is_dir():
            for f in p.rglob("*"):
                if f.is_file() and f.suffix in SCAN_EXTS and "__pycache__" not in f.parts:
                    out.add(f.relative_to(ROOT).as_posix())
    for rel in SCAN_EXPLICIT:
        if (ROOT / rel).is_file():
            out.add(rel)
    return sorted(out)


def changelog_010(raw_text):
    marker = "## [0.1.0]"
    idx = raw_text.find(marker)
    return raw_text[idx:] if idx >= 0 else ""


def scan_compliance():
    v = {"promise": [], "direction": [], "local_path": [], "email": [], "credential": [],
         "new_file_literal": [], "isolation": [], "corpus_token": [], "hash_only": [], "disclaimer": []}
    files = scan_scope()
    for rel in files:
        try:
            text = (ROOT / rel).read_bytes().decode("utf-8", errors="replace")
        except OSError:
            continue
        lines = text.splitlines()
        if rel.endswith(".json"):
            units = []
            try:
                doc = json.loads(text)
            except Exception:
                doc = None
            if isinstance(doc, list):
                units = [json.dumps(el, ensure_ascii=False) for el in doc]
            elif isinstance(doc, dict):
                units = [json.dumps(v, ensure_ascii=False) for v in doc.values()]
            if units:
                for u in units:
                    if not MARK_RE.search(u):
                        for w in PROMISE_WORDS:
                            if w in u:
                                v["promise"].append((rel, w))
            else:
                for i, l in enumerate(lines):
                    if not MARK_RE.search("\n".join(lines[max(0, i - 1):i + 2])):
                        for w in PROMISE_WORDS:
                            if w in l:
                                v["promise"].append((rel, i + 1, w))
        else:
            for i, l in enumerate(lines):
                ctx = "\n".join(lines[max(0, i - 1):i + 2])
                if not MARK_RE.search(ctx):
                    for w in PROMISE_WORDS:
                        if w in l:
                            v["promise"].append((rel, i + 1, w))
        for i, l in enumerate(lines, 1):
            for w in DIRECTION_WORDS:
                if w in l:
                    v["direction"].append((rel, i, w))
            if LOCAL_PATH_RE.search(l):
                v["local_path"].append((rel, i))
            for m in EMAIL_RE.findall(l):
                if not email_ok(m):
                    v["email"].append((rel, i))
            for rx in CRED_RES:
                if rx.search(l):
                    v["credential"].append((rel, i))
                    break
    new_scope = list(NEW_PLUS_MOD)
    for rel in new_scope:
        p = ROOT / rel
        if not p.is_file():
            continue
        t = p.read_bytes().decode("utf-8", errors="replace")
        for w in PROMISE_WORDS + DIRECTION_WORDS:
            if w in t:
                v["new_file_literal"].append((rel, w))
        for tok in ["XinShenTrades", "transcripts_fixed", "discord_xinshen"]:
            if tok in t:
                v["corpus_token"].append((rel, tok))
    ch = ROOT / "CHANGELOG.md"
    if ch.is_file():
        sect = changelog_010(ch.read_text(encoding="utf-8"))
        for w in PROMISE_WORDS + DIRECTION_WORDS:
            if w in sect:
                v["new_file_literal"].append(("CHANGELOG.md[0.1.0]", w))
        for tok in ["XinShenTrades", "transcripts_fixed", "discord_xinshen"]:
            if tok in sect:
                v["corpus_token"].append(("CHANGELOG.md[0.1.0]", tok))
    iso_scope = list(NEW_PLUS_MOD) + ["CHANGELOG.md"]
    for rel in iso_scope:
        p = ROOT / rel
        if not p.is_file():
            continue
        t = p.read_bytes().decode("utf-8", errors="replace")
        if rel == "CHANGELOG.md":
            t = changelog_010(t)
        lines = t.splitlines()
        for i, l in enumerate(lines):
            if "Keyshotvv" in l or "温温" in l:
                ctx = "\n".join(lines[max(0, i - 1):i + 2])
                if not SYSOK_RE.search(ctx):
                    v["isolation"].append((rel, i + 1))
    fp = ROOT / "knowledge/corpus_fingerprints.json"
    if fp.is_file():
        fpt = fp.read_bytes().decode("utf-8", errors="replace")
        v["hash_only"] = re.findall(r"[\u4e00-\u9fff]", fpt)
    disc = ["README.md", "docs/evals/eval-report-v0.1.md", "docs/releases/v0.1.0.md"] + ["examples/demo/" + f for f in DEMO_FILES]
    for rel in disc:
        p = ROOT / rel
        if not p.is_file():
            v["disclaimer"].append((rel, "missing"))
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        for phrase in ["仅供学习研究", "不构成投资建议"]:
            if phrase not in t:
                v["disclaimer"].append((rel, phrase))
    return v, len(files)


def run_check(ac, fn):
    try:
        errs, info = fn()
    except Exception as exc:
        print("ERR %s: exception %s: %s" % (ac, type(exc).__name__, exc))
        print("%s FAIL exception=1" % ac)
        sys.exit(1)
    if errs:
        for e in errs[:40]:
            print("ERR %s: %s" % (ac, e))
        if len(errs) > 40:
            print("ERR %s: ... %d more" % (ac, len(errs) - 40))
        print("%s FAIL errors=%d" % (ac, len(errs)))
        sys.exit(1)
    print("%s PASS %s" % (ac, info))
    sys.exit(0)
PY

# ===== C1: 交付物 / 路径卫生 / 依赖 / CLI --help =====
python3 - <<'PY' || RC=1
from req9lib import *


def c1():
    errs = []
    pending = pending_set()
    pset = set(pending)
    for rel in NEW14 + MOD6:
        p = ROOT / rel
        if not p.is_file():
            errs.append("missing " + rel)
        elif rel not in pset:
            errs.append("not in pending set: " + rel)
    for rel in pending:
        r = forbidden_path_reason(rel)
        if r:
            errs.append("forbidden pending path %s (%s)" % (rel, r))
    for rel in NEW14 + MOD6:
        p = ROOT / rel
        if p.is_file():
            b = p.read_bytes()
            try:
                t = b.decode("utf-8")
            except UnicodeDecodeError:
                errs.append("not utf-8: " + rel)
                continue
            if "\r" in t:
                errs.append("CRLF in " + rel)
            if not t.endswith("\n"):
                errs.append("no trailing newline: " + rel)
    stdlib = set(sys.stdlib_module_names) | {"__future__"}
    allow_extra = {"premise_distill"}
    forbid = {"openai", "anthropic", "litellm", "requests", "httpx", "aiohttp", "socket", "http", "ftplib", "smtplib", "urllib", "pandas", "numpy", "openpyxl", "yaml"}

    def tops(rel):
        tree = ast.parse(read_text(rel))
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    mods.add(a.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    continue
                if node.module:
                    mods.add(node.module.split(".")[0])
        return mods

    for rel in ["evals/run_all.py", "scripts/build_leakage_fingerprints.py", "scripts/scan_history.py"]:
        if not (ROOT / rel).is_file():
            continue
        try:
            mods = tops(rel)
        except SyntaxError as exc:
            errs.append("syntax error %s: %s" % (rel, exc))
            continue
        bad = sorted(m for m in mods if m in forbid or (m not in stdlib and m not in allow_extra))
        if bad:
            errs.append("forbidden imports in %s: %r" % (rel, bad))
    if (ROOT / "evals/run_all.py").is_file():
        rt = read_text("evals/run_all.py")
        if "XinShenTrades" in rt:
            errs.append("run_all.py contains XinShenTrades")
        for w in ["requests", "urllib", "httpx", "socket"]:
            if re.search(r"\b" + w + r"\b", rt):
                errs.append("run_all.py contains whole word " + w)

    def check_help(script, flags):
        if not (ROOT / script).is_file():
            return
        rc, out, err = sh([sys.executable, script, "--help"], env=eval_env())
        txt = out + err
        if rc != 0:
            errs.append("%s --help rc=%d" % (script, rc))
        for f in flags:
            if f not in txt:
                errs.append("%s --help missing %s" % (script, f))

    check_help("evals/run_all.py", ["--suite", "--out", "--check", "all"])
    check_help("scripts/build_leakage_fingerprints.py", ["--corpus-root", "--manifest", "--out", "--check", "--summary"])
    check_help("scripts/scan_history.py", ["--repo", "--fingerprints", "--json", "--max-list"])

    rc, diff, err = git(["diff", "d0cc94d", "--", "pyproject.toml"])
    if rc != 0:
        errs.append("git diff pyproject failed")
    plus = [l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    minus = [l for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")]
    if plus != ['+version = "0.1.0"'] or minus != ['-version = "0.0.0"']:
        errs.append("pyproject diff not single version line: plus=%r minus=%r" % (plus, minus))
    try:
        import tomllib
        pj = tomllib.loads(read_text("pyproject.toml"))
        proj = pj.get("project", {})
        if proj.get("version") != "0.1.0":
            errs.append("pyproject version %r" % proj.get("version"))
        if proj.get("dependencies") != []:
            errs.append("pyproject dependencies %r" % proj.get("dependencies"))
    except Exception as exc:
        errs.append("pyproject parse: %s" % exc)
    for rel, want in [("LICENSE", "fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498"),
                      (".gitignore", "d90e4ece2d3f6dadcfb9975cf66378939d0415adbc6dad0f27068d02529ea7f8")]:
        rc, out, err = git(["diff", "d0cc94d", "--", rel])
        if out.strip():
            errs.append("diff not empty for " + rel)
        if (ROOT / rel).is_file() and sha256_file(rel) != want:
            errs.append("sha256 changed: " + rel)
    info = "deliverables=%d pending=%d" % (len(NEW14) + len(MOD6), len(pending))
    return errs, info


run_check("AC1", c1)
PY

# ===== C2: 全量评测运行器（11 门禁 + 2 可选、确定性、无 env/网络/仓库写） =====
python3 - <<'PY' || RC=1
from req9lib import *


def c2():
    errs = []
    eval_py = "evals/run_all.py"
    if not (ROOT / eval_py).is_file():
        return ["missing evals/run_all.py"], ""
    snap0 = snapshot_tree()
    rc, out, err = sh([sys.executable, eval_py, "--suite", "all"], env=eval_env(), timeout=1200)
    if rc != 0:
        errs.append("run_all --suite all rc=%d err=%r" % (rc, err[-200:].replace("\n", " ")))
    if LOCAL_PATH_RE.search(out) or str(ROOT) in out:
        errs.append("run_all stdout leaks local path")
    if "ERR " in out:
        errs.append("run_all --suite all printed ERR lines")
    lines = out.splitlines()
    got = {}
    for ln in lines:
        m = re.match(r"^SUITE (\S+) ok=(true|false) passed=(\d+) failed=(\d+)$", ln)
        if m:
            got[m.group(1)] = (m.group(2), int(m.group(3)), int(m.group(4)))
    if list(got.keys()) != SUITE_ORDER:
        errs.append("suite lines order/names mismatch: %r" % (list(got.keys()),))
    for name in SUITE_ORDER:
        if name in got:
            ok, p, f = got[name]
            if ok != "true" or f != 0:
                errs.append("suite %s ok=%s failed=%d" % (name, ok, f))
            if p < EXPECT_PASSED[name]:
                errs.append("suite %s passed=%d < %d" % (name, p, EXPECT_PASSED[name]))
    total_passed = sum(v[1] for v in got.values())
    last = lines[-1] if lines else ""
    if last != "EVAL_ALL PASS suites=11 passed=%d failed=0" % total_passed:
        errs.append("EVAL_ALL line mismatch: %r" % last)
    committed = ROOT / "evals/results/v0.1.0.json"
    if not committed.is_file():
        errs.append("missing evals/results/v0.1.0.json")
    out_hostile = os.path.join(TMP, "eval-hostile.json")
    rc2, out2, err2 = sh([sys.executable, eval_py, "--suite", "all", "--out", out_hostile], env=eval_env(corpus="/nonexistent/corpus-placeholder"), timeout=1200)
    if rc2 != 0:
        errs.append("hostile --out rc=%d err=%r" % (rc2, err2[-160:].replace("\n", " ")))
    if committed.is_file():
        if not os.path.exists(out_hostile) or open(out_hostile, "rb").read() != committed.read_bytes():
            errs.append("hostile --out differs from committed evals/results/v0.1.0.json")
    rc3, out3, err3 = sh([sys.executable, eval_py, "--suite", "all", "--check", "evals/results/v0.1.0.json"], env=eval_env(), timeout=1200)
    if rc3 != 0:
        errs.append("--check rc=%d err=%r" % (rc3, err3[-160:].replace("\n", " ")))
    if not out3.splitlines() or out3.splitlines()[-1] != "EVAL_CHECK PASS suites=11 suite=all":
        errs.append("missing EVAL_CHECK PASS line: %r" % (out3.splitlines()[-1] if out3.splitlines() else ""))
    if committed.is_file():
        tampered = os.path.join(TMP, "tampered.json")
        raw = committed.read_text(encoding="utf-8")
        with open(tampered, "w", encoding="utf-8") as fh:
            fh.write(raw.replace('"eval_id": "v0.1.0"', '"eval_id": "v0.1.0-tampered"', 1))
        rc4, out4, err4 = sh([sys.executable, eval_py, "--suite", "all", "--check", tampered], env=eval_env(), timeout=1200)
        if rc4 != 1:
            errs.append("tampered --check rc=%d expected 1" % rc4)
        if "EVAL_CHECK FAIL suites=11 suite=all" not in out4:
            errs.append("tampered --check missing EVAL_CHECK FAIL")
        if "ERR CHECK:" not in out4:
            errs.append("tampered --check missing ERR CHECK line")
        if str(ROOT) in out4 or LOCAL_PATH_RE.search(out4):
            errs.append("tampered --check output leaks local path")
    rc5, out5, err5 = sh([sys.executable, eval_py, "--suite", "schema"], env=eval_env())
    if rc5 != 0 or "schema" not in out5:
        errs.append("--suite schema rc=%d" % rc5)
    rc6, out6, err6 = sh([sys.executable, eval_py, "--suite", "definitely-not-a-suite"], env=eval_env())
    if rc6 != 2 or "error" not in (err6 + out6).lower():
        errs.append("unknown suite rc=%d" % rc6)
    rc7, out7, err7 = sh([sys.executable, eval_py, "--suite", "citations", "--out", os.path.join(TMP, "no.json")], env=eval_env())
    if rc7 != 2 or "--out is only supported with --suite all" not in err7:
        errs.append("--out non-all rc=%d err=%r" % (rc7, err7[-120:]))
    rc8, out8, err8 = sh([sys.executable, eval_py, "--suite", "citations", "--check", os.path.join(TMP, "no.json")], env=eval_env())
    if rc8 != 2 or "--check is only supported with --suite all" not in err8:
        errs.append("--check non-all rc=%d err=%r" % (rc8, err8[-120:]))
    rc9, out9, err9 = sh([sys.executable, eval_py, "--suite", "all", "--out", os.path.join(TMP, "x.json"), "--check", os.path.join(TMP, "x.json")], env=eval_env())
    if rc9 != 2 or "error" not in (err9 + out9).lower():
        errs.append("--out + --check rc=%d" % rc9)
    rc10, out10, err10 = sh([sys.executable, eval_py, "--suite", "citations_corpus"], env=eval_env())
    if rc10 != 0 or "SKIP citations_corpus: corpus_unset" not in out10:
        errs.append("citations_corpus unset rc=%d out=%r" % (rc10, out10[-100:]))
    rc11, out11, err11 = sh([sys.executable, eval_py, "--suite", "citations_corpus"], env=eval_env(corpus="/nonexistent/corpus-placeholder"))
    if rc11 != 0 or "SKIP citations_corpus: corpus_invalid" not in out11:
        errs.append("citations_corpus invalid rc=%d out=%r" % (rc11, out11[-100:]))
    if (ROOT / "data/index.sqlite").is_file() and (ROOT / "data/cleaned").is_dir():
        rc12, out12, err12 = sh([sys.executable, eval_py, "--suite", "retrieval_live"], env=eval_env(), timeout=1200)
        if rc12 != 0 or not re.search(r"^SUITE retrieval_live ok=true", out12, re.M):
            errs.append("retrieval_live local rc=%d out=%r err=%r" % (rc12, out12[-160:], err12[-160:]))
        rl_state = "ran"
    else:
        rc12, out12, err12 = sh([sys.executable, eval_py, "--suite", "retrieval_live"], env=eval_env())
        if rc12 != 0 or "SKIP retrieval_live: index_missing" not in out12:
            errs.append("retrieval_live skip rc=%d out=%r" % (rc12, out12[-100:]))
        rl_state = "skip"
    snap1 = snapshot_tree()
    if snap0 != snap1:
        diff = sorted(set(snap0) ^ set(snap1))[:5] + [k for k in snap0 if k in snap1 and snap0[k] != snap1[k]][:5]
        errs.append("repo changed during eval runs: %r" % (diff,))
    info = "suites=11 passed=%d retrieval_live=%s" % (total_passed, rl_state)
    return errs, info


run_check("AC2", c2)
PY

# ===== C3: 评测结果 JSON 与评测报告契约 =====
python3 - <<'PY' || RC=1
from req9lib import *

REPORT_KEYWORDS = ["v0.1.0", "evals/results/v0.1.0.json", "evals/run_all.py", "--suite all", "--out", "--check",
                   "schema", "citations", "retrieval", "refusal", "tristate", "teaching", "record_review", "entry_review", "demo",
                   "compliance", "determinism", "recall@5", "0.90", "100%", "素材未覆盖", "7373", "12,000", "120", "68",
                   "逐字节一致", "确定性", "不读取原始语料", "XINSHEN_CORPUS_DIR", "CitationValidator", "离线", "合成",
                   "仅供学习研究", "不构成投资建议", "局限"]
REPORT_H2 = ["## 概述", "## 方法", "## 环境", "## 逐套件结果", "## 阈值对照", "## 汇总", "## 局限", "## 复现命令", "## 免责声明"]
REPORT_SECTION_KW = {
    "## 方法": ["citations_corpus", "CitationValidator", "corpus=unset", "corpus=on", "retrieval_live", "not_covered", "15/15", "素材未覆盖", "TQ-02", "TQ-03", "不读原始语料"],
    "## 环境": ["Python", "标准库", "离线", "Linux", "data/", "XINSHEN_CORPUS_DIR", "gitleaks", "make"],
    "## 阈值对照": ["recall@5", "0.90", "7373", "12,000", "68", "120", "15/15", "13/13", "100%"],
    "## 汇总": ["11/11"],
    "## 局限": ["种子", "回放", "LLM", "行情", "不构成投资建议"],
    "## 复现命令": ["python3 evals/run_all.py --suite all --out /tmp/eval-v0.1.0.json",
                   "cmp evals/results/v0.1.0.json /tmp/eval-v0.1.0.json",
                   "python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json",
                   "python3 evals/run_all.py --suite schema",
                   "XINSHEN_CORPUS_DIR=... python3 evals/run_all.py --suite citations_corpus",
                   "python3 evals/run_all.py --suite retrieval_live",
                   "python3 scripts/scan_history.py",
                   "make eval"],
    "## 免责声明": ["仅供学习研究", "不构成投资建议"],
}


def split_sections(text):
    out = {}
    cur = None
    buf = []
    for l in text.splitlines():
        if l.startswith("## "):
            if cur is not None:
                out[cur] = "\n".join(buf)
            cur = l
            buf = []
        elif cur is not None:
            buf.append(l)
    if cur is not None:
        out[cur] = "\n".join(buf)
    return out


def c3():
    errs = []
    res_path = "evals/results/v0.1.0.json"
    rp = ROOT / res_path
    if not rp.is_file():
        return ["missing " + res_path], ""
    raw = rp.read_text(encoding="utf-8")
    try:
        doc = json.loads(raw)
    except Exception as exc:
        return ["invalid results JSON: %s" % exc], ""
    canon = json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if raw != canon:
        errs.append("results JSON not canonical indent=2 sorted")
    if sorted(doc.keys()) != ["eval_id", "gate", "ok", "schema_version", "suite", "suites", "summary", "version"]:
        errs.append("top keys mismatch: %r" % list(doc.keys()))
    if doc.get("eval_id") != "v0.1.0" or doc.get("version") != "0.1.0" or doc.get("schema_version") != "1.0" or doc.get("suite") != "all" or doc.get("ok") is not True:
        errs.append("top-level values mismatch")
    summ = doc.get("summary") or {}
    if sorted(summ.keys()) != ["failed", "passed", "suites_failed", "suites_passed", "suites_total"]:
        errs.append("summary keys mismatch: %r" % sorted(summ.keys()))
    if summ.get("suites_total") != 11 or summ.get("suites_passed") != 11 or summ.get("suites_failed") != 0 or summ.get("failed") != 0:
        errs.append("summary counts mismatch: %r" % summ)
    if doc.get("gate") != GATE:
        errs.append("gate mismatch: %r" % (doc.get("gate"),))
    suites = doc.get("suites")
    if not isinstance(suites, dict) or sorted(suites.keys()) != sorted(SUITE_ORDER):
        errs.append("suites keys mismatch: %r" % (sorted(suites.keys()) if isinstance(suites, dict) else None,))
        suites = suites if isinstance(suites, dict) else {}
    passed_sum = 0
    for name in SUITE_ORDER:
        s = suites.get(name)
        if not isinstance(s, dict):
            errs.append("missing suite " + name)
            continue
        if sorted(s.keys()) != ["failed", "metrics", "ok", "passed", "threshold"]:
            errs.append("suite %s keys mismatch: %r" % (name, sorted(s.keys())))
        if s.get("ok") is not True:
            errs.append("suite %s ok=%r" % (name, s.get("ok")))
        if s.get("failed") != 0:
            errs.append("suite %s failed=%r" % (name, s.get("failed")))
        if s.get("passed") != EXPECT_PASSED[name]:
            errs.append("suite %s passed=%r != %d" % (name, s.get("passed"), EXPECT_PASSED[name]))
        if s.get("threshold") != THRESHOLDS[name]:
            errs.append("suite %s threshold mismatch: %r" % (name, s.get("threshold")))
        met = s.get("metrics")
        if not isinstance(met, dict):
            errs.append("suite %s metrics not object" % name)
            met = {}
        for k, v in EXPECT_METRICS[name].items():
            if k not in met:
                errs.append("suite %s metrics missing %s" % (name, k))
            elif met[k] != v:
                errs.append("suite %s metrics[%s]=%r != %r" % (name, k, met[k], v))
        if name == "compliance":
            fs = met.get("files_scanned")
            if not isinstance(fs, int) or fs < 120:
                errs.append("suite compliance files_scanned=%r < 120" % (fs,))
        if isinstance(s.get("passed"), int):
            passed_sum += s["passed"]
    if summ.get("passed") != passed_sum:
        errs.append("summary.passed=%r != sum %d" % (summ.get("passed"), passed_sum))
    if re.search(r"\d{4}-\d{2}-\d{2}", raw):
        errs.append("results JSON contains date shape")
    if LOCAL_PATH_RE.search(raw):
        errs.append("results JSON contains local path")
    for tok in ["XinShenTrades", "transcripts_fixed", "discord_xinshen"]:
        if tok in raw:
            errs.append("results JSON contains " + tok)
    for m in EMAIL_RE.finditer(raw):
        if not email_ok(m.group(0)):
            errs.append("results JSON non-whitelist email")
            break
    for rx in CRED_RES:
        if rx.search(raw):
            errs.append("results JSON credential shape")
            break
    fp_path = ROOT / "knowledge/corpus_fingerprints.json"
    if fp_path.is_file():
        try:
            fpset = set(json.loads(fp_path.read_text(encoding="utf-8")).get("fingerprints", []))
        except Exception:
            fpset = set()
        norm = re.sub(r"[\s\u200b\u200c\u200d\ufeff]", "", raw)
        hits = 0
        if fpset:
            for i in range(0, max(0, len(norm) - 120 + 1)):
                if hashlib.sha256(norm[i:i + 120].encode("utf-8")).hexdigest()[:24] in fpset:
                    hits += 1
        if hits:
            errs.append("results JSON corpus fingerprint hits=%d" % hits)
    rep_path = "docs/evals/eval-report-v0.1.md"
    if not (ROOT / rep_path).is_file():
        errs.append("missing " + rep_path)
        return errs, ""
    rt = read_text(rep_path)
    rl = rt.splitlines()
    if not (90 <= len(rl) <= 500):
        errs.append("report lines %d not in 90..500" % len(rl))
    h2 = [l for l in rl if l.startswith("## ")]
    if h2 != REPORT_H2:
        errs.append("report H2 mismatch: %r" % h2)
    for k in REPORT_KEYWORDS:
        if k not in rt:
            errs.append("report missing keyword: " + k)
    secs = split_sections(rt)
    for sec, kws in REPORT_SECTION_KW.items():
        body = secs.get(sec, "")
        for k in kws:
            if k not in body:
                errs.append("report section %s missing %r" % (sec, k))
    tstart = None
    for i, l in enumerate(rl):
        if l.strip() == "| 套件 | ok | passed | failed | 关键指标 |":
            tstart = i
            break
    if tstart is None:
        errs.append("report missing suite table header")
    else:
        if tstart + 1 >= len(rl) or "---" not in rl[tstart + 1]:
            errs.append("report table separator missing")
        for idx, name in enumerate(SUITE_ORDER):
            ri = tstart + 2 + idx
            if ri >= len(rl):
                errs.append("report table truncated")
                break
            cells = [c.strip() for c in rl[ri].strip().strip("|").split("|")]
            if len(cells) < 5:
                errs.append("report table row %d malformed: %r" % (idx, rl[ri]))
                continue
            s = suites.get(name, {})
            if cells[0] != name:
                errs.append("report table row %d name %r != %s" % (idx, cells[0], name))
            if cells[1] != ("true" if s.get("ok") else "false"):
                errs.append("report table row %s ok %r != json" % (name, cells[1]))
            if cells[2] != str(s.get("passed")):
                errs.append("report table row %s passed %r != %r" % (name, cells[2], s.get("passed")))
            if cells[3] != str(s.get("failed")):
                errs.append("report table row %s failed %r != %r" % (name, cells[3], s.get("failed")))
            if not cells[4]:
                errs.append("report table row %s empty key metrics" % name)
    if LOCAL_PATH_RE.search(rt):
        errs.append("report contains local path")
    info = "report_lines=%d suites=11 passed_sum=%d" % (len(rl), passed_sum)
    return errs, info


run_check("AC3", c3)
PY

# ===== C4: 指纹文件 / 生成器 / 全历史扫描器 =====
python3 - <<'PY' || RC=1
from req9lib import *

FP_SHA = "d1b4c83725e31b1e3a60a75cf4f6f474a7f97536adc94f377a87a905bd9a01fd"
FP_KEYS = ["algorithm", "fingerprint_count", "fingerprints", "fingerprints_sha256", "hash_prefix_hex", "normalization",
           "normalized_chars", "schema_version", "shingle_chars", "source_count", "stride_chars", "unit_count", "window_count"]
FP_EXPECT = {"algorithm": "sha256", "fingerprint_count": 8494, "fingerprints_sha256": FP_SHA, "hash_prefix_hex": 24,
             "normalization": "remove_whitespace_and_zero_width", "schema_version": "1.0", "shingle_chars": 120,
             "source_count": 109, "stride_chars": 96, "unit_count": 18960, "normalized_chars": 1132971, "window_count": 8624}


def c4():
    errs = []
    fp_rel = "knowledge/corpus_fingerprints.json"
    fp_path = ROOT / fp_rel
    if not fp_path.is_file():
        return ["missing " + fp_rel], ""
    raw_bytes = fp_path.read_bytes()
    raw = raw_bytes.decode("utf-8")
    try:
        doc = json.loads(raw)
    except Exception as exc:
        return ["fingerprints invalid JSON: %s" % exc], ""
    canon = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    if raw != canon:
        errs.append("fingerprints not canonical compact")
    if sorted(doc.keys()) != FP_KEYS:
        errs.append("fingerprints keys mismatch: %r" % sorted(doc.keys()))
    for k, v in FP_EXPECT.items():
        if doc.get(k) != v:
            errs.append("fingerprints[%s]=%r != %r" % (k, doc.get(k), v))
    fps = doc.get("fingerprints")
    if not isinstance(fps, list) or len(fps) != 8494:
        errs.append("fingerprints len %r" % (len(fps) if isinstance(fps, list) else None,))
    else:
        if any(not re.fullmatch(r"[0-9a-f]{24}", x) for x in fps):
            errs.append("fingerprints contains bad hex token")
        if any(fps[i] >= fps[i + 1] for i in range(len(fps) - 1)):
            errs.append("fingerprints not strictly ascending")
        if len(set(fps)) != len(fps):
            errs.append("fingerprints contains duplicates")
        if hashlib.sha256("\n".join(fps).encode("ascii")).hexdigest() != FP_SHA:
            errs.append("fingerprints_sha256 recompute mismatch")
    if not (150000 <= len(raw_bytes) <= 300000):
        errs.append("fingerprints bytes %d not in 150000..300000" % len(raw_bytes))
    if re.search(r"[\u4e00-\u9fff]", raw):
        errs.append("fingerprints contains CJK")
    for tok in ["XinShenTrades", "transcripts_fixed", "discord_xinshen"]:
        if tok in raw:
            errs.append("fingerprints contains " + tok)
    if LOCAL_PATH_RE.search(raw):
        errs.append("fingerprints contains local path")
    for m in EMAIL_RE.finditer(raw):
        if not email_ok(m.group(0)):
            errs.append("fingerprints non-whitelist email")
            break
    for rx in CRED_RES:
        if rx.search(raw):
            errs.append("fingerprints credential shape")
            break

    gen = "scripts/build_leakage_fingerprints.py"
    note = "corpus_off"
    if not (ROOT / gen).is_file():
        errs.append("missing " + gen)
    else:
        rc, out, err = sh([sys.executable, gen, "--help"], env=eval_env())
        for flag in ["--corpus-root", "--manifest", "--out", "--check", "--summary"]:
            if flag not in (out + err):
                errs.append("gen --help missing " + flag)
        if rc != 0:
            errs.append("gen --help rc=%d" % rc)
        rc, out, err = sh([sys.executable, gen, "--check", fp_rel], env=eval_env())
        if rc != 2 or "ERROR: corpus_root_missing" not in err:
            errs.append("gen corpus-unset --check rc=%d err=%r" % (rc, err[-120:]))
        rc, out, err = sh([sys.executable, gen], env=eval_env())
        if rc != 2 or "ERROR: bad_argument" not in err:
            errs.append("gen neither --out/--check rc=%d err=%r" % (rc, err[-120:]))
        rc, out, err = sh([sys.executable, gen, "--out", os.path.join(TMP, "fp-both.json"), "--check", fp_rel], env=eval_env())
        if rc != 2 or not ("bad_argument" in err or "error" in err.lower()):
            errs.append("gen both --out/--check rc=%d err=%r" % (rc, err[-120:]))
        corpus = os.environ.get("XINSHEN_CORPUS_DIR", "")
        if corpus and os.path.isdir(corpus):
            rc, out, err = sh([sys.executable, gen, "--check", fp_rel], env=eval_env(corpus=corpus), timeout=1200)
            if rc != 0 or ("FINGERPRINTS_CHECK PASS fingerprints=8494 sha256=" + FP_SHA) not in out:
                errs.append("gen corpus-on --check rc=%d out=%r err=%r" % (rc, out[-160:], err[-120:]))
            outp = os.path.join(TMP, "fp-gen.json")
            rc, out, err = sh([sys.executable, gen, "--out", outp, "--summary"], env=eval_env(corpus=corpus), timeout=1200)
            if rc != 0:
                errs.append("gen corpus-on --out --summary rc=%d err=%r" % (rc, err[-120:]))
            elif not os.path.exists(outp) or open(outp, "rb").read() != raw_bytes:
                errs.append("gen corpus-on --out differs from committed fingerprints")
            if not re.search(r"FINGERPRINTS OK sources=109 units=18960 chars=1132971 windows=8624 fingerprints=8494 sha256=" + FP_SHA, out):
                errs.append("gen --summary line mismatch: %r" % out[-200:])
            note = "corpus_on_checked"
        else:
            print("NOTE AC4: XINSHEN_CORPUS_DIR unset/invalid; skip build_leakage_fingerprints corpus-on --check")

    sc = "scripts/scan_history.py"
    commits = 0
    if not (ROOT / sc).is_file():
        errs.append("missing " + sc)
    else:
        rc, out, err = sh([sys.executable, sc, "--help"], env=eval_env())
        for flag in ["--repo", "--fingerprints", "--json", "--max-list"]:
            if flag not in (out + err):
                errs.append("scan_history --help missing " + flag)
        if rc != 0:
            errs.append("scan_history --help rc=%d" % rc)
        before = git(["status", "--porcelain"])[1]
        rc, out, err = sh([sys.executable, sc], env=eval_env(), timeout=1200)
        after = git(["status", "--porcelain"])[1]
        if before != after:
            errs.append("scan_history changed git status")
        if rc != 0:
            errs.append("scan_history rc=%d err=%r" % (rc, err[-160:]))
        lines = out.splitlines()
        if not lines or lines[-1] != "HISTORY_SCAN PASS":
            errs.append("scan_history missing HISTORY_SCAN PASS last line: %r" % (lines[-1] if lines else ""))
        summary = ""
        for l in lines:
            if l.startswith("HISTORY_SCAN commits="):
                summary = l
        pat = (r"^HISTORY_SCAN commits=\d+ blobs=\d+ blobs_skipped=\d+ paths=\d+ current_files=\d+ fingerprints=\d+ "
               r"fingerprint_hits=\d+ path_violations=\d+ email_violations=\d+ credential_violations=\d+ commit_message_violations=\d+$")
        if not re.match(pat, summary):
            errs.append("scan_history summary line format mismatch: %r" % summary[:160])
        toks = dict(re.findall(r"(\w+)=(\d+)", summary))
        for k, mn in [("commits", 30), ("blobs", 250), ("paths", 250), ("current_files", 250)]:
            if k not in toks or int(toks[k]) < mn:
                errs.append("scan_history %s=%s < %d" % (k, toks.get(k), mn))
        for k in ["fingerprint_hits", "path_violations", "email_violations", "credential_violations", "commit_message_violations"]:
            if toks.get(k) != "0":
                errs.append("scan_history %s=%s != 0" % (k, toks.get(k)))
        if toks.get("fingerprints") != "8494":
            errs.append("scan_history fingerprints=%s != 8494" % toks.get("fingerprints"))
        commits = int(toks.get("commits", "0") or 0)
        rc, outj, errj = sh([sys.executable, sc, "--json"], env=eval_env(), timeout=1200)
        if rc != 0:
            errs.append("scan_history --json rc=%d err=%r" % (rc, errj[-160:]))
        if "HISTORY_SCAN" in outj:
            errs.append("scan_history --json prints HISTORY_SCAN text")
        jd = None
        try:
            jd = json.loads(outj)
        except Exception as exc:
            errs.append("scan_history --json invalid: %s" % exc)
        if isinstance(jd, dict):
            jkeys = sorted(["schema_version", "ok", "commits", "blobs_total", "blobs_scanned", "blobs_skipped_binary",
                            "paths_scanned", "current_files_scanned", "fingerprints_loaded", "fingerprint_hits",
                            "path_violations", "email_violations", "credential_violations", "commit_message_violations", "violations"])
            if sorted(jd.keys()) != jkeys:
                errs.append("scan_history json keys mismatch: %r" % sorted(jd.keys()))
            if jd.get("ok") is not True or jd.get("schema_version") != "1.0":
                errs.append("scan_history json ok/schema_version mismatch")
            for k in ["fingerprint_hits", "path_violations", "email_violations", "credential_violations", "commit_message_violations"]:
                if jd.get(k) != 0:
                    errs.append("scan_history json %s=%r != 0" % (k, jd.get(k)))
            if jd.get("violations") != []:
                errs.append("scan_history json violations non-empty")
            if jd.get("fingerprints_loaded") != 8494:
                errs.append("scan_history json fingerprints_loaded=%r" % jd.get("fingerprints_loaded"))
            if not isinstance(jd.get("commits"), int) or jd["commits"] < 30:
                errs.append("scan_history json commits=%r < 30" % jd.get("commits"))
            if outj != json.dumps(jd, ensure_ascii=False, sort_keys=True, indent=2) + "\n":
                errs.append("scan_history --json not canonical indent=2 sorted")
        rc, outj2, _ = sh([sys.executable, sc, "--json"], env=eval_env(), timeout=1200)
        if outj2 != outj:
            errs.append("scan_history --json not deterministic across runs")
        rc, _, err = sh([sys.executable, sc, "--repo", os.path.join(TMP, "no-such-repo")], env=eval_env())
        if rc != 2 or "ERROR: git_repo_not_found" not in err:
            errs.append("scan_history --repo missing rc=%d err=%r" % (rc, err[-100:]))
        rc, _, err = sh([sys.executable, sc, "--fingerprints", os.path.join(TMP, "no-fp.json")], env=eval_env())
        if rc != 2 or "ERROR: fingerprints_missing" not in err:
            errs.append("scan_history --fingerprints missing rc=%d err=%r" % (rc, err[-100:]))
        badfp = os.path.join(TMP, "bad-fp.json")
        with open(badfp, "w", encoding="utf-8") as fh:
            fh.write("{}\n")
        rc, _, err = sh([sys.executable, sc, "--fingerprints", badfp], env=eval_env())
        if rc != 2 or "ERROR: fingerprints_invalid" not in err:
            errs.append("scan_history bad --fingerprints rc=%d err=%r" % (rc, err[-100:]))
    info = "fingerprints=8494 bytes=%d commits=%d %s" % (len(raw_bytes), commits, note)
    return errs, info


run_check("AC4", c4)
PY

# ===== C5: CI 完整门禁 / .gitleaks.toml / Makefile / 干净副本 / gitleaks =====
python3 - <<'PY' || RC=1
from req9lib import *

STEP_NAMES = ["Checkout", "Set up Python", "Install dependencies", "Run pytest", "Run schema evals",
              "Run full eval gate", "Clean clone demo and tests",
              "Repository hygiene and privacy scan (git ls-files)",
              "History scan (full history + n-gram fingerprints)", "Install gitleaks", "Run gitleaks"]
MAKE_RECIPES = {
    "demo": ['PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir "$(DEMO_OUT)"'],
    "demo-check": ['PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --check'],
    "skill-check": ['PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_skill.py'],
    "test": ['env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider'],
    "eval": ['env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all'],
    "eval-check": ['env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json'],
    "scan-history": ['PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_history.py'],
}


def parse_recipes(text):
    lines = text.splitlines()
    out = {}
    for i, l in enumerate(lines):
        if l.endswith(":") and not l.startswith("\t") and not l.startswith("#") and " " not in l[:-1]:
            tgt = l[:-1]
            rec = []
            j = i + 1
            while j < len(lines) and lines[j].startswith("\t"):
                rec.append(lines[j][1:])
                j += 1
            out[tgt] = rec
    return out


def c5():
    errs = []
    try:
        import yaml
    except Exception as exc:
        return ["PyYAML unavailable: %s" % exc], ""
    ci_rel = ".github/workflows/ci.yml"
    ci_txt = read_text(ci_rel)
    try:
        ci = yaml.safe_load(ci_txt)
    except Exception as exc:
        return ["ci.yml YAML parse error: %s" % exc], ""
    if not isinstance(ci, dict):
        return ["ci.yml is not a mapping"], ""
    if ci.get("name") != "CI":
        errs.append("ci name=%r" % ci.get("name"))
    on = ci.get("on")
    if on is None:
        on = ci.get(True)
    if not isinstance(on, dict):
        errs.append("ci on is not mapping")
    else:
        push = on.get("push")
        br = push.get("branches") if isinstance(push, dict) else None
        if br != ["main"]:
            errs.append("ci on.push.branches=%r" % (br,))
        if "pull_request" not in on:
            errs.append("ci on.pull_request missing")
        if "workflow_dispatch" not in on:
            errs.append("ci on.workflow_dispatch missing")
    if ci.get("permissions") != {"contents": "read"}:
        errs.append("ci permissions=%r" % (ci.get("permissions"),))
    jobs = ci.get("jobs") or {}
    if sorted(jobs.keys()) != ["test-and-hygiene"]:
        errs.append("ci jobs=%r" % list(jobs.keys()))
    job = jobs.get("test-and-hygiene") or {}
    if job.get("runs-on") != "ubuntu-latest":
        errs.append("ci runs-on=%r" % job.get("runs-on"))
    steps = job.get("steps") or []
    names = [s.get("name") if isinstance(s, dict) else None for s in steps]
    if names != STEP_NAMES:
        errs.append("ci steps mismatch: %r" % names)
    st = {s.get("name"): s for s in steps if isinstance(s, dict)}

    def step_text(s):
        parts = [str(s.get("name", "")), str(s.get("uses", "")), str(s.get("run", ""))]
        w = s.get("with") or {}
        for k, v in w.items():
            parts.append("%s=%s" % (k, v))
        return "\n".join(parts)

    def need(step, subs):
        s = st.get(step)
        if not s:
            errs.append("missing CI step " + step)
            return
        t = step_text(s)
        for sub in subs:
            if sub not in t:
                errs.append("step %r missing substring %r" % (step, sub))

    s = st.get("Checkout") or {}
    if s.get("uses") != "actions/checkout@v4":
        errs.append("Checkout uses=%r" % s.get("uses"))
    if str((s.get("with") or {}).get("fetch-depth")) != "0":
        errs.append("Checkout fetch-depth=%r" % (s.get("with") or {}).get("fetch-depth"))
    s = st.get("Set up Python") or {}
    if s.get("uses") != "actions/setup-python@v5":
        errs.append("Set up Python uses=%r" % s.get("uses"))
    if str((s.get("with") or {}).get("python-version")) != "3.12":
        errs.append("python-version=%r" % (s.get("with") or {}).get("python-version"))
    need("Install dependencies", ["python -m pip install --upgrade pip", "python -m pip install pytest PyYAML"])
    ins_run = str((st.get("Install dependencies") or {}).get("run", ""))
    if ins_run.count("pip install") != 2:
        errs.append("Install dependencies pip install count=%d" % ins_run.count("pip install"))
    need("Run pytest", ["python -m pytest -q"])
    need("Run schema evals", ["python evals/run_all.py --suite schema"])
    need("Run full eval gate", ["python evals/run_all.py --suite all --out \"$RUNNER_TEMP/eval-v0.1.0.json\"",
                                "cmp -s evals/results/v0.1.0.json \"$RUNNER_TEMP/eval-v0.1.0.json\"",
                                "ERROR: eval results differ from committed evals/results/v0.1.0.json", "exit 1"])
    need("Clean clone demo and tests", ["set -euo pipefail", "git clone --no-hardlinks . \"$RUNNER_TEMP/clean-clone\"",
                                        "test ! -e data", "env -u XINSHEN_CORPUS_DIR make demo DEMO_OUT=\"$RUNNER_TEMP/demo-out\"",
                                        "examples/demo/$f", "DEMO_CHECK PASS files=5",
                                        "env -u XINSHEN_CORPUS_DIR make demo-check", "env -u XINSHEN_CORPUS_DIR make test",
                                        "env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --out \"$RUNNER_TEMP/clean-eval.json\"",
                                        "cmp -s evals/results/v0.1.0.json \"$RUNNER_TEMP/clean-eval.json\"",
                                        "find \"$RUNNER_TEMP/demo-out\" -maxdepth 1 -type f", "wc -l", "-eq 5"])
    clone_run = str((st.get("Clean clone demo and tests") or {}).get("run", ""))
    for f in DEMO_FILES:
        if f not in clone_run:
            errs.append("clean clone step missing demo artifact " + f)
    need("Repository hygiene and privacy scan (git ls-files)", ["git ls-files", "bad_name", "email_re", "allowed_email", "users.noreply.github.com", "cred_re", "possible credential", "SCANNED_FILES", "PROBLEMS"])
    need("History scan (full history + n-gram fingerprints)", ["python3 scripts/scan_history.py"])
    gl_step = st.get("Install gitleaks") or {}
    gl_txt = step_text(gl_step)
    for sub in ["set -euo pipefail", "8.18.4", "https://github.com/gitleaks/gitleaks/releases/download/v", "sha256sum -c", "tar -xzf"]:
        if sub not in gl_txt:
            errs.append("Install gitleaks missing %r" % sub)
    if not ("gitleaks_8.18.4_linux_x64.tar.gz" in gl_txt or "gitleaks_${VER}_linux_x64.tar.gz" in gl_txt):
        errs.append("Install gitleaks missing tarball name")
    if not ("gitleaks_8.18.4_checksums.txt" in gl_txt or "gitleaks_${VER}_checksums.txt" in gl_txt):
        errs.append("Install gitleaks missing checksums name")
    need("Run gitleaks", ['detect --source . --config .gitleaks.toml --log-opts="--all" --no-banner --redact --exit-code 1'])
    if "secrets." in ci_txt:
        errs.append("ci.yml contains secrets. reference")
    if ci_txt.count("XINSHEN_CORPUS_DIR") != ci_txt.count("env -u XINSHEN_CORPUS_DIR"):
        errs.append("XINSHEN_CORPUS_DIR used outside env -u")
    if "data/index.sqlite" in ci_txt:
        errs.append("ci.yml references data/index.sqlite")
    other_steps = "\n".join(step_text(s) for s in steps if isinstance(s, dict) and s.get("name") != "Install gitleaks")
    if "curl " in other_steps or "wget " in other_steps:
        errs.append("network download outside Install gitleaks")
    non_ins = "\n".join(step_text(s) for s in steps if isinstance(s, dict) and s.get("name") != "Install dependencies")
    if "pip install" in non_ins:
        errs.append("pip install outside Install dependencies")
    if not re.search(r'log-opts="--all"', str(st.get("Run gitleaks", {}).get("run", ""))):
        errs.append("Run gitleaks log-opts")

    gl_rel = ".gitleaks.toml"
    if not (ROOT / gl_rel).is_file():
        errs.append("missing " + gl_rel)
    else:
        gl_src = read_text(gl_rel)
        try:
            import tomllib
            gl = tomllib.loads(gl_src)
        except Exception as exc:
            errs.append("gitleaks.toml parse error: %s" % exc)
            gl = None
        if isinstance(gl, dict):
            if sorted(gl.keys()) != ["allowlist", "extend"]:
                errs.append("gitleaks top keys=%r" % sorted(gl.keys()))
            if gl.get("extend") != {"useDefault": True}:
                errs.append("gitleaks extend=%r" % (gl.get("extend"),))
            al = gl.get("allowlist") or {}
            if sorted(al.keys()) != ["description", "paths", "regexes"]:
                errs.append("gitleaks allowlist keys=%r" % sorted(al.keys()))
            if not isinstance(al.get("description"), str) or not al.get("description", "").strip():
                errs.append("gitleaks description missing")
            paths = al.get("paths") or []
            regexes = al.get("regexes") or []
            PATH_RX = r"docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-(first|final)\.log$"
            if not (isinstance(paths, list) and len(paths) == 1):
                errs.append("gitleaks paths len=%r" % (paths,))
            elif paths[0] != PATH_RX:
                errs.append("gitleaks paths[0] != frozen regex")
            else:
                try:
                    prx = re.compile(paths[0])
                    for should in ["docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-first.log",
                                   "docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-final.log"]:
                        if not prx.search(should):
                            errs.append("gitleaks path regex misses " + should)
                    for shouldnot in ["docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-other.log", "README.md",
                                      "src/premise_distill/tutor/tutor.py", ".gitleaks.toml",
                                      "docs/testing/ITER-20261229-07-tutor-v0-raw/",
                                      "docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-first.log.bak"]:
                        if prx.search(shouldnot):
                            errs.append("gitleaks path regex over-matches " + shouldnot)
                except re.error as exc:
                    errs.append("gitleaks path regex invalid: %s" % exc)
            if not (isinstance(regexes, list) and len(regexes) == 1):
                errs.append("gitleaks regexes len=%r" % (regexes,))
            TOK_RE = re.compile(re.escape("api" + "_" + "sha" + "=") + r"([0-9a-f]{64})")
            toks = []
            for logn in ["EXTRA-first.log", "EXTRA-final.log"]:
                lt = read_text("docs/testing/ITER-20261229-07-tutor-v0-raw/" + logn)
                ms = TOK_RE.findall(lt)
                if len(ms) != 1:
                    errs.append("expected 1 api_sha token in " + logn + ", got %d" % len(ms))
                else:
                    toks.append(ms[0])
            if len(toks) == 2 and toks[0] != toks[1]:
                errs.append("api_sha tokens differ between the two raw logs")
            if toks and isinstance(regexes, list) and len(regexes) == 1:
                want = "^" + toks[0] + "$"
                if regexes[0] != want:
                    errs.append("gitleaks regexes[0] != anchored api_sha token")
                else:
                    try:
                        rrx = re.compile(regexes[0])
                        if not rrx.search(toks[0]):
                            errs.append("gitleaks secret regex does not match token")
                        if rrx.search("0" * 64) or rrx.search("x" + toks[0]) or rrx.search(toks[0] + "0"):
                            errs.append("gitleaks secret regex not strictly anchored")
                    except re.error as exc:
                        errs.append("gitleaks secret regex invalid: %s" % exc)

    mk_txt = read_text("Makefile")
    rec = parse_recipes(mk_txt)
    for tgt, want in MAKE_RECIPES.items():
        if rec.get(tgt) != want:
            errs.append("Makefile recipe %s=%r" % (tgt, rec.get(tgt)))
    phony = [l for l in mk_txt.splitlines() if l.startswith(".PHONY:")]
    if phony != [".PHONY: demo demo-check skill-check test eval eval-check scan-history"]:
        errs.append("Makefile .PHONY=%r" % phony)
    if "DEMO_OUT ?= examples/demo" not in mk_txt.splitlines():
        errs.append("Makefile DEMO_OUT default missing")
    rc, old_mk, _ = git(["show", "d0cc94d:Makefile"])
    if rc == 0:
        old_rec = parse_recipes(old_mk)
        for tgt in ["demo", "demo-check", "skill-check", "test"]:
            if old_rec.get(tgt) != MAKE_RECIPES[tgt]:
                errs.append("Makefile baseline recipe %s differs from d0cc94d" % tgt)
    else:
        errs.append("git show d0cc94d:Makefile failed")

    clean_note = ""
    clean = tempfile.mkdtemp(prefix="clean-", dir=TMP)
    rc, out, err = git(["clone", "--no-hardlinks", str(ROOT), clean])
    if rc != 0:
        errs.append("git clone clean failed: %s" % err[-160:])
    else:
        pending = pending_set()
        for rel in pending:
            src = ROOT / rel
            if not src.is_file():
                continue
            dst = pathlib.Path(clean) / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        if (pathlib.Path(clean) / "data").exists():
            errs.append("clean copy has data/")
        make_bin = shutil.which("make")
        clean_env = dict(os.environ)
        clean_env.pop("XINSHEN_CORPUS_DIR", None)
        clean_env["PYTHONDONTWRITEBYTECODE"] = "1"
        demo_out = os.path.join(TMP, "clean-demo-out")

        def run_target(target, demo=False, timeout=1500):
            env = dict(clean_env)
            if make_bin:
                cmd = [make_bin, "-C", clean, target]
                if demo:
                    cmd.append("DEMO_OUT=" + demo_out)
                return sh(cmd, env=env, timeout=timeout)
            recipe = MAKE_RECIPES[target][0]
            if demo:
                recipe = recipe.replace("$(DEMO_OUT)", demo_out)
            return sh(["sh", "-c", recipe], cwd=clean, env=env, timeout=timeout)

        rc, out, err = run_target("demo", demo=True)
        if rc != 0 or "DEMO_OK" not in out:
            errs.append("clean demo rc=%d out=%r err=%r" % (rc, out[-120:], err[-200:]))
        for f in DEMO_FILES:
            a = ROOT / "examples/demo" / f
            b = pathlib.Path(demo_out) / f
            if not b.is_file() or not a.is_file() or a.read_bytes() != b.read_bytes():
                errs.append("clean demo artifact differs: " + f)
        if os.path.isdir(demo_out):
            cnt = len([x for x in os.listdir(demo_out) if os.path.isfile(os.path.join(demo_out, x))])
            if cnt != 5:
                errs.append("clean demo output files=%d != 5" % cnt)
        rc, out, err = run_target("demo-check")
        if rc != 0 or "DEMO_CHECK PASS files=5" not in out:
            errs.append("clean demo-check rc=%d err=%r" % (rc, err[-160:]))
        rc, out, err = run_target("eval-check")
        if rc != 0 or "EVAL_CHECK PASS suites=11 suite=all" not in out:
            errs.append("clean eval-check rc=%d err=%r" % (rc, err[-200:]))
        rc, out, err = run_target("scan-history")
        if rc != 0 or "HISTORY_SCAN PASS" not in out:
            errs.append("clean scan-history rc=%d err=%r" % (rc, err[-160:]))
        rc, out, err = run_target("test")
        if rc != 0:
            errs.append("clean make test rc=%d out=%r" % (rc, out[-200:].replace("\n", " ")))
        clean_note = "make=%s" % ("yes" if make_bin else "no")

    gbin = os.environ.get("GITLEAKS_BIN", "")
    gl_note = "fallback"
    if gbin:
        if not (os.path.isfile(gbin) and os.access(gbin, os.X_OK)):
            errs.append("GITLEAKS_BIN not executable")
        else:
            rc, out, err = sh([gbin, "detect", "--source", ".", "--config", ".gitleaks.toml", "--log-opts=--all", "--no-banner", "--redact", "--exit-code", "1"], timeout=600)
            if rc != 0:
                errs.append("gitleaks detect rc=%d out=%r err=%r" % (rc, out[-200:], err[-300:]))
            else:
                print("NOTE AC5: gitleaks real run PASS (GITLEAKS_BIN)")
                gl_note = "real"
    else:
        print("NOTE AC5: gitleaks not installed locally; fallback stdlib credential scan over pending files")
        hits = []
        for rel in pending_set():
            p = ROOT / rel
            if not p.is_file():
                continue
            try:
                data = p.read_bytes()
            except OSError:
                continue
            if b"\x00" in data[:8192]:
                continue
            t = data.decode("utf-8", errors="replace")
            for rx in CRED_RES:
                if rx.search(t):
                    hits.append(rel)
                    break
        if hits:
            errs.append("stdlib credential scan hits: %r" % hits[:5])
    info = "ci_steps=11 gitleaks=%s clean=%s" % (gl_note, clean_note)
    return errs, info


run_check("AC5", c5)
PY

# ===== C6: 开源文档 / LICENSE / CHANGELOG / pyproject =====
python3 - <<'PY' || RC=1
from req9lib import *

DOC_SPECS = [
    ("README.md", 120, 400,
     ["## 项目简介", "## 三个能力", "## 当前状态", "## 快速开始", "## 安装 Skill", "## 可选：接入真实语料",
      "## 目录结构", "## 评测与门禁", "## 边界、隐私与语料不入库", "## 许可证", "## 贡献与安全", "## 免责声明"],
     ["premise-trading-distill", "v0.1.0", "MIT", "CC BY 4.0", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md",
      "SECURITY.md", "THIRD_PARTY_NOTICES.md", "docs/evals/eval-report-v0.1.md", "evals/results/v0.1.0.json",
      "python3 -m pip install pytest PyYAML", "pytest", "python3 evals/run_all.py --suite all", "make demo",
      "python3 scripts/install_skill.py --target ~/.claude/skills", "skills/premise-trading/SKILL.md",
      "XINSHEN_CORPUS_DIR", "scripts/clean_corpus.py", "scripts/build_index.py", "data/cleaned/", "data/index.sqlite",
      "scripts/scan_history.py", "knowledge/corpus_fingerprints.json", "gitleaks", "历史进场/离场记录分析", "历史复盘",
      "ICT 教学", "素材未覆盖", "不构成投资建议", "仅供学习研究", "不读行情", "不联网", "不下单", "不预测方向",
      "不承诺收益", "不混体系", "禁用词", "recall@5", "1.00", "100%", "15/15", "7,373", "12,000", "120", "68",
      "CitationValidator", "原始语料", "不入库", "合成"]),
    ("CONTRIBUTING.md", 50, 250,
     ["## 开发流程", "## 提交规范", "## 需求、测试与审校", "## 分支与合并", "## 合规红线", "## 本地检查"],
     ["Conventional Commits", "[ITER-", "REQ-", "docs/requirements/", "docs/testing/", "docs/reviews/", "docs/iterations/",
      "QA", "领域审校", "合规审校", "独立测试", "CHANGELOG.md", "pytest", "evals/run_all.py --suite all",
      "scripts/scan_history.py", "gitleaks", "make demo", "不构成投资建议", "原始语料", "个人数据", "凭据", "禁止",
      "不混体系", "noreply", "待提交"]),
    ("SECURITY.md", 40, 150,
     ["## 支持的版本", "## 报告漏洞", "## 处理流程", "## 范围与边界", "## 安全实践"],
     ["v0.1.0", "0.1.x", "GitHub Security Advisories", "漏洞", "私密报告", "不要在公开", "凭据", "原始语料", "个人数据",
      "XINSHEN_CORPUS_DIR", "gitleaks", "scripts/scan_history.py", "不构成投资建议", "安全"]),
    ("THIRD_PARTY_NOTICES.md", 40, 150,
     ["## 第三方内容与权利", "## 引文与引用预算", "## 第三方软件依赖", "## 外部参考链接", "## 不包含的内容"],
     ["短引", "原作者", "CC BY 4.0", "MIT", "引文预算", "7,373", "12,000", "120", "68", "原视频", "文字稿", "Discord",
      "Notion", "课本", "完整", "原始语料", "个人交割单", "dependencies = []", "第三方代码依赖", "标准库", "pytest",
      "PyYAML", "gitleaks", "不构成投资建议", "仅供学习研究"]),
    ("docs/releases/v0.1.0.md", 40, 150,
     ["## 版本概述", "## 主要交付", "## 评测与门禁摘要", "## 安装与试用", "## 验证命令", "## 已知限制", "## 免责声明"],
     ["v0.1.0", "2026-12-29", "历史进场", "历史复盘", "ICT 教学", "evals/results/v0.1.0.json",
      "docs/evals/eval-report-v0.1.md", "python3 evals/run_all.py --suite all", "make demo", "pytest",
      "python3 scripts/install_skill.py --target ~/.claude/skills", "recall@5", "1.00", "100%", "15/15", "禁用词",
      "7,373", "原始语料", "不混体系", "不构成投资建议", "仅供学习研究", "git ls-remote --tags origin v0.1.0",
      "gh release view v0.1.0", "CI", "gitleaks", "指纹", "合成"]),
]
LICENSE_SUBS = ['MIT License', 'Copyright (c) 2026 premise-trading-distill contributors', 'Permission is hereby granted',
                'THE SOFTWARE IS PROVIDED "AS IS"', 'Creative Commons Attribution 4.0',
                'https://creativecommons.org/licenses/by/4.0/',
                'Short quotations from third-party source material remain the property of their']
ITER_TOKENS = ["ITER-20261228-00-iteration0", "ITER-20261229-01-sources-audit", "ITER-20261229-02-cleaning-v0",
               "ITER-20261229-03-rules-v0", "ITER-20261229-04-retrieval-citations", "ITER-20261229-05-ledger-entry-review",
               "ITER-20261229-06-history-review", "ITER-20261229-07-tutor-v0", "ITER-20261229-08-skill-demo",
               "ITER-20261229-09-eval-release"]
CH_KW = ["evals/run_all.py", "evals/results/v0.1.0.json", "docs/evals/eval-report-v0.1.md", "scripts/scan_history.py",
         "knowledge/corpus_fingerprints.json", "gitleaks", "README.md", "CONTRIBUTING.md", "SECURITY.md",
         "THIRD_PARTY_NOTICES.md", "v0.1.0", "指纹", "CI"]


def c6():
    errs = []
    for rel, lo, hi, h2s, kws in DOC_SPECS:
        p = ROOT / rel
        if not p.is_file():
            errs.append("missing " + rel)
            continue
        t = p.read_text(encoding="utf-8")
        lines = t.splitlines()
        if not (lo <= len(lines) <= hi):
            errs.append("%s lines=%d not in %d..%d" % (rel, len(lines), lo, hi))
        got_h2 = [l for l in lines if l.startswith("## ")]
        if got_h2 != h2s:
            errs.append("%s H2 mismatch: %r" % (rel, got_h2))
        for k in kws:
            if k not in t:
                errs.append("%s missing keyword %r" % (rel, k))
        if "不构成投资建议" not in t:
            errs.append("%s missing 不构成投资建议" % rel)
    lic = ROOT / "LICENSE"
    if not lic.is_file():
        errs.append("missing LICENSE")
    else:
        lt = lic.read_text(encoding="utf-8")
        for sub in LICENSE_SUBS:
            if sub not in lt:
                errs.append("LICENSE missing substring %r" % sub)
        rc, diff, _ = git(["diff", "d0cc94d", "--", "LICENSE"])
        if diff.strip():
            errs.append("LICENSE differs from d0cc94d")
        if sha256_file("LICENSE") != "fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498":
            errs.append("LICENSE sha256 changed")
    chp = ROOT / "CHANGELOG.md"
    if not chp.is_file():
        errs.append("missing CHANGELOG.md")
    else:
        ch = chp.read_text(encoding="utf-8")
        if len(ch.splitlines()) < 100:
            errs.append("CHANGELOG lines=%d < 100" % len(ch.splitlines()))
        for hdr in ["# Changelog", "Keep a Changelog", "语义化版本"]:
            if hdr not in ch:
                errs.append("CHANGELOG missing %r" % hdr)
        unrel = "## [Unreleased]"
        v010 = "## [0.1.0] - 2026-12-29"
        iu = ch.find(unrel)
        iv = ch.find(v010)
        if iu < 0:
            errs.append("CHANGELOG missing ## [Unreleased]")
        if iv < 0:
            errs.append("CHANGELOG missing ## [0.1.0] - 2026-12-29")
        if 0 <= iu < iv:
            usec = ch[iu:iv]
            if "### Added" not in usec:
                errs.append("Unreleased missing ### Added")
            if "（暂无）" not in usec:
                errs.append("Unreleased missing （暂无）")
            if "ITER-" in usec:
                errs.append("Unreleased section contains ITER- token")
        elif iu >= 0 and iv >= 0:
            errs.append("CHANGELOG order: [Unreleased] must precede [0.1.0]")
        if iv >= 0:
            vsec = ch[iv:]
            if "### Added" not in vsec or "### Security" not in vsec:
                errs.append("0.1.0 section missing ### Added or ### Security")
            for tok in ITER_TOKENS:
                if ("- **" + tok) not in vsec:
                    errs.append("0.1.0 section missing bullet - **%s" % tok)
            for kw in CH_KW:
                if kw not in vsec:
                    errs.append("0.1.0 section missing keyword %r" % kw)
            for w in PROMISE_WORDS + DIRECTION_WORDS:
                if w in vsec:
                    errs.append("0.1.0 section contains banned literal %r" % w)
    try:
        import tomllib
        pj = tomllib.loads(read_text("pyproject.toml"))
        proj = pj.get("project", {})
        if proj.get("version") != "0.1.0":
            errs.append("pyproject version=%r" % proj.get("version"))
        if proj.get("dependencies") != []:
            errs.append("pyproject dependencies=%r" % proj.get("dependencies"))
        if proj.get("name") != "premise-trading-distill":
            errs.append("pyproject name=%r" % proj.get("name"))
        if proj.get("requires-python") != ">=3.10":
            errs.append("pyproject requires-python=%r" % proj.get("requires-python"))
        opt = (pj.get("project", {}).get("optional-dependencies") or {}).get("dev")
        if opt != ["pytest>=8", "PyYAML>=6.0"]:
            errs.append("pyproject dev deps=%r" % (opt,))
    except Exception as exc:
        errs.append("pyproject parse: %s" % exc)
    rc, diff, _ = git(["diff", "d0cc94d", "--", "pyproject.toml"])
    plus = [l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    minus = [l for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")]
    if plus != ['+version = "0.1.0"'] or minus != ['-version = "0.0.0"']:
        errs.append("pyproject diff plus=%r minus=%r" % (plus, minus))
    info = "docs=5 license_sha_ok changelog_tokens=10 pyproject=0.1.0"
    return errs, info


run_check("AC6", c6)
PY

# ===== C7: 测试与回归 =====
python3 - <<'PY' || RC=1
from req9lib import *

NEW_TESTS = ["tests/test_eval_full.py", "tests/test_history_scan.py", "tests/test_ci_release.py", "tests/test_release_docs.py"]
NEW_MIN = {"tests/test_eval_full.py": 25, "tests/test_history_scan.py": 15, "tests/test_ci_release.py": 12, "tests/test_release_docs.py": 12}
TEST_KW = {
    "tests/test_eval_full.py": ["evals/run_all.py", "--suite", "v0.1.0.json", "eval-report-v0.1.md", "citations", "retrieval",
                                "refusal", "tristate", "teaching", "record_review", "entry_review", "demo", "compliance",
                                "determinism", "XINSHEN_CORPUS_DIR", "素材未覆盖", "7373", "recall_at_5", "0.90", "SKIP",
                                "EVAL_CHECK PASS"],
    "tests/test_history_scan.py": ["scripts/scan_history.py", "scripts/build_leakage_fingerprints.py", "corpus_fingerprints.json",
                                   "HISTORY_SCAN PASS", "fingerprint_hits", "sha256", "shingle", "[ITER-", "git", "rev-list",
                                   "tmp_path", "--json", "violations"],
    "tests/test_ci_release.py": [".github/workflows/ci.yml", "fetch-depth", "gitleaks", "8.18.4", "sha256sum", ".gitleaks.toml",
                                 "Makefile", "make demo", "DEMO_CHECK PASS files=5", "scripts/scan_history.py",
                                 "evals/run_all.py", "--suite all", "pyproject.toml", "allowlist"],
    "tests/test_release_docs.py": ["README.md", "CONTRIBUTING.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md", "CHANGELOG.md",
                                   "LICENSE", "docs/releases/v0.1.0.md", "v0.1.0", "MIT", "CC BY 4.0", "不构成投资建议",
                                   "素材未覆盖", "pyproject.toml", "0.1.0", "--notes-file"],
}


def count(pat, text):
    m = re.search(pat, text)
    return int(m.group(1)) if m else 0


def c7():
    errs = []
    before = snapshot_tree()
    py = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    rc, out, err = sh(py, env=eval_env(), timeout=1800)
    tail = "\n".join(out.splitlines()[-8:])
    if rc != 0:
        errs.append("pytest rc=%d tail=%r" % (rc, tail[-300:].replace("\n", " ")))
    passed = count(r"(\d+) passed", tail)
    skipped = count(r"(\d+) skipped", tail)
    failed = count(r"(\d+) failed", tail)
    errors = count(r"(\d+) error", tail)
    if passed < 650:
        errs.append("pytest passed=%d < 650" % passed)
    if skipped != 0:
        errs.append("pytest skipped=%d != 0" % skipped)
    if failed != 0 or errors != 0:
        errs.append("pytest failed=%d errors=%d" % (failed, errors))
    rc, cout, cerr = sh([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"], env=eval_env(), timeout=900)
    if rc != 0:
        errs.append("pytest --collect-only rc=%d" % rc)
    per = {}
    for l in cout.splitlines():
        if "::" in l:
            f = l.split("::", 1)[0].strip()
            per[f] = per.get(f, 0) + 1
    total_collected = sum(per.values())
    if total_collected < 650:
        errs.append("collected total=%d < 650" % total_collected)
    for f, mn in NEW_MIN.items():
        n = per.get(f, 0)
        if n < mn:
            errs.append("collected %s=%d < %d" % (f, n, mn))
    new_sum = sum(per.get(f, 0) for f in NEW_TESTS)
    if new_sum < 64:
        errs.append("new tests total=%d < 64" % new_sum)
    orig_sum = sum(per.get(f, 0) for f in ORIG16)
    if orig_sum < 489:
        errs.append("original 16 tests=%d < 489" % orig_sum)
    iter8_sum = per.get("tests/test_skill_packaging.py", 0) + per.get("tests/test_demo.py", 0)
    if iter8_sum < 97:
        errs.append("iter8 tests=%d < 97" % iter8_sum)
    hrc, hout, herr = sh(py + NEW_TESTS, env=eval_env(corpus="/nonexistent/corpus-placeholder"), timeout=1800)
    htail = "\n".join(hout.splitlines()[-8:])
    hp = count(r"(\d+) passed", htail)
    hs = count(r"(\d+) skipped", htail)
    hf = count(r"(\d+) failed", htail)
    if hrc != 0 or hp < 64 or hs != 0 or hf != 0:
        errs.append("hostile new tests rc=%d passed=%d skipped=%d failed=%d" % (hrc, hp, hs, hf))
    for f, kws in TEST_KW.items():
        if not (ROOT / f).is_file():
            errs.append("missing " + f)
            continue
        t = read_text(f)
        for k in kws:
            if k not in t:
                errs.append("%s missing keyword %r" % (f, k))
        for pat in ["pytest." + "skip(", "pytest.mark." + "skip", "skipif"]:
            if pat in t:
                errs.append("%s contains %r" % (f, pat))
    allowed = set(sys.stdlib_module_names) | {"pytest", "premise_distill", "yaml"}
    net_forbid = {"socket", "http", "ftplib", "smtplib", "urllib", "requests", "httpx", "aiohttp", "openai", "anthropic", "litellm"}
    for f in NEW_TESTS:
        if not (ROOT / f).is_file():
            continue
        try:
            tree = ast.parse(read_text(f))
        except SyntaxError as exc:
            errs.append("syntax error %s: %s" % (f, exc))
            continue
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    mods.add(a.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    continue
                if node.module:
                    mods.add(node.module.split(".")[0])
        bad = sorted(m for m in mods if m in net_forbid or m not in allowed)
        if bad:
            errs.append("forbidden imports in %s: %r" % (f, bad))
    after = snapshot_tree()
    if before != after:
        diff = sorted(set(before) ^ set(after))[:5] + [k for k in before if k in after and before[k] != after[k]][:5]
        errs.append("repo changed during pytest runs: %r" % (diff,))
    info = "pytest_passed=%d collected=%d new=%d orig16=%d iter8=%d hostile=%d" % (passed, total_collected, new_sum, orig_sum, iter8_sum, hp)
    return errs, info


run_check("AC7", c7)
PY

# ===== C8: 合规扫描 / 体系隔离 / 禁用词零字面量 / 引用预算 / 免责声明 =====
python3 - <<'PY' || RC=1
from req9lib import *


def c8():
    errs = []
    v, files_scanned = scan_compliance()
    if files_scanned < 120:
        errs.append("files_scanned=%d < 120" % files_scanned)
    for k in ["promise", "direction", "local_path", "email", "credential", "new_file_literal", "isolation", "corpus_token", "hash_only", "disclaimer"]:
        if v[k]:
            errs.append("%s violations=%d sample=%r" % (k, len(v[k]), v[k][:3]))
    quotes = []
    rubric = json.loads(read_text("knowledge/rules/a-plus-rubric.json"))
    for r in rubric.get("rules", []):
        for c in r.get("citations", []):
            if isinstance(c, dict) and isinstance(c.get("quote"), str):
                quotes.append(c["quote"])
    rubric_n = len(quotes)
    term_n = 0
    for blk in re.findall(r"```json\n(.*?)```", read_text("knowledge/terminology.md"), re.S):
        try:
            arr = json.loads(blk)
        except Exception:
            continue
        if isinstance(arr, list):
            for c in arr:
                if isinstance(c, dict) and isinstance(c.get("quote"), str):
                    term_n += 1
                    quotes.append(c["quote"])
    case_n = 0
    for p in sorted((ROOT / "knowledge/cases").glob("*.md")):
        t = p.read_text(encoding="utf-8")
        for blk in re.findall(r"```json\n(.*?)```", t, re.S):
            try:
                arr = json.loads(blk)
            except Exception:
                continue
            if isinstance(arr, list):
                for c in arr:
                    if isinstance(c, dict) and isinstance(c.get("quote"), str):
                        case_n += 1
                        quotes.append(c["quote"])
    teach_n = 0
    for p in sorted((ROOT / "knowledge/teaching").glob("*.md")):
        t = p.read_text(encoding="utf-8")
        m = re.search(r"^## 要点数据\s*$", t, re.M)
        if not m:
            continue
        blocks = re.findall(r"```json\n(.*?)```", t[m.end():], re.S)
        if not blocks:
            continue
        try:
            d = json.loads(blocks[0])
        except Exception:
            continue
        for c in d.get("citations", []):
            if isinstance(c, dict) and isinstance(c.get("quote"), str):
                teach_n += 1
                quotes.append(c["quote"])
    total = len(quotes)
    budget = sum(len(q) for q in quotes)
    mx = max((len(q) for q in quotes), default=0)
    if total != 318:
        errs.append("citations total=%d != 318" % total)
    if (rubric_n, term_n, case_n, teach_n) != (148, 37, 72, 61):
        errs.append("citation breakdown rubric=%d term=%d case=%d teach=%d" % (rubric_n, term_n, case_n, teach_n))
    if budget != 7373 or budget > 12000:
        errs.append("citation budget chars=%d != 7373" % budget)
    if mx != 68 or mx > 120:
        errs.append("citation max quote=%d != 68" % mx)
    rc, diff, _ = git(["diff", "--name-only", "--diff-filter=MD", "d0cc94d"])
    changed = [l for l in diff.splitlines() if l.strip()]
    extra = sorted(set(changed) - set(MOD6))
    if extra:
        errs.append("tracked files changed outside allowed MOD6: %r" % extra[:10])
    imm = ["knowledge/rules", "knowledge/terminology.md", "knowledge/cases", "knowledge/teaching", "evals/seed",
           "evals/retrieval_golden.json", "evals/results/retrieval-v0.json", "evals/results/cleaning-v0.json",
           "evals/schema", "evals/run_retrieval_eval.py", "examples/demo", "examples/synthetic-ledger.csv", "examples/reports",
           "skills", "src", "templates", "docs/usage", "docs/evals/retrieval-baseline.md", "docs/evals/seed-notes.md",
           "knowledge/source_manifest.json"]
    rc, idiff, _ = git(["diff", "--name-only", "d0cc94d", "--"] + imm)
    if idiff.strip():
        errs.append("immutable paths changed: %r" % idiff.splitlines()[:8])
    info = "files_scanned=%d citations=%d chars=%d max=%d" % (files_scanned, total, budget, mx)
    return errs, info


run_check("AC8", c8)
PY

# ===== C9: QA 与审校证据 / 发布清单 =====
python3 - <<'PY' || RC=1
from req9lib import *


def c9():
    errs = []
    pending = set(pending_set())
    p = ROOT / EVIDENCE["plan"]
    if not p.is_file():
        errs.append("missing " + EVIDENCE["plan"])
    else:
        t = p.read_text(encoding="utf-8")
        if len(t.splitlines()) < 20:
            errs.append("test plan lines=%d < 20" % len(t.splitlines()))
        if "AC1" not in t:
            errs.append("test plan missing AC1")
    p = ROOT / EVIDENCE["report"]
    if not p.is_file():
        errs.append("missing " + EVIDENCE["report"])
    else:
        t = p.read_text(encoding="utf-8")
        if len(t.splitlines()) < 20:
            errs.append("test report lines=%d < 20" % len(t.splitlines()))
        if "通过" not in t:
            errs.append("test report missing 通过")
        for i in range(1, 10):
            if ("AC%d" % i) not in t:
                errs.append("test report missing AC%d" % i)
    rawd = ROOT / EVIDENCE["raw_dir"]
    raw_n = 0
    if not rawd.is_dir():
        errs.append("missing raw dir " + EVIDENCE["raw_dir"])
    else:
        raw_files = [f for f in rawd.rglob("*") if f.is_file()]
        raw_n = len(raw_files)
        if raw_n < 1:
            errs.append("raw dir has no files")
        for f in raw_files:
            rel = f.relative_to(ROOT).as_posix()
            if rel not in pending:
                errs.append("raw file not in pending set: " + rel)
                break

    def review(rel, kws, orkw):
        rp = ROOT / rel
        if not rp.is_file():
            errs.append("missing " + rel)
            return
        t = rp.read_text(encoding="utf-8")
        if len(t.splitlines()) < 20:
            errs.append("%s lines=%d < 20" % (rel, len(t.splitlines())))
        norm = t.replace("*", "").replace("_", "").replace("`", "")
        nlines = norm.splitlines()
        idx = None
        for i, l in enumerate(nlines):
            if "最终结论" in l:
                idx = i
        if idx is None:
            errs.append(rel + " missing 最终结论")
            return
        final = "\n".join(nlines[idx:])
        if "通过" not in final:
            errs.append(rel + " final conclusion missing 通过")
        if "不通过" in final:
            errs.append(rel + " final conclusion contains 不通过")
        if not re.search(r"驳回\s*[:：]\s*0", final):
            errs.append(rel + " final conclusion missing 驳回：0")
        if re.search(r"最终结论\s*[:：]\s*不通过", norm):
            errs.append(rel + " contains 最终结论：不通过")
        if re.search(r"驳回\s*[:：]\s*[1-9]", norm):
            errs.append(rel + " contains non-zero 驳回")
        for k in kws:
            if k not in t:
                errs.append("%s missing keyword %r" % (rel, k))
        if orkw and not any(k in t for k in orkw):
            errs.append("%s missing any of %r" % (rel, orkw))

    review(EVIDENCE["domain"],
           ["素材未覆盖", "v0.1.0", "recall@5", "0.90", "拒答", "规则三态", "引用", "编造", "确定性", "禁用词",
            "不构成投资建议", "评测", "指纹", "发布"], [])
    review(EVIDENCE["compliance"],
           ["引用", "合规", "禁用词", "gitleaks", "指纹", "全历史", "隐私", "LICENSE", "THIRD_PARTY_NOTICES", "待提交"],
           ["XINSHEN_CORPUS_DIR", "CitationValidator"])
    it = ROOT / EVIDENCE["iter"]
    if not it.is_file():
        errs.append("missing " + EVIDENCE["iter"])
    else:
        t = it.read_text(encoding="utf-8")
        if len(t.splitlines()) < 20:
            errs.append("ITER lines=%d < 20" % len(t.splitlines()))
        if "交付后复核" not in t:
            errs.append("ITER missing 交付后复核")
    for rel in [EVIDENCE["plan"], EVIDENCE["report"], EVIDENCE["domain"], EVIDENCE["compliance"], EVIDENCE["iter"]]:
        if (ROOT / rel).is_file() and rel not in pending:
            errs.append("evidence not in pending set: " + rel)
    for rel in NEW14 + MOD6:
        if rel not in pending:
            errs.append("deliverable not in pending set: " + rel)
    rc, tags, _ = git(["tag", "-l", "v0.1.0"])
    if tags.strip():
        print("NOTE AC9: tag v0.1.0 present locally")
    else:
        print("NOTE AC9: tag v0.1.0 not created yet (Leader post-delivery action per REQ 4.9)")
    info = "plan=ok report=ok raw_files=%d domain=ok compliance=ok iter=ok" % raw_n
    return errs, info


run_check("AC9", c9)
PY

if [ "$RC" -eq 0 ]; then
  echo "ALL CHECKS PASS (AC1-AC9)"
else
  echo "SOME CHECKS FAILED (RC=1)"
fi
exit "$RC"
```

## 6. 验收方法

- **责任链**：构建自测（`build-eval-iter9` / `build-ci-iter9` / `build-docs-iter9`，仅 smoke）→ QA `qa-iter9` 独立执行 §5.1：测试计划 / 报告 / C1–C9 原始输出落盘到 `docs/testing/ITER-20261229-09-eval-release-test-plan.md`、`docs/testing/ITER-20261229-09-eval-release-test-report.md` 与 `docs/testing/ITER-20261229-09-eval-release-raw/`（C1–C8 在 14 新 + 6 改交付物与 4 个新测试完成后先跑；C9 的 QA/审校证据检查在 QA 报告、两份审校报告与 ITER-09 落盘后终态复跑；QA 不代签审校）→ 领域审校 `domain-review-iter9` 独立核对评测口径与结果一致性（11 套件/阈值/`recall@5 ≥ 0.90`/引用结构 100% 且编造 0/拒答 15/15 契约与「素材未覆盖」边界口径/规则三态 9/教学 TQ-01..03/record_review/entry_review/demo 5 产物逐字节一致/确定性/不读原始语料/局限声明/不构成投资建议/体系隔离/无模型记忆补写），写 `docs/reviews/ITER-20261229-09-eval-release-domain-review.md` → 合规审校 `compliance-review-iter9` 独立复核合规扫描（10 类 0 违规）、引用预算 7,373/12,000 与单条 68/120、新建 14 文件无本机路径/邮箱/凭据，`NEW_PLUS_MOD` 无语料 token 与 9+8 禁用词字面量（`CHANGELOG.md` 取 `[0.1.0]` 节）、指纹只存哈希、全历史扫描 0 违规、gitleaks 配置窄豁免与 CI 事实、`LICENSE`/`THIRD_PARTY_NOTICES` 权利与免责、`git ls-files` 与待提交集合，写 `docs/reviews/ITER-20261229-09-eval-release-compliance-review.md` → Leader `team-lead` 按本文件 v1.5 逐条终验并写入 `docs/iterations/ITER-20261229-09-eval-release.md`；合并入 main 且 CI 绿后执行 §4.9 的发布动作（annotated tag `v0.1.0` + `gh release create`）并在「交付后复核」回填证据。Leader 不代签 QA 或审校结论。
- **审校报告格式（C9 机检口径，须遵守）**：
  - 两份审校报告均 ≥20 行，须有且仅有一个「最终结论」节且位于文末：从其最后一行含「最终结论」字样起到文末为最终结论段；该段须写明 `最终结论：通过` 与 `驳回：0`（正则 `驳回\s*[:：]\s*0`），**该段内不得出现「不通过」字样**（机检会先去除 markdown 的 `*`、`_`、反引号再判定，故粗体 `**最终结论：通过**` 可被识别，但 `最终结论：**不通过**` 同样会被识别为不通过）；
  - 全文任何位置不得出现 `最终结论：不通过`（含加粗/反引号变体），也不得出现非零 `驳回：N`（`[1-9]`）——若报告保留了初审/复审历史记录，阻塞项用「阻塞项 N 条」表述，不要写「驳回：N」，历史回顾文字放在最终结论段之前；
  - 领域审校报告全文须出现 `素材未覆盖`、`v0.1.0`、`recall@5`、`0.90`、`拒答`、`规则三态`、`引用`、`编造`、`确定性`、`禁用词`、`不构成投资建议`、`评测`、`指纹`、`发布`（逐项核对评测口径、报告/JSON 一致性、拒答边界、三态、引用预算与编造、确定性、合规、免责与发布范围）；
  - 合规审校报告全文须出现 `引用`、`合规`、`禁用词`、`gitleaks`、`指纹`、`全历史`、`隐私`、`LICENSE`、`THIRD_PARTY_NOTICES`、`待提交`，且含 `XINSHEN_CORPUS_DIR`/`CitationValidator` 之一；
  - QA 测试计划 ≥20 行且含 `AC1`；QA 测试报告 ≥20 行、含「通过」与 `AC1`…`AC9`；原始日志目录至少 1 个文件且其文件均在待提交集合。证据未落盘时 C9 输出 FAIL。
- **判定规则**：单条 AC 内全部子检查满足才算通过，任一子项不满足即不通过；阈值以本文件 v1.5 为准，不得口头放宽或跳项；证据须为落盘文件或命令原始输出；独立审校记录留痕 `docs/reviews/`。C1–C7 的检查只读仓库文件、不依赖 `$XINSHEN_CORPUS_DIR`（C1/C2/C3/C5/C6/C7 显式移除该变量；C4 仅在 env 有效时额外做 corpus-on 校验，无 env 打印 `NOTE AC4` 不阻塞；C2 的 hostile 环境用 `/nonexistent/corpus-placeholder`）；C8 合规扫描对磁盘目录执行（不依赖提交状态）；`docs/requirements/`、`docs/iterations/`、`docs/reviews/`、`docs/testing/`、`docs/archive/`、`.claude/`、`CLAUDE.md`、`knowledge/source_manifest.json` 不在公开合规扫描范围；本机路径字面量在既有历史/文档中保留不改，14 新文件与 `NEW_PLUS_MOD` 中修改文件的 Iter9 新增内容不得含本机路径；C8 的 9+8 禁用词字面量与语料 token 作用域为 `NEW_PLUS_MOD` + `CHANGELOG.md[0.1.0]`，体系隔离作用域为 `NEW_PLUS_MOD` + `CHANGELOG.md[0.1.0]`（`CHANGELOG.md` 只取 `## [0.1.0]` 节，`[Unreleased]` 只查 `（暂无）` 与无 `ITER-`）；C9 的 tag/Release 不阻塞（`NOTE AC9`），由 Leader 在合并 + CI 绿后执行 §4.9。
- **`make` / `gitleaks` 可用性口径**：本机 WSL 无 `make` 时，C5 的机检口径为解析 `Makefile` recipe 并以 `sh -c` 在移除 `XINSHEN_CORPUS_DIR` 的干净副本中等价执行（`demo`/`demo-check`/`eval-check`/`scan-history`/`test` 须成功且 demo 5 产物与入库逐字节一致）；有 `make` 的环境（CI `ubuntu-latest`）须另通过真实 `make -C <clean>`。本机无 gitleaks 时 C5 打印 `NOTE` 并对**待提交文件**执行 stdlib 凭据扫描作为兜底；`GITLEAKS_BIN=<可执行文件>` 时 C5 真实运行 gitleaks（`detect --source . --config .gitleaks.toml --log-opts=--all --no-banner --redact --exit-code 1`，退出 0）；CI 中真实运行 gitleaks 由 `Install gitleaks`（v8.18.4 + checksums）与 `Run gitleaks` 步骤承担，`gitleaks` 对历史提交（`--all`）0 命中与 `HISTORY_SCAN` 证据由 Leader 回填 ITER-09。两者不冲突；QA 报告须记明执行时 `make` 与 `gitleaks` 是否可用及实际路径。
- **数据口径**：所有计数与行数以脚本实测为准；`evals/results/v0.1.0.json` 由 `evals/run_all.py --suite all --out <tmp>` 在 corpus 未设与 hostile（`/nonexistent/corpus-placeholder`）两种环境下生成且与入库逐字节一致；冻结期望值（各套件 passed 2/328/26/15/13/3/10/10/7/10/5，合计 429；`gate` 9 键；指纹 8,494 / 109 来源 / 18,960 单元 / 1,132,971 字符 / 8,624 窗口 / `fingerprints_sha256` `d1b4c837…`；引用 318 条 / 7,373 字符 / 单条最大 68；合规 `files_scanned ≥ 120`）以 §4 为准；`docs/evals/eval-report-v0.1.md` 的数字与表格须与 JSON 逐行一致；`scripts/scan_history.py` 扫描全部历史 blob 与当前待提交文件，本机 `commits ≥ 30`、五类违规 0；可选 corpus-on（有 `$XINSHEN_CORPUS_DIR` 时）由 QA 用 `build_leakage_fingerprints.py --check` 与 `citations_corpus` 抽检，无 env 时按结构与回放口径判定。
- **复审触发**：AC 本身缺陷（不可判定 / 矛盾）由审校提出，需求/产品角色发布新版本（如 v1.1）并登记 §7 后全量复审；公开仓库出现真实原始语料全文或片段（指纹命中）、隐私/凭据（gitleaks 或 `scan_history.py` 命中）、收益承诺表述、无依据行情方向判断、伪造引用，或历史被改写（如强制推送覆盖既有提交）时立即中止验收并记入迭代记录。
- **与用户确认**：依用户 2026-12-29「按整个开发计划连续开发」授权推进；Iteration 9 无必须由用户提供的新素材，全部输入为仓库既有公开资产与合成数据；`$XINSHEN_CORPUS_DIR` 仅用于可选只读校验（指纹生成校验、`citations_corpus`），未设置不阻塞；annotated tag `v0.1.0` 与 GitHub Release 为计划中「需要你/Leader」的对外动作，由 Leader 在合并 + CI 绿后执行，不阻塞本迭代机检验收。

## 7. 变更记录

| 版本 | 日期 | 修改人角色 | 变更内容 | 原因 |
|---|---|---|---|---|
| v1.0 | 2026-12-29 | `req-author-iter9`（需求/产品） | 首次冻结 AC1–AC9 及检查命令 C1–C9；冻结 14 个新交付物（`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`knowledge/corpus_fingerprints.json`、`scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py`、`.gitleaks.toml`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`docs/releases/v0.1.0.md`、`tests/test_eval_full.py`、`tests/test_history_scan.py`、`tests/test_ci_release.py`、`tests/test_release_docs.py`）与 6 个修改文件（`evals/run_all.py`、`.github/workflows/ci.yml`、`Makefile`、`README.md`、`CHANGELOG.md`、`pyproject.toml`）；冻结 `evals/run_all.py` 统一入口（11 门禁套件 `schema,citations,retrieval,refusal,tristate,teaching,record_review,entry_review,demo,compliance,determinism` + 2 可选 `citations_corpus`/`retrieval_live`；`--suite`/`--out`/`--check`；纯标准库、无 env/data/网络、确定性、不写仓库；`--suite schema` 兼容；`--out`/`--check` 仅与 `--suite all` 连用；未知套件退出 2）；冻结 `evals/results/v0.1.0.json` canonical 格式、顶层/summary/suite 键、`gate` 9 键、各套件 passed 期望（2/328/26/15/13/3/10/10/7/10/5，合计 429）、阈值与 `metrics` 全表；冻结 `docs/evals/eval-report-v0.1.md` 9 个 H2、35 关键词、各节关键词（含 C3 机检补充子串）与套件表格逐行等于 JSON；冻结 n-gram 指纹方案（`shingle=120`、`stride=96`、24-hex、去空白/零宽归一化、8,494 条、109 来源、18,960 单元、1,132,971 字符、8,624 窗口、`fingerprints_sha256` `d1b4c837…`、compact 150,000..300,000 字节、仅哈希无 CJK）、`scripts/build_leakage_fingerprints.py` 与 `scripts/scan_history.py` 的 flags/输出/JSON 15 键/错误码/全历史扫描口径（0 命中、`commits ≥ 30`）；冻结 `.github/workflows/ci.yml` 11 步骤名与顺序/命令子串/全文件约束、`.gitleaks.toml` 唯一窄豁免（1 条 path 正则精准匹配 2 份 Iter7 raw 日志 + 1 条锚定 64-hex secret 正则匹配其 `api_sha` 公开产物摘要）、`Makefile` 7 目标与 recipe、干净副本（`git clone --no-hardlinks`、无 `data/`、`env -u XINSHEN_CORPUS_DIR`、`make`/`sh -c` 两口径）与 gitleaks 真跑/兜底口径；冻结 5 份开源文档的行数/H2/关键词/免责声明、`LICENSE`（7 子串 + sha256 不变）、`CHANGELOG.md`（`[Unreleased]` 与 `[0.1.0] - 2026-12-29`、10 个 ITER token、`### Added`/`### Security`、禁用词 0）、`pyproject.toml` 仅 version 0.0.0→0.1.0；冻结 4 个新测试文件阈值（≥25/15/12/12，合计 ≥64）、全量 ≥650、原 16 文件 ≥489、Iter8 ≥97、hostile ≥64、0 skipped、关键词 21/13/14/15、无 skip 与导入白名单；冻结合规扫描范围与 10 类违规零、引用预算 318/7,373/68/120、CHANGELOG `[0.1.0]` 节零字面量、不可变路径清单、14 新文件零本机路径；冻结 QA/审校/ITER 证据与 C9 最终结论严格判定（markdown 归一化、`驳回：0`、不含 `不通过` 与非零驳回）、领域 14 关键词与合规 10 关键词 + `XINSHEN_CORPUS_DIR`/`CitationValidator`；冻结 §4.9 Leader 交付后发布清单（annotated tag `v0.1.0`、`gh release create --notes-file docs/releases/v0.1.0.md`、`git ls-remote --tags origin v0.1.0`、`gh release view v0.1.0`、ITER「交付后复核」证据；C1–C9 不要求 tag/Release 已存在）；冻结本机无 `make`/无 `gitleaks` 的检查块等价口径；自检修订（仍为 v1.0）：检查块避免邮箱形状/凭据/挂载根字面量、本机路径三式对齐既有测试构造、C4 `--out`+`--check` 与无参数错误路径拆分、C6 免责声明按文档范围（5 文档均含 `不构成投资建议`；README / THIRD_PARTY_NOTICES / release notes 另含 `仅供学习研究`）、C5 子串连续与 gitleaks 产物名两种形态容差 | 立项 `ITER-20261229-09-eval-release`；依据 `docs/development-plan.md` v0.4 §4.1（门禁）、§5 Iteration 9、§6（最终产物清单 / v0 DoD）、§7（角色与流程）与 `docs/iterations/ITER-20261229-09-eval-release.md`；吸收 Iteration 7–8 检查块/审校证据机检写法与本机环境事实（Python 3.12、无 `make`、无 `gitleaks`、`data/index.sqlite` 与 `data/cleaned/` 本地存在而 CI/干净 clone 不存在、既有 586 tests 基线、Iter7 raw 日志 2 处公开产物 SHA-256 的 gitleaks 假阳性、既有测试本机路径正则片段）；在需求阶段冻结 AC 与阈值供 `build-eval-iter9` / `build-ci-iter9` / `build-docs-iter9` 按契约实现与 `qa-iter9` 独立验收 |
| v1.1 | 2026-12-29 | `req-author-iter9`（需求/产品） | 仅修正 AF-6 / REVIEW-2 状态口径，AC 与阈值、数值、检查块不变：顶部路线决定 5「2 条 `decision_eligible=false` 规则全 unknown」→ 这两条（AF-6、REVIEW-2）状态为 `na` / `not_applicable`（不可用于判定，非 pass/fail），全部 6 条 `na` = AF-6 + REVIEW-1..5；§4.2.3 `probe_entry_noneligible_unknown` 改为对应 finding `status == "na"` 且 `evidence_level == "not_applicable"`（恰 2 条，非 pass/fail），注明冻结 metrics key 名 `non_decision_eligible_unknown` 沿用不变（语义「不可判定规则非 pass/fail（实测 na）」，期望值仍 2）；§4.2.3 `metrics` 行补同一说明；§4.2.5 `entry_review` 检查 8 同步为 `status == "na"` 且 `evidence_level == "not_applicable"`；冻结数值 `entry_findings=38`、`entry_unknown=32`、`entry_na=6`、`non_decision_eligible_unknown=2`、`engine_probes_passed=4`、`consistency_rate=1.0`、`passed=13` 均不变；§5.1 检查块逐字节未变（1792 行 / sha256 `5bdff414228dee317e61d61c91260afb4c8faee30bdfd05543ce63d53433187b`）；头部状态与 §6 版本标注 v1.0 → v1.1 | 构建 `build-eval-iter9` 发现、Leader 实测复核：rubric `decision_eligible=false` 恰 2 条 AF-6、REVIEW-2，既有不可变引擎 `review_entry("evals/seed/synthetic_ledger.csv")` 对二者输出 `status=="na"`、`evidence_level=="not_applicable"`（6 条 na = AF-6 + REVIEW-1..5；`tests/test_entry_review.py` 断言 `NA_IDS` 全部 `("na","not_applicable")`，引擎不可改）；v1.0 的「全 unknown」与引擎实测及既有测试矛盾 |
| v1.2 | 2026-12-29 | `req-author-iter9`（需求/产品） | 修正 C3 顶层键序检查与 canonical `sort_keys=True` 的自相矛盾（检查块唯一改动）：§5.1 C3 由 `list(doc.keys())` 断言（旧键列表把 `summary` 列在 `suites` 前）改为 `sorted(doc.keys())` 断言 `["eval_id", "gate", "ok", "schema_version", "suite", "suites", "summary", "version"]`（`"suites" < "summary"`，字典序；canonical 逐字节检查仍保证键序，其它 C3 校验未动）；§4.3 顶层 8 键说明（L306）改为字典序 `eval_id`、`gate`、`ok`、`schema_version`、`suite`、`suites`、`summary`、`version`（备注与 canonical `sort_keys=True` 一致）；§5 AC3 表键列表同步为 `["eval_id","gate","ok","schema_version","suite","suites","summary","version"]`（字典序）；头部状态与 §6 版本标注 v1.1 → v1.2；检查块新值：1792 行 / 93,475 字节 / sha256 `f9ed6e01299b22acdaf5363d49d2ee2398c28f9b21d6832b24921575c82505fd`（旧 v1.1：93,473 字节 / sha256 `5bdff414228dee317e61d61c91260afb4c8faee30bdfd05543ce63d53433187b`；块内仅第 642 行变化）；AC1–AC9 其它检查、阈值与冻结数值均未变 | 构建 `build-eval-iter9` 发现、Leader 复核确认：REQ §4.3 要求 `json.dumps(..., sort_keys=True, indent=2) + "\n"`，`sort_keys=True` 使顶层键序为 Python 字典序（`"suites" < "summary"`），而 v1.0/v1.1 的 C3 `list(doc.keys())` 断言把 `summary` 写在 `suites` 前，任何 canonical 结果文件都会被判 FAIL；AC3 表与 §4.3 列举顺序同步错误；修正后与 canonical 字节要求一致 |
| v1.3 | 2026-12-29 | `req-author-iter9`（需求/产品） | 修正 C4 `FP_KEYS` 顺序与 canonical `sort_keys=True` 的自相矛盾（检查块唯一改动）：§5.1 C4 `FP_KEYS`（块内 L783–784 / REQ L1366–1367）改为字典序 `["algorithm", "fingerprint_count", "fingerprints", "fingerprints_sha256", "hash_prefix_hex", "normalization", "normalized_chars", "schema_version", "shingle_chars", "source_count", "stride_chars", "unit_count", "window_count"]`（把 `normalized_chars` 移到 `normalization` 之后、`schema_version` 之前；`sorted(doc.keys()) != FP_KEYS` 断言不变），与 `knowledge/corpus_fingerprints.json` canonical compact 生成后的键序一致；§4.5.2（L359）顶层 13 键列举顺序同步为字典序并备注与 canonical `sort_keys=True` 一致；头部状态与 §6 版本标注 v1.2 → v1.3；检查块新值：1792 行 / 93,475 字节 / sha256 `f1e0f14c530c456083b7c593627c0de4bce3f25f3d1ec69abb694822ffcabdb3`（旧 v1.2：93,475 字节 / sha256 `f9ed6e01299b22acdaf5363d49d2ee2398c28f9b21d6832b24921575c82505fd`；块内仅第 784 行变化，总字符数不变）；同类专项审计（块内全部 `sorted(x.keys()) != CONST` / `sorted(x) != CONST` 常量）：C3 顶层键（L642，字典序 ✓）、C3 `summary` 键（L647，字典序 ✓）、C3 `suites` 键（L654，双侧 `sorted(...)` ✓）、C3 套件对象键（L663，字典序 ✓）、C4 `FP_KEYS`（L805，本次修正为字典序 ✓）、C4 `scan_history --json` 键（L927，`jkeys = sorted([...])` ✓）、C5 `jobs` 键（L1034，单键 ✓）、`.gitleaks.toml` 顶层键（L1131，`allowlist` < `extend` ✓）与 `allowlist` 键（L1136，`description` < `paths` < `regexes` ✓）；C2 `list(got.keys()) != SUITE_ORDER`（L499）为 stdout `SUITE` 行输出顺序断言（刻意有序、非 dict 键集合比较，不属同类问题）；AC、阈值与冻结数值未变 | 构建 `build-eval-iter9` 发现、Leader 复核确认：`knowledge/corpus_fingerprints.json` 按 canonical compact（`sort_keys=True`）生成后 `sorted(doc.keys())` 为 `algorithm, fingerprint_count, fingerprints, fingerprints_sha256, hash_prefix_hex, normalization, normalized_chars, schema_version, shingle_chars, source_count, stride_chars, unit_count, window_count`，而 v1.0–v1.2 的 `FP_KEYS` 把 `normalized_chars` 放在 `unit_count` 之后，任何 canonical 文件都会触发 `fingerprints keys mismatch` → AC4 必 FAIL；修正后与 §4.5.2 canonical 要求一致 |
| v1.4 | 2026-12-29 | `req-author-iter9`（需求/产品） | 统一 `NEW_PLUS_MOD` 口径并让检查块 C8 真正强制：§4.2.6 新建/修改文件额外项集合由 `NEW14` 统一命名为 `NEW_PLUS_MOD`（= §4.1 的 14 个新文件 + `README.md`、`Makefile`、`pyproject.toml`、`.github/workflows/ci.yml`、`evals/run_all.py` 5 个修改文件；`CHANGELOG.md` 取 `## [0.1.0]` 起至文末），9+8 词零字面量与三种语料 token（`XinShenTrades`/`transcripts_fixed`/`discord_xinshen`）零作用于 `NEW_PLUS_MOD`；§4.2.6 体系隔离 scope 的 `NEW14` → `NEW_PLUS_MOD`；§4.11 公开扫描范围语料 token 零改为 `NEW_PLUS_MOD` 并补「`NEW_PLUS_MOD` + `CHANGELOG.md[0.1.0]` 9+8 词零字面量」；§5 AC8 第 ① 条统一为 `NEW_PLUS_MOD`（14 新文件 + 5 修改文件）+ `CHANGELOG.md[0.1.0]` 的 9+8 字面量零、无三种语料 token 子串、体系隔离作用域；§6 责任链与判定规则同步区分 14 新文件与 `NEW_PLUS_MOD`；检查块 C8 `scan_compliance()`：块内 L290 `new_scope = list(NEW14)` → `new_scope = list(NEW_PLUS_MOD)`、L311 `iso_scope = NEW14 + ["CHANGELOG.md"]` → `iso_scope = list(NEW_PLUS_MOD) + ["CHANGELOG.md"]`（`NEW_PLUS_MOD` 在块内 L62 已定义，先于 L290/L311 使用）；`scan_scope()`/`files_scanned`（实际 138）、引用 318/7,373/68、`files_scanned ≥ 120` 等数值不变；头部状态与 §6 版本标注 v1.3 → v1.4；检查块新值：1792 行 / 93,495 字节 / sha256 `c996d76fb8fcad8929b29be14413ffcb61627a3a5527d3f03a43055de0d8e088`（旧 v1.3：93,475 字节 / sha256 `f1e0f14c530c456083b7c593627c0de4bce3f25f3d1ec69abb694822ffcabdb3`；块内仅第 290、311 两行变化） | 合规审校 + 领域审校独立发现：REQ v1.3 §4.2.6 正文写「新建/修改文件」范围含 5 个修改文件，而检查块 `scan_compliance()` 实际只对 `NEW14`（14 新文件）做 9+8 字面量与语料 token 扫描、`iso_scope` 也仅 `NEW14 + ["CHANGELOG.md"]`，已定义的 `NEW_PLUS_MOD` 未使用，AC8 措辞与 §4.2.6 不一致；同时 `evals/run_all.py` 含 1 处收益承诺词字面量（否定标记词）、`.github/workflows/ci.yml` 继承的卫生扫描 heredoc 含 `transcripts_fixed`/`XinShenTrades_课本`、`evals/run_all.py` 隔离扫描行含 `Keyshotvv`/`温温` 而无邻行 `SYSOK`——经 Leader 裁决取严格口径，由 build-eval/build-ci 以字符串拼接/邻行注释修复交付物，REQ v1.4 将文字与检查块统一为 `NEW_PLUS_MOD` 并强制 |
| v1.5 | 2026-12-29 | `req-author-iter9`（需求/产品） | 修正检查块 C8 提交后 diff 缺陷（检查块唯一改动 1 行）：块内 L1656 `rc, diff, _ = git(["diff", "--name-only", "d0cc94d"])` → `rc, diff, _ = git(["diff", "--name-only", "--diff-filter=MD", "d0cc94d"])`（`extra = sorted(set(changed) - set(MOD6))` 保持；不新增动态 A 白名单，避免 QA/审校证据后续提交时脆断）；§5 AC8 ③ 文字同步为「`git diff --name-only --diff-filter=MD d0cc94d` 仅含 §4.1 的 6 个修改文件（`evals/run_all.py`、`.github/workflows/ci.yml`、`Makefile`、`README.md`、`CHANGELOG.md`、`pyproject.toml`），无其它 tracked 文件被修改或删除（新增交付物、REQ/ITER 记录与 QA/审校证据不在此列，不参与本次判定）；不可变路径 diff 为空」，AC8 判定列「changed 集合 ⊆ MOD6」→「M/D 集合 ⊆ MOD6」；§6 无其它 changed 口径需改（grep 确认仅 AC8 ③ 与块内 L1656）；头部状态与 §6 版本标注 v1.4 → v1.5；检查块新值：1792 行 / 93,515 字节 / sha256 `a2ca7bfd84e0631d9018ead0bcf0645ddc73a60b71ff3c335f4115d13226a097`（旧 v1.4：93,495 字节 / sha256 `c996d76fb8fcad8929b29be14413ffcb61627a3a5527d3f03a43055de0d8e088`）；其余 v1.4 变更（`NEW_PLUS_MOD` 统一、C8 `new_scope`/`iso_scope`）与冻结数值不变 | 合规审校在已提交分支 d67ba42 上独立复现：提交前新增文件为 untracked 不进 `git diff`，AC1–AC8 曾 PASS；提交 cde4761 后 `git diff --name-status d0cc94d` 为 6 个 M（恰 MOD6）+ 16 个 A（14 新交付物、REQ 自身、ITER-09 记录），`git diff --name-only d0cc94d` 的 A 项进入 `changed`，C8 误报 `ERR AC8: tracked files changed outside allowed MOD6: [...]` / `AC8 FAIL errors=1`；AC8 ③ 本意是限制修改/删除，改用 `--diff-filter=MD` 后 M/D 集合恰为 6 个修改文件（已在本机 `git diff --name-status --diff-filter=MD d0cc94d` 只读核对） |
