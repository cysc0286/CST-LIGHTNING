"""Write a concise appendix for the closed-loop digital enclosure CST sweep."""

from __future__ import annotations

import csv
import math
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
SUMMARY = RESULT_DIR / "source_position_coupling_summary.csv"
REPORT = ROOT / "reports" / "digital_enclosure_field_sweep_report.md"
SOURCE_PORT = 17


def read_rows() -> list[dict[str, str]]:
    with SUMMARY.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def value(row: dict[str, str], key: str) -> float:
    try:
        return float(row[key])
    except (KeyError, TypeError, ValueError):
        return math.nan


def fmt(item: object, digits: int = 3) -> str:
    try:
        number = float(item)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return "-"
    if math.isnan(number):
        return "-"
    if math.isinf(number):
        return "inf"
    return f"{number:.{digits}g}"


def strongest_by_case(rows: list[dict[str, str]]) -> str:
    out = [
        f"| 源位置 | 最强端口 | max abs(S(i,{SOURCE_PORT})) | 峰值频率/GHz | 越阈所需源幅度/V |",
        "|---|---|---:|---:|---:|",
    ]
    for case in ["front_vent", "left_side", "top_side"]:
        case_rows = [row for row in rows if row["status"] == "solved" and row["case"] == case]
        if not case_rows:
            out.append(f"| {case} | 未完成 | - | - | - |")
            continue
        row = max(case_rows, key=lambda item: value(item, "max_abs_s"))
        out.append(
            f"| {case} | {row['port_label']} | {fmt(row['max_abs_s'])} | "
            f"{fmt(row['freq_at_max_ghz'])} | {fmt(row['source_voltage_for_threshold_v'])} |"
        )
    return "\n".join(out)


def strongest_ports(rows: list[dict[str, str]]) -> str:
    solved = [row for row in rows if row["status"] == "solved"]
    top = sorted(solved, key=lambda item: value(item, "max_abs_s"), reverse=True)[:12]
    out = [
        "| 排名 | 源位置 | 端口 | max abs(S) | 1 MHz abs(S) | 雷电加权 abs(S) |",
        "|---:|---|---|---:|---:|---:|",
    ]
    for index, row in enumerate(top, start=1):
        out.append(
            f"| {index} | {row['case']} | {row['port_label']} | {fmt(row['max_abs_s'])} | "
            f"{fmt(row.get('abs_s_at_1mhz', ''))} | {fmt(row.get('lightning_weighted_abs_s_solved_band', ''))} |"
        )
    return "\n".join(out)


def main() -> None:
    rows = read_rows()
    solved = [row for row in rows if row["status"] == "solved"]
    max_freq = max(value(row, "freq_at_max_ghz") for row in solved) if solved else math.nan
    edge_count = sum(1 for row in solved if abs(value(row, "freq_at_max_ghz") - max_freq) < 1e-12)
    legacy_dir = RESULT_DIR / "legacy_source_port_13_superseded"
    legacy_count = len(list(legacy_dir.glob("*.csv"))) if legacy_dir.exists() else 0

    report = f"""# 数字整板机箱闭环 CST 数据附录

生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

本文件只作为数据附录使用。正式分析、结论和局限性以 `reports/digital_system_submodule_emc_report.md` 为准，避免两份报告重复叙述或给出不一致结论。

## 数据范围

- 汇总 CSV：`results/digital_enclosure_field_sweep/source_position_coupling_summary.csv`
- 增强 CSV：`results/digital_enclosure_field_sweep/source_position_coupling_summary_enriched.csv`
- 单端口曲线：`results/digital_enclosure_field_sweep/*_S*_{SOURCE_PORT}_*.csv`
- 旧端口 13 数据：已移入 `results/digital_enclosure_field_sweep/legacy_source_port_13_superseded/`，当前共有 {legacy_count} 个 CSV，仅作历史追溯。
- 图像目录：`reports/figures/digital_enclosure_field_sweep/`
- 时域卷积报告：`reports/digital_enclosure_lightning_time_domain_report.md`
- 平面波模型状态：`reports/digital_enclosure_plane_wave_status.md`

## 求解状态

- 已求解端口记录：{len(solved)} 条
- 外部源端口：{SOURCE_PORT}
- 当前频段峰值在上限 {fmt(max_freq)} GHz 的记录：{edge_count} 条

## 源位置摘要

{strongest_by_case(rows)}

## 最强端口摘要

{strongest_ports(rows)}

## 附图

![机箱级耦合热图](figures/digital_enclosure_field_sweep/enclosure_coupling_heatmap.svg)

![源位置最大耦合对比](figures/digital_enclosure_field_sweep/source_position_max_coupling.svg)

![敏感端口排序](figures/digital_enclosure_field_sweep/strongest_ports_rank.svg)

![双指数端口源卷积峰值排序](figures/digital_enclosure_field_sweep/lightning_time_domain_peak_rank.svg)
"""
    REPORT.write_text(report, encoding="utf-8-sig")
    print(f"Wrote enclosure appendix: {REPORT}")


if __name__ == "__main__":
    main()
