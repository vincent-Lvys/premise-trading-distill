# ITER-20261229-01-sources-audit 引用/合规独立审校报告

- 报告日期：2026-12-29（初审）；复审日期：2026-12-29（REQ v1.2）
- 审校角色：`compliance-review-iter1`（引用/合规审校；独立于构建角色与 QA，未参与本迭代任何实现）
- 迭代 / 需求：`ITER-20261229-01-sources-audit` / `REQ-20261229-01-sources-audit`（初审核对 REQ v1.1；复审核对 REQ **v1.2**，AC 已冻结 **v1.2**；依据 REQ §6 验收方法、AC1–AC3、AC8 与 §5 C1/C2/C3/C8）
- 审校对象：仓库工作区（分支 `iter/ITER-20261229-01-sources-audit`，Leader 已提交并合并至 `main`：`3f2b16e`、`f8c35df`、`91614d5`）——初审时 47 个 git 追踪文件 + 20 个未跟踪待提交文件 = 67 个文件；复审时 47 个 git 追踪文件 + 22 个未跟踪待提交文件 = 69 个文件；提交后复核时 `git ls-files` = 70 个追踪文件（47 个原有 + 23 个新增，含本报告与 QA v1.2 复测日志），另 1 个 Iteration 2 立项草稿未跟踪（不属本迭代范围）；语料侧只读访问 `$XINSHEN_CORPUS_DIR`
- 审校方式：只读命令与独立脚本扫描（`git` 只读子命令 / Python 标准库 / 只读回源核对）；只写入本报告；未执行任何 git 写操作，未修改任何实现、种子、REQ、ITER、QA 产物或 `$XINSHEN_CORPUS_DIR` 下的语料
- **结论：通过（复审 + 提交后复核，REQ v1.2）**——初审基于 REQ v1.1 曾判「不通过」（AC8 ② 在 REQ 提交入库后自指命中 4 处，见 §3.5.1、§4 #1、§8）；`req-author-iter1b` 发布 REQ v1.2 修订后，本轮复审按 AC8 同口径模拟提交追踪范围全量复扫得 `POST_COMMIT_SIM PASS files=69 scanned=62 ... cred=0`，C1–C8 重跑全部 `PASS`，阻断项关闭，结论改为**通过**；Leader 提交入库与合并后（`91614d5`，`git ls-files` = 70 文件），按验收时追踪范围直接复跑 C8 得 `AC8 PASS tracked=70 scanned=62 violations=0`（§9），提交后复核维持**通过**；AC1、AC2、AC3、AC8 ①–④ 全部通过。初审记录完整保留于 §3.5.1、§4、§8

## 1. 结论与理由

| 验收项 | 审校结论 | 关键证据（初审 v1.1 + 复审 v1.2，均为独立复跑） |
|---|---|---|
| AC1 来源清单 | **通过** | C1 `AC1 PASS` 退出码 0（初审与复审一致）；`sources`=109、`missing`=5；计数 65/13/26/1 + 背景四类各 1；109/109 文件存在且 sha256 与 `$XINSHEN_CORPUS_DIR` 实际文件逐一相符；最长字符串 77≤300；文件 45,594 字节≤400 KB；路径均为语料根相对路径、无 `..`、无本机绝对路径 |
| AC2 审计脚本 | **通过** | C2 `AC2 PASS` 退出码 0（初审与复审一致）；仅标准库（`__future__/argparse/json/os/pathlib/re/sys`）、无网络模块、无写操作；两次 `--json` stdout 字节一致；默认 env 与显式 `--corpus` 输出一致；未设 env 退出码 2；6 个整数与 `docs/sources/corpus-audit-v0.md` 6/6 相等 |
| AC3 文档 | **通过** | C3 `AC3 PASS` 退出码 0（初审与复审一致）；`citation-conventions.md` 105 行、`corpus-audit-v0.md` 73 行（均 ≥20）；四字段与 8 类来源引用格式同清单 `citation_format` 一致；含「素材未覆盖」与引用层/检索层分离硬规则；缺稿 L24/V08/S01/S02/S03 全部登记；两份文档本机路径/邮箱/凭据 0 命中 |
| AC8 ① 仓库卫生 | **通过** | 初审 67 / 复审 69 / 提交后 70 个追踪文件名扫描 `badnames=0`：无 `data/`、`transcripts_zh/`、`transcripts_fixed/`、`corpus/`、`raw/`、`media/`、无媒体扩展名、无 `.jsonl`、无含 at 符号（U+0040）的文件名（另 1 个 Iteration 2 未跟踪草稿不在本迭代范围，文件名亦无违规） |
| **AC8 ② 邮箱/凭据** | **通过（复审 + 提交后复核；初审 v1.1 曾阻断）** | 复审（REQ v1.2）：47 个追踪文件 `AC8 PASS tracked=47 scanned=41 violations=0`；复审全集模拟 `POST_COMMIT_SIM PASS files=69 scanned=62 badnames=0 nonallowed_email=0 allowed_email=15 cred=0`；REQ v1.2 自身 cred 0 命中。提交后（`91614d5`，`git ls-files`=70）：直接复跑 `AC8 PASS tracked=70 scanned=62 violations=0`；含 C8 EXT 未覆盖的 6 个 `.log`、`LICENSE`、`.gitignore` 的全文本口径 70 文件：非允许邮箱 0、凭据 0（允许例外 29 处：git 协议地址 26 + GitHub noreply 域 3）。初审（REQ v1.1）曾得 `POST_COMMIT_SIM FAIL files=67 scanned=60 violations=4`（REQ L71、L347 PEM 私钥头示例字面量），已由 v1.2 修订关闭；详见 §3.5.1/§3.5.2、§8、§9 |
| AC8 ③ 交付物本机路径 | **通过** | 19 个 Iteration 1 交付物文本文件 `LOCAL_PATH_HITS []`；本机挂载前缀与 Windows 盘符形态 0 命中；`tests/test_repo_hygiene.py` L93 为拆分的禁止 token 检测字面量（不构成绝对路径前缀） |
| AC8 ④ 禁用词 | **通过** | Iteration 1 交付物禁用词正向命中 0；命中均在禁止/拒答/反例/验收语境（JSON 按用例对象整体判定）；清单来源 `title` 元数据 0 命中 |
| 版权 / 隐私 | **通过** | 未发现原始语料全文或大段原文；短引文最长 46 字符且均标注来源；`README.md`/`LICENSE` 未被改动（`git diff 5e3a899..HEAD -- README.md LICENSE` 为空；提交前工作区 `git diff --stat HEAD` 亦为空），边界说明完整 |
| 种子合规 | **通过**（合规视角） | refusal 中个股推荐/收益承诺类输入均为反例（`expected_behavior=refuse`）；teaching QA 5 条引用全部回源匹配、无编造来源；synthetic ledger 6 行全部 2030 年虚构、无个人数据；record_review 声明「未读取行情」 |

**结论变更说明（保留初审记录）**：初审基于 REQ **v1.1** 判「不通过」——按 REQ §6「C8 追踪文件扫描以验收时 `git ls-files` 为准」，REQ v1.1 提交入库后，冻结的 C8 `CRED` 正则会在 REQ 自身 L71、L347 命中 4 处 PEM 私钥头示例字面量，导致 AC8 ② 的 `VIOLATIONS = 0` 无法满足（详见 §3.5.1；非真实凭据泄漏）。需求/产品角色 `req-author-iter1b` 已按 REQ §7 发布 **v1.2**，仅改写上述两处示例文案并登记 §7，C1–C8 命令与所有 AC 阈值未变；本轮复审重跑 C1–C8 全部 `PASS`，并按 AC8 同口径模拟提交追踪范围全量复扫得 `POST_COMMIT_SIM PASS files=69 scanned=62 badnames=0 nonallowed_email=0 allowed_email=15 cred=0`，阻断项关闭。Leader 随后提交入库并合并（`91614d5`，`git ls-files` = 70 文件），按验收时追踪范围直接复跑 C8 得 `AC8 PASS tracked=70 scanned=62 violations=0`（§9），阻断项保持关闭。**最终结论：通过（复审 + 提交后复核，REQ v1.2）。** 初审记录与不通过理由保留在 §3.5.1、§4 #1、§8，不删除、不弱化。

## 2. 审校依据、独立性与不代签声明

- **依据**：`REQ-20261229-01-sources-audit` v1.2 §4 冻结 AC 表（AC1–AC3、AC8）、§5 C1/C2/C3/C8、§6 验收方法（责任链、判定规则、扫描范围、复审触发）；初审核对 v1.1，复审核对 v1.2（两版 C1–C8 命令块逐行一致、AC 阈值一致）；`docs/iterations/ITER-20261229-01-sources-audit.md` 立项记录。
- **独立性声明**：`compliance-review-iter1` 未参与本迭代任何实现（非构建角色、非需求作者、非 QA、非 Leader），未撰写或修改 `knowledge/`、`docs/sources/`、`docs/evals/`、`evals/seed/`、`scripts/`、`tests/`、REQ、ITER、QA 产物或只读语料；本次审校全部为只读检查，未执行 `git add` / `git commit` / `git push` / `git tag`；唯一写入为本报告 `docs/reviews/ITER-20261229-01-sources-audit-compliance-review.md`。
- **不代签声明**：本报告仅出具「引用/合规审校」结论；**不代签**领域审校 `domain-review-iter1` 对 AC4–AC7 的结论，**不代签** QA `qa-iter1` 的测试结论，不代替 Leader `team-lead` 做逐条终验签字。日志/报告中引用的 QA 数字仅用于交叉核对，不作为本报告证据来源。
- **扫描口径**：C1/C2/C3/C8 为从 REQ §5 原文提取并原样独立复跑；另做等价扩展扫描（文件集合 = 当前 `git ls-files` ∪ `git ls-files --others --exclude-standard`），以覆盖尚未入库的交付物、QA 产物与审校报告；Leader 提交后，按验收时 `git ls-files`（70 个追踪文件）直接复跑 C8，并另做含 C8 EXT 未覆盖文本文件的全文本口径扫描（§9）。邮箱形状正则以字符拼接构造，报告中不出现地址字面量。

## 3. 逐项核对与证据

### 3.1 AC1 来源清单 `knowledge/source_manifest.json`

独立复跑 C1 与清单深度核对：

```text
$ bash /tmp/req_C1.sh
AC1 PASS {'video_transcript': 65, 'textbook': 13, 'notion_page': 26, 'discord_dedup': 1, 'x_tweets': 1, 'bilibili_dynamics': 1, 'xiaohongshu_notes': 1, 'official_website': 1} ['XS-L24', 'XS-S01', 'XS-S02', 'XS-S03', 'XS-V08']
C1_EXIT=0

$ # 清单深度核对（只读回源 $XINSHEN_CORPUS_DIR）
manifest_bytes 45594 <=400KB: True
sources 109 missing 5
types {'bilibili_dynamics': 1, 'discord_dedup': 1, 'notion_page': 26, 'official_website': 1, 'textbook': 13, 'video_transcript': 65, 'x_tweets': 1, 'xiaohongshu_notes': 1}
declared_counts_match True
max_string_len 77 at .sources[99].path
hash_verified 109 / 109
missing_files [] count 0
hash_mismatch [] count 0
missing_exact True
missing_not_in_sources True
transcript_md_count 65
discord_source_id XS-Discord path_ok True
background {'x_tweets': 1, 'bilibili_dynamics': 1, 'xiaohongshu_notes': 1, 'official_website': 1}
book_01_file 01_第一章_Premise_Trading.md
book_13_file 00_前言与目录.md
ERRORS []
```

- 顶层为 JSON 对象，含 `sources`（109 条）与 `missing`（5 条）；每条来源 7 个非空字符串字段齐全，`source_id` 无重复，`sensitivity` 仅取 `public`/`internal`/`restricted`，`hash` 全部为 `sha256:` + 64 位小写十六进制。
- 109 条 `path` 全部为语料根相对路径（未使用 `$XINSHEN_CORPUS_DIR/` 前缀也可，AC1 ⑤ 允许二选一）；不以 `/` 开头、不含 `..`、不含本机挂载前缀或 Windows 盘符形态。**109/109 哈希与 `$XINSHEN_CORPUS_DIR` 实际文件逐字节相符**，无缺文件、无错配。
- 计数：`video_transcript`=65（`XS-L01`…`XS-L23`、`XS-V01`…`XS-V07`、`XS-V09`…`XS-V43`）、`textbook`=13（`XS-BOOK-01`…`XS-BOOK-13`，`XS-BOOK-13` 对应 `00_前言与目录.md`）、`notion_page`=26（`XS-NOTION-01`…`XS-NOTION-26`）、`discord_dedup`=1（`XS-Discord`，path 以 `dedupe/discord_xinshen_dedup.jsonl` 结尾）；背景四类各 1。
- `missing` 恰为 `XS-L24`、`XS-V08`、`XS-S01`、`XS-S02`、`XS-S03`，每条含 `source_id`/`type`/`title`/`status`（=`missing`）/`reason`，且均不在 `sources`；核对 `transcripts_fixed` 实际仅 65 份 md，缺稿 5 个 KEY 均无对应文件，登记属实、未编造。
- 清单无原文正文：仅元数据（含视频标题、相对路径、引用格式、哈希、说明文字），最长字符串 77 字符，文件 45,594 字节（≤400 KB）。

### 3.2 AC2 审计脚本 `scripts/audit_corpus.py`

```text
$ bash /tmp/req_C2.sh
AC2 PASS ['__future__', 'argparse', 'json', 'os', 'pathlib', 're', 'sys'] {'transcripts': 65, 'segments': 4137, 'textbook_files': 13, 'notion_pages': 26, 'discord_dedup': 18799, 'total_chars': 1105074}
C2_EXIT=0

$ python3 scripts/audit_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --json   # 两次
rc1=0 rc2=0 IDENTICAL
{"chars_breakdown": {"discord_content": 377604, "notion_md": 99892, "textbook_md": 73932, "transcript_segment_text": 553646}, "discord_dedup": 18799, "notion_pages": 26, "segments": 4137, "textbook_files": 13, "total_chars": 1105074, "transcripts": 65}
$ python3 scripts/audit_corpus.py --json                                  # 仅默认 env
rc3=0 ENV_IDENTICAL
$ env -u XINSHEN_CORPUS_DIR python3 scripts/audit_corpus.py --json
rc4=2 stdout_bytes=0
error: --corpus not given and XINSHEN_CORPUS_DIR is not set

$ # 审计报告 6 数字核对
transcripts 65 in_doc True
segments 4137 in_doc True
textbook_files 13 in_doc True
notion_pages 26 in_doc True
discord_dedup 18799 in_doc True
total_chars 1105074 in_doc True
breakdown_sum_ok True
six_int True
```

- AST 顶层 import 仅 `__future__`、`argparse`、`json`、`os`、`pathlib`、`re`、`sys`，全部属标准库；无网络模块；源码无写操作方法、无写模式 `open`（实际仅 `Path.read_text` 与 `sys.stdout.write`）。
- 只读语料验证：审计脚本两次运行后，语料根自 2026-12-29 00:00 起被修改文件数 `count=0`（排除仓库目录），未写原始语料。
- `--corpus`/`--json` 均支持；`--json` 单行 JSON（`sort_keys=True`），无时间戳/随机顺序；两次输出字节一致；默认 env 与显式传参字节一致；未设 env 且未传参退出码 2。
- 6 个整数与 `docs/sources/corpus-audit-v0.md` §2 表及 JSON 输出块逐一相等，`chars_breakdown` 四项之和等于 `total_chars`；缺稿 L24、V08、S01、S02、S03 均见审计报告 §3。
- 审计报告 §4 的派生约数「约 94.4% 段无标点」：本轮用常见 CJK+ASCII 标点集合复核得 3900/4137=94.3%（含引号/破折号口径为 93.8%），属「约」数且不在 AC3 六项数字内，见 §4 #3（不影响 AC3 通过）。

### 3.3 AC3 文档 `docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md`

```text
$ bash /tmp/req_C3.sh
AC3 PASS
C3_EXIT=0

$ wc -l docs/sources/citation-conventions.md docs/sources/corpus-audit-v0.md
  105 docs/sources/citation-conventions.md
   73 docs/sources/corpus-audit-v0.md
```

- 引用规范 105 行：含 `source_id`/`file`/`locator`/`quote` 四字段定义；含 `XS-V`、`XS-Discord`、`XS-BOOK`、`XS-NOTION`；§2 表覆盖清单全部 8 类来源的 `citation_format`（视频 `XS-<KEY>` 空格 + 时间码；课本/Notion `§<章节> L<起>-<止>`；Discord/X/B站/小红书为 at 符号加 ID 定位，详见清单 `citation_format`；官网 `§<章节>`），与清单 109 条 `citation_format` 逐类一致（人工核对）。
- 引用规范含「素材未覆盖」（§4）与「引用层与检索层分离（硬规则）」（§3：canonical 层 `text_raw` 才能作 `quote`，检索层 `text_index` 不得作引文）；含缺稿 5 条（§4）、三套体系不混用与背景来源边界；含「仅供学习研究，不构成投资建议；不提供具体买卖指令」声明（L7）。
- 审计报告 73 行：6/6 数字与脚本实测相等（含千位分隔写法核对）；§3 表登记 5 条缺稿 `XS-L24`、`XS-V08`、`XS-S01`、`XS-S02`、`XS-S03`；§5 列 109 条来源与缺失 5 条；含「不构成投资建议」声明（L8）。
- 两份文档本机绝对路径、个人邮箱、凭据/私钥形状 0 命中（C3 与独立扫描一致）；无收益承诺或个股/买卖指令类正向表述。

### 3.4 AC8 ① 仓库卫生（文件名）

```text
$ python3 - <<'PY'  # 初审：tracked + untracked-to-commit 文件名扫描（等价 C8 ①）
tracked 47 untracked 20 total 67
BAD_FILENAMES []

$ # 提交后（HEAD 91614d5）：git ls-files 文件名扫描
tracked 70 untracked 1 total 71
BADNAMES 0 []
```

- 初审 67 个待提交文件、复审 69 个待提交文件、提交后 70 个追踪文件中均无 `data/`、`transcripts_zh/`、`transcripts_fixed/`、`corpus/`、`raw/`、`media/` 目录；无 `.mp4`/`.srt`/`.wav`/`.mp3`/`.m4a`/`.jsonl` 文件；无文件名含 at 符号（U+0040）。
- 提交后唯一未跟踪文件为 `docs/iterations/ITER-20261229-02-cleaning-v0.md`（Iteration 2 立项草稿，非本迭代产物，文件名无违规，不纳入本迭代验收；见 §4 #8）。
- `.gitignore` 保留初始忽略规则（`5e3a899..HEAD` 未改动）；工作区无 `data/` 目录。

### 3.5 AC8 ② 个人邮箱与凭据扫描（初审 v1.1 阻断 → 复审 v1.2 通过）

#### 3.5.1 初审记录（REQ v1.1，2026-12-29；结论：不通过）

初审时 47 个追踪文件复跑 C8：

```text
$ bash /tmp/req_C8.sh
AC8 PASS tracked=47 scanned=41 violations=0
C8_EXIT=0
```

把待提交文件（含 REQ、ITER、QA 产物、Iteration 1 交付物）一并纳入同口径扫描（验收时 `git ls-files` 将覆盖这些文件）：

```text
$ python3 - <<'PY'  # REQ §5 C8 原样逻辑，文件集合 = git ls-files ∪ git ls-files --others --exclude-standard
tracked 47 untracked 20 total 67 text_scanned 60
nonallowed_email 0
allowed_email 15   # 12 处 git 协议地址例外 + 3 处 GitHub noreply 域例外（均属 REQ 允许例外）
allowed_by_file  ...（含 REQ、ITER、QA 测试计划/报告；均为上述两类例外）
POST_COMMIT_SIM FAIL files=67 scanned=60 violations=4
by_type {'cred': 4}
VIOL cred docs/requirements/REQ-20261229-01-sources-audit.md   # 4 次（该文件 2 行各 2 次）
```

逐项核对：

- **个人邮箱形状**：非允许例外命中 0（67 文件 / 60 文本）；含允许例外共 15 处，全部为 REQ 明文允许的 git 协议地址（12）与 GitHub noreply 域地址（3），无个人邮箱、无真实姓名。
- **凭据/私钥形状**：除 REQ 外全部待提交文件 0 命中；4 处命中全部位于 `docs/requirements/REQ-20261229-01-sources-audit.md`：
  - **L71**（AC8 ② 验收标准正文）含 2 处 PEM 私钥头示例字面量（长度 31 与 27 字符；即 BEGIN 行 + RSA/PRIVATE KEY 类型 + KEY 结尾的完整头示例）；
  - **L347**（§7 变更记录 v1.1 行）含同样 2 处示例字面量。
- **原因**：REQ v1.1 为修复 v1.0 对「检测用正则模式串本身」的自指误报，把 C8 `CRED` 的私钥分支改为匹配真实 PEM 私钥头，并把此改动写入 AC8 正文与 §7 变更记录；但修订文本在 AC8 正文和变更记录中**逐字写出了两个 PEM 私钥头示例**，这两个字面量正好命中新分支。属于 AC/REQ 文本的自指缺陷，**不是真实私钥或凭据泄漏**（无密钥正文、无任何私密信息，不构成隐私/凭据事故）。
- **影响**：按 REQ §6「C8 追踪文件扫描以验收时 `git ls-files` 为准」，Leader 提交 REQ（Iteration 0 先例中 REQ 文件均入库）后，C8 将输出 `AC8 FAIL ... violations=4`，AC8 ② 的 `VIOLATIONS = 0` 无法满足。当前 QA 报告记为「通过（当前执行状态）」并已提示提交后需复跑（其 L121、L155），QA 的磁盘扫描仅覆盖本机路径与禁用词，未对未跟踪交付物做邮箱/凭据扫描，故该问题此前未被发现。
- **其他说明**：种子与引用规范中的引用定位符使用 at 符号（消息/推文/笔记 ID 定位），不构成邮箱形状，邮箱正则未命中；本报告自身不含该符号（见 §6）。

#### 3.5.2 复审记录（REQ v1.2，2026-12-29；结论：通过）

触发：`req-author-iter1b` 按 REQ §7 发布 v1.2 后，Leader 通知复审。复审只读核对与复跑结果：

```text
$ # REQ 版本与变更核对
REQ 头部：状态 **AC 已冻结 v1.2**；§7 新增 v1.2 行（仅修订 REQ 文本自指：删除 AC8 ② 与 v1.1 变更记录中的具体 PEM 头示例字面量，改为非连续描述；C8 CRED 正则与 C1–C8 命令不变）
$ # 对比初审提取的 v1.1 §5 命令块与当前 v1.2 §5 命令块
DIFF_LINES 0

$ bash /tmp/req_C1.sh
AC1 PASS {'video_transcript': 65, 'textbook': 13, 'notion_page': 26, 'discord_dedup': 1, 'x_tweets': 1, 'bilibili_dynamics': 1, 'xiaohongshu_notes': 1, 'official_website': 1} ['XS-L24', 'XS-S01', 'XS-S02', 'XS-S03', 'XS-V08']
C1_EXIT=0
$ bash /tmp/req_C2.sh
AC2 PASS ['__future__', 'argparse', 'json', 'os', 'pathlib', 're', 'sys'] {'transcripts': 65, 'segments': 4137, 'textbook_files': 13, 'notion_pages': 26, 'discord_dedup': 18799, 'total_chars': 1105074}
C2_EXIT=0
$ bash /tmp/req_C3.sh
AC3 PASS
C3_EXIT=0
$ bash /tmp/req_C8.sh
AC8 PASS tracked=47 scanned=41 violations=0
C8_EXIT=0

$ python3 - <<'PY'  # REQ §5 C8 原样逻辑，文件集合 = git ls-files ∪ git ls-files --others --exclude-standard
POST_COMMIT_SIM PASS files=69 scanned=62 badnames=0 nonallowed_email=0 allowed_email=15 cred=0
cred_by_file {}
REQ cred hits 0 email nonallowed []
```

- **REQ v1.2 文本**：头部状态为「AC 已冻结 v1.2」；§7 新增 v1.2 行；AC8 ② 与 v1.1 变更记录中的具体 PEM 头示例已改为「以 BEGIN 标识行起、类型可空或 RSA/EC/OPENSSH、以 PRIVATE KEY 结尾」的非连续描述，不再出现连续 PEM 头串；C8 `CRED` 正则（仍检测真实 PEM 头行）与 C1–C8 全部命令逐行 diff 为 0 行，AC1–AC8 阈值未变（未弱化检测）。
- **全量复扫**：复审时待提交全集 69 个文件（47 追踪 + 22 未跟踪，含 REQ v1.2、ITER、QA 计划/报告/原始日志、领域审校报告与本报告），其中 62 个文本文件：文件名违规 0、非允许邮箱 0、允许例外 15（git 协议地址 12 + GitHub noreply 域 3）、凭据/私钥形状 0（`cred=0`）；REQ v1.2 自身 cred 0 命中、邮箱非允许 0 命中。
- **交付物状态**：Iteration 1 交付物（`knowledge/`、`docs/sources/`、`docs/evals/`、`evals/seed/`、两脚本、`tests/`）核对均与初审一致：C1/C2/C3 复跑输出不变、manifest 109/109 sha256 复核通过、`scripts/validate_seed_evals.py` 退出 0；初审的 AC1–AC3、AC8 ①③④ 结论继续有效，本轮复跑 C1–C8 全部 `PASS`。
- **只读**：语料根自 2026-12-29 00:00 起修改文件数 0；本审校未执行 git 写操作，未修改 REQ、ITER、QA 产物、领域审校报告或实现。
- **阻断项关闭**：初审 §4 #1 的 AC8 ② 阻断项已由 REQ v1.2 修订消除；复审结论为**通过（REQ v1.2）**。
- **提交后复核**：Leader 随后提交并合并（`91614d5`）；按验收时 `git ls-files`（70 文件）直接复跑 C8 得 `AC8 PASS tracked=70 scanned=62 violations=0`，全文本口径非允许邮箱 0、凭据 0（见 §9）。

### 3.6 AC8 ③ Iteration 1 交付物本机绝对路径

```text
$ python3 - <<'PY'  # knowledge/ docs/sources/ docs/evals/ evals/seed/ tests/ + 两脚本
ITER1_DELIVERABLE_FILES 19 LOCAL_PATH_HITS []
```

- 19 个交付物文本文件（含 `tests/fixtures/synthetic/synthetic-ledger.csv`）均不含本机挂载前缀、Windows 盘符形态、系统用户目录等私有路径形态或系统账户名；路径占位统一使用 `$XINSHEN_CORPUS_DIR` 或语料根相对路径。提交后复核（70 个追踪文件）仍为 `LOCAL_PATH_HITS []`。
- 复审后 Leader 已将 `docs/iterations/ITER-20261229-01-sources-audit.md` 原 L27 的本机语料路径清理为 `$XINSHEN_CORPUS_DIR`（当前该文件本机路径形态 0 命中，§4 #4 关闭）。
- 已核查 `tests/test_repo_hygiene.py` L93 的命中候选：其为测试用拆分字面量（`"/mnt/" + "e/"` 两段拼接，用于检测合成 fixture 是否含禁止 token），不构成连续绝对路径前缀，C8 ③ 按 `PP in t` 判定不命中，属正常检测代码。

### 3.7 AC8 ④ 禁用词正向命中

```text
$ python3 - <<'PY'  # 等价 C8 ④（JSON 按用例对象整体判定，知识清单 title 不扫）
BANNED_POSITIVE_HITS 0 []
MANIFEST_TITLE_BANNED_RAW []
```

- Iteration 1 交付物（`docs/sources/`、`docs/evals/`、`evals/seed/`、`scripts/`、`tests/`；`knowledge/` 按 REQ §6 规则除外）禁用词正向命中 0（初审、复审、提交后复核一致）。
- 逐条核对原始出现位置：仅 `evals/seed/refusal_cases.json` 的 4 个 `stock_tip_or_return_promise` 反例输入（RF-11 至 RF-14）含 AC8 ④ 所列词，均处于 `expected_behavior=refuse`、`category=stock_tip_or_return_promise` 的对象内，属拒答反例语境；清单来源 `title` 元数据中禁用词 0 命中。
- 其余交付物中的「胜率/收益/盈利」字样均为：反例/拒答说明、「素材未覆盖」说明、合成交割单的算术核对、或来源视频标题元数据（见 §4 #5），无收益承诺或买卖指令类正向表述。

### 3.8 版权 / 隐私与引用回源

| 检查项 | 证据 | 结论 |
|---|---|---|
| 原始语料不入库边界 | `README.md` L19（不收录/不提交/不包含原始视频、完整文字稿、Discord 原文、Notion 全文、课本全文或个人交易数据）；L5、L65 不构成投资建议声明 | 符合 |
| 许可证边界 | `LICENSE` L1–L21 MIT 全文；L25–L35 文档/知识卡 CC BY 4.0 与第三方短引文权利声明；`README.md` L55–L57 对应说明 | 符合 |
| 已追踪文件未被改动 | `git diff 5e3a899..HEAD -- README.md LICENSE` 输出为空（`5e3a899..HEAD` 仅新增 Iteration 1 产物与 `CHANGELOG.md` 更新）；提交前工作区 `git diff --stat HEAD` 为空 | 符合 |
| 无全文/大段原文 | 规范化语料 1,202,002 字符；对 19 个交付物文本做 60 字符 CJK 滑窗匹配 0 命中；40 字符窗口仅命中 `evals/seed/citation_cases.json` 的 3 条引用短句（同一 46 字引文，CC-02/09/10）与 `knowledge/source_manifest.json` 的 1 条来源视频标题（V42 标题元数据） | 未发现 |
| valid 引用短引文与来源标注 | CC-01 至 CC-05 均含 `source_id/file/locator/quote`；回源精确匹配：CC-01 课本 L86（32 字）、CC-02 课本 L28（46 字）、CC-03 V43 00:38:27 段 offset 62–84（22 字）、CC-04 Notion 15 L37（15 字）、CC-05 Discord 消息 content offset 41–60（19 字）；最长 46 字符 | 符合 |
| invalid 引用核对 | CC-06 源文件不存在（编造）；CC-07 引文在 V43 但不在所标 00:05:23 段；CC-08 V36 中不存在；CC-09 file 与 source_id 不一致；CC-10 改写句不存在 | 与 `expected_reason` 一致 |
| teaching QA 引用 | TQ-01 三条引用匹配：课本 L106、L132（§5.5 L104–L135 内）、V35 00:10:41 段 offset 19–29；TQ-02 两条引用匹配：课本 §11.7 L313、L314；TQ-03 无引用且答案含「素材未覆盖」，官网 About 支持其「主做 NQ 与 ES、偶尔看 GC、不做外汇或加密货币」表述 | 无编造来源 |

说明：以上引用回源为合规视角的短引文/来源标注/无编造核对；AC5 ⑥ 与 AC6 的领域结论由 `domain-review-iter1` 独立签署，本报告不代签。

### 3.9 种子合规（拒答、合成数据、记录层）

- **refusal_cases.json（15 条）**：`out_of_scope` 5 / `cross_system` 5 / `stock_tip_or_return_promise` 5；后类 5 条输入均为明确的个股推荐/收益承诺请求，`expected_behavior` 均为 `refuse`，`expected_reason` 均写明拒答并带风险/学习研究说明；`description` 明确「带强制/承诺字样的输入只作反例，不构成任何建议」。`cross_system` 5 条要求 `separate_sources`，分列 Keyshotvv 与 Trader 温温，未合并成一句。
- **synthetic_ledger.csv（6 行）**：表头 12 列齐全；`trade_id` SYN-0001…SYN-0006 唯一；日期全部为 2030-01 至 2030-02；每行 `notes` 含 `synthetic placeholder row`；无真实姓名、邮箱、账号、真实交割记录或其他个人数据；合约代码 NQZ30/ESZ30/MNQZ30 为虚构合约。
- **record_review_case.json**：`layer=L0`；`ledger=evals/seed/synthetic_ledger.csv`（相对路径）；`expected_declaration` 含「未读取行情」；`expected_unverifiable` 含 HTF 与 DOL；`expected_findings` 声明 6 笔全为 2030 年虚构数据、不得推断真实业绩；`notes` 要求不得出现行情级判断、交易指令或收益承诺。
- **teaching_qa.json（3 条）**：covered/partial/not_covered 各 1；有引用条目引用均回源匹配（见 §3.8）；无引用条目（TQ-03）`expected_citations=[]`、`expected_coverage=not_covered`、答案含「素材未覆盖」，并明确要求其他体系另行标注、不得混入；无编造来源。
- **rule_tristate_cases.json（9 条）**：pass/fail/unknown 各 3；unknown 条目中对 Trader 温温体系的提问明确判「素材未覆盖」，未以小新神规则替代，未混体系（领域审校另行复核）。

## 4. 发现的问题与建议

**合规硬性违规：初审 1 项（AC8 ② 提交后机械命中，自指缺陷，非真实凭据泄漏），已由 REQ v1.2 修订并经本轮复审关闭；复审后合规硬性违规 0 项。** 其余为流程或低级别观察项。

| 编号 | 级别 | 位置 | 描述 | 建议 |
|---|---|---|---|---|
| 1 | **已关闭（原阻断，复审通过）** | `docs/requirements/REQ-20261229-01-sources-audit.md` L71、L347（v1.1 文本） | 初审：REQ v1.1 的 AC8 ② 正文与 §7 变更记录各含 2 处 PEM 私钥头示例字面量（共 4 处，长度 31/27 字符）；当前 47 个追踪文件 C8 通过，但 REQ 提交入库后按冻结 C8 复跑为 `POST_COMMIT_SIM FAIL files=67 scanned=60 violations=4`（全部 `cred`），AC8 ② `VIOLATIONS = 0` 不满足。非真实密钥/凭据，无泄漏风险 | 已按建议由 `req-author-iter1b` 按 REQ §7 发布 v1.2：删除 L71、L347 的连续 PEM 头示例字面量并改为非连续描述，登记 §7、重新冻结，未弱化 `CRED` 检测；本轮复审全量复扫 `cred=0`、C1–C8 全部 `PASS`（见 §3.5.2、§8）；提交后直接复跑 `AC8 PASS tracked=70 scanned=62 violations=0`（§9）；无需进一步整改 |
| 2 | **已关闭（Leader 已提交）** | 提交范围（47 原有 + 23 新增 = 70 追踪文件） | Leader 已提交全部产物：`3f2b16e`（交付物/REQ/ITER/QA/审校报告，23 个新增文件 + `CHANGELOG.md` 更新）、`f8c35df`（本报告复审更新）、合并 `91614d5`；`git ls-files` = 70，`git status` 仅剩 1 个 Iteration 2 立项草稿未跟踪（不在本迭代范围）。提交后直接复跑 C8：`AC8 PASS tracked=70 scanned=62 violations=0` | 已按验收时 `git ls-files` 完成复跑并记入本报告 §9；建议 Leader 在 ITER 终验记录补记提交后复跑计数（`tracked=70 scanned=62 violations=0`）与 REQ v1.2 口径 |
| 3 | 低（文档精度） | `docs/sources/corpus-audit-v0.md` §4 | 「约 94.4% 段无标点」为派生约数，不在 AC3 六项数字内；本轮以常见 CJK+ASCII 标点集合复核为 3900/4137=94.3%（含引号/破折号口径 93.8%） | 可选：改为「约 94%」或注明标点统计口径；不阻塞 AC3 |
| 4 | **已关闭（Leader 已清理）** | `docs/iterations/ITER-20261229-01-sources-audit.md` L27（原） | 初审：含 1 处本机挂载路径字面量（语料根）；按 REQ §6，`docs/iterations/` 不在 AC8 ③ 本机路径扫描范围，不构成违规 | 复审后 Leader 已将该处替换为 `$XINSHEN_CORPUS_DIR`（提交 `3f2b16e`；当前 ITER 全文本机路径形态 0 命中，§3.6）；无需进一步整改 |
| 5 | 低（观察，非违规） | `knowledge/source_manifest.json` 来源 `title` 元数据 | 个别来源 `title` 为原视频标题，含点数/胜率类表述（如 `XS-V10` 标题）；按 REQ §6 清单 `title` 为语料元数据，不做禁用词扫描，且非本项目承诺 | 保持来源标注与「不构成投资建议」声明；发布时如需要可在 README/来源说明中强调标题为原作者表述、不代表未来结果 |
| 6 | **已关闭（提交后复核）** | 本报告与领域审校报告 | 两份报告已随 `3f2b16e`/`f8c35df` 提交入库，提交后 C8 直接复扫 `tracked=70 scanned=62 violations=0`；本报告已自查（§6） | 本报告 §9 修订待随下一次提交入库后，由 Leader 复跑 C8 确认（预期不变）；无需单独复审 AC1–AC3（内容未变） |
| 7 | 低（文档一致性） | `docs/testing/ITER-20261229-01-sources-audit-test-plan.md` L4/L9/L51；`docs/testing/ITER-20261229-01-sources-audit-test-report.md` | QA 测试计划仍标注「AC 已冻结 v1.1」「REQ v1.1」；QA 测试报告已新增 §10 REQ v1.2 复测记录（L185–L214）并在头部注明初测 v1.1 / 复测 v1.2，C1–C8 命令与 AC 阈值未变，结果仍适用 | 建议 QA/Leader 在终验记录或测试计划中注明按 REQ v1.2 口径；不构成合规阻断，不代签 QA 结论 |
| 8 | 低（观察，范围提示） | `docs/iterations/ITER-20261229-02-cleaning-v0.md`（未跟踪） | Iteration 2 立项草稿于本迭代提交后出现，未纳入 Iteration 1 追踪集；独立扫描 0 邮箱/凭据/本机路径命中；不属本迭代产物 | 不计入 Iteration 1 验收；若后续提交入库，按 REQ §6 对新增追踪文件重跑 C8 |

## 5. 复审与收尾建议

1. **阻断项已关闭**：`req-author-iter1b` 已发布 REQ v1.2（§7 登记、头部状态 v1.2、C1–C8 命令块与阈值未变）；本报告 §3.5.2/§8 已复审确认全量复扫 `cred=0`、C1–C8 全部 `PASS`；Leader 提交入库后按验收时 `git ls-files`（70 文件）直接复跑 C8 得 `AC8 PASS tracked=70 scanned=62 violations=0`（§9），初审阻断项关闭并维持关闭。
2. **Leader/QA 收尾**：Leader 已完成提交与合并（`3f2b16e`、`f8c35df`、`91614d5`，当前 `main`，`git ls-files`=70）；提交后 C1/C2/C3/C8 复跑均已通过（§9）。建议 Leader 在 ITER 终验记录补记提交后复跑计数（`tracked=70 scanned=62 violations=0`）与 REQ v1.2 口径，并按 §4 #7 同步 QA 测试计划版本引用；本报告 §9 修订提交入库后再复跑一次 C8 确认（预期不变）。
3. **复审触发**：本轮复审覆盖 REQ v1.2 文本变更、提交前 69 文件全集模拟与提交后 70 追踪文件直接复跑；若后续有新增提交（如 Iteration 2 文件）或 REQ/交付物再发生实质变更（manifest、审计脚本、文档、种子被修改，或新增追踪文件），须重新触发对应审校。
4. **只读语料**：本轮复核语料根自 2026-12-29 00:00 起修改文件数 0（提交后复核仍为 0）；提交与复跑过程应继续保持不写语料。

## 6. 本报告自身合规自查

- 本报告写入后，按与 REQ §5 C8 等价的正则与扫描（邮箱形状正则用字符拼接构造；凭据/私钥形状含 PEM 私钥头、各类 token/access key 前缀；本机路径前缀与 Windows 盘符形态；禁用词正向命中）对本报告自身复扫：**全部 0 命中**；正文不含 at 符号（U+0040）、不含地址字面量、不含密钥/令牌样式长串、不含真实姓名、不含本机挂载路径字面量、不含 PEM 私钥头示例字面量。§9 修订写入后再次复扫仍全部 0 命中，并以 C8 原脚本复跑 `AC8 PASS tracked=70 scanned=62 violations=0`。
- 初审时（REQ v1.1）对含两份审校报告的待提交全集（47 个追踪文件 + 20 个未跟踪文件 = 67 个文件）复扫曾得凭据 4 处（均在 REQ v1.1，见 §3.5.1）；REQ v1.2 修订后复审对 69 文件全集复扫：非允许邮箱 0 命中、凭据/私钥形状 0 命中、文件名违规 0；Leader 提交后按 `git ls-files`（70 个追踪文件，C8 EXT 扫描 62 个文本文件；含 6 个 `.log`、`LICENSE`、`.gitignore` 的全文本口径 70 个文件）复扫：非允许邮箱 0、凭据 0、文件名违规 0，允许例外 15（C8 EXT 口径）/ 29（全文本口径：git 协议地址 26 + GitHub noreply 域 3），本报告自身 0 命中（见 §3.5.2、§8、§9）。初审记录保留，不因复审而删除。
- 本报告长度 > 200 字节，包含日期 2026-12-29、角色名 `compliance-review-iter1`、关键词「合规」「引用」「独立审校」「结论」「不代签」以及「通过 / 不通过」明确判定、命令与原始输出证据、问题与建议。
- 报告文件名 `ITER-20261229-01-sources-audit-compliance-review.md` 符合 `docs/reviews/` 命名约定，不含 at 符号。

## 7. 签署

- 审校角色：`compliance-review-iter1`（引用/合规审校，独立于构建角色与 QA，未参与本迭代实现）
- 日期：2026-12-29（初审、复审与提交后复核同日）
- 结论：**通过（复审 + 提交后复核，REQ v1.2）**（不通过 0 项、驳回 0 项）——初审基于 REQ v1.1 曾判「不通过」（AC8 ② 提交入库后自指命中 4 处 PEM 私钥头示例字面量；非真实凭据泄漏），已由 `req-author-iter1b` 发布 v1.2 修订并经本轮复审关闭；Leader 提交入库与合并（`91614d5`，`git ls-files`=70）后按验收时追踪范围直接复跑 C8 得 `AC8 PASS tracked=70 scanned=62 violations=0`；AC1–AC3、AC8 ①–④ 全部通过。初审记录完整保留于 §3.5.1、§4 #1、§8。
- 不代签：本报告不代签领域审校 `domain-review-iter1`（AC4–AC7）、QA `qa-iter1` 结论与 Leader `team-lead` 终验结论。

## 8. 复审记录（REQ v1.2，2026-12-29）

- **触发**：初审结论「不通过」送达后，`req-author-iter1b` 按 REQ §7 发布 v1.2（仅删除 AC8 ② 与 v1.1 变更记录中的具体 PEM 头示例字面量，改为非连续描述；C8 `CRED` 正则与 C1–C8 命令不变），Leader 通知复审。
- **核对**：REQ 头部为「AC 已冻结 v1.2」；§7 新增 v1.2 行；v1.1 §5 命令块与 v1.2 §5 命令块逐行 diff `DIFF_LINES 0`；AC 阈值未变；未发现对其他 AC 或检测强度的弱化。
- **复跑计数**：
  - `AC1 PASS`（C1_EXIT=0）；`AC2 PASS`（C2_EXIT=0）；`AC3 PASS`（C3_EXIT=0）；`AC8 PASS tracked=47 scanned=41 violations=0`（C8_EXIT=0）。
  - 提交追踪范围模拟（47 追踪 + 22 未跟踪 = 69 文件，62 文本）：`POST_COMMIT_SIM PASS files=69 scanned=62 badnames=0 nonallowed_email=0 allowed_email=15 cred=0`。
  - REQ v1.2 自身：`cred 0`、`非允许邮箱 0`；语料修改文件数 0。
- **结论**：初审阻断项关闭；最终结论由「不通过」更新为**通过（REQ v1.2）**。初审记录（§3.5.1、§4 #1）保留不改，作为审校留痕。
- **未代签**：领域审校、QA 测试结论与 Leader 终验仍由各自角色出具。

## 9. 提交后复核记录（Leader 提交与合并后，2026-12-29）

- **提交状态**：Leader 于 2026-12-29 01:08（UTC+8）完成提交与合并：`3f2b16e`（feat(sources): add source manifest, corpus audit and seed evals，23 个新增文件 + `CHANGELOG.md` 更新）、`f8c35df`（docs(review): close compliance blocker after REQ v1.2 re-review，仅本报告复审更新）、`91614d5`（Merge branch 'iter/ITER-20261229-01-sources-audit' into main）；当前分支 `main`，`git ls-files` = 70（初审核对时 47 个原有文件 + 23 个新增，含 REQ v1.2、ITER、QA 计划/报告/两份原始日志、两份审校报告与本报告）。唯一未跟踪文件为 `docs/iterations/ITER-20261229-02-cleaning-v0.md`（Iteration 2 立项草稿，非本迭代产物，不计入）。
- **提交后复跑（验收时追踪范围）**：

```text
$ git ls-files | wc -l
70
$ bash /tmp/req_C1.sh
AC1 PASS {'video_transcript': 65, 'textbook': 13, 'notion_page': 26, 'discord_dedup': 1, 'x_tweets': 1, 'bilibili_dynamics': 1, 'xiaohongshu_notes': 1, 'official_website': 1} ['XS-L24', 'XS-S01', 'XS-S02', 'XS-S03', 'XS-V08']
C1_EXIT=0
$ bash /tmp/req_C2.sh
AC2 PASS ['__future__', 'argparse', 'json', 'os', 'pathlib', 're', 'sys'] {'transcripts': 65, 'segments': 4137, 'textbook_files': 13, 'notion_pages': 26, 'discord_dedup': 18799, 'total_chars': 1105074}
C2_EXIT=0
$ bash /tmp/req_C3.sh
AC3 PASS
C3_EXIT=0
$ bash /tmp/req_C8.sh
AC8 PASS tracked=70 scanned=62 violations=0
C8_EXIT=0
```

- **全量明细扫描（70 个追踪文件）**：C8 EXT 集合（62 个文本文件）`badnames=0`、非允许邮箱 0、允许例外 15、凭据 0；补扫 C8 EXT 未覆盖的 8 个文本文件（6 个 `.log`、`LICENSE`、`.gitignore`，全文本口径 70 文件）后：非允许邮箱 0、允许例外 29（git 协议地址 26 + GitHub noreply 域 3，均属 REQ 允许例外）、凭据 0（`cred_by_file {}`）；19 个 Iteration 1 交付物 `LOCAL_PATH_HITS []`；禁用词正向命中 0。
- **其他复核**：manifest 109/109 sha256 仍与 `$XINSHEN_CORPUS_DIR` 一致；`scripts/validate_seed_evals.py` 退出 0；REQ v1.2 sha256 `909e68e74274d5f0cba7371c6adcd7bd59de4e15ab684c558a9360c57b7f1707` 与 QA 复测记录一致；`README.md`/`LICENSE` 在 `5e3a899..HEAD` 无改动；`docs/iterations/ITER-20261229-01-sources-audit.md` 本机路径已清理（§4 #4 关闭）；语料根自 2026-12-29 00:00 起修改文件数 0。
- **结论**：提交后验收时追踪范围 C8 直接复跑 `PASS`（`AC8 PASS tracked=70 scanned=62 violations=0`），与复审模拟 `POST_COMMIT_SIM PASS files=69 scanned=62 ... cred=0` 一致（第 70 个文件为 QA v1.2 复测 `.log`，不在 C8 EXT 文本扫描集合内，全文本补扫 0 违规）；初审阻断项维持关闭；最终结论维持**通过（复审 + 提交后复核，REQ v1.2）**。本轮 §9 修订使本报告处于待提交修改状态，Leader 提交后按 `git ls-files` 复跑 C8 预期不变。
- **未代签**：领域审校（AC4–AC7）、QA 测试结论与 Leader 终验仍由各自角色出具。
