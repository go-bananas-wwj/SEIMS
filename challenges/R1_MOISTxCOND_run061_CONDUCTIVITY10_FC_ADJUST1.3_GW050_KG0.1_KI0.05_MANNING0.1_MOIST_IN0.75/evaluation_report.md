# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:20:54  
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
| Simulated Peak | **16.0134** m³/s |
| Peak Relative Error | **53.25%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -18.7003 | Unsatisfactory |
| **R²** | 0.5530 | Linear correlation |
| **RMSE** | 9.1853 m³/s | Average error magnitude |
| **PBIAS** | -184.70% | Overestimation |
| **RSR** | 4.4385 | Standardized RMSE |
| **PeakError** | 53.25% | Peak relative error |
| **VolumeError** | 184.70% | Total volume relative error |
| **TimeToPeakError** | 75.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (-18.7003)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-184.70%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (53.25%)**: Poor peak simulation.
- **VolumeError (184.70%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_013/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_013/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

