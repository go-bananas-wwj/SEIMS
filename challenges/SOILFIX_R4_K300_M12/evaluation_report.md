# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:26:40  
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
| Simulated Peak | **8.5771** m³/s |
| Peak Relative Error | **-17.91%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2501 | Unsatisfactory |
| **R²** | 0.3778 | Linear correlation |
| **RMSE** | 1.7921 m³/s | Average error magnitude |
| **PBIAS** | 14.91% | Underestimation |
| **RSR** | 0.8660 | Standardized RMSE |
| **PeakError** | -17.91% | Peak relative error |
| **VolumeError** | -14.91% | Total volume relative error |
| **TimeToPeakError** | 67.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2501)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (14.91%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-17.91%)**: Good peak simulation.
- **VolumeError (-14.91%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R4_K300_M12/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R4_K300_M12/evaluation_report.md`

