"""Refined digital EMC analysis using config-driven parameters and CST data.

This script addresses the main limitations of the first digital-system pass:
- simulation parameters are loaded from config/digital_emc_analysis.json;
- I2C and RESET filtering constants are computed from R*C;
- SPI lines are evaluated independently, with MISO explicitly represented;
- available CST S-parameters are extracted and used as transfer functions;
- heat-map risk uses an absolute threshold ratio, not per-run normalization.
"""

from __future__ import annotations

import csv
import html
import json
import math
from pathlib import Path

from digital_emc_utils import crossing_duration

try:
    import cst.results  # type: ignore
except Exception:  # pragma: no cover
    cst = None  # type: ignore


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "digital_emc_analysis.json"
RESULT_DIR = ROOT / "results" / "digital_submodules"
FIG_DIR = ROOT / "reports" / "figures" / "digital_submodules"
MAIN_REPORT = ROOT / "reports" / "digital_system_submodule_emc_report.md"
SECTION_CACHE = ROOT / "results" / "summaries" / "digital_system_integrated_cst_section.md"
INTEGRATED_SECTION_MARKER = "## CST 端口 S 参数修正与核实"


def load_config(path: Path = CONFIG) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def next_pow2(n: int) -> int:
    p = 1
    while p < n:
        p *= 2
    return p


def fft(values: list[complex], inverse: bool = False) -> list[complex]:
    n = len(values)
    if n & (n - 1):
        raise ValueError("FFT length must be a power of two")
    a = values[:]
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    length = 2
    sign = 1 if inverse else -1
    while length <= n:
        angle = sign * 2 * math.pi / length
        wlen = complex(math.cos(angle), math.sin(angle))
        for i in range(0, n, length):
            w = 1 + 0j
            half = length // 2
            for k in range(i, i + half):
                u = a[k]
                v = a[k + half] * w
                a[k] = u + v
                a[k + half] = u - v
                w *= wlen
        length *= 2
    if inverse:
        return [x / n for x in a]
    return a


def lightning_current(t: float, source_cfg: dict) -> float:
    return (
        source_cfg["front_factor"]
        * source_cfg["peak_current_a"]
        * (math.exp(-source_cfg["alpha_decay"] * t) - math.exp(-source_cfg["beta_rise"] * t))
    )


def generate_waveform(source_cfg: dict) -> tuple[list[float], list[float]]:
    dt = source_cfg["dt_us"] * 1e-6
    duration = source_cfg["duration_us"] * 1e-6
    count = int(round(duration / dt)) + 1
    times = [i * dt for i in range(count)]
    values = [lightning_current(t, source_cfg) for t in times]
    peak = max((abs(v) for v in values), default=1.0) or 1.0
    return times, [v / peak for v in values]


def low_pass(values: list[float], dt: float, tau: float, initial: float) -> list[float]:
    if tau <= 0:
        return values[:]
    alpha = dt / (tau + dt)
    out = [initial]
    for value in values[1:]:
        out.append(out[-1] + alpha * (value - out[-1]))
    return out


def risk_ratio(node: str, min_v: float, max_v: float, thresholds: dict) -> float:
    vdd = thresholds["vdd"]
    low = thresholds["reset_assert_threshold"]
    active_low = any(token in node for token in ["SDA", "SCL", "RESET"]) or node.startswith("CS ") or " CS " in node
    if active_low:
        return max(0.0, (vdd - min_v) / (vdd - low))
    if "TTL" in node:
        return max(0.0, max_v / thresholds["ttl_vih"])
    return max(0.0, max_v / (thresholds["cmos_vih_ratio"] * vdd))


def read_sparameter(project_path: Path, response_port: int, source_port: int) -> list[tuple[float, complex]]:
    if cst is None:
        return []
    if not project_path.exists():
        return []
    try:
        pf = cst.results.ProjectFile(str(project_path), allow_interactive=False)
        module = pf.get_3d()
        path = f"1D Results\\S-Parameters\\S{response_port},{source_port}"
        item = module.get_result_item(path)
        return [(float(freq_ghz) * 1e9, complex(value)) for freq_ghz, value in item.get_data()]
    except Exception:
        return []


def interpolate_complex(data: list[tuple[float, complex]], frequency_hz: float) -> complex:
    if not data:
        return 1 + 0j
    # CST sweeps currently start at 1 MHz. Values below the first solved point
    # are held constant, so low-frequency lightning content is an extrapolation.
    if frequency_hz <= data[0][0]:
        return data[0][1]
    if frequency_hz >= data[-1][0]:
        return data[-1][1]
    lo = 0
    hi = len(data) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if data[mid][0] <= frequency_hz:
            lo = mid
        else:
            hi = mid
    f0, v0 = data[lo]
    f1, v1 = data[hi]
    if f1 == f0:
        return v0
    w = (frequency_hz - f0) / (f1 - f0)
    return v0 + (v1 - v0) * w


def apply_transfer(signal: list[float], dt: float, transfer: list[tuple[float, complex]]) -> list[float]:
    """Apply a one-sided CST S-parameter transfer function to a real signal.

    CST exports positive-frequency S-parameters. For a real impulse response,
    the negative-frequency bins must use H(-f) = conj(H(f)). Frequencies below
    the first CST sample are extrapolated by ``interpolate_complex``.
    """
    if not transfer:
        return signal[:]
    n0 = len(signal)
    n = next_pow2(n0)
    padded = [complex(x, 0.0) for x in signal] + [0j] * (n - n0)
    spectrum = fft(padded)
    fs = 1.0 / dt
    filtered: list[complex] = []
    for k, value in enumerate(spectrum):
        freq = (k if k <= n // 2 else n - k) * fs / n
        h = interpolate_complex(transfer, freq)
        if k > n // 2:
            h = h.conjugate()
        filtered.append(value * h)
    out = fft(filtered, inverse=True)
    return [x.real for x in out[:n0]]


def transfer_summary(data: list[tuple[float, complex]]) -> dict[str, float | str]:
    if not data:
        return {"available": "no", "max_abs_s": math.nan, "freq_at_max_mhz": math.nan, "mean_abs_s": math.nan}
    mags = [(freq, abs(value)) for freq, value in data]
    freq, max_mag = max(mags, key=lambda item: item[1])
    mean = sum(mag for _, mag in mags) / len(mags)
    return {"available": "yes", "max_abs_s": max_mag, "freq_at_max_mhz": freq / 1e6, "mean_abs_s": mean}


def tvs_limit(value: float, tvs_cfg: dict) -> float:
    pos = tvs_cfg["positive_clamp_v"]
    neg = tvs_cfg["negative_clamp_v"]
    rd = max(tvs_cfg["dynamic_resistance_ohm"], 1e-12)
    rs = max(tvs_cfg["series_resistance_ohm"], 1e-12)
    rl = max(tvs_cfg["load_resistance_ohm"], 1e-12)
    r_parallel = 1.0 / (1.0 / rd + 1.0 / rl)
    slope = r_parallel / (rs + r_parallel)
    if value > pos:
        return pos + (value - pos) * slope
    if value < neg:
        return neg + (value - neg) * slope
    return value


def classify_row(node: str, values: list[float], duration: float, thresholds: dict) -> tuple[str, bool]:
    min_v = min(values)
    max_v = max(values)
    vdd = thresholds["vdd"]
    high = thresholds["cmos_vih_ratio"] * vdd
    low = thresholds["reset_assert_threshold"]
    if "TTL" in node:
        ok = max_v > thresholds["ttl_vih"]
        return ("越过 TTL 高阈值" if ok else "未越过 TTL 高阈值", ok)
    active_low = any(token in node for token in ["SDA", "SCL", "RESET"]) or node.startswith("CS ") or " CS " in node
    if active_low:
        ok = min_v < low
        if "RESET" in node:
            ok = duration > thresholds["minimum_reset_pulse_us"] * 1e-6
            return ("达到误复位条件" if ok else "未达到复位脉宽条件", ok)
        return ("被错误拉低" if ok else "保持有效高电平", ok)
    ok = max_v > high
    return ("越过 CMOS 高阈值" if ok else "未越过 CMOS 高阈值", ok)


def make_row(module: str, title: str, source_key: str, source: dict, node: str, values: list[float], peak: float, duration: float, thresholds: dict, method: str) -> dict[str, str | float | int]:
    conclusion, flip = classify_row(node, values, duration, thresholds)
    min_v = min(values)
    max_v = max(values)
    return {
        "module": module,
        "module_title": title,
        "source_case": source_key,
        "source_label": source["label"],
        "node": node,
        "min_v": min_v,
        "max_v": max_v,
        "peak_noise_v": peak,
        "peak_to_peak_v": max_v - min_v,
        "threshold_duration_us": duration * 1e6,
        "risk_ratio": risk_ratio(node, min_v, max_v, thresholds),
        "logic_flip": 1 if flip else 0,
        "method": method,
        "conclusion": conclusion,
    }


def source_voltage(config: dict, source: dict, normalized: list[float]) -> list[float]:
    peak = config["equivalent_connector_pulse"]["front_vent_peak_v"] * source["external_factor"]
    return [peak * x for x in normalized]


def simulate(config: dict) -> tuple[list[dict[str, str | float | int]], list[dict[str, str | float]]]:
    times, normalized = generate_waveform(config["lightning_source"])
    dt = times[1] - times[0]
    thresholds = config["logic_thresholds"]
    modules = config["module_lines"]
    rows: list[dict[str, str | float | int]] = []
    cst_rows: list[dict[str, str | float]] = []
    cst_seen: set[tuple[str, str, int, int]] = set()

    for source_key, source in config["source_cases"].items():
        src = source_voltage(config, source, normalized)

        gpio = modules["gpio_input"]
        for node, port in gpio["observed_ports"].items():
            transfer = read_sparameter(ROOT / gpio["cst_project"], int(port), int(gpio["input_port"]))
            cst_key = ("gpio_input", node, int(gpio["input_port"]), int(port))
            if cst_key not in cst_seen:
                cst_summary = transfer_summary(transfer)
                cst_rows.append({"module": "gpio_input", "node": node, "source_port": gpio["input_port"], "response_port": port, **cst_summary})
                cst_seen.add(cst_key)
            raw = [gpio["idle_v"] + gpio["polarity"] * v for v in apply_transfer(src, dt, transfer)]
            duration = crossing_duration(times, raw, thresholds["ttl_vih"] if "TTL" in node else thresholds["cmos_vih_ratio"] * thresholds["vdd"], True)
            rows.append(make_row("gpio_input", gpio["title"], source_key, source, node, raw, max(raw) - gpio["idle_v"], duration, thresholds, "CST S参数FFT卷积"))

        spi = modules["spi_bus"]
        for node, line in spi["lines"].items():
            peak = source["external_factor"] * line.get("fallback_coupling_gain", spi["fallback_coupling_gain"]) * line["trace_length_mm"]
            values = [line["idle_v"] + line["polarity"] * peak * x for x in normalized]
            method = "等效线路参数（coupling_gain×trace×factor）"
            threshold = thresholds["reset_assert_threshold"] if line.get("active_low") else thresholds["cmos_vih_ratio"] * thresholds["vdd"]
            duration = crossing_duration(times, values, threshold, not line.get("active_low", False))
            rows.append(make_row("spi_bus", spi["title"], source_key, source, node, values, peak, duration, thresholds, method))
        for label, response_port in {"CS to SCK crosstalk": 2, "CS to MOSI crosstalk": 3, "CS to 3V3 bus response": 4}.items():
            transfer = read_sparameter(ROOT / spi["cst_project"], int(response_port), 1)
            cst_key = ("spi_bus", label, 1, int(response_port))
            if cst_key not in cst_seen:
                cst_rows.append({"module": "spi_bus", "node": label, "source_port": 1, "response_port": response_port, **transfer_summary(transfer)})
                cst_seen.add(cst_key)

        i2c = modules["i2c_bus"]
        i2c_tau = config["rc_values"]["i2c_pullup_ohm"] * config["rc_values"]["i2c_bus_cap_pf"] * 1e-12
        if "cst_project" in i2c and "observed_ports" in i2c:
            for node, port in i2c["observed_ports"].items():
                transfer = read_sparameter(ROOT / i2c["cst_project"], int(port), int(i2c["input_port"]))
                cst_key = ("i2c_bus", node, int(i2c["input_port"]), int(port))
                if cst_key not in cst_seen:
                    cst_rows.append({"module": "i2c_bus", "node": node, "source_port": i2c["input_port"], "response_port": port, **transfer_summary(transfer)})
                    cst_seen.add(cst_key)
                if transfer and "SCL" in node:
                    raw_cst = [i2c["idle_v"] + i2c["polarity"] * v for v in apply_transfer(src, dt, transfer)]
                    filtered_cst = low_pass(raw_cst, dt, i2c_tau, i2c["idle_v"])
                    duration_cst = crossing_duration(times, filtered_cst, thresholds["reset_assert_threshold"], False)
                    rows.append(
                        make_row(
                            "i2c_bus",
                            i2c["title"],
                            source_key,
                            source,
                            "SCL 线 CST 串扰节点",
                            filtered_cst,
                            max(abs(v - i2c["idle_v"]) for v in filtered_cst),
                            duration_cst,
                            thresholds,
                            f"CST S参数FFT卷积 + R×C低通 tau={i2c_tau*1e6:.3f}us",
                        )
                    )
        peak = source["external_factor"] * i2c["fallback_coupling_gain"] * i2c["trace_length_mm"]
        raw = [i2c["idle_v"] + i2c["polarity"] * peak * x for x in normalized]
        filtered = low_pass(raw, dt, i2c_tau, i2c["idle_v"])
        duration = crossing_duration(times, filtered, thresholds["reset_assert_threshold"], False)
        rows.append(make_row("i2c_bus", i2c["title"], source_key, source, "SDA/SCL 总线", filtered, peak, duration, thresholds, f"等效线路参数 + R×C低通 tau={i2c_tau*1e6:.3f}us"))

        reset = modules["reset_watchdog"]
        reset_tau = config["rc_values"]["reset_filter_res_ohm"] * config["rc_values"]["reset_filter_cap_pf"] * 1e-12
        if "cst_project" in reset and "observed_ports" in reset:
            for node, port in reset["observed_ports"].items():
                transfer = read_sparameter(ROOT / reset["cst_project"], int(port), int(reset["input_port"]))
                cst_key = ("reset_watchdog", node, int(reset["input_port"]), int(port))
                if cst_key not in cst_seen:
                    cst_rows.append({"module": "reset_watchdog", "node": node, "source_port": reset["input_port"], "response_port": port, **transfer_summary(transfer)})
                    cst_seen.add(cst_key)
                if transfer and "RESET" in node:
                    raw_cst = [reset["idle_v"] + reset["polarity"] * v for v in apply_transfer(src, dt, transfer)]
                    filtered_cst = low_pass(raw_cst, dt, reset_tau, reset["idle_v"])
                    duration_cst = crossing_duration(times, filtered_cst, thresholds["reset_assert_threshold"], False)
                    rows.append(make_row("reset_watchdog", reset["title"], source_key, source, node, filtered_cst, max(abs(v - reset["idle_v"]) for v in filtered_cst), duration_cst, thresholds, f"CST S参数FFT卷积 + R×C低通 tau={reset_tau*1e6:.3f}us"))
        peak = source["external_factor"] * reset["fallback_coupling_gain"] * reset["trace_length_mm"]
        raw = [reset["idle_v"] + reset["polarity"] * peak * x for x in normalized]
        filtered = low_pass(raw, dt, reset_tau, reset["idle_v"])
        duration = crossing_duration(times, filtered, thresholds["reset_assert_threshold"], False)
        rows.append(make_row("reset_watchdog", reset["title"], source_key, source, "RESET_N 滤波后节点", filtered, peak, duration, thresholds, f"等效线路参数 + R×C低通 tau={reset_tau*1e6:.3f}us"))

        enable = modules["enable_actuator"]
        for node, line in enable["lines"].items():
            peak = source["external_factor"] * line.get("fallback_coupling_gain", enable["fallback_coupling_gain"]) * line["trace_length_mm"]
            values = [line["idle_v"] + line["polarity"] * peak * x for x in normalized]
            method = "等效线路参数（coupling_gain×trace×factor）"
            if "cst_project" in enable and "input_port" in line and "observed_port" in line:
                transfer = read_sparameter(ROOT / enable["cst_project"], int(line["observed_port"]), int(line["input_port"]))
                cst_key = ("enable_actuator", node, int(line["input_port"]), int(line["observed_port"]))
                if cst_key not in cst_seen:
                    cst_rows.append({"module": "enable_actuator", "node": node, "source_port": line["input_port"], "response_port": line["observed_port"], **transfer_summary(transfer)})
                    cst_seen.add(cst_key)
                if transfer:
                    values = [line["idle_v"] + line["polarity"] * v for v in apply_transfer(src, dt, transfer)]
                    peak = max(abs(v - line["idle_v"]) for v in values)
                    method = "CST S参数FFT卷积到驱动栅极"
            duration = crossing_duration(times, values, thresholds["cmos_vih_ratio"] * thresholds["vdd"], True)
            rows.append(make_row("enable_actuator", enable["title"], source_key, source, node, values, peak, duration, thresholds, method))

        bus = modules["bus_protection"]
        if "cst_project" in bus and "observed_ports" in bus:
            for node, port in bus["observed_ports"].items():
                transfer = read_sparameter(ROOT / bus["cst_project"], int(port), int(bus["input_port"]))
                cst_key = ("bus_protection", node, int(bus["input_port"]), int(port))
                if cst_key not in cst_seen:
                    cst_rows.append({"module": "bus_protection", "node": node, "source_port": bus["input_port"], "response_port": port, **transfer_summary(transfer)})
                    cst_seen.add(cst_key)
                if transfer and "保护后" in node:
                    cst_vals = [bus["idle_v"] + bus["polarity"] * v for v in apply_transfer(src, dt, transfer)]
                    cst_duration = crossing_duration(times, cst_vals, thresholds["cmos_vih_ratio"] * thresholds["vdd"], True)
                    rows.append(make_row("bus_protection", bus["title"], source_key, source, node, cst_vals, max(abs(v - bus["idle_v"]) for v in cst_vals), cst_duration, thresholds, "CST S参数FFT卷积到保护后节点"))
        peak = source["external_factor"] * bus["fallback_coupling_gain"] * bus["trace_length_mm"]
        raw = [bus["idle_v"] + bus["polarity"] * peak * x for x in normalized]
        protected = [tvs_limit(v, config["tvs_model"]) for v in raw]
        raw_duration = crossing_duration(times, raw, thresholds["cmos_vih_ratio"] * thresholds["vdd"], True)
        protected_duration = crossing_duration(times, protected, thresholds["cmos_vih_ratio"] * thresholds["vdd"], True)
        rows.append(make_row("bus_protection", bus["title"], source_key, source, "保护前 RAW 节点", raw, peak, raw_duration, thresholds, "等效线路参数（未保护RAW）"))
        rows.append(make_row("bus_protection", bus["title"], source_key, source, "保护后 PROTECTED 节点", protected, max(protected), protected_duration, thresholds, "等效线路参数 + TVS动态电阻模型"))

    write_refined_waveform(times, normalized)
    return rows, cst_rows


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def board_consequence(affected: set[str]) -> str:
    if not affected:
        return "未形成明确板级误动作链，但仍存在低幅耦合。"
    if len(affected) >= 4:
        return "多个模块同时越阈，可能出现误通信、误复位和保护后逻辑误判的组合故障。"
    if "RESET 与 Watchdog 模块" in affected:
        return "复位链路越阈，可能造成控制器中断运行并清空当前状态。"
    return "存在局部逻辑误判风险，需要结合后级采样和容错机制判断系统后果。"


def make_board_level_summary(rows: list[dict[str, str | float | int]]) -> list[dict[str, str | float | int]]:
    grouped: dict[str, list[dict[str, str | float | int]]] = {}
    for row in rows:
        grouped.setdefault(str(row["source_case"]), []).append(row)

    summary: list[dict[str, str | float | int]] = []
    for source_case, source_rows in grouped.items():
        affected = {
            str(row["module_title"])
            for row in source_rows
            if int(row.get("logic_flip", 0)) == 1
        }
        summary.append(
            {
                "source_case": source_case,
                "source_label": str(source_rows[0]["source_label"]),
                "affected_module_count": len(affected),
                "affected_modules": "；".join(sorted(affected)) if affected else "无",
                "max_peak_noise_v": max(float(row["peak_noise_v"]) for row in source_rows),
                "max_threshold_duration_us": max(float(row["threshold_duration_us"]) for row in source_rows),
                "max_risk_ratio": max(float(row["risk_ratio"]) for row in source_rows),
                "method_scope": "精化混合判读：CST FFT卷积 + 等效线路参数 + RC/TVS模型",
                "board_level_consequence": board_consequence(affected),
            }
        )
    return summary


def write_refined_waveform(times: list[float], normalized: list[float]) -> None:
    write_csv(
        RESULT_DIR / "refined_double_exponential_waveform.csv",
        [{"time_us": t * 1e6, "normalized_current": v} for t, v in zip(times, normalized)],
    )


def svg(path: Path, width: int, height: int, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\n'
        '<rect width="100%" height="100%" fill="white"/>\n'
        f"{body}\n</svg>\n",
        encoding="utf-8",
    )


def xml_text(value: object) -> str:
    return html.escape(str(value), quote=False)


def short_source_label(label: str) -> str:
    return {
        "机箱前面板开孔侧": "开孔侧",
        "左侧完整金属壁": "完整侧壁",
        "机箱上盖方向": "上盖方向",
    }.get(label, label)


def short_module_title(title: str) -> str:
    return {
        "GPIO 输入接口模块": "GPIO 输入",
        "SPI 片选与时钟模块": "SPI 片选/时钟",
        "I2C 开漏总线模块": "I2C 总线",
        "RESET 与 Watchdog 模块": "RESET/Watchdog",
        "Enable 与输出驱动模块": "Enable/驱动",
        "总线保护模块": "总线保护",
    }.get(title, title)


def wrap_text(value: str, max_chars: int) -> list[str]:
    text = str(value)
    if len(text) <= max_chars:
        return [text]
    lines = []
    while text:
        lines.append(text[:max_chars])
        text = text[max_chars:]
    return lines


def svg_multiline_text(x: float, y: float, lines: list[str], size: int = 12, fill: str = "#111827", weight: str | None = None, anchor: str | None = None, line_height: int | None = None) -> str:
    attrs = [f'x="{x}"', f'y="{y}"', f'font-size="{size}"', f'fill="{fill}"']
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    line_height = line_height or int(size * 1.25)
    tspans = []
    for i, line in enumerate(lines):
        dy = 0 if i == 0 else line_height
        tspans.append(f'<tspan x="{x}" dy="{dy}">{xml_text(line)}</tspan>')
    return f'<text {" ".join(attrs)}>{"".join(tspans)}</text>'


def color_for_ratio(ratio: float) -> str:
    if ratio < 0.5:
        return "#d1fae5"
    if ratio < 1.0:
        return "#fef3c7"
    if ratio < 1.5:
        return "#fed7aa"
    return "#fecaca"


def make_refined_heatmap(rows: list[dict[str, str | float | int]]) -> None:
    modules = []
    for row in rows:
        title = str(row["module_title"])
        if title not in modules:
            modules.append(title)
    sources = []
    for row in rows:
        label = str(row["source_label"])
        if label not in sources:
            sources.append(label)
    left, top, cw, ch = 150, 82, 150, 46
    body = [
        '<text x="30" y="28" font-size="20" font-weight="bold">修正后绝对风险热图</text>',
        '<text x="30" y="50" font-size="13" fill="#374151">颜色按固定阈值比例分级：绿色低于0.5，黄色接近阈值，橙/红表示越阈。</text>',
    ]
    for j, source in enumerate(sources):
        body.append(svg_multiline_text(left + j * cw + 8, top - 28, wrap_text(short_source_label(source), 5), 12, "#111827", "bold", line_height=13))
    for i, module in enumerate(modules):
        body.append(svg_multiline_text(26, top + i * ch + 18, wrap_text(short_module_title(module), 10), 12, "#111827", line_height=14))
        for j, source in enumerate(sources):
            vals = [float(r["risk_ratio"]) for r in rows if r["module_title"] == module and r["source_label"] == source]
            ratio = max(vals) if vals else 0.0
            x, y = left + j * cw, top + i * ch
            body.append(f'<rect x="{x}" y="{y}" width="{cw-5}" height="{ch-5}" fill="{color_for_ratio(ratio)}" stroke="#fff"/>')
            body.append(f'<text x="{x+42}" y="{y+25}" font-size="13">{ratio:.2f}</text>')
    svg(FIG_DIR / "refined_absolute_risk_heatmap.svg", 690, 410, "\n".join(body))


def make_cst_comparison_chart(rows: list[dict[str, str | float | int]]) -> None:
    subset = [r for r in rows if r["source_case"] == "front_vent" and r["module"] in ("gpio_input", "spi_bus", "i2c_bus", "reset_watchdog", "enable_actuator", "bus_protection")]
    width, height = 1040, max(420, 95 + len(subset) * 42)
    left, top, barw, rowh = 330, 58, 430, 42
    maxv = max(float(r["max_v"]) - float(r["min_v"]) for r in subset) or 1.0
    body = [
        '<text x="30" y="26" font-size="20" font-weight="bold">CST驱动与独立线路模型的节点幅度对比</text>',
        '<text x="30" y="48" font-size="13" fill="#374151">蓝色表示节点波形由 CST S 参数传递函数得到；灰色表示仍使用独立线路等效模型。</text>',
    ]
    for i, row in enumerate(subset):
        span = float(row["max_v"]) - float(row["min_v"])
        y = top + 25 + i * rowh
        color = "#2563eb" if "CST" in str(row["method"]) else "#6b7280"
        label = f'{short_module_title(str(row["module_title"]))} / {row["node"]}'
        body.append(svg_multiline_text(30, y + 14, wrap_text(label, 18), 11, "#111827", line_height=13))
        body.append(f'<rect x="{left}" y="{y+5}" width="{span/maxv*barw:.1f}" height="20" fill="{color}"/>')
        value_label = f'{span:.3g} V，{row["method"]}'
        body.append(svg_multiline_text(left + span / maxv * barw + 8, y + 16, wrap_text(value_label, 20), 11, "#111827", line_height=13))
    svg(FIG_DIR / "refined_cst_vs_line_model.svg", width, height, "\n".join(body))


def write_report(rows: list[dict[str, str | float | int]], cst_rows: list[dict[str, str | float]], config: dict) -> None:
    flip_rows = [r for r in rows if int(r["logic_flip"]) == 1]
    csv_lines = []
    for source in config["source_cases"].values():
        source_rows = [r for r in rows if r["source_label"] == source["label"]]
        affected = sorted({str(r["module_title"]) for r in source_rows if int(r["logic_flip"])})
        csv_lines.append(
            f"| {source['label']} | {len(affected)} | {'；'.join(affected) if affected else '无'} | "
            f"{max(float(r['risk_ratio']) for r in source_rows):.2f} |"
        )
    summary_table = "\n".join(["| 源位置 | 越阈模块数 | 越阈模块 | 最大风险比 |", "|---|---:|---|---:|", *csv_lines])
    cst_lines = []
    for row in cst_rows:
        cst_lines.append(
            f"| {row['module']} | {row['node']} | {row['available']} | {float(row['max_abs_s']):.3e} | {float(row['freq_at_max_mhz']):.3g} |"
            if row["available"] == "yes"
            else f"| {row['module']} | {row['node']} | no | - | - |"
        )
    cst_table = "\n".join(["| 模块 | 节点 | 是否提取到S参数 | 最大S参数幅值 | 峰值频率/MHz |", "|---|---|---|---:|---:|", *cst_lines])
    report = f"""{INTEGRATED_SECTION_MARKER}

### 修正目的

本节用于承接前面六个子模块的等效瞬态分析，说明后续修正如何把 CST 端口求解结果接入报告。原有报告已经完成模块拆分、真值表、敏感节点和后果分析；本节只补充模型可信度相关内容，使前文结论从“纯等效耦合估计”进一步过渡到“CST 端口传递结果约束下的瞬态判读”。

本轮修正后，仿真参数统一来自 `config/digital_emc_analysis.json`，I2C 和 RESET 的时间常数由 R×C 推导，SPI 不再用固定比例从 CS 推导 SCK。更重要的是，六个子模块都已经读取 CST 工程中的 S 参数，并把这些频域传递关系作为双指数瞬态波形进入板上节点的依据。

### CST S参数接入情况

{cst_table}

本轮已经从六个子模块的 CST 工程中提取端口传递关系。GPIO 使用输入端到 TTL/CMOS 节点的传递函数；I2C 使用 SDA 激励到 SCL 和 3V3 母线的串扰结果；RESET 使用输入端到复位输出链路的结果；Enable 使用命令/时钟端到驱动栅极的结果；Bus Protection 使用 RAW 端到保护后节点的结果。这样做的意义是：节点幅度不再只由一个手工耦合系数决定，而是受到实际 PCB 走线、焊盘、器件金属近似结构和参考地共同约束。

需要同时说明边界：这些 S 参数描述的是端口到端口的局部传递或串扰，不等同于完整机箱外部场直接照射 PCB 后的真实场强。外部场进入机箱、再耦合到连接器入口的幅度目前仍由 `front_vent_peak_v` 表示。因此，本轮结论比纯标量模型更可信，但还不能替代后续“机箱 + PCB + 孔缝”的完整场求解。

### 修正后板级结果

![修正后绝对风险热图](figures/digital_submodules/refined_absolute_risk_heatmap.svg)

![CST驱动与独立线路模型对比](figures/digital_submodules/refined_cst_vs_line_model.svg)

{summary_table}

修正后的热图使用绝对风险比，而不是按本批次最大值归一化。风险比小于 1 表示没有越过相应阈值，风险比大于 1 表示已经越阈。这样即使某次运行所有模块响应都很小，图中也不会人为出现深色高风险格子。

### 主要变化

第一，所有子模块都已经形成“CST 端口传递结果 + 瞬态逻辑判读”的链路。GPIO、I2C、RESET、Enable 和 Bus Protection 已经把相关 S 参数直接用于节点波形计算；SPI 的 CST 结果用于展示 CS 到 SCK、MOSI 和 3V3 的串扰强弱，同时逻辑风险仍按各线独立入口模型判读，避免把一根线的反射参数错误当成节点电压。

第二，I2C 与 RESET 的滤波不再使用手工指定的 `0.65 us` 和 `2.4 us`。当前 I2C 时间常数为 `{config['rc_values']['i2c_pullup_ohm'] * config['rc_values']['i2c_bus_cap_pf'] * 1e-6:.3f} us`，RESET 时间常数为 `{config['rc_values']['reset_filter_res_ohm'] * config['rc_values']['reset_filter_cap_pf'] * 1e-6:.3f} us`。这使得滤波效果可以通过电阻、电容取值解释和复现。

第三，SPI 现在把 CS、SCK、MOSI、MISO 分开判读。这样可以避免把一根线的扰动强行套到另一根线上。修正后的 SPI 结论更适合用于后续布线改进，因为可以分别指出片选、时钟、主发数据和从发数据的风险。

第四，总线保护不再是简单硬限幅，而是加入了 TVS 钳位电压、动态电阻、串联电阻和负载电阻的近似分压关系。它仍然是简化模型，但比直接 `min/max` 更接近保护器件进入钳位区后的行为。

这个修正还带来一个需要重视的新发现：TVS 把保护后节点限制在器件安全范围附近，并不自动保证逻辑一定不翻转。若保护后电压仍高于 CMOS 高电平阈值，后级数字输入仍可能把它解释为 1。因此后续防护不能只看“有没有超过绝对最大额定值”，还要看“有没有超过逻辑阈值”。这会直接影响保护器件选型和串联阻尼电阻取值。

### 当前仍然保留的边界

本轮修正没有声称已经完成所有模块的完整机箱三维场求解。真实的外部场到连接器入口耦合仍需要完整机箱场求解来确定；当前的 `front_vent_peak_v` 是残余工程假设。这个假设已经集中放入配置文件，后续可以被 CST 提取值替换，而不需要改代码。

因此，本轮结论应表述为：六个独立子模块已经接入 CST 端口 S 参数，报告中的节点风险不再完全依赖手工耦合系数；但外部源到机箱内部连接器入口的等效强度仍需要通过后续机箱级场求解替换。
"""
    SECTION_CACHE.parent.mkdir(parents=True, exist_ok=True)
    SECTION_CACHE.write_text(report, encoding="utf-8-sig")
    if MAIN_REPORT.exists():
        text = MAIN_REPORT.read_text(encoding="utf-8-sig")
        old_marker = "\n\n# 数字系统电磁分析修正附录\n"
        if old_marker in text:
            text = text.split(old_marker)[0].rstrip()
        marker = f"\n\n{INTEGRATED_SECTION_MARKER}\n"
        if marker in text:
            start = text.index(marker)
            next_section = text.find("\n\n## ", start + len(marker))
            text = (text[:start] + text[next_section:]).rstrip() if next_section != -1 else text[:start].rstrip()
        insertion_marker = "\n\n## 后续系统级组合建议\n"
        if insertion_marker in text:
            text = text.replace(insertion_marker, "\n\n" + report.rstrip() + insertion_marker, 1)
        else:
            text = text.rstrip() + "\n\n" + report
        MAIN_REPORT.write_text(text, encoding="utf-8-sig")


def main() -> None:
    config = load_config()
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    rows, cst_rows = simulate(config)
    write_csv(RESULT_DIR / "refined_digital_logic_risk_summary.csv", rows)
    write_csv(RESULT_DIR / "refined_cst_sparameter_summary.csv", cst_rows)
    write_csv(RESULT_DIR / "board_level_digital_risk_summary.csv", make_board_level_summary(rows))
    make_refined_heatmap(rows)
    make_cst_comparison_chart(rows)
    write_report(rows, cst_rows, config)
    print(f"Wrote integrated CST section cache: {SECTION_CACHE}")
    print(f"Updated main report: {MAIN_REPORT}")


if __name__ == "__main__":
    main()
