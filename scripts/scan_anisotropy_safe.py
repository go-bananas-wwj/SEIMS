#!/usr/bin/env python3
"""
ANISOTROPY scan - safe mode: insert params sequentially, then run models in parallel.
"""
import os
import sys
import subprocess
import time
from multiprocessing import Pool

MONGO_URI = "mongodb://127.0.0.1:27017/"
DB_NAME = "demo_AndrewsForest30m_model"
MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
BINARY = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
EVAL_SCRIPT = "/workspace/SEIMS/seims/agent/tools/af_evaluate.py"
OBS_FILE = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
STATION_ID = "1"

BASE_PARAMS = {
    "ANISOTROPY": 15.0,
    "CH_N": 0.05,
    "CONDUCTIVITY": 100.0,
    "FAST_RATIO": 0.75,
    "FC_ADJUST": 1.0,
    "GW0": 3.0,
    "KG": 0.5,
    "KI": 0.02,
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

ANISO_VALUES = [15, 30, 50, 80, 100]


def insert_all_tasks():
    from pymongo import MongoClient
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    single_run_specs = list(db.FILE_OUT_SPEC.find({"TASK": "SingleRun"}))
    for aniso in ANISO_VALUES:
        task_name = f"ANISO{aniso}"
        params = dict(BASE_PARAMS)
        params["ANISOTROPY"] = aniso
        db.PARAMETERS_SPEC.delete_many({"TASK": task_name})
        db.FILE_OUT_SPEC.delete_many({"TASK": task_name})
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
        for spec in single_run_specs:
            spec.pop("_id", None)
            spec["TASK"] = task_name
            db.FILE_OUT_SPEC.insert_one(spec)
        print(f"[DB] Inserted {task_name}")
    client.close()


def run_model(task_name):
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
        proc = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)
        proc.wait()
        f.write(f"\nExit code: {proc.returncode}\n")
    return task_name, proc.returncode


def evaluate_task(task_name):
    outdir = os.path.join(MODEL_DIR, "storm", f"OUTPUT_D8_DOWNUP-{task_name}--")
    eval_cmd = [
        "python3", EVAL_SCRIPT,
        os.path.join(outdir, "Q.txt"),
        OBS_FILE,
        STATION_ID,
        outdir,
    ]
    try:
        proc = subprocess.run(eval_cmd, capture_output=True, text=True, timeout=60)
        return task_name, proc.returncode
    except Exception as e:
        return task_name, -1


def main():
    print("Inserting parameters sequentially...")
    insert_all_tasks()
    
    tasks = [f"ANISO{a}" for a in ANISO_VALUES]
    print(f"Running {len(tasks)} models in parallel (max 3 workers)...")
    with Pool(processes=min(len(tasks), 3)) as pool:
        run_results = pool.map(run_model, tasks)
    
    print("Evaluating results...")
    with Pool(processes=min(len(tasks), 3)) as pool:
        eval_results = pool.map(evaluate_task, tasks)
    
    print("\n=== Results Summary ===")
    for task_name in tasks:
        rpt = os.path.join(MODEL_DIR, "storm", f"OUTPUT_D8_DOWNUP-{task_name}--", "evaluation_report.md")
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
            print(f"{task_name} | NSE={nse} | PeakErr={peak} | TTP={ttp}")
        else:
            print(f"{task_name} | NO REPORT")


if __name__ == "__main__":
    main()
