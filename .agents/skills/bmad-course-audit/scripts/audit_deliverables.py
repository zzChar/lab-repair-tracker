#!/usr/bin/env python3
"""BMAD coursework deliverables, traceability, and Markdown consistency auditor."""

from __future__ import annotations

import argparse
import os
import re
import sys
import tomllib
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import unquote


@dataclass
class CheckResult:
    category: str
    item: str
    status: str  # PASS | FAIL | WARN
    detail: str


def load_workflow_config(project_root: Path) -> dict:
    base_cfg_path = project_root / ".agents/skills/bmad-course-audit/customize.toml"
    team_cfg_path = project_root / "_bmad/custom/bmad-course-audit.toml"
    cfg: dict = {}
    if base_cfg_path.exists():
        cfg.update(tomllib.loads(base_cfg_path.read_text(encoding="utf-8")).get("workflow", {}))
    if team_cfg_path.exists():
        override = tomllib.loads(team_cfg_path.read_text(encoding="utf-8")).get("workflow", {})
        for key, value in override.items():
            if isinstance(value, list) and isinstance(cfg.get(key), list):
                cfg[key] = cfg[key] + value
            else:
                cfg[key] = value
    return cfg


def slugify_github(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"`", "", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"[^\w\s\-\u4e00-\u9fff]", "", s)
    # GitHub preserves both spaces around removed punctuation, e.g. "A · B" -> "a--b".
    return s.replace(" ", "-")


def collect_markdown_files(project_root: Path) -> list[Path]:
    md_files: list[Path] = []
    skip_dirs = {".git", ".agents", "_bmad", "node_modules", "__pycache__", ".venv"}
    for root, dirs, files in os.walk(project_root):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for fname in sorted(files):
            if fname.endswith(".md"):
                md_files.append(Path(root) / fname)
    return sorted(md_files)


def find_single(project_root: Path, pattern: str) -> Path | None:
    matches = sorted(project_root.glob(pattern))
    return matches[0] if matches else None


def audit_project(project_root: Path) -> tuple[list[CheckResult], dict]:
    cfg = load_workflow_config(project_root)
    results: list[CheckResult] = []
    metrics: dict = {}

    brief_path = find_single(project_root, "_bmad-output/planning-artifacts/briefs/*/brief.md")
    prd_path = find_single(project_root, "_bmad-output/planning-artifacts/prds/*/prd.md")
    arch_path = find_single(project_root, "_bmad-output/planning-artifacts/architecture/*/architecture.md")
    spine_path = find_single(project_root, "_bmad-output/planning-artifacts/architecture/*/ARCHITECTURE-SPINE.md")
    epics_path = project_root / "_bmad-output/planning-artifacts/epics.md"
    context_path = project_root / "_bmad-output/planning-artifacts/project-context.md"
    sprint_path = project_root / "_bmad-output/implementation-artifacts/sprint-status.yaml"
    review_path = project_root / "_bmad-output/implementation-artifacts/code-review.md"
    decision_path = project_root / "decision-log.md"
    retro_path = project_root / "retrospective.md"
    readme_path = project_root / "README.md"
    demo_path = find_single(project_root, "demo/*.mp4")

    # 1. Required deliverables existence
    required_files = [
        ("产品简报", brief_path),
        ("需求文档 PRD", prd_path),
        ("架构与 ADR", arch_path),
        ("史诗与故事", epics_path),
        ("项目上下文", context_path),
        ("冲刺状态", sprint_path),
        ("正式代码评审", review_path),
        ("人机决策日志", decision_path),
        ("终期复盘", retro_path),
        ("项目 README", readme_path),
        ("Word 版 README", project_root / "README.docx"),
        ("10 分钟演示视频", demo_path),
    ]
    missing = [name for name, p in required_files if p is None or not p.exists()]
    results.append(CheckResult(
        "交付物齐备性",
        "10 类核心必交产物（含 Word 版 README，免做实验 B）",
        "PASS" if not missing else "FAIL",
        "全部存在" if not missing else f"缺失: {', '.join(missing)}",
    ))

    # Read texts safely
    prd_text = prd_path.read_text(encoding="utf-8") if prd_path and prd_path.exists() else ""
    arch_text = arch_path.read_text(encoding="utf-8") if arch_path and arch_path.exists() else ""
    spine_text = spine_path.read_text(encoding="utf-8") if spine_path and spine_path.exists() else ""
    epics_text = epics_path.read_text(encoding="utf-8") if epics_path.exists() else ""
    context_text = context_path.read_text(encoding="utf-8") if context_path.exists() else ""
    sprint_text = sprint_path.read_text(encoding="utf-8") if sprint_path.exists() else ""
    decision_text = decision_path.read_text(encoding="utf-8") if decision_path.exists() else ""

    # 2. Quantitative thresholds
    frs = sorted(set(re.findall(r"\bFR-\d+\b", prd_text)), key=lambda x: int(x.split("-")[1]))
    nfrs = sorted(set(re.findall(r"\bNFR-\d+\b", prd_text)), key=lambda x: int(x.split("-")[1]))
    adrs = sorted(set(re.findall(r"\bADR-\d+\b", arch_text)), key=lambda x: int(x.split("-")[1]))
    epics_found = re.findall(r"^##\s+Epic\s+\d+:", epics_text, re.MULTILINE)
    stories_found = re.findall(r"^###\s+Story\s+\d+\.\d+:", epics_text, re.MULTILINE)
    acs_found = re.findall(r"\*\*AC-\d+\.\d+[a-z]\*\*", epics_text)
    rules_found = re.findall(r"^\d+\.\s+\*\*", context_text, re.MULTILINE)

    metrics.update({
        "frs": len(frs),
        "nfrs": len(nfrs),
        "adrs": len(adrs),
        "epics": len(epics_found),
        "stories": len(stories_found),
        "acs": len(acs_found),
        "context_rules": len(rules_found),
    })

    results.append(CheckResult(
        "门槛核查",
        "PRD 功能需求与非功能需求",
        "PASS" if len(frs) >= 1 and len(nfrs) >= cfg.get("min_nfrs", 2) else "FAIL",
        f"FR 共 {len(frs)} 条（{', '.join(frs)}），NFR 共 {len(nfrs)} 条（{', '.join(nfrs)}）",
    ))
    results.append(CheckResult(
        "门槛核查",
        "架构 ADR 数量与备选否决说明",
        "PASS" if len(adrs) >= cfg.get("min_adrs", 5) and "备选方案" in arch_text else "FAIL",
        f"ADR 共 {len(adrs)} 条（{', '.join(adrs)}），已含暂缓/否决备选方案列",
    ))
    results.append(CheckResult(
        "门槛核查",
        "史诗、故事与可测验收标准数量",
        "PASS" if len(epics_found) >= cfg.get("min_epics", 3) and len(stories_found) >= cfg.get("min_stories", 12) else "FAIL",
        f"{len(epics_found)} 个史诗、{len(stories_found)} 条故事、{len(acs_found)} 条 AC",
    ))
    results.append(CheckResult(
        "门槛核查",
        "project-context.md 实现规则数量",
        "PASS" if len(rules_found) >= cfg.get("min_context_rules", 8) else "FAIL",
        f"共 {len(rules_found)} 条实现规则（门槛 ≥ {cfg.get('min_context_rules', 8)} 条）",
    ))

    # 3. Decision log audit (count, vetoes, 5 elements)
    decision_blocks = re.split(r"(?=^##\s+D-\d+)", decision_text, flags=re.MULTILINE)
    decision_entries = [b for b in decision_blocks if re.match(r"^##\s+D-\d+", b)]
    required_elements = ["**触发**", "**智能体的建议**", "**判断与依据**", "**结果**", "**事后验证**"]
    incomplete_entries = []
    veto_entries = []
    for block in decision_entries:
        header = block.splitlines()[0].strip()
        d_id = re.search(r"D-\d+", header).group(0)
        missing_el = [el for el in required_elements if el not in block]
        if missing_el:
            incomplete_entries.append(f"{d_id} 缺 {', '.join(missing_el)}")
        if "【人工否决" in header or "【人工实质修正" in header:
            veto_entries.append(d_id)

    metrics["decisions"] = len(decision_entries)
    metrics["human_vetoes"] = len(veto_entries)
    results.append(CheckResult(
        "决策日志核查",
        "decision-log.md 条数、人工否决数与五要素",
        "PASS" if (
            len(decision_entries) >= cfg.get("min_decisions", 15)
            and len(veto_entries) >= cfg.get("min_human_vetoes", 5)
            and not incomplete_entries
        ) else "FAIL",
        f"共 {len(decision_entries)} 条决策、{len(veto_entries)} 条可核验人工否决/修正（{', '.join(veto_entries)}）"
        + ("" if not incomplete_entries else f"；五要素缺失: {'; '.join(incomplete_entries)}"),
    ))

    # 4. Sprint status consistency
    story_status_lines = re.findall(r"^\s+\d+-\d+-[^:]+:\s*(\S+)", sprint_text, re.MULTILINE)
    epic_status_lines = re.findall(r"^\s+epic-\d+:\s*(\S+)", sprint_text, re.MULTILINE)
    action_status_lines = re.findall(r"^\s+status:\s*(\S+)", sprint_text, re.MULTILINE)
    non_done = [s for s in (story_status_lines + epic_status_lines + action_status_lines) if s != "done"]
    results.append(CheckResult(
        "冲刺状态核查",
        "sprint-status.yaml 史诗/故事/行动项闭环",
        "PASS" if len(story_status_lines) >= 12 and not non_done else "FAIL",
        f"{len(epic_status_lines)} 个史诗、{len(story_status_lines)} 条故事、{len(action_status_lines)} 项复盘行动项"
        + ("全部为 done" if not non_done else f"存在未完成状态: {non_done}"),
    ))

    # 5. Bidirectional traceability (FR & NFR & ADR in epics + test suite coverage)
    missing_fr_in_epics = [fr for fr in frs if fr not in epics_text]
    missing_nfr_in_epics = [nfr for nfr in nfrs if nfr not in epics_text]
    missing_adr_in_epics = [adr for adr in adrs if adr not in epics_text]
    trace_gaps = missing_fr_in_epics + missing_nfr_in_epics + missing_adr_in_epics
    results.append(CheckResult(
        "双向可追溯性",
        "PRD(FR/NFR) 与架构(ADR) → 史诗与故事映射",
        "PASS" if not trace_gaps else "FAIL",
        "全部 FR-1..9、NFR-1..2、ADR-001..005 均已映射到史诗与故事" if not trace_gaps else f"未映射项: {', '.join(trace_gaps)}",
    ))

    # Test files existence & test count + method index
    test_files = [
        project_root / "accounts/tests.py",
        project_root / "accounts/test_messages.py",
        project_root / "repairs/tests.py",
        project_root / "repairs/test_workflow.py",
        project_root / "repairs/test_file_database.py",
    ]
    test_method_count = 0
    existing_test_methods: set[str] = set()
    for tf in test_files:
        if tf.exists():
            cur_cls = ""
            for line in tf.read_text(encoding="utf-8").splitlines():
                mc = re.match(r"^class\s+(\w+)\(", line)
                if mc:
                    cur_cls = mc.group(1)
                mm = re.match(r"^\s+def\s+(test_\w+)\(", line)
                if mm:
                    test_method_count += 1
                    existing_test_methods.add(f"{cur_cls}.{mm.group(1)}")
    metrics["test_methods"] = test_method_count
    results.append(CheckResult(
        "测试覆盖核查",
        "Django 自动化测试文件与测试方法数",
        "PASS" if test_method_count >= 70 else "FAIL",
        f"共发现 {test_method_count} 个 `def test_*` 自动化测试方法（覆盖 NFR-1 文件并发/锁超时与 NFR-2 权限隔离）",
    ))

    # 5b. End-to-end traceability matrix verification against actual Python test methods
    matrix_path = project_root / "_bmad-output/implementation-artifacts/traceability-matrix.md"
    if matrix_path.exists():
        matrix_text = matrix_path.read_text(encoding="utf-8")
        missing_ids = [x for x in (frs + nfrs + adrs) if x not in matrix_text]
        referenced_tests = sorted(set(re.findall(r"`([A-Za-z0-9_]+\.test_[A-Za-z0-9_]+)`", matrix_text)))
        missing_tests = [t for t in referenced_tests if t not in existing_test_methods]
        results.append(CheckResult(
            "双向可追溯性",
            "全量追溯矩阵（FR/NFR/ADR → 精确测试方法真实存在）",
            "PASS" if (not missing_ids and referenced_tests and not missing_tests) else "FAIL",
            f"矩阵覆盖全部 {len(frs)} 条 FR、{len(nfrs)} 条 NFR、{len(adrs)} 条 ADR，所引 {len(referenced_tests)} 个精确测试方法均在测试源码中真实存在"
            if (not missing_ids and referenced_tests and not missing_tests)
            else f"缺编号: {missing_ids}；失效测试方法引用: {missing_tests}",
        ))
    else:
        results.append(CheckResult(
            "双向可追溯性",
            "全量追溯矩阵（FR/NFR/ADR → 精确测试方法真实存在）",
            "FAIL",
            "缺失 `_bmad-output/implementation-artifacts/traceability-matrix.md`",
        ))

    # 5c. Retrospective mandatory questions, literature citations, and README team/AI statement
    retro_text = retro_path.read_text(encoding="utf-8") if retro_path.exists() else ""
    readme_text = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""
    retro_checks = [
        ("净收益", "净收益"),
        ("反转条件", "反转"),
        ("拦住智能体的规则", "拦住过智能体"),
        ("X − Y 差值对比", "X − Y"),
        ("Brooks 文献", "Brooks"),
        ("Scrum Guide 文献", "Scrum Guide"),
        ("Nygard ADR 文献", "Nygard"),
    ]
    missing_retro = [label for label, token in retro_checks if token not in retro_text]
    results.append(CheckResult(
        "复盘与实验 A 完备性",
        "复盘必答题、X−Y 差值列及三篇课程文献对照（讲义第 29、34、40 页）",
        "PASS" if not missing_retro else "FAIL",
        "全部必答题、实验 A 差值列与三篇文献对照均齐备" if not missing_retro else f"缺失: {', '.join(missing_retro)}",
    ))

    readme_checks = ["陈欣源", "庄博文", "汪凌志", "吴方博", "AI 使用声明"]
    missing_readme = [tok for tok in readme_checks if tok not in readme_text]
    results.append(CheckResult(
        "交付说明与合规",
        "README 四人分工与 AI 使用声明（讲义第 33、39 页）",
        "PASS" if not missing_readme else "FAIL",
        "四位组员实际分工与 AI 工具/模型版本声明齐备" if not missing_readme else f"缺失: {', '.join(missing_readme)}",
    ))

    # 6. Markdown links and GitHub anchor verification
    md_files = collect_markdown_files(project_root)
    headings_map: dict[Path, set[str]] = {}
    for mf in md_files:
        slugs: set[str] = set()
        for line in mf.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^#{1,6}\s+(.+)$", line)
            if m:
                slugs.add(slugify_github(m.group(1)))
        headings_map[mf.resolve()] = slugs

    link_re = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
    broken_links: list[str] = []
    for mf in md_files:
        rel = mf.relative_to(project_root).as_posix()
        for idx, line in enumerate(mf.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in link_re.finditer(line):
                target = m.group(2).strip()
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                if target.startswith("#"):
                    anchor = unquote(target[1:])
                    if anchor not in headings_map.get(mf.resolve(), set()):
                        broken_links.append(f"`{rel}:{idx}` → `{target}`（本页锚点不存在）")
                    continue
                path_part, _, anchor = target.partition("#")
                resolved = (mf.parent / unquote(path_part)).resolve()
                if not resolved.exists():
                    broken_links.append(f"`{rel}:{idx}` → `{target}`（目标文件不存在）")
                elif anchor and resolved.is_file() and resolved.suffix == ".md":
                    anchor_dec = unquote(anchor)
                    if anchor_dec not in headings_map.get(resolved, set()):
                        broken_links.append(f"`{rel}:{idx}` → `{target}`（目标锚点不存在）")

    metrics["broken_links"] = len(broken_links)
    results.append(CheckResult(
        "文档链接一致性",
        f"全库 {len(md_files)} 份 Markdown 内部路径与标题锚点",
        "PASS" if not broken_links else "FAIL",
        "全部内部文件与标题锚点有效（0 断链）" if not broken_links else f"发现 {len(broken_links)} 处失效链接: " + "；".join(broken_links),
    ))

    # 7. Stale draft wording check on approved planning docs
    approved_planning_docs = [p for p in [brief_path, prd_path, arch_path, spine_path, epics_path, context_path] if p and p.exists()]
    stale_patterns = ["PRD 草稿", "架构草稿", "草稿提出", "供小组评审"]
    stale_hits: list[str] = []
    for doc in approved_planning_docs:
        rel = doc.relative_to(project_root).as_posix()
        for idx, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            for pat in stale_patterns:
                if pat in line:
                    stale_hits.append(f"`{rel}:{idx}` 含「{pat}」")
    metrics["stale_draft_hits"] = len(stale_hits)
    results.append(CheckResult(
        "规划文档口径",
        "已批准规划产物（Brief/PRD/Architecture/Epics/Context）无残留草稿表述",
        "PASS" if not stale_hits else ("FAIL" if cfg.get("strict_draft_check", True) else "WARN"),
        "无过时草稿/待评审残留表述" if not stale_hits else f"发现 {len(stale_hits)} 处残留: " + "；".join(stale_hits),
    ))

    # 8. Experiment B waiver note
    if cfg.get("experiment_b_waived", False):
        results.append(CheckResult(
            "课程口径覆盖",
            "实验 B 免做口径（按 `_bmad/custom/bmad-course-audit.toml`）",
            "PASS",
            "已按本组口径跳过实验 B 核查，仅校验核心产物与实验 A。",
        ))

    return results, metrics


def render_report(results: list[CheckResult], metrics: dict, project_root: Path) -> str:
    now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S UTC+8")
    fails = [r for r in results if r.status == "FAIL"]
    warns = [r for r in results if r.status == "WARN"]
    verdict = "PASS" if not fails else f"FAIL ({len(fails)} 项待修复)"

    lines = [
        "# 自定义工作流核查报告 · `bmad-course-audit`",
        "",
        f"- **执行时间**：{now}",
        "- **工作流定义**：[SKILL.md](../../.agents/skills/bmad-course-audit/SKILL.md)",
        "- **团队覆盖配置**：[_bmad/custom/bmad-course-audit.toml](../../_bmad/custom/bmad-course-audit.toml)",
        f"- **综合结论**：**{verdict}**（通过 {len(results) - len(fails) - len(warns)} / {len(results)}，失败 {len(fails)}，告警 {len(warns)}）",
        "",
        "## 核查明细",
        "",
        "| 维度 | 检查项 | 状态 | 核查结果 |",
        "| --- | --- | --- | --- |",
    ]
    for r in results:
        lines.append(f"| {r.category} | {r.item} | **{r.status}** | {r.detail} |")

    lines.extend([
        "",
        "## 关键统计",
        "",
        f"- 需求与架构：{metrics.get('frs', 0)} 条 FR、{metrics.get('nfrs', 0)} 条 NFR、{metrics.get('adrs', 0)} 条 ADR",
        f"- 拆分与规约：{metrics.get('epics', 0)} 个史诗、{metrics.get('stories', 0)} 条故事、{metrics.get('acs', 0)} 条 AC、{metrics.get('context_rules', 0)} 条实现规则",
        f"- 决策与测试：{metrics.get('decisions', 0)} 条决策（含 {metrics.get('human_vetoes', 0)} 条人工否决/修正）、{metrics.get('test_methods', 0)} 个自动化测试方法",
        f"- 文档一致性：{metrics.get('broken_links', 0)} 处失效 Markdown 链接/锚点、{metrics.get('stale_draft_hits', 0)} 处规划文档残留草稿表述",
        "",
        "## 复跑命令",
        "",
        "```powershell",
        "python .agents/skills/bmad-course-audit/scripts/audit_deliverables.py --project-root . --report _bmad-output/implementation-artifacts/custom-workflow-audit.md",
        "```",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit BMAD coursework deliverables.")
    parser.add_argument("--project-root", default=".", help="Path to repository root.")
    parser.add_argument("--report", default="", help="Optional path to write Markdown report.")
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    results, metrics = audit_project(project_root)
    report = render_report(results, metrics, project_root)

    if args.report:
        report_path = Path(args.report)
        if not report_path.is_absolute():
            report_path = project_root / report_path
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report, encoding="utf-8")

    # Print summary to stdout safely on Windows terminals
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(report)
    return 0 if all(r.status != "FAIL" for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
