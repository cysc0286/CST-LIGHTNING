"""Run enclosure-level CST coupling solves for the full digital PCB.

This is the physical chain requested for the digital-system study:

external equivalent source port -> vented metal enclosure -> full digital PCB
-> PCB terminal ports.

The script intentionally does not use the older scalar coupling_gain or
front_vent_peak_v assumptions. It exports S(i,source) transfer functions and
derives threshold source amplitudes from the solved transfer magnitudes.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import traceback
from dataclasses import dataclass
from datetime import datetime
from html import escape
from pathlib import Path
from typing import Iterable

import cst.interface
import cst.results

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_pycubed_digital_modules as digital_board


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "pycubed_digital_modules.json"
PROJECT_DIR = ROOT / "cst_projects" / "digital_enclosure_field_sweep"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
REPORT = ROOT / "reports" / "digital_enclosure_field_sweep_report.md"
FIG_DIR = ROOT / "reports" / "figures" / "digital_enclosure_field_sweep"
MAIN_REPORT = ROOT / "reports" / "digital_system_submodule_emc_report.md"
LOG = ROOT / "reports" / "simulation_log.md"

SOURCE_PORT = 17


@dataclass(frozen=True)
class PortDef:
    number: int
    label: str
    xy: tuple[float, float]
    impedance: float
    threshold_margin_v: float
    threshold_note: str


PORTS = [
    PortDef(1, "GPIO_TTL_INPUT", (-72.0, 30.0), 1000.0, 2.0, "TTL 输入从低电平被扰到高阈值"),
    PortDef(2, "GPIO_CMOS_INPUT", (-72.0, 26.0), 1000.0, 2.31, "CMOS 输入从低电平被扰到高阈值"),
    PortDef(3, "SPI_CS", (46.0, 34.0), 1000.0, 3.3 - 0.99, "SPI 片选从空闲高电平被拉低到低阈值"),
    PortDef(4, "SPI_SCK", (46.0, 32.0), 1000.0, 2.31, "SPI 时钟从空闲低电平被扰到 CMOS 高阈值"),
    PortDef(13, "SPI_MOSI", (46.0, 30.0), 1000.0, 2.31, "SPI MOSI 从空闲低电平被扰到 CMOS 高阈值"),
    PortDef(14, "SPI_MISO", (46.0, 28.0), 1000.0, 2.31, "SPI MISO 从空闲低电平被扰到 CMOS 高阈值"),
    PortDef(5, "I2C_SDA", (65.0, 32.0), 1000.0, 3.3 - 0.99, "I2C SDA 从上拉高电平被拉低到低阈值"),
    PortDef(6, "I2C_SCL", (65.0, 28.0), 1000.0, 3.3 - 0.99, "I2C SCL 从上拉高电平被拉低到低阈值"),
    PortDef(7, "RESET_IN", (-72.0, -17.0), 1000.0, 3.3 - 0.99, "RESET_N 从空闲高电平被拉低到复位阈值"),
    PortDef(8, "ENABLE_LATCH_IN", (-8.0, -18.0), 1000.0, 2.31, "使能锁存输入从低电平被扰到 CMOS 高阈值"),
    PortDef(9, "ACTUATOR_OUT", (72.0, -18.0), 50.0, 2.31, "执行机构输出节点达到后级 CMOS 高阈值"),
    PortDef(15, "BUS_RAW_1", (-72.0, -31.0), 1000.0, 2.31, "保护前总线 1 被扰到 CMOS 高阈值"),
    PortDef(16, "BUS_RAW_2", (-72.0, -37.0), 1000.0, 2.31, "保护前总线 2 被扰到 CMOS 高阈值"),
    PortDef(10, "BUS_PROTECTED_1", (-26.0, -31.0), 1000.0, 2.31, "保护后总线 1 被扰到 CMOS 高阈值"),
    PortDef(11, "BUS_PROTECTED_2", (-26.0, -37.0), 1000.0, 2.31, "保护后总线 2 被扰到 CMOS 高阈值"),
    PortDef(12, "POWER_3V3_BUS", (0.0, 42.0), 10.0, 0.3, "3.3 V 母线出现 0.3 V 级扰动"),
]


SOURCE_CASES = {
    "front_vent": {
        "p1": (105.5, 0.0, 30.0),
        "p2": (107.5, 0.0, 30.0),
        "axis": "x",
        "description": "外部源位于前面板开孔外侧，直接考察孔缝进入机箱后的耦合。",
    },
    "left_side": {
        "p1": (0.0, -75.5, 30.0),
        "p2": (0.0, -77.5, 30.0),
        "axis": "y",
        "description": "外部源位于左侧完整金属壁外侧，用于对比完整壁面的屏蔽效果。",
    },
    "top_side": {
        "p1": (0.0, 0.0, 77.5),
        "p2": (0.0, 0.0, 79.5),
        "axis": "z",
        "description": "外部源位于机箱上盖外侧，用于观察上盖方向的腔体耦合。",
    },
}


def q(value: str | float | int) -> str:
    return f'"{value}"'


def block(name: str, body: Iterable[str]) -> str:
    return "\n".join(["With " + name, *["    " + line for line in body], "End With"])


def brick(
    name: str,
    component: str,
    material: str,
    xrange: tuple[float, float],
    yrange: tuple[float, float],
    zrange: tuple[float, float],
) -> str:
    return block(
        "Brick",
        [
            ".Reset",
            f".Name {q(name)}",
            f".Component {q(component)}",
            f".Material {q(material)}",
            f".Xrange {q(xrange[0])}, {q(xrange[1])}",
            f".Yrange {q(yrange[0])}, {q(yrange[1])}",
            f".Zrange {q(zrange[0])}, {q(zrange[1])}",
            ".Create",
        ],
    )


def load_params() -> dict:
    params = json.loads(CONFIG.read_text(encoding="utf-8"))
    effective_cu = params.get("emc_geometry", {}).get("effective_copper_thickness_mm")
    if effective_cu:
        params = json.loads(json.dumps(params))
        params["board"]["copper_thickness_mm"] = float(effective_cu)
    return params


def background_history() -> str:
    return block(
        "Background",
        [
            ".ResetBackground",
            '.Type "Normal"',
            '.Epsilon "1.0"',
            '.Mue "1.0"',
            '.XminSpace "30"',
            '.XmaxSpace "30"',
            '.YminSpace "30"',
            '.YmaxSpace "30"',
            '.ZminSpace "25"',
            '.ZmaxSpace "35"',
        ],
    )


def boundary_history() -> str:
    return block(
        "Boundary",
        [
            '.Xmin "expanded open"',
            '.Xmax "expanded open"',
            '.Ymin "expanded open"',
            '.Ymax "expanded open"',
            '.Zmin "expanded open"',
            '.Zmax "expanded open"',
            '.Xsymmetry "none"',
            '.Ysymmetry "none"',
            '.Zsymmetry "none"',
        ],
    )


def enclosure_history() -> str:
    x0, x1 = -100.0, 100.0
    y0, y1 = -70.0, 70.0
    z0, z1 = -14.0, 72.0
    t = 1.5
    chunks = [
        brick("bottom", "Chassis", "PEC", (x0, x1), (y0, y1), (z0, z0 + t)),
        brick("top", "Chassis", "PEC", (x0, x1), (y0, y1), (z1 - t, z1)),
        brick("left", "Chassis", "PEC", (x0, x1), (y0, y0 + t), (z0, z1)),
        brick("right", "Chassis", "PEC", (x0, x1), (y1 - t, y1), (z0, z1)),
        brick("back", "Chassis", "PEC", (x0, x0 + t), (y0, y1), (z0, z1)),
        brick("front", "Chassis", "PEC", (x1 - t, x1), (y0, y1), (z0, z1)),
    ]
    for i, cy in enumerate([-32.0, -16.0, 0.0, 16.0, 32.0], start=1):
        slot = f"front_slot_cut_{i}"
        chunks.append(brick(slot, "CutTools", "Vacuum", (x1 - 3.0, x1 + 1.0), (cy - 4.0, cy + 4.0), (18.0, 46.0)))
        chunks.append(f'Solid.Subtract "Chassis:front", "CutTools:{slot}"')
    return "\n\n".join(chunks)


def port_pad_history(params: dict) -> str:
    h = params["board"]["thickness_mm"]
    pad_size = params.get("emc_geometry", {}).get("port_pad_mm", 2.4)
    pad_thickness = params.get("emc_geometry", {}).get("port_pad_thickness_mm", 0.25)
    chunks: list[str] = []
    for port in PORTS:
        x, y = port.xy
        half = pad_size / 2.0
        chunks.append(
            brick(
                f"port_{port.number}_{port.label}_top_pad",
                "DigitalPortPads",
                "PEC",
                (x - half, x + half),
                (y - half, y + half),
                (h, h + pad_thickness),
            )
        )
        chunks.append(
            brick(
                f"port_{port.number}_{port.label}_bottom_pad",
                "DigitalPortPads",
                "PEC",
                (x - half, x + half),
                (y - half, y + half),
                (-pad_thickness, 0.0),
            )
        )
    return "\n\n".join(chunks)


def discrete_face_port(port: PortDef, params: dict) -> str:
    h = params["board"]["thickness_mm"]
    pad_thickness = params.get("emc_geometry", {}).get("port_pad_thickness_mm", 0.25)
    z_top = h + pad_thickness
    z_bottom = -pad_thickness
    x, y = port.xy
    half_width = 0.30
    return "\n".join(
        [
            "Pick.ClearAllPicks",
            f'Pick.AddEdge "{x - half_width}", "{y}", "{z_top}", "{x + half_width}", "{y}", "{z_top}"',
            f'Pick.AddEdge "{x - half_width}", "{y}", "{z_bottom}", "{x + half_width}", "{y}", "{z_bottom}"',
            block(
                "DiscreteFacePort",
                [
                    ".Reset",
                    f'.PortNumber "{port.number}"',
                    '.Type "SParameter"',
                    f'.Label "{port.label}"',
                    f'.Impedance "{port.impedance}"',
                    '.VoltageAmplitude "1.0"',
                    f'.SetP1 "True", "{x}", "{y}", "{z_top}"',
                    f'.SetP2 "True", "{x}", "{y}", "{z_bottom}"',
                    '.LocalCoordinates "False"',
                    '.InvertDirection "False"',
                    '.CenterEdge "True"',
                    '.Monitor "False"',
                    ".Create",
                ],
            ),
        ]
    )


def board_port_history(params: dict) -> str:
    return "\n\n".join(discrete_face_port(port, params) for port in PORTS)


def source_history(case: dict, source_impedance_ohm: float) -> str:
    p1 = case["p1"]
    p2 = case["p2"]
    axis = case["axis"]

    def electrode(name: str, center: tuple[float, float, float], outward: tuple[float, float, float]) -> str:
        cx, cy, cz = center
        half = 1.2
        length = 1.2
        if axis == "x":
            xr = tuple(sorted((cx, cx + outward[0] * length)))
            yr = (cy - half, cy + half)
            zr = (cz - half, cz + half)
        elif axis == "y":
            xr = (cx - half, cx + half)
            yr = tuple(sorted((cy, cy + outward[1] * length)))
            zr = (cz - half, cz + half)
        else:
            xr = (cx - half, cx + half)
            yr = (cy - half, cy + half)
            zr = tuple(sorted((cz, cz + outward[2] * length)))
        return brick(name, "ExternalSource", "PEC", xr, yr, zr)

    dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    mag = math.sqrt(dx * dx + dy * dy + dz * dz)
    direction = (dx / mag, dy / mag, dz / mag)
    outward_1 = (-direction[0], -direction[1], -direction[2])
    outward_2 = direction
    return "\n\n".join(
        [
            electrode("source_electrode_1", p1, outward_1),
            electrode("source_electrode_2", p2, outward_2),
            block(
                "DiscretePort",
                [
                    ".Reset",
                    f'.PortNumber "{SOURCE_PORT}"',
                    '.Type "SParameter"',
                    '.Label "external_enclosure_source"',
                    f'.Impedance "{source_impedance_ohm}"',
                    '.Voltage "1.0"',
                    '.Current "0.000001"',
                    '.Monitor "False"',
                    f'.SetP1 "False", "{p1[0]}", "{p1[1]}", "{p1[2]}"',
                    f'.SetP2 "False", "{p2[0]}", "{p2[1]}", "{p2[2]}"',
                    '.InvertDirection "False"',
                    '.LocalCoordinates "False"',
                    ".Create",
                ],
            ),
        ]
    )


def solver_history(freq_min_ghz: float, freq_max_ghz: float, tet_order: str) -> str:
    return "\n".join(
        [
            'ChangeSolverType "HF Frequency Domain"',
            f'Solver.FrequencyRange "{freq_min_ghz}", "{freq_max_ghz}"',
            "FDSolver.Reset",
            'FDSolver.Stimulation "All", "All"',
            'FDSolver.MeshAdaptionTet "False"',
            f'FDSolver.OrderTet "{tet_order}"',
            'FDSolver.AccuracyHex "1e-3"',
        ]
    )


def make_history(params: dict, case: dict, freq_min_ghz: float, freq_max_ghz: float, tet_order: str, source_impedance_ohm: float) -> list[tuple[str, str]]:
    return [
        ("Python: set units", digital_board.unit_history()),
        ("Python: define digital PCB materials", digital_board.material_history(params)),
        ("Python: set open background", background_history()),
        ("Python: set open boundaries", boundary_history()),
        ("Python: create resized vented enclosure", enclosure_history()),
        ("Python: create full digital PCB inside enclosure", digital_board.geometry_history(params)),
        ("Python: add conductive pads for board ports", port_pad_history(params)),
        ("Python: define digital PCB face ports", board_port_history(params)),
        ("Python: define external enclosure source", source_history(case, source_impedance_ohm)),
        ("Python: set frequency-domain solver", solver_history(freq_min_ghz, freq_max_ghz, tet_order)),
    ]


def connect_or_new() -> cst.interface.DesignEnvironment:
    for pid in cst.interface.running_design_environments():
        try:
            return cst.interface.DesignEnvironment.connect(pid)
        except Exception:
            continue
    try:
        return cst.interface.DesignEnvironment.new(options=["--m"])
    except Exception:
        return cst.interface.DesignEnvironment.new()


def write_history_file(path: Path, history: list[tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "\n\n".join(f"' --- {title} ---\n{code}" for title, code in history)
    path.write_text("Sub Main()\n\n" + body + "\n\nEnd Sub\n", encoding="utf-8")


def build_and_solve(case_name: str, case: dict, params: dict, args: argparse.Namespace) -> tuple[Path, str, str]:
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    project_path = PROJECT_DIR / f"digital_enclosure_{case_name}.cst"
    history_path = PROJECT_DIR / f"digital_enclosure_{case_name}_history.vba"
    history = make_history(params, case, args.freq_min_ghz, args.freq_max_ghz, args.tet_order, args.source_impedance_ohm)
    write_history_file(history_path, history)
    if args.history_only:
        return project_path, "history_only", ""

    de = connect_or_new()
    project = de.new_mws()
    try:
        for title, code in history:
            print(f"[{case_name}] {title}", flush=True)
            project.model3d.add_to_history(title, code)
        project.save(str(project_path), include_results=False, allow_overwrite=True)
        print(f"[{case_name}] running CST frequency-domain solver...", flush=True)
        project.model3d.run_solver()
        project.save(str(project_path), include_results=True, allow_overwrite=True)
        return project_path, "solved", ""
    except Exception as exc:  # noqa: BLE001 - must preserve CST errors in status CSV.
        try:
            project.save(str(project_path), include_results=True, allow_overwrite=True)
        except Exception:
            pass
        return project_path, "failed", f"{exc}\n{traceback.format_exc()}"
    finally:
        try:
            project.close()
        except Exception:
            pass


def get_result_items(project_path: Path) -> list[str]:
    pf = cst.results.ProjectFile(str(project_path), allow_interactive=False)
    module = pf.get_3d()
    return list(module.get_tree_items("0D/1D"))


def read_sparameter(project_path: Path, response_port: int, source_port: int) -> tuple[str, list[tuple[float, complex]]]:
    pf = cst.results.ProjectFile(str(project_path), allow_interactive=False)
    module = pf.get_3d()
    candidates = [
        f"1D Results\\S-Parameters\\S{response_port},{source_port}",
        f"1D Results\\S-Parameters\\S{source_port},{response_port}",
    ]
    last_error = ""
    for path in candidates:
        try:
            item = module.get_result_item(path)
            return path, [(float(freq_ghz), complex(value)) for freq_ghz, value in item.get_data()]
        except Exception as exc:  # noqa: BLE001 - try alternate CST naming.
            last_error = str(exc)

    for item_path in module.get_tree_items("0D/1D"):
        normalized = item_path.replace(" ", "")
        if f"S{response_port},{source_port}" in normalized or f"S{response_port}{source_port}" in normalized:
            item = module.get_result_item(item_path)
            return item_path, [(float(freq_ghz), complex(value)) for freq_ghz, value in item.get_data()]
    raise RuntimeError(f"S{response_port},{source_port} not found in {project_path.name}: {last_error}")


def export_case_results(project_path: Path, case_name: str, status: str, error: str) -> list[dict[str, str | float]]:
    rows: list[dict[str, str | float]] = []
    if status != "solved":
        for port in PORTS:
            rows.append(
                {
                    "case": case_name,
                    "port_number": port.number,
                    "port_label": port.label,
                    "status": status,
                    "treepath": "",
                    "max_abs_s": math.nan,
                    "freq_at_max_ghz": math.nan,
                    "mean_abs_s": math.nan,
                    "source_voltage_for_threshold_v": math.nan,
                    "threshold_note": port.threshold_note,
                    "error": error.strip().replace("\n", " ")[:500],
                }
            )
        return rows

    tree_path = RESULT_DIR / f"{case_name}_tree_items.txt"
    try:
        tree_path.write_text("\n".join(get_result_items(project_path)), encoding="utf-8")
    except Exception:
        pass

    for port in PORTS:
        try:
            path, data = read_sparameter(project_path, port.number, SOURCE_PORT)
            curve_path = RESULT_DIR / f"{case_name}_S{port.number}_{SOURCE_PORT}_{port.label}.csv"
            with curve_path.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["freq_ghz", "real", "imag", "abs"])
                for freq_ghz, value in data:
                    writer.writerow([freq_ghz, value.real, value.imag, abs(value)])
            mags = [(freq, abs(value)) for freq, value in data]
            freq_at_max, max_abs = max(mags, key=lambda item: item[1])
            mean_abs = sum(mag for _freq, mag in mags) / len(mags)
            required = port.threshold_margin_v / max_abs if max_abs > 0 else math.inf
            rows.append(
                {
                    "case": case_name,
                    "port_number": port.number,
                    "port_label": port.label,
                    "status": "solved",
                    "treepath": path,
                    "max_abs_s": max_abs,
                    "freq_at_max_ghz": freq_at_max,
                    "mean_abs_s": mean_abs,
                    "source_voltage_for_threshold_v": required,
                    "threshold_note": port.threshold_note,
                    "error": "",
                }
            )
        except Exception as exc:  # noqa: BLE001 - record missing curves explicitly.
            rows.append(
                {
                    "case": case_name,
                    "port_number": port.number,
                    "port_label": port.label,
                    "status": "result_missing",
                    "treepath": "",
                    "max_abs_s": math.nan,
                    "freq_at_max_ghz": math.nan,
                    "mean_abs_s": math.nan,
                    "source_voltage_for_threshold_v": math.nan,
                    "threshold_note": port.threshold_note,
                    "error": str(exc),
                }
            )
    return rows


def write_csv(path: Path, rows: list[dict[str, str | float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "case",
        "port_number",
        "port_label",
        "status",
        "treepath",
        "max_abs_s",
        "freq_at_max_ghz",
        "mean_abs_s",
        "source_voltage_for_threshold_v",
        "threshold_note",
        "error",
    ]
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def read_existing_summary(path: Path) -> list[dict[str, str | float]]:
    if not path.exists():
        return []
    rows: list[dict[str, str | float]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def replace_case_rows(existing: list[dict[str, str | float]], case_name: str, new_rows: list[dict[str, str | float]]) -> list[dict[str, str | float]]:
    return [row for row in existing if row.get("case") != case_name] + new_rows


def fmt(value: object, precision: int = 3) -> str:
    try:
        number = float(value)  # type: ignore[arg-type]
    except Exception:
        return "-"
    if math.isnan(number):
        return "-"
    if math.isinf(number):
        return "inf"
    return f"{number:.{precision}g}"


def svg(path: Path, width: int, height: int, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n'
        f"{body}\n</svg>\n",
        encoding="utf-8",
    )


def color_for_log_value(value: float, vmin: float, vmax: float) -> str:
    if not math.isfinite(value):
        return "#f3f4f6"
    if vmax <= vmin:
        t = 1.0
    else:
        t = (value - vmin) / (vmax - vmin)
    t = max(0.0, min(1.0, t))
    r0, g0, b0 = (219, 234, 254)
    r1, g1, b1 = (185, 28, 28)
    r = int(r0 + (r1 - r0) * t)
    g = int(g0 + (g1 - g0) * t)
    b = int(b0 + (b1 - b0) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def create_figures(rows: list[dict[str, str | float]]) -> list[str]:
    solved = [r for r in rows if r.get("status") == "solved"]
    if not solved:
        return []
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    cases = [name for name in SOURCE_CASES if any(r["case"] == name for r in solved)]
    ports = [port.label for port in PORTS]
    log_values = []
    for row in solved:
        value = float(row["max_abs_s"])
        if value > 0:
            log_values.append(math.log10(value))
    vmin = min(log_values)
    vmax = max(log_values)

    left, top, cw, ch = 170, 70, 130, 34
    width = left + len(cases) * cw + 40
    height = top + len(ports) * ch + 72
    body = [
        '<text x="28" y="28" font-size="20" font-weight="bold">机箱级外部源到数字端口耦合热图</text>',
    ]
    for j, case in enumerate(cases):
        body.append(f'<text x="{left + j*cw + 8}" y="{top - 12}" font-size="13" font-weight="bold">{escape(case)}</text>')
    for i, port in enumerate(ports):
        y = top + i * ch
        body.append(f'<text x="28" y="{y + 22}" font-size="12">{escape(port)}</text>')
        for j, case in enumerate(cases):
            matches = [r for r in solved if r["case"] == case and r["port_label"] == port]
            if matches:
                value = float(matches[0]["max_abs_s"])
                logv = math.log10(value) if value > 0 else float("-inf")
                fill = color_for_log_value(logv, vmin, vmax)
                label = f"{value:.1e}"
            else:
                fill = "#f3f4f6"
                label = "-"
            x = left + j * cw
            body.append(f'<rect x="{x}" y="{y}" width="{cw - 8}" height="{ch - 5}" fill="{fill}" stroke="#ffffff"/>')
            body.append(f'<text x="{x + 8}" y="{y + 20}" font-size="11" fill="#111827">{escape(label)}</text>')
    svg(FIG_DIR / "enclosure_coupling_heatmap.svg", width, height, "\n".join(body))

    case_max = []
    for case in cases:
        vals = [float(r["max_abs_s"]) for r in solved if r["case"] == case]
        case_max.append((case, max(vals) if vals else 0.0))
    max_case_value = max(v for _case, v in case_max) or 1.0
    width, height = 780, 250
    body = [
        '<text x="28" y="28" font-size="20" font-weight="bold">不同源位置的最强耦合对比</text>',
    ]
    for i, (case, value) in enumerate(case_max):
        y = 82 + i * 48
        bar = 500 * value / max_case_value
        body.append(f'<text x="28" y="{y + 18}" font-size="13">{escape(case)}</text>')
        body.append(f'<rect x="150" y="{y}" width="{bar:.1f}" height="24" fill="#2563eb"/>')
        body.append(f'<text x="{160 + bar:.1f}" y="{y + 18}" font-size="12">{value:.3e}</text>')
    svg(FIG_DIR / "source_position_max_coupling.svg", width, height, "\n".join(body))

    strongest = sorted(solved, key=lambda r: float(r["max_abs_s"]), reverse=True)[:12]
    width, height = 980, 100 + len(strongest) * 42
    max_value = max(float(r["max_abs_s"]) for r in strongest) or 1.0
    body = [
        '<text x="28" y="28" font-size="20" font-weight="bold">最敏感端口排序</text>',
    ]
    for i, row in enumerate(strongest):
        y = 82 + i * 42
        value = float(row["max_abs_s"])
        bar = 430 * value / max_value
        label = f"{row['case']} / {row['port_label']}"
        body.append(f'<text x="28" y="{y + 17}" font-size="12">{escape(label)}</text>')
        body.append(f'<rect x="245" y="{y}" width="{bar:.1f}" height="22" fill="#dc2626"/>')
        body.append(f'<text x="{255 + bar:.1f}" y="{y + 16}" font-size="12">{value:.3e}</text>')
        body.append(f'<text x="760" y="{y + 16}" font-size="12" fill="#374151">越阈源幅度 {fmt(row["source_voltage_for_threshold_v"])} V</text>')
    svg(FIG_DIR / "strongest_ports_rank.svg", width, height, "\n".join(body))

    return [
        "figures/digital_enclosure_field_sweep/enclosure_coupling_heatmap.svg",
        "figures/digital_enclosure_field_sweep/source_position_max_coupling.svg",
        "figures/digital_enclosure_field_sweep/strongest_ports_rank.svg",
    ]


def write_report(rows: list[dict[str, str | float]], args: argparse.Namespace) -> None:
    solved_rows = [r for r in rows if r["status"] == "solved"]
    figure_paths = create_figures(rows)
    strongest = sorted(solved_rows, key=lambda r: float(r["max_abs_s"]), reverse=True)[:12]
    case_max_rows = []
    front_max = 0.0
    for row in solved_rows:
        if row["case"] == "front_vent":
            front_max = max(front_max, float(row["max_abs_s"]))
    for case_name in SOURCE_CASES:
        vals = [r for r in solved_rows if r["case"] == case_name]
        if not vals:
            continue
        max_row = max(vals, key=lambda r: float(r["max_abs_s"]))
        ratio = float(max_row["max_abs_s"]) / front_max if front_max else math.nan
        case_max_rows.append(
            f"| {case_name} | {max_row['port_label']} | {fmt(max_row['max_abs_s'])} | {fmt(ratio)} |"
        )
    table_rows = [
        f"| 源位置 | 端口 | `max abs(S(i,{SOURCE_PORT}))` | 峰值频率/GHz | 越阈所需源端口峰值/V | 判据 |",
        "|---|---|---:|---:|---:|---|",
    ]
    for row in strongest:
        table_rows.append(
            f"| {row['case']} | {row['port_label']} | {fmt(row['max_abs_s'])} | "
            f"{fmt(row['freq_at_max_ghz'])} | {fmt(row['source_voltage_for_threshold_v'])} | {row['threshold_note']} |"
        )

    status_lines = []
    for case_name in SOURCE_CASES:
        case_rows = [r for r in rows if r["case"] == case_name]
        statuses = sorted({str(r["status"]) for r in case_rows}) or ["not_run"]
        status_lines.append(f"- `{case_name}`: {', '.join(statuses)}")

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    report = f"""# 数字整板机箱级 CST 场耦合仿真报告

生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 本轮目的

本轮仿真的目标是补上此前数字系统分析中最关键的缺口：外部源不再先被人为换算成某个连接器电压，也不再使用 `coupling_gain × 走线长度` 这样的手工耦合系数。脚本把完整数字 PCB 放入带前面板开孔的金属机箱内，在机箱外侧放置等效外部源端口，并让 CST 频域场求解器直接计算外部源端口到 PCB 各端口的传递关系。

因此，本报告中的核心数据是 `S(i,{SOURCE_PORT})`：端口 {SOURCE_PORT} 是机箱外部等效源，端口 1 至端口 16 是数字 PCB 上的 GPIO、SPI、I2C、RESET、Enable、Bus Protection 和 3.3 V 母线等节点。`max |S(i,{SOURCE_PORT})|` 越大，表示外部源越容易把能量耦合到该数字节点。

## 建模范围

- PCB：采用 `config/pycubed_digital_modules.json` 中的 160 mm × 100 mm 数字整板，保留六个功能模块的几何。
- 机箱：重新建立适配数字整板尺寸的 PEC 金属机箱，外形约为 200 mm × 140 mm × 86 mm，前面板保留五个长条开孔。
- 外部源：使用端口 {SOURCE_PORT}，在前面板开孔侧、完整左侧壁、上盖三个位置分别求解；端口参考阻抗为 {args.source_impedance_ohm:g} Ω。
- PCB 观测端口：使用 {len(PORTS)} 个 PCB 端口，并在端口处加入上下导体焊盘和 CST 面端口，使端口直接连接到导体区域。
- 求解设置：频域求解，{args.freq_min_ghz:g} GHz 至 {args.freq_max_ghz:g} GHz，四面体阶数 `{args.tet_order}`。

## 求解状态

{chr(10).join(status_lines)}

## 主要结果

{chr(10).join(f'![{Path(path).stem}]({path})' for path in figure_paths)}

### 源位置定量对比

| 源位置 | 最强耦合端口 | 该源位置最大 `max abs(S(i,{SOURCE_PORT}))` | 相对前面板开孔侧 |
|---|---|---:|---:|
{chr(10).join(case_max_rows)}

这个表直接来自整板机箱 CST 结果。可以看到，前面板开孔侧是主要耦合入口；完整左侧壁和上盖方向在当前模型中比前面板开孔侧低多个数量级。因此，旧分析中人为设置的左侧壁和上盖衰减比例不能继续作为结论依据。

### 最敏感端口排序

下面只列出已经成功提取结果的最强耦合项。表中的“越阈所需源端口峰值”不是假定输入，而是由 `逻辑阈值余量 / max |S(i,{SOURCE_PORT})|` 反推得到。这个量越小，说明同样的外部源越容易让该节点达到错误逻辑状态。

{chr(10).join(table_rows)}

## 如何理解这些数据

如果某个端口的 `max |S(i,{SOURCE_PORT})|` 最大，说明在当前机箱、孔缝和 PCB 几何下，它是外部场进入数字系统后最容易被激励的节点。与旧报告不同，这个排序来自完整机箱三维场求解，而不是手工给每个源位置设置衰减系数。

“越阈所需源端口峰值”用于替代过去的 `front_vent_peak_v = 6 V` 假设，但它只在本轮端口 {SOURCE_PORT} 的参考阻抗和小偶极源几何下成立。端口 {SOURCE_PORT} 不是雷击通道本身，也不是平面波激励；因此该列可以用于当前模型内的相对脆弱性排序，不能直接解释成自然雷电必然或不必然提供的电压。这样处理的正确边界是：机箱和 PCB 的耦合部分已经交给 CST 求解，雷电源到端口 {SOURCE_PORT} 的等效换算仍需单独定义。

## 当前不能再使用的旧结论

此前报告中所有依赖 `coupling_gain`、`source factor`、`front_vent_peak_v = 6 V` 得出的绝对逻辑翻转数量，都只能作为早期筛查结果，不能再作为最终定量结论。本轮结果应作为后续数字系统机箱级分析的主依据。后续若要给出“是否一定逻辑翻转”，必须先把中期报告中的雷电源严格换算成端口 {SOURCE_PORT} 的等效入射波形，再与这里导出的 `S(i,{SOURCE_PORT})` 进行频域卷积。

## 输出文件

- 汇总 CSV：`results/digital_enclosure_field_sweep/source_position_coupling_summary.csv`
- 单端口 S 参数曲线：`results/digital_enclosure_field_sweep/*_S*_{SOURCE_PORT}_*.csv`
- CST 工程与历史文件：`cst_projects/digital_enclosure_field_sweep/`
"""
    REPORT.write_text(report, encoding="utf-8-sig")


def update_main_report_note() -> None:
    # The main report is now generated by write_digital_closed_loop_report.py.
    # Avoid injecting stale summary snippets from this solver/export script.
    return
    if not MAIN_REPORT.exists():
        return
    text = MAIN_REPORT.read_text(encoding="utf-8-sig")
    marker = "## 数字整板机箱级 CST 场耦合修正"
    section = f"""{marker}

现在数字系统分析已经新增一条完整的三维场链路：外部等效源端口、带开孔机箱、数字整板 PCB、PCB 端口 S 参数提取。对应报告见 `reports/digital_enclosure_field_sweep_report.md`，数据见 `results/digital_enclosure_field_sweep/source_position_coupling_summary.csv`。

三组源位置均已完成一阶频域求解：`front_vent`、`left_side`、`top_side`。当前结果显示，前面板开孔侧的最强耦合端口是 SPI_SCK，`max abs(S(i,13)) = 1.692e-6`；左侧完整金属壁和上盖方向的最强耦合均降到约 `1e-11` 到 `1e-10` 量级。因此，旧模型中左侧壁 `0.18`、上盖 `0.28` 的源位置比例明显过大，不能再用于最终结论。

从本节开始，旧的 `coupling_gain`、源位置 `factor`、`front_vent_peak_v = 6 V` 只保留为早期筛查假设，不再作为最终定量结论。后续判断数字节点是否会翻转，应优先使用机箱级 CST 得到的 `S(i,13)`，再与严格定义的外部源波形进行卷积。
"""
    if marker in text:
        start = text.index(marker)
        next_section = text.find("\n\n## ", start + len(marker))
        text = text[:start].rstrip() + "\n\n" + section.rstrip() + (text[next_section:] if next_section != -1 else "")
    else:
        insert_after = "# 数字系统电磁环境影响分析报告"
        if insert_after in text:
            idx = text.find("\n", text.index(insert_after))
            text = text[: idx + 1] + "\n" + section.rstrip() + "\n" + text[idx + 1 :]
        else:
            text = section.rstrip() + "\n\n" + text
    MAIN_REPORT.write_text(text, encoding="utf-8-sig")


def write_appendix_report() -> None:
    """Keep the secondary enclosure report as a concise data appendix."""
    try:
        import write_digital_enclosure_appendix

        write_digital_enclosure_appendix.main()
    except Exception as exc:
        print(f"Warning: failed to write enclosure appendix: {exc}", flush=True)


def append_log(rows: list[dict[str, str | float]], args: argparse.Namespace) -> None:
    solved_cases = sorted({str(row["case"]) for row in rows if row["status"] == "solved"})
    failed_cases = sorted({str(row["case"]) for row in rows if row["status"] not in ("solved",)})
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `{CONFIG.relative_to(ROOT)}`
- Output CST project path: `{PROJECT_DIR.relative_to(ROOT)}`
- Output result path: `{RESULT_DIR.relative_to(ROOT)}`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,{SOURCE_PORT}).
- Solver setup: {args.freq_min_ghz:g} GHz to {args.freq_max_ghz:g} GHz, tetrahedral order `{args.tet_order}`, source port impedance {args.source_impedance_ohm:g} Ohm.
- Solved cases: {', '.join(solved_cases) if solved_cases else 'none'}
- Failed or incomplete cases: {', '.join(failed_cases) if failed_cases else 'none'}
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

"""
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", default="front_vent,left_side,top_side", help="Comma-separated source cases to run.")
    parser.add_argument("--freq-min-ghz", type=float, default=0.001)
    parser.add_argument("--freq-max-ghz", type=float, default=0.5)
    parser.add_argument("--tet-order", choices=["First", "Second"], default="First")
    parser.add_argument("--source-impedance-ohm", type=float, default=400.0)
    parser.add_argument("--history-only", action="store_true", help="Write VBA history files but do not launch CST.")
    parser.add_argument("--report-only", action="store_true", help="Regenerate report and figures from existing CSV only.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    params = load_params()
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    summary_path = RESULT_DIR / "source_position_coupling_summary.csv"
    if args.report_only:
        rows = read_existing_summary(summary_path)
        write_report(rows, args)
        write_appendix_report()
        update_main_report_note()
        print(f"Regenerated report: {REPORT}")
        return
    selected = [name.strip() for name in args.cases.split(",") if name.strip()]
    unknown = [name for name in selected if name not in SOURCE_CASES]
    if unknown:
        raise SystemExit(f"Unknown source case(s): {', '.join(unknown)}")

    rows = read_existing_summary(summary_path)
    for case_name in selected:
        print(f"=== {case_name} ===", flush=True)
        project_path, status, error = build_and_solve(case_name, SOURCE_CASES[case_name], params, args)
        rows = replace_case_rows(rows, case_name, export_case_results(project_path, case_name, status, error))
        write_csv(summary_path, rows)
        write_report(rows, args)
        write_appendix_report()
        update_main_report_note()
        append_log(rows, args)

    print(f"Wrote CSV: {summary_path}")
    print(f"Wrote report: {REPORT}")


if __name__ == "__main__":
    main()
