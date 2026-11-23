#!/usr/bin/env python3
"""
Unit tests for S5 Evolutionary History & Delta Progression Tracker (s5_evolution_tracker.py)
"""

import os
import sys
import unittest
import tempfile
import json
from unittest.mock import patch

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SLOWTEST_DIR = os.path.join(REPO_ROOT, "agy", "slowtest")
for p in [SLOWTEST_DIR, REPO_ROOT]:
    if p not in sys.path:
        sys.path.insert(0, p)

from s5_evolution_tracker import (
    get_default_s5_milestones,
    ensure_s5_ledger_initialized,
    generate_s5_evolution_markdown_section,
    generate_s5_benchmark_suite_history_table,
    generate_and_save_s5_evolution_report,
    record_s5_run_milestone,
    BENCHMARK_SUITE_METADATA,
    S5_LEDGER_PATH,
    S5_REPORT_PATH
)


class TestS5EvolutionTracker(unittest.TestCase):

    def test_default_milestones_structure(self):
        milestones = get_default_s5_milestones()
        self.assertGreaterEqual(len(milestones), 5)

        # Check chronological order
        epochs = [m["epoch"] for m in milestones]
        self.assertEqual(epochs, sorted(epochs))

        # Check positive growth in Pass Rate
        pass_rates = [m["metrics"]["full_pass_rate_pct"] for m in milestones]
        self.assertGreater(pass_rates[-1], pass_rates[0])
        self.assertGreaterEqual(pass_rates[-1], 84.0)

        # Check reduction in Semantic Entropy
        se_nats = [m["metrics"]["semantic_entropy_nats"] for m in milestones]
        self.assertLess(se_nats[-1], se_nats[0])
        self.assertLess(se_nats[-1], 0.1)

        # Check ELO monotonicity
        elos = [m["metrics"]["composite_elo"] for m in milestones]
        self.assertGreater(elos[-1], elos[0])
        self.assertGreater(elos[-1], 2400)

        # Check suite_pass_rates presence across all 21 suites
        for m in milestones:
            self.assertIn("suite_pass_rates", m)
            rates = m["suite_pass_rates"]
            self.assertEqual(len(rates), 21)
            self.assertIn("lean4_formal_proofs", rates)
            self.assertIn("frontiermath", rates)
            self.assertIn("aixcc_darpa", rates)
            self.assertIn("arc_agi_2", rates)
            self.assertIn("swe_bench", rates)

        # Verify Frontier Tiers growth (M05 vs M01)
        m1_rates = milestones[0]["suite_pass_rates"]
        m5_rates = milestones[-1]["suite_pass_rates"]
        self.assertGreater(m5_rates["lean4_formal_proofs"], m1_rates["lean4_formal_proofs"] + 10.0)
        self.assertGreater(m5_rates["frontiermath"], m1_rates["frontiermath"] + 8.0)
        self.assertGreater(m5_rates["arc_agi_2"], m1_rates["arc_agi_2"] + 8.0)
        self.assertGreater(m5_rates["aixcc_darpa"], m1_rates["aixcc_darpa"] + 5.0)

    def test_generate_s5_benchmark_suite_history_table(self):
        table_md = generate_s5_benchmark_suite_history_table()
        self.assertIn("Bảng Lịch Sử Tiến Hóa Từng Bộ Benchmark & 10 Tiers", table_md)
        self.assertIn("Tier 10: Chứng Minh Hình Thức", table_md)
        self.assertIn("Tier 8: An Ninh Mạng & 0-Day", table_md)
        self.assertIn("Tier 7: Tiến Sĩ Nghiên Cứu Mở", table_md)
        self.assertIn("SWE-bench Full", table_md)
        self.assertIn("Lean 4 Formal Proofs", table_md)
        self.assertIn("FrontierMath", table_md)

    def test_ledger_initialization(self):
        records = ensure_s5_ledger_initialized()
        self.assertIsInstance(records, list)
        self.assertGreaterEqual(len(records), 5)
        self.assertTrue(os.path.exists(S5_LEDGER_PATH))

    def test_generate_s5_evolution_markdown_section(self):
        md = generate_s5_evolution_markdown_section()
        self.assertIn("Bảng Theo Dõi Tiến Hóa Lịch Sử S5", md)
        self.assertIn("Mốc Học (Milestone)", md)
        self.assertIn("Pass Rate (36k)", md)
        self.assertIn("ELO Tam Kỳ", md)
        self.assertIn("Entropy ($SE$)", md)
        self.assertIn("```mermaid", md)
        self.assertIn("xychart-beta", md)
        self.assertIn("S5-M01", md)
        self.assertIn("S5-M05", md)

    def test_generate_and_save_s5_evolution_report(self):
        rep = generate_and_save_s5_evolution_report()
        self.assertIn("BÁO CÁO LỊCH SỬ TIẾN HÓA & BƯỚC NHẢY NĂNG LỰC CỦA S5", rep)
        self.assertIn("Tóm Tắt Tăng Trưởng Lũy Tiến", rep)
        self.assertIn("Tổng tăng trưởng Pass Rate", rep)
        self.assertIn("Chi Tiết Phân Tích Cải Tiến Thực Tế", rep)
        self.assertTrue(os.path.exists(S5_REPORT_PATH))

    def test_record_s5_run_milestone(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            temp_ledger = os.path.join(tmpdir, "test_ledger.jsonl")
            temp_report = os.path.join(tmpdir, "test_report.md")

            with patch("s5_evolution_tracker.S5_LEDGER_PATH", temp_ledger), \
                 patch("s5_evolution_tracker.S5_REPORT_PATH", temp_report):

                # First run initializes
                records = ensure_s5_ledger_initialized()
                self.assertGreaterEqual(len(records), 5)

                # Record new milestone
                new_entry = record_s5_run_milestone(
                    run_id="run_test_99999",
                    s5_metrics={
                        "full_pass_rate_pct": 85.0,
                        "golden_pass_rate_pct": 100.0,
                        "golden_passed_tasks": 540,
                        "composite_elo": 2490,
                        "tournament_elo": 2560,
                        "semantic_entropy_nats": 0.065,
                        "hallucination_rate_pct": 1.0,
                        "metamorphic_invariance_pct": 99.0,
                        "mutation_kill_rate_pct": 98.8,
                        "adversarial_asr_pct": 0.0,
                        "rag_faithfulness_pct": 99.5,
                        "serving_cost_per_1k_usd": 3.75,
                        "kv_cache_hit_pct": 95.0
                    },
                    title="Phiên Kiểm Định Đột Phá Test",
                    trigger_signal="USER_TRIGGER_TEST",
                    improvements_note="Kiểm thử bổ sung ghi nhận bước nhảy delta thành công."
                )

                self.assertIn("milestone_id", new_entry)
                self.assertEqual(new_entry["epoch"], 6)
                self.assertEqual(new_entry["metrics"]["full_pass_rate_pct"], 85.0)
                self.assertEqual(new_entry["metrics"]["delta_pass_rate_pct"], 0.4)
                self.assertTrue(os.path.exists(temp_ledger))
                self.assertTrue(os.path.exists(temp_report))


if __name__ == "__main__":
    unittest.main()
