#!/usr/bin/env python3
"""综合扫描：OL_SPEED_FACTOR x MACROPORE_FACTOR (4x4=16组合)"""
import os
import sys
import json
import time
import shutil
import subprocess
from multiprocessing import Pool, Lock

sys.path.insert(0, '/workspace/SEIMS/seims')

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
SEIMS_BIN = '/workspace/SEIMS/build/seims/bin/seims_project/seims_omp'
EVAL_SCRIPT = '/workspace/SEIMS/seims/agent/tools/af_evaluate.py'
CFG_NAME = 'storm'

# 扫描网格
SPEED_FACTORS = [1.0, 2.0, 5.0, 10.0]
MACROPORE_FACTORS = [0.0, 5.0, 20.0, 50.0]

FIXED_PARAMS = {
    'MANNING': 0.08, 'CH_N': 0.05, 'GW0': 30, 'Kg': 0.1,
    'Conductivity': 50, 'KI': 0.001, 'FC_ADJUST': 1.3,
    'T0': 0.5, 'T_snow': 0.0, 'K_blow': 1.0, 'lag_snow': 0.3,
    'c_snow6': 3.0, 'c_snow12': 1.0, 'SNOCOVMX': 20.0, 'SNO50COV': 0.5,
    'MOIST_IN': 0.61, 'FAST_RATIO': 0.3, 'ANISOTROPY': 15,
}

_param_cali_lock = None

def init_worker(lock):
    global _param_cali_lock
    _param_cali_lock = lock

def write_param_cali(params, filepath):
    with open(filepath, 'w') as f:
        for name, value in params.items():
            f.write(f"{name},{value},VC\n")

def import_param_spec(task_name):
    cmd = [sys.executable, '/workspace/SEIMS/scripts/import_param_spec.py', MODEL_DIR, CFG_NAME, task_name]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0

def run_model(task_name):
    cmd = [SEIMS_BIN, '-wp', MODEL_DIR, '-cfg', CFG_NAME, '-mode', '1', '-fdir', '0', '-lyr', '1', '-thread', '1', '-task', task_name]
    env = os.environ.copy()
    env['OMP_NUM_THREADS'] = '1'
    return subprocess.run(cmd, capture_output=True, text=True, cwd=MODEL_DIR, env=env)

def evaluate_run(task_name):
    storm_dir = os.path.join(MODEL_DIR, CFG_NAME)
    output_dirs = [d for d in os.listdir(storm_dir) if task_name in d and d.startswith('OUTPUT_')]
    if not output_dirs:
        return None
    output_dir = os.path.join(storm_dir, output_dirs[0])
    report_path = os.path.join(output_dir, 'evaluation_report.md')
    if not os.path.exists(report_path):
        qtxt = os.path.join(output_dir, 'Q.txt')
        if os.path.exists(qtxt):
            obs = '/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv'
            subprocess.run([sys.executable, EVAL_SCRIPT, qtxt, obs, '1', output_dir], capture_output=True, text=True)
    if not os.path.exists(report_path):
        return None
    metrics = {}
    with open(report_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line.startswith('|') or '---' in line:
                continue
            parts = [p.strip() for p in line.split('|')]
            if len(parts) < 4:
                continue
            key = parts[1].replace('**', '')
            val_str = parts[2]
            try:
                if key == 'NSE': metrics['NSE'] = float(val_str)
                elif key == 'PBIAS': metrics['PBIAS'] = float(val_str.replace('%', ''))
                elif key == 'PeakError': metrics['PeakError'] = float(val_str.replace('%', ''))
                elif key == 'VolumeError': metrics['VolumeError'] = float(val_str.replace('%', ''))
                elif key == 'TimeToPeakError': metrics['TimeToPeakError'] = float(val_str.replace('h', '').replace(' ', ''))
            except:
                pass
    return metrics

def run_single(args):
    idx, speed, macro = args
    task_name = f"COMB_{idx:02d}_S{speed:.1f}_M{macro:.1f}"
    print(f"[{idx}] Starting {task_name}: SPEED={speed}, MACRO={macro}")

    params = dict(FIXED_PARAMS)
    params['OL_SPEED_FACTOR'] = speed
    params['MACROPORE_FACTOR'] = macro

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

    if result.returncode != 0 and 'Output id QI' not in result.stderr:
        print(f"  [{idx}] Model failed: {result.stderr[:200]}")
        return {'task': task_name, 'status': 'model_failed'}

    metrics = evaluate_run(task_name)
    if metrics is None:
        return {'task': task_name, 'status': 'eval_failed', 'runtime': runtime}

    nse = metrics.get('NSE')
    nse_str = f"{nse:.4f}" if isinstance(nse, (int, float)) else "N/A"
    pbias = metrics.get('PBIAS')
    pbias_str = f"{pbias:.2f}%" if isinstance(pbias, (int, float)) else "N/A"
    ttp = metrics.get('TimeToPeakError')
    ttp_str = f"{ttp:.2f}h" if isinstance(ttp, (int, float)) else "N/A"
    print(f"  [{idx}] Done: S={speed:.1f} M={macro:.1f} NSE={nse_str} PBIAS={pbias_str} TTP={ttp_str} time={runtime:.0f}s")

    return {'task': task_name, 'status': 'success', 'runtime': runtime, 'params': params, 'metrics': metrics}

def main():
    combinations = []
    idx = 0
    for speed in SPEED_FACTORS:
        for macro in MACROPORE_FACTORS:
            combinations.append((idx, speed, macro))
            idx += 1

    print(f"Combined scan: {len(combinations)} combinations")
    print(f"SPEED_FACTORS: {SPEED_FACTORS}")
    print(f"MACROPORE_FACTORS: {MACROPORE_FACTORS}")

    n_workers = min(16, len(combinations))
    print(f"Using {n_workers} workers...")

    lock = Lock()
    with Pool(n_workers, initializer=init_worker, initargs=(lock,)) as pool:
        results = pool.map(run_single, combinations)

    timestamp = time.strftime('%Y%m%d_%H%M%S')
    output_file = f'/workspace/SEIMS/challenges/scan_results_COMBINED_{timestamp}.json'
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {output_file}")

    successful = [r for r in results if r.get('status') == 'success']
    if successful:
        successful.sort(key=lambda x: x['metrics'].get('NSE', -999), reverse=True)
        best = successful[0]
        print(f"\nBest: SPEED={best['params']['OL_SPEED_FACTOR']:.1f}, MACRO={best['params']['MACROPORE_FACTOR']:.1f}")
        m = best['metrics']
        print(f"  NSE={m.get('NSE', 'N/A')}")
        print(f"  PBIAS={m.get('PBIAS', 'N/A')}%")
        print(f"  PeakError={m.get('PeakError', 'N/A')}%")
        print(f"  TTP={m.get('TimeToPeakError', 'N/A')}h")

        best_dir = f'/workspace/SEIMS/challenges/BEST_COMBINED_S{best["params"]["OL_SPEED_FACTOR"]:.1f}_M{best["params"]["MACROPORE_FACTOR"]:.1f}'
        os.makedirs(best_dir, exist_ok=True)
        storm_dir = os.path.join(MODEL_DIR, CFG_NAME)
        out_dirs = [d for d in os.listdir(storm_dir) if best['task'] in d and d.startswith('OUTPUT_')]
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

        print(f"\n{'='*70}")
        print("Full ranking (by NSE):")
        print(f"{'='*70}")
        print(f"{'Rank':<6} {'SPEED':<8} {'MACRO':<8} {'NSE':<8} {'PBIAS':<10} {'PeakErr':<10} {'TTP':<10}")
        print("-" * 70)
        for rank, r in enumerate(successful, 1):
            m = r['metrics']
            nse = m.get('NSE', 'N/A')
            nse_str = f"{nse:.4f}" if isinstance(nse, (int, float)) else "N/A"
            pbias = m.get('PBIAS', 'N/A')
            pbias_str = f"{pbias:.2f}" if isinstance(pbias, (int, float)) else "N/A"
            peak = m.get('PeakError', 'N/A')
            peak_str = f"{peak:.2f}" if isinstance(peak, (int, float)) else "N/A"
            ttp = m.get('TimeToPeakError', 'N/A')
            ttp_str = f"{ttp:.2f}" if isinstance(ttp, (int, float)) else "N/A"
            print(f"{rank:<6} {r['params']['OL_SPEED_FACTOR']:<8.1f} {r['params']['MACROPORE_FACTOR']:<8.1f} {nse_str:<8} {pbias_str:<10} {peak_str:<10} {ttp_str:<10}")

if __name__ == '__main__':
    main()
