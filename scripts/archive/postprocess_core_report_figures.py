"""Post-process core-report figures for layout and submission readability."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"


MORANDI_MAP = {
    "#b91c1c": "#A65F5B",
    "#dc2626": "#A65F5B",
    "#ea580c": "#B8846B",
    "#fca5a5": "#C9A29C",
    "#2563eb": "#6F86A6",
    "#047857": "#7D9A89",
    "#7c3aed": "#8C7AA9",
    "#c14d52": "#AD7370",
    "#c14e53": "#AD7370",
    "#c56870": "#B9827D",
    "#d0a8b6": "#C6A7AE",
    "#d0aab8": "#C6A7AE",
    "#d2b3c2": "#CAB7BD",
    "#d2b5c4": "#CAB7BD",
    "#dae4f7": "#D8DAD3",
    "#dae7fb": "#D8DAD3",
    "#dae8fc": "#D8DAD3",
    "#dae9fd": "#D8DAD3",
    "#f8fafc": "#F3F1EC",
    "#fafafa": "#F3F1EC",
    "#e5e7eb": "#D8D3CB",
    "#cbd5e1": "#C9C7BD",
    "#d1d5db": "#C9C7BD",
    "#9ca3af": "#9B9A90",
}


def recolor_svg(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    for src, dst in MORANDI_MAP.items():
        text = text.replace(src, dst)
    path.write_text(text, encoding="utf-8")


def widen_svg_columns() -> None:
    plane = FIG / "digital_enclosure_plane_wave" / "front_plane_wave_probe_rank.svg"
    text = plane.read_text(encoding="utf-8")
    text = text.replace('width="920" height="762" viewBox="0 0 920 762"', 'width="1040" height="762" viewBox="0 0 1040 762"')
    text = text.replace('x="720"', 'x="840"')
    plane.write_text(text, encoding="utf-8")

    peak = FIG / "digital_enclosure_field_sweep" / "lightning_time_domain_peak_rank.svg"
    text = peak.read_text(encoding="utf-8")
    text = text.replace('width="980" height="572" viewBox="0 0 980 572"', 'width="1100" height="572" viewBox="0 0 1100 572"')
    text = text.replace('x="760"', 'x="880"')
    peak.write_text(text, encoding="utf-8")


def main() -> None:
    widen_svg_columns()
    for path in [
        FIG / "digital_enclosure_plane_wave" / "front_plane_wave_probe_rank.svg",
        FIG / "digital_enclosure_field_sweep" / "lightning_time_domain_peak_rank.svg",
        FIG / "digital_enclosure_field_sweep" / "enclosure_coupling_heatmap.svg",
        FIG / "digital_enclosure_field_sweep" / "source_position_max_coupling.svg",
        FIG / "digital_enclosure_field_sweep" / "strongest_ports_rank.svg",
        FIG / "digital_enclosure_field_sweep" / "s_parameter_overlay.svg",
        FIG / "digital_enclosure_field_sweep" / "directional_response_comparison.svg",
        FIG / "digital_enclosure_field_sweep" / "module_lightning_waveforms.svg",
        FIG / "digital_enclosure_field_sweep" / "risk_summary_matrix.svg",
        FIG / "digital_enclosure_line_source" / "lightning_time_domain_peak_rank.svg",
    ]:
        if path.exists():
            recolor_svg(path)


if __name__ == "__main__":
    main()
