"""Generate the plane-wave critical-field Markdown report from exported data."""

from __future__ import annotations

import csv
import math
import os
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results" / "plane_wave_critical_field"
REPORT = ROOT / "reports" / "plane_wave_critical_field_report.md"
NAMED_REPORT = ROOT / "reports" / "新模式研究报告.md"
FIELD_IMAGE_DIR = RESULT_DIR / "field_monitor_images" / "clean005_16probe_4mon_hfield"
CUTPLANE_IMAGE_DIR = RESULT_DIR / "field_monitor_images" / "cutplanes"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(value: str | float, digits: int = 3) -> str:
    x = float(value)
    if math.isnan(x):
        return "-"
    return f"{x:.{digits}g}"


def table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    out.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(out)


def main() -> None:
    probe_rows = read_csv(RESULT_DIR / "front_normal_z_pol_probe_summary.csv")
    critical_rows = read_csv(RESULT_DIR / "critical_field_summary.csv")
    h_eff_rows = read_csv(RESULT_DIR / "h_eff_calibration_summary.csv")
    probe_rows = sorted(probe_rows, key=lambda row: float(row["max_abs_ez_per_vpm"]), reverse=True)
    critical_rows = sorted(critical_rows, key=lambda row: float(row["e_critical_vpm"]))

    probe_table = table(
        [
            "排序",
            "探针位置",
            "1 MHz Ez/(V/m)",
            "100 MHz Ez/(V/m)",
            "500 MHz Ez/(V/m)",
            "频段内最大 Ez/(V/m)",
            "峰值频率/GHz",
        ],
        [
            [
                str(i),
                row["port_label"],
                fnum(row["ez_1mhz_per_vpm"]),
                fnum(row["ez_100mhz_per_vpm"]),
                fnum(row["ez_500mhz_per_vpm"]),
                fnum(row["max_abs_ez_per_vpm"]),
                fnum(row["freq_at_max_ghz"]),
            ]
            for i, row in enumerate(probe_rows, start=1)
        ],
    )

    critical_table = table(
        [
            "排序",
            "端口",
            "V_peak @1V/m/V",
            "逻辑阈值余量/V",
            "E_critical/(V/m)",
            "E_critical/(kV/m)",
            "相对 10 kV/m",
        ],
        [
            [
                str(i),
                row["port"],
                fnum(row["v_peak_at_1vpm"]),
                fnum(row["v_threshold"]),
                fnum(row["e_critical_vpm"]),
                fnum(row["e_critical_kvpm"]),
                f'{float(row["vs_near_field_10kvpm"]):.0f}x',
            ]
            for i, row in enumerate(critical_rows, start=1)
        ],
    )

    weakest = critical_rows[0]
    h_eff_table = table(
        ["端口名", "h_eff/mm", "校准依据", "校准稳定性"],
        [
            [row["port"], fnum(row["h_eff_mm"]), row["basis"], row["stability"]]
            for row in h_eff_rows
        ],
    )

    def image_block(filename: str, label: str) -> str:
        path = FIELD_IMAGE_DIR / filename
        if not path.exists():
            return f"{label}：尚未导出。"
        rel = Path(os.path.relpath(path, REPORT.parent)).as_posix()
        return f"![{label}]({rel})"

    def cutplane_image_block(filename: str, label: str) -> str:
        path = CUTPLANE_IMAGE_DIR / filename
        if not path.exists():
            return f"{label}：尚未导出。"
        rel = Path(os.path.relpath(path, REPORT.parent)).as_posix()
        return f"![{label}]({rel})"

    content = f"""# 新模式研究报告：平面波临界场强分析

生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## 4.1 问题分析与方法背景

本节要回答的问题是：题目给定的外部雷电电磁环境，特别是近场 10 kV/m 和远场 2 kV/m 的场强，是否足以在数字系统端口上形成超过逻辑阈值余量的感应电压。这个问题的输入量本质上是外部电场强度，而不是某一个理想小端口的电压。

原来的离散端口源模型适合比较机箱、孔缝、PCB 端口之间的相对耦合强弱，但不适合直接给出外部雷电场强的绝对判据。原因很明确：Port 17 是 2 mm 量级的小偶极子，而 1 MHz 对应自由空间波长约 300 m。源尺寸远小于波长时，辐射效率很低，端口电压更多反映归一化源和端口定义，不能直接解释为真实雷电环境的 V/m 场强。

因此，本节采用平面波作为主线模型。平面波直接给出入射场强，单位为 V/m，可与 10 kV/m、2 kV/m 以及 IEC 61000-4-5 等 EMC 标准/试验体系中的场强指标直接比较。这个替代不是降低要求，而是把问题从“端口源耦合有多强”推进到“外部场强达到多少时端口会越过逻辑阈值”。对本题而言，后一种表述更直接，也更符合电磁兼容评估的物理量定义。

## 4.2 求解思路与仿真设置

求解链路为：CST 频域平面波求解得到端口位置的局部 `E_z(f)`，再用端口等效高度 `h_eff` 将局部电场换算为端口电压，最后计算达到逻辑阈值余量所需的外部入射场强 `E_critical`。这条链路保持在频域求解框架内，不再依赖时域 TLM 路线。

目标仿真设置如下：

{table(
    ["项目", "设置"],
    [
        ["入射方向", "`front_normal_z_pol`、`left_normal_z_pol`、`top_normal_x_pol`"],
        ["当前完成方向", "`front_normal_z_pol` 完成 16 探针 + 4 场监视器；`left_normal_z_pol` 和 `top_normal_x_pol` 完成 8 探针 fallback"],
        ["入射场强", "1 V/m，作为归一化基准"],
        ["目标频段", "0.001-0.5 GHz"],
        ["当前完成频段", "0.001-0.05 GHz"],
        ["探针", "front 方向 16 个数字端口位置的 `E_z` 探针；left/top 方向各 8 个优先端口 `E_z` 探针"],
        ["场监视器", "已在 16 探针 front 方向工程中完成 3 个 E-field + 1 个 H-field/surface-current 监视器求解并导出 PNG"],
        ["结果目录", "`results/plane_wave_critical_field/`"],
        ["CST 工程目录", "`cst_projects/plane_wave_critical_field/`"],
    ],
)}

完整 0.5 GHz、16 探针、4 场监视器模型曾启动求解，但没有在限定时间内返回可保存结果；0.2 GHz 降频模型进入求解后出现矩阵分解失败和预条件器内存不足。因此当前结果采用已经完成的 0.001-0.05 GHz 频域数据，并把目标的 100 MHz/500 MHz 场图降级为 25 MHz/50 MHz 对比图。这个限制来自频域矩阵规模、低可用内存和场监视器存储开销，不是平面波路线本身的问题。

## 4.3 求解方法

### 4.3.1 平面波频域求解

当前已完成 `front_normal_z_pol`：入射方向为机箱前壁法向，电场极化沿 z 方向。CST 频域求解器承担 Maxwell 方程求解，输出每个数字端口位置的复数 `E_z(f)`。所有探针结果均按 1 V/m 入射平面波归一化。

### 4.3.2 端口电压换算

端口电压采用几何换算：

`V_port(f) = E_z(f) * h_eff`

其中 `h_eff = 2.1 mm`，由 PCB 厚度 1.6 mm 加上下两个端口焊盘厚度各 0.25 mm 得到。这个换算只使用垂直 `E_z` 分量，适合评估上下焊盘之间的垂直感应电压；它没有包含 `E_x/E_y` 沿走线侧向耦合，也没有加入器件输入电容、封装引脚和非线性保护器件。

### 4.3.3 临界场强定义

对每个端口取频段内最大端口电压 `V_peak @1V/m`，再用逻辑阈值余量计算临界入射场强：

`E_critical = V_threshold / (V_peak @1V/m)`

若 `E_critical` 远高于 10 kV/m，则当前模型不能支持“近场 10 kV/m 会直接造成端口越阈”的结论；若 `E_critical` 接近或低于 10 kV/m，才说明该端口在题目给定场强下存在直接越阈风险。

## 4.4 CST 场监视器结果

已从 CST 求解结果树直接导出 3 个 E-field 和 1 个 surface current 场监视器 PNG，导出脚本为 `scripts/export_plane_wave_field_images.py`。这些图不是 Python 重绘图，而是 CST GUI 自动化接口 `Plot2D3D.ExportImage` 从已求解场监视器导出的结果。

图 1：1 MHz 频点的机箱内部 E-field 分布，yz 中心截面，`x = 0 mm`。

{cutplane_image_block("EField_001GHz_yz_center_x0.png", "1 MHz E-field yz center cutplane")}

图 2：50 MHz 频点的机箱内部 E-field 分布，yz 中心截面。由于 0.1 GHz/0.5 GHz 求解未完成，本图作为高频端 fallback 对比图。

{cutplane_image_block("EField_050GHz_yz_center_x0.png", "50 MHz E-field yz center cutplane")}

图 3：1 MHz 频点的 surface current 分布。该图来自 CST 的 H-field/surface-current 监视器；早期 `Surfacecurrent` 单独监视器被 CST 忽略，现已改为 `Hfield` 类型后成功生成结果树。

{image_block("Surface_Current_PW_H-field_surface_current_0.001GHz_pw.png", "1 MHz surface current monitor")}

图 4：三个频点 E-field 在 PCB 上方平面的切片对比，切片高度 `z = 2.05 mm`。当前频段上限为 0.05 GHz，因此使用 1 MHz、25 MHz、50 MHz 三个 CST 场监视器。

{cutplane_image_block("EField_001GHz_xy_pcb_z2.05mm.png", "1 MHz E-field PCB-plane cutplane")}

{cutplane_image_block("EField_025GHz_xy_pcb_z2.05mm.png", "25 MHz E-field PCB-plane cutplane")}

{cutplane_image_block("EField_050GHz_xy_pcb_z2.05mm.png", "50 MHz E-field PCB-plane cutplane")}

当前场图完成情况如下：

{table(
    ["目标图", "当前状态"],
    [
        ["1 MHz 内部 E-field 分布", "已从 CST 场监视器导出 PNG"],
        ["100 MHz 内部 E-field 分布", "0.1 GHz 未完成；以 50 MHz CST 场图替代"],
        ["1 MHz front-wall surface current 分布", "已从 CST Surface Current 结果树导出 PNG"],
        ["三个频点 E-field 对比", "已导出 1 MHz、25 MHz、50 MHz 三张 PCB 上方切片 CST 场图"],
    ],
)}

这部分结果说明：自动化导图通道已经跑通，但完整场图集仍受频域求解规模限制。报告不使用 Python 构造的场图替代 CST 场监视器结果。

## 4.5 探针频域响应结果

下表来自 `results/plane_wave_critical_field/front_normal_z_pol_probe_summary.csv`。当前已完成 16 个端口的 `front_normal_z_pol` 探针导出。由于求解上限为 0.05 GHz，100 MHz 和 500 MHz 不外推，表中保留为空。

{probe_table}

排序结果显示，I2C 与 SPI 区域是当前平面波模型下最敏感的数字通信区域；ACTUATOR_OUT 和 POWER_3V3_BUS 也进入前列。这个结论与离散端口模型中“通信线和关键电源/执行机构链路更容易耦合”的方向一致，但这里的物理输入量已经换成外部 V/m 场强，因而更适合作为雷电电磁环境评估依据。

## 4.6 临界场强结果与分析

端口等效高度校验如下。所有端口采用同一 CST 几何定义，因此 `h_eff` 是固定几何换算量，不做频率拟合。

{h_eff_table}

下表来自 `results/plane_wave_critical_field/critical_field_summary.csv`，按临界场强从低到高排序。front 方向为 16 端口结果；left/top 方向为 8 端口 fallback 结果，因此三方向比较用于判断当前已求解范围内的最小临界场强，不把 left/top 解释为 16 端口完整覆盖。

{critical_table}

当前最低临界场强出现在 `{weakest["case"]} / {weakest["port"]}`，`E_critical = {fnum(weakest["e_critical_kvpm"])} kV/m`，约为近场 10 kV/m 指标的 `{float(weakest["vs_near_field_10kvpm"]):.0f}x`。因此，在当前 0.001-0.05 GHz、Ez-only、已完成方向模型下，题目给定的 10 kV/m 近场强度还不足以直接推出数字端口逻辑越阈。

这个结论应当严格限定在当前模型边界内：它说明现有频域平面波数据没有发现直接越阈证据，不等于系统在所有雷电耦合路径下绝对安全。尚未覆盖的侧向电场分量、更高频孔缝/腔体响应、其他入射方向以及 TVS 非线性钳位前后的端口电压，仍可能改变局部端口排序和裕量。

## 4.7 总结与影响分析

本次新增的平面波路线把评估对象从“离散端口激励下的相对耦合强弱”转为“外部入射场强达到多少时端口越阈”。这是本题更合理的主线，因为题目给出的雷电环境指标就是 V/m 场强。

当前硬结果包括：`front_normal_z_pol` 方向 16 个端口 `E_z(f)` 探针数据、`left_normal_z_pol` 和 `top_normal_x_pol` 各 8 个优先端口 fallback 探针数据、`h_eff = 2.1 mm` 的端口电压换算、三方向临界场强表，以及从 CST 场监视器直接导出的 3 个 E-field PNG 和 1 个 surface current PNG。数值上，最敏感链路集中在 I2C、SPI、POWER_3V3_BUS、ACTUATOR_OUT 等区域；三方向当前最小值为 `top_normal_x_pol / I2C_SCL`，仍显著高于 10 kV/m。

对系统影响的判断应写为：现有平面波频域证据支持“通信线、电源母线和执行机构输出是优先关注路径”；但在当前已完成频段和 Ez-only 换算下，尚不能证明 10 kV/m 入射场会直接使数字端口越过逻辑阈值。后续若补全 0.5 GHz、三方向和 Ex/Ey 分量，结论可能从“未发现直接越阈证据”进一步收敛为“关键路径的定量裕量”。

## 4.8 优缺点与后续改进建议

优点：

- 平面波输入量为 V/m，能直接对应题目给定的近场和远场场强。
- 频域路线稳定、可复现，避免继续依赖当前已经证明困难的时域 TLM 求解。
- 16 个端口探针数据已经形成可计算表格，临界场强计算脚本可重复运行。
- 16 探针 + 4 监视器的 front 方向 0.05 GHz fallback 工程已经求解成功，CST 场监视器 PNG 可通过 GUI 自动化接口导出。

局限：

- `left_normal_z_pol` 和 `top_normal_x_pol` 只完成 8 探针 fallback，尚未达到 front 方向的 16 端口完整覆盖。
- 当前频率上限为 0.05 GHz，未覆盖 0.1 GHz、0.5 GHz 的目标频点；报告中的 25 MHz/50 MHz 场图是明确标注的 fallback 结果。
- 当前电压换算只包含 `E_z`，未包含 `E_x/E_y` 侧向走线耦合。
- 已实现 yz 中心截面和 PCB 上方切片视图的 CST 自动化导出；但 0.1 GHz/0.5 GHz 切片仍受求解失败限制，当前只覆盖 1 MHz、25 MHz、50 MHz。
- TVS、输入钳位二极管和器件输入阻抗尚未进入 Design Studio 或电路联合仿真。

后续改进顺序：

1. 优先把 `front_normal_z_pol` 的场监视器稳定扩展到 0.1 GHz 或 0.2 GHz，先补齐 CST 场图证据。
2. 在求解规模允许时，把 16 探针模型扩展到 `left_normal_z_pol` 和 `top_normal_x_pol`。
3. 增加 `E_x/E_y` 探针或沿走线方向的线积分，补足侧向耦合路径。
4. 将关键端口接入 Design Studio 或等效电路模型，加入 TVS 和输入钳位模型，评估保护器件作用后的端口电压。

## 4.9 完成标准核对与计算限制

完成标准核对：

{table(
    ["要求", "当前证据", "状态"],
    [
        ["front_normal_z_pol 方向 16 探针频域求解完成、数据导出", "`front_normal_z_pol_probe_summary.csv` 含 16 行；16 个 `*_Ez.csv` 已写入 `results/plane_wave_critical_field/`", "已完成"],
        ["front_normal_z_pol 方向 4 个场监视器可视化图片导出", "`clean005_16probe_4mon_hfield/` 下有 3 张 E-field PNG 和 1 张 Surface Current PNG", "已完成 fallback"],
        ["`scripts/compute_critical_field.py` 可运行", "已从 16 探针 CSV 生成 `critical_field_summary.csv`、`h_eff_calibration_summary.csv`", "已完成"],
        ["报告包含结构、图片、临界场强表", "本报告包含 4.1-4.9、CST PNG、探针表、h_eff 表、临界场强表", "已完成"],
    ],
)}

计算限制说明：

- 目标 0.001-0.5 GHz 全频段未完成；0.5 GHz 任务超时。修正 surface current 监视器为 `Hfield` 后，0.2 GHz、8 探针、2 监视器 fallback 仍在预条件器构造阶段报 `Not enough memory`，随后矩阵分解失败。当前采用 0.001-0.05 GHz fallback。
- 目标 100 MHz/500 MHz 图没有数值结果支撑，因此没有在报告中伪造；使用 25 MHz/50 MHz CST 场监视器图替代，并在图注中明确标注。
- 目标 yz 中心截面和 PCB 上方切片视图已通过 CST `ScalarPlot2D` 自动化导出；频点仍为 1 MHz、25 MHz、50 MHz fallback，带 CST colorbar 标签。
- `left_normal_z_pol` 和 `top_normal_x_pol` 的 16 探针求解受内存限制失败，当前只保留 8 探针 fallback；三方向最低临界场强判断基于当前已求解端口范围。
- CST `cst.results` 对部分新工程的 probe result item 返回 run-id 错误；已通过 CST GUI `ASCIIExport` 导出 probe 曲线，并把 dB 幅值转换为线性 `Ez/(V/m)`。
"""

    REPORT.write_text(content, encoding="utf-8")
    NAMED_REPORT.write_text(content, encoding="utf-8")
    print(REPORT)
    print(NAMED_REPORT)


if __name__ == "__main__":
    main()
