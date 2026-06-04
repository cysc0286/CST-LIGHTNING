"""Create logic-misread visualizations from lightning time-domain results."""

from __future__ import annotations

import csv
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
SUMMARY = RESULT_DIR / "lightning_time_domain_summary_scale1p3.csv"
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


def fmt_plain(value: float) -> str:
    if abs(value) >= 1:
        return f"{value:.2f}".rstrip("0").rstrip(".")
    if abs(value) >= 0.01:
        return f"{value:.3f}".rstrip("0").rstrip(".")
    return f"{value:.4f}".rstrip("0").rstrip(".")


def write_waveform_svg(rows: list[dict[str, str]]) -> None:
    rows = [row for row in rows if row.get("case") == "front_vent"]
    top = sorted(rows, key=lambda row: float(row["risk_ratio"]), reverse=True)[:12]
    width, height = 1100, 660
    left, top_y, plot_w, plot_h = 82, 50, 860, 330
    t_max = 50.0
    y_max = max(max(float(row["error_direction_peak_v"]), float(row["threshold_margin_v"])) for row in top) * 1.12
    colors = [
        "#A65F5B",
        "#2563eb",
        "#047857",
        "#7c3aed",
        "#d97706",
        "#0891b2",
        "#be123c",
        "#4d7c0f",
        "#9333ea",
        "#0f766e",
        "#6b7280",
        "#b45309",
    ]
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<rect x="{left}" y="{top_y}" width="{plot_w}" height="{plot_h}" fill="#f8fafc" stroke="#cbd5e1"/>',
    ]
    for tick in range(0, 6):
        t = tick * 10
        x = left + plot_w * t / t_max
        body.append(f'<line x1="{x:.1f}" y1="{top_y}" x2="{x:.1f}" y2="{top_y + plot_h}" stroke="#e5e7eb"/>')
        body.append(f'<text x="{x - 8:.1f}" y="{top_y + plot_h + 28}" font-size="11">{t}</text>')
    for tick in range(0, 6):
        v = y_max * tick / 5
        y = top_y + plot_h - plot_h * v / y_max
        body.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        body.append(f'<text x="28" y="{y + 4:.1f}" font-size="11">{v:.1f} V</text>')
    threshold = float(top[0]["threshold_margin_v"])
    y_thr = top_y + plot_h - plot_h * threshold / y_max
    body.append(f'<line x1="{left}" y1="{y_thr:.1f}" x2="{left + plot_w}" y2="{y_thr:.1f}" stroke="#111827" stroke-dasharray="6 4"/>')
    body.append(f'<text x="{left + plot_w + 12}" y="{y_thr + 4:.1f}" font-size="12" fill="#111827">阈值 {threshold:.2f} V</text>')
    for idx, row in enumerate(top):
        wave = read_waveform(ROOT / row["waveform_csv"], row.get("error_polarity", "positive"))
        sampled = [item for item in wave if item[0] <= t_max][::12]
        points = [(left + plot_w * t / t_max, top_y + plot_h - plot_h * v / y_max) for t, v in sampled]
        color = colors[idx % len(colors)]
        body.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{polyline(points)}"/>')
        col = idx % 3
        row_idx = idx // 3
        lx = 90 + col * 330
        ly = top_y + plot_h + 82 + row_idx * 36
        body.append(f'<rect x="{lx}" y="{ly}" width="14" height="14" fill="{color}"/>')
        body.append(
            f'<text x="{lx + 20}" y="{ly + 12}" font-size="12">'
            f'{idx + 1}. {row["port_label"]}: {fmt_plain(float(row["error_direction_peak_v"]))} V'
            f'</text>'
        )
    body.append(f'<text x="{left + plot_w/2 - 45:.1f}" y="{top_y + plot_h + 58}" font-size="12">时间 / us</text>')
    body.append("</svg>")
    (FIG_DIR / "lightning_logic_threshold_waveforms.svg").write_text("\n".join(body), encoding="utf-8")


def write_risk_svg(rows: list[dict[str, str]]) -> None:
    rows = [row for row in rows if row.get("case") == "front_vent"]
    ordered = sorted(rows, key=lambda row: float(row["risk_ratio"]), reverse=True)[:16]
    width, height = 980, 76 + len(ordered) * 36
    max_ratio = max(float(row["risk_ratio"]) for row in ordered) or 1.0
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]
    axis_x = 280 + 650 / max(1.0, max_ratio)
    body.append(f'<line x1="{axis_x:.1f}" y1="36" x2="{axis_x:.1f}" y2="{height - 30}" stroke="#111827" stroke-dasharray="5 4"/>')
    body.append(f'<text x="{axis_x - 18:.1f}" y="30" font-size="11">1.0</text>')
    for idx, row in enumerate(ordered):
        y = 46 + idx * 36
        ratio = float(row["risk_ratio"])
        bar = min(650, 650 * ratio / max(1.0, max_ratio))
        fill = "#A65F5B" if ratio >= 1.0 else "#6F86A6"
        body.append(f'<text x="28" y="{y + 15}" font-size="12">{row["port_label"]}</text>')
        body.append(f'<rect x="280" y="{y}" width="{bar:.1f}" height="20" fill="{fill}"/>')
        body.append(f'<text x="{288 + bar:.1f}" y="{y + 15}" font-size="12">{fmt_plain(ratio)}</text>')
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
