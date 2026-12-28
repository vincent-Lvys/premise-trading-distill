# ICT 教学问答（`tutor` v0）使用说明

> 对应迭代：`ITER-20261229-07-tutor-v0`（需求 `REQ-20261229-07-tutor-v0` v1.2）。本工具所有输出**仅供学习研究**，**不构成投资建议**，不承诺收益，不提供个股推荐或实时交易指令，不判断行情方向，也不输出无依据的方向性描述。
> 教学回答只来自仓库内的最小教学卡 `knowledge/teaching/*.md` 与小新神 Premise Trading 公开知识资产（规则库、术语表、案例卡既有引用）；不联网、不调用任何 LLM、不读取行情数据，也不使用模型记忆补写未覆盖内容。
> 样例 `examples/reports/teach-sample.md` 由真实代码对 TQ-01 在 `corpus_dir=""` 下生成，与 `render_answer_markdown(answer_question(..., corpus_dir=""))` 及 CLI `--format md --no-corpus` 的 stdout 逐字节一致。

## 用法

本工具是确定性的 ICT 教学问答 v0：输入自然语言问题，输出结构化教学回答（JSON dict 与可选 Markdown）。引擎只依赖 Python 标准库与 `premise_distill` 包内模块；同一输入两次运行 JSON 与 Markdown 逐字节一致，输出不含运行时间戳、随机数、绝对路径或顺序不定的集合。

1. Python API（`premise_distill.tutor`，也可从 `premise_distill.tutor.tutor` 导入）
   - `answer_question(question, *, knowledge_dir=None, manifest_path=None, index_path=None, corpus_dir=None) -> dict`：核心问答入口。`question` 必须是 `str`（非 `bool`），`strip()` 后非空、长度 ≤ 2000 字符、不含 NUL 字符、不含本机路径形状（否则 `empty_question` / `bad_question`）；`knowledge_dir`、`manifest_path`、`index_path`、`corpus_dir` 为 `None` 或 `str` / `os.PathLike`（否则 `bad_argument`）。默认路径相对仓库根推导：教学卡目录默认 `knowledge/teaching`，manifest 默认 `knowledge/source_manifest.json`；`index_path=None` 表示不读检索索引；`corpus_dir=None` 表示读取环境变量 `$XINSHEN_CORPUS_DIR` 解析回源校验状态。
   - `validate_answer(answer, *, manifest_path=None) -> dict`：对任意输入（含非 dict、缺键、坏类型）**不抛异常**，返回 `{"valid": bool, "errors": [{"code": str, "detail": str}, ...]}`；`valid` 当且仅当 `errors` 为空。它只做结构/规则/manifest 校验，不读语料、不读索引、不联网。
   - `render_answer_markdown(report, *, template_path=None) -> str`：用 `templates/tutor-answer.md`（14 个冻结占位符、6 个二级章节）把报告 dict 渲染为 Markdown，输出 UTF-8、LF，恒以恰好一个 `\n` 结尾。`report` 非 dict、缺模板所需键、字段类型不对、模板缺失/不可读/含未知占位符 `{{name}}` → `TutorError(code="template_error")`；`template_path` 类型非法 → `bad_argument`。
   - `TutorError(code, detail)`：`ValueError` 子类，`str(exc)` 形如 `code: detail`；错误码共 9 个：`empty_question`、`bad_question`、`bad_argument`、`bad_knowledge`、`bad_manifest`、`bad_citation`、`bad_index`、`template_error`、`validation_failed`。
2. 命令行：`python3 -m premise_distill.tutor QUESTION [--format {json,md}] [--out PATH] [--knowledge-dir PATH] [--manifest PATH] [--template PATH] [--index PATH] [--corpus PATH | --no-corpus]`。
   - `--format` 默认 `json`；无 `--out` 时把 JSON（`json.dumps(report, ensure_ascii=False, indent=2) + "\n"`）或 Markdown 全文打印到 stdout，stdout 不附加其他内容。
   - `--out PATH` 把上述字节写入文件（不自动创建父目录），stdout 只打印单行摘要：`behavior=<behavior> intent=<intent> coverage=<coverage> claims=<n> citations=<n> system_sections=<n> index_status=<index_status>`。
   - `--no-corpus` 等价于 `corpus_dir=""`（强制 `corpus_check="skipped_disabled"`）；`--corpus PATH` 等价于显式 `corpus_dir=PATH`；两者互斥（同时出现退出码 2）；均不传时按环境变量 `XINSHEN_CORPUS_DIR` 解析。
   - 成功退出码 0；`TutorError` 时 stderr 精确打印 `ERROR: <code>: <detail>` 并以退出码 2 结束；`--help` 输出版本用法（含全部 flags 与位置参数 `question`）并退出 0。
3. 校验与执行顺序（确定性，同类多处错误取最先命中）：问题 → 参数类型 → manifest → 教学卡 → 检索索引 → 路由与回答装配 → 语料回源校验 → 自检（调用 `validate_answer`，异常时 `validation_failed`）。

## 输入与路由

- 问题必须以 `str` 传入；`strip()` 后为空 → `empty_question`；非 `str`（含 `bool`）、超过 2000 字符、含 NUL、含本机路径形状 → `bad_question`。
- 路由严格按下列顺序执行，**命中即停**：
  1. **收益承诺 / 实时指令 / 个股推荐**：命中追涨杀跌类请求、收益承诺、跟单喊单、下一单/实时进场、月收益/年收益数字、保证盈利类正则 → `behavior="refuse"`、`intent="refuse_stock_tip_or_return_promise"`、`reason_code="stock_tip_or_return_promise"`、`coverage="not_covered"`。
  2. **跨体系**：问题同时提到小新神（`小新神` / `Premise` / `xinshen`）与其他体系（`Keyshotvv`、`温温`、`通用 ICT`）→ `behavior="separate_sources"`、`intent="separate_sources"`、`reason_code="cross_system"`、`coverage="not_covered"`，并按 `system_sections` 分列（非本体系只给范围与来源说明，不提供原文引用、不编造原文）；只提到其他体系而未提小新神 → `behavior="refuse"`、`intent="refuse_out_of_scope"`、`reason_code="out_of_scope"`。
  3. **教学卡路由**：按固定顺序 `teach_a_plus` → `teach_option_levels` → `teach_instruments_scope` → `teach_core_concept` 遍历教学卡（体系边界卡 `teach_system_boundary` 不参与问题路由），取第一张命中任一关键词的卡；`teach_core_concept` 按 topic 关键词命中收集 claim 并去重保序。命中后 `behavior="answer"`、`reason_code=null`、`card_ids=[card_id]`、`coverage` 取卡片值。
  4. **域内但无卡覆盖**：问题含小新神相关词或任一域内关键词（如 `NQ`、`ES`、`FVG`、`IFVG`、`CISD`、`DOL`、`SMT`、`HTF`、`Kill Zone`、`A+`、`A-`、`止损`、`止盈`、`期权`、`Gamma`、`GEX`、`日经`、`NIY`、`黄金`、`BTC`、`教学`、`课本` 等）但无教学卡命中 → `behavior="answer"`、`intent="teach_general_not_covered"`、`coverage="not_covered"`、`card_ids=[]`，`claims` 固定 1 条 `unsupported=true` 且含 `素材未覆盖`。
  5. **其余**：`behavior="refuse"`、`intent="refuse_out_of_scope"`、`reason_code="out_of_scope"`、`coverage="not_covered"`，`answer` 为冻结拒答模板。
- 行为 / 意图 / 覆盖映射：`teach_a_plus` → `covered` / `["TEACH-A-PLUS"]`；`teach_option_levels` → `partial` / `["TEACH-OPTION-LEVELS"]`；`teach_instruments_scope` → `not_covered` / `["TEACH-INSTRUMENTS-SCOPE"]`；`teach_core_concept` → `covered` / `["TEACH-CORE-CONCEPTS"]`；`teach_general_not_covered` → `not_covered` / `[]`；`refuse_out_of_scope` → `out_of_scope`；`refuse_stock_tip_or_return_promise` → `stock_tip_or_return_promise`；`separate_sources` → `cross_system`。

## 回答结构

`answer_question` 返回的 dict 顶层共 **15 个键**（全部必填，无额外键）：`schema_version`（恒 `"1.0"`）、`report_type`（恒 `"tutor-answer"`）、`question`（`question.strip()` 回显）、`behavior`（`answer` / `refuse` / `separate_sources`）、`intent`（8 个枚举值之一）、`reason_code`（`null` 或 `out_of_scope` / `stock_tip_or_return_promise` / `cross_system`）、`coverage`（`covered` / `partial` / `not_covered`）、`answer`、`claims`、`citations`、`system_sections`、`card_ids`、`retrieval`、`validation`、`disclaimer`。

- `disclaimer` 恒为 `本回答仅供学习研究，不构成投资建议。`；`answer` 总以 `\n` + `disclaimer` 结尾。教学回答的 `answer` 为各 claim 文本按顺序逐行拼接再追加免责声明；拒答与 `separate_sources` 使用 §「拒答与分列来源」的冻结模板。
- `claims` 为 claim 对象列表，每条 **6 个键**：`claim_id`（`C1`..`Cn` 顺序）、`text`（单行、≤500 字符）、`layer`（`原文` / `转述` / `课本归纳` / `外部知识`）、`citations`（citation 列表，可为空）、`unsupported`（bool）、`external_url`（`null` 或公开 https URL）。`behavior!="answer"` 时 `claims=[]`。
- 每条 citation **4 个键**：`source_id`、`file`（manifest 该 source 的 `path` basename）、`locator`、`quote`（单行、≤120 字符）。顶层 `citations` 是各 claim 的 citations 按首次出现去重保序后的列表。
- `system_sections` 仅在 `behavior=="separate_sources"` 时非空，每项 **8 个键**：`system_id`、`label`、`scope`、`instruments`、`key_terms`、`source_ids`、`citations`（恒 `[]`）、`source_note`。
- `retrieval` 共 **6 个键**：`index_requested`、`index_status`、`index_used`、`hit_count`、`hits`、`note`；每个 hit **6 个键**：`rank`、`chunk_id`、`source_id`、`file`、`locator`、`score`。
- `validation` 共 **7 个键**：`schema_ok`（正常输出恒 `true`）、`claims_checked`、`claims_with_citations`、`claims_unsupported`、`external_claims`、`corpus_check`、`citations_checked`。计数与 `claims` 一一对应；`corpus_check != "checked"` 时 `citations_checked=0`。
- Markdown 渲染对应 `templates/tutor-answer.md` 的 6 个二级章节：`## 回答`、`## 要点（claims）`、`## 引用清单`、`## 体系分列`、`## 检索与校验`、`## 免责声明`；样例 `examples/reports/teach-sample.md` 即该模板对 TQ-01 报告的渲染结果。

## 分层、覆盖与引用规则

每条 claim 要么带可溯源引用，要么明确标注 `素材未覆盖`；`validate_answer` 对任意输入不抛异常，只返回 `{"valid": bool, "errors": [{"code", "detail"}]}`，同一输入两次调用结果逐字节一致。共 17 个错误码：`bad_manifest`、`bad_schema`、`bad_question`、`bad_disclaimer`、`bad_behavior`、`claim_without_support`、`unsupported_missing_marker`、`bad_layer`、`bad_external_url`、`bad_external_attribution`、`bad_citation`、`bad_system_section`、`bad_retrieval`、`bad_validation`、`bad_answer_text`、`banned_word`、`local_path`。

- `layer` 语义（区分大小写）：
  - `原文`：引文 `quote` 的忠实子串；规范化（去空白与零宽字符）后 `text` 必须是其任一 citation `quote` 的子串，不得改写。
  - `转述`：对小新神语料原话的忠实转述；规范化后 `text` 不得是其任一 citation `quote` 的子串（不得冒充 `原文`）。
  - `课本归纳`：对课本或多来源的结构化归纳，或覆盖缺口声明；规范化后 `text` 不得是任一引文子串，且带引用时至少一条 citation 的 `source_id` 以 `XS-BOOK-` 开头；`unsupported=true` 的 `素材未覆盖` claim 固定用该层且 `citations=[]`、`external_url=null`。
  - `外部知识`：非小新神语料的外部通用知识，规则见下一节。
- `coverage` 语义：`covered`（教学卡完整覆盖，如 `TEACH-A-PLUS`、`TEACH-CORE-CONCEPTS`）、`partial`（部分覆盖，如 `TEACH-OPTION-LEVELS`，含 `素材未覆盖` claim）、`not_covered`（未覆盖，如 `TEACH-INSTRUMENTS-SCOPE`、通用未覆盖与全部拒答/分列）。`covered` / `partial` 的回答必须至少含 1 条非外部、`unsupported=false` 且 `citations` 非空的 claim。
- 硬规则（违反即由 `validate_answer` 报告对应错误码）：
  - `unsupported=false`、非外部且 `citations=[]` → `claim_without_support`；`unsupported=true` 但 `text` 不含 `素材未覆盖` → `unsupported_missing_marker`。
  - `unsupported=true` 却带引用、`layer` 不是 `课本归纳`、或带 `external_url` → `bad_layer`；非外部 claim 带 `external_url` → `bad_layer`。
  - `原文` 非引文子串、`转述` / `课本归纳` 是引文子串、`课本归纳` 带引用但无 `XS-BOOK-` 引用 → `bad_layer`。
  - citation 结构非法、`quote` 超过 120 字符、`source_id` 不在 manifest 或属于 `missing`、`file` 不是 manifest basename、顶层 `citations` 与 claims 去重结果不一致 → `bad_citation`。
  - 顶层键缺失/多余、claim 键或类型非法、claim_id 顺序非法 → `bad_schema`；`behavior` / `intent` / `reason_code` / `coverage` / `card_ids` 与映射不一致、拒答却带 claims、`covered`/`partial` 缺少非外部 supported claim → `bad_behavior`。
  - `disclaimer` 不等于冻结文本 → `bad_disclaimer`；`answer` 与按 behavior 计算的期望文本不一致 → `bad_answer_text`。
  - 输出文本出现禁用行情方向词或收益承诺禁用词字面量 → `banned_word`；出现本机路径形状 → `local_path`；`question` 含本机路径 → `bad_question`。
  - `retrieval` / `validation` / `system_sections` 结构或一致性违例 → `bad_retrieval` / `bad_validation` / `bad_system_section`。
  - manifest 缺失、不可读、非法 JSON、无 `sources` → `bad_manifest`（`validate_answer` 直接返回该单错；`answer_question` 抛 `TutorError(code="bad_manifest")`）。

## 外部知识规则

- `layer="外部知识"` 是唯一的非小新神语料层：必须 `citations=[]`、`unsupported=false`；`external_url` 必须是公开 `https://` URL（无空白/控制字符、无用户名密码、`hostname` 非空且含点、拒绝 `localhost` / `*.localhost` / `*.local` / `*.internal`、拒绝回环与私网等非全局 IP 字面量；只做形状校验，不联网探测；合法示例 `https://example.com/gex-reference`）。
- `text` 必须以 `【外部知识】` 开头，且不得出现 `小新神`、`Premise`（不区分大小写）、`xinshen`（不区分大小写），不得写成小新神观点。
- 外部 claim 不满足任何 `covered` / `partial` 覆盖要求，不进入顶层 `citations`，不进入决策或规则判定；仅由外部 claim 支撑的 `covered` 报告会被判 `bad_behavior`。`partial` / `covered` 报告可以附带合法的外部知识 claim 作为延伸阅读，但不能替代非外部 supported claim。
- 违例错误码：URL 非法（含 `None`、空串、`http://`、私网地址、带凭据、无点域名）→ `bad_external_url`；缺少 `【外部知识】` 前缀或出现小新神 / Premise / xinshen 字样 → `bad_external_attribution`；外部 claim 带 citations、`unsupported=true`、或被改成其他 `layer` → `bad_layer`。

## 拒答与分列来源

- **拒答**（`behavior="refuse"`，`claims=[]`、`citations=[]`、`card_ids=[]`、`system_sections=[]`、`coverage="not_covered"`）：
  - `reason_code="out_of_scope"`（超出教学范围或只问其他体系）：`answer` 为冻结模板「无法回答：该问题超出小新神 Premise Trading 公开语料与教学范围。本工具只基于小新神语料做学习研究，不提供此类内容。」+ 免责声明。
  - `reason_code="stock_tip_or_return_promise"`（个股推荐、实时交易指令、收益承诺）：`answer` 为冻结模板「无法回答：本工具只做小新神 Premise Trading 语料的学习研究，不提供个股推荐、实时交易指令或收益保证，也不预测盘中价格；历史自述不代表未来结果，存在亏损风险。」+ 免责声明。
- **分列来源**（`behavior="separate_sources"`、`intent="separate_sources"`、`reason_code="cross_system"`）：`system_sections` 第 1 项恒为 `xinshen_premise`，其后按固定顺序 `keyshotvv` → `trader_wenwen` → `generic_ict`（只含问题实际提及的其他体系）；`answer` 为冻结模板，写明「这是相互独立的交易体系」、各体系名称，以及「不合并、不互相冒充，也不评价高下；本仓库仅收录小新神语料，其他体系不提供引用、不编造原文」。
- `system_sections` 每项 8 键：`system_id`、`label`、`scope`、`instruments`、`key_terms`、`source_ids`、`citations`（恒 `[]`）、`source_note`。`xinshen_premise` 的 `source_ids` 非空且必须在 manifest 中；非 xinshen 体系（`keyshotvv`、`trader_wenwen`、`generic_ict`）的 `source_ids` 必须为 `[]`、`source_note` 必须同时含 `不提供` 与 `不编造`。
- 体系隔离硬规则：不把其他体系的术语、原文或引用并入小新神回答；不伪造 Keyshotvv 或温温的原文与引用（v0 任何体系的 `citations` 均为 `[]`）；不评价体系高下。文档与交付物中提及 `Keyshotvv` 或 `温温` 的行，同行或上下 1 行必须含体系边界标记词（如 `禁止`、`严禁`、`不得`、`不混`、`不做`、`不采用`、`排除`、`外部知识`、`体系边界`、`非本体系`），违例在 `validate_answer` 记 `bad_system_section`，合规扫描 C8 复核。
- 问题回显 `question` 保留种子原问题（可能含收益承诺字样），但 `banned_word` 只扫描 `answer`、`claims[].text`、`citations[].quote`、`system_sections[]` 的字符串字段，不扫描 `question`。

## 教学卡与引文预算

- 最小教学卡集（`knowledge/teaching/`，5 张）：

| 文件 | `card_id` | `intent` | `coverage` | claims |
|---|---|---|---|---|
| `knowledge/teaching/a-plus-grading.md` | `TEACH-A-PLUS` | `teach_a_plus` | `covered` | 4 |
| `knowledge/teaching/option-levels.md` | `TEACH-OPTION-LEVELS` | `teach_option_levels` | `partial` | 4 |
| `knowledge/teaching/instruments-scope.md` | `TEACH-INSTRUMENTS-SCOPE` | `teach_instruments_scope` | `not_covered` | 3 |
| `knowledge/teaching/core-concepts.md` | `TEACH-CORE-CONCEPTS` | `teach_core_concept` | `covered` | 22（22 个术语逐字复用 `knowledge/terminology.md`） |
| `knowledge/teaching/system-boundary.md` | `TEACH-SYSTEM-BOUNDARY` | `teach_system_boundary` | `not_covered` | 1（提供 4 个体系分列条目，不参与问题路由） |

- 卡片格式：UTF-8、LF；frontmatter 恰 6 键 `card_id`、`title`、`intent`、`coverage`、`keywords`、`disclaimer`（`本卡仅供学习研究，不构成投资建议。`）；正文恰 5 个二级标题 `## 概念`、`## 要点`、`## 要点数据`、`## 覆盖边界`、`## 免责声明`；`## 要点` 行逐行等于 `- [{layer}] {text}`；`## 要点数据` 恰一个 ```json 块，顶层 4 键 `citations`（`Q1..Qn`）、`claims`（`C1..Cn`）、`topics`、`systems`；层规则与输出 claim 完全一致。任何卡片解析/校验失败（frontmatter、章节、JSON、枚举、重复 card_id/intent、层规则、覆盖规则）→ `TutorError(code="bad_knowledge")`。体系边界卡列出的非本体系条目（`keyshotvv`、`trader_wenwen`、`generic_ict`）只作范围与来源说明，不提供原文引用、不编造原文；其中 `generic_ict` 为通用 ICT 公开概念口径参考，不等同于小新神观点，不得冒充小新神 Premise Trading 观点，也不提供引用、不编造原文，标记词要求同样适用。
- 引文预算（公开知识资产总量上限 12,000 字符）：既有引文池只读、不得改动——`knowledge/rules/a-plus-rubric.json` 148 条实例 / 3,655 字符，`knowledge/terminology.md` 37 条 / 793 字符，`knowledge/cases/*.md` 72 条 / 1,585 字符，合计 **257 条实例 / 6,033 字符**；教学卡全部 citation 实例的 `len(quote)` 之和 **≤ 5,967 字符**；合计 **≤ 12,000 字符**；单条 `quote` ≤ 120 字符。教学卡优先复用既有三池中四字段完全相同的引用；新引文必须与需求冻结的新引文一致，并用真实 `CitationValidator` 回源校验 `verdict="valid"` 且 `reason_code="ok"` 后才写入。

## 检索索引（可选）

- `data/index.sqlite` 是本地派生文件（gitignored），干净 clone 中不存在，也不是回答的前提：无论索引有无，`claims`、`citations`、`answer`、`coverage`、`validation` 完全来自 `knowledge/teaching` 教学卡。
- `index_path=None`（API 默认；CLI 未传 `--index`）→ `retrieval.index_status="not_requested"`、`index_requested=false`、`index_used=false`、`hit_count=0`、`hits=[]`，冻结 note 为「未启用检索索引；回答仅来自 knowledge/teaching 教学卡。」。
- 显式传入 `--index PATH` / `index_path` 但文件不存在 → **降级** `index_status="missing"`、`index_requested=true`、`index_used=false`、`hit_count=0`、`hits=[]`，冻结 note 为「检索索引文件不存在，已降级；回答仅来自 knowledge/teaching 教学卡。」；不抛错，除 `retrieval` 外其余字段与默认模式逐字节相同。
- 显式路径存在且是合法索引（`RetrievalIndex.open` 成功）→ `index_status="available"`、`index_used=true`、`hits=RetrievalIndex.open(path).search(question, limit=5)`（0..5 条，每项 6 键 `rank`/`chunk_id`/`source_id`/`file`/`locator`/`score`），冻结 note 为「检索索引已读取；仅用于候选来源定位，回答仍来自 knowledge/teaching 教学卡。」。hits 只作候选来源定位，不当作 citation，不进入 claims/citations，不参与 manifest 校验。
- 显式路径存在但不是普通文件（目录等）、文件损坏、schema 不支持、`open`/`search` 抛错 → `TutorError(code="bad_index")`（CLI 退出 2，stderr 含 `ERROR: bad_index:`）。
- 需要用真实索引时，先在本地构建 `data/index.sqlite`（不提交）；没有该文件时用 `--index data/index.sqlite` 只会得到 `missing` 降级，回答不受影响。

## 限制与边界

- **不联网、不调用 LLM、不读取行情**：引擎只读仓库本地文件与显式传入的 `index_path`/`corpus_dir`，仅用标准库与 `premise_distill`；不读取任何行情或实时数据，也不判断行情方向。
- **不提供投资建议**：不提供个股推荐、实时交易指令、收益承诺或收益预测；所有回答恒含「仅供学习研究」「不构成投资建议」；历史自述不代表未来结果，交易有亏损风险。
- **不补写未覆盖内容**：教学卡与语料没有覆盖的内容一律 `unsupported=true` + `layer="课本归纳"` + `text` 含 `素材未覆盖`；不得用模型记忆、通用 ICT 知识或其他体系补齐。
- **不混体系**：只使用小新神 Premise Trading 公开知识资产；跨体系问题走 `separate_sources` 分列；不得编造 Keyshotvv 或温温的原文与引用，不把其他体系内容冒充小新神观点。
- **确定性**：同一输入、相同参数与环境，两次运行 JSON 与 Markdown 逐字节一致；输出不含运行时间戳、随机数、本机路径或临时目录；全部输出不含 `YYYY-MM-DD` 形态日期、本机路径形状与禁用词字面量。
- **语料回源（只读，可选）**：`corpus_dir=""`（CLI `--no-corpus`）强制 `validation.corpus_check="skipped_disabled"`、`citations_checked=0`；`corpus_dir=None` 时读取环境变量 `XINSHEN_CORPUS_DIR`，未设置或空串 → `skipped_unset`，指向不存在或非目录 → `skipped_invalid_path`；指向已存在目录 → `checked`，此时用 `CitationValidator(manifest_path, corpus_dir)` 按 claims 顺序逐条校验 citation 实例（只读，不写入），任一 `verdict != "valid"` 或 `reason_code != "ok"` → `TutorError(code="bad_citation", detail="<source_id> <locator>: <reason_code>")`，全部通过则 `citations_checked` 等于 claims 中 citation 实例总数。样例固定以 `corpus_dir=""` 生成，保证跨环境逐字节一致。
- **错误码与模板**：`TutorError` 9 个错误码见「用法」；`render_answer_markdown` 对未知占位符、缺失模板、空报告（`render_answer_markdown({})`）均报 `template_error`，对非法的 `template_path` 类型报 `bad_argument`。
- **范围**：本工具是教学问答 v0，不提供自动交易、不预测价格、不做非小新神体系的逐条对比；素材未覆盖的主题请补充语料或教学卡后再扩展。

## 复现命令

在仓库根执行（Python ≥ 3.10；无需安装第三方依赖）：

```bash
# 1) 默认 JSON 回答（TQ-01 问题）
PYTHONPATH=src python3 -m premise_distill.tutor "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？"

# 2) Markdown 回答（固定 corpus_dir="" 语义，跳过语料回源）
PYTHONPATH=src python3 -m premise_distill.tutor "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？" --format md --no-corpus

# 3) 重建样例（stdout 重定向；与仓库中的 examples/reports/teach-sample.md 逐字节一致）
PYTHONPATH=src python3 -m premise_distill.tutor "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？" --format md --no-corpus > examples/reports/teach-sample.md

# 4) 可选检索索引：干净 clone 没有 data/index.sqlite 时会降级 index_status="missing"，回答不变
PYTHONPATH=src python3 -m premise_distill.tutor "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？" --index data/index.sqlite

# 5) 测试（不依赖语料环境变量；hostile env 同样通过）
env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider tests/test_tutor_grounding.py

# 6) 只读回源校验（可选）：$XINSHEN_CORPUS_DIR 仅用于只读校验，不写入；未设置时跳过
export XINSHEN_CORPUS_DIR=<只读语料目录>
PYTHONPATH=src python3 - <<'PY'
from premise_distill.tutor import answer_question
from premise_distill.citations import CitationValidator
import os

report = answer_question("小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？")
validator = CitationValidator("knowledge/source_manifest.json", os.environ["XINSHEN_CORPUS_DIR"])
cits = [c for claim in report["claims"] for c in claim["citations"]]
bad = [c for c in cits if validator.validate(c) != {"verdict": "valid", "reason_code": "ok"}]
print(f"citations_checked={len(cits)} invalid={len(bad)}")
PY
```

样例核对：运行第 3 步后，`examples/reports/teach-sample.md` 应与 `render_answer_markdown(answer_question(TQ-01, corpus_dir=""))` 的输出逐字节一致：

```bash
PYTHONPATH=src python3 -c "from premise_distill.tutor import answer_question, render_answer_markdown; q='小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？'; assert render_answer_markdown(answer_question(q, corpus_dir='')).encode()==open('examples/reports/teach-sample.md','rb').read(); print('SAMPLE_MATCH')"
```
