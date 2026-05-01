# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:25:05  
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
| Simulated Peak | **10.1347** m³/s |
| Peak Relative Error | **-3.01%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.4040 | Unsatisfactory |
| **R²** | 0.2460 | Linear correlation |
| **RMSE** | 3.2087 m³/s | Average error magnitude |
| **PBIAS** | -52.57% | Overestimation |
| **RSR** | 1.5505 | Standardized RMSE |
| **PeakError** | -3.01% | Peak relative error |
| **VolumeError** | 52.57% | Total volume relative error |
| **TimeToPeakError** | -2.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.4040)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-52.57%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-3.01%)**: Good peak simulation.
- **VolumeError (52.57%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.65_FR0.7/hydrograph_comparison.png`
- This report: `QUICK_M0.65_FR0.7/evaluation_report.md`

