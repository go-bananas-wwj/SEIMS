#!/usr/bin/env python3
"""Standalone evaluation script for Andrews_Forest storm simulation."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

# 加载中文字体
_font_path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
if os.path.exists(_font_path):
    _fp = fm.FontProperties(fname=_font_path)
    plt.rcParams['font.family'] = _fp.get_name()
else:
    plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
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
    ax.plot(merged["datetime"], merged["Q_obs"], "b-", label="观测流量", linewidth=1.5)
    ax.plot(merged["datetime"], merged["Q_sim"], "r--", label="模拟流量", linewidth=1.5)
    ax.set_ylabel("流量 (m³/s)", fontsize=12)
    ax.set_title("Andrews Forest 暴雨事件 - 流量过程线对比\n2015-02-01 ~ 2015-02-16 (300s 步长)", fontsize=14)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)

    ax2 = axes[1]
    ax2.scatter(merged["Q_obs"], merged["Q_sim"], s=8, alpha=0.5, c="green")
    qmax = max(merged["Q_obs"].max(), merged["Q_sim"].max()) * 1.05
    ax2.plot([0, qmax], [0, qmax], "k--", linewidth=1)
    ax2.set_xlabel("观测流量 (m³/s)", fontsize=12)
    ax2.set_ylabel("模拟流量 (m³/s)", fontsize=12)
    ax2.set_title("散点图 (模拟 vs 观测)", fontsize=12)
    ax2.set_xlim(0, qmax)
    ax2.set_ylim(0, qmax)
    ax2.grid(True, alpha=0.3)

    textstr = (
        f"纳什效率 NSE = {metrics['NSE']:.4f}\n"
        f"决定系数 R² = {metrics['R2']:.4f}\n"
        f"均方根误差 RMSE = {metrics['RMSE']:.4f} m³/s\n"
        f"相对偏差 PBIAS = {metrics['PBIAS']:.2f}%\n"
        f"标准均方根比 RSR = {metrics['RSR']:.4f}\n"
        f"洪峰误差 = {metrics['PeakError']:.2f}%\n"
        f"水量误差 = {metrics['VolumeError']:.2f}%\n"
        f"峰现时间误差 = {metrics['TimeToPeakError']:.2f} h"
    )
    props = dict(boxstyle="round", facecolor="wheat", alpha=0.8)
    ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=10,
            verticalalignment="top", bbox=props, family="monospace")

    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    print("[Plot] Saved to %s" % out_path)


def write_report(metrics, sim_peak, obs_peak, aligned_n, out_path):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    nse_label = "优秀" if metrics['NSE'] > 0.75 else "良好" if metrics['NSE'] > 0.5 else "不满意"
    pbias_label = "低估" if metrics['PBIAS'] > 0 else "高估"
    md = (
        "# SEIMS 模型评估报告 - Andrews Forest 暴雨模拟\n\n"
        f"**生成时间**: {now}  \n"
        "**流域**: Andrews Forest (30m 分辨率)  \n"
        "**模拟模式**: STORM (步长 = 300s)  \n"
        "**模拟时段**: 2015-02-01 ~ 2015-02-16  \n"
        "**出口站点ID**: 1  \n"
        f"**对齐数据点数**: {aligned_n}\n\n"
        "---\n\n"
        "## 1. 洪峰流量\n\n"
        "| 项目 | 数值 |\n"
        "|---|---|\n"
        f"| 观测洪峰 | **{obs_peak:.4f}** m³/s |\n"
        f"| 模拟洪峰 | **{sim_peak:.4f}** m³/s |\n"
        f"| 洪峰相对误差 | **{metrics['PeakError']:.2f}%** |\n\n"
        "## 2. 统计指标\n\n"
        "| 指标 | 数值 | 说明 |\n"
        "|---|---|---|\n"
        f"| **纳什效率系数 (NSE)** | {metrics['NSE']:.4f} | {nse_label} |\n"
        f"| **决定系数 (R²)** | {metrics['R2']:.4f} | 线性相关性 |\n"
        f"| **均方根误差 (RMSE)** | {metrics['RMSE']:.4f} m³/s | 平均误差幅值 |\n"
        f"| **相对偏差 (PBIAS)** | {metrics['PBIAS']:.2f}% | {pbias_label} |\n"
        f"| **标准均方根比 (RSR)** | {metrics['RSR']:.4f} | 标准化 RMSE |\n"
        f"| **洪峰误差** | {metrics['PeakError']:.2f}% | 洪峰相对误差 |\n"
        f"| **水量误差** | {metrics['VolumeError']:.2f}% | 总水量相对误差 |\n"
        f"| **峰现时间误差** | {metrics['TimeToPeakError']:.2f} h | 峰现时间差 |\n\n"
        "## 3. 结果解读\n\n"
        f"- **NSE ({metrics['NSE']:.4f})**: {nse_label}。"
        f"NSE > 0.75 通常认为模型表现优秀，0.5~0.75 为良好，< 0.5 需改进。\n"
        f"- **PBIAS ({metrics['PBIAS']:.2f}%)**: 模型总体{pbias_label}了总径流量。"
        f"|PBIAS| < 10% 为很好，< 25% 为可接受。\n"
        f"- **洪峰误差 ({metrics['PeakError']:.2f}%)**: "
        f"{'较好' if abs(metrics['PeakError']) < 20 else '一般' if abs(metrics['PeakError']) < 50 else '较差'}的洪峰模拟。\n"
        f"- **水量误差 ({metrics['VolumeError']:.2f}%)**: "
        f"{'较好' if abs(metrics['VolumeError']) < 20 else '一般' if abs(metrics['VolumeError']) < 50 else '较差'}的总水量模拟。\n\n"
        "## 4. 生成文件\n\n"
        f"- 流量过程线图: `{PLOT_PATH}`\n"
        f"- 本报告: `{REPORT_PATH}`\n\n"
    )
    with open(out_path, "w") as f:
        f.write(md)
    print("[Report] Saved to %s" % out_path)


def main():
    print("[1/5] 读取模拟流量 Q.txt ...")
    sim = read_simulated(SIM_PATH)
    print("  模拟点数: %d, 时段: %s ~ %s" % (len(sim), sim["datetime"].min(), sim["datetime"].max()))

    print("[2/5] 读取观测数据 (StationID=1) ...")
    obs = read_observed(OBS_PATH, station_id=STATION_ID)
    start_dt = sim["datetime"].min()
    end_dt = sim["datetime"].max()
    obs_storm = obs[(obs["datetime"] >= start_dt) & (obs["datetime"] <= end_dt)].copy()
    print("  观测点数 (模拟时段内): %d" % len(obs_storm))

    print("[3/5] 按最近时间对齐 (容忍 30 分钟) ...")
    merged = pd.merge_asof(
        sim.sort_values("datetime"),
        obs_storm.sort_values("datetime"),
        on="datetime",
        direction="nearest",
        tolerance=pd.Timedelta("30min")
    )
    merged = merged.dropna(subset=["Q_sim", "Q_obs"])
    print("  对齐点数: %d" % len(merged))

    if len(merged) == 0:
        raise ValueError("未找到对齐的数据点!")

    q_sim = merged["Q_sim"].values
    q_obs = merged["Q_obs"].values
    dt_sim = merged["datetime"].values
    dt_obs = merged["datetime"].values

    print("[4/5] 计算评估指标 ...")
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

    print("[5/5] 生成图表和报告 ...")
    plot_hydrograph(merged, metrics, PLOT_PATH)
    write_report(metrics, float(np.max(q_sim)), float(np.max(q_obs)), len(merged), REPORT_PATH)
    print("完成!")


if __name__ == "__main__":
    main()
