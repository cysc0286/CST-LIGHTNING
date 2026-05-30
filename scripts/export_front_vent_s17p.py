"""Export the front_vent 17-port CST S-parameter matrix to Touchstone.

This implements the reusable Phase 5.1 artifact for CST Design Studio circuit
co-simulation. It reads solved CST results only; it does not run a solver.
"""

from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path

import cst.results  # type: ignore


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "cst_projects" / "digital_enclosure_field_sweep" / "digital_enclosure_front_vent.cst"
OUT = ROOT / "results" / "design_studio" / "enclosure_17port.s17p"
GUIDE = ROOT / "reports" / "design_studio_setup_guide.md"
LOG = ROOT / "reports" / "simulation_log.md"
NPORTS = 17


def read_s(module_3d, response_port: int, source_port: int) -> list[tuple[float, complex]]:
    path = f"1D Results\\S-Parameters\\S{response_port},{source_port}"
    item = module_3d.get_result_item(path)
    rows: list[tuple[float, complex]] = []
    for row in item.get_data():
        freq_ghz = row[0]
        value = row[1]
        rows.append((float(freq_ghz), complex(value)))
    return rows


def export_s17p() -> tuple[int, float, float]:
    if not PROJECT.exists():
        raise FileNotFoundError(PROJECT)
    pf = cst.results.ProjectFile(str(PROJECT), allow_interactive=False)
    module_3d = pf.get_3d()

    matrices: dict[tuple[int, int], list[tuple[float, complex]]] = {}
    for response in range(1, NPORTS + 1):
        for source in range(1, NPORTS + 1):
            matrices[(response, source)] = read_s(module_3d, response, source)

    reference_freqs = [freq for freq, _value in matrices[(1, 1)]]
    for key, rows in matrices.items():
        freqs = [freq for freq, _value in rows]
        if len(freqs) != len(reference_freqs) or any(abs(a - b) > 1e-12 for a, b in zip(freqs, reference_freqs)):
            raise ValueError(f"S{key[0]},{key[1]} frequency grid differs from S1,1")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="\n") as f:
        f.write("! CST front_vent 17-port enclosure field-sweep export\n")
        f.write(f"! Source project: {PROJECT}\n")
        f.write(f"! Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("# GHz S RI R 50\n")
        for row_index, freq in enumerate(reference_freqs):
            values: list[str] = [f"{freq:.12g}"]
            for response in range(1, NPORTS + 1):
                for source in range(1, NPORTS + 1):
                    value = matrices[(response, source)][row_index][1]
                    real = 0.0 if math.isclose(value.real, 0.0, abs_tol=0.0) else value.real
                    imag = 0.0 if math.isclose(value.imag, 0.0, abs_tol=0.0) else value.imag
                    values.extend([f"{real:.12e}", f"{imag:.12e}"])
            f.write(" ".join(values) + "\n")
    return len(reference_freqs), reference_freqs[0], reference_freqs[-1]


def write_guide(samples: int, fmin: float, fmax: float) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    GUIDE.parent.mkdir(parents=True, exist_ok=True)
    GUIDE.write_text(
        "\n".join(
            [
                "# Phase 5 Design Studio 场路联合仿真搭建说明",
                "",
                f"- 生成时间：{now}",
                f"- Touchstone 文件：`{OUT}`",
                f"- 频点数量：{samples}",
                f"- 频率范围：{fmin:.6g} GHz 到 {fmax:.6g} GHz",
                "",
                "## 搭建步骤",
                "",
                "1. 在 CST Design Studio 中新建工程，保存到 `cst_projects/design_studio/`。",
                "2. 导入 `results/design_studio/enclosure_17port.s17p` 作为 17 端口 S 参数块。",
                "3. Port 17 侧连接双指数雷电电流源；参数使用 `1.04 * 30000 * (exp(-50000t) - exp(-1000000t))`，并并联/串联 400 ohm 源阻抗，具体拓扑需按 Design Studio 元件库确认。",
                "4. Port 1..16 侧先接 1 kohm 负载；Port 12 可单独使用较低电源轨等效阻抗作为敏感性对比。",
                "5. 在 Port 1..16 负载端放置电压探针，运行 Transient Circuit Simulation。",
                "6. 结果导出为 CSV 后放入 `results/digital_enclosure_field_sweep/td_waveforms/` 或独立 `results/design_studio/` 子目录，再与 Phase 3/4 脚本对接。",
                "",
                "## TVS/RC 防护测试框架",
                "",
                "- I2C_SDA, Port 5：PESD5V0S1BA 对地并联；简化参数可从 V_BR=5 V, R_dyn=1 ohm, C_j=100 pF 起步。",
                "- I2C_SCL, Port 6：同 I2C_SDA。",
                "- SPI_MOSI, Port 13：SMBJ5.0A 对地并联；若缺少 SPICE 模型，先用击穿二极管 + 动态电阻 + 结电容的简化模型。",
                "- POWER_3V3_BUS, Port 12：SMBJ5.0A 在 Vcc-GND 之间并联。",
                "- RESET_IN, Port 7：作为第五问最低交付中的关键验证端口，建议先比较无防护、TVS、RC、TVS+RC 四种波形。",
                "",
                "## 当前限制",
                "",
                "- 本文件只完成 S 参数块导出与 Design Studio 搭建说明；未声称已经完成 Design Studio 瞬态仿真。",
                "- front_vent 3D 直接时域求解当前因 CST 估算 3.8 billion mesh cells 且要求至少 2 个 MPI 节点而未成功，因此 Phase 3/4 的真实 TD 对比仍待网格/求解策略调整。",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def append_log(samples: int, fmin: float, fmax: float) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Phase 5] front_vent 17端口 Touchstone 导出\n"
            f"- 做了什么：从 `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent.cst` 读取完整 17x17 S 参数矩阵并导出 Touchstone。\n"
            f"- 成功/失败：成功；频点 {samples}，范围 {fmin:.6g}-{fmax:.6g} GHz。\n"
            f"- 输出文件路径：`results/design_studio/enclosure_17port.s17p`，`reports/design_studio_setup_guide.md`\n"
            f"- 发现的问题：Design Studio 工程和 TVS 瞬态仿真尚未实际运行；该文件是后续场路联合仿真的输入块。\n"
        )


def main() -> int:
    samples, fmin, fmax = export_s17p()
    write_guide(samples, fmin, fmax)
    append_log(samples, fmin, fmax)
    print(f"wrote={OUT} samples={samples} fmin={fmin} fmax={fmax}")
    print(f"wrote={GUIDE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
