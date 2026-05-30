"""Try a coarse front_vent time-domain CST setup to reduce mesh size.

This is a Phase 3 recovery path after the full TD setup failed at 3.8 billion
mesh cells. It creates a separate project and applies deliberately coarse,
documented settings. The default is a mesh/discretizer-only run so the script
can test whether CST can even create a feasible transient mesh before a long
solver run is attempted.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
import traceback
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import cst.interface  # type: ignore


ROOT = Path(__file__).resolve().parents[1]
SOURCE_PROJECT = ROOT / "cst_projects" / "digital_enclosure_field_sweep" / "digital_enclosure_front_vent.cst"
PROJECT_DIR = ROOT / "cst_projects" / "td_transient"
REPORT = ROOT / "reports" / "phase3_time_domain_front_vent_coarse_retry.md"
LOG = ROOT / "reports" / "simulation_log.md"
FIELD_SWEEP_SCRIPT = ROOT / "scripts" / "run_enclosure_digital_board_field_sweep.py"
SOURCE_PORT = 17
OBSERVER_OFFSET = 100


@dataclass(frozen=True)
class PortDef:
    number: int
    label: str
    xy: tuple[float, float]
    impedance: float


def connect_or_new() -> cst.interface.DesignEnvironment:
    try:
        return cst.interface.DesignEnvironment.connect_to_any()
    except Exception:
        pass
    try:
        return cst.interface.DesignEnvironment.new(options=["--m"])
    except Exception:
        return cst.interface.DesignEnvironment.new()


def history_signal(total_us: float, rise_us: float, fall_us: float) -> str:
    return "\n".join(
        [
            f'MakeSureParameterExists "td_coarse_t_total_us", "{total_us:g}"',
            f'MakeSureParameterExists "td_coarse_t_rise_us", "{rise_us:g}"',
            f'MakeSureParameterExists "td_coarse_t_fall_us", "{fall_us:g}"',
            'MakeSureParameterExists "td_coarse_peak_current_a", "30000"',
            'MakeSureParameterExists "td_coarse_front_factor", "1.04"',
            'SetParameterDescription "td_coarse_t_total_us", "coarse retry waveform length in microseconds"',
            'SetParameterDescription "td_coarse_t_rise_us", "coarse retry double exponential rise time in microseconds"',
            'SetParameterDescription "td_coarse_t_fall_us", "coarse retry double exponential fall time in microseconds"',
            "With TimeSignal",
            "     .Reset",
            '     .Name "double-exponential-lightning-coarse"',
            '     .SignalType "Double exponential"',
            '     .ProblemType "High Frequency"',
            '     .Ttotal    "td_coarse_t_total_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Trise     "td_coarse_t_rise_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Tfall     "td_coarse_t_fall_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Amplitude "td_coarse_front_factor * td_coarse_peak_current_a"',
            "     .Create",
            "End With",
            "With TimeSignal",
            '     .ExcitationSignalAsReference "double-exponential-lightning-coarse", "High Frequency"',
            "End With",
        ]
    )


def coarse_project(tag: str) -> Path:
    safe = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in tag)
    return PROJECT_DIR / f"digital_enclosure_front_vent_td_{safe}.cst"


def load_ports() -> list[PortDef]:
    spec = importlib.util.spec_from_file_location("field_sweep_ports", FIELD_SWEEP_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {FIELD_SWEEP_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return sorted(
        (
            PortDef(int(port.number), str(port.label), tuple(port.xy), float(port.impedance))
            for port in module.PORTS
        ),
        key=lambda item: item.number,
    )


def history_edge_observer_ports() -> str:
    # These are separate high-level observer ports, numbered 101..116, because
    # the original face ports were created with .Monitor False and are too small
    # for the coarse TLM mesh. They are a diagnostic retry path, not a final
    # replacement for the original CST frequency-domain port definitions.
    z_top = 1.85
    z_bottom = -0.25
    chunks: list[str] = []
    for port in load_ports():
        x, y = port.xy
        observer = port.number + OBSERVER_OFFSET
        chunks.extend(
            [
                "With DiscretePort",
                "     .Reset",
                f'     .Portnumber "{observer}"',
                '     .Type "Sparameter"',
                f'     .Label "observer_{port.label}"',
                f'     .Impedance "{port.impedance}"',
                '     .Voltage "1.0"',
                '     .Current "0.000001"',
                f'     .Point1 "{x}", "{y}", "{z_top}"',
                f'     .Point2 "{x}", "{y}", "{z_bottom}"',
                '     .UsePickedPoints False',
                '     .InvertDirection "False"',
                '     .LocalCoordinates "False"',
                "     .Monitor True",
                "     .Create",
                "End With",
                "",
            ]
        )
    return "\n".join(chunks)


def history_solver(args: argparse.Namespace) -> str:
    run_discretizer = "True" if args.discretizer_only else "False"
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
            f'     .RunDiscretizerOnly "{run_discretizer}"',
            "End With",
            f'Solver.FrequencyRange "0.0", "{args.freq_max_ghz:g}"',
        ]
    )


def write_report(status: str, project_path: Path, args: argparse.Namespace) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        "\n".join(
            [
                "# Phase 3 front_vent coarse TD retry",
                "",
                f"- Generated: {now}",
                f"- Source project: `{SOURCE_PROJECT}`",
                f"- Coarse project: `{project_path}`",
                f"- Run solver requested: `{args.run_solver}`",
                f"- Discretizer only: `{args.discretizer_only}`",
                f"- Frequency range: `0.0` to `{args.freq_max_ghz:g}` GHz",
                f"- Time signal: total `{args.total_us:g}` us, rise `{args.rise_us:g}` us, fall `{args.fall_us:g}` us",
                "",
                "## Coarse settings",
                "",
                "- Mesh type: `HexahedralTLM` / `HexTLM`",
                "- Solver method: `Hexahedral TLM`",
                f"- MeshSettings: `StepsPerWaveNear={args.steps_per_wave_near:g}`, `StepsPerWaveFar={args.steps_per_wave_far:g}`, `StepsPerBoxNear={args.steps_per_box_near:g}`, `StepsPerBoxFar={args.steps_per_box_far:g}`",
                "",
                "## Status",
                "",
                "```text",
                status.strip(),
                "```",
                "",
                "## Boundary",
                "",
                "This retry is a mesh-feasibility path. Even if it starts, it is not equivalent to the full 0.001-0.5 GHz frequency-domain baseline or the requested full-fidelity CST transient validation until exported V(t) waveforms are available and compared.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def append_log(status: str, project_path: Path, args: argparse.Namespace) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    one_line = " ".join(status.strip().split())[:700]
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Phase 3] front_vent coarse TD retry\n"
            f"- 做了什么：创建 `{project_path.relative_to(ROOT)}`，应用 HexahedralTLM 网格、低频率上限和可选 discretizer-only 设置，测试时域求解网格可行性。\n"
            f"- 成功/失败：run_solver={args.run_solver}，discretizer_only={args.discretizer_only}，tag={args.tag}。\n"
            f"- 输出文件路径：`reports/phase3_time_domain_front_vent_coarse_retry.md`，`{project_path.relative_to(ROOT)}`\n"
            f"- 发现的问题：{one_line}\n"
        )


def prepare_and_run(args: argparse.Namespace) -> tuple[bool, str]:
    if not SOURCE_PROJECT.exists():
        return False, f"source project missing: {SOURCE_PROJECT}"
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    project_path = coarse_project(args.tag)
    project = None
    prepared = False
    try:
        env = connect_or_new()
        project = env.open_project(str(SOURCE_PROJECT))
        project.save(str(project_path), include_results=False, allow_overwrite=True)
        project.model3d.add_to_history(
            "Python: coarse TD retry lightning signal",
            history_signal(args.total_us, args.rise_us, args.fall_us),
        )
        if args.add_observer_ports:
            project.model3d.add_to_history(
                "Python: add edge observer ports with voltage-current monitors",
                history_edge_observer_ports(),
            )
        project.model3d.add_to_history(
            "Python: coarse TD retry solver and mesh settings",
            history_solver(args),
        )
        project.save(str(project_path), include_results=False, allow_overwrite=True)
        prepared = True
        if args.run_solver:
            project.model3d.run_solver()
            project.save(str(project_path), include_results=True, allow_overwrite=True)
            return True, "coarse retry solver returned successfully"
        return True, "coarse retry project prepared without solver run"
    except Exception as exc:  # pragma: no cover - CST dependent
        return prepared, f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}"
    finally:
        if project is not None:
            try:
                project.close()
            except Exception:
                pass


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-solver", action="store_true", help="Run CST after preparing the coarse retry project.")
    parser.add_argument("--full-run", action="store_true", help="Run the full transient solver instead of discretizer-only.")
    parser.add_argument("--freq-max-ghz", type=float, default=0.05, help="Coarse retry frequency upper bound in GHz.")
    parser.add_argument("--total-us", type=float, default=10.0, help="Coarse retry time signal length in microseconds.")
    parser.add_argument("--rise-us", type=float, default=1.0, help="Coarse retry double exponential rise time in microseconds.")
    parser.add_argument("--fall-us", type=float, default=20.0, help="Coarse retry double exponential fall time in microseconds.")
    parser.add_argument("--steps-per-wave-near", type=float, default=4.0)
    parser.add_argument("--steps-per-wave-far", type=float, default=4.0)
    parser.add_argument("--steps-per-box-near", type=float, default=2.0)
    parser.add_argument("--steps-per-box-far", type=float, default=1.0)
    parser.add_argument("--tag", default="coarse", help="Project filename suffix under cst_projects/td_transient.")
    parser.add_argument("--add-observer-ports", action="store_true", help="Add edge observer ports 101..116 with Monitor True.")
    args = parser.parse_args()
    args.discretizer_only = not args.full_run

    ok, status = prepare_and_run(args)
    project_path = coarse_project(args.tag)
    write_report(status, project_path, args)
    append_log(status, project_path, args)
    print(f"ok={ok}")
    print(status.strip())
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
