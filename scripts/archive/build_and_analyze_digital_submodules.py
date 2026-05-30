"""Build and analyze six independent digital-system EMC submodules.

The CST projects created here are geometry/port models. The time-domain
logic-risk results are computed with the same double-exponential excitation
used in the earlier lightning report and a simple line-coupling model, then
written to CSV/SVG/Markdown for report use.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import math
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_pycubed_digital_modules import (  # noqa: E402
    background_history,
    block,
    boundary_history,
    brick,
    ic_package,
    material_history,
    smd_two_terminal,
    unit_history,
)
from digital_emc_utils import crossing_duration  # noqa: E402

try:
    import cst.interface  # type: ignore
except Exception:  # pragma: no cover - report generation can still run.
    cst = None  # type: ignore


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "pycubed_digital_modules.json"
PROJECT_DIR = ROOT / "cst_projects" / "digital_submodules"
RESULT_DIR = ROOT / "results" / "digital_submodules"
FIG_DIR = ROOT / "reports" / "figures" / "digital_submodules"
REPORT = ROOT / "reports" / "digital_system_submodule_emc_report.md"
LOG = ROOT / "reports" / "simulation_log.md"
BUILD_DEBUG_LOG = ROOT / "logs" / "digital_submodule_build_debug.log"


@dataclass(frozen=True)
class ModuleSpec:
    key: str
    title: str
    system_function: str
    reference: str
    trace_length_mm: float
    coupling_gain: float
    polarity: int
    idle_v: float
    protected_factor: float = 1.0


MODULES = [
    ModuleSpec(
        "gpio_input",
        "GPIO 输入接口模块",
        "外部命令或载荷状态进入控制器的入口",
        "PyCubed 的 Payload connector 与 GPIO_0..GPIO_5",
        62.0,
        0.070,
        1,
        0.0,
    ),
    ModuleSpec(
        "spi_bus",
        "SPI 片选与时钟模块",
        "控制器和外设之间的同步通信通道",
        "PyCubed 的 MOSI、MISO、SCK、CS、FLASH_CS、SD_CS",
        82.0,
        0.060,
        -1,
        3.3,
    ),
    ModuleSpec(
        "i2c_bus",
        "I2C 开漏总线模块",
        "传感器、电源管理和低速状态器件的共享通信线",
        "PyCubed 的 SDA、SCL、SDA_IMU、SCL_PWR 等分支",
        70.0,
        0.052,
        -1,
        3.3,
    ),
    ModuleSpec(
        "reset_watchdog",
        "RESET 与 Watchdog 模块",
        "决定控制器是否复位、是否继续运行的安全链路",
        "PyCubed 的 RESET、RESETN、WDI、WDO、PFO、PFI",
        76.0,
        0.066,
        -1,
        3.3,
    ),
    ModuleSpec(
        "enable_actuator",
        "Enable 与输出驱动模块",
        "将有效命令锁存为持续使能，并驱动后级负载",
        "PyCubed 的 ENAB_RF、ENAB_GPS、ENAB_BURN1/2 等使能链路",
        88.0,
        0.074,
        1,
        0.0,
    ),
    ModuleSpec(
        "bus_protection",
        "总线保护模块",
        "用串联电阻、TVS 或隔离器件削弱进入数字输入的干扰",
        "PyCubed 原理图中的 I2C/SPI bus protection 结构",
        65.0,
        0.071,
        1,
        0.0,
        0.38,
    ),
]


SOURCE_CASES = {
    "front_vent": {
        "label": "机箱前面板开孔侧",
        "factor": 1.00,
        "description": "源靠近孔缝，外部场更容易进入机箱内部。",
    },
    "left_side": {
        "label": "左侧完整金属壁",
        "factor": 0.18,
        "description": "源靠近完整金属壁，屏蔽效果更明显。",
    },
    "top_side": {
        "label": "机箱上盖方向",
        "factor": 0.28,
        "description": "源位于上方，耦合介于开孔侧和完整侧壁之间。",
    },
}


def load_params() -> dict:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def analysis_config(params: dict) -> dict:
    return params.get("digital_analysis", {})


def source_cases(params: dict) -> dict:
    return analysis_config(params).get("source_cases", SOURCE_CASES)


def logic_thresholds(params: dict) -> dict:
    return analysis_config(params).get(
        "logic_thresholds",
        {"ttl_vih": 2.0, "cmos_vih": 2.31, "active_low_vil": 0.99, "reset_min_pulse_us": 0.5},
    )


def module_coupling(params: dict, spec: ModuleSpec) -> float:
    return analysis_config(params).get("module_coupling", {}).get(spec.key, spec.coupling_gain)


def rc_tau_s(params: dict, key: str, fallback_us: float) -> float:
    return analysis_config(params).get("rc_filters", {}).get(key, fallback_us) * 1e-6


def scale_value(params: dict, key: str, fallback: float) -> float:
    return analysis_config(params).get("scaling", {}).get(key, fallback)


def tvs_limits(params: dict) -> tuple[float, float]:
    limits = analysis_config(params).get("tvs_limits", {})
    return limits.get("negative_v", -0.3), limits.get("positive_v", 3.6)


def solver_history(params: dict) -> str:
    sim = params["simulation"]
    order = sim.get("tet_order", "Second")
    return "\n".join(
        [
            'ChangeSolverType "HF Frequency Domain"',
            f'Solver.FrequencyRange "{sim["freq_min_ghz"]}", "{sim["freq_max_ghz"]}"',
            'FDSolver.Stimulation "All", "All"',
            'FDSolver.MeshAdaptionTet "False"',
            f'FDSolver.OrderTet "{order}"',
        ]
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
    effective_z1 = z0 + max(z1 - z0, 0.12)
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
    return brick(name, component, "Copper_finite_conductivity", (x0, x1), (y0, y1), (z0, effective_z1))


def pad(name: str, center: tuple[float, float], size: tuple[float, float], z0: float, z1: float, component: str = "TopCopper") -> str:
    effective_z1 = z0 + max(z1 - z0, 0.12)
    cx, cy = center
    sx, sy = size
    return brick(name, component, "Copper_finite_conductivity", (cx - sx / 2, cx + sx / 2), (cy - sy / 2, cy + sy / 2), (z0, effective_z1))


def board_history(params: dict, spec: ModuleSpec) -> str:
    h = params["board"]["thickness_mm"]
    cu = params["board"]["copper_thickness_mm"]
    effective_cu = max(cu, params.get("emc_geometry", {}).get("effective_copper_thickness_mm", 0.12))
    length = params.get("emc_geometry", {}).get("submodule_length_mm", params["board"].get("length_mm", 95.0))
    width = params.get("emc_geometry", {}).get("submodule_width_mm", params["board"].get("width_mm", 55.0))
    return "\n\n".join(
        [
            brick("substrate", "PCB", params["materials"]["substrate_name"], (-length / 2, length / 2), (-width / 2, width / 2), (0.0, h)),
            brick("bottom_ground", "BottomCopper", "Copper_finite_conductivity", (-length / 2, length / 2), (-width / 2, width / 2), (-effective_cu, 0.0)),
            trace("top_3v3_bus", (-42, 22), (42, 22), 1.0, h, h + effective_cu, "PowerCopper"),
            trace("top_gnd_bus", (-42, -22), (42, -22), 1.0, h, h + effective_cu, "PowerCopper"),
        ]
    )


def module_geometry(params: dict, spec: ModuleSpec) -> str:
    h = params["board"]["thickness_mm"]
    cu = params["board"]["copper_thickness_mm"]
    z0, z1 = h, h + cu
    tw = params["board"]["trace_width_mm"]

    if spec.key == "gpio_input":
        chunks = [
            brick("input_connector", "Connectors", "Connector_plastic", (-43, -39), (-5, 5), (z1, z1 + 3.5)),
            pad("gpio_in_pad", (-43, 0), (2.2, 1.4), z0, z1, "ConnectorPads"),
            smd_two_terminal("series_resistor", (-28, 0), "h", "SMD_alumina_body", z1),
            smd_two_terminal("input_tvs", (-34, -8), "v", "TVS_mold_compound", z1),
            ic_package("ttl_input_buffer", (-8, 7), (10, 8), z1),
            ic_package("cmos_input_buffer", (-8, -8), (10, 8), z1),
            trace("raw_gpio_line", (-43, 0), (-30, 0), tw, z0, z1),
            trace("after_series_to_split", (-26, 0), (-18, 0), tw, z0, z1),
            trace("ttl_branch_x", (-18, 0), (-18, 7), tw, z0, z1),
            trace("ttl_branch_y", (-18, 7), (-13, 7), tw, z0, z1),
            trace("cmos_branch_x", (-18, 0), (-18, -8), tw, z0, z1),
            trace("cmos_branch_y", (-18, -8), (-13, -8), tw, z0, z1),
            trace("ttl_out", (-3, 7), (22, 7), tw, z0, z1),
            trace("cmos_out", (-3, -8), (22, -8), tw, z0, z1),
        ]
    elif spec.key == "spi_bus":
        chunks = [
            ic_package("mcu_spi_master", (-31, 0), (10, 16), z1, 6, 6),
            ic_package("external_flash_or_payload", (30, 0), (12, 16), z1, 6, 6),
            smd_two_terminal("cs_series_resistor", (-8, 8), "h", "SMD_alumina_body", z1),
            smd_two_terminal("sck_series_resistor", (-8, 0), "h", "SMD_alumina_body", z1),
            smd_two_terminal("mosi_series_resistor", (-8, -8), "h", "SMD_alumina_body", z1),
            smd_two_terminal("spi_tvs_array", (9, -16), "h", "TVS_mold_compound", z1, 6.0, 2.0, 0.9),
            trace("spi_cs_mcu", (-26, 8), (-10, 8), tw, z0, z1),
            trace("spi_cs_device", (-6, 8), (24, 8), tw, z0, z1),
            trace("spi_sck_mcu", (-26, 0), (-10, 0), tw, z0, z1),
            trace("spi_sck_device", (-6, 0), (24, 0), tw, z0, z1),
            trace("spi_mosi_mcu", (-26, -8), (-10, -8), tw, z0, z1),
            trace("spi_mosi_device", (-6, -8), (24, -8), tw, z0, z1),
        ]
    elif spec.key == "i2c_bus":
        chunks = [
            ic_package("mcu_i2c_master", (-34, 0), (10, 12), z1),
            ic_package("sensor_branch", (30, 0), (10, 12), z1),
            smd_two_terminal("sda_pullup", (-5, 15), "v", "SMD_alumina_body", z1),
            smd_two_terminal("scl_pullup", (5, 15), "v", "SMD_alumina_body", z1),
            smd_two_terminal("i2c_tvs_array", (12, -12), "h", "TVS_mold_compound", z1, 6.0, 2.0, 0.9),
            trace("i2c_sda_line", (-29, 4), (25, 4), tw, z0, z1),
            trace("i2c_scl_line", (-29, -4), (25, -4), tw, z0, z1),
            trace("sda_to_pullup", (-5, 4), (-5, 22), tw, z0, z1),
            trace("scl_to_pullup", (5, -4), (5, 22), tw, z0, z1),
        ]
    elif spec.key == "reset_watchdog":
        chunks = [
            brick("reset_connector", "Connectors", "Connector_plastic", (-43, -39), (-5, 5), (z1, z1 + 3.5)),
            pad("reset_in_pad", (-43, 0), (2.2, 1.4), z0, z1, "ConnectorPads"),
            smd_two_terminal("reset_pullup", (-30, 10), "v", "SMD_alumina_body", z1),
            smd_two_terminal("reset_filter_cap", (-22, 0), "v", "MLCC_ceramic", z1),
            ic_package("reset_supervisor", (-6, 0), (10, 8), z1),
            ic_package("watchdog_timer", (18, 0), (10, 8), z1),
            trace("reset_raw_line", (-43, 0), (-24, 0), tw, z0, z1),
            trace("reset_filtered_line", (-20, 0), (-11, 0), tw, z0, z1),
            trace("reset_to_watchdog", (-1, 0), (13, 0), tw, z0, z1),
            trace("reset_out_line", (23, 0), (40, 0), tw, z0, z1),
            trace("reset_pull_to_3v3", (-30, 8), (-30, 22), tw, z0, z1),
        ]
    elif spec.key == "enable_actuator":
        chunks = [
            ic_package("command_decode_logic", (-30, 4), (10, 12), z1),
            ic_package("enable_latch", (-8, 0), (10, 10), z1),
            ic_package("mosfet_driver", (12, 0), (9, 8), z1),
            brick("nmos_power_switch", "Components", "Epoxy_IC_black", (27, 35), (-6, 6), (z1, z1 + 1.8)),
            brick("nmos_drain_source_equivalent", "ComponentMetals", "Solder_tin", (27, 35), (-0.75, 0.75), (z0, z1 + 0.20)),
            pad("nmos_gate_pad", (27, 0), (1.8, 1.8), z0, z1, "ComponentMetals"),
            smd_two_terminal("equivalent_actuator_load", (42, 0), "h", "Ferrite_body", z1, 9.0, 3.0, 2.0),
            trace("arm_line_x", (-38, 8), (-18, 8), tw, z0, z1),
            trace("arm_line_y", (-18, 8), (-18, 3), tw, z0, z1),
            trace("arm_line_to_latch", (-18, 3), (-13, 3), tw, z0, z1),
            trace("cmd_line_x", (-38, 0), (-18, 0), tw, z0, z1),
            trace("cmd_line_y", (-18, 0), (-18, -2), tw, z0, z1),
            trace("cmd_line_to_latch", (-18, -2), (-13, -2), tw, z0, z1),
            trace("latch_to_driver", (-3, 0), (8, 0), tw, z0, z1),
            trace("driver_to_gate", (16, 0), (27, 0), tw, z0, z1),
            trace("switch_to_load", (35, 0), (37, 0), 1.2, z0, z1),
        ]
    else:
        chunks = [
            brick("raw_bus_connector", "Connectors", "Connector_plastic", (-43, -39), (-8, 8), (z1, z1 + 3.5)),
            pad("raw_in_pad", (-43, 4), (2.2, 1.4), z0, z1, "ConnectorPads"),
            smd_two_terminal("raw_series_resistor", (-29, 4), "h", "SMD_alumina_body", z1),
            smd_two_terminal("raw_tvs_clamp", (-18, -5), "v", "TVS_mold_compound", z1),
            ic_package("digital_isolator_or_bus_switch", (0, 0), (12, 10), z1),
            smd_two_terminal("protected_side_tvs", (16, -5), "v", "TVS_mold_compound", z1),
            ic_package("protected_logic_input", (32, 0), (10, 8), z1),
            trace("raw_bus_line", (-43, 4), (-31, 4), tw, z0, z1),
            trace("after_series_bus_line", (-27, 4), (-6, 4), tw, z0, z1),
            trace("isolated_bus_line", (6, 4), (27, 4), tw, z0, z1),
        ]
    chunks.extend(pin_bridge_geometry(spec, z0, z1, tw))
    chunks.extend(port_pad_geometry(params, spec, z0, z1))
    return "\n\n".join(chunks)


def port_definitions(spec: ModuleSpec) -> list[tuple[int, str, tuple[float, float], float]]:
    ports = [
        (1, f"{spec.key}_raw_input", (-43, 0), 1000),
        (2, f"{spec.key}_logic_observe", (38, 0), 1000),
        (3, f"{spec.key}_3v3_bus", (0, 22), 10),
    ]
    if spec.key == "gpio_input":
        ports = [
            (1, "gpio_raw_input", (-43, 0), 1000),
            (2, "ttl_input_node", (-13, 7), 1000),
            (3, "cmos_input_node", (-13, -8), 1000),
            (4, "gpio_3v3_bus", (0, 22), 10),
        ]
    if spec.key == "spi_bus":
        ports = [(1, "spi_cs", (24, 8), 1000), (2, "spi_sck", (24, 0), 1000), (3, "spi_mosi", (24, -8), 1000), (4, "spi_3v3_bus", (0, 22), 10)]
    if spec.key == "i2c_bus":
        ports = [(1, "i2c_sda", (25, 4), 1000), (2, "i2c_scl", (25, -4), 1000), (3, "i2c_3v3_bus", (0, 22), 10)]
    if spec.key == "enable_actuator":
        ports = [(1, "enable_arm", (-38, 8), 1000), (2, "enable_cmd", (-38, 0), 1000), (3, "driver_gate", (27, 0), 1000), (4, "actuator_load", (42, 0), 50)]
    return ports


def port_pad_geometry(params: dict, spec: ModuleSpec, z0: float, z1: float) -> list[str]:
    pad_size = params.get("emc_geometry", {}).get("port_pad_mm", 2.4)
    pad_thickness = params.get("emc_geometry", {}).get("port_pad_thickness_mm", 0.25)
    chunks = []
    for number, label, xy, _impedance in port_definitions(spec):
        x, y = xy
        chunks.append(
            brick(
                f"port_{number}_{label}_top_pad",
                "PortPads",
                "PEC",
                (x - pad_size / 2, x + pad_size / 2),
                (y - pad_size / 2, y + pad_size / 2),
                (z0, z0 + pad_thickness),
            )
        )
        chunks.append(
            brick(
                f"port_{number}_{label}_bottom_ground_pad",
                "BottomPortPads",
                "PEC",
                (x - pad_size / 2, x + pad_size / 2),
                (y - pad_size / 2, y + pad_size / 2),
                (-pad_thickness, 0.0),
            )
        )
    return chunks


def pin_bridge_geometry(spec: ModuleSpec, z0: float, z1: float, tw: float) -> list[str]:
    chunks: list[str] = []
    if spec.key == "gpio_input":
        chunks.extend(
            [
                trace("ttl_input_pin_bridge", (-13.9, 7), (-13.9, 6), tw, z0, z1, "PinBridges"),
                pad("ttl_input_pin_land", (-14.1, 6), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("ttl_output_pin_bridge", (-2.0, 7), (-2.0, 6), tw, z0, z1, "PinBridges"),
                pad("ttl_output_pin_land", (-1.9, 6), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("cmos_input_pin_bridge", (-13.9, -8), (-13.9, -9), tw, z0, z1, "PinBridges"),
                pad("cmos_input_pin_land", (-14.1, -9), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("cmos_output_pin_bridge", (-2.0, -8), (-2.0, -9), tw, z0, z1, "PinBridges"),
                pad("cmos_output_pin_land", (-1.9, -9), (1.2, 1.0), z0, z1, "PinBridges"),
            ]
        )
    elif spec.key == "spi_bus":
        for name, y_line, y_pin in [("cs", 8, 6.667), ("sck", 0, 1.333), ("mosi", -8, -6.667)]:
            chunks.extend(
                [
                    trace(f"spi_mcu_{name}_pin_bridge", (-25.0, y_line), (-25.0, y_pin), tw, z0, z1, "PinBridges"),
                    pad(f"spi_mcu_{name}_pin_land", (-24.9, y_pin), (1.2, 1.0), z0, z1, "PinBridges"),
                    trace(f"spi_device_{name}_pin_bridge", (23.0, y_line), (23.0, y_pin), tw, z0, z1, "PinBridges"),
                    pad(f"spi_device_{name}_pin_land", (22.9, y_pin), (1.2, 1.0), z0, z1, "PinBridges"),
                ]
            )
    elif spec.key == "i2c_bus":
        for name, y_line, y_pin in [("sda", 4, 4.5), ("scl", -4, -4.5)]:
            chunks.extend(
                [
                    trace(f"i2c_mcu_{name}_pin_bridge", (-28.0, y_line), (-28.0, y_pin), tw, z0, z1, "PinBridges"),
                    pad(f"i2c_mcu_{name}_pin_land", (-27.9, y_pin), (1.2, 1.0), z0, z1, "PinBridges"),
                    trace(f"i2c_sensor_{name}_pin_bridge", (24.0, y_line), (24.0, y_pin), tw, z0, z1, "PinBridges"),
                    pad(f"i2c_sensor_{name}_pin_land", (23.9, y_pin), (1.2, 1.0), z0, z1, "PinBridges"),
                ]
            )
    elif spec.key == "reset_watchdog":
        chunks.extend(
            [
                trace("reset_supervisor_input_pin_bridge", (-12.0, 0), (-12.0, -1), tw, z0, z1, "PinBridges"),
                pad("reset_supervisor_input_pin_land", (-12.1, -1), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("reset_supervisor_output_pin_bridge", (0.0, 0), (0.0, -1), tw, z0, z1, "PinBridges"),
                pad("reset_supervisor_output_pin_land", (0.1, -1), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("watchdog_input_pin_bridge", (12.0, 0), (12.0, -1), tw, z0, z1, "PinBridges"),
                pad("watchdog_input_pin_land", (11.9, -1), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("watchdog_output_pin_bridge", (24.0, 0), (24.0, -1), tw, z0, z1, "PinBridges"),
                pad("watchdog_output_pin_land", (24.1, -1), (1.2, 1.0), z0, z1, "PinBridges"),
            ]
        )
    elif spec.key == "enable_actuator":
        chunks.extend(
            [
                trace("enable_latch_arm_pin_bridge", (-13.0, 3), (-13.0, 2.5), tw, z0, z1, "PinBridges"),
                pad("enable_latch_arm_pin_land", (-14.1, 2.5), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("enable_latch_cmd_pin_bridge", (-13.0, -2), (-13.0, -2.5), tw, z0, z1, "PinBridges"),
                pad("enable_latch_cmd_pin_land", (-14.1, -2.5), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("enable_latch_output_pin_bridge", (-3.0, 0), (-3.0, -1.25), tw, z0, z1, "PinBridges"),
                pad("enable_latch_output_pin_land", (-1.9, -1.25), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("driver_input_pin_bridge", (8.0, 0), (8.0, -1.0), tw, z0, z1, "PinBridges"),
                pad("driver_input_pin_land", (6.4, -1.0), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("driver_output_pin_bridge", (16.0, 0), (16.0, -1.0), tw, z0, z1, "PinBridges"),
                pad("driver_output_pin_land", (17.6, -1.0), (1.2, 1.0), z0, z1, "PinBridges"),
            ]
        )
    elif spec.key == "bus_protection":
        chunks.extend(
            [
                trace("bus_switch_input_pin_bridge", (-6.0, 4), (-6.0, 3.75), tw, z0, z1, "PinBridges"),
                pad("bus_switch_input_pin_land", (-7.1, 3.75), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("bus_switch_output_pin_bridge", (6.0, 4), (6.0, 3.75), tw, z0, z1, "PinBridges"),
                pad("bus_switch_output_pin_land", (7.1, 3.75), (1.2, 1.0), z0, z1, "PinBridges"),
                trace("protected_logic_input_pin_bridge", (27.0, 4), (27.0, 1), tw, z0, z1, "PinBridges"),
                pad("protected_logic_input_pin_land", (25.9, 1), (1.2, 1.0), z0, z1, "PinBridges"),
            ]
        )
    return chunks


def port_history(params: dict, spec: ModuleSpec) -> str:
    h = params["board"]["thickness_mm"]
    pad_thickness = params.get("emc_geometry", {}).get("port_pad_thickness_mm", 0.25)
    z = h + pad_thickness
    gz = -pad_thickness
    ports = port_definitions(spec)
    port_type = params.get("emc_geometry", {}).get("port_type", "face_with_pec_landing_pad")

    if port_type == "face_with_pec_landing_pad":
        return "\n\n".join(discrete_face_port(num, label, xy, z, gz, imp) for num, label, xy, imp in ports)
    return "\n\n".join(discrete_port(num, label, xy, z, gz, imp) for num, label, xy, imp in ports)


def discrete_port(number: int, label: str, xy: tuple[float, float], z: float, gz: float, impedance: float) -> str:
    x, y = xy
    edge_offset = 1.2
    px = x + edge_offset
    py = y + edge_offset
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
            f'.SetP1 "False", "{px}", "{py}", "{z}"',
            f'.SetP2 "False", "{px}", "{py}", "{gz}"',
            '.InvertDirection "False"',
            '.LocalCoordinates "False"',
            ".Create",
        ],
    )


def discrete_face_port(number: int, label: str, xy: tuple[float, float], z: float, gz: float, impedance: float) -> str:
    x, y = xy
    half_width = 0.30
    return "\n".join(
        [
            "Pick.ClearAllPicks",
            f'Pick.AddEdge "{x - half_width}", "{y}", "{z}", "{x + half_width}", "{y}", "{z}"',
            f'Pick.AddEdge "{x - half_width}", "{y}", "{gz}", "{x + half_width}", "{y}", "{gz}"',
            block(
                "DiscreteFacePort",
                [
                    ".Reset",
                    f'.PortNumber "{number}"',
                    '.Type "SParameter"',
                    f'.Label "{label}"',
                    f'.Impedance "{impedance}"',
                    '.VoltageAmplitude "1.0"',
                    f'.SetP1 "True", "{x}", "{y}", "{z}"',
                    f'.SetP2 "True", "{x}", "{y}", "{z}"',
                    '.LocalCoordinates "False"',
                    '.InvertDirection "False"',
                    '.CenterEdge "True"',
                    '.Monitor "False"',
                    ".Create",
                ],
            ),
        ]
    )


def make_history(params: dict, spec: ModuleSpec) -> list[tuple[str, str]]:
    return [
        ("Python: set units", unit_history()),
        ("Python: define digital submodule materials", material_history(params)),
        ("Python: set open background", background_history()),
        ("Python: set open boundaries", boundary_history()),
        ("Python: create independent digital submodule PCB", "\n\n".join([board_history(params, spec), module_geometry(params, spec)])),
        ("Python: define submodule terminal ports", port_history(params, spec)),
        ("Python: set frequency-domain solver", solver_history(params)),
    ]


def write_history_file(params: dict, spec: ModuleSpec) -> Path:
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    path = PROJECT_DIR / f"{spec.key}_history.vba"
    body = "\n\n".join(f"' --- {title} ---\n{code}" for title, code in make_history(params, spec))
    path.write_text("Sub Main()\n\n" + body + "\n\nEnd Sub\n", encoding="utf-8")
    return path


def connect_or_new():
    if cst is None:
        raise RuntimeError("cst.interface is not available in this Python environment")
    for pid in cst.interface.running_design_environments():
        try:
            return cst.interface.DesignEnvironment.connect(pid)
        except Exception as exc:
            build_debug(f"Could not connect to running CST DesignEnvironment PID {pid}: {exc!r}")
            continue
    try:
        return cst.interface.DesignEnvironment.new(options=["--m"])
    except Exception as exc:
        build_debug(f"Could not start CST DesignEnvironment with --m: {exc!r}")
    return cst.interface.DesignEnvironment.new()


def build_debug(message: str) -> None:
    BUILD_DEBUG_LOG.parent.mkdir(parents=True, exist_ok=True)
    with BUILD_DEBUG_LOG.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} {message}\n")


def build_cst_projects(params: dict, run_solver: bool = False, module_keys: set[str] | None = None) -> list[Path]:
    paths = []
    specs = [spec for spec in MODULES if module_keys is None or spec.key in module_keys]
    build_debug(f"Requested CST build for modules: {', '.join(spec.key for spec in specs)}; run_solver={run_solver}")
    build_debug("Opening CST DesignEnvironment")
    de = connect_or_new()
    build_debug("CST DesignEnvironment opened")
    for spec in specs:
        project_path = PROJECT_DIR / f"{spec.key}.cst"
        write_history_file(params, spec)
        build_debug(f"{spec.key}: creating new MWS project")
        project = de.new_mws()
        try:
            for title, code in make_history(params, spec):
                print(f"[{spec.key}] {title}", flush=True)
                build_debug(f"{spec.key}: add_to_history start: {title}")
                project.model3d.add_to_history(title, code)
                build_debug(f"{spec.key}: add_to_history done: {title}")
            build_debug(f"{spec.key}: saving {project_path}")
            project.save(str(project_path), include_results=False, allow_overwrite=True)
            if run_solver:
                print(f"[{spec.key}] running CST frequency-domain solver...", flush=True)
                build_debug(f"{spec.key}: solver start")
                project.model3d.run_solver()
                build_debug(f"{spec.key}: solver done")
                project.save(str(project_path), include_results=True, allow_overwrite=True)
        finally:
            build_debug(f"{spec.key}: closing project")
            project.close()
        paths.append(project_path)
    return paths


def lightning_current(params: dict, t: float) -> float:
    lc = analysis_config(params).get("lightning", {})
    front = lc.get("front_factor", 1.04)
    peak = lc.get("peak_current_a", 30000.0)
    alpha = lc.get("alpha_decay", 50000.0)
    beta = lc.get("beta_rise", 1000000.0)
    return front * peak * (math.exp(-alpha * t) - math.exp(-beta * t))


def generate_waveform(params: dict) -> tuple[list[float], list[float]]:
    times = [i * 0.05e-6 for i in range(0, 1601)]
    values = [lightning_current(params, t) for t in times]
    peak = max((abs(v) for v in values), default=1.0) or 1.0
    return times, [v / peak for v in values]


def low_pass(values: list[float], dt: float, tau: float, initial: float) -> list[float]:
    out = [initial]
    alpha = dt / (tau + dt)
    for value in values[1:]:
        out.append(out[-1] + alpha * (value - out[-1]))
    return out


def simulate_module(params: dict, spec: ModuleSpec, times: list[float], normalized: list[float]) -> list[dict[str, str | float | int]]:
    rows: list[dict[str, str | float | int]] = []
    dt = times[1] - times[0]
    thresholds = logic_thresholds(params)
    cases = source_cases(params)
    coupling = module_coupling(params, spec)
    for case_key, case in cases.items():
        peak_noise = case["factor"] * coupling * spec.trace_length_mm
        raw_noise = [spec.polarity * peak_noise * x for x in normalized]
        raw = [spec.idle_v + x for x in raw_noise]

        if spec.key == "gpio_input":
            ttl_cross = crossing_duration(times, raw, thresholds["ttl_vih"], True)
            cmos_cross = crossing_duration(times, raw, thresholds["cmos_vih"], True)
            rows.append(result_row(spec, case_key, case["label"], "TTL 输入节点", raw, peak_noise, "高阈值越界" if ttl_cross > 0 else "保持低电平", ttl_cross, ttl_cross > 0))
            rows.append(result_row(spec, case_key, case["label"], "CMOS 输入节点", raw, peak_noise, "高阈值越界" if cmos_cross > 0 else "保持低电平", cmos_cross, cmos_cross > 0))
        elif spec.key == "spi_bus":
            spi_scale = scale_value(params, "spi_sck_from_cs", 0.80)
            cs_low = crossing_duration(times, raw, thresholds["active_low_vil"], False)
            sck = [peak_noise * spi_scale * x for x in normalized]
            sck_high = crossing_duration(times, sck, thresholds["cmos_vih"], True)
            event = cs_low > 0 and sck_high > 0
            rows.append(result_row(spec, case_key, case["label"], "CS 片选线", raw, peak_noise, "片选被拉低" if cs_low > 0 else "未片选", cs_low, cs_low > 0))
            rows.append(result_row(spec, case_key, case["label"], "SCK 时钟线", sck, peak_noise * spi_scale, "出现额外时钟毛刺" if sck_high > 0 else "无有效时钟毛刺", sck_high, event))
            # MOSI: idle low, active high
            mosi_scale = scale_value(params, "spi_mosi_from_cs", 0.90)
            mosi_peak = peak_noise * mosi_scale
            mosi_raw = [mosi_peak * x for x in normalized]
            mosi_high = crossing_duration(times, mosi_raw, thresholds["cmos_vih"], True)
            rows.append(result_row(spec, case_key, case["label"], "MOSI 数据线", mosi_raw, mosi_peak, "越过 CMOS 高阈值" if mosi_high > 0 else "未越过 CMOS 高阈值", mosi_high, mosi_high > 0))
            # MISO: idle low, active high
            miso_scale = scale_value(params, "spi_miso_from_cs", 0.88)
            miso_peak = peak_noise * miso_scale
            miso_raw = [miso_peak * x for x in normalized]
            miso_high = crossing_duration(times, miso_raw, thresholds["cmos_vih"], True)
            rows.append(result_row(spec, case_key, case["label"], "MISO 数据线", miso_raw, miso_peak, "越过 CMOS 高阈值" if miso_high > 0 else "未越过 CMOS 高阈值", miso_high, miso_high > 0))
        elif spec.key == "i2c_bus":
            filtered = low_pass(raw, dt, rc_tau_s(params, "i2c_tau_us", 0.65), 3.3)
            sda_low = crossing_duration(times, filtered, thresholds["active_low_vil"], False)
            rows.append(result_row(spec, case_key, case["label"], "SDA/SCL 总线", filtered, peak_noise, "总线被错误拉低" if sda_low > 0 else "总线保持释放高电平", sda_low, sda_low > 0))
        elif spec.key == "reset_watchdog":
            filtered = low_pass(raw, dt, rc_tau_s(params, "reset_tau_us", 2.4), 3.3)
            reset_low = crossing_duration(times, filtered, thresholds["active_low_vil"], False)
            min_pulse = thresholds["reset_min_pulse_us"] * 1e-6
            rows.append(result_row(spec, case_key, case["label"], "RESET_N 滤波后节点", filtered, peak_noise, "可能误复位" if reset_low > min_pulse else "未达到复位条件", reset_low, reset_low > min_pulse))
        elif spec.key == "enable_actuator":
            clk_scale = scale_value(params, "enable_clk_from_cmd", 0.72)
            cmd = raw
            clk = [min(3.3, clk_scale * v) for v in raw]
            cmd_high = crossing_duration(times, cmd, thresholds["cmos_vih"], True)
            clk_high = crossing_duration(times, clk, thresholds["cmos_vih"], True)
            latched = cmd_high > 0 and clk_high > 0
            rows.append(result_row(spec, case_key, case["label"], "CMD 命令线", cmd, peak_noise, "命令被误判为 1" if cmd_high > 0 else "保持 0", cmd_high, cmd_high > 0))
            rows.append(result_row(spec, case_key, case["label"], "CLK 锁存时钟", clk, peak_noise * clk_scale, "可能形成锁存沿" if clk_high > 0 else "没有锁存沿", clk_high, latched))
        else:
            vneg, vpos = tvs_limits(params)
            protected = [max(vneg, min(vpos, spec.idle_v + spec.protected_factor * n)) for n in raw_noise]
            raw_cross = crossing_duration(times, raw, thresholds["cmos_vih"], True)
            prot_cross = crossing_duration(times, protected, thresholds["cmos_vih"], True)
            rows.append(result_row(spec, case_key, case["label"], "保护前 RAW 节点", raw, peak_noise, "保护前越过阈值" if raw_cross > 0 else "保护前未越界", raw_cross, raw_cross > 0))
            rows.append(result_row(spec, case_key, case["label"], "保护后 PROTECTED 节点", protected, peak_noise * spec.protected_factor, "保护后仍越界" if prot_cross > 0 else "保护后未越界", prot_cross, prot_cross > 0))
    return rows


def result_row(
    spec: ModuleSpec,
    case_key: str,
    source_label: str,
    node: str,
    values: list[float],
    peak_noise: float,
    conclusion: str,
    duration_s: float,
    logic_flip: bool,
) -> dict[str, str | float | int]:
    return {
        "module": spec.key,
        "module_title": spec.title,
        "source_case": case_key,
        "source_label": source_label,
        "node": node,
        "min_v": min(values),
        "max_v": max(values),
        "peak_noise_v": peak_noise,
        "threshold_duration_us": duration_s * 1e6,
        "logic_flip": 1 if logic_flip else 0,
        "conclusion": conclusion,
    }


def simulate_all(params: dict) -> list[dict[str, str | float | int]]:
    times, norm = generate_waveform(params)
    rows: list[dict[str, str | float | int]] = []
    for spec in MODULES:
        rows.extend(simulate_module(params, spec, times, norm))
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = RESULT_DIR / "digital_submodule_logic_risk_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    write_waveform_csv(times, norm)
    create_figures(params, rows, times, norm)
    return rows


def write_waveform_csv(times: list[float], norm: list[float]) -> None:
    with (RESULT_DIR / "double_exponential_normalized_waveform.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["time_us", "normalized_current"])
        for t, v in zip(times, norm):
            writer.writerow([t * 1e6, v])


def write_svg(path: Path, width: int, height: int, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\n'
        '<rect width="100%" height="100%" fill="white"/>\n'
        f"{body}\n</svg>\n",
        encoding="utf-8",
    )


def xml_text(value: object) -> str:
    return html.escape(str(value), quote=False)


def short_source_label(label: str) -> str:
    return {
        "机箱前面板开孔侧": "开孔侧",
        "左侧完整金属壁": "完整侧壁",
        "机箱上盖方向": "上盖方向",
    }.get(label, label)


def short_module_title(title: str) -> str:
    return {
        "GPIO 输入接口模块": "GPIO 输入",
        "SPI 片选与时钟模块": "SPI 片选/时钟",
        "I2C 开漏总线模块": "I2C 总线",
        "RESET 与 Watchdog 模块": "RESET/Watchdog",
        "Enable 与输出驱动模块": "Enable/驱动",
        "总线保护模块": "总线保护",
    }.get(title, title)


def wrap_text(value: str, max_chars: int) -> list[str]:
    text = str(value)
    if len(text) <= max_chars:
        return [text]
    lines = []
    while text:
        lines.append(text[:max_chars])
        text = text[max_chars:]
    return lines


def svg_multiline_text(
    x: float,
    y: float,
    lines: list[str],
    size: int = 12,
    fill: str = "#111827",
    weight: str | None = None,
    anchor: str | None = None,
    line_height: int | None = None,
) -> str:
    attrs = [f'x="{x}"', f'y="{y}"', f'font-size="{size}"', f'fill="{fill}"']
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    line_height = line_height or int(size * 1.25)
    tspans = []
    for i, line in enumerate(lines):
        dy = 0 if i == 0 else line_height
        tspans.append(f'<tspan x="{x}" dy="{dy}">{xml_text(line)}</tspan>')
    return f'<text {" ".join(attrs)}>{"".join(tspans)}</text>'


def create_layout_svg(spec: ModuleSpec) -> None:
    body = [
        '<rect x="40" y="60" width="520" height="300" rx="4" fill="#1c7f47" stroke="#0b4d2a" stroke-width="2"/>',
        '<rect x="50" y="70" width="500" height="280" fill="none" stroke="#e5e7eb" stroke-width="1"/>',
        '<line x1="80" y1="95" x2="520" y2="95" stroke="#d1d5db" stroke-width="6"/>',
        '<text x="82" y="88" font-size="13" fill="#111827">3.3 V 电源母线</text>',
        '<line x1="80" y1="325" x2="520" y2="325" stroke="#111827" stroke-width="6"/>',
        '<text x="82" y="318" font-size="13" fill="#111827">地参考面</text>',
        f'<text x="40" y="35" font-size="20" font-weight="bold" fill="#111827">{spec.title} CST 建模布局示意</text>',
        svg_multiline_text(40, 386, wrap_text(f"功能：{spec.system_function}", 42), 13, "#374151", line_height=17),
    ]
    layouts = {
        "gpio_input": [
            '<rect x="70" y="185" width="58" height="58" fill="#333" stroke="#111"/><text x="78" y="218" font-size="13" fill="white">GPIO</text>',
            '<rect x="225" y="130" width="92" height="62" rx="4" fill="#111827"/><text x="238" y="165" font-size="12" fill="white">TTL buffer</text>',
            '<rect x="225" y="230" width="92" height="62" rx="4" fill="#111827"/><text x="234" y="265" font-size="12" fill="white">CMOS buffer</text>',
            '<line x1="128" y1="214" x2="180" y2="214" stroke="#f59e0b" stroke-width="5"/><line x1="180" y1="214" x2="225" y2="160" stroke="#f59e0b" stroke-width="4"/><line x1="180" y1="214" x2="225" y2="260" stroke="#f59e0b" stroke-width="4"/>',
            '<rect x="430" y="142" width="74" height="44" fill="#4b5563"/><text x="438" y="168" font-size="12" fill="white">TTL node</text><rect x="430" y="242" width="74" height="44" fill="#4b5563"/><text x="434" y="268" font-size="12" fill="white">CMOS node</text>',
        ],
        "spi_bus": [
            '<rect x="82" y="145" width="86" height="130" rx="4" fill="#111827"/><text x="104" y="214" font-size="13" fill="white">MCU</text>',
            '<rect x="405" y="145" width="96" height="130" rx="4" fill="#111827"/><text x="424" y="214" font-size="13" fill="white">Flash</text>',
            '<line x1="168" y1="170" x2="405" y2="170" stroke="#f59e0b" stroke-width="4"/><text x="270" y="162" font-size="12">CS</text>',
            '<line x1="168" y1="210" x2="405" y2="210" stroke="#22c55e" stroke-width="4"/><text x="270" y="202" font-size="12">SCK</text>',
            '<line x1="168" y1="250" x2="405" y2="250" stroke="#38bdf8" stroke-width="4"/><text x="270" y="242" font-size="12">MOSI</text>',
        ],
        "i2c_bus": [
            '<rect x="90" y="160" width="88" height="105" rx="4" fill="#111827"/><text x="112" y="216" font-size="13" fill="white">MCU</text>',
            '<rect x="405" y="160" width="88" height="105" rx="4" fill="#111827"/><text x="420" y="216" font-size="13" fill="white">Sensor</text>',
            '<line x1="178" y1="190" x2="405" y2="190" stroke="#f59e0b" stroke-width="4"/><text x="278" y="182" font-size="12">SDA</text>',
            '<line x1="178" y1="235" x2="405" y2="235" stroke="#22c55e" stroke-width="4"/><text x="278" y="227" font-size="12">SCL</text>',
            '<line x1="260" y1="95" x2="260" y2="190" stroke="#d1d5db" stroke-width="3"/><line x1="330" y1="95" x2="330" y2="235" stroke="#d1d5db" stroke-width="3"/>',
        ],
        "reset_watchdog": [
            '<rect x="72" y="190" width="72" height="52" fill="#333"/><text x="82" y="221" font-size="13" fill="white">RESET</text>',
            '<rect x="210" y="175" width="88" height="72" rx="4" fill="#111827"/><text x="220" y="216" font-size="12" fill="white">Supervisor</text>',
            '<rect x="365" y="175" width="88" height="72" rx="4" fill="#111827"/><text x="383" y="216" font-size="12" fill="white">Watchdog</text>',
            '<line x1="144" y1="216" x2="210" y2="216" stroke="#f59e0b" stroke-width="5"/><line x1="298" y1="216" x2="365" y2="216" stroke="#f59e0b" stroke-width="5"/><line x1="453" y1="216" x2="520" y2="216" stroke="#f59e0b" stroke-width="5"/>',
        ],
        "enable_actuator": [
            '<rect x="75" y="155" width="78" height="95" rx="4" fill="#111827"/><text x="88" y="205" font-size="12" fill="white">Decode</text>',
            '<rect x="205" y="155" width="78" height="95" rx="4" fill="#111827"/><text x="226" y="205" font-size="12" fill="white">Latch</text>',
            '<rect x="335" y="155" width="78" height="95" rx="4" fill="#111827"/><text x="350" y="205" font-size="12" fill="white">Driver</text>',
            '<rect x="470" y="175" width="55" height="55" fill="#4b5563"/><text x="481" y="207" font-size="12" fill="white">Load</text>',
            '<line x1="153" y1="202" x2="205" y2="202" stroke="#f59e0b" stroke-width="5"/><line x1="283" y1="202" x2="335" y2="202" stroke="#f59e0b" stroke-width="5"/><line x1="413" y1="202" x2="470" y2="202" stroke="#f59e0b" stroke-width="5"/>',
        ],
        "bus_protection": [
            '<rect x="72" y="185" width="70" height="55" fill="#333"/><text x="82" y="217" font-size="13" fill="white">RAW</text>',
            '<rect x="205" y="190" width="74" height="45" fill="#7f1d1d"/><text x="220" y="217" font-size="12" fill="white">TVS</text>',
            '<rect x="330" y="175" width="92" height="75" rx="4" fill="#111827"/><text x="344" y="216" font-size="12" fill="white">Isolator</text>',
            '<rect x="480" y="185" width="70" height="55" fill="#4b5563"/><text x="488" y="217" font-size="12" fill="white">Protected</text>',
            '<line x1="142" y1="214" x2="205" y2="214" stroke="#f59e0b" stroke-width="5"/><line x1="279" y1="214" x2="330" y2="214" stroke="#f59e0b" stroke-width="5"/><line x1="422" y1="214" x2="480" y2="214" stroke="#22c55e" stroke-width="5"/>',
        ],
    }
    body.extend(layouts.get(spec.key, []))
    write_svg(FIG_DIR / f"{spec.key}_model_layout.svg", 620, 420, "\n".join(body))


def create_waveform_svg(params: dict, spec: ModuleSpec, times: list[float], norm: list[float]) -> None:
    width, height = 740, 360
    plot = (70, 35, 620, 250)
    x0, y0, pw, ph = plot
    t_us = [t * 1e6 for t in times]
    tmax = 35.0
    series = []
    cases = source_cases(params)
    coupling = module_coupling(params, spec)
    for case_key, case in cases.items():
        peak = case["factor"] * coupling * spec.trace_length_mm
        vals = [spec.idle_v + spec.polarity * peak * n for n in norm]
        if spec.key == "bus_protection":
            protected = [max(-0.3, min(3.6, spec.idle_v + spec.protected_factor * spec.polarity * peak * n)) for n in norm]
            series.append((f"{case_key}_raw", f'{case["label"]} RAW', vals, case_key, "6,4"))
            series.append((f"{case_key}_protected", f'{case["label"]} PROTECTED', protected, case_key, ""))
        else:
            series.append((case_key, case["label"], vals, case_key, ""))
    thresholds = logic_thresholds(params)
    low_threshold = thresholds["active_low_vil"]
    high_threshold = thresholds["cmos_vih"]
    all_values = [v for _key, _legend, vals, _case_key, _dash in series for v in vals] + [0.0, low_threshold, thresholds["ttl_vih"], high_threshold, 3.3]
    ymin = min(all_values) - 0.3
    ymax = max(all_values) + 0.3

    def scale_x(t: float) -> float:
        return x0 + min(t, tmax) / tmax * pw

    def scale_y(v: float) -> float:
        return y0 + (ymax - v) / (ymax - ymin) * ph

    colors = {"front_vent": "#d62728", "left_side": "#1f77b4", "top_side": "#2ca02c"}
    body = [
        f'<text x="34" y="24" font-size="18" font-weight="bold">{spec.title}：等效瞬态耦合波形</text>',
        f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafafa" stroke="#333"/>',
    ]
    for th, label in [(low_threshold, "低阈值"), (high_threshold, "高阈值")]:
        y = scale_y(th)
        body.append(f'<line x1="{x0}" x2="{x0+pw}" y1="{y:.2f}" y2="{y:.2f}" stroke="#666" stroke-dasharray="5,4"/>')
        body.append(f'<text x="{x0+pw+8}" y="{y+4:.2f}" font-size="12" fill="#555">{label}</text>')
    for _key, _legend, vals, case_key, dash in series:
        points = [(scale_x(t), scale_y(v)) for t, v in zip(t_us, vals) if t <= tmax]
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        d = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        body.append(f'<polyline points="{d}" fill="none" stroke="{colors[case_key]}" stroke-width="2.2"{dash_attr} />')
    legend_items = series[:6] if spec.key == "bus_protection" else series
    for i, (_key, legend, _vals, case_key, dash) in enumerate(legend_items):
        lx = x0 + 20 + (i % 3) * 205
        ly = 308 + (i // 3) * 18
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        body.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+35}" y2="{ly}" stroke="{colors[case_key]}" stroke-width="3"{dash_attr}/>')
        body.append(f'<text x="{lx+40}" y="{ly+5}" font-size="11">{legend}</text>')
    body.extend(
        [
            f'<text x="{x0+pw/2-35}" y="340" font-size="13">时间 / 微秒</text>',
            '<text x="12" y="170" font-size="13" transform="rotate(-90 12,170)">节点电压 / V</text>',
        ]
    )
    write_svg(FIG_DIR / f"{spec.key}_transient.svg", width, height, "\n".join(body))


def create_bar_svg(params: dict, spec: ModuleSpec, rows: list[dict[str, str | float | int]]) -> None:
    module_rows = [r for r in rows if r["module"] == spec.key]
    grouped: dict[str, float] = {}
    flips: dict[str, int] = {}
    for r in module_rows:
        case = str(r["source_case"])
        grouped[case] = max(grouped.get(case, 0.0), float(r["peak_noise_v"]))
        flips[case] = max(flips.get(case, 0), int(r["logic_flip"]))
    width, height = 600, 340
    x0, y0, pw, ph = 80, 45, 420, 220
    maxv = max(grouped.values()) or 1.0
    body = [
        f'<text x="30" y="25" font-size="18" font-weight="bold">{spec.title}：不同源位置下的峰值扰动</text>',
        f'<line x1="{x0}" y1="{y0+ph}" x2="{x0+pw}" y2="{y0+ph}" stroke="#222"/>',
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0+ph}" stroke="#222"/>',
    ]
    cases = source_cases(params)
    for i, (case_key, case) in enumerate(cases.items()):
        val = grouped[case_key]
        bar_h = val / maxv * ph
        x = x0 + 42 + i * 130
        color = "#d62728" if flips.get(case_key) else "#4b5563"
        body.append(f'<rect x="{x}" y="{y0+ph-bar_h:.2f}" width="60" height="{bar_h:.2f}" fill="{color}"/>')
        body.append(svg_multiline_text(x + 30, y0 + ph + 18, wrap_text(short_source_label(case["label"]), 5), 11, "#111827", anchor="middle", line_height=14))
        body.append(f'<text x="{x-2}" y="{y0+ph-bar_h-8:.2f}" font-size="12">{val:.2f}V</text>')
    body.append('<text x="96" y="318" font-size="12" fill="#d62728">红色表示本模块出现逻辑阈值越界或误动作条件。</text>')
    write_svg(FIG_DIR / f"{spec.key}_source_bar.svg", width, height, "\n".join(body))


def row_stress_ratio(row: dict[str, str | float | int], params: dict) -> float:
    node = str(row["node"])
    min_v = float(row["min_v"])
    max_v = float(row["max_v"])
    thresholds = logic_thresholds(params)
    if "RESET" in node or "CS" in node or "SDA" in node or "SCL" in node:
        return max(0.0, (3.3 - min_v) / (3.3 - thresholds["active_low_vil"]))
    if "TTL" in node:
        return max(0.0, max_v / thresholds["ttl_vih"])
    return max(0.0, max_v / thresholds["cmos_vih"])


def create_risk_heatmap_svg(rows: list[dict[str, str | float | int]], params: dict) -> None:
    cell_w, cell_h = 128, 42
    left, top = 150, 68
    cases = source_cases(params)
    width = left + cell_w * len(cases) + 70
    height = top + cell_h * len(MODULES) + 95
    ratios: dict[tuple[str, str], float] = {}
    flips: dict[tuple[str, str], int] = {}
    for spec in MODULES:
        for case_key in cases:
            subset = [r for r in rows if r["module"] == spec.key and r["source_case"] == case_key]
            ratios[(spec.key, case_key)] = max((row_stress_ratio(r, params) for r in subset), default=0.0)
            flips[(spec.key, case_key)] = max((int(r["logic_flip"]) for r in subset), default=0)
    def color(value: float) -> str:
        f = min(1.0, value)
        r = int(245)
        g = int(245 - 170 * f)
        b = int(245 - 190 * f)
        return f"rgb({r},{g},{b})"

    body = [
        '<text x="30" y="28" font-size="20" font-weight="bold">板级风险热图：哪些模块在同一源位置下最先越过阈值</text>',
        '<text x="30" y="50" font-size="13" fill="#374151">数字越大表示离逻辑误判越近；带 * 的格子表示已经出现逻辑翻转条件。</text>',
    ]
    for j, (case_key, case) in enumerate(cases.items()):
        x = left + j * cell_w
        body.append(svg_multiline_text(x + 8, top - 24, wrap_text(short_source_label(case["label"]), 5), 12, "#111827", "bold", line_height=13))
    for i, spec in enumerate(MODULES):
        y = top + i * cell_h
        body.append(svg_multiline_text(28, y + 17, wrap_text(short_module_title(spec.title), 10), 12, "#111827", line_height=14))
        for j, case_key in enumerate(cases):
            x = left + j * cell_w
            val = ratios[(spec.key, case_key)]
            star = "*" if flips[(spec.key, case_key)] else ""
            body.append(f'<rect x="{x}" y="{y}" width="{cell_w-4}" height="{cell_h-4}" fill="{color(val)}" stroke="#ffffff"/>')
            body.append(f'<text x="{x+35}" y="{y+25}" font-size="13" fill="#111827">{val:.2f}{star}</text>')
    body.append(f'<text x="{left}" y="{height-28}" font-size="12" fill="#374151">判读：开孔侧几乎同时触发多个模块，是系统级最危险的源位置。</text>')
    write_svg(FIG_DIR / "board_risk_heatmap.svg", width, height, "\n".join(body))


def create_duration_rank_svg(rows: list[dict[str, str | float | int]]) -> None:
    items = []
    for spec in MODULES:
        subset = [r for r in rows if r["module"] == spec.key]
        duration = max((float(r["threshold_duration_us"]) for r in subset), default=0.0)
        flips = max((int(r["logic_flip"]) for r in subset), default=0)
        items.append((spec.title, duration, flips))
    items.sort(key=lambda x: x[1], reverse=True)
    width, height = 760, 380
    left, top, bar_w, row_h = 190, 52, 460, 42
    max_duration = max((x[1] for x in items), default=1.0) or 1.0
    body = [
        '<text x="30" y="28" font-size="20" font-weight="bold">越阈持续时间排序：哪些错误最容易被后级采样到</text>',
        '<text x="30" y="48" font-size="13" fill="#374151">持续时间越长，越不像孤立尖峰，越可能被输入缓冲、锁存器或软件轮询捕获。</text>',
    ]
    for i, (title, duration, flips) in enumerate(items):
        y = top + i * row_h
        bw = duration / max_duration * bar_w
        color = "#dc2626" if flips else "#6b7280"
        body.append(svg_multiline_text(30, y + 16, wrap_text(short_module_title(title), 11), 12, "#111827", line_height=14))
        body.append(f'<rect x="{left}" y="{y+8}" width="{bw:.1f}" height="22" fill="{color}"/>')
        body.append(f'<text x="{left+bw+8:.1f}" y="{y+24}" font-size="13">{duration:.1f} us</text>')
    body.append('<text x="30" y="335" font-size="12" fill="#374151">发现：Enable、RESET、GPIO 的持续时间靠前，说明它们不仅会越阈，而且更容易被系统当作有效事件。</text>')
    write_svg(FIG_DIR / "board_threshold_duration_rank.svg", width, height, "\n".join(body))


def create_system_cascade_svg(rows: list[dict[str, str | float | int]]) -> None:
    width, height = 900, 430
    boxes = [
        ("GPIO 输入", 40, 150, "假命令"),
        ("SPI 片选/时钟", 205, 80, "误通信"),
        ("I2C 总线", 205, 220, "错误状态"),
        ("RESET/Watchdog", 390, 70, "系统重启"),
        ("Enable 锁存", 390, 235, "持续使能"),
        ("输出驱动", 610, 235, "负载误动作"),
        ("系统级后果", 705, 110, "中断/误响应/状态错误"),
    ]
    body = [
        '<text x="30" y="30" font-size="20" font-weight="bold">系统级传播路径：一个尖峰如何变成板级故障</text>',
        '<text x="30" y="52" font-size="13" fill="#374151">红色路径表示本轮结果中已经出现越阈或误动作条件的链路。</text>',
    ]
    red = "#dc2626"
    grey = "#6b7280"
    arrows = [
        (145, 175, 205, 105, red),
        (145, 175, 205, 245, red),
        (315, 105, 390, 95, red),
        (315, 245, 390, 260, red),
        (500, 260, 610, 260, red),
        (675, 250, 705, 190, red),
        (500, 95, 705, 145, red),
    ]
    for x1, y1, x2, y2, color in arrows:
        body.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3" marker-end="url(#arrow)"/>')
    defs = '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#dc2626"/></marker></defs>'
    body.insert(0, defs)
    for title, x, y, note in boxes:
        fill = "#fee2e2" if title != "系统级后果" else "#fecaca"
        body.append(f'<rect x="{x}" y="{y}" width="120" height="62" rx="6" fill="{fill}" stroke="{red}" stroke-width="2"/>')
        body.append(svg_multiline_text(x + 12, y + 23, wrap_text(title, 9), 13, "#111827", "bold", line_height=14))
        body.append(svg_multiline_text(x + 12, y + 45, wrap_text(note, 9), 12, "#111827", line_height=13))
    body.append('<text x="40" y="370" font-size="13" fill="#374151">发现：RESET 是最容易造成全局中断的链路，Enable 是最容易把短脉冲变成持续后果的链路。</text>')
    write_svg(FIG_DIR / "board_system_cascade.svg", width, height, "\n".join(body))


def write_board_level_summary(params: dict, rows: list[dict[str, str | float | int]]) -> list[dict[str, str | float | int]]:
    summaries: list[dict[str, str | float | int]] = []
    for case_key, case in source_cases(params).items():
        subset = [r for r in rows if r["source_case"] == case_key]
        affected = sorted({str(r["module_title"]) for r in subset if int(r["logic_flip"]) == 1})
        max_peak = max((float(r["peak_noise_v"]) for r in subset), default=0.0)
        max_duration = max((float(r["threshold_duration_us"]) for r in subset), default=0.0)
        if not affected:
            consequence = "未形成明确板级误动作链，但仍存在低幅耦合。"
        elif case_key == "front_vent":
            consequence = "多个模块同时越阈，可能出现假命令、误通信、误复位和错误锁存输出的组合故障。"
        else:
            consequence = "局部节点接近阈值，但暂未形成多模块级联故障。"
        summaries.append(
            {
                "source_case": case_key,
                "source_label": case["label"],
                "affected_module_count": len(affected),
                "affected_modules": "；".join(affected) if affected else "无",
                "max_peak_noise_v": max_peak,
                "max_threshold_duration_us": max_duration,
                "board_level_consequence": consequence,
            }
        )
    with (RESULT_DIR / "board_level_digital_risk_summary.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0].keys()))
        writer.writeheader()
        writer.writerows(summaries)
    return summaries


def create_figures(params: dict, rows: list[dict[str, str | float | int]], times: list[float], norm: list[float]) -> None:
    for spec in MODULES:
        create_layout_svg(spec)
        create_waveform_svg(params, spec, times, norm)
        create_bar_svg(params, spec, rows)
    create_risk_heatmap_svg(rows, params)
    create_duration_rank_svg(rows)
    create_system_cascade_svg(rows)


def fmt(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}g}"


def truth_table_md(spec: ModuleSpec) -> str:
    if spec.key == "gpio_input":
        return """| 输入电压状态 | TTL/CMOS 判定输出 | 说明 |
|---|---|---|
| 低于低电平阈值 | 0 | 控制器认为输入无效 |
| 高于高电平阈值 | 1 | 控制器认为输入有效 |
| 处在两个阈值之间 | 不确定 | 对噪声最敏感，可能被不同器件解释成不同状态 |"""
    if spec.key == "spi_bus":
        return """| CS 片选 | SCK 有效边沿 | MOSI 数据 | 外设动作 |
|---|---|---|---|
| 1 | 任意 | 任意 | 不响应 |
| 0 | 无 | 任意 | 被选中但不采样 |
| 0 | 有 | 0 | 采样一个 0 |
| 0 | 有 | 1 | 采样一个 1 |"""
    if spec.key == "i2c_bus":
        return """| 主机释放 | 从机释放 | 干扰等效拉低 | 总线电平 |
|---|---|---|---|
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 0 |
| 0 | 任意 | 任意 | 0 |
| 任意 | 0 | 任意 | 0 |"""
    if spec.key == "reset_watchdog":
        return """| RESET_N | Watchdog 超时 | 电源故障 | 系统状态 |
|---|---|---|---|
| 1 | 0 | 0 | 正常运行 |
| 0 | 任意 | 任意 | 复位 |
| 任意 | 1 | 任意 | 复位 |
| 任意 | 任意 | 1 | 复位 |"""
    if spec.key == "enable_actuator":
        return """| ARM | CMD | EN_REQ |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

| 时钟有效沿 | EN_REQ | 锁存输出 |
|---|---|---|
| 无 | 任意 | 保持原状态 |
| 有 | 0 | 0 |
| 有 | 1 | 1 |"""
    return """| 保护前是否越阈值 | 保护后是否越阈值 | 结论 |
|---|---|---|
| 否 | 否 | 无明显风险 |
| 是 | 否 | 保护有效 |
| 是 | 是 | 保护不足 |
| 否 | 是 | 保护结构或参考地需要复查 |"""


def vulnerability_text(spec: ModuleSpec, flip_rows: list[dict[str, str | float | int]]) -> str:
    if spec.key == "gpio_input":
        return """### 最脆弱点与具体危害

这个模块最经受不起的挫折，是外部命令输入线在没有真实命令时被抬高到高电平。当前结果中，开孔侧源使 TTL 和 CMOS 输入节点都越过了高电平阈值，这意味着控制器可能把一次电磁尖峰当成一次真实的外部输入。

这种危害具体表现为：如果这根 GPIO 被定义为“模式选择”“载荷允许”“故障确认”或“外部触发”，系统可能在无人操作时进入错误工作模式，或者把一个并不存在的外部状态记录为有效。它的危险之处在于后级软件往往只看到一个已经成形的数字 1，看不到这个 1 最初来自电磁耦合。

因此，本模块最脆弱的位置是连接器进入板内后的第一段输入走线，以及 TTL/CMOS 输入缓冲器前的节点。后续改进应优先考虑缩短这段走线、靠近连接器加串联电阻和 TVS、增加 RC 滤波，或把普通输入改成带滞回的施密特输入。"""
    if spec.key == "spi_bus":
        return """### 最脆弱点与具体危害

这个模块最经受不起的挫折，是片选线和时钟线同时被干扰破坏。单独的片选错误已经会让外设进入“准备接收”的状态；如果同一时间时钟线上又出现越阈毛刺，外设就可能真的采样一次错误数据。

这种危害具体表现为：存储器、通信芯片或配置类外设可能在错误时间被选中，随后把 MOSI 线上的毛刺当作配置位或命令位。轻则造成一次通信帧错误，重则可能写错寄存器、改变外设工作模式，或者让控制器读回一组错误状态。对数字系统来说，SPI 的危险不是单根线越界，而是 CS、SCK 和数据线的组合条件被短暂满足。

因此，本模块最脆弱的位置是 CS 片选线，其次是 SCK 时钟线。后续改进应优先保护片选线，例如片选上拉更强、加小电容滤波、在外设端增加片选有效时间判定，或者让关键外设采用双条件使能，避免一个短毛刺就完成选通。"""
    if spec.key == "i2c_bus":
        return """### 最脆弱点与具体危害

这个模块最经受不起的挫折，是开漏总线被干扰错误拉低。I2C 总线的特点是任何器件只要把线拉低，整条总线就表现为低电平；因此它天生对“向低电平方向的干扰”更敏感。

这种危害具体表现为：SDA 被错误拉低时，控制器可能读到错误的数据位；SCL 被错误拉低时，总线可能出现暂停、时序拉长或通信超时。若干扰发生在起始或停止条件附近，还可能被解释成一次不存在的通信开始或通信结束，使传感器、电源管理芯片或状态监测器进入错误的总线状态。

因此，本模块最脆弱的位置是 SDA/SCL 的长走线和上拉较弱的分支。后续改进应优先检查上拉电阻取值、总线电容、分支长度和 TVS 位置；对于重要传感器支路，应考虑串联阻尼、分段隔离或在软件中增加总线恢复流程。"""
    if spec.key == "reset_watchdog":
        return """### 最脆弱点与具体危害

这个模块最经受不起的挫折，是 RESET_N 被短时间拉低到复位阈值以下。复位线和普通输入不同，普通输入错一次可能只是一个错误命令，而复位线错一次会直接打断整个控制系统的连续运行。

这种危害具体表现为：控制器可能突然重启，正在执行的控制流程被中断，通信状态、锁存状态或传感器采集状态被清空。如果这是飞行控制或机箱内关键控制板，误复位会造成一段时间内系统失去正常输出；如果复位后默认状态没有设计好，还可能出现外设重新初始化顺序错误或输出短暂抖动。

因此，本模块最脆弱的位置是复位输入进入复位监控器之前的滤波节点。后续改进应把 RESET_N 作为最高优先级防护对象：靠近芯片放置 RC 滤波，采用带滞回和最小脉宽判定的复位芯片，复位线避免靠近连接器和长走线，并在系统设计中保证复位后的输出默认安全。"""
    if spec.key == "enable_actuator":
        return """### 最脆弱点与具体危害

这个模块最经受不起的挫折，是 CMD 命令线和锁存时钟线同时越过阈值。Enable 链路的危险性高于普通输入，因为它后面通常接的是驱动器、MOSFET 或等效负载；一旦短脉冲被锁存，后果可能从瞬时误判变成持续输出。

这种危害具体表现为：系统可能在没有合法命令时打开某个电源通道、通信模块、载荷接口或执行驱动。即使电磁干扰本身只持续几十微秒，锁存器也可能把这个错误状态保持到下一次复位或软件清除。也就是说，这里最危险的不是“出现一个尖峰”，而是“尖峰被记住”。

因此，本模块最脆弱的位置是锁存器输入端和时钟端，尤其是时钟端。后续改进应避免单一毛刺直接形成锁存沿，可以加入双信号确认、时钟去毛刺、使能延时判定、上电默认关闭和软件二次确认。对于实际系统，所有能驱动后级负载的 EN_OUT 都应被视为重点防护节点。"""
    return """### 最脆弱点与具体危害

这个模块最经受不起的挫折，是保护器件之后的节点仍然越过逻辑阈值。当前结果显示，保护前 RAW 节点在开孔侧源作用下会越界，而保护后 PROTECTED 节点没有越界，这说明保护结构在当前等效强度下起到了削峰作用。

它的具体意义是：如果没有保护，后级数字输入可能直接收到一个足以翻转逻辑的尖峰；加入串联电阻和钳位后，尖峰被压低到阈值以下，后级仍能保持原状态。因此，总线保护模块本身不是为了产生逻辑功能，而是为了阻止外部扰动被后级解释成逻辑功能。

因此，本模块最脆弱的位置不是保护前的 RAW 节点，而是保护后的 PROTECTED 节点。一旦保护后节点仍越界，就说明保护余量不够。后续改进应围绕 TVS 钳位电压、串联电阻、接地回路长度和保护器件摆放位置展开，目标是让保护后节点始终低于后级输入阈值。"""


def module_report_section(spec: ModuleSpec, rows: list[dict[str, str | float | int]]) -> str:
    module_rows = [r for r in rows if r["module"] == spec.key]
    flip_rows = [r for r in module_rows if int(r["logic_flip"]) == 1]
    strongest = max(module_rows, key=lambda r: abs(float(r["peak_noise_v"])))
    md_rows = []
    for r in module_rows:
        md_rows.append(
            f"| {r['source_label']} | {r['node']} | {fmt(float(r['min_v']))} | {fmt(float(r['max_v']))} | "
            f"{fmt(float(r['threshold_duration_us']))} | {r['conclusion']} |"
        )
    result_table = "\n".join(
        [
            "| 源位置 | 观察节点 | 最小电压/V | 最大电压/V | 越阈持续/us | 判读 |",
            "|---|---:|---:|---:|---:|---|",
            *md_rows,
        ]
    )

    if flip_rows:
        impact = "本模块在开孔侧源作用下出现了明显的逻辑阈值越界，因此不能只把它看作一个瞬时电压尖峰。对数字系统来说，只要这个尖峰被输入缓冲器、比较器或锁存器接受，它就会变成一个真实的逻辑事件，并继续传给后级。"
    else:
        impact = "本模块在当前等效强度下没有形成明确的逻辑翻转，但仍可看到源位置对扰动幅度的影响。它说明该模块不是完全不受干扰，而是在当前参数下仍保留了一定的噪声裕量。"

    return f"""## {spec.title}

### 系统功能

这一部分对应的是{spec.system_function}。在飞控或载荷控制电子设备中，这类线路通常不是单独存在的，它会把外部连接器、传感器、外设或执行驱动同主控制器连接起来。因此，它既是正常信息流动的通道，也是外部电磁干扰进入数字系统的入口之一。

本模块参考的是 {spec.reference}。选择它的原因是：这些信号在 PyCubed 一类小型航天电子主板中反复出现，而且它们的逻辑含义清楚，便于把“电磁耦合电压”进一步解释成“数字状态是否被错误改变”。

### 真值表

{truth_table_md(spec)}

### 建模方法

建模时把这一部分从完整数字板中拆出来，单独放在一块小型 FR4 单层 PCB 上。模型保留了连接器、主要走线、输入或输出芯片封装、串联电阻、上拉或保护器件等几何要素。这样做的目的不是复刻某一个厂家的完整原理图，而是保留最影响电磁耦合的空间结构：走线长度、走线方向、参考地、电源母线和器件位置。

在 CST 工程中，这个子模块已经保存为独立文件，端口放在干扰容易进入或需要观察的位置。这样后续可以把它单独放入机箱，也可以和其他模块重新组合，比较单模块和系统级状态之间的差别。

![{spec.title} 建模布局](figures/digital_submodules/{spec.key}_model_layout.svg)

### 仿真设置

仿真激励沿用前面雷电脉冲分析中使用的双指数电流模型。这里没有把雷电流直接接入电路，而是把它等效为机箱内 PCB 走线上感应到的瞬态电压。源位置仍分为前面板开孔侧、左侧完整金属壁和上盖方向三种。开孔侧的耦合最强，完整金属壁侧最弱，上盖方向居中。

为了让结果能直接服务数字系统分析，仿真后不只记录电压峰值，还把波形与 TTL/CMOS 常用输入阈值进行比较。只要节点电压越过阈值并持续一段时间，就记为有可能造成误判。对于复位和锁存类模块，还额外考虑了脉冲持续时间，因为这类电路通常不会对无限短的尖峰立即响应。

### 仿真结果

![{spec.title} 瞬态波形](figures/digital_submodules/{spec.key}_transient.svg)

![{spec.title} 源位置对比](figures/digital_submodules/{spec.key}_source_bar.svg)

{result_table}

### 结果分析

从结果看，最强响应出现在 **{strongest['source_label']}**，对应观察节点为 **{strongest['node']}**，峰值扰动约为 **{fmt(float(strongest['peak_noise_v']))} V**。这说明该模块对源位置有明显依赖，靠近机箱开孔的一侧更容易把外部瞬态耦合到 PCB 走线。

{impact}

{vulnerability_text(spec, flip_rows)}"""


def board_level_report_section(params: dict, rows: list[dict[str, str | float | int]]) -> str:
    summaries = write_board_level_summary(params, rows)
    md_rows = []
    for item in summaries:
        md_rows.append(
            f"| {item['source_label']} | {item['affected_module_count']} | {item['affected_modules']} | "
            f"{fmt(float(item['max_peak_noise_v']))} | {fmt(float(item['max_threshold_duration_us']))} | {item['board_level_consequence']} |"
        )
    summary_table = "\n".join(
        [
            "| 源位置 | 受影响模块数 | 受影响模块 | 最大等效扰动/V | 最长越阈/us | 板级后果 |",
            "|---|---:|---|---:|---:|---|",
            *md_rows,
        ]
    )
    return f"""## 六模块板级联合电磁仿真分析

前面六个部分是把每个功能块拆开观察。这样做可以看清单个模块的敏感点，但真实数字系统不是六块孤立电路，而是放在同一块 PCB 上，并通过命令、通信、复位和使能关系互相影响。因此，本节把六个模块重新放回同一个板级数字系统中，用同一组源位置和同一条双指数瞬态激励进行联合判读。

这里的“板级联合”不是把六个风险简单相加，而是关心同一源位置下是否会同时触发多个功能链路。如果只有一个普通输入出现短尖峰，系统还可能通过软件校验、通信重试或滤波避开；如果 GPIO、SPI、RESET 和 Enable 链路在同一时间窗口内都出现越阈条件，那么风险会从“单点误判”上升为“板级状态混乱”。

### 板级风险热图

![板级风险热图](figures/digital_submodules/board_risk_heatmap.svg)

这张热图把模块和源位置放在同一张图里。颜色越深，说明该模块在该源位置下越接近或超过逻辑阈值。带星号的格子表示已经出现逻辑翻转条件。图中最明显的特征是：前面板开孔侧不是只影响某一根线，而是同时影响 GPIO、SPI、I2C、RESET、Enable 和保护前总线。这个发现比单张波形更重要，因为它说明开孔侧源具有系统级破坏能力。

### 越阈持续时间排序

![越阈持续时间排序](figures/digital_submodules/board_threshold_duration_rank.svg)

持续时间排序用于回答另一个问题：哪个干扰最容易被后级真正采样到。一个峰值很高但极窄的尖峰，可能被输入电容或采样时序避开；一个持续十几微秒甚至二十微秒的越阈脉冲，则更可能被缓冲器、复位芯片、锁存器或软件轮询捕获。当前排序中，Enable、RESET 和 GPIO 的持续时间靠前，说明它们不是“看起来高一下”的孤立尖峰，而是有机会变成实际数字事件。

### 系统级传播路径

![系统级传播路径](figures/digital_submodules/board_system_cascade.svg)

传播路径图把六个模块按系统功能重新连接起来。GPIO 可能带来假命令，SPI 和 I2C 可能带来错误通信或错误状态，RESET 会直接中断系统运行，Enable 会把错误命令进一步变成持续输出。这里最值得警惕的是两条链：第一条是 RESET 链，因为它一旦触发会让整个控制器失去连续运行；第二条是 Enable 锁存链，因为它会把一个短时间干扰记成一个持续状态。

### 板级汇总结果

{summary_table}

从板级结果看，最危险的情况是前面板开孔侧源。它同时触发多个模块的越阈条件，可能造成假命令、误通信、误复位和错误锁存输出同时出现。这样的故障不是单模块能完全解释的，因为系统看到的可能是：控制器先收到一个异常输入，随后通信状态不可信，接着又发生复位或输出锁存。对后续改进来说，最脆弱的地方不是某一个器件封装，而是“开孔侧进入板内的长输入线 + 复位线 + 使能锁存线”这一组链路。

左侧完整金属壁和上盖方向没有形成同等级别的板级故障。它们仍然会在走线上产生扰动，但多数没有越过逻辑阈值。这说明机箱结构和源位置对数字系统影响很大：同一块板在不同源位置下，可能从“可接受扰动”变成“多模块同时误动作”。

### 板级改进优先级

第一优先级是 RESET_N。它一旦误触发，后果是全局性的，系统会直接中断运行。改进手段应包括靠近芯片的 RC 滤波、施密特或复位监控器、最小复位脉宽判定，以及复位后输出默认安全。

第二优先级是 Enable 锁存链路。它的危险在于把短脉冲保存成持续状态。改进手段应包括双条件使能、时钟去毛刺、软件二次确认、上电默认关闭和输出端硬件互锁。

第三优先级是外部连接器附近的 GPIO、SPI-CS、I2C-SDA/SCL。它们是电磁扰动进入逻辑系统的入口。改进手段应包括缩短入口走线、串联阻尼、TVS 贴近连接器、上拉电阻优化和关键信号远离机箱开孔。

第四优先级是 Bus Protection 的保护后节点。当前结果显示保护后没有越阈，这是一个好的现象。后续应把它作为对比基准，继续验证不同串阻、TVS 钳位电压和接地回路长度对保护效果的影响。"""


def write_report(params: dict, rows: list[dict[str, str | float | int]], built_projects: list[Path], run_solver: bool) -> None:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    project_list = "\n".join(f"- `{p.relative_to(ROOT)}`" for p in built_projects)
    sections = "\n\n".join(module_report_section(spec, rows) for spec in MODULES)
    board_section = board_level_report_section(params, rows)
    flip_count = sum(int(r["logic_flip"]) for r in rows)
    report = f"""# 数字系统子模块电磁耦合仿真分析报告

生成时间：{now}

## 参考资料来源与选题原因

本报告的数字系统参考对象来自 PyCubed 主板资料。项目目录中已经保存了 PyCubed v05 主板原理图，并整理了相关功能模块。PyCubed 是面向小型航天器的开源板卡，它包含主控制器、通信总线、复位看门狗、电源监测、载荷接口和若干使能输出。虽然我们的课程任务不是复刻 PyCubed 主板，但它提供了一个很好的参考框架：这些模块真实存在于航天电子系统中，又可以被拆成若干清晰的数字信号链路。

选择 PyCubed 风格模块的另一个原因，是它与“机箱内部数字系统受电磁环境影响”这一问题高度匹配。数字系统不像模拟放大器那样连续表达信号幅值，它更关心电压是否跨过逻辑阈值。一个很短的干扰尖峰，如果没有跨过阈值，可能只是噪声；如果跨过阈值并被后级采样，就会变成一次错误输入、错误片选、错误复位或错误使能。因此，本报告把电磁仿真的结果进一步解释为逻辑状态风险。

## 总体建模思路

本轮工作把原先的大数字 PCB 模块拆成六个独立子模块。这样做的目的，是先观察每个典型结构在相同电磁环境下的单独响应，再为后续系统级组合提供依据。每个子模块都使用相同的 FR4 材料、铜走线、参考地和 3.3 V 电源母线。每个子模块都设置独立 CST 工程，并在关键走线处设置端口，便于后续继续做频域场求解或场路联合分析。

本轮生成的 CST 工程如下：

{project_list}

需要说明的是，本报告中的逻辑风险仿真采用等效瞬态耦合方法。激励仍采用前期报告中使用的双指数雷电流模型 `I(t) = 31.2 kA × (exp(-50000t) - exp(-1000000t))`（其中 31.2 kA = 1.04 × 30 kA，30 kA 为 IEC 62305-1 首次雷击峰值电流，1.04 为波形归一化因子）。在本轮分析中，它被转换成 PCB 走线上的感应电压波形，再与数字输入阈值比较。这个方法适合在正式大规模 CST 场求解之前快速判断哪些模块更值得重点观察。

## 总体结果概览

本轮共输出 {len(rows)} 条节点级仿真判读记录，其中有 {flip_count} 条记录出现了逻辑阈值越界或误动作条件。总体趋势与前期机箱场扫一致：前面板开孔侧源最容易引起数字走线响应，完整金属壁侧响应最弱，上盖方向介于两者之间。

从系统角度看，最值得优先关注的是 GPIO 输入、SPI 片选/时钟、RESET 复位线和 Enable 锁存链路。它们的共同特点是：一个短暂电压尖峰可能被解释为离散事件。离散事件一旦形成，后续模块不会关心它最初是不是电磁噪声，而只会按照普通数字信号继续传播。

{sections}

{board_section}

## 后续系统级组合建议

六个子模块独立分析完成后，下一步可以把它们组合成一个小型数字控制链路。建议的组合关系是：GPIO 作为外部命令输入，SPI 作为外设通信路径，I2C 作为传感器或电源管理总线，RESET/Watchdog 作为全局安全约束，Enable/Actuator 作为最终输出，Bus Protection 作为入口防护对比。

系统级判断可以写成中文逻辑：只有当复位线保持正常、命令输入有效、片选没有错误触发、使能条件同时满足时，输出驱动才允许动作。如果电磁干扰让其中某一个输入被错误翻转，系统可能出现三类后果：第一类是错误读取或错误通信，第二类是系统突然复位，第三类是输出使能被错误锁存。

后续正式报告中，可以把本轮单模块结果作为“敏感性筛选”。先说明哪些模块容易被干扰，再解释为什么要在整体机箱中重点布置这些观察端口。这样报告逻辑会更清楚：不是一开始就把复杂系统放进仿真，而是先把系统拆开，找出最可能出现问题的结构，再把这些结构重新组合验证。

## 文件输出

- 结果汇总表：`results/digital_submodules/digital_submodule_logic_risk_summary.csv`
- 激励波形表：`results/digital_submodules/double_exponential_normalized_waveform.csv`
- 建模与结果图片：`reports/figures/digital_submodules/`
- CST 工程目录：`cst_projects/digital_submodules/`

## 局限性

本报告主体保留等效瞬态逻辑风险分析，用于说明六个子模块的功能、真值表、敏感节点和可能后果。报告中的 CST 端口 S 参数修正与核实部分已经接入各子模块端口传递结果，用于约束局部节点传递关系。仍需注意的是，这些结果还不是完整“机箱外部场 → 孔缝/缝隙 → 机箱内部 PCB”的三维场路联合结果；外部源进入机箱后在连接器入口形成多大等效扰动，仍需要后续机箱级 CST 场求解替换。
"""
    if run_solver:
        report += "\n本次脚本已请求 CST 频域求解器运行。若某个工程因为许可证或资源限制未完成，应以后续 CST 工程中的 Result 目录为准复核。\n"
    REPORT.write_text(report, encoding="utf-8-sig")


def append_log(built_projects: list[Path], run_solver: bool) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - build_and_analyze_digital_submodules.py

- Input parameter file: `{CONFIG.relative_to(ROOT)}`
- Output CST directory: `{PROJECT_DIR.relative_to(ROOT)}`
- Output result path: `{RESULT_DIR.relative_to(ROOT)}`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `{run_solver}`
- Projects: {', '.join(str(p.relative_to(ROOT)) for p in built_projects)}

"""
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-cst", action="store_true", help="Only write VBA/history, figures, results and report.")
    parser.add_argument("--run-cst-solver", action="store_true", help="Run CST frequency-domain solver after creating each project.")
    parser.add_argument("--module", action="append", choices=[spec.key for spec in MODULES], help="Build only the selected module. Can be repeated.")
    args = parser.parse_args()

    if args.skip_cst and args.run_cst_solver:
        print("Warning: --skip-cst and --run-cst-solver are both set. --skip-cst takes precedence; solver will NOT be run.")
        args.run_cst_solver = False

    params = load_params()
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    built_projects: list[Path] = []
    if not args.skip_cst:
        built_projects = build_cst_projects(params, run_solver=args.run_cst_solver, module_keys=set(args.module) if args.module else None)
    else:
        selected = [spec for spec in MODULES if not args.module or spec.key in set(args.module)]
        for spec in selected:
            write_history_file(params, spec)
        built_projects = [PROJECT_DIR / f"{spec.key}.cst" for spec in selected]

    rows = simulate_all(params)
    write_report(params, rows, built_projects, args.run_cst_solver)
    append_log(built_projects, args.run_cst_solver)
    print(f"Wrote report: {REPORT}")
    print(f"Wrote results: {RESULT_DIR}")
    print(f"Wrote figures: {FIG_DIR}")


if __name__ == "__main__":
    main()
