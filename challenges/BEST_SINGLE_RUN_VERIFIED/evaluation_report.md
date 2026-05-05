# SingleRun Verification Report

## Date
2026-05-05

## Parameters (Verified Best)
| Parameter | Value | Source |
|-----------|-------|--------|
| ANISOTROPY | 32 | PARAMETERS_SPEC (fixed missing SUB_MODEL) |
| CH_N | 0.85 | PARAMETERS_SPEC |
| CONDUCTIVITY | 15 | PARAMETERS_SPEC |
| FAST_RATIO | 1.00 | PARAMETERS_SPEC |
| FC_ADJUST | 1 | PARAMETERS_SPEC |
| GW0 | 0.5 | PARAMETERS_SPEC |
| KG | 0.10 | PARAMETERS_SPEC |
| KI | 0.007 | PARAMETERS_SPEC |
| K_BLOW | 1 | PARAMETERS_SPEC |
| LAG_SNOW | 0.3 | PARAMETERS_SPEC |
| MACROPORE_FACTOR | 21 | PARAMETERS_SPEC |
| MANNING | 0.03 | PARAMETERS_SPEC |
| MOIST_IN | 0.58 | PARAMETERS_SPEC |
| OL_SPEED_FACTOR | 0.5 | PARAMETERS_SPEC |
| SNO50COV | 0.5 | PARAMETERS_SPEC |
| SNOCOVMX | 20 | PARAMETERS_SPEC |
| T0 | 0.5 | PARAMETERS_SPEC |
| T_SNOW | 0 | PARAMETERS_SPEC |

## Metrics
| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| NSE | **0.7329** | > 0.5 | ✅ Good |
| R2 | 0.7606 | - | - |
| RMSE | 1.0695 | - | - |
| PBIAS | -4.42% | |PBIAS| < 15% | ✅ Good |
| RSR | 0.5168 | - | - |
| PeakError | -22.83% | < 20% | ⚠️ Fair |
| VolumeError | 4.42% | - | - |
| TimeToPeakError | **8.75 h** | < 12h | ✅ Good |

## Root Cause of Previous Mismatch
The SingleRun PARAMETERS_SPEC entry for **ANISOTROPY** was missing the `SUB_MODEL` field.
The C++ query `{"SUB_MODEL": "storm", "TASK": "SingleRun"}` did not match this document,
so ANISOTROPY fell back to the default value (15) from the `PARAMETERS` collection.
After adding `SUB_MODEL: "storm"`, SingleRun produces identical results to task-based runs.

## Configuration
- Model: Andrews Forest 30m
- Mode: Storm (simu_mode=1)
- Flow direction: D8 (fdir_mtd=0)
- Layering: DOWNUP (lyr_mtd=1)
- Threads: 4
- Timestep: 300s
- Modules: SUR_SGA, IKW_OL, IKW_IF, PERCO_DARCY, GW_RSVR, IKW_CH
