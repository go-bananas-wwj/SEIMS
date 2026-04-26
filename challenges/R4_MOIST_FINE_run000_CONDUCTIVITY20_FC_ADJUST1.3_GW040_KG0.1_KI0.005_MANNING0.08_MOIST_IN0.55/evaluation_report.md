# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 00:12:15  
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
| Simulated Peak | **4.4140** m³/s |
| Peak Relative Error | **-57.76%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.2320 | Unsatisfactory |
| **R²** | 0.2438 | Linear correlation |
| **RMSE** | 2.2970 m³/s | Average error magnitude |
| **PBIAS** | 27.72% | Underestimation |
| **RSR** | 1.1099 | Standardized RMSE |
| **PeakError** | -57.76% | Peak relative error |
| **VolumeError** | -27.72% | Total volume relative error |
| **TimeToPeakError** | 5.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.2320)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (27.72%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-57.76%)**: Poor peak simulation.
- **VolumeError (-27.72%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_000/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

