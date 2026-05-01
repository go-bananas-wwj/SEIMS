# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:38:05  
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
| Simulated Peak | **12.1885** m³/s |
| Peak Relative Error | **16.65%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.7381 | Unsatisfactory |
| **R²** | 0.0350 | Linear correlation |
| **RMSE** | 2.7283 m³/s | Average error magnitude |
| **PBIAS** | -13.28% | Overestimation |
| **RSR** | 1.3184 | Standardized RMSE |
| **PeakError** | 16.65% | Peak relative error |
| **VolumeError** | 13.28% | Total volume relative error |
| **TimeToPeakError** | 6.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.7381)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-13.28%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (16.65%)**: Good peak simulation.
- **VolumeError (13.28%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.75_FC0.8/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.75_FC0.8/evaluation_report.md`

