#!/usr/bin/env python3
"""Phase 4 INFIL scan: INFIL_FACTOR × DEEP_PERC_RATE"""
import os, sys, shutil, subprocess
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, '/workspace/SEIMS')
from seims.run_seims import MainSEIMS

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
BIN_DIR = '/workspace/SEIMS/build/seims/bin/seims_project'
DB_NAME = 'demo_AndrewsForest30m_model'
CFG_NAME = 'storm'
MAX_WORKERS = 4

BASE = {
    'ANISOTROPY': 15, 'CH_N': 0.05, 'CONDUCTIVITY': 100,
    'FAST_RATIO': 0.75, 'FC_ADJUST': 1, 'GW0': 1, 'KG': 1,
    'KI': 0.01, 'K_BLOW': 1, 'LAG_SNOW': 0.3, 'MACROPORE_FACTOR': 12,
    'MANNING': 0.08, 'MOIST_IN': 0.15, 'OL_SPEED_FACTOR': 1,
    'SNO50COV': 0.5, 'SNOCOVMX': 20, 'T0': 0.5, 'T_SNOW': 0,
    'DEEP_PERC_COEF': 0.5,
}

GRID = [
    ('I07_D08', {'INFIL_FACTOR': 0.7, 'DEEP_PERC_RATE': 0.8}),
    ('I05_D05', {'INFIL_FACTOR': 0.5, 'DEEP_PERC_RATE': 0.5}),
    ('I09_D12', {'INFIL_FACTOR': 0.9, 'DEEP_PERC_RATE': 1.2}),
    ('I07_D12', {'INFIL_FACTOR': 0.7, 'DEEP_PERC_RATE': 1.2}),
]

def generate_cali(overrides):
    params = dict(BASE)
    params.update(overrides)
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

def import_params(task_name, overrides):
    model = MainSEIMS(model_dir=MODEL_DIR, cfg_name=CFG_NAME, bin_dir=BIN_DIR,
                      db_name=DB_NAME, task_name=task_name)
    cali_path = os.path.join(MODEL_DIR, f'param_cali_{task_name}.txt')
    with open(cali_path, 'w') as f:
        f.write(generate_cali(overrides))
    orig = model.modelcfgs.filecali
    model.modelcfgs.filecali = cali_path
    try:
        model.ImportCalibratedParameters()
    finally:
        model.modelcfgs.filecali = orig

def run_one(item):
    task_name, overrides = item
    print(f"[START] {task_name}")
    copy_file_out_spec(task_name)
    import_params(task_name, overrides)
    model = MainSEIMS(model_dir=MODEL_DIR, cfg_name=CFG_NAME, bin_dir=BIN_DIR,
                      db_name=DB_NAME, task_name=task_name, simu_mode=1,
                      fdirmtd=0, lyrmtd=1, nthread=1)
    outdir = os.path.join(MODEL_DIR, CFG_NAME, model.output_name)
    if os.path.exists(outdir):
        shutil.rmtree(outdir)
    proc = subprocess.Popen(model.CommandString, shell=True, cwd=MODEL_DIR,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    stdout, _ = proc.communicate()
    log_path = os.path.join(MODEL_DIR, f'run_{task_name}.log')
    with open(log_path, 'wb') as f:
        f.write(stdout)
    print(f"[DONE] {task_name} -> {outdir}")
    return task_name, proc.returncode, outdir

if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        results = list(executor.map(run_one, GRID))
    for task, rc, outdir in results:
        print(f"{task}: rc={rc}, out={outdir}")
