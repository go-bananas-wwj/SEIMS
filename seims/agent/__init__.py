# coding:utf-8
"""SEIMS Calibration Agent — AI-powered autonomous calibration workflow for SEIMS.

Inspired by Harness AI Agent architecture:
- Pipeline-native execution (Python-native pipeline orchestrator)
- Context-aware intelligence (knowledge base of basin profiles & calibration experiences)
- Tools layer (reusable, composable tools for preprocess, run, evaluate, calibrate)
- Governance (parameter range validation, NSE threshold checks, human-in-the-loop gates)

Usage:
    python -m seims.agent run <data_dir> --pipeline benchmark_only --mode semi
"""
from __future__ import absolute_import, unicode_literals

__version__ = "0.1.0"
__author__ = "SEIMS Team"
