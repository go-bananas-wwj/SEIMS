# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 10:05:27  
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
| Simulated Peak | **9.2304** m³/s |
| Peak Relative Error | **-11.66%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.0121 | Unsatisfactory |
| **R²** | 0.3190 | Linear correlation |
| **RMSE** | 2.9355 m³/s | Average error magnitude |
| **PBIAS** | -48.50% | Overestimation |
| **RSR** | 1.4185 | Standardized RMSE |
| **PeakError** | -11.66% | Peak relative error |
| **VolumeError** | 48.50% | Total volume relative error |
| **TimeToPeakError** | -2.42 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.0121)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-48.50%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-11.66%)**: Good peak simulation.
- **VolumeError (48.50%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

