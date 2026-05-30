"""Hybrid TD (low-freq) + FD (high-freq) lightning waveform synthesis.

Principle:
  - CST TD transient solves DC-5 MHz with coarse TLM mesh (single-machine feasible)
  - CST FD S-parameters cover 1-500 MHz (already solved)
  - Crossover at ~3 MHz: TD dominates below, FD fills in above
  - V_hybrid(t) = lowpass(V_TD, fc) + highpass(V_FD_conv, fc)

This gives physically meaningful V(t) with correct low-frequency content
(DC-1 MHz, where lightning energy is concentrated) while reusing existing
high-frequency S-parameter data.
"""

from __future__ import annotations

import argparse
import csv
import math
from dataclasses import dataclass
from pathlib import Path

try:
    import numpy as np
    from scipy import signal, interpolate
except ModuleNotFoundError:  # fallback reporting can run without scientific deps
    np = None  # type: ignore[assignment]
    signal = None  # type: ignore[assignment]
    interpolate = None  # type: ignore[assignment]

ROOT = Path(__file__).resolve().parents[1]
TD_LOWFREQ_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "td_waveforms_lowfreq"
FD_SPARAM_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
FD_WAVEFORM_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "lightning_waveforms"
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep" / "hybrid_waveforms"
FIG_DIR = ROOT / "reports" / "figures" / "hybrid_td_fd"
REPORT = ROOT / "reports" / "hybrid_td_fd_synthesis_report.md"

CROSSOVER_HZ = 3e6
FILTER_ORDER = 4


@dataclass(frozen=True)
class Port:
    number: int
    label: str


PORTS = [
    Port(1, "GPIO_TTL_INPUT"), Port(2, "GPIO_CMOS_INPUT"),
    Port(3, "SPI_CS"), Port(4, "SPI_SCK"),
    Port(5, "I2C_SDA"), Port(6, "I2C_SCL"),
    Port(7, "RESET_IN"), Port(8, "ENABLE_LATCH_IN"),
    Port(9, "ACTUATOR_OUT"), Port(10, "BUS_PROTECTED_1"),
    Port(11, "BUS_PROTECTED_2"), Port(12, "POWER_3V3_BUS"),
    Port(13, "SPI_MOSI"), Port(14, "SPI_MISO"),
    Port(15, "BUS_RAW_1"), Port(16, "BUS_RAW_2"),
]
FOCUS = {5, 13, 4, 12}


def load_td_waveform(port: Port) -> tuple[np.ndarray, np.ndarray] | None:
    """Load CST TD V(t) for a port. Returns (t_us, v) or None."""
    candidates = list(TD_LOWFREQ_DIR.glob(f"*port{port.number:02d}*{port.label}*v_t.csv"))
    if not candidates:
        candidates = list(TD_LOWFREQ_DIR.glob(f"*{port.label}*v_t.csv"))
    if not candidates:
        return None
    ts, vs = [], []
    with candidates[0].open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ts.append(float(row["time_us"]))
            vs.append(float(row["voltage_v"]))
    return np.array(ts, dtype=np.float64), np.array(vs, dtype=np.float64)


def load_fd_waveform(port: Port) -> tuple[np.ndarray, np.ndarray] | None:
    """Load FD convolution V(t) for a port. Returns (t_s, v) or None."""
    path = FD_WAVEFORM_DIR / f"front_vent_S{port.number}_17_{port.label}_lightning.csv"
    if not path.exists():
        return None
    ts, vs = [], []
    with path.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ts.append(float(row["time_s"]))
            vs.append(float(row["response_v"]))
    if np is None:
        return [value * 1e6 for value in ts], vs  # type: ignore[return-value]
    return np.array(ts, dtype=np.float64) * 1e6, np.array(vs, dtype=np.float64)


def butter_lowpass_filter(data: np.ndarray, fs: float, cutoff: float, order: int) -> np.ndarray:
    """Apply zero-phase Butterworth lowpass filter."""
    nyq = fs / 2.0
    if cutoff >= nyq * 0.95:
        return data.copy()
    b, a = signal.butter(order, cutoff / nyq, btype="low")
    return signal.filtfilt(b, a, data)


def butter_highpass_filter(data: np.ndarray, fs: float, cutoff: float, order: int) -> np.ndarray:
    """Apply zero-phase Butterworth highpass filter."""
    nyq = fs / 2.0
    if cutoff <= 0:
        return data.copy()
    if cutoff / nyq >= 0.95:
        return np.zeros_like(data)
    b, a = signal.butter(order, cutoff / nyq, btype="high")
    return signal.filtfilt(b, a, data)


def compute_hybrid(
    td_t: np.ndarray, td_v: np.ndarray,
    fd_t: np.ndarray, fd_v: np.ndarray,
    crossover_hz: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Synthesize hybrid waveform from TD low-freq and FD high-freq components.

    Returns: (t_common, v_hybrid, v_td_low, v_fd_high, v_fd_full)
    """
    fs_td = 1.0 / float(np.median(np.diff(td_t)) * 1e-6)
    fs_fd = 1.0 / float(np.median(np.diff(fd_t)) * 1e-6)

    td_low = butter_lowpass_filter(td_v, fs_td, crossover_hz, FILTER_ORDER)

    interp = interpolate.interp1d(fd_t, fd_v, kind="linear", bounds_error=False, fill_value=0.0)
    fd_on_td = interp(td_t)
    fd_high = butter_highpass_filter(fd_on_td, fs_fd, crossover_hz, FILTER_ORDER)

    v_hybrid = td_low + fd_high
    return td_t, v_hybrid, td_low, fd_high, fd_on_td


def crossover_consistency(
    td_t: np.ndarray, td_v: np.ndarray,
    fd_t: np.ndarray, fd_v: np.ndarray,
    crossover_hz: float,
) -> dict[str, float]:
    """Check TD/FD agreement in the crossover band."""
    fs_td = 1.0 / float(np.median(np.diff(td_t)) * 1e-6)
    fs_fd = 1.0 / float(np.median(np.diff(fd_t)) * 1e-6)
    f_lo = crossover_hz * 0.5
    f_hi = crossover_hz * 2.0

    td_band = butter_highpass_filter(
        butter_lowpass_filter(td_v, fs_td, f_hi, 2), fs_td, f_lo, 2
    )
    interp_fd = interpolate.interp1d(fd_t, fd_v, kind="linear", bounds_error=False, fill_value=0.0)
    fd_on_td = interp_fd(td_t)
    fd_band = butter_highpass_filter(
        butter_lowpass_filter(fd_on_td, fs_fd, f_hi, 2), fs_fd, f_lo, 2
    )

    td_rms = float(np.sqrt(np.mean(td_band ** 2)))
    fd_rms = float(np.sqrt(np.mean(fd_band ** 2)))
    rms_ratio = td_rms / fd_rms if fd_rms > 0 else float("inf")

    valid = ~np.isnan(td_band) & ~np.isnan(fd_band)
    if valid.sum() < 2:
        return {"crossover_rms_ratio": rms_ratio, "crossover_pearson_r": float("nan")}

    td_valid = td_band[valid]
    fd_valid = fd_band[valid]
    ma, mb = td_valid.mean(), fd_valid.mean()
    num = float(np.sum((td_valid - ma) * (fd_valid - mb)))
    da = float(np.sqrt(np.sum((td_valid - ma) ** 2)))
    db = float(np.sqrt(np.sum((fd_valid - mb) ** 2)))
    r = num / (da * db) if da > 0 and db > 0 else float("nan")
    return {"crossover_rms_ratio": rms_ratio, "crossover_pearson_r": r}


def write_comparison_svg(
    path: Path, title: str,
    td_t: np.ndarray, td_v: np.ndarray,
    fd_t: np.ndarray, fd_v: np.ndarray,
    hyb_t: np.ndarray, hyb_v: np.ndarray,
) -> None:
    """Write a three-curve SVG: TD low-freq, FD full, hybrid."""
    width, height = 960, 480
    left, right, top, bottom = 80, 30, 40, 60

    all_x = np.concatenate([td_t, fd_t, hyb_t])
    all_y = np.concatenate([td_v, fd_v, hyb_v])
    xmin, xmax = float(all_x.min()), float(all_x.max())
    ymin, ymax = float(all_y.min()), float(all_y.max())
    if ymax == ymin:
        ymax, ymin = ymin + 1.0, ymin - 1.0

    def sx(x):
        return left + (x - xmin) / (xmax - xmin) * (width - left - right)
    def sy(y):
        return top + (ymax - y) / (ymax - ymin) * (height - top - bottom)

    def polyline(xv, yv):
        if len(xv) == 0:
            return ""
        pts = " ".join(f"{sx(xv[i]):.1f},{sy(yv[i]):.1f}" for i in range(0, len(xv), max(1, len(xv) // 800)))
        return f'<polyline points="{pts}" '

    def make_path(xv, yv, color, width_px, label, idx):
        pts = " ".join(f"{sx(xv[i]):.1f},{sy(yv[i]):.1f}" for i in range(0, len(xv), max(1, len(xv) // 800)))
        ly = 50 + idx * 22
        return (
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width_px}"/>'
            f'<line x1="{width - 250}" y1="{ly}" x2="{width - 220}" y2="{ly}" stroke="{color}" stroke-width="2"/>'
            f'<text x="{width - 212}" y="{ly + 5}" font-family="Arial" font-size="13">{label}</text>'
        )

    svg = f"""<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect width="100%" height="100%" fill="white"/>
<text x="{left}" y="26" font-family="Arial" font-size="17" font-weight="bold">{title}</text>
<text x="{left}" y="46" font-family="Arial" font-size="12" fill="#6b7280">crossover = {CROSSOVER_HZ/1e6:.0f} MHz  |  blue=CST TD low-freq  |  red=FD convolution  |  green=hybrid</text>
<line x1="{left}" y1="{height - bottom}" x2="{width - right}" y2="{height - bottom}" stroke="#9ca3af"/>
<line x1="{left}" y1="{top}" x2="{left}" y2="{height - bottom}" stroke="#9ca3af"/>
<text x="{width/2:.0f}" y="{height - 18}" font-family="Arial" font-size="13" fill="#374151">time (us)</text>
{make_path(td_t, td_v, "#2563eb", 1.5, "CST TD low-freq V(t)", 0)}
{make_path(fd_t, fd_v, "#dc2626", 1.5, "FD FFT convolution V(t)", 1)}
{make_path(hyb_t, hyb_v, "#16a34a", 2.0, "Hybrid V(t)", 2)}
</svg>"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crossover-mhz", type=float, default=CROSSOVER_HZ / 1e6)
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    crossover_hz = args.crossover_mhz * 1e6

    if not (TD_LOWFREQ_DIR.exists() and any(TD_LOWFREQ_DIR.glob("*_v_t.csv"))):
        RESULT_DIR.mkdir(parents=True, exist_ok=True)
        fallback_rows = []
        for port in PORTS:
            fd = load_fd_waveform(port)
            if fd is None:
                fallback_rows.append({"port": port.number, "label": port.label, "status": "fd_missing", "fd_peak_v": float("nan")})
                continue
            fd_t, fd_v = fd
            out_csv = RESULT_DIR / f"front_vent_S{port.number}_17_{port.label}_fd_only_fallback.csv"
            with out_csv.open("w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["time_us", "v_hybrid", "v_td_low", "v_fd_high", "v_fd_full"])
                for i in range(len(fd_t)):
                    w.writerow([float(fd_t[i]), float(fd_v[i]), 0.0, float(fd_v[i]), float(fd_v[i])])
            fallback_rows.append({"port": port.number, "label": port.label, "status": "fd_only_fallback", "fd_peak_v": max(abs(float(v)) for v in fd_v)})
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Hybrid TD+FD Synthesis Report",
            "",
            "- Status: low-frequency CST TD data unavailable; generated FD-only fallback waveforms.",
            f"- Requested TD directory: `{TD_LOWFREQ_DIR}`",
            f"- FD-only fallback output: `{RESULT_DIR}`",
            "",
            "## Why TD data is unavailable",
            "",
            "The low-frequency CST TD model was attempted at 5 MHz / 50 us and again at 3 MHz with smaller ports. CST did not produce 16 usable low-frequency TD waveforms:",
            "",
            "- 5 MHz / 50 us default low-frequency discretizer failed with `Error [3015] in writing TLM file - Access violation`.",
            "- 5 MHz / 50 us with 8 mm pads produced about 1.49 billion living cells and failed with `not enough memory`.",
            "- 3 MHz / 50 us with 4 mm pads discarded ports 1..16 as too coarse, then produced about 7.02 billion living cells and failed with `not enough memory`.",
            "",
            "This contradicts the planning assumption that lowering the TLM upper frequency to 5 MHz would reduce the model to a few thousand or few hundred thousand cells. For this CST setup, the low-frequency TLM/PBA discretizer is dominated by port, thin conductor, and boundary representation rather than free-space wavelength alone.",
            "",
            "## FD-only fallback summary",
            "",
            "| Port | Label | Status | FD peak V |",
            "|---:|---|---|---:|",
        ]
        for row in fallback_rows:
            lines.append(f"| {row['port']} | {row['label']} | {row['status']} | {float(row['fd_peak_v']):.6g} |")
        lines.extend(
            [
                "",
                "## Boundary",
                "",
                "These fallback files are not hybrid TD+FD results. They preserve the existing FD convolution waveforms in the hybrid output schema so downstream reporting can continue without fabricating missing TD data.",
            ]
        )
        REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"TD low-freq data unavailable; wrote FD-only fallback report {REPORT}")
        return 0

    if np is None or signal is None or interpolate is None:
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(
            "# Hybrid TD+FD Synthesis Report\n\n"
            "- Status: low-frequency TD data exists, but `numpy`/`scipy` are not installed in the project virtual environment.\n"
            "- No package installation was attempted because network/package changes require explicit user approval.\n",
            encoding="utf-8",
        )
        print("numpy/scipy missing; wrote dependency status report")
        return 1

    if not TD_LOWFREQ_DIR.exists():
        print(f"TD low-freq directory not found: {TD_LOWFREQ_DIR}")
        print("Run the low-frequency CST TD solver first (f_max=5 MHz, 50 us window).")
        with REPORT.open("w", encoding="utf-8") as f:
            f.write(
                "# Hybrid TD+FD Synthesis — status: TD data not yet available\n\n"
                f"TD low-freq directory `{TD_LOWFREQ_DIR}` does not exist.\n\n"
                "Run the low-frequency CST TD solver first, then re-run this script.\n"
            )
        return 1

    rows: list[dict] = []
    fig_paths: list[Path] = []
    for port in PORTS:
        td = load_td_waveform(port)
        fd = load_fd_waveform(port)
        if td is None:
            rows.append({"port": port.number, "label": port.label, "status": "td_missing"})
            continue
        if fd is None:
            rows.append({"port": port.number, "label": port.label, "status": "fd_missing"})
            continue

        td_t, td_v = td
        fd_t, fd_v = fd
        hyb_t, hyb_v, td_low, fd_high, fd_full = compute_hybrid(td_t, td_v, fd_t, fd_v, crossover_hz)
        xcheck = crossover_consistency(td_t, td_v, fd_t, fd_v, crossover_hz)

        td_peak = float(np.max(np.abs(td_v)))
        fd_peak = float(np.max(np.abs(fd_v)))
        hyb_peak = float(np.max(np.abs(hyb_v)))

        rows.append({
            "port": port.number, "label": port.label, "status": "ok",
            "td_peak_v": td_peak, "fd_peak_v": fd_peak, "hybrid_peak_v": hyb_peak,
            "td_fd_ratio": td_peak / fd_peak if fd_peak > 0 else float("inf"),
            **xcheck,
        })

        RESULT_DIR.mkdir(parents=True, exist_ok=True)
        out_csv = RESULT_DIR / f"front_vent_S{port.number}_17_{port.label}_hybrid.csv"
        with out_csv.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["time_us", "v_hybrid", "v_td_low", "v_fd_high", "v_fd_full"])
            for i in range(len(hyb_t)):
                w.writerow([float(hyb_t[i]), float(hyb_v[i]), float(td_low[i]), float(fd_high[i]), float(fd_full[i])])

        if port.number in FOCUS:
            fig_path = FIG_DIR / f"front_vent_port{port.number:02d}_{port.label}_hybrid.svg"
            write_comparison_svg(fig_path, f"front_vent {port.label} (port {port.number}): TD + FD hybrid", td_t, td_v, fd_t, fd_v, hyb_t, hyb_v)
            fig_paths.append(fig_path)

    ok_rows = [r for r in rows if r["status"] == "ok"]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Hybrid TD+FD Lightning Waveform Synthesis Report",
        "",
        f"- Crossover frequency: {crossover_hz/1e6:.1f} MHz",
        f"- Filter order: {FILTER_ORDER} (Butterworth, zero-phase)",
        f"- Ports with data: {len(ok_rows)}/16",
        "",
        "## Port summary",
        "",
        "| Port | Label | TD peak V | FD peak V | Hybrid peak V | TD/FD ratio | X-band RMS ratio | X-band r |",
        "|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        if r["status"] != "ok":
            lines.append(f"| {r['port']} | {r['label']} | — | — | — | — | — | — | ({r['status']})")
        else:
            xr = r.get("crossover_rms_ratio", float("nan"))
            xp = r.get("crossover_pearson_r", float("nan"))
            flag = " ⚠" if abs(float(xr) - 1.0) > 0.3 else ""
            lines.append(
                f"| {r['port']} | {r['label']} | {float(r['td_peak_v']):.4g} | {float(r['fd_peak_v']):.4g} | "
                f"{float(r['hybrid_peak_v']):.4g} | {float(r['td_fd_ratio']):.3g} | "
                f"{float(xr):.3g}{flag} | {float(xp):.3g} |"
            )

    lines += ["", "## Cross-band consistency check", ""]
    lines.append(
        "The crossover RMS ratio column compares TD and FD results in the 1.5–6 MHz band. "
        "A ratio close to 1.0 indicates that the two methods agree in the overlap region, "
        "validating the hybrid synthesis. Values below 0.7 or above 1.4 suggest TD mesh is "
        "still too coarse, or the FD low-frequency extrapolation is inaccurate."
    )

    lines += ["", "## Figures", ""]
    lines.extend(f"- [`{p.relative_to(ROOT)}`]({p.relative_to(ROOT)})" for p in fig_paths)
    lines += ["", "## Output files", ""]
    lines.append(f"- Hybrid waveform CSVs: `{RESULT_DIR.relative_to(ROOT)}/`")
    lines.append(f"- Figures: `{FIG_DIR.relative_to(ROOT)}/`")

    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"hybrid synthesis done: {len(ok_rows)}/16 ports, wrote {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
