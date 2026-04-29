# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-29 23:58:28  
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
| Simulated Peak | **7.6856** m³/s |
| Peak Relative Error | **-26.45%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.4737 | Unsatisfactory |
| **R²** | 0.5033 | Linear correlation |
| **RMSE** | 1.5013 m³/s | Average error magnitude |
| **PBIAS** | 1.47% | Underestimation |
| **RSR** | 0.7254 | Standardized RMSE |
| **PeakError** | -26.45% | Peak relative error |
| **VolumeError** | -1.47% | Total volume relative error |
| **TimeToPeakError** | 67.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.4737)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (1.47%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-26.45%)**: Fair peak simulation.
- **VolumeError (-1.47%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

