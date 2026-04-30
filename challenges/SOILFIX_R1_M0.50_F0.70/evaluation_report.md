# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:42:10  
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
| Simulated Peak | **5.0242** m³/s |
| Peak Relative Error | **-51.92%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.3651 | Unsatisfactory |
| **R²** | 0.5934 | Linear correlation |
| **RMSE** | 3.1826 m³/s | Average error magnitude |
| **PBIAS** | 55.33% | Underestimation |
| **RSR** | 1.5379 | Standardized RMSE |
| **PeakError** | -51.92% | Peak relative error |
| **VolumeError** | -55.33% | Total volume relative error |
| **TimeToPeakError** | 68.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.3651)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (55.33%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-51.92%)**: Poor peak simulation.
- **VolumeError (-55.33%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.50_F0.70/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.50_F0.70/evaluation_report.md`

