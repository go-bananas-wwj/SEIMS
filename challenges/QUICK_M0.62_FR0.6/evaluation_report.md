# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:23:32  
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
| Simulated Peak | **8.3959** m³/s |
| Peak Relative Error | **-19.65%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.1486 | Unsatisfactory |
| **R²** | 0.3235 | Linear correlation |
| **RMSE** | 2.2179 m³/s | Average error magnitude |
| **PBIAS** | -28.85% | Overestimation |
| **RSR** | 1.0717 | Standardized RMSE |
| **PeakError** | -19.65% | Peak relative error |
| **VolumeError** | 28.85% | Total volume relative error |
| **TimeToPeakError** | -2.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.1486)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-28.85%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-19.65%)**: Good peak simulation.
- **VolumeError (28.85%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.62_FR0.6/hydrograph_comparison.png`
- This report: `QUICK_M0.62_FR0.6/evaluation_report.md`

