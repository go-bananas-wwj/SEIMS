# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 16:32:00  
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
| Simulated Peak | **7.6916** m³/s |
| Peak Relative Error | **-26.39%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.0986 | Unsatisfactory |
| **R²** | 0.4030 | Linear correlation |
| **RMSE** | 2.1691 m³/s | Average error magnitude |
| **PBIAS** | -29.05% | Overestimation |
| **RSR** | 1.0482 | Standardized RMSE |
| **PeakError** | -26.39% | Peak relative error |
| **VolumeError** | 29.05% | Total volume relative error |
| **TimeToPeakError** | 6.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.0986)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-29.05%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-26.39%)**: Fair peak simulation.
- **VolumeError (29.05%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-moist_04_M0.64--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-moist_04_M0.64--/evaluation_report.md`

