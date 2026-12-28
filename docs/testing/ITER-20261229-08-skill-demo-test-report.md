# ITER-20261229-08 测试报告：Skill 封装 + 端到端 demo（`qa-iter8` 独立测试）

## 1. 概要

- 迭代：`ITER-20261229-08-skill-demo`（分支 `iter/ITER-20261229-08-skill-demo`，HEAD `1b34f3c`）。
- 冻结需求：`docs/requirements/REQ-20261229-08-skill-demo.md` **v1.3**，1994 行，sha256 `f8449af2789f66537a0d9610ac3e4d80997631ac2e0740d5349e972ad7598f73`（与预期一致）。
- 检查块：从 REQ 唯一 `bash` 代码块（围栏 447–1970 行）由 QA 用 Python 独立提取到 `/tmp/iter8_req_qa.sh`；块体 1522 行，sha256 `7b1019a5a2670046a58766476238b4f086cfa29f4929c2a021b681685562d862`（与预期一致），`bash -n` 退出 0。
- 测试角色：`qa-iter8`（非构建角色；不写实现、不改交付物、不做 Git 写操作；仅写 `docs/testing/ITER-20261229-08-skill-demo-*` 与 `/tmp`）。
- 测试计划：`docs/testing/ITER-20261229-08-skill-demo-test-plan.md`（86 行，sha256 `6c0790ff2d83e73f3cf767453bc84b7be1d94684a432458cee506b16b2b94f55`）。
- **最终判定：通过**（AC1–AC9 全部 PASS；阻塞缺陷 0 条；最终检查块 `ALL CHECKS PASS (AC1-AC9)`、`EXIT_CODE=0`，见 `C1-C9-final-after-review.log`）。

## 2. 测试环境（实测）

- Linux（WSL2）；Python 3.12.3；pytest 9.2.0；PyYAML 6.0.1；git 2.43.0。
- `make`：**不可用**（`command -v make` 为空）→ 按 REQ §4.7.1 / §6 口径，C5 以解析 `Makefile` 的 `demo` recipe + `sh -c`（注入 `DEMO_OUT`）等价执行；CI（ubuntu-latest）另走真实 `make demo`。
- `XINSHEN_CORPUS_DIR`：默认**未设置**（`env -u XINSHEN_CORPUS_DIR` 执行检查块与 EXTRA）；hostile env 使用 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`。
- 可选只读回源（E9）：本机既有语料根以只读方式经环境变量传入 `CitationValidator`（未写入任何日志/报告路径；manifest 109/109 来源可解析）；未修改、未写入真实语料。

## 3. 执行时间线（UTC / 本地）

1. 首跑前落盘测试计划；独立抽取并校验检查块（`bash -n` 退出 0）。
2. **首跑**（交付物已落盘，QA 报告/raw 与两份审校报告尚未落盘）：`env -u XINSHEN_CORPUS_DIR bash /tmp/iter8_req_qa.sh` → `C1-C9-first.log`，退出码 1；**C1–C8 PASS、AC9 FAIL（预期）**。
3. **EXTRA 首跑**：`EXTRA-first.log`，E1–E13 全部 PASS（13/13）。
4. 领域审校 `docs/reviews/ITER-20261229-08-skill-demo-domain-review.md` 落盘（103 行，最终结论：通过；驳回：0；sha256 `911445d177c7e32dcecdf6faa2c9bd7cc455c2e909480b51759e2d68c74a6bc6`）。
5. 引用/合规审校 `docs/reviews/ITER-20261229-08-skill-demo-compliance-review.md` 落盘（100 行，最终结论：通过；驳回：0；sha256 `8b340cd69bf06ef9feef5e746c8beab91f549a2c59781661283a5ea07a51d11a`）。
6. 本报告落盘 → 终态复跑检查块 `C1-C9-final.log` → `EXTRA-final.log` → 报告定稿后再跑 `C1-C9-final-after-review.log`（首部记录当次 QA 计划/报告与两份审校报告行数 + sha256；该文件 mtime 晚于全部证据文件）。

## 4. 证据文件

| 证据 | 路径 | 状态 |
|---|---|---|
| 测试计划 | `docs/testing/ITER-20261229-08-skill-demo-test-plan.md` | 86 行 |
| 首跑日志 | `docs/testing/ITER-20261229-08-skill-demo-raw/C1-C9-first.log` | C1–C8 PASS / AC9 FAIL（预期），EXIT_CODE=1 |
| 首跑补充 | `docs/testing/ITER-20261229-08-skill-demo-raw/EXTRA-first.log` | E1–E13 13/13 PASS |
| 终态日志 | `docs/testing/ITER-20261229-08-skill-demo-raw/C1-C9-final.log` | 终态完整检查块输出 |
| 终态补充 | `docs/testing/ITER-20261229-08-skill-demo-raw/EXTRA-final.log` | 终态补充验证（含报告落盘后的 E13） |
| 审校后日志 | `docs/testing/ITER-20261229-08-skill-demo-raw/C1-C9-final-after-review.log` | 最终 C1–C9；首部记录各证据行数 + sha256；mtime 最新 |
| 领域审校 | `docs/reviews/ITER-20261229-08-skill-demo-domain-review.md` | 103 行，通过；驳回：0 |
| 合规审校 | `docs/reviews/ITER-20261229-08-skill-demo-compliance-review.md` | 100 行，通过；驳回：0 |

### 终态复跑记录（报告落盘后追加）

- `C1-C9-final.log`：25 行，sha256 `ad6e521d4d3801bf360d336f0dfdc20cf19e7ea99ee1f58466082e495435c0da`，`ALL CHECKS PASS (AC1-AC9)`，`EXIT_CODE=0`。
- `EXTRA-final.log`：15 行，sha256 `d5f1c865dcb482fe2d858e4a65ffa12bfeeb3a9513de77958d4211864aaa5ec3`，E1–E13 13/13 PASS（E13 `report_present=True`、扫描 5 文件 0 违规；E10 待提交并集 252 文件 0 问题）。
- `C1-C9-final-after-review.log`：本报告定稿后的最终一次 C1–C9；首部记录 REQ、QA 计划、QA 报告、领域审校、合规审校的行数 + sha256；以该文件为准（mtime 晚于全部证据文件）。
- 首跑日志对照：`C1-C9-first.log` 31 行，sha256 `a15687cedd15643897fbf418ecc6a292433e4e51a34cf5b532260308429aa2d9`；`EXTRA-first.log` 15 行，sha256 `4e94832f4a15607254f202051f30ce19d01a9ff99cdee0dba64f3a6a505ab7fc`。

## 5. 首跑结果（如实记录）

`C1-C9-first.log`（`env -u XINSHEN_CORPUS_DIR bash /tmp/iter8_req_qa.sh`，EXIT_CODE=1）：

- AC1 PASS；AC2 PASS；AC3 PASS；AC4 PASS；AC5 PASS（无 `make`，按 recipe 等价执行）；AC6 PASS；AC7 PASS（全量 586 / 原有 489 / packaging 56 / demo 41 / hostile 97，0 skipped）；AC8 PASS（公开合规扫描 116 文件 0 违规）。
- **AC9 FAIL**（预期：QA 报告与两份审校报告尚未落盘）：`ERR AC9` 为缺 `test-report.md`、缺 domain/compliance 审校报告及三者不在待提交集合；首跑时点属预期失败，构成终态复跑的对照基线。

## 6. 逐条 AC 结果（终态）

| AC | 判定 | 关键实测数字 | 证据 |
|---|---|---|---|
| **AC1** 交付物 / 路径卫生 / 依赖 / CLI `--help` | **PASS** | 21/21 交付物存在且在待提交集合；`skills/premise-trading/` 精确 7 文件、无 `__pycache__`；6 个新 Python 文件 AST 仅标准库 + `premise_distill`（0 违规）；6 个 CLI `--help` 退出 0 且含冻结 flags；`pyproject.toml` 仍 `dependencies = []`、`ci.yml` 保持 `python -m pip install pytest PyYAML` 与 `pytest -q`；待提交集合路径 0 违规（E10：248 文件、0 问题；`data/` 0 项、`data/index.sqlite` 未跟踪） | `C1-C9-first.log` / `C1-C9-final*.log` C1 段；`EXTRA-*.log` E4/E10 |
| **AC2** SKILL.md 契约 / references / 触发矩阵 / `validate_skill.py` | **PASS** | `SKILL.md` 115 行；frontmatter 恰 2 行，`name: premise-trading`，`description` 与冻结 212 字符文本逐字节一致且含 17 个触发/边界子串；9 个 H2 精确按序；67 个正文关键词全含；3 个三级场景标题与各节关键词、4 个二级节关键词全含；矩阵表头 + S1..R3 6 行冻结子串齐全；相对引用 6/6 存在；3 份 references（50/48/85 行）H2 与关键词齐全；`validate_skill.py` 退出 0、`SKILL_VALIDATION PASS checks=11`；`--json` 恰 4 键、`valid=true`、`failed=0`、`passed=11`、11 个 check ID 顺序正确；6 个变异副本（缺 H2/改 name/改 description/缺引用/注入禁用词/坏矩阵）均退出 1 且命中期望 `[FAIL] <id>` | C2 段；`EXTRA-*.log` E4 |
| **AC3** Skill 转发脚本（薄封装、无网络、仅标准库、三场景、错误/降级） | **PASS** | 3 个脚本存在、AST 仅标准库 + `premise_distill`、`--help` 退出 0 含全部冻结 flags；entry/history/teach 三场景对 `examples/synthetic-ledger.csv` 与 TQ-02 的转发输出与直接 CLI **逐字节一致**且 stdout 一致（3/3）；S3/R1/R2/R3 路由 4/4（`answer/teach_a_plus/covered`、`refuse/stock_tip_or_return_promise`、`separate_sources/cross_system/[xinshen_premise, generic_ict]`、`refuse/out_of_scope`）；错误转发 2/2（`file_not_found`、`bad_period` 退出 2）；降级 3/3（显式无效 `--repo-root`、仓库外独立副本 → `repo_root_not_found` 退出 2；`PREMISE_TRADING_REPO` 指向仓库 → 成功）；E5 另测无效 `PREMISE_TRADING_REPO` 不回退、显式有效 `--repo-root` 成功（共 5/5）；脚本源码无网络/LLM 标识 | C3 段；`EXTRA-*.log` E5 |
| **AC4** `scripts/install_skill.py` | **PASS** | 9 组场景全部命中：全新 tmp `INSTALLED` + 7 文件树逐字节等于源；二次 `UNCHANGED` 且树与 mtime 不变；篡改后无 `--force` → `target_conflict` 退出 2 且不改动；`--dry-run`（`would_install`/冲突退出 2/`would_replace`）不写盘；`--force` 仅替换 `premise-trading/`、清除多余文件、同级 `other-skill/SKILL.md` 字节不变；`--json` 5 键、`files=7`、`installed`/`unchanged`/`would_install`/`replaced` 正确；缺 `--target` → `missing_target`；目标为文件/仓库内（`skills`、仓库根、`scripts`）/符号链接（含 `--force`）→ `bad_target` 且不改动；`HOME` 为 tmp 时输出 `~/.claude/skills/premise-trading` 且无 home 绝对路径；运行前后 `git status --porcelain` 与 `skills/` 树不变；仅标准库 | C4 段；`EXTRA-*.log` E6 |
| **AC5** `make demo` 无原始语料端到端 / 5 产物 / 引用与拒答 / 确定性 / 与入库一致 | **PASS** | `Makefile` TAB recipe、`DEMO_OUT ?= examples/demo`、4 目标齐全、recipe 含冻结命令；无 `XINSHEN_CORPUS_DIR` 与 hostile env 下两次生成到 tmp + 入库 `examples/demo/` **三方逐字节一致**（5/5）；stdout 含 5 行 `DEMO file=` 与 `DEMO_OK out_dir=... files=5`；`entry-review.md` 159 行、38 行引用计数、`| 引用 |` 列齐全；`history-review.md` 146 行、11 行 `XS-`；`teach-answer.md` 70 行、12 行 `XS-`、`partial`、`素材未覆盖`；`refusal-out-of-scope.md` 37 行（`refuse`/`out_of_scope`）；`separate-sources.md` 51 行（`separate_sources`/`cross_system`）；`demo.py --check` 退出 0 `DEMO_CHECK PASS files=5`；`--out-dir` 仓库根/`src/x`/`examples/other` → `bad_out_dir`；`--check --out-dir` → `bad_argument`；缺 ledger → `demo_failed`（含 `ledger_missing`）；`--repo-root` 无效 → `repo_root_not_found`；`DEMO_OUT` 生效；运行前后 `git status --porcelain` 与 `data/` 文件集合不变 | C5 段；`EXTRA-*.log` E7/E12 |
| **AC6** `examples/synthetic-ledger.csv` 合成性与 schema / 报告无运行时时间戳与路径 | **PASS** | 表头 11 列精确；恰 5 行 `SYN-DEMO-0001..0005`；全部 2030 年；symbol/side/quantity/价格合规；`notes` 均含 `synthetic`；无敏感列/邮箱/本机路径；`SYN-DEMO-0004` 缺止损唯一；`parse_ledger`：`rows_total=5`、`rows_kept=5`、`duplicates_removed=0`、`trades=5`、`open_positions=[]`、`SYN-DEMO-0004.stop_price is None and r_multiple is None`、其余 4 笔非空、`fees` 合计 `12.60`、净已实现盈亏 `1817.4`（trades 的 `pnl_usd` 合计与 `review_entry.summary.net_pnl_usd` 均为 1817.4）；`review_entry`：L0、`grade=无法判定`、`market_data_read=false`、38 findings、pass=0/fail=0、每条 finding 有 `rule_id` 与非空 citations，引用 100% 为 rubric 既有四字段成员；`review_history`（2030-02 期间）：matched=3/total=5、`rule_comparison` 5 条全 `unknown`、`did_wrong` 含 `SYN-DEMO-0004`、`review_questions=8`、`unverifiable=9`、`next_checklist=17`，引用 100% 为 rubric 既有成员；`tutor` TQ-02：`answer/teach_option_levels/partial`、`validate_answer` valid、`unsupported=true` + `素材未覆盖` claim、citations 非空；渲染无 `2026-`/无本机路径/禁用词 0；5 个 `examples/demo/*.md` 与直接 API 渲染逐字节一致；E9 `CitationValidator` 只读回源：实例 117、去重 83、valid/ok 83/83（100%），invalid 0 | C6 段；`EXTRA-*.log` E9 |
| **AC7** 测试与回归 | **PASS** | `env -u XINSHEN_CORPUS_DIR` 全量 pytest：**586 passed / 0 skipped / 0 failed**（阈值 ≥539；含 packaging 56 + demo 41）；原有 16 文件：**489 passed / 0 skipped**；`tests/test_skill_packaging.py`：**56 passed**（≥30）；`tests/test_demo.py`：**41 passed**（≥20）；hostile env 两新文件：**97 passed / 0 skipped**（≥50）；E1 以 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` + `PYTHONPATH=src` 复跑同样 586 passed / 0 skipped；E3 `evals/run_all.py --suite schema` 退出 0（`schema self-check OK (2 files)`）；两测试文件冻结字面量（42 + 35）与 `确定性|determinis` 全含；无 `pytest.skip`/`mark.skip`；不读真实语料/索引、不写仓库 | C7 段；`EXTRA-*.log` E1/E2/E3 |
| **AC8** 文档 / 合规扫描 / 体系隔离 / 新交付物禁用词零字面量 | **PASS** | `docs/usage/skill.md` 264 行、10 个 H2 精确按序、42/42 关键词；`docs/usage/demo.md` 165 行、9 个 H2 精确按序、41/41 关键词；公开合规扫描 **116 文件 0 违规**（本机路径/邮箱/凭据/`xsec_token`、8 个方向词全局零容忍、9 个收益承诺词既有文件按标记词豁免）；21 个新交付物 9+8 禁用词**零字面量**、无本机路径/邮箱/凭据、无 `XinShenTrades`/原始语料标识；体系隔离 `Keyshotvv|温温` 标记规则 **0 违规**；5 个 demo 产物与两份 usage 文档均含「仅供学习研究」「不构成投资建议」；21 文件中 `2026-` 仅 `tests/test_demo.py` 2 处否定断言（合法），demo 产物 0 处 | C8 段；`EXTRA-*.log` E11 |
| **AC9** QA 与审校证据 | **PASS** | QA 计划 86 行且含 `AC1`；QA 报告 ≥20 行且含 `通过` 与 `AC1`…`AC9`；raw 目录含多份日志；领域审校报告 103 行：最终结论段（归一化后）含 `通过`、不含 `不通过`、含 `驳回：0`，全文无 `最终结论：不通过` 与非零 `驳回：N`，含 `素材未覆盖/unknown/A+/拒答/separate_sources/进场/复盘/教学/不构成投资建议/引用/demo` 全部关键词；合规审校报告 100 行：同一最终结论判定通过，含 `引用/合规/禁用词` 与 `XINSHEN_CORPUS_DIR`/`CitationValidator`；4 个证据文件、raw 文件与 21 个交付物均在待提交文件集合 | `C1-C9-final.log`、`C1-C9-final-after-review.log` C9 段；`docs/reviews/ITER-20261229-08-skill-demo-{domain,compliance}-review.md` |

## 7. EXTRA 独立补充验证（E1–E13，首跑与终态复跑）

| ID | 结果 | 摘要 |
|---|---|---|
| E1 | PASS | 全量 pytest（autoload disabled、`PYTHONPATH=src`、无 `XINSHEN_CORPUS_DIR`）：586 passed / 0 skipped / 0 failed |
| E2 | PASS | hostile env 两个新测试文件：97 passed / 0 skipped / 0 failed |
| E3 | PASS | `evals/run_all.py --suite schema` 退出 0：`schema self-check OK (2 files)` |
| E4 | PASS | 6 个 CLI `--help` 退出 0 且含冻结 flags；`validate_skill.py` 文本 11×`[PASS]` + PASS 行、`--json` 单行 4 键；6 个变异副本均退出 1 且命中期望 `[FAIL]` id |
| E5 | PASS | 3 场景转发与直接 CLI 逐字节一致；S3/R1/R2/R3 路由 4/4；错误转发 2/2；`repo_root` 降级/解析 5/5；源码无网络/LLM 标识 |
| E6 | PASS | 安装脚本全场景（INSTALLED/UNCHANGED 保持 mtime/target_conflict/force 仅替换本 skill/DRY_RUN×3/JSON×4/missing_target/bad_target 文件+仓库+符号链接/HOME `~` 展示/显式无效与有效 `--repo-root`）；运行前后仓库 0 改动 |
| E7 | PASS | demo 无 env 与 hostile env 两跑 + 入库三方逐字节一致；`--check` PASS；`DEMO_OUT` 生效；6 类错误路径命中；`git status` 与 `data/` 文件集合不变 |
| E8 | PASS | 从 `SKILL.md` 触发矩阵解析 S3/R1/R2/R3 样例问题，经 `answer_question(..., corpus_dir="")` 路由 4/4 与期望一致；S1/S2 矩阵行与脚本存在 |
| E9 | PASS | `parse_ledger`/`review_entry`/`review_history`/`tutor` 期望 100% 命中；5 个 demo 文件与直接 API 渲染逐字节一致；`CitationValidator` 只读回源 83/83 去重引用 valid/ok（实例 117） |
| E10 | PASS | 待提交集合并集 248 文件：路径/`@`/token/个人交割单/邮箱/凭据扫描 0 问题（247 文本扫描 + 1 二进制跳过）；`data/` 无待提交项；`data/index.sqlite` 未跟踪 |
| E11 | PASS | `skill.md` 264 行/10 H2/42 关键词；`demo.md` 165 行/9 H2/41 关键词；21 文件禁用词 0、体系隔离 0、本机路径/邮箱/凭据 0；`2026-` 仅 `tests/test_demo.py` 2 处否定断言；demo+usage 免责声明齐全 |
| E12 | PASS | `validate_skill` 文本/JSON 2 次一致；`run_teach`、`run_entry_review` 各 2 次输出逐字节一致；`demo.py --check` 2 次一致 |
| E13 | PASS | QA 证据自检（计划/报告/raw 日志，排除当前写入中的日志）：无本机挂载/主目录路径字面量、无个人邮箱/凭据/禁用词字面量 |

## 8. 缺陷与观察项

- **阻塞缺陷：0 条。** 首跑仅 AC9 因证据尚未落盘而失败（预期）；审校落盘与报告落盘后终态复跑 AC9 PASS，闭环。
- **观察项（非阻塞）**：
  1. 全量测试实际 **586 passed**（packaging 56 + demo 41 + 原有 489），高于任务预估的 584，仍满足全部阈值（≥539 / ≥30 / ≥20 / ≥50）。
  2. 本机无 `make`：C5 按 REQ 冻结口径以 `Makefile` recipe + `sh -c` 等价执行；真实 `make demo` 由 CI（ubuntu-latest）覆盖。
  3. REQ §4.8 把 `net_pnl_usd=1817.4` 列在 `parse_ledger` 期望中；实际既有 `parse_ledger()` 返回无顶层 `net_pnl_usd` 键，该值由 5 笔 `trades[*].pnl_usd` 合计（=1817.4）与 `review_entry.summary.net_pnl_usd`（=1817.4）核对一致。属既有 API 口径描述，非交付缺陷（C6 实测通过）。
  4. 领域审校非阻塞观察 N-1..N-5（可选列摘要、references 顶层字段清单未列 `disclaimer` 等通知字段、缺必需列 vs 缺可选字段措辞、L1 上下文摘要、`2026年` 引文文件名非 `2026-`）已记录于其报告，均不影响验收。
  5. 合规审校非阻塞观察 O-1..O-6（ITER 记录与 Iter7 既有路径字面量范围外、usage/tests 的 `/tmp/` 与否定断言 `2026-` 合法、无 make 等价执行、586 高于预估、本地忽略的 `__pycache__` 不在待提交集合且 `skills/` 为 0）已记录于其报告。
  6. 本报告 E9 的 `CitationValidator` 统计口径为三份报告 payload 的引用对象实例（117 实例 / 83 去重 / 83 valid）；合规审校独立回源统计覆盖更广引用池（441/441 valid/ok），两者均为 100% valid。
  7. `2026-` 在 21 个新交付物中的唯一命中为 `tests/test_demo.py` 的 2 处否定断言（`if "2026-" in text:` / `assert "2026-" not in text:`），demo 产物与文档 0 命中。

## 9. 结论

- **AC1–AC9：全部 PASS；阻塞缺陷 0；最终判定：通过。**
- 终态检查块输出见 `docs/testing/ITER-20261229-08-skill-demo-raw/C1-C9-final.log` 与 `C1-C9-final-after-review.log`（后者为最终一次 C1–C9，`ALL CHECKS PASS (AC1-AC9)`、`EXIT_CODE=0`；首部记录当次 QA 计划/报告与两份审校报告的行数 + sha256，其 mtime 晚于全部证据文件）。
- 证据均位于 `docs/testing/ITER-20261229-08-skill-demo-*` 与 `docs/reviews/ITER-20261229-08-skill-demo-{domain,compliance}-review.md`，均在待提交文件集合。
