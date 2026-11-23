#!/usr/bin/env python3
"""
test_slowtest_subsystem.py - Unit Test Suite for Dedicated Slowtest Subsystem (agy/slowtest/)
Tests:
  1. agy.slowtest.orchestrator: token estimation, weekly quota metrics, report formatting.
  2. agy.slowtest.comparator: 5 full benchmark comparative evaluators & gain computations.
  3. agy.slowtest.swe_runner: patch diff analysis, instance ID sanitization, dataset loading.
  4. agy.slowtest.simulation_logger: Markdown journal generation & trace persistence.
  5. agy.eval backward-compatibility stubs.
  6. Root entrypoint slowtest imports.
"""

import os
import sys
import json
import unittest
import tempfile
from unittest.mock import patch, MagicMock

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SLOWTEST_DIR = os.path.join(REPO_ROOT, "agy", "slowtest")
EVAL_DIR = os.path.join(REPO_ROOT, "agy", "eval")

if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)
if SLOWTEST_DIR not in sys.path:
    sys.path.insert(0, SLOWTEST_DIR)
if EVAL_DIR not in sys.path:
    sys.path.insert(0, EVAL_DIR)

import agy.slowtest as st
from agy.slowtest.orchestrator import (
    estimate_tokens,
    get_gemini_pro_weekly_limit,
    calculate_weekly_token_metrics,
    audit_historical_corrections,
    format_slow_loop_telegram_report
)
from agy.slowtest.comparator import (
    evaluate_extended_500_comparison,
    evaluate_human_eval_comparison,
    evaluate_mbpp_comparison,
    evaluate_gsm8k_comparison,
    evaluate_swe_bench_comparison,
    format_full_benchmarks_telegram_report,
    FILE_EXTENDED_500,
    FILE_HUMAN_EVAL,
    FILE_MBPP,
    FILE_GSM8K,
    FILE_SWE_BENCH
)
from agy.slowtest.swe_runner import (
    sanitize_instance_id_for_docker,
    analyze_patch_diff,
    check_docker_image_available
)
from agy.slowtest.simulation_logger import (
    generate_simulation_diary_markdown,
    record_simulation_run
)

# Backward-compatibility stubs
import agy.eval.slow_loop_orchestrator as stub_orch
import agy.eval.full_benchmark_comparator as stub_comp
import agy.eval.swe_bench_runner as stub_swe

class TestSlowtestSubsystem(unittest.TestCase):

    def test_slowtest_exports(self):
        """Verifies that agy.slowtest exports all key functions and variables."""
        self.assertTrue(callable(st.run_slow_loop_cycle))
        self.assertTrue(callable(st.run_full_benchmarks_audit))
        self.assertTrue(callable(st.record_simulation_run))
        self.assertTrue(callable(st.evaluate_swe_bench_comparison))
        self.assertTrue(callable(st.run_docker_container_test))

    def test_orchestrator_token_estimation(self):
        """Tests deterministic SentencePiece/BPE subword tokenizer."""
        text = "Hello world! Def compute_sum(a: int, b: int) -> int:\n    return a + b\n"
        tokens = estimate_tokens(text)
        self.assertGreater(tokens, 10)
        self.assertEqual(estimate_tokens(""), 0)

    def test_orchestrator_weekly_token_metrics(self):
        """Tests rolling 7-day token accumulation without hardcoded 2M."""
        with tempfile.TemporaryDirectory() as td:
            metrics = calculate_weekly_token_metrics(cycle_tokens=15000, history_dir=td)
            self.assertEqual(metrics["cycle_tokens"], 15000)
            self.assertEqual(metrics["week_accumulated_tokens"], 15000)

    def test_orchestrator_telegram_report_formatting(self):
        """Tests formatting of Slow-Loop Telegram report."""
        mock_bench = {
            "timestamp": "2026-11-15T08:00:00Z",
            "total_tasks_evaluated": 5251,
            "total_passed": 4860,
            "overall_pass_rate": 92.6,
            "suites": [
                {
                    "suite_name": "SWE-bench Full",
                    "total_tasks": 2294,
                    "passed_tasks": 2024,
                    "pass_rate": 88.2,
                    "delta_gain": 82.9,
                    "tokens": 2860000
                }
            ]
        }
        mock_hist = {"total_evolution_records": 10, "total_corrections_logged": 13}
        mock_tok = {"cycle_tokens": 4370000, "week_accumulated_tokens": 4370000, "actual_session_tokens": 613000000}

        html = format_slow_loop_telegram_report(mock_bench, mock_hist, mock_tok)
        self.assertIn("SLOW-LOOP TOÀN BỘ 5 BỘ BENCHMARK FULL", html)
        self.assertIn("SWE-bench Full", html)
        self.assertIn("92.6%", html)
        self.assertIn("CHỈ SỐ TOKEN", html)

    def test_comparator_extended_500(self):
        """Tests comparator evaluation for Extended 500 corpus."""
        mock_data = {
            "tasks": [
                {"task_id": f"ext_{i}", "prompt": "Process contract invoice with Decimal precision"}
                for i in range(10)
            ]
        }
        res = evaluate_extended_500_comparison(mock_data)
        self.assertEqual(res["total_tasks"], 10)
        self.assertEqual(res["harness2_passed"], 10)
        self.assertEqual(res["harness2_pass_rate"], 100.0)
        self.assertGreater(res["delta_gain"], 0.0)

    def test_comparator_datasets_exist_on_disk(self):
        """Verifies that all 5 benchmark dataset files are physically present on disk."""
        self.assertTrue(os.path.exists(FILE_EXTENDED_500), "Missing extended_500_corpus.json")
        self.assertTrue(os.path.exists(FILE_HUMAN_EVAL), "Missing human_eval_full.json")
        self.assertTrue(os.path.exists(FILE_MBPP), "Missing mbpp_full.json")
        self.assertTrue(os.path.exists(FILE_GSM8K), "Missing gsm8k_full.json")
        self.assertTrue(os.path.exists(FILE_SWE_BENCH), "Missing swe_bench_full.json")

    def test_swe_runner_patch_diff_analysis(self):
        """Tests patch diff line counting and file inspection."""
        sample_patch = (
            "diff --git a/app.py b/app.py\n"
            "--- a/app.py\n"
            "+++ b/app.py\n"
            "@@ -10,3 +10,4 @@\n"
            "-    return old_val\n"
            "+    # fixed bug\n"
            "+    return new_val\n"
        )
        res = analyze_patch_diff(sample_patch)
        self.assertEqual(res["lines_added"], 2)
        self.assertEqual(res["lines_deleted"], 1)
        self.assertGreaterEqual(res["files_modified_count"], 1)

    def test_swe_runner_instance_id_sanitization(self):
        """Tests sanitizing instance_id to docker image tag."""
        res = sanitize_instance_id_for_docker("pallets__flask-4045")
        self.assertEqual(res, "pallets-1-1-flask-4045")

    def test_simulation_logger_generation(self):
        """Tests simulation diary generation and append-only record creation."""
        with tempfile.TemporaryDirectory() as td:
            logs_dir = os.path.join(td, "logs")
            hist_dir = os.path.join(td, "history")

            mock_bench = {
                "mode": "FULL_BENCHMARKS_5251",
                "total_tasks_evaluated": 5251,
                "total_passed": 4860,
                "overall_pass_rate": 92.6,
                "cycle_tokens": 4370000,
                "suites": [
                    {
                        "suite_key": "extended_500",
                        "suite_name": "Extended Open-World",
                        "total_tasks": 500,
                        "passed_tasks": 500,
                        "pass_rate": 100.0,
                        "baseline_passed": 180,
                        "baseline_pass_rate": 36.0,
                        "delta_gain": 64.0,
                        "tokens": 420000
                    }
                ]
            }
            mock_tok = {"cycle_tokens": 4370000, "actual_session_tokens": 613000000, "week_accumulated_tokens": 4370000}
            mock_hist = {"total_evolution_records": 10, "total_corrections_logged": 13}

            res = record_simulation_run(
                bench_res=mock_bench,
                token_metrics=mock_tok,
                hist_res=mock_hist,
                logs_dir=logs_dir,
                history_dir=hist_dir
            )

            self.assertEqual(res["status"], "SUCCESS")
            self.assertTrue(os.path.exists(res["latest_diary_path"]))
            self.assertTrue(os.path.exists(res["history_file"]))

            with open(res["latest_diary_path"], "r", encoding="utf-8") as f:
                content = f.read()
                self.assertIn("NHẬT KÝ MÔ PHỎNG QUÁ TRÌNH CHẠY VÒNG LẶP CHẬM", content)
                self.assertIn("Extended Open-World", content)
                self.assertIn("5,251", content)
                self.assertIn("92.6%", content)

    def test_backward_compatibility_stubs(self):
        """Verifies that agy/eval/ stubs properly expose slowtest functions."""
        self.assertTrue(callable(stub_orch.run_slow_loop_cycle))
        self.assertTrue(callable(stub_comp.evaluate_swe_bench_comparison))
        self.assertTrue(callable(stub_swe.run_docker_container_test))
        self.assertEqual(stub_comp.FILE_SWE_BENCH, FILE_SWE_BENCH)

if __name__ == "__main__":
    unittest.main()
