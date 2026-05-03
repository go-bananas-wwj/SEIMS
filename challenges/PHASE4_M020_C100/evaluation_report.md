# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 10:13:11  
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
| Simulated Peak | **8.5240** m³/s |
| Peak Relative Error | **-18.42%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.0656 | Unsatisfactory |
| **R²** | 0.3396 | Linear correlation |
| **RMSE** | 2.1362 m³/s | Average error magnitude |
| **PBIAS** | -26.75% | Overestimation |
| **RSR** | 1.0323 | Standardized RMSE |
| **PeakError** | -18.42% | Peak relative error |
| **VolumeError** | 26.75% | Total volume relative error |
| **TimeToPeakError** | -2.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.0656)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-26.75%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-18.42%)**: Good peak simulation.
- **VolumeError (26.75%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M020_C100--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M020_C100--/evaluation_report.md`

