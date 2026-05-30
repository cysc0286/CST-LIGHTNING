"""Compare frequency-domain convolution waveforms with CST TD waveforms.

The script is intentionally data-driven. If CST time-domain CSV files are not
available yet, it writes a report that states the comparison is unavailable
instead of fabricating numbers.
"""

from __future__ import annotations

import csv
import math
import argparse
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FD_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "lightning_waveforms"
TD_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "td_waveforms"
REDUCED_TD_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "td_waveforms_reduced"
FIG_DIR = ROOT / "reports" / "figures" / "fd_vs_td_comparison"
REPORT = ROOT / "reports" / "fd_vs_td_comparison_report.md"
LOG = ROOT / "reports" / "simulation_log.md"


@dataclass(frozen=True)
class Port:
    number: int
    label: str


PORTS = [
    Port(1, "GPIO_TTL_INPUT"),
    Port(2, "GPIO_CMOS_INPUT"),
    Port(3, "SPI_CS"),
    Port(4, "SPI_SCK"),
    Port(5, "I2C_SDA"),
    Port(6, "I2C_SCL"),
    Port(7, "RESET_IN"),
    Port(8, "ENABLE_LATCH_IN"),
    Port(9, "ACTUATOR_OUT"),
    Port(10, "BUS_PROTECTED_1"),
    Port(11, "BUS_PROTECTED_2"),
    Port(12, "POWER_3V3_BUS"),
    Port(13, "SPI_MOSI"),
    Port(14, "SPI_MISO"),
    Port(15, "BUS_RAW_1"),
    Port(16, "BUS_RAW_2"),
]
FOCUS_PORTS = {5, 13, 4}


def read_xy(path: Path, x_col: str, y_col: str) -> tuple[list[float], list[float]]:
    xs: list[float] = []
    ys: list[float] = []
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            xs.append(float(row[x_col]))
            ys.append(float(row[y_col]))
    return xs, ys


def fd_path(port: Port) -> Path:
    return FD_DIR / f"front_vent_S{port.number}_17_{port.label}_lightning.csv"


def td_path(port: Port, td_dir: Path, reduced: bool) -> Path:
    prefix = "front_vent_reduced_port" if reduced else "front_vent_port"
    direct = td_dir / f"{prefix}{port.number:02d}_{port.label}_v_t.csv"
    if direct.exists():
        return direct
    matches = list(td_dir.glob(f"*{port.label}*_v_t.csv"))
    return matches[0] if matches else direct


def interpolate(xs: list[float], ys: list[float], x: float) -> float:
    if not xs:
        return math.nan
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    lo = 0
    hi = len(xs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    span = xs[hi] - xs[lo]
    if span == 0:
        return ys[lo]
    weight = (x - xs[lo]) / span
    return ys[lo] + (ys[hi] - ys[lo]) * weight


def pearson(a: list[float], b: list[float]) -> float:
    if len(a) != len(b) or len(a) < 2:
        return math.nan
    ma = sum(a) / len(a)
    mb = sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    if da == 0 or db == 0:
        return math.nan
    return num / (da * db)


def metrics(fd_t_us: list[float], fd_v: list[float], td_t_us: list[float], td_v: list[float]) -> dict[str, float]:
    td_on_fd = [interpolate(td_t_us, td_v, t) for t in fd_t_us]
    valid = [(a, b, t) for a, b, t in zip(fd_v, td_on_fd, fd_t_us) if not math.isnan(b)]
    if not valid:
        return {"fd_peak_v": math.nan, "td_peak_v": math.nan, "relative_peak_error": math.nan, "pearson_r": math.nan, "peak_time_delta_us": math.nan}
    fd_vals = [item[0] for item in valid]
    td_vals = [item[1] for item in valid]
    times = [item[2] for item in valid]
    fd_peak_idx = max(range(len(fd_vals)), key=lambda i: abs(fd_vals[i]))
    td_peak_idx = max(range(len(td_vals)), key=lambda i: abs(td_vals[i]))
    fd_peak = fd_vals[fd_peak_idx]
    td_peak = td_vals[td_peak_idx]
    rel = abs(fd_peak - td_peak) / abs(td_peak) if td_peak else math.nan
    return {
        "fd_peak_v": fd_peak,
        "td_peak_v": td_peak,
        "relative_peak_error": rel,
        "pearson_r": pearson(fd_vals, td_vals),
        "peak_time_delta_us": times[fd_peak_idx] - times[td_peak_idx],
    }


def write_svg(path: Path, title: str, fd_t: list[float], fd_v: list[float], td_t: list[float], td_v: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width, height = 900, 420
    left, right, top, bottom = 70, 20, 35, 55
    xs = fd_t + td_t
    ys = fd_v + td_v
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if ymax == ymin:
        ymax += 1
        ymin -= 1

    def sx(x: float) -> float:
        return left + (x - xmin) / (xmax - xmin) * (width - left - right)

    def sy(y: float) -> float:
        return top + (ymax - y) / (ymax - ymin) * (height - top - bottom)

    def path_data(xv: list[float], yv: list[float]) -> str:
        if not xv:
            return ""
        parts = [f"M {sx(xv[0]):.2f} {sy(yv[0]):.2f}"]
        parts.extend(f"L {sx(x):.2f} {sy(y):.2f}" for x, y in zip(xv[1:], yv[1:]))
        return " ".join(parts)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect width="100%" height="100%" fill="white"/>
<text x="{left}" y="24" font-family="Arial" font-size="18" fill="#111827">{title}</text>
<line x1="{left}" y1="{height-bottom}" x2="{width-right}" y2="{height-bottom}" stroke="#374151"/>
<line x1="{left}" y1="{top}" x2="{left}" y2="{height-bottom}" stroke="#374151"/>
<text x="{width/2-35:.0f}" y="{height-16}" font-family="Arial" font-size="13" fill="#374151">time (us)</text>
<text x="15" y="{height/2:.0f}" font-family="Arial" font-size="13" fill="#374151" transform="rotate(-90 15,{height/2:.0f})">voltage (V)</text>
<path d="{path_data(fd_t, fd_v)}" fill="none" stroke="#2563eb" stroke-width="1.8"/>
<path d="{path_data(td_t, td_v)}" fill="none" stroke="#dc2626" stroke-width="1.8"/>
<rect x="{width-250}" y="42" width="210" height="54" fill="white" stroke="#d1d5db"/>
<line x1="{width-235}" y1="60" x2="{width-205}" y2="60" stroke="#2563eb" stroke-width="2"/>
<text x="{width-198}" y="64" font-family="Arial" font-size="13" fill="#111827">FD FFT convolution</text>
<line x1="{width-235}" y1="82" x2="{width-205}" y2="82" stroke="#dc2626" stroke-width="2"/>
<text x="{width-198}" y="86" font-family="Arial" font-size="13" fill="#111827">CST TD direct</text>
</svg>
"""
    path.write_text(svg, encoding="utf-8")


def has_td_waveforms(path: Path) -> bool:
    return path.exists() and any(path.glob("*_v_t.csv"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--td-dir", type=Path, default=None)
    parser.add_argument("--reduced-td", action="store_true")
    parser.add_argument("--report", type=Path, default=REPORT)
    parser.add_argument("--fig-dir", type=Path, default=FIG_DIR)
    args = parser.parse_args()

    reduced = args.reduced_td
    td_dir = args.td_dir
    if td_dir is None:
        if has_td_waveforms(TD_DIR):
            td_dir = TD_DIR
        elif has_td_waveforms(REDUCED_TD_DIR):
            td_dir = REDUCED_TD_DIR
            reduced = True
        else:
            td_dir = TD_DIR

    rows: list[dict[str, str | float]] = []
    missing: list[str] = []
    figures: list[Path] = []
    for port in PORTS:
        fdp = fd_path(port)
        tdp = td_path(port, td_dir, reduced)
        if not fdp.exists():
            missing.append(f"FD waveform missing: {fdp.relative_to(ROOT)}")
            continue
        if not tdp.exists():
            missing.append(f"TD waveform missing: {tdp.relative_to(ROOT)}")
            continue
        fd_t_s, fd_v = read_xy(fdp, "time_s", "response_v")
        td_t_us, td_v = read_xy(tdp, "time_us", "voltage_v")
        fd_t_us = [value * 1e6 for value in fd_t_s]
        m = metrics(fd_t_us, fd_v, td_t_us, td_v)
        rows.append({"port": port.number, "label": port.label, **m})
        if port.number in FOCUS_PORTS:
            suffix = "_reduced_td" if reduced else ""
            fig = args.fig_dir / f"front_vent_port{port.number:02d}_{port.label}_fd_vs_td{suffix}.svg"
            write_svg(fig, f"front_vent {port.label}: FD vs TD", fd_t_us, fd_v, td_t_us, td_v)
            figures.append(fig)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Phase 4 频域卷积 vs CST 时域直接仿真对比",
        "",
        f"- 生成时间：{now}",
        f"- FD 输入目录：`{FD_DIR}`",
        f"- TD 输入目录：`{TD_DIR}`",
        "",
    ]
    lines.append(f"- Reduced TD substitute: `{reduced}`")
    lines.append(f"- Actual TD input directory: `{td_dir}`")
    lines.append("")
    if reduced:
        lines.extend(
            [
                "## Reduced TD substitute boundary",
                "",
                "This comparison uses the reduced 3D CST TD validation outputs in `td_waveforms_reduced/`. The reduced model keeps the enclosure, source port, and 16 terminal locations, but removes detailed PCB component geometry. Use this as workflow validation evidence only; it is not a full detailed-PCB transient result. The substitution rationale and compute limits are documented in `reports/phase3_substitution_rationale.md`.",
                "",
            ]
        )
    if rows:
        lines += [
            "## 对比汇总",
            "",
            "| Port | Label | FD peak V | TD peak V | Relative peak error | Pearson r | Peak time delta us | Flag |",
            "|---:|---|---:|---:|---:|---:|---:|---|",
        ]
        for row in rows:
            rel = float(row["relative_peak_error"])
            flag = ">20%" if not math.isnan(rel) and rel > 0.2 else ""
            lines.append(
                f"| {row['port']} | {row['label']} | {float(row['fd_peak_v']):.6g} | {float(row['td_peak_v']):.6g} | "
                f"{rel:.3g} | {float(row['pearson_r']):.4g} | {float(row['peak_time_delta_us']):.6g} | {flag} |"
            )
        lines += ["", "## 图件", ""]
        lines.extend(f"- `{fig.relative_to(ROOT)}`" for fig in figures)
    else:
        lines += [
            "## 当前结论",
            "",
            "未发现可用的 CST 直接时域 V(t) CSV，因此不能计算峰值误差、相关系数或峰值时刻偏差。",
            "这不是数值结论；只是数据完整性状态。待 Phase 3 成功导出 `td_waveforms/*_v_t.csv` 后，重新运行本脚本即可生成完整对比。",
        ]
    if missing:
        lines += ["", "## 缺失数据", ""]
        lines.extend(f"- {item}" for item in missing[:64])
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")

    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Phase 4] 频域卷积与 CST 时域对比\n"
            f"- 做了什么：扫描 FD lightning waveforms 与 TD V(t) CSV；生成可复跑对比报告。\n"
            f"- 成功/失败：可对比端口 {len(rows)}/16；缺失项 {len(missing)}。\n"
            f"- 输出文件路径：`reports/fd_vs_td_comparison_report.md`，`reports/figures/fd_vs_td_comparison/`\n"
            f"- 发现的问题：当前没有可用 CST TD V(t) 波形时，报告只记录数据缺失，不给估算结论。\n"
        )
    print(f"compared={len(rows)} missing={len(missing)} wrote={args.report}")
    return 0 if rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
