# front_vent面源0.5GHz补充结果

本次补充重新建立并求解了front方向平面波模型。模型采用1V/m入射平面波，入射方向为机箱正面法向，电场沿z方向极化；PCB上保留16个数字端口位置的Ez探针，频率范围为0.001到0.5GHz。为了降低内存压力，本次0.5GHz版本不设置场监视器，只导出探针频域曲线。

CST工程为`cst_projects\plane_wave_critical_field\digital_enclosure_plane_wave_front_normal_z_pol_feasibility05_16probe_nomonitor.cst`。求解已经完成，16个探针均可从CST结果树读取复数Ez(f)。新导出的CSV位于`results\plane_wave_front_0p5`，频域对比图为`reports\figures\digital_enclosure_plane_wave\three_source_front_frequency_ranking.svg`。

面源max|Ez|排序前六个端口为：SPI_MISO, ACTUATOR_OUT, I2C_SCL, SPI_MOSI, I2C_SDA, SPI_SCK。从三源对比看，点源、线源和面源的绝对量纲不同，不能直接比较数值大小；但三者的敏感区域仍集中在执行机构输出、I2C/SPI通信线和3V3电源母线附近。当前交叉出现的重点端口包括：ACTUATOR_OUT, I2C_SDA, I2C_SCL, SPI_MISO, SPI_MOSI, SPI_SCK, POWER_3V3_BUS。

需要注意，平面波没有端口17，因此它不能直接产生S(i,17)，也不能严格接入第四问的复数S参数卷积管线。本次补充的作用是频域交叉验证：当激励从点源、线源换成面源后，敏感端口是否仍落在同一批数字链路上。答案是基本一致的。

本次结果也修正了此前报告中“面源仅0.05GHz”的状态：旧fallback数据确实只有0.05GHz，但新的无监视器模型已经完成0.5GHz、16探针求解。尚未完成的是0.5GHz场监视器图片和严格的面源时域端口电压换算。