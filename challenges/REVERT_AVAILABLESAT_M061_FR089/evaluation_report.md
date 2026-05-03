# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-03 21:50:54  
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
| Simulated Peak | **13.3184** m³/s |
| Peak Relative Error | **27.46%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -9.3413 | Unsatisfactory |
| **R²** | 0.5999 | Linear correlation |
| **RMSE** | 6.6550 m³/s | Average error magnitude |
| **PBIAS** | -132.48% | Overestimation |
| **RSR** | 3.2158 | Standardized RMSE |
| **PeakError** | 27.46% | Peak relative error |
| **VolumeError** | 132.48% | Total volume relative error |
| **TimeToPeakError** | 59.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (-9.3413)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-132.48%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (27.46%)**: Fair peak simulation.
- **VolumeError (132.48%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

