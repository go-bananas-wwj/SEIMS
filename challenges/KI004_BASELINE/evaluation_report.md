# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 23:26:42  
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
| Simulated Peak | **9.4390** m³/s |
| Peak Relative Error | **-9.67%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3329 | Unsatisfactory |
| **R²** | 0.3826 | Linear correlation |
| **RMSE** | 1.6903 m³/s | Average error magnitude |
| **PBIAS** | -8.94% | Overestimation |
| **RSR** | 0.8168 | Standardized RMSE |
| **PeakError** | -9.67% | Peak relative error |
| **VolumeError** | 8.94% | Total volume relative error |
| **TimeToPeakError** | 59.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3329)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-8.94%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-9.67%)**: Good peak simulation.
- **VolumeError (8.94%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

