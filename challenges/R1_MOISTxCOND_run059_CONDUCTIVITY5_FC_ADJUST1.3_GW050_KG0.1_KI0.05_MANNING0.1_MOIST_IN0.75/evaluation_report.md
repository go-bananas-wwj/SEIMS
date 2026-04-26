# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:20:51  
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
| Simulated Peak | **14.1590** m³/s |
| Peak Relative Error | **35.51%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -12.5714 | Unsatisfactory |
| **R²** | 0.3900 | Linear correlation |
| **RMSE** | 7.6238 m³/s | Average error magnitude |
| **PBIAS** | -151.53% | Overestimation |
| **RSR** | 3.6839 | Standardized RMSE |
| **PeakError** | 35.51% | Peak relative error |
| **VolumeError** | 151.53% | Total volume relative error |
| **TimeToPeakError** | 90.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (-12.5714)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-151.53%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (35.51%)**: Fair peak simulation.
- **VolumeError (151.53%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_011/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_011/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

