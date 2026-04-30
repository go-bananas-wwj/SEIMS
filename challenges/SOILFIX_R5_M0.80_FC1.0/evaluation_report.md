# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:38:11  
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
| Simulated Peak | **12.2371** m³/s |
| Peak Relative Error | **17.11%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3867 | Unsatisfactory |
| **R²** | 0.3942 | Linear correlation |
| **RMSE** | 1.6207 m³/s | Average error magnitude |
| **PBIAS** | 0.89% | Underestimation |
| **RSR** | 0.7831 | Standardized RMSE |
| **PeakError** | 17.11% | Peak relative error |
| **VolumeError** | -0.89% | Total volume relative error |
| **TimeToPeakError** | 5.92 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3867)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (0.89%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (17.11%)**: Good peak simulation.
- **VolumeError (-0.89%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.80_FC1.0/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.80_FC1.0/evaluation_report.md`

