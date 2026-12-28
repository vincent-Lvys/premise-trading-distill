# ITER-20261227-02：开发计划 v0.3（新增语料清洗工序）

- 日期：2026-12-27
- 状态：**计划 v0.3 待用户确认；未写产品代码**
- Leader：主会话（team-lead）
- 参与角色（team agents）：
  - `clean-research-scout`（general-purpose，只读调研）：核验 Data-Juicer / NeMo Curator / datatrove + FineWeb / Dolma / Anthropic Contextual Retrieval / Databricks RAG / LLM×Data 综述的清洗做法
  - `corpus-clean-auditor`（Explore，只读审计）：盘点 `/mnt/e/XinShenTrades` 已有清洗与缺口
  - `cleaning-plan-reviewer`（Plan，独立审校）：评审 v0.3 清洗方案（结果见下）
- 触发：用户提问「你有没有将现有的原始资料进行清洗排进开发计划中？如何清洗你要先了解做这种蒸馏的项目通常是如何清洗的」

## 结论：v0.2 的缺口

v0.2 只在 S0 来源登记/S1 知识抽取中隐含「只读扫描、切片、标注 ASR 风险」，**没有把原始资料清洗列为独立工序/迭代**；`distill_20261226/` 已有的 v1–v6 术语修复与去重也未正式排入计划。本次补上。

## 外部调研要点（一手来源，详见 `docs/references/data-cleaning-practices.md`）

- 成熟管线顺序基本一致：解析/读取 → 规范化 → 过滤 → 去重 →（RAG）metadata/chunk → 索引。
  - Data-Juicer：8 类算子（formatter / mapper / filter / deduplicator / selector / grouper / aggregator / pipeline），实有 `whitespace_normalization_mapper`、`fix_unicode_mapper`、`text_chunk_mapper`、`text_length_filter`、`document_deduplicator`、`document_minhash_deduplicator` 等。
  - NeMo Curator：Quality Filtering → Content Cleaning（`UnicodeReformatter`、`NewlineNormalizer`）→ Deduplication（Exact MD5/SHA-256、Fuzzy、Semantic）。
  - datatrove / FineWeb：filter 带 `exclusion_writer` 留档被过滤样本；pipeline 后段有 `PIIFormatter`；MinHash 4 阶段。
  - Databricks RAG：raw 保留（traceability/audit）、metadata 四类、按结构切片（fixed-size「rarely works for production-grade applications」）。
- **去重不是越多越好**（FineWeb 论文 §3.4）：全局 96 快照 MinHash 把最老快照删掉「as much as 90%」，留下的 10% 反而「of worse quality than the 90% of data that was removed」；按快照独立去重后追平 RefinedWeb；小簇（<~100）去重「can harm performance」。→ 本项目不做跨源全局语义去重，跨源互证保留。
- **RAG 切片/上下文**（Anthropic Contextual Retrieval）：chunk「no more than a few hundred tokens」、前置上下文 50–100 token；contextual embeddings + BM25 降 top-20 失败率 49%，加 rerank 67%；「Always run evals」。→ 本项目用确定性 metadata 上下文头，不用 LLM 生成。
- **不适用**：本项目约 110 万字符（约 3MB UTF-8）中文小语料，不引入 112-hash MinHash、Ray/GPU、困惑度、语言过滤、FineWeb-Edu 分类器；无标点 ASR 不能用 `PunctuationFilter`/terminal punctuation/`words_num_filter` 等。

## 本地语料审计要点（只读，2026-12-27）

- 已做：文字稿 v6 术语/同音修复（65 份 / 4,137 段 / 段文本 553,646 字；2,195 条变更在 `repair_log.jsonl`；`transcripts_fixed` 只改词、时间码/段序未动）；去重（4 对 V/L 同场、Discord 22,821→18,799 去重版、4,022 条移出留档、问题/Notion/小红书重复登记）；课本 390/390 条 `XS-V## @ hh:mm:ss` 引用可命中修复版，但 27 条直接引语仍是旧稿。
- 缺口：
  - 文字稿：约 94.4% 时间码段无标点（全库「。」323、「，」0）；无句切分；口语填充词密度高（「这个」15.1/千字、「就是」12.3、「然后」6.1、「啊」3.8、「OK」2.8）；叠词 276（「这个这个」126）；每份 md 有 3 行固定头（65 份共 195 行），朴素切片会污染索引；闲聊/抽奖/试音未标；语义级 ASR 乱句未修（只标不补）。
  - Notion：26 页 99,892 字，未清洗；每页 3 行元数据头、18 页页脚、85 行 emoji、207 行链接、41 图、31 个 `‣` 页链、87 条 ≥20 字重复行、11 页有 2 个 h1；Prop Firm 手册属第三方运营规则。
  - Discord：仍含 @everyone 491、URL 228、emoji 行 937、<5 字 2,361、纯 URL 55；quote/reply 上下文 3,505/3,531 不在 `content_clean`；497 条带附件；未扫 PII（1 个业务邮箱；`channel_name` 含他人昵称）；纯符号 69 条（去重后口径，README 的 344 为去重前口径）。
  - X 8 条；小红书 24 行仅标题/链接（`xsec_token` 敏感）；B站 12 条 `text=null`；缺稿 L24/V08/S01–S03。
- 已有清洗边界：只做术语/同音与精确/同场去重；未做统一规范化、页眉页脚清理、结构化切片、上下文头、中文 FTS 预处理、PII 扫描、低信息过滤、引用层/检索层分离。

## 本次变更

1. 归档 v0.2 → `docs/archive/development-plan-v0.2.md`；更新 `docs/development-plan.md` 为 **v0.3**：
   - 工序加上 **S1 语料清洗/规范化**（S0 来源审计 → S1 清洗 → S2 知识抽取 → S3 核验 → S4 检索 → S5 工作流/Skill → S6 评测/发布）；
   - 新增 **§4.1 语料清洗方案 v0**：分层（L0 原始只读 / L1 复用 v6 修复与去重 / L2 `data/cleaned/` gitignored）、7 阶段做法、各来源清洗细则、`text_raw` vs `text_index` 硬规则、7 条可判定门禁；
   - 新增 **Iteration 2：语料清洗管线 v0**；原 Iteration 2–8 顺延为 3–9，阶段改为 M1 0–4 / M2 5–8 / M3 9；
   - 最终产物/DoD/风险/参考项目/需用户确认项同步更新（A+ 检查表 v0 确认改到 Iteration 3）。
2. `CLAUDE.md`：状态改 v0.3；新增 §2.4 语料清洗规范；目录树加 cleaning；TODO 加 Iteration 1/2。
3. 新增 `docs/references/data-cleaning-practices.md`：一手来源核验记录（URL、许可、借鉴点、不采用点、原文短引）。
4. 未写产品代码、未初始化 Git、未改任何只读语料。

## 评审结果（`cleaning-plan-reviewer`，独立审校）

结论：回答了用户——清洗已列为独立工序 S1 与 Iteration 2，输入/产物/门禁/依赖齐全；编号一致改为 0–9；外部引用抽查一致；未把外部实践当小新神规则。提出 4 项阻塞 + 6 项建议，全部处理如下：

| 审校意见 | 处理结果 |
|---|---|
| 阻塞 1：`CLAUDE.md` 指向的 ITER-02 文件不存在，缺 Leader/角色/审校留痕 | **已修**：本文件已创建（评审时尚未落盘），含 Leader、3 个角色、输入、结论、产物与评审结果 |
| 阻塞 2：§4.1 门禁缺命令/判定人，与 §5 自定格式矛盾；「未过不得合入」未写 | **已修**：§4.1 门禁改为 7 行五列表（门禁 / 命令 / 阈值 / 证据 / 判定人），加 `pytest tests/test_cleaning.py`、`scripts/verify_cleaning.py --check …`、`scripts/eval_cleaning_retrieval.py`；写明「任一门禁未过不得合入」；Iteration 2 验收同步引用 |
| 阻塞 3：Iteration 2 的 recall@5/FTS5 门禁依赖 Iteration 4 检索实现；≥0.90 未定义 | **已修**：Iteration 2 增加最小 FTS5 索引与 `scripts/eval_cleaning_retrieval.py`（非正式检索器，Iteration 4 复用/扩展）；查询集=Iteration 1 的 20 条种子 `evals/seed/retrieval_queries.json`；命中=top5 含任一期望来源单元；阈值 `cleaned recall@5 ≥ 0.90` 且 `≥ raw × 0.90` |
| 阻塞 4：过短/闲聊排除与「不跨太远」是语义判断，违背确定性清洗 | **已修**：过滤/切片阈值与词表写入 `config/cleaning.yaml` 并配单测；规则不能确定的只打 flag 不排除；切片设 `max_segments_per_chunk=3`、`max_chunk_chars=1200` 等配置 |
| 建议：`<1MB` 不实（约 110 万字符/约 3MB UTF-8） | **已修**：§4.1、§7 改为「约 110 万字符（约 3MB UTF-8，不含视频）」 |
| 建议：`near_dup_of` 若需新 MinHash/SimHash、小红书/B站无正文建索引可省 | **已修**：v0 不引入新的近似去重算法（留 v0.2）；X 8 条仅补充索引；B站/小红书仅登记元数据、不建索引 |
| 建议：课本「§X.Y」、Notion「§标题」不唯一 | **已修**：locator 统一为「文件名 + 标题路径 + 起止行号」或「消息 ID + 字符 offset」 |
| 建议：引用 validator 补时间码粒度、段内 offset、跨段拆多条、`quote_outdated` 禁引用 | **已修**：§4.1 引用层硬规则补全；Iteration 4 引用校验器按此实现，Iteration 2 先交规范与种子测试 |
| 建议：PII 门禁含个人路径但文档含 `/mnt/e` 绝对路径 | **已修**：门禁 4 明示发布前把 `/mnt/e/XinShenTrades` 替换为 `$XINSHEN_CORPUS_DIR` 占位；发布检查在 Iteration 9 复验 |
| 建议：审计数字无落盘路径；Iteration 2「需要你」与 §9.2 冲突；Discord 基线口径 | **已修**：Iteration 1 落盘 `docs/sources/corpus-audit-v0.md` 复核；Iteration 2「需要你」改为「随计划确认清洗原则」；注明 Discord 基线 18,799（4,022 属上游）与纯符号 344/69 口径差异 |

复核：以上阻塞项均已在 `docs/development-plan.md` v0.3 与 `CLAUDE.md` §2.4 修改；评审建议「未过不得合入」现已写入 §4.1 与 Iteration 2 验收。
**复审回执（`cleaning-plan-reviewer`）**：4 项阻塞全部解除，**通过**；无剩余阻塞。

## 下一步

等待用户确认 v0.3 计划；确认后开始 Iteration 0。
