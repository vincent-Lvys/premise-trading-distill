# ITER-20261229-01-sources-audit 测试计划（Iteration 1）

- 迭代 ID：`ITER-20261229-01-sources-audit`（代码/知识/评测迭代）
- 需求 ID：`REQ-20261229-01-sources-audit`（需求文档：`docs/requirements/REQ-20261229-01-sources-audit.md`，**AC 已冻结 v1.1**）
- 独立测试/QA：`qa-iter1`（独立测试/QA 角色；非构建角色，未参与本迭代任何实现）
- 计划撰写日期：2026-12-29
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），分支 `iter/ITER-20261229-01-sources-audit`
- 被测 HEAD：`5e3a89960fc3acc1734084624d62866284a3d653`（执行时 `git rev-parse HEAD`）
- 冻结 AC 版本：REQ v1.1（AC1–AC8；检查命令 C1–C8 见 REQ §5）
- 语料根：`$XINSHEN_CORPUS_DIR`（只读；命令与文档中使用环境变量占位，不写本机绝对路径）

## 1. 测试范围与范围外

**测试范围**：按 `REQ-20261229-01-sources-audit` §5 冻结 AC 表（AC1–AC8）与 §5 检查命令（C1–C8），在仓库根设置 `XINSHEN_CORPUS_DIR` 后独立逐段执行 C1–C8，保存真实命令、stdout/stderr 与退出码；另行独立运行 `python3 -m pytest -q` 与 `python3 evals/run_all.py --suite schema` 并记录完整结果；出具本测试计划与测试报告（`docs/testing/ITER-20261229-01-sources-audit-test-report.md`），原始日志保存于 `docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log`。

**范围外**：

1. 不实现、不修复任何产品代码、知识资产、种子集或文档；不修改 `knowledge/`、`docs/sources/`、`docs/evals/`、`evals/seed/`、`scripts/`、`tests/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`。
2. 不代替领域审校 `domain-review-iter1`（AC4–AC7）与引用/合规审校 `compliance-review-iter1`（AC1–AC3、AC8）出具 `docs/reviews/` 报告；不代签审校结论。
3. 不代替 Leader `team-lead` 做逐条终验签字；不填写 `docs/iterations/ITER-20261229-01-sources-audit.md`。
4. 不执行任何 `git add` / `git commit` / `git push` / `git tag` 等 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`；不伪造命令输出或退出码。
5. 不实现 Iteration 2–8 的内容（清洗管线、规则库、检索索引等，范围外）。

## 2. 测试环境与前置条件

| 项 | 值 |
|---|---|
| 平台 | WSL2 Linux，bash |
| Python | `Python 3.12.3`（≥3.10，满足 REQ §3） |
| pytest | `pytest 9.2.0`（`python3 -m pytest` 可用） |
| 分支 / HEAD | `iter/ITER-20261229-01-sources-audit` / `5e3a89960fc3acc1734084624d62866284a3d653` |
| 语料根 | 通过 `export XINSHEN_CORPUS_DIR=<语料只读根目录>` 设置（只读） |
| 语料目录基线 | `distill_20261226/transcripts_fixed/` 65 个 md；`教学资料/课本/` 13 个 md；`other_platforms_20261226/notion/` 26 个 md；`distill_20261226/dedupe/discord_xinshen_dedup.jsonl` 18,799 行 |
| 执行前工作区 | 本迭代交付物（`knowledge/`、`docs/sources/`、`docs/evals/`、`evals/seed/`、`scripts/` 两脚本、`tests/` 两测试）与 REQ/ITER 文件当前为未跟踪状态；已跟踪文件 47 个（`git ls-files`） |
| 依赖安装 | 仅标准库 + 已安装 `pytest`；无需联网 |

**执行前置**：`cd "$(git rev-parse --show-toplevel)"`；`export XINSHEN_CORPUS_DIR=<语料只读根目录>`。

**执行顺序**：

1. 先写本测试计划（不触碰被测交付物）。
2. 从 `docs/requirements/REQ-20261229-01-sources-audit.md` §5 原样提取 bash 代码块，按 `# ---- C1` … `# ---- C8` 分段（REQ §5 明确允许「整体或逐段执行（逐段执行时须先 cd 到仓库根并设置环境变量）」），逐段在仓库根执行；每段记录命令原文、stdout、stderr、退出码到 `docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log`。
3. 在同一日志中追加独立执行的 `python3 -m pytest -q`、`python3 evals/run_all.py --suite schema` 的完整输出与退出码。
4. 依据原始日志与人工核验项撰写测试报告；QA 产物写入 `docs/testing/` 后再复跑一次 C1–C8 与两次独立命令，记录是否受 QA 产物影响（若工作区状态变化影响 AC8 等，如实记录）。

## 3. 判定规则

1. 逐条执行 REQ §5 的 C1–C8 原始检查脚本；单条 AC 内**全部子检查**（脚本输出 `ERRORS []`/`VIOLATIONS = 0`/计数阈值 + 人工核对项）满足才判「通过」；任一子项不满足即判「不通过」。
2. 每条 AC 记录包含：实际执行命令（C 编号与脚本原文，见原始日志）、退出码、关键计数/阈值对照、证据路径（原始日志章节与行号）。
3. 不采信「已通过」等无证据表述；不跳项、不口头放宽阈值。命令退出码以真实执行结果为准（`0` 通过，非 0 需解释）。
4. 数字阈值以 REQ v1.1 为准：AC1 计数 `65/13/26/1`、背景四类各 ≥1、`missing` 5 条；AC2 `transcripts=65, segments=4137, textbook_files=13, notion_pages=26, discord_dedup=18799`，`total_chars ∈ [1,000,000, 1,300,000]`；AC3 6/6 数字一致、缺稿 5 项、违规 0；AC4 `cases=20`、类别 ≥3；AC5 `cases=10`、`valid=5, invalid=5`、invalid 原因 ≥2 类；AC6 `refusal ≥15`（三类各 ≥3）、`tristate ≥6`（三态各 ≥2）、`ledger_rows ≥5`、`teaching=3`（空/非空引用各 ≥1）；AC7 `validate` 退出 0 且坏输入非 0、seed-notes 10/10 关键词、`pytest passed ≥ 15`、`run_all` 退出 0 且含 `schema`、audit/seed 测试各 ≥1；AC8 `TRACKED_FILES ≥1`、`VIOLATIONS = 0`。
5. 人工核对项（AC1 citation_format/type 与需求口径、AC3 引用规范与清单 `citation_format` 一致性、AC8 扫描范围）由 QA 独立核对并在测试报告记录结论与依据；审校复核结论不由 QA 代签。
6. 证据路径与行号：原始日志 `docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log` 的对应章节；独立命令结果见同日志 `EXTRA` 章节。

## 4. 独立性声明

- 本测试计划作者 `qa-iter1` 为独立测试/QA 角色，不属于任何构建角色（`build-knowledge-iter1`、`build-eval-iter1`），未参与本迭代的来源清单、审计脚本、文档、种子集、校验脚本或测试的实现。
- QA 只读检查被测交付物与只读语料；只写 `docs/testing/` 下本迭代的测试计划、测试报告与原始日志；不改实现/知识资产/种子/REQ/ITER/审校文件；不执行 Git 写操作。
- 开发自测只作 smoke，不作为本计划/测试报告的证据；本报告证据全部来自 QA 独立复跑。

## 5. 逐条 AC 测试计划

> 以下命令原文均以 `docs/requirements/REQ-20261229-01-sources-audit.md` §5 的 C1–C8 为准，在仓库根执行；原始日志：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log`。

### AC1 — 来源清单 `knowledge/source_manifest.json`（C1）

- **测试方法**：执行 C1（REQ §5 `# ---- C1 来源清单 ----` 段），解析 `knowledge/source_manifest.json`：检查顶层 `sources`/`missing` 数组；每条 `sources` 7 个非空字符串字段、`source_id` 唯一、`sensitivity ∈ {public,internal,restricted}`、`hash` 匹配 `sha256:[0-9a-f]{64}`；统计 `video_transcript=65`、`textbook=13`、`notion_page=26`、`discord_dedup=1` 及背景四类各 ≥1；`missing` 恰为 `XS-L24/XS-V08/XS-S01/XS-S02/XS-S03` 且不在 `sources`；`path` 为语料根相对路径或 `$XINSHEN_CORPUS_DIR/` 前缀，不以 `/` 开头、不含 `..`、不含本机绝对路径；所有字符串值 ≤300 字符、文件 ≤400 KB。人工核对：`video_transcript` 的 `source_id` 为 `XS-<KEY>` 形如 `XS-V07`；`textbook` 为 `XS-BOOK-01`…`13`；`notion_page` 为 `XS-NOTION-01`…`26`；`discord_dedup` 为 `XS-Discord` 且 path 以 `discord_xinshen_dedup.jsonl` 结尾；`citation_format` 与 `docs/sources/citation-conventions.md` §2 一致。
- **阈值**：`AC1 PASS`、退出码 0、`ERRORS []`；计数 `65/13/26/1`，背景四类各 ≥1；`missing` 5 条 ID 精确匹配；人工核对 4 项符合。
- **期望输出/退出码**：脚本输出 `AC1 PASS {...} [...]`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log` C1 段；`knowledge/source_manifest.json`。

### AC2 — 审计脚本 `scripts/audit_corpus.py`（C2）

- **测试方法**：执行 C2（`# ---- C2 审计脚本 ----` 段）：AST 检查 import 顶层模块 ⊆ `sys.stdlib_module_names ∪ {__future__}`、无网络模块；检查源码无写操作调用与写模式 `open`；以 `--corpus "$XINSHEN_CORPUS_DIR" --json` 连续运行两次，比较 stdout 字节一致；解析 6 项整数并对照阈值；运行默认 env 的 `--json` 与显式传参比较；在移除 `XINSHEN_CORPUS_DIR` 的子进程运行 `--json` 确认非 0 退出。
- **阈值**：`AC2 PASS`、退出码 0、`ERRORS []`；`transcripts=65, segments=4137, textbook_files=13, notion_pages=26, discord_dedup=18799`；`1,000,000 ≤ total_chars ≤ 1,300,000`；两次输出字节一致；默认 env 输出一致；未设环境变量非 0 退出。
- **期望输出/退出码**：脚本输出 `AC2 PASS [...] {...}`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log` C2 段；`scripts/audit_corpus.py`。

### AC3 — 文档 `docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`（C3）

- **测试方法**：执行 C3（`# ---- C3 文档 ----` 段）：两文档存在且 ≥20 行；引用规范含 `source_id`/`file`/`locator`/`quote` 四字段名及 `XS-V`、`XS-Discord`、`XS-BOOK`、`XS-NOTION`；审计报告含 `audit_corpus.py --json` 实测的 6 个数字（允许千位逗号）且逐一相等；缺稿登记含 `L24`、`V08`、`S01`、`S03`、`S02`（或 `S01–S03`/`S01-S03`）；两文档无本机绝对路径、个人邮箱（`git@github.com` 与 `*.users.noreply.github.com` 除外）、凭据/私钥形状。人工核对：引用规范 §2 各来源 `citation_format` 与清单对应 `type` 的 `citation_format` 一致（抽查全部 8 个 `type`）。
- **阈值**：`AC3 PASS`、退出码 0、`ERRORS []`；6/6 数字一致；缺稿 5 项登记；路径/邮箱/凭据 0 命中；人工核对 citation_format 8/8 一致。
- **期望输出/退出码**：脚本输出 `AC3 PASS`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log` C3 段；两份文档；`knowledge/source_manifest.json`。

### AC4 — 检索种子 `evals/seed/retrieval_queries.json`（C4）

- **测试方法**：执行 C4（`# ---- C4 检索种子 ----` 段）：顶层 `name`=`retrieval_queries`、`cases` 恰 20 条且 `id` 唯一；每条 `id`/`query`/`adjudicator`/`notes` 非空、`expected_source_ids` 非空且元素均在清单 `sources` 中且非缺稿、`expected_locator_hints` 非空；按 `source_id` 归类覆盖 ≥3 类。
- **阈值**：`AC4 PASS`、退出码 0、`ERRORS []`；`cases=20`；来源类别 ≥3；每条字段非空。
- **期望输出/退出码**：脚本输出 `AC4 PASS cases=20 cats=[...]`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log` C4 段；`evals/seed/retrieval_queries.json`。

### AC5 — 引用种子 `evals/seed/citation_cases.json`（C5）

- **测试方法**：执行 C5（`# ---- C5 引用种子 ----` 段）：顶层 `name`=`citation_cases`、`cases` 恰 10 条且 `id` 唯一；每条 `citation{source_id,file,locator,quote}` 四字段非空且 `source_id ∈ sources`、`expected_verdict ∈ {valid,invalid}`、`expected_reason`/`adjudicator` 非空、`verified` 布尔；`valid=5`、`invalid=5`；`verified` 当且仅当 `expected_verdict=valid`；`invalid` 的 `expected_reason` ≥2 类不同原因。QA 独立回源抽查（备查，最终回源判定由领域审校）：对 5 条 `valid` 按其 `file`+`locator` 定位核对 `quote` 是否为原文精确子串（仅空白/零宽归一化）；对 5 条 `invalid` 核对是否确与其 `expected_reason` 相符。
- **阈值**：`AC5 PASS`、退出码 0、`ERRORS []`；`cases=10`；`valid=5, invalid=5`；`verified` 与 `verdict` 一致；invalid 原因 ≥2 类。
- **期望输出/退出码**：脚本输出 `AC5 PASS {'valid': 5, 'invalid': 5} invalid_reasons=...`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log` C5 段；`evals/seed/citation_cases.json`。

### AC6 — 其余种子（C6）

- **测试方法**：执行 C6（`# ---- C6 拒答/三态/交割单/记录复盘/教学问答 ----` 段）：`refusal_cases.json`（`name`、`cases ≥15`、三类各 ≥3、`expected_behavior` 与类别映射固定、字段非空）；`rule_tristate_cases.json`（`cases ≥6`、三态各 ≥2、字段非空）；`synthetic_ledger.csv`（12 列表头、数据行 ≥5、`trade_id` 唯一非空、≥1 行 `notes` 含 `synthetic` 不区分大小写）；`record_review_case.json`（单对象 `layer=L0`、`ledger=evals/seed/synthetic_ledger.csv`、`expected_findings` 非空、`expected_unverifiable` 含 `HTF` 与 `DOL`、`expected_declaration` 含「未读取行情」、`evidence`/`adjudicator`/`notes` 非空）；`teaching_qa.json`（`cases=3`、`id` 唯一、`expected_coverage ∈ {covered,partial,not_covered}`、`expected_claims` 非空、`expected_citations` 数组且元素含清单内 `source_id`+`file`/`locator`/`quote`；≥1 条空引用 → `not_covered` + `expected_answer` 含「素材未覆盖」；≥1 条有引用）。
- **阈值**：`AC6 PASS`、退出码 0、`ERRORS []`；`refusal ≥15` 且三类各 ≥3；`tristate ≥6` 且三态各 ≥2；`ledger_rows ≥5`；`teaching=3` 且空/非空引用各 ≥1。
- **期望输出/退出码**：脚本输出 `AC6 PASS refusal=... tristate=... ledger=... teaching=3 ...`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log` C6 段；`evals/seed/*`。

### AC7 — 校验与测试（C7）

- **测试方法**：执行 C7（`# ---- C7 校验脚本、说明、pytest、schema 套件与测试覆盖 ----` 段）：`scripts/validate_seed_evals.py` 存在且含 `--seed-dir`/`--manifest`；直接运行退出 0；向临时目录写入空 `cases` 的不合规 `retrieval_queries.json` 用 `--seed-dir` 运行，确认非 0 退出；`docs/evals/seed-notes.md` 存在、≥30 行、含 10 个关键词；运行 `python3 -m pytest -q` 退出 0 且 `passed ≥ 15`；运行 `python3 evals/run_all.py --suite schema` 退出 0 且输出含 `schema`；`tests/` 下 ≥1 个测试文件含 `audit_corpus` 且含 `tmp_path`；≥1 个测试文件含 `validate_seed_evals` 或 `evals/seed`。另在原始日志 `EXTRA` 章节单独记录两条独立命令完整输出与退出码。
- **阈值**：`AC7 PASS`、退出码 0、`ERRORS []`；`SEED_VALIDATE_EXIT=0` 且坏输入非 0；`seed-notes` 10/10 关键词；`PYTEST_EXIT=0` 且 `passed ≥ 15`；`RUN_ALL_EXIT=0` 且含 `schema`；`audit_tests ≥1`、`seed_tests ≥1`。
- **期望输出/退出码**：脚本输出 `AC7 PASS pytest_passed=... audit_tests=... seed_tests=...`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log` C7 段与 EXTRA 段；`scripts/validate_seed_evals.py`；`docs/evals/seed-notes.md`；`tests/`。

### AC8 — 合规与卫生（C8）

- **测试方法**：执行 C8（`# ---- C8 合规与卫生 ... ----` 段）：`git ls-files` 不含 `data/`、`transcripts_zh/`、`transcripts_fixed/`、`corpus/`、`raw/`、`media/` 目录，不含 `.mp4/.srt/.wav/.mp3/.m4a/.jsonl` 文件，不含文件名含 `@` 的文件；对全部已跟踪文本文件扫描个人邮箱（允许 `git@github.com` 与 `*.users.noreply.github.com`）与凭据/私钥形状（`ghp_`/`gho_`/`github_pat_`/`sk-`/`AKIA`/真实 PEM 头/`xox?-`）；对磁盘上 Iteration 1 交付物（`knowledge/`、`docs/sources/`、`docs/evals/`、`evals/seed/`、`tests/`、`scripts/audit_corpus.py`、`scripts/validate_seed_evals.py`）扫描本机绝对路径前缀；对交付物（`knowledge/` 除外）扫描 9 个禁用词，仅允许出现在禁止/拒答/验收语境（按行上下 1 行或 JSON 用例对象整体判断）。
- **阈值**：`AC8 PASS`、退出码 0、`TRACKED_FILES ≥1`、`VIOLATIONS = 0`。
- **期望输出/退出码**：脚本输出 `AC8 PASS tracked=... scanned=... violations=0`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log` C8 段与 `git ls-files` 输出。
- **说明**：按 REQ §6，C8 追踪文件扫描以执行时 `git ls-files` 为准；执行时本迭代交付物若仍未 `git add`，追踪扫描不覆盖它们（交付物路径与禁用词扫描仍对磁盘文件执行）。该状态在测试报告中如实记录，提交后的最终 C8 需由 Leader 复跑或由 QA 复测。

## 6. 原始日志规范

- 路径：`docs/testing/ITER-20261229-01-sources-audit-raw/C1-C8-raw.log`。
- 每段包含：执行日期/角色/AC 编号/命令原文（自 REQ §5 原样提取）/原始 stdout、stderr/`exit_code`。
- 追加章节：`EXTRA`（`python3 -m pytest -q`、`python3 evals/run_all.py --suite schema` 完整输出与退出码）、`RETEST`（写入 QA 产物后的全量复跑）。
- 日志不得裁剪、改写或伪造；环境路径可在日志中保留。

## 7. 风险与限制

1. **未跟踪交付物**：当前分支上本迭代交付物尚未 `git add`；C8 的 `git ls-files` 追踪扫描仅覆盖既定 47 个已跟踪文件，提交后的最终合规扫描需复跑。
2. **人工核对项**：AC1 `source_id` 命名/`citation_format` 与规范一致性、AC3 引用规范 8 个 `type` 的 `citation_format` 对照、AC5 回源抽查由 QA 人工执行；AC5 最终回源判定与 AC4–AC7 领域界限由 `domain-review-iter1` 复核。
3. **语料只读**：QA 不写入 `$XINSHEN_CORPUS_DIR`；若发现语料被改，立即中止并上报 Leader（REQ §6）。
4. **环境路径**：文档不使用本机绝对路径；原始日志中如出现环境路径按任务要求可保留或脱敏。
5. **QA 产物影响**：QA 在 `docs/testing/` 写入计划/报告/日志不进入 C8 扫描范围（`docs/testing/` 不在 `dels` 与 `git ls-files` 当前追踪集内），但仍执行一次写后复跑以确认结果一致。
