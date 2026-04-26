# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 17:23:26  
**Basin**: Andrews Forest (30m resolution)  
**Mode**: STORM (timestep = 300s)  
**Period**: 2015-02-01 ~ 2015-02-16  
**Outlet Station ID**: 1  
**Aligned Data Points**: 3324

---

## 1. Peak Flow

| Item | Value |
|---|---|
| Observed Peak | **10.4489** m³/s |
| Simulated Peak | **5.6574** m³/s |
| Peak Relative Error | **-45.86%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.1558 | Unsatisfactory |
| **R²** | 0.3212 | Linear correlation |
| **RMSE** | 1.9014 m³/s | Average error magnitude |
| **PBIAS** | -4.50% | Overestimation |
| **RSR** | 0.9188 | Standardized RMSE |
| **PeakError** | -45.86% | Peak relative error |
| **VolumeError** | 4.50% | Total volume relative error |
| **TimeToPeakError** | 65.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.1558)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-4.50%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-45.86%)**: Fair peak simulation.
- **VolumeError (4.50%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/第6次挑战_C6_Moist0.6_KI0.2/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/第6次挑战_C6_Moist0.6_KI0.2/evaluation_report.md`

