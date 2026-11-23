#!/usr/bin/env python3
"""
full_benchmark_comparator.py - Backward Compatibility Proxy for Full Benchmark Comparator
Forwards all operations to the dedicated subsystem: agy.slowtest.comparator.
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

from agy.slowtest.comparator import (
    load_json_file,
    _stable_hash_1000,
    evaluate_extended_500_comparison,
    evaluate_human_eval_comparison,
    evaluate_mbpp_comparison,
    evaluate_gsm8k_comparison,
    evaluate_swe_bench_comparison,
    run_swe_bench_docker_test,
    format_full_benchmarks_telegram_report,
    run_all_benchmarks_comparison,
    main,
    FILE_EXTENDED_500,
    FILE_HUMAN_EVAL,
    FILE_MBPP,
    FILE_GSM8K,
    FILE_SWE_BENCH,
    BENCHMARKS_FULL_DIR,
    BENCHMARKS_GOLDEN_DIR
)

if __name__ == "__main__":
    main()
