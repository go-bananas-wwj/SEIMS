# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 23:36:03  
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
| Simulated Peak | **9.2263** m³/s |
| Peak Relative Error | **-11.70%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2569 | Unsatisfactory |
| **R²** | 0.3814 | Linear correlation |
| **RMSE** | 1.7839 m³/s | Average error magnitude |
| **PBIAS** | -14.72% | Overestimation |
| **RSR** | 0.8620 | Standardized RMSE |
| **PeakError** | -11.70% | Peak relative error |
| **VolumeError** | 14.72% | Total volume relative error |
| **TimeToPeakError** | 59.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2569)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-14.72%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-11.70%)**: Good peak simulation.
- **VolumeError (14.72%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-ANISO100--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-ANISO100--/evaluation_report.md`

