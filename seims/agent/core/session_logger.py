# coding:utf-8
"""SessionLogger — persist conversation turns to disk.

Prevents context loss by writing each turn to a Markdown log file.
"""
from __future__ import absolute_import, unicode_literals

import os
from datetime import datetime


class SessionLogger(object):
    """Log conversation turns to .kimi/session_logs/."""

    def __init__(self, project_root: str = "/workspace/SEIMS"):
        self.log_dir = os.path.join(project_root, ".kimi", "session_logs")
        os.makedirs(self.log_dir, exist_ok=True)
        self._today_file = os.path.join(
            self.log_dir, "session_log_%s.md" % datetime.now().strftime("%Y%m%d"))
        self._turn = 0

    def log_turn(self, user_text: str, assistant_text: str, tools_summary: str = ""):
        """Append a single conversation turn to today's log."""
        self._turn += 1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = [
            "\n## Turn %d [%s]\n" % (self._turn, timestamp),
            "**User**: %s\n" % user_text[:2000],
            "**Assistant**: %s\n" % assistant_text[:4000],
        ]
        if tools_summary:
            lines.append("**Tools**: %s\n" % tools_summary[:2000])
        with open(self._today_file, "a", encoding="utf-8") as f:
            f.write("\n".join(lines))

    def log_system_event(self, event: str, detail: str = ""):
        """Log non-conversation events (e.g., plan approved, task killed)."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self._today_file, "a", encoding="utf-8") as f:
            f.write("\n## System Event [%s]\n**%s**: %s\n" % (timestamp, event, detail))
