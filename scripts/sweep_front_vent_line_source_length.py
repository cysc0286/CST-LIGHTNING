"""Sweep front-vent line-source length variants.

Each variant keeps the same enclosure, PCB, ports, frequency-domain solver,
10 mm source radius, and bottom port-17 feed. Only the vertical copper line
length is changed. Results are exported as S(i,17) curves and a combined CSV.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import build_front_vent_line_source_fd as line_fd
import run_enclosure_digital_board_field_sweep as base


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "cst_projects" / "line_source_length_sweep"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
SUMMARY = RESULT_DIR / "line_source_length_sweep_summary.csv"
LOG = ROOT / "reports" / "simulation_log.md"


def tag_number(value: float) -> str:
    return f"{value:g}".replace("-", "m").replace(".", "p")


def line_source_history_for_length(length_mm: float, source_impedance_ohm: float) -> str:
    """Create a z-directed line source with fixed bottom feed and variable length."""
    x = 107.5
    y = 0.0
    z0 = -10.0
    z1 = z0 + length_mm
    radius = 10.0

    line = line_fd.cylinder(
        f"line_source_channel_r10mm_len_{tag_number(length_mm)}mm",
        "ExternalLineSource",
        "Copper_finite_conductivity",
        "z",
        x,
        y,
        (z0, z1),
        radius,
    )

    feed_pad = base.brick(
        f"line_source_feed_reference_len_{tag_number(length_mm)}mm",
        "ExternalLineSource",
        "PEC",
        (x - radius, x + radius),
        (y - radius, y + radius),
        (z0 - 2.0, z0 - 1.0),
    )

    port = base.block(
        "DiscretePort",
        [
            ".Reset",
            f'.PortNumber "{base.SOURCE_PORT}"',
            '.Type "SParameter"',
            f'.Label "front_vent_line_source_len_{tag_number(length_mm)}mm_bottom_feed"',
            f'.Impedance "{source_impedance_ohm}"',
            '.Voltage "1.0"',
            '.Current "0.000001"',
            '.Monitor "False"',
            f'.SetP1 "False", "{x}", "{y}", "{z0 - 1.0}"',
            f'.SetP2 "False", "{x}", "{y}", "{z0}"',
            '.InvertDirection "False"',
            '.LocalCoordinates "False"',
            ".Create",
        ],
    )

    return "\n\n".join([line, feed_pad, port])


def make_history(length_mm: float, args: argparse.Namespace) -> list[tuple[str, str]]:
    params = base.load_params()
    return [
        ("Python: set units", base.digital_board.unit_history()),
        ("Python: define digital PCB materials", base.digital_board.material_history(params)),
        ("Python: set open background", base.background_history()),
        ("Python: set open boundaries", base.boundary_history()),
        ("Python: create resized vented enclosure", base.enclosure_history()),
        ("Python: create full digital PCB inside enclosure", base.digital_board.geometry_history(params)),
        ("Python: add conductive pads for board ports", base.port_pad_history(params)),
        ("Python: define digital PCB face ports", base.board_port_history(params)),
        (
            f"Python: define 10 mm radius copper line source length {length_mm:g} mm",
            line_source_history_for_length(length_mm, args.source_impedance_ohm),
        ),
        ("Python: set frequency-domain solver", base.solver_history(args.freq_min_ghz, args.freq_max_ghz, args.tet_order)),
    ]


def append_log(length_mm: float, status: str, project_path: Path, error: str = "") -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - sweep_front_vent_line_source_length.py

- Line-source length: {length_mm:g} mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `{project_path.relative_to(ROOT)}`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: {status}
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.{(' Error: ' + error) if error else ''}

"""
        )


def solve_one(length_mm: float, args: argparse.Namespace) -> list[dict[str, str | float]]:
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    tag = tag_number(length_mm)
    case_name = f"front_vent_line_len_{tag}mm"
    project_path = PROJECT_DIR / f"digital_enclosure_front_vent_line_len_{tag}mm.cst"
    history_path = PROJECT_DIR / f"digital_enclosure_front_vent_line_len_{tag}mm_history.vba"
    history = make_history(length_mm, args)
    base.write_history_file(history_path, history)

    if args.history_only:
        append_log(length_mm, "history_only", project_path)
        return base.export_case_results(project_path, case_name, "history_only", "history only; solver not run")

    if args.export_only:
        rows = base.export_case_results(project_path, case_name, "solved", "")
        append_log(length_mm, "export_only", project_path)
        return rows

    de = base.connect_or_new()
    project = de.new_mws()
    try:
        for title, code in history:
            project.model3d.add_to_history(title, code)
        project.save(str(project_path), include_results=True, allow_overwrite=True)
        project.model3d.run_solver()
        project.save(str(project_path), include_results=True, allow_overwrite=True)
        project.close()
        rows = base.export_case_results(project_path, case_name, "solved", "")
        append_log(length_mm, "solver_run_completed", project_path)
        return rows
    except Exception as exc:
        append_log(length_mm, "failed", project_path, str(exc))
        return base.export_case_results(project_path, case_name, "failed", str(exc))
    finally:
        try:
            project.close()
        except Exception:
            pass


def parse_lengths(text: str) -> list[float]:
    lengths = [float(part.strip()) for part in text.split(",") if part.strip()]
    if not lengths:
        raise argparse.ArgumentTypeError("At least one length is required.")
    if any(length <= 0 for length in lengths):
        raise argparse.ArgumentTypeError("Line-source lengths must be positive.")
    return lengths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lengths-mm", type=parse_lengths, default=parse_lengths("90,180,360"))
    parser.add_argument("--freq-min-ghz", type=float, default=0.001)
    parser.add_argument("--freq-max-ghz", type=float, default=0.5)
    parser.add_argument("--tet-order", choices=["First", "Second"], default="First")
    parser.add_argument("--source-impedance-ohm", type=float, default=400.0)
    parser.add_argument("--history-only", action="store_true", help="Write VBA histories only.")
    parser.add_argument("--export-only", action="store_true", help="Export from already solved projects.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    all_rows: list[dict[str, str | float]] = []
    for length_mm in args.lengths_mm:
        print(f"=== line source length {length_mm:g} mm ===", flush=True)
        rows = solve_one(length_mm, args)
        all_rows.extend(rows)
        base.write_csv(SUMMARY, all_rows)
        solved = [row for row in rows if row["status"] == "solved"]
        if solved:
            top = max(solved, key=lambda row: float(row["max_abs_s"]))
            print(f"Top port: {top['port_label']} max_abs_s={top['max_abs_s']}", flush=True)
    print(f"Wrote summary: {SUMMARY}")


if __name__ == "__main__":
    main()
