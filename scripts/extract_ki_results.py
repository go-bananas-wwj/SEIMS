#!/usr/bin/env python3
import os
import json
import shutil
import subprocess
import sys

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
STORM_DIR = os.path.join(MODEL_DIR, 'storm')
EVAL_SCRIPT = '/workspace/SEIMS/seims/agent/tools/af_evaluate.py'
OBS_PATH = '/workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv'

KI_VALUES = [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0]

results = []
for idx, ki in enumerate(KI_VALUES):
    task_name = f"KI_{idx:02d}_{ki:.4f}"
    # Find output dir
    out_dirs = [d for d in os.listdir(STORM_DIR) if task_name in d and d.startswith('OUTPUT_')]
    if not out_dirs:
        print(f"[{idx}] No output dir for KI={ki}")
        continue
    out_dir = os.path.join(STORM_DIR, out_dirs[0])
    qtxt = os.path.join(out_dir, 'Q.txt')
    if not os.path.exists(qtxt):
        print(f"[{idx}] No Q.txt for KI={ki}")
        continue
    
    # Run evaluation if report doesn't exist
    report_path = os.path.join(out_dir, 'evaluation_report.md')
    if not os.path.exists(report_path):
        cmd = [sys.executable, EVAL_SCRIPT, qtxt, OBS_PATH, '1', out_dir]
        subprocess.run(cmd, capture_output=True, text=True)
    
    # Parse report
    metrics = {}
    if os.path.exists(report_path):
        with open(report_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line.startswith('|') or '---' in line:
                    continue
                parts = [p.strip() for p in line.split('|')]
                if len(parts) < 4:
                    continue
                key = parts[1].replace('**', '')
                val_str = parts[2]
                try:
                    if key == 'NSE':
                        metrics['NSE'] = float(val_str)
                    elif key == 'PBIAS':
                        metrics['PBIAS'] = float(val_str.replace('%', ''))
                    elif key == 'PeakError':
                        metrics['PeakError'] = float(val_str.replace('%', ''))
                    elif key == 'VolumeError':
                        metrics['VolumeError'] = float(val_str.replace('%', ''))
                    elif key == 'TimeToPeakError':
                        metrics['TimeToPeakError'] = float(val_str.replace('h', '').replace(' ', ''))
                except:
                    pass
    
    params = {
        'KI': ki, 'MOIST_IN': 0.61, 'FAST_RATIO': 0.3, 'ANISOTROPY': 15,
        'MANNING': 0.08, 'CH_N': 0.05, 'GW0': 30, 'Kg': 0.1,
        'Conductivity': 50, 'FC_ADJUST': 1.3,
    }
    result = {'task': task_name, 'status': 'success', 'params': params, 'metrics': metrics}
    results.append(result)
    nse = metrics.get('NSE')
    nse_str = f"{nse:.4f}" if isinstance(nse, (int, float)) else "N/A"
    ttp = metrics.get('TimeToPeakError')
    ttp_str = f"{ttp:.2f}h" if isinstance(ttp, (int, float)) else "N/A"
    print(f"[{idx}] KI={ki:.4f}: NSE={nse_str}, TTP={ttp_str}")

# Save
output_file = '/workspace/SEIMS/challenges/scan_results_KI_20260427_extracted.json'
with open(output_file, 'w') as f:
    json.dump(results, f, indent=2)
print(f"\nSaved to {output_file}")

# Best
if results:
    results.sort(key=lambda x: x['metrics'].get('NSE', -999), reverse=True)
    best = results[0]
    print(f"\nBest: KI={best['params']['KI']:.4f}")
    m = best['metrics']
    print(f"  NSE={m.get('NSE', 'N/A')}")
    print(f"  PBIAS={m.get('PBIAS', 'N/A')}%")
    print(f"  PeakError={m.get('PeakError', 'N/A')}%")
    print(f"  TTP={m.get('TimeToPeakError', 'N/A')}h")
    
    best_dir = f'/workspace/SEIMS/challenges/BEST_KI{best["params"]["KI"]:.4f}'
    os.makedirs(best_dir, exist_ok=True)
    out_dirs = [d for d in os.listdir(STORM_DIR) if best['task'] in d and d.startswith('OUTPUT_')]
    if out_dirs:
        src_dir = os.path.join(STORM_DIR, out_dirs[0])
        for fname in ['Q.txt', 'evaluation_report.md', 'hydrograph_comparison.png']:
            src = os.path.join(src_dir, fname)
            if os.path.exists(src):
                shutil.copy2(src, best_dir)
        with open(os.path.join(best_dir, 'param.cali'), 'w') as f:
            for name, value in best['params'].items():
                f.write(f"{name},{value},VC\n")
        with open(os.path.join(best_dir, 'metrics.json'), 'w') as f:
            json.dump(best['metrics'], f, indent=2)
    
    print(f"\n{'='*60}")
    print("Full ranking (by NSE):")
    print(f"{'='*60}")
    print(f"{'Rank':<6} {'KI':<8} {'NSE':<8} {'PBIAS':<10} {'PeakErr':<10} {'TTP':<10} {'VolErr':<10}")
    print("-" * 60)
    for rank, r in enumerate(results, 1):
        m = r['metrics']
        nse = m.get('NSE', 'N/A')
        nse_str = f"{nse:.4f}" if isinstance(nse, (int, float)) else "N/A"
        pbias = m.get('PBIAS', 'N/A')
        pbias_str = f"{pbias:.2f}" if isinstance(pbias, (int, float)) else "N/A"
        peak = m.get('PeakError', 'N/A')
        peak_str = f"{peak:.2f}" if isinstance(peak, (int, float)) else "N/A"
        ttp = m.get('TimeToPeakError', 'N/A')
        ttp_str = f"{ttp:.2f}" if isinstance(ttp, (int, float)) else "N/A"
        vol = m.get('VolumeError', 'N/A')
        vol_str = f"{vol:.2f}" if isinstance(vol, (int, float)) else "N/A"
        print(f"{rank:<6} {r['params']['KI']:<8.4f} {nse_str:<8} {pbias_str:<10} {peak_str:<10} {ttp_str:<10} {vol_str:<10}")
