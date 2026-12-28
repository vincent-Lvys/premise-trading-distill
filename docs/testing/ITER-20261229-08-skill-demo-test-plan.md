# ITER-20261229-08 测试计划：Skill 封装 + 端到端 demo（`qa-iter8` 独立测试）

## 1. 测试元信息

- 迭代：`ITER-20261229-08-skill-demo`（分支 `iter/ITER-20261229-08-skill-demo`，基于 main `1b34f3c`）。
- 冻结需求：`docs/requirements/REQ-20261229-08-skill-demo.md` **v1.3**，1994 行，sha256 `f8449af2789f66537a0d9610ac3e4d80997631ac2e0740d5349e972ad7598f73`。
- 检查块：REQ 中唯一 `bash` 代码块（447–1970 行围栏，块体 1522 行），由 QA 用 Python 独立提取到 `/tmp/iter8_req_qa.sh`；预期 sha256 `7b1019a5a2670046a58766476238b4f086cfa29f4929c2a021b681685562d862`，`bash -n` 退出 0。
- 测试角色：`qa-iter8`（非构建角色；不写实现、不改交付物、不做 Git 写操作，只写 `docs/testing/ITER-20261229-08-skill-demo-*` 与 `/tmp`）。
- 判定依据：REQ §5 冻结 AC 表（AC1–AC9）、§5.1 检查块 C1–C9、§6 验收方法与审校报告机检口径。

## 2. 测试环境（执行时实测记录）

- 操作系统：Linux（WSL2）；Python 3.12.3；pytest 9.2.0；PyYAML 6.0.1；git 2.43.0。
- `make`：本机**不可用**（`command -v make` 为空）→ 按 REQ §4.7.1 / §6 口径，C5 以解析 `Makefile` 的 `demo` recipe 并用 `sh -c` 等价执行；如环境有 `make` 则同时走真实 `make demo`。
- `XINSHEN_CORPUS_DIR`：默认**未设置**（`env -u XINSHEN_CORPUS_DIR` 执行检查块）；另以 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 做 hostile env 验证（C7 与 EXTRA E2）；可选只读回源（EXTRA E9）单独记录，不向日志/报告写出本机路径。
- 首次运行时点：21 个新交付物已落盘，QA 计划/报告/raw 与两份审校报告尚未落盘 → 预期 C1–C8 PASS、C9 FAIL（缺 QA 报告与两份审校报告），照实落盘为 `C1-C9-first.log`。

## 3. 证据文件（全部位于 `docs/testing/`）

| 证据 | 路径 | 说明 |
|---|---|---|
| 测试计划 | `docs/testing/ITER-20261229-08-skill-demo-test-plan.md` | 本文件（≥20 行，含 `AC1`） |
| 测试报告 | `docs/testing/ITER-20261229-08-skill-demo-test-report.md` | 终态报告（≥20 行，含 `通过` 与 `AC1`…`AC9`） |
| 首跑日志 | `docs/testing/ITER-20261229-08-skill-demo-raw/C1-C9-first.log` | 交付物落盘后、报告/审校前首次执行 C1–C9 |
| 首跑补充 | `docs/testing/ITER-20261229-08-skill-demo-raw/EXTRA-first.log` | 独立补充验证 E1–E13（首跑时点） |
| 终态日志 | `docs/testing/ITER-20261229-08-skill-demo-raw/C1-C9-final.log` | 报告与两份审校报告落盘后终态复跑 |
| 审校后日志 | `docs/testing/ITER-20261229-08-skill-demo-raw/C1-C9-final-after-review.log` | 报告定稿后的最终 C1–C9 复跑；日志首部记录当次 QA 计划/报告与两份审校报告的行数 + sha256，保证 mtime 晚于全部证据文件 |
| 终态补充 | `docs/testing/ITER-20261229-08-skill-demo-raw/EXTRA-final.log` | 终态时点的 E1–E13 复跑（含 E9 可选只读回源） |
| 单列 C9 | `docs/testing/ITER-20261229-08-skill-demo-raw/C9-final.log`（可选） | 如需要，单独记录 C9 证据检查输出 |

## 4. 测试策略与顺序

1. **独立抽取**：QA 自行从 v1.3 REQ 提取唯一 bash 检查块（不复用他人 `/tmp` 文件），核对行数/sha256、`bash -n`。
2. **首跑（First）**：在仓库根执行 `env -u XINSHEN_CORPUS_DIR bash /tmp/iter8_req_qa.sh > C1-C9-first.log 2>&1`；预期 C1–C8 PASS、C9 FAIL（证据未落盘属预期）；同时执行 EXTRA E1–E13（`EXTRA-first.log`）。
3. **阻塞缺陷处理**：若任一 C 或 E 暴露阻塞缺陷，立即 `SendMessage` 回报 team-lead（复现、期望、实际、根因），不自行改交付物；等待修复后重跑。
4. **审校等待**：等待 `domain-review-iter8` 与 `compliance-review-iter8` 落盘 `docs/reviews/ITER-20261229-08-skill-demo-{domain,compliance}-review.md` 并确认终态为「通过；驳回：0」。
5. **终态复跑（Final）**：写测试报告后运行完整检查块落盘 `C1-C9-final.log`；报告定稿后再运行一次落盘 `C1-C9-final-after-review.log`（首部含各证据文件行数 + sha256），使最后一次 C1–C9 日志 mtime 晚于全部证据文件；任何失败如实记录，不把失败写成通过。

## 5. AC1–AC9 独立测试项、方法、阈值与证据

| AC | 测试项 | 独立方法 | 阈值 | 证据 |
|---|---|---|---|---|
| **AC1** 交付物 / 路径卫生 / 依赖 / CLI `--help` | 21 个交付物存在且在待提交集合（`git ls-files --cached --others --exclude-standard` ∪ `git ls-files`）；`skills/premise-trading/` 精确 7 文件、无 `__pycache__`；6 个新 Python 文件 AST 仅标准库 + `premise_distill`、无禁用模块；6 个 CLI `--help` 退出 0 且含冻结 flags；`pyproject.toml` 仍 `dependencies = []`、`ci.yml` 仍 `python -m pip install pytest PyYAML` 且 `pytest -q`；待提交集合 0 路径违规 | 检查块 C1（Python 独立复核）+ EXTRA E10 同口径重扫（路径/includes `@`/token 片段/个人交割单/邮箱/凭据 + `data/index.sqlite` 未跟踪） | 21 文件齐备；skill 目录 7 文件；AST 0 违规；6×`--help` 退出 0；pending 0 违规 | `C1-C9-first.log` C1 段；`EXTRA-first.log` E10；`C1-C9-final.log` |
| **AC2** SKILL.md 契约 / references / 触发矩阵 / `validate_skill.py` | SKILL.md 行数 80–500；frontmatter 恰 2 行、`name: premise-trading`、`description` 为 §4.2.1 冻结 212 字符文本逐字节一致、17 个触发/边界子串；9 个 H2 精确按序、67 个正文关键词、3 个三级场景标题与各节关键词、4 个二级节关键词；触发矩阵表头 + S1..R3 6 行冻结子串；SKILL.md 中相对引用全部存在且覆盖 3 references + 3 scripts；3 份 references ≥40 行、H2 精确、关键词齐全；`validate_skill.py` 文本/`--json` 输出与变异副本（缺 H2 / 改 name / 改 description / 缺引用 / 注入禁用词 / 坏矩阵） | 检查块 C2 + EXTRA E4（`--help`、文本/JSON、变异副本退出 1 与 `[FAIL] <id>`） | 9 H2；67 关键词；矩阵 6 行；引用 6/6 存在；`SKILL_VALIDATION PASS checks=11`；JSON 4 键、`passed=11`、`failed=0` | `C1-C9-first.log` C2 段；`EXTRA-first.log` E4/E11；`skills/premise-trading/` |
| **AC3** Skill 转发脚本（薄封装、无网络、仅标准库、三场景、错误/降级） | 3 个脚本存在、AST 仅标准库 + `premise_distill`、`--help` 退出 0 含 §4.4 全部 flags；`run_entry_review.py` / `run_history_review.py` 对 `examples/synthetic-ledger.csv` 的 `--out-md` 输出与直接 CLI 逐字节一致且 stdout 一致；`run_teach.py` 对 TQ-02 `--format md --no-corpus` 逐字节一致；S3/R1/R2/R3 样例问题路由与输出字段；错误转发（`file_not_found`、`bad_period`）；`--repo-root` 无效、仓库外独立副本、`PREMISE_TRADING_REPO` 指向仓库三种降级/解析 | 检查块 C3 + EXTRA E5（逐字节等价、错误转发、三种 `repo_root` 场景复跑） | 3 场景等价 3/3 逐字节；R1/R2/R3 路由 4/4；错误转发 2/2；降级 3/3 | `C1-C9-first.log` C3 段；`EXTRA-first.log` E5 |
| **AC4** `scripts/install_skill.py`（幂等/冲突/force/dry-run/不越界/不回显 home） | tmp 目标全新安装 `INSTALLED` + 7 文件树逐字节等于源；二次运行 `UNCHANGED` 且树不变；篡改后无 `--force` → `target_conflict` 退出 2 且不改动；`--dry-run` 不写盘（`would_install`/`would_replace`/冲突退出 2）；`--force` 仅替换 `premise-trading/` 且保留同级 `other-skill/`；`--json` 5 键、`files=7`、`action` 正确；缺 `--target` → `missing_target`；目标为文件/仓库内/符号链接 → `bad_target`；`HOME` 设为 tmp 时输出 `~/.claude/skills/premise-trading` 且无 home 绝对路径；仓库前后 `git status`/`skills/` 树不变 | 检查块 C4 + EXTRA E6（独立 tmp 全场景 + 确认仓库无改动） | 9 组场景全部命中；0 repo 写入；home 回显 0 | `C1-C9-first.log` C4 段；`EXTRA-first.log` E6 |
| **AC5** `make demo` 无原始语料端到端 / 5 产物 / 引用与拒答 / 确定性 / 与入库一致 | `Makefile` 存在、TAB recipe、`DEMO_OUT ?= examples/demo`、4 目标、冻结 recipe；无 `XINSHEN_CORPUS_DIR` 下 `sh -c` 执行 `demo` recipe 到两个 tmp 目录，stdout 含 `DEMO_OK out_dir=` 与 5 行 `DEMO file=`、恰 5 文件且与入库 `examples/demo/` 三方逐字节一致；5 个入库文件满足 §4.7.3 全部内容契约（行数、子串、`| 引用 |`、≥38 引用计数行、≥11 `XS-` 行、≥12 `XS-` 行、拒答/分列示例子串、免责声明）；无 `2026-`、无本机路径、无 `/tmp/`、禁用词 0、体系隔离 0；`demo.py --check` 退出 0；`--out-dir <repo>`/`<repo>/src/x` → `bad_out_dir`；`--check --out-dir` → `bad_argument`；缺 ledger → `demo_failed`；demo 前后 `git status --porcelain` 与 `data/` 文件集合不变 | 检查块 C5 + EXTRA E7（无 env 与 hostile env 端到端、三方逐字节、错误路径、仓库前后快照） | 5/5 产物与入库逐字节一致；3 报告引用判定 3/3；拒答 1 + 分列 1；两跑一致；0 repo 写入 | `C1-C9-first.log` C5 段；`EXTRA-first.log` E7/E12 |
| **AC6** `examples/synthetic-ledger.csv` 合成性与 schema / 报告无运行时时间戳与路径 | CSV 表头 11 列、恰 5 行 `SYN-DEMO-0001..0005`、全部 2030 年、symbol 正则、side、quantity、价格、`notes` 含 synthetic、无敏感列/邮箱/本机路径、`SYN-DEMO-0004` 缺止损唯一；`parse_ledger` 计数/`open_positions=[]`/缺止损 `r_multiple is None`/`fees=12.60`/`net_pnl_usd=1817.4`；`review_entry` L0 38 findings、pass/fail=0、引用 100% 为 rubric 既有四字段成员；`review_history` 期间过滤 matched=3/total=5、5 条 `unknown`、`did_wrong` 含 SYN-DEMO-0004、`review_questions=8`/`unverifiable=9`/`next_checklist=17`、引用 100% 为 rubric 既有成员；`tutor` TQ-02 `answer/teach_option_levels/partial`、`validate_answer` valid、`unsupported=true` + `素材未覆盖`、citations 非空；渲染无 `2026-`/无本机路径/禁用词 0 | 检查块 C6 + EXTRA E9（直接 API 复算全部字段、5 个 demo 文件与直接 API 渲染逐字节一致、可选只读 `CitationValidator` 回源统计） | 5 行 schema 全合规；引用 100% 为 rubric 既有成员；覆盖/过滤/缺止损期望 100% | `C1-C9-first.log` C6 段；`EXTRA-first.log` E9 |
| **AC7** 测试与回归 | `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed ≥539、0 skipped；原有 16 个测试文件 passed ≥489、0 skipped；`tests/test_skill_packaging.py` ≥30、0 skipped；`tests/test_demo.py` ≥20、0 skipped；hostile env 下两个新测试文件合计 ≥50、0 skipped；两测试文件含 §4.9 冻结字面量（42 + 35）与 `确定性|determinis`；无 `pytest.skip`/`mark.skip`；不读真实语料/索引、不写仓库 | 检查块 C7 + EXTRA E1（全量 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` 复跑，预期 584 passed）/ E2（hostile env 两新文件合计 ≥50）/ E3（`evals/run_all.py --suite schema` 回归） | `total_passed ≥ 539`；`orig_passed ≥ 489`；`packaging ≥ 30`；`demo ≥ 20`；hostile ≥ 50；0 skipped | `C1-C9-first.log` C7 段；`EXTRA-first.log` E1/E2/E3 |
| **AC8** 文档 / 合规扫描 / 体系隔离 / 新交付物禁用词零字面量 | `docs/usage/skill.md` ≥40 行、10 个 H2 精确按序、42 个关键词；`docs/usage/demo.md` ≥40 行、9 个 H2 精确按序、41 个关键词；公开合规扫描（§4.11 全部目录 + `Makefile`）0 违规（本机路径/邮箱/凭据/`xsec_token`、8 个方向词全局零容忍、9 个收益承诺词既有文件按标记词豁免）；新建 21 交付物 9+8 禁用词零字面量、无本机路径/邮箱/凭据、无 `XinShenTrades`、无原始语料标识；体系隔离 `Keyshotvv|温温` 标记规则 0 违规；5 个 demo 产物与两份 usage 文档含「仅供学习研究」「不构成投资建议」 | 检查块 C8 + EXTRA E11（独立解析 H2/关键词计数、21 文件禁用词、体系隔离、本机路径/邮箱/凭据/运行时日期、扫描范围计数）+ E13（QA 自身证据自检） | `violations=0`；H2/关键词齐备；新文件禁用词字面量 0；体系隔离 0 | `C1-C9-first.log` C8 段；`EXTRA-first.log` E11/E13；`docs/usage/skill.md`、`docs/usage/demo.md` |
| **AC9** QA 与审校证据 | QA 计划 ≥20 行且含 `AC1`；QA 报告 ≥20 行、含 `通过` 与 `AC1`…`AC9`；raw 目录 ≥1 文件；领域审校报告 ≥20 行、最终结论段（归一化后）含 `通过`、不含 `不通过`、含 `驳回：0`，全文无 `最终结论：不通过`、无非零 `驳回：N`，含 `素材未覆盖`/`unknown`/`A+`/`拒答`/`separate_sources`/`进场`/`复盘`/`教学`/`不构成投资建议`/`引用`/`demo`；合规审校报告 ≥20 行、同一最终结论判定、含 `引用`/`合规`/`禁用词` 与 `XINSHEN_CORPUS_DIR`/`CitationValidator` 之一；4 个证据文件 + raw 文件 + 21 交付物在待提交集合 | 检查块 C9（QA 报告与审校落盘后终态复跑）；QA 另在报告定稿后复跑 `C1-C9-final-after-review.log` 并记录各证据行数/sha256 | `violations=0`；QA/审校证据齐备；最终结论=通过/驳回 0；证据未落盘即 FAIL | `C1-C9-final.log` C9 段；`C1-C9-final-after-review.log`；`docs/reviews/ITER-20261229-08-skill-demo-{domain,compliance}-review.md` |

## 6. 独立补充验证（EXTRA，E1–E13）

- **E1** 全量 pytest：`env -u XINSHEN_CORPUS_DIR PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=src python3 -m pytest -q -p no:cacheprovider`；断言退出 0、0 skipped、passed ≥539（预期 584）。
- **E2** hostile env：`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下 `tests/test_skill_packaging.py` + `tests/test_demo.py` 合计 passed ≥50、0 skipped、退出 0。
- **E3** 回归：`python3 evals/run_all.py --suite schema` 退出 0。
- **E4** 六个新 CLI `--help` 退出 0 且含冻结 flags；`scripts/validate_skill.py` 文本/`--json` 输出与变异副本（缺 H2 / 改 name / 改 description / 缺引用 / 注入禁用词 / 坏矩阵 → 退出 1 且 `[FAIL] <id>`）。
- **E5** 3 个转发脚本对 `examples/synthetic-ledger.csv` / TQ-02 / S3/R1/R2/R3 样例问题与直接 CLI 逐字节一致；错误转发（`file_not_found`、`bad_period`）；`repo_root_not_found` 降级三场景（显式无效 `--repo-root`、仓库外独立副本、`PREMISE_TRADING_REPO` 指向仓库成功）。
- **E6** `scripts/install_skill.py` 在 tmp 目标的全场景（INSTALLED/UNCHANGED/target_conflict/`--force` 仅替换本 skill/`--dry-run`/`--json`/missing_target/bad_target 含仓库内与符号链接/HOME 缩写展示）；确认仓库无改动。
- **E7** `scripts/demo.py` 无原始语料端到端（`env -u XINSHEN_CORPUS_DIR` 与 hostile env）：`--out-dir <tmp>` 两跑 + 入库 `examples/demo/` 三方逐字节一致、`--check`、`DEMO_OK`/`DEMO_CHECK PASS`、错误路径（`bad_out_dir`/`bad_argument`/`demo_failed`/`repo_root_not_found`）；运行前后 `git status --porcelain` 与仓库 `data/` 文件集合不变。
- **E8** SKILL.md 触发矩阵 S3/R1/R2/R3 样例问题经 `premise_distill.tutor.answer_question(..., corpus_dir="")` 路由与期望一致；S1/S2 由矩阵 + 脚本转发验证。
- **E9** 引文/报告检查：`parse_ledger`（`rows_total=rows_kept=5`、`duplicates_removed=0`、`open_positions=[]`、`SYN-DEMO-0004.stop_price/r_multiple is None`、`fees=12.60`、`net_pnl_usd=1817.4`）；`review_entry`（38 findings，引用全部为 rubric 既有四字段成员）；`review_history`（3 笔，引用全部为 rubric 既有成员）；`tutor` TQ-02；5 个 `examples/demo/*.md` 与直接 API 渲染逐字节一致；若只读语料可用则用 `CitationValidator` 独立回源校验 demo 报告中全部 citation 实例并统计 valid/ok 比例（不写出本机路径）。
- **E10** CI 同口径扫描：对 `git ls-files --cached --others --exclude-standard` ∪ `git ls-files` 做路径/includes `@`/token 片段/个人交割单模式（仅 `tests/synthetic` 豁免）/邮箱/凭据扫描，0 问题；确认 `data/index.sqlite` 未被跟踪/不在待提交集合。
- **E11** 文档与合规：`docs/usage/skill.md`（≥40 行、10 H2、42 关键词）、`docs/usage/demo.md`（≥40 行、9 H2、41 关键词）、21 个新交付物 9+8 禁用词零字面量、体系隔离 0 违规、无本机路径/邮箱/凭据/`2026-` 运行时日期。
- **E12** 确定性：同一输入两次运行 SKILL 校验/转发/demo 输出逐字节一致；`examples/demo/*` 与 `scripts/demo.py --check` 一致。
- **E13** QA 自检：QA 报告与 raw 日志无本机挂载绝对路径字面量、无个人邮箱/凭据/禁用词字面量（需要提及语料根时用 `$XINSHEN_CORPUS_DIR` 占位）。

## 7. 执行步骤

1. `python3` 从 REQ 提取唯一 bash 块 → `/tmp/iter8_req_qa.sh`；核对 REQ 1994 行 / sha256、检查块 1522 行 / sha256、`bash -n` 退出 0。
2. 落盘本测试计划（首跑前）。
3. `cd <repo> && env -u XINSHEN_CORPUS_DIR bash /tmp/iter8_req_qa.sh > docs/testing/ITER-20261229-08-skill-demo-raw/C1-C9-first.log 2>&1`，记录退出码（预期 1，仅 AC9 FAIL）。
4. 运行 `/tmp` 下的 EXTRA 脚本，输出 `EXTRA-first.log`。
5. 若发现阻塞缺陷 → 回报 team-lead；否则等待两份审校报告落盘且均为最终通过态。
6. 写 `docs/testing/ITER-20261229-08-skill-demo-test-report.md`（如实记录首跑/终态、缺陷与观察项、最终判定）。
7. 终态复跑检查块 → `C1-C9-final.log`；待报告定稿后再跑一次 → `C1-C9-final-after-review.log`（首部记录 QA 计划/报告与两份审校报告行数 + sha256）。
8. 记录证据文件行数/字节/sha256/mtime，确认最后一次 C1–C9 日志 mtime 晚于全部证据文件；回报 team-lead。

## 8. 约束与合规（对 QA 自身）

- 不做 Git 写操作（仅 `git status`/`git ls-files`/`git rev-parse` 只读）。
- 只写 `docs/testing/ITER-20261229-08-skill-demo-*` 与 `/tmp` 临时文件；不改任何交付物/既有文件。
- 不联网；不读/不改真实语料（语料仅在 E9 可选只读回源，由 `CitationValidator` 只读校验；日志/报告不写本机路径，统一用 `$XINSHEN_CORPUS_DIR` 占位）。
- QA 计划/报告/日志不写个人邮箱形状、凭据形状、9+8 禁用词字面量与本机挂载绝对路径。
- 单条 AC 全部子检查满足才判 PASS；任一项不满足如实判 FAIL，不把失败写成通过。
