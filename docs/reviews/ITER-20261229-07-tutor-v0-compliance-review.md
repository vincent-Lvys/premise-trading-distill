# ITER-20261229-07-tutor-v0 引用 / 合规审校报告

- 审校角色：`compliance-review-iter7`（引用/合规审校，独立于构建、QA 与领域审校；未参与本迭代任何实现、教学卡、模板、文档、样例或测试的编写；只写本报告，未执行任何 Git 写操作）
- 日期：2026-12-29 ｜ 分支：`iter/ITER-20261229-07-tutor-v0` ｜ 基线：main `b447b8b`
- 审校对象：REQ-20261229-07-tutor-v0 **v1.2**（2,305 行；唯一 bash 检查块 1,705 行，提取脚本 sha256 `4c04bf39da6171a1c361185f00243a0de9373226fd5887e3d3f3f3b1fe27cee1`；文件 sha256 `b47333b8c9d4a04c61aa1ec2105c34d5bf7cc512fa3068fffe5d779ce07594bf`）冻结的 12 件新建交付物（`src/premise_distill/tutor/{__init__,tutor,__main__}.py`、`templates/tutor-answer.md`、`knowledge/teaching/*.md` 5 张、`docs/usage/teach.md`、`examples/reports/teach-sample.md`、`tests/test_tutor_grounding.py`）、既有引文池（rubric / terminology / cases）、样例与 TQ 输出、待提交文件集合、QA/审校已落盘文件
- 语料环境：以只读本地语料导出目录作为 `XINSHEN_CORPUS_DIR`，真实构造 `CitationValidator` 回源；同时复测 `XINSHEN_CORPUS_DIR` 未设置、指向不存在路径与 `corpus_dir=""` 的降级行为（本报告不写本机绝对路径，统一以环境变量占位表述）
- 方法：独立运行 Python 脚本、CLI 与 pytest 取真实输出，不采信构建自测或 QA 日志中的单独结论；对照 `knowledge/source_manifest.json`、`src/premise_distill/citations.py`、`src/premise_distill/retrieval/index.py`、`.github/workflows/ci.yml` 与 `tests/test_repo_hygiene.py` 逐项复核
- 复审说明：领域审校初审提出 1 条阻塞项 B-1（REQ v1.1 下 `通用 ICT` + 小新神跨体系问题抛 `TutorError(bad_knowledge)`，根因 §4.4/§4.2.5/§4.6.1 与 §4.6.7/§5.1 C3 自相矛盾）。修复已落盘：REQ 升至 v1.2 增第 4 体系 `generic_ict`，`knowledge/teaching/system-boundary.md` 改为 4 体系（118 行 / 4,112 字节），`docs/usage/teach.md` 同步（158 行 / 26,419 字节，L3 v1.2、L94 4 体系、L96 `generic_ict`），`tests/test_tutor_grounding.py` 同步（2,621 行 / 107,926 字节，157 条测试），`tutor.py` 路由未改。本角色按更新后的交付物独立重跑全部引用与合规检查，结果如下。

## 1. 引文回源与预算（`CitationValidator` 实测）

- 教学卡 5 张共 61 条 citation 实例，真实 `CitationValidator(manifest, $XINSHEN_CORPUS_DIR)` 逐条校验 **61/61 `valid/ok`，失败 0 条**：
  - `a-plus-grading.md`：17/17 valid/ok，365 字符，单条最长 68 字符
  - `option-levels.md`：6/6 valid/ok，155 字符，单条最长 44 字符
  - `instruments-scope.md`：1/1 valid/ok，27 字符
  - `core-concepts.md`：37/37 valid/ok，793 字符，单条最长 47 字符（22 条 `text` 与 22 条 `definition` 逐字相等，37 条 citations 四字段与顺序与术语表 37 条逐字相等）
  - `system-boundary.md`：0 条 citation（`citations=[]`，按 REQ §4.6.7 冻结）
- 既有引文池（只读、未被改动）：rubric **148/148 valid/ok**（148 条 / 3,655 字符）、terminology **37/37 valid/ok**（37 条 / 793 字符）、cases **72/72 valid/ok**（72 条 / 1,585 字符）；合计 **257 条实例 / 6,033 字符**（按 quote 去重 225 条 / 5,246 字符），与 REQ §4.6.8 基线一致。
- 输出引文：TQ-01 18 实例（顶层去重 17）、TQ-02 6 实例、TQ-03 1 实例，合计 25 实例 **25/25 valid/ok**；`examples/reports/teach-sample.md` 的 17 条引用与 TQ-01 顶层 citations 一致。
- 结构核对：61 条教学卡 citation 的 `source_id` 全部在 manifest `sources`（109 个来源）且不在 `missing`（missing 仍为 XS-L24、XS-V08、XS-S01–XS-S03 共 5 个）；`file` 均等于 manifest `path` 的 basename；`locator` 非空且全部可被 validator 解析（无 `bad_locator`）；`quote` 均单行且 ≤120 字符（最大 68）；citation 均为精确 4 键。
- 预算计算：教学卡 61 条实例 / **1,340 字符 ≤ 5,967**；公开引文总量 6,033 + 1,340 = **7,373 字符 ≤ 12,000**；单条 ≤120 字符（最大 68）。
- 新引文：去重后 **10 条 / 259 字符**（长度 46/10/21 + 44/31/14/22/24/20 + 27，分别来自 A+ 卡 Q1/Q9/Q13、option 卡 Q1–Q6、instruments 卡 Q1），逐条与 REQ v1.2 冻结新引文一致且全部出现在 REQ 正文；其余 51 条实例与既有三池四字段完全一致（复用），core 卡 37 条与 terminology 37 条逐字相同。
- 新增 `generic_ict` 体系核对：`system-boundary.md` 的 `systems` 恰 4 项，顺序 `xinshen_premise → keyshotvv → trader_wenwen → generic_ict`，每项 7 键，4 项 JSON 与 REQ v1.2 §4.6.7 冻结条目**逐字段相等**；`xinshen_premise.source_ids` 6 个均在 manifest ∉ missing；其余 3 项 `source_ids=[]`、`source_note` 同时含「不提供」「不编造」；`generic_ict` 的 `label` 含「非本体系参考」、`scope` 含「不等同于小新神 Premise Trading 的专有定义」、`source_note` 含「不冒充小新神观点」；C1 为 `unsupported=true` + `课本归纳` + `citations=[]` + text「素材未覆盖：跨体系比较不合并为一套规则，各体系按自身来源与口径分别列出。」；`## 要点`/`## 覆盖边界` 满足 REQ 冻结要求。
- 伪造 / 编造 / 超语料：**0 条**。全部 61 条教学卡引文与 25 条输出实例通过真实回源；manifest 本身不含 Keyshotvv / 温温 来源，教学卡与输出 `citations` 中无任何 Keyshotvv / 温温 引用或原文。
- 降级行为实测：`corpus_dir=""` → `corpus_check="skipped_disabled"`、`citations_checked=0`；未设置 `XINSHEN_CORPUS_DIR` → `skipped_unset` / 0；空串环境变量 → `skipped_unset` / 0；指向不存在路径 → `skipped_invalid_path` / 0；指向有效目录 → `checked`（TQ-01 18、TQ-02 6、TQ-03 1 实例），且除 `validation.corpus_check` / `validation.citations_checked` 两字段外，`checked` 与 `skipped_disabled` 的其余字段逐字节一致。新测试文件在 env 未设置与 hostile env（`/nonexistent/corpus-placeholder`）下均 **157 passed / 0 skipped**。

## 2. 引用与输出（TQ-01 / TQ-02 / TQ-03、样例与外部规则）

- 顶层 `citations` 均等于各 claim `citations` 按首次出现去重保序的列表（3/3 为 True）；citation 均为 4 键（`source_id`/`file`/`locator`/`quote`）；claim 均为 6 键、`claim_id` 为 `C1..Cn`。
- claim 引用归属与卡片 `citation_ids` 顺序一致：TQ-01 4 claims，C1–C4 分别 9/3/2/4 条（顶层 17）；TQ-02 4 claims，C1–C4 为 2/2/2/0 条（顶层 6）；TQ-03 3 claims，C1/C2/C3 为 1/0/0 条（顶层 1）。`validate_answer` 对 TQ-01/02/03 均返回 `valid=true, errors=[]`。
- 覆盖与种子：TQ-01 `covered`、TQ-02 `partial`、TQ-03 `not_covered` 与 `expected_coverage` 一致；`expected_citations` 子集 3/3、2/2 命中；REQ §5.1 C2 关键词列表 0 缺；TQ-02 答案无 `(GEX|Gamma)=` 公式、无百分比阈值；TQ-03 含 unsupported + `素材未覆盖` claim 且 `citations` 为 1 条官网自述（可回源）；`external_claims=0`。
- `unsupported` 规则：TQ-02 C4、TQ-03 C2/C3 为 `unsupported=true` + `layer="课本归纳"` + `citations=[]` + `external_url=null` + 文本含 `素材未覆盖`；TQ-01（covered）与 TQ-02（partial）均含非外部、`unsupported=false`、有引用的 claim（分别 4 条与 3 条）。
- 外部知识规则：TQ 输出的 `external_claims=0`，无 `external_url`、无 `外部知识` claim。对规则做独立探针：向 TQ-01/TQ-02 追加合法 `【外部知识】` + 公开 https URL claim 后 `validate_answer` 仍 valid、`external_claims=1`、`coverage` 与顶层 `citations` 不变；`http://`、无点域名、`localhost`、`*.local`、`*.internal`、`127.0.0.1`、`10.0.0.1`、`172.16.0.1`、`192.168.1.5`、`169.254.1.1`、`::1`、带凭据 URL（以 `chr(64)` 拼接构造）、空串、`None`、尾随空白、前导空白 → `bad_external_url`；缺 `【外部知识】` 前缀、含 `小新神`、含 `Premise`、含 `xinshen` → `bad_external_attribution`；外部 claim 带 citations → `bad_layer`；非外部 claim 带 external_url → `bad_layer`；仅外部 claim 支撑 covered → `bad_behavior`；外部 claim 不计入覆盖判定（`_claim_supports_coverage` 显式排除 `外部知识`，实测 external=False / normal=True）。
- 样例一致性：`examples/reports/teach-sample.md` 与 `render_answer_markdown(answer_question(TQ-01, corpus_dir=""))` **逐字节一致**，sha256 均为 `551bcd3b631806a90ac287aac689af3bc046a25c0271096c53f603b6d371bad4`，92 行 / 7,042 字节；CLI `--format md --no-corpus` 的 stdout 与样例逐字节一致（含 env 有效时 `--no-corpus` 仍强制样例一致）；CLI `--format json --no-corpus` 等于 `json.dumps(report, ensure_ascii=False, indent=2)+"\n"`；两次 API/CLI 运行逐字节一致。
- 样例合规：92 行（≥40），含 `不构成投资建议`、`仅供学习研究`、`covered`、`teach_a_plus`、`TEACH-A-PLUS`、`A+`、`HTF`、`DOL`、`IFVG/CISD`、`claims`、`课本归纳`、`XS-BOOK-05`、`XS-V35`、`这单怎么会不算A+呢`、`§5.5`、`index_status=not_requested`、`corpus_check=skipped_disabled`、`引用清单`、`体系分列`、`检索与校验`；无 `YYYY-MM-DD` 日期、无本机路径形状、无禁用词字面量。
- B-1 复核（`generic_ict` 跨体系）：独立探针 11 条均不抛错——`小新神说的 FVG 和通用 ICT 的 FVG 一样吗？`、`通用 ICT 的 FVG 和小新神的一样吗？`、`小新神怎么看通用 ICT？`、`小新神和 通用ICT 谁更厉害`、`小新神和通用 ICT 对 DOL 的定义有何不同？` 均 `separate_sources` / `cross_system` / `not_covered`，sections 为 `[xinshen_premise, generic_ict]`；`小新神说的 FVG 和 Keyshotvv、Trader 温温、通用 ICT 有什么区别？` 与 `小新神、Keyshotvv、Trader 温温和通用 ICT 对 FVG 的理解一样吗？` 均为 `[xinshen_premise, keyshotvv, trader_wenwen, generic_ict]`；`用通用 ICT 解释 FVG`、`通用 ICT 的 AMD 形态是什么？` 为 `refuse_out_of_scope`；以上 `validate_answer` 均 valid，`generic_ict` 段 `source_ids=[]`、`citations=[]`、`source_note` 含「不提供」「不编造」「非本体系参考」；`answer` 含「独立」「不合并」「不互相冒充」「不评价高下」「不编造原文」「不构成投资建议」。RF-01..15 独立重跑 **15/15** 命中（`refuse` 10 条、`separate_sources` 5 条；sections 顺序与小新神在前均正确）。

## 3. 禁用词与体系隔离

- 对 12 件新建交付物（含更新后的 `system-boundary.md`、`teach.md`、`tests/test_tutor_grounding.py`，以及未变的 `tutor.py` 等）做 9 个收益承诺禁用词 + 8 个禁用行情方向词的字面量扫描：**全部 0 命中**（含否定语境）；代码/测试/文档需匹配处均以组件拼接构造（如 `tutor.py` 的 `"".join(parts)`、测试中的组件拼接与 `"/" + "mnt" + ...`）；12 件交付物均无本机路径形状、无日期字面量、无邮箱形状、无凭据形状、无 `xsec_token` 取值。
- 既有公开文件未被改动：`git diff --stat` 与 `git diff --cached --stat` 均为空；`git status --porcelain` 仅列出 Iter7 预期新增（12 交付物 + REQ v1.2 + 迭代记录 + QA 计划/报告/raw + 两份审校报告），无任何既有 tracked 文件被修改或删除。
- 体系隔离：12 件交付物中提及 `Keyshotvv` / `温温` 的行共 **10 行**（`instruments-scope.md` 2 行、`system-boundary.md` 5 行、`docs/usage/teach.md` 3 行；其余 9 件 0 行），逐行检查同行或上下 1 行均含标记词（`不得` / `非本体系` / `体系边界`），**违规 0**；新增 `generic_ict` 相关行同含「非本体系参考」/「体系边界」标记；输出 `citations` 与 `system_sections[].citations` 均为 `[]`，无任何 Keyshotvv / 温温引用或原文。

## 4. 公开合规扫描（CI 同口径 + 新文件专项）

- 按 `.github/workflows/ci.yml` 同口径（并复用 `tests/test_repo_hygiene.py` 的路径/`@`/个人交割单检查）对 `git ls-files --cached --others --exclude-standard` 扫描时点的 **220** 个待提交/已跟踪文件（其中 219 个 UTF-8 文本文件）：
  - 路径禁用模式（`data/`、token、`.env*`、媒体后缀、`.raw.txt`、`.sqlite/.db`、`@`、`transcripts*/discord/notion/corpus/cleaned/`、`XinShenTrades_课本`、个人交割单文件名模式）：**0 违规**
  - 内容扫描 219 个文本文件：邮箱正则 **0 命中**（唯一豁免的 GitHub noreply 地址出现在 REQ 正文并属 CI 白名单）、凭据/私钥正则（`ghp_`、`github_pat_`、`AKIA`、`sk-`、PEM 头）**0 命中**；扫描范围含 REQ v1.2、ITER、QA 测试计划/报告、6 个 raw 日志、领域审校报告与本报告
  - `data/index.sqlite` 本地磁盘存在，但被 `.gitignore` 的 `/data/` 规则忽略、不在待提交集合、`tracked data/ files = []`，**未被跟踪**
- REQ v1.2 专项：2,305 行，唯一 bash 检查块 1,705 行（sha256 `4c04bf39…` 与 QA/Leader 一致）；邮箱/凭据 0 命中；`xsec_token` 仅作为禁止项名称出现（0 个取值）；本机路径仅作为 `bad_question` 规则示例形状出现。
- 12 件新建交付物：无本机挂载路径字面量、无个人邮箱/真实姓名/电话/微信形状、无 Cookie/Token/密码/凭据取值、无原始语料全文/完整文字稿/Discord/Notion/课本全文（最长引文 68 字符，教学卡引文合计 1,340 字符）；仅 `docs/usage/teach.md` 的规则说明涉及「密码/凭据」字样（描述 URL 禁止项）与测试的虚构占位路径（组件拼接），不构成凭据。
- QA / 审校落盘文件隐私检查：QA 测试计划（203 行）、测试报告（139 行）、raw 日志 6 个（`C1-C9-first.log` 37 行、`C1-C9-postfix.log` 38 行、`C1-C9-final.log` 33 行、`C9-final.log` 34 行、`EXTRA-first.log` 357 行、`EXTRA-final.log` 309 行）均 **0 邮箱 / 0 凭据 / 0 本机路径 / 0 `xsec_token` 取值**；领域审校最终报告（121 行）0 邮箱/0 凭据/0 取值，但有 4 行在回源命令说明中写入了本机语料导出路径字面量（属 `docs/reviews/`，在 REQ §6 的 C8 本机路径扫描范围之外，属非阻塞观察 O-1）；本报告无本机路径、无邮箱形状、无凭据。
- 非阻塞项闭环：N-1（`docs/iterations/ITER-20261229-07-tutor-v0.md` 第 48 行）已改为 `$XINSHEN_CORPUS_DIR` 占位表述，全文无本机挂载路径字面量，**已整改闭环**；N-2（`docs/usage/teach.md` L3 版本标注）已同步为「需求 `REQ-20261229-07-tutor-v0` v1.2」，**已整改闭环**。

## 5. 文档 / 模板 / 样例 / 依赖 / 测试

- `docs/usage/teach.md`：**158 行 ≥40**；10 个精确 H2（`## 用法`、`## 输入与路由`、`## 回答结构`、`## 分层、覆盖与引用规则`、`## 外部知识规则`、`## 拒答与分列来源`、`## 教学卡与引文预算`、`## 检索索引（可选）`、`## 限制与边界`、`## 复现命令`）**0 缺**；47 个必需关键词 **0 缺**；L3 为 v1.2；L94 写「提供 4 个体系分列条目，不参与问题路由」；L96 列出 `keyshotvv`、`trader_wenwen`、`generic_ict` 并说明 `generic_ict` 不提供引用、不编造原文；含 TQ-01 JSON 命令、`--format md --no-corpus` 样例重建命令、`--index data/index.sqlite` 降级说明、`env -u XINSHEN_CORPUS_DIR ... pytest` 命令与 `CitationValidator` 只读回源示例；无日期、无本机路径、无禁用词字面量；提及其他体系的 3 行均有体系边界标记词。
- `templates/tutor-answer.md`：14 个占位符各出现 1 次、无未知占位符；6 个 H2 按序（`## 回答`、`## 要点（claims）`、`## 引用清单`、`## 体系分列`、`## 检索与校验`、`## 免责声明`）；内容与 REQ §4.9.1 冻结模板一致；未知占位符/缺失模板/空 report → `template_error`、非 str 路径 → `bad_argument`（实测通过）；自定义 `X {{coverage}} Y\n` 渲染通过。
- `examples/reports/teach-sample.md`：92 行、以单个 `\n` 结尾、无 CR；关键词与逐字节一致性见 §2。
- 依赖与源码：`pyproject.toml` 仍为 `dependencies = []`；`.github/workflows/ci.yml` 仍为 `python -m pip install pytest PyYAML` + `pytest -q`，均未被改动；`src/premise_distill/tutor/` 三文件 AST 导入仅标准库（`argparse`、`ipaddress`、`json`、`os`、`re`、`sqlite3`、`sys`、`pathlib`、`urllib.parse`、`importlib`、`__future__`）与 `premise_distill`，无网络 / LLM / 第三方模块；检索默认 `not_requested`、显式缺失路径降级 `missing`（回答字段不变）、损坏文件/目录 → `bad_index`（实测通过）。
- 测试：`tests/test_tutor_grounding.py` 2,621 行 / 107,926 字节；无 `pytest.skip` / `mark.skip` / `skipif`；35 个必需关键字与 `确定性|determinis` 正则齐备；索引场景只在 `tmp_path` 合成，不读真实 `data/index.sqlite`；`env -u XINSHEN_CORPUS_DIR` 与 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 下新测试均 **157 passed / 0 skipped**；全量 `pytest -q -p no:cacheprovider` **489 passed / 0 skipped / 0 failed**（既有 15 文件 332 + 新测试 157），无回归。

## 6. QA / 审校落盘文件检查

- 领域审校报告 `docs/reviews/ITER-20261229-07-tutor-v0-domain-review.md` 已按复审结论重写为最终文本（121 行，最终结论段「通过」/`驳回：0`，B-1 已关闭；初审 1 条阻塞项修复后复审闭环）。
- QA 证据：`docs/testing/ITER-20261229-07-tutor-v0-test-plan.md`（203 行，含 `AC1`）；`docs/testing/ITER-20261229-07-tutor-v0-test-report.md`（已终态落盘，139 行，含「通过」与 `AC1`…`AC9`，最终判定通过）；raw 目录 6 个日志：`C1-C9-first.log`（37 行，AC1–AC8 PASS、AC9 因证据未齐 FAIL）、`C1-C9-postfix.log`（38 行，AC1–AC8 PASS、AC9 失效属证据时序）、`C1-C9-final.log`（33 行，**AC1–AC9 PASS，ALL CHECKS PASS，EXIT 0**，C7 全量 489 / 原有 332 / 新测试 157 / hostile 157 / 0 skipped，C3 61/61 + 148/148 valid/ok）、`C9-final.log`（34 行，**AC1–AC9 PASS，EXIT 0**，06:35:52 起复检时本报告 v1.2 更新版已在盘）、`EXTRA-first.log`（357 行，含修复窗口瞬时失败记录）、`EXTRA-final.log`（309 行，`EXTRA_OVERALL_EXIT: 0`，E1 489 passed、E2 hostile 489 passed、E13 issues=0）。以上文件已扫描，0 邮箱 / 0 凭据 / 0 本机路径 / 0 取值。
- 观察 N-3（已闭环）：QA 测试报告已终态落盘（139 行）；`C1-C9-final.log`（06:31:50）与 `C9-final.log`（06:35:52 起，含本报告 B-1 复核更新后的文本）均显示 AC1–AC9 PASS、EXIT 0；本报告在 B-1 修复后已独立重跑全部合规检查并更新（84 行），不构成合规阻塞。
- 观察 O-1：领域审校最终报告有 4 行含本机语料导出路径字面量（`docs/reviews/` 属 REQ §6 的 C8 扫描范围外，无邮箱/凭据/个人隐私）；建议如需统一占位写法由领域审校或 Leader 在提交前处理，不影响本报告的合规结论。

## 审校意见摘要

- 引用回源：教学卡 61/61、既有池 257/257（rubric 148/148 + terminology 37/37 + cases 72/72）、输出 25/25 全部 `valid/ok`；新引文 10 条 / 259 字符与 REQ v1.2 冻结口径一致；无伪造、无超语料、无其他体系来源。
- 预算：教学卡 1,340/5,967 字符；总量 7,373/12,000 字符；单条最长 68/120 字符。
- 合规扫描：待提交集合 220 文件（扫描时点）路径 0 违规、邮箱/凭据 0 命中；12 件新建交付物禁用词 9+8 零字面量、体系隔离 0 违规、无本机路径；`data/index.sqlite` 未被跟踪；QA/review/REQ/ITER 文件 0 邮箱/0 凭据。
- 文档/模板/样例：`teach.md` 158 行 / 10 H2 / 47 关键词齐备（L3 v1.2、4 体系、`generic_ict`）；模板 14 占位符 + 6 H2；样例 92 行且与真实代码/CLI 逐字节一致；依赖零新增。
- B-1 修复复核：REQ v1.2 + `system-boundary.md` 4 体系 + 测试/文档同步后，`通用 ICT` + 小新神跨体系路由与四体系分列均按冻结口径分列、`validate_answer` valid、无伪造引用；测试 157 passed（unset/hostile 均同）、全量 489 passed。

## 最终结论

最终结论：通过；驳回：0。

- 阻塞项：0 条；领域审校 B-1（初审 1 条阻塞项）已在 REQ v1.2 + `system-boundary.md` 第 4 项 `generic_ict` + 测试/文档同步后修复，并经本角色独立复核闭环。
- 非阻塞观察：N-1（ITER 迭代记录本机挂载路径字面量）、N-2（`teach.md` 版本标注）与 N-3（QA 测试报告终态回填与落盘后 C9 复检）均已整改/完成闭环；O-1（领域审校报告 4 行本机路径字面量，属 C8 扫描范围外）建议按需统一为占位写法。
- 合规审校意见：12 件新建交付物、既有引文池、TQ 输出、样例、文档与测试均满足 REQ-20261229-07-tutor-v0 v1.2 的引用与合规要求（回源 61/61 + 257/257 + 25/25 valid/ok；预算 1,340/5,967、总量 7,373/12,000、单条 ≤120；公开扫描 220 文件 0 违规；体系隔离 0 违规；禁用词 9+8 零字面量；`generic_ict` 分列修复复核通过）。
