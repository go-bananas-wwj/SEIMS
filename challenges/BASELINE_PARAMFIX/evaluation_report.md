# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 13:08:36  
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
| Simulated Peak | **8.3249** m³/s |
| Peak Relative Error | **-20.33%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.0635 | Unsatisfactory |
| **R²** | 0.4105 | Linear correlation |
| **RMSE** | 2.0027 m³/s | Average error magnitude |
| **PBIAS** | -24.79% | Overestimation |
| **RSR** | 0.9678 | Standardized RMSE |
| **PeakError** | -20.33% | Peak relative error |
| **VolumeError** | 24.79% | Total volume relative error |
| **TimeToPeakError** | 0.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.0635)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-24.79%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-20.33%)**: Fair peak simulation.
- **VolumeError (24.79%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

