# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:27:33  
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
| Simulated Peak | **17.1484** m³/s |
| Peak Relative Error | **64.12%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -4.6623 | Unsatisfactory |
| **R²** | 0.0182 | Linear correlation |
| **RMSE** | 4.9244 m³/s | Average error magnitude |
| **PBIAS** | -54.07% | Overestimation |
| **RSR** | 2.3796 | Standardized RMSE |
| **PeakError** | 64.12% | Peak relative error |
| **VolumeError** | 54.07% | Total volume relative error |
| **TimeToPeakError** | -56.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-4.6623)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-54.07%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (64.12%)**: Poor peak simulation.
- **VolumeError (54.07%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R4_K30_M6/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R4_K30_M6/evaluation_report.md`

