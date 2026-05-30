"""Transient analysis for lightning-induced response of the PCB amplifier.

This is a circuit-level companion analysis for the CST PCB model. It uses the
double-exponential lightning current from the midterm report and injects a
scaled equivalent current into the input trace node. The calculation is kept
dependency-free so it can run in the project virtual environment.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results" / "summaries"
REPORT = ROOT / "reports" / "lightning_common_emitter_analysis.md"
LOG = ROOT / "reports" / "simulation_log.md"
FIGURE_DIR = ROOT / "reports" / "figures"


@dataclass(frozen=True)
class Circuit:
    vcc: float = 12.0
    rs: float = 50.0
    rb1: float = 47_000.0
    rb2: float = 10_000.0
    rc: float = 4_700.0
    re: float = 1_000.0
    rl: float = 10_000.0
    cin: float = 100e-9
    cout: float = 100e-9
    isat: float = 6.734e-15
    beta_f: float = 180.0
    vt: float = 0.02585
    vbe_clip: float = 0.95
    ic_limit: float = 0.2


def lightning_current(t: float) -> float:
    """Midterm report model: 1.04 * 30 kA * (exp(-50000t)-exp(-1000000t))."""
    if t < 0:
        return 0.0
    return 1.04 * 30_000.0 * (math.exp(-50_000.0 * t) - math.exp(-1_000_000.0 * t))


def bjt_currents(vb: float, vc: float, ve: float, c: Circuit) -> tuple[float, float, float, float]:
    """Return collector/emitter/base currents and gm-like dIc/dVbe.

    Currents are positive from collector/base into emitter. This intentionally
    avoids a full SPICE model; it is sufficient for first-order transient
    sensitivity screening.
    """
    vbe = max(min(vb - ve, c.vbe_clip), -0.2)
    exp_vbe = math.exp(vbe / c.vt)
    ic = min(c.isat * (exp_vbe - 1.0), c.ic_limit)
    if vc < ve + 0.12:
        ic *= max((vc - ve) / 0.12, 0.0)
    ib = ic / c.beta_f
    ie = ic + ib
    gm = c.isat * exp_vbe / c.vt
    return ic, ib, ie, gm


def residual(x: list[float], prev: list[float], dt: float, inj: float, c: Circuit) -> list[float]:
    vin, vb, vc, ve, vout = x
    pvin, pvb, pvc, pve, pvout = prev
    ic, ib, ie, _gm = bjt_currents(vb, vc, ve, c)

    # KCL terms are currents leaving each node.
    r_vin = vin / c.rs + c.cin * ((vin - vb) - (pvin - pvb)) / dt - inj
    r_base = (vb - c.vcc) / c.rb1 + vb / c.rb2 + c.cin * ((vb - vin) - (pvb - pvin)) / dt + ib
    r_collector = (vc - c.vcc) / c.rc + c.cout * ((vc - vout) - (pvc - pvout)) / dt + ic
    r_emitter = ve / c.re - ie
    r_vout = vout / c.rl + c.cout * ((vout - vc) - (pvout - pvc)) / dt
    return [r_vin, r_base, r_collector, r_emitter, r_vout]


def solve_linear(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    aug = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-18:
            raise RuntimeError("Singular Jacobian in transient solve.")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        div = aug[col][col]
        for j in range(col, n + 1):
            aug[col][j] /= div
        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            if factor == 0:
                continue
            for j in range(col, n + 1):
                aug[r][j] -= factor * aug[col][j]
    return [aug[i][n] for i in range(n)]


def newton_step(x0: list[float], prev: list[float], dt: float, inj: float, c: Circuit) -> list[float]:
    x = x0[:]
    for _ in range(25):
        r0 = residual(x, prev, dt, inj, c)
        if max(abs(v) for v in r0) < 1e-9:
            return x
        jac: list[list[float]] = []
        for i in range(len(x)):
            xp = x[:]
            step = 1e-6 * max(1.0, abs(x[i]))
            xp[i] += step
            rp = residual(xp, prev, dt, inj, c)
            jac.append([(rp[j] - r0[j]) / step for j in range(len(x))])
        # transpose finite-difference columns into rows
        jrows = [[jac[col][row] for col in range(len(x))] for row in range(len(x))]
        dx = solve_linear(jrows, [-v for v in r0])
        damping = 1.0
        while damping > 1e-3:
            candidate = [x[i] + damping * dx[i] for i in range(len(x))]
            rc = residual(candidate, prev, dt, inj, c)
            if max(abs(v) for v in rc) <= max(abs(v) for v in r0) * 1.2:
                x = candidate
                break
            damping *= 0.5
    return x


def dc_operating_point(c: Circuit) -> list[float]:
    vb = c.vcc * c.rb2 / (c.rb1 + c.rb2)
    ve = max(vb - 0.68, 0.0)
    for _ in range(80):
        ic, ib, ie, _gm = bjt_currents(vb, c.vcc, ve, c)
        f = [
            (vb - c.vcc) / c.rb1 + vb / c.rb2 + ib,
            ve / c.re - ie,
        ]
        if max(abs(v) for v in f) < 1e-12:
            break
        jac: list[list[float]] = []
        for i, value in enumerate((vb, ve)):
            dv = 1e-6 * max(1.0, abs(value))
            vb_p, ve_p = vb, ve
            if i == 0:
                vb_p += dv
            else:
                ve_p += dv
            ic_p, ib_p, ie_p, _gm_p = bjt_currents(vb_p, c.vcc, ve_p, c)
            fp = [
                (vb_p - c.vcc) / c.rb1 + vb_p / c.rb2 + ib_p,
                ve_p / c.re - ie_p,
            ]
            jac.append([(fp[j] - f[j]) / dv for j in range(2)])
        jrows = [[jac[col][row] for col in range(2)] for row in range(2)]
        dvb, dve = solve_linear(jrows, [-f[0], -f[1]])
        vb += dvb
        ve = max(0.0, ve + dve)
    ic, ib, ie, _gm = bjt_currents(vb, c.vcc, ve, c)
    vc = c.vcc - ic * c.rc
    return [0.0, vb, vc, ve, 0.0]


def simulate(coupling: float, dt: float = 20e-9, t_stop: float = 200e-6) -> list[dict[str, float]]:
    c = Circuit()
    x = dc_operating_point(c)
    baseline = x[:]
    prev = x[:]
    rows: list[dict[str, float]] = []
    steps = int(t_stop / dt) + 1
    for n in range(steps):
        t = n * dt
        inj = coupling * lightning_current(t)
        x = newton_step(x, prev, dt, inj, c)
        vin, vb, vc, ve, vout = x
        ic, ib, ie, _gm = bjt_currents(vb, vc, ve, c)
        rows.append(
            {
                "time_s": t,
                "lightning_current_a": lightning_current(t),
                "injected_current_a": inj,
                "vin_v": vin,
                "base_v": vb,
                "collector_v": vc,
                "emitter_v": ve,
                "vout_v": vout,
                "vbe_v": vb - ve,
                "vce_v": vc - ve,
                "ic_a": ic,
                "ib_a": ib,
                "ie_a": ie,
                "d_vin_v": vin - baseline[0],
                "d_base_v": vb - baseline[1],
                "d_collector_v": vc - baseline[2],
                "d_emitter_v": ve - baseline[3],
                "d_vout_v": vout - baseline[4],
            }
        )
        prev = x[:]
    return rows


def summarize(rows: list[dict[str, float]]) -> dict[str, float]:
    keys = [
        "vin_v",
        "base_v",
        "collector_v",
        "emitter_v",
        "vout_v",
        "vbe_v",
        "vce_v",
        "ic_a",
        "injected_current_a",
        "d_vin_v",
        "d_base_v",
        "d_collector_v",
        "d_emitter_v",
        "d_vout_v",
    ]
    summary: dict[str, float] = {}
    for key in keys:
        values = [r[key] for r in rows]
        summary[f"{key}_min"] = min(values)
        summary[f"{key}_max"] = max(values)
        summary[f"{key}_absmax"] = max(values, key=abs)
    peak_vout = max(rows, key=lambda r: abs(r["vout_v"]))
    peak_base = max(rows, key=lambda r: abs(r["base_v"]))
    summary["peak_abs_vout_time_us"] = peak_vout["time_s"] * 1e6
    summary["peak_abs_base_time_us"] = peak_base["time_s"] * 1e6
    return summary


def write_csv(path: Path, rows: list[dict[str, float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_svg_chart(
    path: Path,
    title: str,
    series: list[tuple[str, list[tuple[float, float]], str]],
    x_label: str,
    y_label: str,
    width: int = 900,
    height: int = 460,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    margin_left, margin_right, margin_top, margin_bottom = 78, 24, 48, 62
    plot_w = width - margin_left - margin_right
    plot_h = height - margin_top - margin_bottom
    xs = [x for _name, points, _color in series for x, _y in points]
    ys = [y for _name, points, _color in series for _x, y in points]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if abs(ymax - ymin) < 1e-18:
        ymax += 1.0
        ymin -= 1.0
    pad_y = 0.08 * (ymax - ymin)
    ymin -= pad_y
    ymax += pad_y

    def sx(x: float) -> float:
        return margin_left + (x - xmin) / (xmax - xmin) * plot_w

    def sy(y: float) -> float:
        return margin_top + (ymax - y) / (ymax - ymin) * plot_h

    grid = []
    for i in range(6):
        x = margin_left + i * plot_w / 5
        y = margin_top + i * plot_h / 5
        xv = xmin + i * (xmax - xmin) / 5
        yv = ymax - i * (ymax - ymin) / 5
        grid.append(f'<line x1="{x:.1f}" y1="{margin_top}" x2="{x:.1f}" y2="{margin_top + plot_h}" stroke="#e5e7eb"/>')
        grid.append(f'<text x="{x:.1f}" y="{height - 32}" text-anchor="middle" font-size="12">{xv:.3g}</text>')
        grid.append(f'<line x1="{margin_left}" y1="{y:.1f}" x2="{margin_left + plot_w}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        grid.append(f'<text x="{margin_left - 10}" y="{y + 4:.1f}" text-anchor="end" font-size="12">{yv:.3g}</text>')

    paths = []
    legend = []
    for idx, (name, points, color) in enumerate(series):
        # downsample long traces for compact SVG output
        stride = max(1, len(points) // 1000)
        pts = points[::stride]
        d = " ".join(f"{sx(x):.2f},{sy(y):.2f}" for x, y in pts)
        paths.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{d}"/>')
        lx = margin_left + 14 + idx * 180
        ly = 24
        legend.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 24}" y2="{ly}" stroke="{color}" stroke-width="3"/>')
        legend.append(f'<text x="{lx + 32}" y="{ly + 4}" font-size="13">{name}</text>')

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="100%" height="100%" fill="white"/>
  <text x="{width / 2}" y="22" text-anchor="middle" font-size="18" font-family="Arial, sans-serif">{title}</text>
  <g font-family="Arial, sans-serif" fill="#111827">
    {''.join(grid)}
    <rect x="{margin_left}" y="{margin_top}" width="{plot_w}" height="{plot_h}" fill="none" stroke="#111827"/>
    {''.join(paths)}
    {''.join(legend)}
    <text x="{width / 2}" y="{height - 8}" text-anchor="middle" font-size="14">{x_label}</text>
    <text x="18" y="{height / 2}" transform="rotate(-90 18 {height / 2})" text-anchor="middle" font-size="14">{y_label}</text>
  </g>
</svg>
"""
    path.write_text(svg, encoding="utf-8")


def write_figures(results: dict[str, tuple[list[dict[str, float]], dict[str, float]]]) -> None:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    mid_rows = results["k=1e-06"][0]
    write_svg_chart(
        FIGURE_DIR / "lightning_current_waveform.svg",
        "Double-exponential lightning current",
        [("I(t)", [(r["time_s"] * 1e6, r["lightning_current_a"] / 1000.0) for r in mid_rows], "#dc2626")],
        "Time (us)",
        "Current (kA)",
    )
    write_svg_chart(
        FIGURE_DIR / "pcb_nodes_k1e-06.svg",
        "PCB node perturbations, coupling k=1e-6",
        [
            ("dVin", [(r["time_s"] * 1e6, r["d_vin_v"]) for r in mid_rows], "#2563eb"),
            ("dBase", [(r["time_s"] * 1e6, r["d_base_v"]) for r in mid_rows], "#16a34a"),
            ("dVout", [(r["time_s"] * 1e6, r["d_vout_v"]) for r in mid_rows], "#f97316"),
        ],
        "Time (us)",
        "Voltage perturbation (V)",
    )
    write_svg_chart(
        FIGURE_DIR / "vout_coupling_comparison.svg",
        "Output perturbation under different coupling factors",
        [
            (label, [(r["time_s"] * 1e6, r["d_vout_v"]) for r in rows], color)
            for (label, (rows, _summary)), color in zip(results.items(), ["#2563eb", "#f97316", "#dc2626"])
        ],
        "Time (us)",
        "dVout (V)",
    )


def write_report(results: dict[str, tuple[list[dict[str, float]], dict[str, float]]]) -> None:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# 共射放大器 PCB 雷电脉冲瞬态响应初步分析",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 激励模型",
        "",
        "采用中期报告第二部分给出的双指数雷电流模型：",
        "",
        "`I(t)=1.04*30 kA*(exp(-50000t)-exp(-1000000t))`",
        "",
        "该模型对应 CST 中 Double Exponential 激励的近似参数：上升时间 1 us、下降时间 20 us、峰值 30 kA。由于当前 PCB 模型还未完成场-路联合求解，这里采用线路感应等效电流注入法，将雷电流按耦合系数缩放后注入输入线 Vin 节点。",
        "",
        "## 仿真对象",
        "",
        "- PCB/CST 模型：`cst_projects/common_emitter_single_layer_powered.cst`",
        "- 电路：2N3904 类单管共射放大器",
        "- 观测量：Vin、Base、Collector、Emitter、Vout、Vbe、Vce、Ic",
        "- 求解方式：纯 Python 依赖的瞬态 MNA/Backward Euler 电路近似，未调用 CST 场求解器",
        "",
        "## 可视化结果",
        "",
        "CST 工程保存的 PCB 模型视图如下。该图用于确认 PCB、走线、SMD 阻容和 SOT-23 三极管的空间关系。",
        "",
        "![CST PCB model view](figures/cst_pcb_model_view.png)",
        "",
        "双指数雷电流激励波形如下。",
        "",
        "![Double exponential lightning current](figures/lightning_current_waveform.svg)",
        "",
        "中等耦合系数 `k=1e-6` 下，输入线、基极和输出端的相对静态工作点扰动如下。",
        "",
        "![PCB node perturbations](figures/pcb_nodes_k1e-06.svg)",
        "",
        "不同耦合系数下输出端扰动对比如下。",
        "",
        "![Vout coupling comparison](figures/vout_coupling_comparison.svg)",
        "",
        "## 扫描工况",
        "",
        "| 工况 | 耦合系数 | 注入电流峰值 | ΔVin峰值 | ΔBase峰值 | ΔCollector峰值 | ΔVout峰值 | Vbe范围 | Vce最小值 | Ic峰值 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label, (_rows, s) in results.items():
        lines.append(
            "| {label} | {coupling:.0e} | {iinj:.3g} A | {dvin:.3g} V | {dbase:.3g} V | {dcollector:.3g} V | {dvout:.3g} V | {vbe_min:.3g}..{vbe_max:.3g} V | {vce_min:.3g} V | {ic:.3g} A |".format(
                label=label,
                coupling=float(label.split("=")[1]),
                iinj=s["injected_current_a_max"],
                dvin=abs(s["d_vin_v_absmax"]),
                dbase=abs(s["d_base_v_absmax"]),
                dcollector=abs(s["d_collector_v_absmax"]),
                dvout=abs(s["d_vout_v_absmax"]),
                vbe_min=s["vbe_v_min"],
                vbe_max=s["vbe_v_max"],
                vce_min=s["vce_v_min"],
                ic=s["ic_a_max"],
            )
        )
    lines.extend(
        [
            "",
            "## 结果解读",
            "",
            "1. 输入线 Vin 对注入电流最敏感，等效注入电流越大，输入端相对静态值的过冲近似按比例上升。这说明雷电脉冲首先表现为输入走线上的共模/差模尖峰。",
            "2. Base 节点被输入耦合电容 Cin 牵引，出现明显抬升。若 Vbe 超过正常小信号工作范围，三极管会进入强导通或短时饱和，输出端可能产生错误脉冲。",
            "3. Collector/Vout 响应比 Vin 慢，主要由 Rc、Cout、负载和 BJT 导通状态决定。报告中的 Vout 峰值可作为“对后级电路误触发风险”的初步指标。",
            "4. Vce 最小值用于判断三极管是否被瞬态拉入饱和；Ic 峰值用于判断器件电流应力。若后续加入更强耦合或直接端口注入，应重点检查 Ic、Vbe 反向电压和电容两端电压。",
            "",
            "## 局限性",
            "",
            "- 这是电路级等效注入分析，不是完整 CST 三维场-路联合瞬态结果。",
            "- 耦合系数用于代表雷电流到 PCB 输入线的感应比例，当前取 1e-7、1e-6、1e-5 三档做敏感性扫描；真实系数需要由线源/面源/机箱耦合仿真提取。",
            "- BJT 模型为简化瞬态模型，适合趋势判断，不应用作器件极限的精确判据。",
            "",
            "## 后续建议",
            "",
            "下一步应把 `common_emitter_single_layer_powered.cst` 的端口响应与 CST Design Studio 电路模型连接，使用同一双指数激励做场-路联合仿真；同时加入 TVS、串联电阻、输入 RC 滤波等防护方案，对比 Base、Vout、Ic 峰值的下降比例。",
            "",
        ]
    )
    REPORT.write_text("\n".join(lines), encoding="utf-8-sig")


def append_log() -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - analyze_lightning_common_emitter.py

- Input parameter source: midterm report section 2 double-exponential lightning current.
- Output result path: `results/summaries/lightning_common_emitter_k*.csv`
- Output report path: `reports/lightning_common_emitter_analysis.md`
- Major changes: ran dependency-free transient circuit approximation for the powered common-emitter PCB terminals.
- Known limitations or warnings: not a CST 3D field solver result; coupling factors are sensitivity assumptions.

"""
        )


def main() -> None:
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    couplings = [1e-7, 1e-6, 1e-5]
    results: dict[str, tuple[list[dict[str, float]], dict[str, float]]] = {}
    for coupling in couplings:
        rows = simulate(coupling)
        summary = summarize(rows)
        label = f"k={coupling:.0e}"
        results[label] = (rows, summary)
        write_csv(RESULT_DIR / f"lightning_common_emitter_{label.replace('=', '')}.csv", rows)
    write_figures(results)
    write_report(results)
    append_log()
    print(f"Wrote report: {REPORT}")
    for label, (_rows, s) in results.items():
        print(label, "Vout_peak=", s["vout_v_max"], "Base_peak=", s["base_v_max"], "Ic_peak=", s["ic_a_max"])


if __name__ == "__main__":
    main()
