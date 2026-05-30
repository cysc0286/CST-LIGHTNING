"""Build/run the low-frequency front_vent TD model for hybrid TD+FD synthesis.

This is a thin, project-specific entry point around
run_reduced_front_vent_td_validation.py. It fixes the low-frequency settings
requested in docs/goal_prompt_hybrid_td_fd.md and writes TD waveforms to
results/digital_enclosure_field_sweep/td_waveforms_lowfreq/.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from argparse import Namespace
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import run_reduced_front_vent_td_validation as reduced


PROJECT_DIR = ROOT / "cst_projects" / "td_lowfreq"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "td_waveforms_lowfreq"
REPORT = ROOT / "reports" / "phase3_lowfreq_front_vent_td.md"


def make_args(cli: argparse.Namespace) -> Namespace:
    return Namespace(
        tag=cli.tag,
        run_solver=cli.run_solver,
        discretizer_only=cli.discretizer_only,
        export_only=cli.export_only,
        freq_max_ghz=cli.freq_max_ghz,
        total_us=cli.total_us,
        rise_us=cli.rise_us,
        fall_us=cli.fall_us,
        source_impedance_ohm=400.0,
        source_electrode_half_mm=cli.source_electrode_half_mm,
        source_electrode_len_mm=cli.source_electrode_len_mm,
        pad_mm=cli.pad_mm,
        port_half_edge_mm=cli.port_half_edge_mm,
        steps_per_wave_near=cli.steps_per_wave_near,
        steps_per_wave_far=cli.steps_per_wave_far,
        steps_per_box_near=cli.steps_per_box_near,
        steps_per_box_far=cli.steps_per_box_far,
    )


def rename_exports() -> None:
    if not RESULT_DIR.exists():
        return
    for path in RESULT_DIR.glob("front_vent_reduced_port*_v_t.csv"):
        target = path.with_name(path.name.replace("front_vent_reduced_", "front_vent_lowfreq_"))
        shutil.copy2(path, target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="lowfreq")
    parser.add_argument("--run-solver", action="store_true")
    parser.add_argument("--discretizer-only", action="store_true")
    parser.add_argument("--export-only", action="store_true")
    parser.add_argument("--freq-max-ghz", type=float, default=0.005)
    parser.add_argument("--total-us", type=float, default=50.0)
    parser.add_argument("--rise-us", type=float, default=1.0)
    parser.add_argument("--fall-us", type=float, default=20.0)
    parser.add_argument("--source-electrode-half-mm", type=float, default=5.0)
    parser.add_argument("--source-electrode-len-mm", type=float, default=5.0)
    parser.add_argument("--pad-mm", type=float, default=12.0)
    parser.add_argument("--port-half-edge-mm", type=float, default=6.0)
    parser.add_argument("--steps-per-wave-near", type=float, default=5.0)
    parser.add_argument("--steps-per-wave-far", type=float, default=10.0)
    parser.add_argument("--steps-per-box-near", type=float, default=8.0)
    parser.add_argument("--steps-per-box-far", type=float, default=12.0)
    cli = parser.parse_args()

    reduced.PROJECT_DIR = PROJECT_DIR
    reduced.RESULT_DIR = RESULT_DIR
    reduced.REPORT = REPORT

    args = make_args(cli)
    if args.export_only:
        ok, status = True, f"export-only for {reduced.output_project(args)}"
    else:
        ok, status = reduced.build_and_run(args)

    exported: list[str] = []
    warnings: list[str] = []
    if args.export_only or (ok and args.run_solver and not args.discretizer_only):
        exported, warnings = reduced.export_waveforms(reduced.output_project(args))
        rename_exports()

    reduced.write_report(args, ok, status, exported, warnings)
    reduced.append_log(args, ok, status, exported)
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
