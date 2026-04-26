# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 00:33:45  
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
| Simulated Peak | **24.6707** m³/s |
| Peak Relative Error | **136.11%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -68.6431 | Unsatisfactory |
| **R²** | 0.4302 | Linear correlation |
| **RMSE** | 17.2702 m³/s | Average error magnitude |
| **PBIAS** | -349.19% | Overestimation |
| **RSR** | 8.3452 | Standardized RMSE |
| **PeakError** | 136.11% | Peak relative error |
| **VolumeError** | 349.19% | Total volume relative error |
| **TimeToPeakError** | 4.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (-68.6431)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-349.19%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (136.11%)**: Poor peak simulation.
- **VolumeError (349.19%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_009/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_009/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

