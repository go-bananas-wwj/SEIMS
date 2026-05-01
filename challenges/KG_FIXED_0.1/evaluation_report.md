# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 21:15:40  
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
| Simulated Peak | **9.3936** m³/s |
| Peak Relative Error | **-10.10%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.4044 | Unsatisfactory |
| **R²** | 0.4092 | Linear correlation |
| **RMSE** | 1.5971 m³/s | Average error magnitude |
| **PBIAS** | 2.94% | Underestimation |
| **RSR** | 0.7718 | Standardized RMSE |
| **PeakError** | -10.10% | Peak relative error |
| **VolumeError** | -2.94% | Total volume relative error |
| **TimeToPeakError** | 9.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.4044)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (2.94%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-10.10%)**: Good peak simulation.
- **VolumeError (-2.94%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

