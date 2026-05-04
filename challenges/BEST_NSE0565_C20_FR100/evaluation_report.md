# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-05 03:04:51  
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
| Simulated Peak | **8.0477** m³/s |
| Peak Relative Error | **-22.98%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.5648 | Good |
| **R²** | 0.5905 | Linear correlation |
| **RMSE** | 1.3652 m³/s | Average error magnitude |
| **PBIAS** | -0.64% | Overestimation |
| **RSR** | 0.6597 | Standardized RMSE |
| **PeakError** | -22.98% | Peak relative error |
| **VolumeError** | 0.64% | Total volume relative error |
| **TimeToPeakError** | 62.83 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.5648)**: Good. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-0.64%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-22.98%)**: Fair peak simulation.
- **VolumeError (0.64%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-FINE_C20_FR1.00--/hydrograph_comparison.png`
- This report: `data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-FINE_C20_FR1.00--/evaluation_report.md`

