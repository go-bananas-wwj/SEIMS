# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:38:10  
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
| Simulated Peak | **7.8477** m³/s |
| Peak Relative Error | **-24.89%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3330 | Unsatisfactory |
| **R²** | 0.4048 | Linear correlation |
| **RMSE** | 1.6902 m³/s | Average error magnitude |
| **PBIAS** | 10.40% | Underestimation |
| **RSR** | 0.8167 | Standardized RMSE |
| **PeakError** | -24.89% | Peak relative error |
| **VolumeError** | -10.40% | Total volume relative error |
| **TimeToPeakError** | 67.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3330)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (10.40%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-24.89%)**: Fair peak simulation.
- **VolumeError (-10.40%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.65_FC1.0/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.65_FC1.0/evaluation_report.md`

