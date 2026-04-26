# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:12:16  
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
| Simulated Peak | **6.1007** m³/s |
| Peak Relative Error | **-41.61%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2530 | Unsatisfactory |
| **R²** | 0.5369 | Linear correlation |
| **RMSE** | 1.7886 m³/s | Average error magnitude |
| **PBIAS** | -6.54% | Overestimation |
| **RSR** | 0.8643 | Standardized RMSE |
| **PeakError** | -41.61% | Peak relative error |
| **VolumeError** | 6.54% | Total volume relative error |
| **TimeToPeakError** | 68.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2530)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-6.54%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-41.61%)**: Fair peak simulation.
- **VolumeError (6.54%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_006/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_006/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

