# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:19:11  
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
| Simulated Peak | **10.6064** m³/s |
| Peak Relative Error | **1.51%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -2.1670 | Unsatisfactory |
| **R²** | 0.2276 | Linear correlation |
| **RMSE** | 3.6828 m³/s | Average error magnitude |
| **PBIAS** | -65.07% | Overestimation |
| **RSR** | 1.7796 | Standardized RMSE |
| **PeakError** | 1.51% | Peak relative error |
| **VolumeError** | 65.07% | Total volume relative error |
| **TimeToPeakError** | 70.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (-2.1670)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-65.07%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (1.51%)**: Good peak simulation.
- **VolumeError (65.07%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

