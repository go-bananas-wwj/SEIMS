# coding:utf-8
"""AgentContext — runtime context shared across all pipeline steps.

Holds basin identity, features, intermediate results, and run history.
Can be serialized to a knowledge-base entry after a successful run.
"""
from __future__ import absolute_import, unicode_literals

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional


class AgentContext(object):
    """Runtime context for a single Agent run.

    Attributes:
        basin_id (str): Unique identifier for the basin (e.g. "youwuzhen").
        basin_data_dir (str): Root directory containing raw input data.
        basin_features (dict): Extracted basin characteristics.
        run_history (list): Chronological list of step execution records.
        current_step (str): Name of the step currently executing.
        intermediate_results (dict): Key-value store for cross-step data passing.
        start_time (datetime): When the Agent run started.
    """

    def __init__(self, basin_data_dir: str = "", basin_id: str = ""):
        self.basin_id = basin_id
        self.basin_data_dir = basin_data_dir
        self.basin_features: Dict[str, Any] = {}
        self.run_history: List[Dict[str, Any]] = []
        self.current_step: str = ""
        self.intermediate_results: Dict[str, Any] = {}
        self.start_time = datetime.now()
        self._timestamps: Dict[str, datetime] = {}

    # ------------------------------------------------------------------
    # Step lifecycle helpers
    # ------------------------------------------------------------------
    def step_start(self, step_name: str):
        """Mark the beginning of a pipeline step."""
        self.current_step = step_name
        self._timestamps[step_name] = datetime.now()

    def step_end(self, step_name: str, status: str = "success", output: Optional[Dict] = None,
                 error: Optional[str] = None):
        """Mark the end of a pipeline step and record it in run_history."""
        started = self._timestamps.get(step_name, self.start_time)
        elapsed = (datetime.now() - started).total_seconds()
        record = {
            "step": step_name,
            "status": status,
            "elapsed_sec": elapsed,
            "timestamp": datetime.now().isoformat(),
            "output_keys": list(output.keys()) if output else [],
            "error": error,
        }
        self.run_history.append(record)
        if status == "success" and output:
            self.intermediate_results[step_name] = output
        self.current_step = ""

    # ------------------------------------------------------------------
    # Knowledge-base serialization
    # ------------------------------------------------------------------
    def to_knowledge_entry(self) -> Dict[str, Any]:
        """Serialize this run into a knowledge-base entry."""
        return {
            "basin_id": self.basin_id,
            "basin_features": self.basin_features,
            "start_time": self.start_time.isoformat(),
            "run_history": self.run_history,
            "intermediate_results": self._filter_serializable(self.intermediate_results),
        }

    @staticmethod
    def _filter_serializable(obj: Dict) -> Dict:
        """Remove non-JSON-serializable values (e.g. numpy arrays)."""
        clean: Dict[str, Any] = {}
        for k, v in obj.items():
            try:
                json.dumps({k: v})
                clean[k] = v
            except (TypeError, ValueError):
                clean[k] = "<non-serializable: %s>" % type(v).__name__
        return clean

    def save_state(self, path: str):
        """Persist context to a JSON file for checkpoint / resume."""
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_knowledge_entry(), f, indent=2, ensure_ascii=False)

    def summary(self) -> str:
        """Return a human-readable summary of the run."""
        lines = [
            "=" * 60,
            "SEIMS Agent Run Summary",
            "=" * 60,
            "Basin ID : %s" % self.basin_id,
            "Data Dir : %s" % self.basin_data_dir,
            "Started  : %s" % self.start_time.isoformat(),
            "Steps    : %d" % len(self.run_history),
        ]
        for rec in self.run_history:
            emoji = "✅" if rec["status"] == "success" else "❌"
            lines.append("  %s %-20s  %.1fs  %s" % (
                emoji, rec["step"], rec["elapsed_sec"],
                rec["error"] if rec["error"] else ""))
        lines.append("=" * 60)
        return "\n".join(lines)
