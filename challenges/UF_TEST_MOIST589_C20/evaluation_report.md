# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 01:24:59  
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
| Simulated Peak | **5.3585** m³/s |
| Peak Relative Error | **-48.72%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2371 | Unsatisfactory |
| **R²** | 0.4045 | Linear correlation |
| **RMSE** | 1.8076 m³/s | Average error magnitude |
| **PBIAS** | 7.67% | Underestimation |
| **RSR** | 0.8734 | Standardized RMSE |
| **PeakError** | -48.72% | Peak relative error |
| **VolumeError** | -7.67% | Total volume relative error |
| **TimeToPeakError** | 68.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2371)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (7.67%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-48.72%)**: Fair peak simulation.
- **VolumeError (-7.67%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/tmp/seims_uf_test_0589/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/tmp/seims_uf_test_0589/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

