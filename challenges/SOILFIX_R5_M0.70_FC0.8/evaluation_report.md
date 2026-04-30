# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:38:04  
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
| Simulated Peak | **11.8572** m³/s |
| Peak Relative Error | **13.48%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.5329 | Unsatisfactory |
| **R²** | 0.0464 | Linear correlation |
| **RMSE** | 2.5622 m³/s | Average error magnitude |
| **PBIAS** | -9.56% | Overestimation |
| **RSR** | 1.2381 | Standardized RMSE |
| **PeakError** | 13.48% | Peak relative error |
| **VolumeError** | 9.56% | Total volume relative error |
| **TimeToPeakError** | 6.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.5329)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-9.56%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (13.48%)**: Good peak simulation.
- **VolumeError (9.56%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.70_FC0.8/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.70_FC0.8/evaluation_report.md`

