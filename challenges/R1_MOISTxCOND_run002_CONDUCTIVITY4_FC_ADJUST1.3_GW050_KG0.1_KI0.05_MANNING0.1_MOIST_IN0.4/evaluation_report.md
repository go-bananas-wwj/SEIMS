# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 22:58:26  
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
| Simulated Peak | **3.1869** m³/s |
| Peak Relative Error | **-69.50%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -2.0930 | Unsatisfactory |
| **R²** | 0.1551 | Linear correlation |
| **RMSE** | 3.6395 m³/s | Average error magnitude |
| **PBIAS** | 62.97% | Underestimation |
| **RSR** | 1.7587 | Standardized RMSE |
| **PeakError** | -69.50% | Peak relative error |
| **VolumeError** | -62.97% | Total volume relative error |
| **TimeToPeakError** | 72.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (-2.0930)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (62.97%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-69.50%)**: Poor peak simulation.
- **VolumeError (-62.97%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

