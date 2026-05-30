"""Export CST plane-wave E-field probe curves through GUI ASCIIExport.

This is a fallback for solved CST projects whose probe result tree exists but
``cst.results`` cannot open the run-id result items.  CST exports probe
amplitudes as dB; this script converts them back to linear Ez per 1 V/m
incident field.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
from pathlib import Path

import cst.interface


ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results" / "plane_wave_critical_field"


def parse_ascii_export(path: Path) -> list[tuple[float, float]]:
    rows: list[tuple[float, float]] = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.split()
        if len(parts) != 2:
            continue
        try:
            freq = float(parts[0])
            value_db = float(parts[1])
        except ValueError:
            continue
        rows.append((freq, 10.0 ** (value_db / 20.0)))
    if not rows:
        raise ValueError(f"No numeric rows exported from {path}")
    return rows


def export_case(project_path: Path, case: str, output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = output_dir / "_ascii_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    design_env = cst.interface.DesignEnvironment()
    project = design_env.open_project(str(project_path.resolve()))
    exported: list[Path] = []
    try:
        items = [
            item
            for item in project.model3d.get_tree_items()
            if item.startswith("1D Results\\Probes\\E-Field\\") and item.endswith("_Ez [pw]")
        ]
        if not items:
            raise ValueError(f"No Ez probe tree items found in {project_path}")
        for item in sorted(items):
            probe_name = item.split("\\")[-1].replace(" [pw]", "")
            if not re.match(r"^[A-Za-z0-9_]+_Ez$", probe_name):
                continue
            project.model3d.SelectTreeItem(item)
            ascii_path = tmp_dir / f"{case}_{probe_name}.txt"
            project.model3d.ASCIIExport.Reset()
            project.model3d.ASCIIExport.FileName(str(ascii_path))
            project.model3d.ASCIIExport.Execute()
            rows = parse_ascii_export(ascii_path)
            csv_path = output_dir / f"{case}_{probe_name}.csv"
            with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["freq_ghz", "real_ez_per_vpm", "imag_ez_per_vpm", "abs_ez_per_vpm"])
                for freq, value in rows:
                    writer.writerow([freq, value, 0.0, value])
            exported.append(csv_path)
    finally:
        try:
            project.close()
        finally:
            design_env.close()
    return exported


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=RESULT_DIR)
    args = parser.parse_args()
    exported = export_case(args.project, args.case, args.output_dir)
    for path in exported:
        print(path)


if __name__ == "__main__":
    main()
