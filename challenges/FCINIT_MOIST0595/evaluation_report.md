# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 06:14:15  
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
| Simulated Peak | **8.1423** m³/s |
| Peak Relative Error | **-22.08%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2513 | Unsatisfactory |
| **R²** | 0.3621 | Linear correlation |
| **RMSE** | 1.7906 m³/s | Average error magnitude |
| **PBIAS** | -14.01% | Overestimation |
| **RSR** | 0.8653 | Standardized RMSE |
| **PeakError** | -22.08% | Peak relative error |
| **VolumeError** | 14.01% | Total volume relative error |
| **TimeToPeakError** | -1.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2513)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-14.01%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-22.08%)**: Fair peak simulation.
- **VolumeError (14.01%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

