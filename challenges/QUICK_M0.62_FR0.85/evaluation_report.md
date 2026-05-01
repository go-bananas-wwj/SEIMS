# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:23:42  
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
| Simulated Peak | **9.2090** m³/s |
| Peak Relative Error | **-11.87%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.2153 | Unsatisfactory |
| **R²** | 0.3081 | Linear correlation |
| **RMSE** | 2.2814 m³/s | Average error magnitude |
| **PBIAS** | -29.93% | Overestimation |
| **RSR** | 1.1024 | Standardized RMSE |
| **PeakError** | -11.87% | Peak relative error |
| **VolumeError** | 29.93% | Total volume relative error |
| **TimeToPeakError** | -2.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.2153)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-29.93%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-11.87%)**: Good peak simulation.
- **VolumeError (29.93%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.62_FR0.85/hydrograph_comparison.png`
- This report: `QUICK_M0.62_FR0.85/evaluation_report.md`

