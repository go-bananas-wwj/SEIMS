# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:13:22  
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
| Simulated Peak | **6.5127** m³/s |
| Peak Relative Error | **-37.67%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.0509 | Unsatisfactory |
| **R²** | 0.5543 | Linear correlation |
| **RMSE** | 2.0161 m³/s | Average error magnitude |
| **PBIAS** | -18.28% | Overestimation |
| **RSR** | 0.9742 | Standardized RMSE |
| **PeakError** | -37.67% | Peak relative error |
| **VolumeError** | 18.28% | Total volume relative error |
| **TimeToPeakError** | 65.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.0509)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-18.28%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-37.67%)**: Fair peak simulation.
- **VolumeError (18.28%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_011/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_011/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

