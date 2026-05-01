#!/usr/bin/env python3
import os, sys, subprocess, shutil
from concurrent.futures import ProcessPoolExecutor, as_completed

SEIMS_DIR = "/workspace/SEIMS"
MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
SEIMS_BIN = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
CHALLENGES_DIR = "/workspace/SEIMS/challenges"

BASE_PARAMS = {
    "ANISOTROPY": 15, "CH_N": 0.05, "CONDUCTIVITY": 100, "DEEP_PERC_RATE": 1.2,
    "FAST_RATIO": 0.8, "FC_ADJUST": 1.0, "GW0": 1.0, "KG": 1.0, "KI": 0.01,
    "K_BLOW": 1, "LAG_SNOW": 0.3, "MACROPORE_FACTOR": 12, "MANNING": 0.08,
    "MOIST_IN": 0.58, "OL_SPEED_FACTOR": 1, "SNO50COV": 0.5, "SNOCOVMX": 20,
    "T0": 0.5, "T_SNOW": 0,
}

DPC_VALUES = [0.1, 0.2, 0.3, 0.5, 1.0]

def run_combo(dpc, run_id):
    import tempfile
    sys.path.insert(0, os.path.join(SEIMS_DIR, "seims"))
    from run_seims import MainSEIMS
    
    tmpdir = tempfile.mkdtemp(prefix=f"dpc_{run_id}_")
    model_dir = os.path.join(tmpdir, "demo_AndrewsForest30m_model")
    storm_dir = os.path.join(model_dir, "storm")
    os.makedirs(storm_dir)
    
    for fname in ["file.in", "file.out", "config.fig"]:
        shutil.copy(os.path.join(MODEL_DIR, "storm", fname), storm_dir)
    
    params = BASE_PARAMS.copy()
    params["DEEP_PERC_COEF"] = dpc
    
    lines = [f"{k}\t{v}\tVC" for k, v in params.items()]
    with open(os.path.join(storm_dir, "param.cali"), "w") as f:
        f.write("\n".join(lines) + "\n")
    
    task_name = f"dpc_{run_id}"
    try:
        model = MainSEIMS(host="127.0.0.1", port=27017, model_dir=model_dir,
                          cfg_name="storm", db_name="demo_AndrewsForest30m_model",
                          task_name=task_name, nthread=1)
        model.ImportCalibratedParameters()
    except Exception as e:
        print(f"[{run_id}] Import failed: {e}")
        shutil.rmtree(tmpdir, ignore_errors=True)
        return None
    
    cmd = [SEIMS_BIN, "-wp", model_dir, "-cfg", "storm", "-mode", "1",
           "-fdir", "0", "-lyr", "1", "-thread", "1", "-task", task_name, "-ll", "Warning"]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if proc.returncode != 0:
            print(f"[{run_id}] Model failed")
            shutil.rmtree(tmpdir, ignore_errors=True)
            return None
    except subprocess.TimeoutExpired:
        print(f"[{run_id}] Timeout")
        shutil.rmtree(tmpdir, ignore_errors=True)
        return None
    
    outdir = os.path.join(storm_dir, f"OUTPUT_D8_DOWNUP-{task_name}--")
    qtxt = os.path.join(outdir, "Q.txt")
    if not os.path.exists(qtxt):
        print(f"[{run_id}] No Q.txt, dirs={os.listdir(storm_dir)}")
        shutil.rmtree(tmpdir, ignore_errors=True)
        return None
    
    obs_path = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
    eval_cmd = [sys.executable, "/workspace/SEIMS/seims/agent/tools/af_evaluate.py",
                qtxt, obs_path, "1", "/tmp"]
    try:
        subprocess.run(eval_cmd, capture_output=True, timeout=60)
    except:
        pass
    
    report_path = os.path.join(outdir, "evaluation_report.md")
    metrics = {}
    if os.path.exists(report_path):
        with open(report_path) as f:
            for line in f:
                if "NSE" in line and "|" in line:
                    try: metrics["NSE"] = float(line.split("|")[2].strip())
                    except: pass
                if "PBIAS" in line and "|" in line:
                    try: metrics["PBIAS"] = float(line.split("|")[2].strip().replace("%",""))
                    except: pass
                if "PeakError" in line and "|" in line:
                    try: metrics["PeakError"] = float(line.split("|")[2].strip().replace("%",""))
                    except: pass
                if "TimeToPeakError" in line and "|" in line:
                    try: metrics["TimeToPeakError"] = float(line.split("|")[2].strip().replace("h",""))
                    except: pass
    
    result_dir = os.path.join(CHALLENGES_DIR, f"DPC{dpc}")
    os.makedirs(result_dir, exist_ok=True)
    shutil.copy(qtxt, result_dir)
    shutil.copy(os.path.join(storm_dir, "param.cali"), result_dir)
    if os.path.exists(report_path):
        shutil.copy(report_path, result_dir)
    plot_path = os.path.join(outdir, "hydrograph_comparison.png")
    if os.path.exists(plot_path):
        shutil.copy(plot_path, result_dir)
    
    shutil.rmtree(tmpdir, ignore_errors=True)
    return {"run_id": run_id, "dpc": dpc, "metrics": metrics}

if __name__ == "__main__":
    combos = [(dpc, i) for i, dpc in enumerate(DPC_VALUES)]
    print(f"Total combos: {len(combos)}")
    
    results = []
    with ProcessPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(run_combo, dpc, i): i for dpc, i in combos}
        for future in as_completed(futures):
            res = future.result()
            if res:
                results.append(res)
                m = res["metrics"]
                print(f"DPC={res['dpc']:.1f} | NSE={m.get('NSE','N/A')} PBIAS={m.get('PBIAS','N/A')}% Peak={m.get('PeakError','N/A')}% TTP={m.get('TimeToPeakError','N/A')}h")
    
    results.sort(key=lambda x: x.get("metrics", {}).get("NSE", -9999), reverse=True)
    print("\n=== TOP ===")
    for r in results:
        m = r["metrics"]
        print(f"DPC={r['dpc']:.1f} | NSE={m.get('NSE','N/A')} PBIAS={m.get('PBIAS','N/A')}% Peak={m.get('PeakError','N/A')}% TTP={m.get('TimeToPeakError','N/A')}h")
