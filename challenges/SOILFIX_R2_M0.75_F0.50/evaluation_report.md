# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:59:12  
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
| Simulated Peak | **11.4284** m³/s |
| Peak Relative Error | **9.37%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3836 | Unsatisfactory |
| **R²** | 0.3990 | Linear correlation |
| **RMSE** | 1.6248 m³/s | Average error magnitude |
| **PBIAS** | 5.22% | Underestimation |
| **RSR** | 0.7851 | Standardized RMSE |
| **PeakError** | 9.37% | Peak relative error |
| **VolumeError** | -5.22% | Total volume relative error |
| **TimeToPeakError** | 6.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3836)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (5.22%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (9.37%)**: Good peak simulation.
- **VolumeError (-5.22%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.75_F0.50/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.75_F0.50/evaluation_report.md`

