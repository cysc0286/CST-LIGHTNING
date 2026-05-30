# 数字整板闭环 S 参数与双指数雷电脉冲卷积报告

生成时间：2026-05-29 16:51:15

## 方法边界

本文件解决的是此前悬空的一个环节：不再只看 `max|S|`，而是把中期报告中的双指数雷电流波形转换为端口 17 的时间波形，再与闭环 CST 提取的 `S(i,17)` 做频域卷积，得到 PCB 端口的时域响应。

源端口换算采用明确公式 `V_source(t)=I_lightning(t)×400 ohm`。其中双指数电流已经修正为真实峰值 `3.12e+04 A`，修正后的前因子为 `3.85e+04 A`。因此源端口电压峰值为 `1.25e+07 V`。

这是一种端口源强激励工况，不等价于真实雷击通道或平面波照射的绝对场强。它的价值是：在同一个已求解的机箱闭环模型里，给出各数字端口对中期报告波形的时域响应，而不是只给高频 `max|S|`。

## 主要结论

该端口源上界工况下仍未出现逻辑越阈。 本轮最大风险比为 `0.000821`。

![双指数端口源卷积峰值排序](figures/digital_enclosure_field_sweep/lightning_time_domain_peak_rank.svg)

## 峰值排序

| 排名 | 源位置 | 端口 | 错误方向 | 错误方向峰值/V | 响应绝对峰值/V | 阈值余量/V | 风险比 | 越阈持续时间/us |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | front_vent_line_source | I2C_SDA | negative | 0.0019 | 0.0019 | 2.31 | 0.000821 | 0 |
| 2 | front_vent_line_source | I2C_SCL | negative | 0.000586 | 0.000586 | 2.31 | 0.000254 | 0 |
| 3 | front_vent_line_source | SPI_CS | negative | 0.000525 | 0.000525 | 2.31 | 0.000227 | 0 |
| 4 | front_vent_line_source | SPI_MOSI | positive | 0.000337 | 0.000337 | 2.31 | 0.000146 | 0 |
| 5 | front_vent_line_source | SPI_SCK | positive | 0.000272 | 0.000272 | 2.31 | 0.000118 | 0 |
| 6 | front_vent_line_source | SPI_MISO | positive | 9.75e-05 | 0.000183 | 2.31 | 4.22e-05 | 0 |
| 7 | front_vent_line_source | POWER_3V3_BUS | absolute | 7.9e-06 | 7.9e-06 | 0.3 | 2.63e-05 | 0 |
| 8 | front_vent_line_source | RESET_IN | negative | 5.06e-05 | 5.06e-05 | 2.31 | 2.19e-05 | 0 |
| 9 | front_vent_line_source | ACTUATOR_OUT | positive | 4.52e-05 | 0.00193 | 2.31 | 1.95e-05 | 0 |
| 10 | front_vent_line_source | BUS_PROTECTED_2 | positive | 1.94e-05 | 0.00025 | 2.31 | 8.39e-06 | 0 |
| 11 | front_vent_line_source | BUS_PROTECTED_1 | positive | 1.93e-05 | 0.000173 | 2.31 | 8.35e-06 | 0 |
| 12 | front_vent_line_source | BUS_RAW_1 | positive | 1.38e-05 | 4.54e-05 | 2.31 | 5.99e-06 | 0 |

## 低频外推限制

CST 曲线最低频点为 1 MHz，而双指数雷电脉冲的大量能量低于 1 MHz。脚本对 1 MHz 以下的传递函数采用 1 MHz 结果保持不变的外推方式。这比直接使用高频 `max|S|` 更接近时域分析，但仍然不是 DC 到 MHz 全频段已求解结果。若要进一步提高可信度，需要把闭环 CST 求解下限继续降低，或改用时域场源直接求解。

## 输出文件

- 汇总 CSV：`results/digital_enclosure_field_sweep/lightning_time_domain_summary.csv`
- 端口波形 CSV：`results/digital_enclosure_field_sweep/lightning_waveforms/`
- 图：`reports/figures/digital_enclosure_field_sweep/lightning_time_domain_peak_rank.svg`
