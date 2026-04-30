# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-30 21:52:12  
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
| Simulated Peak | **9.1683** m³/s |
| Peak Relative Error | **-12.26%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.4137 | Unsatisfactory |
| **R²** | 0.4156 | Linear correlation |
| **RMSE** | 1.5846 m³/s | Average error magnitude |
| **PBIAS** | 1.22% | Underestimation |
| **RSR** | 0.7657 | Standardized RMSE |
| **PeakError** | -12.26% | Peak relative error |
| **VolumeError** | -1.22% | Total volume relative error |
| **TimeToPeakError** | 7.67 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.4137)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (1.22%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-12.26%)**: Good peak simulation.
- **VolumeError (-1.22%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/evaluation_report.md`

