"""Build and solve the front_vent 100 kHz frequency-domain validation case."""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import run_enclosure_digital_board_field_sweep as base


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "cst_projects" / "digital_enclosure_field_sweep"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
LOG = ROOT / "reports" / "simulation_log.md"
CASE_NAME = "front_vent_100khz"
SUMMARY = RESULT_DIR / "front_vent_100khz_coupling_summary.csv"


def append_log(status: str, error: str = "") -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - build_front_vent_100khz_fd.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_100khz.cst`
- Output result path: `results/digital_enclosure_field_sweep/front_vent_100khz_coupling_summary.csv`
- Major changes: solved the front_vent frequency-domain validation case with the lower sweep bound set to 0.0001 GHz.
- Success/failure: {status}
- Known limitations or warnings: this is a frequency-domain low-bound validation of the existing small-dipole source model, not a replacement for the line-source or plane-wave source models.{(' Error: ' + error) if error else ''}

"""
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freq-min-ghz", type=float, default=0.0001)
    parser.add_argument("--freq-max-ghz", type=float, default=0.5)
    parser.add_argument("--tet-order", choices=["First", "Second"], default="First")
    parser.add_argument("--source-impedance-ohm", type=float, default=400.0)
    parser.add_argument("--history-only", action="store_true")
    parser.add_argument("--export-only", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    project_path = PROJECT_DIR / "digital_enclosure_front_vent_100khz.cst"
    history_path = PROJECT_DIR / "digital_enclosure_front_vent_100khz_history.vba"
    params = base.load_params()
    history = base.make_history(
        params,
        base.SOURCE_CASES["front_vent"],
        args.freq_min_ghz,
        args.freq_max_ghz,
        args.tet_order,
        args.source_impedance_ohm,
    )
    base.write_history_file(history_path, history)

    if args.history_only:
        append_log("history_only")
        print(f"Wrote history: {history_path}")
        return

    if args.export_only:
        rows = base.export_case_results(project_path, CASE_NAME, "solved", "")
        base.write_csv(SUMMARY, rows)
        append_log("export_only")
        print(f"Wrote summary: {SUMMARY}")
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
        rows = base.export_case_results(project_path, CASE_NAME, "solved", "")
        base.write_csv(SUMMARY, rows)
        append_log("solver_run_completed")
        print(f"Saved project: {project_path}")
        print(f"Wrote summary: {SUMMARY}")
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
