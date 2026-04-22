# coding:utf-8
"""PreprocessTool — wrap SEIMS spatial preprocessing workflow.

Encapsulates SpatialDelineation + ImportMongodbClass from seims.preprocess.
Future versions will auto-generate preprocess_linux.ini from basin features.
"""
from __future__ import absolute_import, unicode_literals

import os
import sys
import time

from agent.tools.base_tool import BaseTool
from agent.core.context import AgentContext


class PreprocessTool(BaseTool):
    """Run SEIMS preprocessing for a new basin."""

    name = "PreprocessTool"

    def execute(self, inputs: dict, context: AgentContext) -> dict:
        """
        inputs:
          - ini_template: path to preprocess ini template
          - fdir_method: flow direction method (0=D8, 1=DINF, 2=MFDMD)
          - lyr_method: layering method (0=UPDOWN, 1=DOWNUP, 2=EVEN)
          - skip_spatial: if True, skip spatial delineation (for event-only updates)
        """
        data_dir = context.basin_data_dir
        ini_template = inputs.get("ini_template", "preprocess_linux.ini")
        fdir_method = int(inputs.get("fdir_method", 2))
        lyr_method = int(inputs.get("lyr_method", 1))
        skip_spatial = inputs.get("skip_spatial", False)

        # Locate ini file
        ini_path = os.path.join(data_dir, ini_template)
        if not os.path.exists(ini_path):
            # Try to find it in the model subdir
            for root, dirs, files in os.walk(data_dir):
                if ini_template in files:
                    ini_path = os.path.join(root, ini_template)
                    break

        if not os.path.exists(ini_path):
            raise FileNotFoundError("Preprocess ini not found: %s" % ini_template)

        print("[Preprocess] Using ini: %s" % ini_path)
        print("[Preprocess] Flow direction: %s, Layering: %s" % (
            ["D8", "DINF", "MFDMD"][fdir_method],
            ["UPDOWN", "DOWNUP", "EVEN"][lyr_method]))

        # Import SEIMS preprocess modules
        seims_root = os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))
        if seims_root not in sys.path:
            sys.path.insert(0, seims_root)

        from preprocess.config import parse_ini_configuration
        from preprocess.db_build_mongodb import ImportMongodbClass
        from preprocess.sd_delineation import SpatialDelineation

        # Parse configuration
        start = time.time()

        # We delegate to the existing preprocess main.py workflow
        # by constructing argv and calling its functions directly
        if not skip_spatial:
            print("[Preprocess] Running spatial delineation...")
            try:
                seims_cfg = parse_ini_configuration(ini_path)
                SpatialDelineation.workflow(seims_cfg)
                print("[Preprocess] Spatial delineation complete.")
            except Exception as e:
                print("[Preprocess] Spatial delineation failed: %s" % e)
                raise

        print("[Preprocess] Importing to MongoDB...")
        try:
            seims_cfg = parse_ini_configuration(ini_path)
            ImportMongodbClass.workflow(seims_cfg)
            print("[Preprocess] MongoDB import complete.")
        except Exception as e:
            print("[Preprocess] MongoDB import failed: %s" % e)
            raise

        elapsed = time.time() - start
        print("[Preprocess] Completed in %.1fs" % elapsed)

        return {
            "ini_path": ini_path,
            "elapsed_sec": round(elapsed, 2),
            "skip_spatial": skip_spatial,
            "status": "success",
            "spatial_db": getattr(seims_cfg, "spatial_db", ""),
            "climate_db": getattr(seims_cfg, "climate_db", ""),
        }
