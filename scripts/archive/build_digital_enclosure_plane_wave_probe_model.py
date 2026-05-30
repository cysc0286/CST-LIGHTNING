"""Build a plane-wave version of the digital enclosure model.

The existing closed-loop sweep uses a small discrete source port outside the
enclosure.  This script creates a second, reproducible CST history using the
CST PlaneWave object, matching the midterm-report "面源/平面波" direction.

By default it writes VBA history files only.  Use --run-solver only after
checking the generated CST history in CST, because plane-wave excitation does
not produce S-parameters like a discrete port; probe/field outputs must be
inspected or exported separately.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import cst.interface

import run_enclosure_digital_board_field_sweep as enclosure


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "cst_projects" / "digital_enclosure_plane_wave"
LOG = ROOT / "reports" / "simulation_log.md"


PLANE_WAVE_CASES = {
    "front_normal_z_pol": {
        "normal": (-1.0, 0.0, 0.0),
        "evector": (0.0, 0.0, 1.0),
        "description": "平面波从前面板开孔外侧垂直入射，电场竖直极化。",
    },
    "left_normal_z_pol": {
        "normal": (0.0, 1.0, 0.0),
        "evector": (0.0, 0.0, 1.0),
        "description": "平面波从左侧完整金属壁外侧入射，电场竖直极化。",
    },
    "top_normal_x_pol": {
        "normal": (0.0, 0.0, -1.0),
        "evector": (1.0, 0.0, 0.0),
        "description": "平面波从上盖方向入射；因传播方向沿 z，电场取 x 极化以满足横波条件。",
    },
}


def q(value: str | float | int) -> str:
    return f'"{value}"'


def block(name: str, lines: list[str]) -> str:
    return "\n".join(["With " + name, *["    " + line for line in lines], "End With"])


def plane_wave_history(case: dict[str, tuple[float, float, float] | str]) -> str:
    nx, ny, nz = case["normal"]  # type: ignore[misc]
    ex, ey, ez = case["evector"]  # type: ignore[misc]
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


def probe_history(params: dict, components: list[str], max_ports: int | None = None) -> str:
    z = params["board"]["thickness_mm"] + 0.45
    snippets: list[str] = []
    probe_id = 1
    selected_ports = enclosure.PORTS[:max_ports] if max_ports else enclosure.PORTS
    for port in selected_ports:
        x, y = port.xy
        for orientation in components:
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
                        f".Orientation {q(orientation)}",
                        ".Create",
                        f'.NewCaption {q(probe_id)}, {q(f"{port.label}_E{orientation}")}',
                    ],
                )
            )
            probe_id += 1
    return "\n\n".join(snippets)


def plane_wave_solver_history(freq_min_ghz: float, freq_max_ghz: float, tet_order: str) -> str:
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
    components = [item.strip().lower() for item in args.probe_components.split(",") if item.strip()]
    invalid = [item for item in components if item not in {"x", "y", "z"}]
    if invalid:
        raise ValueError(f"Invalid probe component(s): {', '.join(invalid)}")
    history = [
        ("Python: set units", enclosure.digital_board.unit_history()),
        ("Python: define digital PCB materials", enclosure.digital_board.material_history(params)),
        ("Python: set open background", enclosure.background_history()),
        ("Python: set open boundaries", enclosure.boundary_history()),
        ("Python: create resized vented enclosure", enclosure.enclosure_history()),
        ("Python: create full digital PCB inside enclosure", enclosure.digital_board.geometry_history(params)),
        ("Python: add conductive pads for board ports", enclosure.port_pad_history(params)),
    ]
    if not args.skip_board_ports:
        history.append(("Python: define passive digital PCB face ports", enclosure.board_port_history(params)))
    history.extend([
        ("Python: define electric-field probes at digital ports", probe_history(params, components, args.max_probe_ports)),
        ("Python: define plane wave excitation", plane_wave_history(case)),
        ("Python: set frequency-domain solver for plane wave", plane_wave_solver_history(args.freq_min_ghz, args.freq_max_ghz, args.tet_order)),
    ])
    return history


def append_log(selected: list[str], args: argparse.Namespace) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - build_digital_enclosure_plane_wave_probe_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_plane_wave`
- Major changes: generated plane-wave closed-loop enclosure histories with E-field probes at all 16 digital port locations.
- Solver setup: {args.freq_min_ghz:g} GHz to {args.freq_max_ghz:g} GHz, tetrahedral order `{args.tet_order}`, excitation `Plane Wave`.
- Probe setup: components `{args.probe_components}`, max probe ports `{args.max_probe_ports or 'all'}`, skip board ports `{args.skip_board_ports}`.
- Cases: {', '.join(selected)}
- Known limitations or warnings: plane-wave excitation does not produce S-parameters like the discrete source-port model. Probe/field results need a dedicated export pass after solver verification.

"""
        )


def build_case(case_name: str, case: dict, params: dict, args: argparse.Namespace) -> tuple[str, Path]:
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    project_path = PROJECT_DIR / f"digital_enclosure_plane_wave_{case_name}.cst"
    history_path = PROJECT_DIR / f"digital_enclosure_plane_wave_{case_name}_history.vba"
    history = make_history(params, case, args)
    enclosure.write_history_file(history_path, history)
    if not args.run_solver:
        return "history_only", history_path

    if args.new_environment:
        try:
            env = cst.interface.DesignEnvironment.new(options=["--m"])
        except Exception:
            env = cst.interface.DesignEnvironment.new()
    else:
        env = enclosure.connect_or_new()
    project = env.new_mws()
    for title, code in history:
        project.model3d.add_to_history(title, code)
    project.save(str(project_path), allow_overwrite=True)
    project.model3d.run_solver()
    project.save(str(project_path), allow_overwrite=True)
    return "solved", project_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", default="front_normal_z_pol,left_normal_z_pol,top_normal_x_pol")
    parser.add_argument("--freq-min-ghz", type=float, default=0.001)
    parser.add_argument("--freq-max-ghz", type=float, default=0.5)
    parser.add_argument("--tet-order", choices=["First", "Second"], default="First")
    parser.add_argument("--run-solver", action="store_true", help="Launch CST and run the plane-wave model.")
    parser.add_argument("--probe-components", default="x,y,z", help="Comma-separated E-field probe components to create.")
    parser.add_argument("--max-probe-ports", type=int, default=None, help="Limit probes to the first N digital ports for reduced solves.")
    parser.add_argument("--skip-board-ports", action="store_true", help="Use probe-only observation and skip passive PCB face ports.")
    parser.add_argument("--new-environment", action="store_true", help="Start a fresh CST DesignEnvironment instead of connecting to an existing one.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    params = enclosure.load_params()
    selected = [name.strip() for name in args.cases.split(",") if name.strip()]
    unknown = [name for name in selected if name not in PLANE_WAVE_CASES]
    if unknown:
        raise SystemExit(f"Unknown plane-wave case(s): {', '.join(unknown)}")
    for name in selected:
        status, path = build_case(name, PLANE_WAVE_CASES[name], params, args)
        print(f"{name}: {status} -> {path}")
    append_log(selected, args)


if __name__ == "__main__":
    main()
