"""Export and visualize reduced plane-wave probe results."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

import cst.results


ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results" / "digital_enclosure_plane_wave"
FIG_DIR = ROOT / "reports" / "figures" / "digital_enclosure_plane_wave"
SOURCE_CASE = "front_normal_z_pol"


def lightning_weight(freq_ghz: float) -> float:
    freq_hz = freq_ghz * 1e9
    alpha = 50_000.0
    beta = 1_000_000.0
    omega = 2.0 * math.pi * freq_hz
    return abs((1.0 / complex(alpha, omega)) - (1.0 / complex(beta, omega)))


def fmt(value: float, digits: int = 3) -> str:
    if math.isnan(value):
        return "-"
    return f"{value:.{digits}g}"


def read_probe_items(project_path: Path) -> list[str]:
    project = cst.results.ProjectFile(str(project_path), allow_interactive=True)
    items = list(project.get_3d().get_tree_items())
    return sorted(item for item in items if item.startswith("1D Results\\Probes\\E-Field\\") and item.endswith(" [pw]"))


def export_probe(project_path: Path, source_case: str, path: str) -> dict[str, str | float]:
    project = cst.results.ProjectFile(str(project_path), allow_interactive=True)
    item = project.get_3d().get_result_item(path)
    data = item.get_data()
    probe_name = path.split("\\")[-1].replace(" [pw]", "")
    port_label = probe_name.rsplit("_E", 1)[0]
    component = probe_name.rsplit("_E", 1)[1]
    csv_path = RESULT_DIR / f"{source_case}_{probe_name}.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["freq_ghz", "real", "imag", "abs"])
        for freq, value in data:
            writer.writerow([freq, value.real, value.imag, abs(value)])
    max_freq, max_value = max(((freq, abs(value)) for freq, value in data), key=lambda pair: pair[1])
    weights = [lightning_weight(freq) for freq, _value in data]
    weighted = sum(abs(value) * weight for (freq, value), weight in zip(data, weights)) / sum(weights)
    first_value = abs(data[0][1])
    return {
        "case": source_case,
        "port_label": port_label,
        "component": component,
        "treepath": path,
        "max_abs_field_per_vpm": max_value,
        "freq_at_max_ghz": max_freq,
        "abs_at_1mhz_per_vpm": first_value,
        "lightning_weighted_abs_per_vpm": weighted,
        "csv": str(csv_path.relative_to(ROOT)),
    }


def color(value: float, max_value: float) -> str:
    t = 0.0 if max_value <= 0 else max(0.0, min(1.0, value / max_value))
    r0, g0, b0 = (216, 218, 211)
    r1, g1, b1 = (166, 95, 91)
    return f"#{int(r0 + (r1-r0)*t):02x}{int(g0 + (g1-g0)*t):02x}{int(b0 + (b1-b0)*t):02x}"


def write_svg(rows: list[dict[str, str | float]]) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ordered = sorted(rows, key=lambda row: float(row["lightning_weighted_abs_per_vpm"]), reverse=True)
    width = 1040
    height = 90 + len(ordered) * 42
    max_value = max(float(row["lightning_weighted_abs_per_vpm"]) for row in ordered) or 1.0
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="28" font-size="20" font-weight="bold">前面板平面波入射下端口区域 Ez 响应</text>',
    ]
    for index, row in enumerate(ordered):
        y = 78 + index * 42
        weighted = float(row["lightning_weighted_abs_per_vpm"])
        bar = 430 * weighted / max_value
        body.append(f'<text x="28" y="{y + 16}" font-size="12">{row["port_label"]}_{row["component"]}</text>')
        body.append(f'<rect x="245" y="{y}" width="{bar:.1f}" height="22" fill="{color(weighted, max_value)}"/>')
        body.append(f'<text x="{255 + bar:.1f}" y="{y + 16}" font-size="12">{weighted:.3e}</text>')
        body.append(f'<text x="840" y="{y + 16}" font-size="12" fill="#374151">max {float(row["max_abs_field_per_vpm"]):.3e}</text>')
    body.append("</svg>")
    (FIG_DIR / "front_plane_wave_probe_rank.svg").write_text("\n".join(body), encoding="utf-8")


def write_report(rows: list[dict[str, str | float]]) -> None:
    report = ROOT / "reports" / "digital_enclosure_plane_wave_probe_report.md"
    ordered = sorted(rows, key=lambda row: float(row["lightning_weighted_abs_per_vpm"]), reverse=True)
    max_freq = max(float(row["freq_at_max_ghz"]) for row in rows)
    edge_count = sum(1 for row in rows if abs(float(row["freq_at_max_ghz"]) - max_freq) < 1e-12)
    table = [
        "| 排名 | 端口探针 | max abs(Ez)/(V/m) | 峰值频率/GHz | 1 MHz abs(Ez)/(V/m) | 雷电加权 abs(Ez)/(V/m) |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for index, row in enumerate(ordered, start=1):
        table.append(
            f"| {index} | {row['port_label']}_{row['component']} | {fmt(float(row['max_abs_field_per_vpm']))} | "
            f"{fmt(float(row['freq_at_max_ghz']))} | {fmt(float(row['abs_at_1mhz_per_vpm']))} | "
            f"{fmt(float(row['lightning_weighted_abs_per_vpm']))} |"
        )
    text = f"""# 前面板平面波降规模探针结果

本结果来自 `digital_enclosure_plane_wave_front_normal_z_pol.cst`。模型使用前面板垂直入射、z 向极化的平面波，频段为 0.001-0.05 GHz。为保证跑通，本轮只保留前 8 个数字端口位置的 Ez 探针，并跳过被动面端口。

该结果不能替代完整 16 端口、0.5 GHz 的离散源闭环结果，但它解决了此前“只有小偶极子源，没有平面波源”的问题，至少给出了平面波照射时机箱孔缝附近的场进入端口区域的直接证据。

需要注意，{edge_count} 个探针的 `max abs(Ez)` 峰值都出现在 {fmt(max_freq)} GHz 频段上限，说明该降规模平面波结果同样存在边界峰值问题。因此本报告不把高频 `max` 当作最终时域风险，而同时给出 1 MHz 值和雷电加权值。

![前面板平面波探针排序](figures/digital_enclosure_plane_wave/front_plane_wave_probe_rank.svg)

{chr(10).join(table)}

物理解释：平面波从前面板孔缝侧入射后，端口区域的 Ez 响应并不均匀。排在前面的探针位置更容易形成局部电场增强，若该位置连接的是高阻输入或开漏总线，瞬态场就更容易通过焊盘、走线和器件输入电容转化为节点电压扰动。
"""
    report.write_text(text, encoding="utf-8-sig")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", default=SOURCE_CASE)
    parser.add_argument("--project", type=Path, default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source_case = args.case
    project_path = args.project or ROOT / "cst_projects" / "digital_enclosure_plane_wave" / f"digital_enclosure_plane_wave_{source_case}.cst"
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    paths = read_probe_items(project_path)
    rows = [export_probe(project_path, source_case, path) for path in paths]
    fields = [
        "case",
        "port_label",
        "component",
        "treepath",
        "max_abs_field_per_vpm",
        "freq_at_max_ghz",
        "abs_at_1mhz_per_vpm",
        "lightning_weighted_abs_per_vpm",
        "csv",
    ]
    summary = RESULT_DIR / f"{source_case}_probe_summary.csv"
    with summary.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    write_svg(rows)
    write_report(rows)
    print(f"Wrote plane-wave probe summary: {summary}")


if __name__ == "__main__":
    main()
