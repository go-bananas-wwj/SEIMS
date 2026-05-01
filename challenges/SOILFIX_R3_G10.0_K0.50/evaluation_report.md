# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:12:00  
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
| Simulated Peak | **11.7165** m³/s |
| Peak Relative Error | **12.13%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3869 | Unsatisfactory |
| **R²** | 0.3914 | Linear correlation |
| **RMSE** | 1.6204 m³/s | Average error magnitude |
| **PBIAS** | 1.86% | Underestimation |
| **RSR** | 0.7830 | Standardized RMSE |
| **PeakError** | 12.13% | Peak relative error |
| **VolumeError** | -1.86% | Total volume relative error |
| **TimeToPeakError** | 6.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3869)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (1.86%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (12.13%)**: Good peak simulation.
- **VolumeError (-1.86%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R3_G10.0_K0.50/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R3_G10.0_K0.50/evaluation_report.md`

