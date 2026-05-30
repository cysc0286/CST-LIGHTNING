"""Create visual evidence for CST enclosure-PCB field-sweep results."""

from __future__ import annotations

import csv
import math
from pathlib import Path

import cst.results


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "cst_projects" / "field_sweep"
RESULT_DIR = ROOT / "results" / "field_sweep"
FIGURE_DIR = ROOT / "reports" / "figures" / "field_sweep"
REPORT = ROOT / "reports" / "field_sweep_analysis.md"

CASES = ["front_vent", "left_side", "top_side"]
PORTS = {
    1: "Vin",
    2: "Vout",
    3: "Vcc",
    4: "Base",
    5: "Collector",
    6: "Emitter",
}
COLORS = {
    "front_vent": "#dc2626",
    "left_side": "#2563eb",
    "top_side": "#16a34a",
    "Vin": "#2563eb",
    "Vout": "#dc2626",
    "Vcc": "#9333ea",
    "Base": "#16a34a",
    "Collector": "#f97316",
    "Emitter": "#64748b",
}


def read_all_sparams() -> dict[str, dict[str, list[tuple[float, float]]]]:
    data: dict[str, dict[str, list[tuple[float, float]]]] = {}
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        project_path = PROJECT_DIR / f"enclosure_pcb_{case}.cst"
        pf = cst.results.ProjectFile(str(project_path), allow_interactive=False)
        module = pf.get_3d()
        tree_items = module.get_tree_items("0D/1D")
        data[case] = {}
        for port_num, port_name in PORTS.items():
            match = None
            for item in tree_items:
                normalized = item.replace(" ", "")
                if f"S{port_num},7" in normalized or f"S{port_num}7" in normalized:
                    match = item
                    break
            if match is None:
                continue
            run_ids = module.get_run_ids(match)
            item = module.get_result_item(match, run_ids[-1] if run_ids else 0)
            points = []
            for freq, value in item.get_data():
                mag = abs(value) if isinstance(value, complex) else abs(float(value))
                points.append((float(freq), mag))
            data[case][port_name] = points
            write_curve_csv(case, port_name, points)
    return data


def write_curve_csv(case: str, port: str, points: list[tuple[float, float]]) -> None:
    path = RESULT_DIR / f"sparam_{case}_{port}.csv"
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["frequency_ghz", "abs_s_i7"])
        writer.writerows(points)


def max_table(data: dict[str, dict[str, list[tuple[float, float]]]]) -> dict[str, dict[str, tuple[float, float]]]:
    table: dict[str, dict[str, tuple[float, float]]] = {}
    for case, ports in data.items():
        table[case] = {}
        for port, points in ports.items():
            f, value = max(points, key=lambda pair: pair[1])
            table[case][port] = (value, f)
    return table


def svg_header(width: int, height: int) -> list[str]:
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<g font-family="Arial, sans-serif" fill="#111827">',
    ]


def write_svg(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines + ["</g>", "</svg>"]), encoding="utf-8")


def draw_axes(width: int, height: int, title: str, x_label: str, y_label: str) -> tuple[list[str], tuple[int, int, int, int]]:
    ml, mt, mr, mb = 76, 50, 28, 62
    pw, ph = width - ml - mr, height - mt - mb
    lines = svg_header(width, height)
    lines.append(f'<text x="{width/2}" y="26" text-anchor="middle" font-size="18">{title}</text>')
    lines.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#111827"/>')
    lines.append(f'<text x="{width/2}" y="{height-12}" text-anchor="middle" font-size="14">{x_label}</text>')
    lines.append(f'<text x="18" y="{height/2}" transform="rotate(-90 18 {height/2})" text-anchor="middle" font-size="14">{y_label}</text>')
    return lines, (ml, mt, pw, ph)


def make_heatmap(table: dict[str, dict[str, tuple[float, float]]]) -> None:
    ports = list(PORTS.values())
    values = [table[c][p][0] for c in CASES for p in ports]
    positive_values = [v for v in values if v > 0]
    min_log = math.floor(math.log10(min(positive_values))) if positive_values else -12
    max_log = math.ceil(math.log10(max(positive_values))) if positive_values else min_log + 1
    cell_w, cell_h = 118, 56
    width = 160 + cell_w * len(ports)
    height = 120 + cell_h * len(CASES)
    lines = svg_header(width, height)
    lines.append(f'<text x="{width/2}" y="26" text-anchor="middle" font-size="18">Max coupling heatmap: abs(S(i,7))</text>')
    for j, port in enumerate(ports):
        x = 140 + j * cell_w + cell_w / 2
        lines.append(f'<text x="{x}" y="70" text-anchor="middle" font-size="13">{port}</text>')
    for i, case in enumerate(CASES):
        y = 90 + i * cell_h + cell_h / 2
        lines.append(f'<text x="128" y="{y+4}" text-anchor="end" font-size="13">{case}</text>')
        for j, port in enumerate(ports):
            value = table[case][port][0]
            logv = math.log10(value) if value > 0 else min_log
            t = (logv - min_log) / max(max_log - min_log, 1)
            red = int(255 * t)
            blue = int(255 * (1 - t))
            color = f"#{red:02x}38{blue:02x}"
            x0 = 140 + j * cell_w
            y0 = 90 + i * cell_h
            lines.append(f'<rect x="{x0}" y="{y0}" width="{cell_w-4}" height="{cell_h-4}" fill="{color}" stroke="#ffffff"/>')
            lines.append(f'<text x="{x0+cell_w/2-2}" y="{y0+24}" text-anchor="middle" font-size="12" fill="white">{value:.2e}</text>')
            lines.append(f'<text x="{x0+cell_w/2-2}" y="{y0+42}" text-anchor="middle" font-size="11" fill="white">{table[case][port][1]:.3g} GHz</text>')
    lines.append(f'<text x="{width/2}" y="{height-18}" text-anchor="middle" font-size="12">Color scale is logarithmic; red means stronger coupling.</text>')
    write_svg(FIGURE_DIR / "max_coupling_heatmap.svg", lines)


def make_source_bar_chart(table: dict[str, dict[str, tuple[float, float]]]) -> None:
    ports = list(PORTS.values())
    width, height = 1000, 520
    lines, (ml, mt, pw, ph) = draw_axes(width, height, "Peak coupling by source location and PCB port", "PCB port", "max abs(S(i,7))")
    values = [table[c][p][0] for c in CASES for p in ports]
    positive_values = [v for v in values if v > 0]
    ymin = math.floor(math.log10(min(positive_values))) if positive_values else -12
    ymax = math.ceil(math.log10(max(positive_values))) if positive_values else ymin + 1
    for k in range(ymin, ymax + 1):
        y = mt + (ymax - k) / (ymax - ymin) * ph
        lines.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{ml+pw}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        lines.append(f'<text x="{ml-8}" y="{y+4:.1f}" text-anchor="end" font-size="12">1e{k}</text>')
    group_w = pw / len(ports)
    bar_w = group_w / 5
    for j, port in enumerate(ports):
        gx = ml + j * group_w
        lines.append(f'<text x="{gx+group_w/2}" y="{height-34}" text-anchor="middle" font-size="12">{port}</text>')
        for i, case in enumerate(CASES):
            value = table[case][port][0]
            logv = math.log10(value) if value > 0 else ymin
            y = mt + (ymax - logv) / (ymax - ymin) * ph
            x = gx + group_w * 0.24 + i * bar_w
            lines.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w*0.85:.1f}" height="{mt+ph-y:.1f}" fill="{COLORS[case]}"/>')
    for i, case in enumerate(CASES):
        x = ml + 18 + i * 190
        lines.append(f'<rect x="{x}" y="34" width="16" height="10" fill="{COLORS[case]}"/>')
        lines.append(f'<text x="{x+24}" y="44" font-size="13">{case}</text>')
    write_svg(FIGURE_DIR / "source_position_bar_chart.svg", lines)


def make_frequency_curves(data: dict[str, dict[str, list[tuple[float, float]]]]) -> None:
    for port in ["Base", "Collector", "Vout"]:
        width, height = 920, 500
        lines, (ml, mt, pw, ph) = draw_axes(width, height, f"{port} coupling spectrum from source port 7", "Frequency (GHz)", f"abs(S({port},7))")
        values = [v for case in CASES for _f, v in data[case][port]]
        positive_values = [v for v in values if v > 0]
        ymin = math.floor(math.log10(min(positive_values))) if positive_values else -12
        ymax = math.ceil(math.log10(max(positive_values))) if positive_values else ymin + 1
        xmin = min(data[CASES[0]][port], key=lambda p: p[0])[0]
        xmax = max(data[CASES[0]][port], key=lambda p: p[0])[0]

        def sx(freq: float) -> float:
            return ml + (freq - xmin) / (xmax - xmin) * pw

        def sy(value: float) -> float:
            return mt + (ymax - math.log10(max(value, 10**ymin))) / (ymax - ymin) * ph

        for k in range(ymin, ymax + 1):
            y = mt + (ymax - k) / (ymax - ymin) * ph
            lines.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{ml+pw}" y2="{y:.1f}" stroke="#e5e7eb"/>')
            lines.append(f'<text x="{ml-8}" y="{y+4:.1f}" text-anchor="end" font-size="12">1e{k}</text>')
        for i in range(6):
            x = ml + i * pw / 5
            freq = xmin + i * (xmax - xmin) / 5
            lines.append(f'<line x1="{x:.1f}" y1="{mt}" x2="{x:.1f}" y2="{mt+ph}" stroke="#f3f4f6"/>')
            lines.append(f'<text x="{x:.1f}" y="{height-34}" text-anchor="middle" font-size="12">{freq:.3g}</text>')
        for idx, case in enumerate(CASES):
            points = data[case][port]
            path = " ".join(f"{sx(f):.2f},{sy(v):.2f}" for f, v in points)
            lines.append(f'<polyline fill="none" stroke="{COLORS[case]}" stroke-width="2" points="{path}"/>')
            lx = ml + 18 + idx * 190
            lines.append(f'<line x1="{lx}" y1="36" x2="{lx+28}" y2="36" stroke="{COLORS[case]}" stroke-width="3"/>')
            lines.append(f'<text x="{lx+36}" y="40" font-size="13">{case}</text>')
        write_svg(FIGURE_DIR / f"spectrum_{port.lower()}.svg", lines)


def update_report(table: dict[str, dict[str, tuple[float, float]]]) -> None:
    fv = table["front_vent"]["Vout"][0]
    ls = table["left_side"]["Vout"][0]
    ts = table["top_side"]["Vout"][0]
    base_front = table["front_vent"]["Base"][0]
    collector_front = table["front_vent"]["Collector"][0]
    vout_front = table["front_vent"]["Vout"][0]
    lines = [
        "# 机箱内 PCB 外部源位置场耦合仿真",
        "",
        "## 方法",
        "",
        "将共射放大器 PCB 放入带前面板通风孔的 PEC 机箱内，外部等效雷电脉冲源用高阻离散端口表示。改变源位置，使用 CST 频域场求解器计算外部源端口 7 到 PCB 端口 1..6 的耦合。这里用 `max abs(S(i,7))` 表示某一源位置到某一 PCB 节点的最大频域耦合强度。",
        "",
        "## CST 模型视图",
        "",
        "三个工程均采用相同机箱和 PCB，只改变外部源位置。下图是源在前面板开孔侧时 CST 保存的模型视图。",
        "",
        "![front vent CST model](figures/field_sweep/front_vent_model_view.png)",
        "",
        "## 结论 1：开孔侧源是主要风险方向",
        "",
        f"Vout 端口的最大耦合在 `front_vent` 时为 `{fv:.3e}`，在 `left_side` 时为 `{ls:.3e}`，在 `top_side` 时为 `{ts:.3e}`。开孔侧分别约为左侧的 `{fv/ls:.2e}` 倍、上方的 `{fv/ts:.2e}` 倍。这个结论由热图和柱状图共同支撑。",
        "",
        "![max coupling heatmap](figures/field_sweep/max_coupling_heatmap.svg)",
        "",
        "![source position bar chart](figures/field_sweep/source_position_bar_chart.svg)",
        "",
        "## 结论 2：输出端和集电极节点比输入端更容易接收到场耦合",
        "",
        f"在 `front_vent` 情况下，Vout、Collector、Base 的峰值耦合分别为 `{vout_front:.3e}`、`{collector_front:.3e}`、`{base_front:.3e}`，明显高于 Vin 的 `{table['front_vent']['Vin'][0]:.3e}`。这说明在当前几何中，右侧输出走线、集电极走线和基极偏置区域是优先观察对象。",
        "",
        "![collector spectrum](figures/field_sweep/spectrum_collector.svg)",
        "",
        "![base spectrum](figures/field_sweep/spectrum_base.svg)",
        "",
        "## 结论 3：Vout 的耦合存在位置相关的频率峰值",
        "",
        f"`front_vent` 下 Vout 峰值出现在 `{table['front_vent']['Vout'][1]:.4g} GHz` 附近，而左侧和上方的峰值在本次扫频上限附近。这个差异说明开孔耦合不是单纯的距离效应，还与孔缝、机箱腔体和 PCB 走线构成的频率选择性通道有关。",
        "",
        "![vout spectrum](figures/field_sweep/spectrum_vout.svg)",
        "",
        "## 数值汇总",
        "",
        "| 源位置 | PCB端口 | max abs(S(i,7)) | 峰值频率/GHz |",
        "|---|---|---:|---:|",
    ]
    for case in CASES:
        for port in PORTS.values():
            value, freq = table[case][port]
            lines.append(f"| {case} | {port} | {value:.4e} | {freq:.4g} |")
    lines.extend(
        [
            "",
            "## 局限性与下一步",
            "",
            "- 当前结果是 CST 频域场求解器的 S 参数耦合，不是最终雷电脉冲时域波形。",
            "- 下一步应将 `S(i,7)` 与中期报告双指数雷电流频谱相乘并反变换，得到 Base、Collector、Vout 的时域响应。",
            "- 如果要进一步增强可信度，应增加网格收敛检查、扩展频率上限，并用线源/面源替代当前高阻离散端口源。",
        ]
    )
    REPORT.write_text("\n".join(lines), encoding="utf-8-sig")


def main() -> None:
    data = read_all_sparams()
    table = max_table(data)
    make_heatmap(table)
    make_source_bar_chart(table)
    make_frequency_curves(data)
    update_report(table)
    print(f"Wrote report: {REPORT}")
    print(f"Wrote figures under: {FIGURE_DIR}")


if __name__ == "__main__":
    main()
