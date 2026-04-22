# coding:utf-8
"""SEIMS Agent CLI — command-line interface for the Calibration Agent.

Usage:
    python -m seims.agent run <data_dir> --pipeline benchmark_only --mode auto
    python -m seims.agent list
    python -m seims.agent knowledge --query <basin_id>
"""
from __future__ import absolute_import, unicode_literals

import os
import sys
import argparse

# Ensure seims is on path
seims_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if seims_root not in sys.path:
    sys.path.insert(0, seims_root)

from agent.core.agent import SEIMSAgent
from agent.knowledge.knowledge_base import KnowledgeBase
from agent.tools.base_tool import ToolRegistry


def cmd_run(args):
    """Execute a pipeline for a basin."""
    pipeline_file = args.pipeline + ".yaml"
    pipeline_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "pipeline_configs", pipeline_file
    )
    if not os.path.exists(pipeline_path):
        print("ERROR: Pipeline config not found: %s" % pipeline_path)
        print("Available pipelines: %s" % ", ".join(_list_pipelines()))
        return 1

    agent = SEIMSAgent(pipeline_config=pipeline_path, mode=args.mode)
    result = agent.run(
        basin_data_dir=args.data_dir,
        basin_id=args.basin_id or None
    )
    print("\n" + result.summary())
    return 0 if result.success else 1


def cmd_list(args):
    """List available pipeline templates."""
    print("Available Pipeline Templates:")
    print("-" * 50)
    for name in _list_pipelines():
        desc = _get_pipeline_desc(name)
        print("  %-25s  %s" % (name, desc))
    print("-" * 50)
    return 0


def cmd_knowledge(args):
    """Query or manage the knowledge base."""
    kb = KnowledgeBase()
    if args.query:
        exps = kb.get_experiences_for_basin(args.query)
        print("Knowledge base entries for basin '%s':" % args.query)
        for exp in exps:
            print("  - %s | mode=%s | NSE=%s" % (
                exp.run_timestamp, exp.simulation_mode,
                exp.objectives.get("NSE", "N/A")))
    elif args.summary:
        print(kb.summary())
    else:
        print(kb.summary())
    return 0


def _list_pipelines():
    """Return list of available pipeline config names (without .yaml)."""
    cfg_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pipeline_configs")
    if not os.path.isdir(cfg_dir):
        return []
    return sorted([
        f[:-5] for f in os.listdir(cfg_dir) if f.endswith(".yaml")
    ])


def _get_pipeline_desc(name):
    """Extract description from pipeline YAML."""
    try:
        import yaml
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "pipeline_configs", name + ".yaml")
        with open(path, "r") as f:
            cfg = yaml.safe_load(f)
        return cfg.get("description", "")[:60]
    except Exception:
        return ""


def main():
    parser = argparse.ArgumentParser(
        description="SEIMS Calibration Agent CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s run /data/youwuzhen --pipeline benchmark_only --mode auto
  %(prog)s run /data/new_basin --pipeline new_basin_storm --mode semi
  %(prog)s list
  %(prog)s knowledge --summary
        """
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # run
    run_parser = subparsers.add_parser("run", help="Run a pipeline for a basin")
    run_parser.add_argument("data_dir", help="Path to basin data directory")
    run_parser.add_argument("--pipeline", "-p", default="benchmark_only",
                            help="Pipeline template name (default: benchmark_only)")
    run_parser.add_argument("--mode", "-m", choices=["auto", "semi"], default="auto",
                            help="Execution mode: auto or semi-automatic")
    run_parser.add_argument("--basin-id", "-b", default="",
                            help="Explicit basin ID (defaults to dir basename)")
    run_parser.set_defaults(func=cmd_run)

    # list
    list_parser = subparsers.add_parser("list", help="List available pipeline templates")
    list_parser.set_defaults(func=cmd_list)

    # knowledge
    kb_parser = subparsers.add_parser("knowledge", help="Query the knowledge base")
    kb_parser.add_argument("--query", "-q", help="Query experiences for a basin ID")
    kb_parser.add_argument("--summary", "-s", action="store_true",
                           help="Show knowledge base summary")
    kb_parser.set_defaults(func=cmd_knowledge)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return 1

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
