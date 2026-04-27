# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 01:12:49  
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
| Simulated Peak | **5.1428** m³/s |
| Peak Relative Error | **-50.78%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.1869 | Unsatisfactory |
| **R²** | 0.3652 | Linear correlation |
| **RMSE** | 1.8661 m³/s | Average error magnitude |
| **PBIAS** | 10.98% | Underestimation |
| **RSR** | 0.9017 | Standardized RMSE |
| **PeakError** | -50.78% | Peak relative error |
| **VolumeError** | -10.98% | Total volume relative error |
| **TimeToPeakError** | 68.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.1869)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (10.98%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-50.78%)**: Poor peak simulation.
- **VolumeError (-10.98%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_uf_test_0585/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_uf_test_0585/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

