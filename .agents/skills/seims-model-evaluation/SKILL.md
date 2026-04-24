---
name: seims-model-evaluation
description: >
  Evaluate SEIMS hydrological model simulation results against observed discharge.
  Computes NSE, R², RMSE, PBIAS, RSR, PeakError, VolumeError, and TimeToPeakError.
  Generates hydrograph comparison plots and Markdown evaluation reports.
  Use when Kimi needs to: (1) assess how well a SEIMS model run matches observations,
  (2) compare simulated vs observed discharge time series, (3) generate model
  performance metrics and visualizations, or (4) diagnose why a simulation is
  overestimating/underestimating peak flow or total volume.
---

# SEIMS Model Evaluation Skill

## Quick Start

Run the standalone evaluation script:

```bash
python .agents/skills/seims-model-evaluation/scripts/evaluate.py \
  --sim /path/to/Q.txt \
  --obs /path/to/observed_Q_storm.csv \
  --station 1 \
  --outdir /path/to/output
```

## Metrics Reference

See [references/metrics.md](references/metrics.md) for definitions and thresholds.

## Typical Workflow

1. **Locate outputs**: Find the `Q.txt` produced by a SEIMS storm run.
2. **Locate observations**: Ensure observed discharge CSV has columns `StationID,DATETIME,Type,VALUE`.
3. **Run evaluation**: Execute the script; it produces `hydrograph_comparison.png` and `evaluation_report.md`.
4. **Interpret**: Check NSE (>0.5 acceptable, >0.75 excellent), PBIAS (<25% acceptable), PeakError.

## Input Formats

### Simulated Q.txt
```
Subbasin: 2

2015-02-05 07:00:00      1.11303592
2015-02-05 07:05:00      1.32693660
...
```

### Observed CSV
```csv
#UTCTIME
#TIMESTEP 300
StationID,DATETIME,Type,VALUE
1,2015-01-01 00:00:00,Q,3.454655284224
```

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| "No aligned points" | Timezone mismatch or different timestep | Check `datetime` parsing; increase merge tolerance |
| PeakError > 300% | Unit mismatch or structural model error | Verify Q.txt units are m³/s; inspect rainfall timing |
| NSE << 0 | Model completely misses event timing | Compare TimeToPeakError; check initial soil moisture |
