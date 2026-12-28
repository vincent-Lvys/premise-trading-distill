# 语料清洗实践参考（2026-12-27 核验）

> 用途：回答「做这种蒸馏/数据工程项目通常怎么清洗数据」，并为本项目 `docs/development-plan.md` §4.1 / Iteration 2 提供依据。
> 核验方式：用 `curl` 拉取下列一手页面/仓库原文阅读；许可证用 GitHub API 元数据核对；不只看搜索摘要。核验日期 2026-12-27。
> 边界：这些是**外部工程实践**，不是小新神语料；不得把其中的阈值、算子结论当成小新神规则，也不得复制项目代码。

## 1. 成熟管线共有的阶段顺序

| 来源 | 原文/事实（核验） | 对本项目的启发 |
|---|---|---|
| [Data-Juicer](https://github.com/datajuicer/data-juicer)（Apache-2.0） | `docs/Operators.md`：8 类算子——formatter 8（「发现、加载、规范化原始数据」）、mapper 158（「Edits and transforms samples」）、filter 60（「过滤低质量样本」）、deduplicator 11（「识别、删除重复样本」）、selector/grouper/aggregator/pipeline。实有：`text_formatter`、`whitespace_normalization_mapper`、`fix_unicode_mapper`、`punctuation_normalization_mapper`、`pii_redaction_mapper`、`text_chunk_mapper`、`text_length_filter`、`words_num_filter`、`document_deduplicator`、`document_line_deduplicator`、`document_minhash_deduplicator`、`document_simhash_deduplicator` | 借「读取→变换→过滤→去重」四层与算子命名；**不采用**其 200+ 算子、Ray MinHash、LLM mapper |
| [NeMo Curator](https://github.com/NVIDIA/NeMo-Curator)（Apache-2.0） | 文本处理指南列出顺序：**1. Quality Filtering**（`WordCountFilter`、`NonAlphaNumericFilter`、`RepeatedLinesFilter`、`PunctuationFilter`、`BoilerPlateStringFilter`）→ **2. Content Cleaning and Modification**（`UnicodeReformatter`、`NewlineNormalizer`、HTML/markup 清理）→ **3. Deduplication**（Exact：MD5/SHA-256「especially useful for smaller datasets」；Fuzzy：Ray + connected components；Semantic：embedding） | 借阶段划分与「小数据优先精确去重」；**不采用** Ray/GPU fuzzy/semantic；`PunctuationFilter` 等不适用于无标点 ASR |
| [datatrove](https://github.com/huggingface/datatrove)（Apache-2.0）+ [examples/fineweb.py](https://github.com/huggingface/datatrove/blob/main/examples/fineweb.py) | Pipeline blocks：readers / extractors / filters / stats / tokens / dedup / writers；`Document` 含 `text`、`id`、`metadata`；每个 filter 都可挂 `exclusion_writer` 把被过滤样本写到磁盘；FineWeb 管线：`WarcReader → URLFilter → Trafilatura → LanguageFilter → GopherRepetitionFilter → GopherQualityFilter → C4QualityFilter → FineWebQualityFilter → JsonlWriter`，再 MinHash 4 阶段 + `PIIFormatter` | 借 `Document{text,id,metadata}`、`exclusion_writer` 留档、分块 stats；**不采用** 112-hash MinHash、Slurm/Ray |
| [Dolma](https://github.com/allenai/dolma)（Apache-2.0） | 工具链：内置 Gopher/C4/OpenWebText taggers；Rust Bloom filter 文档级去重；「taggers → filters → dedup」 | 借「先打标签、再按标签过滤/去重」的心智模型；**不采用** 3T 工具链 |
| [Databricks RAG 数据管线](https://learn.microsoft.com/en-us/azure/databricks/agents/tutorials/ai-cookbook/quality-data-pipeline-rag) | 关键组件：corpus composition/ingestion → **data preprocessing** → **parsing** → enrichment → **metadata extraction** → **deduplication** → **filtering** → **chunking** → embedding → indexing；强调 raw source data「preservation, traceability, and auditing」；metadata 分 document-level / content-based / structural / contextual，「Storing metadata alongside chunked documents ... is essential」 | 借 RAG 阶段清单、metadata 分类、原始层保留；**不采用** Spark/商业向量库 |

## 2. 去重：不是越多越好（关键证据）

- [FineWeb 论文](https://arxiv.org/html/2406.17557v1) §3.4（2024，arXiv:2406.17557；页面标注 License: CC BY 4.0；数据集 ODC-By 1.0）：
  - 参数：5-gram、112 个 hash、14 桶 × 8，「targeting documents that are at least 75% similar」。
  - 全局（96 个 Common Crawl 快照一起）去重：最老快照「removed as much as 90% of the original base filtered data」，剩 4T tokens；350B 子集训练「little improvement over a model trained on the non-deduplicated data」。
  - 质量反转：留下的 10% 反而「actually of worse quality than the 90% of data that was removed」（更多广告、关键词列表、格式差）。
  - 改为**每个快照独立去重**：20T tokens，性能追平 RefinedWeb；作者假设收益来自超大重复簇（数十万文档），小簇（<~100）去重「can harm performance」。
- [LLM × DATA 综述](https://arxiv.org/html/2505.18458v2) §2 把去重分为样本级（MD5 哈希）、句级（Suffix Array）、近似哈希（SimHash/MinHash）、频率降权（SoftDeDup）、语义 embedding 聚类（SemDeDup）等。
- **本项目结论**：复用已有精确去重与 4 对 V/L 同场去重；**不做跨源全局语义去重**；跨源互证保留；同源近似重复只打 `near_dup_of` 标记。

## 3. RAG 特有的清洗/切片要点

- [Anthropic Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval)（页面标注 Sep 19, 2024；更新 Nov 26, 2025；许可未标注）：
  - 先把知识库切成「no more than a few hundred tokens」的 chunks；
  - 给每个 chunk 前置 50–100 token 的上下文再建 embedding 与 BM25 索引；
  - 报告结果：Contextual Embeddings 降低 top-20 检索失败率 35%；+ Contextual BM25 降低 49%；+ rerank（top-150 → top-20）降低 67%；
  - BM25 擅长「unique identifiers or technical terms」；并强调「Always run evals」。
- **本项目结论**：用**确定性上下文头**（来源/标题/章节/时间码）替代 LLM 生成上下文；中文混合检索先 BM25（FTS5 trigram + 术语别名），向量可选；用种子评测验证清洗前后 recall@5。
- [Databricks RAG 文档](https://learn.microsoft.com/en-us/azure/databricks/agents/tutorials/ai-cookbook/quality-data-pipeline-rag)：
  - chunking 策略：fixed-size「rarely works for production-grade applications」；推荐 paragraph-based、format-specific（Markdown headers）、semantic；
  - 考虑 chunk size、overlap、semantic coherence、metadata（source document name, section heading）。
- **本项目结论**：文字稿按时间码段（原子）合并 1–3 段；课本/Notion 按 H2/H3 小节；Discord 按消息；保留标题路径与 locator。

## 4. 对「中文多源小语料」的适用与不适用

**采用：**
- 解析/规范化 → 轻量过滤（只标记不静默删）→ 复用已有去重 → 结构化切片 → 确定性上下文头 → 元数据 + BM25/可选向量索引。
- 排除项落盘（`excluded.jsonl`，参考 datatrove `exclusion_writer` 与本项目已有 `discord_removed.jsonl`）。
- 双轨保存：`text_raw`（引用层，精确子串）+ `text_index`（检索层，规范化）；参考 Databricks「raw 保留」与 Anthropic「eval 验证」。

**不采用 / 要避免：**
- `PunctuationFilter` / 终端标点过滤 / `words_num_filter(min_words=50)` / `language_id_score_filter` / `perplexity_filter`：会误杀无标点 ASR、Discord 短句与中英混排。
- 对 `quote` 字段做 `punctuation_normalization_mapper`、繁简转换、去非中文字符：会让引文无法回查原文 → 只允许空白/零宽归一化，且规范化仅用于 `text_index`。
- 跨源 MinHash/语义去重：课本↔文字稿↔Notion↔Discord 是证据分级互证，不是重复；V/L 同场重叠只登记 `duplicate_of`。
- 用 LLM 改写/补标点/润色：v0 不做；ASR 模糊处只打 `asr_risk` 标记。
- PII：公开产物前扫描邮箱、他人昵称、平台 token（如小红书 `xsec_token`）；本地派生层可留原始但需标记。

## 5. 参考清单（许可与核验状态）

| 来源 | URL | 许可（2026-12-27 核对） | 借鉴点 | 不采用 |
|---|---|---|---|---|
| Data-Juicer | https://github.com/datajuicer/data-juicer | Apache-2.0（README + GitHub API） | 算子分层、命名、chunk/dedup 算子 | 200+ 算子、Ray、LLM mapper |
| NeMo Curator | https://github.com/NVIDIA/NeMo-Curator | Apache-2.0（README + GitHub API） | 阶段顺序、过滤/清洗/去重三档命名 | Ray/GPU、语义去重 |
| datatrove | https://github.com/huggingface/datatrove | Apache-2.0（GitHub API） | Document + blocks、`exclusion_writer`、PIIFormatter 步骤 | 112-hash MinHash、Slurm/Ray |
| FineWeb 论文 | https://arxiv.org/html/2406.17557v1 | 论文页面标 CC BY 4.0；数据集 ODC-By 1.0 | 去重消融、分快照去重、阈值验证 | 28B token 训练、Edu 分类器 |
| Anthropic Contextual Retrieval | https://www.anthropic.com/research/contextual-retrieval | 页面未标许可（未核实） | 上下文前缀、BM25 混合、rerank、always eval | LLM 生成上下文、prompt caching 成本方案 |
| Databricks RAG 管线 | https://learn.microsoft.com/en-us/azure/databricks/agents/tutorials/ai-cookbook/quality-data-pipeline-rag | 页面未标许可（未核实） | 阶段清单、metadata 四类、结构切片 | Spark 级处理、商业向量库 |
| Dolma | https://github.com/allenai/dolma | Apache-2.0（GitHub API）；数据集 ODC-BY | taggers → filters → dedup | 3T-token 工具 |
| LLM × DATA 综述 | https://arxiv.org/html/2505.18458v2 | 页面未核到（未核实） | 去重分类 | 大规模预训练实证 |

> 备注：本文件只记录工程方法；阈值与算子是否采用以本项目实测（清洗消融 + 评测）为准，不直接照搬。
