"""Build and optionally solve the plane-wave critical-field CST model.

This script is separate from the older reduced plane-wave probe model.  It
targets the critical-field study:

* 16 Ez probes at the digital port locations
* plane-wave excitation normalized to 1 V/m
* frequency-domain sweep, default 0.001-0.5 GHz
* frequency-domain field monitors for CST-side visualization

Field-monitor PNG export is handled by
``scripts/export_plane_wave_field_images.py`` after the CST solve completes.
"""

from __future__ import annotations

import argparse
import traceback
from datetime import datetime
from pathlib import Path

import cst.interface

import run_enclosure_digital_board_field_sweep as enclosure


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "cst_projects" / "plane_wave_critical_field"
RESULT_DIR = ROOT / "results" / "plane_wave_critical_field"
LOG = ROOT / "reports" / "simulation_log.md"


PLANE_WAVE_CASES = {
    "front_normal_z_pol": {
        "normal": (-1.0, 0.0, 0.0),
        "evector": (0.0, 0.0, 1.0),
        "description": "front wall normal incidence, z-polarized electric field",
    },
    "left_normal_z_pol": {
        "normal": (0.0, 1.0, 0.0),
        "evector": (0.0, 0.0, 1.0),
        "description": "left wall normal incidence, z-polarized electric field",
    },
    "top_normal_x_pol": {
        "normal": (0.0, 0.0, -1.0),
        "evector": (1.0, 0.0, 0.0),
        "description": "top wall normal incidence, x-polarized electric field",
    },
}


def q(value: str | float | int) -> str:
    return f'"{value}"'


def block(name: str, lines: list[str]) -> str:
    return "\n".join(["With " + name, *["    " + line for line in lines], "End With"])


def plane_wave_history(case: dict) -> str:
    nx, ny, nz = case["normal"]
    ex, ey, ez = case["evector"]
    return block(
        "PlaneWave",
        [
            ".Reset",
            f".Normal {q(nx)}, {q(ny)}, {q(nz)}",
            f".EVector {q(ex)}, {q(ey)}, {q(ez)}",
            '.Polarization "Linear"',
            ".Store",
        ],
    )


def ez_probe_history(params: dict, max_probe_ports: int | None = None) -> str:
    z = params["board"]["thickness_mm"] + 0.45
    selected_ports = enclosure.PORTS[:max_probe_ports] if max_probe_ports else enclosure.PORTS
    snippets: list[str] = []
    for probe_id, port in enumerate(selected_ports, start=1):
        x, y = port.xy
        snippets.append(
            block(
                "Probe",
                [
                    ".Reset",
                    f".ID {q(probe_id)}",
                    ".AutoLabel 0",
                    '.Field "efield"',
                    f".Xpos {q(x)}",
                    f".Ypos {q(y)}",
                    f".Zpos {q(z)}",
                    '.SetCoordinateSystemType "Cartesian"',
                    '.Orientation "z"',
                    ".Create",
                    f'.NewCaption {q(probe_id)}, {q(f"{port.label}_Ez")}',
                ],
            )
        )
    return "\n\n".join(snippets)


def monitor_history(freq_max_ghz: float, reduced: bool) -> str:
    if reduced:
        e_freqs = [0.001]
    elif freq_max_ghz >= 0.5:
        e_freqs = [0.001, 0.1, 0.5]
    elif freq_max_ghz >= 0.2:
        e_freqs = [0.001, 0.1, 0.2]
    else:
        mid = max(0.001, freq_max_ghz / 2.0)
        e_freqs = [0.001, mid, freq_max_ghz]
    e_freqs = sorted({round(freq, 12) for freq in e_freqs if 0.001 <= freq <= freq_max_ghz})
    chunks: list[str] = []
    for freq in e_freqs:
        chunks.append(
            block(
                "Monitor",
                [
                    ".Reset",
                    f'.Name "PW E-field {freq:g}GHz"',
                    '.Domain "Frequency"',
                    '.FieldType "Efield"',
                    f'.Frequency "{freq}"',
                    ".Create",
                ],
            )
        )
    chunks.append(
        block(
            "Monitor",
            [
                ".Reset",
                '.Name "PW H-field surface current 0.001GHz"',
                '.Domain "Frequency"',
                '.FieldType "Hfield"',
                '.Frequency "0.001"',
                ".Create",
            ],
        )
    )
    return "\n\n".join(chunks)


def solver_history(freq_min_ghz: float, freq_max_ghz: float, tet_order: str) -> str:
    return "\n".join(
        [
            'ChangeSolverType "HF Frequency Domain"',
            f'Solver.FrequencyRange "{freq_min_ghz}", "{freq_max_ghz}"',
            "FDSolver.Reset",
            'FDSolver.Stimulation "Plane Wave", "1"',
            'FDSolver.MeshAdaptionTet "False"',
            f'FDSolver.OrderTet "{tet_order}"',
            'FDSolver.AccuracyHex "1e-3"',
        ]
    )


def make_history(params: dict, case: dict, args: argparse.Namespace) -> list[tuple[str, str]]:
    history = [
        ("Python: set units", enclosure.digital_board.unit_history()),
        ("Python: define digital PCB materials", enclosure.digital_board.material_history(params)),
        ("Python: set open background", enclosure.background_history()),
        ("Python: set open boundaries", enclosure.boundary_history()),
        ("Python: create resized vented enclosure", enclosure.enclosure_history()),
        ("Python: create full digital PCB inside enclosure", enclosure.digital_board.geometry_history(params)),
        ("Python: add conductive pads for board ports", enclosure.port_pad_history(params)),
        ("Python: define Ez probes at digital ports", ez_probe_history(params, args.max_probe_ports)),
    ]
    if not args.no_monitors:
        history.append(("Python: define frequency-domain field monitors", monitor_history(args.freq_max_ghz, args.reduced_monitors)))
    history.extend(
        [
            ("Python: define 1 V/m plane wave excitation", plane_wave_history(case)),
            ("Python: set frequency-domain solver for plane wave", solver_history(args.freq_min_ghz, args.freq_max_ghz, args.tet_order)),
        ]
    )
    return history


def append_log(case_name: str, status: str, args: argparse.Namespace, error: str = "") -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_{case_name}.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: {args.freq_min_ghz:g}-{args.freq_max_ghz:g} GHz, tetrahedral order `{args.tet_order}`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `{args.max_probe_ports or 'all'}`, reduced monitors `{args.reduced_monitors}`, no monitors `{args.no_monitors}`.
- Success/failure: {status}
- Known limitations or warnings: field-monitor PNG export requires opening the solved CST project through the CST GUI automation interface after the solve.
"""
        )
        if error:
            f.write(f"- Error: {error}\n")
        f.write("\n")


def build_case(case_name: str, args: argparse.Namespace) -> tuple[str, Path]:
    params = enclosure.load_params()
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    suffix = f"_{args.output_tag}" if args.output_tag else ""
    project_path = PROJECT_DIR / f"digital_enclosure_plane_wave_{case_name}{suffix}.cst"
    history_path = PROJECT_DIR / f"digital_enclosure_plane_wave_{case_name}{suffix}_history.vba"
    history = make_history(params, PLANE_WAVE_CASES[case_name], args)
    enclosure.write_history_file(history_path, history)

    if args.history_only:
        append_log(case_name, "history_only", args)
        return "history_only", history_path

    if args.new_environment:
        try:
            env = cst.interface.DesignEnvironment.new(options=["--m"])
        except Exception:
            env = cst.interface.DesignEnvironment.new()
    else:
        env = enclosure.connect_or_new()
    project = env.new_mws()
    try:
        for title, code in history:
            print(f"[{case_name}] {title}", flush=True)
            project.model3d.add_to_history(title, code)
        project.save(str(project_path), include_results=False, allow_overwrite=True)
        print(f"[{case_name}] running CST frequency-domain solver...", flush=True)
        project.model3d.run_solver()
        project.save(str(project_path), include_results=True, allow_overwrite=True)
        status = "solved"
        append_log(case_name, status, args)
        return status, project_path
    except Exception as exc:  # noqa: BLE001 - CST errors must be preserved.
        err = f"{exc}\n{traceback.format_exc()}"
        try:
            project.save(str(project_path), include_results=True, allow_overwrite=True)
        except Exception:
            pass
        append_log(case_name, "failed", args, err)
        return "failed", project_path
    finally:
        try:
            project.close()
        except Exception:
            pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=sorted(PLANE_WAVE_CASES), default="front_normal_z_pol")
    parser.add_argument("--freq-min-ghz", type=float, default=0.001)
    parser.add_argument("--freq-max-ghz", type=float, default=0.5)
    parser.add_argument("--tet-order", choices=["First", "Second"], default="First")
    parser.add_argument("--max-probe-ports", type=int, default=None)
    parser.add_argument("--reduced-monitors", action="store_true")
    parser.add_argument("--no-monitors", action="store_true")
    parser.add_argument("--history-only", action="store_true")
    parser.add_argument("--new-environment", action="store_true")
    parser.add_argument("--output-tag", default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    status, path = build_case(args.case, args)
    print(f"{args.case}: {status} -> {path}")


if __name__ == "__main__":
    main()
