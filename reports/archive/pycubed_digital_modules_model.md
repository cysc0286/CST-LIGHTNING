# PyCubed 参考数字模块 PCB 建模说明

本工程基于 PyCubed 主板原理图中出现的 GPIO、SPI、I2C、RESET/watchdog、enable/actuator、bus protection 结构，抽象成一块可供电磁耦合分析的数字模块 PCB。

生成的 CST 工程：

- `cst_projects/pycubed_digital_modules.cst`
- `cst_projects/pycubed_digital_modules_history.vba`

## CST 模型视图

![PyCubed-inspired digital modules PCB](figures/pycubed_digital_modules_model_view.png)

## 六个模块

| 模块 | 对应 PyCubed 参考 | 本模型中的观察重点 |
|---|---|---|
| GPIO 输入 | Payload connector / GPIO_0..GPIO_5 | TTL/CMOS 输入阈值差异、误翻转 |
| SPI 总线 | MOSI/MISO/SCK/CS, FLASH/SD/RF chip select | 片选线、时钟线、数据线毛刺 |
| I2C 总线 | SDA/SCL, IMU/PWR I2C branches | 开漏总线受扰、上拉线耦合 |
| Reset/Watchdog | RESET, RESETN, WDI/WDO, PFI/PFO | 误复位、复位脉冲持续时间 |
| Enable/Actuator | ENAB_RF, ENAB_GPS, ENAB_BURN1/2 | 错误使能、输出驱动误动作 |
| Bus Protection | I2C/SPI bus protection sheet | 串联电阻、TVS、隔离器件前后对比 |

## 建模边界

这是几何与端口准备模型，尚未跑场求解。端口已经预留，后续可把该 PCB 放入已有机箱场环境，比较不同外部源位置对各数字模块的耦合强度。
