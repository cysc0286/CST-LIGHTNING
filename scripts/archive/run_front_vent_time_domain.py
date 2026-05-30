"""Prepare and optionally run the front_vent CST transient solve.

The script creates a separate CST project under cst_projects/td_transient so
the solved frequency-domain baseline is not overwritten. It can also export
time-domain voltage-like 1D results after a successful solver run.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import sys
import traceback
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import cst.interface  # type: ignore
import cst.results  # type: ignore


ROOT = Path(__file__).resolve().parents[1]
SOURCE_PROJECT = ROOT / "cst_projects" / "digital_enclosure_field_sweep" / "digital_enclosure_front_vent.cst"
TD_PROJECT_DIR = ROOT / "cst_projects" / "td_transient"
TD_PROJECT = TD_PROJECT_DIR / "digital_enclosure_front_vent_td.cst"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "td_waveforms"
REPORT = ROOT / "reports" / "phase3_time_domain_front_vent.md"
LOG = ROOT / "reports" / "simulation_log.md"
FIELD_SWEEP_SCRIPT = ROOT / "scripts" / "run_enclosure_digital_board_field_sweep.py"
SOURCE_PORT = 17


@dataclass(frozen=True)
class PortDef:
    number: int
    label: str


def load_ports() -> list[PortDef]:
    spec = importlib.util.spec_from_file_location("field_sweep_ports", FIELD_SWEEP_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {FIELD_SWEEP_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return sorted((PortDef(int(port.number), str(port.label)) for port in module.PORTS), key=lambda item: item.number)


def connect_or_new() -> cst.interface.DesignEnvironment:
    try:
        return cst.interface.DesignEnvironment.connect_to_any()
    except Exception:
        pass
    try:
        return cst.interface.DesignEnvironment.new(options=["--m"])
    except Exception:
        return cst.interface.DesignEnvironment.new()


def time_signal_history() -> str:
    return "\n".join(
        [
            'MakeSureParameterExists "td_t_total_us", "50"',
            'SetParameterDescription "td_t_total_us", "time-domain lightning waveform length in microseconds"',
            'MakeSureParameterExists "td_t_rise_us", "1"',
            'SetParameterDescription "td_t_rise_us", "double exponential rise time in microseconds"',
            'MakeSureParameterExists "td_t_fall_us", "20"',
            'SetParameterDescription "td_t_fall_us", "double exponential fall time in microseconds"',
            'MakeSureParameterExists "td_peak_current_a", "30000"',
            'SetParameterDescription "td_peak_current_a", "nominal lightning peak current in amperes"',
            'MakeSureParameterExists "td_front_factor", "1.04"',
            'SetParameterDescription "td_front_factor", "front correction factor from midterm report"',
            "With TimeSignal",
            "     .Reset",
            '     .Name "double-exponential-lightning"',
            '     .SignalType "Double exponential"',
            '     .ProblemType "High Frequency"',
            '     .Ttotal    "td_t_total_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Trise     "td_t_rise_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Tfall     "td_t_fall_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Amplitude "td_front_factor * td_peak_current_a"',
            "     .Create",
            "End With",
            "With TimeSignal",
            '     .ExcitationSignalAsReference "double-exponential-lightning", "High Frequency"',
            "End With",
        ]
    )


def solver_history() -> str:
    return "\n".join(
        [
            'ChangeSolverType "HF Time Domain"',
            "With Solver",
            '     .SteadyStateDurationType "Time"',
            '     .SteadyStateDurationTime "td_t_total_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .SteadyStateLimit "No Check"',
            f'     .StimulationPort "{SOURCE_PORT}"',
            '     .StimulationMode "1"',
            '     .StoreTDResultsInCache "False"',
            '     .RunDiscretizerOnly "False"',
            "End With",
            'Solver.FrequencyRange "0.0", "1.0 / td_t_rise_us * 1e6 * Units.GetFrequencySIToUnit()"',
        ]
    )


def open_prepare_project(run_solver: bool) -> tuple[bool, str]:
    if not SOURCE_PROJECT.exists():
        return False, f"source project missing: {SOURCE_PROJECT}"
    TD_PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    project = None
    prepared = False
    try:
        env = connect_or_new()
        project = env.open_project(str(SOURCE_PROJECT))
        project.save(str(TD_PROJECT), include_results=False, allow_overwrite=True)
        project.model3d.add_to_history("Python: define double exponential lightning time signal", time_signal_history())
        project.model3d.add_to_history("Python: switch to HF time domain transient solver", solver_history())
        project.save(str(TD_PROJECT), include_results=False, allow_overwrite=True)
        prepared = True
        if run_solver:
            project.model3d.run_solver()
            project.save(str(TD_PROJECT), include_results=True, allow_overwrite=True)
        return True, "solver completed" if run_solver else "prepared without solver run"
    except Exception as exc:  # pragma: no cover - CST dependent
        return prepared, f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}"
    finally:
        if project is not None:
            try:
                project.close()
            except Exception:
                pass


def find_td_items(items: list[str]) -> list[str]:
    pattern = re.compile(r"(voltage|volt|port|signal|excitation)", re.IGNORECASE)
    return [item for item in items if pattern.search(item) and "S-Parameters" not in item]


def write_waveform(path: Path, data: list[tuple[float, complex | float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["time_us", "voltage_v"])
        for x, y in data:
            value = y.real if isinstance(y, complex) else y
            writer.writerow([float(x), float(value)])


def export_td_waveforms(ports: list[PortDef]) -> tuple[list[str], list[str]]:
    exported: list[str] = []
    warnings: list[str] = []
    if not TD_PROJECT.exists():
        return exported, [f"time-domain project missing: {TD_PROJECT}"]

    try:
        pf = cst.results.ProjectFile(str(TD_PROJECT), allow_interactive=False)
        module_3d = pf.get_3d()
        items = module_3d.get_tree_items("0D/1D")
        candidates = find_td_items(items)
        RESULT_DIR.mkdir(parents=True, exist_ok=True)
        (RESULT_DIR / "td_tree_items.txt").write_text("\n".join(items) + "\n", encoding="utf-8")
        (RESULT_DIR / "td_candidate_items.txt").write_text("\n".join(candidates) + "\n", encoding="utf-8")

        for port in ports:
            port_regex = re.compile(rf"(^|[^0-9]){port.number}([^0-9]|$)|{re.escape(port.label)}", re.IGNORECASE)
            matches = [item for item in candidates if port_regex.search(item)]
            if not matches:
                warnings.append(f"Port {port.number} {port.label}: no matching time-domain 1D result item")
                continue
            item_path = matches[0]
            try:
                result = module_3d.get_result_item(item_path)
                data = result.get_data()
                if not data:
                    warnings.append(f"Port {port.number} {port.label}: {item_path} has no samples")
                    continue
                out = RESULT_DIR / f"front_vent_port{port.number:02d}_{port.label}_v_t.csv"
                write_waveform(out, data)
                exported.append(str(out.relative_to(ROOT)))
            except Exception as exc:
                warnings.append(f"Port {port.number} {port.label}: cannot export {item_path}: {type(exc).__name__}: {exc}")
    except Exception as exc:  # pragma: no cover - CST dependent
        warnings.append(f"ProjectFile read failed: {type(exc).__name__}: {exc}")
        warnings.append(traceback.format_exc())
    return exported, warnings


def write_report(prepared: bool, status: str, exported: list[str], warnings: list[str], run_solver: bool) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Phase 3 front_vent CST 时域瞬态仿真",
        "",
        f"- 生成时间：{now}",
        f"- 源频域工程：`{SOURCE_PROJECT}`",
        f"- 时域工程副本：`{TD_PROJECT}`",
        f"- 是否请求求解器：`{run_solver}`",
        f"- 准备状态：`{prepared}`",
        f"- 状态信息：`{status.strip()}`",
        "",
        "## 已设置的关键项",
        "",
        "- `TimeSignal`：`double-exponential-lightning`，Double exponential，高频参考信号。",
        "- 参数：`td_t_rise_us=1`，`td_t_fall_us=20`，`td_t_total_us=50`，`td_front_factor=1.04`，`td_peak_current_a=30000`。",
        "- 求解器：`ChangeSolverType \"HF Time Domain\"`，`Solver.StimulationPort \"17\"`，`Solver.StimulationMode \"1\"`。",
        "",
        "## 导出的时域波形",
        "",
    ]
    if exported:
        lines.extend(f"- `{path}`" for path in exported)
    else:
        lines.append("- 未导出完整端口 V(t) CSV。")
    if warnings:
        lines += ["", "## 警告/错误", ""]
        lines.extend(f"- {warning}" for warning in warnings)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def append_log(prepared: bool, status: str, exported: list[str], warnings: list[str], run_solver: bool) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Phase 3] front_vent 时域瞬态准备与导出\n"
            f"- 做了什么：创建/更新 `{TD_PROJECT.relative_to(ROOT)}`；写入 Double Exponential 时域激励和 HF Time Domain 求解器设置；尝试导出端口时域波形。\n"
            f"- 成功/失败：prepared={prepared}，run_solver={run_solver}，exported_waveforms={len(exported)}。\n"
            f"- 输出文件路径：`reports/phase3_time_domain_front_vent.md`，`results/digital_enclosure_field_sweep/td_waveforms/`\n"
            f"- 发现的问题：{status.strip()}；warnings={len(warnings)}。\n"
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-solver", action="store_true", help="Run the CST transient solver after preparing the project.")
    parser.add_argument("--export-only", action="store_true", help="Do not modify the CST project; only export existing TD results.")
    args = parser.parse_args()

    ports = load_ports()
    if args.export_only:
        prepared, status = True, "export-only mode"
    else:
        prepared, status = open_prepare_project(run_solver=args.run_solver)
    exported, warnings = export_td_waveforms(ports)
    write_report(prepared, status, exported, warnings, run_solver=args.run_solver)
    append_log(prepared, status, exported, warnings, run_solver=args.run_solver)
    print(f"prepared={prepared} status={status.strip()}")
    print(f"exported={len(exported)} warnings={len(warnings)}")
    for warning in warnings[:10]:
        print(f"warning: {warning}")
    return 0 if prepared and (not args.run_solver or len(exported) == len(ports)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
