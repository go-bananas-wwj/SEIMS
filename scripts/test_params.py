#!/usr/bin/env python3
"""批量测试不同参数组合"""
import subprocess
import json
import os
import sys

MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
SEIMS_EXE = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
EVAL_SCRIPT = "/workspace/SEIMS/seims/agent/tools/af_evaluate.py"

def update_mongodb_param(name, value):
    """更新 MongoDB 中的参数"""
    cmd = [
        "mongosh", "--quiet", "--eval",
        f"""db.getSiblingDB('demo_AndrewsForest30m_model').PARAMETERS_SPEC.updateOne(
            {{NAME: '{name.upper()}'}},
            {{$set: {{IMPACT: {value}}}}},
            {{upsert: true}}
        )"""
    ]
    subprocess.run(cmd, check=True, capture_output=True)

def run_model():
    """运行 SEIMS 模型"""
    cmd = [
        SEIMS_EXE,
        "-wp", MODEL_DIR,
        "-cfg", "storm",
        "-mode", "1",
        "-fdir", "0",
        "-lyr", "1",
        "-thread", "1"
    ]
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    result = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if result.returncode != 0:
        print("Model run failed:", result.stderr[-500:] if result.stderr else "")
        return False
    return True

def evaluate():
    """运行评估脚本"""
    result = subprocess.run(
        [sys.executable, EVAL_SCRIPT],
        capture_output=True, text=True, cwd="/workspace/SEIMS"
    )
    # 解析输出中的指标
    metrics = {}
    for line in result.stdout.splitlines():
        if "NSE =" in line:
            metrics["NSE"] = float(line.split("=")[1].strip())
        elif "PBIAS =" in line:
            metrics["PBIAS"] = float(line.split("=")[1].strip())
        elif "PeakError =" in line:
            metrics["PeakError"] = float(line.split("=")[1].strip())
        elif "TimeToPeakError =" in line:
            metrics["TimeToPeakError"] = float(line.split("=")[1].strip())
        elif "VolumeError =" in line:
            metrics["VolumeError"] = float(line.split("=")[1].strip())
    return metrics

def test_combination(name, params):
    """测试一组参数"""
    print(f"\n{'='*60}")
    print(f"测试组合: {name}")
    print(f"参数: {params}")
    
    # 更新 MongoDB 参数
    for p_name, p_value in params.items():
        update_mongodb_param(p_name, p_value)
    
    # 清理输出目录
    out_dir = os.path.join(MODEL_DIR, "storm")
    for d in os.listdir(out_dir):
        if d.startswith("OUTPUT_D8_"):
            subprocess.run(["rm", "-rf", os.path.join(out_dir, d)], check=False)
    
    # 运行模型
    if not run_model():
        print("模型运行失败")
        return None
    
    # 评估
    metrics = evaluate()
    print(f"结果: NSE={metrics.get('NSE', 'N/A'):.4f}, PBIAS={metrics.get('PBIAS', 'N/A'):.2f}%, "
          f"PeakError={metrics.get('PeakError', 'N/A'):.2f}%, TTP={metrics.get('TimeToPeakError', 'N/A'):.2f}h")
    return metrics

if __name__ == "__main__":
    # 定义参数组合
    combinations = [
        ("当前基线(Ch6)", {
            "MANNING": 0.08, "GW0": 80, "KG": 0.1, "MOIST_IN": 0.6,
            "CONDUCTIVITY": 6, "KI": 0.2, "FC_ADJUST": 1.3
        }),
        ("Ch5参数", {
            "MANNING": 0.12, "GW0": 50, "KG": 0.1, "MOIST_IN": 0.7,
            "CONDUCTIVITY": 5, "KI": 0.1, "FC_ADJUST": 1.3
        }),
        ("Ch5高入渗", {
            "MANNING": 0.12, "GW0": 50, "KG": 0.1, "MOIST_IN": 0.7,
            "CONDUCTIVITY": 8, "KI": 0.1, "FC_ADJUST": 1.3
        }),
        ("Ch6低GW0", {
            "MANNING": 0.08, "GW0": 50, "KG": 0.1, "MOIST_IN": 0.6,
            "CONDUCTIVITY": 6, "KI": 0.2, "FC_ADJUST": 1.3
        }),
        ("混合1", {
            "MANNING": 0.10, "GW0": 50, "KG": 0.15, "MOIST_IN": 0.75,
            "CONDUCTIVITY": 7, "KI": 0.15, "FC_ADJUST": 1.3
        }),
        ("混合2", {
            "MANNING": 0.08, "GW0": 40, "KG": 0.2, "MOIST_IN": 0.8,
            "CONDUCTIVITY": 6, "KI": 0.1, "FC_ADJUST": 1.3
        }),
        ("混合3", {
            "MANNING": 0.08, "GW0": 60, "KG": 0.1, "MOIST_IN": 0.75,
            "CONDUCTIVITY": 7, "KI": 0.1, "FC_ADJUST": 1.3
        }),
    ]
    
    results = []
    for name, params in combinations:
        metrics = test_combination(name, params)
        if metrics:
            results.append({"name": name, "params": params, **metrics})
    
    # 汇总
    print(f"\n{'='*60}")
    print("汇总结果:")
    print(f"{'组合':<15} {'NSE':>8} {'PBIAS':>10} {'PeakError':>10} {'TTP':>8}")
    print("-" * 60)
    for r in results:
        print(f"{r['name']:<15} {r['NSE']:>8.4f} {r['PBIAS']:>9.2f}% {r['PeakError']:>9.2f}% {r['TimeToPeakError']:>7.2f}h")
