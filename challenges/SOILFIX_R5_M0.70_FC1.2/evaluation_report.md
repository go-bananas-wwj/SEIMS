# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:39:07  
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
| Simulated Peak | **9.5417** m³/s |
| Peak Relative Error | **-8.68%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.3034 | Unsatisfactory |
| **R²** | 0.0922 | Linear correlation |
| **RMSE** | 2.3626 m³/s | Average error magnitude |
| **PBIAS** | -23.60% | Overestimation |
| **RSR** | 1.1417 | Standardized RMSE |
| **PeakError** | -8.68% | Peak relative error |
| **VolumeError** | 23.60% | Total volume relative error |
| **TimeToPeakError** | 6.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.3034)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-23.60%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-8.68%)**: Good peak simulation.
- **VolumeError (23.60%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.70_FC1.2/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.70_FC1.2/evaluation_report.md`

