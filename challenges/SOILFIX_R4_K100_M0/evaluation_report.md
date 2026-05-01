# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:27:52  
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
| Simulated Peak | **11.5883** m³/s |
| Peak Relative Error | **10.90%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3608 | Unsatisfactory |
| **R²** | 0.3862 | Linear correlation |
| **RMSE** | 1.6546 m³/s | Average error magnitude |
| **PBIAS** | 6.67% | Underestimation |
| **RSR** | 0.7995 | Standardized RMSE |
| **PeakError** | 10.90% | Peak relative error |
| **VolumeError** | -6.67% | Total volume relative error |
| **TimeToPeakError** | 5.92 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3608)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (6.67%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (10.90%)**: Good peak simulation.
- **VolumeError (-6.67%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R4_K100_M0/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R4_K100_M0/evaluation_report.md`

