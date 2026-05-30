"""Generate the digital-system report from closed-loop enclosure CST results."""

from __future__ import annotations

import csv
import math
from datetime import datetime
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
SUMMARY = RESULT_DIR / "source_position_coupling_summary.csv"
LIGHTNING_SUMMARY = RESULT_DIR / "lightning_time_domain_summary.csv"
PLANE_WAVE_SUMMARY = ROOT / "results" / "digital_enclosure_plane_wave" / "front_normal_z_pol_probe_summary.csv"
REPORT = ROOT / "reports" / "digital_system_submodule_emc_report.md"
FIG_DIR = ROOT / "reports" / "figures" / "digital_enclosure_field_sweep"
MODULE_SCHEMATIC_DIR = FIG_DIR / "module_schematics"
MODULE_RESULT_DIR = FIG_DIR / "module_results"
SOURCE_PORT = 17
SOURCE_IMPEDANCE_OHM = 400.0
FREQ_MAX_GHZ = 0.5


MODULES = [
    {
        "name": "GPIO 输入接口",
        "ports": ["GPIO_TTL_INPUT", "GPIO_CMOS_INPUT"],
        "truth_table": [
            ("低于低电平阈值", "0", "控制器认为外部输入无效"),
            ("高于高电平阈值", "1", "控制器认为外部输入有效"),
            ("处在阈值过渡区", "不确定", "不同器件可能给出不同判读"),
        ],
        "role": "GPIO 是外部离散状态进入控制器的入口，相当于数字系统的状态采集通道。",
        "risk": "闭环结果中 GPIO 不是最敏感节点。若外部场真的强到使 GPIO 越阈，直接后果通常是一次错误状态采样，例如把未触发的限位、开关或使能请求读成已触发。但在当前机箱闭环结果中，这类端口需要很高的端口 17 等效源幅度，不能作为首要风险结论。",
    },
    {
        "name": "SPI 片选、时钟与数据线",
        "ports": ["SPI_CS", "SPI_SCK", "SPI_MOSI", "SPI_MISO"],
        "truth_table": [
            ("CS=1", "不通信", "外设未被选中，SCK 和数据线不应改变寄存器状态"),
            ("CS=0 且 SCK 无有效边沿", "等待", "外设被选中但不采样数据"),
            ("CS=0 且 SCK 出现有效边沿", "采样 MOSI/MISO", "主从设备交换一位数据"),
        ],
        "role": "SPI 对应数字系统中的高速板内或板间串行总线，常用于存储器、传感器、驱动器和电源管理芯片通信。",
        "risk": "SPI 的脆弱点不是单纯电平高低，而是错误边沿。CS 被误拉低会选中错误外设，SCK 被误激励会多采样一位，MOSI 或 MISO 被扰动会形成位错误。本轮已把 MOSI 和 MISO 都作为独立闭环观测端口，避免继续用代理线推断。",
    },
    {
        "name": "I2C 开漏总线",
        "ports": ["I2C_SDA", "I2C_SCL"],
        "truth_table": [
            ("主机释放、从机释放、无外部拉低", "1", "上拉电阻保持高电平"),
            ("任一器件主动拉低", "0", "开漏总线有效低电平"),
            ("外部扰动等效拉低", "可能为 0", "可能产生错误起始、停止或数据位"),
        ],
        "role": "I2C 对应低速控制和状态总线，常承担配置寄存器、遥测器件和辅助芯片访问。",
        "risk": "I2C 的风险集中在开漏节点被外部耦合误拉低。若 SDA/SCL 在通信窗口内被拉低，可能造成错误起始条件、错误停止条件、丢位或总线挂死。闭环结果中 I2C_SDA 和 I2C_SCL 在前面板开孔侧属于较敏感端口，因此它们是后续屏蔽和滤波设计的重点。",
    },
    {
        "name": "RESET / Watchdog",
        "ports": ["RESET_IN"],
        "truth_table": [
            ("RESET_N=1 且稳定", "正常运行", "复位未触发"),
            ("RESET_N=0 且超过有效脉宽", "系统复位", "处理器和外设重新初始化"),
            ("窄脉冲或未越阈", "通常不复位", "取决于复位监控器滤波"),
        ],
        "role": "RESET/Watchdog 是数字系统的状态清零和异常恢复入口。",
        "risk": "复位线一旦被真实拉低并满足脉宽条件，系统会重启。对飞行器或弹载控制而言，这会导致控制律中断、通信重建和执行机构暂态失控。但闭环结果中 RESET_IN 并不是最强耦合端口，当前模型不支持把 RESET 作为已发生越阈的结论。",
    },
    {
        "name": "Enable / Actuator",
        "ports": ["ENABLE_LATCH_IN", "ACTUATOR_OUT"],
        "truth_table": [
            ("Enable=0", "驱动关闭", "执行机构不动作"),
            ("Enable=1 且驱动链有效", "驱动打开", "执行机构可能动作"),
            ("Enable 尖峰被锁存", "错误状态保持", "执行机构可能在错误时刻动作"),
        ],
        "role": "Enable/Actuator 对应数字控制系统到执行机构驱动链路的输出侧。",
        "risk": "从频域 max|S| 看，ACTUATOR_OUT 是本轮闭环结果中的最强耦合端口。它的系统后果最具体：若真实源强足够，可能让驱动输出出现错误脉冲，进一步造成阀门、继电器、点火使能或舵机驱动的误动作。当前 CST 结果仍显示其越阈所需源端口幅度很高，因此结论应写成“优先加固对象”，不能写成“已经会翻转”。",
    },
    {
        "name": "Bus Protection",
        "ports": ["BUS_RAW_1", "BUS_RAW_2", "BUS_PROTECTED_1", "BUS_PROTECTED_2"],
        "truth_table": [
            ("保护前扰动小", "保护后正常", "后级器件不受影响"),
            ("保护前扰动大且保护器件有效", "保护后残余降低", "后级风险下降"),
            ("保护器件失效或布局绕过保护", "保护后仍受扰", "后级可能误判或损伤"),
        ],
        "role": "Bus Protection 对应对外接口、供电或长线进入控制板前的浪涌保护链路。",
        "risk": "本轮已同时设置保护前 RAW 和保护后 PROTECTED 端口，因此可以直接比较保护前后响应。当前 CST 模型中尚未加入 TVS 或滤波器件的集总模型，因此 PROTECTED 端口反映的是该节点所在物理位置的耦合量级，并不等同于保护器件的衰减效果。当前结果下两类端口均未形成可直接判定逻辑翻转的证据，但 RAW 端口的存在使后续可以继续检验 TVS 或滤波器布局是否真正降低后级耦合。",
    },
]


def read_rows() -> list[dict[str, str]]:
    with SUMMARY.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def module_key(module: dict[str, object]) -> str:
    ports = list(module["ports"])  # type: ignore[arg-type]
    if ports == ["GPIO_TTL_INPUT", "GPIO_CMOS_INPUT"]:
        return "gpio_input"
    if ports == ["SPI_CS", "SPI_SCK", "SPI_MOSI", "SPI_MISO"]:
        return "spi_bus"
    if ports == ["I2C_SDA", "I2C_SCL"]:
        return "i2c_bus"
    if ports == ["RESET_IN"]:
        return "reset_watchdog"
    if ports == ["ENABLE_LATCH_IN", "ACTUATOR_OUT"]:
        return "enable_actuator"
    if ports == ["BUS_RAW_1", "BUS_RAW_2", "BUS_PROTECTED_1", "BUS_PROTECTED_2"]:
        return "bus_protection"
    return "module"


def write_svg(path: Path, body: list[str], width: int = 760, height: int = 360) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    svg = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,Microsoft YaHei,sans-serif;fill:#111827}.small{font-size:13px}.label{font-size:14px;font-weight:600}.title{font-size:20px;font-weight:700}.note{font-size:12px;fill:#4b5563}.chip{fill:#111827;stroke:#111827}.chipText{fill:#ffffff;font-size:13px;font-weight:600}.trace{stroke:#d97706;stroke-width:5;fill:none;stroke-linecap:round}.bus{stroke:#2563eb;stroke-width:4;fill:none;stroke-linecap:round}.weak{stroke:#9ca3af;stroke-width:3;fill:none;stroke-linecap:round}</style>',
        *body,
        "</svg>",
    ]
    path.write_text("\n".join(svg), encoding="utf-8")


def block(x: int, y: int, w: int, h: int, label: str, fill: str = "#111827") -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="#111827"/>'
        f'<text x="{x + w / 2:.0f}" y="{y + h / 2 + 5:.0f}" text-anchor="middle" class="chipText">{label}</text>'
    )


def port(x: int, y: int, label: str, fill: str = "#fef3c7") -> str:
    return (
        f'<circle cx="{x}" cy="{y}" r="14" fill="{fill}" stroke="#92400e" stroke-width="2"/>'
        f'<text x="{x}" y="{y + 34}" text-anchor="middle" class="note">{label}</text>'
    )


def write_module_schematic_svgs() -> None:
    common = [
        '<rect x="35" y="58" width="690" height="245" rx="5" fill="#ecfdf5" stroke="#047857" stroke-width="2"/>',
        '<line x1="70" y1="88" x2="690" y2="88" stroke="#94a3b8" stroke-width="5"/>',
        '<text x="75" y="78" class="note">3.3 V / reference bus</text>',
        '<line x1="70" y1="278" x2="690" y2="278" stroke="#111827" stroke-width="5"/>',
        '<text x="75" y="268" class="note">ground reference</text>',
    ]
    diagrams: dict[str, list[str]] = {
        "gpio_input": [
            '<text x="35" y="34" class="title">GPIO 输入接口建模示意</text>',
            *common,
            block(80, 150, 90, 62, "Connector", "#374151"),
            block(300, 115, 105, 56, "TTL Buffer"),
            block(300, 205, 105, 56, "CMOS Buffer"),
            '<path d="M170 181 L235 181 L300 143" class="trace"/>',
            '<path d="M235 181 L300 233" class="trace"/>',
            '<path d="M405 143 L555 143" class="bus"/>',
            '<path d="M405 233 L555 233" class="bus"/>',
            port(610, 143, "GPIO_TTL_INPUT"),
            port(610, 233, "GPIO_CMOS_INPUT"),
            '<text x="80" y="325" class="note">外部离散输入经连接器分到 TTL/CMOS 两类输入缓冲端口。</text>',
        ],
        "spi_bus": [
            '<text x="35" y="34" class="title">SPI 片选、时钟与数据线建模示意</text>',
            *common,
            block(85, 128, 100, 118, "MCU"),
            block(570, 128, 100, 118, "SPI Device"),
            '<path d="M185 145 L570 145" class="trace"/><text x="355" y="135" class="label">CS</text>',
            '<path d="M185 175 L570 175" class="bus"/><text x="350" y="166" class="label">SCK</text>',
            '<path d="M185 205 L570 205" class="trace"/><text x="345" y="197" class="label">MOSI</text>',
            '<path d="M570 235 L185 235" class="bus"/><text x="345" y="257" class="label">MISO</text>',
            port(310, 145, "SPI_CS"),
            port(410, 175, "SPI_SCK"),
            port(310, 205, "SPI_MOSI"),
            port(410, 235, "SPI_MISO"),
            '<text x="80" y="325" class="note">四条线均作为独立观测端口，避免用 MOSI 代理 MISO。</text>',
        ],
        "i2c_bus": [
            '<text x="35" y="34" class="title">I2C 开漏总线建模示意</text>',
            *common,
            block(95, 150, 100, 80, "MCU"),
            block(565, 150, 100, 80, "Sensor"),
            '<path d="M195 165 L565 165" class="trace"/><text x="360" y="155" class="label">SDA</text>',
            '<path d="M195 215 L565 215" class="bus"/><text x="360" y="207" class="label">SCL</text>',
            '<path d="M310 88 L310 165" class="weak"/><path d="M450 88 L450 215" class="weak"/>',
            '<text x="296" y="108" class="note">pull-up</text><text x="436" y="108" class="note">pull-up</text>',
            port(360, 165, "I2C_SDA"),
            port(450, 215, "I2C_SCL"),
            '<text x="80" y="325" class="note">SDA/SCL 空闲为高，电磁扰动的主要风险是误拉低形成起始、停止或错误位。</text>',
        ],
        "reset_watchdog": [
            '<text x="35" y="34" class="title">RESET / Watchdog 建模示意</text>',
            *common,
            block(80, 158, 100, 62, "Reset In", "#374151"),
            block(285, 145, 120, 88, "Supervisor"),
            block(555, 145, 120, 88, "MCU / WDG"),
            '<path d="M180 189 L285 189" class="trace"/>',
            '<path d="M405 189 L555 189" class="bus"/>',
            '<path d="M345 88 L345 145" class="weak"/>',
            port(235, 189, "RESET_IN"),
            '<text x="80" y="325" class="note">复位线按 active-low 逻辑判读，只把负向拉低计入错误方向风险。</text>',
        ],
        "enable_actuator": [
            '<text x="35" y="34" class="title">Enable / Actuator 驱动链建模示意</text>',
            *common,
            block(75, 150, 95, 78, "Decode"),
            block(235, 150, 95, 78, "Latch"),
            block(395, 150, 95, 78, "Driver"),
            block(610, 158, 70, 62, "Load", "#4b5563"),
            '<path d="M170 189 L235 189" class="trace"/>',
            '<path d="M330 189 L395 189" class="trace"/>',
            '<path d="M490 189 L610 189" class="bus"/>',
            port(360, 189, "ENABLE_LATCH_IN"),
            port(550, 189, "ACTUATOR_OUT"),
            '<text x="80" y="325" class="note">执行机构输出的绝对耦合较强，但是否误动作需按正向错误方向判断。</text>',
        ],
        "bus_protection": [
            '<text x="35" y="34" class="title">Bus Protection 保护链路建模示意</text>',
            *common,
            block(75, 155, 90, 70, "External", "#374151"),
            block(235, 158, 80, 64, "RAW"),
            block(390, 158, 80, 64, "TVS*", "#7f1d1d"),
            block(555, 158, 110, 64, "Protected"),
            '<path d="M165 190 L235 190" class="trace"/>',
            '<path d="M315 190 L390 190" class="trace"/>',
            '<path d="M470 190 L555 190" class="bus"/>',
            port(275, 190, "BUS_RAW_1/2"),
            port(610, 190, "BUS_PROTECTED_1/2"),
            '<text x="80" y="325" class="note">*当前闭环 CST 中 TVS/滤波未作为集总非线性器件求解，端口值主要反映位置耦合。</text>',
        ],
    }
    for key, body in diagrams.items():
        write_svg(MODULE_SCHEMATIC_DIR / f"{key}_schematic.svg", body)


def _metric_bar_width(value: float, max_value: float, max_width: int) -> float:
    if value <= 0 or max_value <= 0:
        return 0.0
    return max(3.0, value / max_value * max_width)


def write_module_result_svgs(rows: list[dict[str, str]], lightning_rows: list[dict[str, str]]) -> None:
    MODULE_RESULT_DIR.mkdir(parents=True, exist_ok=True)
    for module in MODULES:
        key = module_key(module)
        ports = list(module["ports"])  # type: ignore[arg-type]
        width = 920
        row_h = 42
        top = 86
        height = top + len(ports) * row_h + 70
        left = 150
        panel_w = 220
        gap = 34
        max_bar = 112

        port_rows: dict[str, dict[str, str]] = {}
        risk_rows: dict[str, dict[str, str]] = {}
        for port_name in ports:
            solved_rows = rows_for_port(rows, port_name)
            if solved_rows:
                front_rows = [row for row in solved_rows if row.get("case") == "front_vent"]
                port_rows[port_name] = front_rows[0] if front_rows else max(solved_rows, key=lambda row: as_float(row, "max_abs_s"))
            lr = lightning_rows_for_port(lightning_rows, port_name)
            if lr:
                risk_rows[port_name] = max(lr, key=lambda row: as_float(row, "risk_ratio"))

        max_s_values = [as_float(port_rows[p], "max_abs_s", 0.0) for p in ports if p in port_rows]
        weighted_values = [as_float(port_rows[p], "lightning_weighted_abs_s_solved_band", 0.0) for p in ports if p in port_rows]
        risk_values = [as_float(risk_rows[p], "risk_ratio", 0.0) for p in ports if p in risk_rows]
        max_s_ref = max(max_s_values) if max_s_values else 1.0
        weighted_ref = max(weighted_values) if weighted_values else 1.0
        risk_ref = max(risk_values) if risk_values else 1.0

        title = str(module["name"])
        body: list[str] = [
            f'<text x="34" y="34" class="title">{title} 闭环求解结果可视化</text>',
            '<text x="34" y="56" class="note">每一行对应一个观测端口；三列分别表示频域最大耦合、雷电频谱加权耦合和时域逻辑风险比。</text>',
            f'<text x="{left}" y="78" class="label">观测端口</text>',
            f'<text x="{left + 170}" y="78" class="label">max |S(i,{SOURCE_PORT})|</text>',
            f'<text x="{left + 170 + panel_w + gap}" y="78" class="label">雷电加权 |S|</text>',
            f'<text x="{left + 170 + 2 * (panel_w + gap)}" y="78" class="label">时域风险比</text>',
        ]
        for idx, port_name in enumerate(ports):
            y = top + idx * row_h
            bg = "#f9fafb" if idx % 2 == 0 else "#ffffff"
            body.append(f'<rect x="28" y="{y - 20}" width="{width - 56}" height="{row_h - 4}" fill="{bg}" stroke="#eef2f7"/>')
            body.append(f'<text x="{left}" y="{y + 4}" class="small">{port_name}</text>')

            row = port_rows.get(port_name)
            risk_row = risk_rows.get(port_name)
            values = [
                as_float(row, "max_abs_s", 0.0) if row else 0.0,
                as_float(row, "lightning_weighted_abs_s_solved_band", 0.0) if row else 0.0,
                as_float(risk_row, "risk_ratio", 0.0) if risk_row else 0.0,
            ]
            refs = [max_s_ref, weighted_ref, risk_ref]
            colors = ["#2563eb", "#7c3aed", "#dc2626"]
            labels = [fmt(values[0]), fmt(values[1]), fmt(values[2])]

            for j, value in enumerate(values):
                x = left + 170 + j * (panel_w + gap)
                body.append(f'<rect x="{x}" y="{y - 9}" width="{max_bar}" height="13" fill="#eef2ff" stroke="#d1d5db"/>')
                bw = _metric_bar_width(value, refs[j], max_bar)
                body.append(f'<rect x="{x}" y="{y - 9}" width="{bw:.1f}" height="13" fill="{colors[j]}" opacity="0.85"/>')
                body.append(f'<text x="{x + max_bar + 8}" y="{y + 2}" class="note">{labels[j]}</text>')
            if risk_row:
                polarity = polarity_label(risk_row.get("error_polarity", "positive"))
                peak = fmt(risk_row.get("error_direction_peak_v", ""))
                body.append(f'<text x="{left + 170 + 2 * (panel_w + gap)}" y="{y + 18}" class="note">错误方向：{polarity}，峰值 {peak} V</text>')

        body.append(f'<text x="34" y="{height - 28}" class="note">说明：柱长在本模块内部归一化，用于比较同一模块内各端口的相对强弱；具体数值标在柱右侧。</text>')
        write_svg(MODULE_RESULT_DIR / f"{key}_result.svg", body, width=width, height=height)


def read_lightning_rows() -> list[dict[str, str]]:
    if not LIGHTNING_SUMMARY.exists():
        return []
    with LIGHTNING_SUMMARY.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_plane_wave_rows() -> list[dict[str, str]]:
    if not PLANE_WAVE_SUMMARY.exists():
        return []
    with PLANE_WAVE_SUMMARY.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def as_float(row: dict[str, str], key: str, default: float = math.nan) -> float:
    try:
        return float(row.get(key, ""))
    except (TypeError, ValueError):
        return default


def fmt(value: str | float, digits: int = 3) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "-"
    if math.isnan(number):
        return "-"
    if math.isinf(number):
        return "inf"
    return f"{number:.{digits}g}"


def solved(rows: Iterable[dict[str, str]]) -> list[dict[str, str]]:
    return [row for row in rows if row.get("status") == "solved"]


def max_row(rows: Iterable[dict[str, str]], key: str = "max_abs_s") -> dict[str, str] | None:
    items = solved(rows)
    return max(items, key=lambda row: as_float(row, key)) if items else None


def rows_for_port(rows: list[dict[str, str]], port_label: str) -> list[dict[str, str]]:
    return solved(row for row in rows if row.get("port_label") == port_label)


def polarity_label(value: str) -> str:
    return {"positive": "正向抬高", "negative": "负向拉低", "absolute": "绝对扰动"}.get(value, value)


def truth_table(lines: list[tuple[str, str, str]]) -> str:
    out = ["| 条件 | 判定 | 含义 |", "|---|---|---|"]
    out.extend(f"| {condition} | {logic} | {meaning} |" for condition, logic, meaning in lines)
    return "\n".join(out)


def lightning_rows_for_port(rows: list[dict[str, str]], port_label: str) -> list[dict[str, str]]:
    return [row for row in rows if row.get("port_label") == port_label]


def module_time_domain_note(module_name: str, ports: list[str], lightning_rows: list[dict[str, str]]) -> str:
    candidates: list[dict[str, str]] = []
    for port in ports:
        candidates.extend(lightning_rows_for_port(lightning_rows, port))
    if not candidates:
        return "本模块尚未生成对应的时域卷积结果，因此这里只能引用频域闭环指标。"

    strongest = max(candidates, key=lambda row: as_float(row, "risk_ratio"))
    ratio = as_float(strongest, "risk_ratio")
    port = strongest["port_label"]
    peak = fmt(strongest.get("error_direction_peak_v", strongest.get("peak_abs_response_v", "")))
    polarity = strongest.get("error_polarity", "positive")
    polarity_text = polarity_label(polarity)
    case = strongest.get("case", "-")
    conclusion = "仍低于逻辑阈值" if ratio < 1.0 else "已经超过逻辑阈值"

    special = ""
    if module_name.startswith("I2C"):
        special = "这也是全部 16 个观测端口中风险比最高的结果，说明开漏总线比单纯按高频 max|S| 排序时看起来更关键。"
    elif module_name.startswith("Enable"):
        special = "需要特别注意，ACTUATOR_OUT 的绝对响应峰值较大，但按正向错误方向计算后风险排名下降，说明不能只看绝对值，必须结合逻辑方向判断是否真的会触发误动作。"
    elif module_name.startswith("SPI"):
        special = "这说明 SPI 的主要担忧仍是通信窗口中的错误边沿或错误位，而不是静态端口绝对峰值本身。"

    return (
        f"时域卷积中，本模块风险最高的是 `{case}/{port}`，错误方向为 `{polarity_text}`，"
        f"错误方向峰值 `{peak} V`，风险比 `{fmt(ratio)}`，{conclusion}。{special}"
    )


def module_section(module: dict[str, object], rows: list[dict[str, str]], lightning_rows: list[dict[str, str]]) -> str:
    ports = module["ports"]  # type: ignore[assignment]
    key = module_key(module)
    schematic_rel = f"figures/digital_enclosure_field_sweep/module_schematics/{key}_schematic.svg"
    result_rel = f"figures/digital_enclosure_field_sweep/module_results/{key}_result.svg"
    port_lines = [
        f"| 观测端口 | 最强源位置 | max abs(S(i,{SOURCE_PORT})) | 峰值频率/GHz | 雷电加权 abs(S) | 当前模型越阈所需源幅度/V |",
        "|---|---|---:|---:|---:|---:|",
    ]
    module_rows: list[dict[str, str]] = []
    for port in ports:  # type: ignore[union-attr]
        port_rows = rows_for_port(rows, port)
        if not port_rows:
            port_lines.append(f"| {port} | 未建模 | - | - | - | - |")
            continue
        row = max(port_rows, key=lambda item: as_float(item, "max_abs_s"))
        module_rows.append(row)
        port_lines.append(
            f"| {port} | {row['case']} | {fmt(row['max_abs_s'])} | {fmt(row['freq_at_max_ghz'])} | "
            f"{fmt(row.get('lightning_weighted_abs_s_solved_band', ''))} | {fmt(row['source_voltage_for_threshold_v'])} |"
        )
    strongest = max_row(module_rows)
    if strongest:
        strongest_text = (
            f"频域闭环表中，本模块最明显的耦合通道是 `{strongest['case']}/{strongest['port_label']}`，"
            f"`max abs(S(i,{SOURCE_PORT}))={fmt(strongest['max_abs_s'])}`。"
        )
    else:
        strongest_text = "本模块没有闭环求解结果。"
    time_text = module_time_domain_note(str(module["name"]), list(ports), lightning_rows)  # type: ignore[arg-type]
    return f"""### {module['name']}

#### 系统功能

{module['role']}

#### 正常逻辑关系

{truth_table(module['truth_table'])}

#### 建模示意图

![{module['name']}建模示意]({schematic_rel})

#### 闭环 CST 观测结果

{chr(10).join(port_lines)}

#### 结果可视化分析

![{module['name']}闭环结果可视化]({result_rel})

#### 结果解释和最脆弱点

{strongest_text}

{time_text}

{module['risk']}
"""


def lightning_note() -> str:
    alpha = 50_000.0
    beta = 1_000_000.0
    t_peak = math.log(beta / alpha) / (beta - alpha)
    shape_peak = math.exp(-alpha * t_peak) - math.exp(-beta * t_peak)
    coefficient_ka = 31.2
    actual_peak_ka = coefficient_ka * shape_peak
    required_coefficient_ka = coefficient_ka / shape_peak
    return (
        f"此前若写成 `I(t)=31.2 kA * (exp(-50000t)-exp(-1000000t))` 并称峰值为 31.2 kA，是不严谨的。"
        f"括号项峰值约为 {shape_peak:.3f}，出现在 {t_peak * 1e6:.2f} us，因此前因子 31.2 kA 时真实峰值约为 "
        f"{actual_peak_ka:.1f} kA。若目标峰值取 31.2 kA，前因子应约为 {required_coefficient_ka:.1f} kA。"
        f"本版已把该波形作为端口 {SOURCE_PORT} 的强激励工况做卷积分析；但这仍不等同于真实平面波或真实雷击通道的绝对场强。"
    )


def table_from_rows(rows: list[dict[str, str]], metric: str, limit: int = 12) -> str:
    ordered = sorted(solved(rows), key=lambda row: as_float(row, metric), reverse=True)[:limit]
    out = [
        "| 排名 | 源位置 | 端口 | max abs(S) | 峰值频率/GHz | 1 MHz abs(S) | 1-5 MHz 平均 abs(S) | 雷电加权 abs(S) |",
        "|---:|---|---|---:|---:|---:|---:|---:|",
    ]
    for index, row in enumerate(ordered, start=1):
        out.append(
            f"| {index} | {row['case']} | {row['port_label']} | {fmt(row['max_abs_s'])} | "
            f"{fmt(row['freq_at_max_ghz'])} | {fmt(row.get('abs_s_at_1mhz', ''))} | "
            f"{fmt(row.get('mean_abs_s_1_to_5mhz', ''))} | {fmt(row.get('lightning_weighted_abs_s_solved_band', ''))} |"
        )
    return "\n".join(out)


def lightning_time_domain_section() -> str:
    rows = read_lightning_rows()
    if not rows:
        return f"""### 双指数雷电脉冲时域卷积

本轮尚未生成 `lightning_time_domain_summary.csv`，因此主报告只列出频域闭环结果。需要运行 `scripts/convolve_digital_enclosure_lightning.py` 后才能给出端口时域响应。
"""
    ordered = sorted(rows, key=lambda row: as_float(row, "risk_ratio"), reverse=True)
    strongest = ordered[0]
    table = [
        "| 排名 | 源位置 | 端口 | 错误方向 | 错误方向峰值/V | 响应绝对峰值/V | 阈值余量/V | 风险比 | 越阈持续时间/us |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for index, row in enumerate(ordered[:12], start=1):
        table.append(
            f"| {index} | {row['case']} | {row['port_label']} | {polarity_label(row.get('error_polarity', 'positive'))} | "
            f"{fmt(row.get('error_direction_peak_v', row.get('peak_abs_response_v', '')))} | {fmt(row['peak_abs_response_v'])} | "
            f"{fmt(row['threshold_margin_v'])} | {fmt(row['risk_ratio'])} | {fmt(as_float(row, 'crossing_duration_s') * 1e6)} |"
        )
    source_peak = fmt(strongest.get("source_peak_v", ""))
    max_ratio = as_float(strongest, "risk_ratio")
    conclusion = "在该端口源上界工况下，所有端口仍低于逻辑阈值。" if max_ratio < 1.0 else "在该端口源上界工况下，至少一个端口超过逻辑阈值。"
    return f"""### 双指数雷电脉冲时域卷积

为避免只用高频 `max|S|` 判断雷电风险，本轮新增了时域卷积。脚本 `scripts/convolve_digital_enclosure_lightning.py` 采用中期报告的双指数电流，并修正峰值系数，使雷电流峰值为 31.2 kA；随后按 `V_source(t)=I(t)×{SOURCE_IMPEDANCE_OHM:g} ohm` 得到端口 {SOURCE_PORT} 的源电压波形，再与闭环 CST 的 `S(i,{SOURCE_PORT})` 做频域卷积。

{lightning_note()}

需要强调，这个换算是“端口源强激励工况”，不是自然雷击通道或平面波照射的绝对场强。12.5 MV 是端口源电压上界工况，真实雷电辐射到这种小偶极源的等效端口电压通常会低多个数量级，所以实际风险比应小于这里的上界结果。它的意义是把同一条闭环 CST 链路推进到时域，检查中期报告波形在当前端口源定义下是否会造成逻辑越阈。

端口 {SOURCE_PORT} 的源电压峰值为 `{source_peak} V`。最大错误方向响应出现在 `{strongest['case']}/{strongest['port_label']}`，错误方向峰值 `{fmt(strongest.get('error_direction_peak_v', strongest.get('peak_abs_response_v', ''))) } V`，风险比 `{fmt(strongest['risk_ratio'])}`。{conclusion}

![双指数端口源卷积峰值排序](figures/digital_enclosure_field_sweep/lightning_time_domain_peak_rank.svg)

![雷电脉冲响应与逻辑阈值距离](figures/digital_enclosure_field_sweep/lightning_logic_threshold_waveforms.svg)

![端口逻辑误判风险比排序](figures/digital_enclosure_field_sweep/lightning_logic_risk_ratio.svg)

{chr(10).join(table)}

方向性判据已经按逻辑含义修正：`SPI_CS`、`I2C_SDA/SCL`、`RESET_IN` 这类 active-low 或开漏高闲置节点只按负向拉低计算风险；普通低闲置输入只按正向抬高计算风险；电源母线才按绝对扰动计算。卷积仍采用 1 MHz 以下保持 1 MHz 传递函数不变的外推方式，因为当前 CST 闭环曲线最低频点为 1 MHz。这个结果比只看 `max|S|` 更接近真实时域响应，但后续若要进一步提高可信度，应降低 CST 求解下限或使用时域平面波/场源直接求解。
"""


def plane_wave_probe_section() -> str:
    rows = read_plane_wave_rows()
    if not rows:
        return """### 平面波入射补充验证

平面波探针结果尚未生成。本报告的定量结论仍来自端口 17 离散源闭环链路。
"""
    ordered = sorted(rows, key=lambda row: as_float(row, "lightning_weighted_abs_per_vpm"), reverse=True)
    table = [
        "| 排名 | 端口探针 | max abs(Ez)/(V/m) | 峰值频率/GHz | 1 MHz abs(Ez)/(V/m) | 雷电加权 abs(Ez)/(V/m) |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for index, row in enumerate(ordered, start=1):
        table.append(
            f"| {index} | {row['port_label']}_{row['component']} | {fmt(row['max_abs_field_per_vpm'])} | "
            f"{fmt(row['freq_at_max_ghz'])} | {fmt(row['abs_at_1mhz_per_vpm'])} | {fmt(row['lightning_weighted_abs_per_vpm'])} |"
        )
    strongest = ordered[0]
    max_freq = max(as_float(row, "freq_at_max_ghz") for row in rows)
    edge_count = sum(1 for row in rows if abs(as_float(row, "freq_at_max_ghz") - max_freq) < 1e-12)
    return f"""### 平面波入射补充验证

为继续修正“小偶极子源不能代表平面波”的问题，本轮新增并跑通了一个降规模平面波模型：前面板开孔侧垂直入射、z 向极化、0.001-0.05 GHz，只保留前 8 个数字端口位置的 Ez 探针，并跳过被动面端口以降低求解规模。该模型不是完整 16 端口、0.5 GHz 的最终平面波结论，但它已经提供了平面波穿过孔缝后在端口区域形成局部电场响应的直接证据。

![前面板平面波探针排序](figures/digital_enclosure_plane_wave/front_plane_wave_probe_rank.svg)

平面波探针中，雷电加权 Ez 最大的位置是 `{strongest['port_label']}_{strongest['component']}`，加权幅值 `{fmt(strongest['lightning_weighted_abs_per_vpm'])}`。I2C 和 SPI 区域整体明显高于 GPIO 区域，这与端口源时域卷积中 I2C/SPI 排名前列的结果方向一致。需要注意，{edge_count} 个探针的 max abs(Ez) 峰值都在 {fmt(max_freq)} GHz 频段上限，因此 max 值仍是保守边界；本节更重视 1 MHz 和雷电加权指标。

{chr(10).join(table)}

这说明雷电造成逻辑误判的物理路径可以解释为：外部瞬态场首先通过前面板孔缝进入机箱，在通信线和开漏总线附近形成局部电场；该电场通过焊盘、走线和器件输入电容转化为节点电压；若节点电压超过 TTL/CMOS 阈值或在 SPI/I2C 的采样窗口内形成错误边沿，就会被数字系统读成错误逻辑。至于这种路径在当前源强下是否达到逻辑阈值，由后续时域卷积小节定量回答。
"""


def write_report() -> None:
    write_module_schematic_svgs()
    rows = read_rows()
    strongest = max_row(rows)
    if strongest is None:
        raise RuntimeError(f"No solved rows found in {SUMMARY}")

    all_solved = solved(rows)
    front_max = max(as_float(row, "max_abs_s") for row in all_solved if row["case"] == "front_vent")
    case_lines = []
    for case in ["front_vent", "left_side", "top_side"]:
        row = max_row(row for row in all_solved if row["case"] == case)
        if row is None:
            continue
        ratio = as_float(row, "max_abs_s") / front_max
        case_lines.append(
            f"| {case} | {row['port_label']} | {fmt(row['max_abs_s'])} | {fmt(ratio)} | {fmt(row['source_voltage_for_threshold_v'])} |"
        )

    max_freq = max(as_float(row, "freq_at_max_ghz") for row in all_solved)
    edge_rows = [row for row in all_solved if abs(as_float(row, "freq_at_max_ghz") - max_freq) < 1e-12]
    edge_count = len(edge_rows)
    edge_cases = ", ".join(f"{case}:{sum(1 for row in edge_rows if row['case'] == case)}" for case in ["front_vent", "left_side", "top_side"])
    lightning_rows = read_lightning_rows()
    write_module_result_svgs(rows, lightning_rows)
    lightning_ordered = sorted(lightning_rows, key=lambda row: as_float(row, "risk_ratio"), reverse=True)
    lightning_summary = ""
    if lightning_ordered:
        lightning_top = lightning_ordered[0]
        actuator_rows = [row for row in lightning_ordered if row.get("port_label") == "ACTUATOR_OUT"]
        actuator_rank = next((index for index, row in enumerate(lightning_ordered, start=1) if row.get("port_label") == "ACTUATOR_OUT"), None)
        actuator_text = ""
        if actuator_rows and actuator_rank is not None:
            actuator_text = (
                f"`ACTUATOR_OUT` 的响应绝对峰值为 `{fmt(actuator_rows[0].get('peak_abs_response_v', ''))} V`，"
                f"但按正向错误方向判据计算后风险比为 `{fmt(actuator_rows[0].get('risk_ratio', ''))}`，排名降到第 {actuator_rank}。"
            )
        lightning_summary = (
            f"进一步做双指数雷电脉冲时域卷积后，最需要关注的端口变为 "
            f"`{lightning_top['case']}/{lightning_top['port_label']}`：错误方向峰值 `{fmt(lightning_top.get('error_direction_peak_v', lightning_top.get('peak_abs_response_v', '')))} V`，"
            f"风险比 `{fmt(lightning_top['risk_ratio'])}`，越阈持续时间为 `{fmt(as_float(lightning_top, 'crossing_duration_s') * 1e6)} us`。"
            f"{actuator_text}因此，本报告最终判断以“错误方向时域响应”而不是单纯 `max|S|` 作为逻辑误判风险的主证据。"
        )
    else:
        lightning_summary = "时域卷积结果尚未生成，摘要暂只能引用频域闭环指标。"
    sections = "\n\n".join(module_section(module, rows, lightning_rows) for module in MODULES)

    report = f"""# 数字系统机箱闭环电磁仿真报告

生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 求解思路

本课题要判断的是：外部瞬态电磁激励进入金属机箱后，是否会在内部数字控制 PCB 上形成足够大的端口扰动，并进一步造成逻辑误判。这个问题不能只看单个器件，也不能只凭经验给每条走线指定耦合系数。真正需要连接起来的是一条完整路径：外部源进入机箱、孔缝和金属腔体改变场分布、PCB 走线和焊盘感应出端口电压、端口电压再与数字逻辑阈值比较。

因此，本报告采用“闭环场求解 + 逻辑判据”的思路。先把机箱、开孔、数字整板 PCB 和外部源放在同一个 CST 工程中，直接求出外部源端口到 PCB 各观测端口的传递关系 `S(i,{SOURCE_PORT})`。然后再从两个角度解释结果：频域中看耦合强弱和源位置差异，时域中把雷电脉冲波形卷积到端口响应上，判断是否越过 TTL/CMOS 逻辑阈值。

数字系统本身参考 PyCubed 风格航天电子板卡，提取 GPIO、SPI、I2C、RESET/Watchdog、Enable/Actuator 和 Bus Protection 六类典型功能。这样做的目的不是复刻某一块真实板卡的全部细节，而是覆盖控制系统中最常见的输入、通信、复位、锁存驱动和保护链路。每一类模块都给出独立端口、真值关系、建模示意和闭环求解结果，便于分析电磁扰动会在系统中造成什么具体后果。

PyCubed 是面向 CubeSat 小卫星的开源航天电子主板项目。本项目目录中已经保存了 PyCubed v05 主板原理图文本和模块提取说明，位置为 `docs/references/pycubed/pycubed_mainboard_v05_schematic.txt` 和 `docs/pycubed_reference_modules.md`。从这些资料可以看到，PyCubed 主板包含主控制器、GPIO 载荷接口、SPI 存储或外设总线、I2C 低速状态总线、复位/看门狗、电源与使能控制、保护接口等结构。这些结构不是虚构的逻辑块，而是真实小型航天电子系统中会反复出现的数字控制单元。因此，本报告选取 PyCubed 作为参考对象，是为了让建模对象既足够真实，又能拆分成便于分析的典型数字链路。

## 求解方法

### 闭环 CST 建模

本报告不再把六个模块拆成孤立小板作为最终定量依据。所有模块级判断均来自同一个“外部源端口 -> 金属机箱 -> 数字整板 PCB -> 16 个 PCB 观测端口”的闭环 CST 工程。这样可以避免把机箱孔缝、腔体反射、PCB 位置和端口连接割裂开来。

- CST 工程目录：`cst_projects/digital_enclosure_field_sweep/`
- 汇总结果：`results/digital_enclosure_field_sweep/source_position_coupling_summary.csv`
- 外部源：端口 {SOURCE_PORT}，参考阻抗 {SOURCE_IMPEDANCE_OHM:g} ohm，小偶极子 PEC 电极
- 机箱：约 200 mm x 140 mm x 86 mm，PEC 金属壁，前面板五个长条孔缝
- PCB：160 mm x 100 mm 数字整板，FR4 基板、铜走线、器件金属近似体和端口焊盘
- 观测端口：16 个 PCB 端口，采用导体焊盘和面端口连接到参考地
- 求解：频域，0.001-{FREQ_MAX_GHZ:g} GHz，一阶四面体；三组源位置均完成后处理

![机箱级耦合热图](figures/digital_enclosure_field_sweep/enclosure_coupling_heatmap.svg)

![源位置最大耦合对比](figures/digital_enclosure_field_sweep/source_position_max_coupling.svg)

![敏感端口排序](figures/digital_enclosure_field_sweep/strongest_ports_rank.svg)

### 激励位置与源模型

为了比较不同入射位置的影响，离散源端口分别布置在前面板开孔侧、左侧壁和上盖方向，对应 `front_vent`、`left_side`、`top_side` 三组工况。前面板开孔侧代表外部场通过孔缝进入机箱的主要情形；左侧壁和上盖方向用于对比完整金属壁对耦合的抑制作用。

需要注意，端口 {SOURCE_PORT} 是 400 ohm 小偶极子等效源，不是真实雷击通道，也不等同于平面波照射。它适合用于比较端口间相对敏感度和源位置影响，但不应直接当作自然雷电的绝对场强。为补充这一点，本报告还加入一个降规模平面波探针模型，用来观察平面波穿过前面板孔缝后在 PCB 端口区域形成的局部场分布。

{plane_wave_probe_section()}

### 评价指标与逻辑判据

频域阶段首先读取 `S(i,{SOURCE_PORT})` 的最大幅值，用来判断哪条端口路径最容易被外部源耦合。但仅用 `max|S|` 并不充分，因为本轮许多峰值出现在 0.5 GHz 频段上限，而双指数雷电脉冲的主要能量集中在更低频。因此报告同时给出 `1 MHz abs(S)` 和雷电频谱加权 `abs(S)`，用来降低单纯高频峰值对排序的影响。

时域阶段采用中期报告的双指数雷电流波形，并修正峰值系数，使电流峰值为 31.2 kA。随后按 `V_source(t)=I(t)×{SOURCE_IMPEDANCE_OHM:g} ohm` 得到端口 {SOURCE_PORT} 的强激励源电压，再与闭环 CST 的 `S(i,{SOURCE_PORT})` 做频域卷积，得到各 PCB 端口的瞬态电压响应。

逻辑判读时不只看响应绝对值，而是按端口逻辑方向判断。`SPI_CS`、`I2C_SDA/SCL`、`RESET_IN` 这类 active-low 或开漏高闲置节点只把负向拉低计为错误方向；普通低闲置输入只把正向抬高计为错误方向；电源母线才按绝对扰动计入。这样可以避免把“远离阈值的扰动”误判成逻辑风险。

## 求解结果

### 源位置结果

| 源位置 | 最强耦合端口 | 该源位置最大 max abs(S(i,{SOURCE_PORT})) | 相对前面板开孔侧 | 当前模型越阈所需源幅度/V |
|---|---|---:|---:|---:|
{chr(10).join(case_lines)}

前面板开孔侧是主耦合入口。完整左侧壁和上盖方向比前面板开孔侧低多个数量级，说明机箱开孔位置对内部 PCB 的受扰程度具有决定性影响。

### 频域耦合结果

本轮 48 个已求解端口中，有 {edge_count} 个端口的 `max abs(S)` 峰值出现在当前频段上限 {max_freq:g} GHz。按源位置计数为：{edge_cases}。这说明许多曲线在 0.5 GHz 处仍处于上升或临近谐振的状态，真实的高频峰值可能出现在 0.5 GHz 以上。

表中按 `阈值 / max|S|` 得到的“越阈所需源端口幅度”应理解为保守上界。若 0.5 GHz 以上的真实 `max|S|` 更大，则所需源端口幅度会更低，也就是高频谐振角度下风险会更高。但雷电脉冲在高频处能量较弱，所以最终逻辑风险仍要回到时域卷积判断。

按 `max|S|` 排序：

{table_from_rows(rows, "max_abs_s", 12)}

按雷电频谱加权 abs(S) 排序：

{table_from_rows(rows, "lightning_weighted_abs_s_solved_band", 12)}

从两张表可以看出，前面板开孔侧仍是主导入口，但端口排序会发生变化。ACTUATOR_OUT 在最大值排序中最强，I2C_SDA、I2C_SCL 和 SPI 线在雷电加权排序中仍然靠前。这说明后续不能只看高频峰值，还应把低频耦合、通信时序和端口滤波一起考虑。

{lightning_time_domain_section()}

### 六类模块的闭环结果

{sections}

## 结果分析

从源位置看，前面板开孔侧明显强于左侧壁和上盖方向，说明外部场进入机箱的关键通道是孔缝，而不是完整金属壁本身。因此，若后续要改进抗扰度，首先应考虑开孔屏蔽、接口处滤波和前面板附近走线布置，而不是平均地加强所有方向。

![S参数频域叠加对比](figures/digital_enclosure_field_sweep/s_parameter_overlay.svg)

上图把几个关键端口的 `S(i,{SOURCE_PORT})` 频域响应叠加到同一坐标中，可以看出通信线和执行机构输出线在前面板开孔侧更容易出现较强耦合。它说明“哪个端口更容易感应出电压”不是由模块名称决定的，而是由端口所在位置、走线方向、孔缝入射路径和参考地共同决定。因此，频域图用于回答“场从哪里耦合进来、哪些节点更容易被激励”。

从端口排序看，`ACTUATOR_OUT` 在频域 `max|S|` 中最强，但时域卷积后最需要关注的是 `I2C_SDA`。原因在于 `max|S|` 容易受高频边界峰值影响，而雷电脉冲能量主要集中在低频；同时 I2C 是开漏高闲置总线，负向拉低更容易对应具体的错误起始、错误停止或错误数据位。因此，本报告最终以错误方向时域响应作为逻辑误判风险的主要依据。

![方向性响应对比](figures/digital_enclosure_field_sweep/directional_response_comparison.svg)

这张方向性对比图解释了为什么不能只看响应绝对值。以 `ACTUATOR_OUT` 为例，它的绝对响应峰值约为 `0.203 V`，但对该端口而言，只有能把驱动输出推向错误有效状态的正向扰动才计入逻辑风险；按错误方向重新计算后，它的风险比只有 `0.00248`。相反，`I2C_SDA` 是开漏高闲置节点，负向拉低才是危险方向，时域卷积得到的错误方向峰值为 `0.215 V`，风险比 `0.0931`，因此它成为本轮最需要关注的端口。

在当前端口源强激励工况下，最强时域错误方向响应为 `{lightning_ordered[0]['case']}/{lightning_ordered[0]['port_label']}`，峰值 `{fmt(lightning_ordered[0].get('error_direction_peak_v', lightning_ordered[0].get('peak_abs_response_v', '')))} V`，风险比 `{fmt(lightning_ordered[0]['risk_ratio'])}`，所有端口越阈持续时间均为 0。这说明在当前机箱、当前 PCB、当前端口 {SOURCE_PORT} 源几何和 {SOURCE_IMPEDANCE_OHM:g} ohm 参考阻抗下，CST 闭环结果没有给出逻辑翻转证据。

![模块时域响应与阈值](figures/digital_enclosure_field_sweep/module_lightning_waveforms.svg)

![风险汇总矩阵](figures/digital_enclosure_field_sweep/risk_summary_matrix.svg)

从逻辑误判机制看，雷电脉冲并不是直接“改变程序”，而是先在某条线上形成瞬态电压，再由数字输入阈值把这个模拟扰动判成 0 或 1。例如 I2C 正常空闲时 SDA 和 SCL 都应被上拉为高电平，若 SDA 在通信窗口内被外部扰动拉低，控制器可能把它解释为起始条件，或把某一位数据误读为 0。SPI 的机理略有不同：若 `CS` 被负向扰动拉低，可能错误选中外设；若 `SCK` 出现正向尖峰并被接收端识别为时钟边沿，可能多采样一位；若 `MOSI/MISO` 在采样边沿附近被抬高或拉低，则会产生位错误。Enable/Actuator 链路则更关注错误使能或驱动输出脉冲，若扰动跨过后级有效阈值，可能造成负载短时误动作。当前计算结果显示这些路径在物理上存在，但幅度仍低于逻辑阈值，所以只能判定为“存在受扰通道，未形成翻转证据”。

这并不等于真实系统绝对安全。当前源模型仍是小偶极子端口，不是真实雷击通道，也不是完整平面波激励；当前求解频段最低为 1 MHz，而雷电脉冲包含大量低于 1 MHz 的能量；整板机箱模型为了跑通使用了一阶四面体，薄走线附近场梯度精度低于二阶模型。因此，本报告的结论应表述为：在当前已闭环求解的模型条件下，未发现逻辑越阈；但若要得到绝对雷电环境结论，还需要继续完善源模型、低频求解和网格精度。

## 后续改进建议

第一优先级是替换源模型：建立完整平面波入射模型，或建立更接近真实雷电通道的线源模型。第二优先级是对 `front_vent` 做更高频段的局部扩展求解，用来确认 0.5 GHz 以上是否存在更强谐振峰。第三优先级是在内存允许时把前面板开孔侧模型提高到二阶四面体，并降低闭环求解下限，减少 1 MHz 以下外推。第四优先级是在 Bus Protection 模块中加入 TVS 或滤波器的集总模型，使保护前后端口差异能够反映器件本身的衰减作用。

## 附录：已弃用旧表述

以下内容只作为方法演进记录，不再作为本报告结论：早期线性耦合公式推导出的伏特级节点电压；早期等效线路和混合判读模型给出的越阈模块数量；假定入口电压 `front_vent_peak_v` 作为数字系统入口电压的做法；用共射放大器 PCB 机箱场扫结果替代数字整板耦合量级的解释；使用 MOSI 代理 MISO，或只用保护后端口推断保护前 RAW 的定量判断。
"""
    REPORT.write_text(report, encoding="utf-8-sig")


def main() -> None:
    write_report()
    print(f"Wrote closed-loop report: {REPORT}")


if __name__ == "__main__":
    main()
