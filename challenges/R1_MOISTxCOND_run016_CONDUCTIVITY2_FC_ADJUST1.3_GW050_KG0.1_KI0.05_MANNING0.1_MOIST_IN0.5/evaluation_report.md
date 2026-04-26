# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:04:53  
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
| Simulated Peak | **57.6092** m³/s |
| Peak Relative Error | **451.34%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -9.4755 | Unsatisfactory |
| **R²** | 0.3019 | Linear correlation |
| **RMSE** | 6.6980 m³/s | Average error magnitude |
| **PBIAS** | 13.55% | Underestimation |
| **RSR** | 3.2366 | Standardized RMSE |
| **PeakError** | 451.34% | Peak relative error |
| **VolumeError** | -13.55% | Total volume relative error |
| **TimeToPeakError** | 66.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-9.4755)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (13.55%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (451.34%)**: Poor peak simulation.
- **VolumeError (-13.55%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

