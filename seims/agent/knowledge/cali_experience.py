# coding:utf-8
"""CalibrationExperience — record of a completed calibration run."""
from __future__ import absolute_import, unicode_literals

from dataclasses import dataclass, field
from typing import Dict, List

from agent.knowledge.basin_profile import BasinProfile


@dataclass
class CalibrationExperience(object):
    """A single calibration run saved to the knowledge base.

    Attributes:
        basin_id: identifier of the calibrated basin
        basin_features: BasinProfile at time of calibration
        simulation_mode: "storm" or "daily"
        calibrated_params: {param_name: optimal_value}
        param_ranges: {param_name: [lower, upper]} used during calibration
        objectives: {metric_name: value} e.g. {"NSE": 0.72, "PBIAS": 8.5}
        pareto_front: list of objective vectors from NSGA-II
        convergence_generations: generations needed to converge
        run_timestamp: ISO format timestamp
    """
    basin_id: str = ""
    basin_features: BasinProfile = field(default_factory=BasinProfile)
    simulation_mode: str = "storm"
    calibrated_params: Dict[str, float] = field(default_factory=dict)
    param_ranges: Dict[str, List[float]] = field(default_factory=dict)
    objectives: Dict[str, float] = field(default_factory=dict)
    pareto_front: List[Dict[str, float]] = field(default_factory=list)
    convergence_generations: int = 0
    run_timestamp: str = ""

    def similarity_score(self, target: BasinProfile) -> float:
        """Similarity between this experience's basin and a target basin."""
        return self.basin_features.similarity(target)

    def to_dict(self) -> dict:
        """Serialize to plain dict for JSON storage."""
        return {
            "basin_id": self.basin_id,
            "basin_features": self.basin_features.__dict__,
            "simulation_mode": self.simulation_mode,
            "calibrated_params": self.calibrated_params,
            "param_ranges": self.param_ranges,
            "objectives": self.objectives,
            "pareto_front": self.pareto_front,
            "convergence_generations": self.convergence_generations,
            "run_timestamp": self.run_timestamp,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "CalibrationExperience":
        """Deserialize from plain dict."""
        bp = BasinProfile(**d.get("basin_features", {}))
        return cls(
            basin_id=d.get("basin_id", ""),
            basin_features=bp,
            simulation_mode=d.get("simulation_mode", "storm"),
            calibrated_params=d.get("calibrated_params", {}),
            param_ranges=d.get("param_ranges", {}),
            objectives=d.get("objectives", {}),
            pareto_front=d.get("pareto_front", []),
            convergence_generations=d.get("convergence_generations", 0),
            run_timestamp=d.get("run_timestamp", ""),
        )
