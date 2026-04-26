# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:06:50  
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
| Simulated Peak | **4.6093** m³/s |
| Peak Relative Error | **-55.89%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.1042 | Unsatisfactory |
| **R²** | 0.2328 | Linear correlation |
| **RMSE** | 2.1746 m³/s | Average error magnitude |
| **PBIAS** | 22.53% | Underestimation |
| **RSR** | 1.0508 | Standardized RMSE |
| **PeakError** | -55.89% | Peak relative error |
| **VolumeError** | -22.53% | Total volume relative error |
| **TimeToPeakError** | 4.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.1042)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (22.53%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-55.89%)**: Poor peak simulation.
- **VolumeError (-22.53%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_014/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_014/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

