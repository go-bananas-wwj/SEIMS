#!/usr/bin/env python3
"""从已完成的R1输出目录中提取评估结果"""
import os
import json
import shutil

MODEL_DIR = '/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model'
STORM_DIR = os.path.join(MODEL_DIR, 'storm')

def parse_report(report_path):
    metrics = {}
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
                elif key == 'R²':
                    metrics['R2'] = float(val_str)
                elif key == 'RMSE':
                    metrics['RMSE'] = float(val_str.split()[0])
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
    return metrics

results = []
for d in sorted(os.listdir(STORM_DIR)):
    if not d.startswith('OUTPUT_D8_DOWNUP-R1_M'):
        continue
    # Extract MANNING value from dirname
    # e.g. OUTPUT_D8_DOWNUP-R1_M0.010--
    manning_str = d.split('R1_M')[1].split('--')[0]
    try:
        manning = float(manning_str)
    except:
        continue

    report_path = os.path.join(STORM_DIR, d, 'evaluation_report.md')
    if not os.path.exists(report_path):
        continue

    metrics = parse_report(report_path)
    params = {
        'MANNING': manning,
        'MOIST_IN': 0.61,
        'FAST_RATIO': 0.3,
        'ANISOTROPY': 15,
        'CH_N': 0.05,
        'GW0': 30,
        'Kg': 0.1,
        'Conductivity': 50,
        'KI': 0.005,
        'FC_ADJUST': 1.3,
    }
    result = {
        'task': f'R1_M{manning:.3f}',
        'status': 'success',
        'params': params,
        'metrics': metrics,
    }
    results.append(result)
    print(f"MANNING={manning:.3f}: NSE={metrics.get('NSE', 'N/A'):.4f}, "
          f"PBIAS={metrics.get('PBIAS', 'N/A'):.2f}%, "
          f"PeakErr={metrics.get('PeakError', 'N/A'):.2f}%, "
          f"TTP={metrics.get('TimeToPeakError', 'N/A'):.2f}h, "
          f"VolErr={metrics.get('VolumeError', 'N/A'):.2f}%")

# Save JSON
output_file = '/workspace/SEIMS/challenges/scan_results_R1_20260427_extracted.json'
with open(output_file, 'w') as f:
    json.dump(results, f, indent=2)
print(f"\nResults saved to {output_file}")

# Find best
if results:
    results.sort(key=lambda x: x['metrics'].get('NSE', -999), reverse=True)
    best = results[0]
    print(f"\n{'='*60}")
    print(f"Best run: MANNING={best['params']['MANNING']:.3f}")
    print(f"  NSE={best['metrics']['NSE']:.4f}")
    print(f"  PBIAS={best['metrics']['PBIAS']:.2f}%")
    print(f"  PeakError={best['metrics']['PeakError']:.2f}%")
    print(f"  TimeToPeakError={best['metrics']['TimeToPeakError']:.2f}h")
    print(f"  VolumeError={best['metrics'].get('VolumeError', 0):.2f}%")
    print(f"{'='*60}")

    # Save best
    best_dir = f'/workspace/SEIMS/challenges/BEST_R1_MANNING{best["params"]["MANNING"]:.3f}'
    os.makedirs(best_dir, exist_ok=True)
    src_dir = os.path.join(STORM_DIR, f'OUTPUT_D8_DOWNUP-R1_M{best["params"]["MANNING"]:.3f}--')
    for fname in ['Q.txt', 'evaluation_report.md', 'hydrograph_comparison.png']:
        src = os.path.join(src_dir, fname)
        if os.path.exists(src):
            shutil.copy2(src, best_dir)
    with open(os.path.join(best_dir, 'param.cali'), 'w') as f:
        for name, value in best['params'].items():
            f.write(f"{name},{value},VC\n")
    with open(os.path.join(best_dir, 'metrics.json'), 'w') as f:
        json.dump(best['metrics'], f, indent=2)
    print(f"Best run saved to {best_dir}")

    # Print full ranking
    print(f"\n{'='*60}")
    print("Full ranking (by NSE):")
    print(f"{'='*60}")
    print(f"{'Rank':<6} {'MANNING':<8} {'NSE':<8} {'PBIAS':<10} {'PeakErr':<10} {'TTP':<10} {'VolErr':<10}")
    print("-" * 70)
    for rank, r in enumerate(results, 1):
        m = r['metrics']
        print(f"{rank:<6} {r['params']['MANNING']:<8.3f} {m['NSE']:<8.4f} "
              f"{m['PBIAS']:<10.2f} {m['PeakError']:<10.2f} {m['TimeToPeakError']:<10.2f} "
              f"{m.get('VolumeError', 0):<10.2f}")
