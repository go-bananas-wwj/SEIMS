# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 22:59:37  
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
| Simulated Peak | **3.5716** m³/s |
| Peak Relative Error | **-65.82%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.6202 | Unsatisfactory |
| **R²** | 0.1797 | Linear correlation |
| **RMSE** | 3.3498 m³/s | Average error magnitude |
| **PBIAS** | 56.11% | Underestimation |
| **RSR** | 1.6187 | Standardized RMSE |
| **PeakError** | -65.82% | Peak relative error |
| **VolumeError** | -56.11% | Total volume relative error |
| **TimeToPeakError** | 72.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.6202)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (56.11%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-65.82%)**: Poor peak simulation.
- **VolumeError (-56.11%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_010/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_010/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

