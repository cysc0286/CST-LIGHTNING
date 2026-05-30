"""Cross-check enclosure field-sweep source factors against digital assumptions.

The available field sweep was produced for the earlier common-emitter PCB, not
for the digital submodule board. This script therefore does not calibrate the
digital model directly. It only compares source-position ratios so the report
can state whether the current digital `front_vent_peak_v` and source factors
are tied to existing field data.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIELD_SUMMARY = ROOT / "results" / "field_sweep" / "source_position_coupling_summary.csv"
DIGITAL_CONFIG = ROOT / "config" / "digital_emc_analysis.json"
OUT_CSV = ROOT / "results" / "digital_submodules" / "field_sweep_to_digital_entry_bridge.csv"
OUT_MD = ROOT / "reports" / "field_sweep_to_digital_entry_bridge.md"

CASE_LABELS = {
    "front_vent": "机箱前面板开孔侧",
    "left_side": "左侧完整金属壁",
    "top_side": "机箱上盖方向",
}


def read_field_summary() -> list[dict[str, str]]:
    with FIELD_SUMMARY.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def strongest_by_case(rows: list[dict[str, str]]) -> dict[str, dict[str, str | float]]:
    out: dict[str, dict[str, str | float]] = {}
    for row in rows:
        case = row["case"]
        value = float(row["max_abs_s"])
        if case not in out or value > float(out[case]["max_abs_s"]):
            out[case] = {
                "case": case,
                "port": row["port"],
                "max_abs_s": value,
                "freq_at_max_ghz": float(row["freq_at_max_ghz"]),
            }
    return out


def vout_by_case(rows: list[dict[str, str]]) -> dict[str, dict[str, str | float]]:
    out: dict[str, dict[str, str | float]] = {}
    for row in rows:
        if row["port"] != "Vout":
            continue
        out[row["case"]] = {
            "case": row["case"],
            "port": row["port"],
            "max_abs_s": float(row["max_abs_s"]),
            "freq_at_max_ghz": float(row["freq_at_max_ghz"]),
        }
    return out


def build_rows() -> list[dict[str, str | float]]:
    field_rows = read_field_summary()
    strongest = strongest_by_case(field_rows)
    vout = vout_by_case(field_rows)
    config = json.loads(DIGITAL_CONFIG.read_text(encoding="utf-8"))
    front_peak = float(config["equivalent_connector_pulse"]["front_vent_peak_v"])
    source_cases = config["source_cases"]
    front_strong = float(strongest["front_vent"]["max_abs_s"])
    front_vout = float(vout["front_vent"]["max_abs_s"])

    rows: list[dict[str, str | float]] = []
    for case in ["front_vent", "left_side", "top_side"]:
        digital_factor = float(source_cases[case]["external_factor"])
        strong_ratio = float(strongest[case]["max_abs_s"]) / front_strong if front_strong else 0.0
        vout_ratio = float(vout[case]["max_abs_s"]) / front_vout if front_vout else 0.0
        current_equiv_v = front_peak * digital_factor
        field_scaled_equiv_v = front_peak * strong_ratio
        rows.append(
            {
                "source_case": case,
                "source_label": CASE_LABELS[case],
                "digital_external_factor": digital_factor,
                "current_equivalent_entry_v": current_equiv_v,
                "field_strongest_port": str(strongest[case]["port"]),
                "field_strongest_max_abs_s": float(strongest[case]["max_abs_s"]),
                "field_strongest_ratio_to_front": strong_ratio,
                "field_scaled_equivalent_entry_v": field_scaled_equiv_v,
                "field_vout_max_abs_s": float(vout[case]["max_abs_s"]),
                "field_vout_ratio_to_front": vout_ratio,
                "ratio_field_scaled_to_current": field_scaled_equiv_v / current_equiv_v if current_equiv_v else 0.0,
                "status": "front reference" if case == "front_vent" else "analog-board ratio only; not a digital calibration",
            }
        )
    return rows


def write_csv(rows: list[dict[str, str | float]]) -> None:
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(rows: list[dict[str, str | float]]) -> None:
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# 场扫描与数字入口假设的量级桥接",
        "",
        "本文件用于交叉检查现有机箱场扫描结果与数字系统 `front_vent_peak_v = 6.0 V` 假设之间的关系。",
        "",
        "重要限制：现有场扫描对象是前期共射放大器 PCB，不是当前六个数字子模块 PCB。因此下表只能比较源位置之间的相对耦合强弱，不能直接把数值当作数字板入口电压标定。",
        "",
        "| 源位置 | 数字模型因子 | 当前等效入口/V | 场扫描最强端口 | 场扫描相对前面板比例 | 若按场扫描比例折算/V | 折算值/当前值 |",
        "|---|---:|---:|---|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| {source_label} | {digital_external_factor:.3g} | {current_equivalent_entry_v:.3g} | {field_strongest_port} | {field_strongest_ratio_to_front:.3e} | {field_scaled_equivalent_entry_v:.3e} | {ratio_field_scaled_to_current:.3e} |".format(
                **row
            )
        )
    lines.extend(
        [
            "",
            "结论：现有模拟电路场扫描显示，前面板开孔侧远强于左侧完整金属壁和上盖方向；但其左右/上盖相对比例远小于数字模型当前采用的 0.18 和 0.28。这不能直接说明数字模型错误，因为二者 PCB、端口定义和观测节点不同。它说明 `front_vent_peak_v` 与 `source_cases.external_factor` 仍需要数字板级机箱场求解来校准。",
            "",
            f"CSV 输出：`{OUT_CSV.relative_to(ROOT)}`",
        ]
    )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    rows = build_rows()
    write_csv(rows)
    write_markdown(rows)
    print(f"Wrote {OUT_CSV}")
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
