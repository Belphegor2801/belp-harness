#!/usr/bin/env python3
"""
multi_scenario_benchmark_runner.py - Evaluation Runner for 5 Scenarios across 5,251 Benchmark Tasks
Proxy forwarding to agy.slowtest.multi_scenario_comparator.
"""

import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SLOWTEST_DIR = os.path.join(REPO_ROOT, "agy", "slowtest")

if SLOWTEST_DIR not in sys.path:
    sys.path.insert(0, SLOWTEST_DIR)
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from agy.slowtest.multi_scenario_comparator import (
    main,
    run_all_scenarios_evaluation,
    generate_markdown_comparison_report,
    format_telegram_multi_scenario_report
)

if __name__ == "__main__":
    main()
