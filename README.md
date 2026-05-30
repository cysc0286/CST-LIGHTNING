# CST 雷电脉冲耦合仿真项目

## 这个项目是做什么的

当雷击发生的时候，强烈的电磁脉冲会通过机箱的孔缝钻进电子设备内部，干扰电路板的正常工作。在极端情况下，数字芯片的一个引脚上出现瞬间的电压尖峰，就可能把"0"误判成"1"，导致整个系统做出错误决策——比如导弹的飞行控制计算机收到一个假的点火信号。

这个项目做的事情就是：**用电磁仿真软件 CST 建立一个带孔缝的金属机箱和一块数字电路板的模型，然后往机箱外面打一个模拟雷电的电磁脉冲，看看电路板上的哪些芯片引脚会先扛不住，电压会被拉到多高，会不会发生逻辑错误。**

项目是大学课程"电路、电磁场与电磁波"的大作业，对应课题的第四问和第五问。

## 用了什么方法

整个分析的逻辑链条：

```
雷电脉冲 → 机箱孔缝 → 电路板走线 → 芯片引脚 → 电压波形 → 和逻辑阈值比较 → 判断是否出错
```

具体分成三步：

### 第一步：CST 频域仿真

在 CST 里建好机箱和电路板的三维模型。机箱是 PEC 金属材质的，约 200 × 140 × 86 mm，前面板有五个长条形的通风孔缝。电路板是 160 × 100 mm 的 FR4 基板，上面有六类典型的数字功能模块——GPIO 输入、SPI 通信总线、I2C 开漏总线、复位/看门狗、使能/执行机构驱动、以及总线保护。电路板上一共设置了 16 个观测端口，每个端口对应一个芯片引脚的位置。

用一个叫"频域求解器"的工具算出机箱外面那个激励源到电路板上每一个引脚之间的传递关系。这个传递关系叫 S 参数——你可以把它理解成"外部干扰到每个引脚的通道增益，按频率分解"。

为什么用频域而不用时域？因为模型比较复杂（机箱、孔缝、走线、焊盘、16 个观测点），CST 的时域求解器在网格划分阶段就会耗尽电脑内存（需要约 38 亿个网格单元，而一台普通工作站只能处理几千万）。频域四面体求解器对复杂几何更友好，同样的模型在三种不同的激励位置下都成功跑通了。

### 第二步：FFT 卷积求时域波形

S 参数是频域的（告诉你每个频率分量能通过多少），但我们想知道的是引脚上的电压随时间怎么变。这中间需要一次数学转换——FFT 卷积。

把题目给定的双指数雷电波形（一个在 3.15 微秒内从零迅速爬升到 624 kA 峰值、再在 20 微秒内缓慢衰减的电流脉冲）和 CST 算出来的 S 参数在频域相乘，再反变换回时域，就得到了每个引脚上的电压波形 V(t)。

这一步是在 Python 里用 numpy 完成的。从数学上讲，它和在 CST 里直接跑时域求解是等价的——因为分析的系统是线性的、不随时间变化的（LTI 系统）。

### 第三步：逻辑判据

拿到电压波形之后还不能直接说"这个引脚会出错"。不同类型的引脚对电压的敏感方向不同：

- I2C 总线的数据线和时钟线平时靠上拉电阻维持在高电平，只有被外部干扰拉低了才算出错
- SPI 的时钟和数据线平时是低电平，只有被抬高了才算出错
- 复位引脚平时是高电平，被拉低了并且持续足够长时间才会触发系统重启
- 普通 GPIO 输入和驱动输出引脚需要分别根据它们的工作模式判断

按照每个引脚的正确逻辑方向，分别计算它在错误方向上的电压峰值、风险比（峰值电压除以阈值电压）和越阈持续时间（电压超过阈值的那段时间有多长）。

## 核心结论

在 624 kA 峰值雷电流的强激励下：

- **I2C 总线的数据线（I2C_SDA）是唯一出错的引脚**：电压被拉到 -4.30 V，而逻辑阈值只有 ±2.31 V。越阈持续了 5.67 微秒，风险比 1.86。这意味着在雷击脉冲的上升和衰减过程中，这条数据线有足够长的时间被 I2C 控制器误读为"被主动拉低了"，从而触发一次错误的总线通信。
- **SPI 的数据输出线（SPI_MOSI）很接近但还没出错**：电压 2.13 V，风险比 0.924，安全余量只有 0.18 V。
- **其余 14 个引脚都安全**，尤其是左侧壁和上盖方向的全部引脚，电压比阈值低好几个数量级。
- **机箱的孔缝位置是关键**：前面板开孔侧是唯一的耦合入口，完整金属壁对雷电脉冲的屏蔽效果极好。

## 项目文件结构

```
cst_codex_project/
│
├── config/                          # 模型参数
│   └── pycubed_digital_modules.json # 电路板尺寸、材料、激励参数
│
├── cst_projects/
│   ├── active/                      # ★ 核心 CST 工程（报告里用的就是这四个）
│   │   ├── digital_enclosure_front_vent.cst
│   │   ├── digital_enclosure_left_side.cst
│   │   ├── digital_enclosure_top_side.cst
│   │   └── digital_enclosure_front_vent_line_source.cst
│   │
│   ├── supplementary/               # 补充模型
│   │   ├── digital_enclosure_plane_wave/  # 平面波激励
│   │   ├── digital_submodules/            # 六个子模块的独立模型
│   │   └── design_studio/                 # Design Studio 防护框架
│   │
│   ├── failed/                      # 尝试过但没成功的（留作记录）
│   │   ├── td_transient/            # 时域求解（网格太大，38 亿单元）
│   │   ├── td_lowfreq/              # 低频时域（内存不足）
│   │   └── plane_wave_critical_field/  # 平面波扩展（矩阵分解内存不足）
│   │
│   ├── legacy/                      # 早期迭代的模型
│   └── backups/                     # 备份
│
├── scripts/                         # Python 脚本
│   ├── convolve_digital_enclosure_lightning.py  # ★ FFT 卷积 → 时域波形
│   ├── visualize_lightning_logic_effects.py     # ★ 逻辑判据可视化
│   ├── visualize_digital_enclosure_report.py    # ★ 报告图表
│   ├── run_enclosure_digital_board_field_sweep.py  # 频域求解 + 导出
│   ├── build_pycubed_digital_modules.py         # 构建 PCB 几何
│   ├── build_enclosure.py                       # 构建机箱几何
│   ├── build_front_vent_line_source_fd.py       # 构建线源模型
│   ├── simulate_protection_measures.py          # TVS/RC 防护分析
│   ├── export_front_vent_s17p.py                # 导出 Touchstone
│   ├── hybrid_td_fd_synthesis.py                # 混合时域+频域合成
│   ├── digital_emc_utils.py                     # 公共工具函数
│   └── archive/                                 # 已归档的 29 个历史脚本
│
├── results/
│   ├── digital_enclosure_field_sweep/  # ★ 主数据目录
│   │   ├── *_S*_17_*.csv              # S 参数曲线（48 条）
│   │   ├── lightning_waveforms/       # 时域卷积波形
│   │   ├── line_source_lightning_waveforms/  # 线源卷积波形
│   │   └── source_position_coupling_summary.csv  # 总表
│   │
│   ├── design_studio/                 # Touchstone 文件
│   │   └── enclosure_17port.s17p      # 17 端口 S 参数矩阵
│   │
│   ├── protection/                    # 防护分析
│   └── failed/                        # 失败尝试的数据
│
├── reports/
│   ├── 核心报告.md                    # ★ 提交给老师的完整报告
│   ├── simulation_log.md              # 操作日志
│   ├── figures/                       # 所有图片
│   └── archive/                       # 过程报告（15 个）
│
├── docs/                              # 参考资料和设计文档
│   ├── technical_approach_rationale.md  # 技术路线备忘
│   ├── report_requirements.md           # 报告撰写规范
│   ├── hybrid_td_fd_plan.md             # 混合方案设计
│   ├── goal_prompt_*.md                 # Codex 提示词
│   ├── midterm_report_text.txt          # 中期报告
│   └── references/                      # PyCubed 参考资料
│
└── PROJECT_STRUCTURE.md               # 工程地图
```

## 从零开始跑通这个项目

如果你想把整个流程在自己的电脑上跑一遍，按照下面的步骤来。每一步都有具体的命令，不需要提前知道任何东西。

### 准备：你需要安装什么

**必须装的：**

1. **CST Studio Suite 2024**（安装在 `D:\Program Files (x86)\CST Studio Suite 2024`）。这是电磁仿真软件，本项目的三维模型和 S 参数数据都由它产生。
2. **Python 3.10**（64 位）。项目自带了一个虚拟环境 `.venv`，里面已经配好了需要的库。如果你的 Python 路径不同，激活虚拟环境后再运行脚本就行。

**如何验证环境 OK：**

打开命令提示符（cmd）或 PowerShell，输入：

```
D:\ADProjects\cst_codex_project\.venv\Scripts\python.exe --version
```

应该显示 `Python 3.10.x`。再输入：

```
D:\ADProjects\cst_codex_project\.venv\Scripts\python.exe -c "import cst.interface; print('ok')"
```

应该显示 `ok`。如果这一步报错，说明 CST 的 Python 接口没配好，检查 CST 是否安装完整。

### 运行整个流程（三步）

本项目的数据处理流程是：**CST 频域求解（已完成）→ Python FFT 卷积 → Python 可视化 → 生成图表**。第一步的 CST 求解结果已经保存在 `cst_projects/active/` 目录里了，你不需要重新跑 CST。直接从第二步开始。

---

#### 第一步：生成时域波形

打开命令提示符，输入：

```
D:\ADProjects\cst_codex_project\.venv\Scripts\python.exe D:\ADProjects\cst_codex_project\scripts\convolve_digital_enclosure_lightning.py
```

**这行命令做了什么：** 读取 CST 已经算好的 S 参数文件（在 `results/digital_enclosure_field_sweep/` 目录下，每个文件叫 `*_S*_17_*.csv`），和配置文件里定义的双指数雷电波形做 FFT 卷积，算出 16 个 PCB 端口上的电压随时间的变化曲线。

**运行后你会看到：** 屏幕上打印 `Wrote lightning convolution summary:` 后面跟着一个文件路径。同时在以下位置生成了新文件：

- `results/digital_enclosure_field_sweep/lightning_time_domain_summary.csv` — 所有 16 个端口的电压峰值、风险比、越阈时间汇总表
- `results/digital_enclosure_field_sweep/lightning_waveforms/` — 每个端口的完整 V(t) 波形 CSV

**需要多久：** 几秒到十几秒。

---

#### 第二步：生成逻辑判据图表

```
D:\ADProjects\cst_codex_project\.venv\Scripts\python.exe D:\ADProjects\cst_codex_project\scripts\visualize_lightning_logic_effects.py
```

**这行命令做了什么：** 读取上一步生成的时域波形，按照每个端口的逻辑方向（active-low 看负向拉低、active-high 看正向抬高）重新计算风险，生成两组 SVG 图。

**运行后你会看到：** `Wrote lightning logic visualizations`。

**生成的文件：**

- `reports/figures/digital_enclosure_field_sweep/lightning_logic_threshold_waveforms.svg` — 最危险的 4 个端口的错误方向电压波形和逻辑阈值对比
- `reports/figures/digital_enclosure_field_sweep/lightning_logic_risk_ratio.svg` — 16 个端口的风险比排序条形图

---

#### 第三步：生成报告图表

```
D:\ADProjects\cst_codex_project\.venv\Scripts\python.exe D:\ADProjects\cst_codex_project\scripts\visualize_digital_enclosure_report.py
```

**这行命令做了什么：** 综合频域 S 参数和时域卷积结果，生成模块级波形图、方向性响应对比图、风险矩阵等图表。

**运行后你会看到：** 屏幕上依次打印 `Wrote` 开头的文件路径。

**生成的文件（在 `reports/figures/digital_enclosure_field_sweep/` 下）：**

- `module_lightning_waveforms.svg` — 六个模块的端口时域波形，标注了逻辑阈值
- `directional_response_comparison.svg` — 正负向峰值对比（橙色=正向，蓝色=负向）
- `risk_summary_matrix.svg` — 风险汇总矩阵
- `s_parameter_overlay.svg` — 关键端口的 S 参数频域叠加对比

---

### 完事：查看报告

打开 `reports/核心报告.md`，这是一份完整的 Markdown 格式报告，包含问题分析、方法论证、全部仿真结果和结论。可以用 VS Code、Typora 或任何 Markdown 阅读器打开。

如果你用 VS Code，按 `Ctrl+Shift+V` 可以预览渲染后的效果（带图片和表格）。

---

### 如果想修改参数

所有的仿真参数都在一个文件里：`config/pycubed_digital_modules.json`。

打开它，你会看到这些关键参数：

```json
"lightning": {
    "front_factor": 1.04,
    "peak_current_a": 600000.0,
    "alpha_decay": 50000.0,
    "beta_rise": 1000000.0
}
```

- `peak_current_a`：雷电流峰值（单位安培），当前是 600000（即 624 kA）。改成别的值之后再从"第一步"重新跑，端口电压会等比例变化
- `alpha_decay` 和 `beta_rise`：控制波形的衰减和上升速度，值越大越快

**改完参数后不需要重跑 CST。** 只需要重新执行上面的第一步到第三步。因为 CST 求解的是 S 参数（传递函数），和激励波形无关。换波形只影响卷积这一步。

**模型尺寸和材料参数**也在同一个 JSON 文件的前半部分。但如果你改了机箱尺寸、PCB 尺寸或孔缝参数，那就需要重新跑 CST 频域求解——那部分需要在 CST 软件里操作，不在这个 Python 流程里。

### 已知限制

- **频域仿真最低只到 1 MHz**：雷电的大部分能量在更低的频率（kHz 级）。1 MHz 以下做了"准静态近似"——在这个频率下，机箱尺寸（200 mm）远小于波长（300 m），电磁波在机箱内部几乎同时变化，低频段的传递函数近似为常数。误差量级在十万分之一，有量化计算支撑。
- **激励源模型不全**：主模型用的是小偶极子天线，不是完整的雷电通道。线源圆柱通道模型已经补充了，平面波模型做了一部分但还没有覆盖所有方向。
- **TVS 管等非线性器件未验证**：当前分析框架假设系统是线性的（LTI），TVS 管的钳位等非线性效果需要在 Design Studio 电路仿真器里另行验证。

### 遇到问题怎么办

| 现象 | 可能原因 | 解决办法 |
|---|---|---|
| `import cst.interface` 报错 | CST Python 接口未安装 | 检查 CST 2024 安装路径下 `Library/Python/repo/simple` 是否存在 |
| `ModuleNotFoundError: numpy` | 虚拟环境缺库 | 运行 `\.venv\Scripts\python.exe -m pip install numpy scipy` |
| 卷积脚本跑完但波形全是零 | S 参数 CSV 文件缺失 | 检查 `results/digital_enclosure_field_sweep/` 下是否有 `*_S*_17_*.csv` 文件 |
| 生成的 SVG 图片打不开 | 文件路径被移动了 | SVG 是纯文本，用记事本打开看看是否有报错信息 |

