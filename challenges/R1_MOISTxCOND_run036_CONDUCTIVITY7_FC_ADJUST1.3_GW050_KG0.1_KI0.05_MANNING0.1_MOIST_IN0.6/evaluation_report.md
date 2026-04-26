# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:12:01  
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
| Simulated Peak | **4.8825** m³/s |
| Peak Relative Error | **-53.27%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.0709 | Unsatisfactory |
| **R²** | 0.3894 | Linear correlation |
| **RMSE** | 1.9947 m³/s | Average error magnitude |
| **PBIAS** | 11.64% | Underestimation |
| **RSR** | 0.9639 | Standardized RMSE |
| **PeakError** | -53.27% | Peak relative error |
| **VolumeError** | -11.64% | Total volume relative error |
| **TimeToPeakError** | 66.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.0709)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (11.64%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-53.27%)**: Poor peak simulation.
- **VolumeError (-11.64%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_004/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_004/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

