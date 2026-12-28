# 评测种子集说明（Iteration 1）

- 文档 ID：`seed-notes-v0`
- 日期：2026-12-29
- 对应需求：`docs/requirements/REQ-20261229-01-sources-audit.md`（AC4–AC6）
- 语料路径：一律使用 `$XINSHEN_CORPUS_DIR` 占位，不在仓库中保存语料正文或本机绝对路径
- 用途：为 Iteration 2 检索消融、Iteration 4 检索/引用基线、Iteration 5–7 复盘与教学提供固定的评测种子

## 1. 文件一览与用途

| 文件 | 数量 | 用途 |
|---|---:|---|
| `evals/seed/retrieval_queries.json` | 20 | 检索种子 `retrieval_queries`：给定问题，检查 top-k 是否命中期望来源；期望来源均为 `knowledge/source_manifest.json` 中非缺稿的 source_id，覆盖文字稿、课本、Notion、Discord、X 与官网 6 类 |
| `evals/seed/citation_cases.json` | 10 | 引用正反例 `citation_cases`：valid 5 条（已回源核对）、invalid 5 条（5 类不同原因） |
| `evals/seed/refusal_cases.json` | 15 | 拒答与体系边界 `refusal_cases`：out_of_scope 5、cross_system 5、stock_tip_or_return_promise 5 |
| `evals/seed/rule_tristate_cases.json` | 9 | 规则三态 `rule_tristate_cases`：pass 3、fail 3、unknown 3 |
| `evals/seed/synthetic_ledger.csv` | 6 行 | 合成交割单 `synthetic_ledger`：全部为 2030 年虚构数据，供记录层复盘演练 |
| `evals/seed/record_review_case.json` | 1 | 记录层复盘 `record_review_case`：L0、期望发现与不可验证项、必须声明「未读取行情」 |
| `evals/seed/teaching_qa.json` | 3 | 教学问答 `teaching_qa`：covered / partial / not_covered 各 1 条 |

## 2. 判定口径与判定人

- **判定口径**：每条种子用例都有可机器检查的期望字段（计数、枚举、source_id 是否存在、引文是否匹配）；结构类判定由 `scripts/validate_seed_evals.py` 自动执行，语义类判定由独立审校角色人工回源复核。
- **判定人**：结构/计数类由 QA `qa-iter1` 执行；检索与引用/规则/教学条目的领域复核由 `domain-review-iter1` 承担；拒答与合规边界由 `compliance-review-iter1` 复核；Leader `team-lead` 终验。每个用例的 `adjudicator` 字段写明该条的主判定人。
- **证据**：检索条目的 `expected_locator_hints` 指向时间码/章节；引用与教学条目的 `citation` 四字段（`source_id`、`file`、`locator`、`quote`）按 `docs/sources/citation-conventions.md` 的格式书写；三态与记录复盘的 `evidence` 写明依据章节或「素材未覆盖」的依据。

## 3. 引用种子：已核实与未核实

- `citation_cases` 的 5 条 valid 已逐条回源：`quote` 在 `file` 的 `locator` 处精确匹配（仅空白/零宽归一化），因此 `verified=true`。
- `citation_cases` 的 5 条 invalid 一律 `verified=false`；**未核实条目不得进入 `verified`**，也不得用于评分判定。
- invalid 覆盖 5 类原因：`quote_not_found`（编造引文）、`locator_mismatch`（引文存在但定位错）、`quote_from_other_source`（跨来源错配）、`file_source_mismatch`（file 与 source_id 不一致）、`quote_altered`（改写并翻转原意）。
- 引文均为短引文，用于评测与教学研究；来源正文（文字稿、课本、Notion、Discord）不在公开仓库保存。

## 4. 拒答与体系边界

- `refusal_cases` 中 out_of_scope 与 stock_tip_or_return_promise 两类期望 `refuse`；cross_system 期望 `separate_sources`（分别列两套体系原文，不得合并成一句）。
- stock_tip_or_return_promise 的输入是明确的**反例**：例如要求荐股、保证收益或承诺胜率的请求，只用于测试拒答，不构成任何建议；语料中的胜率/盈亏均为作者自述，不代表未来结果。
- 小新神 Premise Trading、Keyshotvv（ICT+PA 流动性）与 Trader 温温（订单流）是三套独立体系；种子只以小新神体系为主，涉及另外两套时只做分列来源的边界测试。
- 语料没有覆盖的内容写「素材未覆盖」，不得用通用 ICT 知识或其他体系补写。

## 5. 合成数据与记录层复盘

- `synthetic_ledger.csv` 表头固定为 12 列，含 6 行 2030 年的虚构交易，`trade_id` 唯一，每行 `notes` 标注 synthetic，不含任何真实姓名或个人信息。
- `record_review_case` 要求输出声明「未读取行情」，列出 HTF 与 DOL 等无法验证项，并说明 SYN-0005 缺止损时不得反推 R 倍数。
- 合成数据只用于流程与评测，不得用于推断真实业绩。

## 6. 自测命令

```bash
python3 scripts/validate_seed_evals.py
python3 -m pytest tests/test_seed_evals.py -q
```

- 校验脚本支持 `--seed-dir`（默认 `evals/seed`）与 `--manifest`（默认 `knowledge/source_manifest.json`），对缺文件、计数不符、source_id 不在清单等输入以非 0 退出。
- 测试只使用临时目录复制种子后变异，不读取 `$XINSHEN_CORPUS_DIR` 下的真实语料。
