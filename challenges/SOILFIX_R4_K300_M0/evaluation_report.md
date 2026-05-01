# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 11:27:49  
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
| Simulated Peak | **6.1905** m³/s |
| Peak Relative Error | **-40.75%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.0066 | Unsatisfactory |
| **R²** | 0.2985 | Linear correlation |
| **RMSE** | 2.0763 m³/s | Average error magnitude |
| **PBIAS** | 22.65% | Underestimation |
| **RSR** | 1.0033 | Standardized RMSE |
| **PeakError** | -40.75% | Peak relative error |
| **VolumeError** | -22.65% | Total volume relative error |
| **TimeToPeakError** | 67.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.0066)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (22.65%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-40.75%)**: Fair peak simulation.
- **VolumeError (-22.65%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R4_K300_M0/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R4_K300_M0/evaluation_report.md`

