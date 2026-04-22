# coding:utf-8
"""BaseTool — abstract base for all SEIMS Agent tools.

Every tool inherits from BaseTool and implements:
  - input_schema / output_schema for validation
  - execute(inputs, context) for the actual work

Tools are registered in ToolRegistry so Pipeline can look them up by name.
"""
from __future__ import absolute_import, unicode_literals

from abc import ABCMeta, abstractmethod
from typing import Any, Dict

from agent.core.context import AgentContext


class BaseTool(object):
    """Abstract base class for SEIMS Agent tools."""
    __metaclass__ = ABCMeta

    name: str = ""
    input_schema: Dict[str, Any] = {}
    output_schema: Dict[str, Any] = {}

    @abstractmethod
    def execute(self, inputs: Dict[str, Any],
                context: AgentContext) -> Dict[str, Any]:
        """Execute the tool with given inputs and shared context.

        Args:
            inputs: Tool-specific configuration (from pipeline YAML).
            context: Shared AgentContext across the pipeline.

        Returns:
            Structured dictionary that becomes part of context.intermediate_results.
        """
        pass

    def validate_input(self, inputs: Dict[str, Any]) -> bool:
        """Optional input validation against self.input_schema."""
        # TODO: implement JSON-schema-like validation
        return True

    def validate_output(self, output: Dict[str, Any]) -> bool:
        """Optional output validation against self.output_schema."""
        # TODO: implement JSON-schema-like validation
        return True


class ToolRegistry(object):
    """Global registry of available tools."""

    _tools: Dict[str, BaseTool] = {}

    @classmethod
    def register(cls, tool: BaseTool):
        """Register a tool instance."""
        cls._tools[tool.name] = tool

    @classmethod
    def get(cls, name: str) -> BaseTool:
        """Get a registered tool by name."""
        if name not in cls._tools:
            raise KeyError("Tool '%s' not registered. Available: %s" % (
                name, ", ".join(cls._tools.keys())))
        return cls._tools[name]

    @classmethod
    def list_tools(cls) -> Dict[str, str]:
        """Return mapping of tool name -> class name."""
        return {name: type(tool).__name__ for name, tool in cls._tools.items()}

    @classmethod
    def discover_and_register(cls):
        """Auto-import and register all tools in seims.agent.tools package.

        Call this once before pipeline execution.
        """
        # Import known tools to trigger their registration
        try:
            from agent.tools.evaluate_tool import EvaluateTool
            cls.register(EvaluateTool())
        except ImportError as e:
            print("[ToolRegistry] EvaluateTool not available: %s" % e)

        try:
            from agent.tools.run_model_tool import RunModelTool
            cls.register(RunModelTool())
        except ImportError as e:
            print("[ToolRegistry] RunModelTool not available: %s" % e)

        try:
            from agent.tools.report_tool import ReportTool
            cls.register(ReportTool())
        except ImportError as e:
            print("[ToolRegistry] ReportTool not available: %s" % e)
