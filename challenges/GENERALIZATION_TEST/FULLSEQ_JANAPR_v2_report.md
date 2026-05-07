# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-05-07 15:58:57  
**Basin**: Andrews Forest (30m resolution)  
**Mode**: STORM (timestep = 300s)  
**Period**: 2015-02-01 ~ 2015-02-16  
**Outlet Station ID**: 1  
**Aligned Data Points**: 32702

---

## 1. Peak Flow

| Item | Value |
|---|---|
| Observed Peak | **15.8858** m³/s |
| Simulated Peak | **7.0034** m³/s |
| Peak Relative Error | **-55.91%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.3827 | Unsatisfactory |
| **R²** | 0.4339 | Linear correlation |
| **RMSE** | 1.4186 m³/s | Average error magnitude |
| **PBIAS** | 15.61% | Underestimation |
| **RSR** | 0.7857 | Standardized RMSE |
| **PeakError** | -55.91% | Peak relative error |
| **VolumeError** | -15.61% | Total volume relative error |
| **TimeToPeakError** | 20.75 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.3827)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (15.61%)**: Model shows overall underestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-55.91%)**: Poor peak simulation.
- **VolumeError (-15.61%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-FULLSEQ_JANAPR--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP-FULLSEQ_JANAPR--/evaluation_report.md`

