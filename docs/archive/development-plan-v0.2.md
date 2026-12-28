# 开发计划 v0.2（重做版，待用户确认）

- 项目根目录：`/mnt/e/XinShenTrades/premise-trading-distill`
- 重做日期：2026-12-27
- 状态：**待用户确认；确认前不写产品代码**
- 最高规则：根目录 `CLAUDE.md`
- 上一版：`docs/archive/development-plan-v0.1.md`（保留备查）
- 本次重做：由 Leader + 3 个评审角色（产品/架构、领域/溯源、评测/交付）评审后改写；核心变化是 **v0 最小闭环收窄、评测左移、信息级别/A+ 主观性写入契约、验收标准可判定化**。

---

## 1. 一句话产品定义

把「小新神trades / ICT 小新神 / Premise Trading（NQ/ES 日内 ICT）」语料蒸馏成一个**可开源、可溯源、可复核**的 Skill / 工具包：

> 给定历史进场/离场记录、历史复盘材料或 ICT 问题 → 按小新神体系输出带引用的分析、复盘与教学。

**不是**模型微调，**不是**自动交易，**不是**预测行情或投资建议。

### 三个能力（v0 必须全部可用，但只做最小闭环）

| 能力 | 输入 | v0 输出 | v0 不包含（后置） |
|---|---|---|---|
| **1. 进场/离场记录分析** | 交割单/交易记录 CSV/XLSX（可附计划、止损、用户自述上下文） | 逐笔 `entry-review.json` + `entry-review.md`：标准化字段、信息级别、A+ 条件核对表（命中/未命中/无法验证 + 引用）、问题清单、缺失信息、下次检查表、建议档位（A+/A-/B及以下/无法判定） | 自动反推止损、自动判断盘中价、自动生成交易信号 |
| **2. 历史复盘** | 交易记录（同 schema）+ 可选文字/截图描述；[v0.2] OHLCV 行情 | 记录层复盘 `history-review.md/json`：时间线、规则对照、做对/做错/待确认、下次检查表；无行情时首行声明「未读取行情」 | v0 不做行情层自动复盘（OHLCV 适配留接口与测试，v0.2 开放）；不假装看到盘面 |
| **3. ICT 教学** | 问题 / 主题 | 带引用回答：`answer` + `claims[]`（每句标 `原文/转述/课本归纳/外部知识` + `citations[]`）+ `coverage: covered/partial/not_covered`；未覆盖必须写「素材未覆盖」 | v0 不做完整互动课程/题库系统（先有检索问答+引用+拒答；课程大纲/概念图/题库 v0.2） |

> 三个能力共用两套结构：
> - `Citation { source_id, file, locator, quote }`
> - `Finding { rule_id, status: pass|fail|unknown|na, evidence, evidence_level, citations[] }`

---

## 2. 信息级别（决定分析能做到什么程度）

每份进场分析/复盘报告必须在第一屏标明本次的信息级别：

| 级别 | 输入 | 能核什么 | 不能核什么（必须标「无法验证」） |
|---|---|---|---|
| **L0 记录层** | 只有成交记录 | 时间、方向、手数、加减仓、反手、部分出场、费用、已实现盈亏；有止损时算 R；记录完整度 | HTF 前提、DOL、流动性清扫、位移、IFVG/CISD、SMT、PDA、盘前计划执行 —— 全部 `unverifiable` |
| **L1 记录 + 用户上下文** | 记录 + 用户填写的计划/止损/HTF 前提/入场模型/文字或截图说明 | 是否按计划、止损是否预设、计划外交易；用户自述内容与规则逐条对照（标 `user_reported`，未验证） | 用户未提供的行情证据；截图无法自动核价的字段 |
| **L2 记录 + OHLCV**（v0.2 开放） | 记录 + 行情 CSV/Parquet（时区、合约规格校验） | 可按语料定义计算部分行情特征（算法标 `engineering_implementation`）；仍须用 V35 等已知案例验证并防未来函数 | 语料未定义的指标/阈值；主观项（「位移强、快、连续」「流畅」）仍标 `needs_human_judgment` |

**硬规则：**

- 缺证据不默认 `pass` 或 `fail`；输出 `unknown` + 需要补什么证据。
- 信息不足时输出 `grade: 无法判定`（不给档位），而不是硬判 A+ 或非 A+。
- 禁止用盈亏结果倒推 A+（《课本》§10.2「过程评分比盈亏重要」）。
- 没有止损字段时 `r_multiple = null`，不得反推。
- R 值只在「入场价 + 初始止损」都存在时由确定性代码计算。

---

## 3. A+ 评分口径（来自语料，不是我们发明的公式）

- 《课本》§5.5 列出的 A+ 特征共 7 条：HTF 前提清晰（4H/1H 同向）；目标外部 DOL 明确且距离合理；流动性清扫干净；位移强、快、连续；入场模型干净（IFVG/CISD 收盘确认）；前方无明显高周期反向 PDA；价格行为流畅不磨蹭。
- §5.6 低质量入场清单 7 条；§5.5 分档：A+ 正常仓位目标外部 DOL；A- 降低仓位目标内部流动性；B 及以下不做。
- **原文明确说：「分级不是固定公式，而是对条件数量的主观评估；关键是只做自己最有把握的那一档。」**
- 因此系统**不造加权总分**；只输出：条件核对表（每条含 `rule_id` / 原文短引 / 来源 / `rule_strength: 硬性|建议|主观` / `required_evidence`）+ 低质量项 + 证据缺口 + 建议档位 + 「需人工判断」项。

**规则抽取与校验要求：**

1. 每条规则拆到单条 `claim`，含 `source_id`、`locator`（章节 / 时间码）、`quote`、`status`。
2. 课本「出处」块引用到的视频（如 XS-V03/V07/V35）要回源核对；只有课本归纳、回源未核实的标 `textbook_synthesis_unverified`，**不进入判定**，除非补核或用户确认。
3. 抽取与复核分离：至少两种独立抽取/一名领域审校回查原稿；`quote` 必须在源文件中可字符串匹配；冲突保留 `conflict`，不取平均。
4. 主观项标 `subjective`，只提示「需人工判断」，不自动打分。
5. `knowledge/rules/` 只收小新神语料；参考项目、通用 ICT、`smart-money-concepts` 等外部实现放在 `docs/references/`，不得进入规则库或判定。

---

## 4. 蒸馏工序（知识流水线）

```text
S0 来源登记/审计 → S1 知识抽取 → S2 引用核验/覆盖报告 → S3 本地检索 → S4 工作流/Skill → S5 评测/发布
```

| 工序 | 做什么 | 产物 | 硬性要求 |
|---|---|---|---|
| **S0 来源登记** | 只读扫描语料；稳定 Source ID、路径、哈希、敏感级、引用格式；标注缺稿（L24、V08、S01–S03）与 ASR 风险 | `knowledge/source_manifest.json`、`docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`、`scripts/audit_corpus.py` | 不改语料；所有源可定位；公开仓库不含原文 |
| **S1 知识抽取** | 术语、规则（A+ / 入场模型 / 风控 / 复盘）、案例卡、最小教学卡 | `knowledge/terminology.md`、`knowledge/rules/*.md|json`、`knowledge/cases/*.md`、`knowledge/teaching/*.md` | 每条带 `citations[]`；未核实条目进 `unverified` |
| **S2 核验与覆盖** | 引用可匹配、回源核对、体系隔离检查、缺口清单 | `docs/sources/coverage-report.md`、`docs/reviews/rule-review-v0.md` | 领域审校 + 引用/合规审校双签；驳回=0 才可合入 |
| **S3 检索** | 切片（文字稿按时间码段、课本按小节、Discord 按消息、Notion 按页）；SQLite FTS5/BM25 基线；可选向量 | `src/premise_distill/retrieval/`、`scripts/build_index.py`、`docs/sources/chunk-schema.md` | 每 chunk 带 `source_id + locator + quote`；引用 100% 可解析 |
| **S4 工作流/Skill** | 交割单解析、规则引擎、报告渲染、教学检索、`SKILL.md` 封装 | `src/premise_distill/{ledger,review,tutor}/`、`skills/premise-trading/`、`templates/`、`scripts/install_skill.py` | 数字由代码算；每条结论有规则 ID/引用；不下单 |
| **S5 评测/发布** | 种子评测集 → 全量回归 → CI 门禁 → GitHub 发布 | `evals/`、`docs/evals/`、`.github/workflows/ci.yml`、`CHANGELOG.md`、GitHub Release | 门禁阈值硬判定；全新 clone（无原始语料）可跑合成测试 |

---

## 5. 开发步骤、每步产物与验收

> 每个 Iteration 都按 `CLAUDE.md` 执行：**Leader 统筹 + 多角色 team agents 协同 + 独立审校 + 迭代记录 + CHANGELOG + git commit**。
> 验收统一写成「命令/检查 + 阈值 + 证据路径 + 判定人」，不用「审校通过」这类模糊词。

### 阶段一：基础与知识底座（Iteration 0–3）

| 步骤 | 主要活动 | 产物 | 可判定验收 | 需要你 |
|---|---|---|---|---|
| **Iteration 0：项目骨架 + 团队 + 评测骨架** | Git 初始化；许可证/目录/CI 骨架；正式团队角色落到 `.claude/agents/`；评测 schema 与空集可跑的 `run_all.py`；合成样例占位 | `.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml`、`.github/workflows/ci.yml`、`.claude/agents/*.md`、`evals/schema/`、`evals/run_all.py`、`tests/fixtures/synthetic/` | `pytest` 通过；`python evals/run_all.py --suite schema` 可跑；`git ls-files` 无 `data/`/原始语料；CI 绿灯 | 确认计划；仓库名/许可证/公开设置 |
| **Iteration 1：来源登记 + 语料审计 + 评测种子集** | 只读扫描语料；建 Source ID 与审计报告；同步建种子评测集（引用正反例 10 条、检索 20 条、拒答 ≥15 条、规则三态用例、1 份合成交割单 + 记录层复盘 + 3 条教学问答） | `knowledge/source_manifest.json`、`docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`、`scripts/audit_corpus.py`、`evals/seed/*.json`、`docs/evals/seed-notes.md` | 审计数字可复现（65 份文字稿 / 4,137 时间码段 / 13 课本文件 / 26 Notion 页 / 18,799 Discord 去重条）；每条种子用例有期望答案/证据/判定人；无引用条目不进 `verified` | 无（可选确认种子问题） |
| **Iteration 2：规则手册 v0（A+ / 入场模型 / 风控 / 复盘）** | 从课本 §5.2–5.6、§10.1–10.2、§11 增补等抽取规则；拆单条 claim、回源核对、双抽取/审校；标 `verified/unverified/conflict` 与 `硬性/建议/主观` | `knowledge/rules/a-plus-rubric.json`、`a-plus-checklist.md`、`entry-models.md`、`risk-and-review.md`、`knowledge/terminology.md`、`docs/reviews/rule-review-v0.md` | A+ 7 条特征、低质量 7 条、A+/A-/B 分档、IFVG/CISD 规则、复盘字段全部有 `citations[]`；`quote` 可匹配源文件；`unverified` 条目不用于判定；领域审校逐条签「通过/驳回」，驳回=0 | **确认 A+ 检查表 v0 与工程假设** |
| **Iteration 3：本地检索 + 引用校验 + 最小案例卡** | 切片/索引；引用解析器；检索基线；从课本第九章/视频建 3–5 个案例卡（先做 V01/V35/V07 等已标注 A+ 或典型失败案例） | `src/premise_distill/retrieval/`、`scripts/build_index.py`、`src/premise_distill/citations.py`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`docs/evals/retrieval-baseline.md`、`knowledge/cases/*.md`（3–5 张） | 检索结果 100% 解析到 manifest 中真实来源；引用正反例测试通过；种子检索 recall@5 ≥ 0.90（基线确认后固化）；负例不返回编造来源；案例卡每条有引用 | 无 |

### 阶段二：三工作流与 Skill（Iteration 4–7）

| 步骤 | 主要活动 | 产物 | 可判定验收 | 需要你 |
|---|---|---|---|---|
| **Iteration 4：交割单解析 + 进场分析（核心闭环）** | 解析 CSV/XLSX（列名别名、fill 去重、flat-to-flat、部分出场、反手、FIFO、费用）；信息级别判定；规则引擎三态；报告渲染 JSON+Markdown；不反推缺失字段 | `src/premise_distill/ledger/`、`src/premise_distill/review/entry_review.py`、`templates/entry-review.md`、`tests/fixtures/ledger_*.csv`、`tests/test_ledger_*.py`、`tests/test_entry_review.py`、`docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md` | `pytest` 覆盖部分出场/反手/多 fill/缺止损/缺字段；缺止损 R=null；同一输入两次输出逐字节一致；每条 finding 有 `rule_id` + 引用；每条结论标 `evidence_level`；无投资建议禁用词（「稳赚/保证胜率」等 0 命中） | **提供 1 份脱敏样例交割单**（真实格式优先；没有则先录通用 CSV） |
| **Iteration 5：历史复盘 v0（记录层）** | 用同一 ledger 数据生成期间复盘：时间线、规则对照、做对/做错/待确认、下次检查表；首行声明「未读取行情」；预留 OHLCV 适配接口与防未来函数测试骨架（v0.2 实现） | `src/premise_distill/review/history_review.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md` | L0 报告明确列出无法验证项；不出现「行情显示/应该会…」类无依据描述；复盘问题结构与课本 §10.1 三问/§10.2 最低要求对照并附引用；合成样例回归通过 | **提供 1–3 笔首批复盘交易/区间**（可选） |
| **Iteration 6：ICT 教学 v0（检索问答 + 引用 + 拒答）** | 基于检索回答 ICT 概念/流程/案例；分层标注 `原文/转述/课本归纳/外部知识`；`coverage: covered/partial/not_covered`；拒答话术；最小教学卡（概念条目） | `src/premise_distill/tutor/`、`knowledge/teaching/*.md`（最小集）、`docs/usage/teach.md`、`tests/test_tutor_grounding.py` | 种子教学问答：每个 claim 有引用或标「素材未覆盖」（无引用的 claim 视为校验失败）；超纲/混体系（Keyshotvv/温温/荐股）问题 100% 拒答或分列原文；不得以模型记忆补写小新神观点；外部知识均带 URL 与标注 | 无（Iteration 3 后可试用） |
| **Iteration 7：Skill 封装 + 端到端 demo** | `skills/premise-trading/SKILL.md`（3 场景触发条件、边界、输出契约、何时拒答/降级）；references/scripts；安装脚本；`examples/` 合成端到端样例；一键 demo 目标 | `skills/premise-trading/SKILL.md`、`skills/premise-trading/references/`、`skills/premise-trading/scripts/`、`scripts/install_skill.py`、`examples/synthetic-ledger.csv`、`Makefile`（或 `premise-distill demo`） | `skill-validator` 结构检查通过（或等价自检）；Claude Code 能加载并触发三个场景；`make demo` 在无原始语料时产出 3 份样例报告（合成数据）；三份报告均有引用/拒答示例 | 试用 Skill；确认描述与边界 |

### 阶段三：评测固化与开源发布（Iteration 8）

| 步骤 | 主要活动 | 产物 | 可判定验收 | 需要你 |
|---|---|---|---|---|
| **Iteration 8：全量评测 + CI 门禁 + 开源发布 v0.1** | 评测左移后的全量回归；CI 门禁固化；可选 LLM judge（非必需）；文档/许可/版权/隐私扫描；GitHub 仓库创建、tag v0.1.0、Release；发布迭代记录 | `.github/workflows/ci.yml`（完整门禁）、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`README.md`、`LICENSE`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`CHANGELOG.md`、GitHub Release `v0.1.0` | 全部门禁通过：引用可解析率 100%、编造来源 0、检索 recall@5 ≥ 0.90、拒答 100% 含「素材未覆盖」且不编引用、规则三态一致率 100%、同输入输出逐字节一致、禁用词 0；`git ls-files` 与全历史扫描（含 n-gram 指纹）无原始语料/隐私；`gitleaks` 0 命中；干净 clone + 合成数据可跑通 `make demo`；CI 绿；Git 提交带 ITER 号且日志无个人邮箱/姓名；tag/Release 完整 | **登录 GitHub 授权推送**；确认仓库名/公开/许可证 |

**v0 完成定义（DoD）**：全新克隆 → 设置 `XINSHEN_CORPUS_DIR` → `make demo`（合成数据无需语料）→ 产出 3 份示例报告 + 评测全部通过；用真实语料建索引后可跑真实交割单/教学问答；仓库无原始语料。

**v0.2 候选（本轮不做，防止范围回流）**：OHLCV 行情层复盘与特征计算（含防未来函数）、完整课程/概念图/题库、更多交割单格式适配、向量检索与重排、Web 报告界面、商业历史行情适配器、LLM judge 深化。

---

## 6. 最终产物清单（v0 发布物）

### 你能做什么（面向使用者）

1. `premise-distill review-entries --ledger trades.csv` → 逐笔进场分析报告（A+ 条件核对 + 问题 + 引用 + 缺失信息）；
2. `premise-distill review-history --ledger trades.csv` → 记录层历史复盘报告（带引用与待补项）；
3. `premise-distill teach "IFVG 的入场确认是什么？"` → 带引用/分层标注/拒答的 ICT 教学回答；
4. Claude Code 加载 `skills/premise-trading/SKILL.md` 后，在对话中触发同样三个场景。

### 仓库里有什么（面向开发者/复用者）

- 开源仓库 `DucklingDev/premise-trading-distill`（名称待确认）：代码、Skill、文档、评测、CI、CHANGELOG、迭代记录、ADR、Release；
- `knowledge/source_manifest.json` + 来源审计 + 引用规范；
- `knowledge/rules/`（A+ 检查表/规则 JSON、入场模型、风控/复盘规则、术语）；
- `knowledge/cases/`（3–5 张最小案例卡）、`knowledge/teaching/`（最小教学卡）；
- `src/premise_distill/`：ledger 解析、规则引擎、检索、引用校验、复盘、教学、评测 CLI；
- `evals/`：种子集、黄金集、负例/拒答、结果与报告；
- `docs/`：计划、每次迭代记录、ADR、使用文档、来源规范、外部参考调研与许可。

### v0 不做什么

- 不微调模型、不做实时行情/交易执行、不自动下单、不预测价格、不提供投资建议；
- 不收录原始语料/完整文字稿/Discord 原文/课本全文/个人交割单；
- 不做完整 Web 产品、不做完整课程系统、不做行情层自动复盘（v0.2 起）；
- 不把 Keyshotvv / Trader 温温 / 通用 ICT 口径混入小新神规则。

---

## 7. 参考的 GitHub 成熟项目（采用 / 参考 / 不采用）

> 2026-12-27 核验；星数为当时抓取值。完整逐项记录在 Iteration 0 的 `docs/references/`。

**直接借鉴：**

| 项目 | 借鉴点 | 边界 |
|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) + [agentskills/agentskills](https://github.com/agentskills/agentskills) | `SKILL.md` 规范、触发描述、`references/scripts/assets` 渐进披露 | 不含交易内容；只借格式 |
| [agent-ecosystem/skill-validator](https://github.com/agent-ecosystem/skill-validator) | SKILL 结构/链接/token 占用/跨语言污染检查，CI/pre-commit | 辅助工具，不替代引用审校 |
| [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) | 离线纪律闸门、期货合约规格/仓位（无止损不算手数）、trader-memory-core（成交/MAE-MFE/postmortem）、JSONL 状态 | 美股/周线/波段；无交割单解析、无日内 ICT 逻辑；规则不可当小新神规则 |
| [sudhakarbadugu/trading-rag-mentor](https://github.com/sudhakarbadugu/trading-rag-mentor) | 小语料 RAG、混合检索、golden QA、retrieval recall、严格 grounding/拒答 | 仅借结构；不把其 README 分数当基线 |
| [ALAGENT-HKU/x2strategy](https://github.com/ALAGENT-HKU/x2strategy) | 「文档 → 结构化规格 → 校验 → 报告」的 Skill 形态；`needs_human_review` 标记 | 面向量化论文/回测，不是交易复盘 |
| [LuxAlgo/trade-journal](https://github.com/LuxAlgo/trade-journal) / `lchjie/sj-journal` 等 | 交易日志/P&L/回撤/出金/复盘数据模型 | v0 不做 Web 产品；只借数据模型字段 |

**评测参考（可选）：** [promptfoo](https://github.com/promptfoo/promptfoo)、[ragas](https://github.com/explodinggradients/ragas)、[deepeval](https://github.com/confident-ai/deepeval)、[RAGChecker](https://github.com/amazon-science/RAGChecker)、[ALCE](https://github.com/princeton-nlp/ALCE)（引用正确性评测思路）。
**不采用：** LightRAG、RAGFlow、GraphRAG（对 <1MB 本地语料过重）；NautilusTrader、QuantConnect/Lean（重型回测，v0 不需要）；`joshyattridge/smart-money-concepts` 只可作为行情特征算法参考，**不得进入规则库**。

**空白确认：** GitHub 上没有现成的「小新神 Premise Trading + 券商交割单解析 + A+ 入场分析」项目；本文三个能力的规则来源与评测集必须自建。

---

## 8. 团队与留痕（与 `CLAUDE.md` 一致）

- **每个 Iteration 必须**：1 名 Leader 统筹 + 至少 1 名构建角色 + 1 名独立审校角色（领域审校 + 引用/合规审校）；使用 team agents 协同。
- Leader 在 `docs/iterations/ITER-YYYYMMDD-<slug>.md` 记录：目标、角色分工、输入证据、验收结果、失败/遗留、来源引用。
- 每次提交符合 Conventional Commits 并带 `[ITER-YYYYMMDD-<slug>]`；更新 `CHANGELOG.md`；架构决策写 `docs/adr/`；发布打 tag + GitHub Release。
- 未通过验收的条目不得合入；不得只报「完成」而不报失败/未覆盖。
- 推送前需用户本人登录 GitHub 授权；不使用个人邮箱/凭据入库。

---

## 9. 需要你确认 / 提供

1. **确认本计划**（确认后开始 Iteration 0）。
2. 仓库名默认 `premise-trading-distill`、公开、代码 MIT、文档/知识卡 CC BY 4.0；如需改名/改许可请告知。
3. **样例交割单**（真实脱敏格式优先；没有先按通用 CSV schema 开发）；
4. **首批测试交易/区间**（1–3 笔，用于验收）；
5. **A+ 检查表 v0**（Iteration 2 完成后请你确认；特别是主观项与工程假设）；
6. **GitHub 登录**：Iteration 8 推送前（或你想提前建远程仓库时）请你本人操作授权。
7. 是否要求 v0.2 提前做行情层复盘：如果要，请提供 NQ/ES OHLCV 样例/数据源；否则按本计划 v0.2 再排。

---

## 10. 主要风险与对策

| 风险 | 对策 |
|---|---|
| 语料缺稿（L24、V08、S01–S03）/ASR 误差 | 来源登记标注缺失；引文存疑回查 `.raw.txt`；教学中写「素材未覆盖」；不脑补 |
| A+ 主观、课本归纳与视频原文不一致 | 逐条回源到 XS-V03/V07/V35 等；未核实标 `textbook_synthesis_unverified` 不进判定；主观项标 `needs_human_judgment`；输出条件表不造公式 |
| 只有成交记录、没有行情/止损 | L0 明确降级；`unknown` + `无法判定` + 缺失清单；R 仅在止损存在时算 |
| 交割单格式未知 | 通用 schema + 列名别名 + 合成 fixtures；用户样例后加适配器 |
| 模型记忆/混体系/编造引用 | 规则库只收带引用条目；CI 引用解析 100%；混体系负例；领域+合规双审校 |
| 版权/隐私泄漏 | 公开仓库排除原始语料与个人数据；短引文 + 出处；发布前全历史扫描 |
| 评测太晚/验收模糊 | 评测种子集从 Iteration 0–1 开始；验收写成命令+阈值+证据路径+判定人 |
| 迭代无记录/角色缺失 | `CLAUDE.md` 硬规则 + 迭代模板 + CHANGELOG/CI 检查 |
