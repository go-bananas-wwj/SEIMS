# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-26 17:10:25  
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
| Simulated Peak | **8.9703** m³/s |
| Peak Relative Error | **-14.15%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.9894 | Unsatisfactory |
| **R²** | 0.4470 | Linear correlation |
| **RMSE** | 3.5781 m³/s | Average error magnitude |
| **PBIAS** | -64.15% | Overestimation |
| **RSR** | 1.7290 | Standardized RMSE |
| **PeakError** | -14.15% | Peak relative error |
| **VolumeError** | 64.15% | Total volume relative error |
| **TimeToPeakError** | 5.58 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.9894)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-64.15%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-14.15%)**: Good peak simulation.
- **VolumeError (64.15%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

