# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:12:09  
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
| Simulated Peak | **12.4209** m³/s |
| Peak Relative Error | **18.87%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3163 | Unsatisfactory |
| **R²** | 0.3583 | Linear correlation |
| **RMSE** | 1.7112 m³/s | Average error magnitude |
| **PBIAS** | -6.63% | Overestimation |
| **RSR** | 0.8269 | Standardized RMSE |
| **PeakError** | 18.87% | Peak relative error |
| **VolumeError** | 6.63% | Total volume relative error |
| **TimeToPeakError** | 6.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3163)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-6.63%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (18.87%)**: Good peak simulation.
- **VolumeError (6.63%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R3_G50.0_K0.50/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R3_G50.0_K0.50/evaluation_report.md`

