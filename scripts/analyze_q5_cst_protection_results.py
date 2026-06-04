"""Analyze real CST Q5 protection variants against the Q4 front baseline."""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import convolve_digital_enclosure_lightning as conv


ROOT = Path(__file__).resolve().parents[1]
BASE_RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
Q5_RESULT_DIR = ROOT / "results" / "protection_q5_cst"
OUT_DIR = ROOT / "results" / "protection_q5_cst"
WAVEFORM_DIR = OUT_DIR / "lightning_waveforms"
FIG_DIR = ROOT / "reports" / "figures" / "protection_q5_cst"
REPORT = ROOT / "reports" / "核心报告2.md"
DOC_REPORT = ROOT / "reports" / "核心报告2_CST真实对照.md"
DOCX_REPORT = ROOT / "reports" / "核心报告2.docx"

VARIANT_TITLES = {
    "front_vent": "第四问无防护基准",
    "q5_local_shield_mesh": "局部接地屏蔽网",
    "q5_guard_via_fence": "接地护线和过孔围栏",
    "q5_local_shield_can": "局部接地屏蔽罩",
    "q5_mesh_plus_fence": "屏蔽网+过孔围栏组合",
    "q5_internal_absorber_sheet": "机箱内部损耗吸收片",
    "q5_internal_grounded_baffle": "机箱内部接地挡板",
}

KEY_PORTS = ["I2C_SDA", "I2C_SCL", "SPI_MOSI", "SPI_SCK", "SPI_CS", "SPI_MISO"]
PLOT_VARIANTS = [
    "front_vent",
    "q5_local_shield_mesh",
    "q5_guard_via_fence",
    "q5_mesh_plus_fence",
    "q5_internal_absorber_sheet",
    "q5_internal_grounded_baffle",
]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def read_waveform_csv(path: Path) -> tuple[list[float], list[float]]:
    times: list[float] = []
    values: list[float] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            times.append(float(row["time_s"]) * 1e6)
            values.append(float(row["response_v"]))
    return times, values


def read_transfer_from(result_dir: Path, case: str, port_number: str, port_label: str) -> list[tuple[float, complex]]:
    old = conv.RESULT_DIR
    try:
        conv.RESULT_DIR = result_dir
        return conv.read_transfer(case, port_number, port_label)
    finally:
        conv.RESULT_DIR = old


def fmt(value: float) -> str:
    if math.isnan(value):
        return "-"
    if math.isinf(value):
        return "inf"
    if abs(value) >= 100:
        return f"{value:.1f}"
    if abs(value) >= 10:
        return f"{value:.2f}"
    return f"{value:.3g}"


def svg_bar(path: Path, title: str, rows: list[dict[str, object]], value_key: str, label_key: str = "variant_title") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width = 980
    row_h = 38
    height = 76 + row_h * len(rows)
    values = [abs(float(row[value_key])) for row in rows if not math.isnan(float(row[value_key]))]
    vmax = max(values) if values else 1.0
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="30" y="30" font-family="Arial" font-size="20" fill="#111827">{title}</text>',
    ]
    x0 = 310
    bar_w = 520
    for idx, row in enumerate(rows):
        y = 58 + idx * row_h
        raw = float(row[value_key])
        if math.isnan(raw):
            label = "missing"
            width_px = 0
            fill = "#9ca3af"
        else:
            label = f"{raw:.2f}%"
            width_px = bar_w * abs(raw) / vmax
            fill = "#047857" if raw < 0 else "#b91c1c"
        lines.append(f'<text x="30" y="{y + 14}" font-family="Arial" font-size="12" fill="#374151">{row[label_key]}</text>')
        lines.append(f'<rect x="{x0}" y="{y}" width="{width_px:.2f}" height="16" fill="{fill}" opacity="0.78"/>')
        lines.append(f'<text x="{x0 + bar_w + 15}" y="{y + 13}" font-family="Arial" font-size="12" fill="#111827">{label}</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def svg_risk_heatmap(path: Path, title: str, rows: list[dict[str, object]], variants: list[str], ports: list[str]) -> None:
    """Draw a compact heatmap of time-domain risk ratios."""
    path.parent.mkdir(parents=True, exist_ok=True)
    cell_w, cell_h = 118, 38
    left, top = 220, 70
    width = left + cell_w * len(ports) + 36
    height = top + cell_h * len(variants) + 70
    by_key = {(str(row["case"]), str(row["port_label"])): row for row in rows}

    def color(value: float | None) -> str:
        if value is None:
            return "#e5e7eb"
        if value >= 1.0:
            return "#b91c1c"
        if value >= 0.5:
            return "#d97706"
        if value >= 0.1:
            return "#c9a66b"
        return "#5f8f7b"

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="28" y="30" font-family="Arial" font-size="20" fill="#111827">{title}</text>',
        '<text x="28" y="52" font-family="Arial" font-size="12" fill="#4b5563">数值为错误方向峰值/阈值余量；大于1表示出现逻辑越阈。</text>',
    ]
    for j, port in enumerate(ports):
        x = left + j * cell_w + cell_w / 2
        lines.append(f'<text x="{x:.1f}" y="62" text-anchor="middle" font-family="Arial" font-size="12" fill="#374151">{port}</text>')
    for i, variant in enumerate(variants):
        y = top + i * cell_h
        lines.append(f'<text x="28" y="{y + 24}" font-family="Arial" font-size="12" fill="#374151">{VARIANT_TITLES.get(variant, variant)}</text>')
        for j, port in enumerate(ports):
            x = left + j * cell_w
            row = by_key.get((variant, port))
            value = float(row["risk_ratio"]) if row else None
            label = "-" if value is None else fmt(value)
            lines.append(f'<rect x="{x}" y="{y}" width="{cell_w - 3}" height="{cell_h - 3}" rx="2" fill="{color(value)}" opacity="0.88"/>')
            text_color = "white" if value is not None and value >= 1.0 else "#111827"
            lines.append(f'<text x="{x + cell_w / 2:.1f}" y="{y + 23}" text-anchor="middle" font-family="Arial" font-size="12" fill="{text_color}">{label}</text>')
    legend_y = height - 32
    legend = [("#5f8f7b", "<0.1"), ("#c9a66b", "0.1-0.5"), ("#d97706", "0.5-1"), ("#b91c1c", ">1")]
    lx = 28
    for fill, label in legend:
        lines.append(f'<rect x="{lx}" y="{legend_y - 12}" width="18" height="12" fill="{fill}" opacity="0.88"/>')
        lines.append(f'<text x="{lx + 24}" y="{legend_y - 2}" font-family="Arial" font-size="11" fill="#374151">{label}</text>')
        lx += 90
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def svg_peak_bars(path: Path, title: str, rows: list[dict[str, object]], variants: list[str], ports: list[str]) -> None:
    """Draw grouped bars for error-direction peaks on key ports."""
    path.parent.mkdir(parents=True, exist_ok=True)
    width, height = 1060, 500
    left, top, plot_w, plot_h = 86, 58, 760, 340
    by_key = {(str(row["case"]), str(row["port_label"])): row for row in rows}
    values = [
        float(by_key[(variant, port)]["error_direction_peak_v"])
        for variant in variants
        for port in ports
        if (variant, port) in by_key
    ]
    vmax = max(values) if values else 1.0
    vmax = max(vmax, 2.31)
    colors = ["#5f8f7b", "#8c7aa9", "#b08a5a", "#6f86a6"]
    group_w = plot_w / len(variants)
    bar_w = min(18, group_w / (len(ports) + 2))

    def sy(v: float) -> float:
        return top + plot_h - (v / vmax) * plot_h

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="30" font-family="Arial" font-size="20" fill="#111827">{title}</text>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#374151"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#374151"/>',
        f'<line x1="{left}" y1="{sy(2.31):.2f}" x2="{left + plot_w}" y2="{sy(2.31):.2f}" stroke="#9f6b63" stroke-dasharray="5 5"/>',
        f'<text x="{left + plot_w + 10}" y="{sy(2.31) + 4:.2f}" font-family="Arial" font-size="11" fill="#9f6b63">2.31V阈值</text>',
    ]
    for i, variant in enumerate(variants):
        gx = left + i * group_w
        label = VARIANT_TITLES.get(variant, variant)
        lines.append(f'<text x="{gx + group_w / 2:.1f}" y="424" text-anchor="middle" font-family="Arial" font-size="10" fill="#374151">{label}</text>')
        for j, port in enumerate(ports):
            row = by_key.get((variant, port))
            if not row:
                continue
            value = float(row["error_direction_peak_v"])
            x = gx + group_w * 0.20 + j * (bar_w + 4)
            y = sy(value)
            lines.append(f'<rect x="{x:.1f}" y="{y:.2f}" width="{bar_w:.1f}" height="{top + plot_h - y:.2f}" fill="{colors[j % len(colors)]}" opacity="0.86"/>')
    for j, port in enumerate(ports):
        ly = 78 + j * 24
        lines.append(f'<rect x="875" y="{ly - 11}" width="18" height="12" fill="{colors[j % len(colors)]}" opacity="0.86"/>')
        lines.append(f'<text x="900" y="{ly}" font-family="Arial" font-size="12" fill="#111827">{port}</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def svg_decision_matrix(path: Path, title: str, s_rows: list[dict[str, object]], td_rows: list[dict[str, object]]) -> None:
    """Summarize whether each variant is useful, mixed, or unusable."""
    path.parent.mkdir(parents=True, exist_ok=True)
    variants = [
        "q5_local_shield_mesh",
        "q5_guard_via_fence",
        "q5_local_shield_can",
        "q5_mesh_plus_fence",
        "q5_internal_absorber_sheet",
        "q5_internal_grounded_baffle",
    ]
    width, height = 1080, 360
    left, top = 28, 68
    col_w = 164
    rows = [
        ("频域max|S|", "frequency"),
        ("时域逻辑风险", "time"),
        ("报告采用结论", "decision"),
    ]
    s_by = {(str(r["case"]), str(r["port_label"])): r for r in s_rows}
    td_by = {(str(r["case"]), str(r["port_label"])): r for r in td_rows}

    def cell_text(variant: str, kind: str) -> tuple[str, str]:
        if variant == "q5_local_shield_can":
            return "结果缺失", "#e5e7eb"
        key_ports = ["I2C_SDA", "I2C_SCL", "SPI_MOSI", "SPI_SCK"]
        if kind == "frequency":
            changes = [float(s_by[(variant, p)]["change_percent"]) for p in key_ports if (variant, p) in s_by]
            if changes and all(v < 0 for v in changes):
                return "整体下降", "#5f8f7b"
            if changes and any(v > 0 for v in changes):
                return "存在抬高", "#d8b26e"
            return "待确认", "#e5e7eb"
        if kind == "time":
            risks = [float(td_by[(variant, p)]["risk_ratio"]) for p in key_ports if (variant, p) in td_by]
            if risks and all(v < 1 for v in risks):
                return "均未越阈", "#5f8f7b"
            if risks and any(v >= 1 for v in risks):
                return "存在越阈", "#b91c1c"
            return "待确认", "#e5e7eb"
        if variant == "q5_mesh_plus_fence":
            return "优先推荐", "#49796b"
        if variant in {"q5_internal_absorber_sheet", "q5_internal_grounded_baffle"}:
            return "备选验证", "#6f86a6"
        if variant == "q5_guard_via_fence":
            return "局部有效", "#d8b26e"
        return "不推荐单用", "#b91c1c"

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="30" font-family="Arial" font-size="20" fill="#111827">{title}</text>',
        '<text x="28" y="52" font-family="Arial" font-size="12" fill="#4b5563">该图把频域、时域和最终采用口径放在同一张图中，避免只凭单一指标下结论。</text>',
    ]
    for j, variant in enumerate(variants):
        x = left + 150 + j * col_w
        lines.append(f'<text x="{x + col_w / 2:.1f}" y="{top - 8}" text-anchor="middle" font-family="Arial" font-size="11" fill="#374151">{VARIANT_TITLES[variant]}</text>')
    for i, (label, kind) in enumerate(rows):
        y = top + i * 72
        lines.append(f'<text x="{left}" y="{y + 40}" font-family="Arial" font-size="13" fill="#111827">{label}</text>')
        for j, variant in enumerate(variants):
            x = left + 150 + j * col_w
            text, fill = cell_text(variant, kind)
            text_color = "white" if fill in {"#b91c1c", "#49796b"} else "#111827"
            lines.append(f'<rect x="{x}" y="{y}" width="{col_w - 8}" height="48" rx="4" fill="{fill}" opacity="0.92"/>')
            lines.append(f'<text x="{x + (col_w - 8) / 2:.1f}" y="{y + 30}" text-anchor="middle" font-family="Arial" font-size="13" fill="{text_color}">{text}</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def svg_metric_change_matrix(path: Path, title: str, rows: list[dict[str, object]], variants: list[str], port: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    metrics = [
        ("max abs(S)", "change_percent"),
        ("1MHz abs(S)", "change_1mhz_percent"),
        ("1-5MHz mean", "change_1_to_5mhz_percent"),
        ("lightning weighted", "change_lightning_weighted_percent"),
    ]
    width, height = 1050, 430
    left, top = 230, 72
    cell_w, cell_h = 150, 42
    by_case = {str(row["case"]): row for row in rows if row["port_label"] == port}

    def color(value: float | None) -> str:
        if value is None or math.isnan(value):
            return "#e5e7eb"
        if value < -80:
            return "#49796b"
        if value < 0:
            return "#7da494"
        if value < 100:
            return "#d8b26e"
        return "#b91c1c"

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="28" y="30" font-family="Arial" font-size="20" fill="#111827">{title}</text>',
        f'<text x="28" y="52" font-family="Arial" font-size="12" fill="#4b5563">端口：{port}。绿色表示下降，红色表示上升；雷电加权指标更接近后续时域卷积。</text>',
    ]
    for j, (label, _key) in enumerate(metrics):
        x = left + j * cell_w + cell_w / 2
        lines.append(f'<text x="{x:.1f}" y="{top - 12}" text-anchor="middle" font-family="Arial" font-size="12" fill="#374151">{label}</text>')
    for i, variant in enumerate(variants):
        y = top + i * cell_h
        lines.append(f'<text x="28" y="{y + 26}" font-family="Arial" font-size="12" fill="#374151">{VARIANT_TITLES.get(variant, variant)}</text>')
        row = by_case.get(variant)
        for j, (_label, key) in enumerate(metrics):
            x = left + j * cell_w
            value = float(row[key]) if row and row.get(key) is not None else math.nan
            label = "-" if math.isnan(value) else f"{value:.1f}%"
            fill = color(value if not math.isnan(value) else None)
            text_color = "white" if fill in {"#49796b", "#b91c1c"} else "#111827"
            lines.append(f'<rect x="{x}" y="{y}" width="{cell_w - 4}" height="{cell_h - 4}" rx="3" fill="{fill}" opacity="0.9"/>')
            lines.append(f'<text x="{x + cell_w / 2:.1f}" y="{y + 25}" text-anchor="middle" font-family="Arial" font-size="12" fill="{text_color}">{label}</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def svg_low_frequency_s_overlay(path: Path, title: str, port_number: str, port_label: str, cases: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width, height = 1080, 470
    left, top, plot_w, plot_h = 76, 54, 800, 335
    colors = {
        "front_vent": "#111827",
        "q5_mesh_plus_fence": "#49796b",
        "q5_internal_absorber_sheet": "#8c7aa9",
        "q5_internal_grounded_baffle": "#b08a5a",
        "q5_guard_via_fence": "#6f86a6",
    }
    series: list[tuple[str, list[float], list[float], str]] = []
    for case in cases:
        result_dir = BASE_RESULT_DIR if case == "front_vent" else Q5_RESULT_DIR
        transfer = read_transfer_from(result_dir, case, port_number, port_label)
        xs = [freq / 1e6 for freq, _value in transfer if 1e6 <= freq <= 10e6]
        ys = [abs(value) for freq, value in transfer if 1e6 <= freq <= 10e6]
        if xs and ys:
            series.append((VARIANT_TITLES.get(case, case), xs, ys, colors.get(case, "#374151")))
    all_y = [value for _name, _xs, ys, _color in series for value in ys]
    ymin = 0.0
    ymax = max(all_y) * 1.08 if all_y else 1.0

    def sx(x: float) -> float:
        return left + (x - 1.0) / 9.0 * plot_w

    def sy(y: float) -> float:
        return top + plot_h - (y - ymin) / (ymax - ymin) * plot_h if ymax > ymin else top + plot_h / 2

    def path_for(xs: list[float], ys: list[float]) -> str:
        points = [f"M {sx(xs[0]):.2f} {sy(ys[0]):.2f}"]
        points.extend(f"L {sx(x):.2f} {sy(y):.2f}" for x, y in zip(xs[1:], ys[1:]))
        return " ".join(points)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="28" font-family="Arial" font-size="20" fill="#111827">{title}</text>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#374151"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#374151"/>',
        f'<text x="{left + plot_w / 2 - 32}" y="430" font-family="Arial" font-size="13" fill="#374151">frequency/MHz</text>',
        f'<text x="18" y="{top + 30}" font-family="Arial" font-size="13" fill="#374151">abs(S)</text>',
    ]
    for i in range(1, 11):
        x = sx(float(i))
        lines.append(f'<line x1="{x:.2f}" y1="{top + plot_h}" x2="{x:.2f}" y2="{top + plot_h + 4}" stroke="#374151"/>')
        if i in {1, 5, 10}:
            lines.append(f'<text x="{x:.2f}" y="{top + plot_h + 20}" text-anchor="middle" font-family="Arial" font-size="11" fill="#374151">{i}</text>')
    for index, (name, xs, ys, color) in enumerate(series):
        lines.append(f'<path d="{path_for(xs, ys)}" fill="none" stroke="{color}" stroke-width="1.8"/>')
        ly = 74 + index * 24
        lines.append(f'<line x1="900" y1="{ly}" x2="930" y2="{ly}" stroke="{color}" stroke-width="2"/>')
        lines.append(f'<text x="938" y="{ly + 4}" font-family="Arial" font-size="12" fill="#111827">{name}</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def svg_single_variant_all_port_risk(path: Path, title: str, rows: list[dict[str, object]], variant: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    selected = [row for row in rows if row["case"] == variant]
    selected.sort(key=lambda row: float(row["risk_ratio"]), reverse=True)
    width = 1060
    row_h = 30
    height = 72 + row_h * len(selected) + 36
    vmax = max(float(row["risk_ratio"]) for row in selected) if selected else 1.0
    vmax = max(vmax, 1.0)
    x0, bar_w = 250, 620
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="28" y="30" font-family="Arial" font-size="20" fill="#111827">{title}</text>',
        '<text x="28" y="52" font-family="Arial" font-size="12" fill="#4b5563">风险比均小于1表示该组合方案没有在其它端口引入新的逻辑越阈。</text>',
    ]
    for idx, row in enumerate(selected):
        y = 72 + idx * row_h
        risk = float(row["risk_ratio"])
        width_px = bar_w * risk / vmax
        fill = "#b91c1c" if risk >= 1 else "#5f8f7b"
        lines.append(f'<text x="28" y="{y + 16}" font-family="Arial" font-size="12" fill="#374151">{row["port_label"]}</text>')
        lines.append(f'<rect x="{x0}" y="{y}" width="{width_px:.2f}" height="16" fill="{fill}" opacity="0.86"/>')
        lines.append(f'<text x="{x0 + bar_w + 14}" y="{y + 13}" font-family="Arial" font-size="12" fill="#111827">{risk:.3g}</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def svg_waveform_overlay(path: Path, title: str, series: list[tuple[str, list[float], list[float], str]], threshold: float | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width, height = 1040, 460
    left, top, plot_w, plot_h = 72, 48, 820, 330
    all_x = [x for _name, xs, _ys, _color in series for x in xs]
    all_y = [y for _name, _xs, ys, _color in series for y in ys]
    if threshold is not None:
        all_y.extend([threshold, -threshold])
    xmin, xmax = min(all_x), max(all_x)
    ymin, ymax = min(all_y), max(all_y)
    pad = max((ymax - ymin) * 0.08, 0.05)
    ymin -= pad
    ymax += pad

    def sx(x: float) -> float:
        return left + (x - xmin) / (xmax - xmin) * plot_w if xmax != xmin else left

    def sy(y: float) -> float:
        return top + (ymax - y) / (ymax - ymin) * plot_h if ymax != ymin else top + plot_h / 2

    def line_path(xs: list[float], ys: list[float]) -> str:
        points = [f"M {sx(xs[0]):.2f} {sy(ys[0]):.2f}"]
        points.extend(f"L {sx(x):.2f} {sy(y):.2f}" for x, y in zip(xs[1:], ys[1:]))
        return " ".join(points)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="28" font-family="Arial" font-size="19" fill="#111827">{title}</text>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#374151"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#374151"/>',
        f'<text x="{left + plot_w / 2 - 20}" y="430" font-family="Arial" font-size="13" fill="#374151">time/us</text>',
    ]
    if threshold is not None:
        for value in [threshold, -threshold]:
            y = sy(value)
            lines.append(f'<line x1="{left}" y1="{y:.2f}" x2="{left + plot_w}" y2="{y:.2f}" stroke="#9f6b63" stroke-dasharray="5 5" stroke-width="1"/>')
    for index, (name, xs, ys, color) in enumerate(series):
        lines.append(f'<path d="{line_path(xs, ys)}" fill="none" stroke="{color}" stroke-width="1.55"/>')
        ly = 64 + index * 22
        lines.append(f'<line x1="910" y1="{ly}" x2="938" y2="{ly}" stroke="{color}" stroke-width="2"/>')
        lines.append(f'<text x="945" y="{ly + 4}" font-family="Arial" font-size="12" fill="#111827">{name}</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_s_comparison(baseline_rows: list[dict[str, str]], q5_rows: list[dict[str, str]]) -> list[dict[str, object]]:
    baseline = {row["port_label"]: row for row in baseline_rows if row["case"] == "front_vent" and row["status"] == "solved"}
    out: list[dict[str, object]] = []
    for row in q5_rows:
        label = row["port_label"]
        base_row = baseline.get(label)
        base_s = float(base_row["max_abs_s"]) if base_row else math.nan
        base_1mhz = float(base_row.get("abs_s_at_1mhz", "nan")) if base_row else math.nan
        base_1_5 = float(base_row.get("mean_abs_s_1_to_5mhz", "nan")) if base_row else math.nan
        base_weighted = float(base_row.get("lightning_weighted_abs_s_solved_band", "nan")) if base_row else math.nan
        if row["status"] == "solved":
            new_s = float(row["max_abs_s"])
            change = (new_s / base_s - 1.0) * 100.0 if base_s else math.nan
            transfer = read_transfer_from(Q5_RESULT_DIR, row["case"], row["port_number"], row["port_label"])
            metrics = transfer_frequency_metrics(transfer)
        else:
            new_s = math.nan
            change = math.nan
            metrics = {"abs_s_at_1mhz": math.nan, "mean_abs_s_1_to_5mhz": math.nan, "lightning_weighted_abs_s": math.nan}
        out.append(
            {
                "case": row["case"],
                "variant_title": VARIANT_TITLES.get(row["case"], row["case"]),
                "port_number": row["port_number"],
                "port_label": label,
                "status": row["status"],
                "baseline_max_abs_s": base_s,
                "q5_max_abs_s": new_s,
                "change_percent": change,
                "baseline_abs_s_at_1mhz": base_1mhz,
                "q5_abs_s_at_1mhz": metrics["abs_s_at_1mhz"],
                "change_1mhz_percent": percent_change(metrics["abs_s_at_1mhz"], base_1mhz),
                "baseline_mean_abs_s_1_to_5mhz": base_1_5,
                "q5_mean_abs_s_1_to_5mhz": metrics["mean_abs_s_1_to_5mhz"],
                "change_1_to_5mhz_percent": percent_change(metrics["mean_abs_s_1_to_5mhz"], base_1_5),
                "baseline_lightning_weighted_abs_s": base_weighted,
                "q5_lightning_weighted_abs_s": metrics["lightning_weighted_abs_s"],
                "change_lightning_weighted_percent": percent_change(metrics["lightning_weighted_abs_s"], base_weighted),
                "error": row.get("error", ""),
            }
        )
    return out


def percent_change(new_value: float, old_value: float) -> float:
    if math.isnan(new_value) or math.isnan(old_value) or old_value == 0:
        return math.nan
    return (new_value / old_value - 1.0) * 100.0


def lightning_spectrum_weight(freq_hz: float) -> float:
    params = conv.load_lightning_params()
    omega = 2.0 * math.pi * freq_hz
    alpha = params["alpha"]
    beta = params["beta"]
    coefficient = params["coefficient_a"] * conv.SOURCE_IMPEDANCE_OHM
    h = coefficient * (1.0 / complex(alpha, omega) - 1.0 / complex(beta, omega))
    return abs(h)


def transfer_frequency_metrics(transfer: list[tuple[float, complex]]) -> dict[str, float]:
    if not transfer:
        return {"abs_s_at_1mhz": math.nan, "mean_abs_s_1_to_5mhz": math.nan, "lightning_weighted_abs_s": math.nan}
    abs_1mhz = abs(conv.interpolate_transfer(transfer, 1e6))
    low = [abs(value) for freq, value in transfer if 1e6 <= freq <= 5e6]
    mean_1_5 = sum(low) / len(low) if low else math.nan
    weighted_sum = 0.0
    weight_sum = 0.0
    for freq, value in transfer:
        weight = lightning_spectrum_weight(freq)
        weighted_sum += abs(value) * weight
        weight_sum += weight
    weighted = weighted_sum / weight_sum if weight_sum else math.nan
    return {"abs_s_at_1mhz": abs_1mhz, "mean_abs_s_1_to_5mhz": mean_1_5, "lightning_weighted_abs_s": weighted}


def make_time_domain(q5_rows: list[dict[str, str]]) -> list[dict[str, object]]:
    params = conv.load_lightning_params()
    times = [idx * conv.DT_SECONDS for idx in range(conv.N_SAMPLES)]
    current = [conv.lightning_current(t, params["coefficient_a"], params["alpha"], params["beta"]) for t in times]
    source_v = [i * conv.SOURCE_IMPEDANCE_OHM for i in current]
    WAVEFORM_DIR.mkdir(parents=True, exist_ok=True)
    out: list[dict[str, object]] = []
    for row in q5_rows:
        if row["status"] != "solved":
            continue
        transfer = read_transfer_from(Q5_RESULT_DIR, row["case"], row["port_number"], row["port_label"])
        response = conv.apply_transfer(source_v, transfer, conv.DT_SECONDS)
        polarity = conv.ERROR_POLARITY.get(row["port_label"], "positive")
        peak_error = conv.directional_peak(response, polarity)
        peak_abs = max(abs(v) for v in response)
        positive_peak = max(response)
        negative_peak = min(response)
        threshold = float(row["source_voltage_for_threshold_v"]) * float(row["max_abs_s"])
        duration = conv.crossing_duration(times, response, threshold, polarity)
        waveform = WAVEFORM_DIR / f"{row['case']}_S{row['port_number']}_17_{row['port_label']}_lightning.csv"
        conv.write_waveform(waveform, times, source_v, response)
        out.append(
            {
                "case": row["case"],
                "variant_title": VARIANT_TITLES.get(row["case"], row["case"]),
                "port_number": row["port_number"],
                "port_label": row["port_label"],
                "error_polarity": polarity,
                "threshold_margin_v": threshold,
                "error_direction_peak_v": peak_error,
                "peak_abs_response_v": peak_abs,
                "positive_peak_v": positive_peak,
                "negative_peak_v": negative_peak,
                "risk_ratio": peak_error / threshold if threshold else math.inf,
                "crossing_duration_s": duration,
                "waveform_csv": str(waveform.relative_to(ROOT)),
            }
        )
    return out


def baseline_time_domain_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    with (BASE_RESULT_DIR / "lightning_time_domain_summary.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["case"] != "front_vent":
                continue
            rows.append(
                {
                    "case": "front_vent",
                    "variant_title": VARIANT_TITLES["front_vent"],
                    "port_number": row["port_number"],
                    "port_label": row["port_label"],
                    "error_polarity": row["error_polarity"],
                    "threshold_margin_v": float(row["threshold_margin_v"]),
                    "error_direction_peak_v": float(row["error_direction_peak_v"]),
                    "peak_abs_response_v": float(row["peak_abs_response_v"]),
                    "positive_peak_v": float(row["positive_peak_v"]),
                    "negative_peak_v": float(row["negative_peak_v"]),
                    "risk_ratio": float(row["risk_ratio"]),
                    "crossing_duration_s": float(row["crossing_duration_s"]),
                    "waveform_csv": row["waveform_csv"],
                }
            )
    return rows


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(lines)


def write_protection_measure_schematics() -> None:
    """Write simple, report-ready schematics for each Q5 protection measure."""
    out_dir = FIG_DIR / "schematics"
    out_dir.mkdir(parents=True, exist_ok=True)

    def base_svg(title: str, subtitle: str, body: list[str], note: str, filename: str) -> None:
        width, height = 900, 520
        lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            '<rect width="100%" height="100%" fill="#fbfaf7"/>',
            f'<text x="36" y="38" font-family="Arial" font-size="22" font-weight="bold" fill="#24312f">{title}</text>',
            f'<text x="36" y="62" font-family="Arial" font-size="13" fill="#5a6764">{subtitle}</text>',
            '<rect x="84" y="104" width="640" height="300" rx="8" fill="#dfe5dd" stroke="#9aa79d" stroke-width="2"/>',
            '<rect x="106" y="126" width="596" height="256" rx="4" fill="#eef1ec" stroke="#b3beb5" stroke-width="1.5"/>',
            '<text x="118" y="154" font-family="Arial" font-size="13" fill="#4b5563">PCB top view</text>',
            '<rect x="160" y="242" width="170" height="26" rx="4" fill="#9bb7ad" stroke="#5c766e"/>',
            '<text x="184" y="260" font-family="Arial" font-size="12" fill="#1f2937">I2C SDA/SCL</text>',
            '<rect x="390" y="202" width="190" height="26" rx="4" fill="#a9b7c8" stroke="#64758c"/>',
            '<text x="442" y="220" font-family="Arial" font-size="12" fill="#1f2937">SPI lines</text>',
            '<rect x="602" y="286" width="74" height="42" rx="4" fill="#c8b99b" stroke="#8d7d5e"/>',
            '<text x="616" y="311" font-family="Arial" font-size="11" fill="#1f2937">3V3</text>',
            '<path d="M84 92 L724 92" stroke="#9f7f5f" stroke-width="4"/>',
            '<text x="330" y="88" font-family="Arial" font-size="12" fill="#6b5b4a">front-side incident path</text>',
            *body,
            '<rect x="748" y="112" width="112" height="268" rx="6" fill="#f3efe6" stroke="#c9bda8"/>',
            '<text x="764" y="140" font-family="Arial" font-size="13" font-weight="bold" fill="#374151">图中含义</text>',
            f'<text x="764" y="170" font-family="Arial" font-size="12" fill="#4b5563">{note}</text>',
            '<text x="36" y="456" font-family="Arial" font-size="12" fill="#6b7280">示意图仅标出本轮CST中改变的防护结构，不代表真实PCB完整布局。</text>',
            "</svg>",
        ]
        (out_dir / filename).write_text("\n".join(lines) + "\n", encoding="utf-8")

    via_marks = []
    for x in [150, 190, 230, 270, 310, 380, 420, 460, 500, 540, 580]:
        via_marks.append(f'<circle cx="{x}" cy="286" r="6" fill="#6f8f8a" stroke="#37524c"/>')
        via_marks.append(f'<circle cx="{x}" cy="184" r="6" fill="#6f8f8a" stroke="#37524c"/>')

    mesh = []
    for y in [180, 208, 236, 264, 292]:
        mesh.append(f'<line x1="132" y1="{y}" x2="602" y2="{y}" stroke="#7f917f" stroke-width="5" opacity="0.9"/>')
    for x in [132, 190, 248, 306, 364, 422, 480, 538, 602]:
        mesh.append(f'<line x1="{x}" y1="176" x2="{x}" y2="296" stroke="#7f917f" stroke-width="5" opacity="0.9"/>')
    mesh += [
        '<circle cx="132" cy="176" r="7" fill="#51685f"/>',
        '<circle cx="602" cy="176" r="7" fill="#51685f"/>',
        '<circle cx="132" cy="296" r="7" fill="#51685f"/>',
        '<circle cx="602" cy="296" r="7" fill="#51685f"/>',
        '<text x="274" y="326" font-family="Arial" font-size="12" fill="#374151">grounded copper mesh above I2C/SPI area</text>',
    ]
    base_svg(
        "局部接地屏蔽网",
        "在I2C/SPI敏感区上方加入接地铜网格和接地柱",
        mesh,
        "局部网格",
        "q5_schematic_local_shield_mesh.svg",
    )

    guard = [
        '<path d="M140 228 L350 228" stroke="#607d72" stroke-width="7" stroke-linecap="round"/>',
        '<path d="M140 282 L350 282" stroke="#607d72" stroke-width="7" stroke-linecap="round"/>',
        '<path d="M370 188 L606 188" stroke="#607d72" stroke-width="7" stroke-linecap="round"/>',
        '<path d="M370 246 L606 246" stroke="#607d72" stroke-width="7" stroke-linecap="round"/>',
        *via_marks,
        '<text x="214" y="326" font-family="Arial" font-size="12" fill="#374151">ground guard traces and via fence beside signal routes</text>',
    ]
    base_svg(
        "接地护线和过孔围栏",
        "在I2C/SPI走线两侧加入接地护线和接地柱",
        guard,
        "低阻抗回流",
        "q5_schematic_guard_via_fence.svg",
    )

    shield_can = [
        '<rect x="128" y="170" width="500" height="150" rx="10" fill="#d0d4cf" stroke="#6d7771" stroke-width="3" opacity="0.9"/>',
        '<line x1="128" y1="170" x2="170" y2="136" stroke="#6d7771" stroke-width="3"/>',
        '<line x1="628" y1="170" x2="670" y2="136" stroke="#6d7771" stroke-width="3"/>',
        '<line x1="170" y1="136" x2="670" y2="136" stroke="#6d7771" stroke-width="3"/>',
        '<text x="272" y="342" font-family="Arial" font-size="12" fill="#374151">local shield can over the sensitive zone</text>',
        '<text x="244" y="362" font-family="Arial" font-size="12" fill="#9f6b63">result missing: not used as proof of effectiveness</text>',
    ]
    base_svg(
        "局部接地屏蔽罩",
        "在敏感区上方建立局部金属罩；本轮结果缺失，只保留为失败记录",
        shield_can,
        "结果缺失",
        "q5_schematic_local_shield_can.svg",
    )

    combo = mesh + guard + [
        '<text x="214" y="356" font-family="Arial" font-size="12" fill="#374151">mesh plus guard/via fence: shielding and return path work together</text>'
    ]
    base_svg(
        "屏蔽网+过孔围栏组合",
        "上方屏蔽网、两侧护线和过孔围栏同时加入",
        combo,
        "组合回流",
        "q5_schematic_mesh_plus_fence.svg",
    )

    absorber = [
        '<rect x="112" y="112" width="34" height="270" rx="6" fill="#8f7f9f" opacity="0.58" stroke="#675b76" stroke-width="2"/>',
        '<rect x="146" y="198" width="92" height="124" rx="6" fill="#8f7f9f" opacity="0.38" stroke="#675b76" stroke-width="2"/>',
        '<path d="M92 145 C128 154 142 172 156 196" fill="none" stroke="#9f7f5f" stroke-width="3" stroke-dasharray="7 6"/>',
        '<path d="M92 235 C130 240 146 252 166 276" fill="none" stroke="#9f7f5f" stroke-width="3" stroke-dasharray="7 6"/>',
        '<text x="254" y="326" font-family="Arial" font-size="12" fill="#374151">lossy sheet between front opening path and PCB sensitive area</text>',
    ]
    base_svg(
        "机箱内部损耗吸收片",
        "在PCB前方加入高损耗介质片，吸收进入机箱后的部分瞬态能量",
        absorber,
        "损耗吸收",
        "q5_schematic_internal_absorber_sheet.svg",
    )

    baffle = [
        '<rect x="132" y="130" width="16" height="238" rx="2" fill="#b79f7b" stroke="#6b5b43" stroke-width="2"/>',
        '<line x1="132" y1="130" x2="102" y2="106" stroke="#6b5b43" stroke-width="4"/>',
        '<line x1="148" y1="368" x2="104" y2="394" stroke="#6b5b43" stroke-width="4"/>',
        '<circle cx="128" cy="164" r="7" fill="#6f8f8a" stroke="#37524c"/>',
        '<circle cx="128" cy="222" r="7" fill="#6f8f8a" stroke="#37524c"/>',
        '<circle cx="128" cy="280" r="7" fill="#6f8f8a" stroke="#37524c"/>',
        '<circle cx="128" cy="338" r="7" fill="#6f8f8a" stroke="#37524c"/>',
        '<text x="218" y="326" font-family="Arial" font-size="12" fill="#374151">grounded baffle blocks direct front-side coupling path</text>',
    ]
    base_svg(
        "机箱内部接地挡板",
        "在PCB敏感区前方加入接地铜挡板和搭接柱",
        baffle,
        "接地隔离",
        "q5_schematic_internal_grounded_baffle.svg",
    )

    device = [
        '<rect x="98" y="214" width="92" height="82" rx="6" fill="#c8b99b" stroke="#8d7d5e"/>',
        '<text x="118" y="246" font-family="Arial" font-size="12" fill="#1f2937">connector</text>',
        '<rect x="234" y="214" width="72" height="82" rx="6" fill="#9bb7ad" stroke="#5c766e"/>',
        '<text x="256" y="246" font-family="Arial" font-size="12" fill="#1f2937">TVS</text>',
        '<path d="M190 255 L234 255" stroke="#374151" stroke-width="4"/>',
        '<path d="M306 255 L370 255" stroke="#374151" stroke-width="4"/>',
        '<rect x="370" y="236" width="58" height="38" rx="3" fill="#d7c7a7" stroke="#8d7d5e"/>',
        '<text x="384" y="260" font-family="Arial" font-size="12" fill="#1f2937">R/FB</text>',
        '<path d="M428 255 L520 255" stroke="#374151" stroke-width="4"/>',
        '<path d="M270 296 L270 340" stroke="#5c766e" stroke-width="4"/>',
        '<path d="M245 340 L295 340" stroke="#5c766e" stroke-width="4"/>',
        '<text x="220" y="368" font-family="Arial" font-size="12" fill="#374151">device-level clamp/filter path, to be verified in DS/SPICE</text>',
    ]
    base_svg(
        "TVS/RC/磁珠/滤波连接器",
        "靠近接口布置钳位、串联阻尼或滤波连接器；不写成已完成CST结论",
        device,
        "后续场路",
        "q5_schematic_device_level_filtering.svg",
    )


def write_report(s_rows: list[dict[str, object]], td_rows: list[dict[str, object]]) -> None:
    key_s = [r for r in s_rows if r["port_label"] in KEY_PORTS and r["status"] == "solved"]
    key_td = [r for r in td_rows if r["port_label"] in ["I2C_SDA", "SPI_MOSI", "I2C_SCL", "SPI_SCK"]]
    s_table = [
        [
            r["variant_title"],
            r["port_label"],
            r["status"],
            fmt(float(r["baseline_max_abs_s"])),
            fmt(float(r["q5_max_abs_s"])),
            fmt(float(r["change_percent"])) + "%",
        ]
        for r in key_s
    ]
    metric_focus = [
        r for r in s_rows
        if r["port_label"] in ["I2C_SDA", "SPI_MOSI"]
        and r["case"] in [
            "q5_local_shield_mesh",
            "q5_guard_via_fence",
            "q5_mesh_plus_fence",
            "q5_internal_absorber_sheet",
            "q5_internal_grounded_baffle",
        ]
    ]
    metric_table = [
        [
            r["variant_title"],
            r["port_label"],
            fmt(float(r["change_percent"])) + "%",
            fmt(float(r["change_1mhz_percent"])) + "%",
            fmt(float(r["change_1_to_5mhz_percent"])) + "%",
            fmt(float(r["change_lightning_weighted_percent"])) + "%",
        ]
        for r in metric_focus
    ]
    td_table = [
        [
            r["variant_title"],
            r["port_label"],
            fmt(float(r["error_direction_peak_v"])),
            fmt(float(r["threshold_margin_v"])),
            fmt(float(r["risk_ratio"])),
            fmt(float(r["crossing_duration_s"]) * 1e6),
        ]
        for r in sorted(key_td, key=lambda x: (x["variant_title"], x["port_label"]))
    ]
    variant_table = [
        ["局部接地屏蔽网", "PCB内部局部防护网", "在I2C/SPI敏感区上方加入接地铜网格和接地柱", "真实CST已求解", "单独使用反而增强耦合，不推荐单用"],
        ["接地护线和过孔围栏", "PCB回流路径控制", "在I2C/SPI走线两侧加入接地护线和接地柱", "真实CST已求解", "改善I2C，但SPI_MOSI越阈，只能局部参考"],
        ["局部接地屏蔽罩", "局部金属屏蔽", "在敏感区上方建立局部屏蔽罩结构", "结果缺失", "不能用于有效性结论"],
        ["屏蔽网+过孔围栏组合", "局部屏蔽与回流协同", "上方屏蔽网、两侧护线和过孔围栏同时加入", "真实CST已求解", "频域和时域均表现最好，优先推荐"],
        ["机箱内部损耗吸收片", "内部损耗吸收", "在PCB前方加入损耗介质片吸收进入机箱后的瞬态能量", "真实CST已求解", "时域有效，频域高频峰值需继续关注"],
        ["机箱内部接地挡板", "内部接地隔离", "在PCB敏感区前方加入接地铜挡板和搭接柱", "真实CST已求解", "时域有效，可作为备选结构"],
        ["TVS/RC/滤波连接器", "器件和接口级防护", "靠近接口布置钳位、串联阻尼或滤波连接器", "未纳入本轮CST三维结论", "作为后续Design Studio或SPICE验证建议"],
    ]
    geometry_table = [
        ["覆盖区域", "x=-4到73mm，y=22到39mm", "I2C走廊x=46到67mm；SPI走廊x=-3到47mm", "同时采用屏蔽网和护线/围栏两组区域", "x=82到84mm主片，局部x=80到84mm", "x=82到82.25mm，y=18到44mm"],
        ["线宽/厚度", "网格铜条宽0.45mm，厚0.12mm", "护线宽0.55mm，铜厚沿用板顶铜厚", "网格0.45mm+护线0.55mm", "主片厚2mm，I2C/SPI局部加厚到4mm", "铜挡板厚0.25mm"],
        ["间距/布置", "横向条y=22、26、30、34、39mm；纵向条x=-4、8、20、32、44、56、73mm", "I2C过孔x=46/52/58/64/67mm，SPI过孔x=-3/7/17/27/37/47mm", "两套布置叠加", "主片y=-48到48mm，z=2到66mm；局部片y=20到42mm，z=0到24mm", "挡板y方向覆盖18到44mm，z=-cu到54mm"],
        ["接地连接", "5个接地柱，方柱半宽0.45mm，连接到底层地", "22个接地柱，方柱半宽0.28mm，连接到底层地", "屏蔽网接地柱+围栏接地柱同时存在", "损耗介质，不直接接地", "5个接地柱，方柱半宽0.45mm，并有底部/顶部搭接带"],
        ["材料参数", "铜", "铜", "铜", "损耗介质，εr=18，tanδ=0.65，电导率参数0.15", "铜"],
    ]
    decision_table = [
        ["优先推荐", "屏蔽网+过孔围栏组合", "I2C和SPI关键端口max|S|均下降，时域风险均低于阈值", "可作为第五问主防护结论"],
        ["备选方案", "机箱内部损耗吸收片", "时域风险明显下降，但max|S|高频峰值不一定下降", "适合继续调材料参数和位置"],
        ["备选方案", "机箱内部接地挡板", "时域风险低于阈值，结构实现相对直接", "适合和组合屏蔽继续联合验证"],
        ["局部有效", "接地护线和过孔围栏", "I2C_SDA改善明显，但SPI_MOSI出现越阈", "不能直接作为最终方案"],
        ["反例", "局部接地屏蔽网", "I2C/SPI风险显著恶化", "说明孤立局部金属结构可能增强耦合"],
        ["后续验证", "TVS、RC、磁珠、滤波连接器", "文献支持充分，但需要场路联合瞬态求解", "本报告只写成建议，不写成已验证结论"],
    ]
    waveform_class_table = [
        ["明显恶化型", "局部接地屏蔽网", "20.25", "1.54", "不可单用"],
        ["局部改善型", "接地护线和过孔围栏", "0.249", "1.70", "不可直接作为最终方案"],
        ["整体改善型", "机箱内部损耗吸收片", "0.144", "0.243", "可作为备选"],
        ["整体改善型", "机箱内部接地挡板", "0.0588", "0.441", "可作为备选"],
        ["整体改善型", "屏蔽网+过孔围栏组合", "0.000113", "0.0000653", "优先推荐"],
    ]
    spi_equalization_table = [
        ["第四问无防护基准", "3.84e-7", "5.05e-7", "4.03e-7", "5.45e-7", "端口差异明显"],
        ["局部接地屏蔽网", "6.08e-6", "6.08e-6", "6.08e-6", "6.07e-6", "四端口几乎均化"],
        ["接地护线和过孔围栏", "2.54e-6", "2.53e-6", "2.52e-6", "2.51e-6", "四端口几乎均化"],
        ["机箱内部损耗吸收片", "8.40e-7", "8.46e-7", "8.50e-7", "8.54e-7", "四端口几乎均化"],
        ["机箱内部接地挡板", "5.83e-7", "5.96e-7", "6.10e-7", "6.25e-7", "四端口趋于均化"],
        ["屏蔽网+过孔围栏组合", "1.66e-8", "6.02e-9", "4.75e-9", "1.53e-8", "重新出现端口差异"],
    ]
    td_focus_rows = [
        r for r in td_rows if r["port_label"] in ["I2C_SDA", "SPI_MOSI"] and r["case"] in PLOT_VARIANTS
    ]
    td_focus_table = [
        [
            r["variant_title"],
            r["port_label"],
            fmt(float(r["error_direction_peak_v"])),
            fmt(float(r["risk_ratio"])),
            "越阈" if float(r["risk_ratio"]) >= 1 else "未越阈",
        ]
        for r in sorted(td_focus_rows, key=lambda x: (x["port_label"], float(x["risk_ratio"])), reverse=True)
    ]
    combo_all_ports = [r for r in td_rows if r["case"] == "q5_mesh_plus_fence"]
    combo_all_ports.sort(key=lambda x: float(x["risk_ratio"]), reverse=True)
    combo_all_port_table = [
        [
            r["port_label"],
            r["error_polarity"],
            fmt(float(r["error_direction_peak_v"])),
            fmt(float(r["risk_ratio"])),
            fmt(float(r["crossing_duration_s"]) * 1e6),
            "越阈" if float(r["risk_ratio"]) >= 1 else "未越阈",
        ]
        for r in combo_all_ports
    ]
    port_scheme_table = [
        ["I2C_SDA/SCL", "最高", "屏蔽网+过孔围栏组合；TVS留待场路验证", "开漏高闲置节点，风险来自负向拉低；组合方案已把I2C_SDA风险比从1.86降到1.13e-4"],
        ["SPI_MOSI", "高", "屏蔽网+过孔围栏组合", "第四问已接近阈值，单独护线会使其越阈，组合方案能同时压低I2C和SPI"],
        ["SPI_SCK/SPI_CS", "中", "组合屏蔽或内部接地挡板", "时钟和片选对边沿敏感，需避免防护结构引入新尖峰"],
        ["GPIO_TTL/CMOS", "低", "保持组合方案即可，器件端可加小电容或串联阻尼待验证", "当前组合方案风险比约1e-5量级，未出现新增越阈"],
        ["RESET_IN", "低", "内部接地挡板或组合屏蔽，必要时再加复位滤波", "复位线按负向拉低判据，组合方案下风险比约1.64e-6"],
        ["ENABLE/ACTUATOR", "中", "组合屏蔽，执行机构端建议后续加驱动级滤波验证", "控制链路误动作后果较重，虽然组合方案未越阈，仍应保留工程裕量"],
        ["BUS_RAW/BUS_PROTECTED", "中", "接口侧TVS/滤波连接器待Design Studio或SPICE验证", "CST结构方案未引入越阈，但器件级浪涌钳位需要电路模型验证"],
        ["POWER_3V3_BUS", "中", "内部吸收片、去耦和电源滤波待场路验证", "电源轨按绝对扰动判断，组合方案风险很低，但实际电源完整性依赖去耦网络"],
    ]
    generality_table = [
        ["屏蔽网+过孔围栏组合", "当前模型中有效；原则可推广", "局部屏蔽必须配合低阻抗回流，不能让金属结构悬浮或孤立工作", "当前网格尺寸、覆盖区域、过孔位置和风险比数值"],
        ["局部接地屏蔽网", "当前模型反例；不可直接推广为禁用规则", "孤立局部金属可能成为新的耦合体，屏蔽结构必须检查回流和接地质量", "不能推出所有屏蔽网都无效，也不能直接套用当前恶化百分比"],
        ["接地护线和过孔围栏", "原则可推广；本轮单独方案不推荐", "接地护线、过孔围栏和短回流路径是通用PCB EMC思路", "本轮布局会牺牲SPI_MOSI，具体几何不能直接用于其它板卡"],
        ["机箱内部损耗吸收片", "方向可参考；参数依赖强", "在机箱内部用损耗材料吸收部分瞬态能量的思路可迁移", "材料参数、厚度、安装位置和频段响应不能直接套用"],
        ["机箱内部接地挡板", "结构思路可推广；几何不可直接套用", "用接地隔离结构改变直接耦合路径是常见思路", "挡板高度、搭接位置、接地阻抗和机箱空间需要重新设计"],
        ["局部接地屏蔽罩", "当前仅为失败记录", "可作为后续屏蔽罩方案的建模方向", "本轮没有可用S参数，不能判断有效性，也不能推荐"],
        ["TVS/RC/磁珠/滤波连接器", "工程原则可推广；本轮未验证", "接口处钳位、阻尼和滤波是通用器件级防护思路", "必须进入Design Studio或SPICE，不能由当前三维线性CST结果直接证明"],
    ]
    missing = [r for r in s_rows if r["status"] != "solved"]
    missing_lines = [f"- {r['variant_title']} / {r['port_label']}：{r['status']}，{str(r['error'])[:160]}" for r in missing[:8]]
    if not missing_lines:
        missing_lines = ["- 无。"]

    report_text = (
        "\n".join(
            [
                "# 核心报告2：第五问CST真实防护对照",
                "",
                "## 5.1 问题分析",
                "",
                "第五问的任务不是重新判断雷电脉冲从哪个方向进入机箱。第三问已经说明正面front入射最强，第四问也已经在front点源端口17条件下得到无防护基准结果。因此，本问采用控制变量思路：外部源位置、端口17、机箱前面板开孔、PCB尺寸和16个观测端口都保持不变，只改变内部防护结构，然后重新在CST中求解。",
                "",
                "本版报告只把真实CST重建模、重求解、重新导出的S参数作为防护对照依据。此前Python等效后处理只能作为方案筛选，不能作为第五问结论。这里的有效性判断均来自cst_projects/protection_q5中新建的CST工程、对应History建模记录，以及results/protection_q5_cst导出的S参数和时域波形。",
                "",
                "第四问的无防护结果已经指出，I2C_SDA是主要越阈端口，SPI_MOSI接近阈值。因此第五问的防护目标很明确：第一，降低I2C_SDA的负向拉低幅值，使其回到逻辑阈值以下；第二，增加SPI_MOSI、SPI_SCK等同步通信线的安全余量；第三，解释为什么某些看似合理的防护结构反而可能增强耦合。",
                "",
                "因此，本问的结果展示不能只写“某个方案让S参数变小”。更完整的判断顺序应当是：先看防护结构是否真实进入CST模型并完成求解，再看端口17到PCB端口的频域耦合是否改变，最后把同一个雷电脉冲放进这个新的传递通道里，观察端口电压波形是否仍然越过逻辑阈值。只有频域和时域两条证据能互相解释，防护结论才比较可靠。",
                "",
                "本报告的语言也尽量延续第一份核心报告的写法：先说明我们为什么这样做，再说明实际求解过程中遇到了什么限制，然后把结果落到工程含义上。比如“风险比下降”本身不是结论，它真正表达的是端口错误方向峰值已经低于阈值余量，因此在当前源强下不容易被数字系统读成错误状态。",
                "",
                "我们的研究路径可以概括为：先根据文献确定防护方向，再在CST中逐个建模和求解，然后比较频域和时域两个维度的结果，最后把每个方案归入一个证据等级。在分析过程中，我们遇到三个意料之外的结果：孤立屏蔽网反而增强耦合，某些防护结构的频域幅值和时域波形互相矛盾，多个SPI端口在特定方案下耦合量级被拉平。这些意外不是旁枝，而是帮助我们理解防护结构真实物理行为的关键线索，也构成本报告最核心的分析发现。",
                "",
                "## 5.2 文献参考与防护思路",
                "",
                "防护方案不是凭空提出的。NASA关于EMI/EMC的资料强调，航天电子设备的电磁兼容问题需要从系统层面处理，不能只看单个器件耐压。我们据此把防护对象放在完整链路里讨论：外部源、机箱、内部场、PCB走线和数字端口共同决定最终风险。",
                "",
                "NASA航天器接地架构手册强调，接地、搭接和回流路径属于系统级设计问题，不能在最后随意补一块金属就认为完成屏蔽。这一点对本题很重要：局部屏蔽网、接地护线、过孔围栏如果没有形成可靠回流，可能成为新的耦合结构，而不是防护结构。",
                "",
                "TI的ESD布局资料强调，保护器件应靠近干扰入口，且到地路径要短而低阻抗。这个原则可支撑TVS、滤波连接器、接口入口防护等方案。不过TVS钳位是非线性电路行为，不能由本轮CST三维频域模型直接给出真实钳位结果，因此本报告不把TVS写成已完成的CST结论，只把它保留为后续Design Studio或SPICE场路联合验证方案。",
                "",
                "TI关于EMI降低和PCB屏蔽的资料还提到，接地过孔、屏蔽过孔、良好的电源滤波和局部屏蔽有助于降低PCB上的电磁耦合。Smiths Interconnect关于EMI/EMP滤波连接器的资料说明，工程上也常用滤波连接器、穿心电容和损耗材料抑制瞬态能量进入内部电路。结合这些资料，我们把第五问的真实CST实验收束为内部结构类措施：局部接地屏蔽网、接地护线/过孔围栏、组合屏蔽结构、内部损耗吸收片和内部接地挡板。它们都是可以在CST三维模型中真实建模的几何结构，不属于前面板开孔优化。",
                "",
                "这些文献给我们带来的不是某一个固定尺寸，而是防护设计的方向。NASA资料提醒我们要重视接地和回流；TI资料提醒我们保护结构必须靠近干扰路径并具有低阻抗接地；滤波连接器和EMP防护资料提醒我们可以通过损耗材料、滤波结构和接口级器件减少进入内部电路的瞬态能量。考虑到本轮必须在CST中真实建模和求解，我们先选择几何结构明确、可以直接加入三维模型的措施进行对照，把TVS、RC、磁珠和滤波连接器留给后续场路联合仿真。",
                "",
                md_table(["防护思路", "主要依据", "我们采用的方式", "当前结论口径"], [
                    ["系统级EMI/EMC防护", "NASA EMI/EMC资料", "仍然保留机箱、PCB、端口和逻辑阈值的完整链路", "作为总体分析框架"],
                    ["接地、搭接和回流路径", "NASA接地架构资料", "建立护线、过孔围栏和组合屏蔽结构", "进入真实CST对照"],
                    ["短接地路径和入口保护", "TI ESD布局资料", "不把孤立器件直接写成CST结论，保留为后续场路验证", "作为后续建议"],
                    ["PCB屏蔽和接地过孔", "TI EMI布局资料", "建立局部屏蔽网、接地柱、护线和围栏", "进入真实CST对照"],
                    ["滤波连接器、损耗材料和EMP抑制", "滤波连接器/EMP防护资料", "建立内部损耗吸收片，并保留滤波连接器建议", "吸收片进入CST，连接器留待后续验证"],
                ]),
                "",
                "## 5.3 CST防护建模方法",
                "",
                "所有防护实验都从第四问front_vent模型出发，保持端口17外部点源、机箱尺寸、前面板开孔、PCB板卡、端口编号和频率范围不变。我们这样做的原因是第四问已确认front_vent是主耦合入口——如果同时改变入射方向，就无法区分改善来自防护还是来自外部条件变化。因此，本问只改变内部防护结构。",
                "",
                "建模时我们给自己定了一条原则：能在CST三维模型中真实表达的结构，才进入本轮对照实验；只能通过器件非线性或集总电路表达的措施，不强行写成CST已经验证。这样做会让报告看起来没有把所有防护器件都“仿真完”，但它避免了把没有求解过的器件行为写成结果。对本题而言，真实和可复现比把方案写满更重要。",
                "",
                "局部接地屏蔽网模型是在I2C/SPI敏感区上方加入铜网格，并用接地柱连接到底层地。我们选择这个位置，是因为第四问的风险端口集中在I2C和SPI区域，且前面板开孔侧进入的场最终会耦合到PCB敏感走线附近。这个方案对应“加装防护网”的想法，但这里的防护网不是前面板开孔处的金属网，而是PCB内部局部屏蔽网，因此不进入第三问范围。它的作用设想是削弱局部空间场直接耦合到I2C/SPI走线。",
                "",
                "接地护线和过孔围栏模型是在I2C/SPI走线两侧加入接地铜线和接地柱，目的是给干扰电流提供更清楚的回流路径，并让敏感线处在更稳定的参考地环境中。过孔间距按约5到10mm量级布置，明显小于0.5GHz自由空间波长的二十分之一，因此在本模型关注频段内属于偏保守的接地围栏布置。这个方案在PCB EMC设计中很常见，但它是否有效取决于护线位置、过孔间距和与地平面的连接质量。",
                "",
                "屏蔽网+过孔围栏组合模型把上面两类结构同时加入：上方有局部接地网格，走线两侧有接地护线和过孔围栏。这个模型的设想是让屏蔽结构不再悬浮，也不只是一块孤立导体，而是形成更完整的局部屏蔽和回流通道。",
                "",
                "内部损耗吸收片模型是在PCB前方、机箱内部加入一片损耗介质材料，用来吸收进入机箱后的部分瞬态能量。我们把它放在PCB前方，是为了尽量拦截从前面板方向进入后、尚未完全耦合到敏感走线的场。吸收片材料不是CST库中某个特定商业牌号，而是本轮手动设置的典型高损耗介质参数，用于观察损耗结构的趋势。内部接地挡板模型是在PCB敏感区前方加入接地铜挡板，并用接地柱和顶部/底部搭接形成真实接地结构。这两类措施都没有改变前面板开孔，只改变机箱内部防护结构。",
                "",
                "局部屏蔽罩模型也建立了CST工程，但求解后没有导出可用的S参数曲线，因此不能作为有效或无效结论，只能作为失败记录保留。报告中不使用它证明防护效果。",
                "",
                "![](figures/protection_q5_cst/schematics/q5_schematic_local_shield_mesh.svg)",
                "",
                "图：局部接地屏蔽网防护方式。",
                "",
                "![](figures/protection_q5_cst/schematics/q5_schematic_guard_via_fence.svg)",
                "",
                "图：接地护线和过孔围栏防护方式。",
                "",
                "![](figures/protection_q5_cst/schematics/q5_schematic_local_shield_can.svg)",
                "",
                "图：局部接地屏蔽罩防护方式。",
                "",
                "![](figures/protection_q5_cst/schematics/q5_schematic_mesh_plus_fence.svg)",
                "",
                "图：屏蔽网+过孔围栏组合防护方式。",
                "",
                "![](figures/protection_q5_cst/schematics/q5_schematic_internal_absorber_sheet.svg)",
                "",
                "图：机箱内部损耗吸收片防护方式。",
                "",
                "![](figures/protection_q5_cst/schematics/q5_schematic_internal_grounded_baffle.svg)",
                "",
                "图：机箱内部接地挡板防护方式。",
                "",
                "![](figures/protection_q5_cst/schematics/q5_schematic_device_level_filtering.svg)",
                "",
                "图：TVS/RC/磁珠/滤波连接器防护方式。",
                "",
                md_table(["方案", "措施类别", "CST建模方式", "求解状态", "报告处理"], variant_table),
                "",
                "从上表可以看出，第五问实际包含两类内容：一类是已经完成真实CST对照的结构措施，可以进入频域和时域结果分析；另一类是工程上合理但本轮没有完成场路联合求解的器件措施，只能作为后续建议。这样区分后，报告结论会更稳，不会把“文献上可行”和“本模型已经证明有效”混在一起。",
                "",
                "为了提高模型可复现性，下面列出几个会直接影响电磁结果的关键几何参数。完整建模命令仍以cst_projects/protection_q5中的History文件和scripts/run_q5_cst_protection_variants.py为准；表中只保留最容易影响屏蔽、回流和吸收效果的尺寸。",
                "",
                md_table(["结构参数", "局部屏蔽网", "护线+围栏", "组合方案", "吸收片", "接地挡板"], geometry_table),
                "",
                "## 5.4 求解与评价方法",
                "",
                "每个CST变体都重新运行频域求解，并导出端口17到16个PCB端口的S(i,17)。本轮频率范围与第四问保持一致，为0.001到0.5GHz，共1001个频点。频域阶段先比较max|S(i,17)|，它表示在求解频段内外部源到该端口的最大耦合强度。数值降低说明该结构在最强频点上削弱了耦合；数值升高则说明该结构可能引入新的高频耦合路径。",
                "",
                "为了避免只被高频边界峰值牵着走，本轮改进后还补充了三个频域指标：1MHz处abs(S)、1–5MHz平均abs(S)和雷电频谱加权abs(S)。1MHz和1–5MHz指标更接近雷电脉冲的主要能量区间，雷电加权指标则把S参数曲线和双指数雷电脉冲频谱联系起来。这样可以解释一种常见现象：某个结构的max abs(S)变大，但时域风险不一定变大，因为雷电脉冲并不在所有频率上等权激励。",
                "",
                "但是第五问不能只看S参数幅值。题目关心的是雷电脉冲在线路或器件节点处的时域波形，因此本报告继续采用第四问相同的双指数雷电脉冲源，将每个CST变体导出的复数S(i,17)与雷电脉冲频谱相乘，再通过IFFT回到时域。这里使用的是S(f)=|S(f)|e^(jφ(f))的完整复数结果，不是只拿幅值做比例缩放。这样得到的是加装防护结构后的端口电压波形，而不是等效滤波后的假设波形。",
                "",
                "时域阶段仍按数字逻辑方向判断风险。I2C_SDA和I2C_SCL是开漏高闲置节点，危险方向是负向拉低；SPI_MOSI和SPI_SCK通常按低电平空闲或上升边沿风险看正向抬高。风险比等于错误方向峰值除以阈值余量，风险比小于1表示当前源强和模型下未越过逻辑阈值。",
                "",
                "网格和收敛方面，本轮Q5变体沿用Q4 front_vent频域模型的求解路线和一阶四面体设置，保证各方案之间的求解口径一致。当前已经核验的是CST工程存在、History建模记录存在、求解状态和S参数CSV导出存在；但本轮没有额外导出每个变体的网格单元数、自适应收敛曲线或残差表。因此，网格收敛性在报告中只作为统一设置说明和后续可复现性限制，不写成已经完成的严格收敛扫描。",
                "",
                "本问继承第四问频域卷积框架的已知边界：外部端口17仍是点偶极子等效源，不是真实雷击通道；频域主结果从1MHz开始，1MHz以下仍依赖低频外推；S参数卷积仍基于线性时不变假设，不能直接描述TVS钳位、输入缓冲器翻转等非线性器件行为。这些边界不会否定同一模型内的相对比较，但会限制绝对结论的外推范围。",
                "",
                "源强方面，本问沿用第四问的624kA双指数源和400ohm端口源换算，这是一个上界应力工况，不等同于真实自然雷击通道直接施加到小偶极子上的绝对场强。采用这个源强的目的，是在统一且偏严苛的条件下比较防护前后的相对变化。若换成更接近常规雷电峰值的源强，在线性S参数框架下端口响应会近似按比例缩放，组合方案的安全余量只会更大。",
                "",
                "## 5.5 真实CST频域结果",
                "",
                "频域结果先回答一个基础问题：新增防护结构以后，端口17的外部扰动是否更容易传到PCB端口。这里比较的是max|S(i,17)|，也就是在求解频段内端口17到某个观测端口的最大传递幅值。数值下降表示最强频点上的耦合被削弱；数值上升则说明该结构改变了腔体或PCB附近的场分布，可能引入新的高频耦合路径。",
                "",
                "![](figures/protection_q5_cst/i2c_sda_s_change.svg)",
                "",
                "![](figures/protection_q5_cst/spi_mosi_s_change.svg)",
                "",
                "上面两张图只抽取I2C_SDA和SPI_MOSI，是因为第四问已经说明它们最值得关注：I2C_SDA已经越阈，SPI_MOSI接近阈值。图中绿色方向代表max abs(S)下降，红色方向代表max abs(S)上升。我们最初假设局部屏蔽网至少不会让情况变得更差，毕竟它只是加了几根接地铜线；实际结果完全推翻了这个假设。局部接地屏蔽网和接地护线/过孔围栏单独使用时，不仅没有改善，反而使关键端口的频域耦合增强了一个数量级以上。这也让我们重新理解了NASA接地资料中“接地和回流是系统级设计”这句话的含义。真正同时压低I2C和SPI关键端口频域耦合的，是屏蔽网+过孔围栏组合。",
                "",
                md_table(["CST变体", "端口", "状态", "第四问基准max abs(S)", "防护后max abs(S)", "变化"], s_table),
                "",
                "真实CST频域结果显示，不能只凭“加了导体/屏蔽”就假设一定改善。单独局部屏蔽网、单独过孔围栏、内部损耗片和内部接地挡板在部分关键端口上会抬高高频max|S|，说明它们改变了腔体和PCB附近的局部耦合路径。按max|S|这个最保守指标看，最明确有效的是“屏蔽网+过孔围栏组合”：I2C_SDA的max|S|从7.66e-7降到1.15e-8，SPI_MOSI从4.03e-7降到4.75e-9，下降约98%以上。",
                "",
                "![](figures/protection_q5_cst/i2c_sda_frequency_metric_matrix.svg)",
                "",
                "![](figures/protection_q5_cst/spi_mosi_frequency_metric_matrix.svg)",
                "",
                md_table(["CST变体", "端口", "max abs(S)变化", "1MHz变化", "1-5MHz变化", "雷电加权变化"], metric_table),
                "",
                "![](figures/protection_q5_cst/i2c_sda_1_to_10mhz_s_overlay.svg)",
                "",
                "![](figures/protection_q5_cst/spi_mosi_1_to_10mhz_s_overlay.svg)",
                "",
                "多指标频域结果用于解释max abs(S)和时域结果之间的差异。本表已经把局部屏蔽网、接地护线/过孔围栏、组合方案、吸收片和接地挡板都纳入比较，不再只展示表现较好的三个方案。这样做的目的，是检查单独屏蔽网和单独围栏的恶化是否只来自高频边界峰值。结果显示，它们在低频和雷电加权指标上也不具备稳定优势，因此“不推荐单用”的结论更充分。屏蔽网+过孔围栏组合不仅max abs(S)下降，在1MHz、1–5MHz和雷电加权指标上也整体下降，因此它的改善比较稳定。接地挡板对SPI_MOSI在1MHz处出现了一个少见的下降项，约为-48.79%，说明挡板对该线的低频耦合有一定选择性抑制，但这个优势在1–5MHz平均值和雷电加权指标中被其它频段抵消。吸收片和接地挡板还暴露出一个更重要的问题：有些端口的幅值指标全线变差，但时域峰值仍然下降，这说明仅靠|S|幅值无法解释完整时域结果，必须把相位也纳入判断。",
                "",
                "1–10MHz局部放大图进一步说明，防护结构对低频段S参数曲线的影响并不等同于全频段max abs(S)的变化。读图时重点看两点：第一，组合方案在I2C_SDA和SPI_MOSI的低频曲线上整体压低，和时域风险最低相互对应；第二，吸收片在I2C_SDA上即使低频幅值也升高，时域风险却下降，这正好说明时域结果不是由幅值单独决定。需要注意，这张图仍然只是S参数幅值曲线证据，不能展示相位，也不能单独证明腔体谐振频率如何移动；若要把机理说得更严谨，还需要在CST中增加场监视器、相位曲线或做吸收片位置、挡板位置的参数扫描。",
                "",
                "不过，频域峰值还不是最终逻辑结论。雷电脉冲不是在所有频率上都有同样能量，某些高频max abs(S)峰值很高，但如果雷电脉冲在该频段能量较少，它不一定决定端口最终波形。因此，频域结果适合先判断结构有没有引入新的耦合风险，真正的数字误判还需要看时域波形。",
                "",
                "### 5.5.1 防护结构的寄生耦合与均化效应",
                "",
                "我们在检查频域数据时注意到一个出乎意料的现象：很多单独防护结构会把SPI四条线的频域耦合拉平。坦白说，我们最初并没有预期到这种均化效应。我们是在检查max abs(S)表时，发现SPI四个端口在多个方案下的数值过于接近，才回头对比无防护基准的端口差异，这时才意识到这本身就是一个诊断信号。",
                "",
                md_table(["方案", "SPI_CS", "SPI_SCK", "SPI_MOSI", "SPI_MISO", "现象"], spi_equalization_table),
                "",
                "无防护基准下，SPI四端口的max/min约为1.42，说明端口位置、走线方向和焊盘几何仍在决定各自耦合强弱。局部屏蔽网下四端口max/min接近1.00，接地护线/过孔围栏和吸收片也接近1.01，说明这些结构把原本分化的端口响应拉成了几乎同一水平。我们认为这种均化说明了一个更深的物理问题：单独防护结构可能正在成为新的主导耦合路径。",
                "",
                "外部场先激发新增金属或介质结构，再由这个结构作为二次耦合中介，近似均匀地影响附近多条SPI走线，于是原本由走线几何造成的差异被抹平。局部屏蔽网恶化并不是偶然，它很可能就是因为屏蔽网本身在当前接地和空间位置下变成了新的耦合体。组合方案没有出现这种均化，而是重新表现出端口之间的差异：SPI_SCK和SPI_MOSI被压得更低，SPI_CS和SPI_MISO略高但仍远低于阈值。我们从中得出的工程判断是：评价防护结构不能只看某个端口幅值是否降低，还要看它是否把多个端口耦合拉成同一水平；如果出现明显均化，往往意味着防护结构本身已经成为新的耦合源。",
                "",
                "## 5.6 真实CST时域波形对比",
                "",
                "在导出新的CST S参数后，本报告继续使用第四问同一雷电脉冲源波形进行频域卷积，得到防护结构下的端口时域响应。这里仍然不是等效滤波，而是用真实CST变体导出的S(i,17)重新计算。下面的波形图直接比较防护前后的端口响应：黑色为第四问无防护基准，其余曲线为不同真实CST防护变体。",
                "",
                "![](figures/protection_q5_cst/i2c_sda_risk.svg)",
                "",
                "![](figures/protection_q5_cst/time_domain_risk_heatmap.svg)",
                "",
                "![](figures/protection_q5_cst/key_port_error_peak_bars.svg)",
                "",
                "时域风险热力图把四个关键端口放在一起看。它比单个端口波形更适合回答“这个方案能不能作为系统方案”。如果一个方案只把I2C_SDA压下去，却让SPI_MOSI或SPI_SCK超过阈值，那么它只能算局部有效，不能直接推荐为最终防护。峰值柱状图则把错误方向峰值直接和2.31V阈值放在同一尺度下，便于观察某个端口距离误判边界还有多大余量。",
                "",
                "![](figures/protection_q5_cst/i2c_sda_waveform_overlay.svg)",
                "",
                "![](figures/protection_q5_cst/spi_mosi_waveform_overlay.svg)",
                "",
                "从I2C_SDA波形可以看出，无防护基准存在明显负向拉低，并且超过低电平阈值。局部接地屏蔽网单独使用后，负向波形反而被显著放大，说明孤立或不充分的局部导体可能改变腔体内场分布并增强耦合。接地护线/过孔围栏、内部吸收片和内部接地挡板都把I2C_SDA拉低幅度压到阈值以下，其中屏蔽网+过孔围栏组合几乎把该端口的瞬态响应压平，是目前效果最强的方案。",
                "",
                "局部接地屏蔽网下I2C_SDA的越阈持续时间达到38.03us，已经不是普通尖峰，而是接近覆盖整个雷电脉冲有效窗口的持续错误电平。若按400kHz I2C快速模式估算，一个时钟周期约2.5us，38us可以覆盖十几个时钟周期，对总线来说更接近“长时间被错误拉低”或总线挂死级风险。因此，局部屏蔽网不只是效果不好，而是明确不应单独采用。",
                "",
                "从SPI_MOSI波形可以看出，第四问基准本来接近阈值但尚未越阈。接地护线/过孔围栏单独使用时，SPI_MOSI时域风险反而越过阈值，说明该结构虽然改善了I2C_SDA，却可能牺牲SPI线。内部吸收片、内部接地挡板和屏蔽网+过孔围栏组合都能让SPI_MOSI保持在阈值以下，其中组合方案对SPI_MOSI的抑制也最明显。",
                "",
                "下表按风险比降序列出I2C_SDA和SPI_MOSI两个代表端口，用来快速看出哪些方案最危险、哪些方案真正把重点端口压到阈值以下。",
                "",
                md_table(["CST变体", "端口", "错误方向峰值/V", "风险比", "逻辑判断"], td_focus_table),
                "",
                "下表按CST变体分组列出四个关键端口，用来检查同一个防护结构是否同时照顾I2C和SPI，而不是只改善单个端口。",
                "",
                md_table(["CST变体", "端口", "错误方向峰值/V", "阈值余量/V", "风险比", "越阈持续/us"], td_table),
                "",
                "从雷电脉冲时域卷积结果看，结论比单纯max|S|更细：局部屏蔽网单独使用会让I2C_SDA风险显著变差；接地护线/过孔围栏、内部损耗吸收片、内部接地挡板和屏蔽网+过孔围栏组合都能把I2C_SDA风险比降到1以下。这里最强的是屏蔽网+过孔围栏组合，风险比降到约1.13e-4；过孔围栏、吸收片和接地挡板也可以作为有效候选，但需要结合SPI端口和结构可实现性继续筛选。",
                "",
                "防护后的波形特点可以概括为三类。第一类是明显恶化型，局部接地屏蔽网让负向拉低和SPI相关波形都变大，说明孤立屏蔽结构可能成为新的耦合体。第二类是局部改善型，接地护线和过孔围栏能压低I2C_SDA，但会把SPI_MOSI推过阈值，说明回流路径变化会重新分配不同走线上的瞬态响应。第三类是整体改善型，屏蔽网+过孔围栏组合、内部吸收片和内部接地挡板都能把关键端口压到阈值以下，其中组合方案的波形幅度最低、越阈持续时间为0，是当前最清晰的防护结果。",
                "",
                md_table(["类别", "方案", "I2C_SDA风险比", "SPI_MOSI风险比", "可否单用"], waveform_class_table),
                "",
                "吸收片的结果一度让我们困惑：所有频域幅值指标都在恶化，为什么时域波形反而改善？直到我们确认卷积使用的是复数S参数、IFFT结果同时取决于幅值和相位，才找到合理的解释方向。CST导出的S参数是复数，卷积时使用的是S(f)=|S(f)|e^(jφ(f))，IFFT后的波形同时取决于幅值和相位。吸收片和接地挡板不仅改变|S|，也会引入额外电长度、反射路径和局部谐振相移，使不同频率分量在时域叠加时发生部分相消。也就是说，某些方案可能表现为|S|幅值上升，但相位旋转后错误方向峰值反而下降。吸收片在I2C_SDA上的结果就是这种相位主导现象的典型例子：max abs(S)、1MHz、1–5MHz和雷电加权幅值都变差，但完整复数卷积后的负向峰值却降到阈值以下。这也说明为什么第五问必须做完整时域卷积，不能只凭幅值表下结论。当前报告尚未输出相位曲线和场监视器，因此这仍是基于复数卷积结果的机理解释，后续可以通过S参数相位图、E场/H场监视器或参数扫描进一步确认。",
                "",
                "![](figures/protection_q5_cst/mesh_plus_fence_all_port_risk.svg)",
                "",
                md_table(["端口", "错误方向", "错误方向峰值/V", "风险比", "越阈持续/us", "逻辑判断"], combo_all_port_table),
                "",
                "为了检查组合方案是否只保护了I2C/SPI而牺牲其它模块，本轮还把组合方案下16个观测端口全部列出。结果显示，GPIO、RESET、ENABLE、ACTUATOR、Bus Protection和3V3电源母线均未出现新的逻辑越阈。严格说，这还不能替代真实器件输入缓冲器、复位监控器和电源去耦网络的场路联合验证，但至少说明当前CST结构方案没有在其它观测端口上引入更大的数字逻辑风险。",
                "",
                "无防护基准下I2C_SCL的风险比为0并不是显示截断，而是因为本轮按开漏高闲置节点的负向拉低方向计风险；该端口在卷积波形中主要表现为非危险方向响应，没有形成有效负向拉低。因此，频域上I2C_SCL仍有耦合，但按逻辑判据不构成越阈风险。",
                "",
                "需要注意的是，组合方案下ENABLE_LATCH_IN的风险比约1.02e-4，已经成为16个端口中仅次于I2C_SDA的较高项，虽然它距离阈值仍然很远。这说明防护结构会改变不同端口之间的相对敏感度排序，不能只盯着第四问中的最高风险端口；最终工程设计仍应保留对使能链路的验证。",
                "",
                "SPI总线内部也出现了排序变化。第四问无防护时，SPI_MOSI风险最高，其次为SPI_SCK和SPI_MISO；组合方案下SPI_MISO风险比约8.33e-5，反而高于SPI_MOSI的6.53e-5和SPI_SCK的6.48e-5。由于三者绝对值都远低于阈值，这不构成新的故障结论，但它提示防护结构对各SPI线的抑制并不完全均匀，走线相对位置和局部屏蔽/围栏几何仍会影响残余耦合排序。",
                "",
                "## 5.7 有效性判断",
                "",
                "如果只按I2C_SDA判断，接地护线/过孔围栏、内部损耗吸收片、内部接地挡板和屏蔽网+过孔围栏组合都能把越阈风险压到1以下。但防护措施不能只保护一个端口而让另一个关键通信端口变差，因此还必须同时看SPI_MOSI和SPI_SCK。",
                "",
                "![](figures/protection_q5_cst/frequency_time_decision_matrix.svg)",
                "",
                "综合频域和时域结果，最可靠的方案是屏蔽网+过孔围栏组合。它在max|S|指标上同时降低I2C和SPI关键端口，在时域波形上也把I2C_SDA、I2C_SCL、SPI_MOSI和SPI_SCK都压到阈值以下。它的工程含义是：局部屏蔽本身不一定可靠，必须和低阻抗接地路径、护线和过孔围栏一起形成完整回流结构。",
                "",
                "从电磁机理上看，组合方案的有效性可能来自三个共同作用。第一，上方屏蔽网降低了局部E场直接耦合到I2C/SPI走线和焊盘的机会；第二，两侧接地护线和过孔围栏为感应电流提供更靠近信号线的低阻抗回流路径，从而减少端口处形成的差模电压；第三，屏蔽网和围栏连接在一起后，局部金属不再像孤立散射体那样单独扰动腔体，而是更接近一个有参考地约束的局部屏蔽结构。当前CST结果支持这种解释，但由于本轮没有导出E场、H场和表面电流监视器，它仍应写成机理分析，而不是已经完成的场图证明。",
                "",
                "内部损耗吸收片和内部接地挡板在时域上也有效，但频域高频峰值并不一定下降，因此它们更适合作为备选方案或与其他结构组合后继续验证。接地护线/过孔围栏单独使用虽然能改善I2C_SDA，但会让SPI_MOSI越阈，不应直接作为最终方案。局部接地屏蔽网单独使用则是反例，它说明局部金属结构如果没有合理接地和回流设计，可能增强而不是削弱瞬态耦合。",
                "",
                md_table(["结论级别", "方案", "证据", "报告建议"], decision_table),
                "",
                "因此，第五问至少可以给出六类防护建议，但它们的证据等级不同。已经由真实CST支持的主建议是屏蔽网+过孔围栏组合；可继续优化的备选结构是内部损耗吸收片和内部接地挡板；接地护线/过孔围栏需要重新调整布局后再验证；局部屏蔽网不能单独采用；TVS、RC、磁珠和滤波连接器属于器件级措施，文献上有明确依据，但本轮没有完成非线性或集总电路瞬态验证，不能写成已经由CST证明有效。",
                "",
                "同时，我们认为有必要把“当前模型有效”和“工程上可推广”分开。第五问的数值结论首先服务于当前front_vent机箱、当前PCB布局、当前端口位置和当前源强条件，不能把每一个风险比或尺寸直接搬到别的板卡上。真正更有泛用性的，是背后的设计原则：防护结构不能孤立加金属，必须考虑接地、回流、相邻信号线和器件级验证。",
                "",
                md_table(["防护措施", "泛用性分类", "可推广内容", "不能直接推广的部分"], generality_table),
                "",
                md_table(["端口类型", "风险等级", "推荐防护", "理由"], port_scheme_table),
                "",
                "从工程实现角度看，屏蔽网+过孔围栏组合的代价是PCB布线空间和接地过孔数量增加，适合优先用于I2C和SPI这类敏感通信区；内部接地挡板结构更直观，但需要保证与机箱地的搭接可靠，否则可能变成新的耦合体；内部损耗吸收片实现相对灵活，但材料参数、厚度和安装位置会影响效果。器件级TVS、RC、磁珠和滤波连接器在真实产品中仍然重要，只是它们不能由当前三维线性S参数模型单独证明，需要后续Design Studio或SPICE瞬态模型补上。",
                "",
                "按六类功能模块看，防护后的系统含义也发生了更新。GPIO输入模块在组合方案下风险比约1e-5量级，当前源强下不会触发错误采集。I2C模块是改善最明显的部分，I2C_SDA从越阈状态降到0.000113，原先可能出现的总线错误拉低或挂死风险在当前模型下被消除。SPI模块整体也被压到阈值以下，但MISO、MOSI和SCK的残余排序发生变化，说明仍需要结合实际布线确认。RESET/Watchdog模块保持低风险，组合方案下RESET_IN风险比约1.64e-6，不会触发误复位。Enable/Actuator模块没有越阈，但ENABLE_LATCH_IN成为相对较高的残余风险端口，后续仍建议保留使能链路验证。Bus Protection和3.3V电源母线在结构方案下没有新增越阈，但器件级浪涌钳位、去耦和滤波仍需要Design Studio或SPICE补充。",
                "",
                "本轮还没有完成参数扫描。也就是说，屏蔽网+过孔围栏组合是当前几个离散CST方案中的最优结果，不等于已经找到了全局最优几何尺寸。后续最值得做的是对过孔间距、屏蔽网线宽、屏蔽网高度、吸收片厚度和挡板位置各选2到3个点重新跑CST。这样可以判断当前结论是否对几何参数鲁棒，而不是只对某一个建模尺寸成立。",
                "",
                "## 5.8 本问总结",
                "",
                "第五问是我们在第四问基础上做的防护对照实验。我们从Q4的结论出发：front_vent正面点源端口17条件下，I2C_SDA发生负向拉低越阈，SPI_MOSI接近阈值。然后我们保持端口17、机箱、前面板开孔、PCB、16个观测端口和频率范围不变，只改变内部防护结构，在CST中建立并求解了局部接地屏蔽网、接地护线和过孔围栏、屏蔽网+过孔围栏组合、内部损耗吸收片、内部接地挡板五个可用变体，同时保留局部屏蔽罩这一结果缺失记录。",
                "",
                "我们发现，屏蔽网+过孔围栏组合是当前最可靠的结构方案，它把I2C_SDA风险比从第四问无防护的1.86降到0.000113，并且没有在其它15个观测端口引入新的逻辑越阈。但我们也发现，孤立局部屏蔽网是一个重要反例，它让I2C_SDA和SPI相关端口风险显著恶化，说明加金属本身不等于防护，关键在于屏蔽结构是否和低阻抗接地、护线和回流路径一起工作。",
                "",
                "我们还注意到一个在常规结果表里不容易被单独强调的现象：不充分接地的防护结构会拉平附近端口的耦合量级，这可能成为判断防护结构是否构成寄生耦合中介的工程指标。我们仍然不确定最优的过孔间距、屏蔽网线宽、吸收片厚度和挡板位置，当前组合方案只是离散方案中的最优，还需要参数扫描来验证鲁棒性。TVS、RC、磁珠和滤波连接器有文献依据，也有Design Studio输入文件基础，但本轮没有获得真实瞬态波形，所以器件级防护仍不能升级为已验证结论。总体上，Q4负责找到内部数字端口的风险来源，Q5在相同front_vent条件下给出了一个由真实CST结构对照支持的防护方向。",
                "",
                "## 5.9 不可用结果",
                "",
                *missing_lines,
                "",
                "## 5.10 证据文件",
                "",
                "- CST工程：`cst_projects/protection_q5/q5_*_front_vent.cst`",
                "- CST建模History：`cst_projects/protection_q5/q5_*_front_vent_history.vba`",
                "- S参数汇总：`results/protection_q5_cst/cst_protection_summary.csv`",
                "- S参数对比：`results/protection_q5_cst/cst_sparameter_comparison.csv`",
                "- 时域卷积汇总：`results/protection_q5_cst/cst_lightning_time_domain_summary.csv`",
                "- 波形CSV：`results/protection_q5_cst/lightning_waveforms/`",
                "- 图件：`reports/figures/protection_q5_cst/`",
            ]
        )
        + "\n"
    )
    REPORT.write_text(report_text, encoding="utf-8")
    DOC_REPORT.write_text(REPORT.read_text(encoding="utf-8"), encoding="utf-8")


def write_docx_from_markdown() -> None:
    try:
        from docx import Document
        from docx.shared import Inches, Pt
        from svglib.svglib import svg2rlg
        from reportlab.graphics import renderPM
    except Exception as exc:
        print(f"Skipped DOCX generation: {exc}")
        return

    import shutil
    import tempfile

    tmp = Path(tempfile.mkdtemp(prefix="q5_cst_docx_"))

    def render_svg(ref: str) -> Path | None:
        source = ROOT / "reports" / ref
        if not source.exists():
            return None
        out = tmp / f"{source.stem}.png"
        drawing = svg2rlg(str(source))
        if drawing is None:
            return None
        renderPM.drawToFile(drawing, str(out), fmt="PNG")
        return out

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "等线"
    normal.font.size = Pt(10.5)
    table_rows: list[str] = []

    def flush_table() -> None:
        nonlocal table_rows
        if len(table_rows) < 2:
            table_rows = []
            return
        parsed = [[c.strip() for c in row.strip().strip("|").split("|")] for row in table_rows]
        parsed = [row for row in parsed if not all(set(cell) <= {"-", ":", " "} for cell in row)]
        if not parsed:
            table_rows = []
            return
        col_count = max(len(row) for row in parsed)
        parsed = [row + [""] * (col_count - len(row)) for row in parsed]
        table = doc.add_table(rows=len(parsed), cols=col_count, style="Table Grid")
        for i, row in enumerate(parsed):
            for j, text in enumerate(row):
                run = table.rows[i].cells[j].paragraphs[0].add_run(text)
                run.font.size = Pt(7 if len(parsed[0]) > 6 else 9)
                if i == 0:
                    run.bold = True
        doc.add_paragraph()
        table_rows = []

    try:
        for line in REPORT.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped.startswith("|") and stripped.endswith("|"):
                table_rows.append(stripped)
                continue
            flush_table()
            if not stripped:
                continue
            if stripped.startswith("# "):
                doc.add_heading(stripped[2:], level=1)
            elif stripped.startswith("## "):
                doc.add_heading(stripped[3:], level=2)
            elif stripped.startswith("![](") and stripped.endswith(")"):
                png = render_svg(stripped[4:-1])
                if png:
                    p = doc.add_paragraph()
                    p.alignment = 1
                    p.add_run().add_picture(str(png), width=Inches(6.0))
                else:
                    doc.add_paragraph(f"[图片缺失: {stripped}]")
            elif stripped.startswith("- "):
                doc.add_paragraph(stripped[2:], style="List Bullet")
            else:
                doc.add_paragraph(stripped)
        flush_table()
        doc.save(DOCX_REPORT)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def write_protection_measure_schematics() -> None:
    """Write text-free isometric schematics for Q5 protection measures."""
    out_dir = FIG_DIR / "schematics"
    out_dir.mkdir(parents=True, exist_ok=True)

    def poly(points: list[tuple[float, float]], fill: str, stroke: str = "#5f6f68", sw: float = 1.4, opacity: float = 1.0) -> str:
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"/>'

    def line(x1: float, y1: float, x2: float, y2: float, color: str = "#52665f", sw: float = 3.0, opacity: float = 1.0) -> str:
        return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" opacity="{opacity}"/>'

    def dot(x: float, y: float, r: float = 5.0, fill: str = "#607d72") -> str:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="#3d514b" stroke-width="1"/>'

    def label(x: float, y: float, text: str, target_x: float, target_y: float, w: float = 138) -> list[str]:
        return [
            f'<line x1="{x:.1f}" y1="{y + 10:.1f}" x2="{target_x:.1f}" y2="{target_y:.1f}" stroke="#6b7280" stroke-width="1.2" stroke-dasharray="4 4"/>',
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="24" rx="5" fill="#ffffff" stroke="#c9d0c8" opacity="0.96"/>',
            f'<text x="{x + 10:.1f}" y="{y + 16:.1f}" font-family="Arial" font-size="12" fill="#374151">{text}</text>',
        ]

    def base(extra: list[str], labels: list[str], filename: str) -> None:
        top = [(180, 135), (660, 205), (550, 390), (70, 320)]
        front = [(70, 320), (550, 390), (550, 420), (70, 350)]
        side = [(550, 390), (660, 205), (660, 235), (550, 420)]
        enclosure = [(116, 90), (718, 178), (574, 430), (8, 342)]
        # Reusable board features. They are deliberately drawn as traces and chips,
        # not abstract color blocks, so the schematic remains readable.
        board_features = [
            # Controller and connector footprints.
            poly([(280, 214), (378, 228), (356, 278), (258, 264)], "#c9d0c8", "#7a8580", 1.3),
            poly([(96, 236), (148, 244), (132, 292), (80, 284)], "#d3c4a2", "#8d7d5e", 1.2),
            poly([(486, 300), (584, 314), (566, 356), (468, 342)], "#d3c4a2", "#8d7d5e", 1.2),
            # I2C traces, SPI traces and power bus.
            line(148, 252, 262, 238, "#5f8f7b", 4.2),
            line(146, 268, 260, 252, "#5f8f7b", 4.2),
            line(376, 226, 524, 246, "#66768a", 3.8),
            line(372, 240, 520, 262, "#66768a", 3.8),
            line(368, 254, 516, 278, "#66768a", 3.8),
            line(358, 276, 492, 330, "#9f7f5f", 5.2),
            # Small pads to make traces read as PCB features.
            dot(148, 252, 4.2, "#5f8f7b"),
            dot(146, 268, 4.2, "#5f8f7b"),
            dot(524, 246, 4.0, "#66768a"),
            dot(520, 262, 4.0, "#66768a"),
            dot(516, 278, 4.0, "#66768a"),
            dot(492, 330, 4.6, "#9f7f5f"),
            # Baseline labels placed outside the subject area.
            *label(28, 386, "PCB", 210, 344, 72),
            *label(28, 178, "I2C trace", 180, 258, 96),
            *label(28, 130, "SPI trace", 500, 260, 96),
            *label(28, 434, "3.3V bus", 492, 330, 96),
        ]
        svg = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520">',
            '<rect width="100%" height="100%" fill="#ffffff"/>',
            poly(enclosure, "#eef1ec", "#c9d0c8", 1.0, 0.42),
            poly(top, "#dfe8dd", "#91a092", 1.8),
            poly(front, "#b8c7bb", "#91a092", 1.4),
            poly(side, "#c9d6cc", "#91a092", 1.4),
            *board_features,
            line(110, 118, 690, 204, "#b08a5a", 4.0, 0.9),
            *extra,
            *labels,
            "</svg>",
        ]
        (out_dir / filename).write_text("\n".join(svg) + "\n", encoding="utf-8")

    def mesh() -> list[str]:
        items: list[str] = []
        for t in [0.15, 0.32, 0.49, 0.66, 0.83]:
            x1 = 145 + 390 * t
            y1 = 205 + 58 * t
            items.append(line(x1, y1, x1 + 70, y1 + 100, "#6f8f8a", 4.0, 0.88))
        for t in [0.08, 0.24, 0.40, 0.56, 0.72, 0.88]:
            x1 = 138 + 64 * t
            y1 = 198 + 96 * t
            items.append(line(x1, y1, x1 + 420, y1 + 62, "#6f8f8a", 4.0, 0.88))
        for x, y in [(150, 198), (548, 258), (210, 316), (606, 372)]:
            items.append(dot(x, y, 6, "#526b62"))
        return items

    def fence() -> list[str]:
        items = [
            line(150, 234, 365, 266, "#5f7f73", 6),
            line(135, 282, 350, 314, "#5f7f73", 6),
            line(382, 198, 604, 231, "#5f7f73", 6),
            line(370, 252, 592, 285, "#5f7f73", 6),
        ]
        for x, y in [(148, 232), (196, 240), (244, 247), (292, 254), (340, 262), (136, 282), (184, 289), (232, 296), (280, 304), (328, 311), (380, 198), (430, 205), (480, 213), (530, 220), (580, 228), (368, 252), (418, 259), (468, 267), (518, 274), (568, 282)]:
            items.append(dot(x, y, 4.5, "#4f6f65"))
        return items

    base(
        mesh(),
        label(686, 152, "ground mesh", 430, 248, 122) + label(690, 292, "ground post", 606, 372, 118) + label(34, 88, "front path", 190, 130, 100),
        "q5_schematic_local_shield_mesh.svg",
    )
    base(
        fence(),
        label(682, 176, "guard trace", 515, 235, 112) + label(682, 254, "via fence", 580, 282, 104) + label(34, 88, "front path", 190, 130, 100),
        "q5_schematic_guard_via_fence.svg",
    )
    base([
        poly([(136, 178), (610, 246), (560, 342), (90, 274)], "#cfd5d0", "#6f7a73", 2.0, 0.9),
        poly([(136, 178), (610, 246), (642, 206), (168, 138)], "#e1e5e1", "#6f7a73", 1.6, 0.78),
        poly([(610, 246), (560, 342), (592, 302), (642, 206)], "#b9c0ba", "#6f7a73", 1.6, 0.78),
    ], label(682, 164, "shield can", 610, 246, 104) + label(682, 254, "sensitive zone", 420, 250, 128), "q5_schematic_local_shield_can.svg")
    base(
        mesh() + fence(),
        label(682, 138, "top mesh", 430, 248, 98) + label(682, 218, "guard+via", 540, 282, 106) + label(682, 300, "ground return", 606, 372, 124),
        "q5_schematic_mesh_plus_fence.svg",
    )
    base([
        poly([(88, 132), (140, 140), (108, 352), (56, 344)], "#8f7f9f", "#675b76", 1.6, 0.62),
        poly([(140, 140), (184, 150), (152, 362), (108, 352)], "#a291b1", "#675b76", 1.4, 0.48),
        poly([(158, 204), (262, 220), (228, 316), (126, 300)], "#8f7f9f", "#675b76", 1.4, 0.36),
        line(42, 156, 156, 214, "#b08a5a", 3.4, 0.55),
        line(34, 250, 146, 286, "#b08a5a", 3.4, 0.55),
    ], label(682, 154, "lossy sheet", 112, 230, 112) + label(682, 234, "thick patch", 200, 260, 110) + label(34, 88, "front path", 110, 150, 100), "q5_schematic_internal_absorber_sheet.svg")
    base([
        poly([(114, 132), (142, 136), (102, 348), (74, 344)], "#b79f7b", "#6b5b43", 1.8, 0.95),
        poly([(142, 136), (168, 150), (128, 362), (102, 348)], "#d0bd9b", "#6b5b43", 1.3, 0.9),
        dot(112, 166, 5, "#526b62"),
        dot(102, 220, 5, "#526b62"),
        dot(92, 276, 5, "#526b62"),
        dot(82, 330, 5, "#526b62"),
    ], label(682, 168, "baffle", 124, 220, 82) + label(682, 248, "ground post", 92, 276, 118) + label(34, 88, "front path", 110, 150, 100), "q5_schematic_internal_grounded_baffle.svg")
    base([
        poly([(120, 240), (188, 250), (172, 286), (104, 276)], "#c8b99b", "#8d7d5e", 1.4),
        poly([(242, 258), (300, 267), (286, 300), (228, 290)], "#8fb2a5", "#5b786f", 1.4),
        poly([(358, 274), (414, 282), (402, 306), (346, 298)], "#d7c7a7", "#8d7d5e", 1.4),
        line(188, 268, 242, 276, "#4b5563", 4),
        line(300, 284, 358, 292, "#4b5563", 4),
        line(414, 294, 510, 308, "#4b5563", 4),
        line(268, 300, 250, 340, "#5b786f", 3),
    ], label(682, 156, "connector", 154, 260, 100) + label(682, 228, "TVS clamp", 270, 278, 110) + label(682, 300, "series filter", 386, 290, 116), "q5_schematic_device_level_filtering.svg")


def main() -> None:
    baseline_rows = read_rows(BASE_RESULT_DIR / "source_position_coupling_summary.csv")
    q5_rows = read_rows(Q5_RESULT_DIR / "cst_protection_summary.csv")
    s_rows = make_s_comparison(baseline_rows, q5_rows)
    write_csv(OUT_DIR / "cst_sparameter_comparison.csv", s_rows)
    td_rows = make_time_domain(q5_rows)
    all_td_rows = baseline_time_domain_rows() + td_rows
    write_csv(OUT_DIR / "cst_lightning_time_domain_summary.csv", all_td_rows)

    # Main figures for the report.
    for port, filename in [("I2C_SDA", "i2c_sda_s_change.svg"), ("SPI_MOSI", "spi_mosi_s_change.svg")]:
        fig_rows = [r for r in s_rows if r["port_label"] == port]
        svg_bar(FIG_DIR / filename, f"Real CST max|S(i,17)| change: {port}", fig_rows, "change_percent")
    visual_variants = [
        "front_vent",
        "q5_local_shield_mesh",
        "q5_guard_via_fence",
        "q5_mesh_plus_fence",
        "q5_internal_absorber_sheet",
        "q5_internal_grounded_baffle",
    ]
    visual_ports = ["I2C_SDA", "I2C_SCL", "SPI_MOSI", "SPI_SCK"]
    svg_risk_heatmap(
        FIG_DIR / "time_domain_risk_heatmap.svg",
        "Real CST time-domain risk matrix",
        all_td_rows,
        visual_variants,
        visual_ports,
    )
    svg_peak_bars(
        FIG_DIR / "key_port_error_peak_bars.svg",
        "Real CST error-direction peak comparison",
        all_td_rows,
        visual_variants,
        visual_ports,
    )
    svg_decision_matrix(
        FIG_DIR / "frequency_time_decision_matrix.svg",
        "Protection decision matrix from real CST results",
        s_rows,
        all_td_rows,
    )
    metric_variants = [
        "q5_local_shield_mesh",
        "q5_guard_via_fence",
        "q5_mesh_plus_fence",
        "q5_internal_absorber_sheet",
        "q5_internal_grounded_baffle",
    ]
    svg_metric_change_matrix(
        FIG_DIR / "i2c_sda_frequency_metric_matrix.svg",
        "Frequency metric changes for I2C_SDA",
        s_rows,
        metric_variants,
        "I2C_SDA",
    )
    svg_metric_change_matrix(
        FIG_DIR / "spi_mosi_frequency_metric_matrix.svg",
        "Frequency metric changes for SPI_MOSI",
        s_rows,
        metric_variants,
        "SPI_MOSI",
    )
    low_freq_cases = [
        "front_vent",
        "q5_mesh_plus_fence",
        "q5_internal_absorber_sheet",
        "q5_internal_grounded_baffle",
        "q5_guard_via_fence",
    ]
    svg_low_frequency_s_overlay(
        FIG_DIR / "i2c_sda_1_to_10mhz_s_overlay.svg",
        "Real CST low-frequency abs(S) overlay: I2C_SDA",
        "5",
        "I2C_SDA",
        low_freq_cases,
    )
    svg_low_frequency_s_overlay(
        FIG_DIR / "spi_mosi_1_to_10mhz_s_overlay.svg",
        "Real CST low-frequency abs(S) overlay: SPI_MOSI",
        "13",
        "SPI_MOSI",
        low_freq_cases,
    )
    write_protection_measure_schematics()
    svg_single_variant_all_port_risk(
        FIG_DIR / "mesh_plus_fence_all_port_risk.svg",
        "All-port time-domain risk after mesh plus via fence",
        all_td_rows,
        "q5_mesh_plus_fence",
    )
    risk_rows = [r for r in all_td_rows if r["port_label"] == "I2C_SDA" and r["case"] in PLOT_VARIANTS]
    risk_for_plot = [
        {**r, "risk_change_percent": float(r["risk_ratio"]) * 100.0}
        for r in risk_rows
    ]
    svg_bar(FIG_DIR / "i2c_sda_risk.svg", "Real CST I2C_SDA risk ratio after protection (percent of threshold)", risk_for_plot, "risk_change_percent")
    for port, filename in [("I2C_SDA", "i2c_sda_waveform_overlay.svg"), ("SPI_MOSI", "spi_mosi_waveform_overlay.svg")]:
        series: list[tuple[str, list[float], list[float], str]] = []
        colors = {
            "front_vent": "#111827",
            "q5_local_shield_mesh": "#9f6b63",
            "q5_guard_via_fence": "#6f86a6",
            "q5_mesh_plus_fence": "#49796b",
            "q5_internal_absorber_sheet": "#8c7aa9",
            "q5_internal_grounded_baffle": "#b08a5a",
        }
        for row in all_td_rows:
            if row["port_label"] != port or row["case"] not in PLOT_VARIANTS:
                continue
            waveform_path = ROOT / str(row["waveform_csv"])
            if not waveform_path.exists():
                continue
            xs, ys = read_waveform_csv(waveform_path)
            series.append((str(row["variant_title"]), xs, ys, colors.get(str(row["case"]), "#374151")))
        threshold = 2.31
        svg_waveform_overlay(FIG_DIR / filename, f"Real CST time-domain waveform comparison: {port}", series, threshold)
    write_report(s_rows, all_td_rows)
    write_docx_from_markdown()
    print(f"Wrote {OUT_DIR / 'cst_sparameter_comparison.csv'}")
    print(f"Wrote {OUT_DIR / 'cst_lightning_time_domain_summary.csv'}")
    print(f"Wrote {REPORT}")


if __name__ == "__main__":
    main()
