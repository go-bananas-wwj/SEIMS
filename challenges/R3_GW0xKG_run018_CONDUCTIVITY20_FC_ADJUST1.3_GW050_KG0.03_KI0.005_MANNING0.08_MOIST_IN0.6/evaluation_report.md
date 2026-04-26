# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:55:02  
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
| Simulated Peak | **3.1091** m³/s |
| Peak Relative Error | **-70.24%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.1621 | Unsatisfactory |
| **R²** | 0.2319 | Linear correlation |
| **RMSE** | 3.0430 m³/s | Average error magnitude |
| **PBIAS** | 47.09% | Underestimation |
| **RSR** | 1.4704 | Standardized RMSE |
| **PeakError** | -70.24% | Peak relative error |
| **VolumeError** | -47.09% | Total volume relative error |
| **TimeToPeakError** | 67.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.1621)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (47.09%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-70.24%)**: Poor peak simulation.
- **VolumeError (-47.09%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

