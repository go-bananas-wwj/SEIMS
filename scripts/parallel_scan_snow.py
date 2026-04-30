#!/usr/bin/env python3
"""并行扫描 SNO_SP 融雪参数 c_snow6 x c_snow12 x T0。"""
import sys, os, subprocess, multiprocessing, time, json

sys.path.insert(0, '/workspace/SEIMS')
from scripts.import_param_spec import import_param_spec

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
SEIMS_BIN = '/workspace/SEIMS/build/seims/bin/seims_project/seims_omp'
OUT_ROOT = '/workspace/SEIMS/challenges/SNOW_SCAN'

C_SNOW6_VALUES = [3.0, 4.5, 6.0, 7.5]
C_SNOW12_VALUES = [1.0, 2.0, 3.0, 4.0]
T0_VALUES = [-1.0, 0.0, 0.5, 1.0, 1.5]

# 固定其他参数
FIXED_PARAMS = {
    'MANNING': 0.03,
    'CH_N': 0.12,
    'MOIST_IN': 0.75,
    'FAST_RATIO': 0.70,
    'MACROPORE_FACTOR': 12,
    'GW0': 1.0,
    'KG': 0.10,
    'KI': 0.01,
    'ANISOTROPY': 15,
    'CONDUCTIVITY': 100,
    'FC_ADJUST': 1.0,
    'OL_SPEED_FACTOR': 1.0,
    'K_BLOW': 1.0,
    'LAG_SNOW': 0.3,
    'SNO50COV': 0.5,
    'SNOCOVMX': 20.0,
    'T_SNOW': 0.0,
}

file_lock = multiprocessing.Lock()


def run_single(args):
    c6, c12, t0, run_id = args
    task_name = f"SNOW_{run_id:03d}_C6{c6}_C12{c12}_T0{t0}"
    pfile = os.path.join(MODEL_DIR, 'storm/param.cali')

    # 读取并修改 param.cali
    with file_lock:
        with open(pfile) as f:
            lines = f.readlines()

    new_lines = []
    for line in lines:
        parts = line.strip().split('\t')
        if len(parts) >= 2:
            name = parts[0].upper()
            if name == 'C_SNOW6':
                new_lines.append(f"c_snow6\t{c6}\tVC\n")
            elif name == 'C_SNOW12':
                new_lines.append(f"c_snow12\t{c12}\tVC\n")
            elif name == 'T0':
                new_lines.append(f"T0\t{t0}\tVC\n")
            elif name in FIXED_PARAMS:
                new_lines.append(f"{parts[0]}\t{FIXED_PARAMS[name]}\tVC\n")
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
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return (c6, c12, t0, None, "Timeout")

    if result.returncode != 0:
        return (c6, c12, t0, None, f"SEIMS failed: {result.stderr[:200]}")

    # 查找输出目录
    outdir = None
    storm_dir = os.path.join(MODEL_DIR, 'storm')
    for d in os.listdir(storm_dir):
        if d.startswith('OUTPUT_') and task_name in d:
            outdir = os.path.join(storm_dir, d)
            break
    if not outdir:
        return (c6, c12, t0, None, "Output dir not found")

    sim = os.path.join(outdir, 'Q.txt')
    if not os.path.exists(sim):
        return (c6, c12, t0, None, "Q.txt not found")

    # 运行评估
    eval_cmd = [sys.executable, '/workspace/SEIMS/seims/agent/tools/af_evaluate.py',
                sim, '/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv',
                '1', outdir]
    eval_res = subprocess.run(eval_cmd, capture_output=True, text=True, timeout=60)

    # 解析指标
    metrics = {}
    for line in eval_res.stdout.split('\n'):
        if 'NSE' in line and '=' in line:
            try:
                metrics['NSE'] = float(line.split('=')[1].strip())
            except:
                pass
        elif 'PBIAS' in line and '=' in line:
            try:
                metrics['PBIAS'] = float(line.split('=')[1].strip())
            except:
                pass
        elif 'PeakError' in line and '=' in line:
            try:
                metrics['PeakError'] = float(line.split('=')[1].strip())
            except:
                pass
        elif 'TimeToPeakError' in line and '=' in line:
            try:
                metrics['TTP'] = float(line.split('=')[1].strip())
            except:
                pass

    return (c6, c12, t0, metrics, None)


def main():
    os.makedirs(OUT_ROOT, exist_ok=True)
    tasks = []
    run_id = 0
    for c6 in C_SNOW6_VALUES:
        for c12 in C_SNOW12_VALUES:
            for t0 in T0_VALUES:
                tasks.append((c6, c12, t0, run_id))
                run_id += 1

    print(f"Total tasks: {len(tasks)}, Parallel: 16")
    start = time.time()

    results = []
    with multiprocessing.Pool(16) as pool:
        for res in pool.imap_unordered(run_single, tasks):
            c6, c12, t0, metrics, err = res
            if err:
                print(f"[ERR] C6={c6} C12={c12} T0={t0}: {err}")
                results.append({'c6': c6, 'c12': c12, 't0': t0, 'error': err})
            else:
                print(f"[OK] C6={c6} C12={c12} T0={t0} => NSE={metrics.get('NSE')} PBIAS={metrics.get('PBIAS')}% PeakErr={metrics.get('PeakError')}% TTP={metrics.get('TTP')}h")
                results.append({'c6': c6, 'c12': c12, 't0': t0, **metrics})

    elapsed = time.time() - start
    print(f"\nScan completed in {elapsed/60:.1f} minutes")

    # 保存结果
    summary = sorted([r for r in results if 'NSE' in r], key=lambda x: x.get('NSE', -999), reverse=True)
    with open(os.path.join(OUT_ROOT, 'snow_scan_summary.json'), 'w') as f:
        json.dump(summary, f, indent=2)

    if summary:
        best = summary[0]
        print(f"\nBEST: c_snow6={best['c6']} c_snow12={best['c12']} T0={best['t0']} NSE={best['NSE']}")

    # 保存原始结果
    with open(os.path.join(OUT_ROOT, 'snow_scan_raw.json'), 'w') as f:
        json.dump(results, f, indent=2)


if __name__ == '__main__':
    main()
