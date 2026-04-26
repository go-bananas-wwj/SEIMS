# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:19:32  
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
| Simulated Peak | **9.9519** m³/s |
| Peak Relative Error | **-4.76%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -3.0432 | Unsatisfactory |
| **R²** | 0.4501 | Linear correlation |
| **RMSE** | 4.1612 m³/s | Average error magnitude |
| **PBIAS** | -77.72% | Overestimation |
| **RSR** | 2.0108 | Standardized RMSE |
| **PeakError** | -4.76% | Peak relative error |
| **VolumeError** | 77.72% | Total volume relative error |
| **TimeToPeakError** | 89.67 h | Peak timing difference |

## 3. Interpretation

- **NSE (-3.0432)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-77.72%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-4.76%)**: Good peak simulation.
- **VolumeError (77.72%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_003/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_003/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

