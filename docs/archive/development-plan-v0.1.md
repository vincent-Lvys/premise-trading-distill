# 开发计划（v0.1 草案，待用户确认）

- 项目根目录：`/mnt/e/XinShenTrades/premise-trading-distill`
- 日期：2026-12-27
- 状态：**待确认**——用户确认前不写产品代码
- 最高规则：见根目录 `CLAUDE.md`

## 1. 目标与边界

把「小新神trades / ICT 小新神 / Premise Trading（NQ/ES 日内 ICT）」语料蒸馏为开源、可溯源、可复用的分析 Skill / 工具包，交付三个能力：

1. **进场/离场记录分析**：读用户的历史交割单/交易记录，按小新神规则逐笔分析入场问题，判断是否 A+（或信息不足），给出规则命中/未命中、引用与改进项。
2. **历史复盘**：针对用户指定的历史交易/区间，输出可复核的复盘报告；有 OHLCV 数据时做行情层复盘，没有时明确降级为记录层复盘。
3. **ICT 教学**：按小新神体系讲解概念、流程、案例，答案带可定位引用；语料没有的内容明确拒答/标「素材未覆盖」。

**边界：**

- 不做模型微调；采用「语料 → 知识资产 → 本地检索 → Agent Skill + 确定性工具 → 评测」的轻量蒸馏路线（依据 2026-12-27 的外部参考核实报告，无公开项目做「小新神体系 + 交割单解析 + 入场分析」的一体化实现，但各环节有成熟零件可借）。
- 不下单、不接券商执行 API、不预测盘中价、不给投资建议。
- 开源仓库不收录原始视频/完整文字稿/Discord 原文/课本全文/个人交割单；用 `XINSHEN_CORPUS_DIR` 指向用户本地只读语料。
- 所有规则与知识必须有语料引用；无引用条目只能是 `unverified`，不得参与判定。

## 2. 参考的 GitHub 成熟项目（调研结论）

> 调研角色：knowledge-stack-scout / trading-domain-scout / eval-governance-scout（2026-12-27，team agents 并行）。星数为调研时点抓取值，仅供选型参考。详见 `docs/references/`。

| 项目 | 核验信息 | 直接借鉴 | 不照搬 |
|---|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | 官方 Agent Skills 示例库；★ 约 21 万；license 文件未在 GitHub API 标注（README 称示例多为 Apache-2.0）；push 2026-12-22 | `SKILL.md` 的 `name`/`description` 触发写法；`scripts/`、`references/`、`assets/` 渐进披露；research 类示例的「按 ticker 分 agent + 审阅 + 出处 + 非投资建议」结构 | 不含交易/ICT 技能；不复制其示例内容 |
| [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) | ★ 约 1.1 万；MIT；push 2026-12-27；91 skills + 15 workflows | `pre-trade-discipline-gate` 的离线纪律闸门与 JSONL 状态、`futures-position-sizer` 的合约规格与「无止损不算手数」、`trader-memory-core` 的 thesis/成交/MAE-MFE/postmortem、`trade-memory-loop` 工作流、skill 打包与 CI | 偏美股/周线/波段；无交割单文件解析；无 NQ/ES 日内 ICT 逻辑；**不能把它的通用规则当小新神规则** |
| [sudhakarbadugu/trading-rag-mentor](https://github.com/sudhakarbadugu/trading-rag-mentor) | 小语料 RAG 教学项目；★ 0（小众，仅作结构参考）；MIT；push 2026-03-07 | 小语料 chunk（约 800 字符）+ 混合检索 + 重排；`golden_qa.json` + retrieval recall；严格 grounding 提示与拒答；评测脚本结构 | 其 README 存在与代码不一致的描述（如 EnsembleRetriever、分数来源）；只借结构，不把其分数当基线 |
| [LuxAlgo/trade-journal](https://github.com/LuxAlgo/trade-journal) | ★ 约 719；MIT；push 2026-11-30 | 交易日志/P&L 日历/券商同步的数据模型与开源日志产品形态 | 需核实是否含交割单文件解析；不引入其商业/前端负担（v0 不做完整 Web 产品） |
| 其他边界参考：`lchjie/sj-journal`、`xxomega2077xx/sj-journal`（期货日志，MIT，小众）；[joshyattridge/smart-money-concepts](https://github.com/joshyattridge/smart-money-concepts)（Python ICT 指标，★ 约 2,378，MIT，push 2026-04-03）；`nautechsystems/nautilus_trader`、`QuantConnect/Lean`（重型回测框架） | 元数据已核验 | `smart-money-concepts` 仅作为「可选行情特征算法」参考（FVG/OB 等实现）；`sj-journal` 参考期货日志/回撤/出金字段；回测框架只借鉴事件驱动与防未来函数做法 | **不得把 ICT 指标库的算法定义当作小新神规则**；v0 不引入重型回测引擎；小项目不作为成熟依赖 |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) | Agent Skills 规范与文档；★ 约 2.84 万；Apache-2.0；push 2026-11-04 | `SKILL.md` 规范、目录边界、按需加载资源、skill 评测写法 | 只采用规范，不引入其站点内容 |
| [agent-ecosystem/skill-validator](https://github.com/agent-ecosystem/skill-validator) | Agent Skill 校验 CLI；★ 283；MIT；push 2026-11-29 | 结构/链接/token 占用/跨语言污染/内容质量检查；可作为 CI 或 pre-commit 门 | 新兴小项目；作为辅助检查，不替代我们自己的引用/规则审校 |
| [ALAGENT-HKU/x2strategy](https://github.com/ALAGENT-HKU/x2strategy) | 论文→策略规格→代码→回测的 Agent Skill；★ 288；README 标 Apache-2.0；push 2026-06-12 | 「多层结构化抽取 + 证据/需人工复核标记 + AST/结构校验」的形态；对「语料→规则→工具」有直接借鉴 | 面向量化论文与回测，不是交易记录复盘；不照搬其 LLM 抽取作为事实来源 |
| [amazon-science/RAGChecker](https://github.com/amazon-science/RAGChecker) | ★ 约 1,144；Apache-2.0；push 2024-12-13 | 细粒度 RAG 诊断指标（检索/生成/忠实度等）作为评测设计参考 | 较久未更新；仅借鉴指标维度，不直接依赖 |
| [princeton-nlp/ALCE](https://github.com/princeton-nlp/ALCE) | ★ 约 535；MIT；push 2024-10-09 | 「带引用生成」的自动引用正确性评测思路 | 学术基准，不直接运行；我们的引用校验以 source_manifest 为准 |
| [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | ★ 约 2.9 万；MIT；push 2026-12-27 | 提示词/评测用例组织、CI 回归、结果报告 | v0 可用轻量 Python 评测脚本，不强制引入 Node 工具链 |
| [explodinggradients/ragas](https://github.com/explodinggradients/ragas) | ★ 约 1.67 万；Apache-2.0；push 2026-11-14 | RAG 评测指标思路（faithfulness / answer relevance / context relevance 等），作为可选 LLM-judge 评估 | 不把其指标当唯一质量门；核心引用校验用确定性脚本 |
| [confident-ai/deepeval](https://github.com/confident-ai/deepeval) | ★ 约 2.05 万；Apache-2.0；push 2026-12-27 | LLM 评测用例/断言组织方式 | 同上，可选依赖，不强制 |
| [HKUDS/LightRAG](https://github.com/HKUDS/LightRAG)、[infiniflow/ragflow](https://github.com/infiniflow/ragflow) | 大型 RAG 框架（★ 4.1 万 / 9.6 万；MIT / Apache-2.0） | 实体/关系抽取、检索分层、引用元数据设计参考 | 对本项目（<1 MB 文本语料、本地单机）过重；v0 不采用 |
| Keep a Changelog / Conventional Commits / ADR | 规范（非代码仓库） | `CHANGELOG.md` 按版本/类型记录；提交信息带类型与迭代号；架构决策写 `docs/adr/` | — |
| GitHub Actions / pytest / pre-commit | 通用工程实践 | CI 跑确定性测试、引用检查、评测基线；pre-commit 做格式与密钥扫描 | — |

> 其余候选（`sj-journal` 等小型期货日志项目、`GraphRAG`、`DSPy`、`markitdown`/`docling` 等）由调研角色补充评估，结论写入 `docs/references/`；未核验的不进入采用列表。

**调研确认的空白**：GitHub 上**没有**「小新神 Premise Trading / ICT A+ 评分 + 券商交割单解析 + 历史复盘」的现成项目。本地 `refs_review_20261227` 已核实六个仓库均无此能力。因此我们的差异化在于：**小新神语料规则库 + 引用可溯源 + 交割单/复盘/教学三工作流**。

## 3. 总体架构与数据流

```text
只读语料（/mnt/e/XinShenTrades）                 公开仓库（不含原始语料）
  ├─ 课本 13 文件（73,932 字符）                    ┌─ knowledge/ 知识资产（带引用）
  ├─ 修复版文字稿 65 份（4,137 个时间码段）           ├─ src/ 工具与工作流
  ├─ Discord 去重 18,799 条                         ├─ skills/premise-trading/ SKILL.md
  └─ Notion 26 页（99,892 字符）                    ├─ evals/ 黄金集与评测
            │                                      └─ docs/ 计划/迭代/ADR/来源
            ▼
  来源登记 source_manifest.json（ID/路径/哈希/敏感级/引用格式）
            ▼
  知识抽取：术语 → 规则（A+ 检查表/入场模型/风控/复盘）→ 案例 → 课程/概念图
            ▼
  本地索引（SQLite FTS5 / BM25；可选向量）——每个 chunk 带 source_id + locator + quote
            ▼
  三个工作流：
    entry_review（交割单解析 → 标准化 → 规则对照 → 报告）
    history_review（记录 + 可选 OHLCV → 时间线/检查表 → 报告）
    teach（检索 → 回答 + 引用 / 课程 / 测验；未覆盖则拒答）
            ▼
  evals（引用有效性、检索召回、拒答、规则一致性）→ CI → 发布
```

**关键设计原则：**

- **规则层与计算层分离**：A+ 检查项、入场模型条件、时间窗口、风控规则都只来自语料，存为带 `citations[]` 的 JSON/YAML；确定性代码只做字段计算与规则匹配，不内置模型记忆。
- **A+ 不是固定公式**：《课本》§5.5 原文说分级是「对条件数量的主观评估，不是固定公式」。系统输出「条件核对表 + 可验证的命中/未命中/无法验证 + 建议档位」，而不是伪造一个隐藏权重分数；最终由用户确认。
- **信息不足就降级**：只有成交记录、没有止损/计划/行情时，只能做记录层检查，输出「无法判定」并列出需要补充的证据；不得反推盘中价或止损（依据 TradesViz「Never infer an intratrade price, a stop, or whether I followed a rule」）。
- **无未来函数**：若做行情层复盘/回测，信号只用当时已收盘的 bar；成交用下一根可成交 bar；测试 `bars[:-k]` 截断漂移；不把事后走势当入场依据。

## 4. 开发步骤、每步产物与验收

> 每个 Iteration 都必须按 `CLAUDE.md` §3 执行：**Leader 统筹 + 多角色 team agents + 独立审校 + 迭代记录 + CHANGELOG + git commit**。

| 步骤 | 目标与主要活动 | 产物（路径） | 验收标准 | 用户参与 |
|---|---|---|---|---|
| **Iteration 0：项目骨架与团队** | 初始化 Git、许可证、目录、CI 骨架；把开发角色落为 `.claude/agents/`；建立迭代/ADR/来源模板；确认 `docs/references/` 调研记录 | `.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml`、`.github/workflows/ci.yml`、`.claude/agents/*.md`、`docs/iterations/ITER-20261227-00-bootstrap.md`、`docs/adr/ADR-0001-*.md` | `git status` 干净；CI 空跑通过；无原始语料被跟踪；团队角色文件齐全 | 确认 plan；提供 GitHub 推送登录（稍后） |
| **Iteration 1：来源登记与语料审计** | 只读扫描语料；生成稳定 Source ID、路径、哈希、敏感级、引用格式；核对 65 份文字稿 / 4,137 段时间码 / 课本 13 文件 / 18,799 条 Discord / 26 页 Notion；标出缺失（L24、V08、S01–S03） | `knowledge/source_manifest.json`、`docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`、`scripts/audit_corpus.py`、`tests/test_source_manifest.py` | 所有源可解析；审计数字可复现；语料未被写入；缺稿与 ASR 风险有说明 | 无 |
| **Iteration 2：规则手册 v0（A+ / 入场模型）** | 从课本第五、十一、三、四章提取：A+ 特征、低质量清单、IFVG/CISD、三确认、时间窗口、HTF/DOL/PDA、风控与止损；逐条附引用与原文短句；标注「语料定义」vs「待确认工程假设」 | `knowledge/rules/a-plus-checklist.md`、`knowledge/rules/a-plus-rubric.json`、`knowledge/rules/entry-models.md`、`knowledge/rules/risk-and-review.md`、`knowledge/terminology.md` | 100% 规则条目有 `citations[]`；无引用条目进 `unverified`；三条入场模型、A+ 特征、低质量清单全覆盖；领域审校通过 | **需要你确认 A+ 检查表 v0**（尤其工程假设与阈值） |
| **Iteration 3：案例库与课程/概念图** | 从第九章实盘案例与 V01/V02/V03/V05/V07/V35/V36–V43 等建案例卡；从课本目录 + 视频主题建概念图、课程大纲、题库；缺稿不脑补 | `knowledge/cases/*.md`、`knowledge/curriculum/ict-curriculum.md`、`knowledge/curriculum/concept-graph.json`、`knowledge/curriculum/quiz-bank.json`、`docs/sources/coverage-report.md` | 每个案例有来源与时间码；每个课程概念可回溯；缺稿/未覆盖清单明确；未混入 Keyshotvv/温温 | 可选：审阅课程大纲顺序 |
| **Iteration 4：本地检索与引用校验** | 切片（文字稿按时间码段、课本按小节、Discord 按消息、Notion 按页）；SQLite FTS5/BM25 基线 + 可选向量；返回精确 locator + quote；引用存在性校验 | `src/premise_distill/retrieval/`、`scripts/build_index.py`、`docs/sources/chunk-schema.md`、`tests/test_retrieval_citations.py`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`docs/evals/retrieval-baseline.md` | 每条检索结果可解析到真实来源；引用格式检查 100% 通过；negative query 不返回编造来源；基线 recall@k 记录在案 | 无 |
| **Iteration 5：交割单解析 + 进场分析** | 解析 CSV/XLSX（列名别名、去重、flush-to-flat、部分出场、反手、FIFO、费用）；可选用户止损/计划字段；按 A+ 检查表 + 检索证据生成逐笔分析；报告 JSON + Markdown；不反推缺失字段 | `src/premise_distill/ledger/`、`src/premise_distill/review/entry_review.py`、`templates/entry-review.md`、`tests/fixtures/`（合成/脱敏样本）、`tests/test_ledger_*.py`、`docs/usage/entry-review.md` | 合成样例覆盖 partial exit/reversal/多 fill/缺止损；无止损时 R 留空；同一输入可重复；每条判定有规则 ID + 引用；无投资建议措辞 | **需要样例交割单**（真实脱敏格式）以适配；首批测试记录 |
| **Iteration 6：历史复盘** | 记录层复盘（无行情）；可选 OHLCV 适配（CSV 优先，字段/时区校验）；按小新神框架输出时间线、规则对照、做对/做错/待确认、下次检查表；防未来函数测试 | `src/premise_distill/review/history_review.py`、`src/premise_distill/marketdata/`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md` | 无数据时明确降级说明；有数据时不使用未来 bar；缺少规则依据的特征标 `engineering_assumption`；报告结构与课本 §10 复盘最低要求一致 | **需要历史行情样例/数据源**（CSV/Parquet 接口先行）；测试区间 |
| **Iteration 7：ICT 教学 + Skill 封装** | 取证式教学回答、课程/概念卡/测验；拒答与「素材未覆盖」；`SKILL.md`（三个能力触发与边界）；渐进披露 references/scripts；安装脚本 | `src/premise_distill/tutor/`、`skills/premise-trading/SKILL.md`、`skills/premise-trading/references/`、`skills/premise-trading/scripts/`、`scripts/install_skill.py`、`docs/usage/teach.md` | 教学回答 100% 带引用；超纲问题标未覆盖；Skill 可在 Claude Code 加载并触发三个场景；输出区分语料原文/转述/外部知识 | 试用 Skill；确认描述与边界 |
| **Iteration 8：评测、黄金集与 CI 质量门** | 建三能力黄金集（教学 QA、入场判定用例、复盘报告检查、负例/拒答）；确定性测试 + 可选 LLM judge；CI 一键运行；生成评测报告 | `evals/golden_qa.json`、`evals/entry_review_cases.jsonl`、`evals/negative_cases.jsonl`、`evals/run_all.py`、`docs/evals/eval-report-v0.1.md`、`.github/workflows/ci.yml` | 引用有效率 100%；无编造 Source ID；negative 拒答率达标；同一输入结果一致；CI 通过；失败项不隐藏 | 审阅评测报告 |
| **Iteration 9：开源发布 v0.1** | 文档（README/使用/贡献/安全）、许可与版权审查、脱敏扫描、GitHub 仓库创建与推送、tag/Release、首个公开版本；迭代记录归档 | `README.md`、`LICENSE`、`CONTRIBUTING.md`、`SECURITY.md`、`CHANGELOG.md`、`docs/` 全套、GitHub Release `v0.1.0`、`docs/iterations/ITER-*-release.md` | 全新克隆可按文档运行（用户自备语料）；仓库无原始语料/隐私/密钥；许可证与引用边界清楚；Release 说明完整；Git 历史可追溯每次迭代 | **需要你登录 GitHub 授权推送**；确认仓库名/公开设置 |

**v0.2 候选（确认后再排期，不在本次范围）**：真实数据源适配器（视许可）、图表/截图标注、Web 报告界面、多语言、更多券商交割单格式、LLM 裁判接入。

## 5. 最终产物清单（v0.1）

1. **开源仓库**：`DucklingDev/premise-trading-distill`（名称待确认），带许可证、README、贡献指南、安全政策、CHANGELOG、每次迭代记录、ADR、Git 历史与 `v0.1.0` Release。
2. **Agent Skill**：`skills/premise-trading/SKILL.md` + `references/` + `scripts/` + `assets/`，支持三个入口：
   - 进场记录分析（A+ 条件核对 + 问题诊断）；
   - 历史复盘（记录层 / 可行情层）；
   - ICT 教学（带引用、拒答机制）。
3. **可溯源知识包**：来源登记 `source_manifest.json`；术语表；A+ 检查表与规则 JSON；入场模型与低质量清单；风控/复盘规则；案例库；课程大纲/概念图/题库；覆盖率报告。
4. **确定性工具**：交割单解析与交易段归并；规则引擎（规则 ID → 命中/未命中/未知 + 引用）；历史复盘报告生成；检索与引用校验；索引构建；评测脚本；Skill 安装脚本。
5. **评测资产**：`evals/` 黄金集（教学 QA、入场案例、负例/拒答）、检索基线、评测报告、CI。
6. **文档**：开发计划、每次迭代记录、ADR、使用文档、来源与引用规范、外部参考调研与许可记录。

## 6. 每次迭代如何留痕（严格落实）

- Leader 在 `docs/iterations/ITER-YYYYMMDD-<slug>.md` 写明：目标、范围外、角色分配、输入证据、验收标准、结果、失败/遗留、来源引用。
- 多角色 team agents 协同；至少 1 名未参与实现的独立审校；领域审校 + 引用/合规审校双签（应用类迭代）。
- 每次提交：`<type>(<scope>): <summary> [ITER-YYYYMMDD-<slug>]`；更新 `CHANGELOG.md`；架构变更写 `docs/adr/ADR-*.md`；发布迭代打 tag + GitHub Release。
- 每次迭代汇报给用户：产物路径、测试/评测结果、未解决项、需用户确认项；不得只报「完成」。

## 7. 需要用户提供 / 确认的事项

1. **本计划确认**（确认后开始 Iteration 0）。
2. **样例交割单**：至少 1 份真实脱敏导出（或至少列名与几行示例），用于确定解析器优先级与字段映射；没有则 v0 先按通用 CSV schema + 合成样例开发。
3. **历史行情**：若有 NQ/ES OHLCV（CSV/Parquet，1m/5m/15m 等）请提供样例或路径；没有则 v0 行情层复盘只做接口与合成测试，实际复盘先用「记录层」。
4. **首批复盘对象**：1–3 笔历史交易或 1–2 个历史区间，用于验收。
5. **A+ 检查表 v0**：Iteration 2 完成后请你确认哪些工程假设可以接受。
6. **GitHub**：推送/建仓库时请你本人在浏览器/终端完成登录授权；仓库名、公开/私有、许可证选择请你确认（默认公开、代码 MIT、文档 CC BY 4.0）。
7. **是否把参考项目中的代码片段纳入**：默认不复制，只借鉴思路；如要复用必须记录来源与许可。

## 8. 风险与对策

| 风险 | 对策 |
|---|---|
| 语料缺稿（L24、V08、S01–S03）或 ASR 误差 | 来源登记标注缺失；引文存疑比对 `.raw.txt`/原稿；教学中明确「素材未覆盖」；不脑补 |
| A+ 是主观评估，无固定公式 | 输出条件核对表 + 引用 + 无法验证项；不造加权分；让用户确认检查表；区分过程分与盈亏 |
| 交割单格式未知、字段缺失 | 先建通用 schema + 别名映射 + 合成测试；用户提供样例后追加适配；缺字段留空/未知 |
| 没有行情数据导致复盘浅 | 明确记录层/行情层两种模式；不假装看到盘面；行情接口可选、可插拔 |
| LLM 编造引用/混入其他体系 | 规则库只收有引用的条目；输出过引用校验；负面清单测试；领域审校 + 合规审校 |
| 泄露版权/隐私 | 公开仓库排除原始语料与个人数据；短引文 + 出处；发布前扫描；用户数据仅本地 |
| 迭代无记录/角色缺失 | CLAUDE.md 硬性规则 + 迭代记录模板 + CI 检查 CHANGELOG/迭代文件 |
