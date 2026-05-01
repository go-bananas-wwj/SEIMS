# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:22:57  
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
| Simulated Peak | **5.5520** m³/s |
| Peak Relative Error | **-46.87%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.0403 | Unsatisfactory |
| **R²** | 0.4651 | Linear correlation |
| **RMSE** | 2.0273 m³/s | Average error magnitude |
| **PBIAS** | 23.90% | Underestimation |
| **RSR** | 0.9796 | Standardized RMSE |
| **PeakError** | -46.87% | Peak relative error |
| **VolumeError** | -23.90% | Total volume relative error |
| **TimeToPeakError** | 60.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.0403)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (23.90%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-46.87%)**: Fair peak simulation.
- **VolumeError (-23.90%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.55_FR0.8/hydrograph_comparison.png`
- This report: `QUICK_M0.55_FR0.8/evaluation_report.md`

