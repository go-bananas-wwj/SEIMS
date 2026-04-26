# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:13:13  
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
| Simulated Peak | **25.5359** m³/s |
| Peak Relative Error | **144.39%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.2768 | Unsatisfactory |
| **R²** | 0.2724 | Linear correlation |
| **RMSE** | 2.3384 m³/s | Average error magnitude |
| **PBIAS** | -12.82% | Overestimation |
| **RSR** | 1.1300 | Standardized RMSE |
| **PeakError** | 144.39% | Peak relative error |
| **VolumeError** | 12.82% | Total volume relative error |
| **TimeToPeakError** | 67.67 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.2768)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-12.82%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (144.39%)**: Poor peak simulation.
- **VolumeError (12.82%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_009/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_009/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

