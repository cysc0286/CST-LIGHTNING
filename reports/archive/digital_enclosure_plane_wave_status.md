# 数字整板机箱平面波模型状态说明

生成时间：2026-05-21 18:56

## 已完成

已新增脚本 `scripts/build_digital_enclosure_plane_wave_probe_model.py`，用于生成与中期报告“面源/平面波”方向一致的闭环机箱模型。该脚本使用 CST `PlaneWave` 对象，不再把外部源写成端口 17 小偶极子。

已生成三组全端口 VBA history：

| 工况 | history 文件 | 入射方向 | 电场极化 |
|---|---|---|---|
| 前面板开孔侧 | `cst_projects/digital_enclosure_plane_wave/digital_enclosure_plane_wave_front_normal_z_pol_history.vba` | 从前面板外侧垂直入射 | z 向 |
| 左侧完整壁 | `cst_projects/digital_enclosure_plane_wave/digital_enclosure_plane_wave_left_normal_z_pol_history.vba` | 从左侧壁外侧入射 | z 向 |
| 上盖方向 | `cst_projects/digital_enclosure_plane_wave/digital_enclosure_plane_wave_top_normal_x_pol_history.vba` | 从上盖外侧入射 | x 向 |

## 成功跑通的降规模工况

全规模前面板平面波模型第一次尝试运行 15 分钟未返回，未生成可读 `.cst` 结果。随后降低求解规模并修正探针命名顺序后，已成功跑通前面板平面波工况：

- 工程：`cst_projects/digital_enclosure_plane_wave/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- 入射：前面板开孔侧垂直入射，z 向极化
- 频段：0.001-0.05 GHz
- 探针：前 8 个数字端口位置的 Ez 分量
- 简化：跳过被动 PCB 面端口，只保留探针观测
- 导出结果：`results/digital_enclosure_plane_wave/front_normal_z_pol_probe_summary.csv`
- 报告：`reports/digital_enclosure_plane_wave_probe_report.md`

## 当前结论边界

降规模平面波结果说明外部平面波能够通过前面板孔缝在 SPI/I2C 区域形成更强的局部 Ez 响应，方向上支持“通信线和开漏总线更敏感”的判断。

但它还不能替代完整 16 端口、0.5 GHz、含被动端口加载的全规模平面波结论。当前最终定量判断仍应以已经完整跑通的离散源闭环 S 参数和双指数时域卷积为主。
