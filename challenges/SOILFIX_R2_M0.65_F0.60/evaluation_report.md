# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:59:01  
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
| Simulated Peak | **7.5605** m³/s |
| Peak Relative Error | **-27.64%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3170 | Unsatisfactory |
| **R²** | 0.4061 | Linear correlation |
| **RMSE** | 1.7103 m³/s | Average error magnitude |
| **PBIAS** | 11.31% | Underestimation |
| **RSR** | 0.8264 | Standardized RMSE |
| **PeakError** | -27.64% | Peak relative error |
| **VolumeError** | -11.31% | Total volume relative error |
| **TimeToPeakError** | 67.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3170)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (11.31%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-27.64%)**: Fair peak simulation.
- **VolumeError (-11.31%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.65_F0.60/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.65_F0.60/evaluation_report.md`

