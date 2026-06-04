"""Build the front-vent frequency-domain line-source variant.

This is a source-model upgrade for Q4/Q5. It keeps the existing enclosure,
digital PCB, ports 1..16, frequency-domain solver settings, and FFT
convolution pipeline. Only the external source geometry changes:

    small 2 mm port-17 dipole -> 10 mm radius, 360 mm long copper cylinder
    + localized port-17 feed at the bottom of the cylinder.

The feed is intentionally kept as port 17 so the result remains an S(i,17)
transfer-function solve and can be reused by the existing convolution scripts.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import run_enclosure_digital_board_field_sweep as base


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "cst_projects" / "digital_enclosure_field_sweep"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
LOG = ROOT / "reports" / "simulation_log.md"
LINE_SOURCE_CASE = "front_vent_line_source"
LINE_SOURCE_SUMMARY = RESULT_DIR / "line_source_coupling_summary.csv"


def cylinder(
    name: str,
    component: str,
    material: str,
    axis: str,
    center_a: float,
    center_b: float,
    zrange: tuple[float, float],
    radius_mm: float,
) -> str:
    """Return CST VBA for a vertical cylinder.

    For Axis "z", Xcenter/Ycenter are used. The front_vent line-source case is
    vertical, matching the midterm-report lightning-channel definition.
    """
    if axis.lower() != "z":
        raise ValueError("This line-source helper currently supports only a z-axis cylinder.")
    return base.block(
        "Cylinder",
        [
            ".Reset",
            f".Name {base.q(name)}",
            f".Component {base.q(component)}",
            f".Material {base.q(material)}",
            '.Axis "z"',
            f".Xcenter {base.q(center_a)}",
            f".Ycenter {base.q(center_b)}",
            f".Zrange {base.q(zrange[0])}, {base.q(zrange[1])}",
            f".OuterRadius {base.q(radius_mm)}",
            '.InnerRadius "0"',
            '.Segments "32"',
            ".Create",
        ],
    )


def line_source_history(source_impedance_ohm: float) -> str:
    """Create a copper line source and retain port 17 as the feed terminal."""
    x = 107.5
    y = 0.0
    z0 = -10.0
    z1 = 350.0
    radius = 10.0

    line = cylinder(
        "line_source_channel_r10mm",
        "ExternalLineSource",
        "Copper_finite_conductivity",
        "z",
        x,
        y,
        (z0, z1),
        radius,
    )

    # Localized bottom feed. CST Coil Segment syntax is solver-specific; for
    # this HF S-parameter workflow, a discrete port keeps the excitation as
    # S(i,17), which is the quantity required by the existing convolution code.
    feed_pad = base.brick(
        "line_source_feed_reference",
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
            '.Label "front_vent_line_source_bottom_feed"',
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


def make_line_source_history(args: argparse.Namespace) -> list[tuple[str, str]]:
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
        ("Python: define 10 mm radius, 360 mm long copper line source at front vent", line_source_history(args.source_impedance_ohm)),
        ("Python: set frequency-domain solver", base.solver_history(args.freq_min_ghz, args.freq_max_ghz, args.tet_order)),
    ]


def append_log(status: str, error: str = "") -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - build_front_vent_line_source_fd.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: prepared the frequency-domain front_vent line-source variant by replacing the 2 mm source dipole with a 10 mm radius, 360 mm long copper cylinder and a localized bottom feed kept as port 17.
- Success/failure: {status}
- Exported summary: `results/digital_enclosure_field_sweep/line_source_coupling_summary.csv`
- Known limitations or warnings: this entry does not by itself prove a solved S(i,17) result unless the CST frequency-domain solver is run and exported successfully.{(' Error: ' + error) if error else ''}

"""
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freq-min-ghz", type=float, default=0.001)
    parser.add_argument("--freq-max-ghz", type=float, default=0.5)
    parser.add_argument("--tet-order", choices=["First", "Second"], default="First")
    parser.add_argument("--source-impedance-ohm", type=float, default=400.0)
    parser.add_argument("--history-only", action="store_true", help="Write VBA history only.")
    parser.add_argument("--export-only", action="store_true", help="Export S(i,17) from an already solved project.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    history_path = PROJECT_DIR / "digital_enclosure_front_vent_line_source_history.vba"
    project_path = PROJECT_DIR / "digital_enclosure_front_vent_line_source.cst"
    history = make_line_source_history(args)
    base.write_history_file(history_path, history)

    if args.export_only:
        rows = base.export_case_results(project_path, LINE_SOURCE_CASE, "solved", "")
        base.write_csv(LINE_SOURCE_SUMMARY, rows)
        append_log("export_only")
        print(f"Wrote summary: {LINE_SOURCE_SUMMARY}")
        return

    if args.history_only:
        append_log("history_only")
        print(f"Wrote history: {history_path}")
        return

    de = base.connect_or_new()
    project = de.new_mws()
    try:
        for title, code in history:
            project.model3d.add_to_history(title, code)
        project.save(str(project_path), include_results=True, allow_overwrite=True)
        project.model3d.run_solver()
        project.save(str(project_path), include_results=True, allow_overwrite=True)
        project.close()
        rows = base.export_case_results(project_path, LINE_SOURCE_CASE, "solved", "")
        base.write_csv(LINE_SOURCE_SUMMARY, rows)
        append_log("solver_run_completed")
        print(f"Saved project: {project_path}")
        print(f"Wrote summary: {LINE_SOURCE_SUMMARY}")
    except Exception as exc:
        append_log("failed", str(exc))
        raise
    finally:
        try:
            project.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
