---
name: bmad-course-audit
description: Audits BMAD coursework deliverables for bidirectional FR/NFR/ADR/Story/Test traceability, rubric thresholds, sprint status consistency, broken Markdown links/anchors, and residual draft wording.
---

# BMad Course Audit (`bmad-course-audit`)

面向「实验室报修跟踪」课程项目的自定义 BMAD v6 工作流（基于 `bmb` 自定义工作流/技能规范与 `_bmad/custom/` 覆盖机制），在终期交付前一键核查 10 份必交产物（不含免做的实验 B）的结构完整性、双向可追溯性与文档一致性。

## 动机

在多智能体分阶段交付与多人并行收尾后，人工逐文件核对以下四类隐性问题极易遗漏：
1. **双向追溯断链**：`FR-1..9`、`NFR-1..2`、`ADR-001..005` 是否完整贯通 PRD → 架构 → 史诗/故事 → 自动化测试。
2. **文档与状态漂移**：章节重命名后残留的 Markdown 锚点死链（如 `#剩余风险`）、已批准规划文档中残留的「草稿 / 供小组评审」表述。
3. **评分硬性门槛核验**：史诗/故事数量、`project-context.md` 规则条数、`decision-log.md` 条数与人工否决数及五要素、`sprint-status.yaml` 全量 `done` 状态。
4. **交付物就绪检查**：必交产物与测试输出归档是否齐备。

## 工作流步骤

### Step 1 · 加载配置与自定义覆盖

读取 `{project-root}/_bmad/config.toml` 及团队覆盖 `{project-root}/_bmad/custom/bmad-course-audit.toml`（可经 `_bmad/scripts/resolve_customization.py` 合并默认 `customize.toml`）。

### Step 2 · 执行自动化核查脚本

在项目根目录运行：

```powershell
python .agents/skills/bmad-course-audit/scripts/audit_deliverables.py --project-root . --report _bmad-output/implementation-artifacts/custom-workflow-audit.md
```

### Step 3 · 审查发现并闭环修复

- 若退出码为 `1`，逐条核对报告中的 `FAIL` 项（断链、草稿口径残留、追溯缺失或门槛未达标），修复后重新运行 Step 2 直至全部 `PASS`（退出码 `0`）。
- 若存在 `WARN` 项（如仍待组员补证的课堂里程碑记录），在复盘与 README 中如实标明边界，不伪造过程记录。

### Step 4 · 归档报告

将最终通过的报告归档至 `_bmad-output/implementation-artifacts/custom-workflow-audit.md`，并同步更新 `retrospective.md` 与 `README.md`。
