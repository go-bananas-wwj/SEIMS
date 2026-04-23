#!/usr/bin/env python3
"""Helper to find the latest SEIMS output directory for a given model config.

C++ seims_omp and Python run_seims.py use slightly different naming conventions
for OUTPUT directories. This script scans the model config directory and returns
the path to the most recently modified output folder.
"""
import os
import sys


def find_latest_output_dir(model_dir, cfg_name="storm"):
    """Find the latest output directory under model_dir/cfg_name/."""
    base = os.path.join(model_dir, cfg_name)
    if not os.path.isdir(base):
        return None

    candidates = []
    for name in os.listdir(base):
        if name.startswith("OUTPUT"):
            path = os.path.join(base, name)
            if not os.path.isdir(path):
                continue
            # Use the most recent mtime of any file inside the directory
            # to handle cases where the directory timestamp is stale.
            max_mtime = os.path.getmtime(path)
            for entry in os.listdir(path):
                entry_path = os.path.join(path, entry)
                if os.path.isfile(entry_path):
                    fmtime = os.path.getmtime(entry_path)
                    if fmtime > max_mtime:
                        max_mtime = fmtime
            candidates.append((max_mtime, path, name))

    if not candidates:
        return None

    candidates.sort(reverse=True)
    return candidates[0][1]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python find_output_dir.py <model_dir> [cfg_name]")
        sys.exit(1)

    model_dir = sys.argv[1]
    cfg_name = sys.argv[2] if len(sys.argv) > 2 else "storm"
    result = find_latest_output_dir(model_dir, cfg_name)
    if result:
        print(result)
    else:
        print("No output directory found.", file=sys.stderr)
        sys.exit(1)
