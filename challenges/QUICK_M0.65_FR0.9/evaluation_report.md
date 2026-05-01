# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:25:16  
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
| Simulated Peak | **11.4251** m³/s |
| Peak Relative Error | **9.34%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.6213 | Unsatisfactory |
| **R²** | 0.2315 | Linear correlation |
| **RMSE** | 3.3506 m³/s | Average error magnitude |
| **PBIAS** | -54.31% | Overestimation |
| **RSR** | 1.6191 | Standardized RMSE |
| **PeakError** | 9.34% | Peak relative error |
| **VolumeError** | 54.31% | Total volume relative error |
| **TimeToPeakError** | -2.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.6213)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-54.31%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (9.34%)**: Good peak simulation.
- **VolumeError (54.31%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.65_FR0.9/hydrograph_comparison.png`
- This report: `QUICK_M0.65_FR0.9/evaluation_report.md`

