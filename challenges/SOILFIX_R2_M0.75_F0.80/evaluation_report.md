# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:59:03  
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
| Simulated Peak | **11.1849** m³/s |
| Peak Relative Error | **7.04%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3900 | Unsatisfactory |
| **R²** | 0.3977 | Linear correlation |
| **RMSE** | 1.6164 m³/s | Average error magnitude |
| **PBIAS** | 2.06% | Underestimation |
| **RSR** | 0.7811 | Standardized RMSE |
| **PeakError** | 7.04% | Peak relative error |
| **VolumeError** | -2.06% | Total volume relative error |
| **TimeToPeakError** | 6.17 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3900)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (2.06%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (7.04%)**: Good peak simulation.
- **VolumeError (-2.06%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.75_F0.80/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.75_F0.80/evaluation_report.md`

