"""Create logic-misread visualizations from lightning time-domain results."""

from __future__ import annotations

import csv
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
SUMMARY = RESULT_DIR / "lightning_time_domain_summary.csv"
FIG_DIR = ROOT / "reports" / "figures" / "digital_enclosure_field_sweep"


def read_summary() -> list[dict[str, str]]:
    with SUMMARY.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def error_metric(value: float, polarity: str) -> float:
    if polarity == "negative":
        return max(0.0, -value)
    if polarity == "absolute":
        return abs(value)
    return max(0.0, value)


def read_waveform(path: Path, polarity: str) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            out.append((float(row["time_s"]) * 1e6, error_metric(float(row["response_v"]), polarity)))
    return out


def polyline(points: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def write_waveform_svg(rows: list[dict[str, str]]) -> None:
    top = sorted(rows, key=lambda row: float(row["risk_ratio"]), reverse=True)[:4]
    width, height = 980, 430
    left, top_y, plot_w, plot_h = 80, 72, 790, 250
    t_max = 50.0
    y_max = max(max(float(row["error_direction_peak_v"]), float(row["threshold_margin_v"])) for row in top) * 1.12
    colors = ["#A65F5B", "#6F86A6", "#7D9A89", "#8C7AA9"]
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="30" font-size="20" font-weight="bold">雷电脉冲错误方向响应与逻辑阈值距离</text>',
        f'<rect x="{left}" y="{top_y}" width="{plot_w}" height="{plot_h}" fill="#f8fafc" stroke="#cbd5e1"/>',
    ]
    for tick in range(0, 6):
        t = tick * 10
        x = left + plot_w * t / t_max
        body.append(f'<line x1="{x:.1f}" y1="{top_y}" x2="{x:.1f}" y2="{top_y + plot_h}" stroke="#e5e7eb"/>')
        body.append(f'<text x="{x - 8:.1f}" y="{top_y + plot_h + 22}" font-size="11">{t}</text>')
    for tick in range(0, 6):
        v = y_max * tick / 5
        y = top_y + plot_h - plot_h * v / y_max
        body.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        body.append(f'<text x="28" y="{y + 4:.1f}" font-size="11">{v:.1f} V</text>')
    threshold = float(top[0]["threshold_margin_v"])
    y_thr = top_y + plot_h - plot_h * threshold / y_max
    body.append(f'<line x1="{left}" y1="{y_thr:.1f}" x2="{left + plot_w}" y2="{y_thr:.1f}" stroke="#111827" stroke-dasharray="6 4"/>')
    body.append(f'<text x="{left + plot_w + 12}" y="{y_thr + 4:.1f}" font-size="12" fill="#111827">阈值 {threshold:.2f} V</text>')
    legend_y = 350
    for idx, row in enumerate(top):
        wave = read_waveform(ROOT / row["waveform_csv"], row.get("error_polarity", "positive"))
        sampled = [item for item in wave if item[0] <= t_max][::12]
        points = [(left + plot_w * t / t_max, top_y + plot_h - plot_h * v / y_max) for t, v in sampled]
        color = colors[idx]
        body.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{polyline(points)}"/>')
        lx = 80 + idx * 220
        body.append(f'<rect x="{lx}" y="{legend_y}" width="14" height="14" fill="{color}"/>')
        body.append(f'<text x="{lx + 20}" y="{legend_y + 12}" font-size="12">{row["port_label"]}: error peak {float(row["error_direction_peak_v"]):.3g} V</text>')
    body.append(f'<text x="{left + plot_w/2 - 45:.1f}" y="{top_y + plot_h + 44}" font-size="12">时间 / us</text>')
    body.append("</svg>")
    (FIG_DIR / "lightning_logic_threshold_waveforms.svg").write_text("\n".join(body), encoding="utf-8")


def write_risk_svg(rows: list[dict[str, str]]) -> None:
    ordered = sorted(rows, key=lambda row: float(row["risk_ratio"]), reverse=True)[:16]
    width, height = 980, 100 + len(ordered) * 36
    max_ratio = max(float(row["risk_ratio"]) for row in ordered) or 1.0
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="30" font-size="20" font-weight="bold">端口逻辑误判风险比排序</text>',
    ]
    axis_x = 760
    body.append(f'<line x1="{axis_x}" y1="70" x2="{axis_x}" y2="{height - 30}" stroke="#111827" stroke-dasharray="5 4"/>')
    body.append(f'<text x="{axis_x - 18}" y="66" font-size="11">1.0</text>')
    for idx, row in enumerate(ordered):
        y = 82 + idx * 36
        ratio = float(row["risk_ratio"])
        bar = min(650, 650 * ratio / max(1.0, max_ratio))
        fill = "#A65F5B" if ratio >= 1.0 else "#6F86A6"
        body.append(f'<text x="28" y="{y + 15}" font-size="12">{row["case"]}/{row["port_label"]}</text>')
        body.append(f'<rect x="280" y="{y}" width="{bar:.1f}" height="20" fill="{fill}"/>')
        body.append(f'<text x="{288 + bar:.1f}" y="{y + 15}" font-size="12">{ratio:.3g}</text>')
    body.append("</svg>")
    (FIG_DIR / "lightning_logic_risk_ratio.svg").write_text("\n".join(body), encoding="utf-8")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    rows = read_summary()
    write_waveform_svg(rows)
    write_risk_svg(rows)
    print("Wrote lightning logic visualizations")


if __name__ == "__main__":
    main()
