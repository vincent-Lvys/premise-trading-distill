# ITER-20261227-00：立项与计划（规划确认前）

- 日期：2026-12-27
- 状态：**计划待用户确认，未开始产品开发**
- Leader：主会话（team-lead）
- 参与角色（team agents）：
  - `knowledge-stack-scout`：知识蒸馏/RAG/Agent Skill 开源项目调研
  - `trading-domain-scout`（API 内容检查中断，未形成终稿）/ `trading-domain-scout-2`（补位）：交易日志/复盘/ICT 开源项目调研
  - `eval-governance-scout`：评测、引用核验、变更记录、团队治理调研
  - 说明：调研期间因运行时间较长，调研角色在收集到元数据/README 证据后由 Leader 停止；本迭代参考表以已核验的 GitHub API / README 证据 + 本地 `refs_review_20261227` 核实为准，详细逐项报告留待 `docs/references/` 在 Iteration 0 汇总。
- 输入：用户 2026-12-27 需求；本地只读语料 `/mnt/e/XinShenTrades`；既有核实报告 `/mnt/e/XinShenTrades/refs_review_20261227/`；本机 Chrome 浏览记录（仅用于识别候选 GitHub 账号，不复制凭据）

## 本迭代完成

1. 识别候选 GitHub 账号 `DucklingDev`（Chrome 浏览记录中多次出现 `github.com/DucklingDev` 及其仓库页面）。**更正（2026-12-27，ITER-03 独立审校）**：原文写「Chrome 登录记录 + 浏览器历史 + 本机 Git 配置一致」不准确——本机 Windows `.gitconfig` 的 `user.name` 与候选账号不一致，不能作为同一账号的证据；账号与仓库 owner 待用户本人确认；推送仍需用户本人登录授权。
2. 新建项目根目录 `/mnt/e/XinShenTrades/premise-trading-distill`。
3. 写入根规则 `CLAUDE.md`（溯源、开源边界、三能力、多角色 team + Leader、迭代留痕、Git 记录等）。
4. 并行调研 GitHub 成熟项目，写入 `docs/development-plan.md` 参考表。
5. 形成开发计划草案：Iteration 0–9，每步目标/产物/验收/用户参与；最终产物清单与风险表。

## 结果与证据

- 语料规模实测：修复版文字稿 65 份（4,137 个时间码段、631,672 字符 md）；课本 13 文件（73,932 字符）；Notion 26 页（99,892 字符）；Discord 去重版 18,799 条（原 22,821 条）。
- 结论：GitHub 无现成「小新神 Premise Trading + 交割单解析 + A+ 入场分析」项目；借鉴 `anthropics/skills`、`claude-trading-skills`、`trading-rag-mentor`、`agentskills/agentskills`、`skill-validator`、`x2strategy` 等成熟零件的结构与评测方法。
- 未完成/待确认：调研角色的最终详细报告汇总到 `docs/references/`（Iteration 0 完成）；用户尚未确认开发计划。

## 产物

- `/mnt/e/XinShenTrades/premise-trading-distill/CLAUDE.md`
- `/mnt/e/XinShenTrades/premise-trading-distill/docs/development-plan.md`
- `/mnt/e/XinShenTrades/premise-trading-distill/docs/iterations/ITER-20261227-00-planning.md`

## 下一步

等待用户确认 `docs/development-plan.md`；确认后按计划开始 Iteration 0（Git 初始化、骨架、团队角色文件、CI 骨架）。
