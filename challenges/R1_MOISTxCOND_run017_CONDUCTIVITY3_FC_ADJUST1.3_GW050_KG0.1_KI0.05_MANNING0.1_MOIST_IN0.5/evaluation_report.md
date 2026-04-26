# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:04:46  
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
| Simulated Peak | **22.0689** m³/s |
| Peak Relative Error | **111.21%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.2037 | Unsatisfactory |
| **R²** | 0.2666 | Linear correlation |
| **RMSE** | 3.0721 m³/s | Average error magnitude |
| **PBIAS** | 42.33% | Underestimation |
| **RSR** | 1.4845 | Standardized RMSE |
| **PeakError** | 111.21% | Peak relative error |
| **VolumeError** | -42.33% | Total volume relative error |
| **TimeToPeakError** | 67.83 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.2037)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (42.33%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (111.21%)**: Poor peak simulation.
- **VolumeError (-42.33%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_001/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_001/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

