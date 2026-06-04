"""Run real CST geometry variants for Q5 protection comparison.

This script does not use Python equivalent filtering as the Q5 conclusion.
It creates new CST 3D geometry variants from the same front_vent / Port 17
baseline chain used in Q4, runs the CST frequency-domain solver, and exports
new S(i,17) curves for direct comparison against the Q4 baseline.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
import traceback
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import cst.interface

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import run_enclosure_digital_board_field_sweep as base


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "cst_projects" / "protection_q5"
RESULT_DIR = ROOT / "results" / "protection_q5_cst"
FIG_DIR = ROOT / "reports" / "figures" / "protection_q5_cst"
REPORT = ROOT / "reports" / "核心报告2_CST真实对照.md"
LOG = ROOT / "reports" / "simulation_log.md"
BASELINE_SUMMARY = ROOT / "results" / "digital_enclosure_field_sweep" / "source_position_coupling_summary.csv"


@dataclass(frozen=True)
class Variant:
    name: str
    title: str
    description: str
    history_title: str
    history_code: str


def brick(name: str, component: str, material: str, xrange: tuple[float, float], yrange: tuple[float, float], zrange: tuple[float, float]) -> str:
    return base.brick(name, component, material, xrange, yrange, zrange)


def cyl_square_post(name: str, x: float, y: float, half: float, z0: float, z1: float, component: str = "Q5Grounding") -> str:
    return brick(name, component, "Copper_finite_conductivity", (x - half, x + half), (y - half, y + half), (z0, z1))


def q5_local_shield_mesh(params: dict) -> str:
    """Create a grounded copper mesh above the I2C/SPI sensitive region."""
    cu = params["board"]["copper_thickness_mm"]
    h = params["board"]["thickness_mm"]
    z_mesh0 = h + 5.0
    z_mesh1 = z_mesh0 + 0.12
    # Covers I2C ports around x=47..70, y=28..37 and SPI lines around x=-2..46, y=28..34.
    x0, x1 = -4.0, 73.0
    y0, y1 = 22.0, 39.0
    bar = 0.45
    chunks: list[str] = []
    # Perimeter and mesh bars. This is intentionally a mesh, not an aperture/front-panel change.
    for i, y in enumerate([y0, y0 + 4.0, y0 + 8.0, y0 + 12.0, y1], start=1):
        chunks.append(brick(f"q5_shield_mesh_xbar_{i}", "Q5LocalShieldMesh", "Copper_finite_conductivity", (x0, x1), (y - bar / 2, y + bar / 2), (z_mesh0, z_mesh1)))
    for i, x in enumerate([x0, 8.0, 20.0, 32.0, 44.0, 56.0, x1], start=1):
        chunks.append(brick(f"q5_shield_mesh_ybar_{i}", "Q5LocalShieldMesh", "Copper_finite_conductivity", (x - bar / 2, x + bar / 2), (y0, y1), (z_mesh0, z_mesh1)))
    # Ground posts tie the local shield to the bottom ground plane at the corners.
    for i, (x, y) in enumerate([(x0, y0), (x0, y1), (x1, y0), (x1, y1), (56.0, y1)], start=1):
        chunks.append(cyl_square_post(f"q5_shield_ground_post_{i}", x, y, 0.45, -cu, z_mesh1))
    return "\n\n".join(chunks)


def q5_guard_via_fence(params: dict) -> str:
    """Create top-side grounded guard traces and via fence around I2C/SPI lines."""
    cu = params["board"]["copper_thickness_mm"]
    h = params["board"]["thickness_mm"]
    z0, z1 = h, h + cu
    chunks: list[str] = []
    guard_w = 0.55
    # Guard rails around I2C SDA/SCL and SPI bus corridors.
    for name, y in [
        ("i2c_guard_upper", 34.8),
        ("i2c_guard_lower", 25.2),
        ("spi_guard_upper", 36.0),
        ("spi_guard_lower", 26.0),
    ]:
        if name.startswith("i2c"):
            xr = (46.0, 67.0)
        else:
            xr = (-3.0, 47.0)
        chunks.append(brick(name, "Q5GuardTraces", "Copper_finite_conductivity", xr, (y - guard_w / 2, y + guard_w / 2), (z0, z1)))
    # Short ties from guard rails to the top ground bus area, then down to bottom ground.
    for i, (x, y0, y1_) in enumerate([(48, 34.8, 42), (64, 34.8, 42), (0, 36, 42), (44, 36, 42)], start=1):
        chunks.append(brick(f"q5_guard_top_ground_tie_{i}", "Q5GuardTraces", "Copper_finite_conductivity", (x - guard_w / 2, x + guard_w / 2), tuple(sorted((y0, y1_))), (z0, z1)))
    # Via fence posts along both corridors.
    via_points: list[tuple[float, float]] = []
    for x in [46, 52, 58, 64, 67]:
        via_points.extend([(x, 34.8), (x, 25.2)])
    for x in [-3, 7, 17, 27, 37, 47]:
        via_points.extend([(x, 36.0), (x, 26.0)])
    for i, (x, y) in enumerate(via_points, start=1):
        chunks.append(cyl_square_post(f"q5_guard_via_{i:02d}", x, y, 0.28, -cu, z1))
    return "\n\n".join(chunks)


def q5_local_shield_can(params: dict) -> str:
    """Create a grounded partial shield can around the I2C/SPI region."""
    cu = params["board"]["copper_thickness_mm"]
    h = params["board"]["thickness_mm"]
    x0, x1 = -6.0, 75.0
    y0, y1 = 21.0, 40.0
    z0 = h + 2.8
    z1 = z0 + 0.18
    wall_bottom = h
    chunks = [
        brick("q5_shield_can_top", "Q5LocalShieldCan", "Copper_finite_conductivity", (x0, x1), (y0, y1), (z0, z1)),
        brick("q5_shield_can_front_wall", "Q5LocalShieldCan", "Copper_finite_conductivity", (x0, x1), (y1 - 0.4, y1), (wall_bottom, z1)),
        brick("q5_shield_can_back_wall", "Q5LocalShieldCan", "Copper_finite_conductivity", (x0, x1), (y0, y0 + 0.4), (wall_bottom, z1)),
        brick("q5_shield_can_left_wall", "Q5LocalShieldCan", "Copper_finite_conductivity", (x0, x0 + 0.4), (y0, y1), (wall_bottom, z1)),
        brick("q5_shield_can_right_wall", "Q5LocalShieldCan", "Copper_finite_conductivity", (x1 - 0.4, x1), (y0, y1), (wall_bottom, z1)),
    ]
    for i, (x, y) in enumerate([(x0, y0), (x0, y1), (x1, y0), (x1, y1), (52, y1), (20, y1)], start=1):
        chunks.append(cyl_square_post(f"q5_shield_can_ground_post_{i}", x, y, 0.45, -cu, z1))
    return "\n\n".join(chunks)


def q5_internal_absorber_sheet(params: dict) -> str:
    """Create a lossy absorber sheet inside the enclosure, in front of the PCB."""
    material = base.digital_board.material_block("Q5_lossy_absorber_sheet", 18.0, 0.65, (0.06, 0.06, 0.06), 0.15)
    chunks = [
        material,
        brick("q5_internal_absorber_main", "Q5InternalAbsorber", "Q5_lossy_absorber_sheet", (82.0, 84.0), (-48.0, 48.0), (2.0, 66.0)),
        brick("q5_internal_absorber_i2c_spi_thicker_zone", "Q5InternalAbsorber", "Q5_lossy_absorber_sheet", (80.0, 84.0), (20.0, 42.0), (0.0, 24.0)),
    ]
    return "\n\n".join(chunks)


def q5_internal_grounded_baffle(params: dict) -> str:
    """Create an internal grounded copper baffle between the front source and sensitive buses."""
    cu = params["board"]["copper_thickness_mm"]
    chunks = [
        # A vertical grounded copper plate in front of the I2C/SPI sensitive area.
        brick("q5_internal_grounded_baffle_plate", "Q5InternalGroundedBaffle", "Copper_finite_conductivity", (82.0, 82.25), (18.0, 44.0), (-cu, 54.0)),
        # Top and bottom straps make it a grounded chassis/board shield rather than a floating scatterer.
        brick("q5_baffle_bottom_ground_strap", "Q5InternalGroundedBaffle", "Copper_finite_conductivity", (80.0, 84.0), (18.0, 44.0), (-cu, 0.0)),
        brick("q5_baffle_top_chassis_strap", "Q5InternalGroundedBaffle", "Copper_finite_conductivity", (82.0, 100.0), (18.0, 44.0), (53.5, 54.0)),
    ]
    for i, y in enumerate([18.0, 24.0, 30.0, 36.0, 44.0], start=1):
        chunks.append(cyl_square_post(f"q5_baffle_ground_post_{i}", 82.0, y, 0.45, -cu, 54.0, "Q5InternalGroundedBaffle"))
    return "\n\n".join(chunks)


def variants(params: dict) -> dict[str, Variant]:
    mesh = q5_local_shield_mesh(params)
    fence = q5_guard_via_fence(params)
    can = q5_local_shield_can(params)
    absorber = q5_internal_absorber_sheet(params)
    baffle = q5_internal_grounded_baffle(params)
    return {
        "local_shield_mesh": Variant(
            "local_shield_mesh",
            "局部接地屏蔽网",
            "在I2C/SPI敏感区上方增加接地铜网格，并用接地柱连接到底层地。",
            "Python: add Q5 local grounded shield mesh",
            mesh,
        ),
        "guard_via_fence": Variant(
            "guard_via_fence",
            "接地护线和过孔围栏",
            "在I2C/SPI敏感走线两侧增加接地护线和接地过孔围栏。",
            "Python: add Q5 guard traces and via fence",
            fence,
        ),
        "local_shield_can": Variant(
            "local_shield_can",
            "局部接地屏蔽罩",
            "在I2C/SPI敏感区上方增加局部接地屏蔽罩，不改变前面板开孔。",
            "Python: add Q5 grounded local shield can",
            can,
        ),
        "mesh_plus_fence": Variant(
            "mesh_plus_fence",
            "局部屏蔽网加过孔围栏",
            "同时加入局部接地屏蔽网和接地护线/过孔围栏。",
            "Python: add Q5 local shield mesh and guard via fence",
            "\n\n".join([mesh, fence]),
        ),
        "internal_absorber_sheet": Variant(
            "internal_absorber_sheet",
            "机箱内部损耗吸收片",
            "在PCB前方、机箱内部增加损耗吸收材料片，不改变前面板开孔。",
            "Python: add Q5 internal lossy absorber sheet",
            absorber,
        ),
        "internal_grounded_baffle": Variant(
            "internal_grounded_baffle",
            "机箱内部接地挡板",
            "在PCB敏感区前方增加接地铜挡板，并用接地柱和顶部/底部搭接形成真实接地屏蔽结构。",
            "Python: add Q5 internal grounded baffle",
            baffle,
        ),
    }


def make_history(variant: Variant, args: argparse.Namespace) -> list[tuple[str, str]]:
    params = base.load_params()
    case = base.SOURCE_CASES["front_vent"]
    return [
        ("Python: set units", base.digital_board.unit_history()),
        ("Python: define digital PCB materials", base.digital_board.material_history(params)),
        ("Python: set open background", base.background_history()),
        ("Python: set open boundaries", base.boundary_history()),
        ("Python: create resized vented enclosure", base.enclosure_history()),
        ("Python: create full digital PCB inside enclosure", base.digital_board.geometry_history(params)),
        (variant.history_title, variant.history_code),
        ("Python: add conductive pads for board ports", base.port_pad_history(params)),
        ("Python: define digital PCB face ports", base.board_port_history(params)),
        ("Python: define external enclosure source", base.source_history(case, args.source_impedance_ohm)),
        ("Python: set frequency-domain solver", base.solver_history(args.freq_min_ghz, args.freq_max_ghz, args.tet_order)),
    ]


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def read_baseline_front_rows() -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    with BASELINE_SUMMARY.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["case"] == "front_vent":
                rows[row["port_label"]] = row
    return rows


def append_log(message: str) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(message + "\n")


def build_solve_export(variant: Variant, args: argparse.Namespace) -> tuple[Path, str, str, list[dict[str, object]]]:
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    project_path = PROJECT_DIR / f"q5_{variant.name}_front_vent.cst"
    history_path = PROJECT_DIR / f"q5_{variant.name}_front_vent_history.vba"
    history = make_history(variant, args)
    base.write_history_file(history_path, history)
    case_name = f"q5_{variant.name}"

    if args.history_only:
        rows = base.export_case_results(project_path, case_name, "history_only", "")
        return project_path, "history_only", "", rows

    status = "failed"
    error = ""
    project = None
    try:
        de = base.connect_or_new()
        project = de.new_mws()
        for title, code in history:
            print(f"[{case_name}] {title}", flush=True)
            project.model3d.add_to_history(title, code)
        project.save(str(project_path), include_results=False, allow_overwrite=True)
        print(f"[{case_name}] running CST frequency-domain solver...", flush=True)
        project.model3d.run_solver()
        project.save(str(project_path), include_results=True, allow_overwrite=True)
        status = "solved"
    except Exception as exc:  # noqa: BLE001 - preserve CST error.
        error = f"{exc}\n{traceback.format_exc()}"
        try:
            if project is not None:
                project.save(str(project_path), include_results=True, allow_overwrite=True)
        except Exception:
            pass
    finally:
        try:
            if project is not None:
                project.close()
        except Exception:
            pass

    old_result_dir = base.RESULT_DIR
    try:
        base.RESULT_DIR = RESULT_DIR
        rows = base.export_case_results(project_path, case_name, status, error)
    finally:
        base.RESULT_DIR = old_result_dir
    return project_path, status, error, rows


def write_comparison_report(all_rows: list[dict[str, object]], selected: list[Variant]) -> None:
    baseline = read_baseline_front_rows()
    solved = [row for row in all_rows if row.get("status") == "solved"]
    table = [
        "| 变体 | 端口 | 第四问基准max|S(i,17)| | 防护后max|S(i,17)| | 变化比例 | 状态 |",
        "|---|---|---:|---:|---:|---|",
    ]
    for row in all_rows:
        label = str(row["port_label"])
        base_row = baseline.get(label)
        base_s = float(base_row["max_abs_s"]) if base_row else math.nan
        new_s = float(row["max_abs_s"]) if row["status"] == "solved" else math.nan
        change = (new_s / base_s - 1.0) if base_s and not math.isnan(new_s) else math.nan
        table.append(
            f"| {row['case']} | {label} | {base_s:.6g} | {new_s:.6g} | {change * 100:.2f}% | {row['status']} |"
        )
    variant_lines = [f"- `{v.name}`：{v.description}" for v in selected]
    REPORT.write_text(
        "\n".join(
            [
                "# 核心报告2_CST真实对照",
                "",
                "本文件只记录真实CST几何变体的求解和导出结果。这里不使用Python等效滤波结果作为结论。",
                "",
                "所有变体均固定第四问的front入射和外部源端口17，不改变第三问负责的前面板开孔结构。",
                "",
                "## 本轮CST几何变体",
                "",
                *variant_lines,
                "",
                "## CST S参数对比",
                "",
                "\n".join(table),
                "",
                "## 输出证据",
                "",
                f"- CST工程目录：`{PROJECT_DIR.relative_to(ROOT)}`",
                f"- History文件：`{PROJECT_DIR.relative_to(ROOT)}/*_history.vba`",
                f"- 导出S参数目录：`{RESULT_DIR.relative_to(ROOT)}`",
                f"- 汇总CSV：`{(RESULT_DIR / 'cst_protection_summary.csv').relative_to(ROOT)}`",
                "",
                "只有状态为`solved`且存在对应S参数CSV的行，才能作为第五问CST防护实验结论使用。",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variants", default="local_shield_mesh,guard_via_fence", help="Comma-separated Q5 CST variants.")
    parser.add_argument("--freq-min-ghz", type=float, default=0.001)
    parser.add_argument("--freq-max-ghz", type=float, default=0.5)
    parser.add_argument("--tet-order", choices=["First", "Second"], default="First")
    parser.add_argument("--source-impedance-ohm", type=float, default=400.0)
    parser.add_argument("--history-only", action="store_true")
    parser.add_argument("--export-only", action="store_true", help="Export results from already solved CST projects.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    params = base.load_params()
    variant_map = variants(params)
    names = [name.strip() for name in args.variants.split(",") if name.strip()]
    unknown = [name for name in names if name not in variant_map]
    if unknown:
        raise SystemExit(f"Unknown Q5 CST variant(s): {', '.join(unknown)}")
    selected = [variant_map[name] for name in names]

    all_rows: list[dict[str, object]] = []
    if args.export_only:
        old_result_dir = base.RESULT_DIR
        try:
            base.RESULT_DIR = RESULT_DIR
            for variant in selected:
                project_path = PROJECT_DIR / f"q5_{variant.name}_front_vent.cst"
                all_rows.extend(base.export_case_results(project_path, f"q5_{variant.name}", "solved", ""))
        finally:
            base.RESULT_DIR = old_result_dir
    else:
        for variant in selected:
            print(f"=== Q5 CST variant: {variant.name} ===", flush=True)
            project_path, status, error, rows = build_solve_export(variant, args)
            all_rows.extend(rows)
            append_log(
                f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - run_q5_cst_protection_variants.py

- Variant: `{variant.name}` ({variant.title})
- Output CST project path: `{project_path.relative_to(ROOT)}`
- Output result path: `{RESULT_DIR.relative_to(ROOT)}`
- Status: {status}
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. {('Error: ' + error.replace(chr(10), ' ')[:500]) if error else ''}
"""
            )

    write_csv(RESULT_DIR / "cst_protection_summary.csv", all_rows)
    write_comparison_report(all_rows, selected)
    print(f"Wrote CST summary: {RESULT_DIR / 'cst_protection_summary.csv'}")
    print(f"Wrote CST report: {REPORT}")


if __name__ == "__main__":
    main()
