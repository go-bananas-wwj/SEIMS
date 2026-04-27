#!/usr/bin/env python3
"""并行参数扫描脚本 - 在MOIST_IN/FAST_RATIO/ANISOTROPY空间中搜索最优参数组合。"""
import os
import sys
import json
import time
import shutil
import subprocess
import tempfile
from multiprocessing import Pool, Manager, Lock
from itertools import product

sys.path.insert(0, '/workspace/SEIMS/seims')
from utility.io_plain_text import read_data_items_from_txt

# Global lock for param.cali access (initialized in worker)
_param_cali_lock = None

def init_worker(lock):
    global _param_cali_lock
    _param_cali_lock = lock

# 模型配置
MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
SEIMS_BIN = '/workspace/SEIMS/build/seims/bin/seims_project/seims_omp'
EVAL_SCRIPT = '/workspace/SEIMS/seims/agent/tools/af_evaluate.py'
CFG_NAME = 'storm'
NTHREAD = 4

# 参数扫描范围
PARAM_RANGES = {
    'MOIST_IN': [0.60, 0.65, 0.70],
    'FAST_RATIO': [0.3, 0.4, 0.5],
    'ANISOTROPY': [15, 25, 35],
}
# 固定参数
FIXED_PARAMS = {
    'MANNING': 0.08,
    'CH_N': 0.05,
    'GW0': 30,
    'Kg': 0.1,
    'Conductivity': 50,
    'KI': 0.005,
    'FC_ADJUST': 1.3,
    'T0': 0.5,
    'T_snow': 0.0,
    'K_blow': 1.0,
    'lag_snow': 0.3,
    'c_snow6': 3.0,
    'c_snow12': 1.0,
    'SNOCOVMX': 20.0,
    'SNO50COV': 0.5,
}


def write_param_cali(params, filepath):
    """写入param.cali文件。"""
    with open(filepath, 'w') as f:
        for name, value in params.items():
            f.write(f"{name},{value},VC\n")


def import_param_spec(task_name):
    """调用独立脚本导入参数到MongoDB。"""
    cmd = [
        sys.executable, '/workspace/SEIMS/scripts/import_param_spec.py',
        MODEL_DIR, CFG_NAME, task_name
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  Import failed for {task_name}: {result.stderr}")
        return False
    return True


def run_model(task_name):
    """运行SEIMS模型。"""
    cmd = [
        SEIMS_BIN,
        '-wp', MODEL_DIR,
        '-cfg', CFG_NAME,
        '-simu_mode', '1',
        '-fdir_mtd', '0',
        '-lyr_mtd', '1',
        '-nthread', str(NTHREAD),
        '-task', task_name,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=MODEL_DIR)
    return result


def evaluate_run(task_name):
    """运行评估脚本。"""
    # 查找实际的输出目录（可能是DOWNUP或UPDOWN）
    storm_dir = os.path.join(MODEL_DIR, CFG_NAME)
    output_dirs = [d for d in os.listdir(storm_dir)
                   if d.startswith(f'OUTPUT_{task_name}') or d.endswith(f'-{task_name}-')]
    if not output_dirs:
        # 尝试更宽泛的匹配
        output_dirs = [d for d in os.listdir(storm_dir)
                       if task_name in d and d.startswith('OUTPUT_')]
    if not output_dirs:
        return None
    output_dir = os.path.join(storm_dir, output_dirs[0])
    qtxt_path = os.path.join(output_dir, 'Q.txt')
    if not os.path.exists(qtxt_path):
        return None

    obs_path = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
    cmd = [sys.executable, EVAL_SCRIPT, qtxt_path, obs_path, '1', output_dir]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return None
    # 解析评估结果（从evaluation_report.md中提取）
    report_path = os.path.join(output_dir, 'evaluation_report.md')
    if not os.path.exists(report_path):
        return None
    metrics = {}
    with open(report_path, 'r') as f:
        for line in f:
            if '|' in line and 'NSE' in line and '---' not in line:
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 4:
                    try:
                        metrics['NSE'] = float(parts[1])
                        metrics['R2'] = float(parts[2])
                        metrics['RMSE'] = float(parts[3])
                    except:
                        pass
            elif '|' in line and 'PBIAS' in line and '---' not in line:
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 4:
                    try:
                        metrics['PBIAS'] = float(parts[1])
                        metrics['PeakError'] = float(parts[2])
                        metrics['TimeToPeakError'] = float(parts[3])
                    except:
                        pass
    return metrics


def run_single_combination(args):
    """运行单个参数组合。"""
    idx, moist_in, fast_ratio, anisotropy = args
    task_name = f"scan_{idx:03d}_M{moist_in:.2f}_F{fast_ratio:.1f}_A{anisotropy}"

    print(f"[{idx}] Starting {task_name}: MOIST_IN={moist_in}, FAST_RATIO={fast_ratio}, ANISOTROPY={anisotropy}")

    # 构建参数
    params = dict(FIXED_PARAMS)
    params['MOIST_IN'] = moist_in
    params['FAST_RATIO'] = fast_ratio
    params['ANISOTROPY'] = anisotropy

    # 使用锁保护param.cali的写入和导入（避免多进程竞争）
    global _param_cali_lock
    if _param_cali_lock is not None:
        _param_cali_lock.acquire()
    try:
        # 写入param.cali
        cali_path = os.path.join(MODEL_DIR, CFG_NAME, 'param.cali')
        write_param_cali(params, cali_path)

        # 导入到MongoDB
        if not import_param_spec(task_name):
            if _param_cali_lock is not None:
                _param_cali_lock.release()
            return {'task': task_name, 'status': 'import_failed'}
    finally:
        if _param_cali_lock is not None:
            _param_cali_lock.release()

    # 运行模型
    start_time = time.time()
    result = run_model(task_name)
    runtime = time.time() - start_time

    if result.returncode != 0:
        # 检查是否是已知的QI错误
        if 'Output id QI does not have corresponding output variable' in result.stderr:
            print(f"  [{idx}] QI output error (non-fatal), checking results...")
        else:
            print(f"  [{idx}] Model failed: {result.stderr[:200]}")
            return {'task': task_name, 'status': 'model_failed', 'stderr': result.stderr[:500]}

    # 评估结果
    metrics = evaluate_run(task_name)
    if metrics is None:
        return {'task': task_name, 'status': 'eval_failed', 'runtime': runtime}

    result_dict = {
        'task': task_name,
        'status': 'success',
        'runtime': runtime,
        'params': params,
        'metrics': metrics,
    }
    print(f"  [{idx}] Done: NSE={metrics.get('NSE', 'N/A'):.4f}, "
          f"PBIAS={metrics.get('PBIAS', 'N/A'):.2f}%, "
          f"PeakErr={metrics.get('PeakError', 'N/A'):.2f}%, "
          f"TTP={metrics.get('TimeToPeakError', 'N/A'):.2f}h, "
          f"time={runtime:.0f}s")
    return result_dict


def main():
    # 生成所有参数组合
    combinations = list(product(
        PARAM_RANGES['MOIST_IN'],
        PARAM_RANGES['FAST_RATIO'],
        PARAM_RANGES['ANISOTROPY'],
    ))
    print(f"Total combinations: {len(combinations)}")
    print(f"Parameters: MOIST_IN={PARAM_RANGES['MOIST_IN']}, "
          f"FAST_RATIO={PARAM_RANGES['FAST_RATIO']}, "
          f"ANISOTROPY={PARAM_RANGES['ANISOTROPY']}")

    # 准备任务列表
    tasks = [(i, m, f, a) for i, (m, f, a) in enumerate(combinations)]

    # 并行运行
    n_workers = min(16, len(tasks))
    print(f"Using {n_workers} workers...")

    results = []
    lock = Lock()
    with Pool(n_workers, initializer=init_worker, initargs=(lock,)) as pool:
        results = pool.map(run_single_combination, tasks)

    # 保存结果
    timestamp = time.strftime('%Y%m%d_%H%M%S')
    output_file = f'/workspace/SEIMS/challenges/scan_results_{timestamp}.json'
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {output_file}")

    # 打印最优结果
    successful = [r for r in results if r.get('status') == 'success']
    if successful:
        best = max(successful, key=lambda x: x['metrics'].get('NSE', -999))
        print(f"\nBest run: {best['task']}")
        print(f"  NSE={best['metrics']['NSE']:.4f}")
        print(f"  PBIAS={best['metrics']['PBIAS']:.2f}%")
        print(f"  PeakError={best['metrics']['PeakError']:.2f}%")
        print(f"  TimeToPeakError={best['metrics']['TimeToPeakError']:.2f}h")
        print(f"  Params: MOIST_IN={best['params']['MOIST_IN']}, "
              f"FAST_RATIO={best['params']['FAST_RATIO']}, "
              f"ANISOTROPY={best['params']['ANISOTROPY']}")


if __name__ == '__main__':
    main()
