# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:42:29  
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
| Simulated Peak | **12.9470** m³/s |
| Peak Relative Error | **23.91%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3608 | Unsatisfactory |
| **R²** | 0.3819 | Linear correlation |
| **RMSE** | 1.6545 m³/s | Average error magnitude |
| **PBIAS** | -2.00% | Overestimation |
| **RSR** | 0.7995 | Standardized RMSE |
| **PeakError** | 23.91% | Peak relative error |
| **VolumeError** | 2.00% | Total volume relative error |
| **TimeToPeakError** | 5.83 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3608)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-2.00%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (23.91%)**: Fair peak simulation.
- **VolumeError (2.00%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.85_F0.70/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.85_F0.70/evaluation_report.md`

