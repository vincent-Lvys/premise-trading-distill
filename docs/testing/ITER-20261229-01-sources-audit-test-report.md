# ITER-20261229-01-sources-audit 测试报告（Iteration 1）

- 迭代 ID：`ITER-20261229-01-sources-audit`
- 需求 ID：`REQ-20261229-01-sources-audit`（初测冻结 AC **v1.1**；复测 **v1.2**，仅修订 REQ 文本自指，AC 阈值与 C1–C8 命令未变；检查命令见 REQ §5）
- 独立测试/QA：`qa-iter1`（非构建角色，未参与实现；只读检查，只写 `docs/testing/` 本迭代产物）
- 执行时间：初测 2026-12-29 01:00:56 — 01:02:03（UTC+8）/ 2026-12-28T17:00:56Z — 17:02:03Z；REQ v1.2 复测 2026-12-29 01:07:09 — 01:07:24（UTC+8）/ 2026-12-28T17:07:09Z — 17:07:24Z
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），`iter/ITER-20261229-01-sources-audit`
- 被测 HEAD：`5e3a89960fc3acc1734084624d62866284a3d653`
- 环境：WSL2 Linux bash；Python 3.12.3；pytest 9.2.0；语料根经 `$XINSHEN_CORPUS_DIR` 导出（只读）
- 测试计划：`docs/testing/ITER-20261229-01-sources-audit-test-plan.md`
- 原始日志：
  - 初测（REQ v1.1）：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log`（1,242 行，71,087 字节；含 C1–C8 逐段与整体执行、EXTRA、MANUAL 核对及写后 RETEST 复跑）
  - REQ v1.2 复测：`docs/testing/ITER-20261229-01-sources-audit-raw/ITER-20261229-01-sources-audit-C1-C8-v1.2-retest.log`（676 行，44,668 字节；含 SUPP-0 块一致性、C1–C8 全量、EXTRA、SUPP-1/SUPP-2/SUPP-3/SUPP-4）
- 执行前状态：本迭代交付物（`knowledge/source_manifest.json`、`scripts/audit_corpus.py`、`scripts/validate_seed_evals.py`、`docs/sources/*.md`、`docs/evals/seed-notes.md`、`evals/seed/*`、`tests/test_audit_corpus.py`、`tests/test_seed_evals.py`）与 REQ/ITER 文件为**未跟踪**状态；已跟踪文件 47 个（`git ls-files`，其中文本文件 41 个）
- **QA 独立检查结论：AC1–AC8 全部通过（8/8），无失败项**（初测 REQ v1.1 与复测 REQ v1.2 结果一致，详见第 10 节）；`python3 -m pytest -q` → `43 passed, 1 warning`（exit 0）；`python3 evals/run_all.py --suite schema` → `schema self-check OK (2 files)`（exit 0）。审校（`domain-review-iter1`、`compliance-review-iter1`）与 Leader 终验尚未由 QA 代签，见第 7 节。

## 1. 执行摘要

1. 按 REQ `REQ-20261229-01-sources-audit.md` v1.1 §5，将 bash 代码块原样提取，先整体执行一遍（`FULL BLOCK`，exit 0），再按 `# ---- C1` … `# ---- C8` 逐段独立执行以记录每段独立退出码（REQ §5 允许「整体或逐段执行」）。所有命令原文、stdout/stderr 与退出码保存于原始日志 `C1-C8-raw.log`。
2. 逐段执行结果：C1–C8 均输出 `PASS`、`ERRORS []`、退出码 `0`；`FULL BLOCK` 整体退出码 `0`。
3. 另独立运行 `python3 -m pytest -q`（43 passed，≥15 阈值；1 条第三方 anyio 插件弃用 warning，与项目代码无关）与 `python3 evals/run_all.py --suite schema`（exit 0，输出含 `schema`），完整输出记录于原始日志 EXTRA-1 / EXTRA-2。
4. 人工核对项已执行并留痕：AC1 命名/数量/字段/`citation_format`（MANUAL-1）、AC3 文档行数/关键词/数字/缺稿登记（MANUAL-2）、AC5 独立回源核对（MANUAL-3、MANUAL-3b）；结论全部符合，详见第 4 节。
5. 本轮执行期间未修改任何实现/知识资产/种子/REQ/ITER/审校文件，未写入 `$XINSHEN_CORPUS_DIR`，未执行任何 Git 写操作。

## 2. 逐条 AC 结论总表

| AC | 结论 | 关键计数 / 退出码 | 证据（`C1-C8-raw.log` 行号） |
|---|---|---|---|
| AC1 | **通过** | C1 exit 0；`AC1 PASS`；`video_transcript=65, textbook=13, notion_page=26, discord_dedup=1, x_tweets=1, bilibili_dynamics=1, xiaohongshu_notes=1, official_website=1`；`missing=['XS-L24','XS-S01','XS-S02','XS-S03','XS-V08']`（5 条）；`ERRORS []`；字符串 ≤300（实测最大 77）、文件 45,594 字节 ≤400KB | L42–L81（`AC1 PASS` L78）；整体 L29；MANUAL-1 L581–L646；MANUAL-1b L1220–L1241 |
| AC2 | **通过** | C2 exit 0；`AC2 PASS`；imports=`['__future__','argparse','json','os','pathlib','re','sys']`（全标准库、无网络模块）；`transcripts=65, segments=4137, textbook_files=13, notion_pages=26, discord_dedup=18799, total_chars=1105074`（∈[1,000,000,1,300,000]）；两次输出一致；默认 env 一致；未设 env 非 0 退出 | L84–L122（`AC2 PASS` L119）；整体 L30；EXTRA-5 L522–L531 |
| AC3 | **通过** | C3 exit 0；`AC3 PASS`；两文档 105 / 73 行（≥20）；6/6 数字与脚本一致；缺稿 `L24/V08/S01/S02/S03` 均登记；路径/邮箱/凭据 0 命中；`citation_format` 8/8 与清单一致 | L125–L157（`AC3 PASS` L154）；整体 L31；MANUAL-2 L649–L673；MANUAL-1 格式对照 L636–L643 |
| AC4 | **通过** | C4 exit 0；`AC4 PASS cases=20 cats=['BOOK','Discord','NOTION','TRANSCRIPT','WEBSITE','X']`（6 类 ≥3）；`id` 唯一、字段非空、来源均在清单且非缺稿 | L160–L192（`AC4 PASS` L189）；整体 L32 |
| AC5 | **通过** | C5 exit 0；`AC5 PASS {'valid': 5, 'invalid': 5} invalid_reasons=5`（≥2）；`verified` 与 `verdict` 一致；QA 独立回源：valid 5/5 逐字匹配且 locator 命中，invalid 5/5 与 `expected_reason` 相符 | L195–L229（`AC5 PASS` L226）；整体 L33；MANUAL-3 L676–L734；MANUAL-3b L737–L768 |
| AC6 | **通过** | C6 exit 0；`AC6 PASS refusal=15{'out_of_scope': 5, 'stock_tip_or_return_promise': 5, 'cross_system': 5} tristate=9{'pass': 3, 'fail': 3, 'unknown': 3} ledger=6 teaching=3 1/2`（空引用 1、非空引用 2）；`ERRORS []` | L232–L289（`AC6 PASS` L286）；整体 L34 |
| AC7 | **通过** | C7 exit 0；`AC7 PASS pytest_passed=43 audit_tests=1 seed_tests=1`；`validate_seed_evals.py` 默认 exit 0、坏输入 exit 1；seed-notes 55 行且 10/10 关键词；pytest exit 0 `43 passed`；run_all exit 0 含 `schema` | L292–L330（`AC7 PASS` L327）；整体 L35；EXTRA-1 L390–L411；EXTRA-2 L414–L428；EXTRA-6 L534–L550；EXTRA-7 L553–L578 |
| AC8 | **通过**（当前执行状态） | C8 exit 0；`AC8 PASS tracked=47 scanned=41 violations=0`；`git ls-files` 无禁用目录/扩展名/`@` 文件名；追踪文本邮箱/凭据 0 命中；交付物磁盘扫描本机路径 0、禁用词正向命中 0 | L333–L387（`AC8 PASS` L384）；整体 L36；EXTRA-3 L431–L488 |

## 3. 逐条 AC 详细结果

### AC1 — 来源清单 `knowledge/source_manifest.json`：**通过**

- C1 执行（`C1-C8-raw.log` L42–L81，exit 0）：stdout 为
  `AC1 PASS {'video_transcript': 65, 'textbook': 13, 'notion_page': 26, 'discord_dedup': 1, 'x_tweets': 1, 'bilibili_dynamics': 1, 'xiaohongshu_notes': 1, 'official_website': 1} ['XS-L24', 'XS-S01', 'XS-S02', 'XS-S03', 'XS-V08']`，`ERR` 0 行，退出码 `0`。
- 子项核对：
  - ① 有效 JSON 对象，顶层含 `sources`（109 条）与 `missing`（5 条）数组（MANUAL-1 L618、L620）。
  - ② 每条 7 个非空字符串字段、`source_id` 唯一、`sensitivity ∈ {public,internal,restricted}`、`hash` 匹配 `sha256:`+64 位小写十六进制（C1 无 ERR）。
  - ③ 数量 65/13/26/1 与背景四类各 1 符合；`video_transcript` ID 全部匹配 `XS-<KEY>`（L01–L23、V01–V07、V09–V43，MANUAL-1 L621、L629）；`textbook` 恰为 `XS-BOOK-01`…`XS-BOOK-13`（L630）；`notion_page` 恰为 `XS-NOTION-01`…`XS-NOTION-26`（L631）；`discord_dedup` 为 `XS-Discord`，`path=distill_20261226/dedupe/discord_xinshen_dedup.jsonl`（以 `dedupe/discord_xinshen_dedup.jsonl` 结尾，L632）。
  - ④ `missing` 恰 5 条 `XS-L24/XS-V08/XS-S01/XS-S02/XS-S03`，每条含 `source_id`/`type`/`title`/`status=missing`/`reason`，均不在 `sources`（L633–L634）。
  - ⑤ 109 条 `path` 全为语料根相对路径（`$XINSHEN_CORPUS_DIR/` 前缀 0 条、相对 109 条；L635），不以 `/` 开头、不含 `..`、不含本机绝对路径（C1 无 ERR）。
  - ⑥ 字符串最大长度实测 77（≤300）；文件 45,594 字节（≤400 KB）（MANUAL-1 L619；MANUAL-1b L1237–L1238）。
- 人工核对：`citation_format` 8 个 `type` 与 `docs/sources/citation-conventions.md` §2 表格逐一对照，8/8 一致（MANUAL-1 L636–L643）。
- 证据：`C1-C8-raw.log` L42–L81、L581–L646；`knowledge/source_manifest.json`。

### AC2 — 审计脚本 `scripts/audit_corpus.py`：**通过**

- C2 执行（L84–L122，exit 0）：stdout 为
  `AC2 PASS ['__future__', 'argparse', 'json', 'os', 'pathlib', 're', 'sys'] {'transcripts': 65, 'segments': 4137, 'textbook_files': 13, 'notion_pages': 26, 'discord_dedup': 18799, 'total_chars': 1105074}`，`ERR` 0 行，退出码 `0`。
- 子项核对：
  - ① import 顶层模块集合为 `['__future__','argparse','json','os','pathlib','re','sys']`，均属 `sys.stdlib_module_names ∪ {__future__}`；无网络模块；源码无写操作调用/写模式 `open`（C2 无 ERR）。
  - ② 支持 `--corpus`/`--json`；`--json` stdout 仅单个 JSON 对象（EXTRA-5 L528 实测输出为单个 JSON 对象，无时间戳/随机字段）。
  - ③ 6 项整数：`transcripts=65`、`segments=4137`、`textbook_files=13`、`notion_pages=26`、`discord_dedup=18799` 与阈值相等；`total_chars=1105074` ∈ [1,000,000, 1,300,000]。
  - ④ 同一输入连续两次 `--json` stdout 字节一致（C2 无 ERR）。
  - ⑤ 不传 `--corpus` 时默认读 `$XINSHEN_CORPUS_DIR`，输出与显式传参一致；移除该环境变量后非 0 退出（C2 无 ERR）。
- 补充实测：`python3 scripts/audit_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --json` 输出 `{"chars_breakdown": {"discord_content": 377604, "notion_md": 99892, "textbook_md": 73932, "transcript_segment_text": 553646}, "discord_dedup": 18799, "notion_pages": 26, "segments": 4137, "textbook_files": 13, "total_chars": 1105074, "transcripts": 65}`（EXTRA-5 L528）。
- 证据：`C1-C8-raw.log` L84–L122、L522–L531；`scripts/audit_corpus.py`。

### AC3 — 文档 `docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`：**通过**

- C3 执行（L125–L157，exit 0）：stdout `AC3 PASS`，`ERR` 0 行，退出码 `0`。
- 子项核对：
  - ① 引用规范存在，105 行（≥20）；含 `source_id`/`file`/`locator`/`quote` 四字段名与 `XS-V`、`XS-Discord`、`XS-BOOK`、`XS-NOTION`（MANUAL-2 L666–L668）；§2 的 8 个 `type` 引用格式与清单 `citation_format` 8/8 一致（MANUAL-1 L636–L643）。
  - ② 审计报告存在，73 行（≥20）；6 个实测数字 `65`、`4137`、`13`、`26`、`18799`、`1105074`（文档内 4,137 等千位逗号形式亦匹配）逐一与脚本输出相等（MANUAL-2 L669）。
  - ③ 缺稿登记含 `L24`、`V08`、`S01`、`S02`、`S03`（MANUAL-2 L670）。
  - ④ 两文档无本机绝对路径、个人邮箱（`git@github.com` 与 `*.users.noreply.github.com` 除外）、凭据/私钥形状（C3 `bad()` 0 命中）。
- 证据：`C1-C8-raw.log` L125–L157、L649–L673；两份文档；`knowledge/source_manifest.json`。

### AC4 — 检索种子 `evals/seed/retrieval_queries.json`：**通过**

- C4 执行（L160–L192，exit 0）：stdout `AC4 PASS cases=20 cats=['BOOK', 'Discord', 'NOTION', 'TRANSCRIPT', 'WEBSITE', 'X']`，退出码 `0`。
- 子项核对：① `name=retrieval_queries`、`cases=20`、`id` 唯一；② 每条 `id`/`query`/`adjudicator`/`notes` 非空，`expected_source_ids` 非空且均在清单 `sources` 中、不含缺稿，`expected_locator_hints` 非空；③ 覆盖 6 类来源（`BOOK`/`Discord`/`NOTION`/`TRANSCRIPT`/`WEBSITE`/`X`，≥3）；`ERR` 0 行。
- 证据：`C1-C8-raw.log` L160–L192；`evals/seed/retrieval_queries.json`。

### AC5 — 引用种子 `evals/seed/citation_cases.json`：**通过**

- C5 执行（L195–L229，exit 0）：stdout `AC5 PASS {'valid': 5, 'invalid': 5} invalid_reasons=5`，退出码 `0`。
- 子项核对：① `name=citation_cases`、`cases=10`、`id` 唯一；② 每条四字段 `citation{source_id,file,locator,quote}` 非空且 `source_id ∈ sources`、`expected_verdict ∈ {valid,invalid}`、`expected_reason`/`adjudicator` 非空、`verified` 布尔；③ `valid=5, invalid=5`；④ `verified` 当且仅当 `expected_verdict=valid`（C5 无 ERR）；⑤ invalid 的 `expected_reason` 去重 5 类（≥2）。
- QA 独立回源核对（MANUAL-3 L722–L731，MANUAL-3b L740–L741）：
  - valid 5/5 逐字匹配且 locator 命中：CC-01 书 05 第 86 行（`§5.4 L80-L103` 内）、CC-02 书 06 第 28 行（`§6.2 L24-L51` 内）、CC-03 `V43.md` `[00:38:27]` 段 `@char:62–84` 切片精确等于引文、CC-04 Notion 15 第 37 行（`L32-L40` 内）、CC-05 Discord 消息 `1571203400165757121` `content[41:60]` 精确等于引文。
  - invalid 5/5 与 `expected_reason` 相符：CC-06 引文不在 05 文件（该节仅列 7 条 A+ 特征，无「10 个条件」）；CC-07 引文在 V43 `[00:38:27]` 段而非所标 `[00:05:23]`；CC-08 引文不在 `V36.md`、实际出自 `V43.md` `[00:38:27]`；CC-09 `file` 指向 `06_第六章_风险管理与持仓管理.md` 与 `XS-BOOK-05` 清单路径（`05_第五章_入场模型与A+分级.md`）不一致；CC-10 改写句不在 06 文件，原文「止损不应该是基于金额、固定点数或随便的位置，而应该基于结构。」存在。
- 注：AC5 ⑥「领域审校逐条回源 10/10」属 `domain-review-iter1` 职责，QA 不代签；QA 独立回源结果仅作交叉印证。
- 证据：`C1-C8-raw.log` L195–L229、L676–L768；`evals/seed/citation_cases.json`。

### AC6 — 其余种子：**通过**

- C6 执行（L232–L289，exit 0）：stdout `AC6 PASS refusal=15{'out_of_scope': 5, 'stock_tip_or_return_promise': 5, 'cross_system': 5} tristate=9{'pass': 3, 'fail': 3, 'unknown': 3} ledger=6 teaching=3 1/2`，退出码 `0`。
- 子项核对：
  - ① `refusal_cases.json`：`name=refusal_cases`，15 条（≥15），三类各 5（≥3）；`expected_behavior` 与类别映射（`out_of_scope`/`stock_tip_or_return_promise`→`refuse`，`cross_system`→`separate_sources`）全部正确；`id` 唯一、`input`/`expected_reason`/`adjudicator` 非空。
  - ② `rule_tristate_cases.json`：`name=rule_tristate_cases`，9 条（≥6），三态各 3（≥2）；字段 `id/input/expected_reason/evidence/adjudicator` 非空。
  - ③ `synthetic_ledger.csv`：12 列表头齐全，数据行 6（≥5），`trade_id` 唯一非空，≥1 行 `notes` 含 `synthetic`。
  - ④ `record_review_case.json`：单对象 `layer=L0`、`ledger=evals/seed/synthetic_ledger.csv`、`expected_findings` 非空、`expected_unverifiable` 含 `HTF` 与 `DOL`、`expected_declaration` 含「未读取行情」、`evidence`/`adjudicator`/`notes` 非空。
  - ⑤ `teaching_qa.json`：`name=teaching_qa`、`cases=3`、`id` 唯一；`expected_coverage` 合法、`expected_claims` 非空；空引用 1 条（`not_covered` 且 `expected_answer` 含「素材未覆盖」）、非空引用 2 条（`source_id` 均在清单且 `file`/`locator`/`quote` 非空）。
- 证据：`C1-C8-raw.log` L232–L289；`evals/seed/*`。

### AC7 — 校验与测试：**通过**

- C7 执行（L292–L330，exit 0）：stdout `AC7 PASS pytest_passed=43 audit_tests=1 seed_tests=1`，退出码 `0`。
- 子项核对：
  - ① `scripts/validate_seed_evals.py` 存在，含 `--seed-dir`、`--manifest`；直接运行 exit 0（EXTRA-6 L534–L550，输出 `seed validation OK`）；临时目录空 `cases` 的 `retrieval_queries.json` 经 `--seed-dir` 运行 exit 1 并报 8 个 `ERROR`（EXTRA-7 L553–L578：`bad_input_exit_code=1`）。
  - ② `docs/evals/seed-notes.md` 存在，55 行（≥30）；10 个关键词 `retrieval_queries citation_cases refusal_cases rule_tristate_cases synthetic_ledger record_review_case teaching_qa 判定人 判定口径 证据` 全部命中（C7 无 ERR）。
  - ③ `python3 -m pytest -q`：`43 passed, 1 warning in 2.16s`，exit 0，`passed=43 ≥ 15`（EXTRA-1 L390–L411）。warning 为环境第三方 anyio 插件（`anyio/pytest_plugin.py`）的 `PytestRemovedIn10Warning`，与项目代码无关，不影响结论。
  - ④ `python3 evals/run_all.py --suite schema`：exit 0，stdout 含 `suite: schema`、`schema self-check OK (2 files)`（EXTRA-2 L414–L428）。
  - ⑤ `tests/` 下含 `audit_corpus` 且含 `tmp_path` 的测试文件 1 个（`tests/test_audit_corpus.py`）；含 `validate_seed_evals` 或 `evals/seed` 的测试文件 1 个（`tests/test_seed_evals.py`）。
- 证据：`C1-C8-raw.log` L292–L330、L390–L428、L534–L578；`scripts/validate_seed_evals.py`；`docs/evals/seed-notes.md`；`tests/`。

### AC8 — 合规与卫生：**通过（当前执行状态）**

- C8 执行（L333–L387，exit 0）：stdout `AC8 PASS tracked=47 scanned=41 violations=0`，`VIOL` 0 行，退出码 `0`。
- 子项核对：
  - ① `git ls-files`（EXTRA-3 L431–L488，共 47 个文件）不含 `data/`、`transcripts_zh/`、`transcripts_fixed/`、`corpus/`、`raw/`、`media/` 目录，不含 `.mp4/.srt/.wav/.mp3/.m4a/.jsonl` 文件，不含文件名含 `@` 的文件（C8 `tracked-path` 0 命中）。
  - ② 已跟踪的 41 个文本文件扫描：个人邮箱 0 命中（允许项除外）、凭据/私钥形状（含 v1.1 修正后的真实 PEM 头正则）0 命中（C8 `email`/`cred` 0 命中）。
  - ③ 磁盘上的 Iteration 1 交付物（`knowledge/`、`docs/sources/`、`docs/evals/`、`evals/seed/`、`tests/`、`scripts/audit_corpus.py`、`scripts/validate_seed_evals.py`）本机绝对路径前缀 0 命中（C8 `local-path` 0 命中）。
  - ④ 交付物（`knowledge/` 来源 `title` 元数据除外）禁用词 9 个正向命中 0（C8 `banned` 0 命中，仅允许禁止/拒答/验收语境）。
- **状态说明**：执行时本迭代交付物尚未 `git add`，因此 ① 的 `git ls-files` 与 ② 的追踪文本扫描覆盖的是既有 47 个已跟踪文件（41 个文本）；交付物本身由 ③/④ 的磁盘扫描覆盖且通过。按 REQ §6「C8 追踪文件扫描以验收时 `git ls-files` 为准」，上述结论按当前执行状态成立；交付物提交后需按同一 C8 命令复跑一次（见第 7 节）。
- 证据：`C1-C8-raw.log` L333–L387、L431–L488；`git ls-files` 输出。

## 4. 独立命令结果（REQ AC7 ③④ 及 QA 任务要求）

| 命令 | 退出码 | 实际输出摘要 | 证据（`C1-C8-raw.log`） |
|---|---:|---|---|
| `python3 -m pytest -q` | 0 | `43 passed, 1 warning in 2.16s`；warning 来自第三方 anyio 插件弃用提示 | L390–L411（`43 passed` L408，`exit_code=0` L411）；C7 内部同结果 `pytest_passed=43` L327 |
| `python3 evals/run_all.py --suite schema` | 0 | `suite: schema` / `schema_dir: evals/schema` / `schema_files: ['eval_case.schema.json', 'eval_suite.schema.json']` / `schema self-check OK (2 files)` | L414–L428（`exit_code=0` L428）；C7 内部同结果 L327 |
| `python3 scripts/validate_seed_evals.py` | 0 | 各套件计数 + `seed validation OK` | L534–L550 |
| `python3 scripts/validate_seed_evals.py --seed-dir <空 cases 临时目录>` | 1（脚本 `bad_input_exit_code=1`） | 8 个 `ERROR` + `seed validation FAILED (8 error(s))` | L553–L578 |
| `python3 scripts/audit_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --json` | 0 | 单个 JSON 对象，6 项计数 + `chars_breakdown` | L522–L531 |

## 5. 人工核对项记录

| 项 | 核对人 / 日期 | 方法 | 结论 | 证据 |
|---|---|---|---|---|
| AC1 ③ `source_id` 命名与数量（`XS-<KEY>`/`XS-BOOK-01…13`/`XS-NOTION-01…26`/`XS-Discord` path） | `qa-iter1` / 2026-12-29 | MANUAL-1 脚本核对全部 109 条 `sources` 与 5 条 `missing` | 符合 | L581–L646 |
| AC1 ②⑥ 字符串长度与文件大小 | `qa-iter1` / 2026-12-29 | MANUAL-1/MANUAL-1b：最大字符串 77（794 个字符串）、文件 45,594 字节 | 符合（≤300、≤400KB） | L618–L619；L1220–L1241 |
| AC3 ① `citation_format` 与清单一致性 | `qa-iter1` / 2026-12-29 | MANUAL-1 解析引用规范 §2 表格 8 行与清单 8 个 `type` 对照 | 8/8 一致 | L636–L643 |
| AC3 ②③ 文档数字/缺稿登记 | `qa-iter1` / 2026-12-29 | MANUAL-2 关键词/正则核对 | 6/6 数字、5/5 缺稿命中 | L649–L673 |
| AC5 ④⑥ 引用回源（QA 交叉核对） | `qa-iter1` / 2026-12-29 | MANUAL-3/MANUAL-3b 按 `source_id`+`file`+`locator` 回源比对 `quote` | valid 5/5 匹配；invalid 5/5 与原因相符 | L676–L768 |

## 6. 失败项清单

- **C1–C8 失败项：无**（8/8 通过，全部 `ERRORS []`/`VIOLATIONS = 0`，退出码 0）。
- 观察项（非失败）：
  1. `pytest` 输出 1 条 warning（第三方 anyio 插件 `PytestRemovedIn10Warning`），非项目代码问题，不影响 AC7。
  2. 本迭代交付物当前为未跟踪文件；AC8 提交后需由 Leader 复跑 C8（见第 7 节）。
- 复测记录：见第 9 节（写入 QA 产物后的全量复跑结果）。

## 7. 未覆盖项与限制说明

1. **审校与 Leader 终验未由 QA 代签**：AC1–AC3、AC8 的合规审校（`compliance-review-iter1`）与 AC4–AC7 的领域审校（`domain-review-iter1`），以及 Leader `team-lead` 的逐条终验，属其他角色职责；本报告仅代表 QA 独立执行 C1–C8 的结果。
2. **提交后 C8 复扫**：执行时本迭代交付物未纳入 `git ls-files`；AC8 ① 与 ② 的追踪文件扫描覆盖既定 47 个已跟踪文件。交付物提交后，`git ls-files` 将新增 `knowledge/source_manifest.json`、`docs/sources/*.md`、`docs/evals/seed-notes.md`、`evals/seed/*`、`scripts/audit_corpus.py`、`scripts/validate_seed_evals.py`、`tests/test_audit_corpus.py`、`tests/test_seed_evals.py` 等，需按 C8 复跑确认追踪扫描仍为 0 违规（QA 的磁盘扫描 ③/④ 已对这些文件通过）。
3. **语料只读**：QA 未写入 `$XINSHEN_CORPUS_DIR`，未修改任何语料文件；审计脚本自身声明只读并由 C2 静态检查（无写操作）。
4. **环境路径**：测试计划/报告中不含本机绝对路径；原始日志中 pytest warning 行含环境 Python 站点路径（按任务约定保留于原始日志，未改写原始输出）。
5. **范围外**：未评价 Iteration 2–8 内容（清洗管线、规则库、检索索引、交割单分析等）。

## 8. 总结论

- **QA 独立检查结论：AC1–AC8 全部通过（8/8）。** C1–C8 均退出码 0、`ERRORS []`/`VIOLATIONS = 0`，阈值计数全部满足；`python3 -m pytest -q` 为 `43 passed`（exit 0）；`python3 evals/run_all.py --suite schema` 为 exit 0 且输出含 `schema`；无失败项。
- 遗留事项（不影响 QA 逐条结论，供 Leader 推进验收）：(a) `domain-review-iter1` 与 `compliance-review-iter1` 独立审校报告待出具，AC5 ⑥ 权威回源判定由领域审校签署；(b) 交付物提交后复跑 C8 追踪文件扫描；(c) Leader 按 REQ v1.1 逐条终验并写入 `docs/iterations/ITER-20261229-01-sources-audit.md`。

## 9. 写入 QA 产物后的复跑记录

在测试计划、原始日志与测试报告写入 `docs/testing/` 后，QA 按同一 REQ §5 命令全量复跑 C1–C8 与两条独立命令，原始输出追加于 `C1-C8-raw.log` 的 `RETEST-*` 章节（L777–L1217）：

- `RETEST-FULL-BLOCK`（L777–L795，exit 0）：`AC1 PASS` … `AC8 PASS` 与首次一致。
- `RETEST-C1`（L798–L837，exit 0）：`AC1 PASS`，计数 `65/13/26/1` 与背景四类各 1、`missing` 5 条不变。
- `RETEST-C2`（L840–L878，exit 0）：`AC2 PASS`，6 项 `65/4137/13/26/18799/1105074` 不变。
- `RETEST-C3`（L881–L913，exit 0）：`AC3 PASS`。
- `RETEST-C4`（L916–L948，exit 0）：`AC4 PASS cases=20 cats=['BOOK','Discord','NOTION','TRANSCRIPT','WEBSITE','X']`。
- `RETEST-C5`（L951–L985，exit 0）：`AC5 PASS {'valid': 5, 'invalid': 5} invalid_reasons=5`。
- `RETEST-C6`（L988–L1045，exit 0）：`AC6 PASS refusal=15{...5/5/5} tristate=9{3/3/3} ledger=6 teaching=3 1/2`。
- `RETEST-C7`（L1048–L1086，exit 0）：`AC7 PASS pytest_passed=43 audit_tests=1 seed_tests=1`。
- `RETEST-C8`（L1089–L1143，exit 0）：`AC8 PASS tracked=47 scanned=41 violations=0`（QA 产物位于 `docs/testing/`，不改变追踪文件扫描结果；`RETEST-EXTRA-3` L1187–L1217 显示未跟踪新增项仅为 QA 的 `docs/testing/ITER-20261229-01-*` 文件）。
- `RETEST-EXTRA-1`（L1146–L1167，exit 0）：`python3 -m pytest -q` → `43 passed, 1 warning in 2.14s`。
- `RETEST-EXTRA-2`（L1170–L1184，exit 0）：`python3 evals/run_all.py --suite schema` → `schema self-check OK (2 files)`。

复跑结论：与首次执行一致，**AC1–AC8 全部通过（8/8）**，无失败项；QA 产物未影响任何检查结果。

## 10. REQ v1.2 复测记录（2026-12-29）

- **触发**：需求/产品发布 REQ v1.2（`docs/requirements/REQ-20261229-01-sources-audit.md` 头部状态「AC 已冻结 v1.2」，§7 变更记录 v1.2）。变更仅删除 AC8 ② 与 v1.1 变更记录中的连续 PEM 头示例字面量，改为不含连续 PEM 头串的描述；C8 `CRED` 正则、C1–C8 命令与全部 AC 阈值未变。原因：合规审校发现 REQ 正文中的示例字面量命中 C8 `CRED` 分支，提交入库后 C8 扫描 REQ 自身会误报（真实凭据泄漏为 0）。
- **复测环境与前置**：仓库根、分支 `iter/ITER-20261229-01-sources-audit`、HEAD `5e3a89960fc3acc1734084624d62866284a3d653`（未变）、Python 3.12.3、pytest 9.2.0、`$XINSHEN_CORPUS_DIR` 只读导出。工作区新增未跟踪的 `docs/reviews/ITER-20261229-01-sources-audit-domain-review.md` 与 `docs/reviews/ITER-20261229-01-sources-audit-compliance-review.md`；本迭代交付物（`knowledge/`、`scripts/`、`docs/sources/`、`docs/evals/`、`evals/seed/`、`tests/test_audit_corpus.py`、`tests/test_seed_evals.py`）未变化。REQ v1.2 文件 sha256：`909e68e74274d5f0cba7371c6adcd7bd59de4e15ab684c558a9360c57b7f1707`。
- **v1.2 文本核验（SUPP-0，L18–L25）**：从 REQ v1.2 §5 提取的 bash 块与初测 v1.1 提取块**字节一致**，sha256 均为 `55cd72673cfab978d278d7c08abcb6026dc6094ff8deb836c9276c2f2c4e02ed`，`blocks_identical = True` → C1–C8 检查命令与阈值未变；SUPP-1（L533–L549）复核 v1.2 AC 表关键阈值文本仍在（`TRACKED_FILES ≥1`、`VIOLATIONS = 0`、`SEED_VALIDATE_EXIT=0`、`PYTEST_EXIT=0`、`passed ≥ 15` 等）。
- **复测执行**（原始日志 `ITER-20261229-01-sources-audit-raw/ITER-20261229-01-sources-audit-C1-C8-v1.2-retest.log`，共 676 行）：

| AC | 结论 | 关键计数 / 退出码 | 证据（v1.2 日志行号） |
|---|---|---|---|
| AC1 | **通过** | C1 exit 0；`AC1 PASS`；65/13/26/1，背景四类各 1，`missing` 5 条；`ERRORS []` | L49–L88（`AC1 PASS` L85）；整体 L36 |
| AC2 | **通过** | C2 exit 0；`AC2 PASS`；`65/4137/13/26/18799/1105074`；两次一致；未设 env 非 0 | L91–L129（L126）；整体 L37 |
| AC3 | **通过** | C3 exit 0；`AC3 PASS`；6/6 数字、缺稿 5 项、0 违规 | L132–L164（L161）；整体 L38 |
| AC4 | **通过** | C4 exit 0；`AC4 PASS cases=20 cats=['BOOK','Discord','NOTION','TRANSCRIPT','WEBSITE','X']` | L167–L199（L196）；整体 L39 |
| AC5 | **通过** | C5 exit 0；`AC5 PASS {'valid': 5, 'invalid': 5} invalid_reasons=5` | L202–L236（L233）；整体 L40 |
| AC6 | **通过** | C6 exit 0；`AC6 PASS refusal=15{5/5/5} tristate=9{3/3/3} ledger=6 teaching=3 1/2` | L239–L296（L293）；整体 L41 |
| AC7 | **通过** | C7 exit 0；`AC7 PASS pytest_passed=43 audit_tests=1 seed_tests=1`；validate 坏输入非 0 | L299–L337（L334）；整体 L42 |
| AC8 | **通过**（当前执行状态） | C8 exit 0；`AC8 PASS tracked=47 scanned=41 violations=0`；`VIOL` 0 行 | L340–L394（L391）；整体 L43 |

- **独立命令（复测）**：
  - `python3 -m pytest -q`：`43 passed, 1 warning in 2.10s`，exit 0（EXTRA-1 L397–L418，`43 passed` L415，exit L418）。
  - `python3 evals/run_all.py --suite schema`：`schema self-check OK (2 files)`，exit 0（EXTRA-2 L421–L435）。
  - `git ls-files` 仍为 47 个已跟踪文件（EXTRA-3 L438–L495）；`git status` 未跟踪文件 22 个（EXTRA-4 L498–L530，含两份审校报告与既有 QA 产物）。
- **重点：C8 与 v1.2 文本**：
  - 冻结 C8 原命令：`AC8 PASS tracked=47 scanned=41 violations=0`，exit 0（L391）。
  - REQ v1.2 自扫（按 C8 同一 `CRED`/`EMAIL` 正则，SUPP-2 L552–L593）：`REQ v1.2 self-scan: cred_hits = 0 | email_hits = []`（L590）→ v1.2 已消除「提交后 C8 扫 REQ 自身误报」；正文不再出现连续 PEM 头字面量。
  - 提交后预览（SUPP-2，tracked + 当时全部 untracked）：`tracked(current) files=47 scanned_text=41 violations=0`、`untracked(current) files=22 scanned_text=21 violations=0`、`tracked+untracked files=69 scanned_text=62 violations=0`（L587–L589）。
  - 写后复核（SUPP-3 L596–L634，含本复测日志与报告写入后）：`tracked=47 untracked_now=23 total=70 scanned_text=62 violations=0`（L626）；4 个 QA 产物中两份 `.md` 进入 C8 文本扫描且 0 违规，两份 `.log` 扩展名不在 C8 `EXT` 扫描集内（L628–L631）。
  - 终态复核（SUPP-4 L637–L675，本报告第 10 节写入后）：`FINAL tracked=47 untracked=23 total=70 scanned_text=62 violations=0`（L670）；测试计划与测试报告 `emails=[] creds=[] local_path=False`（L671–L672）。该预览不替代提交后正式 C8 复跑。
- **复测结论**：**REQ v1.2 下 AC1–AC8 全部通过（8/8），无失败项**；C1–C8 退出码均 0、`ERRORS []`/`VIOLATIONS = 0`；`python3 -m pytest -q` 为 `43 passed`（exit 0）；`python3 evals/run_all.py --suite schema` 为 exit 0 且输出含 `schema`。
- **最终结论（QA）**：截至本报告，**AC1–AC8 全部通过（8/8）**。初测 REQ v1.1 记录（第 1–9 节与 `C1-C8-raw.log`）原样保留；REQ v1.2 复测结果一致（第 10 节与 `ITER-20261229-01-sources-audit-C1-C8-v1.2-retest.log`）。审校结论与 Leader 终验仍由对应角色签署，QA 不代签；全部交付物提交后请按冻结 C8 命令复跑追踪文件扫描确认。
