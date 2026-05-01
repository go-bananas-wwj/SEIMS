# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:59:10  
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
| Simulated Peak | **7.0661** m³/s |
| Peak Relative Error | **-32.38%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2287 | Unsatisfactory |
| **R²** | 0.4020 | Linear correlation |
| **RMSE** | 1.8174 m³/s | Average error magnitude |
| **PBIAS** | 15.98% | Underestimation |
| **RSR** | 0.8782 | Standardized RMSE |
| **PeakError** | -32.38% | Peak relative error |
| **VolumeError** | -15.98% | Total volume relative error |
| **TimeToPeakError** | 67.67 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2287)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (15.98%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-32.38%)**: Fair peak simulation.
- **VolumeError (-15.98%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.60_F0.50/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.60_F0.50/evaluation_report.md`

