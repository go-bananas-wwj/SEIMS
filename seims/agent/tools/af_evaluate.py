#!/usr/bin/env python3
"""Standalone evaluation script for Andrews_Forest storm simulation."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

# Use English labels to avoid missing font issues
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
from datetime import datetime

import sys

# Auto-detect latest OUTPUT directory
_storm_dir = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm"
_output_dirs = [d for d in os.listdir(_storm_dir) if d.startswith("OUTPUT_") and os.path.isdir(os.path.join(_storm_dir, d))]
_latest_output = max(_output_dirs, key=lambda d: os.path.getmtime(os.path.join(_storm_dir, d))) if _output_dirs else "OUTPUT_D8_DOWNUP--"
_auto_sim = os.path.join(_storm_dir, _latest_output, "Q.txt")
_auto_out = os.path.join(_storm_dir, _latest_output)

if len(sys.argv) >= 4:
    SIM_PATH = sys.argv[1]
    OBS_PATH = sys.argv[2]
    STATION_ID = int(sys.argv[3])
    OUT_DIR = os.path.dirname(SIM_PATH) if len(sys.argv) < 5 else sys.argv[4]
else:
    SIM_PATH = _auto_sim
    OBS_PATH = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
    STATION_ID = 1
    OUT_DIR = _auto_out

REPORT_PATH = os.path.join(OUT_DIR, "evaluation_report.md")
PLOT_PATH = os.path.join(OUT_DIR, "hydrograph_comparison.png")


def read_simulated(path):
    rows = []
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("Subbasin"):
                continue
            parts = line.split()
            if len(parts) < 3:
                continue
            dt_str = parts[0] + " " + parts[1]
            try:
                q = float(parts[2])
                dt = pd.to_datetime(dt_str)
                rows.append((dt, q))
            except Exception:
                continue
    return pd.DataFrame(rows, columns=["datetime", "Q_sim"])


def read_observed(path, station_id=1):
    df = pd.read_csv(path, skiprows=2)
    df = df[df["StationID"] == station_id].copy()
    df["datetime"] = pd.to_datetime(df["DATETIME"])
    df = df.rename(columns={"VALUE": "Q_obs"})
    return df[["datetime", "Q_obs"]].sort_values("datetime").reset_index(drop=True)


def calc_nse(q_sim, q_obs):
    return 1 - np.sum((q_sim - q_obs) ** 2) / np.sum((q_obs - np.mean(q_obs)) ** 2)


def calc_r2(q_sim, q_obs):
    return np.corrcoef(q_sim, q_obs)[0, 1] ** 2


def calc_rmse(q_sim, q_obs):
    return np.sqrt(np.mean((q_sim - q_obs) ** 2))


def calc_pbias(q_sim, q_obs):
    return 100.0 * np.sum(q_obs - q_sim) / np.sum(q_obs)


def calc_rsr(q_sim, q_obs):
    return calc_rmse(q_sim, q_obs) / np.std(q_obs, ddof=0)


def calc_peak_error(q_sim, q_obs):
    return 100.0 * (np.max(q_sim) - np.max(q_obs)) / np.max(q_obs)


def calc_volume_error(q_sim, q_obs):
    return 100.0 * (np.sum(q_sim) - np.sum(q_obs)) / np.sum(q_obs)


def calc_ttp_error(dt_sim, q_sim, dt_obs, q_obs):
    ttp_sim = pd.Timestamp(dt_sim[np.argmax(q_sim)])
    ttp_obs = pd.Timestamp(dt_obs[np.argmax(q_obs)])
    return (ttp_sim - ttp_obs).total_seconds() / 3600.0


def plot_hydrograph(merged, metrics, out_path):
    fig, axes = plt.subplots(2, 1, figsize=(14, 10), gridspec_kw={"height_ratios": [3, 1]})
    ax = axes[0]
    ax.plot(merged["datetime"], merged["Q_obs"], "b-", label="Observed", linewidth=1.5)
    ax.plot(merged["datetime"], merged["Q_sim"], "r--", label="Simulated", linewidth=1.5)
    ax.set_ylabel("Discharge (m³/s)", fontsize=12)
    ax.set_title("Andrews Forest Storm Event - Hydrograph Comparison\n2015-02-01 ~ 2015-02-16 (300s timestep)", fontsize=14)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)

    ax2 = axes[1]
    ax2.scatter(merged["Q_obs"], merged["Q_sim"], s=8, alpha=0.5, c="green")
    qmax = max(merged["Q_obs"].max(), merged["Q_sim"].max()) * 1.05
    ax2.plot([0, qmax], [0, qmax], "k--", linewidth=1)
    ax2.set_xlabel("Observed Discharge (m³/s)", fontsize=12)
    ax2.set_ylabel("Simulated Discharge (m³/s)", fontsize=12)
    ax2.set_title("Scatter Plot (Simulated vs Observed)", fontsize=12)
    ax2.set_xlim(0, qmax)
    ax2.set_ylim(0, qmax)
    ax2.grid(True, alpha=0.3)

    textstr = (
        f"NSE = {metrics['NSE']:.4f}\n"
        f"R² = {metrics['R2']:.4f}\n"
        f"RMSE = {metrics['RMSE']:.4f} m³/s\n"
        f"PBIAS = {metrics['PBIAS']:.2f}%\n"
        f"RSR = {metrics['RSR']:.4f}\n"
        f"PeakError = {metrics['PeakError']:.2f}%\n"
        f"VolumeError = {metrics['VolumeError']:.2f}%\n"
        f"TimeToPeakError = {metrics['TimeToPeakError']:.2f} h"
    )
    props = dict(boxstyle="round", facecolor="wheat", alpha=0.8)
    ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=10,
            verticalalignment="top", bbox=props)

    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    print("[Plot] Saved to %s" % out_path)


def write_report(metrics, sim_peak, obs_peak, aligned_n, out_path):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    nse_label = "Excellent" if metrics['NSE'] > 0.75 else "Good" if metrics['NSE'] > 0.5 else "Unsatisfactory"
    pbias_label = "Underestimation" if metrics['PBIAS'] > 0 else "Overestimation"
    md = (
        "# SEIMS Model Evaluation Report - Andrews Forest Storm Simulation\n\n"
        f"**Generated**: {now}  \n"
        "**Basin**: Andrews Forest (30m resolution)  \n"
        "**Mode**: STORM (timestep = 300s)  \n"
        "**Period**: 2015-02-01 ~ 2015-02-16  \n"
        "**Outlet Station ID**: 1  \n"
        f"**Aligned Data Points**: {aligned_n}\n\n"
        "---\n\n"
        "## 1. Peak Flow\n\n"
        "| Item | Value |\n"
        "|---|---|\n"
        f"| Observed Peak | **{obs_peak:.4f}** m³/s |\n"
        f"| Simulated Peak | **{sim_peak:.4f}** m³/s |\n"
        f"| Peak Relative Error | **{metrics['PeakError']:.2f}%** |\n\n"
        "## 2. Statistical Metrics\n\n"
        "| Metric | Value | Interpretation |\n"
        "|---|---|---|\n"
        f"| **NSE** | {metrics['NSE']:.4f} | {nse_label} |\n"
        f"| **R²** | {metrics['R2']:.4f} | Linear correlation |\n"
        f"| **RMSE** | {metrics['RMSE']:.4f} m³/s | Average error magnitude |\n"
        f"| **PBIAS** | {metrics['PBIAS']:.2f}% | {pbias_label} |\n"
        f"| **RSR** | {metrics['RSR']:.4f} | Standardized RMSE |\n"
        f"| **PeakError** | {metrics['PeakError']:.2f}% | Peak relative error |\n"
        f"| **VolumeError** | {metrics['VolumeError']:.2f}% | Total volume relative error |\n"
        f"| **TimeToPeakError** | {metrics['TimeToPeakError']:.2f} h | Peak timing difference |\n\n"
        "## 3. Interpretation\n\n"
        f"- **NSE ({metrics['NSE']:.4f})**: {nse_label}. "
        f"NSE > 0.75 is excellent, 0.5~0.75 is good, < 0.5 needs improvement.\n"
        f"- **PBIAS ({metrics['PBIAS']:.2f}%)**: Model shows overall {pbias_label.lower()} of total runoff. "
        f"|PBIAS| < 10% is very good, < 25% is acceptable.\n"
        f"- **PeakError ({metrics['PeakError']:.2f}%)**: "
        f"{'Good' if abs(metrics['PeakError']) < 20 else 'Fair' if abs(metrics['PeakError']) < 50 else 'Poor'} peak simulation.\n"
        f"- **VolumeError ({metrics['VolumeError']:.2f}%)**: "
        f"{'Good' if abs(metrics['VolumeError']) < 20 else 'Fair' if abs(metrics['VolumeError']) < 50 else 'Poor'} total volume simulation.\n\n"
        "## 4. Generated Files\n\n"
        f"- Hydrograph plot: `{PLOT_PATH}`\n"
        f"- This report: `{REPORT_PATH}`\n\n"
    )
    with open(out_path, "w") as f:
        f.write(md)
    print("[Report] Saved to %s" % out_path)


def main():
    print("[1/5] Reading simulated Q.txt ...")
    sim = read_simulated(SIM_PATH)
    print("  Sim points: %d, Period: %s ~ %s" % (len(sim), sim["datetime"].min(), sim["datetime"].max()))

    print("[2/5] Reading observed data (StationID=1) ...")
    obs = read_observed(OBS_PATH, station_id=STATION_ID)
    start_dt = sim["datetime"].min()
    end_dt = sim["datetime"].max()
    obs_storm = obs[(obs["datetime"] >= start_dt) & (obs["datetime"] <= end_dt)].copy()
    print("  Obs points (within sim period): %d" % len(obs_storm))

    print("[3/5] Aligning by nearest time (tolerance 30min) ...")
    merged = pd.merge_asof(
        sim.sort_values("datetime"),
        obs_storm.sort_values("datetime"),
        on="datetime",
        direction="nearest",
        tolerance=pd.Timedelta("30min")
    )
    merged = merged.dropna(subset=["Q_sim", "Q_obs"])
    print("  Aligned points: %d" % len(merged))

    if len(merged) == 0:
        raise ValueError("No aligned data points found!")

    q_sim = merged["Q_sim"].values
    q_obs = merged["Q_obs"].values
    dt_sim = merged["datetime"].values
    dt_obs = merged["datetime"].values

    print("[4/5] Calculating metrics ...")
    metrics = {
        "NSE": calc_nse(q_sim, q_obs),
        "R2": calc_r2(q_sim, q_obs),
        "RMSE": calc_rmse(q_sim, q_obs),
        "PBIAS": calc_pbias(q_sim, q_obs),
        "RSR": calc_rsr(q_sim, q_obs),
        "PeakError": calc_peak_error(q_sim, q_obs),
        "VolumeError": calc_volume_error(q_sim, q_obs),
        "TimeToPeakError": calc_ttp_error(dt_sim, q_sim, dt_obs, q_obs),
    }
    for k, v in metrics.items():
        print("  %s = %.4f" % (k, v))

    print("[5/5] Generating plot and report ...")
    plot_hydrograph(merged, metrics, PLOT_PATH)
    write_report(metrics, float(np.max(q_sim)), float(np.max(q_obs)), len(merged), REPORT_PATH)
    print("Done!")


if __name__ == "__main__":
    main()
