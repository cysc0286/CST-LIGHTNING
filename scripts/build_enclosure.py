"""Build and optionally simulate a first-pass shielded enclosure in CST.

The script uses the CST Studio Suite Python automation package installed with
CST 2024. It creates a simple metal chassis with vent apertures, an internal
discrete port, open boundaries, field monitors, and a coarse frequency-domain
setup suitable for a quick first run.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROJECT = ROOT / "initial_enclosure.cst"
DEFAULT_HISTORY = ROOT / "initial_enclosure_history.vba"


@dataclass(frozen=True)
class EnclosureConfig:
    length_mm: float = 300.0
    width_mm: float = 180.0
    height_mm: float = 120.0
    wall_mm: float = 2.0
    freq_min_ghz: float = 0.1
    freq_max_ghz: float = 3.0
    monitor_freqs_ghz: tuple[float, ...] = (0.5, 1.0, 2.0)
    vent_count: int = 6
    vent_width_mm: float = 28.0
    vent_height_mm: float = 8.0
    vent_pitch_mm: float = 16.0

    @property
    def x0(self) -> float:
        return -self.length_mm / 2

    @property
    def x1(self) -> float:
        return self.length_mm / 2

    @property
    def y0(self) -> float:
        return -self.width_mm / 2

    @property
    def y1(self) -> float:
        return self.width_mm / 2

    @property
    def z0(self) -> float:
        return 0.0

    @property
    def z1(self) -> float:
        return self.height_mm


def q(value: str | float | int) -> str:
    return f'"{value}"'


def block(name: str, body: list[str]) -> str:
    return "\n".join(["With " + name, *["    " + line for line in body], "End With"])


def brick(
    name: str,
    component: str,
    material: str,
    xrange: tuple[float, float],
    yrange: tuple[float, float],
    zrange: tuple[float, float],
) -> str:
    return block(
        "Brick",
        [
            ".Reset",
            f".Name {q(name)}",
            f".Component {q(component)}",
            f".Material {q(material)}",
            f".Xrange {q(xrange[0])}, {q(xrange[1])}",
            f".Yrange {q(yrange[0])}, {q(yrange[1])}",
            f".Zrange {q(zrange[0])}, {q(zrange[1])}",
            ".Create",
        ],
    )


def parameter_history(cfg: EnclosureConfig) -> str:
    values = {
        "box_l": cfg.length_mm,
        "box_w": cfg.width_mm,
        "box_h": cfg.height_mm,
        "wall_t": cfg.wall_mm,
        "fmin": cfg.freq_min_ghz,
        "fmax": cfg.freq_max_ghz,
    }
    return "\n".join(f'StoreParameter "{name}", "{value}"' for name, value in values.items())


def unit_history() -> str:
    return block(
        "Units",
        [
            '.Geometry "mm"',
            '.Frequency "GHz"',
            '.Time "ns"',
            '.TemperatureUnit "Kelvin"',
            '.Voltage "V"',
            '.Current "A"',
            '.Resistance "Ohm"',
            '.Conductance "Siemens"',
            '.Capacitance "PikoF"',
            '.Inductance "NanoH"',
        ],
    )


def solver_history(cfg: EnclosureConfig) -> str:
    return "\n".join(
        [
            'ChangeSolverType "HF Frequency Domain"',
            f'Solver.FrequencyRange "{cfg.freq_min_ghz}", "{cfg.freq_max_ghz}"',
            'FDSolver.Reset',
            'FDSolver.Stimulation "All", "All"',
            'FDSolver.MeshAdaptionTet "False"',
            'FDSolver.OrderTet "First"',
            'FDSolver.AccuracyHex "1e-4"',
        ]
    )


def boundary_history() -> str:
    return block(
        "Boundary",
        [
            '.Xmin "expanded open"',
            '.Xmax "expanded open"',
            '.Ymin "expanded open"',
            '.Ymax "expanded open"',
            '.Zmin "expanded open"',
            '.Zmax "expanded open"',
            '.Xsymmetry "none"',
            '.Ysymmetry "none"',
            '.Zsymmetry "none"',
        ],
    )


def background_history() -> str:
    return block(
        "Background",
        [
            '.ResetBackground',
            '.Type "Normal"',
            '.Epsilon "1.0"',
            '.Mue "1.0"',
            '.XminSpace "40"',
            '.XmaxSpace "40"',
            '.YminSpace "40"',
            '.YmaxSpace "40"',
            '.ZminSpace "40"',
            '.ZmaxSpace "40"',
        ],
    )


def chassis_history(cfg: EnclosureConfig) -> str:
    t = cfg.wall_mm
    pieces = [
        brick("bottom", "Chassis", "PEC", (cfg.x0, cfg.x1), (cfg.y0, cfg.y1), (cfg.z0, cfg.z0 + t)),
        brick("top", "Chassis", "PEC", (cfg.x0, cfg.x1), (cfg.y0, cfg.y1), (cfg.z1 - t, cfg.z1)),
        brick("left", "Chassis", "PEC", (cfg.x0, cfg.x1), (cfg.y0, cfg.y0 + t), (cfg.z0, cfg.z1)),
        brick("right", "Chassis", "PEC", (cfg.x0, cfg.x1), (cfg.y1 - t, cfg.y1), (cfg.z0, cfg.z1)),
        brick("back", "Chassis", "PEC", (cfg.x0, cfg.x0 + t), (cfg.y0, cfg.y1), (cfg.z0, cfg.z1)),
        brick("front", "Chassis", "PEC", (cfg.x1 - t, cfg.x1), (cfg.y0, cfg.y1), (cfg.z0, cfg.z1)),
    ]

    vent_y0 = -(cfg.vent_count - 1) * cfg.vent_pitch_mm / 2
    for i in range(cfg.vent_count):
        cy = vent_y0 + i * cfg.vent_pitch_mm
        slot_name = f"front_vent_cut_{i + 1}"
        pieces.append(
            brick(
                slot_name,
                "CutTools",
                "Vacuum",
                (cfg.x1 - 3 * t, cfg.x1 + t),
                (cy - cfg.vent_height_mm / 2, cy + cfg.vent_height_mm / 2),
                (cfg.z1 * 0.55 - cfg.vent_width_mm / 2, cfg.z1 * 0.55 + cfg.vent_width_mm / 2),
            )
        )
        pieces.append(f'Solid.Subtract "Chassis:front", "CutTools:{slot_name}"')

    return "\n\n".join(pieces)


def source_history() -> str:
    return "\n".join(
        [
            brick("source_pad_lo", "Excitation", "PEC", (-6, 6), (-6, 6), (18, 20)),
            brick("source_pad_hi", "Excitation", "PEC", (-6, 6), (-6, 6), (42, 44)),
            block(
                "DiscretePort",
                [
                    ".Reset",
                    '.PortNumber "1"',
                    '.Type "SParameter"',
                    '.Impedance "50"',
                    '.Voltage "1.0"',
                    '.Current "0.02"',
                    '.Monitor "True"',
                    '.SetP1 "False", "0", "0", "20"',
                    '.SetP2 "False", "0", "0", "42"',
                    '.InvertDirection "False"',
                    '.LocalCoordinates "False"',
                    ".Create",
                ],
            ),
        ]
    )


def monitors_history(cfg: EnclosureConfig) -> str:
    chunks: list[str] = []
    for freq in cfg.monitor_freqs_ghz:
        chunks.append(
            block(
                "Monitor",
                [
                    ".Reset",
                    f'.Name "E-field {freq:g}GHz"',
                    '.Domain "Frequency"',
                    '.FieldType "Efield"',
                    f'.Frequency "{freq}"',
                    ".Create",
                ],
            )
        )
        chunks.append(
            block(
                "Monitor",
                [
                    ".Reset",
                    f'.Name "H-field {freq:g}GHz"',
                    '.Domain "Frequency"',
                    '.FieldType "Hfield"',
                    f'.Frequency "{freq}"',
                    ".Create",
                ],
            )
        )
    return "\n\n".join(chunks)


def make_history(cfg: EnclosureConfig) -> list[tuple[str, str]]:
    return [
        ("Store parameters", parameter_history(cfg)),
        ("Units", unit_history()),
        ("Background", background_history()),
        ("Boundary", boundary_history()),
        ("Solver", solver_history(cfg)),
        ("Chassis with front vents", chassis_history(cfg)),
        ("Internal discrete port", source_history()),
        ("Field monitors", monitors_history(cfg)),
    ]


def write_history_file(path: Path, cfg: EnclosureConfig) -> None:
    body = "\n\n".join(f"' --- {title} ---\n{code}" for title, code in make_history(cfg))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("Sub Main()\n\n" + body + "\n\nEnd Sub\n", encoding="utf-8")


def build_project(
    project_path: Path,
    history_path: Path,
    cfg: EnclosureConfig,
    run_solver: bool,
    attach: bool,
) -> None:
    import cst.interface

    project_path.parent.mkdir(parents=True, exist_ok=True)
    write_history_file(history_path, cfg)

    if attach:
        print("Connecting to an existing CST Design Environment...", flush=True)
        de = cst.interface.DesignEnvironment.connect_to_any()
    else:
        print("Starting CST Microwave Studio Design Environment...", flush=True)
        de = cst.interface.DesignEnvironment.new(options=["--m"])
    print("Creating a new Microwave Studio project...", flush=True)
    project = de.new_mws()
    try:
        for title, code in make_history(cfg):
            print(f"Adding history step: {title}", flush=True)
            project.model3d.add_to_history(title, code)
        print(f"Saving project to {project_path}...", flush=True)
        project.save(str(project_path), include_results=False, allow_overwrite=True)
        if run_solver:
            print("Running frequency-domain solver...", flush=True)
            project.model3d.run_solver()
            print("Saving project with results...", flush=True)
            project.save(str(project_path), include_results=True, allow_overwrite=True)
    finally:
        print("Closing CST project...", flush=True)
        project.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT, help="Output CST project path.")
    parser.add_argument("--history", type=Path, default=DEFAULT_HISTORY, help="Output VBA history macro path.")
    parser.add_argument("--run", action="store_true", help="Run the frequency-domain solver after building.")
    parser.add_argument(
        "--attach",
        action="store_true",
        help="Attach to an already running CST Design Environment instead of starting a new one.",
    )
    parser.add_argument("--history-only", action="store_true", help="Only write the VBA history file.")
    parser.add_argument("--freq-min", type=float, default=0.1, help="Minimum frequency in GHz.")
    parser.add_argument("--freq-max", type=float, default=3.0, help="Maximum frequency in GHz.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = EnclosureConfig(freq_min_ghz=args.freq_min, freq_max_ghz=args.freq_max)
    if args.history_only:
        write_history_file(args.history, cfg)
    else:
        build_project(args.project, args.history, cfg, args.run, args.attach)
    print(f"Wrote history: {args.history}")
    if not args.history_only:
        print(f"Wrote project: {args.project}")
        print(f"Solver run: {'yes' if args.run else 'no'}")


if __name__ == "__main__":
    main()
