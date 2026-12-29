# ITER-20261229-09：Iteration 9 — 全量评测 + CI 门禁 + 开源发布 v0.1

- 日期：2026-12-29
- 状态：**立项 / 开发中**
- Leader：主会话（team-lead）
- 迭代类型：评测/CI/文档/发布迭代（分支 `iter/ITER-20261229-09-eval-release`，从 main `d0cc94d` 创建）
- 需求 ID 与 AC：`REQ-20261229-09-eval-release`（待 `req-author-iter9` 撰写并冻结）
- 计划依据：`docs/development-plan.md` v0.4 §4.1（门禁）、§5 Iteration 9（阶段三：评测固化与开源发布）、§6（最终产物清单 / v0 发布物）、§7（角色与流程）
- 触发：用户 2026-12-29 指示按整个开发计划连续开发、做好测试，直到全部功能完成（Iteration 1–8 已完成并推送；Iteration 9 为计划最后一步）

## 参与角色（team agents）

| 角色 | agent | 职责 / 独立性 |
|---|---|---|
| Leader（统筹） | 主会话（team-lead） | 立项、分配、组织需求/实现/QA/审校、按冻结 AC 终验、迭代记录与汇报、提交/合并/推送、创建 tag `v0.1.0` 与 GitHub Release；不写本迭代实现/AC/测试，不代签 QA/审校 |
| 需求/产品 | `req-author-iter9` | 撰写并冻结 REQ/AC：全量评测套件口径与阈值、`evals/results/v0.1.0.json` 结构、`docs/evals/eval-report-v0.1.md`、CI 完整门禁（含干净 clone + `make demo`、卫生扫描、gitleaks、全历史 + n-gram 指纹扫描）、README/CONTRIBUTING/SECURITY/THIRD_PARTY_NOTICES/LICENSE/CHANGELOG、发布清单（tag/Release 由 Leader 在合并且 CI 绿后执行）、测试与单 bash 检查块；不实现 |
| 评测/历史扫描工程师（构建） | `build-eval-iter9` | `evals/run_all.py` 全量评测套件（引用/检索/拒答/规则三态/教学/复盘/确定性/禁用词/demo 等，具体套件与阈值由 REQ 冻结）、`evals/results/v0.1.0.json`、`docs/evals/eval-report-v0.1.md`、全历史 + n-gram 指纹与提交卫生扫描脚本（及必要的指纹数据文件，不含原文）、相关测试 |
| CI/发布工程（构建） | `build-ci-iter9` | `.github/workflows/ci.yml` 完整门禁（pytest、全量评测、干净 clone + `make demo`、`git ls-files` 卫生/隐私扫描、gitleaks、全历史扫描）、`Makefile` 必要目标（如 `eval`/门禁目标，由 REQ 冻结）、gitleaks 配置（如需）、相关测试 |
| 文档/发布材料（构建） | `build-docs-iter9` | `README.md`（v0.1.0 状态、三能力、安装 Skill、`make demo`、用法、评测、边界/隐私/许可/免责声明）、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`、`LICENSE`（校验/必要补全，保持代码 MIT + 文档 CC BY 4.0）、`CHANGELOG.md`（Iter9 条目与 `[0.1.0]` 发布节）、相关测试 |
| 独立测试/QA | `qa-iter9` | 按冻结 AC 写测试计划、独立提取并执行检查块、独立复跑全量评测/干净 clone `make demo`/历史扫描/gitleaks（或以 REQ 冻结的等价方式）、保存原始日志、出测试报告；非构建角色 |
| 领域审校 | `domain-review-iter9` | 独立审校全量评测口径与结果（阈值、指标、引用可解析/编造来源/检索 recall@5/拒答/规则三态/确定性/禁用词）、评测报告与 README/发布说明的领域准确性（不夸大能力、不混体系、不构成投资建议、不承诺收益）、发布材料与实现一致；不参与实现 |
| 引用/合规审校 | `compliance-review-iter9` | 独立复核全历史 + n-gram 指纹扫描、gitleaks、隐私/邮箱/凭据/本机路径（新增文件）、引用回源与预算、禁用词、体系隔离、第三方法律与 LICENSE/THIRD_PARTY_NOTICES、干净 clone 验证、CI 门禁与发布清单；不参与实现 |

> 计数：≥7 个不同子 agent + 主会话 Leader；QA 与全部构建不同 agent；领域审校与引用/合规审校均独立于构建与 QA。

## 内容范围

**范围**（`docs/development-plan.md` v0.4 §5 Iteration 9）：

1. **全量评测**（评测左移后的全量回归）：
   - 以既有种子与资产为输入：`evals/seed/citation_cases.json`（10）、`evals/seed/retrieval_queries.json`（20）与 `evals/retrieval_golden.json`（20 正例 + 6 负例）、`evals/seed/refusal_cases.json`（15）、`evals/seed/rule_tristate_cases.json`（9）、`evals/seed/teaching_qa.json`（3）、`evals/seed/record_review_case.json`、`evals/seed/synthetic_ledger.csv`、`knowledge/` 知识资产、`skills/premise-trading/` 与 `examples/demo/`。
   - 门禁指标（计划 §5 Iteration 9）：引用可解析率 100%、编造来源 0、检索 recall@5 ≥ 0.90、拒答 100% 含「素材未覆盖」且不编引用、规则三态一致率 100%、同输入输出逐字节一致、禁用词 0；具体套件划分、命令与阈值口径由 REQ 冻结（`evals/run_all.py` 扩展全量套件或等价入口；纯标准库、无原始语料可跑、CI 可用）。
   - 产物：`evals/results/v0.1.0.json`（确定性、仅聚合指标与来源指纹，不含原文/本机路径/运行时时间戳）、`docs/evals/eval-report-v0.1.md`（与 JSON 数字一致，写清方法、阈值、通过/失败、环境、复现命令、局限与免责声明）。
2. **CI 完整门禁**（`.github/workflows/ci.yml`）：
   - 在既有 pytest / schema / `git ls-files` 卫生隐私扫描基础上固化：全量评测门禁（阈值硬判定）、干净 clone（无原始语料、无 `data/`）执行 `make demo` 并校验 5 产物、gitleaks（0 命中；action 或固定版本二进制，具体由 REQ 冻结）、全历史扫描（含 n-gram 指纹：无原始语料/隐私/凭据入历史；提交信息带 `[ITER-...]`；作者/提交者邮箱为 noreply 白名单）。
   - 本地（无 `make`、无 `gitleaks`）须有 REQ 冻结的等价执行口径，保证 QA 可在本机独立复现并在报告中如实记录（真实 `make demo` 与 gitleaks 由 CI 覆盖并回填证据）。
3. **全历史扫描 + n-gram 指纹**（脚本 + 测试）：
   - 扫描全部历史提交（树路径、blob 文本、提交元数据）：禁止路径（`data/`、原始语料/转写、媒体、个人交割单等）、个人邮箱/凭据形状、n-gram 指纹命中（以 REQ 冻结的指纹方案：从只读语料派生的哈希指纹数据文件入库时不含原文；若本地 `$XINSHEN_CORPUS_DIR` 可用可现算交叉验证）；不得把原始语料文本、完整文字稿、Discord/Notion/课本全文写入仓库或指纹文件。
   - 已知历史事实（Leader 核实，供 REQ 定口径）：30 个提交作者/提交者均为 `vincent-Lvys <42958499+vincent-Lvys@users.noreply.github.com>`，全部提交信息含 `[ITER-`；全历史非白名单邮箱形状 0 命中；既有历史/树中存在早期文档与旧 raw 日志里的本机挂载路径与 `/home/<user>/` 路径字面量（`CLAUDE.md`、`.claude/agents/*`、`docs/archive/*`、早期 docs/reviews 与 docs/testing raw 日志，属既有范围外记录，非原始语料/隐私/凭据）；REQ 须明确全历史扫描对既有路径字面量的口径（不要求重写历史）。
4. **开源发布材料**：
   - `README.md`（重写为 v0.1.0：三能力与状态、快速开始（pytest / `evals/run_all.py` / `make demo` / 安装 Skill / 可选真实语料流程）、目录结构、评测与门禁、边界与隐私、许可、贡献、免责声明；不得夸大、不得收益承诺、不得混体系）；
   - `CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md`（第三方短引文权利归原作者、原视频/社区内容边界、无第三方代码依赖）、`LICENSE`（保持代码 MIT + 文档/知识卡 CC BY 4.0，必要时补全版权行）；
   - `CHANGELOG.md`：追加 Iter9 条目，并按 Keep a Changelog 整理 `[0.1.0] - 2026-12-29` 发布节（汇总 Iter0–9 主要交付；日期由 REQ 冻结）；版本号与 `pyproject.toml` 等由 REQ 决定（`0.1.0`）；
   - 发布清单与证据：tag `v0.1.0` + GitHub Release 由 **Leader** 在合并入 main 且 CI 绿后创建（本迭代唯一允许打 tag/Release 的迭代）；REQ 冻结 Release 标题/正文要点/验证命令（`gh release view`、`git ls-remote --tags`）。
5. **测试与检查块**：
   - 新测试（纯合成/公开知识资产、无 `$XINSHEN_CORPUS_DIR` 可跑、hostile env 通过、0 skipped）：全量评测套件、结果 JSON 与报告 schema/确定性/阈值、历史与 n-gram 扫描（合成正反例）、CI 配置契约、文档关键词、许可/合规扫描；原有 586 tests 零回归。
   - REQ §5.1 单 bash 检查块：`AC<n> PASS/FAIL` + `ERR` 行，提交前/提交后均可判定；不联网、不写仓库（/tmp 除外）；不依赖 tag/Release 已存在（发布动作记入 ITER 交付后复核）；适配本机无 make / 无 gitleaks 的等价口径。

**范围外**：修改既有 `src/` 业务语义（除非 REQ 冻结的必要最小修复）、新增原始语料、改写 Git 历史、重命名/删除既有公开资产（除非 REQ 冻结的必要修正）、真实行情/下单/LLM 改写、打 tag 以外的 GitHub 设置变更；tag `v0.1.0` 与 Release 由 Leader 执行。

## 关键约束（Leader 预先告知，写入 REQ 冻结）

- **仓库卫生**：tracked 路径不得含 `data/` 目录段、`token` 片段、`@`、`.sqlite/.db`、媒体后缀、`.raw.txt`、`transcripts*/discord/notion/corpus/cleaned/` 目录段、`XinShenTrades_课本`；文件名末段不得以 `trade(s)`/`ledger`/`交割单` 开头（除 `tests/fixtures/synthetic/` 前缀）。新交付物路径须不触发；临时输出放 gitignored 或 `/tmp`。
- **合规**：新建公开文件不得出现 9 个收益承诺类禁用词与 8 个行情方向词字面量（否定语境也不豁免；需要匹配时用字符串拼接）；提及 `Keyshotvv`/`温温` 的行同行或上下 1 行须含标记词 `禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系`；新建公开文档/脚本/测试不写本机绝对路径（挂载根字面量、`/home/<user>/`，统一 `$XINSHEN_CORPUS_DIR` 指代）；无个人邮箱/真实姓名/Cookie/Token/密码/凭据；无原始语料全文/完整文字稿/Discord/Notion/课本全文/真实交割单；demo 数据纯合成；必须有「仅供学习研究，不构成投资建议」类声明。
- **引用**：公开引用只来自既有知识资产短引（总量预算 7,373/12,000 不变、不新增原始语料长引文）；不得编造引用；`CitationValidator` 回源 valid。
- **指纹/历史扫描**：n-gram 指纹数据只存哈希、不含原文，不得把语料文本以任何形式（含长于短引预算的片段）写入仓库；全历史扫描须对既有提交只读、不重写历史。
- **CI 门禁**：`.github/workflows/ci.yml` 保持 `permissions: contents: read`、不依赖私有 secret；新增步骤只用公开 action / 固定版本工具 / 标准库脚本；不得在 CI 中读取原始语料。
- **检查块**：REQ §5.1 单 bash 块，可在仓库根直接执行、不联网、不写仓库（/tmp 除外），AC 编号 + `AC<n> PASS/FAIL` + `ERR` 行；含 QA/审校证据检查（最终结论段机检严格匹配通过、不含不通过、含 `驳回：0`，全文无「最终结论：不通过」与非零「驳回：N」，证据未落盘/未入待提交集合即 FAIL）；提交前（`git ls-files --cached --others --exclude-standard`）与提交后（`git ls-files`）均可判定。
- **AGENTS 规则**：所有子 agent 不做 Git 写操作；QA 与审校输出分别写 `docs/testing/` 与 `docs/reviews/`；子 agent 只在各自负责路径写文件。

## 输入证据

- `docs/development-plan.md` v0.4 §4.1、§5 Iteration 9、§6、§7
- Iteration 0–8 产物：`src/premise_distill/`、`knowledge/`、`evals/`、`scripts/`、`skills/premise-trading/`、`examples/demo/`、`docs/usage/*`、`docs/evals/*`、`docs/iterations/ITER-20261229-08-skill-demo.md`
- 当前仓库状态：main `d0cc94d`（253 tracked 文件、30 提交、无 tag、无 Release）；`evals/run_all.py` 仅 `schema` 套件；`README.md` 仍为 Iteration 0 描述；`LICENSE` 已含 MIT + CC BY 4.0；尚无 `CONTRIBUTING.md`/`SECURITY.md`/`THIRD_PARTY_NOTICES.md`
- `evals/seed/*.json`、`evals/retrieval_golden.json`、`evals/results/*.json`、`evals/schema/*.json`
- `tests/test_repo_hygiene.py`、`tests/test_email_scan.py`、`.github/workflows/ci.yml`
- Iteration 8 QA/审校报告范本：`docs/testing/ITER-20261229-08-skill-demo-{test-plan,test-report}.md`、`docs/reviews/ITER-20261229-08-skill-demo-{domain,compliance}-review.md`

## 后续记录

- 开发/QA/审校完成后由 Leader 在本文件实填 QA 摘要、审校结果、逐条验收、失败/遗留、产物路径与交付后复核（含合并、CI 绿、tag `v0.1.0` 与 GitHub Release 证据）。
