# 贡献指南（CONTRIBUTING）

感谢你关注 `premise-trading-distill`。本项目是一个小新神 Premise Trading 公开语料的离线蒸馏工具包：所有产出**仅供学习研究，不构成投资建议**。参与贡献前请先阅读本指南、`README.md`、`SECURITY.md` 与 `THIRD_PARTY_NOTICES.md`。

## 开发流程

本项目按迭代推进，每次迭代遵循「需求冻结 → 实现 → 独立测试 → 独立审校 → Leader 终验」：

1. **需求冻结**：在 `docs/requirements/` 下由需求角色撰写并冻结 `REQ-YYYYMMDD-NN-<slug>.md`（含目标/范围、数据契约、AC 表与检查块）；未按流程发布新版前不得改动冻结 AC。
2. **实现**：构建角色按冻结 REQ 在独立分支实现与自测；实现只改本迭代授权的路径，不顺手修改无关文件或只读知识资产。
3. **独立测试（QA）**：由不参与实现的 QA 角色编写测试计划与测试报告，原始日志保存到 `docs/testing/`（例如 `docs/testing/<ITER-ID>-raw/`），按冻结 AC 独立执行检查块。
4. **独立审校**：领域审校（口径与事实准确性、不夸大、不混体系）与合规审校（隐私、凭据、禁用词、引用预算、许可与发布材料）分别出具报告，保存到 `docs/reviews/`。
5. **Leader 终验**：Leader 汇总 QA 与审校结论、逐条验收 AC，并将过程记录写入 `docs/iterations/`；合并、打 tag 与发布由 Leader 执行。

角色之间保持独立：构建不代写 QA/审校结论，QA 与审校不修改交付物，Leader 不代签 QA/审校。迭代记录、测试证据与审校报告分别落在 `docs/iterations/`、`docs/testing/`、`docs/reviews/`。

## 提交规范

- 提交信息遵循 **Conventional Commits**（如 `feat(tutor): ...`、`docs(iter): ...`、`test(eval): ...`），并在首行包含迭代标识 `[ITER-<迭代 ID>]`，例如 `[ITER-20261229-09-eval-release]`。
- 提交作者（author）与提交者（committer）使用 GitHub `noreply` 白名单地址（`*.users.noreply.github.com`）；**禁止**使用个人邮箱提交，也不要写入真实姓名。
- 每个提交只包含本迭代待提交集合内的文件：新增/修改的交付物、测试、QA 与审校证据；提交前用 `git status --porcelain` 与 `git ls-files --cached --others --exclude-standard` 核对待提交清单。
- 禁止提交以下内容：`原始语料`、完整文字稿、原视频/音频/字幕、Discord/Notion/课本全文、真实个人交割单、`个人数据`、Cookie/Token/密码等`凭据`、本机绝对路径（使用 `XINSHEN_CORPUS_DIR` 等占位符）、`data/` 下的本地派生文件与索引。
- 禁止改写已发布历史（不 rebase / amend / force-push 已有提交）；不提交生成物或缓存（`__pycache__`、`.pytest_cache` 等）。

## 需求、测试与审校

- 新功能或行为变化必须先有冻结的 `REQ-` 文档：接口、阈值、验收（AC）与检查命令以需求为准，不在实现中擅自扩大范围。
- 每个迭代的测试证据包含测试计划、测试报告与原始日志，统一放 `docs/testing/`；独立测试（QA）需覆盖 AC 的每一条并如实记录失败项。
- 领域审校与合规审校报告放 `docs/reviews/`；合规审校重点检查引用回源与引文预算、禁用词、体系隔离、隐私/凭据/本机路径、许可与第三方声明。
- 变更需同步更新 `CHANGELOG.md`（遵循 Keep a Changelog 与语义化版本）及受影响的 `docs/usage/` 文档与 `docs/evals/` 报告。
- 测试应纯合成或基于仓库公开知识资产，不依赖原始语料、不联网、不写仓库；临时文件使用 pytest `tmp_path`。

## 分支与合并

- 从 `main` 创建分支 `iter/<ITER-ID>`（例如 `iter/ITER-20261229-09-eval-release`），一次迭代对应一个分支。
- 迭代完成后由 Leader 使用 `--no-ff` 合并入 `main`，保留迭代边界与提交记录；合并前须通过全量测试、评测门禁、QA 与两份审校。
- 合并入 `main` 并推送后，等待 CI 全绿；发布 tag 与 GitHub Release 仅由 Leader 在终验后执行。
- 分支期间不改动受保护路径（如只读知识资产、评测种子、既有公开样例），确需修改时须在 REQ 中冻结说明。

## 合规红线

- **不构成投资建议**：所有文档、脚本、测试、报告与发布材料必须包含「仅供学习研究，不构成投资建议」类声明；不提供个股推荐、实时交易指令、收益承诺或收益预测，不输出无依据的行情方向判断。
- **不混体系**：本仓库只使用小新神 Premise Trading / ICT 实盘公开知识资产；不混体系：不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则、术语或原文，跨体系问题只做分列来源（非本体系 `source_ids=[]`、`citations=[]`），不编造原文。
- **禁用词零字面量**：新建与修改文件不得出现 9 个收益承诺词与 8 个行情方向词的字面量（否定语境也不豁免）；需要在测试或扫描中匹配时用字符串拼接构造，如 `"稳" + "赚"`、`"行情" + "显示"`。
- **引用与预算**：公开引用只来自仓库公开知识资产的短引，总量 7,373 / 12,000 字符、单条 ≤120 字符（实测最大 68）；不得新增原始语料长引文，不得编造引用。
- **隐私与边界**：不收录原始语料与完整文字稿，不写入非白名单邮箱、凭据或本机路径；短引权利归原作者，详见 `THIRD_PARTY_NOTICES.md`。
- 违反上述红线的变更会被合规审校驳回，不进入 `main`。

## 本地检查

提交前请在仓库根运行以下检查（纯标准库即可，无需原始语料与 `data/`）：

```bash
# 全量测试（移除 XINSHEN_CORPUS_DIR，避免环境干扰）
env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider

# 11 个全量评测门禁套件与入库结果逐字节比对
python3 evals/run_all.py --suite all
python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json

# 端到端 demo 与一致性校验
make demo
make demo-check

# 全历史 + n-gram 指纹扫描（只读）
python3 scripts/scan_history.py

# 公开展示卫生检查：待提交路径不得命中 data/、凭据、媒体、原始语料目录等模式
git ls-files --cached --others --exclude-standard
```

- 本地没有 `make` 时，按 `Makefile` 中对应 recipe 用等价命令执行（例如 `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir examples/demo`）。
- 本地没有 `gitleaks` 时，可运行 `python3 scripts/scan_history.py` 与标准库凭据扫描作为等价兜底；CI 会以固定版本 gitleaks v8.18.4 真实运行并作为发布门禁。
- 若修改了文档或发布材料，请同时检查行数、二级标题顺序、必需关键词与免责声明，确保与 `README.md`、`CHANGELOG.md`、`docs/releases/v0.1.0.md` 的既有口径一致。
