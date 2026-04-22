# coding:utf-8
"""KnowledgeBase — lightweight JSON-based store for basin profiles & calibration experiences.

Future extensions: MongoDB backend, vector DB for semantic similarity.
"""
from __future__ import absolute_import, unicode_literals

import json
import os
from typing import List, Optional

from agent.knowledge.basin_profile import BasinProfile
from agent.knowledge.cali_experience import CalibrationExperience


class KnowledgeBase(object):
    """JSON-backed knowledge base."""

    DEFAULT_PATH = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "knowledge", "knowledge_base.json"
    )

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or self.DEFAULT_PATH
        self.experiences: List[CalibrationExperience] = []
        self._ensure_dir()
        self._load()

    def _ensure_dir(self):
        d = os.path.dirname(self.db_path)
        if d and not os.path.exists(d):
            os.makedirs(d, exist_ok=True)

    def _load(self):
        if not os.path.exists(self.db_path):
            return
        try:
            with open(self.db_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for item in data.get("experiences", []):
                self.experiences.append(CalibrationExperience.from_dict(item))
            print("[KnowledgeBase] Loaded %d experiences from %s" % (
                len(self.experiences), self.db_path))
        except (json.JSONDecodeError, KeyError) as e:
            print("[KnowledgeBase] Warning: failed to load DB: %s" % e)

    def _persist(self):
        data = {
            "experiences": [exp.to_dict() for exp in self.experiences],
            "count": len(self.experiences),
        }
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def find_similar(self, target: BasinProfile, top_k: int = 3,
                     simulation_mode: Optional[str] = None) -> List:
        """Find top-k most similar calibration experiences.

        Returns:
            List of (CalibrationExperience, similarity_score) tuples, sorted descending.
        """
        scored = []
        for exp in self.experiences:
            if simulation_mode and exp.simulation_mode != simulation_mode:
                continue
            score = exp.similarity_score(target)
            scored.append((exp, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def save(self, experience: CalibrationExperience):
        """Save a new calibration experience."""
        # Avoid exact duplicates by basin_id + timestamp
        for existing in self.experiences:
            if (existing.basin_id == experience.basin_id and
                    existing.run_timestamp == experience.run_timestamp):
                return
        self.experiences.append(experience)
        self._persist()
        print("[KnowledgeBase] Saved experience for basin '%s'. Total: %d" % (
            experience.basin_id, len(self.experiences)))

    def get_experiences_for_basin(self, basin_id: str) -> List[CalibrationExperience]:
        """Retrieve all experiences for a specific basin."""
        return [e for e in self.experiences if e.basin_id == basin_id]

    def summary(self) -> str:
        """Human-readable summary of the knowledge base."""
        lines = ["Knowledge Base Summary", "=" * 40]
        lines.append("Total experiences: %d" % len(self.experiences))
        basins = set(e.basin_id for e in self.experiences)
        lines.append("Unique basins: %d" % len(basins))
        for bid in sorted(basins):
            count = len([e for e in self.experiences if e.basin_id == bid])
            lines.append("  - %s: %d runs" % (bid, count))
        return "\n".join(lines)
