#!/usr/bin/env python3
"""Scan MANNING × OL_SPEED_FACTOR × FAST_RATIO to improve NSE while keeping good timing."""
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
    'FC_ADJUST': 1, 'GW0': 3, 'INFIL_FACTOR': 0.9,
    'KG': 0.5, 'KI': 0.01, 'K_BLOW': 1,
    'LAG_SNOW': 0.3, 'MACROPORE_FACTOR': 12,
    'MOIST_IN': 0.595, 'SNO50COV': 0.5,
    'SNOCOVMX': 20, 'T0': 0.5, 'T_SNOW': 0,
}

MANNING_VALUES = [0.05, 0.07]
OLF_VALUES = [1.5, 2.0]
FR_VALUES = [0.85, 0.9]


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


def evaluate(task_name, output_dir):
    q_file = os.path.join(output_dir, 'Q.txt')
    if not os.path.exists(q_file):
        return {'task': task_name, 'error': 'Q.txt not found'}
    cmd = ['python3', EVAL_SCRIPT, q_file, OBS_FILE, '1', output_dir]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        return {'task': task_name, 'error': proc.stderr}
    report = os.path.join(output_dir, 'evaluation_report.md')
    result = {'task': task_name}
    if os.path.exists(report):
        with open(report) as f:
            for line in f:
                if 'NSE' in line and '|' in line:
                    try:
                        result['NSE'] = float(line.split('|')[2].strip())
                    except:
                        pass
                if 'PBIAS' in line and '|' in line:
                    try:
                        result['PBIAS'] = float(line.split('|')[2].strip().replace('%', ''))
                    except:
                        pass
                if 'PeakError' in line and '|' in line:
                    try:
                        result['PeakError'] = float(line.split('|')[2].strip().replace('%', ''))
                    except:
                        pass
                if 'TimeToPeakError' in line and '|' in line:
                    try:
                        result['TTP'] = float(line.split('|')[2].strip().replace('h', ''))
                    except:
                        pass
    return result


def run_one(params, task_name):
    copy_file_out_spec(task_name)
    import_parameters(task_name, params)
    rc, output_dir = run_model(task_name)
    if rc != 0:
        return {'task': task_name, 'error': f'model exit code {rc}'}
    return evaluate(task_name, output_dir)


def main():
    tasks = []
    for m in MANNING_VALUES:
        for o in OLF_VALUES:
            for f in FR_VALUES:
                params = {**BASE_PARAMS, 'MANNING': m, 'OL_SPEED_FACTOR': o, 'FAST_RATIO': f}
                task_name = f"NSE_M{m:.2f}_O{o:.1f}_F{f:.2f}"
                tasks.append((params, task_name))

    print(f"Total tasks: {len(tasks)}")
    results = []
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(run_one, p, t): t for p, t in tasks}
        for future in as_completed(futures):
            task_name = futures[future]
            try:
                res = future.result(timeout=600)
                results.append(res)
                print(f"[{task_name}] {res}")
            except Exception as e:
                print(f"[{task_name}] ERROR: {e}")
                results.append({'task': task_name, 'error': str(e)})

    out_json = os.path.join(MODEL_DIR, 'nse_improve_scan.json')
    with open(out_json, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_json}")

    print("\n=== SUMMARY (Good Timing: TTP < 12h) ===")
    valid = [r for r in results if 'NSE' in r and abs(r.get('TTP', 999)) < 12]
    valid.sort(key=lambda x: x.get('NSE', -999), reverse=True)
    for r in valid:
        print(f"{r['task']}: NSE={r.get('NSE'):.4f}, PBIAS={r.get('PBIAS'):.2f}%, "
              f"PeakError={r.get('PeakError'):.2f}%, TTP={r.get('TTP'):.2f}h")

    print("\n=== ALL RESULTS ===")
    all_valid = [r for r in results if 'NSE' in r]
    all_valid.sort(key=lambda x: x.get('NSE', -999), reverse=True)
    for r in all_valid:
        print(f"{r['task']}: NSE={r.get('NSE'):.4f}, TTP={r.get('TTP'):.2f}h")


if __name__ == '__main__':
    main()
