# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:26:47  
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
| Simulated Peak | **7.6100** m³/s |
| Peak Relative Error | **-27.17%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.1799 | Unsatisfactory |
| **R²** | 0.3603 | Linear correlation |
| **RMSE** | 1.8741 m³/s | Average error magnitude |
| **PBIAS** | 17.80% | Underestimation |
| **RSR** | 0.9056 | Standardized RMSE |
| **PeakError** | -27.17% | Peak relative error |
| **VolumeError** | -17.80% | Total volume relative error |
| **TimeToPeakError** | 67.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.1799)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (17.80%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-27.17%)**: Fair peak simulation.
- **VolumeError (-17.80%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R4_K300_M6/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R4_K300_M6/evaluation_report.md`

