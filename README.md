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

## 怎么复现核心流程

如果你有一台装了 CST Studio Suite 2024 的 Windows 电脑：

1. 确认 Python 环境是 `\.venv\Scripts\python.exe`（Python 3.10）
2. 打开 `cst_projects/active/digital_enclosure_front_vent.cst`，确认频域求解已经完成
3. 运行 `python scripts/convolve_digital_enclosure_lightning.py` → 生成时域波形 CSV
4. 运行 `python scripts/visualize_lightning_logic_effects.py` → 生成逻辑判据图
5. 运行 `python scripts/visualize_digital_enclosure_report.py` → 生成报告图表
6. 打开 `reports/核心报告.md` 看完整分析

如果要换一种雷电波形（比如改用 Heidler 模型），只需要改 `config/pycubed_digital_modules.json` 里的波形参数，重新跑步骤 3-5。不需要重跑 CST——这是频域方法的一个重要优势。

## 已知限制

- **频域仿真最低只到 1 MHz**：雷电的大部分能量在更低的频率（kHz 级）。1 MHz 以下做了"准静态近似"——在这个频率下，机箱尺寸（200 mm）远小于波长（300 m），电磁波在机箱内部几乎同时变化，低频段的传递函数近似为常数。误差量级在十万分之一，有量化计算支撑。
- **激励源模型不全**：主模型用的是小偶极子天线，不是完整的雷电通道。线源圆柱通道模型已经补充了，平面波模型做了一部分但还没有覆盖所有方向。
- **TVS 管等非线性器件未验证**：当前分析框架假设系统是线性的（LTI），TVS 管的钳位等非线性效果需要在 Design Studio 电路仿真器里另行验证。
