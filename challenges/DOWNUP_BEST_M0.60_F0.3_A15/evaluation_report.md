# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 15:32:31  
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
| Simulated Peak | **5.7377** m³/s |
| Peak Relative Error | **-45.09%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.2895 | Unsatisfactory |
| **R²** | 0.4226 | Linear correlation |
| **RMSE** | 1.7444 m³/s | Average error magnitude |
| **PBIAS** | 5.20% | Underestimation |
| **RSR** | 0.8429 | Standardized RMSE |
| **PeakError** | -45.09% | Peak relative error |
| **VolumeError** | -5.20% | Total volume relative error |
| **TimeToPeakError** | 69.00 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.2895)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (5.20%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-45.09%)**: Fair peak simulation.
- **VolumeError (-5.20%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-downup_best--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-downup_best--/evaluation_report.md`

