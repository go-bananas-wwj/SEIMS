#!/usr/bin/env python3
import subprocess, os, shutil, sys

SEIMS_EXE = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
BASE_MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
EVAL_SCRIPT = "/workspace/SEIMS/seims/agent/tools/af_evaluate.py"
DB_NAME = "demo_AndrewsForest30m_model"

def import_param(gw0):
    cali = f"""NAME\tVALUE\tCHANGE
ANISOTROPY\t15\tVC
CH_N\t0.05\tVC
CONDUCTIVITY\t50\tVC
FAST_RATIO\t0.3\tVC
FC_ADJUST\t1.3\tVC
GW0\t{gw0}\tVC
KG\t0.1\tVC
KI\t0.005\tVC
K_BLOW\t1\tVC
LAG_SNOW\t0.3\tVC
MACROPORE_FACTOR\t0\tVC
MANNING\t0.08\tVC
MOIST_IN\t0.64\tVC
OL_SPEED_FACTOR\t1\tVC
SNO50COV\t0.5\tVC
SNOCOVMX\t20\tVC
T0\t0.5\tVC
T_SNOW\t0\tVC
"""
    cali_path = os.path.join(BASE_MODEL_DIR, "storm", "param.cali")
    with open(cali_path, 'w') as f:
        f.write(cali)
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

def evaluate(gw0):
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
            elif "| **VolumeError** |" in line:
                try: metrics["VolumeError"] = float(line.split("|")[2].strip().split()[0].replace("%",""))
                except: pass
    return metrics

for gw0 in [30, 35, 45, 50]:
    print(f"\n{'='*50}")
    print(f"Testing GW0={gw0}")
    print(f"{'='*50}")
    import_param(gw0)
    if run_model():
        m = evaluate(gw0)
        if m:
            print(f"GW0={gw0}: NSE={m['NSE']:.4f}, PBIAS={m['PBIAS']:.2f}%, TTP={m['TimeToPeakError']:.2f}h, PeakErr={m['PeakError']:.2f}%")
        else:
            print(f"GW0={gw0}: evaluation failed")
    else:
        print(f"GW0={gw0}: model run failed")
