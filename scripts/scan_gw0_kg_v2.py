#!/usr/bin/env python3
"""Parallel parameter scan for GW0 x KG - fixed VALUE field."""
import os
import sys
import time
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, '/workspace/SEIMS')
from seims.run_seims import MainSEIMS
from pymongo import MongoClient

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
BIN_DIR = '/workspace/SEIMS/build/seims/bin/seims_project'
DB_NAME = 'demo_AndrewsForest30m_model'
CFG_NAME = 'storm'
MAX_WORKERS = 16
EVAL_SCRIPT = '/workspace/SEIMS/seims/agent/tools/af_evaluate.py'
OBS_FILE = '/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv'

BASE_PARAMS = {
    'ANISOTROPY': 15, 'CH_N': 0.18, 'CONDUCTIVITY': 66, 'FAST_RATIO': 0.89,
    'FC_ADJUST': 1, 'GW0': 0.5, 'KG': 0.1, 'KI': 0.007,
    'K_BLOW': 1, 'LAG_SNOW': 0.3, 'MACROPORE_FACTOR': 21,
    'MANNING': 0.03, 'MOIST_IN': 0.61, 'OL_SPEED_FACTOR': 0.5,
    'SNO50COV': 0.5, 'SNOCOVMX': 20, 'T0': 0.5, 'T_SNOW': 0,
    'DEEP_PERC_COEF': 1.0, 'DEEP_PERC_RATE': 1.2,
}

GW0_VALUES = [0.0, 0.1, 0.3, 0.5]
KG_VALUES = [0.1, 0.3, 0.5, 1.0]


def generate_param_cali(params):
    lines = [f"{k}\t{v}\tVC" for k, v in params.items()]
    return '\n'.join(lines) + '\n'


def copy_file_out_spec(task_name):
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
    # FIX: C++ requires VALUE field to load parameter from PARAMETERS_SPEC
    client = MongoClient('127.0.0.1', 27017)
    db = client[DB_NAME]
    coll = db['PARAMETERS_SPEC']
    for k, v in params.items():
        coll.update_one(
            {'TASK': task_name, 'NAME': k.upper(), 'SUB_MODEL': CFG_NAME},
            {'$set': {'VALUE': float(v)}}
        )
    client.close()
    print(f'  Fixed VALUE fields for {task_name}')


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
        return task_name, None
    cmd = ['python3', EVAL_SCRIPT, q_file, OBS_FILE, '1', output_dir]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    report = os.path.join(output_dir, 'evaluation_report.md')
    result = {'task': task_name, 'returncode': proc.returncode}
    if os.path.exists(report):
        with open(report) as f:
            for line in f:
                if '| **NSE**' in line:
                    try:
                        parts = [p.strip() for p in line.split('|')]
                        result['NSE'] = float(parts[2])
                    except:
                        pass
                elif '| **PBIAS**' in line:
                    try:
                        parts = [p.strip() for p in line.split('|')]
                        result['PBIAS'] = float(parts[2].replace('%', ''))
                    except:
                        pass
                elif '| **PeakError**' in line:
                    try:
                        parts = [p.strip() for p in line.split('|')]
                        result['PeakError'] = float(parts[2].replace('%', ''))
                    except:
                        pass
                elif '| **TimeToPeakError**' in line:
                    try:
                        parts = [p.strip() for p in line.split('|')]
                        result['TTP'] = float(parts[2].replace('h', '').strip())
                    except:
                        pass
    return task_name, result


def main():
    tasks = []
    for gw0 in GW0_VALUES:
        for kg in KG_VALUES:
            task_name = f'GW{gw0}_KG{kg}'
            params = dict(BASE_PARAMS)
            params['GW0'] = gw0
            params['KG'] = kg
            copy_file_out_spec(task_name)
            import_parameters(task_name, params)
            tasks.append((task_name, params))
            print(f'Prepared {task_name}: GW0={gw0}, KG={kg}')

    print(f'\nRunning {len(tasks)} tasks with {MAX_WORKERS} workers...')
    start = time.time()
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(run_model, tn): tn for tn, _ in tasks}
        results = {}
        for future in as_completed(futures):
            tn = futures[future]
            try:
                rc, outdir = future.result()
                _, eval_res = evaluate(tn, outdir)
                results[tn] = eval_res
                nse = eval_res.get('NSE', 'N/A') if eval_res else 'N/A'
                print(f'  {tn}: rc={rc}, NSE={nse}')
            except Exception as e:
                print(f'  {tn}: ERROR {e}')
                results[tn] = None

    elapsed = time.time() - start
    print(f'\nAll done in {elapsed:.1f}s')

    print('\n=== SUMMARY ===')
    best_nse = -999
    best_task = None
    for tn, res in sorted(results.items()):
        if res and 'NSE' in res:
            print(f'{tn}: NSE={res["NSE"]:.4f} PBIAS={res.get("PBIAS", "N/A")}% PeakError={res.get("PeakError", "N/A")}% TTP={res.get("TTP", "N/A")}h')
            if res['NSE'] > best_nse:
                best_nse = res['NSE']
                best_task = tn
        else:
            print(f'{tn}: FAILED or no result')
    print(f'\nBest: {best_task} with NSE={best_nse:.4f}')


if __name__ == '__main__':
    main()
