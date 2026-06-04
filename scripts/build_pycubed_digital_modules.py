"""Build a CST PCB containing PyCubed-inspired digital interface modules."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Iterable

import cst.interface


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "pycubed_digital_modules.json"
PROJECT = ROOT / "cst_projects" / "pycubed_digital_modules.cst"
HISTORY = ROOT / "cst_projects" / "pycubed_digital_modules_history.vba"
LOG = ROOT / "reports" / "simulation_log.md"
REPORT = ROOT / "reports" / "pycubed_digital_modules_model.md"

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


def trace(
    name: str,
    start: tuple[float, float],
    end: tuple[float, float],
    width: float,
    z0: float,
    z1: float,
    component: str = "TopCopper",
) -> str:
    if abs(start[0] - end[0]) < 1e-9:
        x0 = start[0] - width / 2
        x1 = start[0] + width / 2
        y0, y1 = sorted((start[1], end[1]))
        y0 -= width / 2
        y1 += width / 2
    elif abs(start[1] - end[1]) < 1e-9:
        x0, x1 = sorted((start[0], end[0]))
        x0 -= width / 2
        x1 += width / 2
        y0 = start[1] - width / 2
        y1 = start[1] + width / 2
    else:
        raise ValueError(f"Only Manhattan traces are supported: {name}")
    return brick(name, component, "Copper_finite_conductivity", (x0, x1), (y0, y1), (z0, z1))


def pad(name: str, center: tuple[float, float], size: tuple[float, float], z0: float, z1: float, component: str = "TopCopper") -> str:
    cx, cy = center
    sx, sy = size
    return brick(name, component, "Copper_finite_conductivity", (cx - sx / 2, cx + sx / 2), (cy - sy / 2, cy + sy / 2), (z0, z1))


def material_block(name: str, epsilon: float, tand: float, colour: tuple[float, float, float], kappa: float = 0.0) -> str:
    return block(
        "Material",
        [
            ".Reset",
            f".Name {q(name)}",
            '.Folder ""',
            f".Epsilon {q(epsilon)}",
            '.Mue "1.0"',
            f".Kappa {q(kappa)}",
            f".TanD {q(tand)}",
            '.TanDFreq "1.0"',
            '.TanDGiven "True"',
            f'.Colour "{colour[0]}", "{colour[1]}", "{colour[2]}"',
            ".Create",
        ],
    )


def material_history(params: dict) -> str:
    mat = params["materials"]
    chunks = [
        material_block(mat["substrate_name"], mat["relative_permittivity"], mat["loss_tangent"], (0.10, 0.42, 0.18)),
        material_block("Copper_finite_conductivity", 1.0, 0.0, (0.95, 0.55, 0.18), mat["copper_conductivity_s_per_m"]),
        material_block("Solder_tin", 1.0, 0.0, (0.75, 0.75, 0.70), 8.7e6),
        material_block("Epoxy_IC_black", 3.7, 0.025, (0.015, 0.015, 0.018)),
        material_block("Silicon_die", 11.7, 0.005, (0.18, 0.18, 0.25), 1e-3),
        material_block("SMD_alumina_body", 9.8, 0.0002, (0.86, 0.82, 0.72)),
        material_block("MLCC_ceramic", 900.0, 0.02, (0.74, 0.66, 0.48)),
        material_block("TVS_mold_compound", 3.4, 0.03, (0.03, 0.03, 0.04)),
        material_block("Ferrite_body", 12.0, 0.08, (0.10, 0.10, 0.12)),
        material_block("Connector_plastic", 3.0, 0.02, (0.08, 0.08, 0.09)),
        material_block("LED_lens", 2.6, 0.005, (0.80, 0.05, 0.03)),
    ]
    return "\n\n".join(chunks)


def unit_history() -> str:
    return block(
        "Units",
        [
            '.Geometry "mm"',
            '.Frequency "GHz"',
            '.Time "ns"',
            '.Voltage "V"',
            '.Current "A"',
            '.Resistance "Ohm"',
        ],
    )


def solver_history(params: dict) -> str:
    sim = params["simulation"]
    return "\n".join(
        [
            'ChangeSolverType "HF Frequency Domain"',
            f'Solver.FrequencyRange "{sim["freq_min_ghz"]}", "{sim["freq_max_ghz"]}"',
            'FDSolver.Stimulation "All", "All"',
            'FDSolver.MeshAdaptionTet "False"',
            'FDSolver.OrderTet "First"',
        ]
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


def background_history() -> str:
    return block(
        "Background",
        [
            ".ResetBackground",
            '.Type "Normal"',
            '.Epsilon "1.0"',
            '.Mue "1.0"',
            '.XminSpace "20"',
            '.XmaxSpace "20"',
            '.YminSpace "20"',
            '.YmaxSpace "20"',
            '.ZminSpace "20"',
            '.ZmaxSpace "35"',
        ],
    )


def smd_two_terminal(name: str, center: tuple[float, float], orientation: str, material: str, z: float, length: float = 4.0, width: float = 1.5, height: float = 0.75) -> str:
    cx, cy = center
    cap = 0.55
    chunks = []
    if orientation == "h":
        chunks.append(brick(f"{name}_body", "Components", material, (cx - length / 2, cx + length / 2), (cy - width / 2, cy + width / 2), (z, z + height)))
        chunks.append(brick(f"{name}_cap_l", "ComponentMetals", "Solder_tin", (cx - length / 2, cx - length / 2 + cap), (cy - width / 2, cy + width / 2), (z, z + height)))
        chunks.append(brick(f"{name}_cap_r", "ComponentMetals", "Solder_tin", (cx + length / 2 - cap, cx + length / 2), (cy - width / 2, cy + width / 2), (z, z + height)))
    else:
        chunks.append(brick(f"{name}_body", "Components", material, (cx - width / 2, cx + width / 2), (cy - length / 2, cy + length / 2), (z, z + height)))
        chunks.append(brick(f"{name}_cap_b", "ComponentMetals", "Solder_tin", (cx - width / 2, cx + width / 2), (cy - length / 2, cy - length / 2 + cap), (z, z + height)))
        chunks.append(brick(f"{name}_cap_t", "ComponentMetals", "Solder_tin", (cx - width / 2, cx + width / 2), (cy + length / 2 - cap, cy + length / 2), (z, z + height)))
    return "\n\n".join(chunks)


def ic_package(name: str, center: tuple[float, float], size: tuple[float, float], z: float, pins_left: int = 4, pins_right: int = 4) -> str:
    cx, cy = center
    sx, sy = size
    chunks = [
        brick(f"{name}_body", "ICPackages", "Epoxy_IC_black", (cx - sx / 2, cx + sx / 2), (cy - sy / 2, cy + sy / 2), (z, z + 1.5)),
        brick(f"{name}_die_hint", "ICPackages", "Silicon_die", (cx - sx / 4, cx + sx / 4), (cy - sy / 4, cy + sy / 4), (z + 0.25, z + 0.45)),
    ]
    for side, count, x in [("l", pins_left, cx - sx / 2 - 1.1), ("r", pins_right, cx + sx / 2 + 1.1)]:
        for i in range(count):
            py = cy - sy / 2 + (i + 0.5) * sy / count
            chunks.append(brick(f"{name}_pin_{side}{i+1}", "ComponentMetals", "Solder_tin", (x - 0.45, x + 0.45), (py - 0.28, py + 0.28), (z, z + 0.25)))
    return "\n\n".join(chunks)


def connector(name: str, x: float, y: float, pins: int, z0: float, z1: float) -> str:
    chunks = [
        brick(f"{name}_housing", "Connectors", "Connector_plastic", (x - 2.5, x + 2.5), (y - pins * 1.25, y + pins * 1.25), (z1, z1 + 4.0))
    ]
    for i in range(pins):
        py = y - (pins - 1) * 2.0 / 2 + i * 2.0
        chunks.append(pad(f"{name}_pad_{i+1}", (x, py), (2.0, 1.2), z0, z1, "ConnectorPads"))
        chunks.append(brick(f"{name}_pin_{i+1}", "ConnectorPins", "Solder_tin", (x - 0.35, x + 0.35), (py - 0.35, py + 0.35), (z1, z1 + 3.5)))
    return "\n\n".join(chunks)


def port(number: int, label: str, xy: tuple[float, float], z: float, gz: float, impedance: float = 1000.0) -> str:
    x, y = xy
    return block(
        "DiscretePort",
        [
            ".Reset",
            f'.PortNumber "{number}"',
            '.Type "SParameter"',
            f'.Label "{label}"',
            f'.Impedance "{impedance}"',
            '.Voltage "1.0"',
            '.Current "0.001"',
            '.Monitor "False"',
            f'.SetP1 "False", "{x}", "{y}", "{z}"',
            f'.SetP2 "False", "{x}", "{y}", "{gz}"',
            '.InvertDirection "False"',
            '.LocalCoordinates "False"',
            ".Create",
        ],
    )


def board_history(params: dict) -> str:
    b = params["board"]
    length, width, h, cu = b["length_mm"], b["width_mm"], b["thickness_mm"], b["copper_thickness_mm"]
    return "\n\n".join(
        [
            brick("substrate", "PCB", params["materials"]["substrate_name"], (-length / 2, length / 2), (-width / 2, width / 2), (0.0, h)),
            brick("bottom_ground", "BottomCopper", "Copper_finite_conductivity", (-length / 2, length / 2), (-width / 2, width / 2), (-cu, 0.0)),
            trace("top_3v3_bus", (-72, 42), (72, 42), b["power_trace_width_mm"], h, h + cu, "PowerCopper"),
            trace("top_gnd_bus", (-72, -42), (72, -42), b["power_trace_width_mm"], h, h + cu, "PowerCopper"),
        ]
    )


def gpio_module(params: dict, z0: float, z1: float) -> str:
    tw = params["board"]["trace_width_mm"]
    chunks = [
        connector("gpio_conn", -72, 27, 4, z0, z1),
        ic_package("ttl_input_74ls14", (-46, 30), (9, 7), z1),
        ic_package("cmos_input_74hc14", (-46, 17), (9, 7), z1),
        smd_two_terminal("gpio_r_series_ttl", (-59, 30), "h", "SMD_alumina_body", z1),
        smd_two_terminal("gpio_r_series_cmos", (-59, 17), "h", "SMD_alumina_body", z1),
        smd_two_terminal("gpio_tvs", (-64, 21), "v", "TVS_mold_compound", z1),
        trace("gpio_ttl_in", (-72, 30), (-61, 30), tw, z0, z1),
        trace("gpio_ttl_after_r", (-57, 30), (-51, 30), tw, z0, z1),
        trace("gpio_cmos_in", (-72, 26), (-66, 26), tw, z0, z1),
        trace("gpio_cmos_drop", (-66, 26), (-66, 17), tw, z0, z1),
        trace("gpio_cmos_to_r", (-66, 17), (-61, 17), tw, z0, z1),
        trace("gpio_cmos_after_r", (-57, 17), (-51, 17), tw, z0, z1),
        trace("gpio_ttl_out", (-41, 30), (-32, 30), tw, z0, z1),
        trace("gpio_cmos_out", (-41, 17), (-32, 17), tw, z0, z1),
    ]
    return "\n\n".join(chunks)


def spi_module(params: dict, z0: float, z1: float) -> str:
    tw = params["board"]["trace_width_mm"]
    # Align the traces to both 6-pin IC package pin centers and connector pads.
    ys = [34, 32, 30, 28]
    names = ["cs", "sck", "mosi", "miso"]
    chunks = [
        ic_package("spi_mcu_side", (-7, 29), (10, 12), z1, 6, 6),
        ic_package("spi_payload_side", (26, 29), (10, 12), z1, 6, 6),
        connector("spi_payload_conn", 46, 30, 5, z0, z1),
    ]
    for i, (name, y) in enumerate(zip(names, ys), start=1):
        chunks.append(smd_two_terminal(f"spi_{name}_series_r", (7, y), "h", "SMD_alumina_body", z1))
        chunks.append(trace(f"spi_{name}_mcu", (-2, y), (5, y), tw, z0, z1))
        chunks.append(trace(f"spi_{name}_payload", (9, y), (21, y), tw, z0, z1))
        chunks.append(trace(f"spi_{name}_to_conn", (31, y), (46, y), tw, z0, z1))
    chunks.append(smd_two_terminal("spi_tvs_array", (14, 24), "h", "TVS_mold_compound", z1, 6.0, 2.0, 0.9))
    return "\n\n".join(chunks)


def i2c_module(params: dict, z0: float, z1: float) -> str:
    tw = params["board"]["trace_width_mm"]
    chunks = [
        ic_package("i2c_mcu", (42, 30), (9, 8), z1),
        ic_package("i2c_sensor", (69, 30), (8, 8), z1),
        smd_two_terminal("i2c_sda_pullup", (55, 37), "v", "SMD_alumina_body", z1),
        smd_two_terminal("i2c_scl_pullup", (60, 37), "v", "SMD_alumina_body", z1),
        smd_two_terminal("i2c_bus_tvs", (63, 20), "h", "TVS_mold_compound", z1),
        trace("i2c_sda", (47, 32), (65, 32), tw, z0, z1),
        trace("i2c_scl", (47, 28), (65, 28), tw, z0, z1),
        trace("i2c_sda_to_pullup", (55, 32), (55, 35), tw, z0, z1),
        trace("i2c_scl_to_pullup", (60, 28), (60, 35), tw, z0, z1),
        trace("i2c_sda_pull", (55, 35), (55, 42), tw, z0, z1),
        trace("i2c_scl_pull", (60, 35), (60, 42), tw, z0, z1),
    ]
    return "\n\n".join(chunks)


def reset_module(params: dict, z0: float, z1: float) -> str:
    tw = params["board"]["trace_width_mm"]
    chunks = [
        connector("reset_conn", -72, -17, 3, z0, z1),
        smd_two_terminal("reset_pullup", (-60, -8), "v", "SMD_alumina_body", z1),
        smd_two_terminal("reset_cap", (-55, -17), "v", "MLCC_ceramic", z1),
        ic_package("reset_supervisor", (-43, -17), (8, 7), z1),
        ic_package("watchdog_timer", (-25, -17), (8, 7), z1),
        trace("reset_input_line", (-72, -17), (-58, -17), tw, z0, z1),
        trace("reset_rc_to_supervisor", (-53, -17), (-47, -17), tw, z0, z1),
        trace("reset_supervisor_to_wdog", (-39, -17), (-29, -17), tw, z0, z1),
        trace("reset_out", (-21, -17), (-10, -17), tw, z0, z1),
        trace("reset_pull_to_3v3", (-60, -10), (-60, 42), tw, z0, z1),
    ]
    return "\n\n".join(chunks)


def enable_module(params: dict, z0: float, z1: float) -> str:
    tw = params["board"]["trace_width_mm"]
    pw = params["board"]["power_trace_width_mm"]
    chunks = [
        ic_package("enable_logic_latch", (-3, -18), (10, 9), z1),
        ic_package("mosfet_driver", (16, -18), (8, 7), z1),
        brick("nmos_power_package", "Components", "Epoxy_IC_black", (29, 36), (-23, -13), (z1, z1 + 1.8)),
        brick("nmos_drain_tab", "ComponentMetals", "Solder_tin", (36, 41), (-21, -15), (z1, z1 + 0.35)),
        smd_two_terminal("actuator_load", (55, -18), "h", "Ferrite_body", z1, 9.0, 3.0, 2.0),
        connector("actuator_conn", 72, -18, 3, z0, z1),
        trace("enable_to_driver", (2, -18), (12, -18), tw, z0, z1),
        trace("driver_to_gate", (20, -18), (29, -18), tw, z0, z1),
        trace("mosfet_to_load", (41, -18), (50, -18), pw, z0, z1),
        trace("load_to_conn", (60, -18), (72, -18), pw, z0, z1),
        trace("actuator_power_feed", (55, -16), (55, 42), pw, z0, z1),
    ]
    return "\n\n".join(chunks)


def bus_protection_module(params: dict, z0: float, z1: float) -> str:
    tw = params["board"]["trace_width_mm"]
    chunks = [
        connector("bus_in_conn", -72, -34, 4, z0, z1),
        ic_package("bus_switch_protector", (-48, -34), (10, 8), z1),
        ic_package("protected_device", (-21, -34), (10, 8), z1),
        smd_two_terminal("bus_series_res_1", (-62, -31), "h", "SMD_alumina_body", z1),
        smd_two_terminal("bus_series_res_2", (-62, -37), "h", "SMD_alumina_body", z1),
        smd_two_terminal("bus_tvs_1", (-36, -31), "h", "TVS_mold_compound", z1),
        smd_two_terminal("bus_tvs_2", (-36, -37), "h", "TVS_mold_compound", z1),
        trace("bus_raw_line_1", (-72, -31), (-64, -31), tw, z0, z1),
        trace("bus_after_res_1", (-60, -31), (-53, -31), tw, z0, z1),
        trace("bus_protected_1", (-43, -31), (-26, -31), tw, z0, z1),
        trace("bus_raw_line_2", (-72, -37), (-64, -37), tw, z0, z1),
        trace("bus_after_res_2", (-60, -37), (-53, -37), tw, z0, z1),
        trace("bus_protected_2", (-43, -37), (-26, -37), tw, z0, z1),
    ]
    return "\n\n".join(chunks)


def port_history(params: dict) -> str:
    h = params["board"]["thickness_mm"]
    cu = params["board"]["copper_thickness_mm"]
    z = h + cu
    gz = -cu
    ports = [
        (1, "GPIO_TTL_INPUT", (-72, 30), 1000),
        (2, "GPIO_CMOS_INPUT", (-72, 26), 1000),
        (3, "SPI_CS", (46, 34), 1000),
        (4, "SPI_SCK", (46, 32), 1000),
        (13, "SPI_MOSI", (46, 30), 1000),
        (14, "SPI_MISO", (46, 28), 1000),
        (5, "I2C_SDA", (65, 32), 1000),
        (6, "I2C_SCL", (65, 28), 1000),
        (7, "RESET_IN", (-72, -17), 1000),
        (8, "ENABLE_LATCH_IN", (-8, -18), 1000),
        (9, "ACTUATOR_OUT", (72, -18), 50),
        (10, "BUS_PROTECTED_1", (-26, -31), 1000),
        (11, "BUS_PROTECTED_2", (-26, -37), 1000),
        (12, "POWER_3V3_BUS", (0, 42), 10),
    ]
    return "\n\n".join(port(num, label, xy, z, gz, imp) for num, label, xy, imp in ports)


def geometry_history(params: dict) -> str:
    h = params["board"]["thickness_mm"]
    cu = params["board"]["copper_thickness_mm"]
    z0, z1 = h, h + cu
    return "\n\n".join(
        [
            board_history(params),
            gpio_module(params, z0, z1),
            spi_module(params, z0, z1),
            i2c_module(params, z0, z1),
            reset_module(params, z0, z1),
            enable_module(params, z0, z1),
            bus_protection_module(params, z0, z1),
        ]
    )


def make_history(params: dict) -> list[tuple[str, str]]:
    return [
        ("Python: set units", unit_history()),
        ("Python: define digital PCB materials", material_history(params)),
        ("Python: set open background", background_history()),
        ("Python: set open boundaries", boundary_history()),
        ("Python: create PyCubed-inspired digital module PCB", geometry_history(params)),
        ("Python: define module terminal ports", port_history(params)),
        ("Python: set frequency-domain solver", solver_history(params)),
    ]


def load_params() -> dict:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def write_history_file(path: Path, params: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "\n\n".join(f"' --- {title} ---\n{code}" for title, code in make_history(params))
    path.write_text("Sub Main()\n\n" + body + "\n\nEnd Sub\n", encoding="utf-8")


def connect_or_new() -> cst.interface.DesignEnvironment:
    if cst is None:
        raise RuntimeError("cst.interface is not available in this Python environment")
    for pid in cst.interface.running_design_environments():
        try:
            return cst.interface.DesignEnvironment.connect(pid)
        except Exception:
            continue
    return cst.interface.DesignEnvironment.new(options=["--m"])


def write_report() -> None:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        """# PyCubed 参考数字模块 PCB 建模说明

本工程基于 PyCubed 主板原理图中出现的 GPIO、SPI、I2C、RESET/watchdog、enable/actuator、bus protection 结构，抽象成一块可供电磁耦合分析的数字模块 PCB。

生成的 CST 工程：

- `cst_projects/pycubed_digital_modules.cst`
- `cst_projects/pycubed_digital_modules_history.vba`

## 六个模块

| 模块 | 对应 PyCubed 参考 | 本模型中的观察重点 |
|---|---|---|
| GPIO 输入 | Payload connector / GPIO_0..GPIO_5 | TTL/CMOS 输入阈值差异、误翻转 |
| SPI 总线 | MOSI/MISO/SCK/CS, FLASH/SD/RF chip select | 片选线、时钟线、数据线毛刺 |
| I2C 总线 | SDA/SCL, IMU/PWR I2C branches | 开漏总线受扰、上拉线耦合 |
| Reset/Watchdog | RESET, RESETN, WDI/WDO, PFI/PFO | 误复位、复位脉冲持续时间 |
| Enable/Actuator | ENAB_RF, ENAB_GPS, ENAB_BURN1/2 | 错误使能、输出驱动误动作 |
| Bus Protection | I2C/SPI bus protection sheet | 串联电阻、TVS、隔离器件前后对比 |

## 建模边界

这是几何与端口准备模型，尚未跑场求解。端口已经预留，后续可把该 PCB 放入已有机箱场环境，比较不同外部源位置对各数字模块的耦合强度。
""",
        encoding="utf-8-sig",
    )


def append_log() -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - build_pycubed_digital_modules.py

- Input parameter file: `{CONFIG.relative_to(ROOT)}`
- Output CST project path: `{PROJECT.relative_to(ROOT)}`
- Output result path: not generated
- Major changes: created a PyCubed-inspired digital modules PCB with GPIO, SPI, I2C, reset/watchdog, enable/actuator, and bus-protection sections.
- Known limitations or warnings: geometry and terminal-port model only; no CST field solve yet.

"""
        )


def build_project(params: dict) -> None:
    PROJECT.parent.mkdir(parents=True, exist_ok=True)
    write_history_file(HISTORY, params)
    print("Starting or connecting CST...", flush=True)
    de = connect_or_new()
    project = de.new_mws()
    try:
        for title, code in make_history(params):
            print(title, flush=True)
            project.model3d.add_to_history(title, code)
        print(f"Saving {PROJECT}", flush=True)
        project.save(str(PROJECT), include_results=False, allow_overwrite=True)
    finally:
        project.close()
    write_report()
    append_log()


def main() -> None:
    params = load_params()
    build_project(params)
    print(f"Wrote project: {PROJECT}")
    print(f"Wrote history: {HISTORY}")
    print(f"Wrote report: {REPORT}")


if __name__ == "__main__":
    main()
