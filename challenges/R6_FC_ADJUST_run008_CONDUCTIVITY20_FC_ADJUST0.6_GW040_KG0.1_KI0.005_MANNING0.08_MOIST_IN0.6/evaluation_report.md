# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 00:33:50  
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
| Simulated Peak | **24.9938** m³/s |
| Peak Relative Error | **139.20%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -84.4515 | Unsatisfactory |
| **R²** | 0.3452 | Linear correlation |
| **RMSE** | 19.1301 m³/s | Average error magnitude |
| **PBIAS** | -387.56% | Overestimation |
| **RSR** | 9.2440 | Standardized RMSE |
| **PeakError** | 139.20% | Peak relative error |
| **VolumeError** | 387.56% | Total volume relative error |
| **TimeToPeakError** | 65.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (-84.4515)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-387.56%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (139.20%)**: Poor peak simulation.
- **VolumeError (387.56%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_008/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_008/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

