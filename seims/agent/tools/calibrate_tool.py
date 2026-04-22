# coding:utf-8
"""CalibrateTool — wrap SEIMS NSGA-II auto-calibration.

Generates calibration config files, executes NSGA-II, and parses Pareto-front results.
"""
from __future__ import absolute_import, unicode_literals

import os
import sys
import time
from typing import Any, Dict, List

from agent.tools.base_tool import BaseTool
from agent.core.context import AgentContext


class CalibrateTool(BaseTool):
    """Run SEIMS automatic calibration via NSGA-II."""

    name = "CalibrateTool"

    def execute(self, inputs: dict, context: AgentContext) -> dict:
        """
        inputs:
          - model_dir: model workspace directory
          - cfg_name: "storm" or "daily"
          - simu_mode: 1 or 0
          - param_range_def: path to cali_param_rng-Q.def (or auto-generate)
          - algorithm: "NSGA2" (only supported for now)
          - generations: number of generations (default 20)
          - population: population size (default 16)
          - objectives: dict, e.g. {"Q": [["NSE", 1.0, -100], ["RSR", -1.0, 100]]}
          - cali_time_start/end: calibration period
          - vali_time_start/end: validation period (optional)
          - warm_start: if True, narrow ranges from knowledge-base recommendations
        """
        model_dir = inputs.get("model_dir", "")
        cfg_name = inputs.get("cfg_name", "storm")
        simu_mode = int(inputs.get("simu_mode", 1))
        generations = int(inputs.get("generations", 20))
        population = int(inputs.get("population", 16))
        warm_start = inputs.get("warm_start", False)

        if not model_dir or not os.path.isdir(model_dir):
            raise ValueError("model_dir must be an existing directory")

        # 1. Generate / adjust parameter range definition
        param_def_path = self._prepare_param_def(inputs, context, model_dir, cfg_name)

        # 2. Generate calibration.ini
        cali_ini_path = self._write_calibration_ini(
            inputs, model_dir, cfg_name, param_def_path,
            generations, population
        )

        # 3. Run NSGA-II calibration
        print("[Calibrate] Starting NSGA-II: %d gens × %d pop" % (generations, population))
        print("[Calibrate] Config: %s" % cali_ini_path)

        # Import and run SEIMS calibration module
        start = time.time()
        try:
            result = self._run_nsga2(cali_ini_path, model_dir, cfg_name)
        except Exception as e:
            raise RuntimeError("Calibration failed: %s" % str(e))
        elapsed = time.time() - start

        print("[Calibrate] Completed in %.1fs" % elapsed)

        return {
            "calibration_ini": cali_ini_path,
            "param_def": param_def_path,
            "pareto_front": result.get("pareto_front", []),
            "best_params": result.get("best_params", {}),
            "best_objectives": result.get("best_objectives", {}),
            "elapsed_sec": round(elapsed, 2),
            "output_dir": result.get("output_dir", ""),
        }

    def _prepare_param_def(self, inputs: dict, context: AgentContext,
                           model_dir: str, cfg_name: str) -> str:
        """Generate or modify cali_param_rng-Q.def.

        If warm_start=True and knowledge-base has similar basins,
        narrow search ranges around recommended values.
        """
        user_def = inputs.get("param_range_def")
        if user_def and os.path.exists(user_def):
            base_path = user_def
        else:
            # Default location
            base_path = os.path.join(model_dir, cfg_name, "cali_param_rng-Q.def")
            if not os.path.exists(base_path):
                base_path = os.path.join(model_dir, "daily", "cali_param_rng-Q.def")

        if not os.path.exists(base_path):
            raise FileNotFoundError("Parameter range definition not found: %s" % base_path)

        if inputs.get("warm_start"):
            similar = context.intermediate_results.get("similar_basins", [])
            if similar:
                return self._narrow_ranges(base_path, similar, model_dir, cfg_name)

        return base_path

    @staticmethod
    def _narrow_ranges(base_path: str, similar_experiences: List,
                       model_dir: str, cfg_name: str) -> str:
        """Create a narrowed parameter range file based on knowledge-base recommendations."""
        # Read base ranges
        ranges = {}
        with open(base_path, "r") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split(",")
                if len(parts) >= 3:
                    ranges[parts[0]] = [float(parts[1]), float(parts[2])]

        # Weighted average of similar basin params
        weighted_params = {}
        total_weight = 0.0
        for exp, score in similar_experiences:
            weight = score
            total_weight += weight
            for pname, pval in exp.calibrated_params.items():
                if pname not in weighted_params:
                    weighted_params[pname] = 0.0
                weighted_params[pname] += pval * weight

        if total_weight > 0:
            for pname in weighted_params:
                weighted_params[pname] /= total_weight

        # Narrow ranges: center on recommended value, ±30% of original span
        narrowed_path = os.path.join(model_dir, cfg_name, "cali_param_rng-warm.def")
        with open(narrowed_path, "w") as f:
            for pname, (lo, hi) in ranges.items():
                if pname in weighted_params:
                    rec = weighted_params[pname]
                    span = (hi - lo) * 0.3
                    new_lo = max(lo, rec - span)
                    new_hi = min(hi, rec + span)
                    f.write("%s,%.4f,%.4f\n" % (pname, new_lo, new_hi))
                else:
                    f.write("%s,%.4f,%.4f\n" % (pname, lo, hi))
        print("[Calibrate] Warm-start ranges written to %s" % narrowed_path)
        return narrowed_path

    @staticmethod
    def _write_calibration_ini(inputs: dict, model_dir: str, cfg_name: str,
                               param_def_path: str, generations: int,
                               population: int) -> str:
        """Write calibration.ini for SEIMS NSGA-II."""
        cali_stime = inputs.get("cali_time_start", "")
        cali_etime = inputs.get("cali_time_end", "")
        vali_stime = inputs.get("vali_time_start", "")
        vali_etime = inputs.get("vali_time_end", "")
        simu_stime = inputs.get("sim_time_start", cali_stime)
        simu_etime = inputs.get("sim_time_end", cali_etime)

        if not cali_stime or not cali_etime:
            raise ValueError("cali_time_start and cali_time_end are required")

        # CaliConfig will prepend <model_dir>/<cfg_name>/ to paramRngDef,
        # so we should only provide the filename (or path relative to cfg_name dir).
        rel_def = os.path.basename(param_def_path)

        bin_dir = inputs.get("bin_dir", "/workspace/SEIMS/build/seims/bin/seims_project")
        lines = [
            "[CALI_Settings]",
            "paramRngDef = %s" % rel_def,
            "Cali_Time_start = %s" % cali_stime,
            "Cali_Time_end = %s" % cali_etime,
        ]
        # SEIMS CaliConfig requires validation period even if empty
        if not vali_stime:
            vali_stime = cali_stime
        if not vali_etime:
            vali_etime = cali_etime
        lines += [
            "Vali_Time_start = %s" % vali_stime,
            "Vali_Time_end = %s" % vali_etime,
        ]
        lines += [
            "TASK_NAME = CALI_agent",
            "",
            "[NSGA2]",
            "GenerationsNum = %d" % generations,
            "PopulationSize = %d" % population,
            "CrossoverRate = 0.8",
            "MaxMutatePerc = 0.2",
            "MutateRate = 0.1",
            "SelectRate = 1.0",
            "",
            "[OPTIONAL_MATPLOT_SETTINGS]",
            "FIGURE_FORMATS = PDF,PNG",
            "LANG_CN = False",
            "DPI = 300",
            "",
            "[SEIMS_Model]",
            "BIN_DIR = %s" % bin_dir,
            "MODEL_DIR = %s" % model_dir,
            "DB_NAME = %s" % inputs.get("db_name", os.path.basename(model_dir)),
            "HOST = %s" % inputs.get("host", "127.0.0.1"),
            "PORT = %d" % int(inputs.get("port", 27017)),
            "CFG_NAME = %s" % cfg_name,
            "SIMU_MODE = %d" % int(inputs.get("simu_mode", 1)),
            "VERSION = OMP",
            "NTHREAD = %d" % int(inputs.get("nthread", 4)),
            "FDIRMTD = %d" % int(inputs.get("fdir_mtd", 2)),
            "LYRMTD = %d" % int(inputs.get("lyr_mtd", 1)),
            "SCENARIO_ID = 0",
            "Sim_Time_start = %s" % simu_stime,
            "Sim_Time_end = %s" % simu_etime,
        ]

        ini_path = os.path.join(model_dir, cfg_name, "calibration_agent.ini")
        with open(ini_path, "w") as f:
            f.write("\n".join(lines) + "\n")
        return ini_path

    @staticmethod
    def _run_nsga2(cali_ini_path: str, model_dir: str, cfg_name: str) -> dict:
        """Execute NSGA-II calibration by importing SEIMS calibration module."""
        # Add seims to path
        seims_root = os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))
        if seims_root not in sys.path:
            sys.path.insert(0, seims_root)

        from calibration.config import CaliConfig, get_optimization_config
        from calibration.main_nsga2 import main

        cf, method = get_optimization_config(cali_ini_path)
        cali_cfg = CaliConfig(cf, method=method)

        # Run NSGA-II (this may take hours)
        pop, logbook = main(cali_cfg)

        # Parse best individual (max NSE)
        best = max(pop, key=lambda ind: ind.fitness.values[0])
        best_params = dict(zip(cali_cfg.ParamDefs["names"], best.tolist()))

        # Extract objectives
        obj_names = best.cali.objnames if best.cali.objnames else []
        best_objectives = dict(zip(obj_names, best.cali.objvalues)) if obj_names else {}

        return {
            "pareto_front": [],  # TODO: serialize full Pareto front
            "best_params": best_params,
            "best_objectives": best_objectives,
            "output_dir": cali_cfg.opt.out_dir if hasattr(cali_cfg, "opt") else "",
        }
