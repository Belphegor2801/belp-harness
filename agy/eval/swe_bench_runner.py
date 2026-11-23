#!/usr/bin/env python3
"""
swe_bench_runner.py - Backward Compatibility Proxy for SWE-bench Runner
Forwards all operations to the dedicated subsystem: agy.slowtest.swe_runner.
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

from agy.slowtest.swe_runner import (
    load_swe_bench_full,
    sanitize_instance_id_for_docker,
    check_docker_image_available,
    analyze_patch_diff,
    run_swe_bench_full_audit,
    run_docker_container_test,
    format_swe_bench_telegram_report,
    main,
    SWE_BENCH_FULL_PATH
)

if __name__ == "__main__":
    main()
