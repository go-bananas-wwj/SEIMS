# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:39:04  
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
| Simulated Peak | **8.3344** m³/s |
| Peak Relative Error | **-20.24%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.0428 | Unsatisfactory |
| **R²** | 0.1724 | Linear correlation |
| **RMSE** | 2.0247 m³/s | Average error magnitude |
| **PBIAS** | -15.05% | Overestimation |
| **RSR** | 0.9784 | Standardized RMSE |
| **PeakError** | -20.24% | Peak relative error |
| **VolumeError** | 15.05% | Total volume relative error |
| **TimeToPeakError** | 6.67 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.0428)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-15.05%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-20.24%)**: Fair peak simulation.
- **VolumeError (15.05%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.65_FC1.2/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.65_FC1.2/evaluation_report.md`

