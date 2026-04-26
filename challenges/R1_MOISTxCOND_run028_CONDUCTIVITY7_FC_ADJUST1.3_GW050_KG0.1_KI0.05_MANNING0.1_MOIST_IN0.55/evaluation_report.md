# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:06:40  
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
| Simulated Peak | **3.7920** m³/s |
| Peak Relative Error | **-63.71%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.6120 | Unsatisfactory |
| **R²** | 0.1793 | Linear correlation |
| **RMSE** | 2.6275 m³/s | Average error magnitude |
| **PBIAS** | 35.88% | Underestimation |
| **RSR** | 1.2696 | Standardized RMSE |
| **PeakError** | -63.71% | Peak relative error |
| **VolumeError** | -35.88% | Total volume relative error |
| **TimeToPeakError** | 4.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.6120)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (35.88%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-63.71%)**: Poor peak simulation.
- **VolumeError (-35.88%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_012/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_012/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

