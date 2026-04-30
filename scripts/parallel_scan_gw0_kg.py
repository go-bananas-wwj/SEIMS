#!/usr/bin/env python3
"""GW0 x KG parallel parameter scan after GW0 bugfix."""
import sys, os, subprocess, multiprocessing, itertools, fcntl
sys.path.insert(0, '/workspace/SEIMS')
from scripts.import_param_spec import import_param_spec

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
SEIMS_BIN = '/workspace/SEIMS/build/seims/bin/seims_project/seims_omp'
OUT_ROOT = '/workspace/SEIMS/challenges/GW0KG_SCAN'

GW0_VALUES = [0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
KG_VALUES = [0.05, 0.10, 0.20, 0.30, 0.50]

# Global lock for file access
file_lock = multiprocessing.Lock()

def run_single(args):
    gw0, kg, run_id = args
    task_name = f"GW0KG_{run_id:02d}_G{gw0}_K{kg}"
    pfile = os.path.join(MODEL_DIR, 'storm/param.cali')
    
    # Read base param.cali with lock
    with file_lock:
        with open(pfile) as f:
            lines = f.readlines()
    
    new_lines = []
    for line in lines:
        parts = line.strip().split('\t')
        if len(parts) >= 2:
            if parts[0].upper() == 'GW0':
                new_lines.append(f"GW0\t{gw0}\tVC\n")
            elif parts[0].upper() == 'KG':
                new_lines.append(f"KG\t{kg}\tVC\n")
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)
    
    # Write modified param.cali with lock
    with file_lock:
        with open(pfile, 'w') as f:
            f.writelines(new_lines)
        import_param_spec(MODEL_DIR, 'storm', task_name)
    
    cmd = [SEIMS_BIN, '-wp', MODEL_DIR, '-cfg', 'storm', '-mode', '1',
           '-fdir', '0', '-lyr', '1', '-thread', '1', '-task', task_name]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        return (gw0, kg, None, f"SEIMS failed: {result.stderr[:200]}")
    
    # Evaluate
    outdir = f"{MODEL_DIR}/storm/OUTPUT_D8_DOWNUP-{task_name}--"
    sim = f"{outdir}/Q.txt"
    obs = f"{MODEL_DIR}/../data_prepare/observed/observed_Q_storm.csv"
    eval_cmd = [sys.executable, '-m', 'seims.agent.tools.af_evaluate', sim, obs, '1', outdir]
    eval_result = subprocess.run(eval_cmd, capture_output=True, text=True, timeout=60)
    if eval_result.returncode != 0:
        return (gw0, kg, None, f"Eval failed: {eval_result.stderr[:200]}")
    
    # Parse metrics from stdout
    metrics = {}
    for line in eval_result.stdout.split('\n'):
        if 'NSE =' in line:
            metrics['NSE'] = float(line.split('=')[1].strip())
        elif 'PBIAS =' in line:
            metrics['PBIAS'] = float(line.split('=')[1].strip())
        elif 'PeakError =' in line:
            metrics['PeakError'] = float(line.split('=')[1].strip())
        elif 'TimeToPeakError =' in line:
            metrics['TimeToPeakError'] = float(line.split('=')[1].strip())
    
    return (gw0, kg, metrics, None)

if __name__ == '__main__':
    os.makedirs(OUT_ROOT, exist_ok=True)
    tasks = []
    run_id = 0
    for gw0 in GW0_VALUES:
        for kg in KG_VALUES:
            tasks.append((gw0, kg, run_id))
            run_id += 1
    
    print(f"Total tasks: {len(tasks)}")
    with multiprocessing.Pool(16) as pool:
        results = pool.map(run_single, tasks)
    
    # Save results
    best_nse = -999
    best_result = None
    with open(f"{OUT_ROOT}/results.txt", 'w') as f:
        f.write("GW0,KG,NSE,PBIAS,PeakError,TTPError,Error\n")
        for gw0, kg, metrics, err in results:
            if err:
                f.write(f"{gw0},{kg},,,,,{err}\n")
                print(f"GW0={gw0} KG={kg}: ERROR {err}")
            else:
                nse = metrics.get('NSE', -999)
                pbias = metrics.get('PBIAS', 0)
                peak = metrics.get('PeakError', 0)
                ttp = metrics.get('TimeToPeakError', 0)
                f.write(f"{gw0},{kg},{nse:.4f},{pbias:.2f},{peak:.2f},{ttp:.2f},\n")
                print(f"GW0={gw0:5.1f} KG={kg:.2f}: NSE={nse:.4f} PBIAS={pbias:.2f}% Peak={peak:.2f}% TTP={ttp:.2f}h")
                if nse > best_nse:
                    best_nse = nse
                    best_result = (gw0, kg, metrics)
    
    if best_result:
        gw0, kg, metrics = best_result
        print(f"\nBEST: GW0={gw0} KG={kg} NSE={metrics['NSE']:.4f}")
