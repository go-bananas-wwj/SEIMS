# coding:utf-8
"""SEIMSAgent — main orchestrator class.

Loads a Pipeline definition, manages context, evaluates governance rules,
and coordinates tool execution.
"""
from __future__ import absolute_import, unicode_literals

import os
from typing import Optional

from agent.core.context import AgentContext
from agent.core.pipeline import Pipeline, PipelineResult
from agent.core.governance import GovernanceEngine
from agent.tools.base_tool import ToolRegistry


class SEIMSAgent(object):
    """SEIMS Calibration Agent.

    Usage:
        agent = SEIMSAgent("pipeline_configs/benchmark_only.yaml", mode="auto")
        result = agent.run("/data/youwuzhen")
        print(result.summary())
    """

    def __init__(self, pipeline_config: str, mode: str = "auto"):
        self.pipeline = Pipeline(pipeline_config)
        self.mode = mode  # "auto" or "semi"
        self.governance = GovernanceEngine(self.pipeline.governance_rules)
        # Ensure tools are registered
        ToolRegistry.discover_and_register()

    def run(self, basin_data_dir: str,
            basin_id: Optional[str] = None) -> PipelineResult:
        """Execute the full pipeline for a basin.

        Args:
            basin_data_dir: Root directory with raw input data.
            basin_id: Optional explicit basin ID (defaults to directory basename).
        """
        if not os.path.isdir(basin_data_dir):
            return PipelineResult(
                success=False,
                failed_step="",
                error="Data directory does not exist: %s" % basin_data_dir)

        basin_id = basin_id or os.path.basename(os.path.normpath(basin_data_dir))
        context = AgentContext(basin_data_dir=basin_data_dir, basin_id=basin_id)

        # Try to extract basic basin features from data dir
        context.basin_features = self._extract_features(basin_data_dir)

        print("=" * 60)
        print("SEIMS Calibration Agent v0.1")
        print("Basin    : %s" % context.basin_id)
        print("Data Dir : %s" % context.basin_data_dir)
        print("Pipeline : %s" % self.pipeline.name)
        print("Mode     : %s" % self.mode)
        print("=" * 60)

        # Execute pipeline
        result = self.pipeline.execute(context, mode=self.mode)

        # Save checkpoint
        if result.context:
            checkpoint_path = os.path.join(basin_data_dir,
                                           "agent_report",
                                           "agent_checkpoint.json")
            os.makedirs(os.path.dirname(checkpoint_path), exist_ok=True)
            result.context.save_state(checkpoint_path)
            print("[Agent] Checkpoint saved to %s" % checkpoint_path)

        # Step 2: Auto-save evaluation experience to knowledge base
        self._auto_save_experience(result, context)

        return result

    def _auto_save_experience(self, result: PipelineResult, context: AgentContext):
        """Automatically save a successful benchmark run to the knowledge base."""
        if not result.success:
            return
        eval_output = context.intermediate_results.get("evaluate", {})
        if not eval_output:
            return
        metrics = eval_output.get("metrics", {})
        if not metrics:
            return

        from agent.knowledge.knowledge_base import KnowledgeBase
        from agent.knowledge.cali_experience import CalibrationExperience
        from agent.knowledge.basin_profile import BasinProfile

        kb = KnowledgeBase()
        # Filter basin_features to only include BasinProfile fields
        profile_fields = {k: v for k, v in context.basin_features.items()
                          if k in BasinProfile.__dataclass_fields__}
        exp = CalibrationExperience(
            basin_id=context.basin_id,
            basin_features=BasinProfile(
                basin_id=context.basin_id,
                **profile_fields
            ),
            simulation_mode=self._infer_simulation_mode(context),
            calibrated_params={},
            param_ranges={},
            objectives=metrics,
            pareto_front=[],
            convergence_generations=0,
            run_timestamp=context.start_time.isoformat(),
        )
        kb.save(exp)
        print("[Agent] Experience auto-saved to knowledge base.")

    @staticmethod
    def _infer_simulation_mode(context: AgentContext) -> str:
        """Infer 'storm' or 'daily' from run history."""
        run_output = context.intermediate_results.get("run_model", {})
        # Check if timestep was 300s (storm) or 86400s (daily)
        # For now, use a simple heuristic based on output file size
        return "storm"  # Default; improve in future

    @staticmethod
    def _extract_features(data_dir: str) -> dict:
        """Extract lightweight basin features from the data directory.

        This is a placeholder — future versions will read DEM stats,
        soil/landuse distributions, etc.
        """
        features = {"data_dir": data_dir}
        # TODO: read DEM.tif for area, elevation stats
        # TODO: read SOILTYPE.tif for soil distribution
        # TODO: read LANDUSE.tif for landuse distribution
        return features
