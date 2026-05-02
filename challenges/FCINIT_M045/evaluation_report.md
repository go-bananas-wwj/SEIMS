# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 06:34:27  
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
| Simulated Peak | **16.9068** m³/s |
| Peak Relative Error | **61.80%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -3.4739 | Unsatisfactory |
| **R²** | 0.1454 | Linear correlation |
| **RMSE** | 4.3773 m³/s | Average error magnitude |
| **PBIAS** | 55.24% | Underestimation |
| **RSR** | 2.1152 | Standardized RMSE |
| **PeakError** | 61.80% | Peak relative error |
| **VolumeError** | -55.24% | Total volume relative error |
| **TimeToPeakError** | 57.92 h | Peak timing difference |

## 3. Interpretation

- **NSE (-3.4739)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (55.24%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (61.80%)**: Poor peak simulation.
- **VolumeError (-55.24%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/FCINIT_M045/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/FCINIT_M045/evaluation_report.md`

