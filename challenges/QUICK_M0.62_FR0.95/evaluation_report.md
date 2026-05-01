# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:23:49  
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
| Simulated Peak | **11.4910** m³/s |
| Peak Relative Error | **9.97%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.5823 | Unsatisfactory |
| **R²** | 0.2477 | Linear correlation |
| **RMSE** | 2.6032 m³/s | Average error magnitude |
| **PBIAS** | -33.65% | Overestimation |
| **RSR** | 1.2579 | Standardized RMSE |
| **PeakError** | 9.97% | Peak relative error |
| **VolumeError** | 33.65% | Total volume relative error |
| **TimeToPeakError** | -2.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.5823)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-33.65%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (9.97%)**: Good peak simulation.
- **VolumeError (33.65%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.62_FR0.95/hydrograph_comparison.png`
- This report: `QUICK_M0.62_FR0.95/evaluation_report.md`

