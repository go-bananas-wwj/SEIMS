# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:42:26  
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
| Simulated Peak | **14.5712** m³/s |
| Peak Relative Error | **39.45%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.1032 | Unsatisfactory |
| **R²** | 0.3673 | Linear correlation |
| **RMSE** | 1.9598 m³/s | Average error magnitude |
| **PBIAS** | -13.69% | Overestimation |
| **RSR** | 0.9470 | Standardized RMSE |
| **PeakError** | 39.45% | Peak relative error |
| **VolumeError** | 13.69% | Total volume relative error |
| **TimeToPeakError** | 5.67 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.1032)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-13.69%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (39.45%)**: Fair peak simulation.
- **VolumeError (13.69%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.95_F0.90/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.95_F0.90/evaluation_report.md`

