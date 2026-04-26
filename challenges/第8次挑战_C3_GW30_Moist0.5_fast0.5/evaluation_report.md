# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 20:57:03  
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
| Simulated Peak | **24.2505** m³/s |
| Peak Relative Error | **132.09%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.8174 | Unsatisfactory |
| **R²** | 0.2739 | Linear correlation |
| **RMSE** | 3.4736 m³/s | Average error magnitude |
| **PBIAS** | 50.20% | Underestimation |
| **RSR** | 1.6785 | Standardized RMSE |
| **PeakError** | 132.09% | Peak relative error |
| **VolumeError** | -50.20% | Total volume relative error |
| **TimeToPeakError** | 67.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.8174)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (50.20%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (132.09%)**: Poor peak simulation.
- **VolumeError (-50.20%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

