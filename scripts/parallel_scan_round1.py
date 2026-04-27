#!/usr/bin/env python3
"""Round 1: MANNING密集扫描 (16点并行) — 改善峰现时间"""
import os
import sys
import json
import time
import shutil
import subprocess
from multiprocessing import Pool, Manager, Lock

sys.path.insert(0, '/workspace/SEIMS/seims')

# 模型配置
MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
SEIMS_BIN = '/workspace/SEIMS/build/seims/bin/seims_project/seims_omp'
EVAL_SCRIPT = '/workspace/SEIMS/seims/agent/tools/af_evaluate.py'
CFG_NAME = 'storm'
NTHREAD = 1

# Round 1: MANNING 16点扫描
PARAM_RANGES = {
    'MANNING': [
        0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.05,
        0.06, 0.07, 0.08, 0.10, 0.12, 0.15, 0.18, 0.20
    ],
}

# 固定参数 — 当前最佳基线
FIXED_PARAMS = {
    'CH_N': 0.05,
    'GW0': 30,
    'Kg': 0.1,
    'Conductivity': 50,
    'KI': 0.005,
    'FC_ADJUST': 1.3,
    'T0': 0.5,
    'T_snow': 0.0,
    'K_blow': 1.0,
    'lag_snow': 0.3,
    'c_snow6': 3.0,
    'c_snow12': 1.0,
    'SNOCOVMX': 20.0,
    'SNO50COV': 0.5,
    'MOIST_IN': 0.61,
    'FAST_RATIO': 0.3,
    'ANISOTROPY': 15,
}

# Global lock for param.cali access
_param_cali_lock = None

def init_worker(lock):
    global _param_cali_lock
    _param_cali_lock = lock

def write_param_cali(params, filepath):
    """写入param.cali文件。"""
    with open(filepath, 'w') as f:
        for name, value in params.items():
            f.write(f"{name},{value},VC\n")

def import_param_spec(task_name):
    """调用独立脚本导入参数到MongoDB。"""
    cmd = [
        sys.executable, '/workspace/SEIMS/scripts/import_param_spec.py',
        MODEL_DIR, CFG_NAME, task_name
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  Import failed for {task_name}: {result.stderr}")
        return False
    return True

def run_model(task_name):
    """运行SEIMS模型，单线程。"""
    cmd = [
        SEIMS_BIN,
        '-wp', MODEL_DIR,
        '-cfg', CFG_NAME,
        '-mode', '1',
        '-fdir', '0',
        '-lyr', '1',
        '-thread', str(NTHREAD),
        '-task', task_name,
    ]
    env = os.environ.copy()
    env['OMP_NUM_THREADS'] = '1'
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=MODEL_DIR, env=env)
    return result

def evaluate_run(task_name):
    """运行评估脚本。"""
    storm_dir = os.path.join(MODEL_DIR, CFG_NAME)
    output_dirs = [d for d in os.listdir(storm_dir)
                   if d.startswith(f'OUTPUT_D8_{task_name}') or d.endswith(f'-{task_name}-')]
    if not output_dirs:
        output_dirs = [d for d in os.listdir(storm_dir)
                       if task_name in d and d.startswith('OUTPUT_')]
    if not output_dirs:
        return None
    output_dir = os.path.join(storm_dir, output_dirs[0])
    qtxt_path = os.path.join(output_dir, 'Q.txt')
    if not os.path.exists(qtxt_path):
        return None

    obs_path = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
    cmd = [sys.executable, EVAL_SCRIPT, qtxt_path, obs_path, '1', output_dir]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return None

    report_path = os.path.join(output_dir, 'evaluation_report.md')
    if not os.path.exists(report_path):
        return None
    metrics = {}
    with open(report_path, 'r') as f:
        for line in f:
            if '|' in line and 'NSE' in line and '---' not in line:
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 4:
                    try:
                        metrics['NSE'] = float(parts[1])
                        metrics['R2'] = float(parts[2])
                        metrics['RMSE'] = float(parts[3])
                    except:
                        pass
            elif '|' in line and 'PBIAS' in line and '---' not in line:
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 4:
                    try:
                        metrics['PBIAS'] = float(parts[1])
                        metrics['PeakError'] = float(parts[2])
                        metrics['TimeToPeakError'] = float(parts[3])
                    except:
                        pass
            elif '|' in line and 'VolumeError' in line and '---' not in line:
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 4:
                    try:
                        metrics['VolumeError'] = float(parts[1])
                    except:
                        pass
    return metrics

def run_single_combination(args):
    """运行单个参数组合。"""
    idx, manning = args
    task_name = f"R1_M{manning:.3f}"

    print(f"[{idx}] Starting {task_name}: MANNING={manning}")

    params = dict(FIXED_PARAMS)
    params['MANNING'] = manning

    global _param_cali_lock
    if _param_cali_lock is not None:
        _param_cali_lock.acquire()
    try:
        cali_path = os.path.join(MODEL_DIR, CFG_NAME, 'param.cali')
        write_param_cali(params, cali_path)
        if not import_param_spec(task_name):
            if _param_cali_lock is not None:
                _param_cali_lock.release()
            return {'task': task_name, 'status': 'import_failed'}
    finally:
        if _param_cali_lock is not None:
            _param_cali_lock.release()

    start_time = time.time()
    result = run_model(task_name)
    runtime = time.time() - start_time

    if result.returncode != 0:
        if 'Output id QI does not have corresponding output variable' in result.stderr:
            print(f"  [{idx}] QI output error (non-fatal), checking results...")
        else:
            print(f"  [{idx}] Model failed: {result.stderr[:200]}")
            return {'task': task_name, 'status': 'model_failed', 'stderr': result.stderr[:500]}

    metrics = evaluate_run(task_name)
    if metrics is None:
        return {'task': task_name, 'status': 'eval_failed', 'runtime': runtime}

    result_dict = {
        'task': task_name,
        'status': 'success',
        'runtime': runtime,
        'params': params,
        'metrics': metrics,
    }
    nse = metrics.get('NSE')
    nse_str = f"{nse:.4f}" if isinstance(nse, (int, float)) else "N/A"
    pbias = metrics.get('PBIAS')
    pbias_str = f"{pbias:.2f}%" if isinstance(pbias, (int, float)) else "N/A"
    peak = metrics.get('PeakError')
    peak_str = f"{peak:.2f}%" if isinstance(peak, (int, float)) else "N/A"
    ttp = metrics.get('TimeToPeakError')
    ttp_str = f"{ttp:.2f}h" if isinstance(ttp, (int, float)) else "N/A"
    vol = metrics.get('VolumeError')
    vol_str = f"{vol:.2f}%" if isinstance(vol, (int, float)) else "N/A"
    print(f"  [{idx}] Done: NSE={nse_str}, PBIAS={pbias_str}, PeakErr={peak_str}, "
          f"TTP={ttp_str}, VolErr={vol_str}, time={runtime:.0f}s")
    return result_dict

def main():
    combinations = [(i, m) for i, m in enumerate(PARAM_RANGES['MANNING'])]
    print(f"Round 1: MANNING scan — {len(combinations)} combinations")
    print(f"MANNING values: {PARAM_RANGES['MANNING']}")
    print(f"Fixed: MOIST_IN={FIXED_PARAMS['MOIST_IN']}, FAST_RATIO={FIXED_PARAMS['FAST_RATIO']}, "
          f"ANISOTROPY={FIXED_PARAMS['ANISOTROPY']}")

    n_workers = min(16, len(combinations))
    print(f"Using {n_workers} workers (single-threaded per model)...")

    results = []
    lock = Lock()
    with Pool(n_workers, initializer=init_worker, initargs=(lock,)) as pool:
        results = pool.map(run_single_combination, combinations)

    timestamp = time.strftime('%Y%m%d_%H%M%S')
    output_file = f'/workspace/SEIMS/challenges/scan_results_R1_{timestamp}.json'
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {output_file}")

    successful = [r for r in results if r.get('status') == 'success']
    if successful:
        successful.sort(key=lambda x: x['metrics'].get('NSE', -999), reverse=True)
        best = successful[0]
        print(f"\n{'='*60}")
        print(f"Best run: {best['task']}")
        print(f"  NSE={best['metrics']['NSE']:.4f}")
        print(f"  PBIAS={best['metrics']['PBIAS']:.2f}%")
        print(f"  PeakError={best['metrics']['PeakError']:.2f}%")
        print(f"  TimeToPeakError={best['metrics']['TimeToPeakError']:.2f}h")
        print(f"  VolumeError={best['metrics'].get('VolumeError', 'N/A'):.2f}%")
        print(f"  MANNING={best['params']['MANNING']}")
        print(f"{'='*60}")

        # Save best to challenges/BEST_R1/
        best_dir = f'/workspace/SEIMS/challenges/BEST_R1_MANNING{best["params"]["MANNING"]}'
        os.makedirs(best_dir, exist_ok=True)
        storm_dir = os.path.join(MODEL_DIR, CFG_NAME)
        out_dirs = [d for d in os.listdir(storm_dir)
                    if d.startswith(f'OUTPUT_D8_{best["task"]}') or d.endswith(f'-{best["task"]}-')]
        if out_dirs:
            src_dir = os.path.join(storm_dir, out_dirs[0])
            for fname in ['Q.txt', 'evaluation_report.md', 'hydrograph_comparison.png']:
                src = os.path.join(src_dir, fname)
                if os.path.exists(src):
                    shutil.copy2(src, best_dir)
            with open(os.path.join(best_dir, 'param.cali'), 'w') as f:
                for name, value in best['params'].items():
                    f.write(f"{name},{value},VC\n")
            with open(os.path.join(best_dir, 'metrics.json'), 'w') as f:
                json.dump(best['metrics'], f, indent=2)
            print(f"Best run saved to {best_dir}")

        # Print full ranking
        print(f"\n{'='*60}")
        print("Full ranking (by NSE):")
        print(f"{'='*60}")
        print(f"{'Rank':<6} {'MANNING':<8} {'NSE':<8} {'PBIAS':<10} {'PeakErr':<10} {'TTP':<10} {'VolErr':<10}")
        print("-" * 70)
        for rank, r in enumerate(successful, 1):
            m = r['metrics']
            print(f"{rank:<6} {r['params']['MANNING']:<8.3f} {m['NSE']:<8.4f} "
                  f"{m['PBIAS']:<10.2f} {m['PeakError']:<10.2f} {m['TimeToPeakError']:<10.2f} "
                  f"{m.get('VolumeError', 0):<10.2f}")

if __name__ == '__main__':
    main()
