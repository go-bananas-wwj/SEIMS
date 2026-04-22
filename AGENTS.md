# SEIMS Calibration Agent

> Inspired by [Harness AI Agents](https://developer.harness.io/docs/platform/harness-ai/harness-agents/) —
> pipeline-native, context-aware, tool-driven, and governed automation.

## What is SEIMS Calibration Agent?

SEIMS Calibration Agent is a **pure-local Python framework** that automates the
"data → preprocess → run → evaluate → calibrate → report" workflow for the
SEIMS (Spatially Explicit Integrated Modeling System) hydrological model.

Unlike Harness Agents (which run inside Harness Pipelines on a commercial SaaS
platform), this Agent is a **zero-intrusive wrapper** around existing SEIMS
Python/C++ tooling. It adds:

- **Pipeline orchestration** — DAG-based step execution with dependency resolution
- **Context awareness** — a lightweight JSON knowledge base that records basin
  characteristics and optimal calibration parameters for future reuse
- **Tool layer** — reusable, composable tools (`RunModelTool`, `EvaluateTool`,
  `CalibrateTool`, etc.)
- **Governance** — declarative rules (NSE thresholds, PBIAS limits) that warn or
  block before effectful steps
- **Dual execution modes** — fully automatic (`auto`) or human-in-the-loop (`semi`)

## Quick Start

```bash
# 1. List available pipeline templates
PYTHONPATH=seims python -m seims.agent list

# 2. Run benchmark evaluation for an already-preprocessed basin
PYTHONPATH=seims python -m seims.agent run /data/youwuzhen \
  --pipeline benchmark_only --mode auto

# 3. Run with human confirmation at key steps (preprocess, calibration)
PYTHONPATH=seims python -m seims.agent run /data/youwuzhen \
  --pipeline new_basin_storm --mode semi

# 4. Query knowledge base
PYTHONPATH=seims python -m seims.agent knowledge --summary
```

## Architecture

```
seims/agent/
├── core/
│   ├── agent.py        # SEIMSAgent — main orchestrator
│   ├── pipeline.py     # Pipeline — DAG step execution
│   ├── context.py      # AgentContext — runtime state & checkpointing
│   └── governance.py   # GovernanceEngine — rule validation
├── tools/
│   ├── base_tool.py         # BaseTool + ToolRegistry
│   ├── run_model_tool.py    # Execute seims_omp via subprocess
│   ├── evaluate_tool.py     # NSE/PBIAS/RMSE/PeakError + hydrograph plot
│   ├── calibrate_tool.py    # NSGA-II wrapper + warm-start from knowledge base
│   ├── param_recommend_tool.py # Knowledge-base similarity matching
│   ├── data_validation_tool.py # Input data completeness checks
│   ├── preprocess_tool.py   # Spatial delineation + MongoDB import wrapper
│   └── report_tool.py       # Markdown / PNG report generation
├── knowledge/
│   ├── basin_profile.py      # Structured basin characteristics
│   ├── cali_experience.py    # Calibration run record
│   └── knowledge_base.py     # JSON-backed store with similarity search
├── pipeline_configs/
│   ├── benchmark_only.yaml      # Run + evaluate only (fast diagnostic)
│   ├── new_basin_storm.yaml     # Full pipeline for new basin + storm event
│   ├── new_basin_daily.yaml     # Full pipeline for new basin + daily mode
│   └── recalibrate_event.yaml   # Re-calibrate same basin with new event data
└── cli.py              # Command-line entry point
```

## Pipeline Templates

| Template | Purpose | Typical Duration |
|----------|---------|-----------------|
| `benchmark_only` | Quick diagnostic run without calibration | ~1 min |
| `new_basin_storm` | Full new-basin onboarding for storm events | ~6 hours (incl. calibration) |
| `new_basin_daily` | Full new-basin onboarding for daily simulation | ~8 hours |
| `recalibrate_event` | Re-calibrate with warm-start from knowledge base | ~3 hours |

## Available Tools

### RunModelTool
- **Input**: `model_dir`, `cfg_name`, `simu_mode`, `fdir_mtd`, `lyr_mtd`, `nthread`
- **Output**: `output_dir`, `exit_code`, `elapsed_sec`
- **Action**: Executes `seims_omp` via subprocess, derives output directory from stdout.

### EvaluateTool
- **Input**: `output_dir`, `sim_file` (e.g. `Q.txt`), `observed_file`, `metrics`
- **Output**: `metrics` (NSE, PBIAS, RMSE, PeakError, VolumeError, TimeToPeakError),
  `aligned_points`, `plot_path`
- **Action**: Reads simulated and observed discharge, aligns by nearest timestamp,
  computes metrics, generates `hydrograph_comparison.png`.

### CalibrateTool
- **Input**: `model_dir`, `cfg_name`, `generations`, `population`, `warm_start`
- **Output**: `best_params`, `best_objectives`, `pareto_front`, `output_dir`
- **Action**: Generates `calibration.ini` and `cali_param_rng-Q.def`, imports and
  runs `main_nsga2.main()`. If `warm_start=True`, narrows parameter ranges using
  knowledge-base recommendations.

### ParamRecommendTool
- **Input**: `match_top_k`
- **Output**: `recommendations`, `weighted_params`, `similar_basins`
- **Action**: Computes cosine similarity between target basin features and historical
  experiences, returns weighted-average parameter recommendations.

## Governance Rules

Rules are declared in each pipeline YAML under the `governance:` section.

| Rule | Default | Behavior |
|------|---------|----------|
| `nse_threshold` | `min_nse: 0.5` | Warn if NSE < 0.5; block if NSE < 0 |
| `pbias_threshold` | `max_pbias: 25.0` | Warn if \|PBIAS\| > 25% |
| `file_integrity` | — | Block if expected output files are missing |

## Knowledge Base

The knowledge base is a **JSON file** (`seims/agent/knowledge/knowledge_base.json`)
that stores calibration experiences. Each experience includes:

- Basin profile (area, elevation, slope, soil/landuse distribution, climate)
- Simulation mode (storm / daily)
- Calibrated parameter set
- Objective metrics (NSE, PBIAS, etc.)
- Pareto-front snapshot
- Timestamp

### Similarity Matching

When a new basin is introduced, the Agent:

1. Extracts basin features from input data
2. Computes cosine similarity against all historical experiences
3. Returns top-k matches with weighted-average parameter recommendations
4. `CalibrateTool` uses these recommendations to narrow NSGA-II search ranges
  (warm-start), reducing convergence time by ~30-50%.

### Contributing to Knowledge Base

After each successful calibration run, the Agent automatically saves the
experience. You can also manually seed it:

```python
from agent.knowledge.knowledge_base import KnowledgeBase
from agent.knowledge.cali_experience import CalibrationExperience
from agent.knowledge.basin_profile import BasinProfile

kb = KnowledgeBase()
kb.save(CalibrationExperience(
    basin_id="youwuzhen",
    basin_features=BasinProfile(area_km2=15.3, slope_mean=8.2, ...),
    simulation_mode="storm",
    calibrated_params={"K_pet": 0.1, "Runoff_co": 1.2, ...},
    objectives={"NSE": 0.72, "PBIAS": 8.5},
    run_timestamp="2026-04-23T00:00:00"
))
```

## Execution Modes

### `auto` — Fully Automatic
All steps execute without human intervention. Suitable for:
- Batch processing of multiple storm events
- CI/CD pipelines (e.g., nightly regression tests)
- Well-understood basins with stable data

### `semi` — Human-in-the-Loop
Steps marked with `mode_gate: semi` pause before execution and display:
- Step name and tool
- Expected impact summary
- Configuration details
- Prompt: `Proceed? [Y/n]`

Suitable for:
- First-time basin onboarding
- Critical calibration runs
- Reviewing preprocessing results before proceeding

## Extending the Agent

### Add a New Tool

```python
from agent.tools.base_tool import BaseTool, ToolRegistry
from agent.core.context import AgentContext

class MyTool(BaseTool):
    name = "MyTool"
    def execute(self, inputs: dict, context: AgentContext) -> dict:
        # ... do work ...
        return {"result": 42}

# Register
ToolRegistry.register(MyTool())
```

### Add a New Pipeline Template

Copy an existing YAML in `pipeline_configs/`, modify `steps`, `governance`,
and `description`. No code changes required.

### Add a New Governance Rule

```python
from agent.core.governance import BaseRule, GovernanceResult

class MyRule(BaseRule):
    name = "my_rule"
    def evaluate(self, step_output, context):
        if step_output.get("some_metric") > 100:
            return GovernanceResult(blocks=["Metric too high!"])
        return GovernanceResult(passed=True)
```

Register in `GovernanceEngine.DEFAULT_RULES`.

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| `Tool 'X' not registered` | Missing import in `ToolRegistry.discover_and_register()` | Add import to `base_tool.py` |
| `Pipeline config not found` | YAML file missing from `pipeline_configs/` | Check filename matches `--pipeline` arg |
| `NSE = -2.9` after benchmark | Model severely underestimates flow (input data issue) | Review precipitation, CN2, soil Ksat in data |
| NSGA-II takes >5 hours | Large population + many generations | Reduce `generations` and `population` in pipeline YAML |
| Semi-auto gate hangs | Running in non-interactive environment | Use `--mode auto` or redirect stdin |

## References

- SEIMS GitHub: https://github.com/lreis2415/SEIMS
- Harness Agents: https://developer.harness.io/docs/platform/harness-ai/harness-agents/
- NSGA-II (Deb et al., 2002): https://doi.org/10.1109/4235.996017
