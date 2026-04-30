#!/usr/bin/env python3
"""土壤修复后第一轮并行参数扫描 - MOIST_IN x FAST_RATIO 4x4网格."""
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
sys.path.insert(0, '/workspace/SEIMS/scripts')
from import_param_spec import import_param_spec

BASE_MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
SEIMS_BIN = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
CHALLENGES_DIR = "/workspace/SEIMS/challenges"
MONGO_HOST = "127.0.0.1"
MONGO_PORT = 27017
DB_NAME = "demo_AndrewsForest30m_model"
MAX_WORKERS = 16
MODEL_TIMEOUT = 900  # 15分钟单模型超时

# 扫描范围: CONDUCTIVITY x MACROPORE_FACTOR = 4x4 = 16组
PARAM_RANGES = {
    "CONDUCTIVITY": [10, 30, 100, 300],
    "MACROPORE_FACTOR": [0, 6, 12, 20],
}

# 固定参数 (基于第二轮最优: MOIST_IN=0.75, FAST_RATIO=0.70)
FIXED_PARAMS = {
    "MANNING": 0.08,
    "CH_N": 0.05,
    "KI": 0.01,
    "FC_ADJUST": 1.0,
    "T0": 0.5,
    "T_SNOW": 0.0,
    "K_BLOW": 1.0,
    "LAG_SNOW": 0.3,
    "SNOCOVMX": 20.0,
    "SNO50COV": 0.5,
    "ANISOTROPY": 15,
    "MOIST_IN": 0.75,
    "FAST_RATIO": 0.70,
    "GW0": 1.0,
    "KG": 0.10,
}


def generate_param_cali(params):
    """生成param.cali内容 (TAB分隔)."""
    lines = ["NAME\tVALUE\tCHANGE"]
    for name, value in params.items():
        lines.append(f"{name}\t{value}\tVC")
    return "\n".join(lines) + "\n"


def run_single(params_dict, run_id):
    """运行单个参数组合."""
    start_time = time.time()
    tmpdir = None
    
    try:
        # 创建临时模型目录
        tmpdir = tempfile.mkdtemp(prefix=f"seims_scan_{run_id:02d}_")
        model_dir = os.path.join(tmpdir, "demo_AndrewsForest30m_model")
        storm_dir = os.path.join(model_dir, "storm")
        os.makedirs(storm_dir)
        
        # 复制必要配置文件
        for fname in ["file.in", "file.out", "config.fig"]:
            src = os.path.join(BASE_MODEL_DIR, "storm", fname)
            if os.path.exists(src):
                shutil.copy(src, storm_dir)
        # 复制 preprocess_linux.ini 以便 ModelCfgUtils 正确初始化
        for fname in ["preprocess_linux.ini", "preprocess.ini"]:
            src = os.path.join(BASE_MODEL_DIR, fname)
            if os.path.exists(src):
                shutil.copy(src, model_dir)
        
        # 写入param.cali
        with open(os.path.join(storm_dir, "param.cali"), "w") as f:
            f.write(generate_param_cali(params_dict))
        
        # 导入参数到MongoDB
        task_name = f"SOILFIX_R4_{run_id:02d}"
        try:
            import_param_spec(model_dir, "storm", task_name, MONGO_HOST, MONGO_PORT)
        except Exception as e:
            print(f"[Run {run_id:02d}] Import failed: {e}")
            return {"run_id": run_id, "error": f"import: {e}"}
        
        # 运行模型 (单线程)
        cmd = [
            SEIMS_BIN,
            "-wp", model_dir,
            "-cfg", "storm",
            "-mode", "1",
            "-fdir", "0",
            "-lyr", "1",
            "-thread", "1",
            "-task", task_name,
            "-ll", "Warning",
        ]
        
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=MODEL_TIMEOUT)
        if proc.returncode != 0:
            err = proc.stderr[:300] if proc.stderr else "unknown"
            print(f"[Run {run_id:02d}] Model failed: {err}")
            return {"run_id": run_id, "error": f"model: {err}"}
        
        # 找到输出目录
        output_dirs = [d for d in os.listdir(storm_dir) if d.startswith("OUTPUT_D8_")]
        if not output_dirs:
            print(f"[Run {run_id:02d}] No output dir found")
            return {"run_id": run_id, "error": "no output dir"}
        
        output_dir = os.path.join(storm_dir, sorted(output_dirs)[-1])
        qtxt = os.path.join(output_dir, "Q.txt")
        if not os.path.exists(qtxt):
            print(f"[Run {run_id:02d}] Q.txt not found in {output_dir}")
            return {"run_id": run_id, "error": "no Q.txt"}
        
        # 复制结果到 challenges
        result_name = f"SOILFIX_R4_K{params_dict['CONDUCTIVITY']:.0f}_M{params_dict['MACROPORE_FACTOR']:.0f}"
        result_dir = os.path.join(CHALLENGES_DIR, result_name)
        os.makedirs(result_dir, exist_ok=True)
        shutil.copy(qtxt, os.path.join(result_dir, "Q.txt"))
        shutil.copy(os.path.join(storm_dir, "param.cali"), os.path.join(result_dir, "param.cali"))
        
        # 运行评估
        obs_path = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
        eval_cmd = [
            sys.executable, "/workspace/SEIMS/seims/agent/tools/af_evaluate.py",
            qtxt, obs_path, "1", result_dir
        ]
        try:
            subprocess.run(eval_cmd, capture_output=True, timeout=60)
        except Exception as e:
            print(f"[Run {run_id:02d}] Eval failed: {e}")
        
        # 从 evaluation_report.md 解析指标
        metrics = {}
        report_path = os.path.join(result_dir, "evaluation_report.md")
        if os.path.exists(report_path):
            import re
            with open(report_path) as f:
                text = f.read()
            for metric in ["NSE", "R²", "RMSE", "PBIAS", "RSR", "PeakError", "VolumeError", "TimeToPeakError"]:
                pattern = rf"\*\*{metric}\*\*\s*\|\s*([-\d.]+)"
                m = re.search(pattern, text)
                if m:
                    metrics[metric] = float(m.group(1))
        
        elapsed = time.time() - start_time
        nse_str = f"{metrics.get('NSE', 'N/A')}"
        print(f"[Run {run_id:02d}] DONE in {elapsed:.1f}s | NSE={nse_str} | M={params_dict['MOIST_IN']}, F={params_dict['FAST_RATIO']}")
        
        return {
            "run_id": run_id,
            "params": params_dict.copy(),
            "metrics": metrics,
            "elapsed": elapsed,
        }
        
    except subprocess.TimeoutExpired:
        print(f"[Run {run_id:02d}] TIMEOUT after {MODEL_TIMEOUT}s")
        return {"run_id": run_id, "error": "timeout"}
    except Exception as e:
        print(f"[Run {run_id:02d}] Exception: {e}")
        return {"run_id": run_id, "error": str(e)}
    finally:
        if tmpdir and os.path.exists(tmpdir):
            shutil.rmtree(tmpdir, ignore_errors=True)


def main():
    from itertools import product
    
    keys = list(PARAM_RANGES.keys())
    values = [PARAM_RANGES[k] for k in keys]
    combinations = list(product(*values))
    
    # 构建参数字典列表
    runs = []
    for i, combo in enumerate(combinations):
        params = dict(zip(keys, combo))
        params.update(FIXED_PARAMS)
        runs.append((params, i))
    
    print(f"=" * 60)
    print(f"土壤修复后第四轮扫描: CONDUCTIVITY x MACROPORE_FACTOR")
    print(f"总组合数: {len(runs)}")
    print(f"并行进程: {MAX_WORKERS}")
    print(f"单模型超时: {MODEL_TIMEOUT}s")
    print(f"预计总时间: {len(runs) * 8 / MAX_WORKERS:.1f} 分钟")
    print(f"=" * 60)
    print()
    
    results = []
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(run_single, params, rid): rid for params, rid in runs}
        for future in as_completed(futures):
            res = future.result()
            if res:
                results.append(res)
    
    # 排序并打印结果
    print()
    print("=" * 60)
    print("RESULTS SUMMARY")
    print("=" * 60)
    
    valid_results = [r for r in results if "error" not in r]
    valid_results.sort(key=lambda x: x["metrics"].get("NSE", -999), reverse=True)
    
    print(f"{'Rank':<5} {'MOIST_IN':<8} {'FAST_RATIO':<10} {'NSE':<8} {'PeakErr':<8} {'TTPerr':<8} {'PBIAS':<8}")
    print("-" * 60)
    for i, r in enumerate(valid_results[:10]):
        m = r["metrics"]
        print(f"{i+1:<5} {r['params']['MOIST_IN']:<8.2f} {r['params']['FAST_RATIO']:<10.2f} "
              f"{m.get('NSE', -999):<8.4f} {m.get('PeakError', -999):<8.2f} "
              f"{m.get('TimeToPeakError', -999):<8.2f} {m.get('PBIAS', -999):<8.2f}")
    
    # 保存汇总
    summary_file = os.path.join(CHALLENGES_DIR, "SOILFIX_R1_summary.json")
    with open(summary_file, "w") as f:
        json.dump(valid_results, f, indent=2)
    print(f"\nSummary saved to {summary_file}")


if __name__ == "__main__":
    main()
