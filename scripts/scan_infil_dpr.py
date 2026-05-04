#!/usr/bin/env python3
"""Quick scan of INFIL_FACTOR and DEEP_PERC_RATE based on current best combination."""
import os
import sys
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, '/workspace/SEIMS')
from seims.run_seims import MainSEIMS

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
BIN_DIR = '/workspace/SEIMS/build/seims/bin/seims_project'
DB_NAME = 'demo_AndrewsForest30m_model'
CFG_NAME = 'storm'
MAX_WORKERS = 4
EVAL_SCRIPT = '/workspace/SEIMS/seims/agent/tools/af_evaluate.py'
OBS_FILE = '/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv'

BASE_PARAMS = {
    'ANISOTROPY': 15, 'CH_N': 0.50, 'CONDUCTIVITY': 18,
    'FAST_RATIO': 1.00, 'FC_ADJUST': 1, 'GW0': 0.5, 'KG': 0.1,
    'KI': 0.007, 'K_BLOW': 1, 'LAG_SNOW': 0.3, 'MACROPORE_FACTOR': 21,
    'MANNING': 0.03, 'MOIST_IN': 0.58, 'OL_SPEED_FACTOR': 0.5,
    'SNO50COV': 0.5, 'SNOCOVMX': 20, 'T0': 0.5, 'T_SNOW': 0,
    'INFIL_FACTOR': 0.5, 'DEEP_PERC_RATE': 1.2,
}

SCAN_CONFIGS = [
    {'name': 'IF03', 'INFIL_FACTOR': 0.3},
    {'name': 'IF07', 'INFIL_FACTOR': 0.7},
    {'name': 'DPR06', 'DEEP_PERC_RATE': 0.6},
    {'name': 'DPR20', 'DEEP_PERC_RATE': 2.0},
]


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
            if 'NSE' in line and '=' in line and 'R²' not in line:
                result['NSE'] = float(line.split('=')[1].strip().split()[0])
            elif 'PBIAS' in line and '=' in line:
                result['PBIAS'] = float(line.split('=')[1].strip().split()[0])
            elif 'PeakError' in line and '=' in line:
                result['PeakError'] = float(line.split('=')[1].strip().split()[0])
            elif 'TimeToPeakError' in line and '=' in line:
                result['TimeToPeakError'] = float(line.split('=')[1].strip().split()[0])
    return result


def run_single(cfg):
    task_name = cfg['name']
    params = BASE_PARAMS.copy()
    for k, v in cfg.items():
        if k != 'name':
            params[k] = v
    print(f"[{task_name}] Starting with params: {cfg}")
    try:
        import_parameters(task_name, params)
        copy_file_out_spec(task_name)
        ret, output_dir = run_model(task_name)
        if ret != 0:
            return {'task': task_name, 'error': f'model_exit_{ret}'}
        result = evaluate_result(output_dir)
        if result is None:
            return {'task': task_name, 'error': 'eval_failed'}
        result.update({'task': task_name, 'output_dir': output_dir, 'params': cfg})
        print(f"[{task_name}] Done: NSE={result['NSE']:.4f}, PBIAS={result['PBIAS']:.2f}, PeakErr={result['PeakError']:.2f}, TTP={result['TimeToPeakError']:.2f}")
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'task': task_name, 'error': str(e)}


def main():
    results = []
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(run_single, cfg): cfg for cfg in SCAN_CONFIGS}
        for future in as_completed(futures):
            results.append(future.result())
    
    print("\n" + "=" * 70)
    print("SCAN SUMMARY")
    print("=" * 70)
    valid = [r for r in results if 'NSE' in r and 'error' not in r]
    valid.sort(key=lambda x: x['NSE'], reverse=True)
    for r in valid:
        print(f"{r['task']}: NSE={r['NSE']:.4f}, PBIAS={r['PBIAS']:.2f}%, PeakErr={r['PeakError']:.2f}%, TTP={r['TimeToPeakError']:.2f}h")
    errors = [r for r in results if 'error' in r]
    if errors:
        print("\nErrors:")
        for e in errors:
            print(f"  {e['task']}: {e['error']}")


if __name__ == '__main__':
    main()
