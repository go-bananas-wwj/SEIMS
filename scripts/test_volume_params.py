#!/usr/bin/env python3
import subprocess, os, shutil, sys

SEIMS_EXE = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
BASE_MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
EVAL_SCRIPT = "/workspace/SEIMS/seims/agent/tools/af_evaluate.py"

def import_param(params):
    lines = ["NAME\tVALUE\tCHANGE"]
    for name, value in params.items():
        lines.append(f"{name}\t{value}\tVC")
    cali_path = os.path.join(BASE_MODEL_DIR, "storm", "param.cali")
    with open(cali_path, 'w') as f:
        f.write("\n".join(lines) + "\n")
    subprocess.run([sys.executable, "/workspace/SEIMS/scripts/import_param_spec.py", 
                    BASE_MODEL_DIR, "storm", "SingleRun"], check=True)

def run_model():
    storm_dir = os.path.join(BASE_MODEL_DIR, "storm")
    for d in os.listdir(storm_dir):
        if d.startswith("OUTPUT_D8_"):
            shutil.rmtree(os.path.join(storm_dir, d), ignore_errors=True)
    cmd = [SEIMS_EXE, "-wp", BASE_MODEL_DIR, "-cfg", "storm", "-mode", "1", 
           "-fdir", "0", "-lyr", "1", "-thread", "4"]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    return result.returncode == 0

def evaluate():
    storm_dir = os.path.join(BASE_MODEL_DIR, "storm")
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
    return metrics

base = {
    "ANISOTROPY": 15, "CH_N": 0.05, "CONDUCTIVITY": 50, "FAST_RATIO": 0.3,
    "FC_ADJUST": 1.3, "GW0": 30, "KG": 0.1, "KI": 0.005, "K_BLOW": 1,
    "LAG_SNOW": 0.3, "MACROPORE_FACTOR": 0, "MANNING": 0.08,
    "MOIST_IN": 0.64, "OL_SPEED_FACTOR": 1, "SNO50COV": 0.5,
    "SNOCOVMX": 20, "T0": 0.5, "T_SNOW": 0
}

tests = [
    ("KI=0.05", {**base, "KI": 0.05}),
    ("KI=0.1", {**base, "KI": 0.1}),
    ("FAST_RATIO=0.5", {**base, "FAST_RATIO": 0.5}),
    ("FC_ADJUST=1.0", {**base, "FC_ADJUST": 1.0}),
    ("FC_ADJUST=0.8", {**base, "FC_ADJUST": 0.8}),
    ("CONDUCTIVITY=20", {**base, "CONDUCTIVITY": 20}),
    ("CONDUCTIVITY=10", {**base, "CONDUCTIVITY": 10}),
    ("ANISOTROPY=25", {**base, "ANISOTROPY": 25}),
    ("ANISOTROPY=35", {**base, "ANISOTROPY": 35}),
]

for name, params in tests:
    print(f"\n{'='*50}")
    print(f"Testing {name}")
    print(f"{'='*50}")
    import_param(params)
    if run_model():
        m = evaluate()
        if m:
            print(f"{name}: NSE={m['NSE']:.4f}, PBIAS={m['PBIAS']:.2f}%, TTP={m['TimeToPeakError']:.2f}h, PeakErr={m['PeakError']:.2f}%")
        else:
            print(f"{name}: evaluation failed")
    else:
        print(f"{name}: model run failed")
