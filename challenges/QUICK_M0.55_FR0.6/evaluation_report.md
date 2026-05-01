# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-01 15:22:50  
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
| Simulated Peak | **5.0280** m³/s |
| Peak Relative Error | **-51.88%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.0095 | Unsatisfactory |
| **R²** | 0.4907 | Linear correlation |
| **RMSE** | 2.0793 m³/s | Average error magnitude |
| **PBIAS** | 25.02% | Underestimation |
| **RSR** | 1.0047 | Standardized RMSE |
| **PeakError** | -51.88% | Peak relative error |
| **VolumeError** | -25.02% | Total volume relative error |
| **TimeToPeakError** | 60.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.0095)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (25.02%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-51.88%)**: Poor peak simulation.
- **VolumeError (-25.02%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `QUICK_M0.55_FR0.6/hydrograph_comparison.png`
- This report: `QUICK_M0.55_FR0.6/evaluation_report.md`

