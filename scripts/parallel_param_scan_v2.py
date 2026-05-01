#!/usr/bin/env python3
"""Parallel parameter scan for SEIMS - fixed version."""
import os
import sys
import json
import time
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, '/workspace/SEIMS')
from seims.run_seims import MainSEIMS

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
BIN_DIR = '/workspace/SEIMS/build/seims/bin/seims_project'
DB_NAME = 'demo_AndrewsForest30m_model'
CFG_NAME = 'storm'
MAX_WORKERS = 16
EVAL_SCRIPT = '/workspace/SEIMS/seims/agent/tools/af_evaluate.py'
OBS_FILE = '/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv'

BASE_PARAMS = {
    'ANISOTROPY': 15, 'CH_N': 0.05, 'CONDUCTIVITY': 100,
    'DEEP_PERC_COEF': 0.3, 'DEEP_PERC_RATE': 1.2, 'FAST_RATIO': 0.8,
    'FC_ADJUST': 1, 'GW0': 1, 'KG': 1, 'KI': 0.01,
    'K_BLOW': 1, 'LAG_SNOW': 0.3, 'MACROPORE_FACTOR': 12,
    'MANNING': 0.08, 'MOIST_IN': 0.58, 'OL_SPEED_FACTOR': 1,
    'SNO50COV': 0.5, 'SNOCOVMX': 20, 'T0': 0.5, 'T_SNOW': 0,
}

# Grid to scan: ANISOTROPY × MACROPORE_FACTOR
ANISO_VALUES = [10, 20, 30, 50]
MACRO_VALUES = [6, 12, 20, 30]


def generate_param_cali(params):
    lines = [f"{k}\t{v}\tVC" for k, v in params.items()]
    return '\n'.join(lines) + '\n'


def copy_file_out_spec(task_name):
    from pymongo import MongoClient
    client = MongoClient('127.0.0.1', 27017)
    db = client[DB_NAME]
    coll = db['FILE_OUT_SPEC']
    coll.delete_many({'TASK': task_name})
    for doc in coll.find({'TASK': 'SingleRun'}):
        doc.pop('_id', None)
        doc['TASK'] = task_name
        coll.insert_one(doc)
    client.close()


def import_parameters(task_name, params):
    model = MainSEIMS(model_dir=MODEL_DIR, cfg_name=CFG_NAME, bin_dir=BIN_DIR,
                      db_name=DB_NAME, task_name=task_name)
    cali_path = os.path.join(MODEL_DIR, f'param_cali_{task_name}.txt')
    with open(cali_path, 'w') as f:
        f.write(generate_param_cali(params))
    orig = model.modelcfgs.filecali
    model.modelcfgs.filecali = cali_path
    try:
        model.ImportCalibratedParameters()
    finally:
        model.modelcfgs.filecali = orig


def run_model(task_name):
    model = MainSEIMS(model_dir=MODEL_DIR, cfg_name=CFG_NAME, bin_dir=BIN_DIR,
                      db_name=DB_NAME, task_name=task_name, simu_mode=1,
                      fdirmtd=0, lyrmtd=1, nthread=1)
    output_dir = os.path.join(MODEL_DIR, CFG_NAME, model.output_name)
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    proc = subprocess.Popen(model.CommandString, shell=True, cwd=MODEL_DIR,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    stdout, _ = proc.communicate()
    with open(os.path.join(MODEL_DIR, f'run_{task_name}.log'), 'wb') as f:
        f.write(stdout)
    return proc.returncode, output_dir


def evaluate_result(output_dir):
    qfile = os.path.join(output_dir, 'Q.txt')
    if not os.path.exists(qfile):
        return None
    cmd = f"cd /workspace/SEIMS && PYTHONPATH=seims python3 {EVAL_SCRIPT} {qfile} {OBS_FILE} 1 {output_dir}"
    proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    stdout, _ = proc.communicate()
    with open(os.path.join(output_dir, 'eval_stdout.txt'), 'wb') as f:
        f.write(stdout)
    if proc.returncode != 0:
        return None
    report = os.path.join(output_dir, 'evaluation_report.md')
    if not os.path.exists(report):
        return None
    result = {}
    with open(report, 'r') as f:
        for line in f:
            if 'NSE' in line and '=' in line: result['NSE'] = float(line.split('=')[1].strip())
            elif 'PBIAS' in line and '=' in line: result['PBIAS'] = float(line.split('=')[1].strip())
            elif 'PeakError' in line and '=' in line: result['PeakError'] = float(line.split('=')[1].strip())
            elif 'TimeToPeakError' in line and '=' in line: result['TimeToPeakError'] = float(line.split('=')[1].strip())
            elif 'RMSE' in line and '=' in line: result['RMSE'] = float(line.split('=')[1].strip())
    return result


def run_single_combination(aniso, macro):
    task_name = f"Scan_A{aniso:02d}_M{macro:02d}"
    params = BASE_PARAMS.copy()
    params['ANISOTROPY'] = aniso
    params['MACROPORE_FACTOR'] = macro
    print(f"[{task_name}] Starting ANISOTROPY={aniso}, MACROPORE_FACTOR={macro}")
    try:
        import_parameters(task_name, params)
        copy_file_out_spec(task_name)
        ret, output_dir = run_model(task_name)
        if ret != 0:
            return {'task': task_name, 'ANISOTROPY': aniso, 'MACROPORE_FACTOR': macro, 'error': f'model_exit_{ret}'}
        result = evaluate_result(output_dir)
        if result is None:
            return {'task': task_name, 'ANISOTROPY': aniso, 'MACROPORE_FACTOR': macro, 'error': 'eval_failed'}
        result.update({'task': task_name, 'ANISOTROPY': aniso, 'MACROPORE_FACTOR': macro, 'output_dir': output_dir})
        print(f"[{task_name}] Done: NSE={result['NSE']:.4f}, PBIAS={result['PBIAS']:.2f}, PeakErr={result['PeakError']:.2f}, TTP={result['TimeToPeakError']:.2f}")
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'task': task_name, 'ANISOTROPY': aniso, 'MACROPORE_FACTOR': macro, 'error': str(e)}


def main():
    combos = [(a, m) for a in ANISO_VALUES for m in MACRO_VALUES]
    print(f"Scanning {len(combos)} combinations with {MAX_WORKERS} workers...")
    results = []
    start = time.time()
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(run_single_combination, a, m): (a, m) for a, m in combos}
        for future in as_completed(futures):
            try:
                results.append(future.result())
            except Exception as e:
                a, m = futures[future]
                results.append({'task': f'Scan_A{a:02d}_M{m:02d}', 'ANISOTROPY': a, 'MACROPORE_FACTOR': m, 'error': str(e)})
    elapsed = time.time() - start
    
    results_path = os.path.join(MODEL_DIR, 'parallel_scan_aniso_macro.json')
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    valid = [r for r in results if 'NSE' in r and 'error' not in r]
    valid.sort(key=lambda x: x['NSE'], reverse=True)
    
    print("\n" + "=" * 70)
    print("SCAN SUMMARY")
    print("=" * 70)
    print(f"Elapsed time: {elapsed:.1f}s")
    print(f"{'Rank':<6} {'Task':<20} {'ANISO':<6} {'MACRO':<6} {'NSE':<8} {'PBIAS':<8} {'PeakErr':<8} {'TTP':<8}")
    print("-" * 70)
    for i, r in enumerate(valid):
        print(f"{i+1:<6} {r['task']:<20} {r['ANISOTROPY']:<6} {r['MACROPORE_FACTOR']:<6} {r['NSE']:<8.4f} {r['PBIAS']:<8.2f} {r['PeakError']:<8.2f} {r['TimeToPeakError']:<8.2f}")
    
    errors = [r for r in results if 'error' in r]
    if errors:
        print("\nErrors:")
        for e in errors:
            print(f"  {e['task']}: {e['error']}")
    print(f"\nResults saved to: {results_path}")

if __name__ == '__main__':
    main()
