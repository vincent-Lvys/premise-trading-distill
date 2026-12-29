# 开发计划 v0.5（已确认；v0.4 的 Iteration 0–9 已完成并发布 v0.1.0，本版增补 v0.2 迭代：历史复盘 L2）

- 项目根目录：`/mnt/e/XinShenTrades/premise-trading-distill`
- 更新日期：2026-12-29（v0.4 正文 2026-12-27 定稿、2026-12-28 用户确认；v0.5 于 2026-12-29 按用户指示增补 v0.2 历史复盘 L2 迭代）
- 状态：**已确认**（v0.4 由用户 2026-12-28 回复「开始吧」确认，Iteration 0–9 已全部完成并发布 v0.1.0；v0.5 由用户 2026-12-29 回复「需要，我做新神的蒸馏也是为了帮我做历史复盘」确认，启动 Iteration 10 历史复盘 L2）
- 最高规则：根目录 `CLAUDE.md`
- 上一版：`docs/archive/development-plan-v0.3.md`（保留备查）；v0.4 全文见 Git 历史（提交 `6ee2dcf` 及之前）
- 确认与更正记录（2026-12-29）：
  - 用户 2026-12-29 回复「需要，我做新神的蒸馏也是为了帮我做历史复盘」，确认启动 v0.2 首个迭代 **Iteration 10：历史复盘 L2（读取本地 OHLCV 行情）**；此前用户已提供本地 NQ/ES 1 分钟行情 CSV 样例（列 `ts_event,open,high,low,close,volume`，UTC，`ts_event` 为 1m bar 起始时间；未复权连续合约，含 CME 维护时段缺口），供本迭代冻结适配器格式与口径。行情原始文件不入库，仓库只用合成 fixtures。
  - 本版只增补 Iteration 10 的范围、产物与验收口径，并同步 §5/§9/§10；产品定义、信息级别、A+ 口径、清洗工序与 Iteration 0–9 范围不变。需求细节与冻结 AC 由需求/产品角色在 `docs/requirements/REQ-20261229-10-history-review-l2.md` 撰写。
- 确认与更正记录（2026-12-28）：
  - 用户 2026-12-28 回复「开始吧」，确认本计划 v0.4 并指示开始 Iteration 0。
  - **GitHub 账号更正**：原候选 `DucklingDev`（ID `20486596`）系前序会话按本机 `Chrome` 浏览记录推测，**作废**；2026-12-28 以 `gh auth status` 与用户确认为准，实际登录账号为 `vincent-Lvys`（ID `42958499`），远程仓库 `vincent-Lvys/premise-trading-distill`（`public`，默认分支 `main`）；旧候选 `DucklingDev` 非本项目账号。提交身份使用 GitHub noreply 地址。
- 本版变更（2026-12-27，用户问「需求、开发和测试角色呢？还有就是github账号不需要提供么？」后；其中 GitHub 账号结论已按 2026-12-28 实际授权结果更正）：
  - 补齐并明确团队角色：**需求/产品**（写 `docs/requirements/REQ-*.md` 与冻结可判定 AC；不实现、不终验；无代码迭代由 Leader 之外的非实现者 agent 担任）、**开发/构建角色**（知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师；自测仅作 smoke）、**测试/QA 工程师**（独立于开发，按冻结 AC 写测试计划/独立执行/留原始日志/出测试报告，不改 `src/` 或知识资产）、**Leader**（统筹 + 按 AC 终验，不写实现、不写 AC、不代签 QA/审校）、**独立审校**（领域审校 + 引用/合规审校）、**发布/运维**；
  - 明确每迭代最小团队配置与计数口径（主会话 Leader 计 1 个 agent；代码/知识/发布迭代 = Leader + 需求/产品 + ≥1 构建角色 + 独立测试/QA + 独立审校，至少 5 个不同 agent = 主会话 Leader + 至少 4 个不同子 agent；规划/调研等无代码迭代可裁 QA 并记明理由，AC 由 Leader 之外的非实现者（需求/产品）撰写并冻结，下限 Leader + 需求/产品 + 独立审校，至少 3 个不同 agent = 主会话 Leader + 至少 2 个不同子 agent）与标准步骤（需求与 AC 冻结 → 实现与自测 → 独立 QA 测试 → 独立审校 → Leader 逐条 AC 验收签字）；
  - GitHub 账号与仓库（2026-12-28 更正后口径）：登录账号 `vincent-Lvys`（ID `42958499`），仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`），代码 MIT、文档/知识卡 CC BY 4.0，已确认；旧候选 `DucklingDev`（ID `20486596`）作废；不需要用户提供密码/Token/Cookie；推送由用户本人登录授权；提交使用 GitHub noreply 地址；
  - 同步更新 `CLAUDE.md` §2.4/§3/§4/§5/§7、计划头部/§4/§4.1/§5/§6/§8/§9/§10，新增 `docs/requirements/`（含 REQ-20261227-03）与 `docs/testing/` 目录规划；产品范围与清洗工序不变，Iteration 0 补充角色清单/需求测试目录/验收，§10 新增风险行；
  - 首轮独立审校（2026-12-27，`role-github-reviewer`）后修订：更正 GitHub 账号证据表述；明确「无代码迭代 AC 由 Leader 之外的非实现者 agent 撰写并冻结」；清理 §2.4 旧角色表述；修正变更记录与 §4.1 门禁 5 判定人（改为「Leader + 独立审校（复核检索/评测工程师产出的消融结果）」）；补计数口径、计划确认前留痕规则、审校产物路径与目录节选说明；计划 §4 S3 与 §5 表头/§8 补「1 人独立审校分两次留痕」与「Leader 写规划/规则/迭代记录例外」；§4.1 补角色对应说明。
- v0.3 已吸收的清洗评审意见仍有效（S1 独立工序、7 条清洗门禁、Iteration 2 最小 FTS5 消融）。
- v0.2 已吸收的三个评审角色意见仍有效（v0 最小闭环、评测左移、L0/L1/L2、A+ 主观口径、可判定验收）。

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
| **L2 记录 + OHLCV**（v0.2 / Iteration 10 开放） | 记录 + 行情 CSV（时区、合约规格校验；Parquet 视依赖而定，用户已提供 NQ/ES 1m CSV 样例） | 可按语料定义计算部分行情特征（算法标 `engineering_implementation`）；仍须用 V35 等已知案例验证并防未来函数 | 语料未定义的指标/阈值；主观项（「位移强、快、连续」「流畅」）仍标 `needs_human_judgment` |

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
S0 来源登记/审计 → S1 语料清洗/规范化（新增） → S2 知识抽取 → S3 引用核验/覆盖
→ S4 本地检索 → S5 工作流/Skill → S6 评测/发布
```

| 工序 | 做什么 | 产物 | 硬性要求 |
|---|---|---|---|
| **S0 来源登记** | 只读扫描语料；稳定 Source ID、路径、哈希、敏感级、引用格式；标注缺稿（L24、V08、S01–S03）与 ASR 风险 | `knowledge/source_manifest.json`、`docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`、`scripts/audit_corpus.py` | 不改语料；所有源可定位；公开仓库不含原文 |
| **S1 语料清洗（新增）** | 复用已做的 v6 术语修复与去重；做解析/规范化/页眉页脚清理/低信息标记/结构化切片/上下文头/FTS 中文预处理；**引用层（raw）与检索层（index）分离**；排除项留档 | `src/premise_distill/cleaning/`、`scripts/clean_corpus.py`、`config/cleaning.yaml`、`docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、`docs/sources/chunk-schema.md`、`docs/references/data-cleaning-practices.md`、`tests/test_cleaning.py`、`data/cleaned/`（本地，gitignored） | 确定性可复现；不改原句/不用 LLM 改写；每个 chunk 带 `source_id + locator + raw_hash`；输入单元 100% 有去处；不改原始语料；公开仓库只有脚本/规范/聚合统计/合成 fixtures |
| **S2 知识抽取** | 术语、规则（A+ / 入场模型 / 风控 / 复盘）、案例卡、最小教学卡 | `knowledge/terminology.md`、`knowledge/rules/*.md|json`、`knowledge/cases/*.md`、`knowledge/teaching/*.md` | 每条带 `citations[]`；未核实条目进 `unverified` |
| **S3 核验与覆盖** | 引用可匹配、回源核对、体系隔离检查、缺口清单 | `docs/sources/coverage-report.md`、`docs/reviews/rule-review-v0.md` | 领域审校 + 引用/合规审校双签（1 人完成时两项检查分别留痕，见 §8）；驳回=0 才可合入 |
| **S4 检索** | 索引清洗后的 chunks：SQLite FTS5/BM25 基线（中文 trigram + 1–2 字术语别名），可选向量；引用解析器 | `src/premise_distill/retrieval/`、`scripts/build_index.py`、`src/premise_distill/citations.py`、`docs/evals/retrieval-baseline.md`、`data/index.sqlite`（gitignored） | 每 chunk 带 `source_id + locator + quote`；引用 100% 可解析；检索必须可跑在清洗层上 |
| **S5 工作流/Skill** | 交割单解析、规则引擎、报告渲染、教学检索、`SKILL.md` 封装 | `src/premise_distill/{ledger,review,tutor}/`、`skills/premise-trading/`、`templates/`、`scripts/install_skill.py` | 数字由代码算；每条结论有规则 ID/引用；不下单 |
| **S6 评测/发布** | 种子评测集 → 全量回归 → CI 门禁 → GitHub 发布 | `evals/`、`docs/evals/`、`.github/workflows/ci.yml`、`CHANGELOG.md`、GitHub Release | 门禁阈值硬判定；全新 clone（无原始语料）可跑合成测试 |

### 4.1 语料清洗方案 v0（本次新增）

**依据（2026-12-27 核验的一手资料；详见 `docs/references/data-cleaning-practices.md`）：**
成熟数据项目通常按「解析/读取 → 规范化 → 过滤 → 去重 →（RAG）切片/元数据/上下文 → 索引」组织：Data-Juicer 把算子分为 formatter / mapper / filter / deduplicator 等 8 类（`text_formatter`、`whitespace_normalization_mapper`、`fix_unicode_mapper`、`text_chunk_mapper`、`text_length_filter`、`document_deduplicator`、`document_minhash_deduplicator` 等）；NeMo Curator 的顺序是「Quality Filtering → Content Cleaning（UnicodeReformatter、NewlineNormalizer）→ Deduplication（Exact MD5/SHA-256、Fuzzy、Semantic）」；datatrove 的 FineWeb 管线是「Reader → URL/Language/Repetition/Quality 过滤（每步 `exclusion_writer` 留档）→ MinHash 去重 → PIIFormatter」；Databricks 的 RAG 管线强调 raw 数据保留、metadata 四类、按结构切片（fixed-size「rarely works for production-grade applications」）。**但并非所有步骤都适用于本项目**：
- 本项目是 **约 110 万字符（约 3MB UTF-8，不含视频）的私有中文小语料 + 本地 RAG**，不是 15T token 预训练；不引入 Ray/GPU MinHash、困惑度、fastText 语言过滤、FineWeb-Edu 分类器等重型步骤。
- **去重不是越多越好**：FineWeb 论文 §3.4 的消融显示，全局（96 快照）MinHash 去重把最老快照删掉「as much as 90%」，留下的 10% 反而「of worse quality than the 90% of data that was removed」；改为按快照独立去重后性能追平 RefinedWeb，作者认为收益主要来自超大重复簇，小簇去重「can harm performance」。因此本项目**不做跨源全局语义去重**；已有精确去重继续用，跨源互证（课本 vs 文字稿 vs Notion vs Discord）保留并靠元数据/证据分级排序。
- **引用安全优先**：Anthropic Contextual Retrieval 的「给 chunk 前置上下文」对检索有效（其公开结果：contextual embeddings + BM25 把 top-20 检索失败率降低 49%，加 rerank 降低 67%），但上下文必须是确定性的元数据头（来源/标题/章节/时间码），**v0 不用 LLM 生成/改写文本**；`quote` 只能取 canonical 原始层精确子串，规范化后的文字只用于检索（`text_index`），否则无法回查原文。

**分层与数据流（原始语料只读）：**

```text
L0 原始只读语料 /mnt/e/XinShenTrades/**（不得修改）
   ↓ 只读复用
L1 已修复层：transcripts_fixed v6（术语/同音/繁简/卡带折叠）+ dedupe（Discord 18,799 条）+ terminology
   ↓ S1 确定性清洗脚本（无网络、无 LLM改写）
L2 派生层 data/cleaned/（本地，.gitignore，不提交）：
   segments / chunks / excluded.jsonl / manifest.json（含 source_id, locator, raw_hash, flags）
   ↓ S4
检索索引 data/index.sqlite（本地，.gitignore）
公开仓库只提交：清洗脚本、规范、聚合统计报告、合成 fixtures（不含原文/清洗后全文）
```

**清洗管道阶段与 v0 做法：**

| 阶段 | 借鉴的一般做法 | 本项目 v0 做法 |
|---|---|---|
| 1. 读取/formatter | 统一 Document（text/id/metadata）；按源解析 | 每个来源一个 parser：文字稿（md 时间码块）、课本（Markdown 章节）、Notion（Markdown 页）、Discord（JSONL 消息）、X/其他（JSONL/JSON）；原始文件哈希登记 |
| 2. 规范化 | 修 Unicode/换行/空白/HTML | 编码与换行统一、去 BOM/零宽/控制符、HTML entity 解码、NFKC/全半角、空白折叠——**只作用于 `text_index`**；`text_raw` 保持原文；不做繁简转换（v6 已在文字稿层做过并留 log） |
| 3. 过滤/标记 | 长度/重复/模板/低信息过滤；排除项写 exclusion 文件 | **全部为确定性规则，阈值/关键词/正则写入 `config/cleaning.yaml` 并配单测**：固定页眉/页脚（文字稿 3 行、Notion 页面头与页脚）、纯 emoji/纯 URL/纯 @/bot 命令、`len(text) < min_chars`、`chitchat_patterns` 命中的闲聊/抽奖/试音：打 flag 并从索引排除，**不静默删除**——写 `data/cleaned/excluded.jsonl`（locator + reason），原文仍在派生层可回查；规则不能确定的只打 flag 不排除 |
| 4. 去重 | 精确（MD5/SHA/Bloom）→ 近似（MinHash/SimHash）→ 语义（embedding） | 复用现有：4 对 V/L 同场以 L 为正本、V 标 `duplicate_of`（26,792 字/4.8%，作异文保留）；Discord 用 `discord_xinshen_dedup.jsonl` 18,799 条（上游被移出 4,022 条在 `discord_removed.jsonl` 可回查）；**不做跨源语义去重、不引入新的 MinHash/SimHash 近似去重**（留 v0.2） |
| 5. 切片/chunk | 按段落/标题/结构切；避免纯固定长度；chunk 数百 token；保留 metadata | 文字稿：一个 `[hh:mm:ss]` 块 = 原子 `segment`（约 135 字中位），相邻最多 `max_segments_per_chunk` 段（配置默认 3）合成检索 `chunk`（目标 400–900 字符，硬上限 `max_chunk_chars` 默认 1200），不跨文件、不跨超长间隔；locator 记起止时间码 + 段内字符 offset；课本/Notion：按 H2/H3 小节切，保留标题路径 + 行号范围；Discord：一条消息 = 一个单元；每个 chunk 带 `source_id, locator, raw_hash, flags` |
| 6. 上下文/metadata | chunk 前加来源/章节等上下文；metadata 用于过滤 | 确定性上下文头（`【来源 XS-V07｜标题…｜章节/时间…】`）前置到检索文本；metadata：`doc_origin`（本人/第三方手册）、`speaker`、`date`、`timezone`、`asr_risk`、`quote_outdated` 等；不把上下文头算进 `quote` |
| 7. 索引预处理 | 词法 BM25 + 向量/重排 | SQLite FTS5 `trigram`（本机 SQLite 3.45.1 实测支持中文 ≥3 字查询）；对 1–2 字术语（NQ、ES、OB 等）与别名（Micro/Macro Time、SSMT/SMT、Kill Zone 等）建别名表/查询扩展；v0 可选向量，先 BM25 |

**各来源清洗细则（基于 2026-12-27 只读审计；数字待 Iteration 1/2 脚本复核后固化）：**

| 来源 | 输入（只读） | 清洗动作 | 切片/locator | 风险与特别处理 |
|---|---|---|---|---|
| **视频文字稿** | `distill_20261226/transcripts_fixed/*.md`（65 份；4,137 个时间码段；段文本 553,646 字符；缺 L24/V08/S01–S03） | 复用 v6 术语修复（2,195 条变更在 `repair_log.jsonl`；只改词、时间码/段序未动）；跳过每份开头固定头（标题 + 2 行说明，共 3 行非时间码行；不入索引，进 metadata）；**不补标点、不删口语、不改写**；打 flags：`asr_risk`（来自 repair_log/NOT_FIXED）、`no_punct`≈94.4% 段、`filler_heavy`（初步统计「这个」15.1/千字、「就是」12.3、「然后」6.1 等）、`chitchat`（抽奖/弹幕/试音，按配置词表匹配）、`duplicate_of`；4 对 V/L 索引只收 L，V 作异文 | 原子段=`[hh:mm:ss]` 块；检索 chunk 合并最多 3 段；locator=`{key}.md [hh:mm:ss–hh:mm:ss] @char:start–end`；quote 取段内原文子串 + 段内 offset | 无标点导致句级定位只能按段/字符 offset；ASR 语义级乱句保留并标 `asr_risk`；不能把 `text_index` 的规范化文本当 quote；`Micro`（口语）与 `Macro Time`（书面）按来源保留 |
| **课本** | `教学资料/课本/*.md`（13 份，73,932 字；141 条 `**出处**`） | 按 H2/H3 切节；`**出处**` 绑定到所属小节；保留 390/390 条 `XS-V## @ hh:mm:ss` 引用校验；标 `doc_origin: textbook_synthesis`；课本中 27 条直接引语仍是旧稿 → 标 `quote_outdated`，未经回查不可直接当 `quote` | 小节 = 单元；locator=`05_第五章_入场模型与A+分级.md §5.5 L104-L148`（file + 标题路径 + 起止行号）；标题层级保留在 metadata | 课本是编者整理稿：回源未核实的标 `textbook_synthesis_unverified`，不进判定；不能把课本归纳当小新神原话 |
| **Notion** | `other_platforms_20261226/notion/*.md`（26 页，99,892 字） | 每页 3 行元数据头（page id/链接/app 链接）→ metadata；页脚/导航/CTA/重复行（审计：18 页页脚、87 条 ≥20 字重复行、85 行 emoji、207 行链接、41 图、31 个 `‣` 页链）做 boilerplate 清理或标 `unresolved_link`；按 H2/H3 切片；标 `doc_origin`（Prop Firm 手册 FundedNext/IQ/Vest 属第三方运营规则，不算小新神交易规则） | 小节 = 单元；locator=`13 - 交易模型——IFVG入场模型.md §{heading_path} Lx-Ly`（文件名 + 标题路径 + 行号；页 id 入 metadata） | Notion 是书面权威文本，优先于 ASR；书面 `Macro Time` 与口语 `Micro` 同义（`terminology.md`），不混写；第三方手册不得进 `knowledge/rules/` |
| **Discord** | `distill_20261226/dedupe/discord_xinshen_dedup.jsonl`（18,799 条；4,022 条被移出属上游去重，在 `discord_removed.jsonl`） | 用去重版；一条消息=单元；`text_raw=content`，`text_index=content_clean` 再去 Markdown/提及/自定义 emoji 占位；`quote/reply_to` 上下文（3,505/3,531）并入 metadata 供核对；纯符号/纯 URL/<5 字（初步审计 69 条纯符号、55 条纯 URL、2,361 条 <5 字）按配置标 `low_info` 不入索引；频道分类（规则/公告/Q&A/闲聊）；**PII 扫描**（业务邮箱、他人昵称在 `channel_name` 等；公开产物脱敏）；`questions/baike` 单独存放，不当本人原话 | 消息 = 单元；locator=`XS-Discord @ <message_id>`（可加 `@char:start–end`）；消息时间/频道入 metadata | 只当小新神本人发言；`content_clean` 删掉了提及/表情但保留正文；被移出 4,022 条在 `discord_removed.jsonl` 可回查；不得把其他成员昵称/邮箱写入公开物 |
| **X / B站 / 小红书 / About** | `other_platforms_20261226/`（X 8 条；B站动态 12 条、`text=null`；小红书 24 行仅标题/链接；官网 about） | X 8 条逐条正文，仅作补充索引；B站动态 `text=null` 仅登记时间/标题，**不建索引**；小红书只保留标题+链接元数据，**不猜正文、不建正文索引**；`xsec_token` 等不公开；About 仅作背景 | X：`平台 + tweet_id`；B站/小红书：登记表（locator=`平台 + 条目 id/日期`），不入检索 | 覆盖率低：X 仅 8 条、小红书正文缺失；这些来源只能补充，不可作为规则主证据 |
| **外部参考** | `refs_review_20261227/`、`docs/references/` | 不属于小新神语料，**不进入清洗/索引/规则库**；只做调研记录与许可说明 | — | 防止通用 ICT/参考项目口径混入 |

**引用层与检索层分离（硬规则）：**

- `text_raw`（canonical）：文字稿取 `transcripts_fixed/{KEY}.md` 时间码块原文（可凭 `repair_log.jsonl` 回退到原稿）；课本/Notion 取源 md；Discord 取 `content`（并记录是否用 `content_clean`）。**`quote` 必须是 `text_raw` 的精确子串**，仅允许空白/零宽字符的匹配归一化（匹配键另存，不改引文字符）。`locator` 必须唯一可定位：文字稿=`{key}.md [hh:mm:ss–hh:mm:ss] @char:start–end`（时间码精度 1 秒，offset 为段内字符起止；跨段/跨块引文拆成多条 `Citation`）；课本/Notion=`文件名 §标题路径 Lx-Ly`；Discord=`XS-Discord @ <message_id> @char:start–end`（跨消息/引用他人话语不得拼成一条 quote，reply/quote 上下文另存并标明 `context_quote`）。
- `text_index`：规范化、去页眉页脚、占位符化后的检索文本，专门用于 BM25/向量；**永远不作为引文来源**。
- 不做 LLM 改写/翻译/补标点/润色；不把 ASR 模糊句补成通顺句；`quote_outdated` 条目在回查修复前**禁止**作为 `quote`；`quote` 长度与公开仓库的引文预算由发布合规脚本检查。
- 跨多段的引文 → 多条 `Citation`，不得拼接成伪连续引文；引用校验器（`src/premise_distill/citations.py`，Iteration 4 实现，Iteration 2 先交规范与种子测试）按上述 locator 与 canonical 层做精确匹配。

**清洗质量门禁（命令 + 阈值 + 证据路径 + 判定人；任一门禁未过不得合入）：**

| # | 门禁 | 命令 | 阈值 | 证据路径 | 判定人 |
|---|---|---|---|---|---|
| 1 | 确定性 & 原始只读 | `pytest tests/test_cleaning.py -k deterministic`；`python scripts/verify_cleaning.py --check determinism` | 同输入同配置两次运行 `data/cleaned` 树 SHA-256 一致；运行前后原始语料文件树 SHA-256 一致（差异=0） | `docs/sources/cleaning-report-v0.md#determinism`、`evals/results/cleaning-v0.json` | Leader + 引用/合规审校 |
| 2 | 可追溯/引用回查 | `python scripts/verify_cleaning.py --check provenance` | 100% chunks/segments 含 `source_id + locator + raw_hash`；locator 回查源文件成功率 100%；种子引用 `quote` 对 canonical 层精确匹配 100%（仅空白/零宽归一化） | `docs/sources/cleaning-report-v0.md#provenance`、`evals/results/cleaning-v0.json` | 引用/合规审校 |
| 3 | 不静默丢数据 | `python scripts/verify_cleaning.py --check accounting` | 输入单元去向 100% 对账（indexed + excluded + duplicate + merged = total）；`excluded.jsonl` 每条有 reason + locator | `docs/sources/cleaning-report-v0.md#accounting` | Leader + 领域审校 |
| 4 | 无污染/合规 | `python scripts/verify_cleaning.py --check hygiene` | 固定页眉/页脚/元数据行进入索引 0 条；公开产物 PII 扫描 0 命中（邮箱、他人昵称、`xsec_token`、个人绝对路径；发布前把 `/mnt/e/XinShenTrades` 替换为 `$XINSHEN_CORPUS_DIR` 占位）；公开仓库原文全文 0 | `docs/sources/cleaning-report-v0.md#hygiene`、`evals/results/cleaning-v0.json` | 引用/合规审校 |
| 5 | 检索消融（最小 FTS5） | `python scripts/eval_cleaning_retrieval.py --queries evals/seed/retrieval_queries.json --raw --cleaned` | 查询集=Iteration 1 的 20 条种子；命中=top5 含任一期望来源单元；`cleaned recall@5 ≥ 0.90` 且 `cleaned recall@5 ≥ raw recall@5 × 0.90`；若低于 raw 需定位修复或回退该规则并记录 | `docs/sources/cleaning-report-v0.md#ablation`、`evals/results/cleaning-v0.json` | Leader + 独立审校（复核检索/评测工程师产出的消融结果） |
| 6 | 中文切词 | `pytest tests/test_cleaning.py -k tokenizer` | FTS5 trigram 对 ≥3 字中文查询可命中（测试通过率 100%）；1–2 字术语（NQ/ES/OB 等）别名/查询扩展有单测 | `docs/sources/cleaning-report-v0.md#tokenizer` | Leader |
| 7 | 已知缺口登记 | `python scripts/verify_cleaning.py --check gaps` | 缺稿 L24/V08/S01–S03、小红书正文缺失、X 仅 8 条、B站无正文、课本 27 条旧稿引语、Discord 纯符号口径差异（README 344 去重前 vs 初步审计 69 去重后）100% 在报告登记 | `docs/sources/cleaning-report-v0.md#gaps` | 领域审校 |

> Iteration 2 的「最小 FTS5 检索」仅用于清洗消融（`data/index-smoke.sqlite` 或内存索引，脚本 `scripts/eval_cleaning_retrieval.py`）；正式检索器/引用校验器在 Iteration 4 实现并替换/复用。审计数字以 Iteration 1 落盘的 `docs/sources/corpus-audit-v0.md` 与 `scripts/audit_corpus.py` 复核结果为准。
>
> 角色对应：上表「判定人」为门禁结论的签字责任人；**独立测试/QA 工程师**按冻结 AC 独立复跑全部门禁命令、保存原始日志到 `docs/testing/` 并出具测试报告；Leader 按 QA 报告 + 审校意见终验签字；「领域审校」「引用/合规审校」须由未参与实现的独立审校承担（可为 1 名独立审校分两次检查，或分设 2 名，分别留痕）；门禁 5 由检索/评测工程师产出消融结果，独立审校复核结果与阈值，QA 独立复跑并留原始日志。QA 与构建角色不得为同一 agent。

---

## 5. 开发步骤、每步产物与验收

> 每个 Iteration 都按 `CLAUDE.md` 执行：**Leader 统筹 + 需求/产品先写并冻结 AC + 多角色构建角色并行实现（自测仅 smoke）+ 独立测试/QA 执行 + 独立审校（领域 + 引用/合规）+ Leader 逐条 AC 验收签字 + 迭代记录 + CHANGELOG + git commit**。
> 每迭代启动时由 Leader 在迭代记录中指定：需求/产品（写 REQ 与 AC；无代码规划/调研迭代须由 Leader 之外的非实现者 agent 担任）、构建角色、测试/QA（规划/调研等无代码迭代可裁，须写明理由）、独立审校、发布/运维（发布迭代）。AC 冻结后开发不得修改；QA 不得由本迭代任何构建角色兼任；Leader 不写实现、不写 AC、不代签 QA/审校结论（规划/文档迭代的计划/规则/迭代记录撰写除外，见 `CLAUDE.md` §3.3）。
> 验收统一写成「命令/检查 + 阈值 + 证据路径 + 判定人」，不用「审校通过」这类模糊词。

### 阶段一：基础与知识底座（Iteration 0–4）

| 步骤 | 主要活动 | 产物 | 可判定验收 | 需要你 |
|---|---|---|---|---|
| **Iteration 0：项目骨架 + 团队 + 评测骨架** | Git 初始化；许可证/目录/CI 骨架；正式团队角色落到 `.claude/agents/`（Leader、需求/产品、知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师、测试/QA 工程师、领域审校、引用/合规审校、发布/运维）；需求/测试目录与模板（`docs/requirements/`、`docs/testing/`）；评测 schema 与空集可跑的 `run_all.py`；合成样例占位 | `.gitignore`、`LICENSE`、`README.md`、`CHANGELOG.md`、`pyproject.toml`、`.github/workflows/ci.yml`、`.claude/agents/*.md`、`docs/requirements/README.md`、`docs/testing/README.md`、`evals/schema/`、`evals/run_all.py`、`tests/fixtures/synthetic/` | `pytest` 通过；`python evals/run_all.py --suite schema` 可跑；角色定义覆盖全部角色且最小团队配置可执行（≥5 个不同 agent 的代码迭代配置有模板）；`git ls-files` 无 `data/`/原始语料；CI 绿灯 | 已确认（2026-12-28）：计划 v0.4（用户「开始吧」）、GitHub 账号 `vincent-Lvys` 与仓库 `vincent-Lvys/premise-trading-distill`（public、默认分支 `main`）、许可证（代码 MIT / 文档 CC BY 4.0）；旧候选 `DucklingDev` 已作废（更正说明见头部） |
| **Iteration 1：来源登记 + 语料审计 + 评测种子集** | 只读扫描语料；建 Source ID 与审计报告（复核本计划 §4.1 的审计数字并落盘 `docs/sources/corpus-audit-v0.md`）；同步建种子评测集（引用正反例 10 条、检索 20 条 `evals/seed/retrieval_queries.json`、拒答 ≥15 条、规则三态用例、1 份合成交割单 + 记录层复盘 + 3 条教学问答） | `knowledge/source_manifest.json`、`docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`、`scripts/audit_corpus.py`、`evals/seed/*.json`、`docs/evals/seed-notes.md` | 审计数字可复现（65 份文字稿 / 4,137 时间码段 / 13 课本文件 / 26 Notion 页 / 18,799 Discord 去重条 / 总字符约 110 万）；每条种子用例有期望答案/证据/判定人；无引用条目不进 `verified` | 无（可选确认种子问题） |
| **Iteration 2：语料清洗管线 v0（新增）** | 实现确定性清洗：复用 `transcripts_fixed` v6 + `dedup`；解析/规范化/页眉页脚清理（`config/cleaning.yaml` 规则）/低信息标记/结构切片/确定性上下文头；双轨 `text_raw`（引用）+ `text_index`（检索）；排除项落盘；最小 FTS5 索引与中文切词验证；raw vs cleaned 检索消融 | `src/premise_distill/cleaning/`、`scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`scripts/eval_cleaning_retrieval.py`、`config/cleaning.yaml`、`docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、`docs/sources/chunk-schema.md`、`docs/references/data-cleaning-practices.md`、`tests/test_cleaning.py`、`tests/fixtures/cleaning/`、`evals/results/cleaning-v0.json`、`data/cleaned/`（本地，不提交） | **§4.1 门禁 1–7 全部通过**（逐条命令/阈值/证据/判定人见 §4.1）；`pytest tests/test_cleaning.py` 全绿；`python scripts/verify_cleaning.py --all` 退出码 0；`python scripts/eval_cleaning_retrieval.py ...` 写下消融结果；任一门禁未过不得合入 | 随计划确认清洗原则（v0 不做 LLM 改写、不做跨源语义去重）；无需额外输入 |
| **Iteration 3：规则手册 v0（A+ / 入场模型 / 风控 / 复盘）** | 从课本 §5.2–5.6、§10.1–10.2、§11 增补等抽取规则；拆单条 claim、回源核对、双抽取/审校；标 `verified/unverified/conflict` 与 `硬性/建议/主观`；核课本 27 条旧稿引语 | `knowledge/rules/a-plus-rubric.json`、`a-plus-checklist.md`、`entry-models.md`、`risk-and-review.md`、`knowledge/terminology.md`、`docs/reviews/rule-review-v0.md` | A+ 7 条特征、低质量 7 条、A+/A-/B 分档、IFVG/CISD 规则、复盘字段全部有 `citations[]`；`quote` 可匹配源文件；`unverified` 条目不用于判定；领域审校逐条签「通过/驳回」，驳回=0 | **确认 A+ 检查表 v0 与工程假设** |
| **Iteration 4：本地检索 + 引用校验 + 最小案例卡** | 在清洗层上建正式索引/检索（复用/扩展 Iteration 2 的最小 FTS5 消融索引）；引用解析器；检索基线；从课本第九章/视频建 3–5 个案例卡（先做 V01/V35/V07 等已标注 A+ 或典型失败案例） | `src/premise_distill/retrieval/`、`scripts/build_index.py`、`src/premise_distill/citations.py`、`evals/retrieval_golden.json`、`evals/run_retrieval_eval.py`、`docs/evals/retrieval-baseline.md`、`knowledge/cases/*.md`（3–5 张） | 检索结果 100% 解析到 manifest 中真实来源；引用正反例测试通过；种子检索 recall@5 ≥ 0.90（基线确认后固化）；负例不返回编造来源；案例卡每条有引用 | 无 |

### 阶段二：三工作流与 Skill（Iteration 5–8）

| 步骤 | 主要活动 | 产物 | 可判定验收 | 需要你 |
|---|---|---|---|---|
| **Iteration 5：交割单解析 + 进场分析（核心闭环）** | 解析 CSV/XLSX（列名别名、fill 去重、flat-to-flat、部分出场、反手、FIFO、费用）；信息级别判定；规则引擎三态；报告渲染 JSON+Markdown；不反推缺失字段 | `src/premise_distill/ledger/`、`src/premise_distill/review/entry_review.py`、`templates/entry-review.md`、`tests/fixtures/ledger_*.csv`、`tests/test_ledger_*.py`、`tests/test_entry_review.py`、`docs/usage/entry-review.md`、`examples/reports/entry-review-sample.md` | `pytest` 覆盖部分出场/反手/多 fill/缺止损/缺字段；缺止损 R=null；同一输入两次输出逐字节一致；每条 finding 有 `rule_id` + 引用；每条结论标 `evidence_level`；无投资建议禁用词（「稳赚/保证胜率」等 0 命中） | **提供 1 份脱敏样例交割单**（真实格式优先；没有则先录通用 CSV） |
| **Iteration 6：历史复盘 v0（记录层）** | 用同一 ledger 数据生成期间复盘：时间线、规则对照、做对/做错/待确认、下次检查表；首行声明「未读取行情」；预留 OHLCV 适配接口与防未来函数测试骨架（v0.2 实现） | `src/premise_distill/review/history_review.py`、`templates/history-review.md`、`tests/test_history_review.py`、`docs/usage/history-review.md`、`examples/reports/history-review-sample.md` | L0 报告明确列出无法验证项；不出现「行情显示/应该会…」类无依据描述；复盘问题结构与课本 §10.1 三问/§10.2 最低要求对照并附引用；合成样例回归通过 | **提供 1–3 笔首批复盘交易/区间**（可选） |
| **Iteration 7：ICT 教学 v0（检索问答 + 引用 + 拒答）** | 基于检索回答 ICT 概念/流程/案例；分层标注 `原文/转述/课本归纳/外部知识`；`coverage: covered/partial/not_covered`；拒答话术；最小教学卡（概念条目） | `src/premise_distill/tutor/`、`knowledge/teaching/*.md`（最小集）、`docs/usage/teach.md`、`tests/test_tutor_grounding.py` | 种子教学问答：每个 claim 有引用或标「素材未覆盖」（无引用的 claim 视为校验失败）；超纲/混体系（Keyshotvv/温温/荐股）问题 100% 拒答或分列原文；不得以模型记忆补写小新神观点；外部知识均带 URL 与标注 | 无（Iteration 4 后可试用） |
| **Iteration 8：Skill 封装 + 端到端 demo** | `skills/premise-trading/SKILL.md`（3 场景触发条件、边界、输出契约、何时拒答/降级）；references/scripts；安装脚本；`examples/` 合成端到端样例；一键 demo 目标 | `skills/premise-trading/SKILL.md`、`skills/premise-trading/references/`、`skills/premise-trading/scripts/`、`scripts/install_skill.py`、`examples/synthetic-ledger.csv`、`Makefile`（或 `premise-distill demo`） | `skill-validator` 结构检查通过（或等价自检）；Claude Code 能加载并触发三个场景；`make demo` 在无原始语料时产出 3 份样例报告（合成数据）；三份报告均有引用/拒答示例 | 试用 Skill；确认描述与边界 |

### 阶段三：评测固化与开源发布（Iteration 9）

| 步骤 | 主要活动 | 产物 | 可判定验收 | 需要你 |
|---|---|---|---|---|
| **Iteration 9：全量评测 + CI 门禁 + 开源发布 v0.1** | 评测左移后的全量回归；CI 门禁固化；可选 LLM judge（非必需）；文档/许可/版权/隐私扫描；GitHub 仓库创建、tag v0.1.0、Release；发布迭代记录 | `.github/workflows/ci.yml`（完整门禁）、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`README.md`、`LICENSE`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`CHANGELOG.md`、GitHub Release `v0.1.0` | 全部门禁通过：引用可解析率 100%、编造来源 0、检索 recall@5 ≥ 0.90、拒答 100% 含「素材未覆盖」且不编引用、规则三态一致率 100%、同输入输出逐字节一致、禁用词 0；`git ls-files` 与全历史扫描（含 n-gram 指纹）无原始语料/隐私；`gitleaks` 0 命中；干净 clone + 合成数据可跑通 `make demo`；CI 绿；Git 提交带 ITER 号且日志无个人邮箱/姓名；tag/Release 完整 | **登录 GitHub 授权推送**；确认仓库名/公开/许可证 |

**v0 完成定义（DoD）**：全新克隆 → 设置 `XINSHEN_CORPUS_DIR` → `make demo`（合成数据无需语料）→ 产出 3 份示例报告 + 评测全部通过；用真实语料跑 `scripts/clean_corpus.py` 生成 `data/cleaned/`、`scripts/build_index.py` 建索引后可跑真实交割单/教学问答；`data/cleaned/` 与索引不在 Git；仓库无原始语料。

**v0.2 候选（本轮不做，防止范围回流）**：OHLCV 行情层复盘与特征计算（含防未来函数）、完整课程/概念图/题库、更多交割单格式适配、向量检索与重排、Web 报告界面、商业历史行情适配器、LLM judge 深化。

### 阶段四：v0.2 迭代（2026-12-29 起，按用户指示逐项启动）

| 步骤 | 主要活动 | 产物 | 可判定验收 | 需要你 |
|---|---|---|---|---|
| **Iteration 10：历史复盘 L2（读取本地 OHLCV 行情）** | 在 v0.1.0 的 `history_review` L0 记录层基础上开放 L2：实现本地 CSV `OHLCVAdapter`（列别名、UTC/时区校验、合约规格/乘数与 tick 校验、数据缺口与时段识别、坏数据确定性错误）；`review_history(..., ohlcv=...)` 经 `visible_bars(as_of=...)` 读取行情（防未来函数：每笔只可见 `as_of` 之前 bar，未平仓只可见数据末尾或报告截止时刻）；按语料定义/工程实现计算可核对的行情特征（如成交价是否落在 bar 区间、MFE/MAE（inclusive/interior 双口径）、成交后至出场/数据末的区间高低、已撤单是否触及、事件窗口内行情摘要），算法标 `engineering_implementation`，语料未定义阈值/主观项仍 `needs_human_judgment`；报告首屏声明信息级别 L2 与行情来源；CLI 增加 `--ohlcv` 等参数；L0 行为与输出保持不变（不传行情时仍是 v0.1.0 的 L0）；测试纯合成 fixtures；文档、样例与评测同步 | `src/premise_distill/review/history_review.py`（及/或 `ohlcv.py`）、`templates/history-review.md`（如新增 L2 区块）、`tests/test_history_review_l2.py`（+ 既有测试回归）、`docs/usage/history-review.md`、`examples/reports/` L2 合成样例、`docs/requirements/REQ-20261229-10-history-review-l2.md`、QA 与审校报告 | 冻结 AC 全过（由 REQ 定义）：L0 既有测试零回归；L2 报告读行情并标 `info_level="L2"`、`market_data_read=true`；防未来函数用截断行情探针验证（把 `as_of` 之后的 bar 篡改/追加不影响该笔结果）；成交价越界/时区错误/缺列/重复时间戳/非递增/非正价格等坏行情确定性报错；确定性两跑逐字节一致；不读行情时与 v0.1.0 L0 报告一致；禁用词 0、无本机路径/真实交易数据；公开合规扫描 0 违规 | **提供 NQ/ES 1 分钟 OHLCV 样例**（已提供，本地 CSV；格式与口径由 REQ 冻结；原始行情不入库） |

**v0.2 其余候选（未启动，待逐项确认）**：完整课程/概念图/题库、更多交割单格式适配、向量检索与重排、Web 报告界面、商业历史行情适配器、LLM judge 深化；L1（用户上下文）如启动另行立项。

---

## 6. 最终产物清单（v0 发布物）

### 你能做什么（面向使用者）

1. `premise-distill review-entries --ledger trades.csv` → 逐笔进场分析报告（A+ 条件核对 + 问题 + 引用 + 缺失信息）；
2. `premise-distill review-history --ledger trades.csv` → 记录层历史复盘报告（带引用与待补项）；
3. `premise-distill teach "IFVG 的入场确认是什么？"` → 带引用/分层标注/拒答的 ICT 教学回答；
4. `python scripts/clean_corpus.py` → 本地生成 `data/cleaned/`（引用层 + 检索层 + 排除项 + 清洗报告）；
5. Claude Code 加载 `skills/premise-trading/SKILL.md` 后，在对话中触发同样三个场景。

### 仓库里有什么（面向开发者/复用者）

- 开源仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`；旧候选账号 `DucklingDev` 已作废并更正为 `vincent-Lvys`，见头部更正记录）：代码、Skill、文档、评测、CI、CHANGELOG、迭代记录、ADR、Release；
- `knowledge/source_manifest.json` + 来源审计 + 引用规范；
- **语料清洗管线**：`src/premise_distill/cleaning/`、`scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`scripts/eval_cleaning_retrieval.py`、`config/cleaning.yaml`、`docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、`docs/references/data-cleaning-practices.md`；
- `knowledge/rules/`（A+ 检查表/规则 JSON、入场模型、风控/复盘规则、术语）；
- `knowledge/cases/`（3–5 张最小案例卡）、`knowledge/teaching/`（最小教学卡）；
- `src/premise_distill/`：cleaning、ledger 解析、规则引擎、检索、引用校验、复盘、教学、评测 CLI；
- `evals/`：种子集、黄金集、负例/拒答、结果与报告；
- `docs/`：计划、需求文档（`requirements/`）、每次迭代记录、测试计划/报告（`testing/`）、审校意见（`reviews/`）、ADR、使用文档、来源规范、外部参考调研与许可。

### v0 不做什么

- 不微调模型、不做实时行情/交易执行、不自动下单、不预测价格、不提供投资建议；
- 不收录原始语料/完整文字稿/Discord 原文/课本全文/个人交割单；**也不提交清洗后的全文**（`data/cleaned/` 与索引 gitignored）；
- 不做 LLM 改写/补标点/润色语料，不做跨源全局语义去重；
- 不做完整 Web 产品、不做完整课程系统、不做行情层自动复盘（v0.2 起）；
- 不把 Keyshotvv / Trader 温温 / 通用 ICT 口径混入小新神规则。

---

## 7. 参考的 GitHub 成熟项目与数据清洗实践（采用 / 参考 / 不采用）

> 2026-12-27 核验；星数为当时抓取值。完整逐项记录在 Iteration 0/2 的 `docs/references/`。

**直接借鉴（知识/评测/Skill 形态）：**

| 项目 | 借鉴点 | 边界 |
|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) + [agentskills/agentskills](https://github.com/agentskills/agentskills) | `SKILL.md` 规范、触发描述、`references/scripts/assets` 渐进披露 | 不含交易内容；只借格式 |
| [agent-ecosystem/skill-validator](https://github.com/agent-ecosystem/skill-validator) | SKILL 结构/链接/token 占用/跨语言污染检查，CI/pre-commit | 辅助工具，不替代引用审校 |
| [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) | 离线纪律闸门、期货合约规格/仓位（无止损不算手数）、trader-memory-core（成交/MAE-MFE/postmortem）、JSONL 状态 | 美股/周线/波段；无交割单解析、无日内 ICT 逻辑；规则不可当小新神规则 |
| [sudhakarbadugu/trading-rag-mentor](https://github.com/sudhakarbadugu/trading-rag-mentor) | 小语料 RAG、混合检索、golden QA、retrieval recall、严格 grounding/拒答 | 仅借结构；不把其 README 分数当基线 |
| [ALAGENT-HKU/x2strategy](https://github.com/ALAGENT-HKU/x2strategy) | 「文档 → 结构化规格 → 校验 → 报告」的 Skill 形态；`needs_human_review` 标记 | 面向量化论文/回测，不是交易复盘 |
| [LuxAlgo/trade-journal](https://github.com/LuxAlgo/trade-journal) / `lchjie/sj-journal` 等 | 交易日志/P&L/回撤/出金/复盘数据模型 | v0 不做 Web 产品；只借数据模型字段 |

**语料清洗/数据工程参考（2026-12-27 核验；详见 `docs/references/data-cleaning-practices.md`）：**

| 项目/资料 | 借鉴点 | 本项目不采用的部分 |
|---|---|---|
| [Data-Juicer](https://github.com/datajuicer/data-juicer)（Apache-2.0） | 8 类算子分层；formatter/mapper/filter/deduplicator 命名；`whitespace_normalization_mapper`、`fix_unicode_mapper`、`text_chunk_mapper`、`document_deduplicator`、`document_line_deduplicator` | 200+ 算子、Ray MinHash、LLM mapper |
| [NeMo Curator](https://github.com/NVIDIA/NeMo-Curator)（Apache-2.0） | 阶段顺序 Quality Filtering → Content Cleaning（UnicodeReformatter、NewlineNormalizer）→ Dedup（Exact MD5/SHA-256、Fuzzy、Semantic）；过滤器命名 | Ray+GPU fuzzy/semantic、分布式流水线 |
| [datatrove](https://github.com/huggingface/datatrove) + [examples/fineweb.py](https://github.com/huggingface/datatrove/blob/main/examples/fineweb.py)（Apache-2.0） | `Document{text,id,metadata}`；pipeline blocks；**`exclusion_writer` 留档被过滤样本**；`PIIFormatter` 步骤；readers/extractors/filters/dedup/stats 分层 | 112-hash MinHash 四阶段、Slurm/Ray 执行器 |
| [FineWeb 论文](https://arxiv.org/html/2406.17557v1)（CC BY 4.0） | §3.3–3.5 过滤/去重消融；**分快照去重优于全局去重**；小重复簇去重可能有害；用消融决定阈值 | 28B-token 训练消融、FineWeb-Edu 分类器 |
| [Anthropic Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval) | chunk 前置上下文（50–100 token）；BM25 抓专有名词/标识符；contextual BM25 + embedding + rerank；检索失败率降 49%/67%；「Always run evals」 | LLM 生成上下文（v0 用确定性 metadata 头替代）、prompt caching 成本方案 |
| [Databricks RAG 数据管线](https://learn.microsoft.com/en-us/azure/databricks/agents/tutorials/ai-cookbook/quality-data-pipeline-rag) | ingestion → parsing → metadata → dedup → filtering → chunking → embedding → indexing；raw 保留确保 traceability/audit；metadata 四类；固定长度切片「rarely works」；按 Markdown 标题等结构切片 | Spark 级处理、投毒检测、商业向量库 |
| [Dolma](https://github.com/allenai/dolma) | taggers → filters → dedup 心智模型；精确文档去重（Bloom） | 3T-token 工具链 |
| [A Survey of LLM × DATA](https://arxiv.org/html/2505.18458v2) | 去重/过滤分类（样本级/句级、精确/近似哈希/频率降权/embedding） | 大规模预训练实证不直接适用于小语料 |

**评测参考（可选）：** [promptfoo](https://github.com/promptfoo/promptfoo)、[ragas](https://github.com/explodinggradients/ragas)、[deepeval](https://github.com/confident-ai/deepeval)、[RAGChecker](https://github.com/amazon-science/RAGChecker)、[ALCE](https://github.com/princeton-nlp/ALCE)（引用正确性评测思路）。
**不采用：** LightRAG、RAGFlow、GraphRAG（对约 110 万字符本地语料过重）；NautilusTrader、QuantConnect/Lean（重型回测，v0 不需要）；`joshyattridge/smart-money-concepts` 只可作为行情特征算法参考，**不得进入规则库**。

**空白确认：** GitHub 上没有现成的「小新神 Premise Trading + 券商交割单解析 + A+ 入场分析」项目；本文三个能力的规则来源与评测集必须自建。

---

## 8. 团队与留痕（与 `CLAUDE.md` §3 一致）

- **角色**：Leader（统筹，不写实现、不写 AC、不代签 QA/审校；规划/文档迭代的计划/规则/迭代记录撰写除外）；**需求/产品**（`docs/requirements/REQ-*.md` + 冻结 AC，不实现、不终验；无代码迭代由 Leader 之外的非实现者 agent 担任）；**构建/开发角色**（知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师）；**测试/QA 工程师**（独立，`docs/testing/`，不改 `src/` 或知识资产）；**独立审校**（领域审校 + 引用/合规审校，`docs/reviews/`；不参与实现）；**发布/运维**（发布迭代）。
- **最小团队配置**：
  - **计数口径**：主会话 Leader 计 1 个 agent；「不同 agent」指在迭代记录中可区分的不同会话/子 agent。
  - **代码/知识/发布迭代**：Leader + 需求/产品 + 至少 1 名构建角色 + 独立测试/QA + 独立审校（领域与引用/合规两项检查均须做：可由 1 名独立审校分两次完成，或分设 2 名，分别留痕）；须为不同 agent，**至少 5 个不同 agent**（= 主会话 Leader + 至少 4 个不同子 agent）；发布迭代加发布/运维（独立 agent，或由 Leader 委派其他非实现 agent 承担）。同一 agent 不得在同一迭代里既实现又测试/审校；Leader 不写实现、不写 AC。
  - **规划/调研等无代码迭代**：可裁测试/QA（须在迭代记录写明理由）；AC 仍须由 **Leader 之外的 1 名非实现者 agent**（需求/产品角色）撰写并冻结，独立审校逐条核对；下限为 Leader + 需求/产品（非实现者）+ 独立审校，**至少 3 个不同 agent**（= 主会话 Leader + 至少 2 个不同子 agent）。
  - 计划确认前（Git 尚未初始化）的规划迭代以 `docs/iterations/ITER-*.md` + `CLAUDE.md` §7 留痕；`CHANGELOG.md` 与 `git commit` 自 Iteration 0 起执行。
- **标准步骤**：立项（Leader 建 ITER、指定角色）→ 需求/AC 冻结（需求/产品；无代码迭代为 Leader 之外的非实现者 agent）→ 证据采集 → 并行实现与自测（构建角色；自测只作 smoke）→ 独立测试（QA 出 `docs/testing/ITER-*-test-plan.md`、`-test-report.md` 与原始日志；失败回退开发、QA 复测）→ 独立审校（领域 + 引用/合规，分别留痕）→ Leader 逐条 AC 验收签字（未过不得合入）→ 记录与提交（CHANGELOG、Conventional Commits + ITER、ADR、tag/Release）→ 汇报。
- Leader 在 `docs/iterations/ITER-YYYYMMDD-<slug>.md` 记录：目标、**需求 ID 与冻结 AC**、角色分工、输入证据、**QA 测试报告摘要**、**独立审校结果**、**Leader 逐条验收**、失败/遗留、来源引用、产物路径。
- 每次提交符合 Conventional Commits 并带 `[ITER-YYYYMMDD-<slug>]`；更新 `CHANGELOG.md`；架构决策写 `docs/adr/`；发布打 tag + GitHub Release。
- 未通过验收的条目不得合入；不得只报「完成」而不报失败/未覆盖。
- **GitHub 账号（2026-12-28 更正并已确认）**：GitHub 登录账号 `vincent-Lvys`（ID `42958499`），远程仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`），已由用户确认（2026-12-28）；提交身份使用 GitHub noreply 地址。**更正说明**：原候选 `DucklingDev`（ID `20486596`）系前序会话按本机 `Chrome` 浏览记录推测有误，2026-12-28 以 `gh auth status` 与用户确认为准更正为 `vincent-Lvys`；旧候选非本项目账号，作废；本机 Windows `.gitconfig` 的 `user.name` 不能作为账号归属证据。推送/建远程仓前由用户本人登录或授权（`gh auth login` 或用户选择的本地授权方式）；不索要/保存密码、Token、Cookie；不使用个人邮箱（提交用 GitHub noreply 地址）/真实姓名/凭据入库。

---

## 9. 已确认项 / 仍需你提供

**已确认（2026-12-28）**

1. **开发计划 v0.4（含团队角色补齐与 Iteration 2 语料清洗）**：用户 2026-12-28 回复「开始吧」，计划已确认，Iteration 0 开始；
2. **清洗原则**：v0 只做确定性清洗（不改写原句/不补标点/不用 LLM 润色），不做跨源全局语义去重，清洗后全文不入公开仓库；已随计划确认；
3. **GitHub 账号与仓库设置**：登录账号 `vincent-Lvys`（ID `42958499`），仓库 `vincent-Lvys/premise-trading-distill`（public，默认分支 `main`），代码 MIT、文档/知识卡 CC BY 4.0；提交使用 GitHub noreply 地址；不需要提供密码/Token/Cookie。**更正说明**：原候选 `DucklingDev`（ID `20486596`）系前序会话按本机 `Chrome` 浏览记录推测，非本项目账号，作废；以 2026-12-28 `gh auth status` 与用户确认为准；
4. **GitHub 登录授权与远程仓库**：用户已确认账号并授权创建/推送 public 仓库（Iteration 0 执行）；后续推送仍由用户本人登录授权。

**仍需你提供 / 确认（不影响 Iteration 0 开始）**

5. **样例交割单**（真实脱敏格式优先；没有先按通用 CSV schema 开发）；
6. **首批测试交易/区间**（1–3 笔，用于验收）；
7. **A+ 检查表 v0**（Iteration 3 完成后请你确认；特别是主观项与工程假设）；
8. 是否要求 v0.2 提前做行情层复盘：**已确认（2026-12-29）**——用户回复「需要，我做新神的蒸馏也是为了帮我做历史复盘」，要求启动历史复盘 L2；用户已提供本地 NQ/ES 1 分钟行情样例（Databento 导出 CSV：`ts_event,open,high,low,close,volume`，UTC，`ts_event` 为 1m bar 起始；未复权连续合约 `NQ.c.0`/`ES.c.0`，含 CME 每日维护时段缺口与半日市/休市；乘数 MNQ $2/点、NQ $20/点、ES $50/点、MES $5/点）。原始行情文件只读、不入库；仓库只用合成 fixtures。

---

## 10. 主要风险与对策

| 风险 | 对策 |
|---|---|
| 语料缺稿（L24、V08、S01–S03）/ASR 误差 | 来源登记标注缺失；引文存疑回查 `.raw.txt`；`asr_risk` 标记；教学中写「素材未覆盖」；不脑补 |
| 清洗改坏原文/引文对不上 | `text_raw`（引用）与 `text_index`（检索）双轨；不做 LLM 改写；quote 必须精确子串；种子引用回查门禁 100%；课本 27 条旧稿引语标 `quote_outdated` |
| 过度清洗/过滤掉低资源但有价值的短句、口语 | 不静默删；excluded 留档；只用轻量规则；清洗前后检索消融；参考 FineWeb 去重消融，不做跨源语义去重 |
| 清洗后原文泄露到公开仓库 | `data/cleaned/`、索引 `gitignore`；公开仓库只提交脚本/规范/聚合统计/合成 fixtures；发布前全历史扫描 + gitleaks + PII 扫描 |
| Discord/小红书隐私 | 仅用本人去重发言；公开产物脱敏他人昵称/邮箱/xsec_token；用消息 ID 作 locator |
| A+ 主观、课本归纳与视频原文不一致 | 逐条回源到 XS-V03/V07/V35 等；未核实标 `textbook_synthesis_unverified` 不进判定；主观项标 `needs_human_judgment`；输出条件表不造公式 |
| 只有成交记录、没有行情/止损 | L0 明确降级；`unknown` + `无法判定` + 缺失清单；R 仅在止损存在时算 |
| 交割单格式未知 | 通用 schema + 列名别名 + 合成 fixtures；用户样例后加适配器 |
| 模型记忆/混体系/编造引用 | 规则库只收带引用条目；CI 引用解析 100%；混体系负例；领域+合规双审校 |
| 版权/隐私泄漏 | 公开仓库排除原始语料与个人数据；短引文 + 出处；发布前全历史扫描 |
| 评测太晚/验收模糊 | 评测种子集从 Iteration 0–1 开始；验收写成命令+阈值+证据路径+判定人 |
| 迭代无记录/角色缺失 | `CLAUDE.md` 硬规则 + 迭代模板 + CHANGELOG/CI 检查 |
| 自测冒充验收/自写 AC | AC 由需求/产品先写并冻结（无代码迭代也须由 Leader 之外的非实现者 agent 撰写）；QA 独立于构建角色、不改 `src/`；Leader 不写实现、不写 AC、按 AC + QA 报告 + 审校意见逐条签字；最小团队配置至少 5 个不同 agent（无代码迭代可裁 QA 须记理由，≥3 个） |
| L2 行情层引入未来函数、口径错误或假精确 | `visible_bars(as_of=...)` 强制截断（每笔只可见 its as_of 之前 bar）；截断探针测试（篡改/追加未来 bar 不影响结果）；成交价越界、时区非 UTC、缺列、重复/乱序时间戳、非正价格、bar 时区错误全部确定性拒绝；合约乘数/tick 校验后在报告显式标注；MFE/MAE 双口径（inclusive 近似上界 / interior 严格下界）；行情特征标 `engineering_implementation`，语料未定义阈值与主观项仍 `needs_human_judgment`，不得把行情特征冒充小新神原文规则；行情原始数据不入库、只用合成 fixtures |
