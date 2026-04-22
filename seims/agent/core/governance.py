# coding:utf-8
"""GovernanceEngine — rule-based validation for step outputs.

Inspired by Harness Agents' OPA policy gates:
every effectful action is evaluated against declarative rules
before being considered valid.
"""
from __future__ import absolute_import, unicode_literals

import os
from abc import ABCMeta, abstractmethod
from typing import Any, Dict, List, Optional

from agent.core.context import AgentContext


class GovernanceResult(object):
    """Outcome of a governance evaluation."""

    def __init__(self, passed: bool = True, warnings: Optional[List[str]] = None,
                 blocks: Optional[List[str]] = None):
        self.passed = passed
        self.warnings = warnings or []
        self.blocks = blocks or []

    def __bool__(self):
        return self.passed and len(self.blocks) == 0


class BaseRule(object):
    """Abstract base for governance rules."""
    __metaclass__ = ABCMeta

    name: str = ""

    @abstractmethod
    def evaluate(self, step_output: Dict[str, Any],
                 context: AgentContext) -> GovernanceResult:
        pass


class NSEThresholdRule(BaseRule):
    """Warn or block if NSE falls below threshold."""
    name = "nse_threshold"

    def __init__(self, min_nse: float = 0.5):
        self.min_nse = min_nse

    def evaluate(self, step_output: Dict[str, Any],
                 context: AgentContext) -> GovernanceResult:
        metrics = step_output.get("metrics", {})
        nse = metrics.get("NSE", None)
        if nse is None:
            return GovernanceResult(passed=True)
        if nse < self.min_nse:
            return GovernanceResult(
                passed=False,
                blocks=["NSE = %.3f below threshold %.1f. "
                        "Please check inputs before proceeding." % (nse, self.min_nse)])
        return GovernanceResult(passed=True)


class PBIASThresholdRule(BaseRule):
    """Warn or block if |PBIAS| exceeds threshold."""
    name = "pbias_threshold"

    def __init__(self, max_pbias: float = 25.0):
        self.max_pbias = max_pbias

    def evaluate(self, step_output: Dict[str, Any],
                 context: AgentContext) -> GovernanceResult:
        metrics = step_output.get("metrics", {})
        pbias = metrics.get("PBIAS", None)
        if pbias is None:
            return GovernanceResult(passed=True)
        if abs(pbias) > self.max_pbias:
            return GovernanceResult(
                passed=True,
                warnings=["|PBIAS| = %.1f%% exceeds threshold %.1f%%. "
                          "Check water balance." % (abs(pbias), self.max_pbias)])
        return GovernanceResult(passed=True)


class FileIntegrityRule(BaseRule):
    """Verify expected output files exist after a step."""
    name = "file_integrity"

    def evaluate(self, step_output: Dict[str, Any],
                 context: AgentContext) -> GovernanceResult:
        expected_files = step_output.get("expected_files", [])
        missing = []
        for f in expected_files:
            if not os.path.exists(f):
                missing.append(f)
        if missing:
            return GovernanceResult(
                passed=False,
                blocks=["Missing expected output files: %s" % ", ".join(missing)])
        return GovernanceResult(passed=True)


class GovernanceEngine(object):
    """Collection of rules evaluated after each step."""

    DEFAULT_RULES = {
        "nse_threshold": NSEThresholdRule(),
        "pbias_threshold": PBIASThresholdRule(),
        "file_integrity": FileIntegrityRule(),
    }

    def __init__(self, rules_config: Optional[Dict[str, Any]] = None):
        self.rules: Dict[str, BaseRule] = {}
        rules_config = rules_config or {}
        for name, rule in self.DEFAULT_RULES.items():
            cfg = rules_config.get(name, {})
            if name == "nse_threshold":
                self.rules[name] = NSEThresholdRule(cfg.get("min_nse", 0.5))
            elif name == "pbias_threshold":
                self.rules[name] = PBIASThresholdRule(cfg.get("max_pbias", 25.0))
            elif name == "file_integrity":
                self.rules[name] = FileIntegrityRule()

    def evaluate(self, step_output: Dict[str, Any],
                 context: AgentContext,
                 active_rules: Optional[List[str]] = None) -> GovernanceResult:
        """Evaluate all (or selected) rules against a step output."""
        active = active_rules or list(self.rules.keys())
        all_warnings = []
        all_blocks = []
        for name in active:
            rule = self.rules.get(name)
            if rule is None:
                continue
            result = rule.evaluate(step_output, context)
            all_warnings.extend(result.warnings)
            all_blocks.extend(result.blocks)
        passed = len(all_blocks) == 0
        return GovernanceResult(passed=passed, warnings=all_warnings, blocks=all_blocks)
