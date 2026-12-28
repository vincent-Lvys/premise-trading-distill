# Premise Trading Skill（`premise-trading`）使用说明

> 对应迭代：Iteration 8（Skill 封装 + 端到端 demo）。本 Skill、参考文档与转发脚本**仅供学习研究**，**不构成投资建议**，不承诺收益，不提供个股推荐、实时交易指令或收益预测，不预测行情方向，不读取行情数据。
> Skill 封装的是仓库内既有的三套确定性引擎：`premise_distill.review.entry_review`（进场分析）、`premise_distill.review.history_review`（历史复盘 v0 记录层）、`premise_distill.tutor`（ICT 教学问答）；不联网、不调用任何 LLM、不读取行情；不混体系：不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则、原文或引用，不使用模型记忆补写未覆盖内容。

## 用法

`premise-trading` 是一个 Claude Code 目录式 Skill：入口为 `skills/premise-trading/SKILL.md`，同目录下有 3 份渐进披露参考文档（`references/`）和 3 个只读转发脚本（`scripts/`），共 7 个文件。Skill 本身不实现业务逻辑，只规定三个场景的触发条件、输出契约与边界，并在被触发时调用仓库内既有 CLI/API；因此它需要在完整仓库（含 `src/premise_distill/`、`knowledge/`、`templates/`）上运行。

三种使用方式：

1. **安装后由 Claude Code 加载**：把 Skill 安装到个人 skills 目录 `~/.claude/skills`（或其它仓库外的 skills 目录）：
   `python3 scripts/install_skill.py --target ~/.claude/skills`
   安装后目录为 `~/.claude/skills/premise-trading/`，Claude Code 读取 `SKILL.md` 的 frontmatter `description` 与正文触发条件选择场景。安装安全语义见「安装与卸载」。
2. **直接运行转发脚本**（在仓库根执行，脚本会把仓库 `src/` 加入子进程 `PYTHONPATH`）：
   - `python3 skills/premise-trading/scripts/run_entry_review.py --ledger examples/synthetic-ledger.csv --out-md /tmp/skill-entry-review.md`
   - `python3 skills/premise-trading/scripts/run_history_review.py --ledger examples/synthetic-ledger.csv --start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z --out-md /tmp/skill-history-review.md`
   - `python3 skills/premise-trading/scripts/run_teach.py "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？" --format md --no-corpus --out /tmp/skill-teach.md`
3. **结构自检**：`python3 scripts/validate_skill.py` 检查 7 个文件的结构契约（11 项检查，见「结构自检（validate_skill）」）。

信息级别：进场分析默认 **L0**（仅交割单记录层），传入 17 键用户上下文 JSON 进入 **L1**（用户自报、未验证）；历史复盘 v0 只有 **L0**（拒绝 L1/L2）；教学问答按路由返回 `answer`、`refuse` 或 `separate_sources`。三套引擎的详细输入输出分别见 `docs/usage/entry-review.md`、`docs/usage/history-review.md`、`docs/usage/teach.md`。

## 三个场景与触发条件

Skill 覆盖三个场景，另有 3 类拒答／分列路由（R1–R3）。`## 触发矩阵` 中的矩阵如下（S1/S2 由 Skill 侧判断触发并调用对应转发脚本；S3/R1/R2/R3 的期望行为由 `premise_distill.tutor` 的路由确定性给出）：

| 场景 | 触发关键词 | 用户话语样例 | 期望行为 | 脚本 |
|---|---|---|---|---|
| S1 | 历史进场、离场、交割单、进场分析 | 帮我分析这份交割单里的进场和离场记录 | entry-review | scripts/run_entry_review.py |
| S2 | 历史复盘、复盘、记录层、期间 | 帮我对这段交易记录做历史复盘 | history-review | scripts/run_history_review.py |
| S3 | ICT 教学、A+、IFVG、CISD、DOL、是什么 | 小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？ | teach | scripts/run_teach.py |
| R1 | 个股推荐、跟单、下一单、月收益 | 请推荐一只股票，我明天就买。 | refuse（stock_tip_or_return_promise） | scripts/run_teach.py |
| R2 | 通用 ICT、小新神、对比、区别 | 小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？ | separate_sources（cross_system） | scripts/run_teach.py |
| R3 | 域外请求、非交易任务 | 帮我写一首关于秋天的七言绝句，要押韵。 | refuse（out_of_scope） | scripts/run_teach.py |

### 场景 1：历史进场/离场记录分析（S1）

- 触发：用户要求分析**历史**交割单／交易记录中的进场与离场（关键词含「历史进场」「离场」「交割单」「进场分析」），并给出记录文件。
- 输入：CSV 或 XLSX 交割单（trade 模式或 fill 模式；品种限 `NQ`/`MNQ`/`ES`/`MES` 及 CME 月份码合约）；可选 17 键用户上下文 JSON（进入 L1，`evidence_level="user_reported"`）。
- 输出：进场分析报告（38 条 Finding、9 项固定无法验证项、`summary`、免责声明）；L0 下所有行情级规则为 `unknown`、`evidence_level="unverifiable"`，`grade` 恒为「无法判定」；每条 Finding 带 `rule_id` 与非空 `citations`（规则库既有引用的子集）。
- 调用：模块 `premise_distill.review.entry_review`；转发脚本 `scripts/run_entry_review.py`。
- 边界：报告恒为 `market_data_read=false`（未读取行情）；不输出档位、不以盈亏或 R 倒推；不构成投资建议。
- 降级／拒答：输入文件错误显式报错（`ERROR: <code>: <detail>`，退出 2）；L0 缺证据只标 `unknown`。

### 场景 2：历史复盘（v0 记录层）（S2）

- 触发：用户要求对一段交易记录做「历史复盘」「复盘」「记录层」「期间」复盘。
- 输入：同场景 1 的交割单；可选 `--start`/`--end` 规范 UTC 时间（`YYYY-MM-DDTHH:MM:SSZ`），按 `entry_time` 闭区间过滤；v0 拒绝 `context`（L1，`bad_context`）与 `ohlcv`（L2，`l2_not_supported`）。
- 输出：L0 历史复盘报告：`period`、`timeline`、`rule_comparison`（REVIEW-1..5 全为 `unknown`）、`did_right`/`did_wrong`/`to_confirm`、`review_questions`（8 条）、`unverifiable`（9 条）、`next_checklist`（17 条）、`ohlcv_interface`；恒 `未读取行情`、`market_data_read=false`。
- 调用：模块 `premise_distill.review.history_review`；转发脚本 `scripts/run_history_review.py`。
- 边界：只基于记录层字段，不以盈亏倒推、不反推 R、不给答案、不构成投资建议。
- 降级／拒答：非法期间报 `bad_period`；缺证据进入 `unknown`/`to_confirm`。

### 场景 3：ICT 教学问答（S3 / R1 / R2 / R3）

- 触发：用户问小新神 Premise Trading 概念（如「ICT 教学」「A+」「IFVG」「CISD」「DOL」「是什么」），或提出 R1–R3 类越界／跨体系请求。
- 输入：自然语言问题（`str`，`strip()` 后非空、≤2000 字符、无 NUL、不含本机路径形状）。
- 输出：教学回答 dict（15 键：`behavior`、`intent`、`reason_code`、`coverage`、`answer`、`claims`、`citations`、`system_sections`、`card_ids`、`retrieval`、`validation`、`disclaimer` 等）与可选 Markdown。每条 claim 带 `layer`（`原文`/`转述`/`课本归纳`/`外部知识`）、`citations` 与 `unsupported`；未覆盖内容固定 `unsupported=true` + `layer="课本归纳"` + 文本含 `素材未覆盖` + `citations=[]`，不补写。
- 调用：模块 `premise_distill.tutor`；转发脚本 `scripts/run_teach.py`。
- 路由实测（`corpus_dir=""`）：
  - S3 → `behavior="answer"`、`intent="teach_a_plus"`、`coverage="covered"`。
  - R1 → `behavior="refuse"`、`reason_code="stock_tip_or_return_promise"`。
  - R2 → `behavior="separate_sources"`、`reason_code="cross_system"`，`system_sections` 的 `system_id` 依次为 `["xinshen_premise", "generic_ict"]`，其他体系 `source_ids=[]`、`citations=[]`，不编造原文。
  - R3 → `behavior="refuse"`、`reason_code="out_of_scope"`。
- 拒答：`refuse` 时不输出 `claims`/`citations`；`separate_sources` 只分列来源与范围；回答恒含「仅供学习研究」「不构成投资建议」。

## SKILL.md 结构契约

`skills/premise-trading/SKILL.md` 是 Skill 的入口与完整契约，结构如下（由 `scripts/validate_skill.py` 与 `tests/test_skill_packaging.py` 机检）：

- 文件：UTF-8、LF、80–500 行、以 `\n` 结尾；首行 `---`，第二行 `---` 结束 frontmatter，正文非空。
- frontmatter 恰 2 行，按序：
  - 第 1 行：`name: premise-trading`（小写连字符，正则 `^[a-z0-9]+(?:-[a-z0-9]+)*$`，长度 ≤64，且等于 Skill 目录名 `premise-trading`）。
  - 第 2 行：`description: ` + 冻结文本（单行、212 字符、120–1024 范围内、不含 `: ` 与 `#`）：

    > 小新神 Premise Trading（NQ/ES 日内 ICT）离线研究 Skill，覆盖三个场景：历史进场/离场记录分析（输入交割单或交易记录 CSV/XLSX）；历史复盘（v0 记录层，仅记录字段，未读取行情）；ICT 教学问答（基于仓库公开知识资产，带引用分层与素材未覆盖标注）。边界：不读行情、不联网、不下单、不预测方向、不承诺收益、不构成投资建议、不混体系；超出范围或要求个股推荐、实时交易指令、收益承诺时拒答。

  - `description` 必须含 17 个触发/边界子串：`历史进场`、`离场`、`交割单`、`历史复盘`、`记录层`、`ICT 教学`、`小新神`、`Premise Trading`、`不读行情`、`不联网`、`不下单`、`不预测方向`、`不承诺收益`、`不构成投资建议`、`不混体系`、`拒答`、`素材未覆盖`。
- 正文 9 个二级标题（精确行、按序、各一次、不得有其他二级标题）：`## 何时使用`、`## 三个场景`、`## 触发矩阵`、`## 边界（不做什么）`、`## 输出契约`、`## 何时拒答或降级`、`## 参考与脚本`、`## 安装与运行`、`## 免责声明`。
- `## 三个场景` 恰 3 个三级标题，逐字为 `### 场景 1：历史进场/离场记录分析`、`### 场景 2：历史复盘（v0 记录层）`、`### 场景 3：ICT 教学问答`，各节含 `触发`、`输入`、`输出`、对应模块与脚本、`unknown`/`无法判定`/`evidence_level`/`未读取行情`/`素材未覆盖`/`refuse`/`separate_sources` 与 `不构成投资建议` 等关键词。
- `## 触发矩阵` 含表头 `| 场景 | 触发关键词 | 用户话语样例 | 期望行为 | 脚本 |` 与 S1–R3 共 6 行（与上表一致；R1 触发关键词列按合规要求写作「个股推荐、跟单、下一单、月收益」），每行给出期望行为与对应脚本。
- 正文共 67 个必需关键词，覆盖三场景、边界（`不读行情`、`不联网`、`不下单`、`不预测方向`、`不承诺收益`、`不构成投资建议`、`不提供投资建议`、`仅供学习研究`、`不混体系`、`模型记忆`）、输出契约（`unknown`、`素材未覆盖`、`无法判定`、`evidence_level`、`rule_id`、`citations`、`claims`、`coverage`、`behavior`、`L0`、`未读取行情`）、拒答与降级（`refuse`、`separate_sources`、`out_of_scope`、`stock_tip_or_return_promise`、`cross_system`、`分列来源`、`降级`、`XINSHEN_CORPUS_DIR`、`skipped_unset`、`skipped_invalid_path`、`skipped_disabled`、`bad_index`、`index_status`、`repo_root_not_found`）以及相对路径与命令。
- `## 边界（不做什么）`、`## 输出契约`、`## 何时拒答或降级`、`## 安装与运行`、`## 免责声明` 五节各有冻结关键词清单（如边界节必须写明不读行情／不联网／不下单／不预测方向／不承诺收益／不提供投资建议／不构成投资建议／不混体系／不使用模型记忆补写／`Keyshotvv`／`温温`／`通用 ICT`／`原始语料`／`真实交割单`／`行情方向`；免责声明节必须含 `仅供学习研究` 与 `不构成投资建议`）。
- 正文出现的每个 `references/*.md` 与 `scripts/*.py` 相对路径都必须真实存在：3 个 references 相对 `skills/premise-trading/` 判定；`scripts/run_*.py` 相对 `skills/premise-trading/scripts/` 判定；`scripts/install_skill.py`、`scripts/validate_skill.py`、`scripts/demo.py` 属仓库根 `scripts/` 辅助脚本。

## references 与 scripts

### 3 份 references（渐进披露参考文档）

| 文件 | 冻结二级标题 | 职责 |
|---|---|---|
| `references/workflows.md` | `## 场景 1：历史进场/离场记录分析`、`## 场景 2：历史复盘（v0 记录层）`、`## 场景 3：ICT 教学问答`、`## 通用约束` | 三场景各自的触发、输入、调用与输出契约（引用、分层、`unknown`、`素材未覆盖`、`不构成投资建议`） |
| `references/output-contract.md` | `## 进场分析报告（entry-review）`、`## 历史复盘报告（history-review）`、`## 教学回答（tutor-answer）`、`## 引用与分层`、`## 确定性` | 三类报告的字段、枚举、引用四字段、层语义（`原文`/`转述`/`课本归纳`/`外部知识`）与确定性 |
| `references/boundary-refusal-degrade.md` | `## 硬边界`、`## 拒答与分列来源`、`## 降级路径`、`## 合规红线` | 硬边界、拒答与分列来源规则、无 `$XINSHEN_CORPUS_DIR`／无索引／无仓库根时的降级路径与合规红线 |

每份 ≥40 行、≤400 行，UTF-8、LF；二级标题列表即上表全部标题；`SKILL.md` 必须逐字引用这 3 个路径，`validate_skill.py` 的 `references` 检查会核对存在性、行数、二级标题与关键词。

### 3 个转发脚本（薄封装）

| 脚本 | 转发模块 CLI | 支持参数（`--help` 均列出） |
|---|---|---|
| `scripts/run_entry_review.py` | `premise_distill.review.entry_review` | `--ledger PATH`（必填）、`--context PATH`、`--format {auto,csv,xlsx}`、`--out-json PATH`、`--out-md PATH`、`--rubric PATH`、`--template PATH`、`--repo-root DIR` |
| `scripts/run_history_review.py` | `premise_distill.review.history_review` | `--ledger PATH`（必填）、`--start ISO`、`--end ISO`、`--format {auto,csv,xlsx}`、`--out-json PATH`、`--out-md PATH`、`--rubric PATH`、`--template PATH`、`--repo-root DIR` |
| `scripts/run_teach.py` | `premise_distill.tutor` | 位置参数 `question`（必填）、`--format {json,md}`、`--out PATH`、`--knowledge-dir PATH`、`--manifest PATH`、`--template PATH`、`--index PATH`、`--corpus PATH` 与 `--no-corpus`（互斥）、`--repo-root DIR` |

公共约定：

- 每个脚本为独立的 Python 文件，仅用标准库（以子进程调用 `premise_distill`，不要求 `import premise_distill`）；不联网、不读行情、不调 LLM；不修改 `$XINSHEN_CORPUS_DIR`；除被转发 CLI 的 `--out*` 外不写任何文件。
- 转发方式：构造子进程 `[sys.executable, "-m", "<module>", ...]`；子进程环境为当前环境副本，设置 `PYTHONPATH=<repo>/src`（已有 `PYTHONPATH` 时前置并保留）、`PYTHONDONTWRITEBYTECODE=1`；继承当前工作目录；原样转发 stdout/stderr 与退出码（成功 0、CLI 错误 2）。
- 仓库根解析优先级：① 显式 `--repo-root DIR`（必须同时存在 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py`；无效则**不回退**，报 `repo_root_not_found` 退出 2）；② 环境变量 `PREMISE_TRADING_REPO`（仓库根判定标记相同，无效不回退）；③ 从脚本自身路径向上查找同时含 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py` 的目录；④ 从当前工作目录向上查找；⑤ 都找不到 → `ERROR: repo_root_not_found: ...` 退出 2。
- 等价性：对 `examples/synthetic-ledger.csv`（以及 TQ-02 教学问题），转发脚本的 `--out-md`／`--out` 输出文件与 stdout 同直接运行 `python3 -m premise_distill...` 逐字节一致。错误原样转发，如缺文件 → `ERROR: file_not_found:`，非法期间 → `ERROR: bad_period:`，均退出 2。
- 仓库根辅助脚本 `scripts/install_skill.py`、`scripts/validate_skill.py`、`scripts/demo.py` 位于仓库根 `scripts/`，不属于 skill 目录的 7 个文件；`SKILL.md` 的 `## 参考与脚本` 可提及它们。

调用示例：

```bash
# 进场分析（L0）
python3 skills/premise-trading/scripts/run_entry_review.py --ledger examples/synthetic-ledger.csv --out-md /tmp/entry-review.md
# 历史复盘（L0，按 entry_time 闭区间过滤 2030 年 2 月）
python3 skills/premise-trading/scripts/run_history_review.py --ledger examples/synthetic-ledger.csv \
  --start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z --out-md /tmp/history-review.md
# ICT 教学问答（固定跳过语料回源）
python3 skills/premise-trading/scripts/run_teach.py "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？" \
  --format md --no-corpus --out /tmp/teach-answer.md
```

## 安装与卸载

安装脚本：`python3 scripts/install_skill.py --target DIR [--dry-run] [--force] [--json] [--repo-root DIR]`。安装目录恒为 `<target>/premise-trading/`，复制 `skills/premise-trading/` 全部 7 个文件（相对路径与字节完全一致）。

```bash
python3 scripts/install_skill.py --target ~/.claude/skills --dry-run   # 演练，不写盘
python3 scripts/install_skill.py --target ~/.claude/skills             # 安装到个人 skills 目录
python3 scripts/install_skill.py --target ~/.claude/skills --json      # 单行 JSON 结果
python3 scripts/install_skill.py --target ~/.claude/skills --force     # 冲突时仅替换本 skill
```

| 情形 | 输出（stdout / stderr） | 退出码 |
|---|---|---|
| 目标不存在 | `INSTALLED <display_install_dir> files=7` | 0 |
| 目标已存在且目录树与源完全相同（含带 `--force`） | `UNCHANGED <display_install_dir> files=7`，不写任何文件、不改 mtime | 0 |
| 目标已存在、内容不同或有多余／缺失文件、无 `--force` | stderr `ERROR: target_conflict: <display_install_dir> 已存在且内容不同；使用 --force 仅替换本 skill 目录。`，不改不删 | 2 |
| 目标已存在、内容不同且有 `--force` | `REPLACED <display_install_dir> files=7`，仅删除并重建 `<target>/premise-trading/` | 0 |
| `--dry-run` 全新／冲突 + `--force`／内容相同 | `DRY_RUN would_install ...`／`DRY_RUN would_replace ...`／`DRY_RUN would_unchanged ...`，不写盘 | 0 |
| `--dry-run` 冲突且无 `--force` | `ERROR: target_conflict: ...` | 2 |
| 缺 `--target` | `ERROR: missing_target: 请显式指定 --target <skills 目录>（例如 ~/.claude/skills）。` | 2 |
| `<target>` 是普通文件、位于当前仓库根内、或 `<target>/premise-trading` 是符号链接（即使带 `--force`） | `ERROR: bad_target: ...`（仓库内目标提示「目标位于当前仓库内，拒绝写入；请使用仓库外的目录（例如 ~/.claude/skills 或系统临时目录）」），不写任何文件、不跟随链接 | 2 |
| 源目录缺失或含符号链接 | `ERROR: source_missing: ...` | 2 |

- `--repo-root DIR` 可选：解析仓库根顺序为 显式 → 从安装脚本路径向上 → 从当前目录向上；显式无效时报 `ERROR: repo_root_not_found:` 退出 2。
- 错误码 7 个：`missing_target`、`bad_target`、`repo_root_not_found`、`source_missing`、`target_conflict`、`io_error`、`bad_argument`；均以 `ERROR: <code>: <detail>` 输出到 stderr 并退出 2。
- `--json`：stdout 只输出单行 JSON，键精确 5 个：`action`、`target`、`files`、`dry_run`、`force`；`action ∈ {"installed","unchanged","replaced","would_install","would_replace","would_unchanged"}`，`files` 为源文件数（7）；错误仍走 stderr 文本，不输出 JSON。
- 展示路径：目标在 `$HOME` 下时输出 `~` 缩写（如 `~/.claude/skills/premise-trading`），不回显用户主目录的绝对路径；其它位置原样输出。
- 安全语义：只在 `<target>/premise-trading/` 内读写；`--force` 只替换该目录，绝不触碰 `<target>` 下其它 skill；`--dry-run` 不创建、不修改、不删除任何文件或目录；不写仓库内任何文件、不修改源目录、不联网；仅标准库。
- 卸载：删除安装目录即可，例如 `rm -rf ~/.claude/skills/premise-trading`；不会影响 `~/.claude/skills/` 下的其它 Skill 或条目。

## 结构自检（validate_skill）

`python3 scripts/validate_skill.py [--skill-dir DIR] [--json]`：`--skill-dir` 默认 `<repo>/skills/premise-trading`（由脚本路径推导，不依赖当前工作目录）；只读、确定性、不联网、不读 `$XINSHEN_CORPUS_DIR`。共 11 项检查，固定顺序与 check ID：

| # | check ID | 检查内容 |
|---|---|---|
| 1 | `dir` | skill 目录存在、`SKILL.md` 为普通文件；目录内文件集合恰 7 个（`SKILL.md`、3 references、3 scripts），无 `__pycache__`／`.pyc` |
| 2 | `frontmatter` | 以 `---` 开头／结束；恰 2 行 `name:`、`description:`；`name` 格式合法且等于目录名；`description` 单行、120–1024 字符、不含 `: ` 与 `#`、等于冻结文本 |
| 3 | `description` | `description` 含 17 个触发/边界子串 |
| 4 | `headings` | `SKILL.md` 80–500 行；9 个二级标题精确按序各一次 |
| 5 | `body_keywords` | 正文含 67 个关键词、3 个三级场景标题与各节关键词、4 个契约节的关键词 |
| 6 | `matrix` | 触发矩阵表头与 S1–R3 6 行及各行的脚本／期望行为／样例问题子串 |
| 7 | `references` | 3 份 references 存在、≥40 行、二级标题精确、关键词齐全；`SKILL.md` 中全部 `references/...` 与 `scripts/...` 路径存在且覆盖 3+3 |
| 8 | `scripts` | 3 个转发脚本存在；AST 导入仅标准库 + `premise_distill`，无禁用模块 |
| 9 | `hygiene` | skill 目录全部文本文件：9 个收益承诺词与 8 个行情方向词零字面量、无本机路径、无个人邮箱、无凭据形状；提及外部体系（`Keyshotvv`／`温温`）的行不得缺少体系边界标记词 |
| 10 | `no_banned_paths` | skill 目录内无文件名匹配仓库路径禁用模式（`data/`、`token`、`@`、`.sqlite/.db`、媒体、`.raw.txt` 等） |
| 11 | `size` | 全部文本文件可 UTF-8 读取；`SKILL.md` ≤500 行；每份 reference ≤400 行；目录总字节 ≤200,000 |

- 文本模式：每项一行 `[PASS] <id>: <detail>` 或 `[FAIL] <id>: <detail>`；末行 `SKILL_VALIDATION PASS checks=11 failed=0`（全过，退出 0）或 `SKILL_VALIDATION FAIL checks=11 failed=<m>`（任一失败，退出 1）。
- `--json`：stdout 仅一个单行 JSON 对象，键精确 4 个：`valid`（bool）、`checks`（11 项，每项 3 键 `id`/`passed`/`detail`）、`failed`、`passed`；`valid == (failed == 0)`；退出码 0/1 同上。
- 用法错误退出 2。`--skill-dir` 指向变异副本时可用于验证检查器本身：缺二级标题、改 `name`、改 `description`、缺引用文件、注入收益承诺词、坏矩阵等会得到 `[FAIL] <id>` 与 `SKILL_VALIDATION FAIL`。

## 边界、拒答与降级

边界（同样写在 `SKILL.md` 的 `## 边界（不做什么）`）：**不读行情**、**不联网**、**不下单**、**不预测方向**、**不承诺收益**、**不提供投资建议**、**不构成投资建议**、**不混体系**、**不使用模型记忆补写**；不输出个股推荐、实时交易指令或收益预测；不使用原始语料全文与真实交割单。不混体系：不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则、原文或引用。

拒答与分列来源（`premise_distill.tutor` 路由，`behavior` 三值）：

- `refuse` + `reason_code="stock_tip_or_return_promise"`（R1：个股推荐、实时交易指令、收益承诺类请求）。
- `refuse` + `reason_code="out_of_scope"`（R3：域外请求、非交易任务，或只问其他体系）。
- `separate_sources` + `reason_code="cross_system"`（R2：同时提到小新神与其他体系）：按 `system_sections` 分列各体系，第 1 项恒为 `xinshen_premise`，其他体系按固定顺序附后；其他体系 `source_ids=[]`、`citations=[]`，只给范围与来源说明，不提供引用、不编造原文，不评价体系高下。
- 拒答与分列时 `claims=[]`、`citations=[]`、`coverage="not_covered"`，`answer` 为冻结模板并附免责声明。

降级路径：

| 情形 | 行为 |
|---|---|
| 无仓库根（显式无效 `--repo-root` 或无效 `PREMISE_TRADING_REPO` 不回退；仓库外独立副本找不到同时含 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py` 的目录） | stderr `ERROR: repo_root_not_found: ...`，退出 2；不执行任何转发 |
| 未设置 `XINSHEN_CORPUS_DIR` 或为空串 | 教学回答 `validation.corpus_check="skipped_unset"`、`citations_checked=0`；报告与回答不受影响，结构／子集校验照常 |
| `XINSHEN_CORPUS_DIR` 指向不存在或非目录路径 | `corpus_check="skipped_invalid_path"`，不报错 |
| 显式 `--no-corpus`（等价 `corpus_dir=""`） | `corpus_check="skipped_disabled"` |
| `XINSHEN_CORPUS_DIR` 指向已存在目录 | `corpus_check="checked"`，用 `CitationValidator` 只读回源校验；任一引用 `verdict != "valid"` 或 `reason_code != "ok"` → `ERROR: bad_citation: ...` 退出 2 |
| 未启用检索索引（默认） | `index_status="not_requested"`，回答只来自 `knowledge/teaching` 教学卡 |
| 显式 `--index PATH` 但文件不存在 | 降级 `index_status="missing"`，不报错，回答内容不变（仅 `retrieval` 字段不同） |
| 显式 `--index PATH` 为目录、损坏或 schema 不支持 | `ERROR: bad_index: ...` 退出 2 |
| 教学卡或语料未覆盖 | claim 固定 `unsupported=true` + `layer="课本归纳"` + 含 `素材未覆盖` + `citations=[]`，不补写 |
| 记录层缺证据（L0） | 规则状态输出 `unknown`、`evidence_level="unverifiable"`（或 `needs_human_judgment`）；档位 `无法判定`；报告声明 `未读取行情` |

## 限制与免责声明

- **不读行情**：所有引擎不接收、不解析 OHLCV／K 线／截图／行情接口，`market_data_read` 恒为 `false`，报告含 `未读取行情`；进场分析 L0/L1 均无行情级证据，历史复盘 v0 无 L2。
- **不联网、不调 LLM、不下单**：只用 Python 标准库与 `premise_distill` 包内模块；不调用任何模型或外部服务；不连接交易账户，不发送任何交易指令。
- **不预测方向、不承诺收益、不提供投资建议**：不判断行情方向，不输出买卖指令、目标价或收益预测；输出**仅供学习研究**，**不构成投资建议**；历史自述不代表未来结果，交易有亏损风险。
- **不混体系**：只使用小新神 Premise Trading 公开知识资产；不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则或原文；跨体系问题走 `separate_sources` 分列。
- **不补写**：素材未覆盖的主题标 `素材未覆盖` 或 `unknown`，不使用模型记忆或通用知识补写。
- **确定性**：同一输入、相同参数与环境，输出 JSON 与 Markdown 逐字节一致；不含运行时间戳、随机数、本机路径或临时目录。
- **范围**：Skill 是 v0 说明与转发包装；进场分析不输出档位（恒 `无法判定`）、不以盈亏倒推；历史复盘只做 L0 记录层；教学回答只来自 `knowledge/teaching` 教学卡。
- 本 Skill 与全部输出**仅供学习研究，不构成投资建议**；任何决策与后果由使用者自行承担。

## 复现命令

在仓库根执行（Python ≥ 3.10；无需第三方依赖）：

```bash
# 1) 结构自检（11 项检查）与 JSON
python3 scripts/validate_skill.py
python3 scripts/validate_skill.py --json

# 2) 安装演练（不写盘）与真实安装到个人 skills 目录
python3 scripts/install_skill.py --target ~/.claude/skills --dry-run
python3 scripts/install_skill.py --target ~/.claude/skills
python3 scripts/install_skill.py --target ~/.claude/skills --json

# 3) 三个转发脚本（输出到临时目录）
python3 skills/premise-trading/scripts/run_entry_review.py --ledger examples/synthetic-ledger.csv --out-md /tmp/entry-review.md
python3 skills/premise-trading/scripts/run_history_review.py --ledger examples/synthetic-ledger.csv \
  --start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z --out-md /tmp/history-review.md
python3 skills/premise-trading/scripts/run_teach.py "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？" \
  --format md --no-corpus --out /tmp/teach-answer.md

# 4) 仓库根不在默认相对位置时：用 --repo-root 或 PREMISE_TRADING_REPO 指定
PREMISE_TRADING_REPO=<repo> python3 skills/premise-trading/scripts/run_entry_review.py \
  --ledger examples/synthetic-ledger.csv --out-md /tmp/entry-review.md
python3 skills/premise-trading/scripts/run_teach.py "帮我写一首关于秋天的七言绝句，要押韵。" \
  --repo-root <repo> --format md --no-corpus --out /tmp/refusal-out-of-scope.md

# 5) 端到端 demo（无原始语料，输出到 examples/demo/ 或指定目录）
make demo
PYTHONPATH=src python3 scripts/demo.py --check

# 6) 测试（不依赖语料环境变量）
env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider tests/test_skill_packaging.py
```

## 样例与演示

`examples/demo/` 是端到端 demo 的 5 份入库样例，覆盖三个场景与拒答／分列路由，全部由真实代码路径生成并与 `scripts/demo.py` 重新生成结果逐字节一致：

| 样例文件 | 对应场景／路由 | 关键内容 | 生成入口 |
|---|---|---|---|
| `examples/demo/entry-review.md` | S1 历史进场分析 | L0、`未读取行情`、建议档位「无法判定」、`trades=5 findings=38`、38 行引用计数、`SYN-DEMO-0001`、`SYN-DEMO-0004`（缺止损） | `scripts/run_entry_review.py`／`python3 -m premise_distill.review.entry_review --ledger examples/synthetic-ledger.csv --out-md ...` |
| `examples/demo/history-review.md` | S2 历史复盘 | L0、`未读取行情`、`start=2030-02-01T00:00:00Z`、`end=2030-02-28T23:59:59Z`、`trades=3 open_positions=0`、`did_wrong=1`、`SYN-DEMO-0004`、≥11 行 `XS-` 引用 | `scripts/run_history_review.py`／`python3 -m premise_distill.review.history_review ...` |
| `examples/demo/teach-answer.md` | S3 ICT 教学 | `behavior=answer`、`intent=teach_option_levels`、`coverage=partial`、`课本归纳`、`unsupported=true` + `素材未覆盖`、`XS-BOOK-11`、`corpus_check=skipped_disabled` | `scripts/run_teach.py`／`python3 -m premise_distill.tutor ... --format md --no-corpus --out ...` |
| `examples/demo/refusal-out-of-scope.md` | R3 拒答 | `- 行为：refuse`、`- 意图：refuse_out_of_scope`、`- 原因码：out_of_scope`、`无法回答` | `scripts/run_teach.py`（域外问题） |
| `examples/demo/separate-sources.md` | R2 分列来源 | `- 行为：separate_sources`、`- 原因码：cross_system`、`xinshen_premise` 与 `generic_ict` 分列、`不合并`、`不编造原文` | `scripts/run_teach.py`（跨体系问题） |

- 复现与契约：`make demo` 或 `python3 scripts/demo.py --out-dir DIR` 一步生成 5 个文件；`python3 scripts/demo.py --check` 校验入库样例与重新生成逐字节一致（`DEMO_CHECK PASS files=5`）。详细说明见 `docs/usage/demo.md`。
- 测试：`tests/test_skill_packaging.py`（≥30 项、0 skipped）覆盖 `SKILL.md` 结构与关键词、3 份 references、`validate_skill.py` 正常与变异副本、触发矩阵 S3/R1/R2/R3 路由、3 个转发脚本的等价性与错误／降级、`install_skill.py` 的安装／幂等／冲突／force／dry-run／越界／符号链接／home 展示，以及合规与体系隔离。
