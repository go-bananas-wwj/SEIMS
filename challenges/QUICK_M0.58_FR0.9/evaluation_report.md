# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:23:25  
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
| Simulated Peak | **7.7822** m³/s |
| Peak Relative Error | **-25.52%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3500 | Unsatisfactory |
| **R²** | 0.3509 | Linear correlation |
| **RMSE** | 1.6684 m³/s | Average error magnitude |
| **PBIAS** | 0.79% | Underestimation |
| **RSR** | 0.8062 | Standardized RMSE |
| **PeakError** | -25.52% | Peak relative error |
| **VolumeError** | -0.79% | Total volume relative error |
| **TimeToPeakError** | 59.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3500)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (0.79%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-25.52%)**: Fair peak simulation.
- **VolumeError (-0.79%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.58_FR0.9/hydrograph_comparison.png`
- This report: `QUICK_M0.58_FR0.9/evaluation_report.md`

