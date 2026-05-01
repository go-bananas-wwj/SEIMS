# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 22:34:03  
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
| Simulated Peak | **8.9210** m³/s |
| Peak Relative Error | **-14.62%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.4169 | Unsatisfactory |
| **R²** | 0.4177 | Linear correlation |
| **RMSE** | 1.5803 m³/s | Average error magnitude |
| **PBIAS** | 1.08% | Underestimation |
| **RSR** | 0.7636 | Standardized RMSE |
| **PeakError** | -14.62% | Peak relative error |
| **VolumeError** | -1.08% | Total volume relative error |
| **TimeToPeakError** | 8.17 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.4169)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (1.08%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-14.62%)**: Good peak simulation.
- **VolumeError (-1.08%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

