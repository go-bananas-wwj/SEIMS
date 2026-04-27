#!/usr/bin/env python3
import subprocess
import os
import shutil
import sys
import json
import time

SEIMS_EXE = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
BASE_MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
EVAL_SCRIPT = "/workspace/SEIMS/seims/agent/tools/af_evaluate.py"
CHALLENGES_DIR = "/workspace/SEIMS/challenges"
DB_NAME = "demo_AndrewsForest30m_model"

def update_mongodb_param(name, value):
    cmd = [
        "mongosh", "--quiet", "--eval",
        f"""db.getSiblingDB('{DB_NAME}').PARAMETERS_SPEC.updateOne(
            {{NAME: '{name.upper()}'}},
            {{$set: {{IMPACT: {value}}}}},
            {{upsert: true}}
        )"""
    ]
    subprocess.run(cmd, capture_output=True)

def import_params(params):
    for name, value in params.items():
        update_mongodb_param(name, value)
    time.sleep(2)

def run_model(work_dir):
    storm_dir = os.path.join(work_dir, "storm")
    for d in os.listdir(storm_dir):
        if d.startswith("OUTPUT_D8_"):
            shutil.rmtree(os.path.join(storm_dir, d), ignore_errors=True)
    cmd = [SEIMS_EXE, "-wp", work_dir, "-cfg", "storm", "-mode", "1", "-fdir", "0", "-lyr", "1", "-thread", "1"]
    env = os.environ.copy(); env["OMP_NUM_THREADS"] = "1"
    result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)
    return result.returncode == 0

def evaluate(work_dir):
    storm_dir = os.path.join(work_dir, "storm")
    output_dirs = [d for d in os.listdir(storm_dir) if d.startswith("OUTPUT_D8_")]
    if not output_dirs: return None
    output_dir = os.path.join(storm_dir, output_dirs[0])
    q_file = os.path.join(output_dir, "Q.txt")
    obs_file = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
    subprocess.run([sys.executable, EVAL_SCRIPT, q_file, obs_file, "1", output_dir],
                   capture_output=True, text=True, cwd="/workspace/SEIMS")
    report_file = os.path.join(output_dir, "evaluation_report.md")
    if not os.path.exists(report_file): return None
    metrics = {}
    with open(report_file, "r") as f:
        for line in f:
            if "| **NSE** |" in line:
                try: metrics["NSE"] = float(line.split("|")[2].strip().split()[0])
                except: pass
            elif "| **PBIAS** |" in line:
                try: metrics["PBIAS"] = float(line.split("|")[2].strip().split()[0].replace("%",""))
                except: pass
            elif "| **PeakError** |" in line:
                try: metrics["PeakError"] = float(line.split("|")[2].strip().split()[0].replace("%",""))
                except: pass
            elif "| **TimeToPeakError** |" in line:
                try: metrics["TimeToPeakError"] = float(line.split("|")[2].strip().split()[0].replace("h",""))
                except: pass
    return metrics, output_dir

# Test 1: MOIST=0.58 (time direction)
params1 = {"MANNING":0.08,"GW0":40,"KG":0.1,"MOIST_IN":0.58,"CONDUCTIVITY":20,"KI":0.005,"FC_ADJUST":1.3}
print("Testing MOIST=0.58 with fast_ratio=0.4...")
import_params(params1)
tmp_dir = "/tmp/seims_fast_test_000/demo_AndrewsForest30m_model"
if os.path.exists("/tmp/seims_fast_test_000"): shutil.rmtree("/tmp/seims_fast_test_000")
os.makedirs("/tmp/seims_fast_test_000")
shutil.copytree(BASE_MODEL_DIR, tmp_dir, ignore=shutil.ignore_patterns("OUTPUT_*","*.log"))
run_model(tmp_dir)
result1 = evaluate(tmp_dir)
if result1:
    m, out = result1
    print(f"  MOIST=0.58: NSE={m['NSE']:.4f}, PBIAS={m['PBIAS']:.2f}%, TTP={m['TimeToPeakError']:.2f}h, PeakErr={m['PeakError']:.2f}%")
    cd = os.path.join(CHALLENGES_DIR, "FAST_TEST_MOIST058_C20_FR04")
    os.makedirs(cd, exist_ok=True)
    for f in ["Q.txt","evaluation_report.md","hydrograph_comparison.png"]:
        if os.path.exists(os.path.join(out,f)): shutil.copy2(os.path.join(out,f), cd)
    with open(os.path.join(cd,"metrics.json"),"w") as f: json.dump(m,f,indent=2)

# Test 2: MOIST=0.6 (NSE direction)
params2 = {"MANNING":0.08,"GW0":40,"KG":0.1,"MOIST_IN":0.6,"CONDUCTIVITY":20,"KI":0.005,"FC_ADJUST":1.3}
print("Testing MOIST=0.6 with fast_ratio=0.4...")
import_params(params2)
tmp_dir2 = "/tmp/seims_fast_test_001/demo_AndrewsForest30m_model"
if os.path.exists("/tmp/seims_fast_test_001"): shutil.rmtree("/tmp/seims_fast_test_001")
os.makedirs("/tmp/seims_fast_test_001")
shutil.copytree(BASE_MODEL_DIR, tmp_dir2, ignore=shutil.ignore_patterns("OUTPUT_*","*.log"))
run_model(tmp_dir2)
result2 = evaluate(tmp_dir2)
if result2:
    m, out = result2
    print(f"  MOIST=0.60: NSE={m['NSE']:.4f}, PBIAS={m['PBIAS']:.2f}%, TTP={m['TimeToPeakError']:.2f}h, PeakErr={m['PeakError']:.2f}%")
    cd = os.path.join(CHALLENGES_DIR, "FAST_TEST_MOIST060_C20_FR04")
    os.makedirs(cd, exist_ok=True)
    for f in ["Q.txt","evaluation_report.md","hydrograph_comparison.png"]:
        if os.path.exists(os.path.join(out,f)): shutil.copy2(os.path.join(out,f), cd)
    with open(os.path.join(cd,"metrics.json"),"w") as f: json.dump(m,f,indent=2)

print("\nDone!")
