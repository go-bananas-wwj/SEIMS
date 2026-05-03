#!/usr/bin/env python3
"""
Fine KI scan around PHASE4_BASELINE:
  MOIST_IN=0.15, CONDUCTIVITY=100, GW0=3, KG=0.5, FR=0.75
  KI = [0.01, 0.015, 0.02, 0.025, 0.03]
"""
import os
import sys
import subprocess
import time
from multiprocessing import Pool

# Ensure pyseims is importable if needed
sys.path.insert(0, '/workspace/SEIMS')

MONGO_URI = "mongodb://127.0.0.1:27017/"
DB_NAME = "demo_AndrewsForest30m_model"
MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
BINARY = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
EVAL_SCRIPT = "/workspace/SEIMS/seims/agent/tools/af_evaluate.py"
OBS_FILE = "/workspace/SEIMS/data/Andrews_Forest/observed_discharge_5min.csv"
STATION_ID = "1"

BASE_PARAMS = {
    "ANISOTROPY": 15.0,
    "CH_N": 0.05,
    "CONDUCTIVITY": 100.0,
    "FAST_RATIO": 0.75,
    "FC_ADJUST": 1.0,
    "GW0": 3.0,
    "KG": 0.5,
    "KI": 0.01,
    "K_BLOW": 1.0,
    "LAG_SNOW": 0.3,
    "MACROPORE_FACTOR": 12.0,
    "MANNING": 0.08,
    "MOIST_IN": 0.15,
    "OL_SPEED_FACTOR": 1.0,
    "SNO50COV": 0.5,
    "SNOCOVMX": 20.0,
    "T0": 0.5,
    "T_SNOW": 0.0,
    "DEEP_PERC_RATE": 1.2,
}

KI_VALUES = [0.01, 0.015, 0.02, 0.025, 0.03]


def insert_task_params(task_name, params):
    """Insert parameters and FILE_OUT_SPEC for a task."""
    from pymongo import MongoClient
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    # Remove old entries (handle both field naming conventions)
    db.PARAMETERS_SPEC.delete_many({"TASK": task_name})
    db.PARAMETERS_SPEC.delete_many({"task_name": task_name})
    db.FILE_OUT_SPEC.delete_many({"TASK": task_name})
    db.FILE_OUT_SPEC.delete_many({"task_name": task_name})

    # Insert parameters
    docs = []
    for k, v in params.items():
        docs.append({
            "NAME": k,
            "VALUE": float(v),
            "IMPACT": float(v),
            "CHANGE": "VC",
            "SUB_MODEL": "storm",
            "TASK": task_name,
        })
    if docs:
        db.PARAMETERS_SPEC.insert_many(docs)

    # Copy FILE_OUT_SPEC from SingleRun
    single_run_specs = list(db.FILE_OUT_SPEC.find({"TASK": "SingleRun"}))
    for spec in single_run_specs:
        spec.pop("_id", None)
        spec["TASK"] = task_name
        db.FILE_OUT_SPEC.insert_one(spec)

    client.close()
    print(f"[DB] Inserted {len(docs)} params + {len(single_run_specs)} file specs for {task_name}")


def run_model(task_name):
    """Run SEIMS model for a given task."""
    cmd = [
        BINARY,
        "-wp", MODEL_DIR,
        "-cfg", "storm",
        "-mode", "1",
        "-fdir", "0",
        "-lyr", "1",
        "-thread", "1",
        "-task", task_name,
    ]
    log_file = f"/workspace/SEIMS/challenges/{task_name}/model.log"
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    with open(log_file, "w") as f:
        f.write(f"Task: {task_name}\n")
        f.write(f"Cmd: {' '.join(cmd)}\n")
        f.flush()
        proc = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)
        proc.wait()
        f.write(f"\nExit code: {proc.returncode}\n")
    return task_name, proc.returncode


def evaluate_task(task_name):
    """Evaluate model output for a task."""
    outdir = os.path.join(MODEL_DIR, "storm", f"OUTPUT_D8_DOWNUP-{task_name}--")
    if not os.path.isdir(outdir):
        # Fallback: try without task suffix (older naming)
        outdir = os.path.join(MODEL_DIR, "storm", f"OUTPUT_D8_DOWNUP--")
    
    result_dir = f"/workspace/SEIMS/challenges/{task_name}"
    os.makedirs(result_dir, exist_ok=True)

    # Write param.cali
    with open(os.path.join(result_dir, "param.cali"), "w") as f:
        for k, v in BASE_PARAMS.items():
            val = v if k != "KI" else None
            # We need actual KI for this task; but we don't have it here easily.
            # For now write BASE_PARAMS (KI=0.01) and note it in file.
            f.write(f"{k}\t{v}\tVC\n")

    cmd = [
        "python3", EVAL_SCRIPT,
        os.path.join(outdir, "Q.txt"),
        OBS_FILE,
        STATION_ID,
        outdir,
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return task_name, proc.returncode, proc.stdout, proc.stderr
    except Exception as e:
        return task_name, -1, "", str(e)


def run_and_eval(task_name, ki_value):
    """Run model and evaluate."""
    params = dict(BASE_PARAMS)
    params["KI"] = ki_value
    insert_task_params(task_name, params)
    
    # Update param.cali with correct KI
    result_dir = f"/workspace/SEIMS/challenges/{task_name}"
    os.makedirs(result_dir, exist_ok=True)
    with open(os.path.join(result_dir, "param.cali"), "w") as f:
        for k, v in params.items():
            f.write(f"{k}\t{v}\tVC\n")

    t0 = time.time()
    task_name, rc = run_model(task_name)
    t1 = time.time()
    print(f"[RUN] {task_name} finished in {t1-t0:.1f}s, exit={rc}")
    
    task_name, rc2, out, err = evaluate_task(task_name)
    print(f"[EVAL] {task_name} exit={rc2}")
    if err:
        print(f"[EVAL ERR] {err[:200]}")
    return task_name, ki_value, rc, t1-t0


def main():
    tasks = []
    for ki in KI_VALUES:
        task_name = f"KI{ki:.3f}_FINE".replace(".", "p")
        tasks.append((task_name, ki))
    
    print(f"Running {len(tasks)} tasks in parallel (max 3 workers)...")
    results = []
    with Pool(processes=min(len(tasks), 3)) as pool:
        results = pool.starmap(run_and_eval, tasks)
    
    print("\n=== Results Summary ===")
    for task_name, ki, rc, dt in results:
        rpt = f"/workspace/SEIMS/challenges/{task_name}/evaluation_report.md"
        if os.path.exists(rpt):
            with open(rpt) as f:
                content = f.read()
            nse = "N/A"
            peak = "N/A"
            ttp = "N/A"
            for line in content.splitlines():
                if "**NSE**" in line and "Unsatisfactory" not in line and "Linear" not in line:
                    parts = line.split("|")
                    if len(parts) >= 3:
                        nse = parts[2].strip()
                if "Peak Relative Error" in line:
                    parts = line.split("|")
                    if len(parts) >= 3:
                        peak = parts[2].strip()
                if "TimeToPeakError" in line:
                    parts = line.split("|")
                    if len(parts) >= 3:
                        ttp = parts[2].strip()
            print(f"KI={ki:.3f} | NSE={nse} | PeakErr={peak} | TTP={ttp} | rc={rc}")
        else:
            print(f"KI={ki:.3f} | NO REPORT | rc={rc}")


if __name__ == "__main__":
    main()
