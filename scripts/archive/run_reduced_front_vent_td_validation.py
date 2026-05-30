"""Run a reduced front_vent CST TD validation model.

The full detailed PCB transient model is too large for this workstation. This
script keeps the enclosure, external source, board outline, ground plane, and
the 16 named terminal locations, but removes fine component geometry. The goal
is to obtain direct CST time-domain port waveforms from a 3D model so Phase 4
can compare a real CST TD path against the existing FFT-convolution workflow.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import traceback
from datetime import datetime
from pathlib import Path

import cst.interface  # type: ignore
import cst.results  # type: ignore


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_pycubed_digital_modules as digital_board
import run_enclosure_digital_board_field_sweep as field_sweep


CONFIG = ROOT / "config" / "pycubed_digital_modules.json"
PROJECT_DIR = ROOT / "cst_projects" / "td_reduced"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "td_waveforms_reduced"
REPORT = ROOT / "reports" / "phase3_reduced_front_vent_td_validation.md"
LOG = ROOT / "reports" / "simulation_log.md"
SOURCE_PORT = field_sweep.SOURCE_PORT


def block(name: str, body: list[str]) -> str:
    return "\n".join(["With " + name, *["    " + line for line in body], "End With"])


def q(value: str | float | int) -> str:
    return f'"{value}"'


def load_params() -> dict:
    params = json.loads(CONFIG.read_text(encoding="utf-8"))
    effective_cu = params.get("emc_geometry", {}).get("effective_copper_thickness_mm")
    if effective_cu:
        params = json.loads(json.dumps(params))
        params["board"]["copper_thickness_mm"] = float(effective_cu)
    return params


def brick(
    name: str,
    component: str,
    material: str,
    xrange: tuple[float, float],
    yrange: tuple[float, float],
    zrange: tuple[float, float],
) -> str:
    return block(
        "Brick",
        [
            ".Reset",
            f".Name {q(name)}",
            f".Component {q(component)}",
            f".Material {q(material)}",
            f".Xrange {q(xrange[0])}, {q(xrange[1])}",
            f".Yrange {q(yrange[0])}, {q(yrange[1])}",
            f".Zrange {q(zrange[0])}, {q(zrange[1])}",
            ".Create",
        ],
    )


def reduced_board_history(params: dict, pad_mm: float) -> str:
    board = params["board"]
    length = float(board["length_mm"])
    width = float(board["width_mm"])
    h = float(board["thickness_mm"])
    cu = float(board["copper_thickness_mm"])
    pad_thickness = float(params.get("emc_geometry", {}).get("port_pad_thickness_mm", 0.25))
    half = pad_mm / 2.0
    chunks = [
        brick("substrate", "ReducedPCB", params["materials"]["substrate_name"], (-length / 2, length / 2), (-width / 2, width / 2), (0.0, h)),
        brick("bottom_ground", "ReducedPCB", "PEC", (-length / 2, length / 2), (-width / 2, width / 2), (-cu, 0.0)),
    ]
    for port in field_sweep.PORTS:
        x, y = port.xy
        chunks.append(
            brick(
                f"port_{port.number}_{port.label}_top_pad",
                "ReducedPortPads",
                "PEC",
                (x - half, x + half),
                (y - half, y + half),
                (h, h + pad_thickness),
            )
        )
        chunks.append(
            brick(
                f"port_{port.number}_{port.label}_bottom_pad",
                "ReducedPortPads",
                "PEC",
                (x - half, x + half),
                (y - half, y + half),
                (-pad_thickness, 0.0),
            )
        )
    return "\n\n".join(chunks)


def monitored_face_port(port: field_sweep.PortDef, params: dict, half_edge_mm: float) -> str:
    h = float(params["board"]["thickness_mm"])
    pad_thickness = float(params.get("emc_geometry", {}).get("port_pad_thickness_mm", 0.25))
    z_top = h + pad_thickness
    z_bottom = -pad_thickness
    x, y = port.xy
    return "\n".join(
        [
            "Pick.ClearAllPicks",
            f'Pick.AddEdge "{x - half_edge_mm}", "{y}", "{z_top}", "{x + half_edge_mm}", "{y}", "{z_top}"',
            f'Pick.AddEdge "{x - half_edge_mm}", "{y}", "{z_bottom}", "{x + half_edge_mm}", "{y}", "{z_bottom}"',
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


def monitored_ports_history(params: dict, half_edge_mm: float) -> str:
    return "\n\n".join(monitored_face_port(port, params, half_edge_mm) for port in field_sweep.PORTS)


def source_history(source_impedance_ohm: float, electrode_half_mm: float, electrode_len_mm: float) -> str:
    p1 = field_sweep.SOURCE_CASES["front_vent"]["p1"]
    p2 = field_sweep.SOURCE_CASES["front_vent"]["p2"]
    chunks = [
        brick(
            "source_electrode_1",
            "ExternalSource",
            "PEC",
            (p1[0] - electrode_len_mm, p1[0]),
            (p1[1] - electrode_half_mm, p1[1] + electrode_half_mm),
            (p1[2] - electrode_half_mm, p1[2] + electrode_half_mm),
        ),
        brick(
            "source_electrode_2",
            "ExternalSource",
            "PEC",
            (p2[0], p2[0] + electrode_len_mm),
            (p2[1] - electrode_half_mm, p2[1] + electrode_half_mm),
            (p2[2] - electrode_half_mm, p2[2] + electrode_half_mm),
        ),
        block(
            "DiscretePort",
            [
                ".Reset",
                f'.PortNumber "{SOURCE_PORT}"',
                '.Type "SParameter"',
                '.Label "external_enclosure_source"',
                f'.Impedance "{source_impedance_ohm}"',
                '.Voltage "1.0"',
                '.Current "0.000001"',
                '.Monitor "True"',
                f'.SetP1 "False", "{p1[0]}", "{p1[1]}", "{p1[2]}"',
                f'.SetP2 "False", "{p2[0]}", "{p2[1]}", "{p2[2]}"',
                '.InvertDirection "False"',
                '.LocalCoordinates "False"',
                ".Create",
            ],
        ),
    ]
    return "\n\n".join(chunks)


def time_signal_history(total_us: float, rise_us: float, fall_us: float) -> str:
    return "\n".join(
        [
            f'MakeSureParameterExists "td_red_t_total_us", "{total_us:g}"',
            f'MakeSureParameterExists "td_red_t_rise_us", "{rise_us:g}"',
            f'MakeSureParameterExists "td_red_t_fall_us", "{fall_us:g}"',
            'MakeSureParameterExists "td_red_peak_current_a", "30000"',
            'MakeSureParameterExists "td_red_front_factor", "1.04"',
            "With TimeSignal",
            "     .Reset",
            '     .Name "double-exponential-lightning-reduced"',
            '     .SignalType "Double exponential"',
            '     .ProblemType "High Frequency"',
            '     .Ttotal    "td_red_t_total_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Trise     "td_red_t_rise_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Tfall     "td_red_t_fall_us * 1e-6 * Units.GetTimeSIToUnit()"',
            '     .Amplitude "td_red_front_factor * td_red_peak_current_a"',
            "     .Create",
            "End With",
            "With TimeSignal",
            '     .ExcitationSignalAsReference "double-exponential-lightning-reduced", "High Frequency"',
            "End With",
        ]
    )


def solver_history(args: argparse.Namespace) -> str:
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


def output_project(args: argparse.Namespace) -> Path:
    safe = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in args.tag)
    return PROJECT_DIR / f"front_vent_reduced_td_{safe}.cst"


def connect_or_new() -> cst.interface.DesignEnvironment:
    try:
        return cst.interface.DesignEnvironment.connect_to_any()
    except Exception:
        pass
    try:
        return cst.interface.DesignEnvironment.new(options=["--m"])
    except Exception:
        return cst.interface.DesignEnvironment.new()


def build_and_run(args: argparse.Namespace) -> tuple[bool, str]:
    params = load_params()
    project_path = output_project(args)
    project_path.parent.mkdir(parents=True, exist_ok=True)
    project = None
    try:
        env = connect_or_new()
        project = env.new_mws()
        histories = [
            ("Python: set units", digital_board.unit_history()),
            ("Python: define reduced validation materials", digital_board.material_history(params)),
            ("Python: set open background", field_sweep.background_history()),
            ("Python: set open boundaries", field_sweep.boundary_history()),
            ("Python: create front_vent enclosure", field_sweep.enclosure_history()),
            ("Python: create reduced board and enlarged terminal pads", reduced_board_history(params, args.pad_mm)),
            ("Python: define monitored reduced board ports", monitored_ports_history(params, args.port_half_edge_mm)),
            ("Python: define enlarged external source port", source_history(args.source_impedance_ohm, args.source_electrode_half_mm, args.source_electrode_len_mm)),
            ("Python: define reduced TD lightning signal", time_signal_history(args.total_us, args.rise_us, args.fall_us)),
            ("Python: set reduced TLM TD solver", solver_history(args)),
        ]
        for title, code in histories:
            project.model3d.add_to_history(title, code)
        project.save(str(project_path), include_results=False, allow_overwrite=True)
        if args.run_solver:
            project.model3d.run_solver()
            project.save(str(project_path), include_results=True, allow_overwrite=True)
            mode = "discretizer" if args.discretizer_only else "solver"
            return True, f"reduced TD {mode} returned successfully for {project_path}"
        return True, f"reduced TD project built without solver run for {project_path}"
    except Exception as exc:  # pragma: no cover - CST dependent
        return False, f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}"
    finally:
        if project is not None:
            try:
                project.close()
            except Exception:
                pass


def find_td_items(items: list[str]) -> list[str]:
    pattern = re.compile(r"(voltage|volt|current|port|signal|excitation|time)", re.IGNORECASE)
    return [item for item in items if pattern.search(item) and "S-Parameters" not in item]


def write_waveform(path: Path, data: list[tuple[float, complex | float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["time_us", "voltage_v"])
        for x, y in data:
            value = y.real if isinstance(y, complex) else y
            writer.writerow([float(x), float(value)])


def export_waveforms(project_path: Path) -> tuple[list[str], list[str]]:
    exported: list[str] = []
    warnings: list[str] = []
    if not project_path.exists():
        return exported, [f"project missing: {project_path}"]
    try:
        pf = cst.results.ProjectFile(str(project_path), allow_interactive=False)
        module = pf.get_3d()
        items = list(module.get_tree_items("0D/1D"))
        candidates = find_td_items(items)
        RESULT_DIR.mkdir(parents=True, exist_ok=True)
        (RESULT_DIR / "reduced_td_tree_items.txt").write_text("\n".join(items) + "\n", encoding="utf-8")
        (RESULT_DIR / "reduced_td_candidate_items.txt").write_text("\n".join(candidates) + "\n", encoding="utf-8")
        for port in field_sweep.PORTS:
            port_regex = re.compile(rf"(^|[^0-9]){port.number}([^0-9]|$)|{re.escape(port.label)}", re.IGNORECASE)
            matches = [item for item in candidates if port_regex.search(item)]
            if not matches:
                warnings.append(f"Port {port.number} {port.label}: no matching TD item")
                continue
            # Prefer voltage-like items if CST names them explicitly.
            matches.sort(key=lambda item: (0 if re.search("volt|voltage", item, re.IGNORECASE) else 1, len(item)))
            item_path = matches[0]
            try:
                result = module.get_result_item(item_path)
                data = result.get_data()
                if not data:
                    warnings.append(f"Port {port.number} {port.label}: {item_path} has no samples")
                    continue
                out = RESULT_DIR / f"front_vent_reduced_port{port.number:02d}_{port.label}_v_t.csv"
                write_waveform(out, data)
                exported.append(str(out.relative_to(ROOT)))
            except Exception as exc:
                warnings.append(f"Port {port.number} {port.label}: cannot export {item_path}: {type(exc).__name__}: {exc}")
    except Exception as exc:  # pragma: no cover - CST dependent
        warnings.append(f"ProjectFile read failed: {type(exc).__name__}: {exc}")
        warnings.append(traceback.format_exc())
    return exported, warnings


def write_report(args: argparse.Namespace, ok: bool, status: str, exported: list[str], warnings: list[str]) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    project_path = output_project(args)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Phase 3 reduced front_vent TD validation",
        "",
        f"- Generated: {now}",
        f"- Project: `{project_path}`",
        f"- Run solver: `{args.run_solver}`",
        f"- Discretizer only: `{args.discretizer_only}`",
        f"- Status OK: `{ok}`",
        f"- Frequency upper bound: `{args.freq_max_ghz:g}` GHz",
        f"- Time window: `{args.total_us:g}` us",
        f"- Pad size: `{args.pad_mm:g}` mm",
        f"- Port picked half-edge: `{args.port_half_edge_mm:g}` mm",
        "",
        "## Status",
        "",
        "```text",
        status.strip(),
        "```",
        "",
        "## Exported TD waveforms",
        "",
    ]
    if exported:
        lines.extend(f"- `{item}`" for item in exported)
    else:
        lines.append("- None")
    lines.extend(["", "## Warnings", ""])
    if warnings:
        lines.extend(f"- {item}" for item in warnings)
    else:
        lines.append("- None")
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "This is a reduced 3D validation model. It proves direct CST TD data extraction only for the simplified enclosure/terminal geometry and does not replace the full detailed PCB transient model.",
        ]
    )
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def append_log(args: argparse.Namespace, ok: bool, status: str, exported: list[str]) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    one_line = " ".join(status.strip().split())[:700]
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Phase 3] reduced front_vent TD validation\n"
            f"- Did: built/ran reduced front_vent TD model with 16 monitored terminal ports.\n"
            f"- Success/failure: ok={ok}, run_solver={args.run_solver}, discretizer_only={args.discretizer_only}, exported={len(exported)}.\n"
            f"- Outputs: `{output_project(args).relative_to(ROOT)}`, `reports/phase3_reduced_front_vent_td_validation.md`, `results/digital_enclosure_field_sweep/td_waveforms_reduced/`.\n"
            f"- Issues: {one_line}\n"
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="validation")
    parser.add_argument("--run-solver", action="store_true")
    parser.add_argument("--discretizer-only", action="store_true")
    parser.add_argument("--export-only", action="store_true")
    parser.add_argument("--freq-max-ghz", type=float, default=0.05)
    parser.add_argument("--total-us", type=float, default=10.0)
    parser.add_argument("--rise-us", type=float, default=1.0)
    parser.add_argument("--fall-us", type=float, default=20.0)
    parser.add_argument("--source-impedance-ohm", type=float, default=400.0)
    parser.add_argument("--source-electrode-half-mm", type=float, default=4.0)
    parser.add_argument("--source-electrode-len-mm", type=float, default=4.0)
    parser.add_argument("--pad-mm", type=float, default=8.0)
    parser.add_argument("--port-half-edge-mm", type=float, default=3.0)
    parser.add_argument("--steps-per-wave-near", type=float, default=4.0)
    parser.add_argument("--steps-per-wave-far", type=float, default=4.0)
    parser.add_argument("--steps-per-box-near", type=float, default=8.0)
    parser.add_argument("--steps-per-box-far", type=float, default=4.0)
    args = parser.parse_args()

    if args.export_only:
        ok, status = True, f"export-only for {output_project(args)}"
    else:
        ok, status = build_and_run(args)

    exported: list[str] = []
    warnings: list[str] = []
    if args.export_only or (ok and args.run_solver and not args.discretizer_only):
        exported, warnings = export_waveforms(output_project(args))
    write_report(args, ok, status, exported, warnings)
    append_log(args, ok, status, exported)
    print(f"ok={ok}")
    print(status.strip())
    print(f"exported={len(exported)}")
    if warnings:
        print("warnings:")
        for warning in warnings:
            print(warning)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
