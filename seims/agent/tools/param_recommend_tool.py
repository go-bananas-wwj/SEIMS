# coding:utf-8
"""ParamRecommendTool — recommend initial parameter ranges from knowledge base."""
from __future__ import absolute_import, unicode_literals

from agent.tools.base_tool import BaseTool
from agent.core.context import AgentContext
from agent.knowledge.knowledge_base import KnowledgeBase
from agent.knowledge.basin_profile import BasinProfile


class ParamRecommendTool(BaseTool):
    """Query knowledge base for similar basins and recommend parameters."""

    name = "ParamRecommendTool"

    def execute(self, inputs: dict, context: AgentContext) -> dict:
        """
        inputs:
          - match_top_k: number of similar basins to retrieve (default 3)
        """
        top_k = int(inputs.get("match_top_k", 3))

        kb = KnowledgeBase()

        # Build a lightweight BasinProfile from context
        profile = BasinProfile(
            basin_id=context.basin_id,
            **context.basin_features
        )

        similar = kb.find_similar(profile, top_k=top_k)

        recommendations = []
        for exp, score in similar:
            recommendations.append({
                "basin_id": exp.basin_id,
                "similarity": round(score, 3),
                "params": exp.calibrated_params,
                "objectives": exp.objectives,
            })

        # Weighted average recommendation
        weighted = {}
        total_weight = 0.0
        for rec in recommendations:
            w = rec["similarity"]
            total_weight += w
            for pname, pval in rec["params"].items():
                if pname not in weighted:
                    weighted[pname] = 0.0
                weighted[pname] += pval * w

        if total_weight > 0:
            for pname in weighted:
                weighted[pname] /= total_weight

        print("[ParamRecommend] Found %d similar basin(s)" % len(recommendations))
        for rec in recommendations:
            print("  - %s (similarity=%.3f) NSE=%s" % (
                rec["basin_id"], rec["similarity"],
                rec["objectives"].get("NSE", "N/A")))

        return {
            "recommendations": recommendations,
            "weighted_params": weighted,
            "similar_basins": similar,
        }
