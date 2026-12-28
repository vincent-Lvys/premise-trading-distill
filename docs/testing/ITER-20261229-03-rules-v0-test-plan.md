# ITER-20261229-03-rules-v0 测试计划（Iteration 3）

- 迭代 ID：`ITER-20261229-03-rules-v0`（知识/评测迭代）
- 需求 ID：`REQ-20261229-03-rules-v0`（需求文档：`docs/requirements/REQ-20261229-03-rules-v0.md`，**AC 已冻结 v1.0**）
- 独立测试/QA：`qa-iter3`（独立测试/QA 角色；非构建角色，未参与本迭代任何实现）
- 计划撰写日期：2026-12-29
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），分支 `iter/ITER-20261229-03-rules-v0`
- 被测 HEAD：`b68beebdc608b8b9fd03da7d260a82be71fdad64`（Iteration 2 合并提交；Iteration 3 交付物为当前工作区未提交改动，见 §2）
- 冻结 AC 版本：REQ v1.0（AC1–AC8；检查命令 C1–C8 见 REQ §5.1）
- 语料根：`$XINSHEN_CORPUS_DIR`（只读；命令与文档中使用环境变量占位，不写本机绝对路径）
- 独立审校：领域审校 `domain-review-iter3`（`docs/reviews/rule-review-v0.md`）、引用/合规审校 `compliance-review-iter3`（`docs/reviews/ITER-20261229-03-rules-v0-compliance-review.md`）——由审校角色出具，QA 不代签

## 1. 测试范围与范围外

**测试范围**：按 `REQ-20261229-03-rules-v0` v1.0 §5 冻结 AC 表（AC1–AC8）与 §5.1 检查命令（C1–C8），在仓库根导出 `XINSHEN_CORPUS_DIR` 后独立执行：
1. 从 REQ §5.1 原样提取唯一 bash 代码块到 `/tmp/iter3_qa_req.sh`（核对唯一性、行数与 8 个 `# ---- C1`…`# ---- C8` 标记），整体执行并记录完整 stdout/stderr 与退出码；
2. 将同一代码块按 `# ---- C1` … `# ---- C8` 切分（每段前置 REQ 的 `XINSHEN_CORPUS_DIR` guard 与 `cd`）逐段执行，记录每段独立退出码；C8 在审校文件出具前首跑，如因审校文件缺失 FAIL 则如实记录为 **pending**，待 Leader 通知审校完成后复跑 C8 与整块；
3. 独立补充命令：`python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"`、`--all`、`--rules-only`、`--help`；负例（临时目录复制 `knowledge/rules` 并改坏一条 quote，`--corpus … --rules-dir <tmp> --rules-only` 必须非 0）；负例（未设 `XINSHEN_CORPUS_DIR`、`--corpus` 指向不存在目录须非 0）；`python3 -m pytest tests/test_rules_knowledge.py -q`；`python3 -m pytest -q`；`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`（CI 无 env 口径）；`env -u XINSHEN_CORPUS_DIR python3 -m pytest tests/test_rules_knowledge.py -q`；QA 独立实测统计（规则数、状态/强度、引文计数与长度、术语数、旧稿引语行数、文档行数、checklist 分区边界、报告统计一致性）；
4. 原始输出保存到 `docs/testing/ITER-20261229-03-rules-v0-raw/C1-C7-raw.log`（C1–C7、FULL-BLOCK、C8 首跑、EXTRA 与 EXTRA-STATS；复测追加 `RETEST-*` 章节或另存同前缀日志）；
5. 出具本测试计划与测试报告 `docs/testing/ITER-20261229-03-rules-v0-test-report.md`。

**范围外**：
1. 不实现、不修复任何产品代码、知识资产、报告、测试或 fixture；不修改 `knowledge/rules/*`、`knowledge/terminology.md`、`docs/sources/rules-v0-report.md`、`scripts/validate_rules.py`、`tests/test_rules_knowledge.py`、`docs/requirements/`、`docs/iterations/`、`docs/reviews/`。
2. 不代替领域审校 `domain-review-iter3` 与引用/合规审校 `compliance-review-iter3` 出具 `docs/reviews/` 报告；不代签审校结论；C8 审校文件检查只在审校完成后复跑，不代写审校内容。
3. 不代替 Leader `team-lead` 做逐条终验签字；不填写 `docs/iterations/ITER-20261229-03-rules-v0.md`。
4. 不执行任何 `git add` / `git commit` / `git push` / `git tag` 等 Git 写操作；不写入 `$XINSHEN_CORPUS_DIR`；不伪造命令输出或退出码；不把语料原文复制进计划/报告/日志。
5. 不评价 Iteration 4–8 内容（正式检索器/引用校验器、规则引擎、教学与 Skill 等）。

## 2. 测试环境与前置条件

| 项 | 值 |
|---|---|
| 平台 | WSL2 Linux，bash |
| Python | `Python 3.12.3`（≥3.10，满足 REQ §3） |
| pytest | `pytest 9.2.0`（`python3 -m pytest` 可用） |
| 分支 / HEAD | `iter/ITER-20261229-03-rules-v0` / `b68beebdc608b8b9fd03da7d260a82be71fdad64`（Iteration 2 合并提交） |
| 工作区状态 | Iteration 3 交付物为未提交改动（执行前 `git status --porcelain` 7 项）：未跟踪 `docs/iterations/ITER-20261229-03-rules-v0.md`、`docs/requirements/REQ-20261229-03-rules-v0.md`、`docs/sources/rules-v0-report.md`、`knowledge/rules/`（4 文件）、`knowledge/terminology.md`、`scripts/validate_rules.py`、`tests/test_rules_knowledge.py` |
| 语料根 | 通过 `export XINSHEN_CORPUS_DIR=<语料只读根目录>` 设置（只读） |
| 依赖 | 仅标准库 + 已安装 `pytest`；`scripts/validate_rules.py` 仅标准库、无网络、不写文件；无需联网 |
| 基线 | Iteration 2 基线 `python3 -m pytest -q` 85 passed（7 个测试文件） |
| 远端 CI | 未查询（本地独立执行；不在本迭代 AC 判定范围） |

**执行前置**：`cd "$(git rev-parse --show-toplevel)"`；`export XINSHEN_CORPUS_DIR=<语料只读根目录>`。

**执行顺序**：
1. 撰写本测试计划（不触碰被测交付物）。
2. 从 `docs/requirements/REQ-20261229-03-rules-v0.md` §5.1 正则提取唯一 bash 代码块到 `/tmp/iter3_qa_req.sh`，核对块数与标记后在仓库根整体执行；再按 `# ---- C1` … `# ---- C8` 切分逐段执行。
3. 执行独立补充命令与负例、pytest（含 `env -u` 无 env 口径）、QA 独立统计，完整原始输出与退出码追加到原始日志。
4. 依据原始日志撰写测试报告；C8 审校文件检查在本轮如实记 pending。
5. 待 Leader 通知领域/合规审校出具后，复跑 C8 与 REQ §5.1 整块（含 C1–C7 全量回归），把复测输出追加到原始日志并在测试报告追加复测记录（不代写审校结论）。

## 3. 判定规则

1. 逐条执行 REQ §5.1 的 C1–C8 原始检查脚本；单条 AC 内**全部子检查**（脚本输出 `ACn PASS`/`ERR` 行/计数阈值 + 人工核对项）满足才判「通过」；任一子项不满足即判「不通过」，不放宽标准、不修改实现、不跳项。
2. 每条 AC 记录包含：实际执行命令（C 编号与脚本原文，见原始日志）、退出码、关键计数/阈值对照、证据路径（原始日志章节与行号）。
3. 不采信「已通过」等无证据表述；命令退出码以真实执行结果为准（`0` 通过，非 0 需解释并列入需构建修复项或 pending 审校项）。
4. 数字阈值以 REQ v1.0 为准：
   - AC1：8 个交付物文件齐备；rubric JSON 合法，顶层 `schema_version=="1.0"`、`rubric_id`/`version`/`doc_origin` 非空、`disclaimer` 含「不构成投资建议」、`rules` 数组；rule_id 含 `AF-1..7`、`LQ-1..7`、`TIER-A+`/`TIER-A-`/`TIER-B`，计数 AF=7、LQ=7、TIER=3、IFVG≥3、CISD≥3、RISK≥3、REVIEW≥2；行数 checklist ≥40、entry-models ≥30、risk-and-review ≥30、terminology ≥40、report ≥30；`validate_rules.py --help` 含 `--corpus`/`--rules-dir`/`--terminology`/`--rules-only`/`--all`；`ERRORS []`。
   - AC2：每 rule 字段（`rule_id` 正则+唯一、`category` 前缀映射、`claim`、`rule_strength` ∈ {硬性,建议,主观}、`status` ∈ {verified,unverified,conflict}、布尔 `decision_eligible`、`required_evidence`、非空 `citations[]`）；citation 四字段合法（`source_id` ∈ manifest 109、`file`=basename、`locator` 非空、`quote` 非空 ≤120）；三份 MD 的 rule_id ⊆ JSON 且每个 JSON rule_id 至少出现在一份 MD，IFVG/CISD 全在 `entry-models.md`、RISK/REVIEW 全在 `risk-and-review.md`（含「三问」「最低要求」）；checklist 以「未核实」标题分界（可判定区含全部 `decision_eligible=true` 的 AF/LQ/TIER 且不含任何 `decision_eligible=false` 的 rule_id），含「不构成投资建议」「需人工判断」「主观」「硬性」「建议」及「不造加权总分」；rule 对象递归无 `weight`/`score`/`weighted_score`/`total_score` 等打分字段；`ERRORS []`。
   - AC3：`validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` 退出 0；独立回查规则 `citations` 总数 ≥30 且全部 `quote` 经空白/零宽归一化后对 `$XINSHEN_CORPUS_DIR/<manifest path>` 源文件精确子串命中 100%（`hit == total`）；`quote` 最大长度 ≤120；`decision_eligible == (status=="verified")` 100%（`de_mismatch=0`）；`verified` 规则 ≥20；任何 `verified` rule（含 citation）不得带 `quote_outdated=true`。
   - AC4：`status`/`rule_strength` 枚举合法；`decision_eligible == (status=="verified")` 且 `unverified`/`conflict` 不出现在 checklist 可判定区；无加权总分字段，checklist 含「不造加权总分」；`主观` 项只提示「需人工判断」；`unverified`/`conflict` 在 checklist 未核实区单列并在报告 `## 未核实与冲突` 逐条列出 rule_id 与原因（有冲突列明，无则写「无冲突」/`conflict=0`）；同时含 C4 公开交付物合规扫描 0 违规、体系隔离（规则库/术语表无 Keyshotvv/温温 作来源，citation `source_id` 全属小新神 manifest 109）。
   - AC5：报告 5 个必需二级标题（`抽取方法`/`规则统计`/`旧稿引语核查`/`未核实与冲突`/`引文预算`）；`## 旧稿引语核查` 含 `27`、`旧稿`、`quote_outdated`、`repair_report` 及 `不可用`或`未修复`；全文唯一 ```json 统计块与实际一致（`rules_total`/`verified`/`unverified`/`conflict`/`strength_counts`/`citations_total`/`quote_max_len`/`quote_total_chars`/`terminology_terms`/`terminology_citations_total`/`terminology_quote_total_chars`/`public_quote_total_chars`）；`old_draft_quotes_checked == 27`、`old_draft_quotes_unusable ∈ [0,27]`；`public_quote_total_chars == quote_total_chars + terminology_quote_total_chars ≤ 12000`；无 `verified` rule 带 `quote_outdated=true`；`## 引文预算` 含 `120` 与 `12000`；`ERRORS []`。
   - AC6：`knowledge/terminology.md` ≥40 行且可解析术语 ≥15；必含 13 精确 term（FVG、IFVG、CISD、DOL、HTF PDA、Kill Zone、SSMT、SMT、Micro、Macro Time、OB、NQ、ES）；每条 citations 非空、合法且 `quote` ≤120、归一化命中 100%；`Micro` 与 `Macro Time` 独立成条且 definition 均含「同义」并互指；含「不构成投资建议」；报告术语统计与实测一致；`terms ≥ 15`、13 术语齐全、`hits == total`、`max_len ≤ 120`。
   - AC7：`validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` 与 `--all` 均退出 0；负例改坏 quote 后 `--rules-dir <tmp> --rules-only` 非 0；`pytest tests/test_rules_knowledge.py -q` 退出 0 且 passed ≥8；`pytest -q` 退出 0 且 passed ≥93（原 85 + 新增 ≥8）；测试不依赖 `$XINSHEN_CORPUS_DIR`（合成 fixture 走 `tmp_path`）。
   - AC8：五份知识/文档行数达标（同 AC1 ④）；`docs/reviews/rule-review-v0.md` 存在（审校完成后检查）：含「通过」、最终「驳回：0」格式行（无最终非 0）、每个 rule_id 至少一行同时含该 rule_id 与「通过」；`docs/reviews/ITER-20261229-03-rules-v0-compliance-review.md` 存在且 ≥20 行、含「通过」、最终驳回非 0 为 0；`validate_rules.py --all` 退出 0；公开交付物合规扫描 0 违规、体系隔离；引文预算 `quote_max_len ≤120`、`public_quote_total_chars ≤12000` 且报告记录实际值。
5. 人工核对项（规则/术语语义、旧稿 27 条来源计数、checklist 分区边界、行数、报告统计一致性）由 QA 独立核对并在测试报告记录结论与依据；领域/合规审校复核结论不由 QA 代签。
6. 证据路径与行号：原始日志 `docs/testing/ITER-20261229-03-rules-v0-raw/C1-C7-raw.log` 的对应章节；独立命令结果见同日志 `EXTRA*` 章节。

## 4. 独立性声明

- 本测试计划作者 `qa-iter3` 为独立测试/QA 角色，不属于本迭代任何构建角色（`build-rules-iter3a`、`build-rules-iter3b`），未参与规则库、检查表、入场模型、风控/复盘文档、术语表、抽取报告、校验脚本或测试的实现。
- QA 只读检查被测交付物与只读语料；只写 `docs/testing/` 下本迭代的测试计划、测试报告与原始日志；不改实现/知识资产/报告/REQ/ITER/审校文件；不执行 Git 写操作。
- 开发自测只作 smoke，不作为本计划/测试报告的证据；本报告证据全部来自 QA 独立复跑。

## 5. 逐条 AC 测试计划

> 以下命令原文均以 `docs/requirements/REQ-20261229-03-rules-v0.md` §5.1 的 C1–C8 为准，在仓库根执行；原始日志：`docs/testing/ITER-20261229-03-rules-v0-raw/C1-C7-raw.log`。

### AC1 — 交付物 / Schema / 计数 / 行数（C1）

- **测试方法**：执行 C1（REQ §5.1 `# ---- C1 交付物 / Schema / 计数 / 行数 ----` 段）：核对 8 个交付物文件（`knowledge/rules/a-plus-rubric.json`、`a-plus-checklist.md`、`entry-models.md`、`risk-and-review.md`、`knowledge/terminology.md`、`docs/sources/rules-v0-report.md`、`scripts/validate_rules.py`、`tests/test_rules_knowledge.py`）存在；解析 rubric JSON 并核对顶层字段与 `disclaimer`；核对 rule_id 全集与各类别计数；核对 5 份 MD 行数；`validate_rules.py --help` 含 5 个关键字。
- **阈值**：`AC1 PASS`、退出码 0、`ERRORS []`；AF=7、LQ=7、TIER=3、IFVG≥3、CISD≥3、RISK≥3、REVIEW≥2；行数 72/146/157/474/96（实测，分别 ≥40/30/30/40/30）。
- **期望输出/退出码**：脚本输出 `AC1 PASS rules=… counts={…}`，退出码 `0`。
- **证据路径**：`C1-C7-raw.log` C1 段与 FULL-BLOCK 段；`EXTRA-STATS` 段；交付物文件。

### AC2 — 规则字段 / 引用 / MD 交叉引用 / checklist 分区（C2）

- **测试方法**：执行 C2（`# ---- C2 规则字段 / 引用 / MD 交叉引用 / checklist 分区 ----` 段）：逐条核对 rule 字段与枚举、`decision_eligible` 语义、citation 四字段合法性（`source_id` ∈ manifest、`file`=basename、`locator` 非空、`quote` 非空 ≤120）、rule_id 唯一与正则、递归扫描打分字段；三份 MD 的 rule_id 双向交叉引用与分文件归属；`risk-and-review.md` 含「三问」「最低要求」；checklist 以「未核实」标题分界的可判定区/未核实区与关键词、`不造加权总分`声明。
- **阈值**：`AC2 PASS`、退出码 0、`ERRORS []`；`rules=38 ids=38`。
- **期望输出/退出码**：脚本输出 `AC2 PASS rules=… ids=…`，退出码 `0`。
- **证据路径**：`C1-C7-raw.log` C2 段；`EXTRA-STATS` 段；`knowledge/rules/*.md`。

### AC3 — 校验脚本 / 引文 100% 回查（C3）

- **测试方法**：执行 C3（`# ---- C3 校验脚本 / 引文 100% 回查 ----` 段）：运行 `scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` 记录退出码；独立遍历全部 rule citations，按 manifest 路径读取源文件，去空白/零宽归一化后做 `quote` 精确子串回查，统计 `citations`/`hits`/`max_len`/`chars`/`verified` 与 `decision_eligible` 不一致数；检查 `verified` 规则不带 `quote_outdated=true`。
- **阈值**：`validate exit 0`；`citations ≥ 30`；`hits == total`（100%）；`max_len ≤ 120`；`de_mismatch=0`；`verified ≥ 20`。
- **期望输出/退出码**：脚本输出 `AC3 PASS citations=… hits=… max_len=… chars=… verified=…/…`，退出码 `0`。
- **证据路径**：`C1-C7-raw.log` C3 段；`EXTRA-E1` 段；`EXTRA-STATS` 段；`docs/sources/rules-v0-report.md`。

### AC4 — 三态 / 强度语义 / 不造加权总分（C2、C5）与合规扫描（C4）

- **测试方法**：执行 C2、C5（三态/强度/不造加权总分/未核实与冲突清单，见 AC2/AC5）与 C4（`# ---- C4 合规扫描 / 体系隔离 ----` 段）：扫描 `src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/` 与 `knowledge/terminology.md` 文本文件：本机路径、个人邮箱（允许 `git@github.com` 与 `*.users.noreply.github.com`）、凭据/私钥形状、`xsec_token` 取值、9 个禁用词（按标记词语境与 JSON 规则对象口径）；体系隔离：规则库/术语表/三份 MD 不得出现 Keyshotvv/温温 作来源（否定语境允许），citation `source_id` 全属小新神 manifest。
- **阈值**：C2/C5 `ERRORS []`；`AC4 PASS scanned=… violations=0`；`compliance_violations=0`；`citation source_id 不在小新神 manifest` 无。
- **期望输出/退出码**：脚本输出 `AC4 PASS scanned=… violations=…`，退出码 `0`。
- **证据路径**：`C1-C7-raw.log` C2/C4/C5 段；`EXTRA-STATS` 段；报告 `#未核实与冲突`。

### AC5 — 27 条旧稿引语核查 / 报告统计一致（C5）

- **测试方法**：执行 C5（`# ---- C5 27 条旧稿引语核查 / 报告统计一致 ----` 段）：核对报告 5 个必需二级标题；解析全文唯一 ```json 统计块并与规则库/术语表实测逐项对照（规则/状态/强度/引文数/最大长度/字符数/术语统计/公开引文总字符/旧稿计数）；核对 `## 旧稿引语核查` 关键词与结论、`## 未核实与冲突` 列出全部 `decision_eligible=false` rule_id、冲突口径、`## 引文预算` 含 `120`/`12000`；检查 `verified` 规则不带 `quote_outdated=true`。QA 另行独立统计教科书 md 中 `^>\s*["“]` 旧稿引语行数为 27、与报告一致。
- **阈值**：`AC5 PASS`、退出码 0、`ERRORS []`；统计逐项一致；`old_draft_quotes_checked=27`；`old_draft_quotes_unusable ∈ [0,27]`；`public_quote_total_chars ≤ 12000`。
- **期望输出/退出码**：脚本输出 `AC5 PASS rules=… old_checked=27 ineligible=…`，退出码 `0`。
- **证据路径**：`C1-C7-raw.log` C5 段；`EXTRA-STATS` 段；`docs/sources/rules-v0-report.md`。

### AC6 — 术语表（C6）

- **测试方法**：执行 C6（`# ---- C6 术语表 ----` 段）：解析 `knowledge/terminology.md` 全部 `###` 术语条目（`term:`、`definition:`、```json citation 数组），核对行数、术语数、13 个必含精确 term、`Micro`/`Macro Time` 独立成条且 definition 含「同义」并互指、含「不构成投资建议」；对每条术语 citation 做 manifest/四字段/长度校验与源文件归一化精确子串回查；核对报告术语统计一致。QA 另行统计术语 citation 按来源类型分布。
- **阈值**：`AC6 PASS`、退出码 0；`terms ≥ 15`（实测 22）；13 术语齐全；`hits == total`（37/37）；`max_len ≤ 120`（实测 47）；`ERRORS []`。
- **期望输出/退出码**：脚本输出 `AC6 PASS terms=… citations=… hits=… max_len=…`，退出码 `0`。
- **证据路径**：`C1-C7-raw.log` C6 段；`EXTRA-STATS` 段；`knowledge/terminology.md`。

### AC7 — 校验脚本与测试（C7）

- **测试方法**：执行 C7（`# ---- C7 校验脚本与测试 ----` 段）：运行 `validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` 与 `--all`；`pytest tests/test_rules_knowledge.py -q` 解析 passed；`pytest -q` 解析 passed；负例：临时目录复制真实规则库并改坏一条 quote 后 `--rules-dir <tmp> --rules-only` 必非 0。QA 另独立执行 `--rules-only`、未设 env 与不存在语料目录负例、`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` 与 `tests/test_rules_knowledge.py`（验证测试不依赖 env/真实语料）。
- **阈值**：`validate exit 0`；负例 `exit≠0`；`new_passed ≥ 8`（实测 13）；`total_passed ≥ 93`（实测 98）；无 env 口径 `pytest -q` 仍 exit 0 且 98 passed。
- **期望输出/退出码**：脚本输出 `AC7 PASS new_passed=… total_passed=…`，退出码 `0`。
- **证据路径**：`C1-C7-raw.log` C7 段；`EXTRA-E3`、`EXTRA-N1/N2/N3`、`EXTRA-P1..P4` 段。

### AC8 — 综合文档 / 审校 / 合规 / 引文预算（C4、C8）

- **测试方法**：执行 C8（`# ---- C8 综合文档 / 审校 / 合规 / 引文预算 ----` 段）：五份文档行数；`docs/reviews/rule-review-v0.md` 存在、含「通过」、最终「驳回：0」、每个 rule_id 至少一行同时含该 rule_id 与「通过」；`docs/reviews/ITER-20261229-03-rules-v0-compliance-review.md` 存在且 ≥20 行、含「通过」、最终驳回非 0 为 0；`validate_rules.py --all` 退出 0；报告 `public_quote_total_chars`/`quote_max_len` 合法性。与 C4 合规扫描合并判定。
- **阈值**：`AC8 PASS`、退出码 0、`ERRORS []`；`compliance_violations=0`；审校记录齐备（驳回=0）；预算达标（`quote_max_len≤120`、`public_quote_total_chars≤12000`）。
- **首跑预期**：审校文件由独立审校角色在 QA 首跑后出具，首跑 C8 预期因 `docs/reviews/rule-review-v0.md` 与 `docs/reviews/ITER-20261229-03-rules-v0-compliance-review.md` 缺失而 FAIL——QA 如实记录为 **pending（待审校后复测）**，不代签、不修改审校文件。
- **复测**：Leader 通知审校完成后，复跑 C8 与 REQ §5.1 整块（含 C1–C7 回归），原始输出追加日志 `RETEST-*` 章节并在测试报告追加复测记录。
- **证据路径**：`C1-C7-raw.log` C8 段、C4 段；复测日志章节；`docs/reviews/`（由审校角色出具）。

## 6. 原始日志规范

- 路径：`docs/testing/ITER-20261229-03-rules-v0-raw/C1-C7-raw.log`（首跑）；复测输出追加同文件 `RETEST-*` 章节（或同前缀日志）。
- 每段包含：执行日期/角色/AC 编号/命令原文（自 REQ §5.1 原样提取）/原始 stdout、stderr/`exit_code`。
- 章节：`FULL-BLOCK`（REQ §5.1 代码块整体执行）、C1–C8 逐段、`EXTRA`（E1–E4 validate 变体、N1–N3 负例、P1–P4 pytest）、`EXTRA-STATS`（QA 独立统计）、复测时的 `RETEST-*`。
- 日志不得裁剪、改写或伪造；原始输出按实记录；日志中不写入语料根本机绝对路径（以 `$XINSHEN_CORPUS_DIR` 占位；输出中如出现则过滤/替换为占位符后再落盘），不把语料原文写入报告。

## 7. 风险与限制

1. **未提交交付物**：当前分支 HEAD 为 Iteration 2 合并提交；Iteration 3 交付物在工作区未提交（`git status` 7 项未跟踪）。C4 合规扫描按磁盘目录执行，不依赖提交状态；提交后需按同一 C4/C8 命令复跑。
2. **C8 首跑 pending**：领域审校 `rule-review-v0.md` 与合规审校 `ITER-20261229-03-rules-v0-compliance-review.md` 在 QA 首跑时尚未出具，C8 首跑 FAIL 仅源于审校文件缺失；QA 不代签审校结论，待审校完成后复跑 C8/整块并追加复测记录。
3. **人工核对项**：旧稿 27 条计数、checklist 分区边界、术语 13 必含与同义互指、报告统计一致性由 QA 独立核对；claim/引用/三态/强度/分档/旧稿引语/体系边界的权威判定由领域审校复核，引用回查与隐私/合规由合规审校复核。
4. **语料只读**：QA 不写入 `$XINSHEN_CORPUS_DIR`；所有命令只读（校验脚本声明只读、不写文件；负例仅写 `/tmp` 临时目录并清理）。如发现语料被写入，立即中止并上报 Leader（REQ §6）。
5. **环境路径**：测试计划/报告不含本机绝对路径；原始日志按实保留命令输出（含 `/tmp` 临时目录路径与 pytest 第三方插件路径），报告引用时只写脚本输出中的计数/哈希。
6. **QA 产物影响**：QA 在 `docs/testing/` 写入计划/报告/日志不在 C4/C8 的扫描范围（`docs/testing/` 不在 `dels` 扫描目录），写后复跑确认结果一致。
7. **`old_draft_quotes_unusable`**：报告实测 27（27 条旧稿引语全部不可用），在 REQ 允许区间 [0,27] 内；QA 独立核对教科书 md 中旧稿引语行数 27 与报告一致，不判定其语义正确性（属领域审校复核范围）。
