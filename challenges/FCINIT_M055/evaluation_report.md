# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 06:39:38  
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
| Simulated Peak | **16.6012** m³/s |
| Peak Relative Error | **58.88%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -3.4181 | Unsatisfactory |
| **R²** | 0.1435 | Linear correlation |
| **RMSE** | 4.3499 m³/s | Average error magnitude |
| **PBIAS** | 54.68% | Underestimation |
| **RSR** | 2.1019 | Standardized RMSE |
| **PeakError** | 58.88% | Peak relative error |
| **VolumeError** | -54.68% | Total volume relative error |
| **TimeToPeakError** | 58.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (-3.4181)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (54.68%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (58.88%)**: Poor peak simulation.
- **VolumeError (-54.68%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/FCINIT_M055/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/FCINIT_M055/evaluation_report.md`

