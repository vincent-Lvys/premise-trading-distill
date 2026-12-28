# ITER-20261229-03-rules-v0 测试报告（Iteration 3）

- 迭代 ID：`ITER-20261229-03-rules-v0`
- 需求 ID：`REQ-20261229-03-rules-v0`（**AC 已冻结 v1.0**；检查命令见 REQ §5.1；本报告不改 AC、不放宽阈值）
- 独立测试/QA：`qa-iter3`（非构建角色，未参与实现；只读检查，只写 `docs/testing/` 本迭代产物）
- 执行时间：初测 2026-12-29 02:52–02:55（UTC+8；原始日志头时间 `2026-12-29T02:53:31+08:00`）
- 被测仓库/分支：仓库根（`git rev-parse --show-toplevel`），`iter/ITER-20261229-03-rules-v0`
- 被测 HEAD：`b68beebdc608b8b9fd03da7d260a82be71fdad64`（Iteration 2 合并提交；Iteration 3 交付物为当前工作区未提交改动，见 §7）
- 环境：WSL2 Linux bash；Python 3.12.3；pytest 9.2.0；语料根经 `$XINSHEN_CORPUS_DIR` 导出（只读）；校验脚本仅标准库
- 测试计划：`docs/testing/ITER-20261229-03-rules-v0-test-plan.md`
- 原始日志：`docs/testing/ITER-20261229-03-rules-v0-raw/C1-C7-raw.log`（首跑 219 行、11,836 字节；追加 `POSTWRITE` 后 244 行、12,826 字节；含 FULL-BLOCK、C1–C8 逐段、EXTRA、EXTRA-STATS、POSTWRITE；不含语料根本机绝对路径）；终态复测日志 `docs/testing/ITER-20261229-03-rules-v0-raw/C1-C8-final.log`（173 行、8,707 字节；审校出具后复跑整块 C1–C8 与 pytest，见 §9）
- 执行前状态：`git status --porcelain` 7 项未跟踪（`docs/iterations/ITER-20261229-03-rules-v0.md`、`docs/requirements/REQ-20261229-03-rules-v0.md`、`docs/sources/rules-v0-report.md`、`knowledge/rules/` 4 文件、`knowledge/terminology.md`、`scripts/validate_rules.py`、`tests/test_rules_knowledge.py`）；`docs/reviews/` 首跑时尚无 Iteration 3 审校文件；终态复测时两份审校已落盘（`rule-review-v0.md` 156 行、`ITER-20261229-03-rules-v0-compliance-review.md` 171 行）
- **QA 独立检查结论：AC1–AC8 全部通过（8/8）。** 首跑 AC1–AC7 通过、AC8 pending（仅因两份审校文件尚未出具）；审校出具后终态复测整块 C1–C8 均 `PASS`、退出码 0（§9）。`python3 -m pytest -q` → `98 passed, 1 warning`（exit 0）；`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → `98 passed, 1 warning`（exit 0）。

## 1. 执行摘要

1. QA 先写测试计划，再解析 REQ §5.1：唯一 ```bash 块，286 行，sha256 `ea612c00e075a1e26d19482791dd9de36a3ec5fb833433e1ba44d6c85557f9a0`，含 `# ---- C1` … `# ---- C8` 八个标记，原样保存为 `/tmp/iter3_qa_req.sh`。
2. 整块执行（`FULL-BLOCK`，日志 L10–L23）：`AC1`–`AC7` 均 `PASS`，`AC8 FAIL`（exit 1，仅 3 条 ERR：缺 `docs/reviews/rule-review-v0.md`、compliance review 缺失/`<20` 行、缺「通过」；均为审校文件尚未出具，QA 如实记录为 pending，不代签）。
3. 按 `# ---- C1` … `# ---- C8` 切分逐段执行（日志 L25–L66）：C1–C7 各自 exit 0、`ACn PASS`、无 `ERR` 行；C8 exit 1、同样 3 条待审校 ERR。
4. 独立补充命令（完整输出与退出码见日志 `EXTRA` L68–L187 与 `EXTRA-STATS` L189–L219）：
   - `python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` → `OK rules=38 verified=36 citations=148 hits=148 terms=22 mode=all`，exit 0（L71–L74）；
   - `python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR" --all` → 同上，exit 0（L76–L79）；
   - `python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR" --rules-only` → `OK rules=38 verified=36 citations=148 hits=148 terms=0 mode=rules-only`，exit 0（L81–L84）；
   - `validate_rules.py --help` 含 `--corpus`/`--rules-dir`/`--manifest`/`--terminology`/`--report`/`--rules-only`/`--all`，exit 0（L86–L108）；
   - 负例 N1（临时目录复制 `knowledge/rules`，把 `AF-1` citation#0 的 quote 改为 `__not_in_source_synthetic__`，`--corpus … --rules-dir <tmp> --rules-only`）→ `ERROR: AF-1 citation#0: quote 未命中源文件`、`FAILED (1 error(s)); mode=rules-only`，**exit 1**（L110–L115）；
   - 负例 N2（`env -u XINSHEN_CORPUS_DIR python3 scripts/validate_rules.py`）→ `ERROR: 未提供语料目录…`，**exit 1**（L117–L120）；
   - 负例 N3（`--corpus /tmp/iter3_does_not_exist_dir`）→ `ERROR: 语料目录不存在…`，**exit 1**（L122–L125）；
   - `python3 -m pytest tests/test_rules_knowledge.py -q` → `13 passed, 1 warning in 0.13s`，exit 0（L127–L140）；
   - `python3 -m pytest -q` → `98 passed, 1 warning in 4.42s`，exit 0（L142–L156）；
   - `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q`（CI 无 env 口径）→ `98 passed, 1 warning in 4.39s`，exit 0（L158–L172）；
   - `env -u XINSHEN_CORPUS_DIR python3 -m pytest tests/test_rules_knowledge.py -q` → `13 passed, 1 warning in 0.12s`，exit 0（L174–L187）。
5. QA 独立统计（`EXTRA-STATS` L189–L219）：rules 38（AF 7 / LQ 7 / TIER 3 / IFVG 5 / CISD 5 / RISK 6 / REVIEW 5）；status verified 36 / unverified 1（REVIEW-2）/ conflict 1（AF-6）；strength 硬性 17 / 建议 16 / 主观 5；decision_eligible true 36 / false 2；规则 citations 148、唯一 source_id 25、按类型 notion_page 74 / video_transcript 46 / textbook 28；quote 最大 68、最小 4、合计 3655 字符；术语 22 条、37 条 citation（textbook 20 / notion_page 11 / video_transcript 5 / discord_dedup 1）、quote 最大 47、合计 793 字符；`public_quote_total_chars = 4448`（≤12000）；报告唯一 ```json 统计块与实测一致（11 项全 True）；教科书 md 中 `^>\s*["“]` 旧稿引语行数合计 27（`XS-BOOK-01` 3、`XS-BOOK-03` 1、`XS-BOOK-06` 1、`XS-BOOK-08` 3、`XS-BOOK-10` 2、`XS-BOOK-11` 17），与报告 `old_draft_quotes_checked=27`、`old_draft_quotes_unusable=27` 一致；行数 checklist 72 / entry-models 146 / risk-and-review 157 / terminology 474 / report 96。
6. 本轮执行期间未修改任何实现/知识资产/报告/测试/审校文件，未写入 `$XINSHEN_CORPUS_DIR`，未执行任何 Git 写操作；QA 产物仅写入 `docs/testing/`。
7. 审校出具后终态复测（§9，`C1-C8-final.log` L10–L20，exit 0）：整块 C1–C8 全部 `PASS`，`AC8 PASS rules=38 review=156 compliance=171`；`pytest -q` 98 passed、`env -u` 口径 98 passed；AC1–AC8 全部通过（8/8）。

## 2. 逐条 AC 结论总表

| AC | 结论 | 关键计数 / 退出码 | 证据（`C1-C7-raw.log` 行号） |
|---|---|---|---|
| AC1 | **通过** | C1 exit 0；`AC1 PASS rules=38 counts={'AF': 7, 'LQ': 7, 'TIER': 3, 'IFVG': 5, 'CISD': 5, 'RISK': 6, 'REVIEW': 5}`；8 交付物齐备；顶层字段合法；行数 72/146/157/474/96；`--help` 5 关键字全含 | L25–L28（`AC1 PASS` L27）；FULL-BLOCK L12；EXTRA-STATS L189–L219 |
| AC2 | **通过** | C2 exit 0；`AC2 PASS rules=38 ids=38`；38 条 rule 字段/枚举/`decision_eligible` 全部合法；三份 MD 双向交叉引用通过；checklist 未核实区界 L58，可判定区不含 AF-6/REVIEW-2；无打分字段；`risk-and-review` 含「三问」「最低要求」 | L30–L33（`AC2 PASS` L32）；EXTRA-STATS L189–L219 |
| AC3 | **通过** | C3 exit 0；`AC3 PASS citations=148 hits=148 max_len=68 chars=3655 verified=36/38`；`validate_rules.py --corpus` exit 0；`de_mismatch=0`；`quote_outdated=true` 规则 0 / citation 0 | L35–L38（`AC3 PASS` L37）；EXTRA-E1 L71–L74；EXTRA-STATS L189–L219 |
| AC4 | **通过** | C4 exit 0；`AC4 PASS scanned=56 violations=0`；扫描 56 文本文件：本机路径 0 / 邮箱 0 / 凭据 0 / `xsec_token` 0 / 禁用词 0；体系隔离无外部体系来源；citation `source_id` 全属 manifest 109 | L40–L43（`AC4 PASS` L42）；C2/C5 段；EXTRA-STATS L189–L219 |
| AC5 | **通过** | C5 exit 0；`AC5 PASS rules=38 old_checked=27 ineligible=2`；5 个必需二级标题齐备；唯一 ```json 统计块 14 键与实测一致；`old_draft_quotes_checked=27`、`old_draft_quotes_unusable=27`（∈[0,27]）；`public_quote_total_chars=4448=3655+793 ≤12000`；教科书 md 旧稿引语行数独立复算 27 | L45–L48（`AC5 PASS` L47）；EXTRA-STATS L189–L219 |
| AC6 | **通过** | C6 exit 0；`AC6 PASS terms=22 citations=37 hits=37 max_len=47`；22 术语含 13 必选；`Micro`/`Macro Time` 独立成条且互指同义；含「不构成投资建议」；术语 quote 合计 793 字符；报告术语统计一致 | L50–L53（`AC6 PASS` L52）；EXTRA-STATS L189–L219 |
| AC7 | **通过** | C7 exit 0；`AC7 PASS new_passed=13 total_passed=98`；`validate --corpus` / `--all` exit 0；负例改坏 quote exit 1；`pytest tests/test_rules_knowledge.py -q` 13 passed；`pytest -q` 98 passed（≥93）；`env -u` 口径仍 13 / 98 passed | L55–L58（`AC7 PASS` L57）；EXTRA-E1–E3 L71–L84；EXTRA-N1–N3 L110–L125；EXTRA-P1–P4 L127–L187 |
| AC8 | **通过（终态复测）** | 首跑 pending（C8 exit 1，仅缺两份审校文件）；终态复测 C8 exit 0：`AC8 PASS rules=38 review=156 compliance=171`；`rule-review-v0.md` 156 行（含「通过」、最终「驳回：0」、38/38 rule_id 逐条通过）；compliance review 171 行（含「通过」、驳回 0）；5 文档行数达标；`quote_max_len=68 ≤120`、`public_quote_total_chars=4448 ≤12000`；`validate --all` exit 0；C4 合规扫描 `scanned=56 violations=0` | 终态：`C1-C8-final.log` L10–L20（`AC8 PASS` L19）、L57–L60、L69–L72、L37–L40；首跑：`C1-C7-raw.log` L60–L66 |

## 3. 逐条 AC 详细结果

### AC1 — 交付物 / Schema / 计数 / 行数：**通过**

- C1 执行（`C1-C7-raw.log` L25–L28，exit 0）：stdout `AC1 PASS rules=38 counts={'AF': 7, 'LQ': 7, 'TIER': 3, 'IFVG': 5, 'CISD': 5, 'RISK': 6, 'REVIEW': 5}`，无 `ERR` 行。
- 子项核对：
  - ① 8 个交付物存在：`knowledge/rules/a-plus-rubric.json`（58,041 B）、`knowledge/rules/a-plus-checklist.md`（7,237 B）、`knowledge/rules/entry-models.md`（10,446 B）、`knowledge/rules/risk-and-review.md`（12,270 B）、`knowledge/terminology.md`（12,827 B）、`docs/sources/rules-v0-report.md`（10,124 B）、`scripts/validate_rules.py`（39,329 B）、`tests/test_rules_knowledge.py`（20,666 B）（C1 无 ERR；`ls` 实测）。
  - ② rubric JSON 顶层：`schema_version="1.0"`、`rubric_id="premise-trading-a-plus-rubric"`、`version="0.1.0"`、`doc_origin` 非空、`disclaimer` 含「不构成投资建议」、`rules` 为 38 元素数组（EXTRA-STATS 复核）。
  - ③ rule_id 全集：`AF-1..7`（7）、`LQ-1..7`（7）、`TIER-A+`/`TIER-A-`/`TIER-B`（3）、IFVG 5、CISD 5、RISK 6、REVIEW 5，全部满足冻结计数（AF=7、LQ=7、TIER=3、IFVG≥3、CISD≥3、RISK≥3、REVIEW≥2；共 38）。
  - ④ 行数实测：`a-plus-checklist.md` 72（≥40）、`entry-models.md` 146（≥30）、`risk-and-review.md` 157（≥30）、`terminology.md` 474（≥40）、`rules-v0-report.md` 96（≥30）。
  - ⑤ `validate_rules.py --help`（日志 L86–L108，exit 0）含 `--corpus`、`--rules-dir`、`--terminology`、`--rules-only`、`--all`（另含 `--manifest`、`--report`）。
- 证据：`C1-C7-raw.log` L12、L25–L28、L86–L108、L189–L219。

### AC2 — 规则字段 / 引用 / MD 交叉引用 / checklist 分区：**通过**

- C2 执行（`C1-C7-raw.log` L30–L33，exit 0）：stdout `AC2 PASS rules=38 ids=38`，无 `ERR` 行。
- 子项核对：
  - ① 38 条 rule 均具 `rule_id`（正则+唯一，`ids=38`）、`category` 与前缀映射一致、非空 `claim`、`rule_strength` ∈ {硬性,建议,主观}、`status` ∈ {verified,unverified,conflict}、布尔 `decision_eligible`、非空 `required_evidence`、非空 `citations[]`；每 citation `source_id` ∈ manifest 109、`file`=manifest 路径 basename、`locator` 非空、`quote` 非空且 ≤120（C2 无 ERR）。
  - ② 三份 MD 的 rule_id ⊆ JSON 且每个 JSON rule_id 至少出现在一份 MD；`IFVG-1..5`、`CISD-1..5` 全在 `entry-models.md`（标题 `#### IFVG-n` / `#### CISD-n`）；`RISK-1..6`、`REVIEW-1..5` 全在 `risk-and-review.md`，该文件含「三问」「最低要求」（C2 无 ERR；人工 grep 复核）。
  - ③ checklist 分区：`## 未核实（不用于判定）` 标题位于第 58 行（`EXTRA-STATS` 实测）；此前可判定区含全部 `decision_eligible=true` 的 AF/LQ/TIER rule_id（AF-1..7、LQ-1..7、TIER-A+/A-/B），且不含任何 `decision_eligible=false` 的 rule_id（`AF-6_in_zone: False`、`REVIEW-2_in_zone: False`；AF-6 列于 L62、REVIEW-2 列于 risk-and-review，均标不用于判定）；含「不构成投资建议」「需人工判断」「主观」「硬性」「建议」及「不造加权总分」声明（L8「本检查表**不造加权总分**」、L71）（C2 无 ERR）。
  - ④ rule 对象递归无 `weight`/`weights`/`score`/`score_total`/`total_score`/`weighted_score`/`weighted_total`（C2 无 ERR；EXTRA-STATS 顶层键仅 `schema_version`/`rubric_id`/`version`/`doc_origin`/`disclaimer`/`rules`）。
- 证据：`C1-C7-raw.log` L30–L33、L189–L219；`knowledge/rules/*.md`。

### AC3 — 校验脚本 / 引文 100% 回查：**通过**

- C3 执行（`C1-C7-raw.log` L35–L38，exit 0）：stdout `AC3 PASS citations=148 hits=148 max_len=68 chars=3655 verified=36/38`，无 `ERR` 行；内部 `validate_rules.py --corpus` exit 0。
- 子项核对：
  - ① `python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` exit 0，输出 `validate_rules: OK rules=38 verified=36 citations=148 hits=148 terms=22 mode=all`（EXTRA-E1 L71–L74）；`--all` 同结果 exit 0（EXTRA-E2 L76–L79）。
  - ② 独立回查：规则 citations 总数 148（≥30），按 manifest 路径读取源文件、去空白/零宽字符归一化后 `quote` 精确子串命中 148/148（100%）。
  - ③ `quote` 最大长度 68（≤120），最小 4，合计 3655 字符（EXTRA-STATS）。
  - ④ `decision_eligible == (status=="verified")` 100%，不一致 0（C3 无 `de` ERR；EXTRA-STATS decision_eligible true 36 / false 2，分别对应 verified 36 与非 verified 2）。
  - ⑤ `verified` 规则 36/38（≥20）。
  - ⑥ `verified` 规则带 `quote_outdated=true`：0 条规则、0 条 citation（C3 无 ERR；EXTRA-STATS `quote_outdated_true_rules: 0 quote_outdated_true_citations: 0`）。
  - 引文来源分布（148 条）：`notion_page` 74、`video_transcript` 46、`textbook` 28；唯一 `source_id` 25 个，全部 ∈ 小新神 manifest。
- 证据：`C1-C7-raw.log` L35–L38、L71–L79、L189–L219；`docs/sources/rules-v0-report.md#规则统计`。

### AC4 — 三态 / 强度语义 / 不造加权总分（C2、C5）与合规扫描（C4）：**通过**

- C4 执行（`C1-C7-raw.log` L40–L43，exit 0）：stdout `AC4 PASS scanned=56 violations=0`，无 `ERR` 行。
- 子项核对：
  - ① `status` 与 `rule_strength` 枚举 100% 合法（C2 无 ERR；EXTRA-STATS：status `{verified:36, conflict:1, unverified:1}`，strength `{硬性:17, 建议:16, 主观:5}`）。
  - ② `decision_eligible == (status=="verified")` 100%；非 verified 2 条（AF-6 conflict、REVIEW-2 unverified）`decision_eligible=false` 且不在 checklist 可判定区（C2、C3 无 ERR；EXTRA-STATS）。
  - ③ 无加权总分字段；checklist 含「不造加权总分」声明（L8、L71）；`主观` 5 条（AF/LQ/TIER 中）在 checklist「需人工判断项（主观）」节（L51 起）与各条目中只提示「需人工判断」（C2 无 ERR）。
  - ④ `unverified`/`conflict` 在 checklist「## 未核实（不用于判定）」区（L58 起）单列：AF-6（L62）、REVIEW-2（另见 `risk-and-review.md` L104、L156 标「不用于判定」）；报告 `## 未核实与冲突` 逐条列出 AF-6（conflict，保留双方引文，不取平均）与 REVIEW-2（unverified）；`conflict=1`，报告写明冲突原因与双方引文。
  - ⑤ 合规扫描（C4）：`scanned=56` 文本文件（Iteration 2 基线 48 + Iteration 3 新增 8：4 份 `knowledge/rules/*`、`knowledge/terminology.md`、`scripts/validate_rules.py`、`tests/test_rules_knowledge.py`、`docs/sources/rules-v0-report.md`），`violations=0`：本机路径 0、个人邮箱 0、凭据/私钥形状 0、`xsec_token` 取值 0、收益承诺禁用词正向表述 0。
  - ⑥ 体系隔离：规则库/三份 MD/术语表无 Keyshotvv/温温 作来源或判定依据（C4 无 ERR）；规则 citation `source_id` 全属小新神 manifest 109（C4 无 `citation source_id 不在小新神 manifest` ERR；EXTRA-STATS 唯一 source_id 25 个全为 `XS-*`）。
- 证据：`C1-C7-raw.log` L40–L43、L30–L33、L45–L48、L189–L219；`docs/sources/rules-v0-report.md#未核实与冲突`。

### AC5 — 27 条旧稿引语核查 / 报告统计一致：**通过**

- C5 执行（`C1-C7-raw.log` L45–L48，exit 0）：stdout `AC5 PASS rules=38 old_checked=27 ineligible=2`，无 `ERR` 行。
- 子项核对：
  - ① 报告 5 个必需二级标题齐备：`## 抽取方法`（L5）、`## 规则统计`（L39）、`## 旧稿引语核查`（L70）、`## 未核实与冲突`（L78）、`## 引文预算`（L91）。
  - ② `## 旧稿引语核查` 含 `27`、`旧稿`、`quote_outdated`、`repair_report` 及 `不可用`（亦含 `未修复`），并给出核查结论（27 条旧稿直接引语全部不可用，`old_draft_quotes_unusable=27`；未写入任何 citation，无 `verified` 规则带 `quote_outdated=true`）。
  - ③ 全文唯一 ```json 统计块（`report_json_blocks: 1`）14 键与实测一致（EXTRA-STATS `report_stats_match` 11 项全 True；`strength_counts`/`old_draft_quotes_*` 另由 C5 校验）：`rules_total=38`、`verified=36`、`unverified=1`、`conflict=1`、`strength_counts={"硬性":17,"建议":16,"主观":5}`、`citations_total=148`、`quote_max_len=68`、`quote_total_chars=3655`、`terminology_terms=22`、`terminology_citations_total=37`、`terminology_quote_total_chars=793`、`public_quote_total_chars=4448`、`old_draft_quotes_checked=27`、`old_draft_quotes_unusable=27`（∈[0,27]）。
  - ④ `public_quote_total_chars=4448 == 3655 + 793`，≤12000（占 37.1%）。
  - ⑤ `verified` 规则带 `quote_outdated=true`：0 条（C5 无 ERR）。
  - ⑥ `## 引文预算` 含 `120`（单条上限）与 `12000`（总预算）及实测值（最大 68、总 4448）。
  - 独立复核：QA 在教科书 13 份 md 中统计 `^>\s*["“]` 行数为 27（`XS-BOOK-01` 3、`XS-BOOK-03` 1、`XS-BOOK-06` 1、`XS-BOOK-08` 3、`XS-BOOK-10` 2、`XS-BOOK-11` 17），与报告 `old_draft_quotes_checked=27` 及按章分布一致（EXTRA-STATS）。
- 证据：`C1-C7-raw.log` L45–L48、L189–L219；`docs/sources/rules-v0-report.md`。

### AC6 — 术语表：**通过**

- C6 执行（`C1-C7-raw.log` L50–L53，exit 0）：stdout `AC6 PASS terms=22 citations=37 hits=37 max_len=47`，无 `ERR` 行。
- 子项核对：
  - ① `knowledge/terminology.md` 474 行（≥40）；可解析术语条目 22 个（≥15）：FVG、IFVG、CISD、DOL、HTF PDA、Kill Zone、SSMT、SMT、Micro、Macro Time、OB、NQ、ES、MSS、Liquidity Sweep、Displacement、CE、R、BE、Premise、TP1 / TP2、HTF / LTF；每条含 `- term:`、`- definition:` 与 ```json citation 数组。
  - ② 13 个必含精确 term 全部在列（C6 无 ERR；EXTRA-STATS `terms_list`）。
  - ③ 每条 citations 非空（合计 37）；`source_id` ∈ manifest 109、`file`=basename、`locator` 非空、`quote` ≤120（最大 47）、归一化对源文件命中 37/37（100%）；按来源类型：textbook 20、notion_page 11、video_transcript 5、discord_dedup 1；合计 793 字符。
  - ④ `Micro` 与 `Macro Time` 独立成条，definition 均含「同义」并互指（C6 无 ERR）。
  - ⑤ 含「不构成投资建议」（文首提示，C6 无 ERR）。
  - ⑥ 报告术语统计与实测一致（`terminology_terms=22`、`terminology_citations_total=37`、`terminology_quote_total_chars=793`；EXTRA-STATS `report_stats_match` 全 True）。
- 证据：`C1-C7-raw.log` L50–L53、L189–L219；`knowledge/terminology.md`。

### AC7 — 校验脚本与测试：**通过**

- C7 执行（`C1-C7-raw.log` L55–L58，exit 0）：stdout `AC7 PASS new_passed=13 total_passed=98`，无 `ERR` 行。
- 子项核对：
  - ① `validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` 与 `--all` 均 exit 0（EXTRA-E1/E2 L71–L79；C7 内亦各运行一次无 ERR）。
  - ② 负例（C7 内与 EXTRA-N1 均执行）：临时目录复制真实规则库并改坏 `AF-1` citation#0 的 `quote`，`validate_rules.py --corpus … --rules-dir <tmp> --rules-only` → `ERROR: AF-1 citation#0: quote 未命中源文件: '__not_in_source_synthetic__'`、`FAILED (1 error(s)); mode=rules-only`，**exit 1**（L110–L115）。另两个负例（未设 env、语料目录不存在）亦 exit 1（L117–L125）。
  - ③ `python3 -m pytest tests/test_rules_knowledge.py -q` → `13 passed, 1 warning in 0.13s`，exit 0（≥8；EXTRA-P1 L127–L140）。
  - ④ `python3 -m pytest -q` → `98 passed, 1 warning in 4.42s`，exit 0（≥93 = 原 85 + 新增 13；EXTRA-P2 L142–L156）。
  - ⑤ 无 env 口径：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → `98 passed`，exit 0（EXTRA-P3 L158–L172）；`env -u XINSHEN_CORPUS_DIR python3 -m pytest tests/test_rules_knowledge.py -q` → `13 passed`，exit 0（EXTRA-P4 L174–L187）；测试不依赖 `$XINSHEN_CORPUS_DIR`（合成 fixture 走 `tmp_path`）。
- 观察（非失败）：pytest 的 1 条 warning 来自环境第三方插件 `anyio/pytest_plugin.py:14` 的 `PytestRemovedIn10Warning`（`CallSpec2` 更名提示），与项目代码无关。
- 证据：`C1-C7-raw.log` L55–L58、L110–L125、L127–L187。

### AC8 — 综合文档 / 审校 / 合规 / 引文预算：**通过（终态复测）**

- 终态复测（`C1-C8-final.log` L57–L60，exit 0）：stdout `AC8 PASS rules=38 review=156 compliance=171`，无 `ERR` 行。两份审校文件已由审校角色落盘并满足 C8 ②③：
  - `docs/reviews/rule-review-v0.md`（domain-review-iter3，156 行）：含「通过」；汇总行 `通过：38；驳回：0；阻塞项：0`（最终「驳回：0」）；38 个 rule_id 均有同时含该 rule_id 与「通过」的行（由 C8 机检，无 `rule-review 缺逐条通过记录` ERR）。
  - `docs/reviews/ITER-20261229-03-rules-v0-compliance-review.md`（compliance-review-iter3，171 行 ≥20）：含「通过」、「最终结论：通过」、`驳回：0`。
- 非审校子项（首跑与终态均满足；C8 脚本无对应 ERR）：
  - ① 五份知识/文档行数：checklist 72（≥40）、entry-models 146（≥30）、risk-and-review 157（≥30）、terminology 474（≥40）、report 96（≥30）。
  - ④ `validate_rules.py --all` exit 0（终态 EXTRA-E2 L69–L72）。
  - ⑤ 公开交付物合规扫描 0 违规（C4 `scanned=56 violations=0`）；体系隔离通过。
  - ⑥ 引文预算：报告 `quote_max_len=68 ≤120`、`public_quote_total_chars=4448 ≤12000` 且记录实际值。
- 历史记录（首跑 pending，`C1-C7-raw.log` L60–L66，exit 1）：首跑时 `docs/reviews/` 仅有 Iteration 0/1/2 审校报告，C8 仅输出 3 条 ERR（缺 `rule-review-v0.md`、缺 compliance review/<20 行、缺「通过」）；QA 如实记为 pending、不代签。审校出具后按 §9 复跑转为通过。
- 证据：`C1-C8-final.log` L57–L60、L10–L20；`C1-C7-raw.log` L60–L66；`docs/reviews/rule-review-v0.md`、`docs/reviews/ITER-20261229-03-rules-v0-compliance-review.md`（审校角色出具）。

## 4. 独立命令结果（首跑）

> 以下为首跑（审校文件出具前）的独立命令结果；审校后终态复测结果见 §9（`C1-C8-final.log`）。

| 命令 | 退出码 | 实际输出摘要 | 证据（`C1-C7-raw.log`） |
|---|---:|---|---|
| `bash /tmp/iter3_qa_req.sh`（REQ §5.1 bash 块原样，286 行，sha256 `ea612c00…`） | 1 | `AC1 PASS` … `AC7 PASS`；`AC8 FAIL rules=38 review=0 compliance=0`（3 条待审校 ERR） | L10–L23 |
| C1–C7 逐段 `bash /tmp/iter3_Cn.sh` | 0（各段） | `ACn PASS`、无 `ERR` 行 | L25–L58 |
| C8 逐段 `bash /tmp/iter3_C8.sh` | 1 | `AC8 FAIL rules=38 review=0 compliance=0`（3 条待审校 ERR） | L60–L66 |
| `python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` | 0 | `validate_rules: OK rules=38 verified=36 citations=148 hits=148 terms=22 mode=all` | L71–L74 |
| `python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR" --all` | 0 | 同上 | L76–L79 |
| `python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR" --rules-only` | 0 | `OK rules=38 verified=36 citations=148 hits=148 terms=0 mode=rules-only` | L81–L84 |
| `python3 scripts/validate_rules.py --help` | 0 | 含 `--corpus`/`--rules-dir`/`--manifest`/`--terminology`/`--report`/`--rules-only`/`--all` | L86–L108 |
| 负例 N1（临时规则库改坏 `AF-1` citation#0 quote，`--rules-dir <tmp> --rules-only`） | 1 | `ERROR: AF-1 citation#0: quote 未命中源文件…`；`FAILED (1 error(s)); mode=rules-only` | L110–L115 |
| 负例 N2（`env -u XINSHEN_CORPUS_DIR python3 scripts/validate_rules.py`） | 1 | `ERROR: 未提供语料目录（--corpus 或环境变量 XINSHEN_CORPUS_DIR）` | L117–L120 |
| 负例 N3（`--corpus /tmp/iter3_does_not_exist_dir`） | 1 | `ERROR: 语料目录不存在: /tmp/iter3_does_not_exist_dir` | L122–L125 |
| `python3 -m pytest tests/test_rules_knowledge.py -q` | 0 | `13 passed, 1 warning in 0.13s` | L127–L140 |
| `python3 -m pytest -q` | 0 | `98 passed, 1 warning in 4.42s` | L142–L156 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` | 0 | `98 passed, 1 warning in 4.39s` | L158–L172 |
| `env -u XINSHEN_CORPUS_DIR python3 -m pytest tests/test_rules_knowledge.py -q` | 0 | `13 passed, 1 warning in 0.12s` | L174–L187 |
| `python3 /tmp/iter3_stats.py`（QA 独立统计） | 0 | 见 §1 第 5 条与 §5 人工核对项 | L189–L219 |

## 5. 人工核对项记录

| 项 | 核对人 / 日期 | 方法 | 结论 | 证据 |
|---|---|---|---|---|
| REQ §5.1 代码块提取 | `qa-iter3` / 2026-12-29 | 正则提取 §5.1 的 ` ```bash ` 块到 `/tmp/iter3_qa_req.sh`，核对唯一 1 块、286 行、含 C1–C8 八个标记，sha256 `ea612c00e075a1e26d19482791dd9de36a3ec5fb833433e1ba44d6c85557f9a0` | 一致，原样执行 | 计划 §2；日志 L10 |
| AC1 交付物与行数 | `qa-iter3` / 2026-12-29 | `ls -la` + 行数统计 | 8 文件齐备；72/146/157/474/96 行 | 本报告 §3 AC1；EXTRA-STATS L189–L219 |
| AC2 checklist 分区边界 | `qa-iter3` / 2026-12-29 | 定位 `## 未核实（不用于判定）` 标题行，检查之前可判定区不含 AF-6/REVIEW-2 | 边界 L58；`AF-6_in_zone=False`、`REVIEW-2_in_zone=False`；AF-6 在 L62、REVIEW-2 在 `risk-and-review.md` L104/L156 标「不用于判定」 | EXTRA-STATS L189–L219；grep 复核 |
| AC2/AC4 不造加权总分声明 | `qa-iter3` / 2026-12-29 | grep `加权总分` | L8「本检查表**不造加权总分**」、L71「不输出加权总分」；C2 正则通过 | C2 L32；checklist |
| AC3 引文与状态实测 | `qa-iter3` / 2026-12-29 | `EXTRA-STATS` 从 rubric JSON 独立重算 | citations 148、hits 148、max_len 68、chars 3655、verified 36、unverified 1（REVIEW-2）、conflict 1（AF-6）、strength 17/16/5、`decision_eligible` false 2、`quote_outdated=true` 0 | EXTRA-STATS L189–L219 |
| AC5 报告统计一致性 | `qa-iter3` / 2026-12-29 | `EXTRA-STATS` 逐键对照报告唯一 ```json 块与实测 | 11 项 `report_stats_match` 全 True；`report_json_blocks=1`；`old_draft_quotes_unusable=27 ∈ [0,27]` | EXTRA-STATS L189–L219 |
| AC5 旧稿引语计数 | `qa-iter3` / 2026-12-29 | 在 13 份课本 md 中统计 `^>\s*["“]` 行数 | 27（01 章 3、03 章 1、06 章 1、08 章 3、10 章 2、11 章 17），与报告一致 | EXTRA-STATS L189–L219 |
| AC6 术语 list 与来源分布 | `qa-iter3` / 2026-12-29 | 解析 terminology.md 全部 `###` 小节 | 22 术语（含 13 必选）；37 citation（textbook 20 / notion_page 11 / video_transcript 5 / discord_dedup 1）；最大 47、合计 793 | EXTRA-STATS L189–L219 |
| AC7 无 env 口径 | `qa-iter3` / 2026-12-29 | `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` 与 `tests/test_rules_knowledge.py` | 98 passed / 13 passed，exit 0 | EXTRA-P3/P4 L158–L187 |
| AC8 审校文件状态 | `qa-iter3` / 2026-12-29 | `ls docs/reviews/` 与 C8 首跑；终态复测核对 | 首跑时两份审校文件尚未出具 → pending，不代签；审校后终态复测已落盘（156 / 171 行，驳回=0）→ `AC8 PASS` | C8 L60–L66；`C1-C8-final.log` L57–L60；§9 |

## 6. 失败项清单

- **C1–C8：无失败项**（终态复测 8/8 通过，均 `ACn PASS`、无 `ERR` 行、退出码 0）。
- **C8 首跑 pending 已解除**：首跑仅缺两份审校文件（3 条 ERR，非构建缺陷）；审校出具后终态复测 `AC8 PASS rules=38 review=156 compliance=171`（exit 0），见 §9。
- 需构建修复项：**无**。
- 观察项（非失败，不影响判定）：
  1. Iteration 3 交付物当前为工作区未提交改动（HEAD 为 Iteration 2 合并提交）；C4 合规扫描按磁盘目录执行（56 文件、0 违规），不依赖提交状态。提交后需按同一 C4/C8 命令复跑。
  2. `pytest` 输出 1 条 warning，来自环境第三方 anyio 插件（`PytestRemovedIn10Warning`），非项目代码问题。
  3. 报告 `old_draft_quotes_unusable=27`（27 条旧稿引语全部不可用）在 REQ 允许区间 [0,27] 内；其语义正确性属领域审校复核范围，QA 仅核对计数与统计一致性。
  4. 负例 N1 改坏的是 `AF-1` citation#0 的 quote（真实规则的引文），故触发的是回查失败而非 schema 失败，符合 C7 负例设计。
- 复测记录：见 §9。

## 7. 未覆盖项与限制说明

1. **审校与 Leader 终验未由 QA 代签**：领域审校 `domain-review-iter3`、引用/合规审校 `compliance-review-iter3` 与 Leader `team-lead` 的逐条终验属其他角色职责；本报告仅代表 QA 独立执行 REQ §5.1 的结果。首跑时 `docs/reviews/` 尚无 Iteration 3 审校报告（C8 pending 唯一原因）；终态复测时两份审校已落盘（`rule-review-v0.md` 156 行、`ITER-20261229-03-rules-v0-compliance-review.md` 171 行），QA 仅按 C8 口令核对文件存在/行数/关键词/驳回=0，不代签其内容结论。
2. **提交后 C4 复扫**：执行时本迭代交付物未纳入 `git ls-files`；C4 按磁盘扫描 56 文件 0 违规，提交后需按同一 C4/C8 命令复跑确认。
3. **人工核对项**：旧稿 27 条计数、checklist 分区边界、术语 13 必含与同义互指、报告统计一致性由 QA 独立核对；claim/引用/三态/强度/分档/旧稿引语/体系边界的权威判定由领域审校复核，引用回查与隐私/合规由合规审校复核。
4. **语料只读**：QA 未写入 `$XINSHEN_CORPUS_DIR`；全部命令只读（校验脚本声明只读、不写文件；负例仅写 `/tmp` 临时目录并清理）；如发现语料被写入，立即中止并上报 Leader（REQ §6）。
5. **环境路径**：测试计划/报告不含本机绝对路径；原始日志按实保留命令输出（含 `/tmp` 临时目录路径与 pytest 第三方插件路径），报告引用时仅取计数/哈希。
6. **QA 产物影响**：QA 在 `docs/testing/` 写入计划/报告/日志不在 C4/C8 的扫描范围（`docs/testing/` 不在 `dels` 扫描目录），写后复跑确认结果一致。
7. **范围外**：未评价 Iteration 4–8 内容（正式检索器/引用校验器、规则引擎、教学与 Skill 等）。

## 8. 总结论

- **QA 独立检查结论（终态复测）：AC1–AC8 全部通过（8/8）。** 终态复测整块 C1–C8 均 `PASS`、退出码 0、无 `ERR` 行：`AC1 PASS rules=38`、`AC2 PASS rules=38 ids=38`、`AC3 PASS citations=148 hits=148 max_len=68 chars=3655 verified=36/38`、`AC4 PASS scanned=56 violations=0`、`AC5 PASS rules=38 old_checked=27 ineligible=2`、`AC6 PASS terms=22 citations=37 hits=37 max_len=47`、`AC7 PASS new_passed=13 total_passed=98`、`AC8 PASS rules=38 review=156 compliance=171`。阈值计数全部满足：`rules=38`（AF 7 / LQ 7 / TIER 3 / IFVG 5 / CISD 5 / RISK 6 / REVIEW 5）、`verified=36/38 ≥ 20`、`citations=148 ≥ 30`、`hits=148/148`、`max_len=68 ≤ 120`、`de_mismatch=0`、`public_quote_total_chars=4448 ≤ 12000`、`terms=22 ≥ 15`、`terminology hits=37/37`、`old_draft_quotes_checked=27`、`compliance_violations=0`（scanned=56）、`new_passed=13 ≥ 8`、`total_passed=98 ≥ 93`、无 env 口径 98 passed；审校 `rule-review-v0.md` 156 行、compliance review 171 行（驳回=0）。`python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` / `--all` exit 0；负例 exit 1。无失败项、无需构建修复项。
- 首跑记录：AC1–AC7 通过（7/7），AC8 pending（仅因两份审校文件尚未出具）；审校出具后的终态复测已转为 AC1–AC8 全部通过（8/8），见 §9。
- 遗留事项（不影响 QA 逐条结论，供 Leader 推进验收）：(a) 交付物提交后复跑 C4/C8 追踪文件扫描；(b) Leader 按 REQ v1.0 逐条终验并写入 `docs/iterations/ITER-20261229-03-rules-v0.md`。

## 9. 审校后终态复测

- **触发**：Leader 通知两份审校已落盘——`docs/reviews/rule-review-v0.md`（`domain-review-iter3`，156 行；含「通过」；汇总 `通过：38；驳回：0；阻塞项：0`）与 `docs/reviews/ITER-20261229-03-rules-v0-compliance-review.md`（`compliance-review-iter3`，171 行；`最终结论：通过`；`驳回：0`）。QA 仅按 C8 机检口径核对文件存在/行数/关键词/驳回=0，不代签审校内容结论。
- **环境与时间**：2026-12-29 03:02–03:04（UTC+8，`FINAL-STATUS` 时间 `2026-12-29T03:03:46+08:00`）；仓库根、分支 `iter/ITER-20261229-03-rules-v0`、HEAD `b68beebdc608b8b9fd03da7d260a82be71fdad64`；Python 3.12.3、pytest 9.2.0；`$XINSHEN_CORPUS_DIR` 只读导出；REQ §5.1 块未变（286 行，sha256 `ea612c00e075a1e26d19482791dd9de36a3ec5fb833433e1ba44d6c85557f9a0`）；被测交付物 mtime 与首跑一致（02:38–02:51），未变更。
- **原始日志**：`docs/testing/ITER-20261229-03-rules-v0-raw/C1-C8-final.log`（173 行、8,707 字节；含 FULL-BLOCK、C1–C8 逐段、EXTRA、EXTRA-STATS、FINAL-STATUS；不含语料根本机绝对路径）。
- **FULL-BLOCK（REQ §5.1 整块原样执行，L10–L20，exit 0）**：`AC1 PASS rules=38 counts={'AF': 7, 'LQ': 7, 'TIER': 3, 'IFVG': 5, 'CISD': 5, 'RISK': 6, 'REVIEW': 5}`；`AC2 PASS rules=38 ids=38`；`AC3 PASS citations=148 hits=148 max_len=68 chars=3655 verified=36/38`；`AC4 PASS scanned=56 violations=0`；`AC5 PASS rules=38 old_checked=27 ineligible=2`；`AC6 PASS terms=22 citations=37 hits=37 max_len=47`；`AC7 PASS new_passed=13 total_passed=98`；`AC8 PASS rules=38 review=156 compliance=171`；无 `ERR` 行。
- **逐段 C1–C8（L22–L60）**：

| 段 | 结论 | 输出摘要 | 退出码 | 日志行 |
|---|---|---|---:|---|
| C1 | PASS | `AC1 PASS rules=38 counts={'AF': 7, 'LQ': 7, 'TIER': 3, 'IFVG': 5, 'CISD': 5, 'RISK': 6, 'REVIEW': 5}` | 0 | L22–L25 |
| C2 | PASS | `AC2 PASS rules=38 ids=38` | 0 | L27–L30 |
| C3 | PASS | `AC3 PASS citations=148 hits=148 max_len=68 chars=3655 verified=36/38` | 0 | L32–L35 |
| C4 | PASS | `AC4 PASS scanned=56 violations=0` | 0 | L37–L40 |
| C5 | PASS | `AC5 PASS rules=38 old_checked=27 ineligible=2` | 0 | L42–L45 |
| C6 | PASS | `AC6 PASS terms=22 citations=37 hits=37 max_len=47` | 0 | L47–L50 |
| C7 | PASS | `AC7 PASS new_passed=13 total_passed=98` | 0 | L52–L55 |
| C8 | PASS | `AC8 PASS rules=38 review=156 compliance=171` | 0 | L57–L60 |

- **独立补充（EXTRA，L62–L151）**：
  - `python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"` → `OK rules=38 verified=36 citations=148 hits=148 terms=22 mode=all`，exit 0（L64–L67）；
  - `--all` → 同上，exit 0（L69–L72）；
  - `python3 -m pytest tests/test_rules_knowledge.py -q` → `13 passed, 1 warning in 0.14s`，exit 0（L74–L87）；
  - `python3 -m pytest -q` → `98 passed, 1 warning in 4.30s`，exit 0（L89–L103）；
  - `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q` → `98 passed, 1 warning in 4.33s`，exit 0（L105–L119）；
  - `EXTRA-STATS`（L121–L151）：rules 38、verified 36 / unverified 1 / conflict 1、strength 17/16/5、citations 148（命中 148、max 68、chars 3655）、terms 22（37 条、max 47、793 字符）、`public_quote_total_chars=4448`、报告统计 11 项一致、旧稿引语 27；与首跑完全一致。
- **审校文件核对（C8 口径）**：`docs/reviews/rule-review-v0.md` 156 行（含「通过」、最终「驳回：0」、38 个 rule_id 逐条含「通过」）；`docs/reviews/ITER-20261229-03-rules-v0-compliance-review.md` 171 行（≥20、含「通过」、「驳回：0」）。
- **复测结论：AC1–AC8 全部通过（8/8）**；首跑 pending 的 AC8 已转为通过；全量数字与首跑一致，无 `ERR` 行、无失败项。QA 仅写入 `docs/testing/`（测试报告本节与 `C1-C8-final.log`），未修改实现/知识资产/审校文件，未执行 Git 写操作，未写入语料。

### 9.1 首跑写后 sanity 复核（`POSTWRITE`，`C1-C7-raw.log` L221–L244，2026-12-29）

- 在测试计划、测试报告与首跑原始日志写入 `docs/testing/` 后运行 `bash /tmp/iter3_C1.sh` → `AC1 PASS rules=38 counts={'AF': 7, 'LQ': 7, 'TIER': 3, 'IFVG': 5, 'CISD': 5, 'RISK': 6, 'REVIEW': 5}`（exit 0）；`bash /tmp/iter3_C4.sh` → `AC4 PASS scanned=56 violations=0`（exit 0）；`git status --porcelain` 10 项（原 7 项 + `docs/testing/` 3 项 QA 产物）；QA 产物不在 C4/C8 扫描范围，结果与首跑一致。
