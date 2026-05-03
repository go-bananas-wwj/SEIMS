# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 10:13:15  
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
| Simulated Peak | **9.7955** m³/s |
| Peak Relative Error | **-6.25%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.9630 | Unsatisfactory |
| **R²** | 0.2690 | Linear correlation |
| **RMSE** | 2.8995 m³/s | Average error magnitude |
| **PBIAS** | -45.66% | Overestimation |
| **RSR** | 1.4011 | Standardized RMSE |
| **PeakError** | -6.25% | Peak relative error |
| **VolumeError** | 45.66% | Total volume relative error |
| **TimeToPeakError** | -2.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.9630)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-45.66%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-6.25%)**: Good peak simulation.
- **VolumeError (45.66%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M025_C100--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M025_C100--/evaluation_report.md`

