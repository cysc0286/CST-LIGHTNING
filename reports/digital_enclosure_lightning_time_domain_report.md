# 数字整板闭环 S 参数与双指数雷电脉冲卷积报告

生成时间：2026-06-05 00:06:44

## 方法边界

本文件解决的是此前悬空的一个环节：不再只看 `max|S|`，而是把中期报告中的双指数雷电流波形转换为端口 17 的时间波形，再与闭环 CST 提取的 `S(i,17)` 做频域卷积，得到 PCB 端口的时域响应。

源端口换算采用明确公式 `V_source(t)=I_lightning(t)×400 ohm`。其中双指数电流已经修正为真实峰值 `8.11e+05 A`，修正后的前因子为 `1e+06 A`。因此源端口电压峰值为 `3.24e+08 V`。

这是一种端口源强激励工况，不等价于真实雷击通道或平面波照射的绝对场强。它的价值是：在同一个已求解的机箱闭环模型里，给出各数字端口对中期报告波形的时域响应，而不是只给高频 `max|S|`。

## 主要结论

该端口源上界工况下存在超过阈值的端口，需要注意这不是自然雷电绝对结论，而是端口源换算工况。 本轮最大风险比为 `2.42`。

![双指数端口源卷积峰值排序](figures/digital_enclosure_field_sweep/lightning_time_domain_peak_rank.svg)

## 峰值排序

| 排名 | 源位置 | 端口 | 错误方向 | 错误方向峰值/V | 响应绝对峰值/V | 阈值余量/V | 风险比 | 越阈持续时间/us |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | front_vent | I2C_SDA | negative | 5.59 | 5.59 | 2.31 | 2.42 | 8.3 |
| 2 | front_vent | SPI_MOSI | positive | 2.77 | 2.77 | 2.31 | 1.2 | 2.99 |
| 3 | front_vent | SPI_SCK | positive | 0.734 | 0.734 | 2.31 | 0.318 | 0 |
| 4 | front_vent | SPI_MISO | positive | 0.584 | 0.584 | 2.31 | 0.253 | 0 |
| 5 | front_vent | SPI_CS | negative | 0.281 | 0.281 | 2.31 | 0.122 | 0 |
| 6 | front_vent | ACTUATOR_OUT | positive | 0.149 | 5.28 | 2.31 | 0.0644 | 0 |
| 7 | front_vent | RESET_IN | negative | 0.147 | 0.147 | 2.31 | 0.0635 | 0 |
| 8 | front_vent | POWER_3V3_BUS | absolute | 0.0142 | 0.0142 | 0.3 | 0.0472 | 0 |
| 9 | front_vent | BUS_PROTECTED_1 | positive | 0.0541 | 0.462 | 2.31 | 0.0234 | 0 |
| 10 | front_vent | BUS_RAW_1 | positive | 0.0371 | 0.126 | 2.31 | 0.0161 | 0 |
| 11 | front_vent | BUS_PROTECTED_2 | positive | 0.0292 | 0.783 | 2.31 | 0.0126 | 0 |
| 12 | front_vent | GPIO_CMOS_INPUT | positive | 0.0287 | 0.151 | 2.31 | 0.0124 | 0 |

## 低频外推限制

CST 曲线最低频点为 1 MHz，而双指数雷电脉冲的大量能量低于 1 MHz。脚本对 1 MHz 以下的传递函数采用 1 MHz 结果保持不变的外推方式。这比直接使用高频 `max|S|` 更接近时域分析，但仍然不是 DC 到 MHz 全频段已求解结果。若要进一步提高可信度，需要把闭环 CST 求解下限继续降低，或改用时域场源直接求解。

## 输出文件

- 汇总 CSV：`results/digital_enclosure_field_sweep/lightning_time_domain_summary.csv`
- 端口波形 CSV：`results/digital_enclosure_field_sweep/lightning_waveforms/`
- 图：`reports/figures/digital_enclosure_field_sweep/lightning_time_domain_peak_rank.svg`
