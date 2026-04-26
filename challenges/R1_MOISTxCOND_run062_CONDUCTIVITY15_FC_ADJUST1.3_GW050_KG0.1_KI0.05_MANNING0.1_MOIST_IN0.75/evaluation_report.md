# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:21:01  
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
| Simulated Peak | **16.5292** m³/s |
| Peak Relative Error | **58.19%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -20.2653 | Unsatisfactory |
| **R²** | 0.4700 | Linear correlation |
| **RMSE** | 9.5432 m³/s | Average error magnitude |
| **PBIAS** | -191.56% | Overestimation |
| **RSR** | 4.6114 | Standardized RMSE |
| **PeakError** | 58.19% | Peak relative error |
| **VolumeError** | 191.56% | Total volume relative error |
| **TimeToPeakError** | 70.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (-20.2653)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-191.56%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (58.19%)**: Poor peak simulation.
- **VolumeError (191.56%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_014/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_014/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

