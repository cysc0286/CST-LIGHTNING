"""Build the question 5 protection comparison report from current Q4 waveforms.

The input is the front_vent / Port 17 lightning response generated for question
4.  The protection cases here are first-pass engineering models. They are meant
to show a controlled comparison against the Q4 baseline, not to replace a later
Design Studio or SPICE verification with vendor device models.
"""

from __future__ import annotations

import csv
import math
import shutil
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable


ROOT = Path(__file__).resolve().parents[1]
WAVEFORM_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "lightning_waveforms"
BASELINE_SUMMARY = ROOT / "results" / "digital_enclosure_field_sweep" / "lightning_time_domain_summary.csv"
RESULT_DIR = ROOT / "results" / "protection_q5"
WAVEFORM_OUT_DIR = RESULT_DIR / "waveforms"
FIG_DIR = ROOT / "reports" / "figures" / "protection_q5"
PNG_DIR = FIG_DIR / "png"
REPORT_MD = ROOT / "reports" / "核心报告2.md"
REPORT_DOCX = ROOT / "reports" / "核心报告2.docx"
LOG = ROOT / "reports" / "simulation_log.md"


@dataclass(frozen=True)
class Port:
    number: int
    label: str
    idle_v: float
    polarity: str
    threshold_margin_v: float


@dataclass(frozen=True)
class Measure:
    key: str
    name: str
    target: Port
    basis: str
    model: str
    source: str
    recommendation: str
    transform: Callable[[list[float], list[float]], list[float]]


PORTS = {
    "I2C_SDA": Port(5, "I2C_SDA", 3.3, "negative", 2.31),
    "I2C_SCL": Port(6, "I2C_SCL", 3.3, "negative", 2.31),
    "RESET_IN": Port(7, "RESET_IN", 3.3, "negative", 2.31),
    "POWER_3V3_BUS": Port(12, "POWER_3V3_BUS", 3.3, "absolute", 0.30),
    "SPI_MOSI": Port(13, "SPI_MOSI", 0.0, "positive", 2.31),
}


LITERATURE = [
    {
        "id": "NASA EMI/EMC",
        "url": "https://www.nasa.gov/reference/jsc-emi-emc/",
        "takeaway": "航天电子设备需要从系统层面做EMI/EMC设计与验证，不能只看单个器件耐压。",
        "used_for": "支撑第五问采用系统级防护和对照试验，而不是只列器件参数。",
    },
    {
        "id": "NASA spacecraft grounding handbook",
        "url": "https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/19980218875.pdf",
        "takeaway": "航天器接地架构是系统级决策，应尽早确定并与各级接地设计保持一致。",
        "used_for": "支撑接地护线、过孔围栏和局部屏蔽必须可靠接地。",
    },
    {
        "id": "TI ESD Protection Layout Guide",
        "url": "https://www.ti.com/lit/an/slva680a/slva680a.pdf",
        "takeaway": "TVS应靠近干扰入口，降低到地路径阻抗，并避免TVS与受保护线之间的长支路。",
        "used_for": "支撑低电容TVS、TVS布局和接口入口保护。",
    },
    {
        "id": "TI EMI Reduction Strategies",
        "url": "https://www.ti.com/lit/pdf/snaa408",
        "takeaway": "良好电源滤波、接地过孔和屏蔽过孔有助于降低PCB上的EMI耦合。",
        "used_for": "支撑电源去耦、过孔围栏、局部屏蔽网和走线结构优化。",
    },
    {
        "id": "Smiths Interconnect EMI/EMP filter",
        "url": "https://www.smithsinterconnect.com/products/connectors/contact-technologies/emi-emp-filter/",
        "takeaway": "工程上可用低通滤波连接器、陶瓷电容阵列和感性材料抑制EMI/EMP/雷电类瞬态。",
        "used_for": "支撑磁珠/共模扼流圈、滤波连接器和总线入口滤波思路。",
    },
]


def waveform_path(port: Port) -> Path:
    return WAVEFORM_DIR / f"front_vent_S{port.number}_17_{port.label}_lightning.csv"


def read_waveform(port: Port) -> tuple[list[float], list[float], list[float]]:
    path = waveform_path(port)
    times_s: list[float] = []
    source_v: list[float] = []
    response_v: list[float] = []
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            times_s.append(float(row["time_s"]))
            source_v.append(float(row["source_v"]))
            response_v.append(float(row["response_v"]))
    return times_s, source_v, response_v


def read_q4_baseline_rows() -> list[dict[str, str]]:
    with BASELINE_SUMMARY.open("r", newline="", encoding="utf-8-sig") as f:
        return [row for row in csv.DictReader(f) if row["case"] == "front_vent"]


def rc_lowpass(disturbance: list[float], times_s: list[float], tau_s: float) -> list[float]:
    if not disturbance:
        return []
    # The IFFT waveform can have a non-zero first sample because it is produced
    # from a finite frequency sweep. For a protection element we use the
    # physical pre-pulse state as the initial condition: no incremental
    # disturbance at the protected node.
    out = [0.0]
    for index in range(1, len(disturbance)):
        dt = max(times_s[index] - times_s[index - 1], 0.0)
        alpha = dt / (tau_s + dt) if tau_s > 0 else 1.0
        out.append(out[-1] + alpha * (disturbance[index] - out[-1]))
    return out


def scale(values: list[float], factor: float) -> list[float]:
    return [value * factor for value in values]


def rail_tvs(disturbance: list[float], port: Port, low_v: float = -0.7, high_v: float = 5.8) -> list[float]:
    protected: list[float] = []
    for value in disturbance:
        node_v = port.idle_v + value
        if node_v < low_v:
            node_v = low_v
        elif node_v > high_v:
            node_v = high_v
        protected.append(node_v - port.idle_v)
    return protected


def combined(*transforms: Callable[[list[float], list[float]], list[float]]) -> Callable[[list[float], list[float]], list[float]]:
    def apply(values: list[float], times_s: list[float]) -> list[float]:
        current = values
        for transform in transforms:
            current = transform(current, times_s)
        return current
    return apply


def make_lowpass(tau_s: float) -> Callable[[list[float], list[float]], list[float]]:
    return lambda values, times: rc_lowpass(values, times, tau_s)


def make_scale(factor: float) -> Callable[[list[float], list[float]], list[float]]:
    return lambda values, _times: scale(values, factor)


def make_tvs(port: Port) -> Callable[[list[float], list[float]], list[float]]:
    return lambda values, _times: rail_tvs(values, port)


def error_peak(values: list[float], port: Port) -> float:
    if port.polarity == "positive":
        return max(max(values), 0.0)
    if port.polarity == "negative":
        return max(-min(values), 0.0)
    return max((abs(value) for value in values), default=0.0)


def crossing_duration_s(values: list[float], times_s: list[float], port: Port) -> float:
    if len(values) < 2:
        return 0.0
    dt = (times_s[-1] - times_s[0]) / (len(times_s) - 1)
    if port.polarity == "positive":
        count = sum(1 for value in values if value > port.threshold_margin_v)
    elif port.polarity == "negative":
        count = sum(1 for value in values if -value > port.threshold_margin_v)
    else:
        count = sum(1 for value in values if abs(value) > port.threshold_margin_v)
    return count * dt


def metrics(values: list[float], times_s: list[float], port: Port) -> dict[str, float]:
    peak = error_peak(values, port)
    abs_peak = max((abs(value) for value in values), default=0.0)
    risk = peak / port.threshold_margin_v if port.threshold_margin_v else math.nan
    duration = crossing_duration_s(values, times_s, port)
    return {
        "error_direction_peak_v": peak,
        "peak_abs_response_v": abs_peak,
        "risk_ratio": risk,
        "crossing_duration_us": duration * 1e6,
        "positive_peak_v": max(values) if values else math.nan,
        "negative_peak_v": min(values) if values else math.nan,
    }


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def svg_polyline(xs: list[float], ys: list[float], xmin: float, xmax: float, ymin: float, ymax: float, left: int, top: int, width: int, height: int) -> str:
    def sx(value: float) -> float:
        return left + (value - xmin) / (xmax - xmin) * width if xmax != xmin else left

    def sy(value: float) -> float:
        return top + (ymax - value) / (ymax - ymin) * height if ymax != ymin else top + height / 2

    parts = [f"M {sx(xs[0]):.2f} {sy(ys[0]):.2f}"]
    parts.extend(f"L {sx(x):.2f} {sy(y):.2f}" for x, y in zip(xs[1:], ys[1:]))
    return " ".join(parts)


def write_waveform_svg(path: Path, title: str, times_s: list[float], baseline: list[float], protected: list[float], margin: float | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    times_us = [value * 1e6 for value in times_s]
    width, height = 960, 420
    left, top, plot_w, plot_h = 70, 42, 835, 300
    all_y = baseline + protected
    if margin is not None:
        all_y += [margin, -margin]
    ymin, ymax = min(all_y), max(all_y)
    pad = max((ymax - ymin) * 0.08, 0.05)
    ymin -= pad
    ymax += pad
    xmin, xmax = min(times_us), max(times_us)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="25" font-family="Arial" font-size="18" fill="#111827">{title}</text>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#374151"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#374151"/>',
    ]
    for name, values, color, yoff in [
        ("baseline", baseline, "#111827", 0),
        ("protected", protected, "#1d7f5f", 22),
    ]:
        d = svg_polyline(times_us, values, xmin, xmax, ymin, ymax, left, top, plot_w, plot_h)
        lines.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.7"/>')
        lines.append(f'<line x1="735" y1="{60 + yoff}" x2="765" y2="{60 + yoff}" stroke="{color}" stroke-width="2"/>')
        lines.append(f'<text x="775" y="{64 + yoff}" font-family="Arial" font-size="13" fill="#111827">{name}</text>')
    if margin is not None:
        for value, color in [(margin, "#dc2626"), (-margin, "#dc2626")]:
            y = top + (ymax - value) / (ymax - ymin) * plot_h
            lines.append(f'<line x1="{left}" y1="{y:.2f}" x2="{left + plot_w}" y2="{y:.2f}" stroke="{color}" stroke-width="1" stroke-dasharray="5 5"/>')
    lines.extend(
        [
            f'<text x="{left + plot_w / 2 - 30}" y="390" font-family="Arial" font-size="13" fill="#374151">time/us</text>',
            "</svg>",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_bar_svg(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width = 980
    row_h = 44
    height = 95 + row_h * len(rows)
    max_value = max(float(row["baseline_risk_ratio"]) for row in rows)
    max_value = max(max_value, 1.0)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="34" y="30" font-family="Arial" font-size="20" fill="#111827">Question 5 protection: risk ratio before and after</text>',
    ]
    x0 = 320
    bar_w = 520
    for index, row in enumerate(rows):
        y = 70 + index * row_h
        base = float(row["baseline_risk_ratio"])
        prot = float(row["protected_risk_ratio"])
        label = f"{row['measure']} / {row['port_label']}"
        lines.append(f'<text x="34" y="{y + 15}" font-family="Arial" font-size="12" fill="#374151">{label}</text>')
        lines.append(f'<rect x="{x0}" y="{y}" width="{bar_w * base / max_value:.2f}" height="13" fill="#b91c1c" opacity="0.65"/>')
        lines.append(f'<rect x="{x0}" y="{y + 18}" width="{bar_w * prot / max_value:.2f}" height="13" fill="#047857" opacity="0.75"/>')
        lines.append(f'<text x="{x0 + bar_w + 15}" y="{y + 12}" font-family="Arial" font-size="12" fill="#111827">{base:.2f} -> {prot:.2f}</text>')
    x_thresh = x0 + bar_w / max_value
    lines.append(f'<line x1="{x_thresh:.2f}" y1="55" x2="{x_thresh:.2f}" y2="{height - 25}" stroke="#dc2626" stroke-dasharray="5 5"/>')
    lines.append(f'<text x="{x_thresh + 6:.2f}" y="56" font-family="Arial" font-size="12" fill="#dc2626">risk=1</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_reduction_svg(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width = 980
    row_h = 36
    height = 80 + row_h * len(rows)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="34" y="30" font-family="Arial" font-size="20" fill="#111827">Question 5 protection: peak reduction by controlled experiment</text>',
    ]
    x0 = 360
    bar_w = 460
    for index, row in enumerate(rows):
        y = 58 + index * row_h
        reduction = max(0.0, min(float(row["peak_reduction_ratio"]), 1.0))
        label = f"{row['measure']} / {row['port_label']}"
        fill = "#047857" if float(row["protected_risk_ratio"]) < 1.0 else "#b45309"
        lines.append(f'<text x="34" y="{y + 15}" font-family="Arial" font-size="12" fill="#374151">{label}</text>')
        lines.append(f'<rect x="{x0}" y="{y}" width="{bar_w}" height="16" fill="#e5e7eb"/>')
        lines.append(f'<rect x="{x0}" y="{y}" width="{bar_w * reduction:.2f}" height="16" fill="{fill}" opacity="0.85"/>')
        lines.append(f'<text x="{x0 + bar_w + 15}" y="{y + 13}" font-family="Arial" font-size="12" fill="#111827">{reduction * 100:.1f}%</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(item) for item in row) + " |")
    return "\n".join(lines)


def fmt(value: float) -> str:
    if abs(value) >= 100:
        return f"{value:.1f}"
    if abs(value) >= 10:
        return f"{value:.2f}"
    return f"{value:.3g}"


def build_measures() -> list[Measure]:
    i2c = PORTS["I2C_SDA"]
    spi = PORTS["SPI_MOSI"]
    reset = PORTS["RESET_IN"]
    power = PORTS["POWER_3V3_BUS"]
    return [
        Measure(
            "i2c_tvs",
            "I2C低电容TVS钳位",
            i2c,
            "TI建议TVS靠近干扰入口并降低到地路径阻抗。",
            "把I2C_SDA节点电压限制在-0.7V到5.8V之间，作为低电容TVS的一阶钳位模型。",
            "TI ESD Protection Layout Guide",
            "推荐，但要放在接口侧并控制寄生电感。",
            make_tvs(i2c),
        ),
        Measure(
            "i2c_rc",
            "I2C串联电阻和小电容滤波",
            i2c,
            "低速开漏总线允许适度牺牲上升沿，以换取瞬态尖峰衰减。",
            "采用等效一阶低通，R=1k ohm、C=470pF，时间常数约0.47us。",
            "自建等效RC对照试验",
            "推荐用于低速I2C，但需要复核正常通信上升时间。",
            make_lowpass(1_000.0 * 470e-12),
        ),
        Measure(
            "spi_damping",
            "SPI串联阻尼电阻",
            spi,
            "TI关于EMI的资料强调降低边沿尖锐度可减少高频干扰。",
            "用R=100 ohm、等效输入/寄生电容100pF的一阶低通表示串联阻尼对尖峰的削弱。",
            "TI EMI Reduction Strategies",
            "推荐先用于MOSI/SCK等接近阈值线，参数不能过大。",
            combined(make_scale(0.75), make_lowpass(100.0 * 100e-12)),
        ),
        Measure(
            "reset_filter",
            "RESET复位线RC延时滤波",
            reset,
            "复位线判断不只看峰值，还看低电平持续时间。",
            "用R=10k ohm、C=1nF的一阶低通表示复位监控器或RC延时对短脉冲的过滤。",
            "自建复位脉宽对照试验",
            "推荐，尤其适合防止短瞬态造成误复位。",
            make_lowpass(10_000.0 * 1e-9),
        ),
        Measure(
            "bus_ferrite",
            "I2C/SPI入口磁珠或共模抑制",
            i2c,
            "滤波连接器和感性材料常用于EMI/EMP/雷电瞬态入口抑制。",
            "用等效低通fc=0.5MHz表示磁珠/共模扼流圈对雷电脉冲高频分量的削弱。",
            "Smiths Interconnect EMI/EMP filter",
            "推荐放在外部接口进入核心板卡之前。",
            make_lowpass(1.0 / (2.0 * math.pi * 500_000.0)),
        ),
        Measure(
            "local_shield_mesh",
            "局部接地屏蔽网",
            i2c,
            "接地和屏蔽是航天器EMC中的系统级设计内容，PCB屏蔽过孔也可帮助场约束。",
            "不改变机箱开孔，只在PCB敏感区上方加入局部接地屏蔽网；本轮用60%耦合削弱做预评估。",
            "NASA grounding handbook; TI EMI Reduction Strategies",
            "推荐进入CST几何变体复核。",
            make_scale(0.40),
        ),
        Measure(
            "guard_via_fence",
            "接地护线和过孔围栏",
            spi,
            "TI资料建议用接地过孔和屏蔽过孔增强回流路径并包围敏感线。",
            "在SPI_MOSI两侧增加接地护线/过孔围栏；本轮用50%耦合削弱做等效预评估。",
            "TI EMI Reduction Strategies; NASA grounding handbook",
            "推荐作为PCB结构改进，后续应重跑CST。",
            make_scale(0.50),
        ),
        Measure(
            "power_filter",
            "3.3V母线去耦和TVS",
            power,
            "TI资料把电源滤波和去耦视为降低EMI的重要PCB措施。",
            "用0.1us等效低通表示去耦电容/磁珠/TVS组合对电源扰动的削弱。",
            "TI EMI Reduction Strategies",
            "推荐作为系统级基础防护。",
            make_lowpass(0.1e-6),
        ),
        Measure(
            "combined_i2c",
            "I2C组合防护",
            i2c,
            "TVS、RC和局部屏蔽分别处理钳位、滤波和空间耦合，组合后更接近工程防护链路。",
            "先对耦合量乘0.4表示局部屏蔽，再通过1k/470pF滤波，最后进入TVS钳位。",
            "综合前述文献和本模型筛选",
            "最推荐，作为第五问最终优先方案。",
            combined(make_scale(0.40), make_lowpass(1_000.0 * 470e-12), make_tvs(i2c)),
        ),
    ]


def build_report(rows: list[dict[str, object]], baseline_rows: list[dict[str, str]], generated_figures: list[Path]) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    q4_focus = [row for row in baseline_rows if row["port_label"] in {"I2C_SDA", "SPI_MOSI", "RESET_IN", "POWER_3V3_BUS"}]
    source_rows = [
        [item["id"], f"[链接]({item['url']})", item["takeaway"], item["used_for"]]
        for item in LITERATURE
    ]
    baseline_table = [
        [
            row["port_number"],
            row["port_label"],
            row["error_polarity"],
            fmt(float(row["error_direction_peak_v"])),
            fmt(float(row["threshold_margin_v"])),
            fmt(float(row["risk_ratio"])),
            fmt(float(row["crossing_duration_s"]) * 1e6),
        ]
        for row in q4_focus
    ]
    result_table = [
        [
            row["measure"],
            row["port_label"],
            row["source"],
            row["simulation_type"],
            fmt(float(row["baseline_error_peak_v"])),
            fmt(float(row["protected_error_peak_v"])),
            fmt(float(row["peak_reduction_ratio"]) * 100) + "%",
            fmt(float(row["baseline_risk_ratio"])),
            fmt(float(row["protected_risk_ratio"])),
            fmt(float(row["protected_crossing_duration_us"])),
            row["recommendation"],
        ]
        for row in rows
    ]
    experiment_table = [
        [
            index,
            row["measure"],
            "保持第四问front/端口17波形不变",
            row["model"],
            row["port_label"],
            f"{fmt(float(row['baseline_risk_ratio']))} -> {fmt(float(row['protected_risk_ratio']))}",
        ]
        for index, row in enumerate(rows, start=1)
    ]
    visible_figures = [
        "q5_risk_ratio_before_after.svg",
        "q5_peak_reduction.svg",
        "combined_i2c_I2C_SDA.svg",
        "local_shield_mesh_I2C_SDA.svg",
        "guard_via_fence_SPI_MOSI.svg",
        "reset_filter_RESET_IN.svg",
        "power_filter_POWER_3V3_BUS.svg",
    ]
    report = [
        "# 核心报告2：第五问防护措施预分析",
        "",
        "## 重要说明：当前没有完成CST重仿真",
        "",
        "本文件目前不是“已经在CST里重新建模并完成求解”的报告。当前已经真实完成的是：读取第四问已有的front点源端口17波形，对这些波形施加TVS、RC、阻尼、滤波、屏蔽削弱等工程等效模型，然后做无防护/有防护的Python后处理对照。也就是说，它可以作为第五问正式CST防护仿真的预实验和方案筛选，但不能写成CST已经完成了所有防护结构重建模和重求解。",
        "",
        "因此，后文所有带“等效”“后处理”“预评估”的结果都只说明措施方向和优先级。真正要证明局部屏蔽网、接地护线、过孔围栏、走线调整等结构措施有效，还必须在CST中建立新的几何变体，重新求解S(i,17)，再和第四问基准结果比较。没有CST工程文件、History记录、求解日志和导出S参数，就不能声称完成了CST防护实验。",
        "",
        "## 任务边界",
        "",
        "第五问只沿着第四问的结果继续做防护，不再讨论外部源从哪个方向进入，也不再讨论前面板开孔怎么改。第三问已经负责开孔和方向问题，因此本报告固定采用第四问的front点源工况：外部等效源仍为端口17，PCB上仍观察端口1到端口16。这样做的好处是变量很清楚：基准模型不动，只看加了某个防护措施之后，端口波形有没有变小，逻辑越阈风险有没有下降。",
        "",
        "本报告采用两类证据。第一类是当前已经完成的第四问CST频域S参数和雷电脉冲IFFT卷积波形，这是所有对照试验的共同基准。第二类是防护措施的等效后处理模型，包括TVS钳位、RC滤波、串联阻尼、磁珠/共模抑制、局部屏蔽和接地护线等。需要说明的是，本轮没有完成新的CST防护几何重求解；这些防护结果都是工程等效模型，用来筛选措施和说明趋势，不直接等同于带真实器件SPICE模型或CST结构变体的最终硬件结果。",
        "",
        "这里的“对照实验”准确说是Python后处理对照，不是CST重仿真。它不是换一个源、换一个方向再看结果，而是严格控制变量：第四问front点源、端口17、同一条雷电脉冲源波形、同一批PCB观测端口全部保持不变；实验组只改变一个防护网络或一个等效结构参数。这样得到的差异只能归因到等效防护模型本身，后续仍需CST或Design Studio验证。",
        "",
        "## 文献和工程依据",
        "",
        "我们先查了几个和航天EMC、ESD布局、PCB屏蔽、滤波连接器有关的资料。它们给出的方向比较一致：瞬态防护不是只靠一个器件，而是要让干扰在入口处被泄放、在传输路径上被滤掉、在敏感节点附近被屏蔽，并且给干扰电流提供短而低阻抗的回流路径。",
        "",
        md_table(["来源", "链接", "可提取的建议", "本报告中如何使用"], source_rows),
        "",
        "## 第四问基准结果",
        "",
        "第四问已经把外部雷电脉冲换算到端口17，并通过S(i,17)得到各PCB端口的时域响应。这里不重复全部端口，只列和第五问防护最相关的几个节点。可以看到，I2C_SDA是当前唯一明显越过逻辑阈值的端口；SPI_MOSI虽然没有越阈，但已经比较接近；RESET_IN和3.3V母线当前风险较低，但它们对应系统复位和供电稳定性，所以仍然需要给出防护建议。",
        "",
        md_table(["端口", "节点", "错误方向", "错误方向峰值/V", "阈值余量/V", "风险比", "越阈持续/us"], baseline_table),
        "",
        "## Python后处理对照结果",
        "",
        "下面的每一行都采用相同的比较方式：先取第四问front点源下的无防护波形，再在该波形上加入某个防护等效模型，最后重新计算错误方向峰值、风险比和越阈持续时间。风险比小于1，表示在当前源强和当前等效模型下没有越过对应逻辑阈值。这里的结果不能替代CST重求解，只能作为第五问正式防护方案的筛选依据。",
        "",
        "先给出后处理对照设计表。表里的“对照组”全部是第四问原始波形，“实验组”是本问新增的等效防护模型。",
        "",
        md_table(["实验", "措施", "对照组", "实验组改变", "观测端口", "风险比变化"], experiment_table),
        "",
        "下图把每个实验的风险比放在一起。红色横线是风险比1，超过它说明该端口在当前判据下越阈。可以看到，单独TVS、单独RC和单独磁珠对I2C_SDA有改善但还不够；局部屏蔽网和I2C组合防护可以把I2C_SDA拉回阈值以下。",
        "",
        f"![](figures/protection_q5/q5_risk_ratio_before_after.svg)",
        "",
        "再看峰值降低比例。这个图不是取代风险比，而是告诉我们每个措施到底把波形压低了多少。RESET滤波、局部屏蔽网、接地护线/过孔围栏和I2C组合防护的下降最明显。",
        "",
        f"![](figures/protection_q5/q5_peak_reduction.svg)",
        "",
        md_table(
            ["措施", "对象", "依据", "仿真方式", "基准峰值/V", "防护后峰值/V", "降低比例", "基准风险比", "防护后风险比", "防护后越阈/us", "建议"],
            result_table,
        ),
        "",
        "下面给出关键波形的直接对比。黑色是第四问无防护波形，绿色是加入等效防护模型后的波形，红色虚线是逻辑阈值余量。这样可以直接看到，不是只在表格里算了一个数字，而是对同一条时域波形做了前后处理对照。",
        "",
        "![](figures/protection_q5/combined_i2c_I2C_SDA.svg)",
        "",
        "![](figures/protection_q5/local_shield_mesh_I2C_SDA.svg)",
        "",
        "![](figures/protection_q5/guard_via_fence_SPI_MOSI.svg)",
        "",
        "![](figures/protection_q5/reset_filter_RESET_IN.svg)",
        "",
        "![](figures/protection_q5/power_filter_POWER_3V3_BUS.svg)",
        "",
        "## 逐项解释",
        "",
        "I2C低电容TVS的作用是把节点电压钳在器件能承受的范围内。它对特别大的过压很直接，但在本模型里I2C_SDA的主要问题是从3.3V被拉到低于低电平阈值，单独TVS只能把最负电压限制在约-0.7V附近，仍然可能低于I2C的低电平判据。因此TVS有必要，但不能单独作为本问的最终方案。",
        "",
        "I2C串联电阻和小电容滤波的作用比较温和。雷电脉冲耦合到SDA上的变化很快，RC相当于让这个尖峰先被电容吸收和延缓。结果显示，单独RC可以降低一部分峰值，但还不能把I2C_SDA完全拉回阈值以下。不过I2C本身依靠上拉电阻形成高电平，电容太大会拖慢正常通信上升沿，所以它本来就更适合作为组合防护中的一环。",
        "",
        "SPI串联阻尼电阻主要针对SPI_MOSI。第四问中MOSI已经接近阈值，但还没有真正越阈。加入等效阻尼后，风险比进一步下降，说明这种措施适合用来增加安全余量。它的代价是边沿会变慢，SCK频率越高，参数越需要谨慎。",
        "",
        "RESET复位线滤波关注的不是普通数据位，而是系统会不会被短脉冲误复位。等效RC延时后，RESET_IN的短时负脉冲被明显压低。这个结果说明复位线适合使用RC延时、施密特输入或复位监控器滤波，因为复位事件本来就不应该对纳秒级尖峰敏感。",
        "",
        "磁珠或共模扼流圈适合放在I2C/SPI等总线进入核心板卡之前。这里用低通模型表示它对高频瞬态分量的抑制。它不像TVS那样负责钳位，而是减少高频能量继续沿线传播。本轮等效结果显示它单独使用时改善有限，但作为接口入口的第一道线性防护仍然有意义。",
        "",
        "局部接地屏蔽网和接地护线/过孔围栏属于结构措施，但它们不是改变前面板开孔，因此仍属于第五问范围。它们的目的不是在入口处堵住雷电，而是在PCB敏感走线附近减少空间耦合、缩短回流路径。当前结果只是把耦合量按假设比例削弱后的预评估，不是CST结构仿真结论；真正证明它们有效，需要建立CST几何变体并重新导出S(i,17)。",
        "",
        "3.3V母线去耦和TVS属于系统级基础防护。虽然第四问中POWER_3V3_BUS没有越阈，但电源扰动会影响全板，而不是只影响一个输入端口。等效低通后电源母线峰值继续下降，因此报告中建议保留电源去耦、电源入口磁珠和电源TVS作为组合措施的一部分。",
        "",
        "组合防护把局部屏蔽、RC滤波和TVS钳位串起来，用来模拟更接近工程实际的链路。结果显示，I2C_SDA从越阈状态被拉回阈值以下，是本报告中最值得优先采用的方案。换句话说，第五问不能只回答“加一个TVS”，更合理的说法是：先降低耦合，再滤掉尖峰，最后用TVS限制残余过压。",
        "",
        "## 建议结论",
        "",
        "结合第四问结果和第五问对照试验，优先防护顺序建议为：第一，I2C_SDA/I2C_SCL入口增加低电容TVS和适度RC滤波；第二，SPI_MOSI和SCK增加串联阻尼；第三，RESET线增加RC延时或复位监控器滤波；第四，I2C/SPI总线入口使用磁珠、共模扼流圈或滤波连接器；第五，在I2C/SPI敏感区上方增加局部接地屏蔽网或小屏蔽罩；第六，在敏感走线两侧增加接地护线和过孔围栏；第七，对3.3V母线增加去耦、电源磁珠和TVS。若只能优先做一组，应先做I2C组合防护，因为它直接针对第四问中已经越阈的I2C_SDA。",
        "",
        "本报告没有把前面板开孔加网、缩小开孔或改变机箱正面结构作为第五问措施，因为这些内容属于第三问。这里提到的防护网只指PCB局部屏蔽网或局部屏蔽罩，并且必须和PCB参考地可靠连接。",
        "",
        "## 后续必须补做的CST实验记录",
        "",
        "如果要把本报告升级为完整第五问报告，需要补充下列CST证据：第一，建立局部屏蔽网变体工程，保存CST工程文件和History记录；第二，建立接地护线/过孔围栏变体工程，保存CST工程文件和History记录；第三，必要时建立敏感走线调整或BusProtection入口保护变体；第四，所有变体都固定front点源端口17，重新导出S(i,17)；第五，对每个变体做同一雷电脉冲卷积，生成和第四问基准一致的风险比表和波形图。只有这些文件存在后，才能说“已经在CST里做了防护措施对照实验”。",
        "",
        "## 输出文件",
        "",
        f"- 生成时间：{now}",
        "- 数据汇总：`results/protection_q5/protection_measure_summary.csv`",
        "- 逐点波形：`results/protection_q5/waveforms/`",
        "- 图件目录：`reports/figures/protection_q5/`",
        f"- 报告文件：`reports/核心报告2.md`",
        "",
        "## 模型边界",
        "",
        "本报告的所有防护对照都固定为front点源端口17，不使用left_side、top_side或开孔优化结果。TVS、RC、磁珠、屏蔽网和过孔围栏均为第五问阶段的工程等效模型，用来筛选措施方向和优先级，不能当作CST重仿真结果。若要形成最终硬件设计，还应把低电容TVS、磁珠、复位监控器等真实器件模型放入Design Studio或SPICE，并对局部屏蔽网、接地护线和走线调整重新建立CST几何模型。",
    ]
    for fig in generated_figures:
        if fig.name not in visible_figures:
            report.append(f"- 图件：`{fig.relative_to(ROOT)}`")
    return "\n".join(report) + "\n"


def write_docx(markdown_text: str) -> bool:
    try:
        from docx import Document
        from docx.shared import Inches, Pt
        from svglib.svglib import svg2rlg
        from reportlab.graphics import renderPM
    except Exception as exc:  # pragma: no cover - depends on local environment
        print(f"docx skipped: {exc}")
        return False

    tmp_dir = Path(tempfile.mkdtemp(prefix="q5_docx_pngs_"))

    def image_to_png(img_ref: str) -> Path | None:
        source = ROOT / "reports" / img_ref
        if not source.exists():
            source = ROOT / img_ref
        if not source.exists():
            return None
        if source.suffix.lower() != ".svg":
            return source
        target = tmp_dir / f"{source.stem}.png"
        drawing = svg2rlg(str(source))
        if drawing is None:
            return None
        renderPM.drawToFile(drawing, str(target), fmt="PNG")
        return target

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "等线"
    normal.font.size = Pt(10.5)
    lines = markdown_text.splitlines()
    table_buffer: list[str] = []

    def flush_table() -> None:
        nonlocal table_buffer
        if len(table_buffer) < 2:
            table_buffer = []
            return
        rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table_buffer]
        rows = [row for row in rows if not all(set(cell) <= {"-", ":", " "} for cell in row)]
        if not rows:
            table_buffer = []
            return
        table = doc.add_table(rows=len(rows), cols=len(rows[0]), style="Table Grid")
        for i, row in enumerate(rows):
            for j, cell in enumerate(row):
                paragraph = table.rows[i].cells[j].paragraphs[0]
                run = paragraph.add_run(cell)
                run.font.size = Pt(8 if len(rows[0]) > 7 else 9)
                if i == 0:
                    run.bold = True
        doc.add_paragraph()
        table_buffer = []

    try:
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("|") and stripped.endswith("|"):
                table_buffer.append(stripped)
                continue
            flush_table()
            if not stripped:
                continue
            if stripped.startswith("# "):
                doc.add_heading(stripped[2:], level=1)
            elif stripped.startswith("## "):
                doc.add_heading(stripped[3:], level=2)
            elif stripped.startswith("![](") and stripped.endswith(")"):
                img_ref = stripped[4:-1]
                png = image_to_png(img_ref)
                if png is None:
                    doc.add_paragraph(f"[图片缺失: {img_ref}]")
                else:
                    paragraph = doc.add_paragraph()
                    paragraph.alignment = 1
                    run = paragraph.add_run()
                    run.add_picture(str(png), width=Inches(6.0))
            elif stripped.startswith("- "):
                doc.add_paragraph(stripped[2:], style="List Bullet")
            else:
                doc.add_paragraph(stripped)
        flush_table()
        doc.save(REPORT_DOCX)
        return True
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def export_png_figures(figures: list[Path]) -> list[Path]:
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    pngs: list[Path] = []
    try:
        from svglib.svglib import svg2rlg
        from reportlab.graphics import renderPM
    except Exception as exc:
        print(f"png export skipped: {exc}")
        return pngs
    for figure in figures:
        if figure.suffix.lower() != ".svg":
            continue
        target = PNG_DIR / f"{figure.stem}.png"
        drawing = svg2rlg(str(figure))
        if drawing is None:
            continue
        renderPM.drawToFile(drawing, str(target), fmt="PNG")
        pngs.append(target)
    return pngs


def main() -> int:
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    WAVEFORM_OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    baseline_rows = read_q4_baseline_rows()
    measures = build_measures()
    summary_rows: list[dict[str, object]] = []
    generated_figures: list[Path] = []

    for measure in measures:
        times_s, source_v, baseline = read_waveform(measure.target)
        protected = measure.transform(baseline, times_s)
        base_m = metrics(baseline, times_s, measure.target)
        prot_m = metrics(protected, times_s, measure.target)
        reduction = 1.0 - prot_m["error_direction_peak_v"] / base_m["error_direction_peak_v"] if base_m["error_direction_peak_v"] else 0.0
        row = {
            "measure_key": measure.key,
            "measure": measure.name,
            "port_number": measure.target.number,
            "port_label": measure.target.label,
            "source": measure.source,
            "basis": measure.basis,
            "simulation_type": "current Q4 waveform equivalent post-processing",
            "model": measure.model,
            "baseline_error_peak_v": base_m["error_direction_peak_v"],
            "protected_error_peak_v": prot_m["error_direction_peak_v"],
            "peak_reduction_ratio": reduction,
            "baseline_abs_peak_v": base_m["peak_abs_response_v"],
            "protected_abs_peak_v": prot_m["peak_abs_response_v"],
            "threshold_margin_v": measure.target.threshold_margin_v,
            "baseline_risk_ratio": base_m["risk_ratio"],
            "protected_risk_ratio": prot_m["risk_ratio"],
            "baseline_crossing_duration_us": base_m["crossing_duration_us"],
            "protected_crossing_duration_us": prot_m["crossing_duration_us"],
            "recommendation": measure.recommendation,
        }
        summary_rows.append(row)
        wave_rows = [
            {"time_s": t, "source_v": s, "baseline_response_v": b, "protected_response_v": p}
            for t, s, b, p in zip(times_s, source_v, baseline, protected)
        ]
        write_csv(WAVEFORM_OUT_DIR / f"{measure.key}_{measure.target.label}.csv", wave_rows)
        fig = FIG_DIR / f"{measure.key}_{measure.target.label}.svg"
        write_waveform_svg(fig, f"{measure.name} - {measure.target.label}", times_s, baseline, protected, measure.target.threshold_margin_v)
        generated_figures.append(fig)

    write_csv(RESULT_DIR / "protection_measure_summary.csv", summary_rows)
    lit_rows = [
        {"id": item["id"], "url": item["url"], "takeaway": item["takeaway"], "used_for": item["used_for"]}
        for item in LITERATURE
    ]
    write_csv(RESULT_DIR / "literature_sources.csv", lit_rows)
    bar = FIG_DIR / "q5_risk_ratio_before_after.svg"
    write_bar_svg(bar, summary_rows)
    generated_figures.insert(0, bar)
    reduction_bar = FIG_DIR / "q5_peak_reduction.svg"
    write_reduction_svg(reduction_bar, summary_rows)
    generated_figures.insert(1, reduction_bar)

    report_text = build_report(summary_rows, baseline_rows, generated_figures)
    REPORT_MD.write_text(report_text, encoding="utf-8")
    pngs = export_png_figures(generated_figures)
    docx_ok = write_docx(report_text)

    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - 第五问防护措施对照分析\n"
            "- Script: `scripts/run_q5_protection_analysis.py`\n"
            "- Input: `results/digital_enclosure_field_sweep/lightning_waveforms/front_vent_*_lightning.csv`\n"
            "- Output: `results/protection_q5/`, `reports/figures/protection_q5/`, `reports/核心报告2.md`\n"
            f"- Major changes: generated {len(summary_rows)} front/Port17 protection comparison cases, {len(generated_figures)} SVG figures, {len(pngs)} PNG previews, and a new core report.\n"
            "- Known limitation: protection cases are equivalent post-processing models unless later CST/Design Studio verification is added.\n"
        )

    print(f"wrote {RESULT_DIR / 'protection_measure_summary.csv'}")
    print(f"wrote {REPORT_MD}")
    print(f"docx={'yes' if docx_ok else 'no'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
