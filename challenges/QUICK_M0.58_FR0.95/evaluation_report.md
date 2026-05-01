# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:23:28  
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
| Simulated Peak | **9.4858** m³/s |
| Peak Relative Error | **-9.22%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2262 | Unsatisfactory |
| **R²** | 0.2812 | Linear correlation |
| **RMSE** | 1.8204 m³/s | Average error magnitude |
| **PBIAS** | -2.14% | Overestimation |
| **RSR** | 0.8797 | Standardized RMSE |
| **PeakError** | -9.22% | Peak relative error |
| **VolumeError** | 2.14% | Total volume relative error |
| **TimeToPeakError** | 58.83 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2262)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-2.14%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-9.22%)**: Good peak simulation.
- **VolumeError (2.14%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.58_FR0.95/hydrograph_comparison.png`
- This report: `QUICK_M0.58_FR0.95/evaluation_report.md`

