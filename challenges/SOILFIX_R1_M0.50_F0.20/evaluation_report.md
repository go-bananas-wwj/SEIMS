# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:42:13  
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
| Simulated Peak | **4.5301** m³/s |
| Peak Relative Error | **-56.65%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.5025 | Unsatisfactory |
| **R²** | 0.6051 | Linear correlation |
| **RMSE** | 3.2737 m³/s | Average error magnitude |
| **PBIAS** | 56.79% | Underestimation |
| **RSR** | 1.5819 | Standardized RMSE |
| **PeakError** | -56.65% | Peak relative error |
| **VolumeError** | -56.79% | Total volume relative error |
| **TimeToPeakError** | 68.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.5025)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (56.79%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-56.65%)**: Poor peak simulation.
- **VolumeError (-56.79%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.50_F0.20/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.50_F0.20/evaluation_report.md`

