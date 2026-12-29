# premise-trading-distill v0.1.0 全量评测报告

本报告对应 `evals/results/v0.1.0.json`（由 `evals/run_all.py --suite all --out` 生成），
记录 v0.1.0 的离线评测口径、11 个门禁套件的逐项结果、阈值对照、局限与复现命令。
评测只使用仓库内的种子、知识资产与合成 demo；不联网、不调用 LLM judge、不读取原始语料。

## 概述

- 评测入口：`evals/run_all.py`。`--suite all` 按固定顺序运行 11 个门禁套件：
  `schema`、`citations`、`retrieval`、`refusal`、`tristate`、`teaching`、`record_review`、
  `entry_review`、`demo`、`compliance`、`determinism`；另有两个可选套件
  `citations_corpus` 与 `retrieval_live`。
- 结果文件：`evals/results/v0.1.0.json`，canonical JSON（UTF-8、LF、2 空格缩进、
  键按字典序、非 ASCII 不转义、以 `\n` 结尾）；顶层 8 键
  `eval_id`/`gate`/`ok`/`schema_version`/`suite`/`summary`/`suites`/`version`。
- 汇总：`summary.passed = 429`、`summary.failed = 0`、`suites_passed = 11`、
  `suites_failed = 0`、`suites_total = 11`、`ok = true`；11/11 套件通过。
- 确定性：同一输入两次运行 `--suite all --out` 输出逐字节一致；`--suite all --check PATH`
  重新计算 canonical 字节并与文件原始字节比较，相等时末行输出
  `EVAL_CHECK PASS suites=11 suite=all`。输出不含时间戳、不含本机路径、不含原始语料。
- 合规：9+8 个禁用词字面量为零、10 类合规扫描 0 违规、语料指纹扫描 0 命中；
  全部评测素材为仓库内合成或公开摘要数据，评测过程不读取原始语料。
- 本报告的逐套件表与 `evals/results/v0.1.0.json` 的 `ok`/`passed`/`failed` 逐项相等。

## 方法

评测输入全部来自仓库内文件：`evals/seed/*`（`citation_cases.json`、`refusal_cases.json`、
`rule_tristate_cases.json`、`teaching_qa.json`、`record_review_case.json`、
`synthetic_ledger.csv`）、`evals/retrieval_golden.json`、回放基线
`evals/results/retrieval-v0.json`、知识资产 `knowledge/`（`rules/a-plus-rubric.json`、
`terminology.md`、`cases/`、`teaching/`、`source_manifest.json`）、schema
`evals/schema/*.json` 与合成 demo `examples/demo/`。门禁套件不读取原始语料
（不读 `XINSHEN_CORPUS_DIR` 指向的目录），也不读取本地 `data/` 索引目录。

**引用校验分两层，彼此独立**：

1. **引用结构校验（corpus=unset，328 项）**：`citations` 套件只读 manifest 与知识资产，
   逐条检查四个字段非空、`source_id` 存在于 manifest 且不属于 `missing`、locator 前缀与
   来源类型匹配、`file` 为 manifest 路径的 basename、quote 长度 1..120 且无换行。
   10 个 seed 案例（5 valid / 5 invalid，invalid 期望 reason_code 前缀为
   quote_not_found、locator_mismatch、quote_from_other_source、file_source_mismatch、
   quote_altered 之一）+ 318 条知识引文（rubric 148、terminology 37、cases 72、
   teaching 61）全部结构合法；quote 预算 7373 字符 ≤ 12,000，单条最大 68 ≤ 120，
   fabricated_sources=0，missing_source_citations=0。
2. **回源校验（corpus=on，`citations_corpus` / `CitationValidator`，328/328）**：
   可选套件，仅在设置 `XINSHEN_CORPUS_DIR` 指向可用语料目录时启用；调用
   `premise_distill.citations.CitationValidator` 对 10 个 seed 案例核对
   `verdict`/`reason_code`，并对 318 条知识引文逐条回源（期望全部 `verdict=valid`）。
   `XINSHEN_CORPUS_DIR` 未设置输出 `SKIP citations_corpus: corpus_unset` 退出 0；
   路径无效输出 `SKIP citations_corpus: corpus_invalid` 退出 0（标准错误附
   `NOTE: corpus path invalid`）。2026-12 本机对只读语料的离线复核结果为 328/328。

**检索校验分两层，彼此独立**：

1. **回放基线（干净 clone，不读 `data/`）**：`retrieval` 套件读取
   `evals/retrieval_golden.json`（20 条 positive、6 条 negative）与
   `evals/results/retrieval-v0.json`，重算 `recall@5`（20/20 = 1.00，阈值 0.90）、
   负例通过数（6/6）、来源解析（`hits_checked=1300`、`unresolved=0`、
   `missing_source_hits=0`、`percent_resolved=100.0`）与基线一致性（命中、索引摘要、
   计数均与记录相等）。不访问 `data/index.sqlite`。
2. **实时索引重跑（`retrieval_live`，需本地 `data/`）**：若 `data/index.sqlite` 或
   `data/cleaned/chunks.jsonl` 不存在，输出 `SKIP retrieval_live: index_missing` 退出 0；
   存在时以子进程调用 `evals/run_retrieval_eval.py`（golden、index、cleaned、manifest、
   config）并要求 `threshold_met=true`、`negatives.passed=true`、
   `source_resolution.unresolved=0`、`recall_at_5 >= 0.90`。本报告生成时在含 `data/`
   的本机跑通：hits 20/20、recall@5=1.0、negatives.passed=true、unresolved=0。

**拒答口径（§4.2.4）**：`refusal` 套件 15 个案例（10 refuse + 5 separate_sources）
15/15 满足契约：`behavior` 与 `reason_code` 匹配、`coverage=not_covered`、
`citations=[]`、`claims=[]`、`validate_answer` valid、免责声明完整、分列场景的
非本体系段 `source_ids=[]` 且 `citations=[]`、xinshen 段有来源。现行 tutor 拒答话术为
「无法回答」+ 结构化 `coverage=not_covered`，**拒答文本不含字面「素材未覆盖」**
（`literal_weicoverage_cases=0`）；字面「素材未覆盖」的 100% 门禁作用于教学边界答案
`TQ-02`、`TQ-03`（以及 general not_covered 文案），本报告不宣称拒答文本字面含「素材未覆盖」。
`contract_rate=1.0`、`not_covered_rate=1.0`、`citations_total=0`、`fabricated_citations=0`。

**其它套件口径**：

- `schema`：`evals/schema/*.json` 2 份（case 与 suite 各 1），JSON 合法、`$schema`
  为 json-schema.org、顶层 `type=object`、`properties`/`required` 一致、`$ref` 可解析。
- `tristate`：9 条种子（pass/fail/unknown 各 3）核对教材文件名与 Source ID 均属 manifest、
  pass/fail 未出现未覆盖类标记且 evidence 含教材文件名、unknown 含未覆盖/无法判定类标记；
  另 4 个引擎探针核对 entry_review 计数（38 findings：0 pass / 0 fail / 32 unknown /
  6 na）、非判定资格规则（AF-6、REVIEW-2）为 na/not_applicable（2 条）、
  history_review 规则比较 5 条全 unknown、规则比较引用全属 rubric 引文集合。
- `teaching`：3 个教学案例；`TQ-01` covered、`TQ-02` partial（含字面「素材未覆盖」且
  不含公式/百分比阈值）、`TQ-03` not_covered（含字面「素材未覆盖」）；claims 11、
  unsupported 3、citations 24、fabricated 0、expected citation 5/5。
- `record_review`：history_review 报告（L0，不读取行情）10 项检查：unverifiable 9、
  did_wrong 1（SYN-0005）、rule_comparison 5 条全 unknown、引用 47 条全属 rubric 集合、
  markdown 158 行含未读取行情声明与免责声明。
- `entry_review`：entry_review 报告（L0，grade=无法判定，不读取行情）10 项检查：
  findings 38（unknown 32、na 6）、引用 76 条全属 rubric 集合（每条 finding 2 条）、
  SYN-0005 的 stop_price 与 r_multiple 为 null、markdown 160 行。
- `demo`：两次 `scripts/demo.py --check` 子进程（环境移除 `XINSHEN_CORPUS_DIR`、
  设 `PYTHONDONTWRITEBYTECODE=1`）均输出 `DEMO_CHECK PASS files=5`；5 个 demo 产物
  sha256/行数/内容禁含日期路径语料 token 逐项核对。
- `compliance`：公共范围扫描 14 个目录 + 13 个显式文件，10 类违规（promise、direction、
  local_path、email、credential、isolation、new_file_literal、corpus_token、hash_only、
  disclaimer）全部为 0；`files_scanned` 需 ≥ 120。
- `determinism`：5 对输出（entry_review、history_review、teach_tq01/02/03）两次调用的
  UTF-8 字节相同，10 份输出中 `2026-`、本机路径、语料 token 命中均为 0。
- 全程不读原始语料、不联网、纯标准库（仅 `premise_distill` 来自 `src/`）、无 LLM judge；
  评测输出仅含聚合指标、ID、计数、布尔、枚举字符串与公开产物 sha256。

## 环境

- Python ≥ 3.10（CI 使用 Python 3.12）；实现只用标准库，外加仓库内 `src/premise_distill`。
- 离线环境；Linux（本次为 WSL2 上的 Linux）；不联网，评测过程无网络访问。
- 门禁套件不依赖 `data/` 目录，干净 clone 可直接运行；`XINSHEN_CORPUS_DIR` 未设置时
  `citations_corpus` 输出 skip，`retrieval_live` 在无 `data/` 时输出 skip。
- 本地无 `make` / `gitleaks` 时的等价口径：`make eval` 的 recipe 是
  `evals/run_all.py --suite all` 的等价 `sh -c` 调用（本地可直接执行同一条 python 命令）；
  gitleaks 由 `compliance` 套件的标准库凭据正则扫描兜底，CI 流水线（`.github/workflows/ci.yml`）
  再以固定版本 gitleaks 真跑 0 命中。`scripts/scan_history.py` 的历史扫描不含 gitleaks，
  只做指纹/路径/邮箱/凭据/提交信息检查。
- 运行命令前建议设置 `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1`，运行器自身也会把
  `src/` 加入 `sys.path`。

## 逐套件结果

| 套件 | ok | passed | failed | 关键指标 |
|---|---|---|---|---|
| schema | true | 2 | 0 | schema_files=2；schema_errors=0 |
| citations | true | 328 | 0 | 318 条知识引文+10 seed；quote 7373/12,000，max 68/120；fabricated=0 |
| retrieval | true | 26 | 0 | recall@5=1.00（≥0.90）；hits 20/20；negatives 6/6；unresolved=0 |
| refusal | true | 15 | 0 | 15/15 契约；contract_rate=1.0；not_covered_rate=1.0；citations_total=0 |
| tristate | true | 13 | 0 | 9 seed + 4 probes；consistency_rate=1.0；entry 38 findings（unknown 32、na 6） |
| teaching | true | 3 | 0 | cases=3；claims 11；citations 24；fabricated=0 |
| record_review | true | 10 | 0 | unverifiable=9；rule_comparison 5/5 unknown；citations 47；markdown 158 行 |
| entry_review | true | 10 | 0 | findings=38（unknown 32、na 6）；citations 76；markdown 160 行 |
| demo | true | 7 | 0 | demo_check 2/2；5 artifacts sha256 一致 |
| compliance | true | 10 | 0 | 10 类 0 违规；files_scanned=138（≥120） |
| determinism | true | 5 | 0 | 5 pairs byte-identical；date/path/token hits 0 |

逐套件要点：

- `schema`（2/2）：2 份 schema 文件均通过结构与 `$ref` 校验。
- `citations`（328/328）：10 个 seed 案例 + 318 条知识引文全部通过结构校验；
  budget_ok=true，quote_budget_chars=7373，quote_max_chars=68，fabricated_sources=0。
- `retrieval`（26/26）：20 条正例全部命中（recall@5=1.00），6 条负例全部通过，
  `hits_checked=1300`、unresolved=0、percent_resolved=100.0。
- `refusal`（15/15）：10 refuse + 5 separate_sources 全部满足契约，0 引用、0 编造。
- `tristate`（13/13）：9 seed 全部一致 + 4 个引擎探针全部通过。
- `teaching`（3/3）：coverage 3/3、validate valid 3/3、expected citation 5/5。
- `record_review`（10/10）：10 项检查全过，引文归属违规 0。
- `entry_review`（10/10）：10 项检查全过，引文归属违规 0。
- `demo`（7/7）：2 次 `--check` 通过 + 5 个产物 sha256/行数一致。
- `compliance`（10/10）：10 类违规计数全为 0（`files_scanned` 138 ≥ 120）。
- `determinism`（5/5）：5 对输出逐字节一致。

## 阈值对照

`evals/results/v0.1.0.json` 的 `gate` 对象冻结 9 项：`byte_mismatches_max=0`、
`citation_resolvable_rate=1.0`、`fabricated_sources_max=0`、`forbidden_words_max=0`、
`quote_budget_chars_max=12000`、`quote_max_chars_max=120`、`recall_at_5_min=0.9`、
`refusal_contract_rate=1.0`、`tristate_consistency_rate=1.0`。逐项对照如下（均通过）：

| 套件 | 阈值（冻结） | 实测 | 结论 |
|---|---|---|---|
| schema | schema_files_min=2，failed_max=0 | schema_files=2，failed=0 | 通过 |
| citations | cases=10，knowledge_citations=318，fabricated_sources_max=0，quote_budget_chars_max=12,000，quote_max_chars_max=120 | cases=10，318 条，fabricated=0，budget 7373/12,000，max 68/120 | 通过 |
| retrieval | queries=20，hits_min=18，recall@5_min=0.90，negatives=6，unresolved_max=0，fabricated_max=0，forbidden_hit_max=0 | hits=20，recall@5=1.00（≥0.90），negatives 6/6，unresolved=0，0，0 | 通过 |
| refusal | cases=15，contract_rate=1.0，not_covered_rate=1.0，citations_total_max=0，fabricated_citations_max=0 | 15/15，1.0，1.0，0，0 | 通过 |
| tristate | cases=9（3/3/3），consistency_rate=1.0，entry_findings=38，entry_unknown=32，entry_na=6，entry_pass=0，entry_fail=0，history_rule_unknown=5 | 13/13，consistency_rate=1.0，38/32/6/0/0/5 | 通过 |
| teaching | cases=3，coverage_matched=3，validate_valid=3，fabricated_citations_max=0 | 3/3，3，3，0 | 通过 |
| record_review | unverifiable=9，rule_comparison_total=5，rule_comparison_unknown=5，citations_membership_violations_max=0 | 9，5，5，0 | 通过（10/10） |
| entry_review | findings=38，pass=0，fail=0，unknown=32，na=6，citations_membership_violations_max=0 | 38，0，0，32，6，0 | 通过（10/10） |
| demo | demo_files=5，demo_check_runs=2，demo_check_passes=2，failed_max=0 | 5，2，2，failed=0 | 通过（7/7） |
| compliance | files_scanned_min=120，10 类 violations_max=0 | files_scanned=138，10 类 0 违规 | 通过（10 类 0 违规） |
| determinism | pairs=5，byte_mismatches_max=0，runtime_date_hits_max=0，local_path_hits_max=0，corpus_token_hits_max=0 | 5，0，0，0，0 | 通过（5/5） |

关键门禁值：引用可解析率 100%、0 编造来源；`recall@5` ≥ 0.90（实测 1.00）；
来源解析 100%（`hits_checked=1300`、unresolved=0）；拒答 15/15 契约、not_covered 100%；
三态 13/13；教学 3/3；记录复盘 10/10；进场分析 10/10；demo 7/7；合规 10 类 0 违规；
确定性 5/5 逐字节一致；引文预算 7373/12,000、单条 68/120。

## 汇总

- 11/11 套件通过；`evals/results/v0.1.0.json` 的 `summary` 为
  `passed=429`、`failed=0`、`suites_passed=11`、`suites_failed=0`、`suites_total=11`，
  `ok=true`。
- 各套件 passed 之和 2+328+26+15+13+3+10+10+7+10+5 = 429，与 `summary.passed` 一致。
- 可选套件：`citations_corpus` 在 `XINSHEN_CORPUS_DIR` 未设置时 skip；`retrieval_live`
  在本地 `data/` 存在时通过（hits 20/20、recall@5=1.0）。

## 局限

- 种子规模小：`citations` 10 例、`retrieval` 20 正例 + 6 负例、`refusal` 15 例、
  `tristate` 9 例、`teaching` 3 例；指标是这些固定种子上的确定性结果，不代表更广分布的覆盖。
- `retrieval` 门禁是已入库基线回放（`evals/results/retrieval-v0.json`），不是重新索引；
  重新索引需本地 `data/` 并走可选 `retrieval_live`。
- `citations` 门禁是引用结构校验，不是全文回源；全文回源（corpus=on）由可选
  `citations_corpus` / `CitationValidator` 承担。
- 无 LLM judge、无语义评估：所有判定为规则/结构判定，不能替代人工语义审阅。
- `record_review` 与 `entry_review` 为 L0 复盘，不读取行情；结论基于合成 ledger 与 rubric。
- 不覆盖真实交割单或个人交易记录；全部输入为仓库内合成数据。
- 本报告的数值仅描述本仓库当前版本评测结果，仅供学习研究，不构成投资建议。

## 复现命令

在仓库根目录执行（建议 `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1`）：

```bash
# 生成结果并逐字节比较（干净 clone 即可，不读取 data/）
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --out /tmp/eval-v0.1.0.json
cmp evals/results/v0.1.0.json /tmp/eval-v0.1.0.json

# 校验入库结果（末行应为 EVAL_CHECK PASS suites=11 suite=all）
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json

# 单套件
python3 evals/run_all.py --suite schema

# 可选：回源校验（需设置语料目录）
XINSHEN_CORPUS_DIR=... python3 evals/run_all.py --suite citations_corpus

# 可选：本地索引重跑（需 data/）
python3 evals/run_all.py --suite retrieval_live

# 全历史扫描
python3 scripts/scan_history.py

# 一键评测（CI 使用同一入口）
make eval
```

## 免责声明

本报告与所有评测输出仅供学习研究，不构成投资建议。所有输入数据均为仓库内合成样例或公开摘要，
不包含真实交易记录；任何策略结论均需自行独立验证并承担风险。
