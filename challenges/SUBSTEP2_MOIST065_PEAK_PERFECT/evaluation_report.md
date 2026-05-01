# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-29 00:21:14  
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
| Simulated Peak | **10.3297** m³/s |
| Peak Relative Error | **-1.14%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -2.4632 | Unsatisfactory |
| **R²** | 0.3620 | Linear correlation |
| **RMSE** | 3.8512 m³/s | Average error magnitude |
| **PBIAS** | -70.64% | Overestimation |
| **RSR** | 1.8610 | Standardized RMSE |
| **PeakError** | -1.14% | Peak relative error |
| **VolumeError** | 70.64% | Total volume relative error |
| **TimeToPeakError** | 6.17 h | Peak timing difference |

## 3. Interpretation

- **NSE (-2.4632)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-70.64%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-1.14%)**: Good peak simulation.
- **VolumeError (70.64%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

