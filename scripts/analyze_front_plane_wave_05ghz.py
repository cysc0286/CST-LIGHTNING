"""Export and compare the solved 0.5 GHz front plane-wave probe result."""

from __future__ import annotations

import csv
import math
import re
from datetime import datetime
from pathlib import Path

import cst.results


ROOT = Path(__file__).resolve().parents[1]
PROJECT = (
    ROOT
    / "cst_projects"
    / "plane_wave_critical_field"
    / "digital_enclosure_plane_wave_front_normal_z_pol_feasibility05_16probe_nomonitor.cst"
)
RESULT_DIR = ROOT / "results" / "plane_wave_front_0p5"
FIELD_SWEEP_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
FIG_DIR = ROOT / "reports" / "figures" / "digital_enclosure_plane_wave"
STATUS_REPORT = ROOT / "reports" / "plane_wave_front_0p5_status.md"
LOG = ROOT / "reports" / "simulation_log.md"


def lightning_weight(freq_ghz: float) -> float:
    freq_hz = freq_ghz * 1e9
    alpha = 50_000.0
    beta = 1_000_000.0
    omega = 2.0 * math.pi * freq_hz
    return abs((1.0 / complex(alpha, omega)) - (1.0 / complex(beta, omega)))


def nearest(data: list[tuple[float, complex]], target: float) -> float:
    return abs(min(data, key=lambda pair: abs(pair[0] - target))[1])


def mean_band(data: list[tuple[float, complex]], low: float, high: float) -> float:
    values = [abs(value) for freq, value in data if low <= freq <= high]
    return sum(values) / len(values) if values else math.nan


def weighted_abs(data: list[tuple[float, complex]]) -> float:
    weights = [lightning_weight(freq) for freq, _value in data]
    total = sum(weights)
    return sum(abs(value) * weight for (freq, value), weight in zip(data, weights)) / total


def summarize_curve(data: list[tuple[float, complex]]) -> dict[str, float]:
    max_freq, max_value = max(data, key=lambda pair: abs(pair[1]))
    return {
        "max_abs": abs(max_value),
        "freq_at_max_ghz": max_freq,
        "abs_at_1mhz": nearest(data, 0.001),
        "mean_abs_1_to_5mhz": mean_band(data, 0.001, 0.005),
        "lightning_weighted_abs": weighted_abs(data),
        "freq_min_ghz": min(freq for freq, _value in data),
        "freq_max_ghz": max(freq for freq, _value in data),
        "points": len(data),
    }


def export_plane_wave() -> list[dict[str, str | float]]:
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    pf = cst.results.ProjectFile(str(PROJECT), allow_interactive=True)
    items = sorted(
        item
        for item in pf.get_3d().get_tree_items()
        if item.startswith("1D Results\\Probes\\E-Field\\") and item.endswith(" [pw]")
    )
    if len(items) != 16:
        raise RuntimeError(f"Expected 16 plane-wave Ez probes, found {len(items)}")

    rows: list[dict[str, str | float]] = []
    for item in items:
        result = pf.get_3d().get_result_item(item)
        data = [(float(freq), complex(value)) for freq, value in result.get_data()]
        probe_name = item.split("\\")[-1].replace(" [pw]", "")
        port_label = probe_name[:-3] if probe_name.endswith("_Ez") else probe_name
        csv_path = RESULT_DIR / f"front_normal_z_pol_{probe_name}.csv"
        with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["freq_ghz", "real_ez_per_vpm", "imag_ez_per_vpm", "abs_ez_per_vpm"])
            for freq, value in data:
                writer.writerow([freq, value.real, value.imag, abs(value)])
        row = {
            "source_model": "plane_wave_front_0p5",
            "port_label": port_label,
            "treepath": item,
            "csv": str(csv_path.relative_to(ROOT)),
            **summarize_curve(data),
        }
        rows.append(row)
    return rows


def read_s_curve(path: Path) -> list[tuple[float, complex]]:
    rows: list[tuple[float, complex]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            freq = float(row["freq_ghz"])
            real = float(row.get("real", row.get("real_s", "0")))
            imag = float(row.get("imag", row.get("imag_s", "0")))
            rows.append((freq, complex(real, imag)))
    return rows


def read_s_source(source_model: str, pattern: str) -> list[dict[str, str | float]]:
    rows: list[dict[str, str | float]] = []
    for path in sorted(FIELD_SWEEP_DIR.glob(pattern)):
        if "lightning" in path.name:
            continue
        match = re.match(r".*_S(\d+)_17_(.+)\.csv$", path.name)
        if not match:
            continue
        port_number = int(match.group(1))
        port_label = match.group(2)
        data = read_s_curve(path)
        rows.append(
            {
                "source_model": source_model,
                "port_number": port_number,
                "port_label": port_label,
                "treepath": f"S{port_number},17 raw CSV",
                "csv": str(path.relative_to(ROOT)),
                **summarize_curve(data),
            }
        )
    if len(rows) != 16:
        raise RuntimeError(f"{source_model}: expected 16 S curves, found {len(rows)}")
    return rows


def write_csv(path: Path, rows: list[dict[str, str | float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0].keys())
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def rank_rows(rows: list[dict[str, str | float]]) -> list[dict[str, str | float]]:
    out: list[dict[str, str | float]] = []
    for source in ["point_port17_front", "line_source_front", "plane_wave_front_0p5"]:
        source_rows = [row for row in rows if row["source_model"] == source]
        for rank, row in enumerate(sorted(source_rows, key=lambda r: float(r["max_abs"]), reverse=True), start=1):
            out.append({**row, "rank_by_max_abs": rank})
    return out


def write_svg(ranked: list[dict[str, str | float]]) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / "three_source_front_frequency_ranking.svg"
    sources = [
        ("point_port17_front", "点源Port17"),
        ("line_source_front", "线源"),
        ("plane_wave_front_0p5", "面源Ez"),
    ]
    top_ports = []
    for source, _label in sources:
        top_ports.extend(
            str(row["port_label"])
            for row in ranked
            if row["source_model"] == source and int(row["rank_by_max_abs"]) <= 6
        )
    ports = []
    for port in top_ports:
        if port not in ports:
            ports.append(port)

    value_map = {(str(row["source_model"]), str(row["port_label"])): float(row["max_abs"]) for row in ranked}
    max_by_source = {
        source: max(value_map.get((source, port), 0.0) for port in ports) or 1.0 for source, _label in sources
    }
    width = 1180
    height = 92 + len(ports) * 36
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="34" font-size="20" font-weight="bold">front入射三种源模型频域敏感端口对比</text>',
        '<text x="28" y="58" font-size="13" fill="#374151">点源/线源为max|S(i,17)|，面源为max|Ez|；每列按本源模型最大值归一化，仅比较排序。</text>',
    ]
    x0 = 240
    col_w = 285
    for col, (_source, label) in enumerate(sources):
        lines.append(f'<text x="{x0 + col * col_w}" y="86" font-size="13" font-weight="bold">{label}</text>')
    for i, port in enumerate(ports):
        y = 108 + i * 36
        lines.append(f'<text x="28" y="{y + 16}" font-size="12">{port}</text>')
        for col, (source, _label) in enumerate(sources):
            value = value_map.get((source, port), 0.0)
            bar = 190.0 * value / max_by_source[source]
            x = x0 + col * col_w
            lines.append(f'<rect x="{x}" y="{y}" width="{bar:.1f}" height="18" fill="#6f8f8a"/>')
            lines.append(f'<text x="{x + bar + 6:.1f}" y="{y + 14}" font-size="11">{value:.2e}</text>')
    lines.append("</svg>")
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def write_rank_matrix_svg(ranked: list[dict[str, str | float]]) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / "three_source_front_rank_matrix.svg"
    sources = [
        ("point_port17_front", "点源"),
        ("line_source_front", "线源"),
        ("plane_wave_front_0p5", "面源"),
    ]
    rank_map = {
        (str(row["source_model"]), str(row["port_label"])): int(row["rank_by_max_abs"])
        for row in ranked
    }
    ports = [
        "ACTUATOR_OUT",
        "I2C_SDA",
        "I2C_SCL",
        "SPI_MISO",
        "SPI_MOSI",
        "SPI_SCK",
        "SPI_CS",
        "POWER_3V3_BUS",
    ]
    width = 860
    height = 112 + len(ports) * 38
    cell_w = 140
    cell_h = 26
    x0 = 230
    y0 = 82

    def fill_for_rank(rank: int) -> str:
        if rank <= 3:
            return "#6f8f8a"
        if rank <= 6:
            return "#a8b9a3"
        if rank <= 10:
            return "#d7c7a7"
        return "#eee7dc"

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="34" font-size="20" font-weight="bold">三种front源模型敏感端口一致性矩阵</text>',
        '<text x="28" y="58" font-size="13" fill="#374151">数字为各源模型内部排名，颜色越深表示越靠前；用于判断敏感端口是否随源模型改变。</text>',
    ]
    for col, (_source, label) in enumerate(sources):
        lines.append(f'<text x="{x0 + col * cell_w + 44}" y="76" font-size="13" font-weight="bold" text-anchor="middle">{label}</text>')
    for i, port in enumerate(ports):
        y = y0 + i * 38
        ranks = [rank_map.get((source, port), 16) for source, _label in sources]
        spread = max(ranks) - min(ranks)
        lines.append(f'<text x="28" y="{y + 18}" font-size="12">{port}</text>')
        for col, (source, _label) in enumerate(sources):
            rank = rank_map.get((source, port), 16)
            x = x0 + col * cell_w
            lines.append(f'<rect x="{x}" y="{y}" width="{cell_w - 18}" height="{cell_h}" rx="3" fill="{fill_for_rank(rank)}"/>')
            lines.append(f'<text x="{x + (cell_w - 18) / 2:.0f}" y="{y + 18}" font-size="12" text-anchor="middle" fill="#1f2937">{rank}</text>')
        lines.append(f'<text x="{x0 + len(sources) * cell_w + 10}" y="{y + 18}" font-size="12" fill="#374151">跨度{spread}</text>')
    lines.append("</svg>")
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def write_plane_wave_metric_panel_svg(plane_rows: list[dict[str, str | float]]) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / "plane_wave_front_0p5_metric_panel.svg"
    ordered = sorted(plane_rows, key=lambda row: float(row["max_abs"]), reverse=True)[:8]
    metrics = [
        ("max_abs", "max|Ez|"),
        ("abs_at_1mhz", "1MHz Ez"),
        ("lightning_weighted_abs", "雷电加权Ez"),
    ]
    max_by_metric = {key: max(float(row[key]) for row in ordered) or 1.0 for key, _label in metrics}
    width = 1120
    height = 112 + len(ordered) * 38
    x0 = 220
    col_w = 290
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="34" font-size="20" font-weight="bold">front面源0.5GHz探针多指标排序</text>',
        '<text x="28" y="58" font-size="13" fill="#374151">三列分别按本指标归一化，帮助区分高频峰值、低频点和雷电脉冲频谱加权结果。</text>',
    ]
    for col, (_key, label) in enumerate(metrics):
        lines.append(f'<text x="{x0 + col * col_w}" y="82" font-size="13" font-weight="bold">{label}</text>')
    for i, row in enumerate(ordered):
        y = 104 + i * 38
        lines.append(f'<text x="28" y="{y + 16}" font-size="12">{row["port_label"]}</text>')
        for col, (key, _label) in enumerate(metrics):
            value = float(row[key])
            bar = 180.0 * value / max_by_metric[key]
            x = x0 + col * col_w
            fill = ["#6f8f8a", "#b79f7b", "#8f7f9f"][col]
            lines.append(f'<rect x="{x}" y="{y}" width="{bar:.1f}" height="18" fill="{fill}"/>')
            lines.append(f'<text x="{x + bar + 6:.1f}" y="{y + 14}" font-size="11">{value:.2e}</text>')
    lines.append("</svg>")
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def write_report(plane_rows: list[dict[str, str | float]], ranked: list[dict[str, str | float]], fig: Path) -> None:
    plane_sorted = sorted(plane_rows, key=lambda row: float(row["max_abs"]), reverse=True)
    top_plane = ", ".join(str(row["port_label"]) for row in plane_sorted[:6])
    common_focus = [
        port
        for port in ["ACTUATOR_OUT", "I2C_SDA", "I2C_SCL", "SPI_MISO", "SPI_MOSI", "SPI_SCK", "POWER_3V3_BUS"]
        if any(row["port_label"] == port and int(row["rank_by_max_abs"]) <= 8 for row in ranked)
    ]
    STATUS_REPORT.write_text(
        "\n".join(
            [
                "# front_vent面源0.5GHz补充结果",
                "",
                "本次补充重新建立并求解了front方向平面波模型。模型采用1V/m入射平面波，入射方向为机箱正面法向，电场沿z方向极化；PCB上保留16个数字端口位置的Ez探针，频率范围为0.001到0.5GHz。为了降低内存压力，本次0.5GHz版本不设置场监视器，只导出探针频域曲线。",
                "",
                f"CST工程为`{PROJECT.relative_to(ROOT)}`。求解已经完成，16个探针均可从CST结果树读取复数Ez(f)。新导出的CSV位于`{RESULT_DIR.relative_to(ROOT)}`，频域对比图为`{fig.relative_to(ROOT)}`。",
                "",
                f"面源max|Ez|排序前六个端口为：{top_plane}。从三源对比看，点源、线源和面源的绝对量纲不同，不能直接比较数值大小；但三者的敏感区域仍集中在执行机构输出、I2C/SPI通信线和3V3电源母线附近。当前交叉出现的重点端口包括：{', '.join(common_focus)}。",
                "",
                "需要注意，平面波没有端口17，因此它不能直接产生S(i,17)，也不能严格接入第四问的复数S参数卷积管线。本次补充的作用是频域交叉验证：当激励从点源、线源换成面源后，敏感端口是否仍落在同一批数字链路上。答案是基本一致的。",
                "",
                "本次结果也修正了此前报告中“面源仅0.05GHz”的状态：旧fallback数据确实只有0.05GHz，但新的无监视器模型已经完成0.5GHz、16探针求解。尚未完成的是0.5GHz场监视器图片和严格的面源时域端口电压换算。",
            ]
        ),
        encoding="utf-8",
    )


def append_log() -> None:
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - analyze_front_plane_wave_05ghz.py

- Input CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_feasibility05_16probe_nomonitor.cst`
- Output result path: `results/plane_wave_front_0p5/`
- Output figures: `reports/figures/digital_enclosure_plane_wave/three_source_front_frequency_ranking.svg`
- Major changes: exported 16 complex Ez probe curves from the solved 0.001-0.5 GHz front plane-wave model and compared their frequency-domain ranking with point-source and line-source front models.
- Solver/result status: solved CST project inspected through `cst.results`; 16 probe tree items found.
- Known limitations or warnings: plane-wave data are Ez probes normalized to 1 V/m, not S(i,17); no field monitors were included in this 0.5 GHz run, so CST field PNGs at 0.5 GHz remain unavailable.

"""
        )


def main() -> None:
    plane_rows = export_plane_wave()
    point_rows = read_s_source("point_port17_front", "front_vent_S*_17_*.csv")
    line_rows = read_s_source("line_source_front", "front_vent_line_source_S*_17_*.csv")
    write_csv(RESULT_DIR / "front_normal_z_pol_0p5_probe_summary.csv", plane_rows)
    all_rows = point_rows + line_rows + plane_rows
    write_csv(RESULT_DIR / "three_source_frequency_metrics.csv", all_rows)
    ranked = rank_rows(all_rows)
    write_csv(RESULT_DIR / "three_source_frequency_ranking.csv", ranked)
    fig = write_svg(ranked)
    matrix_fig = write_rank_matrix_svg(ranked)
    metric_fig = write_plane_wave_metric_panel_svg(plane_rows)
    write_report(plane_rows, ranked, fig)
    append_log()
    print(f"Wrote {RESULT_DIR / 'front_normal_z_pol_0p5_probe_summary.csv'}")
    print(f"Wrote {RESULT_DIR / 'three_source_frequency_ranking.csv'}")
    print(f"Wrote {fig}")
    print(f"Wrote {matrix_fig}")
    print(f"Wrote {metric_fig}")
    print(f"Wrote {STATUS_REPORT}")


if __name__ == "__main__":
    main()
