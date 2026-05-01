# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:28:20  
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
| Simulated Peak | **13.4974** m³/s |
| Peak Relative Error | **29.18%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -3.0590 | Unsatisfactory |
| **R²** | 0.1861 | Linear correlation |
| **RMSE** | 4.1693 m³/s | Average error magnitude |
| **PBIAS** | -70.96% | Overestimation |
| **RSR** | 2.0147 | Standardized RMSE |
| **PeakError** | 29.18% | Peak relative error |
| **VolumeError** | 70.96% | Total volume relative error |
| **TimeToPeakError** | 66.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (-3.0590)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-70.96%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (29.18%)**: Fair peak simulation.
- **VolumeError (70.96%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R4_K10_M6/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R4_K10_M6/evaluation_report.md`

