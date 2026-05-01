# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:38:16  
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
| Simulated Peak | **21.5623** m³/s |
| Peak Relative Error | **106.36%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -7.4683 | Unsatisfactory |
| **R²** | 0.0014 | Linear correlation |
| **RMSE** | 6.0222 m³/s | Average error magnitude |
| **PBIAS** | -76.10% | Overestimation |
| **RSR** | 2.9100 | Standardized RMSE |
| **PeakError** | 106.36% | Peak relative error |
| **VolumeError** | 76.10% | Total volume relative error |
| **TimeToPeakError** | -56.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-7.4683)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-76.10%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (106.36%)**: Poor peak simulation.
- **VolumeError (76.10%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.80_FC0.6/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.80_FC0.6/evaluation_report.md`

