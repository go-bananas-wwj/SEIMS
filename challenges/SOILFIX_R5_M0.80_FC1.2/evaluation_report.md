# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:39:10  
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
| Simulated Peak | **10.6778** m³/s |
| Peak Relative Error | **2.19%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.8239 | Unsatisfactory |
| **R²** | 0.0527 | Linear correlation |
| **RMSE** | 2.7948 m³/s | Average error magnitude |
| **PBIAS** | -33.15% | Overestimation |
| **RSR** | 1.3505 | Standardized RMSE |
| **PeakError** | 2.19% | Peak relative error |
| **VolumeError** | 33.15% | Total volume relative error |
| **TimeToPeakError** | 6.17 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.8239)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-33.15%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (2.19%)**: Good peak simulation.
- **VolumeError (33.15%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.80_FC1.2/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.80_FC1.2/evaluation_report.md`

