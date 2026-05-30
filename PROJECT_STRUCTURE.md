# Project Structure

整理时间：2026-05-30

## 目录总览

```
├── config/                   # JSON 参数文件
├── scripts/                  # 核心 Python 脚本（11 个）
│   └── archive/              # 已归档的一次性脚本（30 个）
├── cst_projects/
│   ├── active/               # 核心报告使用的已求解工程
│   ├── supplementary/        # 补充模型（平面波、DS、子模块）
│   ├── failed/               # 未成功的 TD / 低频尝试
│   ├── legacy/               # 早期迭代
│   └── backups/              # 备份
├── results/
│   ├── digital_enclosure_field_sweep/  # 主数据
│   │   ├── lightning_waveforms/        # 离散端口时域卷积波形
│   │   └── line_source_lightning_waveforms/  # 线源时域卷积波形
│   ├── design_studio/        # Touchstone s17p 文件
│   ├── protection/           # TVS/RC 防护分析
│   └── failed/               # TD 垃圾数据
├── reports/
│   ├── 核心报告.md            # 提交报告
│   ├── simulation_log.md     # 仿真日志
│   ├── figures/              # SVG/PNG 图片
│   └── archive/              # 过程报告（16 个）
└── docs/                     # 参考资料、需求文档、提示词
```

## active/ — 核心报告引用的已求解工程

| 文件 | 类型 | 频段 | 状态 |
|---|---|---|---|
| `digital_enclosure_front_vent.cst` | 频域 S 参数（离散端口） | 0.001–0.5 GHz | 已求解 |
| `digital_enclosure_left_side.cst` | 同上 | 0.001–0.5 GHz | 已求解 |
| `digital_enclosure_top_side.cst` | 同上 | 0.001–0.5 GHz | 已求解 |
| `digital_enclosure_front_vent_line_source.cst` | 频域 S 参数（线源） | 0.001–0.5 GHz | 已求解 |

## supplementary/ — 补充模型

| 文件 | 说明 |
|---|---|
| `digital_enclosure_plane_wave/` | 平面波补充模型（front_normal 已求解，left/top 仅 history） |
| `digital_submodules/` | 六个独立数字子模块 |
| `design_studio/` | Design Studio 防护框架工程 |
| `pycubed_digital_modules.cst` | 数字整板（不带机箱） |

## failed/ — 未成功的尝试

| 目录 | 原因 |
|---|---|
| `td_transient/` | TLM 时域：38 亿 cells 或内存不足 |
| `td_reduced/` | TLM 简化模型：10 ns 窗口跑通但物理不可用 |
| `td_lowfreq/` | 低频 TLM（5/3 MHz）：内存不足 |
| `plane_wave_critical_field/` | 16 探针 0.5 GHz：矩阵分解内存不足 |
| `digital_enclosure_front_vent_100khz.*` | 100 kHz 频域：矩阵分解内存不足 |

## scripts/ — 核心脚本

| 脚本 | 用途 |
|---|---|
| `build_enclosure.py` | 构建机箱几何 |
| `build_pycubed_digital_modules.py` | 构建 PCB 几何 |
| `build_front_vent_line_source_fd.py` | 构建线源模型 |
| `run_enclosure_digital_board_field_sweep.py` | 频域求解 + 导出 |
| `convolve_digital_enclosure_lightning.py` | FFT 时域卷积 |
| `visualize_lightning_logic_effects.py` | 逻辑效应可视化 |
| `visualize_digital_enclosure_report.py` | 报告图表生成 |
| `simulate_protection_measures.py` | TVS/RC 防护后处理 |
| `export_front_vent_s17p.py` | 导出 Touchstone |
| `hybrid_td_fd_synthesis.py` | 混合 TD+FD 合成 |
| `digital_emc_utils.py` | 公共工具函数 |

## 关键配置

`config/pycubed_digital_modules.json` 中 `peak_current_a` 当前为 `600000.0`（624 kA 峰值电流），对应所有时域卷积结果。修改后需重新运行 `convolve_digital_enclosure_lightning.py`。
