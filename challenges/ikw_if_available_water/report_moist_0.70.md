# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-28 12:45:00  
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
| Simulated Peak | **11.5898** m³/s |
| Peak Relative Error | **10.92%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | -4.8471 | Unsatisfactory |
| **R²** | 0.4175 | Linear correlation |
| **RMSE** | 5.0042 m³/s | Average error magnitude |
| **PBIAS** | -96.55% | Overestimation |
| **RSR** | 2.4181 | Standardized RMSE |
| **PeakError** | 10.92% | Peak relative error |
| **VolumeError** | 96.55% | Total volume relative error |
| **TimeToPeakError** | 68.25 h | Peak timing difference |

## 3. Interpretation

- **NSE (-4.8471)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-96.55%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (10.92%)**: Good peak simulation.
- **VolumeError (96.55%)**: Poor total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

