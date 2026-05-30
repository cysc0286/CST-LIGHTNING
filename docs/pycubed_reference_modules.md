# PyCubed 参考资料提取与数字电路建模路线

## 已获取资料

GitHub 仓库克隆时连接被重置，因此本地没有完整仓库副本。已经成功下载并提取 PyCubed v05 主板原理图：

- `docs/references/pycubed/pycubed_mainboard_v05_schematic.pdf`
- `docs/references/pycubed/pycubed_mainboard_v05_schematic.txt`

资料来源：

- PyCubed Mainboard Overview: https://pycubed.org/Mainboard%20Overview%20cddd2b21f58940e991ad60450f1adae0.html
- PyCubed hardware repository: https://github.com/pycubed/hardware

PyCubed 官方说明中，主板是 PC/104 尺寸 CubeSat 主板，覆盖 C&DH、EPS、TT&C、数据采集与存储、载荷接口、故障安全部署机制等功能。这些结构很适合抽象成“航天/飞控机箱内数字控制电子学”的参考对象。

## 原理图中可直接参考的模块

从 v05 原理图文本中可以识别出以下页面和功能块：

| 原理图页 | 可参考内容 | 对本课题的意义 |
|---|---|---|
| Avionics | ATSAMD51 主控、RESET、watchdog、SPI/I2C、GPIO、IMU 中断 | 数字系统核心、输入线、复位线、状态线 |
| Connectors | Payload 接口、GPIO、SPI、RESET、RF/载荷接口 | 外部连接线是电磁干扰进入 PCB 的典型入口 |
| Power | 3.3 V、5 V、充电/电源监测、使能信号 | 电源扰动和逻辑阈值漂移 |
| Burn Wires | ENAB_BURN1、ENAB_BURN2、BURN_RELAY_A | 执行机构/负载驱动接口的参考，不涉及具体危险功能 |
| RF and GPS | RF 模块、GPS、TX/RX、CS、RESET | 通信接口、片选线、复位线受扰 |
| Bus Protection | I2C/SPI 隔离与保护、SCL/SDA/MOSI/MISO/SCK | 总线保护和故障隔离思路 |

## 特别适合拆解的信号

原理图中出现的这些网络名，对我们后续建模有参考价值：

| 信号类型 | PyCubed 中的例子 | 可抽象成的课程模型 |
|---|---|---|
| 复位线 | `RESET`, `RESETN`, `VBUS_RESET`, `RF1_RST`, `RF2_RST` | 复位输入受扰导致系统误复位 |
| GPIO/载荷接口 | `GPIO_0` 到 `GPIO_5`, `PA16`, `PA17`, `PB16`, `PB17` | 外部数字输入被雷电脉冲误判 |
| SPI 总线 | `MOSI`, `MISO`, `SCK`, `CS`, `FLASH_CS`, `SD_CS`, `RF1_CS`, `RF2_CS` | 数据线、时钟线、片选线受扰 |
| I2C 总线 | `SCL`, `SDA`, `SCL_IMU`, `SDA_IMU`, `SCL_PWR`, `SDA_PWR` | 开漏总线被脉冲拉低/拉高 |
| 中断/状态线 | `INT`, `INT1`, `INT2` | 短脉冲触发错误中断 |
| 使能线 | `ENAB_RF`, `ENAB_GPS`, `ENAB_BURN1`, `ENAB_BURN2`, `3V3_EN` | 错误使能导致模块误启动 |
| 电源监测 | `VBATT_SENSE`, `BATTERY`, `PFO`, `PFI`, `WDO`, `WDI` | 电源扰动导致监测/看门狗异常 |

## 最建议先做的三个小模块

### 模块 A：外部 GPIO 输入接口

对应 PyCubed：

- Payload connector。
- `GPIO_0` 到 `GPIO_5`。
- MCU 引脚如 `PA16`, `PA17`, `PB16`, `PB17`。

抽象电路：

```text
外部连接器输入线
→ 串联电阻 / 可选 RC
→ TTL 或 CMOS 输入缓冲器
→ MCU 输入节点
```

对比版本：

- TTL 普通输入。
- CMOS 普通输入。
- CMOS/TTL 施密特输入。
- 加 RC 滤波。
- 加 TVS 钳位。

观测结果：

- 输入节点是否越过逻辑阈值。
- 越过阈值持续时间。
- 输出是否误翻转。

为什么优先：

这是最基础、最容易解释的数字输入受扰问题，也最适合对比 TTL/CMOS。

### 模块 B：SPI 片选/时钟/数据线

对应 PyCubed：

- `MOSI`, `MISO`, `SCK`, `CS`。
- `FLASH_CS`, `SD_CS`, `RF1_CS`, `RF2_CS`。
- Bus Protection 页里的 SPI protection。

抽象电路：

```text
MCU SPI 主机
→ SCK/MOSI/CS 走线
→ 外设输入端
```

先从单根线做：

```text
CS 片选线
→ TTL/CMOS 输入
→ 外设片选有效判断
```

再扩展到：

```text
CS + SCK + MOSI 三线耦合
```

观测结果：

- CS 是否被错误拉低或拉高。
- SCK 是否出现额外毛刺。
- MOSI 是否跨越阈值。
- 错误 CS 与 SCK 同时出现时，是否可能造成错误写入。

为什么适合：

片选线是数字系统里非常典型的“错误使能”路径。它比普通 GPIO 更接近计算机/航电内部总线错误。

### 模块 C：复位/看门狗输入

对应 PyCubed：

- External Watch-Dog Timer。
- `RESET`, `RESETN`, `WDI`, `WDO`, `PFO`, `PFI`。

抽象电路：

```text
复位线 / 看门狗输出
→ RC 上拉/下拉
→ TTL/CMOS/施密特输入
→ 系统 RESET
```

观测结果：

- 雷电脉冲是否产生假复位。
- RESET 低电平持续时间是否超过器件判定时间。
- RC 滤波或施密特输入是否能抑制短脉冲。

为什么适合：

复位线受扰非常容易解释成“系统突然重启或失控”，和导弹/火箭/飞行计算机受电磁脉冲影响的背景吻合。

## 后续可耦合成的小型数字控制系统

基于 PyCubed 的结构，可以抽象出一个安全、非武器化的“航天载荷/执行机构控制接口”：

```text
外部命令输入 GPIO
→ TTL/CMOS 输入缓冲
→ 命令有效性匹配逻辑
→ D 触发器/状态寄存器
→ MOSFET 或继电器等效输出驱动
→ 负载
```

对应 PyCubed 元素：

| 抽象模块 | PyCubed 参考 |
|---|---|
| 命令输入 | Payload connector / GPIO |
| 通信/片选 | SPI CS, SCK, MOSI |
| 状态保持 | MCU/逻辑状态寄存，可用 D 触发器等效 |
| 复位与安全状态 | RESET/watchdog |
| 输出驱动 | Burn Wire / enable lines 的通用执行机构接口思想 |
| 电源影响 | Power sheet / bus protection |

## 推荐推进顺序

### 第 1 步：孤立 GPIO 输入

先做一根输入线：

```text
外部输入线 → TTL/CMOS 输入缓冲
```

比较：

- TTL vs CMOS。
- 普通输入 vs 施密特输入。
- 无保护 vs RC/TVS。

### 第 2 步：孤立片选线

做一个 `CS` 片选信号：

```text
CS 输入线 → TTL/CMOS 输入 → 外设 ENABLE
```

观察雷电脉冲是否造成错误片选。

### 第 3 步：复位线

做：

```text
RESET 输入线 → RC/上拉 → 施密特输入 → RESET_OUT
```

观察是否误复位。

### 第 4 步：二输入命令匹配

做：

```text
VALID = ENABLE AND CMD_A AND NOT CMD_B
```

这对应航电/计算机里的命令译码、片选、使能逻辑。

### 第 5 步：加入 D 触发器

做：

```text
VALID → D触发器 → RUN_STATE
```

观察短脉冲是否被锁存成持续错误状态。

### 第 6 步：加入输出驱动

做：

```text
RUN_STATE → MOSFET/继电器等效负载
```

观察是否出现误动作。

## 建议下一步实际建模对象

建议先建：

```text
pycubed_gpio_input_ttl_cmos
```

功能：

```text
一条外部 GPIO 走线
两个并排输入通道：
1. TTL 输入模型
2. CMOS 输入模型
```

两者放在同一个机箱和同一个外部源环境下，比较同一电磁干扰对两种输入结构的影响。

观测指标：

- 输入端峰值电压。
- 是否越过 TTL 阈值。
- 是否越过 CMOS 阈值。
- 输出误翻转宽度。
- 加施密特触发或 RC 滤波后是否改善。

这一步最符合“先孤立验证器件，再逐步耦合”的策略。
