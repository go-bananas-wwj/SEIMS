# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:42:28  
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
| Simulated Peak | **10.5758** m³/s |
| Peak Relative Error | **1.21%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3611 | Unsatisfactory |
| **R²** | 0.4036 | Linear correlation |
| **RMSE** | 1.6541 m³/s | Average error magnitude |
| **PBIAS** | 8.36% | Underestimation |
| **RSR** | 0.7993 | Standardized RMSE |
| **PeakError** | 1.21% | Peak relative error |
| **VolumeError** | -8.36% | Total volume relative error |
| **TimeToPeakError** | 6.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3611)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (8.36%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (1.21%)**: Good peak simulation.
- **VolumeError (-8.36%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.70_F0.45/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.70_F0.45/evaluation_report.md`

