# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:06:07  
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
| Simulated Peak | **57.7888** m³/s |
| Peak Relative Error | **453.06%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -9.4254 | Unsatisfactory |
| **R²** | 0.3011 | Linear correlation |
| **RMSE** | 6.6820 m³/s | Average error magnitude |
| **PBIAS** | 10.46% | Underestimation |
| **RSR** | 3.2288 | Standardized RMSE |
| **PeakError** | 453.06% | Peak relative error |
| **VolumeError** | -10.46% | Total volume relative error |
| **TimeToPeakError** | 66.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-9.4254)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (10.46%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (453.06%)**: Poor peak simulation.
- **VolumeError (-10.46%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_008/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_008/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

