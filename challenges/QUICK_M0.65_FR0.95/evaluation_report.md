# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:25:19  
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
| Simulated Peak | **13.0342** m³/s |
| Peak Relative Error | **24.74%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -2.0242 | Unsatisfactory |
| **R²** | 0.2064 | Linear correlation |
| **RMSE** | 3.5988 m³/s | Average error magnitude |
| **PBIAS** | -56.88% | Overestimation |
| **RSR** | 1.7390 | Standardized RMSE |
| **PeakError** | 24.74% | Peak relative error |
| **VolumeError** | 56.88% | Total volume relative error |
| **TimeToPeakError** | -2.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (-2.0242)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-56.88%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (24.74%)**: Fair peak simulation.
- **VolumeError (56.88%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.65_FR0.95/hydrograph_comparison.png`
- This report: `QUICK_M0.65_FR0.95/evaluation_report.md`

