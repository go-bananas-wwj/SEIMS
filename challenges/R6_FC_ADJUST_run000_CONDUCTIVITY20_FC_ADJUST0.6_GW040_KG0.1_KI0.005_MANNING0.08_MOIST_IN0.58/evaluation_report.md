# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 00:32:48  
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
| **NSE** | -82.8990 | Unsatisfactory |
| **R²** | 0.5066 | Linear correlation |
| **RMSE** | 18.9556 m³/s | Average error magnitude |
| **PBIAS** | -384.29% | Overestimation |
| **RSR** | 9.1596 | Standardized RMSE |
| **PeakError** | 139.20% | Peak relative error |
| **VolumeError** | 384.29% | Total volume relative error |
| **TimeToPeakError** | 65.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (-82.8990)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-384.29%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (139.20%)**: Poor peak simulation.
- **VolumeError (384.29%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

