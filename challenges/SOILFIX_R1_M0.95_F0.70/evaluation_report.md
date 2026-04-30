# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:42:31  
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
| Simulated Peak | **13.9472** m³/s |
| Peak Relative Error | **33.48%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2701 | Unsatisfactory |
| **R²** | 0.3510 | Linear correlation |
| **RMSE** | 1.7680 m³/s | Average error magnitude |
| **PBIAS** | -7.32% | Overestimation |
| **RSR** | 0.8543 | Standardized RMSE |
| **PeakError** | 33.48% | Peak relative error |
| **VolumeError** | 7.32% | Total volume relative error |
| **TimeToPeakError** | 5.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2701)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-7.32%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (33.48%)**: Fair peak simulation.
- **VolumeError (7.32%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.95_F0.70/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.95_F0.70/evaluation_report.md`

