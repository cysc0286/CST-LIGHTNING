"""Add low-frequency and lightning-weighted metrics to digital enclosure CSV."""

from __future__ import annotations

import csv
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results" / "digital_enclosure_field_sweep"
SUMMARY = RESULT_DIR / "source_position_coupling_summary.csv"
ENRICHED = RESULT_DIR / "source_position_coupling_summary_enriched.csv"
SOURCE_PORT = 17
ALPHA = 50_000.0
BETA = 1_000_000.0


def lightning_spectrum_weight(freq_hz: float) -> float:
    omega = 2.0 * math.pi * freq_hz
    h = (1.0 / complex(ALPHA, omega)) - (1.0 / complex(BETA, omega))
    return abs(h)


def read_curve(case: str, port_number: str, port_label: str) -> list[tuple[float, float]]:
    path = RESULT_DIR / f"{case}_S{port_number}_{SOURCE_PORT}_{port_label}.csv"
    if not path.exists():
        return []
    out: list[tuple[float, float]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            out.append((float(row["freq_ghz"]), float(row["abs"])))
    return out


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else math.nan


def enrich_row(row: dict[str, str]) -> dict[str, str | float]:
    curve = read_curve(row["case"], row["port_number"], row["port_label"])
    out: dict[str, str | float] = dict(row)
    if not curve or row.get("status") != "solved":
        out.update(
            {
                "abs_s_at_1mhz": math.nan,
                "mean_abs_s_1_to_5mhz": math.nan,
                "mean_abs_s_1_to_20mhz": math.nan,
                "lightning_weighted_abs_s_solved_band": math.nan,
                "lightning_weighted_required_v_solved_band": math.nan,
                "max_peak_at_upper_band_edge": "",
            }
        )
        return out

    abs_1mhz = curve[0][1]
    low_5 = [value for freq, value in curve if freq <= 0.005]
    low_20 = [value for freq, value in curve if freq <= 0.020]
    weights = [lightning_spectrum_weight(freq * 1e9) for freq, _value in curve]
    weighted = sum(value * weight for (_freq, value), weight in zip(curve, weights)) / sum(weights)
    threshold = float(row["source_voltage_for_threshold_v"]) * float(row["max_abs_s"])
    required_weighted = threshold / weighted if weighted > 0 else math.inf
    max_freq = max(freq for freq, _value in curve)
    peak_at_edge = abs(float(row["freq_at_max_ghz"]) - max_freq) < 1e-12
    out.update(
        {
            "abs_s_at_1mhz": abs_1mhz,
            "mean_abs_s_1_to_5mhz": mean(low_5),
            "mean_abs_s_1_to_20mhz": mean(low_20),
            "lightning_weighted_abs_s_solved_band": weighted,
            "lightning_weighted_required_v_solved_band": required_weighted,
            "max_peak_at_upper_band_edge": "yes" if peak_at_edge else "no",
        }
    )
    return out


def write_rows(rows: list[dict[str, str | float]]) -> None:
    base_fields = [
        "case",
        "port_number",
        "port_label",
        "status",
        "treepath",
        "max_abs_s",
        "freq_at_max_ghz",
        "mean_abs_s",
        "source_voltage_for_threshold_v",
        "threshold_note",
        "error",
    ]
    extra_fields = [
        "abs_s_at_1mhz",
        "mean_abs_s_1_to_5mhz",
        "mean_abs_s_1_to_20mhz",
        "lightning_weighted_abs_s_solved_band",
        "lightning_weighted_required_v_solved_band",
        "max_peak_at_upper_band_edge",
    ]
    fields = base_fields + extra_fields
    for path in [SUMMARY, ENRICHED]:
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)


def main() -> None:
    with SUMMARY.open("r", encoding="utf-8-sig", newline="") as f:
        rows = [enrich_row(row) for row in csv.DictReader(f)]
    write_rows(rows)
    print(f"Wrote enriched summary: {ENRICHED}")


if __name__ == "__main__":
    main()
