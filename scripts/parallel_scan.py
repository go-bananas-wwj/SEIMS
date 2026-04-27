#!/usr/bin/env python3
"""并行参数扫描脚本 - 利用多CPU同时运行多个SEIMS模型实例."""
import os
import sys
import shutil
import subprocess
import json
import time
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, '/workspace/SEIMS/seims')
from run_seims import MainSEIMS

BASE_MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
SEIMS_BIN = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
CHALLENGES_DIR = "/workspace/SEIMS/challenges"
MONGO_HOST = "127.0.0.1"
MONGO_PORT = 27017
DB_NAME = "demo_AndrewsForest30m_model"
MAX_WORKERS = 16  # 并行进程数

# 参数扫描范围 — 两轮扫描策略
# 第一轮：R7形状正确但高度偏高，固定fast_ratio=0.5/anisotropy=25，扫描MOIST_IN/GW0
# 第二轮：在最佳MOIST_IN/GW0附近微调fast_ratio/anisotropy
PARAM_RANGES = {
    "MOIST_IN": [0.58, 0.60, 0.62, 0.64, 0.66, 0.68, 0.70, 0.72],
    "GW0": [10, 15, 20, 25],
    "fast_ratio": [0.5],
    "anisotropy": [25],
}

# 固定参数
FIXED_PARAMS = {
    "MANNING": 0.08,
    "CH_N": 0.05,
    "Kg": 0.1,
    "Conductivity": 50,
    "KI": 0.005,
    "FC_ADJUST": 1.3,
    "T0": 0.5,
    "T_snow": 0.0,
    "K_blow": 1.0,
    "lag_snow": 0.3,
    "c_snow6": 3.0,
    "c_snow12": 1.0,
    "SNOCOVMX": 20.0,
    "SNO50COV": 0.5,
}


def generate_param_cali(params):
    """生成param.cali内容."""
    lines = []
    for name, value in params.items():
        lines.append(f"{name},{value},VC")
    return "\n".join(lines) + "\n"


def run_single(params, run_id):
    """运行单个参数组合."""
    start_time = time.time()
    
    # 创建临时模型目录，内部结构必须包含正确的模型名称
    # 因为SEIMS从-wp路径的最后一个目录名提取model_name，用于MongoDB查询
    tmpdir = tempfile.mkdtemp(prefix=f"seims_scan_{run_id}_")
    model_dir = os.path.join(tmpdir, "demo_AndrewsForest30m_model")
    storm_dir = os.path.join(model_dir, "storm")
    os.makedirs(storm_dir)
    
    # 复制必要的配置文件
    for fname in ["file.in", "file.out", "config.fig"]:
        shutil.copy(os.path.join(BASE_MODEL_DIR, "storm", fname), storm_dir)
    
    # 写入param.cali
    with open(os.path.join(storm_dir, "param.cali"), "w") as f:
        f.write(generate_param_cali(params))
    
    # 导入参数到MongoDB (使用不同的task_name避免冲突)
    task_name = f"scan{run_id}"
    try:
        model = MainSEIMS(
            host=MONGO_HOST,
            port=MONGO_PORT,
            model_dir=model_dir,
            cfg_name="storm",
            db_name=DB_NAME,
            task_name=task_name,
            nthread=2,
        )
        model.ImportCalibratedParameters()
    except Exception as e:
        print(f"[Run {run_id}] Import failed: {e}")
        shutil.rmtree(tmpdir, ignore_errors=True)
        return None
    
    # 运行模型
    output_dir_name = f"OUTPUT_D8_DOWNUP--{task_name}-"
    output_dir = os.path.join(storm_dir, output_dir_name)
    
    cmd = [
        SEIMS_BIN,
        "-wp", model_dir,
        "-cfg", "storm",
        "-mode", "1",
        "-fdir", "0",
        "-lyr", "1",
        "-thread", "2",
        "-task", task_name,
        "-ll", "Warning",
    ]
    
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if proc.returncode != 0:
            print(f"[Run {run_id}] Model failed: {proc.stderr[:200]}")
            shutil.rmtree(tmpdir, ignore_errors=True)
            return None
    except subprocess.TimeoutExpired:
        print(f"[Run {run_id}] Model timeout")
        shutil.rmtree(tmpdir, ignore_errors=True)
        return None
    
    # 读取Q.txt并计算指标
    qtxt = os.path.join(output_dir, "Q.txt")
    if not os.path.exists(qtxt):
        print(f"[Run {run_id}] Q.txt not found")
        shutil.rmtree(tmpdir, ignore_errors=True)
        return None
    
    # 复制结果到challenges目录
    result_dir = os.path.join(CHALLENGES_DIR, f"scan_{run_id}")
    os.makedirs(result_dir, exist_ok=True)
    shutil.copy(qtxt, result_dir)
    shutil.copy(os.path.join(storm_dir, "param.cali"), result_dir)
    
    # 运行评估脚本
    obs_path = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
    eval_cmd = [
        sys.executable, "/workspace/SEIMS/seims/agent/tools/af_evaluate.py",
        qtxt, obs_path, "1", result_dir
    ]
    try:
        subprocess.run(eval_cmd, capture_output=True, timeout=60)
    except Exception as e:
        print(f"[Run {run_id}] Eval failed: {e}")
    
    # 读取评估指标
    metrics = {}
    metrics_json = os.path.join(result_dir, "metrics.json")
    if os.path.exists(metrics_json):
        with open(metrics_json) as f:
            metrics = json.load(f)
    
    elapsed = time.time() - start_time
    
    # 清理临时目录
    shutil.rmtree(tmpdir, ignore_errors=True)
    
    return {
        "run_id": run_id,
        "params": params.copy(),
        "metrics": metrics,
        "elapsed": elapsed,
    }


def main():
    # 生成所有参数组合
    from itertools import product
    
    keys = list(PARAM_RANGES.keys())
    values = [PARAM_RANGES[k] for k in keys]
    combinations = list(product(*values))
    
    print(f"Total combinations: {len(combinations)}")
    print(f"Parallel workers: {MAX_WORKERS}")
    print(f"Estimated time: {len(combinations) * 6 / MAX_WORKERS:.1f} minutes")
    print()
    
    results = []
    
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {}
        for i, combo in enumerate(combinations):
            params = FIXED_PARAMS.copy()
            for k, v in zip(keys, combo):
                params[k] = v
            future = executor.submit(run_single, params, i)
            futures[future] = i
        
        for future in as_completed(futures):
            run_id = futures[future]
            try:
                result = future.result()
                if result:
                    results.append(result)
                    m = result.get("metrics", {})
                    p = result["params"]
                    print(f"[Run {run_id:3d}] NSE={m.get('NSE', 'N/A'):8.4f} "
                          f"PBIAS={m.get('PBIAS', 'N/A'):7.2f}% "
                          f"Peak={m.get('PeakError', 'N/A'):7.2f}% "
                          f"TTP={m.get('TimeToPeakError', 'N/A'):7.2f}h | "
                          f"MOIST={p['MOIST_IN']:.2f} GW0={p['GW0']:.0f} "
                          f"FR={p['fast_ratio']:.1f} AN={p['anisotropy']:.0f}")
                else:
                    print(f"[Run {run_id:3d}] FAILED")
            except Exception as e:
                print(f"[Run {run_id:3d}] Exception: {e}")
    
    # 保存结果汇总
    results.sort(key=lambda x: x.get("metrics", {}).get("NSE", -9999), reverse=True)
    summary_path = os.path.join(CHALLENGES_DIR, "scan_summary.json")
    with open(summary_path, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n=== Top 10 Results ===")
    for i, r in enumerate(results[:10]):
        m = r["metrics"]
        p = r["params"]
        print(f"{i+1}. NSE={m.get('NSE', 'N/A'):.4f} PBIAS={m.get('PBIAS', 'N/A'):.2f}% "
              f"Peak={m.get('PeakError', 'N/A'):.2f}% TTP={m.get('TimeToPeakError', 'N/A'):.2f}h | "
              f"MOIST={p['MOIST_IN']:.2f} GW0={p['GW0']:.0f} FR={p['fast_ratio']:.1f} AN={p['anisotropy']:.0f}")
    
    print(f"\nSummary saved to {summary_path}")


if __name__ == "__main__":
    main()
