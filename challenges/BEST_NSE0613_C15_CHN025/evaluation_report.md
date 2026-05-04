# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-05 03:26:36  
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
| Simulated Peak | **7.1060** m³/s |
| Peak Relative Error | **-31.99%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.6125 | Good |
| **R²** | 0.7407 | Linear correlation |
| **RMSE** | 1.2882 m³/s | Average error magnitude |
| **PBIAS** | 3.02% | Underestimation |
| **RSR** | 0.6225 | Standardized RMSE |
| **PeakError** | -31.99% | Peak relative error |
| **VolumeError** | -3.02% | Total volume relative error |
| **TimeToPeakError** | 63.67 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.6125)**: Good. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (3.02%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-31.99%)**: Fair peak simulation.
- **VolumeError (-3.02%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-PK_C15_CHN0.25--/hydrograph_comparison.png`
- This report: `data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-PK_C15_CHN0.25--/evaluation_report.md`

