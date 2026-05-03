# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 23:35:53  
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
| Simulated Peak | **7.6560** m³/s |
| Peak Relative Error | **-26.73%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3623 | Unsatisfactory |
| **R²** | 0.4306 | Linear correlation |
| **RMSE** | 1.6525 m³/s | Average error magnitude |
| **PBIAS** | -9.61% | Overestimation |
| **RSR** | 0.7985 | Standardized RMSE |
| **PeakError** | -26.73% | Peak relative error |
| **VolumeError** | 9.61% | Total volume relative error |
| **TimeToPeakError** | -2.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3623)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-9.61%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-26.73%)**: Fair peak simulation.
- **VolumeError (9.61%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-ANISO30--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-ANISO30--/evaluation_report.md`

