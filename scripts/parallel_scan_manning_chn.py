#!/usr/bin/env python3
"""MANNING x CH_N parallel parameter scan."""
import sys, os, subprocess, multiprocessing
sys.path.insert(0, '/workspace/SEIMS')
from scripts.import_param_spec import import_param_spec

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
SEIMS_BIN = '/workspace/SEIMS/build/seims/bin/seims_project/seims_omp'
OUT_ROOT = '/workspace/SEIMS/challenges/MANNING_CHN_SCAN'

MANNING_VALUES = [0.03, 0.05, 0.08, 0.12, 0.15]
CH_N_VALUES = [0.03, 0.05, 0.08, 0.12, 0.15]

file_lock = multiprocessing.Lock()

def run_single(args):
    manning, ch_n, run_id = args
    task_name = f"MNCH_{run_id:02d}_M{manning}_C{ch_n}"
    pfile = os.path.join(MODEL_DIR, 'storm/param.cali')
    
    with file_lock:
        with open(pfile) as f:
            lines = f.readlines()
    
    new_lines = []
    for line in lines:
        parts = line.strip().split('\t')
        if len(parts) >= 2:
            if parts[0].upper() == 'MANNING':
                new_lines.append(f"MANNING\t{manning}\tVC\n")
            elif parts[0].upper() == 'CH_N':
                new_lines.append(f"CH_N\t{ch_n}\tVC\n")
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)
    
    with file_lock:
        with open(pfile, 'w') as f:
            f.writelines(new_lines)
        import_param_spec(MODEL_DIR, 'storm', task_name)
    
    cmd = [SEIMS_BIN, '-wp', MODEL_DIR, '-cfg', 'storm', '-mode', '1',
           '-fdir', '0', '-lyr', '1', '-thread', '1', '-task', task_name]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        return (manning, ch_n, None, f"SEIMS failed: {result.stderr[:200]}")
    
    outdir = f"{MODEL_DIR}/storm/OUTPUT_D8_DOWNUP-{task_name}--"
    sim = f"{outdir}/Q.txt"
    obs = f"{MODEL_DIR}/../data_prepare/observed/observed_Q_storm.csv"
    eval_cmd = [sys.executable, '-m', 'seims.agent.tools.af_evaluate', sim, obs, '1', outdir]
    eval_result = subprocess.run(eval_cmd, capture_output=True, text=True, timeout=60)
    if eval_result.returncode != 0:
        return (manning, ch_n, None, f"Eval failed: {eval_result.stderr[:200]}")
    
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
    
    return (manning, ch_n, metrics, None)

if __name__ == '__main__':
    os.makedirs(OUT_ROOT, exist_ok=True)
    tasks = []
    run_id = 0
    for manning in MANNING_VALUES:
        for ch_n in CH_N_VALUES:
            tasks.append((manning, ch_n, run_id))
            run_id += 1
    
    print(f"Total tasks: {len(tasks)}")
    with multiprocessing.Pool(16) as pool:
        results = pool.map(run_single, tasks)
    
    best_nse = -999
    best_result = None
    with open(f"{OUT_ROOT}/results.txt", 'w') as f:
        f.write("MANNING,CH_N,NSE,PBIAS,PeakError,TTPError,Error\n")
        for manning, ch_n, metrics, err in results:
            if err:
                f.write(f"{manning},{ch_n},,,,,{err}\n")
                print(f"MANNING={manning} CH_N={ch_n}: ERROR {err}")
            else:
                nse = metrics.get('NSE', -999)
                pbias = metrics.get('PBIAS', 0)
                peak = metrics.get('PeakError', 0)
                ttp = metrics.get('TimeToPeakError', 0)
                f.write(f"{manning},{ch_n},{nse:.4f},{pbias:.2f},{peak:.2f},{ttp:.2f},\n")
                print(f"MANNING={manning:.2f} CH_N={ch_n:.2f}: NSE={nse:.4f} PBIAS={pbias:.2f}% Peak={peak:.2f}% TTP={ttp:.2f}h")
                if nse > best_nse:
                    best_nse = nse
                    best_result = (manning, ch_n, metrics)
    
    if best_result:
        manning, ch_n, metrics = best_result
        print(f"\nBEST: MANNING={manning} CH_N={ch_n} NSE={metrics['NSE']:.4f}")
