# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:11:59  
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
| Simulated Peak | **12.0062** m³/s |
| Peak Relative Error | **14.90%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.3637 | Unsatisfactory |
| **R²** | 0.1992 | Linear correlation |
| **RMSE** | 2.4166 m³/s | Average error magnitude |
| **PBIAS** | 24.85% | Underestimation |
| **RSR** | 1.1678 | Standardized RMSE |
| **PeakError** | 14.90% | Peak relative error |
| **VolumeError** | -24.85% | Total volume relative error |
| **TimeToPeakError** | 66.83 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.3637)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (24.85%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (14.90%)**: Good peak simulation.
- **VolumeError (-24.85%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R3_G10.0_K0.05/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R3_G10.0_K0.05/evaluation_report.md`

