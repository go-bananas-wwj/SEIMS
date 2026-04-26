# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:56:59  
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
| Simulated Peak | **4.0511** m³/s |
| Peak Relative Error | **-61.23%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.3396 | Unsatisfactory |
| **R²** | 0.5127 | Linear correlation |
| **RMSE** | 2.3953 m³/s | Average error magnitude |
| **PBIAS** | 28.50% | Underestimation |
| **RSR** | 1.1574 | Standardized RMSE |
| **PeakError** | -61.23% | Peak relative error |
| **VolumeError** | -28.50% | Total volume relative error |
| **TimeToPeakError** | 66.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.3396)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (28.50%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-61.23%)**: Poor peak simulation.
- **VolumeError (-28.50%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_014/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_014/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

