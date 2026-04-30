#!/usr/bin/env python3
"""
并行参数扫描脚本 - 利用多核同时运行多个 SEIMS 模型

用法:
    cd /workspace/SEIMS && PYTHONPATH=seims python3 scripts/parallel_param_scan_v2.py

原理:
1. 每个模型使用 -thread 1（避免内部 OpenMP 竞争）
2. 每个模型使用独立的 -task <name>，输出到独立的 OUTPUT_D8_DOWNUP-<name>--/ 目录
3. 在 MongoDB PARAMETERS_SPEC 中为每个 task 预先插入完整的参数记录
4. 使用 multiprocessing.Pool 并行启动模型
5. 模型完成后自动评估结果，最佳参数自动写回 SingleRun

注意:
- 当前机器有 80 核，建议 max_workers <= 80
- 每个模型运行约 5-10 分钟，16 组并行约 6 分钟完成
- base_params 必须包含所有与 SingleRun 不同的参数；未列出的参数使用 PARAMETERS 表默认值
"""
import os
import sys
import subprocess
import time
import multiprocessing

sys.path.insert(0, '/workspace/SEIMS')
sys.path.insert(0, '/workspace/SEIMS/seims')

# 模型配置
MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
CFG_NAME = 'storm'
BINARY = '/workspace/SEIMS/build/seims/bin/seims_project/seims_omp'
DB_NAME = 'demo_AndrewsForest30m_model'
NTHREAD_PER_MODEL = 1

# 从 PARAMETERS_SPEC SingleRun 复制的完整默认参数
# 修改此处以定义扫描空间
BASE_PARAMS = {
    'ANISOTROPY': 15,
    'CH_N': 0.18,
    'CONDUCTIVITY': 68,
    'FAST_RATIO': 0.89,
    'FC_ADJUST': 1,
    'GW0': 0.5,
    'KG': 0.1,
    'KI': 0.007,
    'K_BLOW': 1,
    'LAG_SNOW': 0.3,
    'MACROPORE_FACTOR': 22,
    'MANNING': 0.03,
    'MOIST_IN': 0.61,
    'OL_SPEED_FACTOR': 0.5,
    'SNO50COV': 0.5,
    'SNOCOVMX': 20,
    'T0': 0.5,
    'T_SNOW': 0,
}


def run_model(task_name):
    """运行单个模型实例"""
    cmd = [
        BINARY,
        '-wp', MODEL_DIR,
        '-cfg', CFG_NAME,
        '-mode', '1',
        '-fdir', '0',
        '-lyr', '1',
        '-thread', str(NTHREAD_PER_MODEL),
        '-task', task_name
    ]
    log_file = os.path.join(MODEL_DIR, CFG_NAME, f'model_{task_name}.log')
    with open(log_file, 'w') as f:
        proc = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)
        proc.wait()
    return task_name, proc.returncode


def insert_param_spec(task_name, params):
    """将参数组合插入 MongoDB PARAMETERS_SPEC"""
    import pymongo
    client = pymongo.MongoClient('mongodb://127.0.0.1:27017/')
    db = client[DB_NAME]
    collection = db['PARAMETERS_SPEC']
    # 删除旧记录（如果存在）
    collection.delete_many({'TASK': task_name, 'SUB_MODEL': CFG_NAME})
    docs = []
    for name, impact in params.items():
        docs.append({
            'NAME': name,
            'IMPACT': impact,
            'CHANGE': 'VC',
            'SUB_MODEL': CFG_NAME,
            'TASK': task_name
        })
    if docs:
        collection.insert_many(docs)
    client.close()


def evaluate_output(task_name):
    """评估模型输出"""
    import pandas as pd
    import numpy as np
    from seims.agent.tools.af_evaluate import (
        read_simulated, read_observed,
        calc_nse, calc_pbias, calc_peak_error, calc_ttp_error
    )

    output_dir = os.path.join(MODEL_DIR, CFG_NAME, f'OUTPUT_D8_DOWNUP-{task_name}--')
    sim_file = os.path.join(output_dir, 'Q.txt')
    obs_path = '/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv'

    if not os.path.exists(sim_file):
        return task_name, None

    sim = read_simulated(sim_file)
    obs = read_observed(obs_path, station_id=1)
    start_dt = sim['datetime'].min()
    end_dt = sim['datetime'].max()
    obs_storm = obs[(obs['datetime'] >= start_dt) & (obs['datetime'] <= end_dt)].copy()
    merged = pd.merge_asof(
        sim.sort_values('datetime'),
        obs_storm.sort_values('datetime'),
        on='datetime',
        direction='nearest',
        tolerance=pd.Timedelta('30min')
    )
    merged = merged.dropna(subset=['Q_sim', 'Q_obs'])
    if len(merged) == 0:
        return task_name, None

    q_sim = merged['Q_sim'].values
    q_obs = merged['Q_obs'].values
    dt_sim = merged['datetime'].values
    dt_obs = merged['datetime'].values

    metrics = {
        'NSE': calc_nse(q_sim, q_obs),
        'PBIAS': calc_pbias(q_sim, q_obs),
        'PeakError': calc_peak_error(q_sim, q_obs),
        'TimeToPeakError': calc_ttp_error(dt_sim, q_sim, dt_obs, q_obs),
    }
    return task_name, metrics


def build_param_grid():
    """定义参数扫描网格。修改此处以自定义扫描空间。"""
    grid = []
    # 第十四轮：CONDUCTIVITY × MACROPORE_FACTOR 超细化（16组）
    cond_vals = [64, 66, 68, 70]
    macro_vals = [21, 22, 23, 24]
    for cond in cond_vals:
        for macro in macro_vals:
            p = dict(BASE_PARAMS)
            p['CONDUCTIVITY'] = cond
            p['MACROPORE_FACTOR'] = macro
            grid.append(p)
    return grid


def main():
    param_grid = build_param_grid()
    print(f"[INFO] Total parameter combinations: {len(param_grid)}")

    # 步骤1：插入 PARAMETERS_SPEC 记录
    print("[INFO] Inserting PARAMETERS_SPEC records...")
    for i, params in enumerate(param_grid):
        task_name = f'SCAN_{i:03d}'
        insert_param_spec(task_name, params)
    print("[INFO] Insertion done.")

    # 步骤2：并行运行模型
    n_workers = min(multiprocessing.cpu_count(), len(param_grid))
    print(f"[INFO] Running {len(param_grid)} models with {n_workers} workers...")
    task_names = [f'SCAN_{i:03d}' for i in range(len(param_grid))]

    start_time = time.time()
    with multiprocessing.Pool(processes=n_workers) as pool:
        results = pool.map(run_model, task_names)
    elapsed = time.time() - start_time
    print(f"[INFO] All models finished in {elapsed:.1f} seconds.")

    failed = [r[0] for r in results if r[1] != 0]
    if failed:
        print(f"[WARN] Failed tasks: {failed}")

    # 步骤3：评估所有输出
    print("[INFO] Evaluating outputs...")
    all_metrics = {}
    for task_name in task_names:
        task_name, metrics = evaluate_output(task_name)
        if metrics:
            all_metrics[task_name] = metrics

    # 步骤4：计算综合评分并排序
    # 综合评分 = NSE - 0.008*|TTP| - 0.002*|PeakError| （TTP>12h 或 PeakError>25% 时额外惩罚）
    for task_name, metrics in all_metrics.items():
        nse = metrics['NSE']
        ttp = abs(metrics['TimeToPeakError'])
        peak_err = abs(metrics['PeakError'])
        score = nse - 0.008 * ttp - 0.002 * peak_err
        if ttp > 12:
            score -= 0.02 * (ttp - 12)
        if peak_err > 25:
            score -= 0.01 * (peak_err - 25)
        metrics['SCORE'] = score

    print("\n========== RESULTS ==========")
    print(f"{'Task':<10} {'SCORE':<8} {'NSE':<8} {'PBIAS':<10} {'PeakErr':<10} {'TTP':<10} {'Params'}")
    print('-' * 110)
    sorted_results = sorted(all_metrics.items(), key=lambda x: x[1]['SCORE'], reverse=True)
    for task_name, metrics in sorted_results[:10]:
        idx = int(task_name.split('_')[1])
        params = param_grid[idx]
        # 只显示变化的参数
        delta = {k: v for k, v in params.items() if k not in BASE_PARAMS or BASE_PARAMS[k] != v}
        print(f"{task_name:<10} {metrics['SCORE']:<8.4f} {metrics['NSE']:<8.4f} {metrics['PBIAS']:<10.2f} "
              f"{metrics['PeakError']:<10.2f} {metrics['TimeToPeakError']:<10.2f} {delta}")

    # 保存最佳参数到 SingleRun
    if sorted_results:
        best_task, best_metrics = sorted_results[0]
        best_idx = int(best_task.split('_')[1])
        best_params = param_grid[best_idx]
        print(f"\n[BEST] {best_task} with SCORE={best_metrics['SCORE']:.4f}, NSE={best_metrics['NSE']:.4f}")
        print(f"[BEST] Full params: {best_params}")
        insert_param_spec('SingleRun', best_params)
        print("[INFO] Best parameters copied to SingleRun.")


if __name__ == '__main__':
    main()
