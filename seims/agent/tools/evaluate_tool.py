# coding:utf-8
"""EvaluateTool — read simulated vs observed discharge and compute metrics.

Extends SEIMS' built-in calculate_statistics with custom metrics:
  - PeakError: relative error of peak discharge
  - VolumeError: relative error of total runoff volume
  - TimeToPeakError: difference in time-to-peak (hours)
"""
from __future__ import absolute_import, unicode_literals

import os

import numpy as np
import pandas as pd

from agent.tools.base_tool import BaseTool
from agent.core.context import AgentContext


class EvaluateTool(BaseTool):
    """Evaluate simulated discharge against observations."""

    name = "EvaluateTool"

    def execute(self, inputs: dict, context: AgentContext) -> dict:
        """
        inputs:
          - output_dir: directory containing simulated output files
          - sim_file: simulated discharge filename (default: Q.txt)
          - observed_file: path to observed discharge CSV
          - metrics: list of metric names to compute
        """
        output_dir = inputs.get("output_dir", "")
        sim_file = inputs.get("sim_file", "Q.txt")
        observed_file = inputs.get("observed_file", "")
        requested_metrics = inputs.get("metrics",
                                       ["NSE", "PBIAS", "RMSE", "PeakError"])

        sim_path = os.path.join(output_dir, sim_file)
        if not os.path.exists(sim_path):
            raise FileNotFoundError("Simulated file not found: %s" % sim_path)
        if not os.path.exists(observed_file):
            raise FileNotFoundError("Observed file not found: %s" % observed_file)

        # 1. Read simulated discharge
        sim = self._read_simulated(sim_path)

        # 2. Read observed discharge
        obs = self._read_observed(observed_file)

        # 3. Filter observations to simulation period
        start_dt = sim["datetime"].min()
        end_dt = sim["datetime"].max()
        obs_storm = obs[(obs["datetime"] >= start_dt) & (obs["datetime"] <= end_dt)].copy()

        print("[Evaluate] Sim period: %s ~ %s (%d points)" % (
            start_dt, end_dt, len(sim)))
        print("[Evaluate] Obs points in period: %d" % len(obs_storm))

        # 4. Align by nearest time (within 30 min tolerance)
        merged = pd.merge_asof(
            sim.sort_values("datetime"),
            obs_storm.sort_values("datetime"),
            on="datetime",
            direction="nearest",
            tolerance=pd.Timedelta("30min")
        )
        merged = merged.dropna(subset=["Q_sim", "Q_obs"])

        q_sim = merged["Q_sim"].values
        q_obs = merged["Q_obs"].values

        if len(q_obs) == 0:
            raise ValueError("No aligned observation-simulation points found.")

        # 5. Compute metrics
        metrics = self._compute_metrics(q_sim, q_obs, merged["datetime"])
        print("[Evaluate] Metrics: %s" % metrics)

        # 6. Generate hydrograph plot
        plot_path = os.path.join(output_dir, "hydrograph_comparison.png")
        self._plot_hydrograph(merged, metrics, plot_path)

        # 7. Return structured output
        return {
            "metrics": metrics,
            "aligned_points": len(q_obs),
            "sim_peak": float(np.max(q_sim)),
            "obs_peak": float(np.max(q_obs)),
            "plot_path": plot_path,
        }

    @staticmethod
    def _read_simulated(path: str) -> pd.DataFrame:
        """Read SEIMS Q.txt (skip header & empty lines)."""
        rows = []
        with open(path, "r") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("Subbasin"):
                    continue
                parts = line.split()
                if len(parts) >= 3:
                    rows.append(parts[:3])
        df = pd.DataFrame(rows, columns=["date", "time", "Q_sim"])
        df["Q_sim"] = df["Q_sim"].astype(float)
        df["datetime"] = pd.to_datetime(df["date"] + " " + df["time"])
        return df

    @staticmethod
    def _read_observed(path: str) -> pd.DataFrame:
        """Read observed_Q_storm.csv (skip 3 header lines)."""
        df = pd.read_csv(path, skiprows=3, header=None,
                         names=["StationID", "DATETIME", "Type", "Q_obs"])
        df["datetime"] = pd.to_datetime(df["DATETIME"])
        df["Q_obs"] = df["Q_obs"].astype(float)
        return df

    @staticmethod
    def _compute_metrics(q_sim: np.ndarray, q_obs: np.ndarray,
                         dt_series: pd.Series) -> dict:
        """Compute NSE, PBIAS, RMSE, PeakError, VolumeError, TimeToPeakError."""
        mean_obs = np.mean(q_obs)

        # Nash-Sutcliffe Efficiency
        nse = 1.0 - np.sum((q_sim - q_obs) ** 2) / np.sum((q_obs - mean_obs) ** 2)

        # Percent Bias
        pbias = (np.mean(q_sim) - mean_obs) / mean_obs * 100.0 if mean_obs != 0 else 0.0

        # RMSE
        rmse = np.sqrt(np.mean((q_sim - q_obs) ** 2))

        # Peak error
        peak_error = (np.max(q_sim) - np.max(q_obs)) / np.max(q_obs) * 100.0 \
            if np.max(q_obs) != 0 else 0.0

        # Volume error (approximated by sum)
        volume_error = (np.sum(q_sim) - np.sum(q_obs)) / np.sum(q_obs) * 100.0 \
            if np.sum(q_obs) != 0 else 0.0

        # Time to peak error (hours)
        idx_peak_sim = np.argmax(q_sim)
        idx_peak_obs = np.argmax(q_obs)
        ttp_error = (dt_series.iloc[idx_peak_sim] -
                     dt_series.iloc[idx_peak_obs]).total_seconds() / 3600.0

        return {
            "NSE": round(float(nse), 4),
            "PBIAS": round(float(pbias), 2),
            "RMSE": round(float(rmse), 4),
            "PeakError": round(float(peak_error), 2),
            "VolumeError": round(float(volume_error), 2),
            "TimeToPeakError": round(float(ttp_error), 2),
        }

    @staticmethod
    def _plot_hydrograph(merged: pd.DataFrame, metrics: dict, outpath: str):
        """Generate hydrograph comparison plot."""
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(14, 6))
        ax.plot(merged["datetime"], merged["Q_sim"], "b-",
                linewidth=1.5, label="Simulated", alpha=0.9)
        ax.plot(merged["datetime"], merged["Q_obs"], "ro",
                markersize=5, label="Observed", zorder=5)

        ax.set_xlabel("Time (UTC)", fontsize=12)
        ax.set_ylabel("Discharge (m³/s)", fontsize=12)
        ax.set_title("Storm Event Hydrograph: Simulated vs Observed", fontsize=13, fontweight="bold")
        ax.legend(loc="upper left", fontsize=11)
        ax.grid(True, alpha=0.3)

        textstr = (
            "NSE = %.3f\n"
            "PBIAS = %.1f%%\n"
            "RMSE = %.3f m³/s\n"
            "Peak Error = %.1f%%\n"
            "Volume Error = %.1f%%\n"
            "TTP Error = %.1f h" % (
                metrics["NSE"], metrics["PBIAS"], metrics["RMSE"],
                metrics["PeakError"], metrics["VolumeError"],
                metrics["TimeToPeakError"]))
        props = dict(boxstyle="round", facecolor="wheat", alpha=0.8)
        ax.text(0.98, 0.98, textstr, transform=ax.transAxes, fontsize=10,
                verticalalignment="top", horizontalalignment="right", bbox=props)

        plt.xticks(rotation=20)
        plt.tight_layout()
        plt.savefig(outpath, dpi=200, bbox_inches="tight")
        plt.close(fig)
        print("[Evaluate] Plot saved to %s" % outpath)
