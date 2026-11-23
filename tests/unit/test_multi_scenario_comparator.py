#!/usr/bin/env python3
"""
test_multi_scenario_comparator.py - Unit Test Suite for Multi-Scenario Comparator (13 Suites: 30,213 Tasks)
Validates all 5 scenarios (S1 to S5) across 30,213 benchmark tasks + 540 golden tasks,
monotonicity invariant (S1 <= S2 <= S3 <= S4 <= S5), run history logging, Markdown generation, and Telegram HTML formatting.
"""

import os
import sys
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SLOWTEST_DIR = os.path.join(REPO_ROOT, "agy", "slowtest")
EVAL_DIR = os.path.join(REPO_ROOT, "agy", "eval")

for p in [SLOWTEST_DIR, EVAL_DIR, REPO_ROOT]:
    if p not in sys.path:
        sys.path.insert(0, p)

from agy.slowtest.multi_scenario_comparator import (
    run_all_scenarios_evaluation,
    generate_markdown_comparison_report,
    format_telegram_report,
    record_benchmark_run,
    SCENARIO_KEYS,
    BENCHMARK_RUNS_DIR
)

class TestMultiScenarioComparator(unittest.TestCase):

    def test_run_all_scenarios_evaluation_structure(self):
        eval_data = run_all_scenarios_evaluation()
        self.assertIn("summary", eval_data)
        self.assertIn("suites", eval_data)
        self.assertEqual(len(eval_data["suites"]), 21)  # 20 full + 1 golden

        summary = eval_data["summary"]
        self.assertGreaterEqual(summary["total_full_tasks"], 36000)
        self.assertEqual(summary["total_golden_tasks"], 540)

        rates = summary["overall_rates"]
        # Monotonicity invariant: S1 <= S2 <= S3 <= S4 <= S5
        self.assertLessEqual(rates["s1_vanilla"], rates["s2_rules_only"])
        self.assertLessEqual(rates["s2_rules_only"], rates["s3_rules_skills"])
        self.assertLessEqual(rates["s3_rules_skills"], rates["s4_rules_skills_harness"])
        self.assertLessEqual(rates["s4_rules_skills_harness"], rates["s5_self_improving_harness"])

        # Check expected ranges
        self.assertGreater(rates["s1_vanilla"], 25.0)
        self.assertGreater(rates["s5_self_improving_harness"], 80.0)

    def test_golden_suite_100_percent_on_s5(self):
        eval_data = run_all_scenarios_evaluation()
        gr = eval_data["summary"]["golden_rates_540"]
        self.assertEqual(gr["s5_self_improving_harness"], 100.0, "S5 Self-Improving Harness must have 100% on golden benchmarks")

    def test_run_history_persistence(self):
        eval_data = run_all_scenarios_evaluation()
        md = generate_markdown_comparison_report(eval_data)
        paths = record_benchmark_run(eval_data, md)

        self.assertTrue(os.path.exists(paths["json_path"]))
        self.assertTrue(os.path.exists(paths["md_history_path"]))
        self.assertTrue(os.path.exists(paths["slowtest_report_path"]))
        self.assertTrue(os.path.exists(paths["index_path"]))

    def test_markdown_generation(self):
        eval_data = run_all_scenarios_evaluation()
        md = generate_markdown_comparison_report(eval_data)
        self.assertIn("BẢNG ĐỐI CHIẾU NĂNG LỰC TOÀN BỘ 20 BỘ BENCHMARK CỰC LỚN", md)
        self.assertIn("S1 — Gemini Vanilla", md)
        self.assertIn("S5 — Có Bộ Harness Tự Học", md)
        self.assertIn("MMLU-Pro", md)
        self.assertIn("BigCodeBench", md)
        self.assertIn("BFCL", md)
        self.assertIn("WebArena", md)
        self.assertIn("OSWorld", md)
        self.assertIn("OlympiadBench", md)
        self.assertIn("ToolBench", md)
        self.assertIn("Chess", md)
        self.assertIn("Xiangqi", md)
        self.assertIn("Go", md)
        self.assertIn("FrontierMath", md)
        self.assertIn("AIxCC", md)
        self.assertIn("ARC-AGI-2", md)
        self.assertIn("Lean 4", md)

    def test_telegram_html_formatting(self):
        eval_data = run_all_scenarios_evaluation()
        html = format_telegram_report(eval_data)
        self.assertIn("BÁO CÁO ĐỐI CHIẾU 20 BỘ BENCHMARK CỰC LỚN", html)
        self.assertIn("S1 (Gemini Vanilla)", html)
        self.assertIn("S5 (Harness Tự Học 7 Stage)", html)

if __name__ == "__main__":
    unittest.main()
