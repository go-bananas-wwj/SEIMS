# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 22:45:27  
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
| Simulated Peak | **7.1765** m³/s |
| Peak Relative Error | **-31.32%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.1879 | Unsatisfactory |
| **R²** | 0.6265 | Linear correlation |
| **RMSE** | 2.2555 m³/s | Average error magnitude |
| **PBIAS** | -29.61% | Overestimation |
| **RSR** | 1.0899 | Standardized RMSE |
| **PeakError** | -31.32% | Peak relative error |
| **VolumeError** | 29.61% | Total volume relative error |
| **TimeToPeakError** | 66.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.1879)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-29.61%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-31.32%)**: Fair peak simulation.
- **VolumeError (29.61%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_003/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_003/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

