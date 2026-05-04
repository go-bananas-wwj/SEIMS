import os
import subprocess
import re
import pandas as pd

MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
OBS_PATH = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
EVAL_SCRIPT = "/workspace/SEIMS/seims/agent/tools/af_evaluate.py"
STORM_DIR = os.path.join(MODEL_DIR, "storm")

def evaluate(task_name):
    outdir = os.path.join(STORM_DIR, f"OUTPUT_D8_DOWNUP-{task_name}--")
    q_path = os.path.join(outdir, "Q.txt")
    if not os.path.exists(q_path):
        return None
    cmd = ["python3", EVAL_SCRIPT, q_path, OBS_PATH, "1", outdir]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        out = result.stdout + result.stderr
        metrics = {}
        for line in out.splitlines():
            if "NSE =" in line:
                m = re.search(r"NSE\s*=\s*([-\d.]+)", line)
                if m: metrics["NSE"] = float(m.group(1))
            elif "PBIAS =" in line:
                m = re.search(r"PBIAS\s*=\s*([-\d.]+)", line)
                if m: metrics["PBIAS"] = float(m.group(1))
            elif "PeakError =" in line:
                m = re.search(r"PeakError\s*=\s*([-\d.]+)", line)
                if m: metrics["PeakError"] = float(m.group(1))
            elif "TimeToPeakError =" in line:
                m = re.search(r"TimeToPeakError\s*=\s*([-\d.]+)", line)
                if m: metrics["TimeToPeakError"] = float(m.group(1))
            elif "RMSE =" in line:
                m = re.search(r"RMSE\s*=\s*([-\d.]+)", line)
                if m: metrics["RMSE"] = float(m.group(1))
            elif "R2 =" in line:
                m = re.search(r"R2\s*=\s*([-\d.]+)", line)
                if m: metrics["R2"] = float(m.group(1))
        return metrics
    except Exception as e:
        print(f"Error evaluating {task_name}: {e}")
        return None

import itertools
moist_vals = [0.56, 0.58, 0.60]
cond_vals = [50, 66, 80, 100]
fr_vals = [0.85, 0.89, 0.93]

task_names = []
for m, c, f in itertools.product(moist_vals, cond_vals, fr_vals):
    task_names.append(f"M{m:.2f}_C{c}_F{f:.2f}")

results = []
for task in task_names:
    metrics = evaluate(task)
    if metrics:
        nse = metrics.get("NSE", "NA")
        pbias = metrics.get("PBIAS", "NA")
        peak = metrics.get("PeakError", "NA")
        ttp = metrics.get("TimeToPeakError", "NA")
        print(f"{task}: NSE={nse} PBIAS={pbias} PeakErr={peak} TTP={ttp}")
        results.append({"task": task, **metrics})
    else:
        print(f"{task}: FAILED")

df = pd.DataFrame(results)
if not df.empty:
    df = df.sort_values("NSE", ascending=False)
    print("\n=== Top 10 ===")
    print(df.head(10).to_string(index=False))
    df.to_csv("/workspace/SEIMS/scan_mcf_results.csv", index=False)
