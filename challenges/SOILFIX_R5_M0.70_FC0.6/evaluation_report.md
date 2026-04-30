# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:38:17  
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
| Simulated Peak | **19.8875** m³/s |
| Peak Relative Error | **90.33%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -6.0111 | Unsatisfactory |
| **R²** | 0.0019 | Linear correlation |
| **RMSE** | 5.4796 m³/s | Average error magnitude |
| **PBIAS** | -65.86% | Overestimation |
| **RSR** | 2.6478 | Standardized RMSE |
| **PeakError** | 90.33% | Peak relative error |
| **VolumeError** | 65.86% | Total volume relative error |
| **TimeToPeakError** | -56.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-6.0111)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-65.86%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (90.33%)**: Poor peak simulation.
- **VolumeError (65.86%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.70_FC0.6/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.70_FC0.6/evaluation_report.md`

