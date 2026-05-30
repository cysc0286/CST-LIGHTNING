"""Create a CST model for a single-layer common-emitter amplifier PCB.

This version focuses on a visually inspectable, board-level 3D circuit model:
FR4 substrate, copper traces, SMD resistors/capacitors, and a SOT-23 BJT
package. It intentionally omits field monitors so the user can first inspect
the model geometry cleanly in CST.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "pcb_common_emitter.json"
PROJECT = ROOT / "cst_projects" / "common_emitter_single_layer_powered.cst"
HISTORY = ROOT / "cst_projects" / "common_emitter_single_layer_powered_history.vba"
CIRCUIT_NETLIST = ROOT / "reports" / "common_emitter_single_layer_powered.cir"
LOG = ROOT / "reports" / "simulation_log.md"


def load_params(path: Path = CONFIG) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def q(value: str | float | int) -> str:
    return f'"{value}"'


def block(name: str, body: Iterable[str]) -> str:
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


def trace(
    name: str,
    start: tuple[float, float],
    end: tuple[float, float],
    width: float,
    z0: float,
    z1: float,
) -> str:
    if abs(start[0] - end[0]) < 1e-9:
        x0 = start[0] - width / 2
        x1 = start[0] + width / 2
        y0, y1 = sorted((start[1], end[1]))
        y0 -= width / 2
        y1 += width / 2
    elif abs(start[1] - end[1]) < 1e-9:
        x0, x1 = sorted((start[0], end[0]))
        x0 -= width / 2
        x1 += width / 2
        y0 = start[1] - width / 2
        y1 = start[1] + width / 2
    else:
        raise ValueError(f"Only Manhattan traces are supported: {name}")
    return brick(name, "TopCopper", "Copper_finite_conductivity", (x0, x1), (y0, y1), (z0, z1))


def pad(name: str, center: tuple[float, float], size: tuple[float, float], z0: float, z1: float) -> str:
    sx, sy = size
    cx, cy = center
    return brick(name, "TopCopper", "Copper_finite_conductivity", (cx - sx / 2, cx + sx / 2), (cy - sy / 2, cy + sy / 2), (z0, z1))


def component_pad_pair(
    name: str,
    center: tuple[float, float],
    orientation: str,
    gap_mm: float,
    pad_size: tuple[float, float],
    z0: float,
    z1: float,
) -> list[str]:
    cx, cy = center
    if orientation == "horizontal":
        left = (cx - gap_mm / 2, cy)
        right = (cx + gap_mm / 2, cy)
        return [pad(f"{name}_pad_1", left, pad_size, z0, z1), pad(f"{name}_pad_2", right, pad_size, z0, z1)]
    if orientation == "vertical":
        bottom = (cx, cy - gap_mm / 2)
        top = (cx, cy + gap_mm / 2)
        return [pad(f"{name}_pad_1", bottom, pad_size, z0, z1), pad(f"{name}_pad_2", top, pad_size, z0, z1)]
    raise ValueError(f"Unsupported orientation: {orientation}")


def two_terminal_body(
    name: str,
    center: tuple[float, float],
    orientation: str,
    body_material: str,
    core_material: str | None,
    z: float,
    length_mm: float = 5.0,
    width_mm: float = 1.8,
    height_mm: float = 0.9,
) -> str:
    cx, cy = center
    cap = 0.75
    chunks: list[str] = []
    if orientation == "horizontal":
        chunks.append(brick(f"{name}_body", "Components", body_material, (cx - length_mm / 2, cx + length_mm / 2), (cy - width_mm / 2, cy + width_mm / 2), (z, z + height_mm)))
        chunks.append(brick(f"{name}_cap_1", "ComponentMetals", "Solder_tin", (cx - length_mm / 2, cx - length_mm / 2 + cap), (cy - width_mm / 2, cy + width_mm / 2), (z, z + height_mm)))
        chunks.append(brick(f"{name}_cap_2", "ComponentMetals", "Solder_tin", (cx + length_mm / 2 - cap, cx + length_mm / 2), (cy - width_mm / 2, cy + width_mm / 2), (z, z + height_mm)))
        if core_material:
            chunks.append(brick(f"{name}_resistive_film", "ComponentMetals", core_material, (cx - 1.6, cx + 1.6), (cy - 0.4, cy + 0.4), (z + height_mm, z + height_mm + 0.06)))
    elif orientation == "vertical":
        chunks.append(brick(f"{name}_body", "Components", body_material, (cx - width_mm / 2, cx + width_mm / 2), (cy - length_mm / 2, cy + length_mm / 2), (z, z + height_mm)))
        chunks.append(brick(f"{name}_cap_1", "ComponentMetals", "Solder_tin", (cx - width_mm / 2, cx + width_mm / 2), (cy - length_mm / 2, cy - length_mm / 2 + cap), (z, z + height_mm)))
        chunks.append(brick(f"{name}_cap_2", "ComponentMetals", "Solder_tin", (cx - width_mm / 2, cx + width_mm / 2), (cy + length_mm / 2 - cap, cy + length_mm / 2), (z, z + height_mm)))
        if core_material:
            chunks.append(brick(f"{name}_resistive_film", "ComponentMetals", core_material, (cx - 0.4, cx + 0.4), (cy - 1.6, cy + 1.6), (z + height_mm, z + height_mm + 0.06)))
    else:
        raise ValueError(f"Unsupported orientation: {orientation}")
    return "\n\n".join(chunks)


def material_block(name: str, epsilon: float, tand: float, colour: tuple[float, float, float], kappa: float = 0.0) -> str:
    return block(
        "Material",
        [
            ".Reset",
            f".Name {q(name)}",
            '.Folder ""',
            f".Epsilon {q(epsilon)}",
            '.Mue "1.0"',
            f".Kappa {q(kappa)}",
            f".TanD {q(tand)}",
            '.TanDFreq "1.0"',
            '.TanDGiven "True"',
            f'.Colour "{colour[0]}", "{colour[1]}", "{colour[2]}"',
            ".Create",
        ],
    )


def resistor_film_conductivity(resistance_ohm: float, length_mm: float = 3.2, width_mm: float = 0.8, height_mm: float = 0.06) -> float:
    length_m = length_mm * 1e-3
    area_m2 = width_mm * 1e-3 * height_mm * 1e-3
    return length_m / (resistance_ohm * area_m2)


def material_history(params: dict) -> str:
    mat = params["materials"]
    values = params["circuit"]["values"]
    chunks = [
        material_block(mat["substrate_name"], mat["relative_permittivity"], mat["loss_tangent"], (0.12, 0.45, 0.18)),
        material_block("Copper_finite_conductivity", 1.0, 0.0, (0.95, 0.55, 0.18), mat["copper_conductivity_s_per_m"]),
        material_block("Solder_tin", 1.0, 0.0, (0.75, 0.75, 0.70), 8.7e6),
        material_block("SMD_alumina_body", 9.8, 0.0002, (0.86, 0.82, 0.72)),
        material_block("MLCC_high_k_ceramic", 900.0, 0.02, (0.74, 0.66, 0.48)),
        material_block("Epoxy_mold_compound", 3.7, 0.025, (0.02, 0.02, 0.02)),
        material_block("Silicon_die", 11.7, 0.005, (0.18, 0.18, 0.24), 1.0e-3),
        material_block("ResFilm_RB1_47k", 1.0, 0.0, (0.08, 0.08, 0.08), resistor_film_conductivity(values["rb1_ohm"])),
        material_block("ResFilm_RB2_10k", 1.0, 0.0, (0.08, 0.08, 0.08), resistor_film_conductivity(values["rb2_ohm"])),
        material_block("ResFilm_RC_4k7", 1.0, 0.0, (0.08, 0.08, 0.08), resistor_film_conductivity(values["rc_ohm"])),
        material_block("ResFilm_RE_1k", 1.0, 0.0, (0.08, 0.08, 0.08), resistor_film_conductivity(values["re_ohm"])),
    ]
    return "\n\n".join(chunks)


def unit_history() -> str:
    return block(
        "Units",
        [
            '.Geometry "mm"',
            '.Frequency "GHz"',
            '.Time "ns"',
            '.Voltage "V"',
            '.Current "A"',
            '.Resistance "Ohm"',
        ],
    )


def background_history() -> str:
    return block(
        "Background",
        [
            ".ResetBackground",
            '.Type "Normal"',
            '.Epsilon "1.0"',
            '.Mue "1.0"',
            '.XminSpace "20"',
            '.XmaxSpace "20"',
            '.YminSpace "20"',
            '.YmaxSpace "20"',
            '.ZminSpace "20"',
            '.ZmaxSpace "40"',
        ],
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


def solver_history(params: dict) -> str:
    sim = params["simulation"]
    return "\n".join(
        [
            'ChangeSolverType "HF Frequency Domain"',
            f'Solver.FrequencyRange "{sim["freq_min_ghz"]}", "{sim["freq_max_ghz"]}"',
            'FDSolver.Stimulation "All", "All"',
            'FDSolver.MeshAdaptionTet "False"',
            'FDSolver.OrderTet "First"',
        ]
    )


def geometry_history(params: dict) -> str:
    board = params["board"]
    nodes = {k: tuple(v) for k, v in params["circuit"]["nodes"].items()}
    length = board["length_mm"]
    width = board["width_mm"]
    h = board["thickness_mm"]
    cu = board["copper_thickness_mm"]
    tw = board["trace_width_mm"]
    z_top0 = h
    z_top1 = h + cu

    chunks: list[str] = []
    chunks.append(
        brick(
            "substrate",
            "PCB",
            params["materials"]["substrate_name"],
            (-length / 2, length / 2),
            (-width / 2, width / 2),
            (0.0, h),
        )
    )
    chunks.append(
        brick(
            "bottom_ground",
            "BottomCopper",
            "Copper_finite_conductivity",
            (-length / 2, length / 2),
            (-width / 2, width / 2),
            (-cu, 0.0),
        )
    )

    for node in ("vin", "vout", "vcc", "gnd"):
        chunks.append(pad(f"terminal_{node}", nodes[node], (4.0, 4.0), z_top0, z_top1))

    # Main copper networks for a common-emitter amplifier.
    traces = [
        ("vcc_bus", (-34.0, 18.0), (34.0, 18.0)),
        ("gnd_bus", (-34.0, -18.0), (34.0, -18.0)),
        ("input_to_cin", nodes["vin"], (-28.0, 0.0)),
        ("cin_to_base", (-22.0, 0.0), nodes["base"]),
        ("base_to_q1", nodes["base"], (-3.2, 0.0)),
        ("collector_q1_exit", (3.2, 5.0), (7.0, 5.0)),
        ("collector_q1_rise", (7.0, 5.0), nodes["collector"]),
        ("emitter_q1_exit", (3.2, -5.0), (7.0, -5.0)),
        ("emitter_q1_drop", (7.0, -5.0), nodes["emitter"]),
        ("collector_to_cout", nodes["collector"], (24.0, 7.0)),
        ("cout_to_vout", (30.0, 7.0), nodes["vout"]),
        ("collector_to_rc", nodes["collector"], (14.0, 7.0)),
        ("rc_to_vcc", (14.0, 15.5), (14.0, 18.0)),
        ("emitter_to_re", nodes["emitter"], (14.0, -7.0)),
        ("re_to_gnd", (14.0, -15.5), (14.0, -18.0)),
        ("base_bias_left", nodes["base"], (-14.0, 0.0)),
        ("rb1_to_vcc", (-14.0, 11.5), (-14.0, 18.0)),
        ("rb2_to_gnd", (-14.0, -11.5), (-14.0, -18.0)),
    ]
    for name, start, end in traces:
        chunks.append(trace(name, start, end, tw, z_top0, z_top1))

    for name, center, orientation in [
        ("cin_100n", (-25.0, 0.0), "horizontal"),
        ("cout_100n", (27.0, 7.0), "horizontal"),
        ("rc_4k7", (14.0, 11.25), "vertical"),
        ("re_1k", (14.0, -11.25), "vertical"),
        ("rb1_47k", (-14.0, 5.75), "vertical"),
        ("rb2_10k", (-14.0, -5.75), "vertical"),
    ]:
        chunks.extend(component_pad_pair(name, center, orientation, 5.0, (2.2, 2.2), z_top0, z_top1))

    chunks.extend(
        [
            two_terminal_body("cin_100n", (-25.0, 0.0), "horizontal", "MLCC_high_k_ceramic", None, z_top1),
            two_terminal_body("cout_100n", (27.0, 7.0), "horizontal", "MLCC_high_k_ceramic", None, z_top1),
            two_terminal_body("rc_4k7", (14.0, 11.25), "vertical", "SMD_alumina_body", "ResFilm_RC_4k7", z_top1),
            two_terminal_body("re_1k", (14.0, -11.25), "vertical", "SMD_alumina_body", "ResFilm_RE_1k", z_top1),
            two_terminal_body("rb1_47k", (-14.0, 5.75), "vertical", "SMD_alumina_body", "ResFilm_RB1_47k", z_top1),
            two_terminal_body("rb2_10k", (-14.0, -5.75), "vertical", "SMD_alumina_body", "ResFilm_RB2_10k", z_top1),
            brick("q1_sot23_body", "Components", "Epoxy_mold_compound", (-3.0, 3.0), (-3.2, 3.2), (z_top1, z_top1 + 1.6)),
            brick("q1_silicon_die_inside", "Components", "Silicon_die", (-1.0, 1.0), (-1.0, 1.0), (z_top1 + 0.25, z_top1 + 0.55)),
            brick("q1_base_lead", "ComponentMetals", "Solder_tin", (-5.2, -1.8), (-0.45, 0.45), (z_top1, z_top1 + 0.25)),
            brick("q1_collector_lead", "ComponentMetals", "Solder_tin", (1.8, 5.2), (4.55, 5.45), (z_top1, z_top1 + 0.25)),
            brick("q1_emitter_lead", "ComponentMetals", "Solder_tin", (1.8, 5.2), (-5.45, -4.55), (z_top1, z_top1 + 0.25)),
        ]
    )
    return "\n\n".join(chunks)


def discrete_port(number: int, name: str, p1: tuple[float, float, float], p2: tuple[float, float, float], impedance: float) -> str:
    return block(
        "DiscretePort",
        [
            ".Reset",
            f'.PortNumber "{number}"',
            '.Type "SParameter"',
            f'.Label "{name}"',
            f'.Impedance "{impedance}"',
            '.Voltage "1.0"',
            '.Current "0.02"',
            '.Monitor "False"',
            f'.SetP1 "False", "{p1[0]}", "{p1[1]}", "{p1[2]}"',
            f'.SetP2 "False", "{p2[0]}", "{p2[1]}", "{p2[2]}"',
            '.InvertDirection "False"',
            '.LocalCoordinates "False"',
            ".Create",
        ],
    )


def port_history(params: dict) -> str:
    board = params["board"]
    nodes = {k: tuple(v) for k, v in params["circuit"]["nodes"].items()}
    z = board["thickness_mm"] + board["copper_thickness_mm"]
    gnd_z = -board["copper_thickness_mm"]
    ports = [
        discrete_port(1, "vin_terminal_to_ground", (nodes["vin"][0], nodes["vin"][1], z), (nodes["vin"][0], nodes["vin"][1], gnd_z), 50),
        discrete_port(2, "vout_terminal_to_ground", (nodes["vout"][0], nodes["vout"][1], z), (nodes["vout"][0], nodes["vout"][1], gnd_z), 1000),
        discrete_port(3, "vcc_terminal_to_ground", (nodes["vcc"][0], nodes["vcc"][1], z), (nodes["vcc"][0], nodes["vcc"][1], gnd_z), 10),
        discrete_port(4, "base_node_to_ground", (nodes["base"][0], nodes["base"][1], z), (nodes["base"][0], nodes["base"][1], gnd_z), 1000),
        discrete_port(5, "collector_node_to_ground", (nodes["collector"][0], nodes["collector"][1], z), (nodes["collector"][0], nodes["collector"][1], gnd_z), 1000),
        discrete_port(6, "emitter_node_to_ground", (nodes["emitter"][0], nodes["emitter"][1], z), (nodes["emitter"][0], nodes["emitter"][1], gnd_z), 100),
    ]
    return "\n\n".join(ports)


def monitor_history(params: dict) -> str:
    chunks: list[str] = []
    for freq in params["simulation"]["monitor_freqs_ghz"]:
        chunks.append(
            block(
                "Monitor",
                [
                    ".Reset",
                    f'.Name "PCB E-field {freq:g}GHz"',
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
                    f'.Name "PCB surface current {freq:g}GHz"',
                    '.Domain "Frequency"',
                    '.FieldType "Surfacecurrent"',
                    f'.Frequency "{freq}"',
                    ".Create",
                ],
            )
        )
    return "\n\n".join(chunks)


def make_history(params: dict) -> list[tuple[str, str]]:
    return [
        ("Python: set units", unit_history()),
        ("Python: define PCB and component materials", material_history(params)),
        ("Python: set background", background_history()),
        ("Python: set open boundaries", boundary_history()),
        ("Python: set frequency-domain solver", solver_history(params)),
        ("Python: create detailed single-layer common-emitter PCB geometry", geometry_history(params)),
        ("Python: define powered-circuit terminal ports", port_history(params)),
    ]


def write_history_file(path: Path, params: dict) -> None:
    body = "\n\n".join(f"' --- {title} ---\n{code}" for title, code in make_history(params))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("Sub Main()\n\n" + body + "\n\nEnd Sub\n", encoding="utf-8")


def write_circuit_netlist(path: Path, params: dict) -> None:
    values = params["circuit"]["values"]
    path.parent.mkdir(parents=True, exist_ok=True)
    text = f"""* Common-emitter amplifier companion netlist for CST/Design Studio setup
* Node names match the intended PCB nodes in common_emitter_single_layer_powered.cst.
* This file documents the powered circuit to connect to the 3D terminal ports.

VCC vcc 0 DC {values["vcc_v"]}
VIN vin_src 0 SIN(0 0.01 100k)
RS vin_src vin 50
CIN vin base {values["cin_f"]}
RB1 vcc base {values["rb1_ohm"]}
RB2 base 0 {values["rb2_ohm"]}
RC vcc collector {values["rc_ohm"]}
RE emitter 0 {values["re_ohm"]}
COUT collector vout {values["cout_f"]}
RL vout 0 10000
Q1 collector base emitter Q2N3904

* Optional lightning-like injected disturbance for later transient testing.
* Start disabled; enable only when the ordinary powered circuit has been checked.
* VLIGHT vin 0 PULSE(0 100 1u 1u 50u 100u 1m)

.MODEL Q2N3904 NPN(IS=6.734E-15 BF=255.9 NF=1.0 VAF=74.03 IKF=0.2847 ISE=6.734E-15
+ NE=1.5 BR=6.092 NR=1.0 VAR=12.5 IKR=0.03 ISC=0 NC=2 RB=10 RC=1 RE=0.1
+ CJE=4.493E-12 VJE=0.75 MJE=0.2593 CJC=3.638E-12 VJC=0.75 MJC=0.3085
+ TF=3.01E-10 TR=2.39E-7)

.TRAN 0.05u 200u
.PROBE V(base) V(collector) V(emitter) V(vout) I(VCC)
.END
"""
    path.write_text(text, encoding="utf-8")


def append_log(params: dict, project_path: Path) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - build_common_emitter_pcb.py

- Input parameter file: `{CONFIG.relative_to(ROOT)}`
- Output CST project path: `{project_path.relative_to(ROOT)}`
- Output result path: not generated
- Companion circuit netlist: `{CIRCUIT_NETLIST.relative_to(ROOT)}`
- Major changes: created a powered-circuit-ready single-layer common-emitter PCB with finite-conductivity copper, visible SMD passives, SOT-23 transistor package, and six discrete terminal ports for Vin, Vout, Vcc, base, collector, and emitter.
- Known limitations or warnings: no solver run and no validated waveform results yet. The 3D project now exposes electrical terminals; the nonlinear BJT behavior is documented in the companion SPICE netlist and still needs Design Studio/SPICE transient execution.

"""
    with LOG.open("a", encoding="utf-8") as f:
        f.write(entry)


def build_project(params: dict, project_path: Path = PROJECT, history_path: Path = HISTORY) -> None:
    import cst.interface

    project_path.parent.mkdir(parents=True, exist_ok=True)
    write_history_file(history_path, params)
    write_circuit_netlist(CIRCUIT_NETLIST, params)

    print("Starting CST Microwave Studio Design Environment...", flush=True)
    de = cst.interface.DesignEnvironment.new(options=["--m"])
    print("Creating a new Microwave Studio project...", flush=True)
    project = de.new_mws()
    try:
        for title, code in make_history(params):
            print(f"Adding history step: {title}", flush=True)
            project.model3d.add_to_history(title, code)
        print(f"Saving project to {project_path}...", flush=True)
        project.save(str(project_path), include_results=False, allow_overwrite=True)
    finally:
        print("Closing CST project...", flush=True)
        project.close()
    append_log(params, project_path)


def main() -> None:
    params = load_params()
    build_project(params)
    print(f"Wrote history: {HISTORY}")
    print(f"Wrote project: {PROJECT}")


if __name__ == "__main__":
    main()
