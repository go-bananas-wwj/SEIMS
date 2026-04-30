# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:12:08  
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
| Simulated Peak | **11.3597** m³/s |
| Peak Relative Error | **8.72%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.6333 | Unsatisfactory |
| **R²** | 0.2248 | Linear correlation |
| **RMSE** | 3.3582 m³/s | Average error magnitude |
| **PBIAS** | 49.20% | Underestimation |
| **RSR** | 1.6227 | Standardized RMSE |
| **PeakError** | 8.72% | Peak relative error |
| **VolumeError** | -49.20% | Total volume relative error |
| **TimeToPeakError** | 67.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.6333)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (49.20%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (8.72%)**: Good peak simulation.
- **VolumeError (-49.20%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R3_G10.0_K0.01/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R3_G10.0_K0.01/evaluation_report.md`

