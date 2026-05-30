"""Export CST E-field cutplane images for the plane-wave report."""

from __future__ import annotations

import argparse
from pathlib import Path

import cst.interface


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROJECT = (
    ROOT
    / "cst_projects"
    / "plane_wave_critical_field"
    / "digital_enclosure_plane_wave_front_normal_z_pol_clean005_16probe_4mon_hfield.cst"
)
DEFAULT_OUT = ROOT / "results" / "plane_wave_critical_field" / "field_monitor_images" / "cutplanes"


def export_cutplane(
    project,
    tree_item: str,
    plane_normal: str,
    plane_coordinate_mm: float,
    output_path: Path,
    width: int,
    height: int,
) -> None:
    project.model3d.SelectTreeItem(tree_item)
    project.model3d.ScalarPlot3D.Type("contour")
    project.model3d.ScalarPlot3D.SetComponent("Abs")
    project.model3d.ScalarPlot2D.Type("contour")
    project.model3d.ScalarPlot2D.SetComponent("Abs")
    project.model3d.ScalarPlot2D.PlaneNormal(plane_normal)
    project.model3d.ScalarPlot2D.PlaneCoordinate(plane_coordinate_mm)
    try:
        project.model3d.Plot.Update()
    except RuntimeError:
        pass
    project.model3d.Plot2D3D.ExportImage(str(output_path), width, height)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--height", type=int, default=768)
    parser.add_argument("--pcb-z-mm", type=float, default=2.05)
    args = parser.parse_args()

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    design_env = cst.interface.DesignEnvironment()
    project = design_env.open_project(str(args.project.resolve()))
    try:
        field_items = {
            "001": "2D/3D Results\\E-Field\\PW E-field 0.001GHz [pw]",
            "025": "2D/3D Results\\E-Field\\PW E-field 0.025GHz [pw]",
            "050": "2D/3D Results\\E-Field\\PW E-field 0.05GHz [pw]",
        }
        export_cutplane(
            project,
            field_items["001"],
            "x",
            0.0,
            output_dir / "EField_001GHz_yz_center_x0.png",
            args.width,
            args.height,
        )
        export_cutplane(
            project,
            field_items["050"],
            "x",
            0.0,
            output_dir / "EField_050GHz_yz_center_x0.png",
            args.width,
            args.height,
        )
        for tag, item in field_items.items():
            export_cutplane(
                project,
                item,
                "z",
                args.pcb_z_mm,
                output_dir / f"EField_{tag}GHz_xy_pcb_z{args.pcb_z_mm:g}mm.png",
                args.width,
                args.height,
            )
    finally:
        try:
            project.close()
        finally:
            design_env.close()

    for path in sorted(output_dir.glob("*.png")):
        print(path)


if __name__ == "__main__":
    main()
