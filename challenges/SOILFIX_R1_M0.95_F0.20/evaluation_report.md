# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:42:31  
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
| Simulated Peak | **13.5320** m³/s |
| Peak Relative Error | **29.51%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2861 | Unsatisfactory |
| **R²** | 0.3329 | Linear correlation |
| **RMSE** | 1.7486 m³/s | Average error magnitude |
| **PBIAS** | -5.02% | Overestimation |
| **RSR** | 0.8449 | Standardized RMSE |
| **PeakError** | 29.51% | Peak relative error |
| **VolumeError** | 5.02% | Total volume relative error |
| **TimeToPeakError** | 5.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2861)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-5.02%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (29.51%)**: Fair peak simulation.
- **VolumeError (5.02%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.95_F0.20/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.95_F0.20/evaluation_report.md`

