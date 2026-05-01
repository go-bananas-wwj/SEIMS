# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:42:08  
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
| Simulated Peak | **6.4904** m³/s |
| Peak Relative Error | **-37.88%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.0199 | Unsatisfactory |
| **R²** | 0.5356 | Linear correlation |
| **RMSE** | 2.9412 m³/s | Average error magnitude |
| **PBIAS** | 51.09% | Underestimation |
| **RSR** | 1.4212 | Standardized RMSE |
| **PeakError** | -37.88% | Peak relative error |
| **VolumeError** | -51.09% | Total volume relative error |
| **TimeToPeakError** | 67.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.0199)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (51.09%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-37.88%)**: Fair peak simulation.
- **VolumeError (-51.09%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.50_F0.90/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.50_F0.90/evaluation_report.md`

