# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 15:00:45  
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
| Simulated Peak | **7.4810** m³/s |
| Peak Relative Error | **-28.40%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3727 | Unsatisfactory |
| **R²** | 0.4326 | Linear correlation |
| **RMSE** | 1.6391 m³/s | Average error magnitude |
| **PBIAS** | -8.44% | Overestimation |
| **RSR** | 0.7920 | Standardized RMSE |
| **PeakError** | -28.40% | Peak relative error |
| **VolumeError** | 8.44% | Total volume relative error |
| **TimeToPeakError** | -2.08 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3727)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-8.44%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-28.40%)**: Fair peak simulation.
- **VolumeError (8.44%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M0p15_FR0p95--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M0p15_FR0p95--/evaluation_report.md`

