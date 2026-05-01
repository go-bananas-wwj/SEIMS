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
| Simulated Peak | **10.1261** m³/s |
| Peak Relative Error | **-3.09%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3795 | Unsatisfactory |
| **R²** | 0.4053 | Linear correlation |
| **RMSE** | 1.6302 m³/s | Average error magnitude |
| **PBIAS** | 6.70% | Underestimation |
| **RSR** | 0.7877 | Standardized RMSE |
| **PeakError** | -3.09% | Peak relative error |
| **VolumeError** | -6.70% | Total volume relative error |
| **TimeToPeakError** | 6.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3795)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (6.70%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-3.09%)**: Good peak simulation.
- **VolumeError (-6.70%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.70_F0.70/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R2_M0.70_F0.70/evaluation_report.md`

