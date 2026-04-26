#!/usr/bin/env python3
"""并行参数扫描脚本 - 16 workers"""
import multiprocessing
import subprocess
import os
import shutil
import sys
import json
import time
import re
from pathlib import Path

SEIMS_EXE = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
BASE_MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
EVAL_SCRIPT = "/workspace/SEIMS/seims/agent/tools/af_evaluate.py"
CHALLENGES_DIR = "/workspace/SEIMS/challenges"
NUM_WORKERS = 16
DB_NAME = "demo_AndrewsForest30m_model"

# 全局锁（在main中初始化）
param_lock = None

def init_worker(lock):
    global param_lock
    param_lock = lock

def prepare_work_dirs(n):
    """预先准备 n 个独立的工作目录副本"""
    dirs = []
    print(f"[准备] 复制 {n} 个工作目录...")
    for i in range(n):
        tmp_dir = f"/tmp/seims_run_{i:03d}/demo_AndrewsForest30m_model"
        if os.path.exists(f"/tmp/seims_run_{i:03d}"):
            shutil.rmtree(f"/tmp/seims_run_{i:03d}")
        os.makedirs(f"/tmp/seims_run_{i:03d}", exist_ok=True)
        # 使用 cp -r 复制，但跳过已有的 OUTPUT 目录以加快速度
        shutil.copytree(BASE_MODEL_DIR, tmp_dir,
                        ignore=shutil.ignore_patterns("OUTPUT_*", "*.log"))
        dirs.append(tmp_dir)
    print(f"[准备] 完成，共 {n} 个工作目录")
    return dirs

def update_mongodb_param(name, value):
    """更新 MongoDB 中的参数"""
    cmd = [
        "mongosh", "--quiet", "--eval",
        f"""db.getSiblingDB('{DB_NAME}').PARAMETERS_SPEC.updateOne(
            {{NAME: '{name.upper()}'}},
            {{$set: {{IMPACT: {value}}}}},
            {{upsert: true}}
        )"""
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[警告] 参数更新失败: {name}={value}, stderr={result.stderr}")
        return False
    return True

def import_params(params):
    """导入一组参数到 MongoDB"""
    for name, value in params.items():
        if not update_mongodb_param(name, value):
            return False
    return True

def run_model(work_dir):
    """在指定工作目录运行 SEIMS 模型"""
    # 清理旧输出
    storm_dir = os.path.join(work_dir, "storm")
    for d in os.listdir(storm_dir):
        if d.startswith("OUTPUT_D8_"):
            shutil.rmtree(os.path.join(storm_dir, d), ignore_errors=True)
    
    cmd = [
        SEIMS_EXE,
        "-wp", work_dir,
        "-cfg", "storm",
        "-mode", "1",
        "-fdir", "0",
        "-lyr", "1",
        "-thread", "1"
    ]
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    
    result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)
    if result.returncode != 0:
        print(f"[错误] 模型运行失败: {result.stderr[-500:] if result.stderr else '无输出'}")
        return False
    return True

def evaluate(work_dir):
    """评估模型结果"""
    storm_dir = os.path.join(work_dir, "storm")
    output_dirs = [d for d in os.listdir(storm_dir) if d.startswith("OUTPUT_D8_")]
    if not output_dirs:
        return None
    
    output_dir = os.path.join(storm_dir, output_dirs[0])
    q_file = os.path.join(output_dir, "Q.txt")
    obs_file = "/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv"
    
    # 调用 af_evaluate.py 并指定正确的路径
    result = subprocess.run(
        [sys.executable, EVAL_SCRIPT, q_file, obs_file, "1", output_dir],
        capture_output=True, text=True, cwd="/workspace/SEIMS"
    )
    
    # 从生成的 evaluation_report.md 中读取指标
    report_file = os.path.join(output_dir, "evaluation_report.md")
    if not os.path.exists(report_file):
        return None
    
    metrics = {}
    with open(report_file, "r") as f:
        for line in f:
            if "| **NSE** |" in line:
                try: metrics["NSE"] = float(line.split("|")[2].strip().split()[0])
                except: pass
            elif "| **PBIAS** |" in line:
                try: metrics["PBIAS"] = float(line.split("|")[2].strip().split()[0].replace("%",""))
                except: pass
            elif "| **PeakError** |" in line:
                try: metrics["PeakError"] = float(line.split("|")[2].strip().split()[0].replace("%",""))
                except: pass
            elif "| **TimeToPeakError** |" in line:
                try: metrics["TimeToPeakError"] = float(line.split("|")[2].strip().split()[0].replace("h",""))
                except: pass
            elif "| **VolumeError** |" in line:
                try: metrics["VolumeError"] = float(line.split("|")[2].strip().split()[0].replace("%",""))
                except: pass
    
    return metrics, output_dir

def copy_to_challenges(output_dir, params, metrics, challenge_name):
    """将结果复制到 challenges/ 目录"""
    challenge_dir = os.path.join(CHALLENGES_DIR, challenge_name)
    os.makedirs(challenge_dir, exist_ok=True)
    
    # 复制关键文件
    for fname in ["Q.txt", "evaluation_report.md", "hydrograph_comparison.png"]:
        src = os.path.join(output_dir, fname)
        if os.path.exists(src):
            shutil.copy2(src, challenge_dir)
    
    # 保存 param.cali
    param_cali = os.path.join(challenge_dir, "param.cali")
    with open(param_cali, "w") as f:
        for name, value in params.items():
            f.write(f"{name.upper()},{value},VC\n")
    
    # 保存 metrics.json
    metrics_file = os.path.join(challenge_dir, "metrics.json")
    with open(metrics_file, "w") as f:
        json.dump(metrics, f, indent=2)
    
    return challenge_dir

def run_single(args):
    """运行单个参数组合"""
    params, work_dir, run_id, round_name = args
    
    name = f"{round_name}_run{run_id:03d}"
    param_str = "_".join([f"{k}{v}" for k, v in sorted(params.items())])
    challenge_name = f"{name}_{param_str}"
    
    print(f"[{name}] 开始: {params}")
    start_time = time.time()
    
    # 获取锁，串行导入参数
    with param_lock:
        if not import_params(params):
            print(f"[{name}] 参数导入失败")
            return {"name": name, "params": params, "error": "param_import_failed"}
        
        # 启动模型（非阻塞）
        storm_dir = os.path.join(work_dir, "storm")
        for d in os.listdir(storm_dir):
            if d.startswith("OUTPUT_D8_"):
                shutil.rmtree(os.path.join(storm_dir, d), ignore_errors=True)
        
        cmd = [
            SEIMS_EXE,
            "-wp", work_dir,
            "-cfg", "storm",
            "-mode", "1",
            "-fdir", "0",
            "-lyr", "1",
            "-thread", "1"
        ]
        env = os.environ.copy()
        env["OMP_NUM_THREADS"] = "1"
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        
        # 等待 3 秒确保模型已完成参数加载
        time.sleep(3)
        # 锁释放，其他 worker 可以导入参数
    
    # 等待模型完成
    try:
        proc.wait(timeout=600)
    except subprocess.TimeoutExpired:
        proc.kill()
        print(f"[{name}] 模型超时")
        return {"name": name, "params": params, "error": "timeout"}
    
    if proc.returncode != 0:
        print(f"[{name}] 模型运行失败，returncode={proc.returncode}")
        return {"name": name, "params": params, "error": f"model_failed_{proc.returncode}"}
    
    # 评估结果
    result = evaluate(work_dir)
    if result is None:
        print(f"[{name}] 评估失败，未找到输出目录")
        return {"name": name, "params": params, "error": "no_output"}
    
    metrics, output_dir = result
    
    # 复制到 challenges
    copy_to_challenges(output_dir, params, metrics, challenge_name)
    
    elapsed = time.time() - start_time
    nse_str = f"{metrics['NSE']:.4f}" if isinstance(metrics.get('NSE'), (int, float)) else "N/A"
    pbias_str = f"{metrics['PBIAS']:.2f}%" if isinstance(metrics.get('PBIAS'), (int, float)) else "N/A"
    ttp_str = f"{metrics['TimeToPeakError']:.2f}h" if isinstance(metrics.get('TimeToPeakError'), (int, float)) else "N/A"
    print(f"[{name}] 完成: NSE={nse_str}, PBIAS={pbias_str}, TTP={ttp_str}, 耗时={elapsed:.1f}s")
    
    return {"name": name, "params": params, **metrics}

def run_round(params_list, round_name):
    """运行一轮参数扫描"""
    print(f"\n{'='*60}")
    print(f"开始 {round_name}: {len(params_list)} 组参数")
    print(f"{'='*60}")
    
    # 准备工作目录
    work_dirs = prepare_work_dirs(NUM_WORKERS)
    
    # 分配工作目录（循环使用）
    args_list = []
    for i, params in enumerate(params_list):
        work_dir = work_dirs[i % NUM_WORKERS]
        args_list.append((params, work_dir, i, round_name))
    
    # 创建锁并启动进程池
    lock = multiprocessing.Lock()
    with multiprocessing.Pool(processes=NUM_WORKERS, initializer=init_worker, initargs=(lock,)) as pool:
        results = pool.map(run_single, args_list)
    
    return results

def print_summary(results):
    """打印汇总结果"""
    print(f"\n{'='*60}")
    print("汇总结果")
    print(f"{'='*60}")
    print(f"{'名称':<25} {'NSE':>8} {'PBIAS':>10} {'PeakErr':>10} {'TTP':>8}")
    print("-" * 60)
    
    valid_results = [r for r in results if "error" not in r]
    valid_results.sort(key=lambda x: x.get("NSE", -999), reverse=True)
    
    for r in valid_results[:15]:
        nse = r.get('NSE', 'N/A')
        nse_str = f"{nse:>8.4f}" if isinstance(nse, (int, float)) else f"{str(nse):>8}"
        pbias = r.get('PBIAS', 'N/A')
        pbias_str = f"{pbias:>9.2f}%" if isinstance(pbias, (int, float)) else f"{str(pbias):>9}"
        peak = r.get('PeakError', 'N/A')
        peak_str = f"{peak:>9.2f}%" if isinstance(peak, (int, float)) else f"{str(peak):>9}"
        ttp = r.get('TimeToPeakError', 'N/A')
        ttp_str = f"{ttp:>7.2f}h" if isinstance(ttp, (int, float)) else f"{str(ttp):>7}"
        print(f"{r['name']:<25} {nse_str} {pbias_str} {peak_str} {ttp_str}")
    
    # 保存完整结果到 JSON
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    result_file = os.path.join(CHALLENGES_DIR, f"scan_results_{timestamp}.json")
    with open(result_file, "w") as f:
        json.dump(valid_results, f, indent=2)
    print(f"\n完整结果已保存: {result_file}")
    
    return valid_results

def main():
    # 第一轮：MOIST_IN × Conductivity（基于TEST2洞察扩展范围）
    round1_params = []
    for moist in [0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75]:
        for cond in [2, 3, 4, 5, 7, 10, 15, 20]:
            round1_params.append({
                "MANNING": 0.10,
                "GW0": 50,
                "KG": 0.1,
                "MOIST_IN": moist,
                "CONDUCTIVITY": cond,
                "KI": 0.05,
                "FC_ADJUST": 1.3
            })
    
    results1 = run_round(round1_params, "R1_MOISTxCOND")
    valid1 = print_summary(results1)
    
    if not valid1:
        print("第一轮无有效结果，终止")
        return
    
    best1 = valid1[0]
    best1_nse = best1.get('NSE', -999)
    print(f"\n[最佳第一轮] {best1['name']}: MOIST_IN={best1['params']['MOIST_IN']}, "
          f"COND={best1['params']['CONDUCTIVITY']}, NSE={best1_nse:.4f}")
    
    # 如果 R1 已经很好，提前终止
    if best1_nse > 0.5:
        print(f"\n{'='*60}")
        print("R1 已发现优秀参数 (NSE>0.5)，提前终止！")
        print(f"{'='*60}")
        return
    
    # 第二轮：KI × Manning
    round2_params = []
    for ki in [0.005, 0.01, 0.02, 0.05, 0.1, 0.2]:
        for manning in [0.06, 0.08, 0.10, 0.12, 0.15, 0.20]:
            p = dict(best1['params'])
            p['KI'] = ki
            p['MANNING'] = manning
            round2_params.append(p)
    
    results2 = run_round(round2_params, "R2_KIxMANNING")
    valid2 = print_summary(results2)
    
    if not valid2:
        print("第二轮无有效结果，终止")
        return
    
    best2 = valid2[0]
    best2_nse = best2.get('NSE', -999)
    print(f"\n[最佳第二轮] {best2['name']}: KI={best2['params']['KI']}, "
          f"MANNING={best2['params']['MANNING']}, NSE={best2_nse:.4f}")
    
    if best2_nse > 0.5:
        print(f"\n{'='*60}")
        print("R2 已发现优秀参数 (NSE>0.5)，提前终止！")
        print(f"{'='*60}")
        return
    
    # 第三轮：GW0 × KG
    round3_params = []
    for gw0 in [20, 30, 40, 50, 80, 100]:
        for kg in [0.03, 0.05, 0.08, 0.1, 0.15, 0.2]:
            p = dict(best2['params'])
            p['GW0'] = gw0
            p['KG'] = kg
            round3_params.append(p)
    
    results3 = run_round(round3_params, "R3_GW0xKG")
    valid3 = print_summary(results3)
    
    if valid3:
        best3 = valid3[0]
        print(f"\n{'='*60}")
        print("最终最佳参数组合:")
        print(f"{'='*60}")
        for k, v in sorted(best3['params'].items()):
            print(f"  {k}: {v}")
        print(f"\n指标: NSE={best3.get('NSE','N/A'):.4f}, PBIAS={best3.get('PBIAS','N/A'):.2f}%, "
              f"PeakError={best3.get('PeakError','N/A'):.2f}%, TTP={best3.get('TimeToPeakError','N/A'):.2f}h")

if __name__ == "__main__":
    main()
