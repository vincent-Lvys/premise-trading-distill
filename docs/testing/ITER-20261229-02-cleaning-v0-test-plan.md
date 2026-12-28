# ITER-20261229-02-cleaning-v0 测试计划（Iteration 2）

- 迭代 ID：`ITER-20261229-02-cleaning-v0`（代码/知识/评测迭代）
- 需求 ID：`REQ-20261229-02-cleaning-v0`（需求文档：`docs/requirements/REQ-20261229-02-cleaning-v0.md`，**AC 已冻结 v1.0**）
- 独立测试/QA：`qa-iter2`（独立测试/QA 角色；非构建角色，未参与本迭代任何实现）
- 计划撰写日期：2026-12-29
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），分支 `iter/ITER-20261229-02-cleaning-v0`
- 被测 HEAD：`9e5e5efa2d72f76328475dd877ead0584fec6894`（执行时 `git rev-parse HEAD`；Iteration 2 交付物为当前工作区未提交改动，见 §2）
- 冻结 AC 版本：REQ v1.0（AC1–AC8；检查命令 C1–C8 见 REQ §5.1）
- 语料根：`$XINSHEN_CORPUS_DIR`（只读；命令与文档中使用环境变量占位，不写本机绝对路径）

## 1. 测试范围与范围外

**测试范围**：按 `REQ-20261229-02-cleaning-v0` v1.0 §5 冻结 AC 表（AC1–AC8）与 §5.1 检查命令（C1–C8），在仓库根设置 `XINSHEN_CORPUS_DIR` 并运行清洗入口生成 `data/cleaned/` 后，独立执行：
1. `python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --out data/cleaned --config config/cleaning.yaml`（记录退出码与输出）；
2. 从 REQ §5.1 原样提取 bash 代码块到临时文件并执行，保存完整原始输出与退出码到 `docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log`；
3. 独立补充执行：`python3 -m pytest -q`、`python3 -m pytest tests/test_cleaning.py -k tokenizer -q`、`python3 -m pytest tests/test_cleaning.py -k deterministic -q`、`python3 scripts/verify_cleaning.py --all`、`python3 scripts/verify_cleaning.py --check all`，记录真实输出与退出码；
4. 出具测试计划与本测试报告（`docs/testing/ITER-20261229-02-cleaning-v0-test-report.md`）。

**范围外**：
1. 不实现、不修复任何产品代码、配置、知识资产、规范/报告文档、测试或 fixture；不修改 `src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/`、`tests/`、`knowledge/`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`。
2. 不代替领域审校 `domain-review-iter2`（AC3/AC5/AC6/AC7 与引用保真、体系边界）与引用/合规审校 `compliance-review-iter2`（AC1/AC2/AC4/AC8 只读、引用回查、隐私合规）出具 `docs/reviews/` 报告；不代签审校结论。
3. 不代替 Leader `team-lead` 做逐条终验签字；不填写 `docs/iterations/ITER-20261229-02-cleaning-v0.md`。
4. 不执行任何 `git add` / `git commit` / `git push` / `git tag` 等 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`；不伪造命令输出或退出码；不把语料原文复制进报告。
5. 不评价 Iteration 3–8 内容（规则库、正式检索器/引用校验器、工作流/Skill 等）。

## 2. 测试环境与前置条件

| 项 | 值 |
|---|---|
| 平台 | WSL2 Linux，bash |
| Python | `Python 3.12.3`（≥3.10，满足 REQ §3） |
| SQLite | `3.45.1`；内存库 `CREATE VIRTUAL TABLE t USING fts5(x, tokenize='trigram')` 实测可建（FTS5 `trigram` 可用） |
| PyYAML | `6.0.1`（C1 用 `yaml.safe_load` 解析配置；`pyproject.toml` 声明为可选依赖） |
| pytest | `pytest 9.2.0`（`python3 -m pytest` 可用） |
| 分支 / HEAD | `iter/ITER-20261229-02-cleaning-v0` / `9e5e5efa2d72f76328475dd877ead0584fec6894`（Iteration 1 合并提交） |
| 工作区状态 | Iteration 2 交付物为未提交改动：修改 `pyproject.toml`、`.github/workflows/ci.yml`；新增未跟踪 `config/`、`src/`、`scripts/` 三新脚本、`tests/test_cleaning.py`、`tests/test_cleaning_ablation.py`、`tests/fixtures/cleaning/`、`docs/sources/cleaning-*.md`、`docs/sources/chunk-schema.md`、`evals/results/`，以及 REQ/ITER 文档；已跟踪文件 70 个（`git ls-files`，Iteration 1 基线） |
| 语料根 | 通过 `export XINSHEN_CORPUS_DIR=<语料只读根目录>` 设置（只读） |
| 执行前 `data/cleaned/` | 已存在构建自测产物（4 文件）；QA 仍按步骤重新运行清洗入口并比对确定性 |
| 依赖安装 | 仅标准库 + 已安装 `pytest`、`PyYAML`；无需联网；脚本不依赖 `pip install -e .` |
| 远端 CI | 未查询（本地独立执行；不在本迭代 AC 判定范围） |

**执行前置**：`cd "$(git rev-parse --show-toplevel)"`；`export XINSHEN_CORPUS_DIR=<语料只读根目录>`。

**执行顺序**：
1. 先写本测试计划（不触碰被测交付物）。
2. 运行清洗入口 `scripts/clean_corpus.py`（输出到 `data/cleaned/`），记录命令、stdout/stderr 与退出码。
3. 从 `docs/requirements/REQ-20261229-02-cleaning-v0.md` §5.1 解析提取唯一 bash 代码块到临时文件（如 `/tmp/iter2_qa_req.sh`），核对提取内容与 REQ 一致后在仓库根执行，完整原始输出与退出码保存到 `docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log`；另逐段独立执行 C1–C8 以记录每段独立退出码（REQ §5.1 明确允许「整体或逐段执行」）。
4. 独立补充命令（pytest 全量、tokenizer、deterministic、`verify_cleaning.py --all`、`verify_cleaning.py --check all`）追加到同一原始日志，记录完整输出与退出码。
5. 依据原始日志撰写测试报告；QA 产物写入 `docs/testing/` 后复跑一次 C1–C8 与独立补充命令，确认 QA 产物未影响结果（若工作区状态变化影响 AC，如实记录）。

## 3. 判定规则

1. 逐条执行 REQ §5.1 的 C1–C8 原始检查脚本；单条 AC 内**全部子检查**（脚本输出 `ACn PASS`/`ERRORS []`/计数阈值 + 人工核对项）满足才判「通过」；任一子项不满足即判「不通过」，不放宽标准、不修改实现、不跳项。
2. 每条 AC 记录包含：实际执行命令（C 编号与脚本原文，见原始日志）、退出码、关键计数/阈值对照、证据路径（原始日志章节与行号）。
3. 不采信「已通过」等无证据表述；命令退出码以真实执行结果为准（`0` 通过，非 0 需解释并列入需构建修复项）。
4. 数字阈值以 REQ v1.0 为准：
   - AC1：交付物齐备；`config/cleaning.yaml` 六个必含键且 `max_segments_per_chunk == 3`、`0 < max_chunk_chars ≤ 1200`；仅标准库（`PyYAML` 可选）；CLI `--help` 关键字齐全且 `--check all`/`--all` 依次运行五项；两次运行输出树 SHA-256 一致、`data/cleaned` 与重跑一致、`manifest.json` 无 `20xx-xx-xx`、`verify determinism` 退出 0、`pytest -k deterministic` 退出 0；原始语料前后哈希差异 0（`corpus_diff=0`）。
   - AC2：字段/哈希/locator 形式全部合规；`verify provenance` 退出 0；`valid_quotes=5/5`；`context_header` 非空且 `text_index` 以其开头，单单元 `text_raw` 不含 `context_header`；报告 `## provenance` 记录数字。
   - AC3：`disposition` 合法、`manifest` 六键为整数且对账等式成立；`excluded.jsonl` 与 `excluded` 集合相等且 excluded/duplicate 不入 chunks；`indexed`+`merged` 恰被 `unit_ids` 覆盖且 `unit_ids` 长度 1–3；`verify accounting` 退出 0。
   - AC4：`verify hygiene` 退出 0；五个页眉/元数据标记在 `text_index` 中 0 命中且语料中标记存在（非空转）；`data/cleaned/chunks.jsonl` 被 gitignore；`git ls-files` 无禁用路径；公开交付物合规扫描 0 违规（本机路径/邮箱/凭据/禁用词/`xsec_token` 取值）；fixture ≥1 文件、≤200 KB、路径不含 `@`、子目录名合规。
   - AC5：`eval_cleaning_retrieval.py --queries evals/seed/retrieval_queries.json --raw --cleaned` 退出 0；`retrieval.queries == 20`、`results` 恰 20 条且 `id` 与种子一致、top 列表 ≤5、`raw_hit`/`cleaned_hit` 与列表一致、recall 等于命中数/20；`cleaned_recall@5 ≥ 0.90` 且 `≥ raw_recall@5 × 0.90`；结果 JSON 无原文键、字符串 ≤300 字符；`verification.*.passed` 均为 `true`（若存在）；报告 `## ablation` 含 `recall@5`。
   - AC6：`pytest tests/test_cleaning.py -k tokenizer -q` 退出 0 且 `passed ≥ 4`；测试文本含 `trigram`/`NQ`/`ES`/`OB`/别名扩展关键词及 `Micro`/`Macro Time`/`SSMT`/`SMT`/`Kill Zone`；`config/cleaning.yaml` 的 `term_aliases` 含全部 8 个术语；报告 `## tokenizer` 节。
   - AC7：报告 `## gaps` 登记 6 项（`L24`、`V08`、`S01`–`S03`（含 `S02`）、小红书、B站、X 仅 8 条、27 条旧稿引语、Discord 纯符号 344/69）；`verify gaps` 退出 0。
   - AC8：`pytest -q` 退出 0 且 `passed ≥ 30`；原有 5 个测试文件仍在且单独运行 `passed ≥ 43`；`tests/test_cleaning*.py` 存在且 pytest 退出 0；`verify_cleaning.py --all` 与 `--check all` 均退出 0；公开交付物合规扫描 0 违规；三文档齐备（spec ≥40 行含 7 关键词；report ≥60 行含 7 个二级标题；chunk-schema ≥30 行含 10 字段名）；`git ls-files` 不含 `data/` 前缀。
5. 人工核对项（如 AC1 交付物清单与 `--check all` 五项顺序、AC2 报告 `## provenance` 数字与实测一致、AC4 语料标记存在性、AC5 报告 20 条查询、AC7 缺口语义）由 QA 独立核对并在测试报告记录结论与依据；审校复核结论不由 QA 代签。
6. 证据路径与行号：原始日志 `docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log` 的对应章节；独立命令结果见同日志 `EXTRA` 章节。

## 4. 独立性声明

- 本测试计划作者 `qa-iter2` 为独立测试/QA 角色，不属于本迭代任何构建角色（`build-knowledge-iter1`、`build-eval-iter1`），未参与清洗包、清洗/校验/评测脚本、配置、规范/报告、测试或 fixture 的实现。
- QA 只读检查被测交付物与只读语料；只写 `docs/testing/` 下本迭代的测试计划、测试报告与原始日志；不改实现/配置/知识资产/种子/REQ/ITER/审校文件；不执行 Git 写操作。
- 开发自测只作 smoke，不作为本计划/测试报告的证据；本报告证据全部来自 QA 独立复跑。

## 5. 逐条 AC 测试计划

> 以下命令原文均以 `docs/requirements/REQ-20261229-02-cleaning-v0.md` §5.1 的 C1–C8 为准，在仓库根执行；原始日志：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log`。

### AC1 — 确定性 / 原始只读 / 交付物 / 标准库（门禁 1，C1）

- **测试方法**：执行 C1（REQ §5.1 `# ---- C1 确定性 / 原始只读 / 交付物 / 标准库（门禁 1） ----` 段）：核对 9 个必需文件与 `tests/fixtures/cleaning/`、`data/cleaned/` 存在；`config/cleaning.yaml` 六键、`max_segments_per_chunk==3`、`max_chunk_chars≤1200` 正整数；AST 扫描清洗包与三个脚本顶层 import ⊆ 标准库 ∪ `{premise_distill}` ∪ 可选 `yaml`（`pyproject.toml` 已声明 PyYAML）且无网络/LLM 模块；两脚本 `--help` 关键字；对 `knowledge/source_manifest.json` 所列来源文件算哈希，临时目录两次清洗后比较输出树哈希，检查 `data/cleaned` 与重跑一致、`manifest.json` 无日期戳、原始语料哈希未变；`verify_cleaning.py --check determinism` 与 `pytest tests/test_cleaning.py -k deterministic` 退出 0；报告含 `## determinism` 节。
- **阈值**：`AC1 PASS`、退出码 0、`ERRORS []`；两次树哈希一致；`data/cleaned` 与重跑一致；`corpus_diff=0`；`verify determinism` 退出 0；`pytest -k deterministic` 退出 0。
- **期望输出/退出码**：脚本输出 `AC1 PASS tree_sha256=... files=...`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log` C1 段；`docs/sources/cleaning-report-v0.md#determinism`。

### AC2 — 可追溯 / 引用回查（门禁 2，C2）

- **测试方法**：执行 C2（`# ---- C2 可追溯 / 引用回查（门禁 2） ----` 段）：逐条核对 `segments.jsonl`/`chunks.jsonl` 的 `source_id`（∈ 清单）、`file`、`locator`、`raw_hash`（`sha256:`+64hex）、`flags` 数组；`unit_id`/`chunk_id` 唯一；segment `raw_hash == sha256(text_raw)`；单单元 chunk 与 segment 的 `text_raw`/`raw_hash` 一致，多单元 chunk `text_raw=null` 且 `raw_hash` 为各 unit `raw_hash` 按 `unit_ids` 顺序以 `|` 连接后的 sha256；locator 形式符合各来源类型；对 `evals/seed/citation_cases.json` 的 5 条 valid 引文按 `source_id`+`file` 在同条 `text_raw` 归一化（去空白/零宽）后做子串匹配；chunk 的 `context_header` 非空且 `text_index` 以其开头，单单元 `text_raw` 不含 `context_header`；`verify_cleaning.py --check provenance` 退出 0。
- **阈值**：`AC2 PASS`、退出码 0、`ERRORS []`；`valid_quotes=5/5`；`verify provenance` 退出 0。
- **期望输出/退出码**：脚本输出 `AC2 PASS segments=... chunks=... valid_quotes=5/5`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log` C2 段；`docs/sources/cleaning-report-v0.md#provenance`。

### AC3 — 不静默丢数据 / 对账（门禁 3，C3）

- **测试方法**：执行 C3（`# ---- C3 不静默丢数据 / 对账（门禁 3） ----` 段）：`disposition` ∈ 四值；`manifest.json` 六整数键且 `input_units == len(segments) == indexed+excluded+duplicate+merged`、各项等于实际计数、`chunks == len(chunks.jsonl)`；`excluded.jsonl` 行数 == `excluded`、每条四字段非空、`unit_id` 集合 == excluded 单元集合；chunk 的 `unit_ids` 非空、长度 ≤3、单单元=indexed/多单元=merged、`indexed+merged` 恰被覆盖、excluded/duplicate 不入 chunks；`verify_cleaning.py --check accounting` 退出 0。
- **阈值**：`AC3 PASS`、退出码 0、`ERRORS []`；对账等式成立；`verify accounting` 退出 0。
- **期望输出/退出码**：脚本输出 `AC3 PASS {...} chunks=... excluded_rows=...`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log` C3 段；`docs/sources/cleaning-report-v0.md#accounting`。

### AC4 — 无污染 / 合规（门禁 4，C4）

- **测试方法**：执行 C4（`# ---- C4 无污染 / 合规（门禁 4） ----` 段）：`verify_cleaning.py --check hygiene` 退出 0；全部 chunk 的 `text_index` 不含五个页眉/元数据标记且语料中这些标记存在（`video_transcript` 含 `本地 Whisper`、`notion_page` 含 `Notion page id:` 的来源数 >0）；`git check-ignore` 确认 `data/cleaned/chunks.jsonl` 被忽略；`git ls-files` 无禁用路径/扩展名；对磁盘公开交付物目录（`src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`）文本文件扫描本机路径前缀、个人邮箱（允许 `git@github.com` 与 `*.users.noreply.github.com`）、凭据/私钥形状、`xsec_token` 取值、9 个禁用词（仅禁止/拒答/验收语境允许）；`tests/fixtures/cleaning/` 非空、≤200 KB、路径不含 `@`、子目录名不含禁用集合。
- **阈值**：`AC4 PASS`、退出码 0、`VERIFY_HYGIENE_EXIT=0`、`header_hits=0`、`compliance_violations=0`、`data_ignored OK`；扫描违规计数 `0`。
- **期望输出/退出码**：脚本输出 `AC4 PASS scanned=... violations=...`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log` C4 段；`docs/sources/cleaning-report-v0.md#hygiene`。

### AC5 — 检索消融（门禁 5，C5）

- **测试方法**：执行 C5（`# ---- C5 检索消融（门禁 5） ----` 段）：运行 `scripts/eval_cleaning_retrieval.py --queries evals/seed/retrieval_queries.json --raw --cleaned` 记录退出码；核对 `evals/results/cleaning-v0.json` 的 `retrieval.queries == 20`、`results` 恰 20 条且 `id` 集合等于种子、每条 `raw_top_source_ids`/`cleaned_top_source_ids` 为 ≤5 列表且 `raw_hit`/`cleaned_hit` 与列表对 `expected_source_ids` 的交集一致、`raw_recall_at_5`/`cleaned_recall_at_5` 等于命中数/20；阈值 `cleaned ≥ 0.90` 且 `cleaned ≥ raw × 0.90`；若含 `verification` 对象则五项 `passed` 为 `true`；递归检查结果 JSON 无 `text`/`text_raw`/`text_index`/`quote`/`content` 键且字符串 ≤300 字符；报告含 `## ablation` 且含 `recall@5`。
- **阈值**：`AC5 PASS`、退出码 0、`EVAL_EXIT=0`、`cleaned ≥ 0.90`、`cleaned ≥ raw×0.90`、`results=20`、`JSON_ERRORS []`。
- **期望输出/退出码**：脚本输出 `AC5 PASS raw_hits=.../20 cleaned_hits=.../20`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log` C5 段；`evals/results/cleaning-v0.json`；`docs/sources/cleaning-report-v0.md#ablation`；审校留痕 `docs/reviews/`（由独立审校出具，QA 不代签）。

### AC6 — 中文切词（门禁 6，C6）

- **测试方法**：执行 C6（`# ---- C6 中文切词（门禁 6） ----` 段）：运行 `python3 -m pytest tests/test_cleaning.py -k tokenizer -q`，解析 `passed` 计数；合并全部 `tests/test_cleaning*.py` 文本，检查含 `trigram`、`NQ`、`ES`、`OB` 与 `alias`/`别名`/`expand`/`extend`/`扩展` 之一、含 `Micro`/`Macro Time`/`SSMT`/`SMT`/`Kill Zone`；`config/cleaning.yaml` 文本含上述 8 个术语；报告含 `## tokenizer` 节。
- **阈值**：`AC6 PASS`、退出码 0、`TOKENIZER_EXIT=0`、`passed ≥ 4`、关键词全命中。
- **期望输出/退出码**：脚本输出 `AC6 PASS tokenizer_passed=...`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log` C6 段；`docs/sources/cleaning-report-v0.md#tokenizer`。

### AC7 — 缺口登记（门禁 7，C7）

- **测试方法**：执行 C7（`# ---- C7 缺口登记（门禁 7） ----` 段）：提取报告 `## gaps` 节，核对含 `L24`、`V08`、`S01`、`S03`、`S02`（或 `S01–S03`）、`小红书`、`B站`/`bilibili`、27 条旧稿引语（`27` 与 `旧稿`/`quote_outdated`/`引语` 同行 40 字符内）、`344` 与 `69`、含 `X` 且数字 `8` 的一行；`verify_cleaning.py --check gaps` 退出 0。
- **阈值**：`AC7 PASS`、退出码 0、gaps 6/6 命中、`VERIFY_GAPS_EXIT=0`。
- **期望输出/退出码**：脚本输出 `AC7 PASS`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log` C7 段；`docs/sources/cleaning-report-v0.md#gaps`。

### AC8 — 综合测试与合规（C8）

- **测试方法**：执行 C8（`# ---- C8 综合测试与合规 ----` 段）：`python3 -m pytest -q` 退出 0 且 `passed ≥ 30`；原有 5 个测试文件存在且单独运行 `passed ≥ 43`；全部 `tests/test_cleaning*.py` 运行退出 0；`verify_cleaning.py --all` 与 `--check all` 均退出 0；按 AC4 ③ 同口径扫描公开交付物（本机路径/邮箱/凭据/禁用词/`xsec_token` 取值）；三文档行数与关键词/标题齐备（spec ≥40 行含 7 关键词；report ≥60 行含 7 个二级标题；chunk-schema ≥30 行含 10 字段名）；`git ls-files` 不含 `data/` 前缀。另按任务要求在原始日志 `EXTRA` 章节单独记录 `python3 -m pytest -q`、`pytest -k tokenizer`、`pytest -k deterministic`、`verify_cleaning.py --all`、`verify_cleaning.py --check all` 的完整输出与退出码。
- **阈值**：`AC8 PASS`、退出码 0、`PYTEST_EXIT=0`、`passed ≥ 30`、`orig_passed ≥ 43`、`VERIFY_ALL_EXIT=0`、`compliance_violations=0`、三文档齐备、`data/` 未追踪。
- **期望输出/退出码**：脚本输出 `AC8 PASS pytest_passed=... orig_passed=... cleaning_test_files=... scanned=... violations=...`，退出码 `0`。
- **证据路径**：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log` C8 段与 EXTRA 段。

## 6. 原始日志规范

- 路径：`docs/testing/ITER-20261229-02-cleaning-v0-raw/C1-C8-raw.log`。
- 每段包含：执行日期/角色/AC 编号/命令原文（自 REQ §5.1 原样提取）/原始 stdout、stderr/`exit_code`。
- 章节：`CLEAN`（清洗入口）、`FULL BLOCK`（REQ §5.1 代码块整体执行）、C1–C8 逐段、`EXTRA`（独立补充命令）、`RETEST`（写入 QA 产物后的全量复跑）。
- 日志不得裁剪、改写或伪造；原始输出按实记录，不把语料原文写入报告（日志中的命令输出为计数/哈希/错误行）。

## 7. 风险与限制

1. **未提交交付物**：当前分支 HEAD 为 Iteration 1 合并提交；本迭代交付物在工作区未提交（`git status` 显示 2 个修改 + 14 项未跟踪目录/文件）。C4/C8 的 `git ls-files` 追踪扫描只覆盖 70 个已跟踪文件；交付物由磁盘扫描覆盖。交付物提交后需按同一 C4/C8 命令复跑追踪扫描。
2. **`data/cleaned/` 为本地派生层**：gitignored、不提交；QA 重新运行清洗入口生成，输出含完整清洗文本，报告只引用聚合计数与哈希，不复制原文。
3. **人工核对项**：AC1 交付物清单与 `--check all` 顺序、AC2 报告 `## provenance` 数字、AC5 报告 20 条查询与阈值结论、AC7 缺口语义由 QA 人工核对；引用保真与体系边界的权威判定由领域审校复核，引用回查与隐私合规由合规审校复核。
4. **语料只读**：QA 不写入 `$XINSHEN_CORPUS_DIR`；C1 通过运行前后来源文件 SHA-256 差异确认 `corpus_diff=0`；如发现语料被写入，立即中止并上报 Leader（REQ §6）。
5. **环境路径**：测试计划/报告中不使用本机绝对路径；原始日志保留真实命令输出（含临时目录路径与必要环境信息），报告引用时只写脚本输出中的计数/哈希。
6. **QA 产物影响**：QA 在 `docs/testing/` 写入计划/报告/日志不在 C4/C8 的 `dels` 扫描范围（`docs/testing/` 不在扫描目录），仍执行一次写后复跑确认结果一致。
7. **依赖**：`PyYAML` 已安装（6.0.1）且 `pyproject.toml` 声明为可选依赖；若干净环境缺 PyYAML，C1 的 YAML 解析分支会失败，本环境已安装不影响判定，报告如实记录版本。
