# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:39:08  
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
| Simulated Peak | **10.0771** m³/s |
| Peak Relative Error | **-3.56%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.5629 | Unsatisfactory |
| **R²** | 0.0661 | Linear correlation |
| **RMSE** | 2.5872 m³/s | Average error magnitude |
| **PBIAS** | -28.62% | Overestimation |
| **RSR** | 1.2502 | Standardized RMSE |
| **PeakError** | -3.56% | Peak relative error |
| **VolumeError** | 28.62% | Total volume relative error |
| **TimeToPeakError** | 6.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.5629)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-28.62%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-3.56%)**: Good peak simulation.
- **VolumeError (28.62%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.75_FC1.2/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R5_M0.75_FC1.2/evaluation_report.md`

