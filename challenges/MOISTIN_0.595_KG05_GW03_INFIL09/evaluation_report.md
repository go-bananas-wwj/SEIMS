# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 02:02:07  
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
| Simulated Peak | **8.5367** m³/s |
| Peak Relative Error | **-18.30%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2333 | Unsatisfactory |
| **R²** | 0.3594 | Linear correlation |
| **RMSE** | 1.8121 m³/s | Average error magnitude |
| **PBIAS** | -14.79% | Overestimation |
| **RSR** | 0.8756 | Standardized RMSE |
| **PeakError** | -18.30% | Peak relative error |
| **VolumeError** | 14.79% | Total volume relative error |
| **TimeToPeakError** | 60.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2333)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-14.79%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-18.30%)**: Good peak simulation.
- **VolumeError (14.79%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

