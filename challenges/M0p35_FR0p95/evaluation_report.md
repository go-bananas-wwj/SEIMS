# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 15:01:07  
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
| Simulated Peak | **11.5027** m³/s |
| Peak Relative Error | **10.08%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -2.6362 | Unsatisfactory |
| **R²** | 0.2141 | Linear correlation |
| **RMSE** | 3.9462 m³/s | Average error magnitude |
| **PBIAS** | -68.24% | Overestimation |
| **RSR** | 1.9069 | Standardized RMSE |
| **PeakError** | 10.08% | Peak relative error |
| **VolumeError** | 68.24% | Total volume relative error |
| **TimeToPeakError** | -2.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (-2.6362)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-68.24%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (10.08%)**: Good peak simulation.
- **VolumeError (68.24%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M0p35_FR0p95--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M0p35_FR0p95--/evaluation_report.md`

