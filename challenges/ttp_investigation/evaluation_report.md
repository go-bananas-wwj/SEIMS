# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-28 12:53:04  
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
| Simulated Peak | **6.3244** m³/s |
| Peak Relative Error | **-39.47%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3543 | Unsatisfactory |
| **R²** | 0.4968 | Linear correlation |
| **RMSE** | 1.6629 m³/s | Average error magnitude |
| **PBIAS** | -4.08% | Overestimation |
| **RSR** | 0.8036 | Standardized RMSE |
| **PeakError** | -39.47% | Peak relative error |
| **VolumeError** | 4.08% | Total volume relative error |
| **TimeToPeakError** | 68.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3543)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-4.08%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-39.47%)**: Fair peak simulation.
- **VolumeError (4.08%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

