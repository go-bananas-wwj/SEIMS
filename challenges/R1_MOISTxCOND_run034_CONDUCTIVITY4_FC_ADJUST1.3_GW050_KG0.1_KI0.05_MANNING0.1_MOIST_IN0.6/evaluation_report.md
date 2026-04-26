# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 23:11:54  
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
| Simulated Peak | **5.1451** m³/s |
| Peak Relative Error | **-50.76%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.2988 | Unsatisfactory |
| **R²** | 0.2380 | Linear correlation |
| **RMSE** | 2.3585 m³/s | Average error magnitude |
| **PBIAS** | 27.22% | Underestimation |
| **RSR** | 1.1397 | Standardized RMSE |
| **PeakError** | -50.76% | Peak relative error |
| **VolumeError** | -27.22% | Total volume relative error |
| **TimeToPeakError** | 71.67 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.2988)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (27.22%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-50.76%)**: Poor peak simulation.
- **VolumeError (-27.22%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_run_002/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

