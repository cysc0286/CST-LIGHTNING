# Design Studio 瞬态交叉验证尝试记录

生成时间：2026-06-03 16:02:43

## 目的

本次尝试用于检查 `S(i,17)` 频域传递函数经 Python FFT 卷积得到的雷电脉冲端口波形，是否可以由 CST Design Studio 的瞬态电路求解独立复现。该验证面向第四问方法可信度，同时为第五问 TVS/RC 防护电路测试建立场-路联合入口。

## 已确认输入

- Touchstone 文件：`D:\ADProjects\cst_codex_project\results\design_studio\enclosure_17port.s17p`
- Touchstone 端口数：17
- Touchstone 选项行：`# GHz S RI R 50`
- Touchstone 频点行数：1001
- 双指数激励表：`D:\ADProjects\cst_codex_project\results\design_studio\transient_validation\double_exponential_624kA_400ohm_source.csv`
- 激励采样：5001 点，步长 `1e-08` s，终止时间 `5e-05` s
- 源电流峰值：`624000.0` A
- 等效源电压峰值：`249600000.0` V，按 `V(t)=400 ohm * I(t)` 得到

## 建议基准拓扑

Design Studio 中的最小基准电路为：双指数电压源或表格源经 400 ohm 源阻抗接入 Touchstone S 参数块 Port 17；Port 1..16 侧先采用与 S 参数参考端接一致的线性终端，并在关键端口放置电压探针。该拓扑不加入 TVS 或 RC，用于先验证无防护基准波形。

| 优先端口 | 名称 | 原因 |
|---:|---|---|
| 5 | I2C_SDA | 唯一越阈端口，用于检查负向拉低结论 |
| 13 | SPI_MOSI | 接近阈值端口，用于检查高风险非越阈结论 |
| 4 | SPI_SCK | 典型时钟端口，用于检查普通正向尖峰响应 |

## 本轮自动化尝试结果

- Design Studio 工程外壳状态：已创建
- 工程路径：`D:\ADProjects\cst_codex_project\cst_projects\design_studio\front_vent_transient_validation.cst`
- CST 自动化错误：`new(options=['--m']): TimeoutError: Could not connect to DE with PID: 20800`
- 原理图自动放置与瞬态求解状态：未完成。本轮 API 探测显示 DS 工程对象可以创建，且 schematic 对象暴露 `Block`、`ExternalPort`、`CircuitProbe`、`RunAndWait` 等入口；但对元件对象进行进一步自省时 CST 远程调用超时，因此没有继续盲目放置原理图元件。

## 当前结论

本轮已经完成瞬态交叉验证的输入准备，但尚未获得 Design Studio 导出的 `V(t)` 波形。因此，报告中不能声称 FFT 卷积结果已经由 Design Studio 瞬态仿真验证一致。当前可写入报告的准确表述是：17 端口 Touchstone 块、双指数源表和 Design Studio 工程外壳已准备好；下一步需要在 CST Design Studio GUI 或更明确的 DS 宏语法下完成 S 参数块、源、端接和探针的连接并运行瞬态求解。

## 后续成功判据

获得 Design Studio 波形后，应与 Python FFT 卷积波形比较峰值相对误差、峰值时刻偏差和 Pearson 相关系数。若关键端口峰值误差小于 10%，相关系数大于 0.95，且 I2C_SDA 越阈结论一致，则可作为第四问方法交叉验证证据，并可进一步在同一电路中加入 TVS/RC 进入第五问。
