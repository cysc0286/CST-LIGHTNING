# Codex Goal 提示词：低频 TD + 高频 FD 混合方案

将此提示词用于 Codex goal 模式。如果中断，告诉 Codex"从 Step N 继续，已完成 Step 1..N-1"。

## 背景

项目地址：`D:\ADProjects\cst_codex_project`
Python：`D:\ADProjects\cst_codex_project\.venv\Scripts\python.exe`（Python 3.10）
CST：`D:\Program Files (x86)\CST Studio Suite 2024`

昨晚尝试 CST 时域瞬态求解失败，根因是频率上限 500 MHz 太高 → 38 亿网格 / 内存溢出。新方案：将时域求解频率降到 5 MHz，机箱在此频率下为电小尺寸，网格可极粗（预估几万–几十万 cells），50 μs 时间窗口在单机上完全可行。双指数雷电脉冲 99.9% 的能量在 2 MHz 以下，5 MHz 上限已能捕获物理上有意义的全频段响应。

方案详情：`docs/hybrid_td_fd_plan.md`
混合合成脚本：`scripts/hybrid_td_fd_synthesis.py`（已写，TD 数据就绪后直接跑）
参考模板：`scripts/run_reduced_front_vent_td_validation.py`（昨晚的简化 TD 模型脚本）

## 硬约束

- 只写入 `D:\ADProjects\cst_codex_project` 及其子目录
- 不修改 CST 安装目录
- 不访问网络
- CST 求解器运行可能需要 10–60 分钟（网格极粗，应比昨晚快很多）
- 每个 Step 完成后写日志到 `reports/simulation_log.md`

## 完成标准

`results/digital_enclosure_field_sweep/td_waveforms_lowfreq/` 目录下存在 16 个 CSV 文件（每个 PCB 端口一个），且 `scripts/hybrid_td_fd_synthesis.py` 成功运行并生成混合合成报告。

---

## Step 1：构建低频 TD CST 模型

### 1.1 创建脚本

新建 `scripts/build_front_vent_td_lowfreq.py`，以 `scripts/run_reduced_front_vent_td_validation.py` 为模板，修改以下参数：

**关键参数（区分于昨晚的失败配置）：**

| 参数 | 昨晚值 | 新值 | 理由 |
|---|---|---|---|
| `freq_max_ghz` | 0.05 | **0.005** (5 MHz) | 降低 10 倍 → 网格粗化 ~1000 倍 |
| `total_us` | 0.01 | **50** | 覆盖完整雷电脉冲（1 μs 上升 + 20 μs 下降 + 尾部） |
| `pad_mm` | 8 | **12** | 粗网格下确保焊盘不被丢弃 |
| `port_half_edge_mm` | 3 | **6** | 面端口在粗网格下可见 |
| `steps_per_wave_near` | 10 | **5** | 准静态近似，可更粗 |
| `steps_per_wave_far` | 20 | **10** | 同上 |
| `steps_per_box_near` | 10 | **8** | 同上 |
| `steps_per_box_far` | 20 | **12** | 同上 |
| `source_electrode_half_mm` | 1.2 | **5** | 粗网格下保持源端口可见 |
| `source_electrode_len_mm` | 1.2 | **5** | 同上 |
| `source_impedance_ohm` | 400 | **400** | 保持不变，与频域模型一致 |
| `rise_us` | 1 | **1** | 双指数雷电波形参数 |
| `fall_us` | 20 | **20** | 同上 |

**CST 求解器设置要点：**

```
ChangeSolverType "HF Time Domain"
Mesh.MeshType "HexahedralTLM"
Solver.Method "Hexahedral TLM"
Solver.FrequencyRange "0.0", "0.005"  ← 关键：5 MHz 上限
Solver.SteadyStateDurationType "Time"
Solver.SteadyStateDurationTime "50e-6 * Units.GetTimeSIToUnit()"
```

**激励信号：Double Exponential**
```
TimeSignal:
  Name = "double-exponential-lightning-lf"
  SignalType = "Double exponential"
  Ttotal = 50e-6  (50 μs)
  Trise  = 1e-6   (1 μs)
  Tfall  = 20e-6  (20 μs)
  Amplitude = 1.04 * 30000  (31.2 kA 前因子)
```

**几何简化策略：**
- 保留：PEC 机箱 + 前面板五个长条孔缝、FR4 基板、底层地平面、16 个放大的端口焊盘、外部源偶极子
- 移除：PCB 上的细走线、SMD 元件近似体、IC 封装几何（这些在 5 MHz 下对耦合贡献极小）
- 注意：移除走线后，焊盘之间不再有导体连接。这不影响测试有效性——我们测的是"焊盘所在位置处的端口电压"，不是"走线末端的电压"。低频下（波长 >> 焊盘间距），焊盘上的感应电压近似等于该点电场对地的积分

### 1.2 构建模型

```
D:\ADProjects\cst_codex_project\.venv\Scripts\python.exe scripts/build_front_vent_td_lowfreq.py --run-solver
```

或等效的 Python API 调用。通过 CST History 注入几何和求解设置。

### 1.3 网格预检查

启动求解前，建议先跑 `discretizer_only` 模式确认端口数量正确（应看到 17 ports: 16 PCB + 1 source），且没有"Mesh is too coarse"警告。

如果端口仍然被丢弃，进一步增大 `pad_mm` 到 16 mm 或 `port_half_edge_mm` 到 8 mm。

---

## Step 2：运行 TD 求解器

### 2.1 启动求解

```
project.model3d.run_solver()
```

预期运行时间：10–60 分钟（与昨晚 0.01 μs 窗口的 reduced 模型相当或更快）。

### 2.2 如果求解失败

| 症状 | 可能原因 | 对策 |
|---|---|---|
| 端口数 < 17 | 焊盘仍不够大 | pad_mm → 16, port_half_edge_mm → 8 |
| 内存不足 | 频率上限仍太高 | freq_max_ghz → 0.003 |
| TLM 求解器异常退出 | 时间窗口太长导致时步累积过多 | 如果 cells < 10 万，应不是问题；否则 total_us → 30 |
| 激励信号未生效 | Double Exponential 参数格式不兼容 | 改用 Gaussian 信号 + Python 后处理反卷积 |

### 2.3 求解成功标志

- `project.model3d.run_solver()` 正常返回（无异常）
- 结果树中有 1D 时域电压数据

---

## Step 3：导出时域波形

### 3.1 提取 16 端口 V(t)

使用 `cst.results.ProjectFile` 读取结果。遍历 `get_tree_items("0D/1D")`，找到每个端口的时域电压数据。

时域结果在 CST 中的命名模式（需确认）：
- `1D Results\Port signals\Port i [V]` 或
- `1D Results\Voltages\...`

### 3.2 导出 CSV

对每个端口 i (1-16)，提取 (time, voltage) 数据，导出到：

```
results/digital_enclosure_field_sweep/td_waveforms_lowfreq/front_vent_lowfreq_port{i:02d}_{label}_v_t.csv
```

CSV 格式：
```
time_us,voltage_v
0.0,...
0.05,...
...
50.0,...
```

### 3.3 验证

- 16 个 CSV 文件全部存在
- 每个文件至少 500 行（覆盖 0–50 μs）
- 电压量级不应是 nV——应至少是 μV–mV 级（简化几何 + 粗网格下耦合量级会低于完整频域结果，但不应是数值噪声）

---

## Step 4：运行混合合成脚本

### 4.1 安装依赖

混合合成脚本需要 `numpy` 和 `scipy`：

```
D:\ADProjects\cst_codex_project\.venv\Scripts\python.exe -m pip install numpy scipy
```

### 4.2 运行合成

```
D:\ADProjects\cst_codex_project\.venv\Scripts\python.exe scripts/hybrid_td_fd_synthesis.py --crossover-mhz 3.0
```

### 4.3 输出

- `results/digital_enclosure_field_sweep/hybrid_waveforms/` — 16 个混合波形 CSV
- `reports/figures/hybrid_td_fd/` — 4 端口的对比图（I2C_SDA, SPI_MOSI, SPI_SCK, POWER_3V3_BUS）
- `reports/hybrid_td_fd_synthesis_report.md` — 汇总报告

---

## Step 5：生成对比报告

### 5.1 更新主报告

在 `reports/digital_system_submodule_emc_report.md` 的"频域求解 vs 时域求解的方法学选择"章节末尾（当前在报告约第 142 行），追加混合方案的结果段落：

```markdown
### 低频时域 + 高频频域混合验证

为弥补频域求解 1 MHz 低频截断的局限，本项目补充了低频 CST 时域瞬态仿真：

- 频率上限：5 MHz（TLM 网格，预估几万 cells，单机可承受）
- 时间窗口：50 μs（覆盖完整双指数雷电脉冲）
- 激励：Double Exponential 电流源，31.2 kA 前因子

将低频 TD 波形（DC–3 MHz，真实时域求解）与高频 FD 卷积波形（3–500 MHz，S 参数卷积）通过 Butterworth 零相位滤波器合成，得到物理上完整的端口时域响应。

混合合成结果：
- TD/FD 峰值比：见 `reports/hybrid_td_fd_synthesis_report.md`
- 交叉频段验证（1.5–6 MHz）：RMS 比 = TBD（越接近 1.0 表示两种方法一致性越好）

该混合方法同时获得了 DC 起始的低频真实物理响应和 1–500 MHz 的高频 S 参数精度，在单机硬件约束下最大化了解的质量。
```

### 5.2 写日志

在 `reports/simulation_log.md` 末尾追加本轮工作总结。

---

## 错误处理

- 如果 Step 1 的 CST 连接失败：重启 CST Design Environment，重试一次
- 如果 Step 2 求解失败：记录完整错误 + 尝试对策后重试一次。仍失败则记录失败原因，跳到 Step 4 用 FD-only 数据生成报告（脚本会检测到 TD 数据缺失并友好退出）
- 如果 Step 4 依赖安装失败：用 `--no-deps` 安装 numpy 和 scipy 的预编译 wheel，或回退到纯 numpy 版本的滤波器实现（Butterworth 可以用 FFT 频域硬截断替代）

## 最低交付

如果时间不够：Step 1 + Step 2 + Step 3 必须完成（拿到 16 端口 V(t) 数据）。

Step 4 + Step 5 可以在后续手动运行——`hybrid_td_fd_synthesis.py` 是纯 Python 后处理，不需要 CST。

## 与昨晚的关键区别

昨晚失败不是因为"时域求解不能做"，而是因为"频率上限 500 MHz 把网格撑爆了"。

今天的关键变动只有一个：**freq_max 从 0.05 GHz 降到 0.005 GHz（5 MHz）**。这一步改动把网格从 38 亿降到几万，从 MPI 集群降到单机秒级。

不要过度复杂化模型几何。5 MHz 下机箱内只有最低阶的腔体模式，不需要精细的走线几何。一块 FR4 基板 + 地平面 + 16 个焊盘就足够捕获"这个位置大概能耦合到多少电压"。
