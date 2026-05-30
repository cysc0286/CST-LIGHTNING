"""Compute plane-wave critical fields from CST Ez probe exports.

Inputs are CST probe results for a 1 V/m plane wave.  The voltage conversion is
an Ez-only port-gap estimate:

    V_port(f) = Ez_port(f) * h_eff

where ``h_eff`` is the vertical distance between the top and bottom port pads.
This is intentionally explicit and conservative about its limitation: Ex/Ey
side coupling along traces is not included.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

import cst.results

import run_enclosure_digital_board_field_sweep as enclosure


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "cst_projects" / "plane_wave_critical_field"
RESULT_DIR = ROOT / "results" / "plane_wave_critical_field"
REPORT_FIG_DIR = ROOT / "reports" / "figures" / "plane_wave_critical_field"


def fmt(value: float, digits: int = 3) -> str:
    if math.isnan(value):
        return "-"
    return f"{value:.{digits}g}"


def lightning_weight(freq_ghz: float) -> float:
    freq_hz = freq_ghz * 1e9
    alpha = 50_000.0
    beta = 1_000_000.0
    omega = 2.0 * math.pi * freq_hz
    return abs((1.0 / complex(alpha, omega)) - (1.0 / complex(beta, omega)))


def port_by_label() -> dict[str, enclosure.PortDef]:
    return {port.label: port for port in enclosure.PORTS}


def effective_height_m(params: dict) -> float:
    board_h = float(params["board"]["thickness_mm"])
    pad_t = float(params.get("emc_geometry", {}).get("port_pad_thickness_mm", 0.25))
    return (board_h + 2.0 * pad_t) * 1e-3


def read_probe_items(project_path: Path) -> list[str]:
    pf = cst.results.ProjectFile(str(project_path), allow_interactive=True)
    return sorted(
        item
        for item in pf.get_3d().get_tree_items()
        if item.startswith("1D Results\\Probes\\E-Field\\") and item.endswith(" [pw]")
    )


def export_probe(project_path: Path, case: str, treepath: str) -> dict[str, float | str]:
    pf = cst.results.ProjectFile(str(project_path), allow_interactive=True)
    item = pf.get_3d().get_result_item(treepath)
    data = item.get_data()
    probe_name = treepath.split("\\")[-1].replace(" [pw]", "")
    if not probe_name.endswith("_Ez"):
        raise ValueError(f"Expected Ez probe name, got {probe_name}")
    port_label = probe_name[:-3]
    csv_path = RESULT_DIR / f"{case}_{probe_name}.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["freq_ghz", "real_ez_per_vpm", "imag_ez_per_vpm", "abs_ez_per_vpm"])
        for freq, value in data:
            writer.writerow([freq, value.real, value.imag, abs(value)])

    by_freq = {round(float(freq), 12): abs(value) for freq, value in data}
    max_freq, max_value = max(((float(freq), abs(value)) for freq, value in data), key=lambda pair: pair[1])
    weights = [lightning_weight(float(freq)) for freq, _value in data]
    weighted = sum(abs(value) * weight for (freq, value), weight in zip(data, weights)) / sum(weights)

    def sample(target: float) -> float:
        return by_freq.get(round(target, 12), min(((abs(freq - target), abs(value)) for freq, value in data), key=lambda pair: pair[0])[1])

    return {
        "case": case,
        "port_label": port_label,
        "treepath": treepath,
        "max_abs_ez_per_vpm": max_value,
        "freq_at_max_ghz": max_freq,
        "ez_1mhz_per_vpm": sample(0.001),
        "ez_100mhz_per_vpm": sample(0.1),
        "ez_500mhz_per_vpm": sample(0.5),
        "lightning_weighted_ez_per_vpm": weighted,
        "csv": str(csv_path.relative_to(ROOT)),
    }


def read_existing_probe_csv(case: str, csv_path: Path) -> dict[str, float | str]:
    name = csv_path.stem
    prefix = f"{case}_"
    if not name.startswith(prefix) or not name.endswith("_Ez"):
        raise ValueError(f"Unexpected probe CSV name for {case}: {csv_path.name}")
    port_label = name[len(prefix) : -3]
    data: list[tuple[float, float]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            freq = float(row["freq_ghz"])
            if "abs_ez_per_vpm" in row:
                value = float(row["abs_ez_per_vpm"])
            elif "abs" in row:
                value = float(row["abs"])
            else:
                real = float(row.get("real", row.get("real_ez_per_vpm", "0")))
                imag = float(row.get("imag", row.get("imag_ez_per_vpm", "0")))
                value = math.hypot(real, imag)
            data.append((freq, value))
    if not data:
        raise ValueError(f"No data in {csv_path}")

    by_freq = {round(freq, 12): value for freq, value in data}
    max_freq, max_value = max(data, key=lambda pair: pair[1])
    min_freq = min(freq for freq, _value in data)
    solved_max_freq = max(freq for freq, _value in data)
    weights = [lightning_weight(freq) for freq, _value in data]
    weighted = sum(value * weight for (freq, value), weight in zip(data, weights)) / sum(weights)

    def sample(target: float) -> float:
        if target < min_freq - 1e-12 or target > solved_max_freq + 1e-12:
            return math.nan
        return by_freq.get(round(target, 12), min(((abs(freq - target), value) for freq, value in data), key=lambda pair: pair[0])[1])

    copied = RESULT_DIR / csv_path.name
    if csv_path.resolve() != copied.resolve():
        copied.write_text(csv_path.read_text(encoding="utf-8-sig"), encoding="utf-8-sig")
    return {
        "case": case,
        "port_label": port_label,
        "treepath": "existing CSV export",
        "max_abs_ez_per_vpm": max_value,
        "solved_max_freq_ghz": solved_max_freq,
        "freq_at_max_ghz": max_freq,
        "ez_1mhz_per_vpm": sample(0.001),
        "ez_100mhz_per_vpm": sample(0.1),
        "ez_500mhz_per_vpm": sample(0.5),
        "lightning_weighted_ez_per_vpm": weighted,
        "csv": str(copied.relative_to(ROOT)),
    }


def write_probe_overlay_svg(rows: list[dict[str, float | str]]) -> Path:
    REPORT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORT_FIG_DIR / "front_normal_z_pol_probe_ez_rank.svg"
    ordered = sorted(rows, key=lambda row: float(row["max_abs_ez_per_vpm"]), reverse=True)
    width = 980
    height = 84 + len(ordered) * 34
    max_value = max(float(row["max_abs_ez_per_vpm"]) for row in ordered) or 1.0
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="30" font-size="20" font-weight="bold">front_normal_z_pol Ez probe ranking</text>',
        '<text x="28" y="52" font-size="13" fill="#374151">CST numeric probe export, normalized to 1 V/m incident plane wave.</text>',
    ]
    for i, row in enumerate(ordered):
        y = 74 + i * 34
        value = float(row["max_abs_ez_per_vpm"])
        bar = 520.0 * value / max_value
        body.append(f'<text x="28" y="{y + 15}" font-size="12">{row["port_label"]}</text>')
        body.append(f'<rect x="220" y="{y}" width="{bar:.1f}" height="18" fill="#2563eb"/>')
        body.append(f'<text x="{230 + bar:.1f}" y="{y + 14}" font-size="12">{value:.3e} V/m</text>')
        body.append(f'<text x="800" y="{y + 14}" font-size="12" fill="#374151">@ {float(row["freq_at_max_ghz"]):.3g} GHz</text>')
    body.append("</svg>")
    out.write_text("\n".join(body), encoding="utf-8")
    return out


def compute(case: str, project_path: Path, probe_csv_dir: Path | None = None) -> tuple[Path, Path, Path]:
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    params = enclosure.load_params()
    h_eff_m = effective_height_m(params)
    ports = port_by_label()
    rows: list[dict[str, float | str]]
    if probe_csv_dir is not None:
        csv_paths = sorted(probe_csv_dir.glob(f"{case}_*_Ez.csv"))
        rows = [read_existing_probe_csv(case, path) for path in csv_paths]
    else:
        fallback_dirs = [RESULT_DIR, ROOT / "results" / "digital_enclosure_plane_wave"]
        for fallback_dir in fallback_dirs:
            csv_paths = sorted(fallback_dir.glob(f"{case}_*_Ez.csv"))
            if csv_paths:
                rows = [read_existing_probe_csv(case, path) for path in csv_paths]
                break
        else:
            treepaths = read_probe_items(project_path)
            rows = [export_probe(project_path, case, path) for path in treepaths]

    probe_summary = RESULT_DIR / f"{case}_probe_summary.csv"
    probe_fields = [
        "case",
        "port_label",
        "treepath",
        "max_abs_ez_per_vpm",
        "solved_max_freq_ghz",
        "freq_at_max_ghz",
        "ez_1mhz_per_vpm",
        "ez_100mhz_per_vpm",
        "ez_500mhz_per_vpm",
        "lightning_weighted_ez_per_vpm",
        "csv",
    ]
    with probe_summary.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=probe_fields)
        writer.writeheader()
        writer.writerows(rows)

    critical_rows: list[dict[str, float | str]] = []
    for row in rows:
        label = str(row["port_label"])
        port = ports[label]
        v_peak = float(row["max_abs_ez_per_vpm"]) * h_eff_m
        e_critical = math.inf if v_peak <= 0 else port.threshold_margin_v / v_peak
        critical_rows.append(
            {
                "case": case,
                "port": label,
                "h_eff_m": h_eff_m,
                "h_eff_mm": h_eff_m * 1e3,
                "h_eff_basis": "vertical pad-to-pad CST port geometry",
                "h_eff_stability": "constant geometric estimate; no frequency fitting",
                "freq_at_v_peak_ghz": row["freq_at_max_ghz"],
                "v_peak_at_1vpm": v_peak,
                "v_threshold": port.threshold_margin_v,
                "e_critical_vpm": e_critical,
                "e_critical_kvpm": e_critical / 1000.0,
                "vs_near_field_10kvpm": e_critical / 10_000.0,
            }
        )

    critical_summary = RESULT_DIR / "critical_field_summary.csv"
    critical_fields = [
        "case",
        "port",
        "h_eff_m",
        "h_eff_mm",
        "h_eff_basis",
        "h_eff_stability",
        "freq_at_v_peak_ghz",
        "v_peak_at_1vpm",
        "v_threshold",
        "e_critical_vpm",
        "e_critical_kvpm",
        "vs_near_field_10kvpm",
    ]
    with critical_summary.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=critical_fields)
        writer.writeheader()
        writer.writerows(sorted(critical_rows, key=lambda row: float(row["e_critical_vpm"])))

    h_eff_summary = RESULT_DIR / "h_eff_calibration_summary.csv"
    with h_eff_summary.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["port", "h_eff_mm", "basis", "stability"])
        writer.writeheader()
        for port in enclosure.PORTS:
            writer.writerow(
                {
                    "port": port.label,
                    "h_eff_mm": h_eff_m * 1e3,
                    "basis": "board thickness + two PEC pad thicknesses",
                    "stability": "same geometry for all 16 vertical Ez probes",
                }
            )

    write_probe_overlay_svg(rows)
    return probe_summary, critical_summary, h_eff_summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", default="front_normal_z_pol")
    parser.add_argument(
        "--project",
        type=Path,
        default=PROJECT_DIR / "digital_enclosure_plane_wave_front_normal_z_pol.cst",
    )
    parser.add_argument(
        "--probe-csv-dir",
        type=Path,
        default=None,
        help="Use existing CST-exported probe CSV files instead of reading the CST result tree.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cases = [case.strip() for case in args.case.split(",") if case.strip()]
    combined_rows: list[dict[str, str]] = []
    critical_summary = RESULT_DIR / "critical_field_summary.csv"
    h_eff_summary = RESULT_DIR / "h_eff_calibration_summary.csv"
    for case in cases:
        project = args.project
        if len(cases) > 1 and project == PROJECT_DIR / "digital_enclosure_plane_wave_front_normal_z_pol.cst":
            project = PROJECT_DIR / f"digital_enclosure_plane_wave_{case}.cst"
        probe_summary, critical_summary, h_eff_summary = compute(case, project, args.probe_csv_dir)
        with critical_summary.open("r", encoding="utf-8-sig", newline="") as f:
            combined_rows.extend(csv.DictReader(f))
        print(f"Wrote {probe_summary}")
    if len(cases) > 1 and combined_rows:
        fields = list(combined_rows[0].keys())
        with critical_summary.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(sorted(combined_rows, key=lambda row: float(row["e_critical_vpm"])))
    print(f"Wrote {critical_summary}")
    print(f"Wrote {h_eff_summary}")


if __name__ == "__main__":
    main()
