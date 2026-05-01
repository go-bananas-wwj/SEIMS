#!/usr/bin/env python3
"""
Parallel parameter scan for SEIMS model calibration.
Runs multiple parameter combinations concurrently using ProcessPoolExecutor.
"""
import os
import sys
import json
import time
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed

# Add SEIMS to path
sys.path.insert(0, '/workspace/SEIMS')
from seims.run_seims import MainSEIMS

# Configuration
MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
BIN_DIR = '/workspace/SEIMS/build/seims/bin/seims_project'
DB_NAME = 'demo_AndrewsForest30m_model'
CFG_NAME = 'storm'
MAX_WORKERS = 16

# Base parameters (from baseline)
BASE_PARAMS = {
    'ANISOTROPY': 15,
    'CH_N': 0.05,
    'CONDUCTIVITY': 100,
    'DEEP_PERC_COEF': 0.3,
    'DEEP_PERC_RATE': 1.2,
    'FAST_RATIO': 0.8,
    'FC_ADJUST': 1,
    'GW0': 1,
    'KG': 1,
    'KI': 0.01,
    'K_BLOW': 1,
    'LAG_SNOW': 0.3,
    'MACROPORE_FACTOR': 12,
    'MANNING': 0.08,
    'MOIST_IN': 0.58,
    'OL_SPEED_FACTOR': 1,
    'SNO50COV': 0.5,
    'SNOCOVMX': 20,
    'T0': 0.5,
    'T_SNOW': 0,
}

# Parameter grid to scan
KI_VALUES = [0.01, 0.02, 0.03, 0.05]
FAST_RATIO_VALUES = [0.6, 0.8, 0.9, 0.95]


def generate_param_cali(params):
    """Generate param.cali content from dict."""
    lines = []
    for name, value in params.items():
        lines.append(f"{name}\t{value}\tVC")
    return '\n'.join(lines) + '\n'


def copy_file_out_spec(task_name):
    """Copy FILE_OUT_SPEC from SingleRun to new task_name."""
    from pymongo import MongoClient
    client = MongoClient('127.0.0.1', 27017)
    db = client[DB_NAME]
    coll = db['FILE_OUT_SPEC']
    
    # Delete existing specs for this task
    coll.delete_many({'TASK': task_name})
    
    # Copy from SingleRun
    source_docs = list(coll.find({'TASK': 'SingleRun'}))
    for doc in source_docs:
        doc.pop('_id', None)
        doc['TASK'] = task_name
        coll.insert_one(doc)
    
    client.close()
    return len(source_docs)


def import_parameters(task_name, params):
    """Import parameters to MongoDB for a specific task."""
    model = MainSEIMS(
        model_dir=MODEL_DIR,
        cfg_name=CFG_NAME,
        bin_dir=BIN_DIR,
        db_name=DB_NAME,
        task_name=task_name,
    )
    # Write temporary param.cali
    cali_path = os.path.join(MODEL_DIR, f'param_cali_{task_name}.txt')
    with open(cali_path, 'w') as f:
        f.write(generate_param_cali(params))
    
    # Temporarily swap filecali
    original_filecali = model.modelcfgs.filecali
    model.modelcfgs.filecali = cali_path
    try:
        model.ImportCalibratedParameters()
    finally:
        model.modelcfgs.filecali = original_filecali
    return cali_path


def run_model(task_name):
    """Run SEIMS model for a specific task."""
    model = MainSEIMS(
        model_dir=MODEL_DIR,
        cfg_name=CFG_NAME,
        bin_dir=BIN_DIR,
        db_name=DB_NAME,
        task_name=task_name,
        simu_mode=1,
        fdirmtd=0,
        lyrmtd=1,
        nthread=1,
    )
    # Clean previous output for this task
    output_dir = os.path.join(MODEL_DIR, model.output_name)
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    
    cmd_str = model.CommandString
    print(f"[{task_name}] Running: {cmd_str}")
    
    # Run model using subprocess
    proc = subprocess.Popen(
        cmd_str,
        shell=True,
        cwd=MODEL_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    stdout, _ = proc.communicate()
    
    # Save log
    log_path = os.path.join(MODEL_DIR, f'run_{task_name}.log')
    with open(log_path, 'wb') as f:
        f.write(stdout)
    
    return proc.returncode, output_dir


def evaluate_result(output_dir):
    """Evaluate model output using af_evaluate.py."""
    eval_script = '/workspace/SEIMS/seims/agent/tools/af_evaluate.py'
    if not os.path.exists(os.path.join(output_dir, 'Q.txt')):
        return None
    
    # Run evaluation
    eval_cmd = f"cd /workspace/SEIMS && PYTHONPATH=seims python3 {eval_script} {output_dir}"
    proc = subprocess.Popen(
        eval_cmd,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    stdout, _ = proc.communicate()
    
    # Save eval log
    with open(os.path.join(output_dir, 'eval_stdout.txt'), 'wb') as f:
        f.write(stdout)
    
    if proc.returncode != 0:
        return None
    
    # Parse report
    report_path = os.path.join(output_dir, 'evaluation_report.md')
    if not os.path.exists(report_path):
        return None
    
    result = {}
    with open(report_path, 'r') as f:
        for line in f:
            if 'NSE' in line and '=' in line:
                result['NSE'] = float(line.split('=')[1].strip())
            elif 'PBIAS' in line and '=' in line:
                result['PBIAS'] = float(line.split('=')[1].strip())
            elif 'PeakError' in line and '=' in line:
                result['PeakError'] = float(line.split('=')[1].strip())
            elif 'TimeToPeakError' in line and '=' in line:
                result['TimeToPeakError'] = float(line.split('=')[1].strip())
            elif 'RMSE' in line and '=' in line:
                result['RMSE'] = float(line.split('=')[1].strip())
    
    return result


def run_single_combination(ki, fast_ratio):
    """Run one parameter combination."""
    task_name = f"Scan_KI{int(ki*100):03d}_FR{int(fast_ratio*100):03d}"
    
    params = BASE_PARAMS.copy()
    params['KI'] = ki
    params['FAST_RATIO'] = fast_ratio
    
    print(f"[{task_name}] Starting KI={ki}, FAST_RATIO={fast_ratio}")
    
    # Import parameters
    try:
        cali_path = import_parameters(task_name, params)
    except Exception as e:
        print(f"[{task_name}] Import failed: {e}")
        import traceback
        traceback.print_exc()
        return {'task': task_name, 'KI': ki, 'FAST_RATIO': fast_ratio, 'error': str(e)}
    
    # Copy FILE_OUT_SPEC
    try:
        n_copied = copy_file_out_spec(task_name)
        print(f"[{task_name}] Copied {n_copied} FILE_OUT_SPEC entries")
    except Exception as e:
        print(f"[{task_name}] FILE_OUT_SPEC copy failed: {e}")
        import traceback
        traceback.print_exc()
        return {'task': task_name, 'KI': ki, 'FAST_RATIO': fast_ratio, 'error': str(e)}
    
    # Run model
    try:
        ret, output_dir = run_model(task_name)
        if ret != 0:
            print(f"[{task_name}] Model failed with code {ret}")
            return {'task': task_name, 'KI': ki, 'FAST_RATIO': fast_ratio, 'error': f'model_exit_{ret}'}
    except Exception as e:
        print(f"[{task_name}] Run failed: {e}")
        import traceback
        traceback.print_exc()
        return {'task': task_name, 'KI': ki, 'FAST_RATIO': fast_ratio, 'error': str(e)}
    
    # Evaluate
    try:
        result = evaluate_result(output_dir)
        if result is None:
            print(f"[{task_name}] Evaluation failed, output_dir={output_dir}")
            # List files in output dir for debugging
            if os.path.exists(output_dir):
                files = os.listdir(output_dir)
                print(f"[{task_name}] Output files: {files}")
            else:
                print(f"[{task_name}] Output dir does not exist: {output_dir}")
            return {'task': task_name, 'KI': ki, 'FAST_RATIO': fast_ratio, 'error': 'eval_failed'}
    except Exception as e:
        print(f"[{task_name}] Evaluation error: {e}")
        import traceback
        traceback.print_exc()
        return {'task': task_name, 'KI': ki, 'FAST_RATIO': fast_ratio, 'error': str(e)}
    
    result['task'] = task_name
    result['KI'] = ki
    result['FAST_RATIO'] = fast_ratio
    result['output_dir'] = output_dir
    
    print(f"[{task_name}] Done: NSE={result.get('NSE')}, PBIAS={result.get('PBIAS'):.2f}, PeakError={result.get('PeakError'):.2f}, TTP={result.get('TimeToPeakError'):.2f}")
    return result


def main():
    print("=" * 60)
    print("Parallel Parameter Scan for SEIMS")
    print("=" * 60)
    print(f"Scanning KI: {KI_VALUES}")
    print(f"Scanning FAST_RATIO: {FAST_RATIO_VALUES}")
    print(f"Total combinations: {len(KI_VALUES) * len(FAST_RATIO_VALUES)}")
    print(f"Max workers: {MAX_WORKERS}")
    print("=" * 60)
    
    combinations = [(ki, fr) for ki in KI_VALUES for fr in FAST_RATIO_VALUES]
    
    results = []
    start_time = time.time()
    
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(run_single_combination, ki, fr): (ki, fr) for ki, fr in combinations}
        
        for future in as_completed(futures):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                ki, fr = futures[future]
                print(f"[ERROR] KI={ki}, FAST_RATIO={fr}: {e}")
                import traceback
                traceback.print_exc()
                results.append({'task': f'Scan_KI{int(ki*100):03d}_FR{int(fr*100):03d}', 'KI': ki, 'FAST_RATIO': fr, 'error': str(e)})
    
    elapsed = time.time() - start_time
    
    # Save results
    results_path = os.path.join(MODEL_DIR, 'parallel_scan_results.json')
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    # Print summary
    print("\n" + "=" * 60)
    print("SCAN SUMMARY")
    print("=" * 60)
    print(f"Elapsed time: {elapsed:.1f}s")
    print()
    
    # Sort by NSE descending
    valid_results = [r for r in results if 'NSE' in r and 'error' not in r]
    valid_results.sort(key=lambda x: x['NSE'], reverse=True)
    
    print(f"{'Rank':<6} {'Task':<25} {'KI':<6} {'FR':<6} {'NSE':<8} {'PBIAS':<8} {'PeakErr':<8} {'TTP':<8}")
    print("-" * 80)
    for i, r in enumerate(valid_results):
        print(f"{i+1:<6} {r['task']:<25} {r['KI']:<6.2f} {r['FAST_RATIO']:<6.2f} {r['NSE']:<8.4f} {r['PBIAS']:<8.2f} {r['PeakError']:<8.2f} {r['TimeToPeakError']:<8.2f}")
    
    # Show errors
    errors = [r for r in results if 'error' in r]
    if errors:
        print("\nErrors:")
        for e in errors:
            print(f"  {e['task']}: {e['error']}")
    
    print(f"\nResults saved to: {results_path}")


if __name__ == '__main__':
    main()
