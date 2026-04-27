# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 00:59:09  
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
| Simulated Peak | **4.9515** m³/s |
| Peak Relative Error | **-52.61%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.1211 | Unsatisfactory |
| **R²** | 0.3275 | Linear correlation |
| **RMSE** | 1.9402 m³/s | Average error magnitude |
| **PBIAS** | 14.59% | Underestimation |
| **RSR** | 0.9375 | Standardized RMSE |
| **PeakError** | -52.61% | Peak relative error |
| **VolumeError** | -14.59% | Total volume relative error |
| **TimeToPeakError** | 5.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.1211)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (14.59%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-52.61%)**: Poor peak simulation.
- **VolumeError (-14.59%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_ani_test_057/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_ani_test_057/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

