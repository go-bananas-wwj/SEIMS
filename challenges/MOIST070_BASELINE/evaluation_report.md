# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 00:31:00  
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
| Simulated Peak | **12.8010** m³/s |
| Peak Relative Error | **22.51%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -5.1443 | Unsatisfactory |
| **R²** | 0.2027 | Linear correlation |
| **RMSE** | 5.1297 m³/s | Average error magnitude |
| **PBIAS** | -94.32% | Overestimation |
| **RSR** | 2.4788 | Standardized RMSE |
| **PeakError** | 22.51% | Peak relative error |
| **VolumeError** | 94.32% | Total volume relative error |
| **TimeToPeakError** | -2.17 h | Peak timing difference |

## 3. Interpretation

- **NSE (-5.1443)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-94.32%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (22.51%)**: Fair peak simulation.
- **VolumeError (94.32%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

