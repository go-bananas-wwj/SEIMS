# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 14:35:40  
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
| Simulated Peak | **7.0253** m³/s |
| Peak Relative Error | **-32.77%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3913 | Unsatisfactory |
| **R²** | 0.4669 | Linear correlation |
| **RMSE** | 1.6146 m³/s | Average error magnitude |
| **PBIAS** | -7.57% | Overestimation |
| **RSR** | 0.7802 | Standardized RMSE |
| **PeakError** | -32.77% | Peak relative error |
| **VolumeError** | 7.57% | Total volume relative error |
| **TimeToPeakError** | -1.92 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3913)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-7.57%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-32.77%)**: Fair peak simulation.
- **VolumeError (7.57%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-KI0p015_FINE--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-KI0p015_FINE--/evaluation_report.md`

