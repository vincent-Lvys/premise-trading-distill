# 检索基线 v0（`retrieval-v0`）

- 基线 ID：`retrieval-v0` ｜ 迭代：`ITER-20261229-04-retrieval-citations` ｜ 日期：2026-12-29
- 需求：`docs/requirements/REQ-20261229-04-retrieval-citations.md` §4.3–§4.6
- 黄金集：`evals/retrieval_golden.json` ｜ 结果文件：`evals/results/retrieval-v0.json`
- 声明：本基线仅用于检索质量评测与学习研究，不构成投资建议。

## 方法

- 数据：Iteration 2 清洗派生层 `data/cleaned/chunks.jsonl`（本地 gitignored，只读），共 18,364 个 chunk、103 个不同 `source_id`。该派生层由 Iteration 2 清洗管线从只读语料根 `$XINSHEN_CORPUS_DIR` 生成；检索包本身不读取原始语料，也不读取 `text_raw`。
- 索引：`src/premise_distill/retrieval/` 的 `RetrievalIndex.build` 逐 chunk 校验必填字段、`chunk_id` 唯一性、`source_id` 属于 manifest 真实来源且不在 `missing`、`file` 等于 manifest `path` 的 basename（缺稿 `XS-L24`、`XS-V08`、`XS-S01`–`XS-S03` 不入索引），并写入本地 SQLite 索引 `data/index.sqlite`（gitignored）。
- 检索：FTS5 `tokenize='trigram'` 提供候选；查询经 `config/cleaning.yaml` 的 `term_aliases` 双向扩展（如 `NQ↔纳指`、`SSMT↔SMT`、`DOL↔Draw on Liquidity`）；少于 3 个字符的短词（`NQ`、`ES`、`OB` 等）用 `LIKE` 兜底；候选按 IDF 加权的短语 / CJK 二元组 / 短词重叠重排，并按同来源名次做来源多样性折减，避免 top-5 chunk 被单一来源占满。命中只返回 `chunk_id`、`source_id`、`file`、`locator`、`score`，不返回任何正文。
- 指标：正例命中判定看前 `top_k=5` 条 chunk 的 `top_source_ids`（去重保序）是否与 `expected_source_ids` 有交集；`recall@5 = hits / 20`。同时检查每条返回命中能否解析到 manifest 真实来源；6 条负例检查是否返回编造或缺稿来源，以及是否命中 `forbidden_source_ids`。
- 确定性：`index_digest` 使用冻结公式（按 `chunk_id` 排序后对 `chunk_id`、`source_id`、`file`、`locator`、`sha256(text_index)` 求 SHA-256）；构建与评测均无时间戳、随机数或本机路径。

## 复现命令

```bash
# 1) 若本地没有 data/cleaned，可先用 Iteration 2 管线从只读语料根重建（需要导出 $XINSHEN_CORPUS_DIR）
python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --out data/cleaned --config config/cleaning.yaml --manifest knowledge/source_manifest.json

# 2) 构建本地索引（写 data/index.sqlite，本地 gitignored）
python3 scripts/build_index.py --cleaned data/cleaned --out data/index.sqlite --config config/cleaning.yaml --manifest knowledge/source_manifest.json

# 3) 运行检索评测（两次输出字节一致）
python3 evals/run_retrieval_eval.py --golden evals/retrieval_golden.json --index data/index.sqlite --cleaned data/cleaned --manifest knowledge/source_manifest.json --config config/cleaning.yaml --out evals/results/retrieval-v0.json
```

第 2、3 步不读取 `$XINSHEN_CORPUS_DIR`；只有第 1 步的可选重建需要它。

## 结果

| 指标 | 实测值 |
|---|---:|
| 正例查询数 `queries` | 20 |
| 命中 `hits` | 20/20 |
| `recall@5` | 1.00 |
| 阈值 `threshold_recall_at_5` | 0.90 |
| `threshold_met` | true |
| 已检查命中 `hits_checked` | 1300 |
| 未解析命中 `unresolved` | 0 |
| 缺稿来源命中 `missing_source_hits` | 0 |
| 来源解析率 `percent_resolved` | 100.0 |
| 负例 `negatives.queries` | 6 |
| 负例编造来源数 `fabricated_source_count` | 0 |
| 负例禁止来源命中用例 `forbidden_source_hit_cases` | 0 |
| 负例 `negatives.passed` | true |
| 索引 chunk 数 `index.chunks` | 18364 |
| 索引来源数 `index.sources` | 103 |
| `index_digest` | `bdaa8bdc7eba7aeaaf5ccb20346e2df07ac65e1c1432a739ecf7ff5a57cf00d8` |

- 20 条正例全部在 top-5 chunk 上命中期望来源（20/20，`recall@5 = 1.00`）。
- 正例与负例共检查 1300 条返回命中，全部解析到 manifest 真实来源（`unresolved=0`，`percent_resolved=100.0`），无缺稿来源命中。
- 6 条负例覆盖 3 条 `missing_source`（并集覆盖 4 个缺稿 ID：`XS-L24`、`XS-V08`、`XS-S02`、`XS-S03`）、1 条 `nonexistent_source`（`XS-V99`）、1 条 `off_topic`、1 条 `cross_system`；`fabricated_source_count=0`、`forbidden_source_hit_cases=0`、`negatives.passed=true`。
- 两次构建得到相同 `index_digest`，两次评测输出字节一致。

## 阈值

- `recall@5 ≥ 0.90`：即 20 条正例至少命中 18 条；v0 实测 `1.00`（20/20），满足。
- 来源解析率 `100%`：`unresolved=0`、`missing_source_hits=0`、`percent_resolved=100.0`，满足。
- 负例 `passed=true`：`fabricated_source_count=0` 且 `forbidden_source_hit_cases=0`，满足。
- 评测脚本退出码为 0 当且仅当以上三项同时满足；达到阈值要求的是 `0.90` 与 `100%` 两项硬指标。

## 局限

- 黄金集为 20 条正例 + 6 条负例的小规模种子集，期望来源来自 `evals/seed/retrieval_queries.json`；结果只反映种子上的可复现表现，不代表对其他问题的检索质量。
- 仅使用 FTS5 trigram + 别名 + 短词 LIKE + IDF 重排，属于词面检索；不做向量检索、rerank 或 LLM 查询改写（v0.2 候选），对同义改写、口语 ASR 误差和跨段推理的召回有限。
- `data/cleaned/chunks.jsonl` 是本地 gitignored 派生层；公开仓库不含索引与语料全文，复现需先在本地按 Iteration 2 管线生成（需要只读 `$XINSHEN_CORPUS_DIR`）。
- 检索只返回定位字段（`chunk_id`、`source_id`、`file`、`locator`、`score`），不含正文；引用与引文核验走独立的 `CitationValidator` 回查原始语料，二者不共用改写文本。
- 负例 `passed=true` 只表示未返回编造来源、缺稿来源或 `forbidden_source_ids`，不代表对离题 / 跨体系问题做了语义拒答；拒答与工作流在 Iteration 5–8 实现。
- 本基线只覆盖书面语料派生层（`data/cleaned/`），不读取行情、交割单等 L0 记录层数据，也不做行情验证。
- 素材与数字仅供学习研究，不构成投资建议。
