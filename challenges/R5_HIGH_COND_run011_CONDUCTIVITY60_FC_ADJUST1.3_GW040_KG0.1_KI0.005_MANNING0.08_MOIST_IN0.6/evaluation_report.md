# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 00:25:04  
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
| Simulated Peak | **6.0293** m³/s |
| Peak Relative Error | **-42.30%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3016 | Unsatisfactory |
| **R²** | 0.3732 | Linear correlation |
| **RMSE** | 1.7295 m³/s | Average error magnitude |
| **PBIAS** | -0.84% | Overestimation |
| **RSR** | 0.8357 | Standardized RMSE |
| **PeakError** | -42.30% | Peak relative error |
| **VolumeError** | 0.84% | Total volume relative error |
| **TimeToPeakError** | 69.92 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3016)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-0.84%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-42.30%)**: Fair peak simulation.
- **VolumeError (0.84%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_011/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_011/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

