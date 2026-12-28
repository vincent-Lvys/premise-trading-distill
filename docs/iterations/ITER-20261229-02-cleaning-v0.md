# ITER-20261229-02：Iteration 2 — 语料清洗管线 v0

- 日期：2026-12-29
- 状态：**验收通过（AC1–AC8 8/8 通过）**
- Leader：主会话（team-lead）
- 迭代类型：代码/知识/评测迭代（分支 `iter/ITER-20261229-02-cleaning-v0`）
- 需求 ID 与 AC：`REQ-20261229-02-cleaning-v0`（v1.0 首次冻结，AC1–AC8 全部通过）
- 计划依据：`docs/development-plan.md` v0.4 §4 S1、§4.1（清洗方案 v0 与 7 条门禁）、§5 Iteration 2
- 触发：用户 2026-12-29 指示按整个开发计划连续开发、做好测试，直到全部功能完成

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、分配、组织需求/实现/QA/审校、按冻结 AC 终验、迭代记录与汇报；不写本迭代实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter2` | 撰写并冻结 REQ v1.0（AC1–AC8、检查块 C1–C8、数据契约）；不实现 |
| 知识工程师（构建） | `build-knowledge-iter1` | 清洗包 `src/premise_distill/cleaning/`（不含 `retrieval_smoke.py`）、`scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`config/cleaning.yaml`、spec / report / chunk-schema、`tests/test_cleaning.py`、`tests/fixtures/cleaning/`、`pyproject.toml` 可选依赖 PyYAML |
| 检索/评测工程师（构建） | `build-eval-iter1` | 最小 FTS5 trigram 索引与中文切词 `retrieval_smoke.py`、`scripts/eval_cleaning_retrieval.py`、raw vs cleaned 消融、`evals/results/cleaning-v0.json`、`tests/test_cleaning_ablation.py` |
| 独立测试/QA | `qa-iter2` | 按冻结 AC 写测试计划、独立执行 C1–C8（初测、写入 QA 产物后复跑、合成 fixture 修复后终态复测）、保存原始日志、出测试报告；非构建角色 |
| 领域审校 | `domain-review-iter2` | 独立核对 AC3 对账闭环、AC5 消融与阈值、AC6 切词、AC7 缺口、引用保真与体系边界；初审 1 项阻塞 P-1 → 复审通过；不参与实现 |
| 引用/合规审校 | `compliance-review-iter2` | 独立核对 AC1、AC2、AC4、AC8 合规（只读、引用回查、隐私、无原文/凭据）；初审 1 项阻塞 B-1 → 复审通过；不参与实现 |

> 计数：6 个不同子 agent + 主会话 Leader = 7 个不同 agent（≥5）；QA 与构建不同 agent；领域审校与合规审校均独立于构建与 QA。

## 内容范围

**范围**：实现确定性清洗管线 v0（S1）：复用 `transcripts_fixed` v6 与 Discord 去重版；解析/规范化/页眉页脚清理/低信息标记/结构切片/确定性上下文头；`text_raw`（引用层）与 `text_index`（检索层）双轨；排除项与重复项留档不静默丢数据；最小 FTS5 trigram 索引与中文切词验证；raw vs cleaned 检索消融；门禁 1–7 全部通过。派生层 `data/cleaned/`（4 文件）与索引本地 gitignored、不提交；公开仓库只提交脚本/规范/聚合统计/合成 fixtures。

**范围外**：正式检索器/引用校验器（Iteration 4）、规则库（Iteration 3）、工作流/Skill（Iteration 5–8）；不做 LLM 改写/翻译/补标点/润色；不做跨源语义去重；不改原始语料；不提交清洗后全文/索引/`data/`；不打 tag/Release（属 Iteration 9）。

## 输入证据

- `docs/development-plan.md` v0.4 §4.1 清洗方案 v0、7 条门禁、各来源细则；
- `CLAUDE.md` §2.4 清洗规范；
- Iteration 1 产出：`knowledge/source_manifest.json`（sources 109 + missing 5）、`evals/seed/retrieval_queries.json`（20 条）、`evals/seed/citation_cases.json`（valid 5 / invalid 5）、`docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`；
- 只读语料 `$XINSHEN_CORPUS_DIR`（运行前后按 manifest 对 109 个来源 SHA-256 快照差异 0）。

## QA 测试报告摘要

- 独立测试/QA：`qa-iter2`（未参与实现）。
- 产物：
  - 测试计划：`docs/testing/ITER-20261229-02-cleaning-v0-test-plan.md`；
  - 测试报告：`docs/testing/ITER-20261229-02-cleaning-v0-test-report.md`（含 §9 写入 QA 产物后复跑记录、§10 合成 fixture 修复后终态复测记录）；
  - 原始日志：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log`（初测 + 写入 QA 产物后复跑）、`C1-C8-retest.log`（合成 fixture 修复后复跑）。
- 结论：**AC1–AC8 全部通过（8/8）**，初测、复跑与合成 fixture 修复后终态复测一致，无失败项。
  - AC1：交付物齐备；config 六键合法（`max_segments_per_chunk=3`、`max_chunk_chars=1200`）；AST 仅标准库 + `premise_distill` + 已声明可选 `yaml`；两次运行输出树一致 `tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2`（files=4）；`data/cleaned/` 与重跑一致；`manifest.json` 无日期；`corpus_diff=0`；`verify --check determinism` exit 0；`pytest -k deterministic` 5 passed；
  - AC2：`segments=23530`、`chunks=18364`、`valid_quotes=5/5`（CC-01/02/03/04/05 同 `source_id`+`file` 的 `text_raw` 归一化精确子串）；`raw_hash`/单双单元/多单元组合/context_header 双轨全部校验通过；`verify --check provenance` exit 0；
  - AC3：`manifest` `input_units=23530 == indexed 17115 + excluded 2570 + duplicate 204 + merged 3641`、`chunks=18364`；`excluded.jsonl` 2,570 行与 excluded 单元集合一致且每条含 unit_id/source_id/locator/reason；`indexed`+`merged` 恰被 chunks 覆盖、excluded/duplicate 不进 chunks；`verify --check accounting` exit 0；
  - AC4：`verify --check hygiene` exit 0（`chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13`）；5 个页眉/元数据标记在 `text_index` 0 命中且语料侧 65/65、26/26 存在（非空转）；`git check-ignore` 确认 chunks 被忽略；`git ls-files` 不含 `data/` 及禁用路径；公开交付物扫描 48 文件 `violations=0`；fixture 13 文件 12,998 字节（≤200KB）、路径无 `@`、无禁用子目录；
  - AC5：`raw_recall_at_5=0.95`（19/20，唯一未命中 RQ-12）、`cleaned_recall_at_5=1.00`（20/20）；阈值 `1.00 ≥ 0.90` 且 `1.00 ≥ 0.95×0.90=0.855`；`evals/results/cleaning-v0.json` 20 条结果、id 与种子一致、hit 与 top 列表一致、无原文键/长字符串；报告 `## ablation` 一致；
  - AC6：`pytest tests/test_cleaning.py -k tokenizer -q` 5 passed（≥4）；覆盖 FTS5 `trigram` 中文查询、NQ/ES/OB 短术语别名扩展、Micro/Macro Time、SSMT/SMT、Kill Zone；config `term_aliases` 8 项齐备；
  - AC7：报告 `## gaps` 6/6（缺稿 L24/V08/S01–S03 含 S02、小红书正文缺失、X 仅 8 条、B站动态无正文、课本 27 条旧稿引语、Discord 纯符号 344 vs 69）；`verify --check gaps` exit 0（`gaps_len=1229`）；
  - AC8：`pytest -q` 85 passed（≥30）；原有 5 个测试文件单独运行 43 passed（无回归）；`tests/test_cleaning*.py` 2 文件全绿；`verify --all` 与 `--check all` 五项 PASS；三文档 79/83/81 行且关键词/标题齐备；扫描 48 文件 0 违规；`git ls-files` 无 `data/`。
- 清洗实测汇总（`data/cleaned/manifest.json`）：`input_units=23530`、`indexed=17115`、`excluded=2570`、`duplicate=204`、`merged=3641`、`chunks=18364`；按类型：video_transcript 4,137、discord_dedup 18,813、notion_page 271、textbook 264、xiaohongshu_notes 24、bilibili_dynamics 12、x_tweets 8、official_website 1。排除原因：`too_short` 2,317、`chitchat` 94、`low_info_symbols` 69、`low_info_url` 54、`metadata_only_link_only` 24、`metadata_only_no_text` 12。

## 独立审校结果

- **领域审校**（`domain-review-iter2`，2026-12-29，未参与实现）：初审 **不通过（1 项阻塞 P-1）**——`docs/sources/cleaning-report-v0.md` `## accounting` 写「Discord 9 条长消息切成 25 个单元」，独立复算实为 **11 条**（3 条各 3 段 + 8 条各 2 段 = 25 个 `split_long_unit` 单元；18,799 + 14 = 18,813），与同节自相矛盾，违反「数字以脚本实测为准」。另有非阻塞 P-2（`## ablation` 保留口径应区分查询级 19/19 与严格 top-5 来源集合 18/19，RQ-20 的 `XS-WEBSITE` 排名移出但 chunk 仍在索引）及 S 建议。构建角色仅修订报告后，审校复审 **通过**（0 剩余阻塞项；P-1、P-2 关闭；复跑 `verify --all` 五项 PASS、`gaps_len=1229`；`data/cleaned/` 与结果 JSON 哈希未变）。报告：`docs/reviews/ITER-20261229-02-cleaning-v0-domain-review.md`。
- **引用/合规审校**（`compliance-review-iter2`，2026-12-29，未参与实现）：初审 AC1、AC2、AC4 ①②③、AC8 合规部分通过，但 **不通过（1 项阻塞 B-1）**——`tests/fixtures/cleaning/` 13 文件中 11 个含语料原文片段（8 字符滑窗 CJK 覆盖 745/6,526 字符=11.4%，最长 96 字符页眉整行，含真实种子引文、Notion 续文、真实 note_id/标题/推文/B站时间等），不满足 REQ「合成 fixture，不含语料原文」。构建角色将 13 个 fixture 全部改写为自造合成内容（12,998 字节；虚构标题/句子/ID 如 100000000000000001、1999 年日期、合成引文；仅保留 `本地 Whisper` 等必要标记 token）并同步更新 `tests/test_cleaning.py` / `tests/test_cleaning_ablation.py`（非阻塞 N-2 一并关闭）；审校复审 **通过**（同一 8 字符 CJK 滑窗口径 fixture 命中降至 18/6,331 字符=0.28%，仅 `本地 Whisper` 2 处、最长 9 字符，≥3 CJK 口径 0 命中，任意字符最长同串 36 字符为 JSON 结构串；无成句/真实标题/真实 ID/真实日期/真实引文残留；C1/C2/C4/C8 复跑全部 PASS，`verify --check all` 五项 PASS，`pytest -q` 85 passed，`data/cleaned/`、`evals/results/cleaning-v0.json`、109 个语料来源哈希不变）。报告：`docs/reviews/ITER-20261229-02-cleaning-v0-compliance-review.md`。
- 非阻塞残留（审校记录、不阻断本迭代）：N-1 报告第 14 行「所有输出不含本机绝对路径」表述对 data 层两个课本来源 unit 的 `text_raw` 不严格成立（源内容自带盘符路径串保留，流水线生成字段无本机路径），建议后续迭代处理；N-3 为审校间引用同步项（领域复审已确认报告 L37 为 11 条/25 单元/18,813）；N-4 为提交入库后按 `git ls-files` 复扫提示（本记录下方交付后复核已执行）。
- 两位审校均不代签 QA 结论与 Leader 终验；QA 不代签审校结论。

## Leader 逐条验收

| AC | 结论 | 验收证据 |
|---|---|---|
| **AC1** 确定性/只读/交付物 | 通过 | QA C1 exit 0 `AC1 PASS tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 files=4`（初测/复跑/终态复测一致）；`verify determinism PASS corpus_diff=0`；Leader 预检与终检同结果；`pytest -k deterministic` 5 passed |
| **AC2** 可追溯/引用回查 | 通过 | QA C2 exit 0 `AC2 PASS segments=23530 chunks=18364 valid_quotes=5/5`；`verify provenance PASS`；合规审校独立复核 locator/context_header/种子回查通过 |
| **AC3** 不静默丢数据 | 通过 | QA C3 exit 0 `AC3 PASS {...} chunks=18364 excluded_rows=2570`；`verify accounting PASS`；领域审校独立复算对账闭环与排除原因分布通过（P-1 更正后） |
| **AC4** 无污染/合规 | 通过 | QA C4 exit 0 `AC4 PASS scanned=48 violations=0`；`verify hygiene PASS marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13`；B-1 修复后合规复审通过（fixture 12,998 字节、CJK 重合 0.28% 仅标记词、≥3 CJK 0、无真实语料残留） |
| **AC5** 检索消融 | 通过 | QA C5 exit 0 `AC5 PASS raw_hits=19/20 cleaned_hits=20/20`（raw 0.95 / cleaned 1.00，阈值通过）；领域审校独立复核 20 条结果与阈值通过 |
| **AC6** 中文切词 | 通过 | QA C6 exit 0 `AC6 PASS tokenizer_passed=5`；`pytest -k tokenizer` 5 passed；config 8 项别名齐备；领域审校复核通过 |
| **AC7** 缺口登记 | 通过 | QA C7 exit 0 `AC7 PASS`；gaps 6/6；`verify gaps PASS gaps_len=1229`；领域审校核对 6 项语义通过 |
| **AC8** 综合测试与合规 | 通过 | QA C8 exit 0 `AC8 PASS pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0`；`verify --all` 与 `--check all` 五项 PASS；`pytest -q` 85 passed；三文档齐备；`git ls-files` 无 `data/`；合规审校复核通过 |

## 失败 / 遗留

- 已关闭：① 领域审校 P-1（报告长消息拆分 9 条 → 更正为 11 条=3×3+8×2、25 单元、18,799→18,813）与 P-2（保留口径精确化），复审通过；② 合规审校 B-1（测试 fixture 非纯合成 → 13 文件全部改写为自造合成文本，测试同步更新，N-2 一并关闭），复审通过；③ 构建期间 C1 相对导入被 AST 检查误报为第三方模块、`verify --check hygiene` 在真实语料 `text_index` 检出 `xsec_token` 取值形状，均已由构建角色修复（改绝对导入；`text_index` 掩码令牌）并复测通过。无未关闭失败项。
- 非阻塞遗留：N-1 报告「所有输出不含本机绝对路径」表述对 data 层两个课本来源 `text_raw` 不严格成立（流水线生成字段无本机路径；源内容自带盘符路径串保留），列为后续迭代处理项；未打 tag/Release（属 Iteration 9）。

## 来源引用

- `docs/development-plan.md` v0.4 §4 S1、§4.1、§5 Iteration 2
- `CLAUDE.md` §2.4 清洗规范
- `docs/requirements/REQ-20261229-02-cleaning-v0.md` v1.0 §4–§6、§5.1 C1–C8
- `docs/iterations/ITER-20261229-01-sources-audit.md`、`knowledge/source_manifest.json`
- `docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、`docs/sources/chunk-schema.md`
- QA/审校报告路径见上；语料只读根 `$XINSHEN_CORPUS_DIR`

## 产物路径

- `src/premise_distill/cleaning/`（`__init__.py`、`config.py`、`normalize.py`、`parse.py`、`pipeline.py`、`retrieval_smoke.py`、`verify.py`）
- `scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`scripts/eval_cleaning_retrieval.py`
- `config/cleaning.yaml`
- `docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、`docs/sources/chunk-schema.md`
- `tests/test_cleaning.py`、`tests/test_cleaning_ablation.py`、`tests/fixtures/cleaning/`（13 个合成文件）
- `evals/results/cleaning-v0.json`
- `docs/testing/ITER-20261229-02-cleaning-v0-test-plan.md`、`-test-report.md`、`docs/testing/ITER-20261229-02-cleaning-v0-raw/`
- `docs/reviews/ITER-20261229-02-cleaning-v0-domain-review.md`、`docs/reviews/ITER-20261229-02-cleaning-v0-compliance-review.md`
- `docs/requirements/REQ-20261229-02-cleaning-v0.md`、`docs/iterations/ITER-20261229-02-cleaning-v0.md`
- 本地派生层（gitignored，不提交）：`data/cleaned/segments.jsonl`、`chunks.jsonl`、`excluded.jsonl`、`manifest.json`

## 交付后复核

- 提交 `d14f442`（含本迭代 41 个文件）后，Leader 在提交态按 REQ §5.1 重跑 C1–C8：`POST_EXIT=0`，`AC1 PASS` … `AC8 PASS`（`pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0`、`AC4 PASS scanned=48 violations=0`）；`python3 -m pytest -q` → `85 passed`；CI 同口径追踪文件隐私扫描 `TRACKED 108 PROBLEMS 0`（无禁用路径、无个人邮箱、无凭据形状）；`git ls-files` 不含 `data/`；`data/` 仅本地派生层并被 .gitignore 忽略。
