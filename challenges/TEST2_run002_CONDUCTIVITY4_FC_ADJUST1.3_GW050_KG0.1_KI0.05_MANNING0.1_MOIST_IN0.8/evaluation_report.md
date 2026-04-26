# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 22:45:39  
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
| Simulated Peak | **18.6970** m³/s |
| Peak Relative Error | **78.94%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -25.9550 | Unsatisfactory |
| **R²** | 0.3652 | Linear correlation |
| **RMSE** | 10.7443 m³/s | Average error magnitude |
| **PBIAS** | -215.95% | Overestimation |
| **RSR** | 5.1918 | Standardized RMSE |
| **PeakError** | 78.94% | Peak relative error |
| **VolumeError** | 215.95% | Total volume relative error |
| **TimeToPeakError** | 69.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-25.9550)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-215.95%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (78.94%)**: Poor peak simulation.
- **VolumeError (215.95%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

