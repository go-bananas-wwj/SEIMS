# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation

**Generated**: 2026-04-27 14:30:42  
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
| Simulated Peak | **6.9975** m³/s |
| Peak Relative Error | **-33.03%** |

## 2. Statistical Metrics

| Metric | Value | Interpretation |
|---|---|---|
| **NSE** | 0.1985 | Unsatisfactory |
| **R²** | 0.4142 | Linear correlation |
| **RMSE** | 1.8527 m³/s | Average error magnitude |
| **PBIAS** | -16.58% | Overestimation |
| **RSR** | 0.8953 | Standardized RMSE |
| **PeakError** | -33.03% | Peak relative error |
| **VolumeError** | 16.58% | Total volume relative error |
| **TimeToPeakError** | 68.50 h | Peak timing difference |

## 3. Interpretation

- **NSE (0.1985)**: Unsatisfactory. NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.
- **PBIAS (-16.58%)**: Model shows overall overestimation of total runoff. |PBIAS| < 10% is very good, < 25% is acceptable.
- **PeakError (-33.03%)**: Fair peak simulation.
- **VolumeError (16.58%)**: Good total volume simulation.

## 4. Generated Files

- Hydrograph plot: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_UPDOWN-scan_000_M0.60_F0.3_A15--/hydrograph_comparison.png`
- This report: `/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_UPDOWN-scan_000_M0.60_F0.3_A15--/evaluation_report.md`

