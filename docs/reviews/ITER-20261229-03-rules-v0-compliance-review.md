# ITER-20261229-03-rules-v0 引用/合规独立审校报告（Iteration 3：规则手册 v0）

- 日期：2026-12-29
- 审校角色：`compliance-review-iter3`（引用/合规审校；独立于构建与 QA，未参与本迭代任何实现，未参与 QA 执行）
- 迭代 / 分支：`ITER-20261229-03-rules-v0`（分支 `iter/ITER-20261229-03-rules-v0`）
- 冻结依据：`docs/requirements/REQ-20261229-03-rules-v0.md` v1.0（§2 硬约束、§4 数据契约、§5 AC3 / AC5 / AC6 / AC7 / AC8、§6 验收方法）
- 职责依据：REQ §2 / §6 的 `compliance-review-iter3` 职责——复核引用可回查、引文预算、隐私 / 凭据 / 禁用词 / 体系隔离，并落盘本报告（≥20 行，含「通过」）。
- 审校对象（仓库相对路径）：
  - `docs/requirements/REQ-20261229-03-rules-v0.md`、`docs/iterations/ITER-20261229-03-rules-v0.md`
  - `docs/sources/rules-v0-report.md`
  - `knowledge/rules/a-plus-rubric.json`、`knowledge/rules/a-plus-checklist.md`、`knowledge/rules/entry-models.md`、`knowledge/rules/risk-and-review.md`
  - `knowledge/terminology.md`、`knowledge/source_manifest.json`
  - `scripts/validate_rules.py`、`tests/test_rules_knowledge.py`
  - 公开合规扫描范围（56 个文本文件）：`src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`、`knowledge/rules/` 与单文件 `knowledge/terminology.md`
  - 只读语料根 `$XINSHEN_CORPUS_DIR`（109 个 manifest 来源，只读回源）
- 审校方式：只读审阅 + 独立复跑 REQ §5.1 的 C3 / C4 / C5 / C6 / C7 / C8 + 独立脚本复算（全部 185 条引用回查、归一化去空白/零宽、locator 位置核验、20 条随机上下文抽核、27 条旧稿引语复算、引文预算、公开交付物合规扫描、`git ls-files` 检查）。
- 独立性：不修改知识库、实现、配置、测试、REQ、QA 产物与领域审校文件；不执行 git 写操作；不写入只读语料；唯一写入为本报告。本报告不含语料原文成段，也不含本机绝对路径（语料根以 `$XINSHEN_CORPUS_DIR` 指代）。

## 结论

**通过（合规审校范围内，2026-12-29）**

- **最终结论：通过**；阻塞项 **0**；驳回：0。
- AC3（引用 100% 回查、长度、三态一致性）、AC4（合规扫描、体系隔离、不造加权总分）、AC5（27 条旧稿引语核查与报告统计一致）、AC6（术语表结构与引用）、AC7（校验脚本与测试）、AC8 合规部分（行数、合规扫描、体系隔离、引文预算记录）均满足；未发现引用不命中、隐私 / 凭据 / 链接令牌取值泄漏、引文预算超限、收益承诺禁用词正向表述、混体系或原始语料入库。
- **范围说明（AC8 ② 待领域审校）**：本次审校时 `docs/reviews/rule-review-v0.md`（`domain-review-iter3` 领域审校产物）尚未出具，`docs/reviews/` 下无该文件，且本报告在首次运行 C8 时亦尚未落盘，故 REQ C8 原始输出为 `AC8 FAIL rules=38 review=0 compliance=0`，3 条 `ERR` 仅涉及「缺 `rule-review-v0.md`」与「合规审校文件缺失 / 缺『通过』」（本报告落盘后后两项即满足）。**AC8 ② 的领域审校结论不在本角色职责内，本报告不代签**；待 `domain-review-iter3` 出具后，由 QA / Leader 终态复跑 C8 确认。
- **提交状态说明**：本迭代新增交付物（规则库 4 文件、`knowledge/terminology.md`、`docs/sources/rules-v0-report.md`、`scripts/validate_rules.py`、`tests/test_rules_knowledge.py`）在当前工作区为未跟踪文件；按 REQ §6「扫描范围不依赖提交状态」以磁盘扫描为准（56 文件、0 违规）。提交入库后须按 `git ls-files` 范围复跑扫描，确认只纳入公开交付物（见 N-4）。

## 1. 逐项检查表总览

| 审校项（REQ v1.0） | 结论 | 关键证据（独立复跑 / 独立复算） |
|---|---|---|
| AC3 ① `validate_rules.py --corpus` 退出 0 | 通过 | C3 退出 0、`AC3 PASS`；另 `--all`、`--rules-only` 均退出 0，输出 `validate_rules: OK rules=38 verified=36 citations=148 hits=148 terms=22 mode=all`（rules-only 为 `terms=0 mode=rules-only`） |
| AC3 ② 引用总数 ≥30、quote 100% 回查 | 通过 | 规则 citation 148 条 + 术语表 37 条 = 185 条；独立脚本仅去空白与零宽字符（`\u200b\u200c\u200d\ufeff`）复算命中 **185/185 = 100%**；且 185 条均为源文件原始字符的精确子串（无需归一化即命中）、无跨行/跨段拼接（原始跨度含换行 0 条） |
| AC3 ③ `quote` 最大长度 ≤120 | 通过 | 规则库最大 **68**（最小 4），术语表最大 **47**（最小 5），全局最大 68 ≤ 120 |
| AC3 ④ `decision_eligible == (status=="verified")` 100% | 通过 | 36 条 `verified` 为 `true`、1 条 `unverified`（REVIEW-2）与 1 条 `conflict`（AF-6）为 `false`，不一致 **0** 条 |
| AC3 ⑤ `verified` 规则 ≥20 | 通过 | 36 / 38 条 |
| AC3 ⑥ `verified` 规则（含 citation）不得带 `quote_outdated=true` | 通过 | rubric JSON 中 `quote_outdated` 字符串出现 **0** 次；`verified` 规则带 `quote_outdated` 为 **0** |
| AC4 ① 三态 / 强度枚举 100% 合法 | 通过 | `status ∈ {verified,unverified,conflict}`、`rule_strength ∈ {硬性,建议,主观}` 全量合法；C2 退出 0 |
| AC4 ② 非 verified 不用于判定 | 通过 | AF-6、REVIEW-2 均 `decision_eligible=false`；checklist「未核实」分区边界在 L58，可判定区（L1–L57）含 AF-6 / REVIEW-2 均为 0，全部 36 条可判定 AF/LQ/TIER 均在可判定区 |
| AC4 ③ 不造加权总分 / 主观项 | 通过 | 递归扫描 rubric 全部键无 `weight/weights/score/score_total/total_score/weighted_score/weighted_total`（0 命中）；checklist 含「不造加权总分」声明；5 条 `主观`（AF-7、LQ-1、TIER-A+/A-/B）均标「需人工判断」 |
| AC4 ④ 未核实 / 冲突单列 | 通过 | checklist 未核实区单列 AF-6（conflict）与 REVIEW-2（unverified）；报告 `## 未核实与冲突` 逐条列 rule_id 与原因；`conflict=1` 不适用「无冲突」字样 |
| AC5 ① 报告 5 个必需二级标题 | 通过 | `## 抽取方法`、`## 规则统计`、`## 旧稿引语核查`、`## 未核实与冲突`、`## 引文预算` 齐全 |
| AC5 ② 旧稿引语核查节 | 通过 | 含 `27`、`旧稿`、`quote_outdated`、`repair_report`、`不可用`、`未修复`；给出 27 条全部不可用的结论；`repair_report.md` L256 表述一致 |
| AC5 ③ 唯一 JSON 统计块与实际一致 | 通过 | 报告全文 ` ```json ` 围栏 **1** 个；14 个键逐项与独立复算一致（见 §2.3） |
| AC5 ④ 引文总预算 ≤12000 | 通过 | `3655 + 793 = 4448` ≤ 12000（占 37.1%），与报告 `public_quote_total_chars=4448` 一致 |
| AC5 ⑤ 无 `verified` 带 `quote_outdated=true` | 通过 | 同 AC3 ⑥：0 |
| AC5 ⑥ 引文预算节含 120 / 12000 | 通过 | 含 `120`、`12000` 及实测值 `68`、`4448`、`3655`、`793` |
| AC6 ① 术语表 ≥40 行、≥15 条 | 通过 | 474 行；22 条术语（`###` 小节含 `term:`、`definition:`、JSON citation 数组） |
| AC6 ② 13 个必含 term 齐全 | 通过 | FVG、IFVG、CISD、DOL、HTF PDA、Kill Zone、SSMT、SMT、Micro、Macro Time、OB、NQ、ES 全部存在（另 9 条补充术语） |
| AC6 ③ 术语 citation 合法且 100% 命中 | 通过 | 37/37 命中、最大 47 ≤120；`source_id` ∈ manifest 37/37、`file` = basename 37/37、`locator` 非空且位置校验 37/37、`quote` 原始精确子串 37/37 |
| AC6 ④ Micro 与 Macro Time 独立成条互指 | 通过 | 两条各自成 `###` 小节，definition 均含「同义」并互相包含对方术语名；未混写 |
| AC6 ⑤ 含「不构成投资建议」 | 通过 | 术语表文首含该声明 |
| AC6 ⑥ 报告术语统计一致 | 通过 | 报告 `terminology_terms=22`、`terminology_citations_total=37`、`terminology_quote_total_chars=793`，与实测一致 |
| AC7 ① `--corpus` 与 `--all` 均退出 0 | 通过 | C7 退出 0；独立复跑两者均退出 0 |
| AC7 ② 负例（坏 quote）非 0 | 通过 | C7 用临时目录复制规则库并改坏一条 quote，`--rules-only` 退出非 0（C7 `PASS`） |
| AC7 ③ `test_rules_knowledge.py` passed ≥8 | 通过 | **13 passed**（无 `$XINSHEN_CORPUS_DIR` 环境变量下亦 13 passed） |
| AC7 ④ `pytest -q` passed ≥93 | 通过 | **98 passed**（原 85 + 新增 13；无环境变量下亦 98 passed） |
| AC7 ⑤ 测试不依赖真实语料 / 环境变量 | 通过 | 测试文件不引用真实语料路径或 `$XINSHEN_CORPUS_DIR`（仅文档字符串提及）；`env -u XINSHEN_CORPUS_DIR` 运行 13 / 98 passed |
| AC7 附加：标准库只读无网络 | 通过 | `scripts/validate_rules.py` 仅导入 `argparse/json/os/re/sys/collections/pathlib`；无写文件 / 网络 / subprocess 调用；缺 `--corpus` 或无环境变量退出 1；`--help` 含 5 个要求选项 |
| AC8 ① 5 份文档行数达标 | 通过 | checklist 72≥40、entry-models 146≥30、risk-and-review 157≥30、terminology 474≥40、report 96≥30 |
| AC8 ② `rule-review-v0.md`（领域审校） | **待领域审校（不代签）** | 本次审校时文件不存在；按 REQ 责任链由 `domain-review-iter3` 出具，QA / Leader 待其出具后复跑 C8 |
| AC8 ③ 合规审校文件 ≥20 行、含「通过」、驳回=0 | 通过 | 本报告（≥20 行），含「通过」与「驳回：0」 |
| AC8 ④ `validate_rules.py --all` 退出 0 | 通过 | 独立复跑退出 0 |
| AC8 ⑤ 公开交付物合规 0 违规 / 体系隔离 | 通过 | C4 `scanned=56 violations=0`；独立扫描同样 56 文件 0 违规；规则库 / 术语表无 Keyshotvv / 温温，185 条 citation 的 `source_id` 全部属于小新神 manifest |
| AC8 ⑥ 引文预算报告记录实际值 | 通过 | `quote_max_len=68 ≤120`、`public_quote_total_chars=4448 ≤12000`，报告已记录实际值 |
| **综合** | **通过（合规审校范围）** | 无合规阻塞项；AC8 ② 领域审校文件为流程待办（N-5），不属本角色代签范围 |

## 2. 独立复核方法与结果

### 2.1 REQ §5.1 命令独立复跑

按 REQ §5.1 原文提取 C3–C8 命令块执行（只读语料 `$XINSHEN_CORPUS_DIR`，未改写脚本或知识文件）：

| 命令 | 退出码 | 关键输出 | 备注 |
|---|---|---|---|
| C3 | 0 | `AC3 PASS citations=148 hits=148 max_len=68 chars=3655 verified=36/38` | 与独立复算一致 |
| C4 | 0 | `AC4 PASS scanned=56 violations=0` | 与独立扫描一致 |
| C5 | 0 | `AC5 PASS rules=38 old_checked=27 ineligible=2` | 与独立复算一致 |
| C6 | 0 | `AC6 PASS terms=22 citations=37 hits=37 max_len=47` | 与独立复算一致 |
| C7 | 0 | `AC7 PASS new_passed=13 total_passed=98` | 无环境变量复跑测试亦 13 / 98 passed |
| C8 | 1 | `AC8 FAIL rules=38 review=0 compliance=0`；`ERR 缺 docs/reviews/rule-review-v0.md`、`ERR compliance review 缺失或 < 20 行`、`ERR compliance review 缺「通过」` | 仅因领域审校文件与本报告（运行时尚未落盘）缺失；C8 的行数、`--all`、预算子项未报错。本报告落盘后仅余 `rule-review-v0.md` 待领域审校 |

### 2.2 全量引用回查与上下文抽核（独立实现）

- **全量回查**：对规则 148 条 + 术语 37 条共 **185 条** citation 独立复算：
  - `source_id` ∈ manifest `sources`（109 条）：185/185；`file` = manifest 路径 basename 且路径不含 `..`、非绝对路径：185/185；源文件存在：185/185；`locator` 非空：185/185。
  - 回查口径：仅去除 `\s+` 与 `\u200b\u200c\u200d\ufeff` 后对 `$XINSHEN_CORPUS_DIR/<manifest path>` 做精确子串匹配：**185/185 命中**；进一步用原始文本直接查找（不做任何归一化）亦 **185/185 精确子串命中**，且原始跨度均**不含换行**（无跨行、跨段或标题拼接），无改写、无补标点。
  - `locator` 位置核验：课本 / Notion 行号区间全部覆盖引文实际行（185/185 中 133 条课本/Notion 均在内，区间宽度 1–33 行，最大为术语表整表区间 L3–L35）；文字稿按「起始时间码 + 段内半开区间 `@char:start–end`」核验，字符区间与时间码 100% 对应（51 条规定 citation + 5 条术语 citation 的 52 条文字稿引用全部通过）；Discord 消息 ID 存在且 `@char` 区间与 `content` 精确对应（1/1）。
  - 未命中 `0`、归一化后不一致 `0`、超 120 字符 `0`、`source_id` 缺失 `0`。
- **随机抽核（≥15 条）**：以固定种子（20261229）从 185 条中随机抽 **20 条**（规则 14 条、术语 6 条；`textbook` 11、`notion_page` 4、`video_transcript` 4、`discord_dedup` 1）回原文件上下文逐条核对：TIER-A+（XS-BOOK-05 §5.5 L132）、CISD-3（XS-NOTION-14 L46）、LQ-6（XS-L20 01:00:58）、LQ-6（XS-V14 00:06:12）、RISK-5（XS-BOOK-05 §5.7 L158）、REVIEW-4（XS-BOOK-10 §10.2 L65）、LQ-2（XS-NOTION-13 L78）、AF-2（XS-BOOK-05 §5.5 L111）、REVIEW-2（XS-BOOK-10 §10.1 L17）、REVIEW-1（XS-NOTION-20 L7）、LQ-5（XS-BOOK-05 §5.6 L144）、REVIEW-5（XS-NOTION-08 L30）、AF-4（XS-V01 00:04:57）、AF-6（XS-V04 00:08:13）；术语 Macro Time（XS-Discord）、OB（XS-BOOK-04）、SMT（XS-BOOK-12）、BE（XS-BOOK-12）、ES（XS-BOOK-12）、HTF PDA（XS-BOOK-12）。20/20 的 `quote` 均为原文真实子串，上下文语义与 claim / 定义一致，未发现改写、省略号拼接或张冠李戴；locator 与来源合理。
- 另对全部 185 条按来源本身做了「原文中是否含换行 / 是否跨标题」检查，可疑拼接 0 条。

### 2.3 引文预算与报告统计一致性

| 指标 | 独立实测 | 报告 JSON 统计块 | 判定 |
|---|---|---|---|
| `rules_total` | 38 | 38 | 一致 |
| `verified` / `unverified` / `conflict` | 36 / 1 / 1 | 36 / 1 / 1 | 一致 |
| `strength_counts` | 硬性 17 / 建议 16 / 主观 5 | 硬性 17 / 建议 16 / 主观 5 | 一致 |
| 类别计数 | AF 7、LQ 7、TIER 3、IFVG 5、CISD 5、RISK 6、REVIEW 5 | 报告分布节一致 | 一致 |
| `citations_total` | 148 | 148 | 一致 |
| `quote_max_len` | 68（规则 68 / 术语 47） | 68 | 一致 |
| `quote_total_chars` | 3655（148 条） | 3655 | 一致 |
| `terminology_terms` | 22 | 22 | 一致 |
| `terminology_citations_total` | 37 | 37 | 一致 |
| `terminology_quote_total_chars` | 793 | 793 | 一致 |
| `public_quote_total_chars` | 4448（= 3655 + 793） | 4448 | 一致，≤12000（37.1%，余 7552） |
| `old_draft_quotes_checked` | 27 | 27 | 一致 |
| `old_draft_quotes_unusable` | 27 | 27 | 一致 |
| 规则 citation 来源类型 | notion 74、video 46、textbook 28（25 个 source_id） | 报告分布节一致 | 一致 |
| 术语 citation 来源类型 | textbook 20、notion 11、video 5、discord 1 | 报告分布节一致 | 一致 |
| 「verified 36（硬性 17 / 建议 14 / 主观 5）」 | 36（硬性 17 / 建议 14 / 主观 5） | 一致 | 一致 |

- **单条上限与总预算**：185 条全部 ≤68 字符（上限 120）；公开引文总字符 4448 ≤ 12000。报告 `## 引文预算` 含 120 / 12000 及实测值，与统计块一致。
- **短引、不成段复制**：185 条引文均短引（最长 68 字符、单行、无换行拼接）；5 份 Markdown 交付物内「」/“”引文片段 129 处，最长 59 字符；报告与其他文档正文为分析性文字，未见成段复制语料原文。

### 2.4 27 条旧稿引语核查

- **独立抽取**：对《课本》13 份 md 以 `^>\s*["“]` 匹配，得 **27** 条旧稿直接引语：01 章 3、03 章 1、06 章 1、08 章 3、10 章 2、11 章 17，与报告一致。
- **回源**：27 条对 `distill_20261226/transcripts_fixed/` 的 130 个文件（65 md + 65 txt）做去空白 / 零宽后精确子串比对，**精确命中 0/27**；与报告「0 条」一致。
- **与引用集重叠**：27 条旧稿引语与规则库 148 条 + 术语表 37 条 quote 做归一化包含检查，**重叠 0**；与报告一致。
- **修改建议依据**：`distill_20261226/repair_report.md` 第 256 行载明「《课本》27 条直接引语仍按 `transcripts_zh/` 旧稿」，报告引用该行一致；本轮未回改课本、未把旧稿引语写入任何 citation。
- **verified 与旧稿**：rubric 中 `quote_outdated` 字段出现 0 次，零条 `verified` 规则或其 citation 带 `quote_outdated=true`；旧稿引语未用于任何 verified 引文。
- **描述性差异（非阻塞，N-1）**：报告 L73 写「去标点后的松散部分匹配 4/27（01 章第 15/99/114 行、03 章第 133 行附近）」。独立复算发现：去标点后整句成为文字稿子串的旧稿引语有 3 条（08 章 L68 对应 V02、11 章 L19 对应 V39、11 章 L59 对应 V39），另有若干部分字面相似（含 01 章 L114 与 V01 高相似）；报告所列 4 条与更宽松/更严格口径均未能完全复现，疑为该句口径说明不完整。**该差异不影响冻结指标与结论**：按 REQ 只允许空白 / 零宽归一化，27 条精确命中 0，全部不可用；`old_draft_quotes_checked=27`、`old_draft_quotes_unusable=27` 正确。建议后续改写该描述句以消除口径歧义（见 §3 N-1）。
- **关联引文备注（非阻塞，N-2）**：REVIEW-5 的 XS-V01 引文（「好单从来…」）与课本旧稿 01 章 L114 句共享 17 字符片段。独立回查确认该引文取自修复版文字稿 XS-V01（`[00:11:22] @char:99–117`，精确子串命中），并非取自课本旧稿引语（旧稿该句尾部与 V01 不同，且与旧稿无归一化包含关系）；不构成违规，仅提示后续旧稿回填时一并核对。

### 2.5 公开交付物合规扫描与体系隔离

- **扫描范围**：按 REQ §2 / §6 对磁盘 10 个范围执行（含未提交新文件），共 **56** 个文本文件（`src/` 7、`scripts/` 6、`config/` 1、`docs/sources/` 7、`docs/evals/` 1、`evals/results/` 1、`evals/seed/` 7、`tests/` 13 + fixtures、`knowledge/rules/` 4、`knowledge/terminology.md` 1；与 C4 `scanned=56` 一致）。
- **独立扫描结果（0 违规）**：
  - 本机绝对路径（本机挂载点前缀、用户主目录前缀、Windows 盘符、UNC/`wsl` 共享路径形）：**0**；
  - 个人邮箱形状（除允许的 `git@github.com` 与 `*@users.noreply.github.com` 外）：**0**；
  - 凭据 / 私钥形状（`ghp_`、`gho_`、`github_pat_`、`sk-`、`AKIA`、`BEGIN … PRIVATE KEY`、`xox*-`、`AIza`、JWT 形等）：**0**；
  - `xsec_token` 取值：**0**（仅见脱敏规则与说明性文本，无取值）；
  - 收益承诺禁用词正向表述（`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益`，按 REQ 标记词语境及 JSON 规则对象整体判断）：**0**；
  - 与 C4 输出 `AC4 PASS scanned=56 violations=0` 一致。
- **体系隔离**：
  - `knowledge/rules/` 4 个文件与 `knowledge/terminology.md` 中 **0** 次出现 `Keyshotvv` / `温温`；
  - 185 条 citation 的 `source_id` 全部属于小新神 manifest（规则 25 个 source_id：notion 74、video 46、textbook 28；术语另加 `XS-Discord` 1 条）；无 `missing` 中的缺稿 ID（`XS-L24`、`XS-V08`、`XS-S01`–`S03`）被引用；未使用背景来源（`x_tweets` / `bilibili_dynamics` / `xiaohongshu_notes` / `official_website`）作为规则主证据；
  - 未引用第三方 Prop Firm 运营手册（Notion 21–24 等页面未被引用）；TIER-A+ / TIER-B 引用的 `XS-NOTION-18` 为小新神本人「Prop Firm 系列 01」文章（已核源文件页首署名与上下文），不属第三方运营手册；
  - 范围内其他位置出现「Keyshotvv / 温温」的文本（`docs/sources/citation-conventions.md`、`docs/evals/seed-notes.md`、`evals/seed/refusal_cases.json`、`evals/seed/rule_tristate_cases.json`、`evals/seed/teaching_qa.json`、`scripts/validate_rules.py` 的检测正则）均为既有迭代的体系边界 / 拒绝用例 / 否定语境，不是规则库或术语表来源，不构成混体系。
- **`git ls-files` 检查**：当前已跟踪 **108** 个文件；按路径 / 后缀检索 `data/`、`raw/`、`corpus/`、`transcripts_zh/`、`transcripts_fixed/`、`discord/`、`notion/`、`private/`、`.mp4/.srt/.wav/.m4a/.mp3/.db/.sqlite/.sqlite3/.key/.pem` 命中 **0**；`tests/fixtures/cleaning/` 13 个文件为小型合成 fixture（内容为「合成 / 虚构」测试文本，最大 4.8 KB），非真实语料。新增交付物当前未被 `git ls-files` 收录（未提交），提交后须复检（N-4）。

### 2.6 校验脚本与测试（AC7）审阅

- `scripts/validate_rules.py`（962 行）：仅标准库；无写文件 / 网络 / 子进程调用；校验逻辑为真实实现（逐条校验 citation 四字段与归一化回查、rule_id / category / 计数、MD↔JSON 双向与 checklist 分区、禁用打分字段、报告统计与预算、术语表结构、公开合规扫描、体系隔离）；缺语料目录或无环境变量均以退出码 1 报错；`--corpus` / `--all` / `--rules-only` 均退出 0；`--help` 含 `--corpus`、`--rules-dir`、`--manifest`、`--terminology`、`--report`、`--rules-only`、`--all`。
- `tests/test_rules_knowledge.py`（545 行）：使用 `tmp_path` 合成 manifest / 源文件 / 规则库；覆盖合法集、quote 不命中、quote 超 120、unverified 标 `decision_eligible:true`、缺 citations、重复 rule_id、source_id 不在 manifest、verified + quote_outdated、checklist 分区、非 verified 标「不用于判定」、MD 引用未知 rule_id、缺语料目录等；静态测试仅读取 `knowledge/rules/a-plus-rubric.json`，不读语料。无 `$XINSHEN_CORPUS_DIR` 环境变量时 `pytest tests/test_rules_knowledge.py -q` 为 13 passed、`pytest -q` 为 98 passed。
- C7 负例：临时复制真实规则库并改坏一条 quote 后，`validate_rules.py --rules-only` 退出非 0（已由 C7 独立复跑确认）。

## 3. 发现问题与非阻塞建议

| 编号 | 级别 | 说明 | 建议 |
|---|---|---|---|
| N-1 | 非阻塞（报告描述性表述） | 报告 `## 旧稿引语核查` 的「去标点后的松散部分匹配 4/27（01 章第 15/99/114 行、03 章第 133 行附近）」口径未说明且不能完全复现：独立复算发现 3 条去标点后为全文子串（08 章 L68 / V02、11 章 L19 / V39、11 章 L59 / V39）及更多部分相似；但按 REQ 只去空白 / 零宽的口径精确命中 0/27，结论「27 条全部不可用」不变 | 建议改写该句为「精确命中 0/27；去标点后仅存在若干近似片段 / 全串（如 08、11 章若干行），均不构成逐字引语」，并保持冻结统计 `checked=27`、`unusable=27` 不变；无需改动规则库或术语表 |
| N-2 | 非阻塞（备注） | REVIEW-5 的 XS-V01 引文与课本旧稿 01 章 L114 共享 17 字符片段；该引文经独立回查为修复版文字稿 XS-V01 原始精确子串，并非取自旧稿引语 | 无需修改；后续若按 `repair_report` 另开一轮回填课本旧稿可顺带核对 |
| N-3 | 非阻塞（locator 风格） | 部分课本 / Notion locator 的 `§` 段名使用文档或章节级名称而非最近子标题（如 IFVG 条目写作 `§交易模型——IFVG入场模型 L37-L37` 而最近标题为「什么是 IFVG（核心）」）；185/185 行号 / 时间码 / `@char` 位置均已精确验证唯一命中所引文字 | 可选用：统一 lint 或说明「文档 / 章节名 + 精确行号」口径；不阻塞 |
| N-4 | 非阻塞（验收范围提示） | 新增公开交付物尚未 `git add` / commit；当前 `git ls-files` 108 文件无 `data/` / 原始语料 / 媒体 / 数据库；按 REQ §6 本次以磁盘扫描为准 | 提交后由 QA / Leader 按 `git ls-files` 复跑 C4 / C8 与合规扫描，确认新文件全部为公开交付物且不含语料、媒体、数据库 |
| N-5 | 非阻塞（流程待办，不代签） | 本次审校时 `docs/reviews/rule-review-v0.md` 未出具，C8 原始输出 `FAIL` 仅因此项及本报告尚未落盘；本报告落盘后该项已满足，仅余领域审校文件 | 待 `domain-review-iter3` 出具后由 QA / Leader 复跑 C8 终态确认 |

## 4. 审校限制与声明

- 本报告仅覆盖引用 / 合规审校范围（REQ §2 / §6 及 AC3 / AC4 / AC5 / AC6 / AC7 / AC8 合规部分）；claim 与引文的语义贴合度、三态 / 强度判断的领域正确性、分档与旧稿引语的领域结论由 `domain-review-iter3` 独立负责，**本报告不代签**；QA 的 C1–C8 执行结论由 `qa-iter3` 负责，Leader 终验由 `team-lead` 负责。
- 独立复核期间未修改任何知识库、脚本、测试、REQ、QA 产物或语料文件；未执行 git 写操作；未写 `data/` 或派生文件；除本报告外未在仓库写入任何文件。
- 独立复算口径以 REQ §4.1 / §4.4 / §6 为准：quote 回查仅去 `\s+` 与 `\u200b\u200c\u200d\ufeff`；预算按 Python `len(quote)`；扫描范围为 REQ §2 / §6 所列 10 个磁盘路径（56 个文本文件）；体系隔离仅作用于 `knowledge/rules/*` 与 `knowledge/terminology.md`。

## 5. 最终结论

- **最终结论：通过**（2026-12-29，`compliance-review-iter3`，合规审校范围内）。
- 阻塞项：**0**；驳回：0。
- 通过依据：AC3（独立回查 185/185 命中、最大 quote 68 ≤ 120、`decision_eligible` 不一致 0、verified 36 ≥ 20、无 verified 带 `quote_outdated=true`）、AC4（合规扫描 56 文件 0 违规、体系隔离 0 混入、无加权总分字段）、AC5（27 条旧稿引语精确命中 0/27、与引用集重叠 0、报告统计 14 项实测一致、总预算 4448 ≤ 12000）、AC6（22 条术语、13 个必含术语齐全、37/37 命中、Micro/Macro Time 互指）、AC7（validate 退出 0、负例非 0、13 / 98 passed、无环境变量依赖）、AC8 合规部分（行数、`--all`、合规扫描、预算记录均满足；② 领域审校文件待 `domain-review-iter3` 出具后由 QA / Leader 终态复跑 C8）。
- 待办提示：N-1（报告描述性表述建议澄清）、N-4（提交后按 `git ls-files` 复跑扫描）、N-5（领域审校后 C8 终态复跑）均为非阻塞项，不改变上述合规通过结论。
