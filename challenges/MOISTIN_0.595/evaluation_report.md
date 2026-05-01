# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 01:18:15  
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
| Simulated Peak | **7.4171** m³/s |
| Peak Relative Error | **-29.02%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3245 | Unsatisfactory |
| **R²** | 0.4439 | Linear correlation |
| **RMSE** | 1.7009 m³/s | Average error magnitude |
| **PBIAS** | -12.43% | Overestimation |
| **RSR** | 0.8219 | Standardized RMSE |
| **PeakError** | -29.02% | Peak relative error |
| **VolumeError** | 12.43% | Total volume relative error |
| **TimeToPeakError** | 58.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3245)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-12.43%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-29.02%)**: Fair peak simulation.
- **VolumeError (12.43%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

