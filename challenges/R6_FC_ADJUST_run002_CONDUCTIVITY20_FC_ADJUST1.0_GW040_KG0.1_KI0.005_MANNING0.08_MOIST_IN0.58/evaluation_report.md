# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 00:34:09  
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
| Simulated Peak | **13.8391** m³/s |
| Peak Relative Error | **32.45%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -10.4921 | Unsatisfactory |
| **R²** | 0.6028 | Linear correlation |
| **RMSE** | 7.0155 m³/s | Average error magnitude |
| **PBIAS** | -140.04% | Overestimation |
| **RSR** | 3.3900 | Standardized RMSE |
| **PeakError** | 32.45% | Peak relative error |
| **VolumeError** | 140.04% | Total volume relative error |
| **TimeToPeakError** | 78.92 h | Peak timing difference |

## 3. Interpretation

- **NSE (-10.4921)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-140.04%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (32.45%)**: Fair peak simulation.
- **VolumeError (140.04%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

