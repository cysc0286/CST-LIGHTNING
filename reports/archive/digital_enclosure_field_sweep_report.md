# 数字整板机箱闭环 CST 数据附录

生成时间：2026-05-21 19:15:55

本文件只作为数据附录使用。正式分析、结论和局限性以 `reports/digital_system_submodule_emc_report.md` 为准，避免两份报告重复叙述或给出不一致结论。

## 数据范围

- 汇总 CSV：`results/digital_enclosure_field_sweep/source_position_coupling_summary.csv`
- 增强 CSV：`results/digital_enclosure_field_sweep/source_position_coupling_summary_enriched.csv`
- 单端口曲线：`results/digital_enclosure_field_sweep/*_S*_17_*.csv`
- 旧端口 13 数据：已移入 `results/digital_enclosure_field_sweep/legacy_source_port_13_superseded/`，当前共有 36 个 CSV，仅作历史追溯。
- 图像目录：`reports/figures/digital_enclosure_field_sweep/`
- 时域卷积报告：`reports/digital_enclosure_lightning_time_domain_report.md`
- 平面波模型状态：`reports/digital_enclosure_plane_wave_status.md`

## 求解状态

- 已求解端口记录：48 条
- 外部源端口：17
- 当前频段峰值在上限 0.5 GHz 的记录：47 条

## 源位置摘要

| 源位置 | 最强端口 | max abs(S(i,17)) | 峰值频率/GHz | 越阈所需源幅度/V |
|---|---|---:|---:|---:|
| front_vent | ACTUATOR_OUT | 1.64e-06 | 0.5 | 1.41e+06 |
| left_side | SPI_CS | 1.15e-09 | 0.5 | 2.01e+09 |
| top_side | I2C_SCL | 4.4e-10 | 0.5 | 5.25e+09 |

## 最强端口摘要

| 排名 | 源位置 | 端口 | max abs(S) | 1 MHz abs(S) | 雷电加权 abs(S) |
|---:|---|---|---:|---:|---:|
| 1 | front_vent | ACTUATOR_OUT | 1.64e-06 | 1.27e-08 | 2.62e-08 |
| 2 | front_vent | I2C_SDA | 7.66e-07 | 1.35e-08 | 2.36e-08 |
| 3 | front_vent | I2C_SCL | 6.63e-07 | 3.34e-09 | 1.2e-08 |
| 4 | front_vent | SPI_MISO | 5.45e-07 | 1.65e-09 | 8.85e-09 |
| 5 | front_vent | SPI_SCK | 5.05e-07 | 2.19e-09 | 8.4e-09 |
| 6 | front_vent | SPI_MOSI | 4.03e-07 | 6.83e-09 | 9.73e-09 |
| 7 | front_vent | SPI_CS | 3.84e-07 | 6.64e-10 | 5.77e-09 |
| 8 | front_vent | ENABLE_LATCH_IN | 1.3e-07 | 5.9e-09 | 7.02e-09 |
| 9 | front_vent | BUS_PROTECTED_1 | 3.99e-08 | 1.49e-09 | 1.77e-09 |
| 10 | front_vent | BUS_PROTECTED_2 | 3.86e-08 | 2.45e-09 | 2.67e-09 |
| 11 | front_vent | POWER_3V3_BUS | 1.01e-08 | 3.82e-11 | 1.14e-10 |
| 12 | front_vent | RESET_IN | 6.66e-09 | 3.77e-10 | 4.42e-10 |

## 附图

![机箱级耦合热图](figures/digital_enclosure_field_sweep/enclosure_coupling_heatmap.svg)

![源位置最大耦合对比](figures/digital_enclosure_field_sweep/source_position_max_coupling.svg)

![敏感端口排序](figures/digital_enclosure_field_sweep/strongest_ports_rank.svg)

![双指数端口源卷积峰值排序](figures/digital_enclosure_field_sweep/lightning_time_domain_peak_rank.svg)
