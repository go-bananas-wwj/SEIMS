# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-04 10:25:12  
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
| Simulated Peak | **8.5860** m³/s |
| Peak Relative Error | **-17.83%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2687 | Unsatisfactory |
| **R²** | 0.3973 | Linear correlation |
| **RMSE** | 1.7698 m³/s | Average error magnitude |
| **PBIAS** | -13.06% | Overestimation |
| **RSR** | 0.8552 | Standardized RMSE |
| **PeakError** | -17.83% | Peak relative error |
| **VolumeError** | 13.06% | Total volume relative error |
| **TimeToPeakError** | 0.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2687)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-13.06%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-17.83%)**: Good peak simulation.
- **VolumeError (13.06%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-KG0.150_FINE--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-KG0.150_FINE--/evaluation_report.md`

