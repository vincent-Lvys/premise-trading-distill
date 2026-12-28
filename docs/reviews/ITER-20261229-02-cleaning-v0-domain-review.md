# ITER-20261229-02 领域独立审校报告（Iteration 2：语料清洗管线 v0）

- 日期：2026-12-29（初审）；复审日期：2026-12-29（见 §7 复审记录）
- 审校角色：`domain-review-iter2`（领域审校；独立于构建与 QA，未参与本迭代任何实现，未参与 QA 执行）
- 迭代 / 分支：`ITER-20261229-02-cleaning-v0`（分支 `iter/ITER-20261229-02-cleaning-v0`）
- 冻结依据：`docs/requirements/REQ-20261229-02-cleaning-v0.md` v1.0（§2 硬约束、§4 数据契约、§5 AC3/AC5/AC6/AC7、§6 验收方法与数据口径）
- 职责依据：REQ §6「`domain-review-iter2` 复核 AC3、AC6、AC7 与 AC5 消融（对账闭环、切词、缺口登记、召回与阈值）」及任务要求「清洗保真 / 不混体系」
- 审校对象（仓库相对路径）：
  - `docs/requirements/REQ-20261229-02-cleaning-v0.md`
  - `docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、`docs/sources/chunk-schema.md`、`docs/sources/corpus-audit-v0.md`
  - `docs/development-plan.md` §4.1、§5 Iteration 2
  - `config/cleaning.yaml`、`evals/seed/retrieval_queries.json`、`evals/seed/citation_cases.json`、`evals/results/cleaning-v0.json`
  - `data/cleaned/`（`segments.jsonl`、`chunks.jsonl`、`excluded.jsonl`、`manifest.json`，本地派生层，只读）
  - `src/premise_distill/cleaning/`、`scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`scripts/eval_cleaning_retrieval.py`、`tests/test_cleaning.py`、`tests/test_cleaning_ablation.py`（只读核对实现与测试）
  - 只读语料根 `$XINSHEN_CORPUS_DIR`（只读回源与本底计数）
- 审校方式：只读审阅 + 独立复跑 + 独立脚本复算。
  - 复跑命令：`python3 scripts/verify_cleaning.py --check accounting`、`--check gaps`、`--all`、`--check all`；`python3 -m pytest tests/test_cleaning.py -k tokenizer -q`、`-k deterministic -q`；`python3 scripts/eval_cleaning_retrieval.py --queries evals/seed/retrieval_queries.json --raw --cleaned --out /tmp/domain_review_cleaning_v0.json`（结果先写临时文件，再与仓库内 `evals/results/cleaning-v0.json` 做 `cmp` 与 sha256 比对，避免改写结果文件）。
  - 独立脚本：从 `data/cleaned/` 重算全部对账、来源去向、排除原因、排除规则合法性、chunk 覆盖与合并约束、标记分布、正文长度统计；从 `$XINSHEN_CORPUS_DIR` 重算本底计数（Discord 超长消息、纯符号、去重前后、术语出现次数）；抽查双轨保真（按 locator 重读源文件比对 `text_raw`）。
  - 独立性：未执行任何 git 写操作；未修改实现、配置、测试、结果文件、REQ、QA 产物或语料；唯一写入为本报告；本报告不含语料原文。全部只读命令运行前后，`data/cleaned/` 四文件与 `evals/results/cleaning-v0.json` 的 sha256 不变；按 `knowledge/source_manifest.json` 对 109 个来源文件计算的哈希摘要（`87910884fa47f838436e24b42bd525e0a755ac72b14d0db10f6abe3f51fa95db`）运行前后差异 0。

## 结论

**最终结论（复审后，2026-12-29）：「通过」**——初审 1 项阻塞项 P-1 已由构建角色更正并经复审关闭，P-2 亦已关闭，**0 项剩余阻塞项**（复审证据见 §7 复审记录）。

### 初审结论（2026-12-29，保留历史）：不通过（1 项阻塞项）

- **阻塞项 P-1（AC3 证据报告计数与实测不一致）【已关闭，见 §7】**：`docs/sources/cleaning-report-v0.md:37`（`## accounting`）写「长单元拆分：Discord **9 条**超过 `max_chunk_chars` 的消息被切成 25 个 `@<id> @char:start-end` 单元」。独立实测：`discord_xinshen_dedup.jsonl` 18,799 条消息中 `content` 长度 > 1,200 的有 **11 条**（1,220–2,867 字符），其中 3 条各切 3 段、8 条各切 2 段，共 **25 个** `split_long_unit` 单元；`18,799 + (25 − 11) = 18,813`，与 `segments.jsonl` 的 Discord 单元数 18,813 一致；而「9 条 → 25 个」隐含 +16 个单元，与同节 Discord 18,813 自相矛盾。该计数不是脚本实测输出，违反 REQ §2（`:50`）「数字以脚本实测为准：报告与 `evals/results/cleaning-v0.json` 的数字必须来自实际运行输出，禁止手写估算」与 REQ §6（`:488`）「数据口径……不一致即不通过」。**修复要求**：由构建角色将 `cleaning-report-v0.md:37` 的「9 条」更正为「11 条」（建议同时写明「3 条各 3 段 + 8 条各 2 段 = 25 个单元」）；无需改动清洗实现、`config/cleaning.yaml`、`data/cleaned/`、测试或 `evals/results/cleaning-v0.json`，无需重跑清洗。更正后本报告其余结论不变，可复签「通过」。
- **其余领域验收全部通过**：AC3 ①–④、AC5 ①–⑥、AC6 ①–④、AC7 ①–② 的全部数据层与脚本子检查满足（C3/C5/C6/C7 均退出 0；`verify_cleaning.py --all` 与 `--check all` 五项 PASS）；清洗保真与体系边界通过（23,530 个 segment / 18,364 个 chunk 对账闭环；排除规则 2,570/2,570 逐条核验；双轨抽查一致；109 个来源全为小新神语料，无 Keyshotvv / Trader 温温来源；课本 264/264 标 `doc_origin:textbook_synthesis`，Prop Firm 手册 61/61 标 `doc_origin:third_party_manual`）。报告除 `:37` 外的可复核数字与实测一致（见 §2.5）。

### 复审结论（2026-12-29）：「通过」

- 构建角色按初审要求更正 `docs/sources/cleaning-report-v0.md:37`：现为「Discord **11 条**超过 `max_chunk_chars` 的消息被切成 25 个 `@<id> @char:start-end` 单元（3 条各 3 段 + 8 条各 2 段 = 25 个 `split_long_unit` 单元；18,799 条消息 → 18,813 个 Discord segment，+14；源 `content` 长度 1,220–2,867 字符）」，与初审独立实测完全一致，**P-1 关闭**。
- `:58` 保留口径已按 P-2 改写为「按查询级命中状态 19/19；按期望来源仍在 cleaned top-5 的严格集合口径 18/19，唯一差异 RQ-20 的 `XS-WEBSITE` 从 raw top-5 退出 cleaned top-5（`XS-X` 仍在、查询仍命中；`XS-WEBSITE` 的 1 个 chunk 仍在索引中，未被清洗删除）」，与 §2.2 独立复算一致，**P-2 关闭**。
- `:83`（gaps 第 6 项）已按 S-3 改写为引用 `_distill_20261226/dedupe.py` 与 `dedupe_stats.json` 字段的去重前口径并注明 README/dedupe_report 措辞差异；数字 344 / 343 / 69 未变，**S-3 已采纳**。
- 复审复跑：`verify_cleaning.py --all` 五项 PASS、退出 0（`verify gaps: PASS (gaps_len=1229)`、`verify accounting: PASS (...)`）；`verify_cleaning.py --check gaps` 与 `--check accounting` 均 PASS、退出 0；`data/cleaned/` 四文件与 `evals/results/cleaning-v0.json` 的 sha256 与初审快照一致（未因文档修改而变动）。
- **剩余阻塞项：0**。最终结论：**通过**。

## 1. 逐项检查表总览

| # | 检查项（REQ 条款） | 结论 | 证据摘要 |
|---|---|---|---|
| 1 | AC3 ① disposition 合法、manifest 六整数、对账等式 | 通过 | manifest 与 `segments.jsonl`/`chunks.jsonl` 实测一致：23,530 = 17,115 + 2,570 + 204 + 3,641；chunks 18,364（§2.1） |
| 2 | AC3 ② `excluded.jsonl` 行数/字段/集合一致、不入 chunk | 通过 | 2,570 行；字段非空；unit_id 集合与 `disposition=excluded` 完全相等；chunks 中 excluded 0（§2.1） |
| 3 | AC3 ③ 去向闭环（单单元=indexed / 多单元=merged / 覆盖一次） | 通过 | 17,115 单单元 + 1,249 多单元（106×2 + 1,143×3）；`unit_ids` 覆盖零缺失/零重复/零多余；duplicate 不入 chunk（§2.1） |
| 4 | AC3 ④ `verify_cleaning.py --check accounting` 退出 0 | 通过 | `verify accounting: PASS (...)`，`ACCOUNTING_EXIT=0` |
| 5 | AC5 ① 评测命令退出 0、查询集 20 条 | 通过 | `queries=20 raw_hits=19/20 raw_recall_at_5=0.9500 cleaned_hits=20/20 cleaned_recall_at_5=1.0000`，退出 0；结果与仓库 JSON 逐字节一致（§2.2） |
| 6 | AC5 ② 消融定义（raw=segments.text_raw；cleaned=chunks.text_index；同 tokenizer 与 `term_aliases`） | 通过 | `eval_cleaning_retrieval.py:100-176` 与 `retrieval_smoke.py` 核对；两种模式共用 `SmokeIndex` 与同一 `term_aliases`（§2.2） |
| 7 | AC5 ③ 阈值 `cleaned ≥ 0.90` 且 `≥ raw×0.90` | 通过 | 1.00 ≥ 0.90；1.00 ≥ 0.95×0.90 = 0.855 |
| 8 | AC5 ④ 结果 JSON 结构与无原文约束 | 通过 | 20 条 id 与种子一致；top 列表 ≤5；hit 与列表一致；recall = 命中数/20；无 `text`/`text_raw`/`text_index`/`quote`/`content` 键、最长字符串 ≤300；`verification` 不存在（REQ 为「若存在」） |
| 9 | AC5 ⑤ 报告含 `## ablation` 并记录 20 条、raw/cleaned recall@5 与阈值结论 | 通过 | `cleaning-report-v0.md:52-60` |
| 10 | AC5 ⑥ 独立审校复核消融结果与阈值并留痕 | 通过 | 本节 + §2.2 + 本报告；附非阻断观察 P-2（复审已关闭）、S-1 |
| 11 | AC6 ① `pytest tests/test_cleaning.py -k tokenizer -q` 退出 0 且 passed ≥ 4 | 通过 | `5 passed, 24 deselected, 1 warning`，`TOKENIZER_EXIT=0`（§2.3） |
| 12 | AC6 ② 单测覆盖 trigram / NQ / ES / OB / 别名扩展 / Micro / Macro Time / SSMT / SMT / Kill Zone | 通过 | `tests/test_cleaning.py:628-734` 5 个 tokenizer 测试逐项核对（§2.3） |
| 13 | AC6 ③ `config/cleaning.yaml` `term_aliases` 含 8 个必含键 | 通过 | 8/8 命中（`config/cleaning.yaml:61-136`） |
| 14 | AC6 ④ 报告含 `## tokenizer` 节 | 通过 | `cleaning-report-v0.md:62-72` |
| 15 | AC7 ① 报告 `## gaps` 登记 6 项且数字正确 | 通过 | 6/6 命中；6 项数字独立复核一致（§2.4；gap 6 措辞见 S-3） |
| 16 | AC7 ② `verify_cleaning.py --check gaps` 退出 0 | 通过 | 初审 `verify gaps: PASS (gaps_len=884)`，`GAPS_EXIT=0`；复审（报告 gaps 第 6 项改写后）`PASS (gaps_len=1229)`，退出 0（§7） |
| 17 | 清洗保真：双轨分离、`text_raw` 原样、`context_header` 不入 quote | 通过 | `verify provenance` PASS（23,530 / 18,364 / 5/5）；抽查 9 类记录一致（§3.1） |
| 18 | 清洗保真：排除规则逐条核验、无过度过滤 | 通过 | 2,570/2,570 与声明 reason 相符；chitchat 最长 177 字符，too_short 均 `text_index` ≤4 字符（§3.2） |
| 19 | 清洗保真：重复场次闭环、合并约束、`asr_risk` 对齐修复日志 | 通过 | 204 duplicate；1,249 多单元 chunk 0 违规；`asr_risk` 1,630 与修复日志唯一 `(file,time)` 对完全一致（§3.3） |
| 20 | 不混体系：来源边界、`doc_origin` 标注、第三方手册、无 Keyshotvv/温温进入 | 通过 | 109 来源 0 外部体系；课本 264/264、第三方 61/61 标注；派生层 0 Keyshotvv 来源（§3.4） |
| 21 | 数据口径：manifest / 报告 / 结果 JSON 数字一致、报告数字实测 | 通过（复审后；初审 **不通过（P-1）** 已关闭） | 初审：`cleaning-report-v0.md:37`「9 条」应为「11 条」（P-1）；复审：构建已改为「11 条（3×3 + 8×2 = 25；18,799 → 18,813）」，与实测一致，其余数字一致（§2.5、§7） |

## 2. 逐项核对与证据

### 2.1 AC3 不静默丢数据 / 对账闭环（门禁 3）

**命令复跑**：

```text
$ export XINSHEN_CORPUS_DIR=/mnt/e/XinShenTrades   # 只读语料根
$ python3 scripts/verify_cleaning.py --check accounting
verify accounting: PASS (input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570)
ACCOUNTING_EXIT=0
```

**独立脚本复算（不调用 `verify_cleaning.py`）**：

```text
manifest.json = {"input_units":23530,"indexed":17115,"excluded":2570,"duplicate":204,"merged":3641,"chunks":18364}
len(segments.jsonl)=23530  len(chunks.jsonl)=18364  len(excluded.jsonl)=2570
dispositions: excluded 2570, merged 3641, indexed 17115, duplicate 204（合计 23530）
单位去向（来源类型）：
  video_transcript  4137 = merged 3641 + indexed 195 + duplicate 204 + excluded 97
  discord_dedup    18813 = indexed 16380 + excluded 2433
  notion_page        271 = indexed 269 + excluded 2
  textbook           264 = indexed 262 + excluded 2
  x_tweets             8 = indexed 8
  official_website     1 = indexed 1
  bilibili_dynamics   12 = excluded 12
  xiaohongshu_notes   24 = excluded 24
排除原因（excluded.jsonl，2,570 行）：
  too_short 2317（Discord 2310 + 文字稿 3 + 课本 2 + Notion 2）
  chitchat 94（文字稿）  low_info_symbols 69（Discord）  low_info_url 54（Discord）
  metadata_only_link_only 24（小红书）  metadata_only_no_text 12（B站）
字段非空 2570/2570；excluded 的 unit_id 集合 == disposition=excluded 单元集合：True
chunk unit_ids 长度分布：{1: 17115, 2: 106, 3: 1143}；多单元 chunk 全部为 video_transcript（1,249 个）
多单元 chunk 覆盖的 merged 单元：3,641；chunks 覆盖检查：缺失 0 / 多余 0 / 重复覆盖 0
chunk 内 excluded 单元 0；chunk 内 duplicate 单元 0；单单元=indexed/多单元=merged 不符 0；多单元跨 source/file 0
```

- AC3 ①：manifest 六个顶层键均为整数；`input_units == len(segments) == indexed + excluded + duplicate + merged`（23,530）；各项等于 segments 实际计数；`chunks == len(chunks.jsonl) == 18,364`。
- AC3 ②：`excluded.jsonl` 行数 2,570 == `excluded` 计数；每条含非空 `unit_id`、`source_id`、`locator`、`reason`；`unit_id` 集合与 `disposition=excluded` 集合完全相等；excluded 单元不出现在任何 chunk 的 `union(unit_ids)` 中。
- AC3 ③：单单元 chunk 的单元 `disposition=indexed`，多单元 chunk（`unit_ids` 长度 2–3）的单元 `disposition=merged`；`indexed + merged` 的 20,756 个单元被 `chunks.jsonl` 的 `unit_ids` 恰好覆盖一次（无缺失、无重复、无多余）；`duplicate` 单元 0 进入 chunk。
- AC3 ④：`verify_cleaning.py --check accounting` 退出 0。
- 与报告 `## accounting`（`cleaning-report-v0.md:29-38`）交叉核对：上述全部计数与来源去向、排除原因分布、重复场次分布（`XS-V06` 91、`XS-V21` 60、`XS-V22` 21、`XS-V24` 32）、多单元 chunk 构成（106×2 + 1,143×3）一致；**唯一不一致为 `:37` 的 Discord 长消息拆分条目数**（初审报告「9 条」vs 实测 11 条，见 §4.1 P-1；复审已更正为 11 条，见 §7）。

### 2.2 AC5 检索消融（门禁 5）

**命令复跑（输出重定向到临时文件，不改写仓库结果）**：

```text
$ python3 scripts/eval_cleaning_retrieval.py --queries evals/seed/retrieval_queries.json --raw --cleaned --out /tmp/domain_review_cleaning_v0.json
queries=20
raw_hits=19/20 raw_recall_at_5=0.9500
cleaned_hits=20/20 cleaned_recall_at_5=1.0000
EVAL_EXIT=0
$ cmp /tmp/domain_review_cleaning_v0.json evals/results/cleaning-v0.json   # 退出 0，逐字节一致
sha256 = 64446064aada10f66f1ad837a40b90aac6b0b95af50b8d24c2230167f18626ea（两文件相同）
```

**独立复算结果 JSON 与种子**：

```text
queries=20  results=20  ids 与 evals/seed/retrieval_queries.json 一致：True
顶层键 ['retrieval']；retrieval 键 ['queries','raw_recall_at_5','cleaned_recall_at_5','results']
逐条重算 raw_hit/cleaned_hit 与 top 列表、expected_source_ids 一致：0 处不符
top 列表长度 ≤5：全部满足；top 中的 source_id 均在清单内：True
raw recall = 19/20 = 0.95；cleaned recall = 20/20 = 1.00
阈值：cleaned 1.00 ≥ 0.90（True）；cleaned 1.00 ≥ raw×0.90 = 0.855（True）
唯一 raw 未命中：RQ-12（expected XS-V31、XS-BOOK-03）；cleaned 命中 20/20
原文键扫描（text/text_raw/text_index/quote/content）：0；>300 字符字符串：0
verification 对象：不存在（REQ AC5 ④ 为「若存在」，允许缺省）
```

- AC5 ② 实现核对：`scripts/eval_cleaning_retrieval.py:100-122` 对 `--raw` 用 `segments.jsonl` 全部单元 `text_raw`、对 `--cleaned` 用 `chunks.jsonl` `text_index`，均经同一 `SmokeIndex(term_aliases=...)` 建索引；`:125-139` top-5 按「前 5 个不同 `source_id`」计；命中 = 与 `expected_source_ids` 有交集。`term_aliases` 来自 `config/cleaning.yaml`。`--raw` 按 REQ AC5 ② 口径包含全部 segment（含 2,570 excluded 与 204 duplicate），`--cleaned` 仅含 chunks（indexed+merged）；此为契约定义，不是口径错误。
- 附加质量核对（非 AC 阈值）：按「首个命中期望来源的排名」复算，raw 平均 2.05（19 条有命中；rank-1 共 9 条），cleaned 平均 1.65（20 条；rank-1 共 13 条）；raw top-5 中 `XS-BILIBILI` 出现 4 次（RQ-07/08/09/11，属元数据-only 来源，cleaned 已排除，出现 0 次）；cleaned top-5 覆盖的不同来源 46 个（raw 38 个）。
- RQ-12 归因核对：cleaned 第一名 `XS-V31` 命中块为 `XS-V31#c00005`（`00:10:27–00:11:29`，3 单元合并），其 `context_header` 标题含「日内偏见」「如何使用」，与种子问题文本（「日内偏见到底怎么用……」）重合；该块正文对「日内偏见/看多/看空/切换」等查询词命中数为 0；种子定位提示 `[00:12:37]` 所在块 `XS-V31#c00006`（`00:11:59–00:13:09`）在 chunk 级排名第 5。AC5 以 source_id 级 top-5 记命中，故 RQ-12 按定义计为 cleaned 命中；该 +1 的来源是确定性标题上下文头（及合并块），不是正文内容检索。属设计内效果（`docs/development-plan.md` §4.1 上下文头），非 AC 缺陷，列入建议 S-1。
- 报告 `:58`「raw 命中集合全部被 cleaned 保留」核对：在**查询命中状态**层面 19/19 保留（raw 命中的 19 条查询在 cleaned 均仍命中）；在**期望来源仍在 cleaned top-5** 的严格集合层面为 18/19——RQ-20 的 `XS-WEBSITE` 从 raw top-5 退出 cleaned top-5（`XS-X` 仍在，`XS-WEBSITE` 仍以 1 个 indexed chunk 存在于索引中，未被清洗删除）。属表述精度问题，列入 P-2（复审已按此改写，见 §7）。

### 2.3 AC6 中文切词（门禁 6）

```text
$ python3 -m pytest tests/test_cleaning.py -k tokenizer -q
5 passed, 24 deselected, 1 warning in 0.16s
TOKENIZER_EXIT=0
$ python3 -m pytest tests/test_cleaning.py -k deterministic -q
5 passed, 24 deselected, 1 warning in 0.40s
```

- AC6 ①：`pytest tests/test_cleaning.py -k tokenizer -q` 退出 0，`passed=5 ≥ 4`（5 个测试名均含 `tokenizer`：`tests/test_cleaning.py:628,649,669,693,722`）。
- AC6 ② 逐条核对单测内容（`tests/test_cleaning.py:628-734`）：
  1. `test_tokenizer_trigram_matches_three_char_chinese_query`：建表 SQL 断言含 `trigram`；`build_match_query("流动性")` 含 `"流动性"`；查询「流动性」命中对应行。
  2. `test_tokenizer_short_query_uses_like_fallback_and_is_deterministic`：「背离」空 MATCH 走 LIKE 回退命中；「OB」LIKE 回退命中；重复检索结果一致且遵守 `limit`。
  3. `test_tokenizer_alias_expansion_for_short_terms_nq_es_ob`：`NQ`→纳指、`ES`→标普、`OB`→订单块扩展；索引侧无字面 `NQ`/`ES`/`OB` 的合成文档仍经别名命中。
  4. `test_tokenizer_alias_micro_macro_time_ssmt_smt_kill_zone`：`Micro`↔`Macro Time` 双向、`SSMT`/`SMT`、`Kill Zone`→`Killzone`/`KZ` 扩展；合成索引检索各自命中。
  5. `test_tokenizer_normalize_text_fullwidth_zero_width_and_phrase_builder`：全角/零宽归一化；4 字中文按 3 字滑窗；2 字（「止损」）返回空 MATCH 表达式交 LIKE。
- AC6 ③：`config/cleaning.yaml:61-136` 的 `term_aliases` 含 `NQ`、`ES`、`OB`、`Micro`、`Macro Time`、`SSMT`、`SMT`、`Kill Zone` 8/8；另有 DOL、PDA、FVG、IFVG、CISD、MSS、HTF、LTF、BOS、ERL、IRL、IDM、PO3、AMD 等组。
- AC6 ④：报告 `## tokenizer` 在 `cleaning-report-v0.md:62-72`，记录 5 passed 与 5 个覆盖点。
- 术语语义抽样核对（只读计数，未写入原文）：
  - `Micro` / `Macro Time`：65 份文字稿中 `Micro` 在文件第 4 行修复说明头各 1 次（该行不进入 segment），正文 16 次（6 行）；Discord 中 `Micro` 2 次、`Macro Time` 1 次；Notion 中 `Macro` 1 次。`$XINSHEN_CORPUS_DIR/distill_20261226/repair_report.md:16,18` 明确「小新神口头说 Micro、本人书面写 Macro Time，指同一时间窗」。别名方向与配置一致。
  - `SSMT` / `SMT`：文字稿正文 `SSMT` 8 次、`SMT` 270 次；修复报告 §15 记录用户确认 `SSMT` 为本人术语（「大周期 SMT + 小周期再一个 SMT」）。`背离` 在文字稿/课本/Notion 共 4 次、Discord 3 次。将 `SSMT`/`SMT` 互为别名并挂「背离」有语料依据。
  - `OB`：文字稿/课本/Notion 中 `Order Block` 8 次、`订单块` 9 次，别名有依据。
  - `Kill Zone`：文字稿第 4 行头 65 次（不进 segment）、正文仅 2 次（1 行）；`Killzone` 1 次；Discord `KZ` 3 次；`关键时段` 全语料 0 次。修复报告 §14 记录本人称「没有在用 Kill Zone，用的是 Macro」；配置中 `Kill Zone` 与 `Micro`/`Macro Time` 分属独立别名组，未把二者合并，故无体系概念混同；`关键时段` 为无命中扩展词（0 次），无害但无语料依据，列入建议 S-4。
  - `AMD` ↔ `PO3`：语料中 `AMD` 8 次（5 个文件，含 L20 解释为 Accumulation/Manipulation、V02「大家熟知的 AMD 就是 Accumulation…」、课本 11 章「AMD（积累—操纵—派发）」），`PO3` 4 次、`Power of Three` 4 次；在小新神语料内为同义。注意 `AMD` 另有 Keyshotvv 形态名用法，本迭代索引不含 Keyshotvv 内容，不存在混入；列入 S-4 供后续跨体系检索留意。

### 2.4 AC7 缺口登记（门禁 7）

```text
$ python3 scripts/verify_cleaning.py --check gaps
verify gaps: PASS (gaps_len=884)
GAPS_EXIT=0
```

报告 `## gaps`（`cleaning-report-v0.md:74-83`）6 项与实测核对：

| # | 报告登记项 | 独立核对结果 |
|---|---|---|
| 1 | 缺稿 `L24`、`V08`、`S01`–`S03`（含 `S02`） | `knowledge/source_manifest.json` 的 `missing` 5 条为 `XS-L24`、`XS-V08`、`XS-S01`、`XS-S02`、`XS-S03`，均 `status=missing` 且不在 `sources`；`segments.jsonl` 无对应来源；通过 |
| 2 | 小红书正文缺失 | `other_platforms_20261226/xinshen_xiaohongshu_notes.jsonl` 24 行（仅标题/链接/note_id）；24 个单元全部 `excluded`，`reason=metadata_only_link_only` 24；通过 |
| 3 | X 仅 8 条 | `other_platforms_20261226/xinshen_x_tweets.jsonl` 8 行；8 个单元全部 `indexed`；通过 |
| 4 | B站动态无正文（`text=null`） | `other_platforms_20261226/bilibili_dynamics.json` 12 项，`text is None` 12/12，`archive.title` 12/12；12 个单元全部 `excluded`，`reason=metadata_only_no_text` 12；通过 |
| 5 | 课本 27 条旧稿引语（`quote_outdated`） | `$XINSHEN_CORPUS_DIR/distill_20261226/repair_report.md:256` 记录「课本 27 条直接引语仍按 `transcripts_zh/` 旧稿」；报告写明本迭代不回改引语、回查修复前不得直接当 `quote`；`textbook` 264 个 segment 全部标 `doc_origin:textbook_synthesis`；通过（注：派生层未逐条打 `quote_outdated`/`textbook_synthesis_unverified` 标记，见 S-2） |
| 6 | Discord 纯符号口径差异 `344`（去重前）vs `69`（去重后） | 独立复算：去重前 22,821 条（dedup 18,799 + removed 4,022），按 `_distill_20261226/dedupe.py` 的 `clean_text` 后「仅 Unicode 表情/标点」判据为 **344** 条 / **69 种**；对去重前原始 `content` 用 `^[\W_]+$` 复算为 **343** 条，差 1 条（该条含一个 mention，`clean_text` 去提及后仅剩表情/标点）；去重版 `discord_xinshen_dedup.jsonl` 按 `^[\W_]+$` 为 **69** 条；清洗 `low_info_symbols` 实测排除 69 条；报告实质数字与「统一采用 69 条口径」正确；通过（措辞精度见 S-3） |

- AC7 ②：`verify_cleaning.py --check gaps` 退出 0（`gaps_len=884`）。

### 2.5 数据口径与报告数字一致性

独立复核 `cleaning-report-v0.md` 的可复算数字（除注明外均与实测一致）：

| 报告位置 | 报告数字 | 独立实测 | 结论 |
|---|---|---|---|
| `:7` 汇总 | 23530 / 17115 / 2570 / 204 / 3641 / 18364 | 同 | 一致 |
| `:12` 确定性 | tree_sha256 `61f3d76b…cec2`；`corpus_diff=0` | `verify determinism` 输出同；本审校 109 文件摘要前后差异 0 | 一致 |
| `:15` 输出规模 | 13,241,921 / 13,056,379 / 302,997 / 124 字节 | `ls -l` 同 | 一致 |
| `:16` 确定性测试 | `-k deterministic` 5 passed | 5 passed | 一致 |
| `:22` 回查 | 23,530 segment / 18,364 chunk / 100% | `verify provenance` PASS | 一致 |
| `:23` segment 分布 | 4137 / 264 / 271 / 18813 / 8 / 12 / 24 / 1 | 同 | 一致 |
| `:24` chunk 构成 | 17,115 单单元；1,249 多单元 = 106×2 + 1,143×3 | 同 | 一致 |
| `:25` 种子引文 | valid 5/5 | `verify provenance ... valid_quotes=5/5`；独立回源 5/5 | 一致 |
| `:32-33` 对账与去向 | 23,530 = 17,115 + 2,570 + 204 + 3,641；各来源去向 | 同（§2.1） | 一致 |
| `:34` 排除原因 | too_short 2317（Discord 2310 + 文字稿 3 + 课本 2 + Notion 2）、chitchat 94、low_info_symbols 69、low_info_url 54、metadata_only_link_only 24、metadata_only_no_text 12 | 同 | 一致 |
| `:35` 重复 | 204；V06 91 / V21 60 / V22 21 / V24 32 | 同 | 一致 |
| `:36` 合并闭环 | chunks = 17,115 + 1,249 = 18,364 | 同 | 一致 |
| `:37` 长单元拆分 | **Discord 9 条** → 25 个单元（初审；复审已改为 11 条） | **11 条**（3 条×3 段 + 8 条×2 段 = 25）→ 18,813 | 初审不一致（P-1，阻塞）；**复审已更正，关闭（§7）** |
| `:37` 正文统计 | 最大 1,199、平均 53.1 字符；`text_index` 合计 1,850,411 | 最大 1,199；均值 53.07；`sum(len(text_index))` = 1,850,411 | 一致 |
| `:43` 标记自检 | 65/65 文字稿、26/26 Notion；chunk `text_index` 0 命中 | 65/65、26/26；5 个标记在 chunks 均 0 | 一致 |
| `:44` boilerplate | 96 segment | 96（课本 12 + Notion 84） | 一致 |
| `:45` PII | `text_raw` 5 处（Notion 23 2+2 + Discord 1）；pii_masked 3；`[邮箱已脱敏]` 3；index 0 命中 | 同（`XS-NOTION-23#00009/#00010`、`XS-Discord#17737`） | 一致 |
| `:46` 链接令牌 | 6 条 Discord 消息掩码；index 0 命中 | `[令牌已脱敏]` 6 个 segment；0 命中 | 一致 |
| `:47` 合规扫描 | 48 文件 0 违规 | `verify hygiene ... compliance_scanned=48` | 一致 |
| `:49` fixture | 13 文件、13,103 字节 | 13 文件、13,103 字节 | 一致 |
| `:56` 消融 | raw 0.95（19/20，未命中 RQ-12）、cleaned 1.00（20/20） | 同（§2.2） | 一致 |
| `:58` 保留表述 | raw 命中集合全部被 cleaned 保留（初审；复审已改写为查询级 19/19 + 严格 top-5 18/19） | 查询命中状态 19/19 保留；严格 top-5 集合 18/19（RQ-20 的 `XS-WEBSITE`） | 表述需澄清（P-2，非阻塞）；**复审已改写，关闭（§7）** |
| `:64` tokenizer | 5 passed | 5 passed | 一致 |
| `:78` 缺稿 | L24 / V08 / S01–S03 | 清单 `missing` 5 条同 | 一致 |
| `:79-81` 背景来源 | 小红书 24；X 8；B站 12 | 同 | 一致 |
| `:82` 课本旧稿引语 | 27 条 | `repair_report.md:256` 记录 27 条 | 一致 |
| `:83` 纯符号口径 | 344（去重前）vs 69（去重后）；原始正则复算 343，差 1；采用 69 | 344 / 69 / 343 / 差 1（1 条含 mention）/ 69 | 一致（措辞见 S-3；复审已按 S-3 改写） |

## 3. 清洗保真与不混体系（其他领域项）

### 3.1 双轨分离与 `text_raw` 保真

- `verify_cleaning.py --all` / `--check all` 输出：

```text
verify determinism: PASS (files=4 tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 corpus_diff=0)
verify provenance: PASS (segments=23530 chunks=18364 valid_quotes=5/5)
verify accounting: PASS (input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570)
verify hygiene: PASS (chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13)
verify gaps: PASS (gaps_len=884)
VERIFY_ALL_EXIT=0；VERIFY_CHECK_EXIT_ALL=0
```

- 双轨约束独立核对（`chunks.jsonl` 18,364 条）：每条 `context_header` 非空且 `text_index.startswith(context_header)` 全部成立；单单元 chunk 的正文（去掉 `context_header` + 换行）与对应 segment 的 `text_index` 逐条相等（0 不符）；单单元 chunk 的 `text_raw` 与其 segment 相同且不含 `context_header`；多单元 chunk 的 `text_raw` 均为 `null`，`raw_hash = "sha256:" + sha256("|".join(unit raw_hash))` 全部成立；单单元 chunk 的 `raw_hash` 与 segment 一致。
- 抽查回源（按 locator 重读源文件；本报告只记结论，不记原文）：
  - 多单元 chunk（`XS-L01#c00001` 形式，首条 3 单元合并，`L01.md [00:10:40–00:13:57] @char:0-124`）：`text_raw=null`、`raw_hash` 组合式成立、首单元时间码在源文件重取后与 `text_raw` 归一化相等、`raw_hash == sha256(text_raw)`。
  - 单单元 chunk（`XS-V*`）：`text_raw`/`raw_hash` 与 segment 相等，`context_header` 不在 `text_raw`。
  - 课本 segment（`XS-BOOK-*`，抽 `L1-L7`）：按 `L1-L7` 重切源文件行区间，与 `text_raw` 逐字符相等。
  - Notion segment（`XS-NOTION-*`，抽 `L7-L16`）：同上，逐字符相等。
  - Discord：全部 18,788 个非拆分单元的 `text_raw` 与去重版 `content` 完全相等（18,788/18,788）；25 个拆分单元 `text_raw` 等于 `content[start:end]`（抽查 1 条通过，`verify provenance` 全量通过）。
  - X 推文：`text_raw` 等于 `text` 原字段；官网：`text_raw` 为源文件切片子串。
- locator 形式全量核对：23,530 个 segment 0 违规（文字稿 `[hh:mm:ss–hh:mm:ss] @char:0-N`；课本/Notion/官网 `§… Lx-Ly`；Discord/X/B站/小红书 `@…`）。

### 3.2 排除规则逐条核验与“不静默丢数据”

- 对 `excluded.jsonl` 全部 2,570 条按 `disposition=excluded` 回查 `segments.jsonl`，逐条比对声明 reason 的规则条件：**0 条不符**（`too_short` 2,317 均满足 `len(text_index) < 5`；`chitchat` 94 均命中配置 5 个词之一且来源为文字稿；`low_info_symbols` 69 均全串匹配 `^[\W_]+$`；`low_info_url` 54 均全串匹配纯 URL 正则；`metadata_only_no_text` 12 均来自 `XS-BILIBILI`；`metadata_only_link_only` 24 均来自 `XS-XHS`）。
- 过度过滤检查：`chitchat` 94 条 `text_raw` 长度 71–177（中位 123），无长段交易讲解被整段误删；模式分布为「抽奖」59、「弹幕」5、「能听到」15、「喂喂」23、「试音」0；这些都是直播闲聊/设备测试片段，属配置规则预期。`too_short` 除 Discord 2,310 条外，仅文字稿 3 条（均为 1 字符）、课本 2 条（4/5 字符的标题/分隔片段：`12_附录.md §附录 L1-L1`、`00_前言与目录.md §…目录 L49-L49`）、Notion 2 条（10 字符，均属第三方 Prop Firm 手册 `XS-NOTION-21`/`XS-NOTION-24` 的规则小节短行）。`duplicate` 中有 2 条同时命中 chitchat 模式，按重复优先计为 `duplicate`（未入索引，去向清晰）。
- 排除单元并非静默删除：2,570 个 excluded 单元仍完整保留在 `segments.jsonl`（含 `text_raw`、`locator`、`flags` 中的 `excluded:<reason>`），`excluded.jsonl` 另给 `unit_id`/`source_id`/`locator`/`reason`；204 个 duplicate 单元保留在 `segments.jsonl` 并带 `duplicate_of:<full>`、`duplicate_cut`。
- 规则不确定内容只打 flag 不排除：`asr_risk` 1,630、`filler_heavy` 2,433、`no_punct` 3,900 等均未被排除；无任何排除原因是 `asr_risk`/`filler_heavy`/`no_punct`。

### 3.3 重复场次、合并约束与 `asr_risk` 对齐

- 重复场次：204 个 duplicate 全部来自 4 个删减版（`XS-V06` 91、`XS-V21` 60、`XS-V22` 21、`XS-V24` 32，各来源 100% 为 duplicate）；`duplicate_of` 映射为 `L03` 91、`L15` 60、`L16` 21、`L19` 32；正本 `XS-L03` 141 单元（excluded 1、indexed 3、merged 137）、`XS-L15` 85（4/2/79）、`XS-L16` 80（1/8/71）、`XS-L19` 66（5/4/57），均正常参与切块；duplicate 不进入任何 chunk。
- 合并约束（1,249 个多单元 chunk）：同一 `file`（0 跨文件）；`unit_id` 序号连续（0 非连续）；内部相邻时间码间隔最大 120 秒（≤ `max_time_gap_seconds=120`，0 违规）；单元 `text_index` 之和 ≤1,200（0 违规）；每 chunk 2–3 单元（0 超过 3）；全部为 `video_transcript`，其余来源均为一单元一 chunk。
- 正文长度：18,364 个 chunk 正文（`text_index` 去 `context_header` 与换行）最小 5、最大 1,199、均值 53.07；`sum(len(text_index))` = 1,850,411。
- 修复日志对齐：`repair_log.jsonl` 2,195 条记录归并为 1,630 个唯一 `(file, time)` 对；`segments.jsonl` 中 `asr_risk` 标记恰 1,630 个，且与修复日志键集合完全一致（0 多、0 少）；`no_punct` 3,900/4,137（94.3%，与审计「约 94.4%」一致）。

### 3.4 不混体系与来源标注

- `knowledge/source_manifest.json` 109 个来源全部为小新神语料类型（65 `video_transcript`、13 `textbook`、26 `notion_page`、1 `discord_dedup`、1 `x_tweets`、1 `bilibili_dynamics`、1 `xiaohongshu_notes`、1 `official_website`）；按标题/路径扫描 `Keyshotvv`、`温温`、`订单流`、`CVD`、`Profile`、`VWAP`、`Footprint`、`日经`、`独角兽`、`CRT`、`拍卖` 均 0 命中；无任何 Keyshotvv / Trader 温温 语料目录或文件进入 manifest、清洗与索引。
- `doc_origin` 标注覆盖（segment 级，按来源类型）：
  - `textbook` 264/264 `doc_origin:textbook_synthesis`；对应 262 个 textbook chunk 全部保留该标记；
  - `notion_page` 271 = 210 `doc_origin:author_notion` + 61 `doc_origin:third_party_manual`；第三方仅为 `XS-NOTION-21`（FundedNext_Futures_中文手册）、`XS-NOTION-22`（Futures Elite Instant）、`XS-NOTION-23`（IQ Capital）、`XS-NOTION-24`（Vest_Markets_新手中文手册），59 个第三方 chunk 全部带 `doc_origin:third_party_manual`；
  - `video_transcript` 4,137 `doc_origin:transcript_fixed_v6`；`discord_dedup` 18,813 `doc_origin:author_discord`；`x_tweets` 8 `doc_origin:author_x`；`official_website` 1 `doc_origin:official_website`；`bilibili_dynamics` 12 + `xiaohongshu_notes` 24 `doc_origin:platform_metadata`（均 `metadata_only` 且 excluded）；
  - 18,364 个 chunk 中缺 `doc_origin:*` 的为 0；多单元 chunk 仅由同一文字稿单元组成，不跨来源/不跨 `doc_origin`。
- 其他体系词在派生层中的出现：`Keyshotvv` 0；`温温` 4 个 chunk（`XS-L13` 1 个、以及 xinshen 本人语料内的同音/提及）、`订单流` 108 个 chunk、`独角兽` 4 个 chunk（`XS-L19` 本人称「一直没有去了解过」、`XS-NOTION-05`/`12` 本人推荐的中文 ICT 学习路线）、`日经` 1 个 chunk（课本第七章「数据日经常…」断词）、`CVD`/`Footprint` 各 1 个 chunk（`XS-Discord` 本人分享的工具介绍）。均为小新神本人语料内的原话/推荐，不是外部体系内容进入索引；`Profile`/`VWAP`/`CRT`/`拍卖` 0。
- 课本旧稿引语：`cleaning-report-v0.md:82` 已登记 27 条旧稿引语「回查修复前不得直接当 `quote`」，`docs/sources/citation-conventions.md:86` 同口径；派生层 264 个课本 segment 全部标 `doc_origin:textbook_synthesis`，但**没有**逐条 `quote_outdated` 或 `textbook_synthesis_unverified` 标记（`data/cleaned/` 中 0 命中；`cleaning-spec-v0.md` 与 `chunk-schema.md` 也未列出该 flag）。本迭代 AC7 只要求缺口登记，判通过；列为建议 S-2。

## 4. 发现

### 4.1 问题

1. **P-1（阻塞项，已关闭）`cleaning-report-v0.md:37` 长消息拆分条目数错误**：报告写「Discord 9 条……切成 25 个」，实测为 **11 条**（3 条各 3 段 + 8 条各 2 段 = 25 个 `split_long_unit` 单元；原始 `content` 长度 1,220–2,867，>1,200 的消息 11 条）。`18,799 + 14 = 18,813` 才与同节 Discord 18,813 一致；「9 条 → 25 个」隐含 +16，与实测及报告自身矛盾。违反 REQ §2（`:50`）「数字以脚本实测为准……禁止手写估算」与 §6（`:488`）「数据口径……不一致即不通过」。**要求**：将 `cleaning-report-v0.md:37` 的「9 条」改为「11 条」，建议写成「Discord 11 条超过 `max_chunk_chars` 的消息被切成 25 个单元（3 条各 3 段、8 条各 2 段）」。数据层、脚本与 `evals/results/cleaning-v0.json` 均无需修改。更正后本审校复签「通过」。**【复审 2026-12-29 已关闭：`:37` 已改为 11 条（3×3 + 8×2 = 25；18,799 → 18,813），见 §7】**
2. **P-2（非阻塞，报告表述精度，已关闭）`cleaning-report-v0.md:58`「raw 命中集合全部被 cleaned 保留」**：按查询级命中状态成立（raw 命中的 19 条查询在 cleaned 全部仍命中）；但按期望来源仍在 top-5 的严格集合口径为 18/19：RQ-20 的 `XS-WEBSITE` 在 raw top-5 中、在 cleaned top-5 中退出（`XS-X` 仍在，查询仍命中；`XS-WEBSITE` 的 1 个 chunk 仍在索引中，未被删除）。建议改为「raw 命中的 19 条查询在 cleaned 仍全部命中；RQ-20 的期望来源 `XS-WEBSITE` 排名移出 top-5 但其 chunk 仍被索引」。**【复审 2026-12-29 已关闭：`:58` 已按此改写，见 §7】**

### 4.2 建议（均不阻塞 AC3/AC5/AC6/AC7）

1. **S-1（消融归因与检索评测口径）**：RQ-12 的 cleaned 命中（cleaned top-1 `XS-V31`）由 `context_header` 中的来源标题（与种子问题文本共用「日内偏见」「如何使用」）触发；该 top-1 chunk 正文（`00:10:27–00:11:29`）对查询内容词命中为 0，种子定位提示 `[00:12:37]` 所在 chunk 在 chunk 级排名第 5。按 AC5 的 source_id 级 top-5 定义 RQ-12 确实为 cleaned 命中，非违规；但建议 Iteration 4 正式检索器增加「命中片段是否落在期望 locator/时间码」的 chunk 级指标，避免 source 级 recall 掩盖「对来源、错片段」；另可在 `## ablation` 中把「+1 来自标题上下文头」写明（现文已归因 context_header 与合并，可更具体）。
2. **S-2（课本 synthesized 标注细化）**：REQ §2（`:48`）与 `docs/development-plan.md` §4.1 提及「回源未核实标 `textbook_synthesis_unverified`」「27 条旧稿引语标 `quote_outdated`」，但 `data/cleaned/` 的 `flags` 未产出这两个标记（0 命中），目前仅在报告 `## gaps` 第 5 项与引用规范中口头约束。建议在 Iteration 3/4 做课本引语回查时把 `quote_outdated` 落到 segment/chunk `flags`（或在 `cleaning-spec-v0.md`/`chunk-schema.md` 明确标注「v0 不逐条打标，由引用校验器拦截」），避免下游检索/生成误把旧稿引语当 `quote`。
3. **S-3（gap 6 措辞）**：`cleaning-report-v0.md:83` 写「344（去重前，README 口径）」，而 `distill_20261226/README.md:61` 与 `dedupe_report.md:54` 把 344 写成「去重版/去重后」；实测 344 来自 `_distill_20261226/dedupe.py` 对**去重前** 22,821 条（`cleaned` 列表）按 `clean_text` + 去 Unicode 表情/`[\W_]+` 的统计（`dedupe_stats.json` 字段 `kept_unicode_emoji_or_punct_only_messages`），69 既是去重版 `^[\W_]+$` 条数也是 344 条的 distinct 种类数。报告实质数字与结论正确，建议把「README 口径」改为「`dedupe.py`/`dedupe_stats.json` 的去重前口径（README/dedupe_report 称『去重版』，措辞不一）」并引用脚本路径，便于复核。**【复审 2026-12-29：`:83` 已按此改写，S-3 采纳，见 §7】**
4. **S-4（`term_aliases` 语料依据）**：`Kill Zone` 组的 `关键时段` 在语料中 0 次、`KZ` 仅 Discord 3 次，且修复报告记录本人称不使用 ICT Kill Zone（使用 Macro）；本迭代 `Kill Zone` 与 `Micro`/`Macro Time` 分属不同别名组、未合并，无概念混同，建议保留分组并在配置注释注明依据；`AMD`↔`PO3` 在小新神语料内成立（AMD 解释为 Accumulation-Manipulation-Distribution），但 `AMD` 亦是 Keyshotvv 体系形态名，后续做跨体系检索时必须只能用同一来源边界，不可用该别名把 Keyshotvv 内容拉入小新神结果（本迭代索引无 Keyshotvv，0 风险）。

### 4.3 无阻塞项（通过项汇总）

- AC3 全部子检查与 C3；AC5 全部子检查与 C5；AC6 全部子检查与 C6；AC7 全部子检查与 C7。
- `verify_cleaning.py --all` 与 `--check all` 五项 PASS（determinism / provenance / accounting / hygiene / gaps），退出 0；`pytest -k tokenizer` 5 passed；`pytest -k deterministic` 5 passed。
- 2,570/2,570 排除项规则合法；2,570 个 excluded 与 204 个 duplicate 均保留在 `segments.jsonl`，不静默丢数据。
- 双轨保真：23,530 segment / 18,364 chunk 的 `text_raw` 回查 100%；18,788 个非拆分 Discord 单元与源 `content` 逐字符相等；25 个拆分单元为 `content[start:end]` 切片。
- 体系边界：109 来源全为小新神语料；`doc_origin` 覆盖 100%；课本 264/264、第三方手册 61/61 正确标注；无 Keyshotvv/Trader 温温 来源或内容进入。
- 语料只读：本审校全部只读/临时命令运行前后，109 个来源文件哈希差异 0，`data/cleaned/` 与 `evals/results/cleaning-v0.json` 哈希不变。

## 5. 关键计数汇总

| 项目 | 计数 / 结果 | 判定 |
|---|---|---|
| segments / chunks / excluded rows | 23,530 / 18,364 / 2,570 | 通过 |
| 去向 | indexed 17,115 + excluded 2,570 + duplicate 204 + merged 3,641 = 23,530 | 通过 |
| 多单元 chunk | 1,249 = 106×2 + 1,143×3；merged 单元 3,641；覆盖零缺失/零重复 | 通过 |
| 排除原因 | too_short 2,317；chitchat 94；low_info_symbols 69；low_info_url 54；metadata_only_link_only 24；metadata_only_no_text 12 | 通过；规则合法 2,570/2,570 |
| 重复场次 | 204（V06 91 / V21 60 / V22 21 / V24 32） | 通过 |
| Discord 长消息拆分 | 11 条消息 → 25 个单元（3×3 + 8×2）；18,799 + 14 = 18,813 | 数据通过；初审报告写 9 条（P-1，阻塞）→ **复审已更正为 11 条，关闭（§7）** |
| 检索消融 | raw 0.95（19/20）；cleaned 1.00（20/20）；阈值 1.00 ≥ 0.90、≥ 0.855 | 通过 |
| 中文切词 | `-k tokenizer` 5 passed；`term_aliases` 8/8；测试覆盖 5 项 | 通过 |
| 缺口登记 | 6/6；初审 `verify gaps` PASS（gaps_len=884）；复审 PASS（gaps_len=1229） | 通过 |
| 种子引文回查 | valid 5/5；provenance 23,530 / 18,364 全通过 | 通过 |
| 体系边界 | 109 来源 0 外部体系；课本 264/264；第三方 61/61 | 通过 |
| 阻塞项 | 初审 1（P-1：`cleaning-report-v0.md:37`「9 条」应为「11 条」）→ 复审后 **0**（P-1 已关闭） | 初审不通过 → **复审通过** |
| 非阻塞问题 / 建议 | 1（P-2，复审已关闭）/ 4（S-1–S-4；S-3 已采纳） | — |

## 6. 范围声明（不代签）

本报告是 `domain-review-iter2` 的**领域独立审校**结论，仅覆盖 REQ v1.0 中 AC3（不静默丢数据 / 对账闭环）、AC5（检索消融结果与阈值复核）、AC6（中文切词）、AC7（缺口登记）以及清洗保真与体系边界的领域复核。本报告**不代签** `qa-iter2` 的 C1–C8 独立测试结论、`compliance-review-iter2` 的引用/合规审校结论（只读、引用回查、隐私合规），也不代签 Leader `team-lead` 的逐条终验。本报告不包含语料原文，仅供学习研究，不构成投资建议。审校角色：`domain-review-iter2`；日期：2026-12-29。

## 7. 复审记录（2026-12-29）

- 复审角色：`domain-review-iter2`（与初审同一角色，独立于构建与 QA）
- 复审触发：`team-lead` 通知构建角色已按初审 P-1 / P-2 修复 `docs/sources/cleaning-report-v0.md`（第 37 行、第 58 行），并调整 `## gaps` 第 6 项（第 83 行）措辞。
- 复审对象：`docs/sources/cleaning-report-v0.md`（83 行；复审时 sha256 `dfd7ff9b769ea571acf125cd20f9e40707c5b63e2815549daca519d73cead28a`）。变更仅限 `## accounting` 第 37 行、`## ablation` 第 58 行、`## gaps` 第 83 行及相邻文字；各节标题行号未变（`## determinism` 9、`## provenance` 19、`## accounting` 29、`## hygiene` 40、`## ablation` 52、`## tokenizer` 62、`## gaps` 74），其余节与初审所审文本一致。`data/cleaned/` 四文件与 `evals/results/cleaning-v0.json` 未被改动。
- 复审原则：仅复核 P-1 / P-2 修复是否为真、是否与初审独立实测一致、是否引入新的数字不一致，及 `verify_cleaning.py` 是否仍通过；未重做与修复无关的全量独立复算（初审已做，且派生数据哈希未变）。本复审未修改实现、配置、测试、结果、语料；仅修改本报告（顶部结论/汇总表 + 本节）。

### 7.1 P-1 复核（`cleaning-report-v0.md:37`，长消息拆分）

- 现文本：「长单元拆分：Discord 11 条超过 `max_chunk_chars` 的消息被切成 25 个 `@<id> @char:start-end` 单元（3 条各 3 段 + 8 条各 2 段 = 25 个 `split_long_unit` 单元；18,799 条消息 → 18,813 个 Discord segment，+14；源 `content` 长度 1,220–2,867 字符）……」
- 与初审独立实测（`discord_xinshen_dedup.jsonl` 18,799 条消息、`content` 长度 > 1,200 共 **11 条**、3 条×3 段 + 8 条×2 段 = 25 个 `split_long_unit` 单元、18,799 + 14 = 18,813，与 `segments.jsonl` Discord 18,813 一致）逐项相符；同节对账等式、来源去向、排除原因、重复场次、合并闭环与 `chunks = 17115 + 1249 = 18364` 未改。
- **P-1 关闭；原 P-1 阻塞解除。**

### 7.2 P-2 复核（`cleaning-report-v0.md:58`，保留口径）

- 现文本要点：「按查询级命中状态，raw 命中的 19 条查询在 cleaned 全部仍命中（19/19）；按『期望来源仍在 cleaned top-5』的严格集合口径为 18/19——唯一差异是 RQ-20 的期望来源 `XS-WEBSITE` 从 raw top-5 退出 cleaned top-5（同查询另一期望来源 `XS-X` 仍在、查询仍命中；`XS-WEBSITE` 的 1 个 chunk 仍在索引中，未被清洗删除），属 top-5 排名变化而非清洗删除。」
- 与初审独立复算一致（raw 命中 19 条查询在 cleaned 仍命中 19/19；严格 top-5 期望来源集合 18/19；差异 RQ-20 的 `XS-WEBSITE`；`XS-WEBSITE` 仍为 1 个 indexed chunk）；同时 `## ablation` 的 20 条查询、raw 0.95（19/20，未命中 RQ-12）、cleaned 1.00（20/20）、阈值判定与归因说明未改，与 `evals/results/cleaning-v0.json` 一致。
- **P-2 关闭。**

### 7.3 S-3 及相邻文字复核（`cleaning-report-v0.md:83`，gap 6 措辞）

- 现文本要点：`344` 来自 `_distill_20261226/dedupe.py` 对去重前 22,821 条按 `clean_text` 后「仅 Unicode 表情/标点」的统计（引用 `distill_20261226/dedupe/dedupe_stats.json` 字段 `kept_unicode_emoji_or_punct_only_messages`；注明 `README.md` 与 `dedupe_report.md` 称其为「去重版」，措辞不一）；`69` 既是去重版 `^[\W_]+$` 条数也是 344 条的 distinct 种类数；去重前原始 `content` 按 `^[\W_]+$` 为 343，差 1 条（含 mention，去提及后仅剩表情/标点）；统一采用 69 条口径。
- 与初审独立复算一致（344 / 69 / 343 / 差 1 / 采用 69）；**S-3 已采纳**。`## gaps` 其余 5 项文本未实质变更（缺稿 5 条、小红书 24、X 8、B站 12、课本 27 条旧引语）。

### 7.4 复审命令与证据

```text
$ export XINSHEN_CORPUS_DIR=/mnt/e/XinShenTrades
$ python3 scripts/verify_cleaning.py --all
verify determinism: PASS (files=4 tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 corpus_diff=0)
verify provenance: PASS (segments=23530 chunks=18364 valid_quotes=5/5)
verify accounting: PASS (input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570)
verify hygiene: PASS (chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13)
verify gaps: PASS (gaps_len=1229)
VERIFY_ALL_EXIT=0
$ python3 scripts/verify_cleaning.py --check gaps
verify gaps: PASS (gaps_len=1229)
GAPS_EXIT=0
$ python3 scripts/verify_cleaning.py --check accounting
verify accounting: PASS (input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570)
ACCT_EXIT=0
$ sha256sum -c /tmp/domain_review_iter2_pre.sha
data/cleaned/segments.jsonl: OK
data/cleaned/chunks.jsonl: OK
data/cleaned/excluded.jsonl: OK
data/cleaned/manifest.json: OK
evals/results/cleaning-v0.json: OK
```

- `gaps_len` 由初审 884 变为复审 1229：该值为 `check_gaps`（`src/premise_distill/cleaning/verify.py:926-952`）对 `## gaps` 节文本长度的记录，增大源于第 6 项措辞扩写；必需 token（缺稿、S02/S01–S03、小红书、B站、27 条旧稿引语、Discord 纯符号 344 / 69、X 仅 8 条）检查全部通过，退出 0。`verify determinism` 的 `tree_sha256` 与初审相同（`61f3d76b…cec2`），`corpus_diff=0`，表明 `data/cleaned/` 与语料均未变动。
- 初审快照（`/tmp/domain_review_iter2_pre.sha`）中 `data/cleaned/` 四文件与 `evals/results/cleaning-v0.json` 校验全部 OK；报告改动未伴随派生层或结果文件改动。

### 7.5 复审结论

- P-1：**关闭**（`cleaning-report-v0.md:37` 已为 11 条，与独立实测一致；原阻塞解除）。
- P-2：**关闭**（`cleaning-report-v0.md:58` 已按查询级 19/19 + 严格 top-5 18/19 改写并说明 RQ-20 的 `XS-WEBSITE`）。
- S-3：**已采纳**（`cleaning-report-v0.md:83` 改为引用 `dedupe.py` / `dedupe_stats.json` 的去重前口径）。
- 剩余未决建议：S-1（Iteration 4 检索评测加 chunk/locator 级指标）、S-2（课本旧稿引语是否逐条落 `quote_outdated` / `textbook_synthesis_unverified` 标记）、S-4（`term_aliases` 语料依据注释与跨体系使用边界）——均不阻塞本迭代。
- **剩余阻塞项：0。最终结论：通过。**（初审「不通过（1 项阻塞项 P-1）」记录保留于 §1 第 21 行、§2.5、§4.1 及 §5。）

