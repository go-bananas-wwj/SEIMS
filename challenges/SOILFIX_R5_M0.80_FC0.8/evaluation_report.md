# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:38:06  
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
| Simulated Peak | **12.6807** m³/s |
| Peak Relative Error | **21.36%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.9308 | Unsatisfactory |
| **R²** | 0.0295 | Linear correlation |
| **RMSE** | 2.8756 m³/s | Average error magnitude |
| **PBIAS** | -16.78% | Overestimation |
| **RSR** | 1.3895 | Standardized RMSE |
| **PeakError** | 21.36% | Peak relative error |
| **VolumeError** | 16.78% | Total volume relative error |
| **TimeToPeakError** | 6.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.9308)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-16.78%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (21.36%)**: Fair peak simulation.
- **VolumeError (16.78%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.80_FC0.8/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.80_FC0.8/evaluation_report.md`

