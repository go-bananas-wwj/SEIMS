# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 00:32:26  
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
| Simulated Peak | **22.4263** m³/s |
| Peak Relative Error | **114.63%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -54.8648 | Unsatisfactory |
| **R²** | 0.4705 | Linear correlation |
| **RMSE** | 15.4678 m³/s | Average error magnitude |
| **PBIAS** | -312.84% | Overestimation |
| **RSR** | 7.4743 | Standardized RMSE |
| **PeakError** | 114.63% | Peak relative error |
| **VolumeError** | 312.84% | Total volume relative error |
| **TimeToPeakError** | 5.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-54.8648)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-312.84%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (114.63%)**: Poor peak simulation.
- **VolumeError (312.84%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_001/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_001/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

