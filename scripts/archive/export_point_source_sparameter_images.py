"""Export CST 1D S-parameter plots for the point-source report."""

from __future__ import annotations

import argparse
from pathlib import Path

import cst.interface


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "reports" / "figures" / "digital_enclosure_field_sweep" / "cst_direct"

PORTS = {
    "I2C_SDA": 5,
    "I2C_SCL": 6,
    "ACTUATOR_OUT": 9,
    "SPI_MOSI": 13,
}


def export_sparameter_images(project_path: Path, prefix: str, output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    design_env = cst.interface.DesignEnvironment()
    project = design_env.open_project(str(project_path.resolve()))
    exported: list[Path] = []
    try:
        for label, port in PORTS.items():
            item = f"1D Results\\S-Parameters\\S{port},17"
            if not project.model3d.SelectTreeItem(item):
                raise RuntimeError(f"Cannot select CST result tree item: {item}")
            try:
                project.model3d.Plot1D.ResetView()
            except RuntimeError:
                pass
            output = output_dir / f"{prefix}_S{port}_17_{label}.png"
            project.model3d.Plot1D.ExportImage(str(output), 1200, 800)
            exported.append(output)
    finally:
        try:
            project.close()
        finally:
            design_env.close()
    return exported


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--output-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    for path in export_sparameter_images(args.project, args.prefix, args.output_dir):
        print(path)


if __name__ == "__main__":
    main()
