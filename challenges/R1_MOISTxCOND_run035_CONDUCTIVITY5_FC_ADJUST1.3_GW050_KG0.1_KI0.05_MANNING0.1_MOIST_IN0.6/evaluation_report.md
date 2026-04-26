# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:11:58  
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
| Simulated Peak | **4.2961** m³/s |
| Peak Relative Error | **-58.88%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.1684 | Unsatisfactory |
| **R²** | 0.2525 | Linear correlation |
| **RMSE** | 2.2369 m³/s | Average error magnitude |
| **PBIAS** | 21.53% | Underestimation |
| **RSR** | 1.0809 | Standardized RMSE |
| **PeakError** | -58.88% | Peak relative error |
| **VolumeError** | -21.53% | Total volume relative error |
| **TimeToPeakError** | 66.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.1684)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (21.53%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-58.88%)**: Poor peak simulation.
- **VolumeError (-21.53%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_003/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_003/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

