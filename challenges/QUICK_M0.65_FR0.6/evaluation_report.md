# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:25:01  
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
| Simulated Peak | **9.9790** m³/s |
| Peak Relative Error | **-4.50%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.3860 | Unsatisfactory |
| **R²** | 0.2469 | Linear correlation |
| **RMSE** | 3.1966 m³/s | Average error magnitude |
| **PBIAS** | -52.41% | Overestimation |
| **RSR** | 1.5447 | Standardized RMSE |
| **PeakError** | -4.50% | Peak relative error |
| **VolumeError** | 52.41% | Total volume relative error |
| **TimeToPeakError** | -2.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.3860)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-52.41%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-4.50%)**: Good peak simulation.
- **VolumeError (52.41%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.65_FR0.6/hydrograph_comparison.png`
- This report: `QUICK_M0.65_FR0.6/evaluation_report.md`

