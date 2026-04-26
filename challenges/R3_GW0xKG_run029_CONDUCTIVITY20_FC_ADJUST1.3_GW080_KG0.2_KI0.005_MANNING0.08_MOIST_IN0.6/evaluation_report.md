# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:56:31  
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
| Simulated Peak | **7.3758** m³/s |
| Peak Relative Error | **-29.41%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.1344 | Unsatisfactory |
| **R²** | 0.3352 | Linear correlation |
| **RMSE** | 2.2041 m³/s | Average error magnitude |
| **PBIAS** | -28.15% | Overestimation |
| **RSR** | 1.0651 | Standardized RMSE |
| **PeakError** | -29.41% | Peak relative error |
| **VolumeError** | 28.15% | Total volume relative error |
| **TimeToPeakError** | 68.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.1344)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-28.15%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-29.41%)**: Fair peak simulation.
- **VolumeError (28.15%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_013/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_013/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

