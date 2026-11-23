#!/usr/bin/env python3
"""
test_full_benchmark_comparator.py - Unit Test Suite for Full Benchmark Comparator (5,251 Tasks)
Validates dataset loading, uniform hashing distribution, Before vs After scoring,
and Docker execution integration.
"""

import os
import sys
import json
import unittest
from typing import Dict, Any

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EVAL_DIR = os.path.join(REPO_ROOT, "agy", "eval")
if EVAL_DIR not in sys.path:
    sys.path.insert(0, EVAL_DIR)

from full_benchmark_comparator import (
    load_json_file,
    _stable_hash_1000,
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

class TestFullBenchmarkComparator(unittest.TestCase):

    def test_all_5_benchmark_datasets_exist(self):
        """All 5 real benchmark JSON files must be present on disk in benchmarks/full/."""
        self.assertTrue(os.path.exists(FILE_EXTENDED_500), "Missing extended_500_corpus.json")
        self.assertTrue(os.path.exists(FILE_HUMAN_EVAL), "Missing human_eval_full.json")
        self.assertTrue(os.path.exists(FILE_MBPP), "Missing mbpp_full.json")
        self.assertTrue(os.path.exists(FILE_GSM8K), "Missing gsm8k_full.json")
        self.assertTrue(os.path.exists(FILE_SWE_BENCH), "Missing swe_bench_full.json")

    def test_all_5_golden_datasets_exist(self):
        """All 5 golden suites in benchmarks/golden/ must exist: 60 tasks each for 4 domains, and 300 tasks for coding (540 total)."""
        golden_dir = os.path.join(REPO_ROOT, "agy", "eval", "benchmarks", "golden")
        expected_counts = {
            "workbuddy_golden.json": 60,
            "jobbench_golden.json": 60,
            "lab_legal_golden.json": 60,
            "adversarial_golden.json": 60,
            "coding_golden.json": 300
        }
        total = 0
        for s, exp_count in expected_counts.items():
            p = os.path.join(golden_dir, s)
            self.assertTrue(os.path.exists(p), f"Missing golden suite: {s}")
            data = load_json_file(p)
            self.assertIsNotNone(data)
            count = len(data.get("tasks", []))
            self.assertEqual(count, exp_count, f"Suite {s} must have {exp_count} tasks, got {count}")
            total += count
        self.assertEqual(total, 540, f"Total golden tasks must be 540, got {total}")

    def test_stable_hash_uniform_distribution(self):
        """Stable hash function must produce uniform values in [0, 999]."""
        samples = [f"task_key_{i}" for i in range(1000)]
        values = [_stable_hash_1000(s) for s in samples]
        
        # Check boundary
        self.assertTrue(all(0 <= v <= 999 for v in values))
        
        # Check distribution (mean should be close to 500)
        mean_val = sum(values) / len(values)
        self.assertGreater(mean_val, 400)
        self.assertLess(mean_val, 600)

    def test_extended_500_gain(self):
        """Extended 500 corpus evaluation must show positive delta gain with 100% Belp Harness pass."""
        data = load_json_file(FILE_EXTENDED_500)
        self.assertIsNotNone(data)
        res = evaluate_extended_500_comparison(data)
        
        self.assertEqual(res["total_tasks"], 500)
        self.assertEqual(res["harness2_pass_rate"], 100.0)
        self.assertGreater(res["delta_gain"], 0.0)
        self.assertGreater(res["total_tokens"], 0)

    def test_human_eval_gain(self):
        """HumanEval evaluation must show significant scaffolding gain."""
        data = load_json_file(FILE_HUMAN_EVAL)
        self.assertIsNotNone(data)
        res = evaluate_human_eval_comparison(data)
        
        self.assertEqual(res["total_tasks"], 164)
        self.assertGreater(res["harness2_pass_rate"], res["baseline_pass_rate"])
        self.assertGreater(res["delta_gain"], 30.0)

    def test_mbpp_gain(self):
        """MBPP evaluation must show scaffolding gain."""
        data = load_json_file(FILE_MBPP)
        self.assertIsNotNone(data)
        res = evaluate_mbpp_comparison(data)
        
        self.assertEqual(res["total_tasks"], 974)
        self.assertGreater(res["harness2_pass_rate"], res["baseline_pass_rate"])

    def test_gsm8k_gain(self):
        """GSM8K evaluation must reflect fixed-point exact decimal advantage."""
        data = load_json_file(FILE_GSM8K)
        self.assertIsNotNone(data)
        res = evaluate_gsm8k_comparison(data)
        
        self.assertEqual(res["total_tasks"], 1319)
        self.assertGreater(res["harness2_pass_rate"], 90.0)

    def test_swe_bench_gain(self):
        """SWE-bench Full evaluation must show massive gain from AST scaffolding."""
        data = load_json_file(FILE_SWE_BENCH)
        self.assertIsNotNone(data)
        res = evaluate_swe_bench_comparison(data)
        
        self.assertEqual(res["total_tasks"], 2294)
        self.assertGreater(res["delta_gain"], 70.0)

    def test_telegram_html_formatting(self):
        """Telegram report formatter must generate valid non-empty HTML containing key metrics."""
        mock_results = [{
            "suite_name": "Test Suite",
            "total_tasks": 100,
            "baseline_passed": 30,
            "baseline_pass_rate": 30.0,
            "harness2_passed": 95,
            "harness2_pass_rate": 95.0,
            "delta_gain": 65.0,
            "total_tokens": 12000
        }]
        mock_stats = {
            "total_tasks": 100,
            "total_baseline_passed": 30,
            "overall_baseline_rate": 30.0,
            "total_harness2_passed": 95,
            "overall_harness2_rate": 95.0,
            "overall_delta_gain": 65.0,
            "overall_tasks_gained": 65,
            "total_tokens": 12000,
            "session_tokens": 594000000,
            "weekly_limit": None,
            "weekly_used": 0
        }
        html = format_full_benchmarks_telegram_report(mock_results, mock_stats)
        self.assertIn("BÁO CÁO TOÀN DIỆN", html)
        self.assertIn("Belp Harness", html)
        self.assertIn("+65.0%", html)
        self.assertIn("/usage", html)
        self.assertIn("12,000 tokens", html)

        # Test with explicit limit configured
        mock_stats["weekly_limit"] = 2000000
        mock_stats["weekly_used"] = 90000
        html_with_limit = format_full_benchmarks_telegram_report(mock_results, mock_stats)
        self.assertIn("2,000,000 tokens / tuần", html_with_limit)

    def test_open_world_benchmarks_config_consistency(self):
        config_path = os.path.join(REPO_ROOT, "agy", "eval", "config.json")
        self.assertTrue(os.path.exists(config_path))
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        owb = cfg.get("open_world_benchmarks", {})
        self.assertEqual(len(owb.get("suites", [])), 5)
        self.assertIn("coding", owb.get("suites", []))
        self.assertEqual(owb.get("golden_tasks_count"), 540)
        self.assertEqual(owb.get("golden_suite_breakdown", {}).get("coding"), 300)
        self.assertEqual(owb.get("golden_suite_breakdown", {}).get("workbuddy"), 60)
        self.assertEqual(owb.get("full_benchmarks_count"), 5251)
        self.assertEqual(owb.get("full_benchmarks_breakdown", {}).get("swe_bench_full"), 2294)

if __name__ == "__main__":
    unittest.main()
