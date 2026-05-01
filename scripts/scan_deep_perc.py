#!/usr/bin/env python3
"""
Parallel parameter scan for DEEP_PERC_RATE, FC_ADJUST, GW0, KG, MACROPORE_FACTOR
Target: reduce baseflow, improve NSE > 0.50
"""
import os
import sys
import subprocess
import json
import shutil
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

# Base paths
SEIMS_DIR = "/workspace/SEIMS"
MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm"
SEIMS_BIN = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
EVAL_SCRIPT = "/workspace/SEIMS/seims/agent/tools/af_evaluate.py"
CHALLENGES_DIR = "/workspace/SEIMS/challenges"

# Base parameters (current best)
BASE_PARAMS = {
    "ANISOTROPY": 15,
    "CH_N": 0.18,
    "CONDUCTIVITY": 66,
    "FAST_RATIO": 0.89,
    "FC_ADJUST": 1.0,
    "GW0": 0.5,
    "KG": 0.1,
    "KI": 0.007,
    "K_BLOW": 1,
    "LAG_SNOW": 0.3,
    "MACROPORE_FACTOR": 21,
    "MANNING": 0.03,
    "MOIST_IN": 0.61,
    "OL_SPEED_FACTOR": 0.5,
    "SNO50COV": 0.5,
    "SNOCOVMX": 20,
    "T0": 0.5,
    "T_SNOW": 0,
}

def run_single(params, task_name):
    """Run model with given params and return metrics."""
    outdir = os.path.join(MODEL_DIR, f"OUTPUT_SCAN_{task_name}--")
    
    # Clean old output
    if os.path.exists(outdir):
        shutil.rmtree(outdir)
    
    # Build command
    cmd = [
        SEIMS_BIN,
        "-modeldir", MODEL_DIR,
        "-cfgname", "storm",
        "-simu_mode", "1",
        "-fdir_mtd", "0",
        "-lyr_mtd", "1",
        "-nthread", "1",
        "-task", task_name,
    ]
    
    env = os.environ.copy()
    env["PYTHONPATH"] = os.path.join(SEIMS_DIR, "seims")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)
        if result.returncode != 0:
            print(f"[ERROR] {task_name} failed: {result.stderr[:200]}")
            return None
    except subprocess.TimeoutExpired:
        print(f"[TIMEOUT] {task_name}")
        return None
    except Exception as e:
        print(f"[ERROR] {task_name} exception: {e}")
        return None
    
    # Evaluate
    try:
        eval_cmd = ["python3", EVAL_SCRIPT, outdir]
        eval_result = subprocess.run(eval_cmd, capture_output=True, text=True, env=env, timeout=60)
        if eval_result.returncode != 0:
            print(f"[EVAL_ERROR] {task_name}: {eval_result.stderr[:200]}")
            return None
        
        # Parse metrics from JSON if available
        metrics_file = os.path.join(outdir, "metrics.json")
        if os.path.exists(metrics_file):
            with open(metrics_file) as f:
                metrics = json.load(f)
        else:
            # Parse from evaluation_report.md
            report_file = os.path.join(outdir, "evaluation_report.md")
            metrics = parse_report(report_file)
        
        return metrics
    except Exception as e:
        print(f"[EVAL_ERROR] {task_name} exception: {e}")
        return None

def parse_report(report_path):
    """Parse metrics from evaluation_report.md."""
    metrics = {}
    if not os.path.exists(report_path):
        return metrics
    with open(report_path) as f:
        for line in f:
            if "NSE" in line and "|" in line:
                try:
                    metrics["NSE"] = float(line.split("|")[-2].strip())
                except:
                    pass
            elif "PBIAS" in line and "|" in line:
                try:
                    metrics["PBIAS"] = float(line.split("|")[-2].strip().replace("%", ""))
                except:
                    pass
            elif "PeakError" in line and "|" in line:
                try:
                    metrics["PeakError"] = float(line.split("|")[-2].strip().replace("%", ""))
                except:
                    pass
            elif "TimeToPeakError" in line and "|" in line:
                try:
                    metrics["TimeToPeakError"] = float(line.split("|")[-2].strip().replace("h", ""))
                except:
                    pass
    return metrics

def import_params(params, task_name):
    """Import parameters to MongoDB for a given task."""
    import_param_script = os.path.join(SEIMS_DIR, "scripts", "import_param_spec.py")
    
    # Write param file
    param_file = os.path.join(MODEL_DIR, f"param_{task_name}.cali")
    with open(param_file, "w") as f:
        f.write("NAME\tVALUE\tCHANGE\n")
        for name, value in params.items():
            f.write(f"{name}\t{value}\tVC\n")
    
    # Import to MongoDB
    env = os.environ.copy()
    env["PYTHONPATH"] = os.path.join(SEIMS_DIR, "seims")
    cmd = ["python3", import_param_script, param_file, task_name]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=30)
        if result.returncode != 0:
            print(f"[IMPORT_ERROR] {task_name}: {result.stderr[:200]}")
            return False
        return True
    except Exception as e:
        print(f"[IMPORT_ERROR] {task_name} exception: {e}")
        return False

def run_experiment(args):
    """Worker function for parallel execution."""
    params, task_name = args
    
    # Import params
    if not import_params(params, task_name):
        return None
    
    # Run model
    metrics = run_single(params, task_name)
    
    if metrics:
        metrics["task"] = task_name
        metrics["params"] = params
        print(f"[DONE] {task_name}: NSE={metrics.get('NSE', 'N/A'):.4f}, PBIAS={metrics.get('PBIAS', 'N/A'):.2f}%, PeakError={metrics.get('PeakError', 'N/A'):.2f}%, TTP={metrics.get('TimeToPeakError', 'N/A'):.2f}h")
    
    return metrics

def main():
    # Define scan ranges (focused scan)
    deep_perc_rates = [0.3, 0.6, 1.2, 2.0, 3.0, 5.0]
    fc_adjusts = [0.5, 0.7, 0.9, 1.0]
    gw0s = [0.5, 5, 10, 20]
    kgs = [0.05, 0.1, 0.2, 0.5]
    
    experiments = []
    idx = 0
    for dpr in deep_perc_rates:
        for fc in fc_adjusts:
            for gw0 in gw0s:
                for kg in kgs:
                    params = BASE_PARAMS.copy()
                    params["DEEP_PERC_RATE"] = dpr
                    params["FC_ADJUST"] = fc
                    params["GW0"] = gw0
                    params["KG"] = kg
                    task_name = f"DPR{dpr:.1f}_FC{fc:.1f}_GW{gw0}_KG{kg:.2f}"
                    experiments.append((params, task_name))
                    idx += 1
    
    print(f"Total experiments: {len(experiments)}")
    
    # Run experiments in parallel (16 workers)
    results = []
    with ProcessPoolExecutor(max_workers=16) as executor:
        futures = {executor.submit(run_experiment, exp): exp for exp in experiments}
        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)
    
    # Save results
    results_file = os.path.join(CHALLENGES_DIR, "scan_deep_perc_results.json")
    with open(results_file, "w") as f:
        json.dump(results, f, indent=2)
    
    # Print top 10
    results_sorted = sorted([r for r in results if r.get("NSE") is not None], key=lambda x: x.get("NSE", -999), reverse=True)
    print("\n=== Top 10 Results ===")
    for i, r in enumerate(results_sorted[:10]):
        print(f"{i+1}. {r['task']}: NSE={r['NSE']:.4f}, PBIAS={r.get('PBIAS', 'N/A'):.2f}%, PeakError={r.get('PeakError', 'N/A'):.2f}%, TTP={r.get('TimeToPeakError', 'N/A'):.2f}h")
    
    # Save best param.cali
    if results_sorted:
        best = results_sorted[0]
        best_param_file = os.path.join(CHALLENGES_DIR, "BEST_DEEP_PERC_SCAN", "param.cali")
        os.makedirs(os.path.dirname(best_param_file), exist_ok=True)
        with open(best_param_file, "w") as f:
            f.write("NAME\tVALUE\tCHANGE\n")
            for name, value in best["params"].items():
                f.write(f"{name}\t{value}\tVC\n")
        print(f"\nBest params saved to {best_param_file}")

if __name__ == "__main__":
    main()
