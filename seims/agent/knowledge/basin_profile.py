# coding:utf-8
"""BasinProfile — structured basin characteristics for similarity matching."""
from __future__ import absolute_import, unicode_literals

from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np


@dataclass
class BasinProfile(object):
    """Basin characteristics used for knowledge-base similarity matching.

    Attributes:
        basin_id: unique identifier
        area_km2: watershed area in km²
        elevation_mean: mean elevation (m)
        elevation_std: elevation standard deviation (m)
        slope_mean: mean slope (degree or percent)
        soil_type_distribution: {soil_type_code: percentage}
        landuse_distribution: {landuse_code: percentage}
        climate_zone: categorical climate zone
        mean_annual_precip: mm/year
        mean_annual_temp: °C
    """
    basin_id: str = ""
    area_km2: float = 0.0
    elevation_mean: float = 0.0
    elevation_std: float = 0.0
    slope_mean: float = 0.0
    soil_type_distribution: Dict[str, float] = field(default_factory=dict)
    landuse_distribution: Dict[str, float] = field(default_factory=dict)
    climate_zone: str = ""
    mean_annual_precip: float = 0.0
    mean_annual_temp: float = 0.0

    def to_vector(self, feature_weights: Dict[str, float] = None) -> np.ndarray:
        """Convert to a normalized feature vector for similarity computation."""
        fw = feature_weights or {}
        vec = [
            self.area_km2 * fw.get("area_km2", 1.0),
            self.elevation_mean * fw.get("elevation_mean", 0.01),
            self.elevation_std * fw.get("elevation_std", 0.01),
            self.slope_mean * fw.get("slope_mean", 1.0),
            self.mean_annual_precip * fw.get("mean_annual_precip", 0.001),
            self.mean_annual_temp * fw.get("mean_annual_temp", 0.1),
        ]
        return np.array(vec, dtype=float)

    def similarity(self, other: "BasinProfile",
                   feature_weights: Dict[str, float] = None) -> float:
        """Compute similarity score with another basin (0.0 ~ 1.0)."""
        v1 = self.to_vector(feature_weights)
        v2 = other.to_vector(feature_weights)
        # Cosine similarity
        norm = np.linalg.norm(v1) * np.linalg.norm(v2)
        if norm == 0:
            return 0.0
        sim = np.dot(v1, v2) / norm
        # Map [-1, 1] to [0, 1]
        return float((sim + 1.0) / 2.0)
