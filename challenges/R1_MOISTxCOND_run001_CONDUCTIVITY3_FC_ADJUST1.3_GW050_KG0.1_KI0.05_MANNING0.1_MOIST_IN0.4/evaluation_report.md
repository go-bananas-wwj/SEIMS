# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 22:58:15  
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
| Simulated Peak | **21.5426** m³/s |
| Peak Relative Error | **106.17%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.6683 | Unsatisfactory |
| **R²** | 0.2685 | Linear correlation |
| **RMSE** | 3.3804 m³/s | Average error magnitude |
| **PBIAS** | 51.08% | Underestimation |
| **RSR** | 1.6335 | Standardized RMSE |
| **PeakError** | 106.17% | Peak relative error |
| **VolumeError** | -51.08% | Total volume relative error |
| **TimeToPeakError** | 67.92 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.6683)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (51.08%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (106.17%)**: Poor peak simulation.
- **VolumeError (-51.08%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_001/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_001/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

