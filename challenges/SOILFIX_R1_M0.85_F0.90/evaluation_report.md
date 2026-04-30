# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 10:42:25  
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
| Simulated Peak | **12.8757** m³/s |
| Peak Relative Error | **23.23%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2380 | Unsatisfactory |
| **R²** | 0.3780 | Linear correlation |
| **RMSE** | 1.8065 m³/s | Average error magnitude |
| **PBIAS** | -8.40% | Overestimation |
| **RSR** | 0.8729 | Standardized RMSE |
| **PeakError** | 23.23% | Peak relative error |
| **VolumeError** | 8.40% | Total volume relative error |
| **TimeToPeakError** | 5.92 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2380)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-8.40%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (23.23%)**: Fair peak simulation.
- **VolumeError (8.40%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.85_F0.90/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/SOILFIX_R1_M0.85_F0.90/evaluation_report.md`

