# 测试目录（`docs/testing/`）

本目录存放独立测试/QA 的**测试计划**、**测试报告**与**原始日志**。所有文件由**独立测试/QA 工程师**按冻结 AC 产出；QA 独立于构建角色，不参与实现。

## 目录用途与独立性

- **独立**：测试/QA 不得由本迭代任何构建角色（知识工程师、检索/评测工程师、应用/后端工程师、前端/报告工程师）兼任；QA 独立执行冻结 AC 的检查命令并保存原始证据。
- **不改产品**：QA 不得修改 `src/` 或知识资产（`knowledge/` 等）；缺陷交构建角色修复后由 QA 复测。
- **不改 AC**：QA 只按冻结 AC 执行；发现 AC 缺陷交需求/产品角色走变更记录，不自行放宽阈值或跳项。
- 开发自测只作 smoke，是提交前提，不算验收证据；验收以独立测试/QA 的测试报告与原始日志为准。
- 所有 `docs/testing/` 下与迭代相关的文件命名包含 `ITER-YYYYMMDD-<序号>-<slug>`，便于追踪与审计。

## 测试计划模板（`ITER-*-test-plan.md`）

由 QA 在测试执行前撰写，至少包含：

1. 迭代 ID、需求 ID（`REQ-*`）、冻结 AC 版本；
2. 测试范围与范围外；
3. 逐条 AC 的测试方法：对应检查命令（C1…Cn）、**阈值**、期望输出/退出码、证据保存位置；
4. 测试环境（依赖、Python 版本、Git 状态、是否已推送/CI 状态）；
5. 独立性声明（QA 未参与实现）、风险与限制。

## 测试报告模板（`ITER-*-test-report.md`）

测试执行完成后出具，至少包含：

1. 执行时间、被测提交 `HEAD`（与最终 `HEAD` 的关系）、环境；
2. 逐条 AC 结论：**通过 / 不通过**、实际检查命令、**退出码**、阈值/计数对照、证据位置（原始日志路径与行号）；
3. 失败项清单与复测记录（回退构建修复 → QA 全量复测）；
4. 未覆盖项与限制说明；
5. 总结论（全部通过 / 存在不通过项）与 QA 签名角色（不代签、不签 Leader 验收）。

## 原始日志规范（`docs/testing/`）

- 原始日志须保存**完整命令、原始输出与退出码**，不得裁剪、改写或伪造；推荐保存为 `docs/testing/ITER-*-raw/` 下按检查项命名的 `.log` 文件。
- 每个日志片段建议包含：执行日期、执行人角色/agent、范围/AC 编号、命令原文、原始 stdout/stderr、`exit_code`。

```bash
# 原始日志保存模板（在项目根目录执行）
LOG="docs/testing/ITER-20261228-00-iteration0-raw/c4a-roles.log"
mkdir -p "$(dirname "$LOG")"
{
  echo "== date: $(date -Iseconds)"
  echo "== role: qa (independent)"
  echo "== ac: AC4 (C4-a)"
  echo "== command: <冻结 AC 中的检查命令原文>"
  # 此处粘贴冻结 AC 的检查脚本原文并原样执行（不得修改）
  <run-check-command>
  echo "exit_code=$?"
} > "$LOG" 2>&1
```

- 退出码必须来自真实执行；`0` 表示该命令通过，非 0 须在测试报告中逐条解释。
- 原始日志文件总数与总字节数须满足 REQ/AC 的最低要求（例如至少 1 个含 `ITER-` 的日志文件、合计 ≥200 字节）。

## 命名与留存

- 测试计划：`docs/testing/ITER-YYYYMMDD-<序号>-<slug>-test-plan.md`
- 测试报告：`docs/testing/ITER-YYYYMMDD-<序号>-<slug>-test-report.md`
- 原始日志：`docs/testing/ITER-YYYYMMDD-<序号>-<slug>-raw/*.log`（或同前缀的日志文件）
- 测试完成后由 Leader 在迭代记录中引用测试报告摘要；QA 独立出具测试报告，不修改冻结 AC 或构建产物。
