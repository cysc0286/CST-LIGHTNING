"""Post-process exported front_vent waveforms with simplified protection models.

This is a reproducible Phase 6/7 framework while direct CST TD and Design
Studio transient results are unavailable. It does not claim SPICE accuracy:
the input waveforms come from the existing CST S-parameter FFT convolution, and
the protection elements are transparent first-order engineering models.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WAVEFORM_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "lightning_waveforms"
RESULT_DIR = ROOT / "results" / "protection"
TVS_FIG_DIR = ROOT / "reports" / "figures" / "tvs_protection"
COMP_FIG_DIR = ROOT / "reports" / "figures" / "protection_comprehensive"
TVS_REPORT = ROOT / "reports" / "tvs_protection_summary.md"
COMP_REPORT = ROOT / "reports" / "protection_comprehensive_report.md"
LOG = ROOT / "reports" / "simulation_log.md"


@dataclass(frozen=True)
class PortCase:
    port: int
    label: str
    idle_v: float
    threshold_low_v: float
    threshold_high_v: float
    load_ohm: float
    tvs_name: str
    tvs_vbr_v: float
    tvs_negative_clamp_v: float
    tvs_rdyn_ohm: float
    tvs_cj_pf: float


PORT_CASES = [
    PortCase(5, "I2C_SDA", 3.3, 0.99, 5.5, 1000.0, "PESD5V0S1BA", 5.0, -0.7, 1.0, 100.0),
    PortCase(6, "I2C_SCL", 3.3, 0.99, 5.5, 1000.0, "PESD5V0S1BA", 5.0, -0.7, 1.0, 100.0),
    PortCase(13, "SPI_MOSI", 0.0, -0.3, 2.31, 1000.0, "SMBJ5.0A", 5.0, -0.7, 1.0, 100.0),
    PortCase(12, "POWER_3V3_BUS", 3.3, 3.0, 3.6, 10.0, "SMBJ5.0A", 5.0, -0.7, 1.0, 100.0),
    PortCase(7, "RESET_IN", 3.3, 0.99, 5.5, 1000.0, "PESD5V0S1BA simplified", 5.0, -0.7, 1.0, 100.0),
]


def waveform_path(case: PortCase) -> Path:
    return WAVEFORM_DIR / f"front_vent_S{case.port}_17_{case.label}_lightning.csv"


def read_waveform(path: Path) -> tuple[list[float], list[float]]:
    times_us: list[float] = []
    disturbance_v: list[float] = []
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            times_us.append(float(row["time_s"]) * 1e6)
            disturbance_v.append(float(row["response_v"]))
    return times_us, disturbance_v


def rc_lowpass(values: list[float], times_us: list[float], resistance_ohm: float, capacitance_pf: float, initial: float) -> list[float]:
    if not values:
        return []
    tau_s = resistance_ohm * capacitance_pf * 1e-12
    if tau_s <= 0:
        return values[:]
    out = [initial]
    for index in range(1, len(values)):
        dt_s = max((times_us[index] - times_us[index - 1]) * 1e-6, 0.0)
        alpha = dt_s / (tau_s + dt_s)
        out.append(out[-1] + alpha * (values[index] - out[-1]))
    return out


def tvs_clamp(value: float, case: PortCase) -> float:
    positive = case.tvs_vbr_v
    negative = case.tvs_negative_clamp_v
    divider = case.tvs_rdyn_ohm / (case.tvs_rdyn_ohm + case.load_ohm)
    if value > positive:
        return positive + (value - positive) * divider
    if value < negative:
        return negative + (value - negative) * divider
    return value


def apply_tvs(values: list[float], case: PortCase) -> list[float]:
    return [tvs_clamp(value, case) for value in values]


def stats(case: PortCase, baseline: list[float], protected: list[float], method: str) -> dict[str, str | float | int]:
    base_dev = [value - case.idle_v for value in baseline]
    prot_dev = [value - case.idle_v for value in protected]
    base_peak = max((abs(value) for value in base_dev), default=0.0)
    prot_peak = max((abs(value) for value in prot_dev), default=0.0)
    reduction = 0.0 if base_peak == 0 else 1.0 - prot_peak / base_peak
    base_min = min(baseline) if baseline else math.nan
    base_max = max(baseline) if baseline else math.nan
    prot_min = min(protected) if protected else math.nan
    prot_max = max(protected) if protected else math.nan
    logic_ok = prot_min >= case.threshold_low_v and prot_max <= case.threshold_high_v
    return {
        "port": case.port,
        "label": case.label,
        "method": method,
        "tvs_name": case.tvs_name,
        "baseline_peak_disturbance_v": base_peak,
        "protected_peak_disturbance_v": prot_peak,
        "peak_reduction_ratio": reduction,
        "baseline_min_v": base_min,
        "baseline_max_v": base_max,
        "protected_min_v": prot_min,
        "protected_max_v": prot_max,
        "threshold_low_v": case.threshold_low_v,
        "threshold_high_v": case.threshold_high_v,
        "within_logic_window_after": 1 if logic_ok else 0,
    }


def polyline(xs: list[float], ys: list[float], xmin: float, xmax: float, ymin: float, ymax: float, left: int, top: int, width: int, height: int) -> str:
    if not xs:
        return ""
    def sx(x: float) -> float:
        return left + (x - xmin) / (xmax - xmin) * width if xmax != xmin else left
    def sy(y: float) -> float:
        return top + (ymax - y) / (ymax - ymin) * height if ymax != ymin else top + height / 2
    parts = [f"M {sx(xs[0]):.2f} {sy(ys[0]):.2f}"]
    parts.extend(f"L {sx(x):.2f} {sy(y):.2f}" for x, y in zip(xs[1:], ys[1:]))
    return " ".join(parts)


def write_waveform_svg(path: Path, title: str, times_us: list[float], series: list[tuple[str, list[float], str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width, height = 920, 430
    left, top, plot_w, plot_h = 70, 42, 810, 315
    all_y = [value for _name, values, _color in series for value in values]
    xmin, xmax = min(times_us), max(times_us)
    ymin, ymax = min(all_y), max(all_y)
    pad = max((ymax - ymin) * 0.08, 0.01)
    ymin -= pad
    ymax += pad
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="25" font-family="Arial" font-size="18" fill="#111827">{title}</text>',
        f'<line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" stroke="#374151"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" stroke="#374151"/>',
        f'<text x="{left + plot_w / 2 - 35:.0f}" y="404" font-family="Arial" font-size="13" fill="#374151">time (us)</text>',
        f'<text x="16" y="{top + plot_h / 2:.0f}" font-family="Arial" font-size="13" fill="#374151" transform="rotate(-90 16,{top + plot_h / 2:.0f})">node voltage (V)</text>',
    ]
    legend_y = 55
    for index, (name, values, color) in enumerate(series):
        d = polyline(times_us, values, xmin, xmax, ymin, ymax, left, top, plot_w, plot_h)
        lines.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.7"/>')
        y = legend_y + 22 * index
        lines.append(f'<line x1="690" y1="{y}" x2="720" y2="{y}" stroke="{color}" stroke-width="2"/>')
        lines.append(f'<text x="728" y="{y+4}" font-family="Arial" font-size="13" fill="#111827">{name}</text>')
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_summary_csv(path: Path, rows: list[dict[str, str | float | int]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_heatmap_svg(path: Path, rows: list[dict[str, float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    r_values = sorted({int(row["r_ohm"]) for row in rows})
    c_values = sorted({int(row["c_pf"]) for row in rows})
    lookup = {(int(row["r_ohm"]), int(row["c_pf"])): float(row["peak_reduction_ratio"]) for row in rows}
    cell = 72
    width = 150 + cell * len(c_values)
    height = 110 + cell * len(r_values)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">', '<rect width="100%" height="100%" fill="white"/>']
    parts.append('<text x="32" y="28" font-family="Arial" font-size="18" fill="#111827">I2C_SDA RC peak reduction</text>')
    for j, c in enumerate(c_values):
        parts.append(f'<text x="{125+j*cell}" y="68" font-family="Arial" font-size="13" fill="#374151">{c} pF</text>')
    for i, r in enumerate(r_values):
        parts.append(f'<text x="38" y="{105+i*cell}" font-family="Arial" font-size="13" fill="#374151">{r} ohm</text>')
        for j, c in enumerate(c_values):
            value = lookup[(r, c)]
            shade = int(245 - max(0.0, min(value, 1.0)) * 150)
            fill = f"rgb({shade},{max(90, shade)},245)"
            x = 120 + j * cell
            y = 82 + i * cell
            parts.append(f'<rect x="{x}" y="{y}" width="{cell-4}" height="{cell-4}" fill="{fill}" stroke="#d1d5db"/>')
            parts.append(f'<text x="{x+13}" y="{y+39}" font-family="Arial" font-size="14" fill="#111827">{value*100:.1f}%</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def md_table(rows: list[dict[str, str | float | int]]) -> list[str]:
    lines = [
        "| Port | Label | Method | Baseline peak V | Protected peak V | Reduction | Logic window after |",
        "|---:|---|---|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['port']} | {row['label']} | {row['method']} | "
            f"{float(row['baseline_peak_disturbance_v']):.6g} | {float(row['protected_peak_disturbance_v']):.6g} | "
            f"{float(row['peak_reduction_ratio']) * 100:.2f}% | {'yes' if int(row['within_logic_window_after']) else 'no'} |"
        )
    return lines


def main() -> int:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tvs_rows: list[dict[str, str | float | int]] = []
    rc_rows: list[dict[str, str | float | int]] = []
    rc_sweep: list[dict[str, float]] = []
    generated_figures: list[Path] = []
    missing: list[str] = []

    waveforms: dict[int, tuple[list[float], list[float], PortCase]] = {}
    for case in PORT_CASES:
        path = waveform_path(case)
        if not path.exists():
            missing.append(str(path.relative_to(ROOT)))
            continue
        times, disturbance = read_waveform(path)
        node = [case.idle_v + value for value in disturbance]
        waveforms[case.port] = (times, node, case)
        tvs = apply_tvs(node, case)
        tvs_rows.append(stats(case, node, tvs, "simplified TVS clamp"))
        out_csv = RESULT_DIR / "waveforms" / f"front_vent_port{case.port:02d}_{case.label}_tvs.csv"
        write_summary_csv(
            out_csv,
            [
                {"time_us": t, "baseline_v": b, "tvs_v": p}
                for t, b, p in zip(times, node, tvs)
            ],
        )
        fig = TVS_FIG_DIR / f"front_vent_port{case.port:02d}_{case.label}_tvs.svg"
        write_waveform_svg(fig, f"{case.label}: baseline vs TVS", times, [("baseline", node, "#2563eb"), ("TVS", tvs, "#dc2626")])
        generated_figures.append(fig)

    if 5 in waveforms:
        times, node, case = waveforms[5]
        for r in [47.0, 100.0, 220.0]:
            for c in [47.0, 100.0, 470.0]:
                filtered = rc_lowpass(node, times, r, c, node[0])
                row = stats(case, node, filtered, f"RC {r:g} ohm / {c:g} pF")
                rc_rows.append(row)
                rc_sweep.append({"r_ohm": r, "c_pf": c, "peak_reduction_ratio": float(row["peak_reduction_ratio"])})
        tvs = apply_tvs(node, case)
        rc = rc_lowpass(node, times, 100.0, 100.0, node[0])
        tvs_rc = apply_tvs(rc_lowpass(node, times, 100.0, 100.0, node[0]), case)
        comp_rows = [
            stats(case, node, node, "none"),
            stats(case, node, tvs, "TVS only"),
            stats(case, node, rc, "RC only 100 ohm / 100 pF"),
            stats(case, node, tvs_rc, "TVS + RC 100 ohm / 100 pF"),
        ]
        rc_rows.extend(comp_rows)
        fig = COMP_FIG_DIR / "front_vent_I2C_SDA_none_tvs_rc_tvsrc.svg"
        write_waveform_svg(
            fig,
            "I2C_SDA comprehensive protection comparison",
            times,
            [
                ("none", node, "#111827"),
                ("TVS", tvs, "#dc2626"),
                ("RC", rc, "#2563eb"),
                ("TVS+RC", tvs_rc, "#059669"),
            ],
        )
        generated_figures.append(fig)
        heatmap = COMP_FIG_DIR / "front_vent_I2C_SDA_rc_sweep_heatmap.svg"
        write_heatmap_svg(heatmap, rc_sweep)
        generated_figures.append(heatmap)

    write_summary_csv(RESULT_DIR / "tvs_protection_summary.csv", tvs_rows)
    write_summary_csv(RESULT_DIR / "rc_sweep_i2c_sda.csv", rc_sweep)
    write_summary_csv(RESULT_DIR / "protection_comprehensive_summary.csv", rc_rows)

    TVS_REPORT.write_text(
        "\n".join(
            [
                "# Phase 6 TVS 防护效果量化表",
                "",
                f"- 生成时间：{now}",
                "- 数据来源：`results/digital_enclosure_field_sweep/lightning_waveforms/front_vent_*_lightning.csv`，即 CST 频域 S 参数 FFT 卷积波形。",
                "- 模型边界：这是简化 TVS 后处理框架，不是 CST Design Studio SPICE 瞬态仿真结果。",
                "- TVS 模型：正向击穿钳位 `V_BR=5 V`，负向钳位 `-0.7 V`，动态电阻 `1 ohm`，结电容参数记录为 `100 pF` 但本轮未做非线性电容微分方程求解。",
                "",
                *md_table(tvs_rows),
                "",
                "## 输出图件",
                "",
                *[f"- `{fig.relative_to(ROOT)}`" for fig in generated_figures if "tvs_protection" in str(fig)],
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    COMP_REPORT.write_text(
        "\n".join(
            [
                "# Phase 7 RC 滤波与综合防护",
                "",
                f"- 生成时间：{now}",
                "- 数据来源同 Phase 6，当前仅对 I2C_SDA 做 RC 参数扫描和 TVS+RC 组合比较。",
                "- 模型边界：一阶 RC 后处理用于筛选参数趋势；最终定量仍应在 Design Studio 或 CST 场路联合环境中复核。",
                "",
                "## I2C_SDA RC/综合方案汇总",
                "",
                *md_table([row for row in rc_rows if int(row["port"]) == 5]),
                "",
                "## 输出文件",
                "",
                "- `results/protection/rc_sweep_i2c_sda.csv`",
                "- `results/protection/protection_comprehensive_summary.csv`",
                *[f"- `{fig.relative_to(ROOT)}`" for fig in generated_figures if "protection_comprehensive" in str(fig)],
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Phase 6/7] TVS 与 RC 防护后处理框架\n"
            f"- 做了什么：基于已有 front_vent 端口波形，对 I2C_SDA/I2C_SCL/SPI_MOSI/POWER_3V3_BUS/RESET_IN 应用简化 TVS 模型；对 I2C_SDA 扫描 RC 与 TVS+RC 组合。\n"
            f"- 成功/失败：成功生成 TVS 汇总 {len(tvs_rows)} 条、RC/综合汇总 {len(rc_rows)} 条；缺失输入 {len(missing)} 个。\n"
            f"- 输出文件路径：`reports/tvs_protection_summary.md`，`reports/protection_comprehensive_report.md`，`results/protection/`，`reports/figures/tvs_protection/`，`reports/figures/protection_comprehensive/`\n"
            f"- 发现的问题：本轮是基于 S 参数 FFT 卷积波形的简化后处理，不替代 Design Studio/SPICE 瞬态仿真。\n"
        )

    print(f"tvs_rows={len(tvs_rows)} rc_rows={len(rc_rows)} missing={len(missing)}")
    for item in missing:
        print(f"missing: {item}")
    return 0 if not missing and tvs_rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
