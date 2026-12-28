# ITER-20261229-02-cleaning-v0 测试报告（Iteration 2）

- 迭代 ID：`ITER-20261229-02-cleaning-v0`
- 需求 ID：`REQ-20261229-02-cleaning-v0`（**AC 已冻结 v1.0**；检查命令见 REQ §5.1；本报告不改 AC、不放宽阈值）
- 独立测试/QA：`qa-iter2`（非构建角色，未参与实现；只读检查，只写 `docs/testing/` 本迭代产物）
- 执行时间：初测 2026-12-29 01:43:35 — 01:46:39（UTC+8）/ 2026-12-28T17:43:35Z — 17:46:39Z
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），`iter/ITER-20261229-02-cleaning-v0`
- 被测 HEAD：`9e5e5efa2d72f76328475dd877ead0584fec6894`（Iteration 1 合并提交；Iteration 2 交付物为当前工作区未提交改动，见 §7）
- 环境：WSL2 Linux bash；Python 3.12.3；SQLite 3.45.1（FTS5 `trigram` 实测可建）；pytest 9.2.0；PyYAML 6.0.1；语料根经 `$XINSHEN_CORPUS_DIR` 导出（只读）
- 测试计划：`docs/testing/ITER-20261229-02-cleaning-v0-test-plan.md`
- 原始日志：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log`（初测 253 行 13,183 字节；终态 481 行、23,272 字节，其中 `FINAL-STATS` 行内自记时点值 478 行/23,240 字节；含 CLEAN、FULL-BLOCK、C1–C8 逐段、EXTRA、MANUAL/MANUAL-2、写后 RETEST 与 FINAL 终态复核）
- 执行前状态：已跟踪文件 70 个（`git ls-files`，Iteration 1 基线）；工作区修改 2 个文件（`pyproject.toml`、`.github/workflows/ci.yml`）并新增未跟踪 Iteration 2 交付物（`config/`、`src/`、`scripts/` 三新脚本、`tests/test_cleaning.py`、`tests/test_cleaning_ablation.py`、`tests/fixtures/cleaning/`、`docs/sources/cleaning-*.md`、`docs/sources/chunk-schema.md`、`evals/results/`、REQ/ITER 文档）；执行前 `data/cleaned/` 已有构建自测产物（4 文件），QA 仍按步骤重新运行清洗入口并核对确定性与原始只读
- **QA 独立检查结论：AC1–AC8 全部通过（8/8），无失败项**；`python3 -m pytest -q` → `85 passed, 1 warning`（exit 0）；`python3 scripts/verify_cleaning.py --all` 与 `--check all` 均五项 PASS（exit 0）。审校（`domain-review-iter2`、`compliance-review-iter2`）与 Leader 终验尚未由 QA 代签，见 §7。

## 1. 执行摘要

1. QA 先写测试计划，再运行清洗入口：`python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --out data/cleaned --config config/cleaning.yaml` → `cleaned: input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 out=data/cleaned`，exit 0（日志 L1–L10）。
2. 从 REQ §5.1 原样提取唯一 bash 代码块（381 行，sha256 `c2ddc53bbffb6c7c1685f630e59a9c02826b2647c3f2979d48fc423ddcb10951`）到 `/tmp/iter2_qa_req.sh`，先整体执行（`FULL-BLOCK`，exit 0，L12–L28），再把同一块按 `# ---- C1` … `# ---- C8` 切分并前置 `XINSHEN_CORPUS_DIR` guard + `cd` 逐段执行（L30–L108）。所有命令原文、stdout/stderr 与退出码保存于原始日志。
3. 逐段执行结果：C1–C8 均输出 `PASS`、无 `ERR` 行、退出码 `0`；`FULL-BLOCK` 整体退出码 `0`。
4. 独立补充命令（完整输出与退出码见日志 EXTRA 段）：
   - `python3 -m pytest -q` → `85 passed, 1 warning in 4.29s`，exit 0（L110–L129）；
   - `python3 -m pytest tests/test_cleaning.py -k tokenizer -q` → `5 passed, 24 deselected, 1 warning`，exit 0（L131–L149）；
   - `python3 -m pytest tests/test_cleaning.py -k deterministic -q` → `5 passed, 24 deselected, 1 warning`，exit 0（L151–L169）；
   - `python3 scripts/verify_cleaning.py --all` → 五项 PASS，exit 0（L171–L183）；
   - `python3 scripts/verify_cleaning.py --check all` → 五项 PASS，exit 0（L185–L197）；
   - `python3 -m pytest -q tests/test_cleaning.py tests/test_cleaning_ablation.py` → `42 passed, 1 warning`，exit 0（L199–L216）。
5. 人工核对项已执行并留痕：REQ §5.1 代码块提取校验、报告/清单/结果 JSON 数字一致性、`excluded` 原因与按来源类型去向、语料侧页眉标记存在性（65/65、26/26）、文档行数与关键词、`term_aliases` 8 项、import 集合、fixture 大小（MANUAL/MANUAL-2，L218–L253）；结论全部符合。
6. 本轮执行期间未修改任何实现/配置/规范/测试/种子文件，未写入 `$XINSHEN_CORPUS_DIR`（`corpus_diff=0`），未执行任何 Git 写操作；QA 产物仅写入 `docs/testing/`。

## 2. 逐条 AC 结论总表

| AC | 结论 | 关键计数 / 退出码 | 证据（`C1-C8-raw.log` 行号） |
|---|---|---|---|
| AC1 | **通过** | C1 exit 0；`AC1 PASS tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 files=4`；`corpus_diff=0`；`verify determinism: PASS`；`pytest -k deterministic` 5 passed；`config` 六键、`max_segments_per_chunk=3`、`max_chunk_chars=1200`；imports 仅标准库 + `premise_distill` + 已声明可选 `yaml`；`--all`/`--check all` 五项按序 PASS | L30–L38（`AC1 PASS` L36）；整体 L12–L28；EXTRA-verify-all L171–L183；EXTRA-verify-check-all L185–L197；EXTRA-pytest-deterministic L151–L169 |
| AC2 | **通过** | C2 exit 0；`AC2 PASS segments=23530 chunks=18364 valid_quotes=5/5`；`verify provenance: PASS (segments=23530 chunks=18364 valid_quotes=5/5)`；多单元 chunk 1,249 个（106×2 + 1,143×3）；单单元 17,115 | L40–L48（`AC2 PASS` L46）；EXTRA-verify-all L178；MANUAL L218–L235 |
| AC3 | **通过** | C3 exit 0；`AC3 PASS {'excluded': 2570, 'merged': 3641, 'indexed': 17115, 'duplicate': 204} chunks=18364 excluded_rows=2570`；`verify accounting: PASS (input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570)`；对账等式成立 | L50–L58（`AC3 PASS` L56）；EXTRA-verify-all L179；MANUAL-2 L237–L253 |
| AC4 | **通过** | C4 exit 0；`AC4 PASS scanned=48 violations=0`；`verify hygiene: PASS (chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13)`；`data_ignored OK`；五个标记 `text_index` 命中 `{本地 Whisper:0, 原始音频见:0, 术语修复版:0, Notion page id::0, app 链接::0}`；语料侧标记 65/65、26/26；fixture 13 文件 13,103 字节；扫描 48 文件 0 违规 | L60–L68（`AC4 PASS` L66）；EXTRA-verify-all L180；MANUAL L218–L235；MANUAL-2 L237–L253 |
| AC5 | **通过** | C5 exit 0；`AC5 PASS raw_hits=19/20 cleaned_hits=20/20`；`raw_recall_at_5=0.95`、`cleaned_recall_at_5=1.00`；`1.00 ≥ 0.90` 且 `1.00 ≥ 0.95×0.90=0.855`；`results=20`、`id` 与种子一致；无原文键、无 >300 字符字符串；`verification` 对象不存在（REQ 为「若存在」）；报告含 `## ablation` 与 `recall@5` | L70–L78（`AC5 PASS` L76）；MANUAL L218–L235 |
| AC6 | **通过** | C6 exit 0；`AC6 PASS tokenizer_passed=5`（≥4）；`tests/test_cleaning*.py` 含 `trigram`/`NQ`/`ES`/`OB`/别名扩展关键词及 `Micro`/`Macro Time`/`SSMT`/`SMT`/`Kill Zone`；`config/cleaning.yaml` `term_aliases` 8/8；报告含 `## tokenizer` | L80–L88（`AC6 PASS` L86）；EXTRA-pytest-tokenizer L131–L149；MANUAL L218–L235 |
| AC7 | **通过** | C7 exit 0；`AC7 PASS`；`gaps` 6 项全部命中（`L24`/`V08`/`S01`–`S03` 含 `S02`、小红书、B站、X 仅 8 条、27 条旧稿引语、Discord 纯符号 `344` vs `69`）；`verify gaps: PASS (gaps_len=884)` | L90–L98（`AC7 PASS` L96）；EXTRA-verify-all L181 |
| AC8 | **通过** | C8 exit 0；`AC8 PASS pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0`；`pytest -q` 85 passed（≥30）；原有 5 文件单独运行 43 passed（≥43）；`tests/test_cleaning*.py` 2 文件 42 passed；`verify --all` 与 `--check all` exit 0；三文档 79/83/81 行且关键词/标题齐备；`git ls-files` 无 `data/` | L100–L108（`AC8 PASS` L106）；EXTRA-pytest-q L110–L129；EXTRA-verify-all L171–L183；EXTRA-verify-check-all L185–L197；EXTRA-pytest-cleaning L199–L216 |

## 3. 逐条 AC 详细结果

### AC1 — 确定性 / 原始只读 / 交付物 / 标准库（门禁 1）：**通过**

- C1 执行（`C1-C8-raw.log` L30–L38，exit 0）：stdout `AC1 PASS tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 files=4`，无 `ERR` 行。
- 子项核对：
  - ① 交付物齐备：`src/premise_distill/cleaning/__init__.py`（及 `config.py`/`normalize.py`/`parse.py`/`pipeline.py`/`retrieval_smoke.py`/`verify.py`）、`scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`scripts/eval_cleaning_retrieval.py`、`config/cleaning.yaml`、`docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、`docs/sources/chunk-schema.md`、`tests/test_cleaning.py`、`tests/fixtures/cleaning/`（13 个文件）、`data/cleaned/` 4 文件（`segments.jsonl` 13,241,921 B、`chunks.jsonl` 13,056,379 B、`excluded.jsonl` 302,997 B、`manifest.json` 124 B）；C1 无 ERR，MANUAL 实测一致。
  - ② 配置：`config/cleaning.yaml` 为合法 YAML 映射（PyYAML 6.0.1），含 `min_chars`、`max_segments_per_chunk`、`max_chunk_chars`、`chitchat_patterns`、`boilerplate`、`term_aliases` 六键；`max_segments_per_chunk == 3`；`max_chunk_chars == 1200`（正整数 ≤1200）；实测 `min_chars=5`、`chitchat_patterns` 5 条、`boilerplate` 映射 3 键。
  - ③ 仅标准库：AST 扫描 10 个文件（清洗包 7 个 `.py` + 三脚本），顶层 import 集合为 `['__future__', 'argparse', 'dataclasses', 'datetime', 'hashlib', 'json', 'math', 'os', 'pathlib', 'premise_distill', 're', 'sqlite3', 'subprocess', 'sys', 'tempfile', 'unicodedata', 'yaml']`；非标准库仅 `yaml`，`pyproject.toml` 的 `optional-dependencies.cleaning`/`dev` 已声明 `PyYAML>=6.0`；无网络/LLM 模块（C1 无 ERR，MANUAL 复核）。
  - ④ CLI：`clean_corpus.py --help` 含 `--corpus`/`--out`/`--config`（另有 `--manifest`）；`verify_cleaning.py --help` 含 `--check`、`determinism`/`provenance`/`accounting`/`hygiene`/`gaps`/`all`、`--all`；`--all`（L171–L183）与 `--check all`（L185–L197）均按 `determinism → provenance → accounting → hygiene → gaps` 顺序输出五项 `PASS` 并 exit 0。
  - ⑤ 确定性：两次临时目录重跑输出树哈希一致（`tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2`，4 文件）；`data/cleaned/` 与重跑结果一致（C1 无 ERR）；`manifest.json` 仅 6 个整数键、不含 `20xx-xx-xx` 日期戳；`verify_cleaning.py --check determinism` exit 0 且输出 `PASS (files=4 tree_sha256=61f3... corpus_diff=0)`；`pytest tests/test_cleaning.py -k deterministic` exit 0，5 passed（4 个 determinism 测试 + 1 个名称含 `deterministic` 的 tokenizer 短查询回退测试，见报告 `## determinism` 第 16 行与 `--collect-only` 列表）。
  - ⑥ 原始只读：C1 对 `knowledge/source_manifest.json` 所列全部来源文件运行前后 SHA-256 快照比较，无差异；`verify determinism` 输出 `corpus_diff=0`。
  - 报告 `## determinism` 节存在（`docs/sources/cleaning-report-v0.md` L9–L17），记录 tree_sha256、`corpus_diff=0` 与重跑一致。
- 证据：`C1-C8-raw.log` L30–L38、L151–L169、L171–L183、L185–L197；`docs/sources/cleaning-report-v0.md#determinism`。

### AC2 — 可追溯 / 引用回查（门禁 2）：**通过**

- C2 执行（`C1-C8-raw.log` L40–L48，exit 0）：stdout `AC2 PASS segments=23530 chunks=18364 valid_quotes=5/5`，无 `ERR` 行。
- 子项核对：
  - ① `segments.jsonl`（23,530 条）与 `chunks.jsonl`（18,364 条）每条含非空 `source_id`（全部 ∈ 清单 109 个 `sources`）、非空 `file`、非空 `locator`、`raw_hash` 匹配 `^sha256:[0-9a-f]{64}$`、`flags` 为数组；`unit_id` 与 `chunk_id` 分别唯一（C2 无 ERR）。
  - ② 每个 segment 满足 `raw_hash == "sha256:" + sha256(text_raw)`；单单元 chunk（17,115 个）的 `text_raw`/`raw_hash` 与对应 segment 完全一致；多单元 chunk（1,249 个：106 个 2 单元 + 1,143 个 3 单元）的 `text_raw` 为 `null`，`raw_hash` 按 `unit_ids` 顺序以 `|` 连接各 unit `raw_hash` 后二次 sha256 校验一致（C2 无 ERR；MANUAL 复核计数）。
  - ③ locator 形式：文字稿（4,137 条）含 `[hh:mm:ss` 与 `@char:`；课本/Notion（264/271 条）含 `§` 与 `L<数字>`；Discord（18,813 条）含 `@<数字>`；X（8 条）含 `@`；C2 对全部 segments+chunks 校验 0 拒绝。
  - ④ `verify_cleaning.py --check provenance` exit 0，输出 `PASS (segments=23530 chunks=18364 valid_quotes=5/5)`（L178）。
  - ⑤ 种子引用回查：`evals/seed/citation_cases.json` 的 5 条 `expected_verdict=valid` 引文（CC-01 `XS-BOOK-05`、CC-02 `XS-BOOK-06`、CC-03 `XS-V43`、CC-04 `XS-NOTION-15`、CC-05 `XS-Discord`）在同 `source_id`+`file` 的 segment `text_raw` 经空白/零宽归一化后 5/5 子串命中，`valid_quotes=5/5`。
  - ⑥ 双轨约束：每条 chunk `context_header` 非空且 `text_index` 以其开头；单单元 chunk 的 `text_raw` 不含 `context_header`（C2 无 ERR）。
  - ⑦ 报告 `## provenance` 节（`cleaning-report-v0.md` L19–L27）记录：23,530 segments / 18,364 chunks、按类型分布（video_transcript 4,137、textbook 264、notion_page 271、discord_dedup 18,813、x_tweets 8、bilibili_dynamics 12、xiaohongshu_notes 24、official_website 1，合计 23,530）、单/多单元 chunk 数、`valid_quotes=5/5`、locator 回查 100%、双轨约束；QA MANUAL 复核分布合计与单/多单元计数与实测一致。
- 证据：`C1-C8-raw.log` L40–L48、L178、L218–L235；`docs/sources/cleaning-report-v0.md#provenance`。

### AC3 — 不静默丢数据 / 对账（门禁 3）：**通过**

- C3 执行（`C1-C8-raw.log` L50–L58，exit 0）：stdout `AC3 PASS {'excluded': 2570, 'merged': 3641, 'indexed': 17115, 'duplicate': 204} chunks=18364 excluded_rows=2570`，无 `ERR` 行。
- 子项核对：
  - ① 全部 23,530 条 segment `disposition` ∈ {`indexed`,`excluded`,`duplicate`,`merged`}；`manifest.json` 六个顶层整数键 `input_units=23530, indexed=17115, excluded=2570, duplicate=204, merged=3641, chunks=18364`；`input_units == len(segments) == 17115+2570+204+3641`，各项与实际计数相等，`chunks == len(chunks.jsonl) == 18364`（C3 无 ERR；MANUAL 复核 manifest 值）。
  - ② `excluded.jsonl` 行数 2,570 == `excluded` 计数；每条 `unit_id`/`source_id`/`locator`/`reason` 非空；`unit_id` 集合 == `disposition=excluded` 的单元集合；excluded 单元不进入任何 chunk（C3 无 ERR）。
  - ③ 去向闭环：单单元 chunk（17,115）的单元 `disposition=indexed`；多单元 chunk（1,249，`unit_ids` 长度 2–3：106×2 + 1,143×3）的单元 `disposition=merged`；`indexed`+`merged` 单元（17,115+3,641=20,756）恰被 `chunks.jsonl` 的 `unit_ids` 覆盖；`duplicate`（204）与 `excluded`（2,570）单元不在任何 `unit_ids`（C3 无 ERR）。
  - ④ `verify_cleaning.py --check accounting` exit 0，输出 `PASS (input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570)`（L179）。
  - 人工复核报告 `## accounting` 数字（MANUAL-2 L237–L253）：排除原因合计 2,570 = `too_short` 2,317 + `chitchat` 94 + `low_info_symbols` 69 + `low_info_url` 54 + `metadata_only_link_only` 24 + `metadata_only_no_text` 12；按类型去向：文字稿 4,137 = merged 3,641 + indexed 195 + duplicate 204 + excluded 97；Discord 18,813 = indexed 16,380 + excluded 2,433；Notion 271 = indexed 269 + excluded 2；课本 264 = indexed 262 + excluded 2；X 8 indexed；官网 1 indexed；B站 12 excluded；小红书 24 excluded — 与报告 L33–L34 一致。
- 证据：`C1-C8-raw.log` L50–L58、L179、L237–L253；`docs/sources/cleaning-report-v0.md#accounting`。

### AC4 — 无污染 / 合规（门禁 4）：**通过**

- C4 执行（`C1-C8-raw.log` L60–L68，exit 0）：stdout `AC4 PASS scanned=48 violations=0`，无 `ERR` 行。
- 子项核对：
  - ① `verify_cleaning.py --check hygiene` exit 0，输出 `PASS (chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13)`（L180）；独立检查全部 18,364 个 chunk 的 `text_index` 对五个标记 `本地 Whisper`、`原始音频见`、`术语修复版`、`Notion page id:`、`app 链接:` 命中均为 0；语料侧非空转自检：65/65 份文字稿含 `本地 Whisper`、26/26 页 Notion 含 `Notion page id:`（MANUAL-2 复核）。
  - ② 公开仓库无清洗全文/原始语料：`git check-ignore -q data/cleaned/chunks.jsonl` exit 0（`data_ignored OK`，.gitignore 含 `/data/`）；`git ls-files` 70 个已跟踪文件不含 `data/`、`private/` 前缀，不含 `transcripts_zh/`、`transcripts_fixed/`、`corpus/`、`raw/`、`media/` 目录，不含 `discord_xinshen_dedup.jsonl`、`.mp4/.srt/.wav/.mp3/.m4a`、`.raw.txt`、`.sqlite/.sqlite3/.db`（C4 无 ERR）。
  - ③ 公开交付物合规扫描（`src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/` 共 48 个文本文件）：本机绝对路径前缀 0、个人邮箱形状 0（允许项除外）、凭据/私钥形状 0、禁用词正向命中 0、`xsec_token` 取值形状 0（C4 无 ERR；`verify hygiene` 输出 `compliance_scanned=48`、`pii_hits=0`）。
  - ④ `tests/fixtures/cleaning/`：13 个文件、合计 13,103 字节（≤200 KB）；路径不含 `@`；子目录仅 `distill_20261226/dedupe`，无 `data`/`cleaned`/`discord`/`notion`/`transcripts`/`corpus`/`raw` 子目录（C4 无 ERR；MANUAL 复核）。
  - 报告 `## hygiene` 节（`cleaning-report-v0.md` L40–L50）记录标记命中 0、语料侧 65/65 与 26/26、PII 与链接令牌处理口径、48 文件 0 违规、fixture 13 文件 13,103 字节。
- 证据：`C1-C8-raw.log` L60–L68、L180、L218–L253；`docs/sources/cleaning-report-v0.md#hygiene`。

### AC5 — 检索消融（门禁 5）：**通过**

- C5 执行（`C1-C8-raw.log` L70–L78，exit 0）：stdout `AC5 PASS raw_hits=19/20 cleaned_hits=20/20`，无 `ERR` 行；内部 `scripts/eval_cleaning_retrieval.py --queries evals/seed/retrieval_queries.json --raw --cleaned` exit 0。
- 子项核对：
  - ① 评测脚本 exit 0；查询集为 `evals/seed/retrieval_queries.json` 的 20 条。
  - ② 消融定义由脚本实现（`--raw` 用 `segments.jsonl` `text_raw` 建 FTS5 trigram 索引，`--cleaned` 用 `chunks.jsonl` `text_index`，共用 tokenizer 与 `term_aliases`）；C5 对结果与种子逐条校验通过。
  - ③ `cleaned_recall_at_5 = 1.00`（20/20）≥ 0.90；`raw_recall_at_5 = 0.95`（19/20，未命中 `RQ-12`）；`1.00 ≥ 0.95×0.90 = 0.855`，通过；无需回退规则。
  - ④ `evals/results/cleaning-v0.json` 有效 JSON：`retrieval.queries == 20`；`retrieval.results` 恰 20 条且 `id` 集合与种子一致（`RQ-01`…`RQ-20` 类，20 个唯一 id）；每条 `raw_top_source_ids`/`cleaned_top_source_ids` 为 ≤5 列表（实测最大长度均为 5）；`raw_hit`/`cleaned_hit` 布尔与 top 列表和 `expected_source_ids` 交集一致（`raw_hit=false` 仅 `RQ-12`，`cleaned_hit` 全 true）；`raw_recall_at_5=0.95 == 19/20`、`cleaned_recall_at_5=1.0 == 20/20`；递归扫描无 `text`/`text_raw`/`text_index`/`quote`/`content` 键，任意字符串 ≤300 字符；结果 JSON 无 `verification` 对象（REQ 为「若存在」条件，不触发）。
  - ⑤ 报告 `## ablation` 节（`cleaning-report-v0.md` L52–L60）记录 20 条查询、`raw_recall_at_5 = 0.95`（19/20，未命中 RQ-12）、`cleaned_recall_at_5 = 1.00`（20/20）、阈值判定与归因说明，含 `recall@5`。
  - ⑥ 独立审校复核留痕于 `docs/reviews/` 属 `domain-review-iter2` 职责；截至 QA 执行时 `docs/reviews/` 仅有 Iteration 0/1 报告，尚无 Iteration 2 审校文件，QA 不代签（见 §7）。
- 备注：C5 的评测命令按设计重写 `evals/results/cleaning-v0.json`（REQ §5.1 说明命令只写 `data/cleaned/`、`evals/results/` 与临时目录）；重写后内容与报告一致（queries=20、raw=0.95、cleaned=1.00、20 条结果）。
- 证据：`C1-C8-raw.log` L70–L78、L218–L235；`evals/results/cleaning-v0.json`；`docs/sources/cleaning-report-v0.md#ablation`。

### AC6 — 中文切词（门禁 6）：**通过**

- C6 执行（`C1-C8-raw.log` L80–L88，exit 0）：stdout `AC6 PASS tokenizer_passed=5`，无 `ERR` 行；内部 `pytest tests/test_cleaning.py -k tokenizer -q` → `5 passed, 24 deselected, 1 warning`（EXTRA 独立复跑 L131–L149，exit 0）。
- 子项核对：
  - ① `pytest tests/test_cleaning.py -k tokenizer -q` exit 0，`passed=5 ≥ 4`；5 个测试为 trigram 中文查询、短查询 LIKE 回退确定性、`NQ`/`ES`/`OB` 别名扩展、`Micro`/`Macro Time`/`SSMT`/`SMT`/`Kill Zone` 别名、全角/零宽归一化与短查询处理。
  - ② `tests/test_cleaning*.py`（`test_cleaning.py` + `test_cleaning_ablation.py`）文本含 `trigram`、`NQ`、`ES`、`OB` 与 `alias`/`别名`/`expand`/`extend`/`扩展` 关键词，含 `Micro`、`Macro Time`、`SSMT`、`SMT`、`Kill Zone`（C6 无 ERR）。
  - ③ `config/cleaning.yaml` 的 `term_aliases` 含 8 项：`NQ → [NQ, 纳指, 纳斯达克100, Nasdaq]`、`ES → [ES, 标普, 标普500, S&P]`、`OB → [OB, Order Block, 订单块]`、`Micro → [Macro Time, 宏观时间]`、`Macro Time → [Micro, 宏观时间]`、`SSMT → [SMT, 背离]`、`SMT → [SSMT, 背离]`、`Kill Zone → [Killzone, KZ, 关键时段]`（C6 无 ERR；MANUAL 复核）。
  - ④ 报告 `## tokenizer` 节（`cleaning-report-v0.md` L62–L72）记录 `5 passed`、覆盖点与配置。
- 证据：`C1-C8-raw.log` L80–L88、L131–L149、L218–L235；`docs/sources/cleaning-report-v0.md#tokenizer`。

### AC7 — 缺口登记（门禁 7）：**通过**

- C7 执行（`C1-C8-raw.log` L90–L98，exit 0）：stdout `AC7 PASS`，无 `ERR` 行。
- 子项核对：
  - ① 报告 `## gaps` 节（`cleaning-report-v0.md` L74–L83）登记 6 项：缺稿 `L24`、`V08`、`S01`–`S03`（含 `S02`）；小红书正文缺失（`XS-XHS` 24 条仅标题与链接，全部 excluded）；X 仅 8 条；B站动态无正文（`text=null`，12 条 excluded）；课本 27 条旧稿引语（`quote_outdated`）；Discord 纯符号口径差异 `344`（去重前）vs `69`（去重后，实测排除 69 条）。C7 关键词与正则在 `## gaps` 节全部命中。
  - ② `verify_cleaning.py --check gaps` exit 0，输出 `PASS (gaps_len=884)`（L181）。
  - 人工语义核对：`## gaps` 6 条与 REQ AC7 ① 的六项一一对应；小红书/ B站/xhs/ bilibili 均为 excluded 而非静默丢弃（与 AC3 `excluded.jsonl` 的 `metadata_only_link_only=24`、`metadata_only_no_text=12` 一致）。
- 证据：`C1-C8-raw.log` L90–L98、L181；`docs/sources/cleaning-report-v0.md#gaps`。

### AC8 — 综合测试与合规：**通过**

- C8 执行（`C1-C8-raw.log` L100–L108，exit 0）：stdout `AC8 PASS pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0`，无 `ERR` 行。
- 子项核对：
  - ① `python3 -m pytest -q` exit 0，`85 passed, 1 warning in 4.29s`（EXTRA L110–L129，85 ≥ 30）；原有 5 个测试文件（`test_audit_corpus.py`、`test_email_scan.py`、`test_eval_schema.py`、`test_repo_hygiene.py`、`test_seed_evals.py`）仍在，单独运行 C8 内 `orig_passed=43`（≥43，无回归；C7 历史基线 43）；`tests/test_cleaning*.py` 2 个文件存在且 `pytest -q tests/test_cleaning.py tests/test_cleaning_ablation.py` → `42 passed, 1 warning`，exit 0（EXTRA L199–L216）。
  - ② `python3 scripts/verify_cleaning.py --all` 与 `--check all` 均 exit 0，五项按序 `PASS`（EXTRA L171–L183、L185–L197）。
  - ③ 公开交付物合规扫描 48 个文本文件：本机路径 0、个人邮箱 0、凭据/私钥 0、禁用词正向命中 0、`xsec_token` 取值 0（C8 无 ERR）。
  - ④ 文档齐备：`cleaning-spec-v0.md` 79 行（≥40）含 `text_raw`、`text_index`、`locator`、`flags`、`excluded`、`context_header`、`determinism`（7/7）；`cleaning-report-v0.md` 83 行（≥60）含 `## determinism`、`## provenance`、`## accounting`、`## hygiene`、`## ablation`、`## tokenizer`、`## gaps` 七个二级标题；`chunk-schema.md` 81 行（≥30）含 `unit_id`、`chunk_id`、`source_id`、`locator`、`raw_hash`、`text_raw`、`text_index`、`context_header`、`flags`、`disposition`（10/10）。C8 无 ERR，MANUAL 复核行数与关键词。
  - ⑤ `git ls-files` 70 个已跟踪文件不含 `data/` 前缀（C8 无 ERR）。
- 观察（非失败）：`pytest` 的 1 条 warning 来自环境第三方插件 `anyio/pytest_plugin.py:14` 的 `PytestRemovedIn10Warning`（`CallSpec2` 更名提示），与项目代码无关，不影响任何判定。
- 证据：`C1-C8-raw.log` L100–L108、L110–L129、L171–L197、L199–L216；三份文档。

## 4. 独立命令结果

| 命令 | 退出码 | 实际输出摘要 | 证据（`C1-C8-raw.log`） |
|---|---:|---|---|
| `python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --out data/cleaned --config config/cleaning.yaml` | 0 | `cleaned: input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 out=data/cleaned` | L1–L10 |
| `bash /tmp/iter2_qa_req.sh`（REQ §5.1 bash 块原样，381 行，sha256 `c2ddc53b…`） | 0 | `AC1 PASS` … `AC8 PASS`（8/8） | L12–L28 |
| C1–C8 逐段 `bash /tmp/iter2_cN.sh` | 0（各段） | 各段 `ACn PASS`、无 `ERR` 行 | L30–L108 |
| `python3 -m pytest -q` | 0 | `85 passed, 1 warning in 4.29s` | L110–L129 |
| `python3 -m pytest tests/test_cleaning.py -k tokenizer -q` | 0 | `5 passed, 24 deselected, 1 warning in 0.18s` | L131–L149 |
| `python3 -m pytest tests/test_cleaning.py -k deterministic -q` | 0 | `5 passed, 24 deselected, 1 warning in 0.44s` | L151–L169 |
| `python3 scripts/verify_cleaning.py --all` | 0 | `verify determinism: PASS (… corpus_diff=0)` / `provenance: PASS (segments=23530 chunks=18364 valid_quotes=5/5)` / `accounting: PASS (input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570)` / `hygiene: PASS (chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13)` / `gaps: PASS (gaps_len=884)` | L171–L183 |
| `python3 scripts/verify_cleaning.py --check all` | 0 | 同 `--all`：五项按序 PASS | L185–L197 |
| `python3 -m pytest -q tests/test_cleaning.py tests/test_cleaning_ablation.py` | 0 | `42 passed, 1 warning in 2.05s` | L199–L216 |

## 5. 人工核对项记录

| 项 | 核对人 / 日期 | 方法 | 结论 | 证据 |
|---|---|---|---|---|
| REQ §5.1 代码块提取 | `qa-iter2` / 2026-12-29 | 正则提取 §5.1 的 ` ```bash ` 块到 `/tmp/iter2_qa_req.sh`，核对 381 行、含 C1–C8 八个标记，sha256 `c2ddc53bbffb6c7c1685f630e59a9c02826b2647c3f2979d48fc423ddcb10951` | 一致，原样执行 | 计划 §2；日志 L15–L16 |
| AC1 ② config 映射与阈值 | `qa-iter2` / 2026-12-29 | PyYAML 解析；六键存在；`max_segments_per_chunk=3`、`max_chunk_chars=1200` | 符合 | 计划 §3；日志 L36 |
| AC1 ③ import 集合 | `qa-iter2` / 2026-12-29 | AST 扫描 10 个文件，非标准库仅 `yaml`（`pyproject.toml` 可选依赖已声明） | 符合 | 本报告 §3 AC1；C1 无 ERR |
| AC1 ④ `--all` / `--check all` 五项顺序 | `qa-iter2` / 2026-12-29 | 观察两次运行的 stdout 顺序与退出码 | 顺序 `determinism→provenance→accounting→hygiene→gaps`，均 PASS，exit 0 | L171–L197 |
| AC2/AC3 报告与 manifest 数字一致性 | `qa-iter2` / 2026-12-29 | MANUAL-crosscheck：manifest 六个值均在报告出现；结果 JSON queries=20、raw=0.95、cleaned=1.00 与报告一致 | 一致 | L218–L235 |
| AC3 排除原因与按类型去向 | `qa-iter2` / 2026-12-29 | MANUAL-2 从 `excluded.jsonl` 与 `segments.jsonl`+清单 type 重算 | 与报告 `## accounting` 完全一致（合计 2,570；分布合计 23,530） | L237–L253 |
| AC4 语料侧页眉标记存在性 | `qa-iter2` / 2026-12-29 | MANUAL-2 按清单逐文件读取：文字稿含 `本地 Whisper` 65/65、Notion 含 `Notion page id:` 26/26 | 非空转 | L237–L253 |
| AC4/AC8 文档行数与关键词 | `qa-iter2` / 2026-12-29 | `wc -l`：spec 79、report 83、schema 81；关键词 grep 7/7、7 节、10/10 | 符合 | 本报告 §3 AC8 |
| AC5 结果 JSON 逐条一致性 | `qa-iter2` / 2026-12-29 | MANUAL：20 个唯一 id、raw 唯一未命中 RQ-12、cleaned 全命中、top 列表最大长度 5；C5 全量校验 `raw_hit`/`cleaned_hit` 与列表一致 | 符合 | L218–L235；C5 L76 |
| AC6 别名与测试覆盖 | `qa-iter2` / 2026-12-29 | MANUAL：`term_aliases` 8 项展开；`--collect-only` 列出 5 个 tokenizer 测试与 5 个 deterministic 名称匹配测试 | 符合 | L218–L235；EXTRA L131–L169 |
| AC7 gaps 语义 | `qa-iter2` / 2026-12-29 | 人工阅读 `## gaps` 6 条与 REQ AC7 ① 对照 | 6/6 对应 | 报告 L74–L83 |

## 6. 失败项清单

- **C1–C8 失败项：无**（8/8 通过，均 `ACn PASS`、无 `ERR` 行、退出码 0）。
- 需构建修复项：**无**。
- 观察项（非失败，不影响判定）：
  1. Iteration 2 交付物当前为工作区未提交改动（HEAD 为 Iteration 1 合并提交）；C4/C8 的 `git ls-files` 追踪扫描覆盖既有 70 个已跟踪文件，交付物本身由磁盘合规扫描（48 文件、0 违规）覆盖。提交后需按同一 C4/C8 命令复跑追踪文件扫描（见 §7）。
  2. `pytest` 输出 1 条 warning，来自环境第三方 anyio 插件（`PytestRemovedIn10Warning`），非项目代码问题。
  3. `pytest tests/test_cleaning.py -k deterministic` 命中 5 个测试：4 个 determinism 测试 + 1 个名称含 `deterministic` 的 tokenizer 短查询回退测试（报告 `## determinism` 已说明）；AC1 阈值仅要求退出 0，满足。
  4. AC5 raw 消融未命中 `RQ-12`（19/20=0.95），cleaned 命中 20/20=1.00；报告 `## ablation` 已如实记录，阈值通过。
  5. C5 的评测命令按 REQ §5.1 说明会重写 `evals/results/cleaning-v0.json`；重写后内容与报告数字一致（20 条、0.95/1.00）。
- 复测记录：见 §9（写入 QA 产物后的全量复跑结果）。

## 7. 未覆盖项与限制说明

1. **审校与 Leader 终验未由 QA 代签**：AC1/AC2/AC4/AC8 的合规审校（`compliance-review-iter2`）与 AC3/AC5/AC6/AC7 的领域审校（`domain-review-iter2`），以及 Leader `team-lead` 的逐条终验，属其他角色职责；本报告仅代表 QA 独立执行 REQ §5.1 的结果。截至执行时 `docs/reviews/` 尚无 Iteration 2 审校报告。
2. **提交后 C4/C8 复扫**：执行时本迭代交付物未纳入 `git ls-files`（70 个已跟踪文件）；`config/`、`src/`、`scripts/` 三新脚本、`tests/test_cleaning*.py`、`tests/fixtures/cleaning/`、`docs/sources/cleaning-*.md`、`chunk-schema.md`、`evals/results/` 等提交后，需按同一 C4/C8 命令复跑确认追踪扫描仍为 0 违规（QA 的磁盘扫描已对这些文件通过：48 文件 0 违规）。
3. **`data/cleaned/` 为本地派生层**：gitignored、不提交；QA 已重新运行清洗入口生成 4 文件（总约 26.6 MB），并核对树哈希与构建报告一致（`tree_sha256=61f3d76b…`，文件字节数与报告一致）。报告只引用聚合计数与哈希，未复制清洗原文。
4. **语料只读**：QA 未写入 `$XINSHEN_CORPUS_DIR`；C1/`verify determinism` 以运行前后来源 SHA-256 快照确认 `corpus_diff=0`。
5. **环境路径**：测试计划/报告不含本机绝对路径；原始日志按实保留命令输出（含 pytest 第三方插件路径与临时目录路径），报告引用时仅取计数/哈希。
6. **依赖**：PyYAML 6.0.1 已安装且 `pyproject.toml` 的 `optional-dependencies` 已声明；本环境不触发缺依赖分支。
7. **范围外**：未评价 Iteration 3–8 内容（规则库、正式检索器/引用校验器、工作流/Skill 等）。

## 8. 总结论

- **QA 独立检查结论：AC1–AC8 全部通过（8/8）。** C1–C8 均退出码 0、`ACn PASS`、无 `ERR` 行；阈值计数全部满足（`valid_quotes=5/5`、`cleaned_recall@5=1.00 ≥ 0.90` 且 `≥ raw×0.90`、`tokenizer_passed=5 ≥ 4`、gaps 6/6、`pytest_passed=85 ≥ 30`、`orig_passed=43 ≥ 43`、`compliance_violations=0`、`corpus_diff=0`）；`python3 -m pytest -q` 为 `85 passed`（exit 0）；`python3 scripts/verify_cleaning.py --all` 与 `--check all` 均五项 PASS（exit 0）；无失败项、无需构建修复项。
- 遗留事项（不影响 QA 逐条结论，供 Leader 推进验收）：(a) `domain-review-iter2` 与 `compliance-review-iter2` 独立审校报告待出具（含 AC5 ⑥ 消融复核留痕）；(b) 交付物提交后复跑 C4/C8 追踪文件扫描；(c) Leader 按 REQ v1.0 逐条终验并写入 `docs/iterations/ITER-20261229-02-cleaning-v0.md`。

## 9. 写入 QA 产物后的复跑记录

在测试计划、原始日志与测试报告写入 `docs/testing/` 后，QA 按同一 REQ §5.1 命令全量复跑 C1–C8 与独立补充命令，原始输出追加于 `C1-C8-raw.log` 的 `RETEST-*` 章节（L256–L453）：

- `RETEST-FULL-BLOCK`（L256–L271，exit 0）：`AC1 PASS` … `AC8 PASS`（8/8）与首次一致。
- `RETEST-C1`（L274–L281，exit 0）：`AC1 PASS tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 files=4`。
- `RETEST-C2`（L284–L291，exit 0）：`AC2 PASS segments=23530 chunks=18364 valid_quotes=5/5`。
- `RETEST-C3`（L294–L301，exit 0）：`AC3 PASS {'excluded': 2570, 'merged': 3641, 'indexed': 17115, 'duplicate': 204} chunks=18364 excluded_rows=2570`。
- `RETEST-C4`（L304–L311，exit 0）：`AC4 PASS scanned=48 violations=0`。
- `RETEST-C5`（L314–L321，exit 0）：`AC5 PASS raw_hits=19/20 cleaned_hits=20/20`。
- `RETEST-C6`（L324–L331，exit 0）：`AC6 PASS tokenizer_passed=5`。
- `RETEST-C7`（L334–L341，exit 0）：`AC7 PASS`。
- `RETEST-C8`（L344–L351，exit 0）：`AC8 PASS pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0`。
- `RETEST-EXTRA-pytest-q`（L354–L372，exit 0）：`85 passed, 1 warning in 4.30s`。
- `RETEST-EXTRA-pytest-tokenizer`（L375–L392，exit 0）：`5 passed, 24 deselected, 1 warning in 0.17s`。
- `RETEST-EXTRA-pytest-deterministic`（L395–L412，exit 0）：`5 passed, 24 deselected, 1 warning in 0.41s`。
- `RETEST-EXTRA-verify-all`（L415–L426，exit 0）：五项 `PASS`（`corpus_diff=0`、`valid_quotes=5/5`、`excluded_rows=2570`、`marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13`、`gaps_len=884`）。
- `RETEST-EXTRA-verify-check-all`（L429–L440，exit 0）：同上五项 `PASS`。
- `RETEST-STATUS`（L443–L453）：`tracked_files=70`；未跟踪/修改条目 19 项（较执行前新增 3 项 QA 产物）；`docs/testing/` 下本迭代 3 项产物（测试计划 21,996 字节、测试报告 32,920 字节、原始日志 22,380 字节）不在 C4/C8 的 `dels` 扫描范围。

复跑结论：与首次执行完全一致，**AC1–AC8 全部通过（8/8）**，无失败项；QA 产物未影响任何检查结果。

终态复核（本节写入测试报告后）：
- `FINAL-C4`（L456–L463，exit 0）：`AC4 PASS scanned=48 violations=0`。
- `FINAL-C8`（L466–L473，exit 0）：`AC8 PASS pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0`。
- `FINAL-STATS`（L475–L481）：`tracked_files=70`、`porcelain_entries=19`、`raw_log_lines=478`、`raw_log_bytes=23240`、exit 0。终态与初测一致。

## 10. 复测记录（合成 fixture 修复后）

> 说明：team-lead 任务要求新增「§9 复测记录（合成 fixture 修复后）」节；本报告此前已有 `## 9. 写入 QA 产物后的复跑记录`，为保留原报告内容与编号，本次复测记录编为 §10（内容即任务所指的合成 fixture 修复后复测记录）。

- **触发**：合规审校 `compliance-review-iter2` 初审 B-1 指出 `tests/fixtures/cleaning/` 非纯合成（含语料原文片段）；构建角色已将 13 个 fixture 全部改写为自造合成内容，并更新 `tests/test_cleaning.py`（29,932 字节，mtime 02:08）与 `tests/test_cleaning_ablation.py`（12,823 字节，mtime 02:14）；`src/`、`scripts/`、`config/cleaning.yaml` 未变（mtime 01:20–01:39；`config/cleaning.yaml` 3,389 字节）。
- **复测环境与时间**：2026-12-29 02:24:26 — 02:25:20（UTC+8）/ 2026-12-28T18:24:26Z — 18:25:20Z；仓库根、分支 `iter/ITER-20261229-02-cleaning-v0`、HEAD `9e5e5efa2d72f76328475dd877ead0584fec6894`；Python 3.12.3、pytest 9.2.0、PyYAML 6.0.1；`$XINSHEN_CORPUS_DIR` 只读导出；REQ 未变（§5.1 提取块 381 行，sha256 `c2ddc53bbffb6c7c1685f630e59a9c02826b2647c3f2979d48fc423ddcb10951`）。
- **原始日志**：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-retest.log`（75 行，3,965 字节；不含本机绝对路径）。
- **复测命令与结果**：

| 命令 | 退出码 | 实际输出摘要 | 证据（`C1-C8-retest.log` 行号） |
|---|---:|---|---|
| `bash /tmp/iter2_qa_req.sh`（REQ §5.1 整块：清洗入口 + C1–C8） | 0 | `AC1 PASS tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 files=4`；`AC2 PASS segments=23530 chunks=18364 valid_quotes=5/5`；`AC3 PASS {'excluded': 2570, 'merged': 3641, 'indexed': 17115, 'duplicate': 204} chunks=18364 excluded_rows=2570`；`AC4 PASS scanned=48 violations=0`；`AC5 PASS raw_hits=19/20 cleaned_hits=20/20`；`AC6 PASS tokenizer_passed=5`；`AC7 PASS`；`AC8 PASS pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0`；无 `ERR` 行 | L11–L24 |
| `python3 -m pytest -q` | 0 | `85 passed, 1 warning in 4.23s`（第三方 anyio 插件 warning） | L29–L45 |
| `python3 scripts/verify_cleaning.py --all` | 0 | 五项按序 PASS：`determinism (files=4 tree_sha256=61f3d76b… corpus_diff=0)`、`provenance (segments=23530 chunks=18364 valid_quotes=5/5)`、`accounting (input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570)`、`hygiene (chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13)`、`gaps (gaps_len=1229)` | L50–L59 |

- **AC1–AC8 复测结果**：**全部 PASS（8/8）**，与初测一致；无 `ERR` 行，无失败项。
- **终态快照**（`SNAPSHOT`，L64–L74）：
  - `tests/fixtures/cleaning/`：13 个文件、12,998 字节（≤200 KB；修复前 13,103 字节）；C4 通过（路径不含 `@`、无禁用子目录）。
  - `data/cleaned/` 4 文件与初测逐字节一致：`segments.jsonl` 13,241,921 B（sha256 前缀 `fb4a04044741f143`）、`chunks.jsonl` 13,056,379 B（`aec011074e533b9b`）、`excluded.jsonl` 302,997 B（`d2932f461f57c8b7`）、`manifest.json` 124 B（`efbaafecd127000c`）；`tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2` 不变。
  - `evals/results/cleaning-v0.json` 8,452 字节（sha256 前缀 `64446064aada10f6`，与合规审校复审记录一致）。
  - `tracked_files=70`；`porcelain_entries=21`（较初测新增 `docs/reviews/` 两份审校报告与本次复测日志）。
  - 说明：`docs/sources/cleaning-report-v0.md` 于 02:10 有更新（`## gaps` 第 6 条 Discord 纯符号口径说明细化，`gaps_len` 由 884 变为 1229；文档仍 83 行、七个二级标题齐备，AC7/C7 复测 PASS）；`cleaning-spec-v0.md` 79 行、`chunk-schema.md` 81 行不变；`data/cleaned/` 与 `evals/results/cleaning-v0.json` 哈希未因该文档更新而变化。
- **复测结论**：**最终工作区（合成 fixture 修复后）AC1–AC8 仍全部通过（8/8）**；`pytest -q` 85 passed（exit 0）；`verify_cleaning.py --all` 五项 PASS（exit 0）；fixture 13 文件 12,998 字节。本次复测仅写入 `docs/testing/`（测试报告本节与 `C1-C8-retest.log`），未修改实现/配置/测试/规范/结果/审校文件，未执行 Git 写操作，未写入语料（`corpus_diff=0`）。
