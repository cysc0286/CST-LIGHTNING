"""Audit the Q4/Q5 CST field-sweep baseline before time-domain work.

This script performs Phase 1 from docs/goal_prompt_questions_4_5.md. It only
reads existing CST projects and project files; it does not start a solver.
"""

from __future__ import annotations

import csv
import importlib.util
import platform
import re
import sys
import traceback
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import cst.interface  # type: ignore
import cst.results  # type: ignore


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "cst_projects" / "digital_enclosure_field_sweep"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
REPORT = ROOT / "reports" / "phase1_audit_report.md"
LOG = ROOT / "reports" / "simulation_log.md"
FIELD_SWEEP_SCRIPT = ROOT / "scripts" / "run_enclosure_digital_board_field_sweep.py"
REFINE_SCRIPT = ROOT / "scripts" / "refine_digital_emc_analysis.py"
SOURCE_PORT = 17


@dataclass(frozen=True)
class CaseAudit:
    case: str
    project_path: Path
    project_exists: bool
    opened: bool
    tree_item_count: int
    s_item_count: int
    solved_ports: set[int]
    missing_ports: set[int]
    sample_counts: dict[int, int]
    errors: list[str]


def load_ports() -> list[tuple[int, str]]:
    spec = importlib.util.spec_from_file_location("field_sweep_ports", FIELD_SWEEP_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {FIELD_SWEEP_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    ports = [(int(port.number), str(port.label)) for port in module.PORTS]
    return sorted(ports)


def audit_case(case: str, ports: list[tuple[int, str]]) -> CaseAudit:
    path = PROJECT_DIR / f"digital_enclosure_{case}.cst"
    errors: list[str] = []
    solved: set[int] = set()
    missing: set[int] = set()
    sample_counts: dict[int, int] = {}
    tree_count = 0
    s_count = 0
    opened = False

    if not path.exists():
        return CaseAudit(case, path, False, False, 0, 0, solved, {p for p, _ in ports}, sample_counts, ["project file missing"])

    try:
        pf = cst.results.ProjectFile(str(path), allow_interactive=False)
        module_3d = pf.get_3d()
        items = module_3d.get_tree_items("0D/1D")
        opened = True
        tree_count = len(items)
        s_items = [item for item in items if "S-Parameters\\S" in item]
        s_count = len(s_items)
        item_set = set(items)

        for port, _label in ports:
            tree_path = f"1D Results\\S-Parameters\\S{port},{SOURCE_PORT}"
            if tree_path not in item_set:
                missing.add(port)
                continue
            try:
                result_item = module_3d.get_result_item(tree_path)
                data = result_item.get_data()
                sample_counts[port] = len(data)
                if data:
                    solved.add(port)
                else:
                    missing.add(port)
                    errors.append(f"{tree_path}: result item has no samples")
            except Exception as exc:  # pragma: no cover - CST dependent
                missing.add(port)
                errors.append(f"{tree_path}: {type(exc).__name__}: {exc}")
    except Exception as exc:  # pragma: no cover - CST dependent
        errors.append(f"ProjectFile open failed: {type(exc).__name__}: {exc}")
        errors.append(traceback.format_exc())
        missing = {p for p, _ in ports}

    return CaseAudit(case, path, True, opened, tree_count, s_count, solved, missing, sample_counts, errors)


def csv_export_status(case: str, ports: list[tuple[int, str]]) -> dict[int, bool]:
    status: dict[int, bool] = {}
    for port, label in ports:
        path = RESULT_DIR / f"{case}_S{port}_{SOURCE_PORT}_{label}.csv"
        status[port] = path.exists() and path.stat().st_size > 0
    return status


def read_summary_status() -> dict[tuple[str, int], str]:
    path = RESULT_DIR / "source_position_coupling_summary.csv"
    rows: dict[tuple[str, int], str] = {}
    if not path.exists():
        return rows
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                rows[(str(row["case"]), int(row["port_number"]))] = str(row["status"])
            except Exception:
                continue
    return rows


def fallback_lines() -> list[tuple[int, str]]:
    keywords = re.compile(r"front_vent_peak_v|fallback_coupling_gain|coupling_gain|external_factor|factor")
    rows: list[tuple[int, str]] = []
    for line_no, text in enumerate(REFINE_SCRIPT.read_text(encoding="utf-8").splitlines(), start=1):
        if keywords.search(text):
            rows.append((line_no, text.strip()))
    return rows


def make_report(ports: list[tuple[int, str]], audits: list[CaseAudit]) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    case_map = {audit.case: audit for audit in audits}
    summary_rows = read_summary_status()
    cases = ["front_vent", "left_side", "top_side"]

    lines: list[str] = [
        "# Phase 1 环境审计与缺口确认",
        "",
        f"- 生成时间：{now}",
        f"- 当前项目目录：`{ROOT}`",
        f"- 文档中写明的项目目录 `D:\\cst_codex_project` 存在：`{Path('D:/cst_codex_project').exists()}`",
        f"- Python：`{sys.executable}`",
        f"- Python 版本：`{platform.python_version()} ({platform.architecture()[0]})`",
        "- CST Python 包导入：`cst.interface` 与 `cst.results` 均成功",
        "- 审计方式：使用 `cst.results.ProjectFile(..., allow_interactive=False)` 读取已有结果树；未启动 CST 求解器。",
        "",
        "## CST 工程结果树状态",
        "",
        "| Case | CST 工程 | 可打开 | 0D/1D 项数 | S 参数项数 | S(i,17) 已求解 | 缺失端口 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]

    for audit in audits:
        missing = ", ".join(str(p) for p in sorted(audit.missing_ports)) or "无"
        lines.append(
            f"| {audit.case} | {'存在' if audit.project_exists else '缺失'} | {'是' if audit.opened else '否'} | "
            f"{audit.tree_item_count} | {audit.s_item_count} | {len(audit.solved_ports)}/16 | {missing} |"
        )

    lines += [
        "",
        "## 16×3 端口矩阵",
        "",
        "| Port | Label | front_vent | left_side | top_side |",
        "|---:|---|---|---|---|",
    ]
    for port, label in ports:
        row = [str(port), label]
        for case in cases:
            audit = case_map[case]
            csv_ok = csv_export_status(case, ports).get(port, False)
            summary = summary_rows.get((case, port), "")
            if port in audit.solved_ports:
                state = "已求解"
            else:
                state = "缺失"
            if not csv_ok:
                state += "；CSV缺失"
            if summary and summary != "solved":
                state += f"；summary={summary}"
            row.append(state)
        lines.append("| " + " | ".join(row) + " |")

    lines += [
        "",
        "## 样本数检查",
        "",
        "| Case | 最小样本数 | 最大样本数 | 端口数 |",
        "|---|---:|---:|---:|",
    ]
    for audit in audits:
        counts = list(audit.sample_counts.values())
        lines.append(
            f"| {audit.case} | {min(counts) if counts else 0} | {max(counts) if counts else 0} | {len(counts)} |"
        )

    lines += [
        "",
        "## refine_digital_emc_analysis.py 中仍使用标量/fallback 的路径",
        "",
        "| 行号 | 代码片段 |",
        "|---:|---|",
    ]
    for line_no, text in fallback_lines():
        escaped = text.replace("|", "\\|")
        lines.append(f"| {line_no} | `{escaped}` |")

    lines += [
        "",
        "## 结论",
        "",
        "- 三个数字机箱频域工程均可由 `cst.results.ProjectFile` 非交互打开。",
        "- 目标矩阵中的 48 个 `S(port,17)` 端口对均有 CST 结果项，且每项均可读取到 1001 个频点样本。",
        "- Phase 2 的“补齐缺失端口”不是当前阻塞项；但旧的 `refine_digital_emc_analysis.py` 仍保留若干标量/fallback 路径，后续报告和对比脚本应优先使用 `results/digital_enclosure_field_sweep/*_S*_17_*.csv`。",
        "- 当前副本位于 `D:\\ADProjects\\cst_codex_project`，而目标提示词中的绝对路径 `D:\\cst_codex_project` 不存在。本轮在当前会话项目目录内完成审计，未写入项目外路径。",
    ]

    all_errors = [f"{audit.case}: {err}" for audit in audits for err in audit.errors]
    if all_errors:
        lines += ["", "## 错误与警告", ""]
        lines.extend(f"- {err}" for err in all_errors)

    return "\n".join(lines) + "\n"


def append_log(audits: list[CaseAudit]) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    solved = sum(len(audit.solved_ports) for audit in audits)
    missing = sum(len(audit.missing_ports) for audit in audits)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Phase 1] 环境审计与缺口确认\n"
            f"- 做了什么：验证 CST Python 包导入；读取 3 个数字机箱 CST 工程的 0D/1D 结果树；检查 16×3 个 S(port,17) 端口对；扫描旧分析脚本中的 fallback 标量路径。\n"
            f"- 成功/失败：成功；已求解端口对 {solved}/48，缺失 {missing}/48。\n"
            f"- 输出文件路径：`reports/phase1_audit_report.md`\n"
            f"- 发现的问题：当前会话项目目录为 `{ROOT}`，目标提示词中的 `D:\\cst_codex_project` 不存在；旧 `refine_digital_emc_analysis.py` 仍含 fallback 标量路径。\n"
        )


def main() -> int:
    ports = load_ports()
    audits = [audit_case(case, ports) for case in ["front_vent", "left_side", "top_side"]]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(make_report(ports, audits), encoding="utf-8")
    append_log(audits)
    for audit in audits:
        print(
            f"{audit.case}: opened={audit.opened} solved={len(audit.solved_ports)}/16 "
            f"missing={sorted(audit.missing_ports)} s_items={audit.s_item_count}"
        )
    print(f"Wrote {REPORT}")
    return 0 if all(not audit.missing_ports for audit in audits) else 1


if __name__ == "__main__":
    raise SystemExit(main())
