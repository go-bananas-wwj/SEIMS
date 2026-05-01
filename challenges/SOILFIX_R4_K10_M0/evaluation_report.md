# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:28:38  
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
| Simulated Peak | **13.4090** m³/s |
| Peak Relative Error | **28.33%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -2.8850 | Unsatisfactory |
| **R²** | 0.1880 | Linear correlation |
| **RMSE** | 4.0790 m³/s | Average error magnitude |
| **PBIAS** | -69.08% | Overestimation |
| **RSR** | 1.9710 | Standardized RMSE |
| **PeakError** | 28.33% | Peak relative error |
| **VolumeError** | 69.08% | Total volume relative error |
| **TimeToPeakError** | 66.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (-2.8850)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-69.08%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (28.33%)**: Fair peak simulation.
- **VolumeError (69.08%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R4_K10_M0/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R4_K10_M0/evaluation_report.md`

