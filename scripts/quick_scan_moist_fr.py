#!/usr/bin/env python3
"""Quick scan MOIST_IN x FAST_RATIO"""
import os, sys, subprocess, json, shutil
from concurrent.futures import ProcessPoolExecutor, as_completed

SEIMS_DIR = "/workspace/SEIMS"
MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
SEIMS_BIN = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
CHALLENGES_DIR = "/workspace/SEIMS/challenges"

BASE_PARAMS = {
    "ANISOTROPY": 15, "CH_N": 0.05, "CONDUCTIVITY": 100, "DEEP_PERC_RATE": 1.2,
    "FC_ADJUST": 1.0, "GW0": 1.0, "KG": 1.0, "KI": 0.01, "K_BLOW": 1,
    "LAG_SNOW": 0.3, "MACROPORE_FACTOR": 12, "MANNING": 0.08,
    "OL_SPEED_FACTOR": 1, "SNO50COV": 0.5, "SNOCOVMX": 20, "T0": 0.5, "T_SNOW": 0,
}

MOIST_VALUES = [0.55, 0.58, 0.60, 0.62, 0.65]
FR_VALUES = [0.6, 0.7, 0.8, 0.85, 0.9, 0.95]

def run_combo(moist, fr, run_id):
    import tempfile
    sys.path.insert(0, os.path.join(SEIMS_DIR, "seims"))
    from run_seims import MainSEIMS
    
    tmpdir = tempfile.mkdtemp(prefix=f"scan_{run_id}_")
    model_dir = os.path.join(tmpdir, "demo_AndrewsForest30m_model")
    storm_dir = os.path.join(model_dir, "storm")
    os.makedirs(storm_dir)
    
    for fname in ["file.in", "file.out", "config.fig"]:
        shutil.copy(os.path.join(MODEL_DIR, "storm", fname), storm_dir)
    
    params = BASE_PARAMS.copy()
    params["MOIST_IN"] = moist
    params["FAST_RATIO"] = fr
    
    lines = [f"{k}\t{v}\tVC" for k, v in params.items()]
    with open(os.path.join(storm_dir, "param.cali"), "w") as f:
        f.write("\n".join(lines) + "\n")
    
    task_name = f"scan_mfr_{run_id}"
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
        print(f"[{run_id}] No Q.txt")
        shutil.rmtree(tmpdir, ignore_errors=True)
        return None
    
    # Evaluate
    obs_path = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
    eval_cmd = [sys.executable, "/workspace/SEIMS/seims/agent/tools/af_evaluate.py",
                qtxt, obs_path, "1", "/tmp"]
    try:
        subprocess.run(eval_cmd, capture_output=True, timeout=60)
    except:
        pass
    
    # Read metrics from report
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
    
    result_dir = os.path.join(CHALLENGES_DIR, f"QUICK_M{moist}_FR{fr}")
    os.makedirs(result_dir, exist_ok=True)
    shutil.copy(qtxt, result_dir)
    shutil.copy(os.path.join(storm_dir, "param.cali"), result_dir)
    if os.path.exists(report_path):
        shutil.copy(report_path, result_dir)
    plot_path = os.path.join(outdir, "hydrograph_comparison.png")
    if os.path.exists(plot_path):
        shutil.copy(plot_path, result_dir)
    
    shutil.rmtree(tmpdir, ignore_errors=True)
    return {"run_id": run_id, "moist": moist, "fr": fr, "metrics": metrics}

if __name__ == "__main__":
    combos = [(m, f, i) for i, (m, f) in enumerate([(m, f) for m in MOIST_VALUES for f in FR_VALUES])]
    print(f"Total combos: {len(combos)}")
    
    results = []
    with ProcessPoolExecutor(max_workers=16) as executor:
        futures = {executor.submit(run_combo, m, f, i): i for m, f, i in combos}
        for future in as_completed(futures):
            res = future.result()
            if res:
                results.append(res)
                m = res["metrics"]
                print(f"M={res['moist']:.2f} FR={res['fr']:.2f} | NSE={m.get('NSE','N/A'):.4f} PBIAS={m.get('PBIAS','N/A'):.1f}% Peak={m.get('PeakError','N/A'):.1f}% TTP={m.get('TimeToPeakError','N/A'):.1f}h")
    
    results.sort(key=lambda x: x.get("metrics", {}).get("NSE", -9999), reverse=True)
    print("\n=== TOP 5 ===")
    for r in results[:5]:
        m = r["metrics"]
        print(f"M={r['moist']:.2f} FR={r['fr']:.2f} | NSE={m.get('NSE','N/A'):.4f} PBIAS={m.get('PBIAS','N/A'):.1f}% Peak={m.get('PeakError','N/A'):.1f}% TTP={m.get('TimeToPeakError','N/A'):.1f}h")
