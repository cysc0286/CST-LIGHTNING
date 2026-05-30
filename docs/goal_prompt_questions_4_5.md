# Codex Goal 提示词：第四问缺陷打磨 + 第五问防护措施测试

将此提示词用于 Codex goal 模式，预计运行 5–10 小时。按 Phase 顺序推进，每个 Phase 结束后保存中间产物，支持断点续跑。

---

## 使用方法

将此文件内容作为 goal 提示词输入。如果中断，告诉 Codex "从 Phase N 继续，已完成 Phase 1..N-1"。

---

## 目标

打磨第四问（雷电脉冲时域响应仿真）的 5 个方法学缺陷，并搭建第五问（防护措施测试）的仿真框架。

## 背景

项目地址：`D:\cst_codex_project`
Python：`D:\cst_codex_project\.venv\Scripts\python.exe`（Python 3.10）
CST：`D:\Program Files (x86)\CST Studio Suite 2024`（只读依赖）

当前数字机箱闭环模型有三个源位置 case（front_vent / left_side / top_side），每个都有 16 个 PCB 端口 + 1 个外部源端口（port 17）。CST 频域求解器已求解 0.001–0.5 GHz（四面体一阶）。时域波形目前是通过 Python FFT 卷积得到的，存在方法学缺陷。

参考文件：
- 打磨提纲：`docs/improvement_outline_questions_4_5.md`
- 中报文本：`docs/midterm_report_text.txt`
- 现有频域分析报告：`reports/digital_enclosure_lightning_time_domain_report.md`
- 关键脚本：`scripts/run_enclosure_digital_board_field_sweep.py`（频域建模+求解）
- 关键脚本：`scripts/convolve_digital_enclosure_lightning.py`（FFT 卷积）
- 关键脚本：`scripts/build_pycubed_digital_modules.py`（PCB 几何）
- 配置文件：`config/pycubed_digital_modules.json`
- 数字子模块报告：`reports/digital_system_submodule_emc_report.md`

## 硬约束

- 只写入 `D:\cst_codex_project` 及其子目录
- 不修改 CST 安装目录下的任何文件
- 不访问网络
- 每个 Phase 完成后写日志到 `reports/simulation_log.md`
- CST 求解器运行可能很慢（30 min – 3 hr 每个 case），这是正常的，不要超时放弃
- 如果 CST 求解失败，记录错误信息后继续下一个 case，不要卡住
- 如果某个步骤需要用户交互（如 CST 弹窗），跳过该步骤并记录

---

## Phase 1：环境审计与缺口确认（预计 30 min）

**目标**：确认当前模型的完整状态，找出所有需要修补的缺口。

### 任务

1.1 运行 Python 验证环境：
```
D:\cst_codex_project\.venv\Scripts\python.exe -c "import cst.interface; import cst.results; print('CST OK')"
```

1.2 列出所有已有的 CST 工程文件及其求解状态：
- `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent.cst`
- `cst_projects/digital_enclosure_field_sweep/digital_enclosure_left_side.cst`
- `cst_projects/digital_enclosure_field_sweep/digital_enclosure_top_side.cst`

使用 `cst.results.ProjectFile` 打开每个工程，提取：
- 有哪些 S 参数结果项（`get_tree_items("0D/1D")`）
- 哪些端口对（port_i, 17）有 S 参数数据
- 哪些端口对缺失（即之前用了 fallback 标量系数的端口）

1.3 检查 16 个端口的完整映射（对照 `run_enclosure_digital_board_field_sweep.py` 中的 PORTS 列表）：
- Port 1: GPIO_TTL_INPUT
- Port 2: GPIO_CMOS_INPUT
- Port 3: SPI_CS
- Port 4: SPI_SCK
- Port 5: I2C_SDA
- Port 6: I2C_SCL
- Port 7: RESET_IN
- Port 8: ENABLE_LATCH_IN
- Port 9: ACTUATOR_OUT
- Port 10: BUS_PROTECTED_1
- Port 11: BUS_PROTECTED_2
- Port 12: POWER_3V3_BUS
- Port 13: SPI_MOSI
- Port 14: SPI_MISO
- Port 15: BUS_RAW_1
- Port 16: BUS_RAW_2

确认每个端口在三个 case 中是否都有 S(port, 17) 数据。

1.4 检查 `refine_digital_emc_analysis.py` 中哪些路径使用了 fallback 标量系数（搜索 `front_vent_peak_v`、`coupling_gain`、`factor` 等关键词）。

1.5 将审计结果写入 `reports/phase1_audit_report.md`，包含：
- 一张 16×3 的矩阵表（16 端口 × 3 源位置），标注每个单元格是 "已求解" 还是 "缺失"
- 所有使用 fallback 系数的路径列表

---

## Phase 2：补齐缺失端口（预计 1–2 hr）

**目标**：消除所有标量外推，让每个端口对都有实际 CST 频域求解结果。

### 任务

2.1 如果 Phase 1 发现某些端口在 CST 模型中根本没有定义离散端口（而只是在 Python 中估算），则需要：
- 在 CST 模型中补充 `DiscreteFacePort` 定义
- 在对应的 PEC pad 几何存在的情况下，新增端口
- 使用 `scripts/run_enclosure_digital_board_field_sweep.py` 中的 `discrete_face_port()` 函数作为参考

2.2 如果端口在模型中已定义但某些 case 的结果缺失（求解失败或未求解）：
- 对该 case 重新运行频域求解器
- 如果模型文件完整，直接调用 `project.model3d.run_solver()`

2.3 对每个新求解的端口对，导出 S 参数 CSV 到 `results/digital_enclosure_field_sweep/`，命名格式：`{case}_S{port}_{SOURCE_PORT}_{label}.csv`

2.4 更新 `source_position_coupling_summary.csv`

2.5 完成标志：16×3=48 个端口对的 S 参数全部有实际求解数据，不再依赖任何 fallback 标量系数。

---

## Phase 3：CST 时域瞬态仿真 — 建模与求解（预计 3–6 hr）

**核心 Phase**。这是整个打磨工作的关键：在 CST 中直接使用时域求解器得到 V(t)，不再依赖 FFT 卷积。

### 任务

3.1 以 `digital_enclosure_front_vent.cst` 为基准模型（front_vent 是耦合最强的 case，最有代表性）。

3.2 打开该 CST 工程，在原频域求解器基础上**新增一个时域瞬态求解器**。具体步骤：

**3.2a 激励信号设置**
- 在 CST 的 Excitation Signal 中新增一个 Double Exponential 信号
- 参数按照中报：
  - 上升时间：1 μs
  - 下降时间：20 μs  
  - 峰值：30 kA
  - 公式：I(t) = 1.04 × 30×10³ × (e^(-50000t) - e^(-1000000t))
- 将此激励信号分配给 Port 17（外部源端口）

**3.2b 时域求解器设置**
- 添加 CST Time Domain Solver（Transient Solver）
- 求解时间窗口：0–50 μs（覆盖完整双指数脉冲 + 衰减尾部）
- 如果 CST 不允许同时存在频域和时域求解器，则创建工程副本 `digital_enclosure_front_vent_td.cst`，在副本中切换为时域求解器

**3.2c 电压监视器设置**
- 在 16 个 PCB 端口各设置一个时域电压监视器（Voltage Monitor, time domain）
- 监视器记录端口两端的电压差 V(t)
- 如果有困难（离散端口本身已包含电压信息），则可直接从端口结果中提取 V(t)，CST 时域求解器会自动记录每个离散端口的电压

**3.2d 启动求解**
- 调用 `project.model3d.run_solver()` 启动时域求解
- 如果 CST Python API 不支持通过 `run_solver()` 选择求解器类型，使用 CST History 命令：
  ```
  ChangeSolverType "HF Time Domain"
  Solver.TimeWindow "50"
  Solver.Start
  ```
- 等待求解完成（可能 1–4 小时，取决于网格规模和时间步数）
- 使用 `project.model3d.run_solver()` 并等待返回

3.3 求解完成后：
- 使用 `cst.results.ProjectFile` 读取时域结果
- 遍历 `get_tree_items("0D/1D")` 找到电压时域数据
- 导出每个端口的 V(t) 到 CSV：`results/digital_enclosure_field_sweep/td_waveforms/{port_label}_v_t.csv`
- CSV 格式：`time_us, voltage_v`

3.4 如果 front_vent case 的时域求解成功，考虑对 left_side 和 top_side 也做时域求解（时间允许的话）。

3.5 完成标志：至少 front_vent case 有完整的 16 端口时域电压波形 CSV 文件。

---

## Phase 4：频域卷积 vs. 时域直接仿真对比（预计 30 min – 1 hr）

**目标**：量化两种方法的差异，证明时域仿真的必要性。

### 任务

4.1 编写分析脚本 `scripts/compare_fd_td_waveforms.py`：
- 加载 Phase 3 生成的时域 V(t) 波形
- 加载 Phase 2 的频域 S 参数数据
- 对同一端口，在同一个图中画两条曲线：
  - 蓝色：频域 FFT 卷积得到的 V(t)（方法 A，现有结果）
  - 红色：CST 时域直接仿真的 V(t)（方法 B，Phase 3 新结果）
- 计算定量差异指标：
  - 峰值相对误差 = |V_peak_A - V_peak_B| / |V_peak_B|
  - 波形相关系数（Pearson r）
  - 峰值时刻偏差

4.2 对 I2C_SDA（最敏感端口）、SPI_MOSI、SPI_SCK 三个重点关注端口各生成一张对比图，保存为 SVG 到 `reports/figures/fd_vs_td_comparison/`。

4.3 汇总对比表：16 端口 × 两种方法的峰值对比表，标注差异超过 20% 的端口。

4.4 如果差异普遍很小（< 10%）：这本身就是有价值的结论——可以写"频域卷积方法在本模型中误差可控，可作为快速筛选手段"，给之前的工作留台阶。

4.5 如果某些端口差异很大（> 50%）：分析原因（可能是该端口在 < 1 MHz 有强共振，而频域求解 1 MHz 下限漏掉了）。

4.6 完成标志：`reports/fd_vs_td_comparison_report.md` 包含完整的对比分析和结论。

---

## Phase 5：CST Design Studio 场路联合仿真环境搭建（预计 1–2 hr）

**目标**：打通非线性器件仿真的技术链路，为第五问的 TVS 测试做准备。

### 任务

5.1 从 CST Microwave Studio 工程中导出 S 参数块：
- 打开 `digital_enclosure_front_vent.cst`（频域模型）
- 导出 17 端口 S 参数 Touchstone 文件（.s17p）
- 保存到 `results/design_studio/enclosure_17port.s17p`

5.2 在 CST Design Studio 中搭建场路联合仿真电路：
- 新建 CST Design Studio 工程
- 导入 S 参数块 `enclosure_17port.s17p`
- Port 17 侧：放置双指数电流源（I_lightning(t)）+ 400 Ω 源阻抗并联
- 各 PCB 端口侧：先接 1 kΩ（或各端口原始参考阻抗）作为负载
- 在 16 个 PCB 端口各放置电压探针
- 运行瞬态电路仿真（Transient Circuit Simulation）
- 将 Design Studio 结果与 Phase 3 的纯 3D 时域结果对比，验证 S 参数块级联的正确性

5.3 如果 Design Studio 不可用或交互过于复杂：
- 备选方案：直接在 CST MWS 3D 模型中添加集总元件（Lumped Element）
- 使用 CST History 命令在端口旁边放置并联 RLC：
  ```
  With LumpedElement
      .Reset
      .SetType "ParallelRLC"
      ...
      .Create
  End With
  ```
- 在时域求解器中直接求解（3D 场 + 集总元件联合）

5.4 完成标志：
- Design Studio 工程文件保存在 `cst_projects/design_studio/`
- 或 MWS 集总元件模型保存在 `cst_projects/td_with_lumped/`
- 一份简短的搭建说明 `reports/design_studio_setup_guide.md`

---

## Phase 6：TVS 防护效果时域仿真（预计 1–2 hr）

**目标**：定量展示 TVS 管对雷电耦合脉冲的抑制效果。

### 任务

6.1 在 Phase 5 搭建的 Design Studio 电路（或 MWS 集总元件模型）中：
- 在被识别为最敏感的端口添加 TVS 管模型：
  - I2C_SDA（Port 5）：PESD5V0S1BA，对地并联
  - I2C_SCL（Port 6）：同上
  - SPI_MOSI（Port 13）：SMBJ5.0A，对地并联
  - 3V3 电源轨（Port 12）：SMBJ5.0A，Vcc–GND 之间

6.2 如果 Design Studio 支持 SPICE 模型：
- 使用 TVS 的 SPICE 宏模型（需要用户提供或使用 simplified 等效电路：反向击穿二极管 + 串联电阻 + 结电容）
- 简化版 TVS 模型参数：
  - 击穿电压 V_BR = 5.0 V
  - 动态电阻 R_dyn = 1 Ω
  - 结电容 C_j = 100 pF
  - 用 CST Design Studio 中的 Diode 模型近似

6.3 对每个加 TVS 的端口：
- 运行瞬态仿真（同一双指数雷电激励）
- 提取 V(t) 波形
- 与未加 TVS 的基准波形对比
- 计算：峰值衰减比、残余峰值、是否降至逻辑阈值以下

6.4 输出：
- 每个端口的加/不加 TVS 对比波形图 → `reports/figures/tvs_protection/`
- 汇总表：TVS 防护效果量化表 → `reports/tvs_protection_summary.md`

6.5 完成标志：至少 4 个关键端口（I2C_SDA、SPI_MOSI、3V3、RESET_IN）有 TVS 防护的定量仿真结果。

---

## Phase 7：RC 滤波与综合防护（时间允许的情况下，预计 1–2 hr）

### 任务

7.1 在 Design Studio 中为 I2C_SDA（最敏感端口）添加 RC 低通滤波：
- R 串联 = 100 Ω
- C 对地并联 = 100 pF
- 截止频率 f_c = 1/(2πRC) ≈ 16 MHz
- 运行瞬态仿真，提取 V(t)

7.2 对 RC 参数做小范围扫描：
- R ∈ {47, 100, 220} Ω
- C ∈ {47, 100, 470} pF
- 对每种组合运行瞬态仿真
- 画峰值衰减比热力图

7.3 测试综合防护方案（TVS + RC 组合）：
- I2C_SDA：TVS + RC（R=100 Ω, C=100 pF）
- 对比：无防护 / 仅 TVS / 仅 RC / TVS+RC 四种情况

7.4 完成标志：`reports/protection_comprehensive_report.md`

---

## Phase 8：最终整理与报告生成（预计 30 min）

### 任务

8.1 汇总所有 Phase 的结果，生成一份整合报告 `reports/final_q4_q5_report.md`，结构：
1. 第四问方法学修正总结（频域→时域，对比分析，差异量化）
2. 第五问防护措施仿真结果（TVS、RC、综合方案的效果对比表）
3. 端口-防护方案映射表（见提纲 Section 2.7）
4. 已知限制与后续建议

8.2 将仿真数据文件整理到 `results/final/` 目录下：
- 时域波形 CSV
- 频域 vs 时域对比图
- TVS 防护对比图

8.3 在 `reports/simulation_log.md` 末尾写入完整的本轮工作总结。

---

## 通用规则

### 错误处理
- CST 求解器如果报错，记录完整错误信息到日志，然后尝试下一个 case
- 如果 Python API 连接 CST 失败，重启 CST Design Environment 后重试一次
- 如果某个 Phase 连续失败 3 次，跳过该 Phase 并在日志中明确标注，继续下一个 Phase
- 永远不要让单个求解失败阻塞整个流程

### 增量保存
- 每个 Phase 完成后，将阶段性结果写入对应目录
- 每个 CSV / 报告写入后立即 flush 到磁盘
- CST 工程文件在每次修改后保存（`project.save(..., include_results=True)`）

### 日志规范
每条日志写入 `reports/simulation_log.md`，格式：
```
## YYYY-MM-DD HH:MM:SS - [Phase N] 简短描述
- 做了什么
- 成功/失败
- 输出文件路径
- 发现的问题
```

### 不编造数据
- 如果仿真没有成功运行，不要编造结果
- 如果某个端口 S 参数确实提取不到，标注为 "unavailable" 而不是给估算值
- 对比分析中如果数据不完整，只对比有数据的端口

---

## 优先级速查

如果时间不够，按此顺序执行：
1. Phase 1（审计）→ 必须先做，明确缺口
2. Phase 3（时域仿真）→ 核心方法学修正
3. Phase 4（对比分析）→ 证明修正的价值
4. Phase 6（TVS 防护）→ 第五问最核心的防护措施
5. Phase 2（补齐端口）→ 如果 Phase 1 发现大量缺失则必须做
6. Phase 5（Design Studio）→ Phase 6 的技术前提
7. Phase 7（RC + 综合）→ 锦上添花
8. Phase 8（最终报告）→ 收尾

最低交付标准（即使时间不够也要完成）：Phase 1 + Phase 3（仅 front_vent）+ Phase 4。
