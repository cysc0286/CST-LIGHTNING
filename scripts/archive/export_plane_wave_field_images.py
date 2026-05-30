"""Export solved CST plane-wave field monitor images.

This script uses the CST GUI automation interface, not a reconstructed Python
plot.  It only exports images for field monitor tree items that already exist
in a solved CST project.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cst.interface


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROJECT = (
    ROOT
    / "cst_projects"
    / "plane_wave_critical_field"
    / "digital_enclosure_plane_wave_front_normal_z_pol_clean005_8probe_2mon.cst"
)
DEFAULT_OUT = ROOT / "results" / "plane_wave_critical_field" / "field_monitor_images"


def export_images(project_path: Path, output_dir: Path, width: int, height: int) -> list[Path]:
    project_path = project_path.resolve()
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    design_env = cst.interface.DesignEnvironment()
    project = design_env.open_project(str(project_path))
    exported: list[Path] = []
    try:
        items = [
            item
            for item in project.model3d.get_tree_items()
            if item.startswith("2D/3D Results\\") and " [pw]" in item
        ]
        for item in items:
            project.model3d.SelectTreeItem(item)
            try:
                project.model3d.Plot.ResetZoom()
                project.model3d.Plot.ZoomToStructure()
                project.model3d.Plot.Update()
            except RuntimeError:
                pass
            safe_name = (
                item.replace("2D/3D Results\\", "")
                .replace("\\", "_")
                .replace("/", "_")
                .replace(" ", "_")
                .replace("[", "")
                .replace("]", "")
            )
            out = output_dir / f"{safe_name}.png"
            project.model3d.Plot2D3D.ExportImage(str(out), width, height)
            exported.append(out)
    finally:
        try:
            project.close()
        finally:
            design_env.close()
    return exported


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--height", type=int, default=768)
    args = parser.parse_args()

    exported = export_images(args.project, args.output_dir, args.width, args.height)
    if not exported:
        raise SystemExit(f"No CST plane-wave field monitor images found in {args.project}")
    for path in exported:
        print(path)


if __name__ == "__main__":
    main()
