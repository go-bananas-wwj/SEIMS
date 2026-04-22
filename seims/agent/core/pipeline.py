# coding:utf-8
"""Pipeline — DAG-based step orchestrator for SEIMS Agent.

Loads a YAML pipeline definition, resolves step dependencies,
executes steps in topological order, and supports rollback on failure.
"""
from __future__ import absolute_import, unicode_literals

import os
import sys
import time
from collections import OrderedDict
from typing import Any, Dict, List, Optional

try:
    import yaml
except ImportError:
    yaml = None

from agent.core.context import AgentContext
from agent.core.governance import GovernanceEngine
from agent.tools.base_tool import BaseTool, ToolRegistry


class Step(object):
    """A single step in a Pipeline."""

    def __init__(self, name: str, tool_name: str, config: Dict[str, Any],
                 depends_on: Optional[List[str]] = None,
                 mode_gate: str = "auto"):
        self.name = name
        self.tool_name = tool_name
        self.config = config
        self.depends_on = depends_on or []
        self.mode_gate = mode_gate  # "auto" | "semi"
        self._tool: Optional[BaseTool] = None

    @property
    def tool(self) -> BaseTool:
        if self._tool is None:
            self._tool = ToolRegistry.get(self.tool_name)
        return self._tool

    def impact_summary(self, context: AgentContext) -> str:
        """Short description of what this step will do."""
        return "%s using %s" % (self.name, self.tool_name)


class PipelineResult(object):
    """Result of a Pipeline execution."""

    def __init__(self, success: bool = False, failed_step: str = "",
                 error: str = "", context: Optional[AgentContext] = None):
        self.success = success
        self.failed_step = failed_step
        self.error = error
        self.context = context

    def summary(self) -> str:
        if self.success:
            return self.context.summary() if self.context else "Success"
        return "FAILED at step '%s': %s" % (self.failed_step, self.error)


class Pipeline(object):
    """DAG-based pipeline executor."""

    def __init__(self, config_path: str):
        if yaml is None:
            raise ImportError("PyYAML is required. Install: pip install pyyaml")
        self.config_path = config_path
        self.config = self._load_yaml(config_path)
        self.name = self.config.get("name", "unnamed")
        self.version = self.config.get("version", "0.1")
        self.description = self.config.get("description", "")
        self.steps: OrderedDict[str, Step] = OrderedDict()
        self.governance_rules = self.config.get("governance", {})
        self.governance = GovernanceEngine(self.governance_rules)
        self._build_steps()

    # ------------------------------------------------------------------
    # YAML loading
    # ------------------------------------------------------------------
    @staticmethod
    def _load_yaml(path: str) -> Dict[str, Any]:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def _build_steps(self):
        for item in self.config.get("steps", []):
            step = Step(
                name=item["name"],
                tool_name=item["tool"],
                config=item.get("config", {}),
                depends_on=item.get("depends_on", []),
                mode_gate=item.get("mode_gate", "auto"),
            )
            self.steps[step.name] = step

    # ------------------------------------------------------------------
    # Dependency resolution (topological sort)
    # ------------------------------------------------------------------
    def _resolve_order(self) -> List[str]:
        """Return step names in dependency-resolved order."""
        visited = set()
        temp_mark = set()
        order = []

        def visit(name: str):
            if name in temp_mark:
                raise ValueError("Cycle detected in pipeline dependencies at step '%s'" % name)
            if name in visited:
                return
            temp_mark.add(name)
            step = self.steps[name]
            for dep in step.depends_on:
                if dep not in self.steps:
                    raise ValueError("Step '%s' depends on unknown step '%s'" % (name, dep))
                visit(dep)
            temp_mark.remove(name)
            visited.add(name)
            order.append(name)

        for name in self.steps:
            visit(name)
        return order

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------
    def execute(self, context: AgentContext, mode: str = "auto") -> PipelineResult:
        """Execute all steps in topological order.

        Args:
            context: AgentContext shared across steps.
            mode: "auto" for fully automatic, "semi" for human-in-the-loop.
        """
        try:
            order = self._resolve_order()
        except ValueError as e:
            return PipelineResult(success=False, failed_step="",
                                  error="Pipeline config error: %s" % str(e))

        print("[Pipeline] '%s' v%s — %d steps" % (self.name, self.version, len(order)))
        print("[Pipeline] Execution order: %s" % " → ".join(order))

        for step_name in order:
            step = self.steps[step_name]
            result = self._execute_step(step, context, mode)
            if not result.success:
                return result

        return PipelineResult(success=True, context=context)

    def _execute_step(self, step: Step, context: AgentContext,
                      mode: str) -> PipelineResult:
        """Execute a single step with optional semi-auto gate."""
        print("\n[Step] >>> %s" % step.name)

        # Semi-auto gate
        if mode == "semi" and step.mode_gate == "semi":
            if not self._prompt_user(step, context):
                return PipelineResult(success=False, failed_step=step.name,
                                      error="User skipped step in semi-auto mode")

        context.step_start(step.name)
        start = time.time()

        try:
            # Inject cross-step references into config
            resolved_config = self._resolve_config(step.config, context)
            output = step.tool.execute(resolved_config, context)
            elapsed = time.time() - start

            # Step 5: Governance evaluation
            gov_result = self.governance.evaluate(output, context)
            if gov_result.blocks:
                context.step_end(step.name, status="governance_blocked",
                                 output=output,
                                 error="Governance blocked: %s" % "; ".join(gov_result.blocks))
                print("[Step] 🚫 %s blocked by governance after %.1fs" % (step.name, elapsed))
                for block in gov_result.blocks:
                    print("  [Governance] BLOCK: %s" % block)
                return PipelineResult(success=False, failed_step=step.name,
                                      error="Governance: %s" % "; ".join(gov_result.blocks),
                                      context=context)
            if gov_result.warnings:
                for warn in gov_result.warnings:
                    print("  [Governance] WARNING: %s" % warn)

            context.step_end(step.name, status="success", output=output)
            print("[Step] ✅ %s completed in %.1fs" % (step.name, elapsed))
            return PipelineResult(success=True, context=context)

        except Exception as e:
            elapsed = time.time() - start
            context.step_end(step.name, status="failed", error=str(e))
            print("[Step] ❌ %s failed after %.1fs: %s" % (step.name, elapsed, e))
            # TODO: trigger rollback
            return PipelineResult(success=False, failed_step=step.name,
                                  error=str(e), context=context)

    @staticmethod
    def _resolve_config(config: Dict[str, Any], context: AgentContext) -> Dict[str, Any]:
        """Resolve cross-step references like ${{steps.evaluate.metrics}}."""
        resolved = {}
        for k, v in config.items():
            if isinstance(v, str) and v.startswith("${{") and v.endswith("}}"):
                ref = v[3:-2].strip()  # e.g. "steps.evaluate.metrics"
                parts = ref.split(".")
                if len(parts) >= 2 and parts[0] == "steps":
                    step_name = parts[1]
                    step_output = context.intermediate_results.get(step_name, {})
                    # Navigate nested keys
                    val = step_output
                    for part in parts[2:]:
                        val = val.get(part, None) if isinstance(val, dict) else None
                    resolved[k] = val if val is not None else v
                else:
                    resolved[k] = v
            else:
                resolved[k] = v
        return resolved

    @staticmethod
    def _prompt_user(step: Step, context: AgentContext) -> bool:
        """Semi-auto mode: pause and ask user for confirmation."""
        print("-" * 50)
        print("[SEMI-AUTO] Step '%s' requires approval." % step.name)
        print("  Tool : %s" % step.tool_name)
        print("  Desc : %s" % step.impact_summary(context))
        print("  Input: %s" % step.config)
        print("-" * 50)
        try:
            resp = input("Proceed? [Y/n]: ").strip().lower()
            return resp in ("", "y", "yes")
        except (EOFError, KeyboardInterrupt):
            print("\n[SEMI-AUTO] Defaulting to NO (non-interactive environment)")
            return False

    # ------------------------------------------------------------------
    # Rollback (placeholder)
    # ------------------------------------------------------------------
    def rollback(self, failed_step: Step, context: AgentContext):
        """Clean up intermediate artifacts from failed step."""
        print("[Rollback] Cleaning up after step '%s'..." % failed_step.name)
        # TODO: implement per-tool rollback hooks
