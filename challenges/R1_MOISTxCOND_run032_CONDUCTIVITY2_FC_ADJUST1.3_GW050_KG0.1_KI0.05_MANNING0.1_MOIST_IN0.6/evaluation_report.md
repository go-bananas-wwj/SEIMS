# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:11:49  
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
| Simulated Peak | **58.2024** m³/s |
| Peak Relative Error | **457.02%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -9.2708 | Unsatisfactory |
| **R²** | 0.2911 | Linear correlation |
| **RMSE** | 6.6322 m³/s | Average error magnitude |
| **PBIAS** | 1.79% | Underestimation |
| **RSR** | 3.2048 | Standardized RMSE |
| **PeakError** | 457.02% | Peak relative error |
| **VolumeError** | -1.79% | Total volume relative error |
| **TimeToPeakError** | 66.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-9.2708)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (1.79%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (457.02%)**: Poor peak simulation.
- **VolumeError (-1.79%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

