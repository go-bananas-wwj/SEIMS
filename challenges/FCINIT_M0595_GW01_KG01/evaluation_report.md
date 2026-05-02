# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 06:50:25  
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
| Simulated Peak | **17.0933** m³/s |
| Peak Relative Error | **63.59%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -2.9719 | Unsatisfactory |
| **R²** | 0.1308 | Linear correlation |
| **RMSE** | 4.1244 m³/s | Average error magnitude |
| **PBIAS** | 42.93% | Underestimation |
| **RSR** | 1.9930 | Standardized RMSE |
| **PeakError** | 63.59% | Peak relative error |
| **VolumeError** | -42.93% | Total volume relative error |
| **TimeToPeakError** | 58.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (-2.9719)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (42.93%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (63.59%)**: Poor peak simulation.
- **VolumeError (-42.93%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/challenges/FCINIT_M0595_GW01_KG01/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/challenges/FCINIT_M0595_GW01_KG01/evaluation_report.md`

