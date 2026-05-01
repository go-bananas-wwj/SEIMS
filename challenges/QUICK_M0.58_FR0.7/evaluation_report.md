# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:23:14  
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
| Simulated Peak | **6.4213** m³/s |
| Peak Relative Error | **-38.55%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3642 | Unsatisfactory |
| **R²** | 0.4103 | Linear correlation |
| **RMSE** | 1.6502 m³/s | Average error magnitude |
| **PBIAS** | 3.06% | Underestimation |
| **RSR** | 0.7974 | Standardized RMSE |
| **PeakError** | -38.55% | Peak relative error |
| **VolumeError** | -3.06% | Total volume relative error |
| **TimeToPeakError** | 60.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3642)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (3.06%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-38.55%)**: Fair peak simulation.
- **VolumeError (-3.06%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.58_FR0.7/hydrograph_comparison.png`
- This report: `QUICK_M0.58_FR0.7/evaluation_report.md`

