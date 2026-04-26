# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:06:02  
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
| Simulated Peak | **22.3551** m³/s |
| Peak Relative Error | **113.95%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.9934 | Unsatisfactory |
| **R²** | 0.2642 | Linear correlation |
| **RMSE** | 2.9218 m³/s | Average error magnitude |
| **PBIAS** | 37.69% | Underestimation |
| **RSR** | 1.4119 | Standardized RMSE |
| **PeakError** | 113.95% | Peak relative error |
| **VolumeError** | -37.69% | Total volume relative error |
| **TimeToPeakError** | 67.83 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.9934)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (37.69%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (113.95%)**: Poor peak simulation.
- **VolumeError (-37.69%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_009/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_009/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

