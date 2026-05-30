"""Generate report-quality SVG figures for the digital enclosure EMC report.

Adds three figures beyond the existing field-sweep and convolution charts:

1. Per-module time-domain waveforms with logic thresholds
2. Directional error response comparison (positive vs negative, per error polarity)
3. S-parameter magnitude overlay for critical ports (band-edge visualisation)
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAVEFORM_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "lightning_waveforms"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
FIG_DIR = ROOT / "reports" / "figures" / "digital_enclosure_field_sweep"
SUMMARY_CSV = RESULT_DIR / "lightning_time_domain_summary.csv"


ERROR_POLARITY = {
    "GPIO_TTL_INPUT": "positive",
    "GPIO_CMOS_INPUT": "positive",
    "SPI_CS": "negative",
    "SPI_SCK": "positive",
    "SPI_MOSI": "positive",
    "SPI_MISO": "positive",
    "I2C_SDA": "negative",
    "I2C_SCL": "negative",
    "RESET_IN": "negative",
    "ENABLE_LATCH_IN": "positive",
    "ACTUATOR_OUT": "positive",
    "BUS_RAW_1": "positive",
    "BUS_RAW_2": "positive",
    "BUS_PROTECTED_1": "positive",
    "BUS_PROTECTED_2": "positive",
    "POWER_3V3_BUS": "absolute",
}

POLARITY_LABEL = {"positive": "正向", "negative": "负向", "absolute": "绝对"}

MODULE_COLORS = {
    "GPIO": "#6b7280",
    "SPI": "#2563eb",
    "I2C": "#7c3aed",
    "RESET": "#dc2626",
    "ACTUATOR": "#ea580c",
    "BUS": "#059669",
    "POWER": "#d97706",
}

PORT_MODULE: dict[str, str] = {}
for mod, names in [
    ("GPIO", ["GPIO_TTL_INPUT", "GPIO_CMOS_INPUT"]),
    ("SPI", ["SPI_CS", "SPI_SCK", "SPI_MOSI", "SPI_MISO"]),
    ("I2C", ["I2C_SDA", "I2C_SCL"]),
    ("RESET", ["RESET_IN"]),
    ("ACTUATOR", ["ENABLE_LATCH_IN", "ACTUATOR_OUT"]),
    ("BUS", ["BUS_RAW_1", "BUS_RAW_2", "BUS_PROTECTED_1", "BUS_PROTECTED_2"]),
    ("POWER", ["POWER_3V3_BUS"]),
]:
    for n in names:
        PORT_MODULE[n] = mod

CRITICAL_WAVEFORMS = [
    ("front_vent", "GPIO_CMOS_INPUT", 5.14e-09, 2.31),
    ("front_vent", "SPI_MOSI", 4.03e-07, 2.31),
    ("front_vent", "I2C_SDA", 7.66e-07, 2.31),
    ("front_vent", "RESET_IN", 6.66e-09, 2.31),
    ("front_vent", "ACTUATOR_OUT", 1.64e-06, 2.31),
    ("front_vent", "BUS_PROTECTED_1", 3.99e-08, 2.31),
]

CRITICAL_PORTS = [
    "GPIO_CMOS_INPUT", "SPI_MOSI", "I2C_SDA", "RESET_IN",
    "ACTUATOR_OUT", "BUS_PROTECTED_1",
]


def _read_waveform(case: str, port: str) -> tuple[list[float], list[float], list[float]]:
    path = WAVEFORM_DIR / f"{case}_S*_17_{port}_lightning.csv"
    matches = sorted(WAVEFORM_DIR.glob(f"{case}_S*_17_{port}_lightning.csv"))
    if not matches:
        return [], [], []
    times, source, response = [], [], []
    with matches[0].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            times.append(float(row["time_s"]) * 1e6)
            source.append(float(row["source_v"]))
            response.append(float(row["response_v"]))
    return times, source, response


def _read_summary() -> list[dict[str, str]]:
    if not SUMMARY_CSV.exists():
        return []
    with SUMMARY_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _svg_header(width: int, height: int) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]


def _svg_footer() -> list[str]:
    return ["</svg>"]


def _write_svg(path: Path, width: int, height: int, body: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = _svg_header(width, height) + body + _svg_footer()
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 1 — per-module time-domain waveforms
# ---------------------------------------------------------------------------

def fig_module_waveforms() -> str:
    cols, rows = 3, 2
    pw, ph = 420, 290
    ml, mr, mt, mb = 62, 20, 38, 48
    gap_x, gap_y = 24, 24
    width = ml + cols * pw + (cols - 1) * gap_x + mr
    height = mt + rows * ph + (rows - 1) * gap_y + mb

    body: list[str] = [
        f'<text x="28" y="22" font-size="18" font-weight="bold">各模块关键端口雷电时域响应</text>',
    ]
    for idx, (case, port, _max_s, threshold) in enumerate(CRITICAL_WAVEFORMS):
        col, row = idx % cols, idx // cols
        ox = ml + col * (pw + gap_x)
        oy = mt + row * (ph + gap_y)
        t, src, resp = _read_waveform(case, port)
        if not t:
            body.append(f'<text x="{ox + pw/2}" y="{oy + ph/2}" font-size="11" text-anchor="middle">no data</text>')
            continue
        mod = PORT_MODULE.get(port, "?")
        color = MODULE_COLORS.get(mod, "#111827")
        body.append(f'<text x="{ox}" y="{oy - 6}" font-size="13" font-weight="bold" fill="{color}">{mod} — {port}</text>')

        t_min, t_max = 0.0, 12.0
        resp_vals = resp[: int(t_max / 10e-3 + 1)] if t else []
        y_min = min(resp_vals) * 1.2 if resp_vals else -0.05
        y_max_val = max(max(resp_vals) * 1.2, threshold * 1.4) if resp_vals else threshold * 1.4

        def _tx(t_us: float) -> float:
            return ox + (t_us - t_min) / (t_max - t_min) * pw

        def _ty(v: float) -> float:
            return oy + ph - (v - y_min) / (y_max_val - y_min) * ph

        body.append(f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" fill="#fafafa" stroke="#d1d5db"/>')

        zero_y = _ty(0.0)
        body.append(f'<line x1="{ox}" x2="{ox + pw}" y1="{zero_y:.1f}" y2="{zero_y:.1f}" stroke="#9ca3af" stroke-dasharray="4,3"/>')

        thresh_y = _ty(threshold)
        body.append(f'<line x1="{ox}" x2="{ox + pw}" y1="{thresh_y:.1f}" y2="{thresh_y:.1f}" stroke="#dc2626" stroke-dasharray="5,3"/>')
        body.append(f'<text x="{ox + pw - 4}" y="{thresh_y - 5}" font-size="9" fill="#dc2626" text-anchor="end">{threshold:.2f}V</text>')

        path_parts = []
        for i in range(len(t)):
            if t[i] > t_max:
                break
            cmd = "M" if i == 0 else "L"
            path_parts.append(f"{cmd}{_tx(t[i]):.1f},{_ty(resp[i]):.1f}")
        d = " ".join(path_parts)
        body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.6"/>')

        body.append(f'<text x="{ox + 4}" y="{oy + ph - 8}" font-size="9" fill="#6b7280">time / us</text>')

    _write_svg(FIG_DIR / "module_lightning_waveforms.svg", width, height, body)
    return "figures/digital_enclosure_field_sweep/module_lightning_waveforms.svg"


# ---------------------------------------------------------------------------
# Figure 2 — directional error response comparison
# ---------------------------------------------------------------------------

def fig_directional_comparison() -> str:
    summary = _read_summary()
    front = [r for r in summary if r["case"] == "front_vent"]
    if not front:
        return ""

    top_ports = sorted(front, key=lambda r: float(r["risk_ratio"]), reverse=True)[:12]
    n = len(top_ports)
    bar_h = 26
    gap = 8
    left_margin = 172
    right_margin = 100
    chart_w = 500
    width = left_margin + chart_w + right_margin
    height = 86 + n * (bar_h + gap) + 30

    pos_max = max(float(r["positive_peak_v"]) for r in top_ports) or 1.0
    neg_max = max(abs(float(r["negative_peak_v"])) for r in top_ports) or 1.0
    scale = chart_w / 2 / max(pos_max, neg_max)

    body: list[str] = [
        '<text x="28" y="24" font-size="18" font-weight="bold">前板开孔侧端口方向性响应对比</text>',
        f'<text x="{left_margin + chart_w/4:.0f}" y="68" font-size="10" fill="#ea580c" text-anchor="middle">正向 / V</text>',
        f'<text x="{left_margin + 3*chart_w/4:.0f}" y="68" font-size="10" fill="#2563eb" text-anchor="middle">负向 / V</text>',
        f'<line x1="{left_margin + chart_w/2:.0f}" x2="{left_margin + chart_w/2:.0f}" y1="56" y2="{56 + n*(bar_h+gap) + 10}" stroke="#d1d5db"/>',
    ]

    for i, row in enumerate(top_ports):
        y = 78 + i * (bar_h + gap)
        port = row["port_label"]
        polarity = ERROR_POLARITY.get(port, "positive")
        pos_v = float(row["positive_peak_v"])
        neg_v = abs(float(row["negative_peak_v"]))
        risk = float(row["risk_ratio"])
        mod = PORT_MODULE.get(port, "?")
        color = MODULE_COLORS.get(mod, "#111827")

        body.append(f'<text x="{left_margin - 8}" y="{y + bar_h/2 + 4}" font-size="11" fill="{color}" text-anchor="end">{mod}/{port}</text>')

        center_x = left_margin + chart_w / 2

        pos_w = pos_v * scale
        pos_fill = "#ea580c" if polarity == "positive" else "#fca5a5"
        pos_hatch = "" if polarity == "positive" else ' stroke-dasharray="3,3"'
        body.append(f'<rect x="{center_x:.1f}" y="{y:.1f}" width="{pos_w:.1f}" height="{bar_h}" fill="{pos_fill}" opacity="0.85"{pos_hatch}/>')
        body.append(f'<text x="{center_x + pos_w + 4:.1f}" y="{y + bar_h/2 + 4:.0f}" font-size="9" fill="#374151">{pos_v:.3e}</text>')

        neg_w = neg_v * scale
        neg_fill = "#2563eb" if polarity == "negative" else "#93c5fd"
        neg_hatch = "" if polarity == "negative" else ' stroke-dasharray="3,3"'
        body.append(f'<rect x="{center_x - neg_w:.1f}" y="{y:.1f}" width="{neg_w:.1f}" height="{bar_h}" fill="{neg_fill}" opacity="0.85"{neg_hatch}/>')
        body.append(f'<text x="{center_x - neg_w - 8:.1f}" y="{y + bar_h/2 + 4:.0f}" font-size="9" fill="#374151" text-anchor="end">{-neg_v:.3e}</text>')

        risk_text = "风险" if float(row["risk_ratio"]) < 1 else "越阈"
        body.append(f'<text x="{left_margin + chart_w + 12}" y="{y + bar_h/2 + 4:.0f}" font-size="9" fill="#6b7280">{risk_text} {risk:.1e}</text>')

    _write_svg(FIG_DIR / "directional_response_comparison.svg", width, height, body)
    return "figures/digital_enclosure_field_sweep/directional_response_comparison.svg"


# ---------------------------------------------------------------------------
# Figure 3 — S-parameter overlay for critical ports
# ---------------------------------------------------------------------------

def fig_s_parameter_overlay() -> str:
    critical = ["ACTUATOR_OUT", "I2C_SDA", "I2C_SCL", "SPI_MISO", "SPI_SCK", "SPI_MOSI", "SPI_CS", "ENABLE_LATCH_IN"]
    width, height = 820, 520
    ml, mr, mt, mb = 72, 30, 42, 52
    pw = width - ml - mr
    ph = height - mt - mb

    body: list[str] = [
        '<text x="28" y="24" font-size="18" font-weight="bold">前板开孔侧关键端口 S 参数频域叠加</text>',
    ]

    f_min, f_max = 0.001, 0.5
    log_s_min, log_s_max = -11, -3

    def _fx(freq_ghz: float) -> float:
        return ml + (math.log10(freq_ghz) - math.log10(f_min)) / (math.log10(f_max) - math.log10(f_min)) * pw

    def _sy(log_s: float) -> float:
        return mt + ph - (log_s - log_s_min) / (log_s_max - log_s_min) * ph

    body.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="#fafafa" stroke="#d1d5db"/>')

    for log_s_label in range(-11, -2):
        y = _sy(log_s_label)
        body.append(f'<line x1="{ml}" x2="{ml + pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        body.append(f'<text x="{ml - 6}" y="{y + 3}" font-size="9" fill="#9ca3af" text-anchor="end">1e{log_s_label}</text>')

    freq_ticks = [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5]
    for fg in freq_ticks:
        x = _fx(fg)
        body.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{mt}" y2="{mt + ph}" stroke="#e5e7eb"/>')
        body.append(f'<text x="{x:.1f}" y="{mt + ph + 14}" font-size="9" fill="#6b7280" text-anchor="middle">{fg:.3f}</text>')

    band_y = _sy(log_s_min)
    body.append(f'<line x1="{_fx(0.5):.1f}" x2="{_fx(0.5):.1f}" y1="{mt}" y2="{mt + ph}" stroke="#dc2626" stroke-dasharray="4,3" stroke-width="1.5"/>')
    body.append(f'<text x="{_fx(0.5):.1f}" y="{mt + 12}" font-size="9" fill="#dc2626" text-anchor="middle">0.5 GHz</text>')

    for port in critical:
        csv_path = sorted(RESULT_DIR.glob(f"front_vent_S*_17_{port}.csv"))
        if not csv_path:
            continue
        freqs, s_abs = [], []
        with csv_path[0].open("r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                fg = float(row["freq_ghz"])
                if fg < f_min or fg > f_max:
                    continue
                re = float(row["real"])
                im = float(row["imag"])
                s_val = math.sqrt(re * re + im * im)
                if s_val > 0:
                    freqs.append(fg)
                    s_abs.append(s_val)
        if not freqs:
            continue
        mod = PORT_MODULE.get(port, "?")
        color = MODULE_COLORS.get(mod, "#111827")
        path_parts = [f"M{_fx(freqs[0]):.1f},{_sy(max(log_s_min, math.log10(s_abs[0]))):.1f}"]
        for fg, sv in zip(freqs[1:], s_abs[1:]):
            path_parts.append(f"L{_fx(fg):.1f},{_sy(max(log_s_min, math.log10(sv))):.1f}")
        d = " ".join(path_parts)
        body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.5"/>')

        label_x = _fx(freqs[-1]) + 6
        label_y = _sy(max(log_s_min, math.log10(s_abs[-1])))
        body.append(f'<text x="{label_x:.1f}" y="{label_y + 4:.0f}" font-size="9" fill="{color}">{port}</text>')

    body.append(f'<text x="{ml + 4}" y="{mt + ph - 8}" font-size="10" fill="#6b7280">freq / GHz (log)</text>')
    body.append(f'<text x="14" y="{mt + ph/2:.0f}" font-size="10" fill="#6b7280" text-anchor="middle" transform="rotate(-90,14,{mt + ph/2:.0f})">|S(i,17)| (log)</text>')

    _write_svg(FIG_DIR / "s_parameter_overlay.svg", width, height, body)
    return "figures/digital_enclosure_field_sweep/s_parameter_overlay.svg"


# ---------------------------------------------------------------------------
# Figure 4 — risk summary matrix
# ---------------------------------------------------------------------------

def fig_risk_matrix() -> str:
    summary = _read_summary()
    if not summary:
        return ""

    ports_order = [
        "I2C_SDA", "SPI_MOSI", "SPI_SCK", "SPI_MISO", "SPI_CS",
        "ACTUATOR_OUT", "RESET_IN", "ENABLE_LATCH_IN",
        "BUS_PROTECTED_1", "BUS_PROTECTED_2", "BUS_RAW_1", "BUS_RAW_2",
        "GPIO_CMOS_INPUT", "GPIO_TTL_INPUT", "POWER_3V3_BUS", "I2C_SCL",
    ]
    cases_order = ["front_vent", "left_side", "top_side"]

    risk_map: dict[tuple[str, str], float] = {}
    for r in summary:
        port = r["port_label"]
        case = r["case"]
        risk_map[(case, port)] = float(r["risk_ratio"])

    cell_w, cell_h = 148, 30
    left_margin = 172
    top_margin = 72
    n_ports = len(ports_order)
    n_cases = len(cases_order)
    width = left_margin + n_cases * cell_w + 40
    height = top_margin + n_ports * cell_h + 48

    all_risks = [v for v in risk_map.values() if v > 0]
    log_min = math.log10(min(all_risks)) if all_risks else -6
    log_max = math.log10(max(all_risks)) if all_risks else -1

    def _risk_color(log_r: float) -> str:
        t = (log_r - log_min) / (log_max - log_min) if log_max > log_min else 0.5
        t = max(0, min(1, t))
        r = int(239 + t * 16)
        g = int(246 - t * 180)
        b = int(239 - t * 160)
        return f"#{r:02x}{g:02x}{b:02x}"

    body: list[str] = [
        '<text x="28" y="24" font-size="18" font-weight="bold">端口 × 源位置 雷电风险比矩阵</text>',
    ]
    for j, case in enumerate(cases_order):
        body.append(f'<text x="{left_margin + j*cell_w + cell_w/2:.0f}" y="{top_margin - 10}" font-size="12" font-weight="bold" text-anchor="middle">{case}</text>')
    for i, port in enumerate(ports_order):
        y = top_margin + i * cell_h
        mod = PORT_MODULE.get(port, "?")
        color = MODULE_COLORS.get(mod, "#111827")
        body.append(f'<text x="{left_margin - 8}" y="{y + cell_h/2 + 4:.0f}" font-size="11" fill="{color}" text-anchor="end">{port}</text>')
        for j, case in enumerate(cases_order):
            x = left_margin + j * cell_w
            risk = risk_map.get((case, port))
            if risk is None or risk <= 0:
                fill = "#f3f4f6"
                label = "-"
            else:
                fill = _risk_color(math.log10(risk))
                label = f"{risk:.1e}"
            body.append(f'<rect x="{x}" y="{y}" width="{cell_w - 6}" height="{cell_h - 4}" fill="{fill}" rx="3"/>')
            body.append(f'<text x="{x + cell_w/2 - 3:.0f}" y="{y + cell_h/2 + 4:.0f}" font-size="10" fill="#111827" text-anchor="middle">{label}</text>')

    _write_svg(FIG_DIR / "risk_summary_matrix.svg", width, height, body)
    return "figures/digital_enclosure_field_sweep/risk_summary_matrix.svg"


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    results: list[str] = []
    results.append(fig_module_waveforms())
    results.append(fig_directional_comparison())
    results.append(fig_s_parameter_overlay())
    results.append(fig_risk_matrix())
    for path in results:
        print(f"Wrote {FIG_DIR / Path(path).name}")


if __name__ == "__main__":
    main()
