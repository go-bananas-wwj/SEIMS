# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:19:34  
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
| Simulated Peak | **10.8057** m³/s |
| Peak Relative Error | **3.41%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -4.3708 | Unsatisfactory |
| **R²** | 0.6133 | Linear correlation |
| **RMSE** | 4.7960 m³/s | Average error magnitude |
| **PBIAS** | -92.62% | Overestimation |
| **RSR** | 2.3175 | Standardized RMSE |
| **PeakError** | 3.41% | Peak relative error |
| **VolumeError** | 92.62% | Total volume relative error |
| **TimeToPeakError** | 82.83 h | Peak timing difference |

## 3. Interpretation

- **NSE (-4.3708)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-92.62%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (3.41%)**: Good peak simulation.
- **VolumeError (92.62%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_004/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_004/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

