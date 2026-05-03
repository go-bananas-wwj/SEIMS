# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-02 15:00:56  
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
| Simulated Peak | **10.0245** m³/s |
| Peak Relative Error | **-4.06%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -1.0046 | Unsatisfactory |
| **R²** | 0.2648 | Linear correlation |
| **RMSE** | 2.9300 m³/s | Average error magnitude |
| **PBIAS** | -46.16% | Overestimation |
| **RSR** | 1.4158 | Standardized RMSE |
| **PeakError** | -4.06% | Peak relative error |
| **VolumeError** | 46.16% | Total volume relative error |
| **TimeToPeakError** | -2.33 h | Peak timing difference |

## 3. Interpretation

- **NSE (-1.0046)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-46.16%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-4.06%)**: Good peak simulation.
- **VolumeError (46.16%)**: Fair total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M0p25_FR0p95--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-M0p25_FR0p95--/evaluation_report.md`

