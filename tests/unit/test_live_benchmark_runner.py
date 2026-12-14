import json
import os
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

SLOWTEST_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "agy", "slowtest"))
if SLOWTEST_DIR not in sys.path:
    sys.path.insert(0, SLOWTEST_DIR)

import live_benchmark_runner as lbr


class TestLiveBenchmarkRunner(unittest.TestCase):
    def test_is_infra_err_detection(self):
        self.assertTrue(lbr._is_infra_err({"infra_error": True, "reason": "ok"}))
        self.assertTrue(lbr._is_infra_err({"reason": "Model call failed: Timeout after 180s"}))
        self.assertTrue(lbr._is_infra_err({"reason": "CLI Error: Individual quota reached"}))
        self.assertFalse(lbr._is_infra_err({"infra_error": False, "passed": False, "reason": "Assertion failed"}))

    def test_load_s1_baseline_stats_excludes_infra_errors_and_marks_degraded(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as fp:
            rows = [
                {"task_id": "t1", "suite": "bigcodebench", "passed": True, "total_tokens": 100},
                {"task_id": "t2", "suite": "bigcodebench", "passed": False, "total_tokens": 100},
                {"task_id": "t3", "suite": "bigcodebench", "passed": False, "infra_error": True, "reason": "Timeout after 180s", "total_tokens": 0},
            ]
            for r in rows:
                fp.write(json.dumps(r) + "\n")
            tmp_path = fp.name
        try:
            stats = lbr.load_s1_baseline_stats(tmp_path)
            bcb = stats["bigcodebench"]
            self.assertEqual(bcb["passed"], 1)
            self.assertEqual(bcb["total"], 2)
            self.assertEqual(bcb["infra_errors"], 1)
            self.assertTrue(bcb["degraded"])
            self.assertEqual(bcb["tasks"], {"t1": True, "t2": False})
        finally:
            os.remove(tmp_path)

    def test_rubric_judge_requires_distinct_judge_model(self):
        with self.assertRaises(ValueError):
            lbr.run_live_benchmarks(use_rubric_judge=True, judge_model=None, model="m1")
        with self.assertRaises(ValueError):
            lbr.run_live_benchmarks(use_rubric_judge=True, judge_model="m1", model="m1")

    def test_s1_retries_and_s4_no_verifier_leak(self):
        tier_info = {"tier": 1, "name": "T1", "suite_key": "human_eval", "type": "python_unit_test", "timeout": 30}
        task = {"task_id": "t_he", "prompt": "def f(): pass", "test": "def check(fn): assert fn() == 1", "entry_point": "f"}
        prompts_seen = []

        def fake_call(prompt, model="m", timeout=30, max_retries=2, cwd=None):
            prompts_seen.append(prompt)
            if len(prompts_seen) == 1:
                return True, "```python\ndef f(): return 0\n```", 0.1, 10, 5, 15
            return True, "```python\ndef f(): return 1\n```", 0.1, 10, 5, 15

        with patch.object(lbr, "call_model_live", side_effect=fake_call):
            res_s1 = lbr.execute_tier_task(task, tier_info, model="m", scenario="S1", s1_retries=1)
            self.assertTrue(res_s1["passed"])
            self.assertEqual(res_s1["llm_calls"], 2)

            prompts_seen.clear()
            res_s4 = lbr.execute_tier_task(task, tier_info, model="m", scenario="S4")
            self.assertTrue(res_s4["passed"])
            self.assertEqual(res_s4["llm_calls"], 2)
            self.assertNotIn("Assertion failed", prompts_seen[1])

    def test_degraded_run_suppresses_report_when_infra_gt_5pct(self):
        tier_info = {"tier": 1, "name": "T1", "suite_key": "bigcodebench", "type": "python_unit_test", "timeout": 30}
        with tempfile.TemporaryDirectory() as tmpdir:
            bench_file = os.path.join(tmpdir, "bigcodebench_full.json")
            with open(bench_file, "w", encoding="utf-8") as fp:
                json.dump({"tasks": [{"task_id": "t1", "prompt": "def f(): pass", "test": "", "entry_point": "f"}]}, fp)

            def fake_fail(*args, **kwargs):
                return False, "CLI Error: Individual quota reached", 0.1, 0, 0, 0

            with patch.object(lbr, "BENCHMARKS_FULL_DIR", tmpdir), \
                 patch.object(lbr, "LIVE_RUNS_DIR", tmpdir), \
                 patch.object(lbr, "CORE_5_TIER_CONFIG", [dict(tier_info, file="bigcodebench_full.json")]), \
                 patch.object(lbr, "call_model_live", side_effect=fake_fail):
                out = lbr.run_live_benchmarks(sample_per_tier=1, selected_tiers=[1], workers=1, model="m", scenario="S1")
                self.assertEqual(out["status"], "DEGRADED")
                self.assertIsNone(out["report_file"])

    def test_tar_filter_blocks_path_traversal(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tar_path = os.path.join(tmpdir, "evil.tar.gz")
            evil_src = os.path.join(tmpdir, "src.txt")
            with open(evil_src, "w", encoding="utf-8") as fp:
                fp.write("x")
            with tarfile.open(tar_path, "w:gz") as tf:
                tf.add(evil_src, arcname="../escaped.txt")
            sandbox = os.path.join(tmpdir, "sandbox")
            os.makedirs(sandbox, exist_ok=True)
            with self.assertRaises(tarfile.OutsideDestinationError):
                with tarfile.open(tar_path, "r:gz") as tf:
                    tf.extractall(sandbox, filter="data")


if __name__ == "__main__":
    unittest.main()
