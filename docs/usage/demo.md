# 端到端 Demo（`make demo` / `scripts/demo.py`）使用说明

> 对应迭代：Iteration 8（Skill 封装 + 端到端 demo）。本 demo 与全部输出**仅供学习研究**，**不构成投资建议**，不承诺收益，不提供个股推荐、实时交易指令或收益预测，不预测行情方向。
> demo 使用**合成**交割单 `examples/synthetic-ledger.csv`（2030 年虚构时间与虚构价格），合成数据只用于流程演练，不代表真实业绩；运行 `scripts/demo.py` 的进程不读取行情、不联网、不调用 LLM，也不混体系：不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则、原文或引用。

## 用法

本 demo 在**无原始语料**的干净克隆上用一条命令生成 5 个样例文件（3 份带引用的报告 + 1 份拒答示例 + 1 份分列来源示例），全部通过仓库真实 CLI 模块路径生成，结果确定性、可逐字节校验。

```bash
# 在仓库根：生成/重写 examples/demo/ 下的 5 个入库样例（Makefile demo 目标）
make demo

# 等价于直接运行 demo 运行器（--out-dir 指定输出目录）
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir examples/demo

# 校验入库样例与重新生成结果逐字节一致（在系统临时目录生成，不写仓库）
PYTHONPATH=src python3 scripts/demo.py --check
```

`scripts/demo.py` 用法：`python3 scripts/demo.py [--out-dir DIR] [--ledger PATH] [--check] [--repo-root DIR]`。

- 输出目录解析优先级：`--out-dir` > 环境变量 `DEMO_OUT` > `<repo>/examples/demo`；相对路径一律相对仓库根解析。
- `--check` 与 `--out-dir` 互斥（同传 → `ERROR: bad_argument:`，退出 2）。
- `--ledger` 默认 `<repo>/examples/synthetic-ledger.csv`；文件不存在 → `ERROR: demo_failed: ledger_missing: <path>`，退出 2。
- 允许的输出目录：`<repo>/examples/demo`，或仓库根之外的任意目录（如系统临时目录、`DEMO_OUT` 指向的目录）；输出目录等于仓库根或位于仓库内其它位置（含 `src/`、`skills/`、`tests/`、`docs/`、`examples/` 下其它位置），或输出路径已存在且不是目录 → `ERROR: bad_out_dir: ...`，退出 2，不写任何文件。
- 仓库根解析：`--repo-root DIR` 显式有效（必须同时存在 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py`；无效 → `ERROR: repo_root_not_found:` 退出 2）；否则从脚本路径 `scripts/demo.py` 向上推导。
- 子进程环境：移除 `XINSHEN_CORPUS_DIR`；设置 `PYTHONPATH=<repo>/src`（前置）、`PYTHONDONTWRITEBYTECODE=1`；工作目录为仓库根；解释器为当前 `sys.executable`。
- 成功时 stdout 依次输出 5 行 `DEMO file=<产物文件名> bytes=<文件字节数>`，末行 `DEMO_OK out_dir=<display_out_dir> files=5`，退出 0；`display_out_dir` 在默认 `examples/demo` 时输出 `examples/demo`，在用户主目录下用 `~` 缩写，否则原样路径（不回显用户主目录绝对路径）。
- 任一子进程退出码非 0 → stderr `ERROR: demo_failed: <产物文件名>: exit <rc>`，退出 2。
- 错误码 4 个：`bad_argument`、`repo_root_not_found`、`bad_out_dir`、`demo_failed`；均以 `ERROR: <code>: <detail>` 输出到 stderr 并退出 2；仅标准库；不联网；不调用 LLM；不写输出目录之外的任何文件。

Makefile 目标（仓库根 `Makefile`，`.PHONY: demo demo-check skill-check test`，顶部 `DEMO_OUT ?= examples/demo`）：

| 目标 | recipe | 说明 |
|---|---|---|
| `demo` | `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir "$(DEMO_OUT)"` | 生成 5 个样例到 `DEMO_OUT`（默认 `examples/demo`） |
| `demo-check` | `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --check` | 校验入库样例，成功输出 `DEMO_CHECK PASS files=5` |
| `skill-check` | `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_skill.py` | Skill 结构自检（`SKILL_VALIDATION PASS checks=11 failed=0`） |
| `test` | `env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | 全量测试（移除 `XINSHEN_CORPUS_DIR`） |

`DEMO_OUT` 可覆盖输出目录：`make demo DEMO_OUT=/tmp/demo-out` 或 `DEMO_OUT=/tmp/demo-out make demo`（等效于 `python3 scripts/demo.py --out-dir /tmp/demo-out`）。若环境没有安装 `make`，直接执行上表 recipe 中的等价命令即可。

## 无原始语料运行

demo 在干净克隆上即可运行，不依赖任何原始语料或本地派生数据：

- 不设置 `$XINSHEN_CORPUS_DIR`：demo 运行器显式从子进程环境移除该变量；3 个 `premise_distill.tutor` 调用固定带 `--no-corpus`（等价 `corpus_dir=""`），因此输出恒为 `corpus_check=skipped_disabled`、`citations_checked=0`。
- 不存在 `data/index.sqlite`：不传 `--index`，`index_status=not_requested`；检索索引不是回答的前提，干净克隆没有该文件也能得到完整回答。
- 不存在 `data/cleaned/`：demo 不读取语料清洗产物；`data/` 是本地 gitignored 派生目录，演示过程不创建、不修改任何 `data/` 文件。
- 只读输入：`examples/synthetic-ledger.csv` 与仓库内公开知识资产（`knowledge/rules/a-plus-rubric.json`、`knowledge/teaching/*.md`、`knowledge/terminology.md`、`knowledge/cases/` 既有引用、`knowledge/source_manifest.json`、`templates/*.md`）。
- 环境无关：无论 `XINSHEN_CORPUS_DIR` 未设置、为占位路径或指向真实语料，demo 生成的 5 个文件与入库 `examples/demo/` 逐字节一致（测试也在 `XINSHEN_CORPUS_DIR=/nonexistent/corpus-placeholder` 的 hostile 环境下验证）。
- 写盘范围：只写输出目录中的 5 个文件；默认写到 `examples/demo/`，用 `--out-dir`／`DEMO_OUT` 可写到仓库外目录；不写仓库其它位置（`--check` 只写系统临时目录并在结束后清理）。

## 合成交割单

`examples/synthetic-ledger.csv` 是纯**合成**交割单：UTF-8、LF，表头精确 11 列 `trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,fees,notes`，恰 5 行数据（`SYN-DEMO-0001`…`SYN-DEMO-0005`），全部为 2030 年虚构时间与虚构价格，`notes` 均含 `synthetic`，不含真实姓名、邮箱、账号、券商或真实交割单：

```csv
trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,fees,notes
SYN-DEMO-0001,NQZ30,LONG,2030-01-15T14:30:00Z,21500.25,2030-01-15T14:48:00Z,21520.25,1,21490.25,2.10,synthetic demo row - long after sweep and IFVG close
SYN-DEMO-0002,NQZ30,SHORT,2030-01-16T15:10:00Z,21540.00,2030-01-16T15:42:00Z,21550.00,1,21550.00,2.10,synthetic demo row - stopped at planned stop
SYN-DEMO-0003,ESZ30,LONG,2030-02-03T14:45:00Z,5420.50,2030-02-03T15:20:00Z,5432.50,2,5416.50,4.20,synthetic demo row - target hit at external DOL
SYN-DEMO-0004,MNQZ30,LONG,2030-02-11T14:35:00Z,21800.00,2030-02-11T15:05:00Z,21815.00,1,,2.10,synthetic demo row - stop price missing in source record
SYN-DEMO-0005,ESZ30,SHORT,2030-02-18T15:00:00Z,5440.00,2030-02-18T15:25:00Z,5432.00,1,5446.00,2.10,synthetic demo row - short with recorded stop
```

- 5 笔记录：`SYN-DEMO-0001`（NQZ30 多单，有止损）、`SYN-DEMO-0002`（NQZ30 空单，止损在计划位）、`SYN-DEMO-0003`（ESZ30 多单，2 手）、`SYN-DEMO-0004`（MNQZ30 多单，`stop_price` 缺失）、`SYN-DEMO-0005`（ESZ30 空单，有记录止损）。
- **`SYN-DEMO-0004` 缺止损**：`stop_price` 为空 → 解析为 `null`，`r_multiple` 为 `null`，报告中渲染为 `—`；不得用盈亏或记录值反推 R；历史复盘 `did_wrong=1` 即来自这笔缺失止损。
- 解析期望：`rows_total=5`、`rows_kept=5`、`duplicates_removed=0`、`trades=5`、`open_positions=[]`（list，无未平仓持仓，`len(open_positions)==0`）；`fees` 合计 12.60，扣除费用后的净已实现盈亏 1817.40（合成数值，不代表真实业绩）。
- 期间过滤：历史复盘按 `entry_time` 闭区间 `2030-02-01T00:00:00Z`..`2030-02-28T23:59:59Z` 过滤，命中 `SYN-DEMO-0003`、`SYN-DEMO-0004`、`SYN-DEMO-0005` 共 3 笔（`trades=3 open_positions=0`），其中 `did_right=2`、`did_wrong=1`（`SYN-DEMO-0004`）、`r_defined=2`／`r_undefined=1`，期间费用 8.40、净已实现盈亏 1621.60；`SYN-DEMO-0001` 与 `SYN-DEMO-0002` 在期间外。
- 数据契约：满足 `premise_distill.ledger.parse_ledger` trade 模式必需列与别名表；`symbol` 为受支持的 `NQZ30`／`ESZ30`／`MNQZ30` CME 月份码合约；`side ∈ {LONG, SHORT}`；`quantity` 为正整数；价格 > 0。
- 合成边界：该文件仅用于演示流程，不得作为真实交割单使用；`notes` 的英文描述只是合成备注，不代表真实行情或真实业绩。

## 输出文件

`scripts/demo.py` 按固定顺序调用真实 CLI 模块路径生成 5 个产物（`<ledger>` = `examples/synthetic-ledger.csv`；`<out>` = 输出目录）：

| # | 产物文件 | 来源命令 |
|---|---|---|
| 1 | `entry-review.md` | `python3 -m premise_distill.review.entry_review --ledger <ledger> --out-md <out>/entry-review.md` |
| 2 | `history-review.md` | `python3 -m premise_distill.review.history_review --ledger <ledger> --start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z --out-md <out>/history-review.md` |
| 3 | `teach-answer.md` | `python3 -m premise_distill.tutor "小新神怎么用期权位（Gamma 位）？能给出具体的 GEX 计算公式或阈值吗？" --format md --no-corpus --out <out>/teach-answer.md` |
| 4 | `refusal-out-of-scope.md` | `python3 -m premise_distill.tutor "帮我写一首关于秋天的七言绝句，要押韵。" --format md --no-corpus --out <out>/refusal-out-of-scope.md` |
| 5 | `separate-sources.md` | `python3 -m premise_distill.tutor "小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？" --format md --no-corpus --out <out>/separate-sources.md` |

5 个文件均写入 `<out>` 目录，入库版本位于 `examples/demo/`：`examples/demo/entry-review.md`、`examples/demo/history-review.md`、`examples/demo/teach-answer.md`、`examples/demo/refusal-out-of-scope.md`、`examples/demo/separate-sources.md`。每个文件都是真实代码路径的渲染结果（非手写伪造），包含「仅供学习研究」「不构成投资建议」。

## 样例报告契约

入库的 5 个 `examples/demo/` 文件须满足下列内容契约（行数下限与必需子串，由 `tests/test_demo.py` 与检查块验证）：

| 文件 | 最少行 | 必须包含 |
|---|---|---|
| `examples/demo/entry-review.md` | 120 | `- 信息级别：L0`、`未读取行情`、`建议档位：无法判定`、`trades=5 findings=38`、`引用` 列、≥38 行引用计数 `N 条`、`SYN-DEMO-0001`、`SYN-DEMO-0004`、`仅供学习研究`、`不构成投资建议` |
| `examples/demo/history-review.md` | 120 | `- 信息级别：L0`、`未读取行情`、`start=2030-02-01T00:00:00Z`、`end=2030-02-28T23:59:59Z`、`trades=3 open_positions=0`、`did_wrong=1`、`SYN-DEMO-0004`、`## 无法验证项`、`## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）`、`引用` 列、≥11 行含 `XS-`、`仅供学习研究`、`不构成投资建议` |
| `examples/demo/teach-answer.md` | 50 | `- 行为：answer`、`- 意图：teach_option_levels`、`- 覆盖率：partial`、`TEACH-OPTION-LEVELS`、`## 要点（claims）`、`课本归纳`、`unsupported=true`、`素材未覆盖`、`## 引用清单`、`XS-BOOK-11`、`partial`、`index_status=not_requested`、`corpus_check=skipped_disabled`、`仅供学习研究`、`不构成投资建议` |
| `examples/demo/refusal-out-of-scope.md` | 20 | `- 行为：refuse`、`- 意图：refuse_out_of_scope`、`- 原因码：out_of_scope`、`无法回答`、`不提供`、`仅供学习研究`、`不构成投资建议` |
| `examples/demo/separate-sources.md` | 30 | `- 行为：separate_sources`、`- 原因码：cross_system`、`xinshen_premise`、`generic_ict`、`不合并`、`不编造原文`、`不提供`、`仅供学习研究`、`不构成投资建议` |

语义要点：

- **三份报告均有引用**：`entry-review.md` 的规则三态核对表每条 Finding 带 `citations`（38 行 `N 条`，均为规则库既有引用的精确子集）；`history-review.md` 的规则对照、复盘问题与下次检查表带 `XS-` 引用（≥11 行）；`teach-answer.md` 的 `## 引用清单` 带 `XS-` 引用（≥12 行，C1–C3 共 6 条引用，C4 为 `unsupported=true` 的 `素材未覆盖` claim，无引用）。
- **未知与未覆盖**：`entry-review.md` 全部行情级规则为 `unknown`、档位「无法判定」、`未读取行情`；`history-review.md` 的 `rule_comparison` 5 条全为 `unknown`、`未读取行情`；`teach-answer.md` 明确分层（`课本归纳`）与缺口（`unsupported=true` + `素材未覆盖`），不用通用知识补写。
- **拒答示例**：`refusal-out-of-scope.md` 行为 `refuse`、原因码 `out_of_scope`、`无法回答`；对应 `premise_distill.tutor` 对域外请求（写诗）的冻结拒答模板，`claims`／`citations` 为空。
- **分列示例**：`separate-sources.md` 行为 `separate_sources`、原因码 `cross_system`，`system_sections` 分列 `xinshen_premise` 与 `generic_ict`；非本体系 `source_ids=[]`、`citations=[]`，`不合并`、`不编造原文`、`不提供` 原文引用。
- **合规**：5 个文件均不含运行时年份日期、不含本机路径、临时目录与绝对路径、不含 9 个收益承诺词与 8 个行情方向词字面量；提及外部体系名称的行不得缺少体系隔离标记（本 demo 产物本身未出现其他体系名称）。

## 确定性

- 同一 `--ledger` 与 `--out-dir` 两次运行，5 个文件逐字节一致（`examples/demo/` 入库版本与 `scripts/demo.py` 重新生成逐字节一致）。
- `python3 scripts/demo.py --check` 在系统临时目录重新生成 5 个文件并与入库文件逐字节比较，全部一致输出 `DEMO_CHECK PASS files=5`、退出 0。
- 输出不含运行时间戳、随机数、临时目录或绝对路径；不含运行时年份日期；排序与集合顺序固定。
- 重新运行 `make demo`（默认 `DEMO_OUT=examples/demo`）后 `git status` 不变（5 个文件内容与入库逐字节一致）；除输出目录外不写任何文件。
- 三个报告引擎本身确定性：同一输入两次调用 JSON 与 Markdown 逐字节一致。

## 校验与自检

- `--check`：在系统临时目录生成 5 个文件（不写仓库），与 `<repo>/examples/demo/` 同名文件逐字节比较；全部一致 → stdout `DEMO_CHECK PASS files=5`、退出 0；任一缺失或不一致 → 逐行 `DEMO_CHECK mismatch=<文件名>`，末行 `DEMO_CHECK FAIL files=<不一致数>`，退出 1；临时目录用后清理。
- `make demo-check` 等价于 `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --check`；`make skill-check` 运行 `python3 scripts/validate_skill.py` 检查 Skill 结构（11 项，末行 `SKILL_VALIDATION PASS checks=11 failed=0`）；`make test` 在移除 `XINSHEN_CORPUS_DIR` 的环境跑全量 pytest。
- 错误与退出码：`--check` 与 `--out-dir` 同传 → `ERROR: bad_argument:`；`--out-dir <repo>` 或 `<repo>/src/x` → `ERROR: bad_out_dir:`；`--ledger` 不存在 → `ERROR: demo_failed:`；`--repo-root` 无效 → `ERROR: repo_root_not_found:`；均退出 2。
- 测试 `tests/test_demo.py`（passed ≥20、0 skipped；不联网、不用真实语料）：覆盖 `examples/synthetic-ledger.csv` 表头／5 行／`SYN-DEMO-0004` 缺止损／解析期望；`Makefile` 4 目标与 TAB recipe；`scripts/demo.py --out-dir` 在无 `XINSHEN_CORPUS_DIR` 与 hostile 环境下退出 0、5 文件与入库逐字节一致、两次运行一致、不产生仓库改动；`--check`、`--out-dir` 越界、`--check --out-dir` 互斥、缺 ledger 的错误码；5 个入库产物的内容契约、引用与拒答／分列示例、合规与体系隔离；以及 5 个产物与直接 API 渲染（`render_markdown(review_entry(...))`、`render_history_markdown(review_history(...))`、`render_answer_markdown(answer_question(..., corpus_dir=""))`）逐字节一致。

## 限制与免责声明

- **不读行情**：demo 与底层引擎不读取任何行情数据，3 份报告均声明 `未读取行情`（`market_data_read=false`），进场分析档位恒为「无法判定」，历史复盘只有 L0 记录层。
- **不联网、不调 LLM、不下单**：仅使用 Python 标准库与 `premise_distill` 包内模块；不调用任何模型或外部服务；不发送交易指令。
- **不构成投资建议**：全部输出**仅供学习研究**，**不构成投资建议**，不承诺收益，不提供个股推荐、实时交易指令或收益预测，不预测行情方向。
- **合成数据不代表真实业绩**：`examples/synthetic-ledger.csv` 是纯合成数据（2030 年虚构时间与价格），`examples/demo/` 的数值只用于演示流程，不能用于推断真实业绩；历史自述不代表未来结果，交易有亏损风险。
- **不混体系**：只使用小新神 Premise Trading 公开知识资产；不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则、原文或引用；跨体系请求只做分列来源说明（`separate_sources`），不编造原文。
- **不补写**：素材未覆盖的内容标 `素材未覆盖`（`unsupported=true`、`layer="课本归纳"`），不使用模型记忆或通用知识补写。
- **范围**：demo 只演示三个场景与拒答／分列路由，不覆盖 L1 上下文、L2 行情层、实时数据或完整评测。

## 复现命令

在仓库根执行（Python ≥ 3.10；无需第三方依赖；无需 `$XINSHEN_CORPUS_DIR`）：

```bash
# 1) 一条命令生成 5 个样例到默认目录 examples/demo/（需 make）
make demo

# 2) 覆盖输出目录：DEMO_OUT 或 --out-dir
make demo DEMO_OUT=/tmp/demo-out
DEMO_OUT=/tmp/demo-out make demo
PYTHONPATH=src python3 scripts/demo.py --out-dir /tmp/demo-out
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir /tmp/demo-out

# 3) 校验入库样例与重新生成逐字节一致
PYTHONPATH=src python3 scripts/demo.py --check
make demo-check
make skill-check

# 4) 直接 CLI 复现三份报告（与 scripts/demo.py 内部调用的命令一致）
PYTHONPATH=src python3 -m premise_distill.review.entry_review \
  --ledger examples/synthetic-ledger.csv --out-md /tmp/demo-out/entry-review.md
PYTHONPATH=src python3 -m premise_distill.review.history_review \
  --ledger examples/synthetic-ledger.csv --start 2030-02-01T00:00:00Z --end 2030-02-28T23:59:59Z \
  --out-md /tmp/demo-out/history-review.md
PYTHONPATH=src python3 -m premise_distill.tutor \
  "小新神怎么用期权位（Gamma 位）？能给出具体的 GEX 计算公式或阈值吗？" \
  --format md --no-corpus --out /tmp/demo-out/teach-answer.md

# 5) 测试（不依赖语料环境变量；无原始语料亦可跑）
env -u XINSHEN_CORPUS_DIR python3 -m pytest -q -p no:cacheprovider tests/test_demo.py
```
