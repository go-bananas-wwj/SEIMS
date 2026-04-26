# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:20:37  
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
| Simulated Peak | **31.5577** m³/s |
| Peak Relative Error | **202.02%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -7.5888 | Unsatisfactory |
| **R²** | 0.2365 | Linear correlation |
| **RMSE** | 6.0649 m³/s | Average error magnitude |
| **PBIAS** | -112.90% | Overestimation |
| **RSR** | 2.9307 | Standardized RMSE |
| **PeakError** | 202.02% | Peak relative error |
| **VolumeError** | 112.90% | Total volume relative error |
| **TimeToPeakError** | 67.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (-7.5888)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-112.90%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (202.02%)**: Poor peak simulation.
- **VolumeError (112.90%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_009/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_009/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

