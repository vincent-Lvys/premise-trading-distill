# ITER-20261229-02-cleaning-v0 引用/合规独立审校报告（Iteration 2：语料清洗管线 v0）

- 日期：2026-12-29
- 审校角色：`compliance-review-iter2`（引用/合规审校；独立于构建与 QA，未参与本迭代任何实现，未参与 QA 执行）
- 迭代 / 分支：`ITER-20261229-02-cleaning-v0`（分支 `iter/ITER-20261229-02-cleaning-v0`）
- 冻结依据：`docs/requirements/REQ-20261229-02-cleaning-v0.md` v1.0（§2 硬约束、§4 数据契约、§5 AC1 / AC2 / AC4、§5 AC8 合规部分、§6 验收方法）
- 职责依据：REQ §6 责任链「`compliance-review-iter2` 复核 AC1、AC2、AC4 与 AC8 的只读、引用回查、隐私合规」及任务要求「独立复核 AC1（确定性 / 原始只读 / 交付物 / 标准库）、AC2（可追溯 / 引用回查）、AC4（无污染 / 合规）与 AC8 合规部分」
- 审校对象（仓库相对路径）：
  - `docs/requirements/REQ-20261229-02-cleaning-v0.md`
  - `docs/sources/cleaning-spec-v0.md`、`docs/sources/cleaning-report-v0.md`、`docs/sources/chunk-schema.md`
  - `scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`scripts/eval_cleaning_retrieval.py`
  - `src/premise_distill/cleaning/`（`__init__.py`、`config.py`、`normalize.py`、`parse.py`、`pipeline.py`、`retrieval_smoke.py`、`verify.py`）
  - `config/cleaning.yaml`、`pyproject.toml`、`.github/workflows/ci.yml`、`.gitignore`、`knowledge/source_manifest.json`
  - `tests/test_cleaning.py`、`tests/test_cleaning_ablation.py`、`tests/test_repo_hygiene.py`、`tests/fixtures/cleaning/`（13 文件）
  - `evals/seed/citation_cases.json`、`evals/seed/retrieval_queries.json`、`evals/results/cleaning-v0.json`
  - `data/cleaned/`（`segments.jsonl`、`chunks.jsonl`、`excluded.jsonl`、`manifest.json`，本地派生层，只读）
  - 只读语料根 `$XINSHEN_CORPUS_DIR`（109 个 manifest 来源；只读回源与只读哈希快照）
- 审校方式：只读审阅 + 独立复跑 REQ §5.1 的 C1 / C2 / C4 / C8 + 独立脚本复算（fixture 语料重合度、locator 形式、`context_header`、PII / 链接令牌 / 提及抽复核、输出路径串、报告数字交叉核对）。复跑 `eval_cleaning_retrieval.py` 时输出写入临时文件并与仓库内 `evals/results/cleaning-v0.json` 逐字节比对，未改写仓库结果文件。
- 独立性：不修改实现、配置、测试、结果文件、REQ、QA 产物；不执行 git 写操作；不写入只读语料；唯一写入为本报告。全部命令运行前后 `data/cleaned/` 4 文件与 `evals/results/cleaning-v0.json` 的 sha256 不变（见 §3.5）；按 `knowledge/source_manifest.json` 对 109 个来源文件做运行前后 sha256 快照，差异 0。本报告不含语料原文（仅含规则标记词、公开种子条目编号与计数 / 长度 / 哈希）。

## 结论

**通过（复审，2026-12-29；初审 1 项阻塞项 B-1 已关闭）**

- **最终结论（复审）**：通过。构建角色修复 B-1 后，本审校于 2026-12-29 独立复审（§11）：`tests/fixtures/cleaning/` 13 个文件（12,998 字节）全部为自造合成内容；按与初审相同的 8 字符 CJK 滑窗口径复测，fixture 归一化文本 6,331 字符中 18 字符命中（0.28%），仅为规则必需标记词 `本地 Whisper` 的 2 处（`T01.md`、`notion.md` 各 1 处，最长 9 字符），≥3 CJK 口径 0 命中；任意字符口径最长逐字同串 36 字符为 JSON 结构串（非内容）；无成句 / 真实标题 / 真实 ID / 真实日期 / 真实引文残留。C1 / C2 / C4 / C8 复跑全部退出 0 且 `PASS`，`verify_cleaning.py --check all` 五项 PASS，`pytest -q` 85 passed，`data/cleaned/` 4 文件、`evals/results/cleaning-v0.json` 与 109 个语料来源哈希不变。**B-1 关闭；AC1（①–⑥）、AC2（①–⑦）、AC4（①–④）、AC8 合规部分（①–⑤）全部通过；非阻塞项 N-2 关闭，N-1 / N-3 / N-4 维持不阻塞。**
- **初审记录（保留，不删除、不弱化）**：初审于 2026-12-29 判「不通过（1 项阻塞项 B-1）」——`tests/fixtures/cleaning/` 13 个文件并非纯合成。按 8 字符滑窗对 109 个语料源文件复测，fixture 归一化文本 6,526 字符中 745 字符（11.4%）落在语料原文片段内（收紧为每窗 ≥3 个 CJK 字符则 610 字符、9.3%）；11/13 个文件有 ≥1 处命中，最长连续命中 96 字符（`T01.md` 前两行文字稿页眉与语料页眉逐字相同）。内容层命中包括：4 条公共种子短引文（CC-01 / CC-02 / CC-04 / CC-05，最长 46 字符）、`notion.md` 内 CC-04 短引文后接的 23 字符未公开续文（合计连续 38 字符）、23 字符 Notion 模板行、真实小红书 `note_id` 2 个与真实标题片段、真实 X 推文开头（含 JSON 包裹逐字同串 31 字符）与真实 `created_at`、B 站真实标题前缀与真实 `pub_time`、`discord.jsonl` 的 CC-04 / CC-05 句与真实消息时间。C4 的四项机械条件（≥1 文件、合计 ≤200 KB、文件名不含 at 符号、无禁用子目录名）全部满足、`AC4 PASS scanned=48 violations=0`；但「不含语料原文」是 REQ §1 交付物表与 AC4 ④ 的明文内容条件，C4 命令未覆盖，按 REQ §6「单条 AC 内全部子检查满足才算通过」判 AC4 ④ 不满足。未发现个人邮箱、凭据、链接令牌取值或成段原文泄漏，隐私风险低；修复面限于测试 fixture 与其断言（见 §6.4、§8）。
- **初审其余审校项**：AC1（①–⑥）、AC2（①–⑦）、AC4 ①②③ 与 AC8 合规部分（①–⑤）初审即满足；初审复跑 C1、C2、C4、C8 均退出 0 且输出 `PASS`：`AC1 PASS tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 files=4`、`AC2 PASS segments=23530 chunks=18364 valid_quotes=5/5`、`AC4 PASS scanned=48 violations=0`、`AC8 PASS pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0`。
- 不代签：AC3、AC5、AC6、AC7 的领域结论由 `domain-review-iter2` 出具；QA 结论由 `qa-iter2` 出具；Leader 终验由 `team-lead` 出具（见 §2）。

## 1. 逐项检查表总览

| 验收项（REQ v1.0） | 审校结论 | 关键证据（独立复跑 / 独立复算） |
|---|---|---|
| AC1 ① 交付物齐备 | 通过 | 清洗包 7 模块 + 3 脚本 + `config/cleaning.yaml` + 3 文档（79 / 83 / 81 行）+ 2 测试文件 + fixtures 13 文件 + `data/cleaned/` 4 文件；C1 退出 0 |
| AC1 ② 配置六键与切块参数 | 通过 | `config/cleaning.yaml` 为合法 YAML 映射；§4 六键齐备（`min_chars`、`max_segments_per_chunk=3`、`max_chunk_chars=1200`、`chitchat_patterns`、`boilerplate`、`term_aliases`），另含 `max_time_gap_seconds=120`、`low_info`；`term_aliases` 含 NQ / ES / OB / Micro / Macro Time / SSMT / SMT / Kill Zone 等 22 组 |
| AC1 ③ 仅标准库 | 通过 | AST 顶层 import 集合 = `__future__, argparse, dataclasses, datetime, hashlib, json, math, os, pathlib, premise_distill, re, sqlite3, subprocess, sys, tempfile, unicodedata, yaml`；唯一非标准库为 `yaml`，已在 `pyproject.toml` `optional-dependencies` 声明（`cleaning = ["PyYAML>=6.0"]`，`dev` 同步）；`dependencies = []`；无 socket / urllib / http / requests / httpx / aiohttp / openai / anthropic / transformers |
| AC1 ④ CLI | 通过 | 三脚本 `--help` 退出 0 且含 REQ 所列选项；`verify_cleaning.py --all` 与 `--check all` 均退出 0，五项按序 determinism → provenance → accounting → hygiene → gaps |
| AC1 ⑤ 确定性 | 通过 | C1 `tree_sha256=61f3d76b…`（与报告一致）；`manifest.json` 仅 6 个整数键；`pytest tests/test_cleaning.py -k deterministic -q` 5 passed；`eval` 复跑结果与仓库 JSON 逐字节一致（sha256 `64446064…`） |
| AC1 ⑥ 原始只读 | 通过 | 109 / 109 来源文件运行前后 sha256 一致（差异 0）；`verify determinism` 报 `corpus_diff=0`；语料目录未被写入 |
| AC2 ①–⑦ 可追溯 / 引用回查 | 通过 | C2 退出 0；`provenance PASS (segments=23530 chunks=18364 valid_quotes=5/5)`；独立复算字段、唯一性、定位串、上下文头、双轨约束与报告节全部一致（§5） |
| AC4 ① 页眉标记 0 命中 | 通过 | `hygiene PASS (chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13)`；语料侧 65 / 65 文字稿、26 / 26 Notion 标记存在（非空转） |
| AC4 ② 公开仓库不含清洗全文 / 原始语料 | 通过 | `git check-ignore -q data/cleaned/chunks.jsonl` 退出 0（4 文件均忽略）；`git ls-files` 70 个已跟踪文件，禁用路径 0 |
| AC4 ③ 公开交付物合规扫描 0 违规 | 通过 | C4 `scanned=48 violations=0`；独立复扫本机路径、邮箱、凭据、链接令牌取值、禁用词正向命中均为 0 |
| AC4 ④ 合成 fixture | 通过（复审；初审不通过 → B-1 已关闭） | 初审：4 项机械条件满足（13 文件 13,103 字节、路径无 at 符号、无禁用子目录、≥1 文件），但语句 / 标题 / ID 级语料原文覆盖 11.4%（B-1，§6.4）。复审（§11）：13 文件 12,998 字节全部自造合成；CJK 滑窗覆盖 18 / 6,331 字符 = 0.28%（仅 `本地 Whisper` 2 处，最长 9 字符），≥3 CJK 口径 0；任意字符最长同串 36 字符为 JSON 结构串；C4 PASS |
| AC8 ① pytest 与基线无回归 | 通过 | `pytest -q` 85 passed；原 5 个测试文件 43 passed；`tests/test_cleaning*.py` 2 文件运行退出 0 |
| AC8 ② verify --all / --check all | 通过 | 两者退出 0，五项 PASS |
| AC8 ③ 公开交付物合规扫描 | 通过 | 同 AC4 ③：`scanned=48 violations=0` |
| AC8 ④ 三文档齐备 | 通过 | 79 / 83 / 81 行；关键词与七个二级标题齐备（C8 与独立核对） |
| AC8 ⑤ `git ls-files` 无 `data/` | 通过 | 70 个已跟踪文件，`data/` 前缀 0 |
| **综合** | **通过（复审；B-1 已关闭）** | 初审 1 项阻塞项 B-1 经复审关闭（§11）；AC1、AC2、AC4、AC8 合规部分全部通过；非阻塞项 N-1 / N-3 / N-4 维持、N-2 关闭 |

## 2. 审校依据、独立性与不代签声明

- **依据**：`docs/requirements/REQ-20261229-02-cleaning-v0.md` v1.0 §2（硬约束）、§4（数据契约）、§5 AC1 / AC2 / AC4 / AC8、§6（责任链、判定规则、扫描范围、数据口径）；`docs/iterations/ITER-20261229-02-cleaning-v0.md`。
- **独立性**：本审校独立于构建（`build-knowledge-iter1` / `build-eval-iter1`）与 QA（`qa-iter2`）；只读审阅源码、配置、测试、结果与语料，独立复跑 REQ §5.1 命令并独立编写复算脚本；全部命令前后 `data/cleaned/` 4 文件与 `evals/results/cleaning-v0.json` 的 sha256 不变（§3.5），语料 109 个来源文件哈希不变；未执行任何 git 写操作；未修改实现、配置、测试、结果文件、REQ、QA 产物；唯一写入为本报告。
- **不代签声明**：本报告仅出具「引用/合规审校」结论，覆盖 AC1、AC2、AC4 与 AC8 合规部分；**不代签** `domain-review-iter2` 对 AC3、AC5、AC6、AC7 的领域结论，**不代签** `qa-iter2` 的 C1–C8 测试结论，不代替 Leader `team-lead` 做逐条终验。文中引用的 QA 产物与领域审校数字仅用于交叉核对，不作为本报告证据来源。
- **规则边界**：本报告按 REQ §6 的 48 文件扫描范围（`src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`）出具合规结论；另行做过全仓库扩展扫描，仅用于 §8 N-4 备注。

## 3. 独立执行的方法与命令

### 3.1 环境与前置

- 仓库根：`premise-trading-distill`（分支 `iter/ITER-20261229-02-cleaning-v0`）；Python 3（本机支持 SQLite FTS5 `trigram`）。
- 只读语料根：`export XINSHEN_CORPUS_DIR` 指向只读语料目录；`knowledge/source_manifest.json` 列 109 个来源。
- 执行前状态：`git ls-files` 70 个已跟踪文件；工作区 2 个已修改文件（`pyproject.toml`、`.github/workflows/ci.yml`：前者新增 PyYAML 可选依赖声明，后者 `pytest` 安装列表增加 `PyYAML`）与全部 Iteration 2 未跟踪交付物；`data/cleaned/` 4 文件已存在。
- 命令来源：将 REQ §5.1 代码块原样提取为 `C1.sh`–`C8.sh` 到 `/tmp` 临时目录后执行（`bash`）；另独立运行 `scripts/verify_cleaning.py --all` / `--check all`、`pytest` 子集、`eval_cleaning_retrieval.py` 与自写复算脚本。

### 3.2 REQ §5.1 命令结果（独立复跑）

| 命令 | 退出码 | 关键输出 / 结论 |
|---|---|---|
| C1（AC1） | 0 | `AC1 PASS tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 files=4` |
| C2（AC2） | 0 | `AC2 PASS segments=23530 chunks=18364 valid_quotes=5/5` |
| C4（AC4） | 0 | `AC4 PASS scanned=48 violations=0` |
| C8（AC8） | 0 | `AC8 PASS pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0` |

- 复跑时点：`docs/sources/cleaning-report-v0.md` 在审校过程中更新过一次（现行 83 行）；更新后已重跑 C4、C8 与 `verify_cleaning.py --check all`，结果与上表一致。
- 说明：C3、C5、C6、C7 属领域审校范围，本报告不以之为自身证据，仅在 §3.4 对 `eval` 结果文件复跑做一致性核对。

### 3.3 `verify_cleaning.py` 五项独立复跑（现行文件状态）

```
verify determinism: PASS (files=4 tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 corpus_diff=0)
verify provenance: PASS (segments=23530 chunks=18364 valid_quotes=5/5)
verify accounting: PASS (input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570)
verify hygiene: PASS (chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13)
verify gaps: PASS (gaps_len=1229)
```

`--check all` 退出 0；`--all` 亦退出 0。重跑前已对 `data/cleaned/` 与 `evals/results/cleaning-v0.json` 做快照，运行前后一致。

### 3.4 独立脚本复算与抽复核清单

| 复算 / 抽复核项 | 方法 | 结果 |
|---|---|---|
| fixture 语料重合度 | 只读读取 109 个来源文件，NFKC + 小写 + 去空白归一化；取含 ≥1 个 CJK 字符的 8 字符滑窗 n-gram 构建语料指纹集；对 `tests/fixtures/cleaning/` 13 个文件同法归一化并标记覆盖字符 | 归一化总长 6,526 字符，覆盖 745 字符 = 11.4%（≥3 CJK 口径 610 字符 = 9.3%）；11 / 13 文件有 ≥1 命中；最长连续命中 96 字符；2 个 distill 文件 0 命中（§6.4） |
| locator 形式 | 按 8 类来源的定位串正则校验全部 segment 与 chunk | 全部符合，`locator_bad = {}`；segment：video 4,137、textbook 264、notion 271、discord 18,813、x 8、bilibili 12、xhs 24、website 1；chunk：video 1,444、textbook 262、notion 269、discord 16,380、x 8、website 1 |
| `context_header` 与双轨约束 | 全部 18,364 chunk 检查 `text_index` 以 `context_header` 开头、`context_header` 以 `【来源 ` 起始；单单元 chunk 的 `text_raw` 不含 `context_header` | 违规 0；多单元 chunk 1,249 个（106 个 2 单元 + 1,143 个 3 单元），`text_raw` 均为 `null` |
| 输出路径串 | 对 `segments.jsonl` / `chunks.jsonl` 全部 `text_raw` 与 `text_index` 搜索 Linux 挂载前缀与 Windows 盘符正则 | Linux 挂载前缀 0；Windows 盘符路径 6 处文本命中（2 个 segment：`XS-BOOK-02#00011`、`XS-BOOK-12#00030`；2 个 chunk：`XS-BOOK-02#c00011`、`XS-BOOK-12#c00029`），均继承自课本源内容（§8 N-1） |
| 邮箱 / 链接令牌 / 提及抽复核 | 对 `segments.jsonl` 的 `text_raw`、`chunks.jsonl` 的 `text_index` 独立正则扫描 | `text_raw` 邮箱 5 处（同一第三方 Prop Firm 业务支持邮箱：Notion 第 23 页 2 个单元各 2 处 + Discord 1 条消息 1 处，非个人邮箱）；`text_index` 已替换 `[邮箱已脱敏]`（3 个 chunk）；6 条 Discord 消息的小红书分享链接令牌在 `text_index` 已替换 `[令牌已脱敏]`（6 个 chunk）；Discord chunk 16,380 / 16,380 上下文头均为时间标签格式；含 at 符号的 Discord chunk 6 个（本人 YouTube 频道链接 3 个、百科机器人提及 3 个）；全部 chunk 中含 at 符号的共 157 个（其余为课本正文的公开账号引用）；`pii_hits=0` |
| 报告数字交叉核对 | 将 `cleaning-report-v0.md` 各节数字与 `manifest.json`、`segments.jsonl`、`chunks.jsonl`、`excluded.jsonl`、`evals/results/cleaning-v0.json` 实测值逐项比对 | 全部一致；Discord 长消息拆分独立复算 = 11 条消息 → 25 个 `split_long_unit` 单元（3 条各 3 段 + 8 条各 2 段），18,799 → 18,813（+14），与现行报告 L37 一致（§8 N-3） |
| 三文档与测试关键词 | 行数、必需关键词、`##` 标题 | 79 / 83 / 81 行；`cleaning-spec` 7 键、`chunk-schema` 10 键、报告 7 个二级标题齐备 |
| `pytest -k deterministic` / `-k tokenizer` | 独立运行 | 各 5 passed，退出 0 |
| `eval_cleaning_retrieval.py` 复跑 | `--raw --cleaned --out` 写临时文件后与 `evals/results/cleaning-v0.json` 做 `cmp` 与 sha256 比对 | 逐字节一致（`EVAL_BYTE_IDENTICAL`）；raw 19 / 20 = 0.9500，cleaned 20 / 20 = 1.0000，退出 0；未改写仓库结果文件 |
| `git` 只读核对 | `git ls-files`、`git check-ignore -q`（4 个 cleaned 文件）、`git status --short` | 已跟踪 70 文件、禁用路径 0；`data/cleaned/` 4 文件均被忽略（rc=0）；工作区无本审校产生的改动 |

### 3.5 输出守恒

全部只读命令运行前后，以下 sha256 不变（`before` 与 `after` 快照 `diff` 为空）：

```
fb4a04044741f143446fbada0382ba9f265098b7b9ce49fa8398e9121081fb12  data/cleaned/segments.jsonl
aec011074e533b9b6d0a30e465c21b8d0867d38b93f675d6b98eaaf1dfaf1fda  data/cleaned/chunks.jsonl
d2932f461f57c8b755a3e7a51e873d6a891850db0cc8bf3008855b4f3dd73a77  data/cleaned/excluded.jsonl
efbaafecd127000c4a489255ee18601e3fc1a33112e84e6f3a0e6ae67e1adc7e  data/cleaned/manifest.json
64446064aada10f66f1ad837a40b90aac6b0b95af50b8d24c2230167f18626ea  evals/results/cleaning-v0.json
```

语料侧：运行前后按 `knowledge/source_manifest.json` 对 109 个来源文件计算的 sha256 快照差异 0。

## 4. AC1 复核（确定性 / 原始只读 / 交付物 / 标准库）

| 子项 | 结论 | 证据 |
|---|---|---|
| ① 交付物齐备 | 通过 | `src/premise_distill/cleaning/` 7 个模块（含 `__init__.py`）；`scripts/clean_corpus.py`、`scripts/verify_cleaning.py`、`scripts/eval_cleaning_retrieval.py`；`config/cleaning.yaml`；`docs/sources/cleaning-spec-v0.md`（79 行）、`cleaning-report-v0.md`（83 行）、`chunk-schema.md`（81 行）；`tests/test_cleaning.py`、`tests/test_cleaning_ablation.py`；`tests/fixtures/cleaning/`（13 文件、12,998 字节，复审时点）；`data/cleaned/` 4 文件（`segments.jsonl` 13,241,921 B、`chunks.jsonl` 13,056,379 B、`excluded.jsonl` 302,997 B、`manifest.json` 124 B） |
| ② 配置六键与参数 | 通过 | 顶层键 = `min_chars`、`max_segments_per_chunk`、`max_chunk_chars`、`max_time_gap_seconds`、`chitchat_patterns`、`low_info`、`boilerplate`、`term_aliases`；§4 六键全部存在；`min_chars=5`、`max_segments_per_chunk=3`、`max_chunk_chars=1200`、`max_time_gap_seconds=120`；`term_aliases` 22 组含 NQ / ES / OB / Micro / Macro Time / SSMT / SMT / Kill Zone |
| ③ 仅标准库 | 通过 | AST 顶层 import：`__future__, argparse, dataclasses, datetime, hashlib, json, math, os, pathlib, premise_distill, re, sqlite3, subprocess, sys, tempfile, unicodedata, yaml`；仅 `yaml` 非标准库且已在 `pyproject.toml` `optional-dependencies` 声明；无网络 / LLM 模块；`subprocess` 仅用于本地 `git` 只读命令 |
| ④ CLI | 通过 | 三脚本 `--help` 退出 0；`clean_corpus.py --help` 含 `--corpus` / `--out` / `--config`；`verify_cleaning.py --help` 含 `--check`、五检查名与 `all`、`--all`；`--check all` 与 `--all` 均按 determinism → provenance → accounting → hygiene → gaps 顺序运行并退出 0 |
| ⑤ 确定性 | 通过 | C1 `AC1 PASS tree_sha256=61f3d76b… files=4`；`verify determinism: PASS (files=4 tree_sha256=61f3d76b… corpus_diff=0)`；`manifest.json` 仅 6 个整数键、无日期；`pytest -k deterministic -q` 5 passed；`eval` 复跑逐字节一致；输出不含运行时间 / 随机数；报告 `## determinism` 记录同哈希（§8 N-1 为报告措辞精度说明，不影响本项判定） |
| ⑥ 原始只读 | 通过 | C1 `corpus_diff=0`；独立快照：109 / 109 来源文件运行前后 sha256 一致；`git status` 未出现语料路径（语料在仓库外） |

说明：REQ §2 / §4 关于输出「无本机绝对路径」的表述，实现在流水线自身生成的字段（相对 `file`、相对 `locator`、`manifest.json`、`context_header`）上成立，输出中不存在 Linux 挂载前缀或仓库绝对路径；两个课本来源单元在 `text_raw` / `text_index` 中原样保留了源内容自带的 Windows 盘符路径串，见 §8 N-1（非阻塞）。

## 5. AC2 复核（可追溯 / 引用回查）

| 子项 | 结论 | 证据 |
|---|---|---|
| ① 字段非空、ID 唯一 | 通过 | `provenance` 全量校验通过；独立复算：23,530 个 `unit_id` 唯一、18,364 个 `chunk_id` 唯一；`source_id` 均属清单 109 来源；`file` 为源 basename 或相对文件名；`raw_hash` 全部匹配 `^sha256:[0-9a-f]{64}$`；`flags` 均为数组 |
| ② `raw_hash` 规则 | 通过 | `verify provenance` 通过；独立复算 segment 的 `raw_hash == sha256(text_raw)`；单单元 chunk 的 `text_raw` / `raw_hash` 与对应 segment 一致（17,115 个）；多单元 chunk `text_raw` 为 `null` 且 `raw_hash` 为各 unit `raw_hash` 以 `|` 连接后的二次 sha256（1,249 个） |
| ③ locator 形式 | 通过 | 独立正则复算 100% 符合，`locator_bad = {}`：文字稿含 `[hh:mm:ss–hh:mm:ss]` 与 `char:` 偏移标记；课本 / Notion 含 `§` 与 `L<数字>-L<数字>`；Discord 含消息 ID 与可选 `char:` 切片；X / B 站 / 小红书含各自 ID 定位 |
| ④ locator 回查 100% | 通过 | `verify provenance: PASS (segments=23530 chunks=18364 valid_quotes=5/5)`；C2 退出 0 |
| ⑤ 种子引用 5 / 5 | 通过 | `valid_quotes=5/5`；独立复核 `evals/seed/citation_cases.json` 的 CC-01、CC-02、CC-03、CC-04、CC-05 均在对应 `source_id` + `file` 的 segment `text_raw` 归一化后命中 |
| ⑥ 上下文头不入 quote、`text_index` 不作 quote | 通过 | 18,364 / 18,364 chunk 的 `text_index` 以非空 `context_header` 开头（违规 0）；单单元 chunk 的 `text_raw` 不含 `context_header`（违规 0）；`text_index` 仅作检索层（schema 与 spec 均有声明） |
| ⑦ 报告 `## provenance` | 通过 | 报告 L16–L23 记录回查口径、来源分布、`raw_hash` 规则、5 / 5 匹配、双轨约束与 `verify provenance` 结果，数字与实测一致 |

## 6. AC4 复核（无污染 / 合规）

### 6.1 AC4 ① 固定页眉 / 页脚 / 元数据行进入索引 0 条

- `verify_cleaning.py --check hygiene` 退出 0：`chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13`。
- 五个标记 `本地 Whisper`、`原始音频见`、`术语修复版`、`Notion page id:`、`app 链接:` 在全部 18,364 个 chunk 的 `text_index` 命中 0（独立复算一致）。
- 语料侧非空转：65 / 65 份文字稿含三个文字稿标记；26 / 26 页 Notion 含两个元数据标记；fixture 语料侧自检同样通过。
- `boilerplate_removed` 标记 96 个 segment；模板行只从 `text_index` 剔除，`text_raw` 保留。
- 结论：通过。

### 6.2 AC4 ② 公开仓库不含清洗全文 / 原始语料

- `git check-ignore -q data/cleaned/chunks.jsonl` 退出 0；`segments.jsonl`、`excluded.jsonl`、`manifest.json` 同样被忽略（rc=0）。
- `git ls-files` 共 70 个已跟踪文件；按 `_TRACKED_BAD_RE` 口径复算禁用路径 0：无 `data/`、`private/` 前缀，无 `transcripts_zh/`、`transcripts_fixed/`、`corpus/`、`raw/`、`media/` 目录，无 `discord_xinshen_dedup.jsonl`，无 `.mp4/.srt/.wav/.mp3/.m4a`、`.raw.txt`、`.sqlite/.sqlite3/.db`。
- 结论：通过。（提交后范围提示见 §8 N-4。）

### 6.3 AC4 ③ 公开交付物合规扫描 0 违规

扫描范围（REQ §6）：`src/`、`scripts/`、`config/`、`docs/sources/`、`docs/evals/`、`evals/results/`、`evals/seed/`、`tests/`，共 48 个文本文件（`tests` 21、`src` 7、`evals/seed` 7、`scripts` 5、`docs/sources` 5、`config` 1、`docs/evals` 1、`evals/results` 1；其中 `tests/fixtures/cleaning/` 13 个）。

| 子项 | 结论 | 证据 |
|---|---|---|
| (a) 本机绝对路径前缀 | 通过 | C4 0 违规；独立复扫 48 文件：Linux 挂载前缀 0、Windows 盘符正则 0 |
| (b) 个人邮箱形状 | 通过 | 0 命中；48 文件内仅出现允许例外形状（GitHub 的 git 地址 / noreply 地址），独立复扫非允许邮箱 0 |
| (c) 凭据 / 私钥形状 | 通过 | 0 命中；扫描模式由字符串拼接构造，不写会匹配自身的字面量；`.github/workflows/ci.yml` 的扫描正则为正则元字符形式，不自匹配（该文件不在 48 文件范围，属补充核对） |
| (d) 禁用词正向命中 | 通过 | 0 违规；独立复扫的全部出现均在禁止 / 拒答 / 验收语境：`verify.py` 的禁用词表与语境标记正则、`config/cleaning.yaml` 的 `不保证收益` 模板模式、`docs/evals/seed-notes.md` 的反例说明、`evals/seed/refusal_cases.json` 的拒答用例（按 JSON 用例对象整体判断均含拒答 / 不构成 / 风险提示语境） |
| (e) 链接令牌取值 | 通过 | 0 命中；48 文件内仅有字段名说明与字符串拼接形式的匹配模式（`xsec` 与 `token` 分段），无取值形状 |
| (f) Discord 他人昵称 / 业务邮箱 | 通过 | `hygiene` 的 `pii_hits=0`；抽复核见 §6.5 |

### 6.4 AC4 ④ 合成 fixture —— 初审阻塞项 B-1（已由复审关闭，见 §11）

> 本节为初审记录（改写前 fixture，13 文件 13,103 字节）；构建角色已按本节「修复要求」完成改写，本审校复审确认 B-1 关闭，复审数据见 §11。

**机械条件（C4 口径，初审时点）**：13 个文件、合计 13,103 字节（≤200 KB）；`tests/fixtures/cleaning/` 下路径无 at 符号；子目录仅 `distill_20261226/dedupe/`，不含 `data` / `cleaned` / `discord` / `notion` / `transcripts` / `corpus` / `raw`；`AC4 PASS scanned=48 violations=0`。

**内容条件（REQ §1「合成 fixture，不含语料原文」、AC4 ④「为合成 fixture」）**：不满足。独立复测方法：只读读取 109 个 manifest 来源文件，NFKC + 小写 + 去空白归一化；构建含 ≥1 个 CJK 字符的 8 字符滑窗 n-gram 集合；对 13 个 fixture 文件同法归一化并统计被覆盖字符。

| 文件 | 归一化字符 | 覆盖字符 | 覆盖率 | 最长逐字同串 | 命中性质 |
|---|---:|---:|---:|---:|---|
| `T01.md` | 477 | 131 | 27.5% | 96 | 前两行文字稿页眉与真实页眉逐字相同（含 `本地 Whisper`、`原始音频见`、`术语修复版` 标记词） |
| `T02.md` | 152 | 55 | 36.2% | 49 | 同上（页眉第一行） |
| `book.md` | 1,631 | 88 | 5.4% | 46 | CC-02 引文整句（46 字符）与 CC-01 引文整句（32 字符） |
| `citation_cases.json` | 1,179 | 114 | 9.7% | 48 | FX-01 / FX-02 / FX-04 / FX-05 引用 CC-01 / CC-02 / CC-04 / CC-05 原文（含 JSON 引号包裹） |
| `notion.md` | 359 | 113 | 31.5% | 38 | CC-04 短引文（15 字符）+ 23 字符未公开续文；23 字符 Notion 模板行；社区与 app 链接模板片段 |
| `discord.jsonl` | 778 | 77 | 9.9% | 22 | 最长逐字同串为结构性提及词加 JSON 包裹（非内容引文）；内容引文 CC-05 19 字符、CC-04 15 字符；首条消息时间 `2026-11-15 00:41` 与 CC-05 真实消息时间一致 |
| `bilibili.json` | 274 | 54 | 19.7% | 27 | 真实动态标题前缀（含 JSON 包裹）与真实 `pub_time` `2026-12-23 11:41:14` |
| `x.jsonl` | 259 | 29 | 11.2% | 31 | 真实推文开头（含 JSON 包裹）与真实 `created_at` 字段 |
| `xhs.jsonl` | 193 | 48 | 24.9% | 29 | 真实 `note_id` 两个（`6a4297b70000000011015306`、`6a6d83a1000000003301eb7e`）；真实标题前缀（含 JSON 包裹）；首条 `date` 与真实一致 |
| `website.md` | 80 | 19 | 23.8% | 41 | 真实 About 页标题片段（抓取日期 + 站点名，含 Markdown 标题行） |
| `manifest.json` | 899 | 17 | 1.9% | 13 | 结构性短串（`title` 字段与「第一章」等通用词） |
| `distill_20261226/repair_log.jsonl` | 98 | 0 | 0.0% | 5 | 无有效命中（仅通用结构串） |
| `distill_20261226/dedupe/duplicate_sessions.json` | 147 | 0 | 0.0% | 6 | 无有效命中（仅通用结构串） |
| **合计** | **6,526** | **745** | **11.4%** | **96** | 11 / 13 文件有 ≥1 命中；收紧为每窗 ≥3 个 CJK 字符时 610 字符 = 9.3% |

口径说明：「覆盖字符 / 覆盖率」= 被任一含 CJK 的 8 字符同串 n-gram 覆盖的归一化字符占比（衡量片段密度）；「最长逐字同串」= 与 109 个来源文件之一的归一化文本的最长公共连续子串长度（衡量最长原文片段）。两者均在同一归一化（NFKC + 小写 + 去空白）下计算。

**已公开与否的分类**：

- 已在此前公开交付物中出现：CC-01 / CC-02 / CC-04 / CC-05 四条短引文（`evals/seed/citation_cases.json`）；对应视频标题（`knowledge/source_manifest.json` 中 XS-V39 / XS-V43 的 `title` 字段，fixture 为截断形式）；`不要花钱买 ICT 课程` 的转述（`evals/seed/retrieval_queries.json` 的查询文本，非原文）。
- 本迭代 fixture 新引入、此前未在已跟踪公开文件中出现的语料内容：文字稿页眉整行（96 / 49 字符，项目生成的页眉文本，非博主正文）；`notion.md` 的 23 字符续文（CC-04 之后的原句后半）；`notion.md` 的 23 字符模板行全文；2 个真实小红书 `note_id` 与真实标题片段；真实 X 推文开头（含 JSON 包裹最长逐字同串 31 字符）与真实 `created_at`；真实 B 站 `pub_time`；Discord 真实消息时间。
- 未发现：个人邮箱、凭据 / 私钥形状、链接令牌取值、完整段落（归一化最长逐字同串除 `T01.md` 96 字符页眉整行与 `T02.md` 49 字符页眉外，最大为 `citation_cases.json` 48 字符与 `book.md` 46 字符的公共种子引文；正文内容最长 46 字符为已公开种子引文，其次 38 字符为 CC-04 + 续文）、他人 Discord 昵称。

**判定依据与修复要求**：

- REQ §1 交付物表把 `tests/fixtures/cleaning/` 的交付要求写为「合成 fixture，不含语料原文」；AC4 ④ 首句为「`tests/fixtures/cleaning/` 为合成 fixture」。C4 的四项机械条件只覆盖规模、文件名与子目录，不覆盖内容来源；按 REQ §6「单条 AC 内全部子检查满足才算通过，任一子项不满足即不通过」，判 AC4 ④ 不满足、AC4 不通过。
- 修复要求（由构建角色执行，最小改动）：把 `tests/fixtures/cleaning/` 中的语句级 / 标题 / ID / 时间戳级语料原文替换为合成内容——`T01.md` / `T02.md` 页眉改写为合成句并仅保留规则所需标记词（`本地 Whisper`、`原始音频见`、`术语修复版`）；`book.md`、`notion.md`、`discord.jsonl` 的引文句与 `citation_cases.json` 的 FX-01 / FX-02 / FX-04 / FX-05 引文改为合成句（FX-03 已是合成）；`notion.md` 模板行改为合成行（若需测试 `notion_line_patterns`，保留能匹配既有配置模式的最短关键词即可）；`bilibili.json`、`x.jsonl`、`xhs.jsonl`、`website.md` 的标题 / 正文 / ID / 时间字段改为合成值（保留字段结构）；同步更新 `tests/test_cleaning.py:397` 对 notion 正文的断言（以及任何依赖这些字面量的断言）。
- 复审验收口径：重跑 8 字符滑窗复测，fixture 中除规则必需标记词外不再命中语料原文；`pytest tests/test_cleaning*.py`、`pytest -q`、C4、C8 均通过；`data/cleaned/` 与 `evals/results/cleaning-v0.json` 无需改动（fixture 单测使用临时目录）。
- 说明：本阻塞项不影响 C4 的机械结论，也不影响 `data/cleaned/`、`evals/results/cleaning-v0.json` 与清洗实现的合规性；它与 `domain-review-iter2` 的 P-1（报告计数）为相互独立的两项。

### 6.5 隐私抽复核

| 检查项 | 证据 | 结论 |
|---|---|---|
| `text_raw` 邮箱形状 | 5 处，全部为同一第三方 Prop Firm（IQ Capital）规则页公开业务支持邮箱，分布：Notion 第 23 页 2 个 segment 各 2 处、Discord 1 条消息 1 处；非个人邮箱 | 通过（`text_raw` 为 canonical 层保留原文；`text_index` 掩码） |
| `text_index` 邮箱与链接令牌 | 邮箱形状 0 命中（`pii_hits=0`）；`[邮箱已脱敏]` 出现于 3 个 chunk；`[令牌已脱敏]` 出现于 6 个 chunk（对应 6 条 Discord 消息的小红书分享链接 `xsec` 参数）；`xsec_token` 取值形状 0 命中 | 通过 |
| Discord 上下文头 | 16,380 / 16,380 个 Discord chunk 的 `context_header` 格式为 `【来源 XS-Discord｜Discord 本人发言｜YYYY-MM-DD HH:MM】`，不含频道名、他人昵称或邮箱 | 通过 |
| Discord `text_index` 提及 | 仅 6 个 chunk 含 at 符号：本人 YouTube 频道链接 3 个 chunk、百科机器人提及 3 个 chunk；无他人昵称 | 通过 |
| 全部 chunk 的 at 符号 | 含 at 符号的 chunk 157 个；除上述 Discord 6 个外，其余在课本正文（公开账号引用），无邮箱形状 | 通过 |
| 小红书字段口径 | 清洗仅读 `note_id` / `title` / `date`，链接令牌字段从不读取 | 通过 |
| 语料只读 | 109 / 109 来源文件哈希运行前后一致 | 通过 |

## 7. AC8 合规部分复核

| 子项 | 结论 | 证据 |
|---|---|---|
| ① pytest 与基线无回归 | 通过 | `python3 -m pytest -q` → 85 passed（≥30），退出 0；原 5 个测试文件单独运行 43 passed（≥43）；`tests/test_cleaning*.py` 2 个文件运行退出 0（C8 输出 `pytest_passed=85 orig_passed=43 cleaning_test_files=2`） |
| ② `verify --all` 与 `--check all` | 通过 | 两者退出 0；五项 `PASS`（§3.3） |
| ③ 公开交付物合规扫描 | 通过 | 同 AC4 ③：`scanned=48 violations=0` |
| ④ 文档齐备 | 通过 | `cleaning-spec-v0.md` 79 行（≥40）含 `text_raw`、`text_index`、`locator`、`flags`、`excluded`、`context_header`、`determinism`；`cleaning-report-v0.md` 83 行（≥60）含 `## determinism`、`## provenance`、`## accounting`、`## hygiene`、`## ablation`、`## tokenizer`、`## gaps`；`chunk-schema.md` 81 行（≥30）含 `unit_id`、`chunk_id`、`source_id`、`locator`、`raw_hash`、`text_raw`、`text_index`、`context_header`、`flags`、`disposition` |
| ⑤ `git ls-files` 不含 `data/` | 通过 | 70 个已跟踪文件，`data/` 前缀 0 |

## 8. 发现的问题、风险与建议

| 编号 | 级别 | 位置 | 事实 | 要求 / 建议 |
|---|---|---|---|---|
| B-1 | **阻塞（AC4 ④）→ 已关闭（复审）** | `tests/fixtures/cleaning/`（13 文件）；关联 `tests/test_cleaning.py:397`、`tests/test_cleaning_ablation.py` 的 fixture 断言 | 初审：fixtures 非纯合成，11 / 13 文件含 8 字符滑窗可命中的语料原文，归一化覆盖 745 / 6,526 字符 = 11.4%（≥3 CJK 口径 9.3%）；最长 96 字符（T01 文字稿页眉整行）；含 4 条公共种子引文（≤46 字符）、23 字符未公开续文、真实小红书 `note_id` 2 个与标题片段、真实推文开头 / 时间、真实 B 站标题前缀 / `pub_time`、Notion 模板行等（§6.4）。**复审（§11）：13 文件已全部改写为自造合成内容，CJK 滑窗覆盖 18 / 6,331 字符 = 0.28%（仅 `本地 Whisper` 2 处，最长 9 字符），≥3 CJK 口径 0；任意字符最长同串 36 字符为 JSON 结构串；无真实标题 / ID / 日期 / 引文残留；C1 / C2 / C4 / C8 与 `pytest -q` 复跑通过，输出与语料哈希不变；B-1 关闭。** | 已完成：按 §6.4 修复要求替换为合成文本并更新断言，经本审校复审关闭；`data/cleaned/` 与 `evals/results/cleaning-v0.json` 未改动（哈希不变） |
| N-1 | 非阻塞（报告措辞精度） | `docs/sources/cleaning-report-v0.md:14`；`data/cleaned/` 2 个课本来源单元 | 报告写「所有输出不含本机绝对路径、随机数、运行时间」。独立复算：输出中无 Linux 挂载前缀、无仓库绝对路径、无时间戳 / 随机数；但 2 个课本来源单元（`XS-BOOK-02#00011` → chunk `XS-BOOK-02#c00011`；`XS-BOOK-12#00030` → chunk `XS-BOOK-12#c00029`）的 `text_raw` 与 `text_index` 原样保留了源内容自带的 Windows 盘符路径串（分别指向语料文字稿目录与另一课本引用路径；`segments.jsonl` / `chunks.jsonl` 各 6 处文本命中）。这是源内容继承（`text_raw` 必须逐字保留），不是流水线生成的路径；`data/cleaned/` 为本地派生层且已 gitignore，公开仓库 48 文件扫描 0 命中 | 建议把报告 L14 改为「流水线不生成时间戳、随机数或本机路径；源内容自带的盘符路径串按原样保留」；可选改进（Iteration 3）：在 `text_index` 归一化中对盘符路径做掩码（与邮箱 / 令牌同口径），避免后续检索 / 生成层引用到本机路径字样 |
| N-2 | 非阻塞（测试字面量）→ 已关闭（复审） | `tests/test_cleaning.py`；`tests/test_cleaning_ablation.py` | 初审：测试源码含少量短语料字面量（L397 的 15 字符 CC-04 句、课本 / 推特 / 检索样例短串、真实链接参数名、真实 Discord 消息时间等），不构成隐私 / 凭据风险。**复审（§11.3）：`tests/test_cleaning.py` 已改为合成文本，CJK 窗口径 54 / 23,213 字符 = 0.23%，全为 6 处 `本地 Whisper` 标记字面量（最长 9 字符），其余为通用英文术语 / 时间码 / 结构串；`tests/test_cleaning_ablation.py` 已改为全合成样例，CJK 窗口径 0 / 8,786 字符命中；N-2 关闭。** | 已完成（随 B-1 修复一并改写）；无遗留要求 |
| N-3 | 非阻塞（信息，供 Leader 核对） | `docs/sources/cleaning-report-v0.md:37`；`docs/reviews/ITER-20261229-02-cleaning-v0-domain-review.md` §4.1 P-1 | 现行报告 L37 已写「Discord 11 条…3 条各 3 段 + 8 条各 2 段 = 25 个…18,799 条消息 → 18,813 个 segment，+14」；独立复算 = 11 条消息（按消息 ID 分组：3×3 + 8×2）、25 个 `split_long_unit` 单元、18,813 个 Discord segment，全部一致。`domain-review-iter2` 报告 §4.1 P-1 引用的是此前的「9 条」版本，现行文件已不含该数字 | 该 P-1 是否关闭由 `domain-review-iter2` 复签；本报告不代签，仅记录独立复算结果与现行文件状态 |
| N-4 | 非阻塞（验收范围提示） | `git ls-files`（70 个已跟踪）与 48 文件扫描范围 | 当前 Iteration 2 交付物多为未跟踪文件，C4 / C8 的 `git ls-files` 禁用路径检查只覆盖 70 个已跟踪文件；48 文件磁盘扫描已覆盖全部交付物。另：全仓库扩展扫描（70 已跟踪 + 36 未跟踪非忽略文本文件）中，扫描范围外的历史文件（`.claude/`、`CLAUDE.md`、`docs/development-plan.md`、`docs/archive/`、`docs/iterations/`、`docs/requirements/`、`docs/testing/`、`docs/reviews/`）存在本机路径字样，均为 Iteration 1 及更早基线或本轮 REQ / 审校 / 测试留痕，按 REQ §6 不属 AC4 ③ 扫描范围、本迭代未改动；`docs/testing/ITER-20261229-02-cleaning-v0-raw/` 目录名不匹配 C4 的禁用路径正则（`raw` 前为 `-` 而非行首或 `/`） | 提交入库后按验收时 `git ls-files` 范围复跑 C4 / C8 与全文本扩展扫描，确认 0 违规；预期结果不变 |

**风险提示**：

1. B-1 修复会改动测试与 fixture，须重跑 `pytest -q`、`tests/test_cleaning*.py`、C4、C8 与 `verify_cleaning.py --all`，并确认 `data/cleaned/` 与 `evals/results/cleaning-v0.json` 的 sha256 不变（fixture 测试走临时目录，不应影响仓库输出）。复审时已按此执行并全部通过，输出与语料哈希不变（§11.4）。
2. N-1 的盘符路径串若在后续迭代被检索 / 生成层直接引用 `text_index` 作为上下文展示，可能把本机路径字样带入输出；建议在 Iteration 3 做 `text_index` 路径掩码或在生成层过滤。
3. 本迭代 `data/cleaned/` 为本地派生层，公开仓库合规（48 文件 0 违规、`git ls-files` 无禁用路径）成立；若未来变更发布范围（例如提交 `data/cleaned/`），须重新评估 `text_raw` 中的邮箱 / 令牌 / 盘符路径与语料原文（`data/cleaned/` 当前已 gitignore，不在发布范围）。

## 9. 本报告自身合规自查

- 本报告位于 `docs/reviews/`（不在 REQ §6 的 48 文件扫描范围），已按同一口径自查（复审记录 §11 一并纳入）：无个人邮箱形状、无凭据 / 私钥形状、无链接令牌取值形状、无 Windows 盘符或 Linux 挂载路径字面量、无 at 符号、无收益承诺类禁用词正向表述（仅出现规则名 / 语境词）、不含语料原文成段文字（仅引用规则标记词、公开种子编号 CC-01–CC-05 / FX-01–FX-06、文件相对路径与合成 fixture 标识 / 计数 / 长度 / 哈希）；按 8 字符 CJK 滑窗口径复测，本报告命中的最长语料同串为 10 字符（Markdown 表格分隔结构），内容类最长命中共为规则标记词 `本地 Whisper`（9 字符）。
- 本报告包含：审校范围、方法与命令、逐项检查表（AC1、AC2、AC4、AC8 合规部分）、发现 / 风险 / 建议、明确结论（通过 / 不通过及阻塞项）、角色 `compliance-review-iter2` 与日期 2026-12-29；无占位符。
- 本报告不代签：`domain-review-iter2`（AC3 / AC5 / AC6 / AC7）、`qa-iter2`（C1–C8 执行结论）、`team-lead`（逐条终验）。

## 10. 签署

- 初审（2026-12-29）：审校角色 `compliance-review-iter2`（引用/合规独立审校）；日期 2026-12-29；结论 **不通过（1 项阻塞项）**——阻塞项 B-1：`tests/fixtures/cleaning/` 非纯合成、含语料原文片段（归一化覆盖 11.4%，最长 96 字符页眉整行；含未公开续文、真实 `note_id` / 标题 / 时间等），不满足 REQ §1「合成 fixture，不含语料原文」与 AC4 ④「为合成 fixture」。其余审校子项（AC1 ①–⑥、AC2 ①–⑦、AC4 ①②③、AC8 ①–⑤）全部通过；C1 / C2 / C4 / C8 均退出 0 且 `PASS`。B-1 修复并重跑后，由本审校复审（历史记录，保留）。
- 复审（2026-12-29）：审校角色 `compliance-review-iter2`；日期 2026-12-29；B-1 已关闭；最终结论 **通过**——AC1 ①–⑥、AC2 ①–⑦、AC4 ①–④、AC8 合规部分 ①–⑤ 全部通过（详见 §11）。
- 不代签：本报告不代签 `domain-review-iter2`、`qa-iter2` 与 `team-lead` 的结论。

## 11. 复审记录（B-1 修复后，2026-12-29）

### 11.1 复审触发与范围

- 触发：`team-lead` 通知构建角色已修复 B-1（`tests/fixtures/cleaning/` 13 个文件全部改写为自造内容，`citation_cases.json` 引文改为虚构，页眉 / 模板仅保留规则所需通用标记 token；`tests/test_cleaning.py` 同步更新）。
- 复审时点文件状态：fixture 13 文件、12,998 字节（改写前 13,103 字节）；`tests/test_cleaning.py` 29,932 字节；`tests/test_cleaning_ablation.py` 12,823 字节（随修复一并改为全合成）；`docs/sources/cleaning-report-v0.md` 83 行（L49 更新为合成 fixture 自检说明；L14 未改，见 §11.5 N-1）。
- 复审范围：① 重跑 8 字符滑窗重合度指标（与 §3.4 / §6.4 同一方法、同一归一化）与逐文件最长公共子串；② 13 个 fixture 文件逐一内容抽查（真实标题 / ID / 日期 / 引文 / 令牌 / 链接残留）；③ `tests/test_cleaning.py`、`tests/test_cleaning_ablation.py` 字面量复扫；④ 重跑 REQ §5.1 C1 / C2 / C4 / C8、`verify_cleaning.py --check all`、`pytest -q`，并核对输出与语料哈希。复审全程只读（C1 使用临时目录），唯一写入为本报告（顶部结论、§1 汇总表相关行、§4 字节数、§6.4 标注、§8 状态、§9–§11）。

### 11.2 B-1 关闭验证：fixture 语料重合度复测

同一口径（只读读取 109 个来源文件；NFKC + 小写 + 去空白归一化；8 字符滑窗；语料窗要求含 ≥1 个 CJK 字符；另做任意字符口径最长公共子串以刻画残留）：

| 指标 | 初审（改写前，§6.4） | 复审（改写后） |
|---|---:|---:|
| fixture 归一化总字符 | 6,526 | 6,331 |
| ≥1 CJK 窗覆盖字符 | 745（11.4%） | 18（0.28%） |
| ≥3 CJK 窗覆盖字符 | 610（9.3%） | 0 |
| 有 ≥1 命中的文件数 | 11 / 13 | 2 / 13（均为标记词 `本地 Whisper`） |
| 最长逐字同串（任意字符口径） | 96（T01 页眉整行） | 36（`bilibili.json` JSON 结构串） |
| 最长逐字同串（含 CJK 8 字符窗口径） | 96（T01 页眉整行） | 9（`本地 Whisper`，T01.md / notion.md 各 1 处） |
| 命中内容性质 | 页眉整行、公共种子引文、未公开续文、模板行、真实标题 / ID / 时间戳 | 仅规则标记词、JSON 结构键名与标点、时间码、数字串 |

逐文件复测（改写后）：

| 文件 | 归一化字符 | ≥1 CJK 覆盖字符 | 任意字符最长同串 | 命中性质（均为结构 / 标记，无内容） |
|---|---:|---:|---:|---|
| `T01.md` | 453 | 9 | 10 | 规则标记词 `本地 Whisper`（9）；时间码格式（10） |
| `T02.md` | 121 | 0 | 10 | 时间码格式（10） |
| `book.md` | 1,629 | 0 | 9 | Markdown 分隔线与章节编号串（9） |
| `citation_cases.json` | 1,205 | 0 | 12 | JSON 字段名结构（12） |
| `notion.md` | 252 | 9 | 15 | 规则标记词 `本地 Whisper`（9）；Notion 元数据标记 `Notion page id:`（15）；模板关键词 6 字符（匹配配置 `notion_line_patterns`） |
| `discord.jsonl` | 764 | 0 | 21 | JSON 结构键名与链接前缀（21） |
| `bilibili.json` | 275 | 0 | 36 | JSON 结构键名与标点（`text` / `archive` / `bvid` 字段，36） |
| `x.jsonl` | 270 | 0 | 19 | JSON 结构键名（`created_at` 字段，19） |
| `xhs.jsonl` | 164 | 0 | 13 | JSON 结构键名（`note_id` 字段，13） |
| `website.md` | 71 | 0 | 0 | 无 8 字符以上同串 |
| `manifest.json` | 882 | 0 | 13 | JSON 结构键名（`type` 字段，13） |
| `distill_20261226/repair_log.jsonl` | 98 | 0 | 12 | JSON 结构键名（`time` 字段，12） |
| `distill_20261226/dedupe/duplicate_sessions.json` | 147 | 0 | 14 | JSON 布尔 / 选项字段值（14） |
| **合计** | **6,331** | **18（0.28%）** | **36** | 11 / 13 文件 ≥1 CJK 窗 0 命中；2 文件仅 `本地 Whisper`；≥3 CJK 口径 0 |

说明：任意字符口径下，除结构串与标记词外，其余 8 字符同串为 JSON 标点 / 字段名、时间码格式与配置内英文术语（去空格后 8–10 字符）；无成句、真实标题、真实 ID、真实日期或真实引文残留。

### 11.3 内容抽查与测试文件复核

- **fixture 内容抽查（13 / 13 文件逐一查看）**：
  - 标题 / 正文 / 引文全部为自造合成：`manifest.json` 标题为「合成…」；`T01.md` / `T02.md` / `book.md` / `notion.md` / `website.md` / `discord.jsonl` / `x.jsonl` / `xhs.jsonl` / `bilibili.json` 正文为「合成…」虚构句；`citation_cases.json` 的 FX-01–FX-06 引文（quote）全部为「合成引用甲 / 乙 / 丙」「合成正文甲」等虚构句（FX-06 为不存在的虚构引文）；无任何公开种子引文原句。
  - 标识与时间全部为合成值：Discord 消息 ID `100000000000000001`–`…008`、X ID `200000000000000001`–`…002`、B 站 ID `300000000000000001`–`…002` 与 `BV1FIXTURE1` / `BV2FIXTURE2`、小红书 `note_id` `999000000000000001`–`…002`、Notion 页 ID 为 `zzzz0000-…` 合成占位、站点仅 `synth.example`；日期全部为 1999 年（`1999-01-01`、`1999-02-01`、`1999-02-02`、`1999-03-01`、`1999-03-02` 及对应 1999 年推文时间）；`repair_log.jsonl` 与 `duplicate_sessions.json` 为「测试用修复日志」「测试：T02 为 T01 的删减重复版」等合成内容。
  - 关键词复扫（针对初审 B-1 命中的真实值）：真实 `note_id` 前缀、真实视频 / 推文 / 动态标题片段、真实 `pub_time` / `created_at` / Discord 消息时间、`2026-` 日期、`xsec`、`iqcapital`、`xinshen` / `新神` / `premisetrading`、`discord.gg`、`youtube`、`bilibili.com` 等全部 0 命中；`xiaohongshu` 仅见 `manifest.json` 来源类型字段 `xiaohongshu_notes`（结构名）；「圣杯」仅见 Notion 合成占位句（对应配置 `notion_line_patterns` 的模板模式，6 字符）；at 符号仅见 `char:` 定位格式、合成消息 ID 引用（`100000000000000001` 等）、`everyone` 平台提及与 `fixture_user` 合成用户名。
  - 保留的规则必需通用标记 token（`verify` 的 `corpus_markers_ok` fixture 自检所需）：`本地 Whisper`（`T01.md`、`notion.md`）、`原始音频见` 与 `术语修复版`（`T01.md`）、`Notion page id:` 与 `app 链接:`（`notion.md`）。
- **`tests/test_cleaning.py`（29,932 字节）**：断言已同步改为合成 fixture 文本（context_header 期望、notion 正文 / 图片 / 模板断言、xsec 测试改用合成消息与时间、长消息切分样例）；同一 8 字符 CJK 窗口径复测 23,213 归一化字符中 54 字符命中 = 0.23%，为 6 处 `本地 Whisper` 标记字面量（最长 9 字符），其余任意字符命中为通用英文术语（去空格 8–10 字符）、时间码、连字符分隔串（任意字符最长同串 16 字符）与结构串，无成句 / 真实 ID / 真实引文；与报告 L49 自检数字（23,213 / 54 / 0.23%）一致。
- **`tests/test_cleaning_ablation.py`（12,823 字节）**：已改为全合成样例（`SRC-A`–`SRC-D`、「合成样例甲 / 乙 / 丙」等）；CJK 窗口径 0 / 8,786 字符命中；任意字符最长同串 13 字符为 JSON 结构串；无真实语料字面量。
- **`docs/sources/cleaning-report-v0.md` L49 自检核对**：报告写 fixture 13 文件 12,998 字节、归一化 6,331 字符中 18 字符命中（0.28%）、`本地 Whisper` 2 处（最长 9 字符）、其余 11 文件 0 命中、≥3 CJK 口径 0、`tests/test_cleaning.py` 23,213 / 54 / 0.23%；与本复审独立复算逐项一致。

### 11.4 复审命令与结果

| 命令 | 退出码 | 关键输出 / 结论 |
|---|---|---|
| C1（AC1） | 0 | `AC1 PASS tree_sha256=61f3d76b0e8a7428d6a19a9626b046ad2085d82860e9aa5a2570cf16d2f4cec2 files=4` |
| C2（AC2） | 0 | `AC2 PASS segments=23530 chunks=18364 valid_quotes=5/5` |
| C4（AC4） | 0 | `AC4 PASS scanned=48 violations=0` |
| C8（AC8） | 0 | `AC8 PASS pytest_passed=85 orig_passed=43 cleaning_test_files=2 scanned=48 violations=0` |
| `verify_cleaning.py --check all` | 0 | 五项 PASS：determinism（`files=4 tree_sha256=61f3d76b… corpus_diff=0`）、provenance（`23530 / 18364 / 5/5`）、accounting（`input_units=23530 indexed=17115 excluded=2570 duplicate=204 merged=3641 chunks=18364 excluded_rows=2570`）、hygiene（`chunks=18364 marker_hits=0 pii_hits=0 corpus_markers_ok=True compliance_scanned=48 fixture_files=13`）、gaps（`gaps_len=1229`） |
| `pytest -q` | 0 | 85 passed（1 warning）；C8 内 `orig_passed=43`、`cleaning_test_files=2` |
| 输出哈希核对 | — | `data/cleaned/` 4 文件与 `evals/results/cleaning-v0.json` 的 sha256 与初审快照（§3.5）逐行一致，未变化 |
| 语料哈希快照 | — | 109 / 109 个 manifest 来源文件 sha256 与初次审校前快照一致（差异 0） |
| `git status --short` | — | 已跟踪文件仅 `pyproject.toml` 与 `.github/workflows/ci.yml` 为修改（与初审时点相同）；本复审未改动实现 / 配置 / 测试 / 结果 / 语料 |

### 11.5 残留非阻塞项状态

| 编号 | 复审状态 | 说明 |
|---|---|---|
| N-1 | 维持（非阻塞） | `docs/sources/cleaning-report-v0.md` L14 未改（仍写「所有输出不含本机绝对路径、随机数、运行时间」）；2 个课本来源单元的盘符路径串保留（§8 N-1），建议 Iteration 3 处理 |
| N-2 | **关闭** | 见 §11.3：`tests/test_cleaning.py` 与 `tests/test_cleaning_ablation.py` 已改为合成文本，残留仅 `本地 Whisper` 标记与通用术语 / 结构串 |
| N-3 | 维持（非阻塞，不代签） | 现行报告 L37 为 11 条 / 25 单元 / 18,813（与独立复算一致）；`domain-review-iter2` 的 P-1 复签由其自行出具 |
| N-4 | 维持（非阻塞，验收范围提示） | 提交入库后按 `git ls-files` 范围复跑 C4 / C8 与扩展扫描（§8 N-4） |
| 残留说明 | 记录 | fixture 与 `tests/test_cleaning.py` 仍保留规则必需标记词 `本地 Whisper`（fixture 2 处、测试 6 处，归一化 9 字符）及少量通用结构串（JSON 字段名、时间码格式、配置内英文术语）；均为规则 / 格式所需，不含语料内容、标题、ID、日期或引文 |

### 11.6 复审结论

- **B-1 关闭**：初审阻塞项 B-1（fixture 非纯合成）已消除——13 个 fixture 文件全部为自造合成内容；8 字符 CJK 滑窗覆盖 18 / 6,331 字符 = 0.28%（仅 `本地 Whisper` 2 处，最长 9 字符），≥3 CJK 口径 0；任意字符最长同串 36 字符为 JSON 结构串；无成句 / 真实标题 / 真实 ID / 真实日期 / 真实引文残留（§11.2、§11.3）。
- **命令复跑**：REQ §5.1 C1 / C2 / C4 / C8 全部退出 0 且 `PASS`；`verify_cleaning.py --check all` 五项 PASS；`pytest -q` 85 passed；`data/cleaned/`、`evals/results/cleaning-v0.json` 与 109 个语料来源哈希不变（§11.4）。
- **最终结论**：**通过**。AC1（①–⑥）、AC2（①–⑦）、AC4（①–④）、AC8 合规部分（①–⑤）全部通过；非阻塞项 N-2 关闭，N-1 / N-3 / N-4 维持不阻塞；无剩余阻塞项。
- **不代签声明不变**：本报告仅出具引用 / 合规审校结论，不代签 `domain-review-iter2`、`qa-iter2` 与 `team-lead` 的结论。
