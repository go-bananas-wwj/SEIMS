# coding:utf-8
"""Allow `python -m seims.agent` to invoke the CLI."""
from __future__ import absolute_import, unicode_literals

import sys
from agent.cli import main

if __name__ == "__main__":
    sys.exit(main())
