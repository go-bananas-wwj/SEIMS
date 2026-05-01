# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:28:11  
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
| Simulated Peak | **17.0916** m³/s |
| Peak Relative Error | **63.57%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -4.6405 | Unsatisfactory |
| **R²** | 0.0181 | Linear correlation |
| **RMSE** | 4.9149 m³/s | Average error magnitude |
| **PBIAS** | -53.65% | Overestimation |
| **RSR** | 2.3750 | Standardized RMSE |
| **PeakError** | 63.57% | Peak relative error |
| **VolumeError** | 53.65% | Total volume relative error |
| **TimeToPeakError** | -56.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-4.6405)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-53.65%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (63.57%)**: Poor peak simulation.
- **VolumeError (53.65%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R4_K30_M0/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R4_K30_M0/evaluation_report.md`

