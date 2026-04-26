#!/usr/bin/env python3
"""Round 5: 高Conductivity扩展搜索"""
import multiprocessing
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
NUM_WORKERS = 16
DB_NAME = "demo_AndrewsForest30m_model"

param_lock = None

def init_worker(lock):
    global param_lock
    param_lock = lock

def prepare_work_dirs(n):
    dirs = []
    for i in range(n):
        tmp_dir = f"/tmp/seims_run_{i:03d}/demo_AndrewsForest30m_model"
        if os.path.exists(f"/tmp/seims_run_{i:03d}"):
            shutil.rmtree(f"/tmp/seims_run_{i:03d}")
        os.makedirs(f"/tmp/seims_run_{i:03d}", exist_ok=True)
        shutil.copytree(BASE_MODEL_DIR, tmp_dir,
                        ignore=shutil.ignore_patterns("OUTPUT_*", "*.log"))
        dirs.append(tmp_dir)
    return dirs

def update_mongodb_param(name, value):
    cmd = [
        "mongosh", "--quiet", "--eval",
        f"""db.getSiblingDB('{DB_NAME}').PARAMETERS_SPEC.updateOne(
            {{NAME: '{name.upper()}'}},
            {{$set: {{IMPACT: {value}}}}},
            {{upsert: true}}
        )"""
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0

def import_params(params):
    for name, value in params.items():
        if not update_mongodb_param(name, value):
            return False
    return True

def run_single(args):
    params, work_dir, run_id, round_name = args
    
    name = f"{round_name}_run{run_id:03d}"
    param_str = "_".join([f"{k}{v}" for k, v in sorted(params.items())])
    challenge_name = f"{name}_{param_str}"
    
    start_time = time.time()
    
    with param_lock:
        if not import_params(params):
            return {"name": name, "params": params, "error": "param_import_failed"}
        
        storm_dir = os.path.join(work_dir, "storm")
        for d in os.listdir(storm_dir):
            if d.startswith("OUTPUT_D8_"):
                shutil.rmtree(os.path.join(storm_dir, d), ignore_errors=True)
        
        cmd = [
            SEIMS_EXE,
            "-wp", work_dir,
            "-cfg", "storm",
            "-mode", "1",
            "-fdir", "0",
            "-lyr", "1",
            "-thread", "1"
        ]
        env = os.environ.copy()
        env["OMP_NUM_THREADS"] = "1"
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        time.sleep(3)
    
    try:
        proc.wait(timeout=600)
    except subprocess.TimeoutExpired:
        proc.kill()
        return {"name": name, "params": params, "error": "timeout"}
    
    if proc.returncode != 0:
        return {"name": name, "params": params, "error": f"model_failed_{proc.returncode}"}
    
    storm_dir = os.path.join(work_dir, "storm")
    output_dirs = [d for d in os.listdir(storm_dir) if d.startswith("OUTPUT_D8_")]
    if not output_dirs:
        return {"name": name, "params": params, "error": "no_output"}
    
    output_dir = os.path.join(storm_dir, output_dirs[0])
    q_file = os.path.join(output_dir, "Q.txt")
    obs_file = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
    
    subprocess.run(
        [sys.executable, EVAL_SCRIPT, q_file, obs_file, "1", output_dir],
        capture_output=True, text=True, cwd="/workspace/SEIMS"
    )
    
    report_file = os.path.join(output_dir, "evaluation_report.md")
    if not os.path.exists(report_file):
        return {"name": name, "params": params, "error": "no_report"}
    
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
    
    challenge_dir = os.path.join(CHALLENGES_DIR, challenge_name)
    os.makedirs(challenge_dir, exist_ok=True)
    for fname in ["Q.txt", "evaluation_report.md", "hydrograph_comparison.png"]:
        src = os.path.join(output_dir, fname)
        if os.path.exists(src):
            shutil.copy2(src, challenge_dir)
    
    param_cali = os.path.join(challenge_dir, "param.cali")
    with open(param_cali, "w") as f:
        for name, value in params.items():
            f.write(f"{name.upper()},{value},VC\n")
    
    metrics_file = os.path.join(challenge_dir, "metrics.json")
    with open(metrics_file, "w") as f:
        json.dump(metrics, f, indent=2)
    
    elapsed = time.time() - start_time
    nse_str = f"{metrics['NSE']:.4f}" if isinstance(metrics.get('NSE'), (int, float)) else "N/A"
    pbias_str = f"{metrics['PBIAS']:.2f}%" if isinstance(metrics.get('PBIAS'), (int, float)) else "N/A"
    ttp_str = f"{metrics['TimeToPeakError']:.2f}h" if isinstance(metrics.get('TimeToPeakError'), (int, float)) else "N/A"
    print(f"[{name}] NSE={nse_str}, PBIAS={pbias_str}, TTP={ttp_str}, 耗时={elapsed:.1f}s")
    
    return {"name": name, "params": params, **metrics}

def main():
    round5_params = []
    # 基于MOIST=0.58（时间好）扩展Conductivity
    for cond in [15, 20, 25, 30, 40, 50, 60]:
        round5_params.append({
            "MANNING": 0.08,
            "GW0": 40,
            "KG": 0.1,
            "MOIST_IN": 0.58,
            "CONDUCTIVITY": cond,
            "KI": 0.005,
            "FC_ADJUST": 1.3
        })
    # 基于MOIST=0.6（NSE好）扩展Conductivity
    for cond in [25, 30, 40, 50, 60]:
        round5_params.append({
            "MANNING": 0.08,
            "GW0": 40,
            "KG": 0.1,
            "MOIST_IN": 0.6,
            "CONDUCTIVITY": cond,
            "KI": 0.005,
            "FC_ADJUST": 1.3
        })
    
    print(f"\n{'='*60}")
    print(f"开始 R5_HIGH_COND: {len(round5_params)} 组参数")
    print(f"{'='*60}")
    
    work_dirs = prepare_work_dirs(NUM_WORKERS)
    args_list = []
    for i, params in enumerate(round5_params):
        work_dir = work_dirs[i % NUM_WORKERS]
        args_list.append((params, work_dir, i, "R5_HIGH_COND"))
    
    lock = multiprocessing.Lock()
    with multiprocessing.Pool(processes=NUM_WORKERS, initializer=init_worker, initargs=(lock,)) as pool:
        results = pool.map(run_single, args_list)
    
    print(f"\n{'='*60}")
    print("R5 汇总结果")
    print(f"{'='*60}")
    print(f"{'名称':<30} {'NSE':>8} {'PBIAS':>10} {'PeakErr':>10} {'TTP':>8}")
    print("-" * 60)
    
    valid_results = [r for r in results if "error" not in r]
    valid_results.sort(key=lambda x: x.get("NSE", -999), reverse=True)
    
    for r in valid_results:
        nse = r.get('NSE', 'N/A')
        nse_str = f"{nse:>8.4f}" if isinstance(nse, (int, float)) else f"{str(nse):>8}"
        pbias = r.get('PBIAS', 'N/A')
        pbias_str = f"{pbias:>9.2f}%" if isinstance(pbias, (int, float)) else f"{str(pbias):>9}"
        peak = r.get('PeakError', 'N/A')
        peak_str = f"{peak:>9.2f}%" if isinstance(peak, (int, float)) else f"{str(peak):>9}"
        ttp = r.get('TimeToPeakError', 'N/A')
        ttp_str = f"{ttp:>7.2f}h" if isinstance(ttp, (int, float)) else f"{str(ttp):>7}"
        print(f"{r['name']:<30} {nse_str} {pbias_str} {peak_str} {ttp_str}")
    
    best = valid_results[0]
    print(f"\n[最佳R5] {best['name']}: C={best['params']['CONDUCTIVITY']}, MOIST={best['params']['MOIST_IN']}, NSE={best.get('NSE','N/A'):.4f}, TTP={best.get('TimeToPeakError','N/A'):.2f}h")
    
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    result_file = os.path.join(CHALLENGES_DIR, f"scan_results_R5_{timestamp}.json")
    with open(result_file, "w") as f:
        json.dump(valid_results, f, indent=2)
    print(f"完整结果已保存: {result_file}")

if __name__ == "__main__":
    main()
