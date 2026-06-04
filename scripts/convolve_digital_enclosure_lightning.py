"""Convolve closed-loop enclosure S-parameters with the midterm lightning pulse.

This script does not invent a scalar coupling coefficient.  It uses the CST
closed-loop transfer curves S(i,17) and a clearly stated source-port voltage
model:

    V_source(t) = I_lightning(t) * source_impedance_ohm

The mapping is a severe source-port stress case, not a claim that a real
lightning channel applies that voltage directly to the small CST dipole.
"""

from __future__ import annotations

import csv
import json
import math
from cmath import exp
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "pycubed_digital_modules.json"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
SUMMARY = RESULT_DIR / "source_position_coupling_summary.csv"
OUT_SUMMARY = RESULT_DIR / "lightning_time_domain_summary.csv"
OUT_SUMMARY_SCALE1P3 = RESULT_DIR / "lightning_time_domain_summary_scale1p3.csv"
WAVEFORM_DIR = RESULT_DIR / "lightning_waveforms"
WAVEFORM_DIR_SCALE1P3 = RESULT_DIR / "lightning_waveforms_scale1p3"
FIG_DIR = ROOT / "reports" / "figures" / "digital_enclosure_field_sweep"
REPORT = ROOT / "reports" / "digital_enclosure_lightning_time_domain_report.md"
SOURCE_PORT = 17
SOURCE_IMPEDANCE_OHM = 400.0
SOURCE_SCALE_FOR_FIGURES = 1.3
N_SAMPLES = 8192
DT_SECONDS = 10e-9

ERROR_POLARITY = {
    "GPIO_TTL_INPUT": "positive",
    "GPIO_CMOS_INPUT": "positive",
    "SPI_CS": "negative",
    "SPI_SCK": "positive",
    "SPI_MOSI": "positive",
    "SPI_MISO": "positive",
    "I2C_SDA": "negative",
    "I2C_SCL": "negative",
    "RESET_IN": "negative",
    "ENABLE_LATCH_IN": "positive",
    "ACTUATOR_OUT": "positive",
    "BUS_RAW_1": "positive",
    "BUS_RAW_2": "positive",
    "BUS_PROTECTED_1": "positive",
    "BUS_PROTECTED_2": "positive",
    "POWER_3V3_BUS": "absolute",
}


def load_lightning_params() -> dict[str, float]:
    with CONFIG.open("r", encoding="utf-8") as f:
        config = json.load(f)
    lightning = config["digital_analysis"]["lightning"]
    alpha = float(lightning.get("alpha_decay", 50_000.0))
    beta = float(lightning.get("beta_rise", 1_000_000.0))
    target_peak_current = float(lightning.get("front_factor", 1.04)) * float(lightning.get("peak_current_a", 30_000.0))
    shape_peak = double_exp_shape_peak(alpha, beta)
    coefficient = target_peak_current / shape_peak
    return {
        "alpha": alpha,
        "beta": beta,
        "target_peak_current_a": target_peak_current,
        "shape_peak": shape_peak,
        "coefficient_a": coefficient,
    }


def double_exp_shape_peak(alpha: float, beta: float) -> float:
    t_peak = math.log(beta / alpha) / (beta - alpha)
    return math.exp(-alpha * t_peak) - math.exp(-beta * t_peak)


def lightning_current(t: float, coefficient: float, alpha: float, beta: float) -> float:
    return coefficient * (math.exp(-alpha * t) - math.exp(-beta * t))


def fft(values: list[complex], inverse: bool = False) -> list[complex]:
    n = len(values)
    if n == 1:
        return values[:]
    if n & (n - 1):
        raise ValueError("FFT length must be a power of two")
    even = fft(values[0::2], inverse)
    odd = fft(values[1::2], inverse)
    angle_sign = 1.0 if inverse else -1.0
    factor = [exp(angle_sign * 2j * math.pi * k / n) * odd[k] for k in range(n // 2)]
    out = [0j] * n
    for k in range(n // 2):
        out[k] = even[k] + factor[k]
        out[k + n // 2] = even[k] - factor[k]
    if inverse:
        return [x / 2.0 for x in out]
    return out


def read_transfer(case: str, port_number: str, port_label: str) -> list[tuple[float, complex]]:
    path = RESULT_DIR / f"{case}_S{port_number}_{SOURCE_PORT}_{port_label}.csv"
    data: list[tuple[float, complex]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            freq_hz = float(row["freq_ghz"]) * 1e9
            data.append((freq_hz, complex(float(row["real"]), float(row["imag"]))))
    return data


def interpolate_transfer(data: list[tuple[float, complex]], freq_hz: float) -> complex:
    if not data:
        return 0j
    if freq_hz <= data[0][0]:
        return data[0][1]
    if freq_hz >= data[-1][0]:
        return data[-1][1]
    lo = 0
    hi = len(data) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if data[mid][0] <= freq_hz:
            lo = mid
        else:
            hi = mid
    f0, h0 = data[lo]
    f1, h1 = data[hi]
    t = (freq_hz - f0) / (f1 - f0)
    return h0 + (h1 - h0) * t


def apply_transfer(source: list[float], transfer: list[tuple[float, complex]], dt: float) -> list[float]:
    n = len(source)
    spectrum = fft([complex(v, 0.0) for v in source])
    fs = 1.0 / dt
    filtered: list[complex] = []
    for k, value in enumerate(spectrum):
        if k <= n // 2:
            freq = k * fs / n
            h = interpolate_transfer(transfer, freq)
        else:
            freq = (n - k) * fs / n
            h = interpolate_transfer(transfer, freq).conjugate()
        filtered.append(value * h)
    return [x.real for x in fft(filtered, inverse=True)]


def read_summary_rows() -> list[dict[str, str]]:
    with SUMMARY.open("r", encoding="utf-8-sig", newline="") as f:
        return [row for row in csv.DictReader(f) if row["status"] == "solved"]


def error_metric(value: float, polarity: str) -> float:
    if polarity == "negative":
        return -value
    if polarity == "absolute":
        return abs(value)
    return value


def directional_peak(values: list[float], polarity: str) -> float:
    return max(0.0, max(error_metric(value, polarity) for value in values))


def crossing_duration(times: list[float], values: list[float], threshold: float, polarity: str) -> float:
    total = 0.0
    for idx in range(1, len(times)):
        a = error_metric(values[idx - 1], polarity) >= threshold
        b = error_metric(values[idx], polarity) >= threshold
        if a and b:
            total += times[idx] - times[idx - 1]
        elif a or b:
            total += 0.5 * (times[idx] - times[idx - 1])
    return total


def write_waveform(path: Path, times: list[float], source: list[float], response: list[float]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time_s", "source_v", "response_v"])
        for t, src, resp in zip(times, source, response):
            writer.writerow([t, src, resp])


def fmt(value: float, digits: int = 3) -> str:
    if math.isnan(value):
        return "-"
    if math.isinf(value):
        return "inf"
    return f"{value:.{digits}g}"


def fmt_plain(value: float) -> str:
    if abs(value) >= 1:
        return f"{value:.2f}".rstrip("0").rstrip(".")
    if abs(value) >= 0.01:
        return f"{value:.3f}".rstrip("0").rstrip(".")
    return f"{value:.4f}".rstrip("0").rstrip(".")


def svg_bar(path: Path, rows: list[dict[str, str]]) -> None:
    rows = [row for row in rows if row.get("case") == "front_vent"]
    top = sorted(rows, key=lambda row: float(row["risk_ratio"]), reverse=True)[:12]
    width = 1100
    height = 70 + 40 * len(top)
    max_value = max(float(row["error_direction_peak_v"]) for row in top) or 1.0
    body = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (width, height, width, height),
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]
    for idx, row in enumerate(top):
        y = 38 + idx * 40
        value = float(row["error_direction_peak_v"])
        ratio = float(row["risk_ratio"])
        bar = 430 * value / max_value
        label = row["port_label"]
        body.append(f'<text x="28" y="{y + 16}" font-size="12">{label}</text>')
        body.append(f'<rect x="260" y="{y}" width="{bar:.1f}" height="22" fill="#A65F5B"/>')
        body.append(f'<text x="{270 + bar:.1f}" y="{y + 16}" font-size="12">{fmt_plain(value)} V</text>')
        body.append(f'<text x="880" y="{y + 16}" font-size="12" fill="#374151">风险比 {fmt_plain(ratio)}</text>')
    body.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(body), encoding="utf-8")


def write_report(rows: list[dict[str, str]], params: dict[str, float], source_peak_v: float) -> None:
    strongest = sorted(rows, key=lambda row: float(row["risk_ratio"]), reverse=True)[:12]
    table = [
        "| 排名 | 源位置 | 端口 | 错误方向 | 错误方向峰值/V | 响应绝对峰值/V | 阈值余量/V | 风险比 | 越阈持续时间/us |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for index, row in enumerate(strongest, start=1):
        table.append(
            f"| {index} | {row['case']} | {row['port_label']} | {row['error_polarity']} | "
            f"{fmt(float(row['error_direction_peak_v']))} | {fmt(float(row['peak_abs_response_v']))} | "
            f"{fmt(float(row['threshold_margin_v']))} | {fmt(float(row['risk_ratio']))} | "
            f"{fmt(float(row['crossing_duration_s']) * 1e6)} |"
        )
    max_ratio = max(float(row["risk_ratio"]) for row in rows)
    conclusion = (
        "该端口源上界工况下仍未出现逻辑越阈。"
        if max_ratio < 1.0
        else "该端口源上界工况下存在超过阈值的端口，需要注意这不是自然雷电绝对结论，而是端口源换算工况。"
    )
    text = f"""# 数字整板闭环 S 参数与双指数雷电脉冲卷积报告

生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 方法边界

本文件解决的是此前悬空的一个环节：不再只看 `max|S|`，而是把中期报告中的双指数雷电流波形转换为端口 {SOURCE_PORT} 的时间波形，再与闭环 CST 提取的 `S(i,{SOURCE_PORT})` 做频域卷积，得到 PCB 端口的时域响应。

源端口换算采用明确公式 `V_source(t)=I_lightning(t)×{SOURCE_IMPEDANCE_OHM:g} ohm`。其中双指数电流已经修正为真实峰值 `{fmt(params['target_peak_current_a'])} A`，修正后的前因子为 `{fmt(params['coefficient_a'])} A`。因此源端口电压峰值为 `{fmt(source_peak_v)} V`。

这是一种端口源强激励工况，不等价于真实雷击通道或平面波照射的绝对场强。它的价值是：在同一个已求解的机箱闭环模型里，给出各数字端口对中期报告波形的时域响应，而不是只给高频 `max|S|`。

## 主要结论

{conclusion} 本轮最大风险比为 `{fmt(max_ratio)}`。

![双指数端口源卷积峰值排序](figures/digital_enclosure_field_sweep/lightning_time_domain_peak_rank.svg)

## 峰值排序

{chr(10).join(table)}

## 低频外推限制

CST 曲线最低频点为 1 MHz，而双指数雷电脉冲的大量能量低于 1 MHz。脚本对 1 MHz 以下的传递函数采用 1 MHz 结果保持不变的外推方式。这比直接使用高频 `max|S|` 更接近时域分析，但仍然不是 DC 到 MHz 全频段已求解结果。若要进一步提高可信度，需要把闭环 CST 求解下限继续降低，或改用时域场源直接求解。

## 输出文件

- 汇总 CSV：`results/digital_enclosure_field_sweep/lightning_time_domain_summary.csv`
- 端口波形 CSV：`results/digital_enclosure_field_sweep/lightning_waveforms/`
- 图：`reports/figures/digital_enclosure_field_sweep/lightning_time_domain_peak_rank.svg`
"""
    REPORT.write_text(text, encoding="utf-8-sig")


def calculate_time_domain_rows(
    rows: list[dict[str, str]],
    times: list[float],
    source_v: list[float],
    source_peak_v: float,
    waveform_dir: Path,
    waveform_tag: str,
) -> list[dict[str, str]]:
    out_rows: list[dict[str, str]] = []
    waveform_dir.mkdir(parents=True, exist_ok=True)
    for row in rows:
        transfer = read_transfer(row["case"], row["port_number"], row["port_label"])
        response = apply_transfer(source_v, transfer, DT_SECONDS)
        peak_abs = max(abs(v) for v in response)
        positive_peak = max(response)
        negative_peak = min(response)
        polarity = ERROR_POLARITY.get(row["port_label"], "positive")
        peak_error = directional_peak(response, polarity)
        threshold = float(row["source_voltage_for_threshold_v"]) * float(row["max_abs_s"])
        duration = crossing_duration(times, response, threshold, polarity)
        waveform_name = f"{row['case']}_S{row['port_number']}_{SOURCE_PORT}_{row['port_label']}_{waveform_tag}.csv"
        write_waveform(waveform_dir / waveform_name, times, source_v, response)
        out_rows.append(
            {
                "case": row["case"],
                "port_number": row["port_number"],
                "port_label": row["port_label"],
                "error_polarity": polarity,
                "threshold_margin_v": f"{threshold:.12g}",
                "error_direction_peak_v": f"{peak_error:.12g}",
                "peak_abs_response_v": f"{peak_abs:.12g}",
                "positive_peak_v": f"{positive_peak:.12g}",
                "negative_peak_v": f"{negative_peak:.12g}",
                "risk_ratio": f"{(peak_error / threshold if threshold > 0 else math.inf):.12g}",
                "crossing_duration_s": f"{duration:.12g}",
                "source_peak_v": f"{source_peak_v:.12g}",
                "waveform_csv": str((waveform_dir / waveform_name).relative_to(ROOT)),
            }
        )
    return out_rows


def write_time_domain_summary(path: Path, out_rows: list[dict[str, str]]) -> None:
    fields = [
        "case",
        "port_number",
        "port_label",
        "error_polarity",
        "threshold_margin_v",
        "error_direction_peak_v",
        "peak_abs_response_v",
        "positive_peak_v",
        "negative_peak_v",
        "risk_ratio",
        "crossing_duration_s",
        "source_peak_v",
        "waveform_csv",
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(out_rows)


def main() -> None:
    params = load_lightning_params()
    times = [idx * DT_SECONDS for idx in range(N_SAMPLES)]
    current = [lightning_current(t, params["coefficient_a"], params["alpha"], params["beta"]) for t in times]
    source_v = [i * SOURCE_IMPEDANCE_OHM for i in current]
    source_peak_v = max(abs(v) for v in source_v)
    rows = read_summary_rows()

    base_rows = calculate_time_domain_rows(rows, times, source_v, source_peak_v, WAVEFORM_DIR, "lightning")
    write_time_domain_summary(OUT_SUMMARY, base_rows)
    write_report(base_rows, params, source_peak_v)

    scaled_source_v = [v * SOURCE_SCALE_FOR_FIGURES for v in source_v]
    scaled_source_peak_v = source_peak_v * SOURCE_SCALE_FOR_FIGURES
    scaled_rows = calculate_time_domain_rows(
        rows,
        times,
        scaled_source_v,
        scaled_source_peak_v,
        WAVEFORM_DIR_SCALE1P3,
        "lightning_scale1p3",
    )
    write_time_domain_summary(OUT_SUMMARY_SCALE1P3, scaled_rows)
    svg_bar(FIG_DIR / "lightning_time_domain_peak_rank.svg", scaled_rows)
    print(f"Wrote lightning convolution summary: {OUT_SUMMARY}")
    print(f"Wrote 1.3x lightning convolution summary: {OUT_SUMMARY_SCALE1P3}")
    print(f"Wrote lightning convolution report: {REPORT}")


if __name__ == "__main__":
    main()
