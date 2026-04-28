# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-28 23:55:52  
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
| Simulated Peak | **7.9198** m³/s |
| Peak Relative Error | **-24.20%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -0.0561 | Unsatisfactory |
| **R²** | 0.5721 | Linear correlation |
| **RMSE** | 2.1267 m³/s | Average error magnitude |
| **PBIAS** | -30.92% | Overestimation |
| **RSR** | 1.0277 | Standardized RMSE |
| **PeakError** | -24.20% | Peak relative error |
| **VolumeError** | 30.92% | Total volume relative error |
| **TimeToPeakError** | 68.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (-0.0561)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-30.92%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-24.20%)**: Fair peak simulation.
- **VolumeError (30.92%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

