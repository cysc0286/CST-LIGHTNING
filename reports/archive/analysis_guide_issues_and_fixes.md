# 数字子模块 EMC 仿真结果分析指南：问题定位与改进建议

本文档逐条指出当前仿真结果和报告中的问题，每条附带：问题描述 → 具体证据（文件:行号）→ 影响 → 改进建议。

---

## 一、方法标注与实现不一致（核心问题）

### 问题 1：refine 脚本中"方法B"实际上是三种方法的混合，但标注不清晰

**证据**：[scripts/refine_digital_emc_analysis.py](scripts/refine_digital_emc_analysis.py) 的 `simulate()` 函数（L261–L392）：

| 节点 | 实际计算方式 | 代码位置 | 是否用了 CST S 参数 |
|---|---|---|---|
| GPIO TTL/CMOS | CST FFT 卷积 | L274–L283 | 是 |
| SPI CS/SCK/MOSI/MISO | `factor × coupling_gain × trace_length` | L286–L292 | **否** — 带 `fallback_coupling_gain` 标签 |
| I2C SDA/SCL 主总线 | `factor × coupling_gain × trace_length` + RC 低通 | L327–L331 | **否** |
| I2C SCL 串扰 | CST FFT 卷积 + RC 低通 | L303–L326 | 是 |
| RESET_N 滤波后 | `factor × coupling_gain × trace_length` + RC 低通 | L347–L351 | **否** |
| RESET 输出链路 CST | CST FFT 卷积 + RC 低通 | L335–L346 | 是 |
| Enable CMD/CLK | CST FFT 卷积（有 transfer 时），否则 fallback | L354–L369 | **条件使用** |
| Bus Protection RAW | `factor × coupling_gain × trace_length` | L383–L386 | **否** |
| Bus Protection PROTECTED | RAW 经 TVS 分压模型 | L384–L389 | **否** |
| Bus Protection 保护后 CST | CST FFT 卷积 | L372–L382 | 是 |

**影响**：
- 报告和 CSV 中 SPI 的 CS/SCK/MOSI/MISO 四线翻转实际上用的是 fallback 线路参数模型（等效于方法A），不是 CST S 参数
- I2C SDA/SCL、RESET_N、Bus Protection PROTECTED 的翻转判定同样不依赖 CST
- 真正用到 CST FFT 卷积的节点（GPIO、I2C SCL 串扰、RESET 输出链、Enable CMD/CLK、Bus Protection 保护后CST）全部判定为**不翻转**（峰值 nV~μV 级别）
- 读者看到的"方法B 4 模块越阈"实际是混合方法的结果，不是统一的"CST S 参数传递函数模型"

**改进建议**：

**方案 A（推荐——如实反映混合方法）**：
1. 在 `refine_digital_emc_analysis.py` 的 `make_row()` 调用中，为 SPI、I2C SDA/SCL、RESET_N、Bus Protection RAW/PROTECTED 的 method 字段使用更精确的描述。当前 SPI 标记为 `"独立线路配置参数"` 是诚实的，但 I2C 主总线的 `"R×C低通 tau=..."` 和 RESET_N 的 `"R×C低通 tau=..."` 没有表明其峰值来源仍然是 `fallback_coupling_gain × trace_length`。建议改为：
   - SPI: `"等效线路参数（coupling_gain × trace × factor）"` — 已有此标注，保持不变
   - I2C SDA/SCL: `"等效线路参数 + R×C低通 tau=0.658us"` — 需要修改 L331 的 method 参数
   - RESET_N: `"等效线路参数 + R×C低通 tau=2.400us"` — 需要修改 L351 的 method 参数
   - Bus Protection RAW: `"等效线路参数"` — 需要修改 L388 的 method 参数
   - Bus Protection PROTECTED: `"等效线路参数 + TVS动态电阻模型（R_dyn=1.5Ω, R_s=47Ω）"` — 需要修改 L389 的 method 参数

2. 在报告中新增一个小节，用表格直接列出"哪些节点用了 CST S 参数、哪些用了 fallback 参数"，透明化这一点。当前报告 2.5 节讨论了方法A 和方法B 的物理区别，但没有交代方法B 内部的混合实现。

**方案 B（如要真正统一为 CST）**：
- 需要为 SPI、I2C、RESET、Bus Protection 都建立"外部场 → 走线"的端口模型（当前 CST 工程只有端口到端口的 S 参数，没有入射场到端口的耦合）
- 这需要机箱+PCB 联合场求解（报告中步骤 4 的待完成项），短期内不可行

---

### 问题 2：CST FFT 卷积结果太小（nV~μV），在逻辑判读中失去区分力

**证据**：[results/digital_submodules/refined_digital_logic_risk_summary.csv](results/digital_submodules/refined_digital_logic_risk_summary.csv)：
- GPIO TTL: `peak_noise_v = 9.08e-9 V`（行2）
- Enable CMD: `peak_noise_v = 3.51e-7 V`（行13）
- Bus Protection 保护后 CST: `peak_noise_v = 2.08e-6 V`（行15）

**原因分析**：
1. CST S 参数在 0.001–0.5 GHz 频段测量（[config/pycubed_digital_modules.json](config/pycubed_digital_modules.json) L17–L19），`freq_min_ghz=0.001`
2. 双指数雷电流的频谱集中在 DC~80 kHz（α=50000 s⁻¹ 对应截止频率约 8 kHz）
3. FFT 卷积本质上是频域相乘：雷电频谱 × S 参数传递函数 → 两者在频域几乎没有重叠
4. 再加上 S 参数的幅值本身就很小（10⁻⁶ 到 10⁻⁵），最终卷积结果就是 nV~μV 量级

**物理意义**：CST 告诉我们"端口到端口的板级传输路径不会把雷电干扰传到观测节点"——这在物理上是对的（雷电能量在 kHz，PCB 端口传输响应在 MHz-GHz），但它没有回答"外部场直接照射走线会产生多少耦合"。

**影响**：方法B 中 CST 部分实际上只有"排除"功能（排除端口到端口串扰路径），没有"定位"功能（定位真正的风险路径）。真正的风险评估仍然依赖 fallback 等效线路参数。

**改进建议**：
1. 在报告的方法B 章节明确说明：CST S 参数 FFT 卷积的结果量化的是"板级端口到端口传输"这一特定路径，不是"外部场照射走线"的耦合
2. 将 CST FFT 结果的作用重新定位为"验证板级串扰路径的安全裕度"，而非"主要风险判据"
3. 给 `front_vent_peak_v` 补充一个灵敏度范围估计（如 1–100 V），让读者了解这个假设值变化时结论的稳定程度

---

### 问题 3：SPI 的 refined CSV 中 MISO 数据来自 MOSI 代理，config 中已注明但报告未提

**证据**：[config/digital_emc_analysis.json](config/digital_emc_analysis.json) L93–L101：
```json
"MISO 数据线": {
  "note": "Current CST geometry has no separate MISO port, so this is a bounded proxy until geometry is extended."
}
```
同时 MISO 的 `input_port` 和 `observed_port` 都指向端口 3（与 MOSI 相同）。

**影响**：SPI MISO 的翻转结论（risk_ratio=1.87）实际上是从 MOSI 数据推导的，不是独立测量。

**改进建议**：
1. 在报告 SPI 模块的结果表格中加脚注标注 MISO 为代理值
2. 如后续需要独立 MISO 数据，需在 `spi_bus.cst` 中增加独立的 MISO 走线端口并重新求解

---

## 二、报告中的过时/不合理数据

### 问题 4：RESET S 参数峰值频率描述与实际数据不一致

**证据**：
- 报告 2.4 节："RESET 链路峰值最低（19 MHz）"
- [results/digital_submodules/refined_cst_sparameter_summary.csv](results/digital_submodules/refined_cst_sparameter_summary.csv) 行9：RESET 输出链路 `freq_at_max_mhz = 500.0`

**原因**：19 MHz 是面端口重跑之前的旧数据。2026-05-20 所有六个模块已用 `DiscreteFacePort + Second + 0.5 GHz` 重跑完毕（[simulation_log.md](reports/simulation_log.md) L389–L397），RESET 的实际峰值变为 500 MHz（频段上限）。

**影响**：读者看到的 19 MHz 峰值频率分析不适用于当前数据集。而且 RESET 峰值恰好落在频段上限（500 MHz），这说明真正的谐振峰可能高于 500 MHz，当前频段只捕捉到了上升沿。

**改进建议**：
1. 将报告 2.4 节中关于 RESET 19 MHz 的描述更新为 500 MHz，并注明"峰值位于频段上限，实际谐振频率可能更高"
2. 同样检查报告中所有提及"19 MHz"、"70–90 MHz"等频率描述是否与当前数据一致
3. 考虑是否将 CST 频域求解的上限从 0.5 GHz 扩展到 1–2 GHz，以捕获完整的 RESET 和电源母线谐振

---

### 问题 5：方法B 修正后的板级汇总表仍使用方法A 数据

**证据**：
- [results/digital_submodules/board_level_digital_risk_summary.csv](results/digital_submodules/board_level_digital_risk_summary.csv) 行2：`affected_module_count = 6, max_peak_noise_v = 6.512`
- 这是方法A `simulate_all()` 的输出（`build_and_analyze_digital_submodules.py` L753）
- 方法B 修正后的结论是 4 个模块越阈，但板级汇总 CSV 没有被 `refine_digital_emc_analysis.py` 更新

**影响**：读者看板级汇总表时得到的是方法A 的 6 模块结论，与方法B 修正后的 4 模块结论矛盾。

**改进建议**：
在 `refine_digital_emc_analysis.py` 的 `main()` 或 `write_report()` 中增加生成修正后的 `board_level_digital_risk_summary.csv` 的逻辑。具体做法：从 `rows`（已包含方法B 混合结果）按 `source_case` 分组，统计 `logic_flip=1` 的模块和最大 `risk_ratio`，覆盖写入同名 CSV。

---

### 问题 6：report 中方法A 的板级汇总表缺少 GPIO 和 Enable 在方法B 中"被排除"的说明

**证据**：报告 L342–L346 的方法A 板级汇总表显示前面板开孔侧下 6 个模块全部越阈，包含 GPIO 和 Enable。但方法B 中 GPIO（CST FFT 卷积）和 Enable（CST FFT 卷积）的节点全部判定为不翻转。

**影响**：读者可能困惑——方法A 说 GPIO 4.34V 越阈，方法B 变成了 9.08×10⁻⁹ V 不越阈。这到底是"修正"还是"矛盾"？

**改进建议**：
在报告 2.4 节的修正后结果表格下方，增加一段专门解释 GPIO 和 Enable 被"排除"的原因：
- GPIO 和 Enable 的方法B 结果来自 CST S 参数 FFT 卷积（端口到端口路径），不是来自 fallback 线路参数
- 端口到端口路径的耦合极小（S₂₁ ≈ 10⁻⁶），但这不意味着外部场直接照射走线时也安全
- 报告 2.5 节已经开始讨论这个问题，但应在此处提前给读者一个简短提示

---

## 三、配置与代码层面的小问题

### 问题 7：SPI fallback coupling_gain 在多线共用时不均一

**证据**：[config/digital_emc_analysis.json](config/digital_emc_analysis.json) L67–L102：
- SPI 各线有不同的 `trace_length_mm`（CS=82, SCK=78, MOSI=74, MISO=72），但没有独立的 `fallback_coupling_gain`
- 所有 SPI 线共用 `spi["fallback_coupling_gain"] = 0.06`（L69），只有 CLK 线在 Enable 中有一个特例 `"fallback_coupling_gain": 0.058`
- 实际布线中，片选、时钟、数据的走线方向和相邻关系不同，耦合增益可能不同

**改进建议**：
不需要立即改——当前做法在缺少 CST 独立数据时是合理的近似。但应在报告参数敏感性表中增加一条说明：SPI 各线的 `fallback_coupling_gain` 目前统一取值 0.06，各线差异仅通过 `trace_length_mm` 体现。后续如果有 CST 独立端口数据或测量数据，可以为各线分别标定。

---

### 问题 8：enable_actuator 模块中 CMD 和 CLK 的 CST 端口映射不受益于 face-port 结果

**证据**：[config/digital_emc_analysis.json](config/digital_emc_analysis.json) L131–L150：
- CMD: `input_port=2, observed_port=3`
- CLK: `input_port=1, observed_port=3`

两个端口对都以端口 3（驱动栅极）为公共观测端。面端口重跑后，S 参数幅值为 1.80×10⁻⁶（CMD）和 1.69×10⁻⁶（CLK）。这意味着即使从不同激励端口注入，到达栅极的耦合都非常小。

**影响**：Enable 的 CST 结果全部"安全"是物理合理的（经过器件封装和长路径衰减），但当前 Enable 的 flip 判定（方法A 的 6.51V）与 CST 的微伏级结果之间的巨大鸿沟没有在报告中给出定量解释。

**改进建议**：
在 2.4 节的 Enable 修正讨论（L443–L444 已有文字）中补充量化数据：CMD 的 CST S₂₁=1.80×10⁻⁶，乘以 6V=10.8μV，远低于 CMOS VIH=2.31V。这个数字可以帮助读者理解为什么 CST 路径下 Enable 不翻转。

---

## 四、改进优先级排序

| 优先级 | 问题编号 | 改动范围 | 预计工作量 |
|---|---|---|---|
| P0 | 问题 1（方法标注不一致） | `refine_digital_emc_analysis.py` L327–L389 method 字符串修改 | 10 行代码 |
| P0 | 问题 5（板级汇总 CSV 未更新） | `refine_digital_emc_analysis.py` 新增板级汇总写入逻辑 | ~15 行代码 |
| P1 | 问题 4（RESET 峰值频率过时） | 报告 2.4 节文字更新 | 纯文字修改 |
| P1 | 问题 6（GPIO/Enable 被"排除"需要解释） | 报告 2.4 节增加过渡段落 | 纯文字修改 |
| P2 | 问题 2（CST FFT 结果太小） | 报告 2.4/2.5 节补充解释 + `front_vent_peak_v` 灵敏度范围 | 纯文字修改 |
| P2 | 问题 3（MISO 代理标注） | 报告 SPI 结果表格加脚注 | 纯文字修改 |
| P3 | 问题 7（SPI fallback coupling_gain） | 如需则修改 config | 视需要 |
| P3 | 问题 8（Enable CST 量化数据） | 报告 2.4 节 Enable 段落补充数字 | 纯文字修改 |

---

## 五、report 中具体需要修改的段落位置

以下给出报告 [digital_system_submodule_emc_report.md](reports/digital_system_submodule_emc_report.md) 中需要检查/修改的关键位置：

1. **L406–L414**（频域特性分析）：RESET 的 19 MHz 描述需更新
2. **L424–L437**（方法B 修正后结果）：需要解释为什么 SPI、I2C、RESET_N、Bus Protection 的翻转判定不是来自 CST FFT 卷积
3. **L438–L447**（四个关键修正）：修正二（SPI 四线独立判读）需要补充说明"独立判读使用的是 fallback 等效线路参数，并非 CST S 参数"
4. **L499–L522**（板级联合分析）：板级风险热图使用的是方法A 数据，需要在图注中说明
5. **L592–L601**（局限性）：需要补充"方法B 内部使用了混合方法"的说明
