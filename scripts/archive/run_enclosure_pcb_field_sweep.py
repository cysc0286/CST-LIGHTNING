"""Run CST field-coupling sweeps for a PCB inside a vented enclosure.

Each case places an equivalent external lightning source port at a different
position around the enclosure. The response metric is the S-parameter coupling
from source port 7 to PCB terminal ports 1..6.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import cst.interface
import cst.results

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_common_emitter_pcb import (
    background_history,
    boundary_history,
    geometry_history,
    material_history,
    port_history,
    q,
    unit_history,
)


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "pcb_common_emitter.json"
PROJECT_DIR = ROOT / "cst_projects" / "field_sweep"
RESULT_DIR = ROOT / "results" / "field_sweep"
REPORT = ROOT / "reports" / "field_sweep_analysis.md"
LOG = ROOT / "reports" / "simulation_log.md"


SOURCE_CASES = {
    "front_vent": {"p1": (75.5, 0.0, 28.0), "p2": (77.5, 0.0, 28.0), "axis": "x", "description": "Source in front of the vented panel"},
    "left_side": {"p1": (0.0, -55.5, 28.0), "p2": (0.0, -57.5, 28.0), "axis": "y", "description": "Source near the solid left wall"},
    "top_side": {"p1": (0.0, 0.0, 65.5), "p2": (0.0, 0.0, 67.5), "axis": "z", "description": "Source above the enclosure top wall"},
}

PORT_NAMES = {
    1: "Vin",
    2: "Vout",
    3: "Vcc",
    4: "Base",
    5: "Collector",
    6: "Emitter",
}


def load_params() -> dict:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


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


def enclosure_history() -> str:
    x0, x1 = -70.0, 70.0
    y0, y1 = -45.0, 45.0
    z0, z1 = -12.0, 58.0
    t = 1.5
    pieces = [
        brick("bottom", "Chassis", "PEC", (x0, x1), (y0, y1), (z0, z0 + t)),
        brick("top", "Chassis", "PEC", (x0, x1), (y0, y1), (z1 - t, z1)),
        brick("left", "Chassis", "PEC", (x0, x1), (y0, y0 + t), (z0, z1)),
        brick("right", "Chassis", "PEC", (x0, x1), (y1 - t, y1), (z0, z1)),
        brick("back", "Chassis", "PEC", (x0, x0 + t), (y0, y1), (z0, z1)),
        brick("front", "Chassis", "PEC", (x1 - t, x1), (y0, y1), (z0, z1)),
    ]
    for i, cy in enumerate([-20.0, -10.0, 0.0, 10.0, 20.0], start=1):
        slot = f"front_slot_cut_{i}"
        pieces.append(brick(slot, "CutTools", "Vacuum", (x1 - 3.0, x1 + 1.0), (cy - 3.0, cy + 3.0), (18.0, 38.0)))
        pieces.append(f'Solid.Subtract "Chassis:front", "CutTools:{slot}"')
    return "\n\n".join(pieces)


def field_solver_history() -> str:
    return "\n".join(
        [
            'ChangeSolverType "HF Frequency Domain"',
            'Solver.FrequencyRange "0.001", "0.2"',
            'FDSolver.Reset',
            'FDSolver.Stimulation "All", "All"',
            'FDSolver.MeshAdaptionTet "False"',
            'FDSolver.OrderTet "First"',
            'FDSolver.AccuracyHex "1e-3"',
        ]
    )


def source_history(case: dict) -> str:
    p1 = case["p1"]
    p2 = case["p2"]
    axis = case["axis"]

    def electrode(name: str, center: tuple[float, float, float], outward: tuple[float, float, float]) -> str:
        cx, cy, cz = center
        half = 1.0
        length = 1.0
        if axis == "x":
            xr = (cx, cx + outward[0] * length)
            xr = tuple(sorted(xr))
            yr = (cy - half, cy + half)
            zr = (cz - half, cz + half)
        elif axis == "y":
            xr = (cx - half, cx + half)
            yr = (cy, cy + outward[1] * length)
            yr = tuple(sorted(yr))
            zr = (cz - half, cz + half)
        else:
            xr = (cx - half, cx + half)
            yr = (cy - half, cy + half)
            zr = (cz, cz + outward[2] * length)
            zr = tuple(sorted(zr))
        return brick(name, "ExternalSource", "PEC", xr, yr, zr)

    dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    mag = math.sqrt(dx * dx + dy * dy + dz * dz)
    direction = (dx / mag, dy / mag, dz / mag)
    outward_1 = (-direction[0], -direction[1], -direction[2])
    outward_2 = direction
    return "\n\n".join(
        [
            electrode("source_electrode_1", p1, outward_1),
            electrode("source_electrode_2", p2, outward_2),
            block(
                "DiscretePort",
                [
                    ".Reset",
                    '.PortNumber "7"',
                    '.Type "SParameter"',
                    '.Label "external_lightning_equivalent_source"',
                    '.Impedance "1000000"',
                    '.Voltage "1.0"',
                    '.Current "0.000001"',
                    '.Monitor "False"',
                    f'.SetP1 "False", "{p1[0]}", "{p1[1]}", "{p1[2]}"',
                    f'.SetP2 "False", "{p2[0]}", "{p2[1]}", "{p2[2]}"',
                    '.InvertDirection "False"',
                    '.LocalCoordinates "False"',
                    ".Create",
                ],
            ),
        ]
    )


def make_history(params: dict, case: dict) -> list[tuple[str, str]]:
    return [
        ("Python: set units", unit_history()),
        ("Python: define materials", material_history(params)),
        ("Python: set background", background_history()),
        ("Python: set open boundaries", boundary_history()),
        ("Python: create vented enclosure", enclosure_history()),
        ("Python: create PCB inside enclosure", geometry_history(params)),
        ("Python: define PCB terminal ports", port_history(params)),
        ("Python: define external equivalent source", source_history(case)),
        ("Python: set field solver", field_solver_history()),
    ]


def build_and_solve(case_name: str, case: dict, params: dict) -> Path:
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    project_path = PROJECT_DIR / f"enclosure_pcb_{case_name}.cst"
    history_path = PROJECT_DIR / f"enclosure_pcb_{case_name}_history.vba"
    history_path.write_text(
        "Sub Main()\n\n"
        + "\n\n".join(f"' --- {title} ---\n{code}" for title, code in make_history(params, case))
        + "\n\nEnd Sub\n",
        encoding="utf-8",
    )
    print(f"Starting or connecting CST for case {case_name}...", flush=True)
    running = cst.interface.running_design_environments()
    de = None
    for pid in running:
        try:
            de = cst.interface.DesignEnvironment.connect(pid)
            break
        except Exception as exc:
            print(f"Skipping CST PID {pid}: {exc}", flush=True)
    if de is None:
        de = cst.interface.DesignEnvironment.new(options=["--m"])
    project = de.new_mws()
    try:
        for title, code in make_history(params, case):
            print(f"[{case_name}] {title}", flush=True)
            project.model3d.add_to_history(title, code)
        project.save(str(project_path), include_results=False, allow_overwrite=True)
        print(f"[{case_name}] running field solver...", flush=True)
        project.model3d.run_solver()
        project.save(str(project_path), include_results=True, allow_overwrite=True)
    finally:
        project.close()
    return project_path


def read_sparameter_summary(project_path: Path, case_name: str) -> list[dict[str, float | str]]:
    pf = cst.results.ProjectFile(str(project_path), allow_interactive=False)
    module = pf.get_3d()
    tree_items = module.get_tree_items("0D/1D")
    rows: list[dict[str, float | str]] = []
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    (RESULT_DIR / f"{case_name}_tree_items.txt").write_text("\n".join(tree_items), encoding="utf-8")
    for response_port, port_name in PORT_NAMES.items():
        match = None
        for item in tree_items:
            normalized = item.replace(" ", "")
            if f"S{response_port},{7}" in normalized or f"S{response_port}{7}" in normalized:
                match = item
                break
        if match is None:
            rows.append({"case": case_name, "port": port_name, "treepath": "not found", "max_abs_s": math.nan, "freq_at_max_ghz": math.nan})
            continue
        run_ids = module.get_run_ids(match)
        item = module.get_result_item(match, run_ids[-1] if run_ids else 0)
        data = item.get_data()
        values: list[tuple[float, float]] = []
        for x, y in data:
            if isinstance(y, complex):
                mag = abs(y)
            else:
                mag = abs(float(y))
            values.append((float(x), mag))
        fmax, vmax = max(values, key=lambda pair: pair[1])
        rows.append({"case": case_name, "port": port_name, "treepath": match, "max_abs_s": vmax, "freq_at_max_ghz": fmax})
    return rows


def write_summary(rows: list[dict[str, float | str]]) -> None:
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = RESULT_DIR / "source_position_coupling_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["case", "port", "treepath", "max_abs_s", "freq_at_max_ghz"])
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# 机箱内 PCB 外部源位置场耦合仿真",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 方法",
        "",
        "将共射放大器 PCB 放入带前面板通风孔的 PEC 机箱内，外部等效雷电脉冲源用高阻离散端口表示。改变源位置，使用 CST 频域场求解器计算外部源端口到 PCB 端口的耦合。表中 `max |S(i,7)|` 越大，表示源端口到该 PCB 节点的频域耦合越强。",
        "",
        "## 源位置",
        "",
    ]
    for name, case in SOURCE_CASES.items():
        lines.append(f"- `{name}`: {case['description']}, P1={case['p1']}, P2={case['p2']}")
    lines.extend(
        [
            "",
            "## 耦合结果",
            "",
            "| 源位置 | PCB端口 | max |S(i,7)| | 峰值频率/GHz |",
            "|---|---|---:|---:|",
        ]
    )
    for row in rows:
        max_s = row["max_abs_s"]
        freq = row["freq_at_max_ghz"]
        lines.append(f"| {row['case']} | {row['port']} | {max_s:.4g} | {freq:.4g} |")
    lines.extend(
        [
            "",
            "## 说明",
            "",
            "- 这是场求解器得到的频域耦合指标，不是直接的雷电脉冲时域波形。",
            "- 后续可将 `S(i,7)` 与中期报告的双指数雷电流频谱相乘，再反变换得到每个端口的时域响应。",
            "- 如果某一源位置对 Base/Vout 的 `max |S|` 明显更高，说明该方向或开孔附近更容易把外部瞬态耦合进敏感电路节点。",
        ]
    )
    REPORT.write_text("\n".join(lines), encoding="utf-8-sig")


def append_log(projects: list[Path]) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"""## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - run_enclosure_pcb_field_sweep.py

- Input parameter file: `{CONFIG.relative_to(ROOT)}`
- Output CST project path: `{PROJECT_DIR.relative_to(ROOT)}`
- Output result path: `{RESULT_DIR.relative_to(ROOT)}`
- Major changes: ran CST frequency-domain field solver for source-position coupling into PCB terminal ports.
- Projects: {', '.join(p.name for p in projects)}
- Known limitations or warnings: frequency-domain S-parameter coupling only; transient waveform reconstruction is a follow-up step.

"""
        )


def main() -> None:
    params = load_params()
    all_rows: list[dict[str, float | str]] = []
    projects: list[Path] = []
    for case_name, case in SOURCE_CASES.items():
        project_path = build_and_solve(case_name, case, params)
        projects.append(project_path)
        all_rows.extend(read_sparameter_summary(project_path, case_name))
    write_summary(all_rows)
    append_log(projects)
    print(f"Wrote report: {REPORT}")
    print(f"Wrote CSV: {RESULT_DIR / 'source_position_coupling_summary.csv'}")


if __name__ == "__main__":
    main()
