# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 00:23:36  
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
| Simulated Peak | **4.6713** m³/s |
| Peak Relative Error | **-55.29%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.0296 | Unsatisfactory |
| **R²** | 0.3774 | Linear correlation |
| **RMSE** | 2.0386 m³/s | Average error magnitude |
| **PBIAS** | 17.13% | Underestimation |
| **RSR** | 0.9851 | Standardized RMSE |
| **PeakError** | -55.29% | Peak relative error |
| **VolumeError** | -17.13% | Total volume relative error |
| **TimeToPeakError** | 66.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.0296)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (17.13%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-55.29%)**: Poor peak simulation.
- **VolumeError (-17.13%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

