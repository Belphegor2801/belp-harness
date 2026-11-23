#!/usr/bin/env python3
"""
slowtest/run.py - Root Entrypoint for Belp Harness Slowtest Subsystem
Provides convenient root execution:
  python slowtest/run.py --run-once --notify-telegram
  python slowtest/run.py --self-test
Delegates directly to agy.slowtest.orchestrator.
"""

import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SLOWTEST_MODULE_DIR = os.path.join(REPO_ROOT, "agy", "slowtest")

if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)
if SLOWTEST_MODULE_DIR not in sys.path:
    sys.path.insert(0, SLOWTEST_MODULE_DIR)

from agy.slowtest.orchestrator import main

if __name__ == "__main__":
    main()
