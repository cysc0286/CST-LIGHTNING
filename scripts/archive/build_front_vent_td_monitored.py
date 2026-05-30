"""Build and run a monitored coarse TD front_vent model.

This is a Phase 3 diagnostic model. It rebuilds the front_vent geometry from
the existing field-sweep script, but creates wider monitored face ports so CST
can produce voltage/current monitor data in a coarse TLM transient run.
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from datetime import datetime
from pathlib import Path

import cst.interface  # type: ignore


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_pycubed_digital_modules as digital_board
import run_enclosure_digital_board_field_sweep as field_sweep


CONFIG = ROOT / "config" / "pycubed_digital_modules.json"
PROJECT_DIR = ROOT / "cst_projects" / "td_transient"
PROJECT = PROJECT_DIR / "digital_enclosure_front_vent_td_monitored.cst"
REPORT = ROOT / "reports" / "phase3_time_domain_front_vent_monitored.md"
LOG = ROOT / "reports" / "simulation_log.md"
SOURCE_PORT = field_sweep.SOURCE_PORT


def q(value: str | float | int) -> str:
    return f'"{value}"'


def block(name: str, body: list[str]) -> str:
    return "\n".join(["With " + name, *["    " + line for line in body], "End With"])


def load_params() -> dict:
    params = json.loads(CONFIG.read_text(encoding="utf-8"))
    effective_cu = params.get("emc_geometry", {}).get("effective_copper_thickness_mm")
    if effective_cu:
        params = json.loads(json.dumps(params))
        params["board"]["copper_thickness_mm"] = float(effective_cu)
    return params


def monitored_face_port(port: field_sweep.PortDef, params: dict, half_width_mm: float) -> str:
    h = params["board"]["thickness_mm"]
    pad_thickness = params.get("emc_geometry", {}).get("port_pad_thickness_mm", 0.25)
    z_top = h + pad_thickness
    z_bottom = -pad_thickness
    x, y = port.xy
    return "\n".join(
        [
            "Pick.ClearAllPicks",
            f'Pick.AddEdge "{x - half_width_mm}", "{y}", "{z_top}", "{x + half_width_mm}", "{y}", "{z_top}"',
            f'Pick.AddEdge "{x - half_width_mm}", "{y}", "{z_bottom}", "{x + half_width_mm}", "{y}", "{z_bottom}"',
            block(
                "DiscreteFacePort",
                [
                    ".Reset",
                    f'.PortNumber "{port.number}"',
                    '.Type "SParameter"',
                    f'.Label "{port.label}"',
                    f'.Impedance "{port.impedance}"',
                    '.VoltageAmplitude "1.0"',
                    f'.SetP1 "True", "{x}", "{y}", "{z_top}"',
                    f'.SetP2 "True", "{x}", "{y}", "{z_bottom}"',
                    '.LocalCoordinates "False"',
                    '.InvertDirection "False"',
                    '.CenterEdge "True"',
                    '.Monitor "True"',
                    ".Create",
                ],
            ),
        ]
    )


def monitored_ports_history(params: dict, half_width_mm: float) -> str:
    return "\n\n".join(monitored_face_port(port, params, half_width_mm) for port in field_sweep.PORTS)


def time_signal_history(total_us: float, rise_us: float, fall_us: float) -> str:
    return "\n".join(
        [
            f'MakeSureParameterExists "td_mon_t_total_us", "{total_us:g}"',
            f'MakeSureParameterExists "td_mon_t_rise_us", "{rise_us:g}"',
            f'MakeSureParameterExists "td_mon_t_fall_us", "{fall_us:g}"',
            'MakeSureParameterExists "td_mon_peak_current_a", "30000"',
            'MakeSureParameterExists "td_mon_front_factor", "1.04"',
            "With TimeSignal",
            "     .Reset",
            '     .Name "double-exponential-lightning-monitored"',
            '     .SignalType "Double exponential"',
            '     .ProblemType "High Frequency"',
            '     .Ttotal    "td_mon_t_total_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Trise     "td_mon_t_rise_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Tfall     "td_mon_t_fall_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Amplitude "td_mon_front_factor * td_mon_peak_current_a"',
            "     .Create",
            "End With",
            "With TimeSignal",
            '     .ExcitationSignalAsReference "double-exponential-lightning-monitored", "High Frequency"',
            "End With",
        ]
    )


def coarse_tlm_solver_history(args: argparse.Namespace) -> str:
    run_discretizer_only = "True" if args.discretizer_only else "False"
    return "\n".join(
        [
            'ChangeSolverType "HF Time Domain"',
            'Mesh.MeshType "HexahedralTLM"',
            'Solver.Method "Hexahedral TLM"',
            "With MeshSettings",
            '     .SetMeshType "HexTLM"',
            f'     .Set "StepsPerWaveNear", "{args.steps_per_wave_near:g}"',
            f'     .Set "StepsPerWaveFar", "{args.steps_per_wave_far:g}"',
            f'     .Set "StepsPerBoxNear", "{args.steps_per_box_near:g}"',
            f'     .Set "StepsPerBoxFar", "{args.steps_per_box_far:g}"',
            "End With",
            "With Solver",
            '     .SteadyStateDurationType "Time"',
            f'     .SteadyStateDurationTime "{args.total_us:g} * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .SteadyStateLimit "No Check"',
            f'     .StimulationPort "{SOURCE_PORT}"',
            '     .StimulationMode "1"',
            '     .StoreTDResultsInCache "False"',
            f'     .RunDiscretizerOnly "{run_discretizer_only}"',
            "End With",
            f'Solver.FrequencyRange "0.0", "{args.freq_max_ghz:g}"',
        ]
    )


def connect_or_new() -> cst.interface.DesignEnvironment:
    try:
        return cst.interface.DesignEnvironment.connect_to_any()
    except Exception:
        pass
    try:
        return cst.interface.DesignEnvironment.new(options=["--m"])
    except Exception:
        return cst.interface.DesignEnvironment.new()


def output_project(args: argparse.Namespace) -> Path:
    if not args.tag:
        return PROJECT
    safe = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in args.tag)
    return PROJECT_DIR / f"digital_enclosure_front_vent_td_monitored_{safe}.cst"


def build_and_run(args: argparse.Namespace) -> tuple[bool, str]:
    params = load_params()
    case = field_sweep.SOURCE_CASES["front_vent"]
    project_path = output_project(args)
    project_path.parent.mkdir(parents=True, exist_ok=True)
    project = None
    try:
        env = connect_or_new()
        project = env.new_mws()
        histories = [
            ("Python: set units", digital_board.unit_history()),
            ("Python: define digital PCB materials", digital_board.material_history(params)),
            ("Python: set open background", field_sweep.background_history()),
            ("Python: set open boundaries", field_sweep.boundary_history()),
            ("Python: create resized vented enclosure", field_sweep.enclosure_history()),
            ("Python: create full digital PCB inside enclosure", digital_board.geometry_history(params)),
            ("Python: add conductive pads for monitored board ports", field_sweep.port_pad_history(params)),
            ("Python: define monitored digital PCB face ports", monitored_ports_history(params, args.port_half_width_mm)),
            ("Python: define external enclosure source", field_sweep.source_history(case, args.source_impedance_ohm)),
            ("Python: define monitored double exponential signal", time_signal_history(args.total_us, args.rise_us, args.fall_us)),
            ("Python: set coarse TLM time-domain solver", coarse_tlm_solver_history(args)),
        ]
        for title, code in histories:
            project.model3d.add_to_history(title, code)
        project.save(str(project_path), include_results=False, allow_overwrite=True)
        if args.run_solver:
            project.model3d.run_solver()
            project.save(str(project_path), include_results=True, allow_overwrite=True)
            if args.discretizer_only:
                return True, f"monitored coarse TD discretizer returned successfully for {project_path}"
            return True, f"monitored coarse TD solver returned successfully for {project_path}"
        return True, f"monitored coarse TD project built without solver run for {project_path}"
    except Exception as exc:  # pragma: no cover - CST dependent
        return False, f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}"
    finally:
        if project is not None:
            try:
                project.close()
            except Exception:
                pass


def write_report(args: argparse.Namespace, ok: bool, status: str) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        "\n".join(
            [
                "# Phase 3 monitored front_vent coarse TD model",
                "",
                f"- Generated: {now}",
                f"- Project: `{output_project(args)}`",
                f"- Solver requested: `{args.run_solver}`",
                f"- Discretizer only: `{args.discretizer_only}`",
                f"- Status OK: `{ok}`",
                f"- Frequency upper bound: `{args.freq_max_ghz:g}` GHz",
                f"- Time window: `{args.total_us:g}` us",
                f"- Monitored face-port half width: `{args.port_half_width_mm:g}` mm",
                "",
                "## Status",
                "",
                "```text",
                status.strip(),
                "```",
                "",
                "## Boundary",
                "",
                "This monitored model intentionally widens the picked port edge and uses coarse Hexahedral TLM settings to test whether CST can produce direct TD monitor waveforms. It is a recovery/diagnostic model and must be compared against the frequency-domain baseline before it is used as a final quantitative result.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def append_log(args: argparse.Namespace, ok: bool, status: str) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    one_line = " ".join(status.strip().split())[:700]
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Phase 3] monitored front_vent coarse TD model\n"
            f"- 做了什么：重建 front_vent TD 诊断模型，使用 `.Monitor True` 的加宽 PCB face ports 和粗 TLM 求解设置。\n"
            f"- 成功/失败：ok={ok}，run_solver={args.run_solver}。\n"
            f"- 输出文件路径：`cst_projects/td_transient/digital_enclosure_front_vent_td_monitored.cst`，`reports/phase3_time_domain_front_vent_monitored.md`\n"
            f"- 发现的问题：{one_line}\n"
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-solver", action="store_true")
    parser.add_argument("--discretizer-only", action="store_true")
    parser.add_argument("--tag", default="")
    parser.add_argument("--freq-max-ghz", type=float, default=0.05)
    parser.add_argument("--total-us", type=float, default=10.0)
    parser.add_argument("--rise-us", type=float, default=1.0)
    parser.add_argument("--fall-us", type=float, default=20.0)
    parser.add_argument("--source-impedance-ohm", type=float, default=400.0)
    parser.add_argument("--port-half-width-mm", type=float, default=1.0)
    parser.add_argument("--steps-per-wave-near", type=float, default=4.0)
    parser.add_argument("--steps-per-wave-far", type=float, default=4.0)
    parser.add_argument("--steps-per-box-near", type=float, default=2.0)
    parser.add_argument("--steps-per-box-far", type=float, default=1.0)
    args = parser.parse_args()

    ok, status = build_and_run(args)
    write_report(args, ok, status)
    append_log(args, ok, status)
    print(f"ok={ok}")
    print(status.strip())
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
