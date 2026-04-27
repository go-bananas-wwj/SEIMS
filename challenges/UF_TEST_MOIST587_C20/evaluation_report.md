# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 01:18:52  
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
| Simulated Peak | **5.2466** m³/s |
| Peak Relative Error | **-49.79%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2129 | Unsatisfactory |
| **R²** | 0.3843 | Linear correlation |
| **RMSE** | 1.8360 m³/s | Average error magnitude |
| **PBIAS** | 9.36% | Underestimation |
| **RSR** | 0.8872 | Standardized RMSE |
| **PeakError** | -49.79% | Peak relative error |
| **VolumeError** | -9.36% | Total volume relative error |
| **TimeToPeakError** | 68.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2129)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (9.36%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-49.79%)**: Fair peak simulation.
- **VolumeError (-9.36%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_uf_test_0587/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_uf_test_0587/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

