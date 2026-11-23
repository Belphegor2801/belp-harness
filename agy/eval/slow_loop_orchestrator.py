#!/usr/bin/env python3
"""
slow_loop_orchestrator.py - Backward Compatibility Proxy for Belp Harness Slow-Loop
Forwards all operations to the dedicated subsystem: agy.slowtest.orchestrator.
Maintains 100% backward compatibility for all existing scripts and test suites.
"""

import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SLOWTEST_DIR = os.path.join(REPO_ROOT, "agy", "slowtest")
if SLOWTEST_DIR not in sys.path:
    sys.path.insert(0, SLOWTEST_DIR)
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from agy.slowtest.orchestrator import (
    load_config,
    estimate_tokens,
    get_gemini_pro_weekly_limit,
    record_slow_loop_run,
    calculate_weekly_token_metrics,
    run_open_world_audit,
    run_full_benchmarks_audit,
    audit_historical_corrections,
    format_slow_loop_telegram_report,
    run_slow_loop_cycle,
    run_daemon_loop,
    main
)

if __name__ == "__main__":
    main()
