"""Prepare a Design Studio transient cross-validation attempt.

This script does not claim that a transient circuit solve has completed. It
creates the reproducible inputs needed for that solve, attempts to save a CST
Design Studio project shell, and records the current automation boundary.
"""

from __future__ import annotations

import csv
import json
import math
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOUCHSTONE = ROOT / "results" / "design_studio" / "enclosure_17port.s17p"
VALIDATION_DIR = ROOT / "results" / "design_studio" / "transient_validation"
PROJECT_DIR = ROOT / "cst_projects" / "design_studio"
PROJECT = PROJECT_DIR / "front_vent_transient_validation.cst"
NOTES = PROJECT_DIR / "front_vent_transient_validation_notes.md"
REPORT = ROOT / "reports" / "design_studio_transient_validation_attempt.md"
LOG = ROOT / "reports" / "simulation_log.md"

SOURCE_TABLE = VALIDATION_DIR / "double_exponential_624kA_400ohm_source.csv"
STATUS_JSON = VALIDATION_DIR / "design_studio_transient_validation_status.json"

SELECTED_PORTS = [
    (5, "I2C_SDA", "唯一越阈端口，用于检查负向拉低结论"),
    (13, "SPI_MOSI", "接近阈值端口，用于检查高风险非越阈结论"),
    (4, "SPI_SCK", "典型时钟端口，用于检查普通正向尖峰响应"),
]


def touchstone_summary() -> dict[str, object]:
    header_lines: list[str] = []
    option_line = ""
    data_rows = 0
    with TOUCHSTONE.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            stripped = line.strip()
            if stripped.startswith("#"):
                option_line = stripped
            if stripped.startswith("!") or stripped.startswith("#"):
                if len(header_lines) < 8:
                    header_lines.append(stripped)
            if stripped and not stripped.startswith("!") and not stripped.startswith("#"):
                data_rows += 1
    suffix = TOUCHSTONE.suffix.lower()
    ports = None
    if suffix.startswith(".s") and suffix.endswith("p"):
        try:
            ports = int(suffix[2:-1])
        except ValueError:
            ports = None
    return {
        "path": str(TOUCHSTONE),
        "exists": TOUCHSTONE.exists(),
        "size_bytes": TOUCHSTONE.stat().st_size if TOUCHSTONE.exists() else 0,
        "ports_from_suffix": ports,
        "option_line": option_line,
        "data_rows": data_rows,
        "header_lines": header_lines,
    }


def double_exponential_peak_factor() -> tuple[float, float]:
    # f(t) = exp(-a*t) - exp(-b*t), b > a.
    a = 50_000.0
    b = 1_000_000.0
    t_peak = math.log(b / a) / (b - a)
    factor = math.exp(-a * t_peak) - math.exp(-b * t_peak)
    return t_peak, factor


def write_source_table() -> dict[str, float | int | str]:
    VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
    i_peak = 624_000.0
    source_resistance = 400.0
    t_peak, factor = double_exponential_peak_factor()
    k = i_peak / factor
    dt = 10e-9
    t_stop = 50e-6
    n = int(round(t_stop / dt)) + 1

    with SOURCE_TABLE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["time_s", "source_current_a", "source_voltage_v"])
        for idx in range(n):
            t = idx * dt
            current = k * (math.exp(-50_000.0 * t) - math.exp(-1_000_000.0 * t))
            writer.writerow([f"{t:.12e}", f"{current:.12e}", f"{current * source_resistance:.12e}"])

    return {
        "path": str(SOURCE_TABLE),
        "samples": n,
        "dt_s": dt,
        "t_stop_s": t_stop,
        "i_peak_a": i_peak,
        "source_resistance_ohm": source_resistance,
        "v_peak_v": i_peak * source_resistance,
        "k_a": k,
        "t_peak_s": t_peak,
        "peak_factor": factor,
    }


def try_create_ds_project() -> dict[str, object]:
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    result: dict[str, object] = {
        "attempted": True,
        "project_path": str(PROJECT),
        "created": False,
        "error": "",
    }
    errors: list[str] = []
    try:
        import cst.interface  # type: ignore

        for mode, kwargs in [
            ("new(options=['--m'])", {"options": ["--m"]}),
            ("new()", {}),
        ]:
            try:
                de = cst.interface.DesignEnvironment.new(**kwargs)
                project = de.new_ds()
                project.save(str(PROJECT), include_results=False, allow_overwrite=True)
                project.close()
                de.close()
                result["created"] = PROJECT.exists()
                result["mode"] = mode
                break
            except Exception as exc:
                errors.append(f"{mode}: {type(exc).__name__}: {exc}")
        result["error"] = " | ".join(errors)
    except Exception as exc:  # CST automation failures must be reported verbatim.
        result["error"] = f"import/setup: {type(exc).__name__}: {exc}"
    return result


def write_notes_and_report(ts: dict[str, object], source: dict[str, object], ds: dict[str, object]) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    project_status = "已创建" if ds.get("created") else "未创建成功"
    error_text = str(ds.get("error") or "无")
    selected_rows = "\n".join(
        f"| {port} | {label} | {reason} |" for port, label, reason in SELECTED_PORTS
    )

    NOTES.write_text(
        "\n".join(
            [
                "# Design Studio transient validation notes",
                "",
                f"- Created: {now}",
                f"- Project shell: `{PROJECT}`",
                f"- Touchstone block: `{TOUCHSTONE}`",
                f"- Source table: `{SOURCE_TABLE}`",
                "- Baseline topology: double-exponential source with 400 ohm source resistance into S-parameter block Port 17; observe Ports 5, 13, and 4 first.",
                "- Boundary: schematic auto-population and transient solve have not been completed by this script.",
                f"- Project shell status: {project_status}",
                f"- CST automation error: {error_text}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    REPORT.write_text(
        "\n".join(
            [
                "# Design Studio 瞬态交叉验证尝试记录",
                "",
                f"生成时间：{now}",
                "",
                "## 目的",
                "",
                "本次尝试用于检查 `S(i,17)` 频域传递函数经 Python FFT 卷积得到的雷电脉冲端口波形，是否可以由 CST Design Studio 的瞬态电路求解独立复现。该验证面向第四问方法可信度，同时为第五问 TVS/RC 防护电路测试建立场-路联合入口。",
                "",
                "## 已确认输入",
                "",
                f"- Touchstone 文件：`{TOUCHSTONE}`",
                f"- Touchstone 端口数：{ts.get('ports_from_suffix')}",
                f"- Touchstone 选项行：`{ts.get('option_line')}`",
                f"- Touchstone 频点行数：{ts.get('data_rows')}",
                f"- 双指数激励表：`{SOURCE_TABLE}`",
                f"- 激励采样：{source.get('samples')} 点，步长 `{source.get('dt_s')}` s，终止时间 `{source.get('t_stop_s')}` s",
                f"- 源电流峰值：`{source.get('i_peak_a')}` A",
                f"- 等效源电压峰值：`{source.get('v_peak_v')}` V，按 `V(t)=400 ohm * I(t)` 得到",
                "",
                "## 建议基准拓扑",
                "",
                "Design Studio 中的最小基准电路为：双指数电压源或表格源经 400 ohm 源阻抗接入 Touchstone S 参数块 Port 17；Port 1..16 侧先采用与 S 参数参考端接一致的线性终端，并在关键端口放置电压探针。该拓扑不加入 TVS 或 RC，用于先验证无防护基准波形。",
                "",
                "| 优先端口 | 名称 | 原因 |",
                "|---:|---|---|",
                selected_rows,
                "",
                "## 本轮自动化尝试结果",
                "",
                f"- Design Studio 工程外壳状态：{project_status}",
                f"- 工程路径：`{PROJECT}`",
                f"- CST 自动化错误：`{error_text}`",
                "- 原理图自动放置与瞬态求解状态：未完成。本轮 API 探测显示 DS 工程对象可以创建，且 schematic 对象暴露 `Block`、`ExternalPort`、`CircuitProbe`、`RunAndWait` 等入口；但对元件对象进行进一步自省时 CST 远程调用超时，因此没有继续盲目放置原理图元件。",
                "",
                "## 当前结论",
                "",
                "本轮已经完成瞬态交叉验证的输入准备，但尚未获得 Design Studio 导出的 `V(t)` 波形。因此，报告中不能声称 FFT 卷积结果已经由 Design Studio 瞬态仿真验证一致。当前可写入报告的准确表述是：17 端口 Touchstone 块、双指数源表和 Design Studio 工程外壳已准备好；下一步需要在 CST Design Studio GUI 或更明确的 DS 宏语法下完成 S 参数块、源、端接和探针的连接并运行瞬态求解。",
                "",
                "## 后续成功判据",
                "",
                "获得 Design Studio 波形后，应与 Python FFT 卷积波形比较峰值相对误差、峰值时刻偏差和 Pearson 相关系数。若关键端口峰值误差小于 10%，相关系数大于 0.95，且 I2C_SDA 越阈结论一致，则可作为第四问方法交叉验证证据，并可进一步在同一电路中加入 TVS/RC 进入第五问。",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def append_log(ts: dict[str, object], source: dict[str, object], ds: dict[str, object]) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    status = "成功创建 DS 工程外壳" if ds.get("created") else "DS 工程外壳创建未成功"
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Design Studio] 瞬态交叉验证准备与自动化尝试\n"
            f"- 做了什么：审计 17 端口 Touchstone，生成 624 kA 双指数 400 ohm 源表，并尝试创建 Design Studio 验证工程外壳。\n"
            f"- 成功/失败：{status}；原理图自动放置和瞬态求解尚未完成。\n"
            f"- 输出文件路径：`results/design_studio/transient_validation/`，`reports/design_studio_transient_validation_attempt.md`，`cst_projects/design_studio/front_vent_transient_validation.cst`\n"
            f"- 发现的问题：Touchstone 选项为 `{ts.get('option_line')}`；需要在 DS 中统一 50 ohm S 参数参考端接与报告中 400 ohm 源阻抗。CST DS 元件对象进一步自省曾出现远程调用超时，本轮不声称已有 DS V(t) 波形。\n"
        )


def main() -> int:
    if not TOUCHSTONE.exists():
        raise FileNotFoundError(f"Missing Touchstone file: {TOUCHSTONE}")
    ts = touchstone_summary()
    source = write_source_table()
    ds = try_create_ds_project()
    status = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "touchstone": ts,
        "source": source,
        "design_studio": ds,
        "selected_ports": [
            {"port": port, "label": label, "reason": reason}
            for port, label, reason in SELECTED_PORTS
        ],
    }
    STATUS_JSON.write_text(json.dumps(status, indent=2, ensure_ascii=False), encoding="utf-8")
    write_notes_and_report(ts, source, ds)
    append_log(ts, source, ds)
    print(json.dumps(status, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
