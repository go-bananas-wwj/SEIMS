import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ============================================================
# 1. Read simulated discharge (filter empty lines)
# ============================================================
sim_file = '/workspace/SEIMS/data/youwuzhen/demo_youwuzhen30m_model/storm/OUTPUT_MFDMD_DOWNUP-0-/Q.txt'
rows = []
with open(sim_file, 'r') as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith('Subbasin'):
            continue
        parts = line.split()
        if len(parts) >= 3:
            rows.append(parts[:3])

sim = pd.DataFrame(rows, columns=['date','time','Q_sim'])
sim['Q_sim'] = sim['Q_sim'].astype(float)
sim['datetime'] = pd.to_datetime(sim['date'] + ' ' + sim['time'])

# ============================================================
# 2. Read observed discharge
# ============================================================
obs_file = '/workspace/SEIMS/data/youwuzhen/data_prepare/observed/observed_Q_storm.csv'
obs = pd.read_csv(obs_file, skiprows=3, header=None, names=['StationID','DATETIME','Type','Q_obs'])
obs['datetime'] = pd.to_datetime(obs['DATETIME'])
obs['Q_obs'] = obs['Q_obs'].astype(float)

# Filter to storm event period
start_dt = sim['datetime'].min()
end_dt = sim['datetime'].max()
obs_storm = obs[(obs['datetime'] >= start_dt) & (obs['datetime'] <= end_dt)].copy()

print(f"Simulation period: {start_dt} ~ {end_dt}")
print(f"Simulated points: {len(sim)}")
print(f"Observed points in storm period: {len(obs_storm)}")

# ============================================================
# 3. Compute metrics on aligned data
# ============================================================
merged = pd.merge_asof(
    sim.sort_values('datetime'),
    obs_storm.sort_values('datetime'),
    on='datetime',
    direction='nearest',
    tolerance=pd.Timedelta('30min')
)
merged = merged.dropna(subset=['Q_sim', 'Q_obs'])

q_sim = merged['Q_sim'].values
q_obs = merged['Q_obs'].values

if len(q_obs) > 0:
    mean_obs = np.mean(q_obs)
    nse = 1 - np.sum((q_sim - q_obs)**2) / np.sum((q_obs - mean_obs)**2)
    bias = (np.mean(q_sim) - np.mean(q_obs)) / mean_obs * 100
    rmse = np.sqrt(np.mean((q_sim - q_obs)**2))
    peak_error = (np.max(q_sim) - np.max(q_obs)) / np.max(q_obs) * 100
    
    print(f"\nMetrics (aligned {len(q_obs)} points):")
    print(f"  NSE        = {nse:.3f}")
    print(f"  Bias       = {bias:.1f}%")
    print(f"  RMSE       = {rmse:.4f} m³/s")
    print(f"  Peak Error = {peak_error:.1f}%")
    print(f"  Sim Peak   = {np.max(q_sim):.4f} m³/s")
    print(f"  Obs Peak   = {np.max(q_obs):.4f} m³/s")
else:
    nse = bias = rmse = peak_error = None
    print("Warning: no aligned observation points found!")

# ============================================================
# 4. Plot main comparison
# ============================================================
fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(sim['datetime'], sim['Q_sim'], 'b-', linewidth=1.5, label='Simulated', alpha=0.9)

if len(obs_storm) > 0:
    ax.plot(obs_storm['datetime'], obs_storm['Q_obs'], 'ro', markersize=5, label='Observed', zorder=5)

ax.set_xlabel('Time (UTC)', fontsize=12)
ax.set_ylabel('Discharge (m³/s)', fontsize=12)
ax.set_title('Storm Event Hydrograph: Simulated vs Observed\n'
             f'Youwuzhen 2015-09-19 08:45 ~ 2015-09-20 07:30  (5-min timestep)',
             fontsize=13, fontweight='bold')
ax.legend(loc='upper left', fontsize=11)
ax.grid(True, alpha=0.3)

if nse is not None:
    textstr = (f"NSE = {nse:.3f}\n"
               f"Bias = {bias:.1f}%\n"
               f"RMSE = {rmse:.3f} m³/s\n"
               f"Peak Error = {peak_error:.1f}%\n"
               f"Obs Peak = {np.max(q_obs):.2f} m³/s\n"
               f"Sim Peak = {np.max(q_sim):.2f} m³/s")
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
    ax.text(0.98, 0.98, textstr, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', horizontalalignment='right', bbox=props)

plt.xticks(rotation=20)
plt.tight_layout()

outfile = '/workspace/SEIMS/hydrograph_comparison.png'
plt.savefig(outfile, dpi=200, bbox_inches='tight')
print(f"\nPlot saved to: {outfile}")

# ============================================================
# 5. Zoomed plot (simulated scale)
# ============================================================
if nse is not None and np.max(q_obs) > 5 * np.max(q_sim):
    fig2, ax2 = plt.subplots(figsize=(14, 6))
    ax2.plot(sim['datetime'], sim['Q_sim'], 'b-', linewidth=1.5, label='Simulated', alpha=0.9)
    ax2.set_xlabel('Time (UTC)', fontsize=12)
    ax2.set_ylabel('Discharge (m³/s)', fontsize=12)
    ax2.set_title('Storm Event Hydrograph (Simulated Scale)\n'
                  'Note: Observed peak (~2.5 m³/s) is ~50× larger and off this scale',
                  fontsize=13, fontweight='bold')
    ax2.legend(loc='upper left', fontsize=11)
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(0, max(np.max(q_sim) * 1.5, 0.1))
    props2 = dict(boxstyle='round', facecolor='lightblue', alpha=0.8)
    ax2.text(0.98, 0.98, f"Zoomed to simulated scale\nSim Peak = {np.max(q_sim):.4f} m³/s\nObs Peak = {np.max(q_obs):.2f} m³/s",
             transform=ax2.transAxes, fontsize=10,
             verticalalignment='top', horizontalalignment='right', bbox=props2)
    plt.xticks(rotation=20)
    plt.tight_layout()
    outfile2 = '/workspace/SEIMS/hydrograph_comparison_zoomed.png'
    plt.savefig(outfile2, dpi=200, bbox_inches='tight')
    print(f"Zoomed plot saved to: {outfile2}")

