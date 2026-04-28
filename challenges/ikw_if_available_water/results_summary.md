# IKW_IF availableWater 修改测试结果汇总

## 基准配置
- MACROPORE_FACTOR = 0
- OL_SPEED_FACTOR = 1
- ANISOTROPY = 15
- CONDUCTIVITY = 50
- MOIST_IN = 0.61

## 测试结果

| 配置 | NSE | PBIAS | PeakError | TTP Error | VolumeError |
|------|-----|-------|-----------|-----------|-------------|
| 基准 (MACROPORE=0, SPEED=1) | 0.3543 | -4.08% | -39.47% | 68.33h | 4.08% |
| MACROPORE=10 (effectiveFC×0.833) | 0.2314 | -11.17% | -38.22% | 68.25h | 11.17% |
| MACROPORE=10 (macropore分离, 0.2×FC) | 0.2314 | -11.17% | -38.22% | 68.25h | 11.17% |
| OL_SPEED_FACTOR=5 | 待测 | 待测 | 待测 | 待测 | 待测 |

## 结论
- 单纯降低 effectiveFC 16.7% 无法改善 TTP（68.25h vs 68.33h）
- 将 macropore 流从 availableWater 限制中分离也无法改善 TTP
- TTP 瓶颈可能不在壤中流（IKW_IF），而在坡面汇流（IKW_OL）或时间步长
