# coding:utf-8
"""PlanningManager — file-based working memory for SEIMS Agent.

Implements the Planning-with-Files pattern:
  - task_plan.md   → phases, progress, decisions
  - findings.md    → research discoveries
  - progress.md    → execution logs, errors

All files live in the project root (where the Agent is invoked).
"""
from __future__ import absolute_import, unicode_literals

import os
import re
from datetime import datetime
from typing import Any, Dict, List, Optional


class PlanningManager(object):
    """Read/write planning files in the project workspace."""

    def __init__(self, project_root: str = "/workspace/SEIMS"):
        self.project_root = project_root
        self.task_plan_path = os.path.join(project_root, "task_plan.md")
        self.findings_path = os.path.join(project_root, "findings.md")
        self.progress_path = os.path.join(project_root, "progress.md")

    # ------------------------------------------------------------------
    # task_plan.md helpers
    # ------------------------------------------------------------------
    def read_plan(self) -> str:
        return self._read(self.task_plan_path)

    def mark_phase_done(self, phase_name: str):
        """Mark a phase checkbox as done in task_plan.md."""
        content = self.read_plan()
        pattern = r"(- \[ \]) (.*" + re.escape(phase_name) + r".*)"
        replacement = r"- [x] \2"
        new_content = re.sub(pattern, replacement, content, count=1, flags=re.IGNORECASE)
        if new_content != content:
            self._write(self.task_plan_path, new_content)
            print("[Planning] Marked '%s' as done in task_plan.md" % phase_name)

    def update_current_status(self, status_line: str):
        """Update the 'Current Status' block in task_plan.md."""
        content = self.read_plan()
        pattern = r"(## Current Status\n).*?(\n## |\Z)"
        replacement = r"\1\n- **%s**\n\2" % status_line
        new_content = re.sub(pattern, replacement, content, count=1, flags=re.DOTALL)
        self._write(self.task_plan_path, new_content)

    # ------------------------------------------------------------------
    # findings.md helpers
    # ------------------------------------------------------------------
    def add_finding(self, title: str, detail: str, status: str = "🟡"):
        """Append a new finding to findings.md."""
        finding_id = "Finding-%03d" % (self._count_findings() + 1)
        timestamp = datetime.now().strftime("%Y-%m-%d")
        block = (
            "\n## %s: %s\n"
            "- **Date**: %s\n"
            "- **Detail**: %s\n"
            "- **Status**: %s\n"
        ) % (finding_id, title, timestamp, detail, status)
        self._append(self.findings_path, block)
        print("[Planning] Logged %s to findings.md" % finding_id)

    def _count_findings(self) -> int:
        content = self._read(self.findings_path)
        return len(re.findall(r"## Finding-", content))

    # ------------------------------------------------------------------
    # progress.md helpers
    # ------------------------------------------------------------------
    def log_progress(self, action: str, detail: str = ""):
        """Append a progress entry to progress.md."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        block = "\n### %s — %s\n%s\n" % (timestamp, action, detail)
        self._append(self.progress_path, block)

    # ------------------------------------------------------------------
    # I/O primitives
    # ------------------------------------------------------------------
    @staticmethod
    def _read(path: str) -> str:
        if not os.path.exists(path):
            return ""
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def _write(path: str, content: str):
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    @staticmethod
    def _append(path: str, content: str):
        with open(path, "a", encoding="utf-8") as f:
            f.write(content)
