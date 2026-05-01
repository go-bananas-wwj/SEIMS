# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:28:22  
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
| Simulated Peak | **13.6310** m³/s |
| Peak Relative Error | **30.45%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -3.2739 | Unsatisfactory |
| **R²** | 0.1860 | Linear correlation |
| **RMSE** | 4.2783 m³/s | Average error magnitude |
| **PBIAS** | -73.30% | Overestimation |
| **RSR** | 2.0674 | Standardized RMSE |
| **PeakError** | 30.45% | Peak relative error |
| **VolumeError** | 73.30% | Total volume relative error |
| **TimeToPeakError** | 66.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (-3.2739)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-73.30%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (30.45%)**: Fair peak simulation.
- **VolumeError (73.30%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R4_K10_M12/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R4_K10_M12/evaluation_report.md`

