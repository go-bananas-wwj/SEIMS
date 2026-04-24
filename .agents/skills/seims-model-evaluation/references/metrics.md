# Hydrological Model Evaluation Metrics

## Nash-Sutcliffe Efficiency (NSE)
- **Range**: -∞ to 1
- **Excellent**: > 0.75
- **Good**: 0.5 – 0.75
- **Acceptable**: 0.0 – 0.5
- **Unsatisfactory**: < 0
- **Formula**: NSE = 1 − Σ(Q_sim − Q_obs)² / Σ(Q_obs − Q̄_obs)²

## Coefficient of Determination (R²)
- **Range**: 0 to 1
- **Interpretation**: Square of Pearson correlation; measures linear association.
- **Caveat**: High R² can coexist with poor NSE if bias is large.

## Root Mean Square Error (RMSE)
- **Unit**: Same as discharge (m³/s)
- **Interpretation**: Average magnitude of prediction error.
- **Lower is better**.

## Percent Bias (PBIAS)
- **Range**: -∞ to +∞
- **Very good**: |PBIAS| < 10%
- **Acceptable**: |PBIAS| < 25%
- **Formula**: PBIAS = 100 × Σ(Q_obs − Q_sim) / Σ(Q_obs)
- **Sign**: Positive = model underestimates; Negative = model overestimates.

## Ratio of RMSE to Standard Deviation (RSR)
- **Range**: 0 to +∞
- **Excellent**: < 0.5
- **Good**: 0.5 – 0.6
- **Acceptable**: 0.6 – 0.7
- **Unsatisfactory**: > 0.7
- **Formula**: RSR = RMSE / σ(Q_obs)

## Peak Error
- **Unit**: %
- **Formula**: 100 × (Q_sim_peak − Q_obs_peak) / Q_obs_peak
- **Acceptable**: < 20%

## Volume Error
- **Unit**: %
- **Formula**: 100 × (ΣQ_sim − ΣQ_obs) / ΣQ_obs
- **Acceptable**: < 20%

## Time-to-Peak Error (TTP)
- **Unit**: hours
- **Formula**: t_peak_sim − t_peak_obs
- **Acceptable**: < 6 h for storm events
