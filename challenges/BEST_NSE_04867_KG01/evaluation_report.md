# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-04 10:24:52  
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
| Simulated Peak | **7.8024** m³/s |
| Peak Relative Error | **-25.33%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.4867 | Unsatisfactory |
| **R²** | 0.5099 | Linear correlation |
| **RMSE** | 1.4827 m³/s | Average error magnitude |
| **PBIAS** | -2.21% | Overestimation |
| **RSR** | 0.7165 | Standardized RMSE |
| **PeakError** | -25.33% | Peak relative error |
| **VolumeError** | 2.21% | Total volume relative error |
| **TimeToPeakError** | 60.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.4867)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-2.21%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-25.33%)**: Fair peak simulation.
- **VolumeError (2.21%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-KG0.100_FINE--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-KG0.100_FINE--/evaluation_report.md`

