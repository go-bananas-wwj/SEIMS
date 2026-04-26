# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:06:05  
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
| Simulated Peak | **4.1283** m³/s |
| Peak Relative Error | **-60.49%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.0183 | Unsatisfactory |
| **R²** | 0.2092 | Linear correlation |
| **RMSE** | 2.9400 m³/s | Average error magnitude |
| **PBIAS** | 45.58% | Underestimation |
| **RSR** | 1.4207 | Standardized RMSE |
| **PeakError** | -60.49% | Peak relative error |
| **VolumeError** | -45.58% | Total volume relative error |
| **TimeToPeakError** | 72.17 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.0183)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (45.58%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-60.49%)**: Poor peak simulation.
- **VolumeError (-45.58%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_010/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_010/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

