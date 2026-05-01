# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:22:54  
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
| Simulated Peak | **5.2018** m³/s |
| Peak Relative Error | **-50.22%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.0087 | Unsatisfactory |
| **R²** | 0.4843 | Linear correlation |
| **RMSE** | 2.0604 m³/s | Average error magnitude |
| **PBIAS** | 24.64% | Underestimation |
| **RSR** | 0.9956 | Standardized RMSE |
| **PeakError** | -50.22% | Peak relative error |
| **VolumeError** | -24.64% | Total volume relative error |
| **TimeToPeakError** | 60.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.0087)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (24.64%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-50.22%)**: Poor peak simulation.
- **VolumeError (-24.64%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.55_FR0.7/hydrograph_comparison.png`
- This report: `QUICK_M0.55_FR0.7/evaluation_report.md`

