# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:59:09  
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
| Simulated Peak | **7.2350** m³/s |
| Peak Relative Error | **-30.76%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2470 | Unsatisfactory |
| **R²** | 0.4042 | Linear correlation |
| **RMSE** | 1.7958 m³/s | Average error magnitude |
| **PBIAS** | 15.36% | Underestimation |
| **RSR** | 0.8678 | Standardized RMSE |
| **PeakError** | -30.76% | Peak relative error |
| **VolumeError** | -15.36% | Total volume relative error |
| **TimeToPeakError** | 67.67 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2470)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (15.36%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-30.76%)**: Fair peak simulation.
- **VolumeError (-15.36%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.60_F0.60/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.60_F0.60/evaluation_report.md`

