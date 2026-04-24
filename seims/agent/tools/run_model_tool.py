# coding:utf-8
"""RunModelTool — execute SEIMS model via subprocess.

Wraps the seims_omp binary. Future versions may directly import MainSEIMS
for tighter integration, but subprocess keeps us zero-intrusive.
"""
from __future__ import absolute_import, unicode_literals

import os
import subprocess
import time

from agent.tools.base_tool import BaseTool
from agent.core.context import AgentContext


class RunModelTool(BaseTool):
    """Run SEIMS model for a given configuration."""

    name = "RunModelTool"

    def execute(self, inputs: dict, context: AgentContext) -> dict:
        """
        inputs:
          - model_dir: absolute path to the model workspace
          - cfg_name: "storm" or "daily"
          - simu_mode: 1 (STORM) or 0 (DAILY)
          - fdir_mtd: flow direction method (0=D8, 1=DINF, 2=MFDMD)
          - lyr_mtd: layering method (0=UPDOWN, 1=DOWNUP, 2=EVEN)
          - nthread: OpenMP threads (default 4)
          - host: MongoDB host (default 127.0.0.1)
          - port: MongoDB port (default 27017)
          - scenario_id: scenario ID (default 0)
          - calibration_id: calibration ID (default -1)
          - subbasin_id: subbasin ID (default 0)
        """
        model_dir = inputs.get("model_dir", "")
        if not model_dir:
            raise ValueError("model_dir is required")
        if not os.path.isdir(model_dir):
            raise FileNotFoundError("Model directory not found: %s" % model_dir)

        cfg_name = inputs.get("cfg_name", "storm")
        simu_mode = int(inputs.get("simu_mode", 1))
        fdir_mtd = int(inputs.get("fdir_mtd", 2))
        lyr_mtd = int(inputs.get("lyr_mtd", 1))
        nthread = int(inputs.get("nthread", 4))
        host = inputs.get("host", "127.0.0.1")
        port = int(inputs.get("port", 27017))
        scenario_id = int(inputs.get("scenario_id", 0))
        calibration_id = int(inputs.get("calibration_id", -1))
        subbasin_id = int(inputs.get("subbasin_id", 0))

        # Locate binary
        bin_dir = inputs.get("bin_dir", "/workspace/SEIMS/build/seims/bin/seims_project")
        seims_bin = os.path.join(bin_dir, "seims_omp")
        if not os.path.exists(seims_bin):
            raise FileNotFoundError("seims_omp not found at %s" % seims_bin)

        # Build command
        cmd = [
            seims_bin,
            "-wp", model_dir,
            "-thread", str(nthread),
            "-fdir", str(fdir_mtd),
            "-lyr", str(lyr_mtd),
            "-host", host,
            "-port", str(port),
            "-cfg", cfg_name,
            "-sce", str(scenario_id),
            "-id", str(subbasin_id),
            "-mode", str(simu_mode),
        ]
        if calibration_id >= 0:
            cmd += ["-cali", str(calibration_id)]

        print("[RunModel] Command: %s" % " ".join(cmd))

        # Enforce OpenMP thread limit to prevent CPU thrashing on many-core machines
        env = os.environ.copy()
        env["OMP_NUM_THREADS"] = str(nthread)
        env["OMP_PROC_BIND"] = "spread"
        env["OMP_PLACES"] = "threads"

        # Run
        start = time.time()
        timeout_sec = int(inputs.get("timeout", 3600))
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_sec, env=env)
        elapsed = time.time() - start

        print("[RunModel] Exit code: %d, elapsed: %.1fs" % (result.returncode, elapsed))
        if result.stdout:
            # Print last 20 lines for brevity
            lines = result.stdout.splitlines()
            for line in lines[-20:]:
                print("  [stdout] %s" % line)
        if result.returncode != 0:
            err = result.stderr[-2000:] if result.stderr else "Unknown error"
            raise RuntimeError("SEIMS model failed (exit %d): %s" % (result.returncode, err))

        # Derive output directory from stdout
        output_dir = self._find_output_dir(result.stdout, model_dir, cfg_name,
                                           fdir_mtd, lyr_mtd, scenario_id)
        if not os.path.isdir(output_dir):
            raise FileNotFoundError("Expected output directory not found: %s" % output_dir)

        print("[RunModel] Output directory: %s" % output_dir)

        return {
            "output_dir": output_dir,
            "exit_code": result.returncode,
            "elapsed_sec": round(elapsed, 2),
            "stdout_tail": "\n".join(result.stdout.splitlines()[-10:]),
        }

    @staticmethod
    def _find_output_dir(stdout: str, model_dir: str, cfg_name: str,
                         fdir_mtd: int, lyr_mtd: int, scenario_id: int) -> str:
        """Derive the output directory path.

        SEIMS naming convention:
          <model_dir>/<cfg_name>/OUTPUT_<FDIR>_<LYR>-<sce>-/
        """
        fdir_names = {0: "D8", 1: "DINF", 2: "MFDMD"}
        lyr_names = {0: "UPDOWN", 1: "DOWNUP", 2: "EVEN"}
        fdir_str = fdir_names.get(fdir_mtd, "D8")
        lyr_str = lyr_names.get(lyr_mtd, "DOWNUP")
        out_dir = os.path.join(
            model_dir, cfg_name,
            "OUTPUT_%s_%s-%d-" % (fdir_str, lyr_str, scenario_id)
        )
        # If the exact path doesn't exist, try to glob for it
        if not os.path.isdir(out_dir):
            import glob
            pattern = os.path.join(model_dir, cfg_name,
                                   "OUTPUT_%s_%s-%d-*" % (fdir_str, lyr_str, scenario_id))
            matches = glob.glob(pattern)
            if matches:
                out_dir = matches[0]
        return out_dir
