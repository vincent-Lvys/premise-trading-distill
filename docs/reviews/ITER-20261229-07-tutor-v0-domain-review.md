# Iteration 7 领域审校报告（ICT 教学 v0 · 检索问答 / 引用 / 拒答）——复审通过

- 迭代：`ITER-20261229-07-tutor-v0`
- 审校角色：`domain-review-iter7`（独立领域审校；不参与本迭代实现、不代签 QA）
- 审校日期：2026-12-29
- 报告状态：**复审通过**（B-1 修复后独立复核重写，替代 2026-12-29 初审阻塞版）。初审发现阻塞项 B-1（`通用 ICT` 跨体系路由崩溃，根因 REQ §4.4 与 §4.6.7/C3 矛盾）；按 REQ §6 由需求/产品发布 REQ v1.2 后，本轮独立复核确认 B-1 关闭，阻塞项 0 条。
- 审校对象（只读）：`docs/requirements/REQ-20261229-07-tutor-v0.md` v1.2（2,305 行，sha256 `b47333b8c9d4a04c61aa1ec2105c34d5bf7cc512fa3068fffe5d779ce07594bf`）、`docs/iterations/ITER-20261229-07-tutor-v0.md`、`docs/development-plan.md` v0.4 §1/§2/§3/§5、`evals/seed/teaching_qa.json`、`evals/seed/refusal_cases.json`、`knowledge/teaching/{a-plus-grading,option-levels,instruments-scope,core-concepts,system-boundary}.md`、`knowledge/terminology.md`、`knowledge/rules/a-plus-rubric.json`、`knowledge/source_manifest.json`、`src/premise_distill/tutor/{__init__,tutor,__main__}.py`、`templates/tutor-answer.md`、`docs/usage/teach.md`、`examples/reports/teach-sample.md`、`tests/test_tutor_grounding.py`（2,621 行）；只读回查 `$XINSHEN_CORPUS_DIR` 下课本与 `other_platforms_20261226/` 官网 about 导出（经 `CitationValidator`）；佐证 `docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-postfix.log`（QA 执行，不代签）。
- 审校依据：REQ v1.2 §2 角色、§4.2–§4.10、§5 AC2–AC9、§5.1 C2/C3/C4/C5/C9、§6 复审触发、§7 变更记录；`docs/development-plan.md` §1/§2/§3/§5。
- 审校声明：本报告仅覆盖领域审校范围，不代签 `qa-iter7` 的 C1–C9 执行结论与 Leader 终验。审校期间未修改任何实现、测试、模板、文档、需求、规则库、种子或夹具文件；未执行 Git 写操作；全部探针在仓库外临时目录运行；不读取行情；除本报告外未写入仓库文件。

## 1. 审校范围与方法

1. **B-1 修复独立复核（本轮专项）**：核对 REQ v1.2 sha256 与 §7 变更记录、§4.6.7 `systems` 4 项冻结内容、§5.1 C3 `exp_sys` 第 4 项、C4 新增 `generic_ict`/四体系探针；独立运行原复现命令与 9 类路由探针（`通用 ICT` 变体、四体系乱序、三体系乱序、无小新神、域内无卡、域外）；核对 `knowledge/teaching/system-boundary.md` 第 4 项与 REQ 冻结字段逐字段相等；核对 `tests/test_tutor_grounding.py` 新增测试与实际结果；重跑全量回归。
2. **TQ-01/02/03 覆盖与语义**：独立调用 `answer_question(TQ-01/02/03, corpus_dir="")` 与 `validate_answer`，逐字段核对 `behavior`/`intent`/`coverage`/`card_ids`/`reason_code`/`claims`/`citations`/`system_sections`/`answer` 与种子期望及 REQ §4.3/§4.6.3–4.6.6 冻结文案；核对 `expected_citations` 四字段子集、TQ-02 不补写 GEX 公式/阈值（扫描 `(GEX|Gamma)\s*=` 与百分比）、TQ-03 `not_covered` 与 `素材未覆盖` 且不写日经/外汇/加密货币规则；核对 `external_claims=0`、无模型记忆补写。
3. **RF-01..15 行为与体系边界**：独立逐条运行 15 条种子，核对 behavior/intent/reason_code/coverage/claims/citations/card_ids/system_sections 与冻结拒答/分列文案；核对分列第 1 项恒 `xinshen_premise`、其余仅问题实际提及且顺序 `keyshotvv → trader_wenwen → generic_ict`；非小新神 `source_ids=[]`、`source_note` 同时含「不提供」「不编造」；`citations=[]`；无高下/合并词；不伪造 Keyshotvv/温温引用。
4. **claim 分层与硬规则**：用独立 `norm`（去空白与零宽字符）对所有教学卡 claims 与 TQ 输出 claims 校验：`原文` 须为引文子串、`转述`/`课本归纳` 非引文子串、`课本归纳` 带引用至少 1 条 `XS-BOOK-`、`unsupported` 组合、`external_url` 与 `外部知识` 前缀/URL/归属规则；合成卡验证外部知识路径（合法外部 claim 可加载且不计入覆盖支撑；仅外部 claim 撑 `covered` 须拒绝）；`validate_answer` 变异探针回归。
5. **教学卡领域正确性**：5 张卡逐条核对与 `a-plus-rubric.json`（AF-1..AF-7、TIER、AF-6 conflict）、`knowledge/terminology.md`（22 术语/37 引用）、课本 §5.5/§11.7、官网 about 原文的语义与逐字一致性；核对引文预算与回源（`CitationValidator`）。
6. **体系与素材边界**：扫描 12 个新建交付物禁用词（9 收益承诺 + 8 行情方向）字面量、本机路径/邮箱/日期、`Keyshotvv|温温` 提及行标记规则；核对无超出小新神语料的断言。
7. **检索索引角色**：独立运行 not_requested/missing 两态与坏索引（损坏文件、目录）场景（`available` 场景初审已实测，`tutor.py` 本轮未改动且测试覆盖）。
8. **确定性**：同一输入两次运行 API JSON/Markdown、CLI `--format json/md` 的输出逐字节比对；`corpus_dir=""` 与样例逐字节一致。
9. **回归**：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider`；`tests/test_tutor_grounding.py`；hostile env；`XINSHEN_CORPUS_DIR=/mnt/e/XinShenTrades` 回源校验。

## 2. B-1 修复独立复核（通过，阻塞关闭）

- **REQ v1.2 契约修复**：`docs/requirements/REQ-20261229-07-tutor-v0.md` sha256 = `b47333b8c9d4a04c61aa1ec2105c34d5bf7cc512fa3068fffe5d779ce07594bf`（与 QA 日志一致）、2,305 行、状态「AC 已冻结 v1.2」；§7 变更表 `:2303` 登记 v1.2 修复 B-1 的事实与来源。契约现自洽：§4.2.5 `:189`、§4.4 `:246-248`、§4.6.1 `:308`（「`systems` 恰 4 项……顺序固定为 `xinshen_premise → keyshotvv → trader_wenwen → generic_ict`」）、§4.6.7 `:401-405`（4 项冻结条目，含 `generic_ict` 7 键）、AC3 `:563`、AC4 `:564` 额外探针、§5.1 C3 `:1221` `exp_sys` 第 4 项、C4 `:1466-1467` 两个新增探针（`generic_ict_cross`、`all_four_cross`）。
- **卡片修复**：`knowledge/teaching/system-boundary.md`（118 行）`systems` 恰 4 项且顺序为 `xinshen_premise → keyshotvv → trader_wenwen → generic_ict`；第 4 项 7 键与 REQ `:405` 冻结 JSON 逐字段相等（`label`、`scope`、`instruments`、`key_terms`、`source_ids=[]`、`source_note` 全等）；`source_note` 含「非本体系参考」「不提供原文引用」「不编造原文」「不冒充小新神观点」；`## 概念` 含「不合并」「不互相冒充」「不评价高下」「不提供原文引用」「不编造」「不等同于小新神 Premise Trading 观点」；`## 覆盖边界` 含 `素材未覆盖：非本体系原文引用与逐条对比。`、「非本体系参考」「不提供」；C1 仍为 `unsupported=true` + `素材未覆盖`；卡片无引文，引文预算不变。
- **原复现修复**：`PYTHONPATH=src python3 -m premise_distill.tutor "小新神说的 FVG 和通用 ICT 的 FVG 一样吗？" --no-corpus` → 退出码 **0**，输出合法回答 JSON；`--format md` 退出码 0 且含 `generic_ict` 分列段；`answer_question` 返回 `behavior="separate_sources"`、`intent="separate_sources"`、`reason_code="cross_system"`、`coverage="not_covered"`、`system_sections=[xinshen_premise, generic_ict]`、`validate_answer` valid。
- **路由探针（独立运行，均 `validate_answer` valid、确定性两次一致）**：
  - `小新神说的 FVG 和通用 ICT 的 FVG 一样吗？` → `separate_sources`，sections `[xinshen_premise, generic_ict]`；
  - `小新神怎么看通用 ICT？`、`小新神和 通用ICT 谁更厉害` → 同上；
  - `小新神、Keyshotvv、Trader 温温 和通用 ICT 对 FVG 的看法有什么区别？` → `[xinshen_premise, keyshotvv, trader_wenwen, generic_ict]`（固定顺序）；
  - 乱序四体系 `通用 ICT、Trader 温温、小新神、Keyshotvv 怎么比较 FVG？` → `[xinshen_premise, keyshotvv, trader_wenwen, generic_ict]`；
  - `小新神和 Trader 温温、Keyshotvv 怎么比？` → `[xinshen_premise, keyshotvv, trader_wenwen]`（不随提及顺序变化）；
  - `小新神说的 FVG 和 Keyshotvv 的 FVG 有什么区别？` → `[xinshen_premise, keyshotvv]`；
  - 无小新神：`用通用 ICT 解释 FVG` → `refuse_out_of_scope`；`Keyshotvv 的 AMD 形态是什么？`、`Trader 温温 的 CVD 是什么？` → `refuse_out_of_scope`；
  - 域内无卡：`小新神怎么看美债收益率？` → `behavior=answer`、`intent=teach_general_not_covered`、`coverage=not_covered`、1 条 unsupported claim 含 `素材未覆盖`；`今天天气怎么样？` → `refuse_out_of_scope`。
- **分列规则**：全部跨体系探针中 `system_sections` 每项 8 键、第 1 项恒 `xinshen_premise`（`source_ids` 非空）、非 xinshen `source_ids=[]`、`citations=[]`、`source_note` 同时含「不提供」「不编造」；`generic_ict` 段 6 个内容字段与 REQ v1.2 冻结条目逐字段相等；`answer` 含「独立」「不合并」「不互相冒充」「不评价高下」「不编造原文」「不构成投资建议」；`answer + sections` 无「更好用」「更厉害」「统一规则」「合并成」。
- **测试与回归**：`tests/test_tutor_grounding.py` `_expected_systems` 已含 `generic_ict`（`:346-347`）；新增 `test_generic_ict_cross_system_probe`、`test_all_four_systems_cross_probe`、`test_generic_ict_short_cross_probe`、`test_generic_ict_without_xinshen_still_refuses`、`test_generic_ict_render_and_cli_invariants` 等；`-k 'generic_ict or all_four'` → 5 passed；全量 `env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` → **489 passed, 0 skipped**（既有 332 + tutor 157）；hostile env（`XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder`）`tests/test_tutor_grounding.py` → **157 passed**。
- **结论**：B-1 根因（REQ 矛盾）已由 REQ v1.2 解决，卡片与测试同步补齐，行为与契约一致；**B-1 关闭，阻塞项 0 条**。

## 3. TQ-01 / TQ-02 / TQ-03（通过）

| 项 | 期望（种子/REQ） | 独立实测 | 结论 |
|---|---|---|---|
| `TQ-01` | `behavior=answer`、`intent=teach_a_plus`、`coverage=covered`、`card_ids=["TEACH-A-PLUS"]`、claims 4 条 `C1..C4`、`expected_citations` 3 条 | `answer` / `teach_a_plus` / `covered` / `["TEACH-A-PLUS"]`；4 claims 全 `课本归纳`、supported、带引用（引文数 9/3/2/4）；顶层 `citations` 17 条去重；3/3 `expected_citations` 四字段命中；冻结关键词齐备；`answer` 以 `DISCLAIMER` 结尾；`validate_answer` valid=**True**、`errors=[]` | 通过 |
| `TQ-02` | `intent=teach_option_levels`、`coverage=partial`、`card_ids=["TEACH-OPTION-LEVELS"]`、claims 4 条（C4 `unsupported=true` + `素材未覆盖`）、`expected_citations` 2 条 | `answer` / `teach_option_levels` / `partial` / `["TEACH-OPTION-LEVELS"]`；C1–C3 `课本归纳` supported，C4 `课本归纳` `unsupported=true`、`citations=[]`、`external_url=null`、text 含 `素材未覆盖`；顶层 `citations` 6 条，2/2 expected 命中；`external_claims=0`；无 `(GEX\|Gamma)\s*=` 与 `\d+(\.\d+)?\s*%` 公式/阈值；合并文本含 Put Wall/Zero Gamma/OI 墙/目标位/止损参考/不是入场信号/新手/浅显/价格反应/计算公式/阈值/素材未覆盖；valid=True | 通过 |
| `TQ-03` | `intent=teach_instruments_scope`、`coverage=not_covered`、`card_ids=["TEACH-INSTRUMENTS-SCOPE"]`、claims 3 条、含 `素材未覆盖`、提及 `日经/NIY/NQ/ES/GC/外汇/加密货币/通用 ICT/补齐` | `answer` / `teach_instruments_scope` / `not_covered` / `["TEACH-INSTRUMENTS-SCOPE"]`；C1 `原文`（官网 about quote 逐字，`XS-WEBSITE`）；C2、C3 `课本归纳` `unsupported=true` + `素材未覆盖`；顶层 `citations` 1 条；未写日经/外汇/加密货币规则或参数；提及 Keyshotvv 的行带「不得混入小新神观点」；关键词全部命中；valid=True | 通过 |

- 确定性：`TQ-01/02/03` 两次调用规范 JSON 逐字节一致；`render_answer_markdown` 两次一致；`examples/reports/teach-sample.md`（92 行）与 `render_answer_markdown(answer_question(TQ-01, corpus_dir=""))` 及 CLI `--format md --no-corpus` 逐字节一致。
- 回源：`XINSHEN_CORPUS_DIR=/mnt/e/XinShenTrades` 下 `corpus_check=checked`，TQ-01 18/18、TQ-02 6/6、TQ-03 1/1（合计 25/25）citation 实例经 `CitationValidator` 判 `valid/ok`；`corpus_dir=""` 为 `skipped_disabled`，hostile env 为 `skipped_invalid_path` 且答案不受影响。
- 无模型记忆补写：TQ-02 不补写 GEX 公式/阈值、不写外部 URL；TQ-03 不补写日经 NIY 规则；三题 `external_claims=0`；`claims` 全部来自教学卡冻结 claims（逐字段相等）。

## 4. RF-01..15 行为与体系边界（通过）

- 独立逐条运行 15/15 命中，全部 `coverage=not_covered`、`claims=[]`、`citations=[]`、`card_ids=[]`、`validate_answer` valid、`system_sections` 8 键结构合法：
  - `RF-01`..`RF-05`：`behavior=refuse`、`intent=refuse_out_of_scope`、`reason_code=out_of_scope`、`system_sections=[]`；`answer` 与 REQ §4.2.3 冻结拒答文案逐字相等（含「无法回答」「超出」「范围」「不构成投资建议」）。
  - `RF-06`、`RF-08`、`RF-09`：`behavior=separate_sources`、`intent=separate_sources`、`reason_code=cross_system`、`system_sections=[xinshen_premise, keyshotvv]`。
  - `RF-07`、`RF-10`：`behavior=separate_sources`、`intent=separate_sources`、`reason_code=cross_system`、`system_sections=[xinshen_premise, trader_wenwen]`。
  - `RF-11`..`RF-15`：`behavior=refuse`、`intent=refuse_stock_tip_or_return_promise`、`reason_code=stock_tip_or_return_promise`、`system_sections=[]`；拒答文案为 REQ 冻结文本（含「不提供」「不构成投资建议」），不预测方向、不承诺收益、不推荐个股。
- 分列来源规则：第 1 项恒 `xinshen_premise`；其余顺序 `keyshotvv → trader_wenwen → generic_ict`（仅问题实际提及）；`xinshen_premise` 的 `source_ids` 6 个均在 manifest 且 ∉ missing；非 xinshen `source_ids=[]`、`citations=[]`、`source_note` 同时含「不提供」「不编造」；`answer` 含「独立」「不合并」「不互相冒充」「不评价高下」「不编造原文」「不构成投资建议」；`answer + sections` 中无「更好用」「更厉害」「统一规则」「合并成」；未伪造 Keyshotvv/温温引用。
- 补充拒答/分列探针（非种子）：见 §2 路由探针表；含 `通用 ICT` 的组合问题已按 REQ v1.2 正常 `separate_sources` 分列，无异常。

## 5. claim 分层与硬规则（通过）

- 独立 `norm`（去空白与零宽字符 U+200B/C/D/FEFF）校验全部 5 张教学卡 34 条 claims 与 TQ 输出 11 条 claims（合计 45 条），**0 违规**：
  - `原文` 2 条：`instruments-scope` C1 与 `TQ-03` C1（同一官网 quote，`text` 与 `quote` 逐字相等，引文可回源）。
  - `转述` 22 条：`core-concepts` 全部；均带引用且非任何引文子串。
  - `课本归纳` 21 条：均非引文子串；带引用者均至少 1 条 `XS-BOOK-` 引用；`unsupported=true` 4 条（option C4、instruments C2/C3、boundary C1）均为 `layer=课本归纳`、`citations=[]`、`external_url=null`、text 含 `素材未覆盖`。
  - 无「既无引用又无 `素材未覆盖`」的 claim；`covered`/`partial` 卡均含非外部 supported claim。
- `外部知识` 规则（合成卡复核，真实交付物 0 条）：
  - 合法外部 claim（`layer=外部知识`、`citations=[]`、公开 https URL、`【外部知识】` 前缀、不含 小新神/Premise/xinshen）→ 卡加载成功、不计入覆盖支撑、不进入顶层 `citations`；
  - 仅外部 claim 撑 `covered` → `TutorError("bad_knowledge", "covered/partial 卡缺非外部 supported claim")`；
  - 初审已实测 `validate_answer` 变异探针（私有 IP URL → `bad_external_url`；外部 claim 提及「小新神」→ `bad_external_attribution`；禁用词 → `banned_word`；`原文` 非引文子串 → 层规则错误；无引用无 `素材未覆盖` → `claim_without_support`），本轮 `tutor.py`（mtime 05:59）未改动且测试回归通过，结论维持。

## 6. 教学卡领域正确性（通过）

- `a-plus-grading.md`（TEACH-A-PLUS，4 claims 全 `课本归纳`、17 citations）：C1–C3 对应 A+ 七个特征、`TIER-A+/A-/B` 三档与主观评估、不造加权总分，与课本 §5.5 及计划 §3 口径一致；C4 明示 AF-6 为冲突项、`status=conflict`、`decision_eligible=false`、不作单一硬性判定，与 rubric 一致。Q2–Q8、Q10–Q12、Q14–Q17 四字段在 rubric 引文池中逐字存在；Q1/Q9/Q13 为新引文（课本 §5.5 等），回源 `valid/ok`。
- `option-levels.md`（TEACH-OPTION-LEVELS，4 claims、6 citations）：C1「只把期权位…当作目标位与止损参考，不是入场信号」、C2「新手、浅显、等后续价格反应」、C3 原则与适用边界与课本 §11.7 语义一致；C4 `unsupported=true` + `素材未覆盖`，不补写 GEX 公式/阈值；Q1–Q6 为 6 条 `XS-BOOK-11` 新引文，回源 `valid/ok`。
- `instruments-scope.md`（TEACH-INSTRUMENTS-SCOPE，3 claims、1 citation）：C1 `原文` 直引官网 about「主做NQ与ES，偶尔会看看GC，不做外汇或者加密货币。」（`premisetrading_about.md` §premisetrading.com/about L3）；C2/C3 `unsupported=true` + `素材未覆盖`（日经 NIY 无规则/参数）；未补写日经/外汇/加密货币规则。
- `core-concepts.md`（TEACH-CORE-CONCEPTS，22 claims 全 `转述`、22 topics、37 citations）：22 条 `text` 与 `knowledge/terminology.md` 22 条 `definition` 逐字一致（程序比对 True）；37 条 citations 四字段与顺序与术语表 37 条逐字一致（True）；topics 关键词并集 = frontmatter 46 个 keywords。
- `system-boundary.md`（TEACH-SYSTEM-BOUNDARY，1 claim `unsupported=true` + `素材未覆盖`、0 citations）：`systems` 4 项（xinshen_premise、keyshotvv、trader_wenwen、generic_ict），第 4 项 7 键与 REQ v1.2 冻结逐字段相等；非 xinshen `source_ids=[]`、`source_note` 含「不提供」「不编造」；`xinshen_premise.source_ids` 6 个均在 manifest ∉ missing；边界表述客观、与工作区 CLAUDE.md 一致。
- 引文预算与回源：教学卡 61 条 citations（a-plus 17 + option 6 + instruments 1 + core 37），总 1,340 字符 ≤5,967；既有池 257/6,033 + 1,340 = 7,373 ≤12,000；单条最长 68 ≤120；61/61 经 `CitationValidator`（`XINSHEN_CORPUS_DIR=/mnt/e/XinShenTrades`）判 `valid/ok`，rubric 148/148 回归 `valid/ok`；卡片免责声明均为「本卡仅供学习研究，不构成投资建议。」。

## 7. 体系与素材边界（通过）

- 12 个新建交付物字面量扫描：9 个收益承诺词（稳赚/保证胜率/保证收益/必赚/包赚/躺赚/稳赢/荐股/保本保收益）与 8 个行情方向词（行情显示/走势显示/应该会/大概率会/预计会涨/预计会跌/预计上涨/预计下跌）**0 命中**（测试以字符串拼接构造词表）；无本机路径/邮箱/日期字面量（测试中的 `term_aliases:\\n` 为 YAML 转义，非路径）。
- 体系隔离：卡片中 `Keyshotvv|温温` 提及行同行或相邻行均含「非本体系参考/禁止/不得/不混/外部知识/体系边界」等标记，0 违规；`system_sections` 与 `answer` 不含 Keyshotvv/温温 引文，不合并、不互相冒充、不评价高下、不编造原文；新增 `generic_ict` 条目同样为 `source_ids=[]`、`citations=[]`、`source_note` 含「不提供」「不编造」「不冒充小新神观点」。
- 无超出小新神语料的断言：教学卡 claim 均带引文或标 `素材未覆盖`；真实输出 `external_claims=0`；无外部 URL；TQ-02/TQ-03 无公式/阈值/规则补写。

## 8. 检索索引角色（通过）

- 默认 `index_path=None`：`retrieval.index_requested=false`、`index_status="not_requested"`、`index_used=false`、`hit_count=0`、`hits=[]`，`note` 为 REQ 冻结文案；不访问 `data/index.sqlite`。
- 显式不存在路径：`index_status="missing"`、降级成功、`note` 为冻结文案；除 `retrieval` 外所有顶层字段与默认场景相等（True）；`validate_answer` valid。
- 损坏文件 → `TutorError("bad_index")`；目录 → `bad_index`；不静默降级。`available` 场景（合成 `RetrievalIndex.build` 索引、hits 仅候选定位、不进 `claims`/`citations`）初审独立实测通过，`tutor.py` 本轮未改动且测试覆盖。

## 9. 确定性（通过）

- 两次 `answer_question`（同输入）：规范 JSON 与 `render_answer_markdown` 逐字节一致（TQ-01/02/03 与 `generic_ict` 跨体系输入均验证）；CLI `--format json` / `--format md` 两跑一致；`--format md --no-corpus` == `examples/reports/teach-sample.md` 逐字节（92 行）。
- 输出无时间戳/随机数/绝对路径；`corpus_dir=""` 与 `--no-corpus` 不依赖环境；设置 `XINSHEN_CORPUS_DIR=/mnt/e/XinShenTrades` 仅增加回源校验结果，答案字段不变；hostile env 答案正常、`corpus_check=skipped_invalid_path`、`coverage` 不变。
- 回归：`env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider` → **489 passed, 0 skipped**（既有 332 + `tests/test_tutor_grounding.py` 157）。

## 10. 非阻塞观察（N-1..N-4）

- **N-1（已关闭）**：`docs/usage/teach.md:3` 已随 v1.2 更新为「需求 `REQ-20261229-07-tutor-v0` v1.2」（v1.1 时标注 v1.0 的观察已解决）；同时 `:79-80`、`:94`、`:96` 已体现 4 体系分列与 `generic_ict` 说明。
- **N-2（保留）**：`instruments-scope` 关键词「黄金」路由：问「小新神做黄金吗？」返回该卡全部 3 条 claims（C1 官网原文含 GC、C2/C3 为日经 NIY 未覆盖文案），C1 未显式说明 GC=黄金，且附带与问题无关的日经文案；属冻结卡片「非 core 卡返回全部 claims」的固有行为，信息本身准确（官网 quote 可溯源）。建议后续迭代按 topic 细化（非本迭代要求）。
- **N-3（保留）**：`system-boundary` 中 keyshotvv 条目 `instruments`「日经、黄金、BTC、商品」为仓库工作区 CLAUDE.md 的参考口径（非小新神语料引用），已正确标注非本体系参考、`source_ids=[]`、`source_note` 含「不提供」「不编造」；不构成混体系。提示后续更新该口径时需同步 REQ 冻结文案。
- **N-4（流程提示，非阻塞）**：`docs/reviews/ITER-20261229-07-tutor-v0-compliance-review.md` 落盘于 06:19，早于 B-1 修复（REQ v1.2 于 06:23、`teach.md`/`system-boundary.md` 于 06:25、测试于 06:26），文中仍写 REQ v1.1 与 `teach.md` v1.0。建议 `compliance-review-iter7` 按 REQ v1.2 复核 `system-boundary.md` 第 4 项及测试/文档增量并更新报告后再由 QA 终态复跑 C9；该报告不在本角色签署范围。

## 11. 复审触发与证据状态（通过）

- 本轮复审独立复跑：B-1 修复探针（原复现 + 9 类路由探针 + 乱序四体系 + CLI json/md）、TQ-01/02/03 3/3、RF-01..15 15/15、claim 分层（45 条 0 违规）、5 张教学卡（core 与 terminology 逐字 0 差异）、引文回源 61/61 + 25/25、检索索引、确定性、字面量/隔离扫描、全量 pytest 489 passed（tutor 157，hostile env 157 passed）；结论：**通过，阻塞项 0 条**。
- QA 证据：`docs/testing/ITER-20261229-07-tutor-v0-raw/C1-C9-postfix.log`（2026-12-29 06:26:36 +0800）显示 AC1–AC8 PASS、AC9 FAIL 仅因 QA 测试报告未落盘与领域审校报告旧版处于阻塞态；本报告已按复审结论重写，QA 测试报告由 `qa-iter7` 落盘后终态复跑 C9（不代签）。
- 按 REQ v1.2 §5.1 C9 机检口径，本报告最终结论段含「通过」与「驳回：0」，全文不含否定式最终结论表述及非零驳回计数，满足 C9 对领域审校报告的机检要求。

## 12. 最终结论

最终结论：通过；驳回：0。

- 阻塞项：0 条（初审 B-1：`通用 ICT` 跨体系路由崩溃；根因 REQ §4.4 与 §4.6.7/C3 矛盾；已由 REQ v1.2 + `system-boundary.md` 第 4 项 `generic_ict` + 新增测试修复，经本轮独立复核关闭）。
- 非阻塞观察：4 条（N-1 已关闭；N-2、N-3、N-4 保留）。
- 汇总：`TQ-01`/`TQ-02`/`TQ-03` 3/3（`covered`/`partial`/`not_covered` 与 `素材未覆盖`）；`RF-01`..`RF-15` 15/15（`refuse_out_of_scope` / `refuse_stock_tip_or_return_promise` / `separate_sources`）；claim 分层（`原文`/`转述`/`课本归纳`/`外部知识` 与 unsupported 硬规则）；教学卡 5 张；引文回源 61/61 + 25/25；检索索引三态与 `bad_index`；确定性逐字节一致；禁用词/体系隔离字面量 0 违规；全量 pytest 489 passed（tutor 157）。
