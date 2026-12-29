# ITER-20261229-09 测试计划：全量评测 + CI 门禁 + 开源发布 v0.1（`qa-iter9` 独立测试）

## 1. 测试元信息

- 迭代：`ITER-20261229-09-eval-release`（分支 `iter/ITER-20261229-09-eval-release`，基于 main `d0cc94d`；交付提交 `cde4761` 与修复提交 `d67ba42`）。
- 冻结需求：`docs/requirements/REQ-20261229-09-eval-release.md` **v1.3**，2400 行 / 257,277 字节，sha256 `39f307521f79ff359e3b516a43779015dd6a372009215a78512b5f6c645ad726`（QA 实测一致）。
- 检查块：REQ §5.1 唯一 `bash` 代码块，QA 用 Python 独立从 REQ 提取到 `/tmp/iter9_req_qa.sh`；实测 1792 行 / 93,475 字节，sha256 `f1e0f14c530c456083b7c593627c0de4bce3f25f3d1ec69abb694822ffcabdb3`（与 Leader 提供的预期一致），`bash -n` 退出 0。
- 测试角色：`qa-iter9`（未参与任何实现与自测；不写实现、不改任何交付物/REQ/ITER/CHANGELOG/源码/测试、不做 Git 写操作；仅写 `docs/testing/ITER-20261229-09-eval-release-*` 与 `/tmp`）。
- 判定依据：REQ §5 冻结 AC 表（AC1–AC9）、§5.1 检查块 C1–C9、§6 验收方法、§4.11 合规/卫生/体系隔离契约、§7 变更记录（v1.1 AF-6/REVIEW-2 `na` 口径、v1.2 C3 顶层键字典序、v1.3 C4 指纹键字典序）。
- 交付物范围：14 新 + 6 改（REQ §4.1）：`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、`knowledge/corpus_fingerprints.json`、`scripts/build_leakage_fingerprints.py`、`scripts/scan_history.py`、`.gitleaks.toml`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`docs/releases/v0.1.0.md`、`tests/test_eval_full.py`、`tests/test_history_scan.py`、`tests/test_ci_release.py`、`tests/test_release_docs.py`；修改 `evals/run_all.py`、`.github/workflows/ci.yml`、`Makefile`、`README.md`、`CHANGELOG.md`、`pyproject.toml`（仅 version 行）。
- 证据时序：首跑时点 20 个交付物与 4 个新测试已落盘，QA 报告 / raw 与两份审校报告尚未落盘 → 预期 C1–C8 PASS、AC9 FAIL（仅缺 QA 报告与两份审校报告），属证据时序；审校落盘并在报告定稿后做终态复跑。

## 2. 测试环境（执行时实测记录）

- 操作系统：Linux（WSL2）；Python 3.12.3；pytest 9.2.0；PyYAML 6.0.1；git。pytest 统一加 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1`，避免本机路径告警进入 raw 日志。
- `make`：本机**不可用**（`command -v make` 为空）→ 按 REQ §4.7.5 / §6 口径，C5 与 EXTRA 以「按待提交集合拷贝到临时干净副本 + 解析 `Makefile` recipe 以 `sh -c` 等价执行」验证；CI（`ubuntu-latest`）另走真实 `make`。
- `gitleaks`：本机**不可用**（`command -v gitleaks` 为空）→ 按 REQ §4.7.4 / §6 口径，C5 打印 `NOTE AC5` 并以 stdlib 凭据扫描兜底（0 命中）；CI 真实运行 gitleaks v8.18.4 的证据由 QA 只读核验 GitHub Actions run **52424354766**（conclusion success，12 个冻结步骤全 success，`Run gitleaks` 输出 `no leaks found`）并记入报告。
- `XINSHEN_CORPUS_DIR`：默认**未设置**（检查块用 `env -u XINSHEN_CORPUS_DIR bash /tmp/iter9_req_qa.sh` 执行）；hostile env 使用 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`；可选只读回源（C4 `--check`、`citations_corpus`）在可用时以只读语料根执行，日志/报告一律不写本机路径、只用 `$XINSHEN_CORPUS_DIR` 占位。
- 本地 `data/`：存在（gitignored，含 `data/index.sqlite` 与 `data/cleaned/`）→ C2 的 `retrieval_live` 预期 `ran`；干净 clone 与 CI 无 `data/`，走 `SKIP retrieval_live: index_missing`。
- CI 证据：GitHub Actions run 52424354766（workflow_dispatch，branch `iter/ITER-20261229-09-eval-release`，HEAD `d67ba42`，conclusion success）为只读远程证据；本地 `/tmp/iter9_branch_ci_full.log` 仅作参考，不作为交付物。
- 已知约束：`evals/results/v0.1.0.json` 的 `compliance.metrics.files_scanned == 138`，不因新增 `docs/testing/`、`docs/reviews/` 证据文件而变（这些目录不在公开合规扫描范围）。

## 3. 证据文件（全部位于 `docs/testing/ITER-20261229-09-eval-release-*`）

| 证据 | 路径 | 说明 |
|---|---|---|
| 测试计划 | `docs/testing/ITER-20261229-09-eval-release-test-plan.md` | 本文件（≥20 行，含 `AC1`） |
| 测试报告 | `docs/testing/ITER-20261229-09-eval-release-test-report.md` | ≥20 行，含 `通过` 与 `AC1`…`AC9`；逐条 AC 结论、首跑/终态、独立复跑数据、REQ 指纹、环境、gitleaks 的 CI 证据、偏差/观察 |
| 首跑日志 | `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first.log` | 交付物落盘后、QA 报告与审校前首次执行 C1–C9（预期 C1–C8 PASS、AC9 FAIL、EXIT=1） |
| 首跑补充 | `docs/testing/ITER-20261229-09-eval-release-raw/EXTRA-first.log` | 独立补充验证 E1–E13（首跑时点） |
| 终态日志 | `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-final.log` | QA 报告与两份审校报告落盘后终态复跑 |
| 终态补充 | `docs/testing/ITER-20261229-09-eval-release-raw/EXTRA-final.log` | 终态补充验证（含 E13 QA 自检、报告定稿后复跑） |
| 审校后日志 | `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-final-after-review.log` | 最终 C1–C9 复跑；首部记录当时 REQ / QA 计划 / QA 报告 / 领域审校 / 合规审校的行数 + sha256 快照，随后完整输出；应为 `ALL CHECKS PASS (AC1-AC9)` + `EXIT=0`，且 mtime 最新 |

## 4. 测试策略与顺序

1. **独立抽取**：QA 自行从 v1.3 REQ 提取唯一 `bash` 检查块（不复用 Leader 的 `/tmp/iter9_req.sh`），核对行数/字节/sha256 与预期一致并 `bash -n` 退出 0；如不一致立即报告 team-lead。
2. **计划先行**：首跑前落盘本测试计划（≥20 行、含 `AC1`）。
3. **首跑（First）**：在仓库根执行 `env -u XINSHEN_CORPUS_DIR bash /tmp/iter9_req_qa.sh > docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first.log 2>&1` 并记录退出码（预期 1，仅 AC9 FAIL 因证据未落盘）；随后执行 EXTRA E1–E13 存 `EXTRA-first.log`。
4. **阻塞缺陷处理**：若任一 C 或 E 暴露阻塞缺陷（含 `--check` 或 C2/C8 出现失配、`files_scanned` 漂移、待提交集合路径违规、禁用词/本机路径/邮箱/凭据泄露等），立即 `SendMessage` 报告 team-lead（AC/文件/证据/期望 vs 实际），不自行改交付物；等待修复后重跑。
5. **审校等待**：等待 `domain-review-iter9` 与 `compliance-review-iter9` 落盘 `docs/reviews/ITER-20261229-09-eval-release-{domain,compliance}-review.md`，并独立核对两份报告的最终结论段满足 C9 机检口径（归一化后含 `通过`、不含 `不通过`、含 `驳回：0`，全文无「最终结论」加否定结论的字面量与非零驳回）。
6. **报告与终态复跑（Final）**：写测试报告（先草稿，如实写「AC9 终态待审校落盘后复跑」；审校落盘后更新终态数字/hash 至一致）→ 运行检查块落盘 `C1-C9-final.log` 与 `EXTRA-final.log` → 报告定稿后再运行一次检查块落盘 `C1-C9-final-after-review.log`（首部记录 REQ、QA 计划、QA 报告、领域审校、合规审校的行数 + sha256），确保最后一次日志 mtime 晚于全部证据文件；任何失败如实记录，不把失败写成通过。

## 5. AC1–AC9 独立测试项、方法、阈值与证据

| AC | 测试项 | 独立方法 | 阈值 | 证据 |
|---|---|---|---|---|
| **AC1** 交付物 / 路径卫生 / 依赖 / CLI `--help` | 14 新 + 6 改（20 文件）存在且在待提交集合（`git ls-files --cached --others --exclude-standard` ∪ `git ls-files`）；待提交集合路径 0 违规（`data/`、`*.sqlite/.db`、媒体、语料目录段、`token` 片段、`@`、`XinShenTrades_课本`、个人交割单文件名模式（`tests/fixtures/synthetic/` 豁免））；20 文件 UTF-8、LF、以 `\n` 结尾；3 个新 Python 文件 AST 仅标准库 + `premise_distill`、无禁用模块，`run_all.py` 无 `XinShenTrades` 与整词网络模块名；3 个 CLI `--help` 退出 0 且含冻结 flags（`--suite/--out/--check/all`；`--corpus-root/--manifest/--out/--check/--summary`；`--repo/--fingerprints/--json/--max-list`）；`git diff d0cc94d -- pyproject.toml` 仅 `version` 一行；`LICENSE`/`.gitignore` 与 `d0cc94d` 无 diff 且 sha256 不变 | C1 + EXTRA E8/E10（独立复算 pending 集合路径/邮箱/凭据/path 扫描、pyproject/LICENSE/.gitignore 指纹、`--help` 复核） | 20/20 文件齐备；pending 0 违规；AST 0 违规；3×`--help` 退出 0；pyproject diff 恰 1 删 1 增；LICENSE sha256 `fb9a74e7…` | `C1-C9-first.log` C1 段；`EXTRA-first.log` E8/E10；`C1-C9-final*.log` |
| **AC2** `evals/run_all.py` 运行器 / 11 门禁 + 2 可选 / 确定性 / 兼容 | `env -u XINSHEN_CORPUS_DIR python3 evals/run_all.py --suite all` 退出 0，按冻结顺序输出 11 条 `SUITE <name> ok=true passed=<n> failed=0`，`passed` ≥ 2/328/26/15/13/3/10/10/7/10/5（合计 ≥429，预期 429），末行 `EVAL_ALL PASS suites=11 passed=429 failed=0`，无 `ERR ` 行、无本机路径；hostile env `--suite all --out <tmp>` 与入库 `evals/results/v0.1.0.json` 逐字节一致；`--suite all --check evals/results/v0.1.0.json` 退出 0 末行 `EVAL_CHECK PASS suites=11 suite=all`，篡改临时副本后退出 1 含 `EVAL_CHECK FAIL suites=11 suite=all` 与 `ERR CHECK:` 且不泄漏本机路径；`--suite schema` 退出 0 含 `schema`；未知 suite 退出 2 含 `error`；`--out`/`--check` 非 all 退出 2 且 stderr 含冻结提示；`--out`+`--check` 退出 2；`citations_corpus` 未设/无效分别 `SKIP ... corpus_unset`/`corpus_invalid` 退出 0；`retrieval_live` 有 `data/` 时 `SUITE retrieval_live ok=true`（记录 `retrieval_live=ran`）否则 `SKIP retrieval_live: index_missing`；运行前后仓库树快照不变（0 写入） | C2 + EXTRA E1（独立 `--suite all --out` 两次运行逐字节 cmp + 与入库 cmp）、E2（hostile `--out` 与入库 cmp）、E11（可选套件：只读 corpus `citations_corpus`、本地 `retrieval_live`、`--check` 复核）、E12（仓库前后快照/`git status`） | 11/11 套件 `ok=true`、`failed=0`、合计 429；hostile 逐字节一致；`--check` PASS / 篡改 FAIL；可选套件按 env 正确 SKIP/ran；0 写入 | `C1-C9-first.log` C2 段；`EXTRA-first.log` E1/E2/E11/E12；`C1-C9-final*.log` |
| **AC3** `evals/results/v0.1.0.json` 与 `docs/evals/eval-report-v0.1.md` | JSON canonical（`json.dumps(ensure_ascii=False, sort_keys=True, indent=2) + "\n"` 逐字节相等）；顶层 8 键字典序 `["eval_id","gate","ok","schema_version","suite","suites","summary","version"]`；`summary` 5 键（passed=429 / failed=0 / 11/11）；`gate` 9 键冻结字典；`suites` 11 键各 5 键 `failed/metrics/ok/passed/threshold`，阈值与 `metrics` 冻结键值（`compliance.metrics.files_scanned == 138 ≥ 120`）；JSON 无 `YYYY-MM-DD`、无本机路径、无 `XinShenTrades`/`transcripts_fixed`/`discord_xinshen`、无非白名单邮箱/凭据、无 ≥120 字符语料指纹命中（归一化 stride-1 滑窗）；报告 90..500 行（实测 231）、9 个 H2 精确按序、35 个总关键词与各节关键词全含、套件表头+11 行数据逐行等于 JSON、无本机路径 | C3 + EXTRA E4（独立 canonical 字节比对、键/阈值/指标复核、报告 H2/关键词/表格逐行独立解析、JSON 指纹 stride-1 滑窗复扫） | JSON canonical 且键值=冻结；`gate` 9 键相等；表格 11 行逐行相等；报告 H2/关键词全含；0 日期/路径/指纹命中 | `C1-C9-first.log` C3 段；`EXTRA-first.log` E4；`C1-C9-final*.log` |
| **AC4** n-gram 指纹 / 生成器 / 全历史扫描器 | `knowledge/corpus_fingerprints.json` canonical compact（13 键字典序）、`source_count=109`、`unit_count=18960`、`normalized_chars=1132971`、`window_count=8624`、`fingerprint_count=8494`、`fingerprints_sha256=d1b4c837…a01fd`、`hash_prefix_hex=24`、`shingle_chars=120`、`stride_chars=96`；`fingerprints` 8494 条 24-hex 严格升序无重复、sha256 重算一致；字节 150,000..300,000；无 CJK/本机路径/邮箱/凭据/语料 token；`build_leakage_fingerprints.py --help` 含 5 flags；无 corpus 时 `--check` 退出 2 含 `ERROR: corpus_root_missing`，无参数退出 2 含 `ERROR: bad_argument`，`--out`+`--check` 退出 2；corpus 有效（只读）时 `--check` 退出 0 含 `FINGERPRINTS_CHECK PASS fingerprints=8494 sha256=<FP_SHA>`，`--out <tmp> --summary` 退出 0 且输出与入库逐字节一致；`scan_history.py --help` 含 4 flags；真实只读扫描退出 0 末行 `HISTORY_SCAN PASS`，`commits ≥ 30`、`blobs ≥ 250`、`paths ≥ 250`、`current_files ≥ 250`、`fingerprints=8494`、五类违规 0；`--json` 恰 15 键 canonical、两次运行字节一致；错误路径 `git_repo_not_found`/`fingerprints_missing`/`fingerprints_invalid` 退出 2；运行前后 `git status --porcelain` 不变 | C4 + EXTRA E5（独立指纹结构/哈希重算/字节范围、`scan_history --json` 两跑 cmp、corpus-on `--check` 与 `--out --summary` 复核、错误路径、`git status` 前后一致） | 8,494 条 24-hex 升序去重且 sha256 重算一致；字节 150,000..300,000；生成器/扫描器全部通过；`HISTORY_SCAN PASS` 且五类 0 命中；`--json` 15 键两次一致 | `C1-C9-first.log` C4 段；`EXTRA-first.log` E5；`C1-C9-final*.log` |
| **AC5** CI 完整门禁 / `.gitleaks.toml` / `Makefile` / 干净副本 / gitleaks | `ci.yml` 可被 PyYAML 解析：`name=CI`、`on.push.branches=["main"]`+`pull_request`+`workflow_dispatch`、`permissions={"contents":"read"}`、唯一 job `test-and-hygiene`（`ubuntu-latest`）、11 步骤名与顺序精确、`Checkout` `actions/checkout@v4`+`fetch-depth: 0`、`Set up Python` `actions/setup-python@v5`+`3.12`、`Install dependencies` 恰 2 条 pip 命令、各步骤冻结命令子串逐字连续、全文件无 `secrets.`、`XINSHEN_CORPUS_DIR` 仅 `env -u` 形态、无 `data/index.sqlite`、`Install gitleaks` 外无 `curl `/`wget `；`.gitleaks.toml` 可 `tomllib` 解析：顶层恰 `allowlist`/`extend`、`extend={"useDefault": True}`、`allowlist` 恰 `description`/`paths`/`regexes`、`paths` 恰 1 条 `docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-(first\|final)\.log$` 只匹配 2 个 Iter7 raw 日志、`regexes` 恰 1 条锚定 `^<64hex>$` 等于两份日志的唯一 `api_sha` 值；`Makefile` `.PHONY` 7 目标、`DEMO_OUT ?= examples/demo`、7 条 recipe 精确且既有 4 条与 `d0cc94d` 相同；干净副本 smoke（无 `make` 用 `sh -c` 等价 recipe）：`demo` 5 产物逐字节一致且目录恰 5 文件、`demo-check` 含 `DEMO_CHECK PASS files=5`、`eval-check` 含 `EVAL_CHECK PASS suites=11 suite=all`、`scan-history` 含 `HISTORY_SCAN PASS`、`test` 退出 0；gitleaks 本机缺失 → `NOTE AC5` + stdlib 凭据扫描 0 命中；CI run 52424354766 只读核验 12 步骤全 success 且 `Run gitleaks` `no leaks found` | C5 + EXTRA E6（独立干净副本 + recipe 等价 + 5 产物三方 cmp + gitleaks.toml 正则独立测试）、E7（`gh run view 52424354766 --json` 步骤结论与日志摘要筛选，不落本地路径）、E8（stdlib 凭据/邮箱/路径兜底扫描） | 11 步骤名/顺序/子串全匹配；`.gitleaks.toml` 唯一窄豁免且锚定；7 条 recipe 精确；干净副本全通过且 5 产物逐字节一致；gitleaks 真跑 0 命中或 stdlib 兜底 0 命中；CI 证据 run success | `C1-C9-first.log` C5 段；`EXTRA-first.log` E6/E7/E8；`C1-C9-final*.log` |
| **AC6** 开源文档 / `LICENSE` / `CHANGELOG` / `pyproject.toml` | README 120..400 行（169）/12 H2/50 关键词；CONTRIBUTING 50..250（74）/6 H2/25 关键词；SECURITY 40..150（52）/5 H2/14 关键词；THIRD_PARTY_NOTICES 40..150（42）/5 H2/25 关键词；`docs/releases/v0.1.0.md` 40..150（83）/7 H2/27 关键词；5 文档均含 `不构成投资建议`，README/THIRD_PARTY_NOTICES/release notes 另含 `仅供学习研究`；`LICENSE` 7 冻结子串、与 `d0cc94d` 无 diff、sha256 `fb9a74e7…`；`CHANGELOG.md` ≥100 行（104）、`[Unreleased]` 含 `### Added`+`（暂无）` 且无 `ITER-`、`## [0.1.0] - 2026-12-29` 含 `### Added`+`### Security`、10 个迭代 token、13 关键词、9+8 禁用词零字面量；`pyproject.toml` version 0.1.0 / `dependencies=[]` / diff 恰 1 行 | C6 + EXTRA E10（独立解析 5 文档行数/H2/关键词、LICENSE 子串与 sha、CHANGELOG 节结构/10 token/禁用词零、pyproject 与 `d0cc94d` diff） | 5 文档行数/H2/关键词全过；LICENSE 无 diff 且 sha 不变；CHANGELOG 10 token + Added/Security + 0 禁用词；pyproject diff 恰 1 行 | `C1-C9-first.log` C6 段；`EXTRA-first.log` E10；`C1-C9-final*.log` |
| **AC7** 测试与回归 | `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` 退出 0、passed ≥650（预期 719）、0 skipped、0 failed；`--collect-only` 合计 ≥650；4 新文件 ≥25/15/12/12 合计 ≥64（预期 133）；原有 16 文件 ≥489（预期 489）；Iter8 两文件（`test_skill_packaging.py`+`test_demo.py`）≥97；hostile env 下 4 新文件退出 0、passed ≥64、0 skipped；4 新文件含冻结关键词 21+13+14+15、无 `pytest.skip(`/`pytest.mark.skip`/`skipif`、AST 仅标准库+pytest+`premise_distill`+yaml；运行前后仓库树快照不变 | C7 + EXTRA E1（全量 pytest 独立复跑 719）、E2（hostile 4 新文件 133）、E3（collect-only 分文件计数：4 新 133 / 原 16 489 / Iter8 97）、E12（仓库快照） | `total_passed ≥ 650`（719）；`orig16 ≥ 489`；`iter8 ≥ 97`；新文件 ≥25/15/12/12 且合计 ≥64（133）；hostile ≥64（133）；0 skipped | `C1-C9-first.log` C7 段；`EXTRA-first.log` E1/E2/E3/E12；`C1-C9-final*.log` |
| **AC8** 合规扫描 / 体系隔离 / 引用预算 / 不可变路径 | 公开合规扫描（§4.11 范围）10 类违规全 0（9 个收益承诺类禁用词按 JSON 单元 / 文本 ±1 行 `MARK` 豁免；8 个行情方向词零容忍；本机路径三式；邮箱白名单；凭据/私钥形状；14 新文件 + `CHANGELOG.md[0.1.0]` 的 9+8 字面量零；`Keyshotvv\|温温` 行 ±1 行 `SYSOK` 标记；14 新文件语料 token 零；`corpus_fingerprints.json` 无 CJK；免责声明）；`files_scanned ≥ 120`（138）；引用预算重算 rubric 148 + terminology 37 + cases 72 + teaching 61 = 318 条、总字符 7,373 ≤ 12,000、单条最大 68 ≤ 120；`git diff --name-only d0cc94d` 仅 6 个修改文件；不可变路径 diff 为空 | C8 + EXTRA E9（独立引用预算重算 + 不可变路径 diff 列表 + changed 集合）、E13（QA 自身证据自检：无本机路径/邮箱/凭据/9+8 禁用词字面量/非零驳回模式） | `violations=0`（10 类）；`files_scanned=138 ≥ 120`；引用 318 / 7,373 / 68；changed ⊆ 6 修改文件；不可变路径 0 改动 | `C1-C9-first.log` C8 段；`EXTRA-first.log` E9/E13；`C1-C9-final*.log` |
| **AC9** QA 与审校证据 / 迭代记录 | QA 计划 ≥20 行且含 `AC1`；QA 报告 ≥20 行、含 `通过` 与 `AC1`…`AC9`；raw 目录 ≥1 文件且文件在待提交集合；领域审校 ≥20 行、最终结论段归一化后含 `通过`、不含 `不通过`、含 `驳回：0`，全文无「最终结论」加否定结论的字面量与非零驳回，14 关键词齐全；合规审校 ≥20 行同一最终结论判定、10 关键词齐全且含 `XINSHEN_CORPUS_DIR`/`CitationValidator` 之一；ITER-09 文档 ≥20 行含 `交付后复核`；5 个证据文件 + 20 交付物在待提交集合；tag 只打印 `NOTE AC9` 不阻塞 | 首跑照实记录 AC9 FAIL（证据未落盘）；审校落盘后 C9 终态复跑 + `C1-C9-final-after-review.log`（首部记录 REQ/QA 计划/QA 报告/两份审校行数 + sha256） | `violations=0`；QA/审校/ITER 证据齐备且在待提交集合；最终结论=通过、驳回 0；证据未落盘即 FAIL | `C1-C9-final.log` C9 段；`C1-C9-final-after-review.log`；两份审校报告 |

## 6. 独立补充验证（EXTRA，E1–E13，输出 `EXTRA-first.log` / `EXTRA-final.log`）

- **E1** 全量 pytest（首跑与终态）：`env -u XINSHEN_CORPUS_DIR PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`；期望退出 0、719 passed、0 skipped、0 failed。
- **E2** hostile env：`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下 4 个新测试文件；期望退出 0、133 passed、0 skipped。
- **E3** 收集计数：`--collect-only -q` 分文件统计 4 新（`test_eval_full.py` 25+ / `test_history_scan.py` 15+ / `test_ci_release.py` 12+ / `test_release_docs.py` 12+，合计 133）、原 16 文件 489、Iter8 两文件 97。
- **E4** 评测结果与报告独立复核：重新读取 `evals/results/v0.1.0.json` 校验 canonical 字节（`json.dumps(..., ensure_ascii=False, sort_keys=True, indent=2) + "\n"` 逐字节相等）、顶层 8 键/ summary 5 键 / gate 9 键 / 11 套件 5 键与阈值/指标；独立解析 `docs/evals/eval-report-v0.1.md` 的 H2、关键词、逐套件表与 JSON 逐行比对；对 JSON 文本做指纹归一化 stride-1 滑窗扫描（0 命中）。
- **E5** 指纹与历史扫描独立复核：校验 `knowledge/corpus_fingerprints.json` 13 键/8494/24-hex/升序去重/sha256 重算/字节范围/无 CJK；`python3 scripts/scan_history.py` 与 `--json` 两次运行逐字节一致（15 键、五类 0）；错误路径退出码；只读 `$XINSHEN_CORPUS_DIR` 可用时独立运行 `build_leakage_fingerprints.py --check knowledge/corpus_fingerprints.json`（`FINGERPRINTS_CHECK PASS ...`）与 `--out <tmp> --summary` 后与入库 `cmp`；记录 `git status --porcelain` 前后一致。
- **E6** 干净副本与 Makefile recipe 独立 smoke：按待提交集合拷贝到 `mktemp -d` 干净副本（无 `data/`），`env -u XINSHEN_CORPUS_DIR`；无 `make` → 解析 `Makefile` 7 条 recipe 用 `sh -c` 执行 `demo`（`DEMO_OUT=<tmp>`）、`demo-check`、`eval-check`、`scan-history`，核对 5 产物与入库逐字节一致、输出含 `DEMO_OK`/`DEMO_CHECK PASS files=5`/`EVAL_CHECK PASS suites=11 suite=all`/`HISTORY_SCAN PASS`；另独立测试 `.gitleaks.toml` 的 path/regex 只匹配 2 个 Iter7 raw 日志与唯一 `api_sha` 值；用 `tomllib`/PyYAML 独立复核配置结构。
- **E7** CI 证据只读核验：`gh run view 52424354766 --json conclusion,status,headSha,headBranch,jobs` 核验 12 个冻结步骤全部 success；从 `gh run view 52424354766 --log` 只读抽取关键行（`Run gitleaks` `no leaks found`、`HISTORY_SCAN PASS`、`HISTORY_SCAN commits=...`、`EVAL_ALL PASS suites=11 passed=429 failed=0`、`DEMO_OK`、`DEMO_CHECK PASS files=5`、`SCANNED_FILES ... PROBLEMS 0`、`719 passed`）写入日志摘要（不写本机路径）。
- **E8** 待提交集合同口径扫描：对 `git ls-files --cached --others --exclude-standard` ∪ `git ls-files` 独立做路径禁用模式 + 邮箱白名单 + 凭据形状扫描（0 问题）；确认 `data/` 与 `data/index.sqlite` 未跟踪/不在待提交集合。
- **E9** 引用与不可变路径独立复核：从 `knowledge/rules/a-plus-rubric.json`、`knowledge/terminology.md`、`knowledge/cases/*.md`、`knowledge/teaching/*.md` 重算 148+37+72+61=318 条、总字符 7,373、单条最大 68；`git diff --name-only d0cc94d` 列出改动集合并断言 ⊆ 6 修改文件；不可变路径清单逐项 diff 为空。
- **E10** 文档与版本独立复核：5 份开源文档行数范围、H2 精确列表、关键词计数；`LICENSE` 7 子串与 sha256、与 `d0cc94d` 无 diff；`CHANGELOG.md` 结构与 `[0.1.0]` 节 10 个 token/13 关键词/禁用词零；`pyproject.toml` 与 `d0cc94d` diff 恰 1 行；`.gitignore` sha256；14 新文件无本机路径/非白名单邮箱/凭据/语料 token（运行时拼接模式，不回显命中内容）。
- **E11** 运行器独立复跑：`env -u XINSHEN_CORPUS_DIR ... evals/run_all.py --suite all --out <tmp1>` 两次并 `cmp` 入库与互比；hostile env 再跑并 `cmp`；`--suite all --check evals/results/v0.1.0.json`；可选只读 `citations_corpus`（`$XINSHEN_CORPUS_DIR` 可用时记录 `SUITE citations_corpus ok=true passed=328 failed=0`，不写路径）与 `retrieval_live`（本地 `data/` 存在则 `SUITE retrieval_live ok=true`）。
- **E12** 0 写入核验：记录执行前后 `git status --porcelain`（应仅出现 QA 新增的 `docs/testing/ITER-20261229-09-eval-release-*`）与 `data/` 文件集合/大小不变。
- **E13** QA 自身证据自检：对 QA 计划、报告、raw 日志扫描本机挂载绝对路径字面量、邮箱形状、凭据形状、9 个收益承诺类禁用词与 8 个行情方向词字面量、非零驳回与「最终结论」加否定结论的字面量（模式均以字符串拼接构造、仅输出计数与文件名，不回显命中内容）。

## 7. 执行步骤

1. 独立提取并校验检查块（行数 1792 / sha256 `f1e0f14c…` / `bash -n` 退出 0）。
2. 落盘本测试计划（首跑前）。
3. 首跑 C1–C9 → `docs/testing/ITER-20261229-09-eval-release-raw/C1-C9-first.log`，记录退出码（预期 1，仅 AC9 FAIL）。
4. 执行 EXTRA E1–E13 → `EXTRA-first.log`；如有阻塞缺陷立即 SendMessage 报告 team-lead。
5. 等待两份审校报告与 ITER-09 更新落盘，独立核对审校报告机检口径。
6. 写 `docs/testing/ITER-20261229-09-eval-release-test-report.md`（先草稿，如实写「AC9 终态待审校落盘后复跑」）。
7. 终态复跑 C1–C9 → `C1-C9-final.log`；EXTRA → `EXTRA-final.log`；报告定稿后再跑 C1–C9 → `C1-C9-final-after-review.log`（首部记录 REQ / QA 计划 / QA 报告 / 领域审校 / 合规审校行数 + sha256）。
8. 记录证据文件行数/字节/sha256/mtime，确认 `C1-C9-final-after-review.log` mtime 晚于全部证据文件；回报 team-lead。

## 8. 约束与合规（对 QA 自身）

- 不做 Git 写操作（仅 `git status`/`git ls-files`/`git diff`/`git rev-parse`/`git rev-list`/`git tag -l` 只读）；不 `add/commit/push/tag`。
- 只写 `docs/testing/ITER-20261229-09-eval-release-*` 与 `/tmp` 临时文件；不改任何交付物、REQ、ITER、CHANGELOG、源码、测试；问题只报告 team-lead。
- 不联网（`gh run view` 为只读查询）；不读/不改真实语料（可选只读回源由 `build_leakage_fingerprints.py --check` / `citations_corpus` 只读执行）；日志/报告不写本机路径，语料根统一用 `$XINSHEN_CORPUS_DIR` 占位。
- QA 计划/报告/日志不写个人邮箱形状、凭据形状、9+8 禁用词字面量、本机挂载绝对路径字面量；提及体系边界时避免写出他体系名称，必要时同行带标记词。
- 单条 AC 全部子检查满足才判 PASS；任一项不满足如实判 FAIL，不把失败写成通过；证据未落盘不预写终态通过。

## 9. 执行期补充记录（REQ 更新与并发时序）

- 执行期间需求作者按 REQ §7 将需求由 v1.3（2400 行 / 257,277 字节 / sha256 `39f30752…`；检查块 1792 行 / 93,475 字节 / sha256 `f1e0f14c…`）经 v1.4 修订为 **v1.5**（2402 行 / 262,422 字节 / sha256 `d1eb5a33…`）。QA 对每次版本均独立提取唯一 bash 块并 `bash -n`：v1.5 块 1792 行 / 93,515 字节 / sha256 `a2ca7bfd…`；相对 v1.3 检查块仅 L290 `new_scope = list(NEW_PLUS_MOD)`、L311 `iso_scope = list(NEW_PLUS_MOD) + ["CHANGELOG.md"]`、L1656 `git diff --name-only --diff-filter=MD d0cc94d` 三行变化。本计划 §1/§2/§7 中「v1.3 / 1792 行 / 93,475 字节 / `f1e0f14c…`」为初版记录；首跑与全部终态证据以 **v1.5 块（`a2ca7bfd…`）** 为准。
- 首跑期间曾出现两类并发时序事件，均非交付物缺陷，原始日志保留在 raw 目录：
  - REQ 并发编辑与 v1.3 C8 判定缺陷：`C1-C9-first-interrupted-v13.log`（AC2 因 REQ 文件被并发修改 FAIL；AC8 因 v1.3 块未加 `--diff-filter=MD` 把提交后新增文件误判为 MOD6 之外 — 该缺陷由 v1.4/v1.5 修复）。
  - 审校报告并发落盘：`C1-C9-first-attempt2-domain-review-race.log`（AC2 因领域审校文件在快照窗口内写入 FAIL，其余 AC1、AC3–AC8 PASS）、`C1-C9-first-attempt3-terminated.log` 与 `C1-C9-first-attempt4-terminated.log`（进程被外部终止，未产出判定）。
- 静默窗口首跑产物：`C1-C9-first.log`（AC1–AC8 PASS；AC9 FAIL 仅缺 QA 报告与合规审校报告，EXIT=1）、`EXTRA-first.log`（E1–E4、E6–E11、E13 PASS；E5 FAIL 为 QA 脚本字符串/整数比较缺陷，E12 FAIL 为审校并发写入与并行 pytest 生成的 `scripts/__pycache__` 字节码文件，均非交付物问题；修正后终态复跑见 `EXTRA-final.log`）。
- CI 证据补充：修复提交 `ea1cb2e` 的分支 `workflow_dispatch` run 52429108781（conclusion success，11 个工作流步骤全 success，`Run gitleaks` `no leaks found`，`HISTORY_SCAN PASS` commits=33 / blobs=305 / current_files=268，`EVAL_ALL PASS 11/429`，`719 passed`）与 run 52424354766（`d67ba42`）共同作为只读 CI 证据。
