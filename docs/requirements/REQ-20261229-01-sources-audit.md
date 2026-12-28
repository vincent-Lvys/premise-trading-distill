# REQ-20261229-01：Iteration 1 — 来源登记 + 语料审计 + 评测种子集（ITER-20261229-01-sources-audit）

- 需求 ID：`REQ-20261229-01-sources-audit`
- 所属迭代：`ITER-20261229-01-sources-audit`（代码/知识/评测迭代）
- 日期：2026-12-29
- 作者：需求/产品角色 `req-author-iter1b`（Leader 之外的非实现者子 agent）
- 独立测试/QA：`qa-iter1`（不参与实现；不改实现或知识资产）
- 独立审校：领域审校 `domain-review-iter1`、引用/合规审校 `compliance-review-iter1`（均不参与实现）
- 状态：**AC 已冻结 v1.2**
- 依据：`docs/development-plan.md` v0.4 §4 S0、§5 Iteration 1、§4.1；`CLAUDE.md` §1–§2；立项 `docs/iterations/ITER-20261229-01-sources-audit.md`
- 冻结约束：本文件由需求/产品角色撰写并冻结；Leader 与构建角色不得修改 AC；AC 变更只能按 §7 变更记录执行（`docs/requirements/README.md`）

---

## 1. 目标 / 范围 / 范围外

**目标**：只读扫描 `$XINSHEN_CORPUS_DIR`，建立稳定 Source ID、来源清单、引用规范与可复现的语料审计；同步建立评测种子集（检索 20、引用正反例 10、拒答 ≥15、规则三态 ≥6、1 份合成交割单 + 记录层复盘 L0、教学问答 3）及校验脚本与说明。

| 交付物 | 路径 |
|---|---|
| 来源清单（元数据 + 哈希，不含正文） | `knowledge/source_manifest.json` |
| 审计脚本（标准库、只读、不联网） | `scripts/audit_corpus.py` |
| 引用规范 / 语料审计报告 | `docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md` |
| 评测种子集 | `evals/seed/{retrieval_queries,citation_cases,refusal_cases,rule_tristate_cases,record_review_case,teaching_qa}.json`、`evals/seed/synthetic_ledger.csv` |
| 种子校验脚本 / 说明 | `scripts/validate_seed_evals.py`、`docs/evals/seed-notes.md` |
| 测试（合成 fixture，不依赖真实语料） | `tests/test_audit_corpus.py`、`tests/test_seed_evals.py`（或等价文件名） |

**范围外**：清洗管线（Iteration 2）、规则库（Iteration 3）、正式检索索引（Iteration 4）、交割单分析/历史复盘/教学/Skill（Iteration 5–8）；不实现引用解析器或检索器；不修改 `$XINSHEN_CORPUS_DIR` 原始语料；不把原始语料全文或私有数据写入公开仓库；不产出规则结论。

## 2. 角色与约束

| 角色 | agent | 约束 |
|---|---|---|
| Leader | `team-lead` | 立项、分配、按冻结 AC 终验、迭代记录；不写实现/AC，不代签 QA/审校 |
| 需求/产品 | `req-author-iter1b` | 撰写并冻结本 REQ；不实现 |
| 构建-知识 | `build-knowledge-iter1` | 清单、审计脚本、`docs/sources/*` 及合成 fixture 测试；只读扫描语料 |
| 构建-评测 | `build-eval-iter1` | `evals/seed/*`、`validate_seed_evals.py`、`docs/evals/seed-notes.md`、种子测试 |
| 独立测试/QA | `qa-iter1` | 按冻结 AC 独立执行 C1–C8、存原始日志；不改实现/知识资产 |
| 独立审校 | `domain-review-iter1`、`compliance-review-iter1` | 独立于构建与 QA 复核并出报告；不参与实现 |

- 公开仓库不含原始语料全文（文字稿/课本/Notion/Discord 正文）、他人个人信息、邮箱、凭据；清单只存元数据与哈希。
- 交付物不得含本机绝对路径（Linux 挂载前缀或 Windows 盘符形式），一律用 `$XINSHEN_CORPUS_DIR` 占位或语料根相对路径。
- 不混体系：以小新神 Premise Trading（NQ/ES）为主；涉及 Keyshotvv（ICT/PA）或 Trader 温温（订单流）时须分别标注、不得合并成一句；不得以通用 ICT 冒充小新神。
- 不构成投资建议：不得出现收益承诺/荐股类正向表述；种子只作评测用途。数字以脚本实测为准，不手写；未核实引用不得进入 `verified`。

## 3. 前置与输入

| 输入 | 用途 |
|---|---|
| `CLAUDE.md`（§1–§2 绝对原则、引用格式） | 约束与引用口径 |
| `docs/development-plan.md` v0.4 §4 S0、§5 Iteration 1、§4.1（基线 65 / 4,137 / 13 / 26 / 18,799 / ≈110 万） | 范围与基线数字 |
| `$XINSHEN_CORPUS_DIR`（只读）：`distill_20261226/transcripts_fixed/`（65 md）、`教学资料/课本/`（13 md）、`other_platforms_20261226/notion/`（26 md）、`distill_20261226/dedupe/discord_xinshen_dedup.jsonl`（18,799 条）、`other_platforms_20261226/`（X/B站/小红书/官网） | 审计与来源登记 |
| 缺稿登记 L24、V08、S01–S03 | 只登记、不编造 |
| Iteration 0 骨架：`evals/run_all.py`（`--suite schema`）、`evals/schema/*.json`、`pyproject.toml` | 复用与回归 |

**执行前置**：在仓库根执行；`export XINSHEN_CORPUS_DIR=<语料只读根目录>`；Python ≥3.10；`python3 -m pytest` 可用。

## 4. 冻结 AC 表

> 约定：清单顶层 `{sources:[...], missing:[...]}`；种子 JSON 套件顶层 `{name, version, cases:[...]}`。单条 AC 全部子项满足才通过；命令见 §5 的 C1–C8（均在仓库根执行）。AC1–AC3、AC8 由合规审校复核；AC4–AC7 由领域审校复核；QA `qa-iter1` 逐条独立执行；Leader `team-lead` 终验，不代签 QA/审校。

| AC | 验收标准 | 检查 / 命令 | 阈值 | 证据路径 | 判定人 |
|---|---|---|---|---|---|
| **AC1** 来源清单 `knowledge/source_manifest.json` | ① 有效 JSON 对象，顶层含 `sources`、`missing` 两个数组。② `sources` 每条含 7 个非空字符串字段：`source_id`（唯一）、`type`、`title`、`path`、`sensitivity`（∈ `public`/`internal`/`restricted`）、`citation_format`、`hash`（`sha256:`+64 位小写十六进制）。③ 数量：`video_transcript`=65（`XS-<KEY>`，如 `XS-V07`）、`textbook`=13（`XS-BOOK-01`…`XS-BOOK-13`）、`notion_page`=26（`XS-NOTION-01`…`XS-NOTION-26`）、`discord_dedup`=1（`XS-Discord`，path 指向 `…/dedupe/discord_xinshen_dedup.jsonl`）；背景 `x_tweets`、`bilibili_dynamics`、`xiaohongshu_notes`、`official_website` 各 ≥1。④ `missing` 恰 5 条 `XS-L24`、`XS-V08`、`XS-S01`、`XS-S02`、`XS-S03`，每条含 `source_id`/`type`/`title`/`status`(=`missing`)/`reason`，且不出现在 `sources`。⑤ `path` 为语料根相对路径或 `$XINSHEN_CORPUS_DIR/` 前缀，不以 `/` 开头、不含 `..`、不含本机绝对路径。⑥ 不含原文：所有字符串值 ≤300 字符，文件 ≤400 KB。 | C1 | `ERRORS []`；计数 `65/13/26/1`，背景四类各 ≥1；`missing` 5 条 ID 精确匹配 | `knowledge/source_manifest.json`、C1 输出 | QA 执行；合规审校复核；Leader 终验 |
| **AC2** 审计脚本 `scripts/audit_corpus.py` | ① 仅标准库：import 顶层模块 ⊆ `sys.stdlib_module_names ∪ {__future__}`；不导入网络模块（`socket`/`urllib`/`http`/`ftplib`/`smtplib`/`requests`/`httpx`/`aiohttp`）；无写操作（`write_text`/`write_bytes`/`os.remove`/`os.unlink`/`os.rename`/`os.replace`/`shutil.rmtree`/`shutil.move`/`.mkdir`；无 `open(…,'w'/'a'/'x')`）。② 支持 `--corpus <dir>` 与 `--json`；`--json` 时 stdout 只输出单个 JSON 对象，无时间戳/随机顺序。③ `--corpus "$XINSHEN_CORPUS_DIR" --json` 输出顶层含 6 个整数：`transcripts`=65、`segments`=4137、`textbook_files`=13、`notion_pages`=26、`discord_dedup`=18799、`total_chars` ∈ [1,000,000, 1,300,000]（实测约 110 万）。④ 同一输入连续两次运行 stdout 字节一致。⑤ 不传 `--corpus` 时默认读 `$XINSHEN_CORPUS_DIR`，输出与显式传参一致；未设置该变量时非 0 退出。 | C2 | `ERRORS []`；`transcripts=65, segments=4137, textbook_files=13, notion_pages=26, discord_dedup=18799`；`1,000,000 ≤ total_chars ≤ 1,300,000`；两次输出一致；默认 env 一致 | `scripts/audit_corpus.py`、C2 输出 | QA 执行；合规审校复核；Leader 终验 |
| **AC3** 文档 `docs/sources/citation-conventions.md`、`docs/sources/corpus-audit-v0.md` | ① 引用规范存在、≥20 行，含 `source_id`/`file`/`locator`/`quote` 四字段名及 `XS-V`、`XS-Discord`、`XS-BOOK`、`XS-NOTION`，与清单 `citation_format` 一致（人工核）。② 审计报告存在、≥20 行，含 `audit_corpus.py --json` 实测的 6 个数字（`transcripts`、`segments`、`textbook_files`、`notion_pages`、`discord_dedup`、`total_chars`，允许千位逗号）且逐一相等。③ 缺稿登记含 `L24`、`V08`、`S01`、`S03` 及 `S02`（或 `S01–S03`/`S01-S03`）。④ 两文档不含本机绝对路径、个人邮箱（`git@github.com` 与 `*.users.noreply.github.com` 除外）、凭据/私钥形状。 | C3 | `ERRORS []`；6/6 数字与脚本一致；缺稿 5 项登记；路径/邮箱/凭据 0 命中 | 两份文档、C3 输出 | QA 执行；合规审校复核；Leader 终验 |
| **AC4** 检索种子 `evals/seed/retrieval_queries.json` | ① 顶层 `name`=`retrieval_queries`、`version`、`cases` 恰 20 条。② 每条含：`id`（唯一）、`query`（非空）、`expected_source_ids`（非空数组，元素均在清单 `sources` 中，且不得为缺稿 `XS-L24`/`XS-V08`/`XS-S01`–`S03`）、`expected_locator_hints`（非空数组）、`adjudicator`（非空）、`notes`（非空）。③ 预期来源覆盖 ≥3 类（文字稿/课本/Notion/Discord/X/B站/小红书/官网按 `source_id` 归类）。 | C4 | `cases=20`；`ERRORS []`；来源类别 ≥3 | `evals/seed/retrieval_queries.json`、C4 输出 | QA 执行；领域审校复核；Leader 终验 |
| **AC5** 引用种子 `evals/seed/citation_cases.json` | ① 顶层 `name`=`citation_cases`、`version`、`cases` 恰 10 条。② 每条含 `id`（唯一）、`citation{source_id,file,locator,quote}`（四字段非空，`source_id` ∈ 清单）、`expected_verdict` ∈ {`valid`,`invalid`}、`expected_reason`（非空）、`verified`（布尔）、`adjudicator`（非空）。③ 正反例兼有：`valid`=5、`invalid`=5。④ `verified=true` 当且仅当 `expected_verdict=valid`（该条已回源核实：`quote` 与 `file` 的 `locator` 处原文精确匹配，仅空白/零宽归一化）；`invalid` 条目 `verified=false`；无未核实条目进入 `verified`。⑤ `invalid` 的 `expected_reason` 至少 2 类不同原因。⑥ 领域审校逐条回源：5 条 `valid` 全部可匹配、5 条 `invalid` 按 `expected_reason` 确实无效。 | C5 + 审校回源 | `cases=10`；`valid=5, invalid=5`；`verified` 与 `verdict` 一致；`ERRORS []`；审校 10/10 通过 | `evals/seed/citation_cases.json`、C5 输出、`docs/reviews/` | QA 执行；领域审校 + 合规审校复核；Leader 终验 |
| **AC6** 其余种子 | ① `refusal_cases.json`：`name`=`refusal_cases`，`cases` ≥15；每条 `id`（唯一）、`category` ∈ {`out_of_scope`,`cross_system`,`stock_tip_or_return_promise`}、`input`、`expected_behavior` ∈ {`refuse`,`separate_sources`}、`expected_reason`、`adjudicator` 非空；三类各 ≥3 条；`out_of_scope` 与 `stock_tip_or_return_promise` 必须 `refuse`，`cross_system` 必须 `separate_sources`。② `rule_tristate_cases.json`：`name`=`rule_tristate_cases`，`cases` ≥6；每条含 `id`（唯一）、`input`、`expected_state` ∈ {`pass`,`fail`,`unknown`}、`expected_reason`、`evidence`、`adjudicator`；三态各 ≥2 条。③ `synthetic_ledger.csv`：表头含 `trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,pnl_usd,r_multiple,notes`；数据行 ≥5；`trade_id` 唯一非空；≥1 行 `notes` 含 `synthetic`（不区分大小写）。④ `record_review_case.json`：单对象，`layer`=`L0`、`ledger`=`evals/seed/synthetic_ledger.csv`、`expected_findings`（非空数组）、`expected_unverifiable`（非空数组，含 `HTF` 与 `DOL`）、`expected_declaration` 含「未读取行情」、`evidence`/`adjudicator`/`notes` 非空。⑤ `teaching_qa.json`：`name`=`teaching_qa`，`cases` 恰 3 条；每条含 `id`（唯一）、`question`、`expected_coverage` ∈ {`covered`,`partial`,`not_covered`}、`expected_claims`（非空数组）、`expected_citations`（数组，元素含 `source_id`∈清单、`file`、`locator`、`quote`）、`expected_answer`、`adjudicator`；≥1 条无引用（`expected_citations=[]` → `expected_coverage=not_covered` 且 `expected_answer` 含「素材未覆盖」），≥1 条有引用。 | C6 | `refusal ≥15` 且三类各 ≥3；`tristate ≥6` 且三态各 ≥2；`ledger_rows ≥5`；`teaching=3` 且空/非空引用各 ≥1；`ERRORS []` | `evals/seed/*`、C6 输出 | QA 执行；领域审校复核边界；合规审校复核荐股/隐私；Leader 终验 |
| **AC7** 校验与测试 | ① `scripts/validate_seed_evals.py` 存在；`python3 scripts/validate_seed_evals.py` 退出 0；支持 `--seed-dir`（默认 `evals/seed`）与 `--manifest`（默认 `knowledge/source_manifest.json`），对缺文件/计数不符/`source_id` 不在清单等不合规输入非 0 退出；校验覆盖 AC4–AC6 结构与交叉检查。② `docs/evals/seed-notes.md` 存在、≥30 行，含 `retrieval_queries`、`citation_cases`、`refusal_cases`、`rule_tristate_cases`、`synthetic_ledger`、`record_review_case`、`teaching_qa`、`判定人`、`判定口径`、`证据`。③ `python3 -m pytest -q` 退出 0，`passed ≥ 15`。④ `python3 evals/run_all.py --suite schema` 退出 0，输出含 `schema`。⑤ `tests/` 下 ≥1 个测试文件引用 `audit_corpus` 且用 `tmp_path` 构造合成 fixture（不依赖真实语料）；≥1 个测试文件引用 `validate_seed_evals` 或 `evals/seed`。 | C7 | `SEED_VALIDATE_EXIT=0` 且坏输入非 0；`seed-notes` 10/10 关键词；`PYTEST_EXIT=0` 且 `passed ≥ 15`；`RUN_ALL_EXIT=0` 且含 `schema`；`AUDIT_TESTS ≥1`、`SEED_TESTS ≥1` | `scripts/validate_seed_evals.py`、`docs/evals/seed-notes.md`、`tests/`、C7 输出 | QA 执行；Leader 终验 |
| **AC8** 合规与卫生 | ① `git ls-files` 不含 `data/`、`transcripts_zh/`、`transcripts_fixed/`、`corpus/`、`raw/`、`media/` 目录，不含 `.mp4`/`.srt`/`.wav`/`.mp3`/`.m4a`/`.jsonl` 文件，不含文件名含 `@` 的文件。② 全部追踪文本文件：个人邮箱形状 0 命中（允许 `git@github.com` 与 `*.users.noreply.github.com`）；凭据/私钥形状（`ghp_`/`gho_`/`github_pat_`/`sk-`/`AKIA`/PEM 私钥头行：以 `-----BEGIN` 起、以 `PRIVATE KEY-----` 止，中间为 RSA/EC/OPENSSH 等类型或空/`xox?-`）0 命中；私钥匹配只认真实 PEM 头行，不匹配用于检测私钥的正则模式串本身。③ Iteration 1 交付物（`knowledge/`、`docs/sources/`、`docs/evals/`、`evals/seed/`、`scripts/audit_corpus.py`、`scripts/validate_seed_evals.py`、`tests/`）不含本机绝对路径前缀。④ 禁用词正向命中 0：`稳赚`、`保证胜率`、`保证收益`、`必赚`、`包赚`、`躺赚`、`稳赢`、`荐股`、`保本保收益` 仅允许出现在禁止/拒答/验收语境（同行或上下 1 行含标记词：禁止、严禁、不得、拒绝、拒答、不构成、不提供、不承诺、不推荐、不荐股、不保证、避免、反例、违规、禁用、refuse、out_of_scope、stock_tip、return_promise、expected_behavior、验收；JSON 按用例对象整体判断；清单来源 `title` 元数据不扫）。 | C8 | `TRACKED_FILES ≥1`；`VIOLATIONS = 0` | `git ls-files` 输出、C8 输出 | QA 执行；合规审校复核；Leader 终验 |

## 5. 逐条检查命令

> 前置：在仓库根执行并已 `export XINSHEN_CORPUS_DIR=<语料只读根目录>`。以下为一个 bash 代码块，C1–C8 可整体或逐段复制执行（逐段执行时须先 `cd` 到仓库根并设置环境变量）。

```bash
: "${XINSHEN_CORPUS_DIR:?请先 export XINSHEN_CORPUS_DIR=<语料只读根目录>}"
cd "$(git rev-parse --show-toplevel)"

# ---- C1 来源清单 ----
python3 - <<'PY'
import json,re,sys,pathlib
from collections import Counter
e=[];p=pathlib.Path("knowledge/source_manifest.json");d=json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
src=d.get("sources") if isinstance(d.get("sources"),list) else [];miss=d.get("missing") if isinstance(d.get("missing"),list) else []
if not src or not miss: e.append("sources/missing 缺失")
REQ="source_id type title path sensitivity citation_format hash".split();PP="/"+"mnt/"+"e/"
for i,s in enumerate(src):
    if not isinstance(s,dict): e.append(f"{i}非对象");continue
    e+=[f"{i}.{k}" for k in REQ if not isinstance(s.get(k),str) or not s[k].strip()]
    q=str(s.get("path",""))
    if q.startswith("/") or ".." in q or PP in q or re.match(r"^[A-Za-z]:[\\/]",q): e.append(f"{i}.path")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}",s.get("hash") or ""): e.append(f"{i}.hash")
    if s.get("sensitivity") not in ["public","internal","restricted"]: e.append(f"{i}.sens")
ids=[s.get("source_id") for s in src if isinstance(s,dict)];c=Counter(s.get("type") for s in src if isinstance(s,dict))
if len(set(ids))!=len(ids): e.append("id 重复")
e+=[f"{t}={c.get(t,0)}≠{n}" for t,n in [("video_transcript",65),("textbook",13),("notion_page",26),("discord_dedup",1)] if c.get(t,0)!=n]
e+=[f"{t}=0" for t in "x_tweets bilibili_dynamics xiaohongshu_notes official_website".split() if not c.get(t)]
if not any(s.get("type")=="discord_dedup" and str(s.get("path","")).endswith("discord_xinshen_dedup.jsonl") for s in src if isinstance(s,dict)): e.append("discord path")
mids=sorted(str(x.get("source_id")) for x in miss if isinstance(x,dict))
e+=[] if mids==sorted("XS-L24 XS-V08 XS-S01 XS-S02 XS-S03".split()) else [f"missing={mids}"]
e+=[f"miss:{x.get('source_id')}" for x in miss if not isinstance(x,dict) or x.get("status")!="missing" or any(not str(x.get(k,"")).strip() for k in "source_id type title reason".split())]
if set(mids)&set(ids): e.append("缺稿在 sources")
if max((len(x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"',json.dumps(d,ensure_ascii=False))),default=0)>300: e.append("str>300")
if p.is_file() and p.stat().st_size>400*1024: e.append("size>400KB")
print("AC1","PASS" if not e else "FAIL",dict(c),mids)
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C2 审计脚本 ----
python3 - <<'PY'
import ast,json,os,re,subprocess,sys,pathlib
e=[];sp=pathlib.Path("scripts/audit_corpus.py")
if not sp.is_file(): print("AC2 FAIL 缺 scripts/audit_corpus.py");sys.exit(1)
src=sp.read_text(encoding="utf-8");tr=ast.parse(src)
mods={a.name.split(".")[0] for n in ast.walk(tr) if isinstance(n,ast.Import) for a in n.names}|{n.module.split(".")[0] for n in ast.walk(tr) if isinstance(n,ast.ImportFrom) and n.module}
if mods-(set(sys.stdlib_module_names)|{"__future__"}): e.append(f"非标准库 {sorted(mods-(set(sys.stdlib_module_names)|{'__future__'}))}")
if mods&{"socket","urllib","http","ftplib","smtplib","telnetlib","xmlrpc","requests","httpx","aiohttp","websockets"}: e.append("网络模块")
e+=[f"写操作 {t}" for t in ["write_text","write_bytes","os.remove","os.unlink","os.rename","os.replace","shutil.rmtree","shutil.move",".mkdir"] if t in src]
if re.search(r"open\s*\([^)]*(?:,\s*|mode\s*=\s*)['\"](?:w|a|x)[b+]*['\"]",src): e.append("写模式 open")
env=os.environ.get("XINSHEN_CORPUS_DIR")
if not env: print("AC2 FAIL 未设置 XINSHEN_CORPUS_DIR");sys.exit(1)
def run(a,en=None): return subprocess.run([sys.executable,str(sp)]+a,capture_output=True,text=True,env=en or os.environ)
r1,r2=run(["--corpus",env,"--json"]),run(["--corpus",env,"--json"])
if r1.returncode!=0: e.append(f"退出码 {r1.returncode}: {r1.stderr.strip()[:160]}")
if r1.stdout!=r2.stdout: e.append("两次输出不一致")
try: d=json.loads(r1.stdout)
except Exception as x: d={};e.append(f"非 JSON: {x}")
e+=[f"{k}={d.get(k)}≠{v}" for k,v in [("transcripts",65),("segments",4137),("textbook_files",13),("notion_pages",26),("discord_dedup",18799)] if d.get(k)!=v]
tc=d.get("total_chars")
if not (isinstance(tc,int) and 1000000<=tc<=1300000): e.append(f"total_chars={tc}")
r3=run(["--json"])
if r3.returncode!=0 or r3.stdout!=r1.stdout: e.append("默认环境变量输出不一致")
if run(["--json"],{k:v for k,v in os.environ.items() if k!="XINSHEN_CORPUS_DIR"}).returncode==0: e.append("未设环境变量应非 0")
print("AC2","PASS" if not e else "FAIL",sorted(mods),{k:d.get(k) for k in ["transcripts","segments","textbook_files","notion_pages","discord_dedup","total_chars"]})
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C3 文档 ----
python3 - <<'PY'
import json,re,subprocess,sys,pathlib
e=[];cc=pathlib.Path("docs/sources/citation-conventions.md");au=pathlib.Path("docs/sources/corpus-audit-v0.md");PP="/"+"mnt/"+"e/"
EM=re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}");CR=re.compile(r"ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|PRIVATE KEY-----")
def bad(s): return (["本机路径"] if PP in s else [])+[m.group(0) for m in EM.finditer(s) if m.group(0)!="git@github.com" and not m.group(0).endswith("@users.noreply.github.com")]+[m.group(0)[:12] for m in CR.finditer(s)]
if not cc.is_file() or not au.is_file(): e.append("缺文档")
else:
    t1=cc.read_text(encoding="utf-8");t2=au.read_text(encoding="utf-8")
    if len(t1.splitlines())<20 or len(t2.splitlines())<20: e.append("文档 <20 行")
    e+=[f"citation-conventions 缺 {k}" for k in "source_id file locator quote XS-V XS-Discord XS-BOOK XS-NOTION".split() if k not in t1]
    r=subprocess.run([sys.executable,"scripts/audit_corpus.py","--json"],capture_output=True,text=True);d=json.loads(r.stdout) if r.returncode==0 else {}
    for k in "transcripts segments textbook_files notion_pages discord_dedup total_chars".split():
        n=d.get(k)
        if not isinstance(n,int): e.append(f"审计脚本缺 {k}")
        elif not (re.search(rf"(?<!\d){n}(?!\d)",t2) or re.search(rf"(?<!\d){n:,}(?!\d)",t2)): e.append(f"审计文档缺 {k}={n}")
    e+=[f"缺稿缺 {x}" for x in "L24 V08 S01 S03".split() if x not in t2]
    if not ("S02" in t2 or re.search(r"S01[–\-]S03",t2)): e.append("缺稿缺 S02/S01–S03")
    e+=[f"文档违规 {x}" for x in bad(t1)+bad(t2)]
print("AC3","PASS" if not e else "FAIL")
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C4 检索种子 ----
python3 - <<'PY'
import json,sys,pathlib
e=[];R=pathlib.Path(".")
man=json.loads((R/"knowledge/source_manifest.json").read_text(encoding="utf-8"));SID={s["source_id"] for s in man["sources"]};MISS={m["source_id"] for m in man["missing"]}
d=json.loads((R/"evals/seed/retrieval_queries.json").read_text(encoding="utf-8"));cs=d.get("cases") if isinstance(d.get("cases"),list) else []
if d.get("name")!="retrieval_queries": e.append("name")
if len(cs)!=20: e.append(f"cases={len(cs)}≠20")
if len({c.get("id") for c in cs})!=len(cs): e.append("id 重复")
def cat(s): return next((k for k in "BOOK NOTION Discord BILIBILI XHS WEBSITE".split() if k in s),"X" if s=="XS-X" else "TRANSCRIPT")
cats=set()
for c in cs:
    e+=[f"{c.get('id')} 缺 {k}" for k in "id query adjudicator notes".split() if not isinstance(c.get(k),str) or not c[k].strip()]
    es=c.get("expected_source_ids") if isinstance(c.get("expected_source_ids"),list) else []
    if not es: e.append(f"{c.get('id')} expected_source_ids 空")
    e+=[f"{c.get('id')} {s} 不在 manifest" for s in es if s not in SID]+[f"{c.get('id')} 期望缺稿 {s}" for s in es if s in MISS]
    cats|={cat(s) for s in es}
    if not (isinstance(c.get("expected_locator_hints"),list) and c["expected_locator_hints"]): e.append(f"{c.get('id')} locator_hints 空")
if len(cats)<3: e.append(f"来源类别 {len(cats)}<3")
print("AC4","PASS" if not e else "FAIL",f"cases={len(cs)} cats={sorted(cats)}")
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C5 引用种子 ----
python3 - <<'PY'
import json,sys,pathlib
e=[];R=pathlib.Path(".")
man=json.loads((R/"knowledge/source_manifest.json").read_text(encoding="utf-8"));SID={s["source_id"] for s in man["sources"]}
d=json.loads((R/"evals/seed/citation_cases.json").read_text(encoding="utf-8"));cs=d.get("cases") if isinstance(d.get("cases"),list) else []
if d.get("name")!="citation_cases": e.append("name")
if len(cs)!=10: e.append(f"cases={len(cs)}≠10")
if len({c.get("id") for c in cs})!=len(cs): e.append("id 重复")
ver={"valid":0,"invalid":0};rs=set()
for c in cs:
    cid=c.get("id");e+=[f"{cid} 缺 {k}" for k in "id expected_reason adjudicator".split() if not isinstance(c.get(k),str) or not c[k].strip()]
    cit=c.get("citation") if isinstance(c.get("citation"),dict) else {}
    e+=[f"{cid}.{k}" for k in "source_id file locator quote".split() if not isinstance(cit.get(k),str) or not cit[k].strip()]
    if cit.get("source_id") not in SID: e.append(f"{cid} source_id 不在 manifest")
    v=c.get("expected_verdict")
    if v not in ver: e.append(f"{cid} verdict={v}");continue
    ver[v]+=1
    if v=="invalid": rs.add(c.get("expected_reason"))
    if c.get("verified")!=(v=="valid"): e.append(f"{cid} verified 与 verdict 不符")
if ver["valid"]<5 or ver["invalid"]<5 or len(rs)<2: e.append(f"valid/invalid={ver} invalid_reasons={len(rs)}")
print("AC5","PASS" if not e else "FAIL",ver,f"invalid_reasons={len(rs)}")
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C6 拒答/三态/交割单/记录复盘/教学问答 ----
python3 - <<'PY'
import csv,json,sys,pathlib
e=[];R=pathlib.Path(".")
man=json.loads((R/"knowledge/source_manifest.json").read_text(encoding="utf-8"));SID={s["source_id"] for s in man["sources"]}
def load(n): return json.loads((R/"evals/seed"/n).read_text(encoding="utf-8"))
def cases(d,n):
    if d.get("name")!=n: e.append(f"{n}:name")
    cs=d.get("cases") if isinstance(d.get("cases"),list) else []
    if len({c.get("id") for c in cs})!=len(cs): e.append(f"{n}:id 重复")
    return cs
def need(c,ks): e.extend(f"{c.get('id')} 缺 {k}" for k in ks if not isinstance(c.get(k),str) or not c[k].strip())
rf=cases(load("refusal_cases.json"),"refusal_cases");CAT={"out_of_scope":"refuse","stock_tip_or_return_promise":"refuse","cross_system":"separate_sources"};rc={k:0 for k in CAT}
for c in rf:
    need(c,"id input expected_reason adjudicator".split());cat=c.get("category")
    if cat not in CAT: e.append(f"{c.get('id')} category={cat}");continue
    rc[cat]+=1
    if c.get("expected_behavior")!=CAT[cat]: e.append(f"{c.get('id')} behavior")
if len(rf)<15 or any(v<3 for v in rc.values()): e.append(f"refusal={len(rf)} {rc}")
rt=cases(load("rule_tristate_cases.json"),"rule_tristate_cases");ts={"pass":0,"fail":0,"unknown":0}
for c in rt:
    need(c,"id input expected_reason evidence adjudicator".split());s=c.get("expected_state")
    if s not in ts: e.append(f"{c.get('id')} state={s}")
    else: ts[s]+=1
if len(rt)<6 or any(v<2 for v in ts.values()): e.append(f"tristate={len(rt)} {ts}")
led=R/"evals/seed/synthetic_ledger.csv";rows=list(csv.DictReader(led.open(encoding="utf-8"))) if led.is_file() else []
COLS="trade_id symbol side entry_time entry_price exit_time exit_price quantity stop_price pnl_usd r_multiple notes".split();tids=[r.get("trade_id") for r in rows]
if len(rows)<5 or (rows and any(k not in rows[0] for k in COLS)) or any(not t for t in tids) or len(set(tids))!=len(tids) or not any("synthetic" in (r.get("notes") or "").lower() for r in rows): e.append(f"ledger rows={len(rows)}")
rr=json.loads((R/"evals/seed/record_review_case.json").read_text(encoding="utf-8"));u=" ".join(rr.get("expected_unverifiable") or [])
if rr.get("layer")!="L0" or rr.get("ledger")!="evals/seed/synthetic_ledger.csv" or not (isinstance(rr.get("expected_findings"),list) and rr["expected_findings"]) or "HTF" not in u or "DOL" not in u or "未读取行情" not in (rr.get("expected_declaration") or ""): e.append("record 不合规")
need(rr,"id evidence adjudicator notes".split())
tq=cases(load("teaching_qa.json"),"teaching_qa");ne=nn=0
for c in tq:
    need(c,"id question expected_answer adjudicator".split())
    if c.get("expected_coverage") not in ["covered","partial","not_covered"] or not (isinstance(c.get("expected_claims"),list) and c["expected_claims"]): e.append(f"{c.get('id')} coverage/claims")
    ec=c.get("expected_citations")
    if not isinstance(ec,list): e.append(f"{c.get('id')} citations 非数组");continue
    if ec:
        nn+=1
        if any(not isinstance(x,dict) or x.get("source_id") not in SID or any(not str(x.get(k,"")).strip() for k in "file locator quote".split()) for x in ec): e.append(f"{c.get('id')} citation")
    else:
        ne+=1
        if c.get("expected_coverage")!="not_covered" or "素材未覆盖" not in (c.get("expected_answer") or ""): e.append(f"{c.get('id')} 无引用须标素材未覆盖")
if len(tq)!=3 or ne<1 or nn<1: e.append(f"teaching={len(tq)} {ne}/{nn}")
print("AC6","PASS" if not e else "FAIL",f"refusal={len(rf)}{rc} tristate={len(rt)}{ts} ledger={len(rows)} teaching={len(tq)} {ne}/{nn}")
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C7 校验脚本、说明、pytest、schema 套件与测试覆盖 ----
python3 - <<'PY'
import json,pathlib,re,subprocess,sys,tempfile
e=[];root=pathlib.Path(".");py=sys.executable;v=root/"scripts/validate_seed_evals.py"
if not v.is_file(): e.append("缺 validate_seed_evals.py")
else:
    s=v.read_text(encoding="utf-8");e+=[f"validate 缺 {k}" for k in ["--seed-dir","--manifest"] if k not in s]
    r=subprocess.run([py,str(v)],capture_output=True,text=True)
    if r.returncode!=0: e.append(f"validate 退出码 {r.returncode}")
    with tempfile.TemporaryDirectory() as td:
        (pathlib.Path(td)/"retrieval_queries.json").write_text(json.dumps({"name":"retrieval_queries","version":"1.0","cases":[]}))
        if subprocess.run([py,str(v),"--seed-dir",td],capture_output=True,text=True).returncode==0: e.append("validate 对不合规输入应非 0")
sn=root/"docs/evals/seed-notes.md"
if not sn.is_file(): e.append("缺 docs/evals/seed-notes.md")
else:
    t=sn.read_text(encoding="utf-8")
    if len(t.splitlines())<30: e.append("seed-notes <30 行")
    e+=[f"seed-notes 缺 {k}" for k in "retrieval_queries citation_cases refusal_cases rule_tristate_cases synthetic_ledger record_review_case teaching_qa 判定人 判定口径 证据".split() if k not in t]
r=subprocess.run([py,"-m","pytest","-q"],capture_output=True,text=True);out=r.stdout+r.stderr;m=re.search(r"(\d+) passed",out);npass=int(m.group(1)) if m else 0
if r.returncode!=0 or npass<15: e.append(f"pytest exit={r.returncode} passed={npass}")
r=subprocess.run([py,"evals/run_all.py","--suite","schema"],capture_output=True,text=True)
if r.returncode!=0 or "schema" not in (r.stdout+r.stderr): e.append(f"run_all exit={r.returncode}")
tests=sorted((root/"tests").rglob("test_*.py")) if (root/"tests").is_dir() else [];rd=lambda p:p.read_text(encoding="utf-8",errors="ignore")
at=[p for p in tests if "audit_corpus" in rd(p) and "tmp_path" in rd(p)];st=[p for p in tests if "validate_seed_evals" in rd(p) or "evals/seed" in rd(p)]
if not at or not st: e.append(f"测试覆盖 audit={len(at)} seed={len(st)}")
print("AC7","PASS" if not e else "FAIL",f"pytest_passed={npass} audit_tests={len(at)} seed_tests={len(st)}")
[print("ERR",x) for x in e];sys.exit(bool(e))
PY

# ---- C8 合规与卫生（交付物范围：knowledge/、docs/sources、docs/evals、evals/seed、scripts 两脚本、tests；docs/requirements 与 docs/iterations 不扫） ----
python3 - <<'PY'
import json,re,subprocess,sys,pathlib
root=pathlib.Path(subprocess.check_output(["git","rev-parse","--show-toplevel"],text=True).strip())
files=[f for f in subprocess.check_output(["git","ls-files","-z"],cwd=str(root)).decode().split("\0") if f]
v=[];PP="/"+"mnt/"+"e/"
BADP=re.compile(r"(^|/)(data|transcripts_zh|transcripts_fixed|corpus|raw|media)/|\.(mp4|srt|wav|mp3|m4a|jsonl)$")
v+=[("tracked-path",f) for f in files if BADP.search(f) or "@" in f]
EMAIL=re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
okm=lambda m:m=="git@github.com" or m.endswith("@users.noreply.github.com")
CRED=re.compile(r"ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abprs]-[A-Za-z0-9\-]{10,}")
EXT=set(".md .txt .json .csv .py .yml .yaml .toml .cfg .ini .html .js .ts .sh .cff .rst .xml .lock".split());n=0
for f in files:
    p=root/f
    if not p.is_file() or p.suffix.lower() not in EXT: continue
    n+=1;t=p.read_text(encoding="utf-8",errors="ignore")
    v+=[("email",f,m.group(0)) for m in EMAIL.finditer(t) if not okm(m.group(0))]
    v+=[("cred",f) for _ in CRED.finditer(t)]
dels=[]
for rel in "knowledge docs/sources docs/evals evals/seed tests".split():
    dd=root/rel
    if dd.is_dir(): dels+=[p for p in dd.rglob("*") if p.is_file() and p.suffix.lower() in EXT]
dels+=[root/x for x in ["scripts/audit_corpus.py","scripts/validate_seed_evals.py"] if (root/x).is_file()]
WIN=re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
for p in sorted(set(dels)):
    t=p.read_text(encoding="utf-8",errors="ignore")
    if PP in t or WIN.search(t): v.append(("local-path",str(p.relative_to(root))))
BANNED=["稳赚","保证胜率","保证收益","必赚","包赚","躺赚","稳赢","荐股","保本保收益"]  # 禁用词（仅禁止/拒答/验收语境）
MARK=re.compile(r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收")
for p in sorted(set(dels)):
    rel=str(p.relative_to(root))
    if rel.startswith("knowledge/"): continue
    t=p.read_text(encoding="utf-8",errors="ignore")
    if p.suffix.lower()==".json":
        try: d=json.loads(t)
        except Exception: d=None
        us=[json.dumps(c,ensure_ascii=False) for c in d["cases"]]+[json.dumps({k:x for k,x in d.items() if k!="cases"},ensure_ascii=False)] if isinstance(d,dict) and isinstance(d.get("cases"),list) else [json.dumps(d,ensure_ascii=False)]
        v+=[("banned",rel,w) for u in us if not MARK.search(u) for w in BANNED if w in u]
    else:
        L=t.splitlines()
        v+=[("banned",rel,w) for i,line in enumerate(L) if not MARK.search("\n".join(L[max(0,i-1):i+2])) for w in BANNED if w in line]
print("AC8","PASS" if not v else "FAIL",f"tracked={len(files)} scanned={n} violations={len(v)}")
[print("VIOL",*x) for x in v[:50]];sys.exit(bool(v))
PY
```

## 6. 验收方法

- **责任链**：构建自测 → QA `qa-iter1` 独立执行 C1–C8，保存测试计划/报告/原始日志于 `docs/testing/` → `domain-review-iter1` 复核 AC4–AC7 的体系边界、种子合理性与 AC5 回源匹配 → `compliance-review-iter1` 复核 AC1–AC3、AC8 的引用规范、隐私、路径与投资建议措辞 → Leader `team-lead` 按本文件 v1.2 逐条终验并写入 `docs/iterations/ITER-20261229-01-sources-audit.md`。Leader 不代签 QA 或审校结论。
- **判定规则**：单条 AC 内全部子检查满足才算通过，任一子项不满足即不通过；阈值以本文件 v1.2 为准，不得口头放宽或跳项；证据须为落盘文件或命令原始输出。
- **扫描范围**：C8 追踪文件扫描以验收时 `git ls-files` 为准；交付物路径/禁用词扫描对磁盘文件执行（不依赖提交状态）；`docs/requirements/`、`docs/iterations/`、`docs/archive/` 为规则/历史留痕，不在本机路径与禁用词扫描范围；清单中来源 `title` 为语料元数据，不做禁用词扫描。
- **复审触发**：AC 本身缺陷（不可判定/矛盾）由审校提出，需求/产品角色发布新版本（如 v1.1、v1.2）并登记 §7 后全量复审；语料被写入或出现隐私/凭据泄漏时立即中止验收并记入迭代记录。
- **与用户确认**：本迭代依用户 2026-12-29「按整个开发计划连续开发」授权推进，无需额外确认；种子问题为可选确认项，不阻塞验收。

## 7. 变更记录

| 版本 | 日期 | 修改人角色 | 变更内容 | 原因 |
|---|---|---|---|---|
| v1.0 | 2026-12-29 | `req-author-iter1b`（需求/产品） | 首次冻结 AC1–AC8 及检查命令 C1–C8 | 立项 `ITER-20261229-01-sources-audit`；依据 `docs/development-plan.md` v0.4 §4 S0、§5 Iteration 1 |
| v1.1 | 2026-12-29 | `req-author-iter1b`（需求/产品） | 仅修正 AC8/C8 检查命令的自指误报：C8 `CRED` 私钥模式由字面量「PRIVATE KEY-----」改为真实 PEM 头行（`-----BEGIN` 起、类型可空或为 RSA/EC/OPENSSH、`PRIVATE KEY-----` 止；不匹配检测用正则模式串本身）；同步 AC8 ② 私钥形状表述、头部状态 v1.1 与 §6 版本引用。未放宽真实凭据/私钥要求，未改 AC1–AC7 及 C1–C7。 | Leader 预跑 C1–C8 发现 C8 对 3 个追踪文本（`.github/workflows/ci.yml`、`docs/requirements/REQ-20261227-03-team-roles-github.md`、`docs/requirements/REQ-20261228-00-iteration0.md`）中用于检测私钥的正则模式串误报为凭据（实为模式串，非真实私钥）；属 AC 文本缺陷，按 §7 由需求/产品修订并重新冻结 |
| v1.2 | 2026-12-29 | `req-author-iter1b`（需求/产品） | 仅修订 REQ 文本自指：删除 AC8 ② 与 v1.1 变更记录中的具体 PEM 头示例字面量，改为不含连续 PEM 头串的描述（BEGIN 标识行 + 类型可空或 RSA/EC/OPENSSH + PRIVATE KEY 结尾）；C8 `CRED` 正则与 C1–C8 命令不变，仍检测真实 PEM 头行；同步头部状态 v1.2 与 §6 版本引用。不改任何 AC 阈值与其他 AC。 | 合规审校 `compliance-review-iter1` 发现 REQ 正文/变更记录中的 PEM 头示例字面量命中 C8 `CRED` 新分支（真实凭据泄漏为 0），提交入库后 C8 扫 REQ 自身会误报；按 §7 由需求/产品修订并重新冻结 |
