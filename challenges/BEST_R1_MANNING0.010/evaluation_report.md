# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 23:05:42  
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
| Simulated Peak | **6.2880** m³/s |
| Peak Relative Error | **-39.82%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3516 | Unsatisfactory |
| **R²** | 0.4933 | Linear correlation |
| **RMSE** | 1.6665 m³/s | Average error magnitude |
| **PBIAS** | -4.12% | Overestimation |
| **RSR** | 0.8053 | Standardized RMSE |
| **PeakError** | -39.82% | Peak relative error |
| **VolumeError** | 4.12% | Total volume relative error |
| **TimeToPeakError** | 69.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3516)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-4.12%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-39.82%)**: Fair peak simulation.
- **VolumeError (4.12%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-R1_M0.010--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-R1_M0.010--/evaluation_report.md`

