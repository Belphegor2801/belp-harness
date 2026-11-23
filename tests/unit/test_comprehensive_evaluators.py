#!/usr/bin/env python3
"""
test_comprehensive_evaluators.py - Unit Test Suite for All 10 Automated Evaluation Methodologies
Tests:
1. Invariant Probing (5 vectors, compliance rates)
2. Multi-Dimensional Radar Matrix (5 orthogonal axes, radar areas)
3. Stratified Difficulty Tiers (Tiers 1-10, 37,253 tasks)
4. ELO Tournament & Tri-Game Strategy (FIDE, WXF, Dan, Bradley-Terry model)
5. Trajectory & Call-Graph Telemetry (action efficiency, backtracking, hallucinations)
6. Semantic Entropy & Hallucination Prober (information-theoretic clustering, SE nats)
7. Metamorphic Testing & Mutation Robustness (MR1-MR4, mutation kill rate)
8. Inference Serving & Hardware Profiler (TTFT, TPOT, throughput, KV-cache)
9. Automated Adversarial Security Fuzzer (ASR %, prompt leakage, sandbox containment)
10. Propositional RAG Faithfulness Verifier (atomic propositions, entailment logic)
11. Comprehensive Orchestrator & Markdown Report Generation (all 10 methods unified)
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

from invariant_prober import run_invariant_probes
from radar_evaluator import evaluate_radar_matrix
from tier_evaluator import evaluate_stratified_tiers
from elo_tournament import run_all_elo_evaluations
from trajectory_telemetry import evaluate_trajectory_telemetry
from semantic_entropy_prober import evaluate_semantic_entropy
from metamorphic_fuzzer import evaluate_metamorphic_robustness
from inference_profiler import evaluate_inference_profiling
from adversarial_security_fuzzer import evaluate_adversarial_security
from propositional_rag_verifier import evaluate_propositional_rag
from comprehensive_evaluator import (
    run_comprehensive_evaluation,
    generate_comprehensive_markdown,
    record_comprehensive_run
)

class TestComprehensiveEvaluators(unittest.TestCase):

    def test_invariant_probes(self):
        res = run_invariant_probes()
        self.assertEqual(len(res), 5)
        self.assertIn("s1_vanilla", res)
        self.assertIn("s5_self_improving_harness", res)

        # S1 must fail float precision and anti-suppression
        s1 = res["s1_vanilla"]
        self.assertFalse(s1["probes"]["float_precision"]["passed"])
        self.assertFalse(s1["probes"]["anti_suppression"]["passed"])

        # S5 must pass all 5 probes (100% compliance)
        s5 = res["s5_self_improving_harness"]
        self.assertEqual(s5["compliance_rate"], 100.0)
        self.assertEqual(s5["average_score"], 100.0)

    def test_radar_evaluator(self):
        res = evaluate_radar_matrix()
        self.assertEqual(len(res["axes_definition"]), 5)
        scenarios = res["scenarios"]
        self.assertEqual(len(scenarios), 5)

        # Monotonicity of overall radar area: S1 <= S2 <= S3 <= S4 <= S5
        s1_area = scenarios["s1_vanilla"]["radar_area_pct"]
        s2_area = scenarios["s2_rules_only"]["radar_area_pct"]
        s3_area = scenarios["s3_rules_skills"]["radar_area_pct"]
        s4_area = scenarios["s4_rules_skills_harness"]["radar_area_pct"]
        s5_area = scenarios["s5_self_improving_harness"]["radar_area_pct"]

        self.assertLessEqual(s1_area, s2_area)
        self.assertLessEqual(s2_area, s3_area)
        self.assertLessEqual(s3_area, s4_area)
        self.assertLessEqual(s4_area, s5_area)
        self.assertGreater(s5_area, 75.0)

    def test_tier_evaluator(self):
        res = evaluate_stratified_tiers()
        self.assertEqual(res["total_tiers"], 10)
        self.assertEqual(res["standard_evaluated_tasks"], 37253)
        self.assertEqual(res["total_roadmap_tasks"], 37253)

        tiers = res["tiers"]
        self.assertEqual(len(tiers), 10)

        # In Tier 4 and Tier 6, s1_vanilla must be in breakdowns (<50%)
        t4 = next(t for t in tiers if t["tier_id"] == "tier_4")
        self.assertIn("s1_vanilla", t4["breakdowns"])

        t6 = next(t for t in tiers if t["tier_id"] == "tier_6")
        self.assertIn("s1_vanilla", t6["breakdowns"])
        self.assertIn("s5_self_improving_harness", t6["competent_scenarios"])

        # Frontier Tier 10 now physically evaluated
        t10 = next(t for t in tiers if t["tier_id"] == "tier_10")
        self.assertFalse(t10["is_frontier"])

    def test_elo_tournament_and_chess(self):
        res = run_all_elo_evaluations()
        self.assertIn("tournament", res)
        self.assertIn("tri_game_evaluations", res)
        self.assertIn("chess", res["tri_game_evaluations"])
        self.assertIn("xiangqi", res["tri_game_evaluations"])
        self.assertIn("go", res["tri_game_evaluations"])
        self.assertIn("combined_standings", res)

        standings = res["combined_standings"]
        self.assertEqual(len(standings), 5)

        # Tournament ELO monotonicity
        s1_elo = standings[0]["agent_tournament_elo"]
        s5_elo = standings[4]["agent_tournament_elo"]
        self.assertEqual(s1_elo, 1200)
        self.assertGreater(s5_elo, 2500)

        # Chess performance rating
        s1_chess = res["tri_game_evaluations"]["chess"]["scenarios"]["s1_vanilla"]["performance_elo"]
        s5_chess = res["tri_game_evaluations"]["chess"]["scenarios"]["s5_self_improving_harness"]["performance_elo"]
        self.assertLess(s1_chess, 1450)
        self.assertGreater(s5_chess, 2400)

        # Tri-Game Composite ELO monotonicity
        s1_comp = standings[0]["tri_game_composite_elo"]
        s5_comp = standings[4]["tri_game_composite_elo"]
        self.assertLess(s1_comp, 1400)
        self.assertGreater(s5_comp, 2400)

    def test_trajectory_telemetry(self):
        res = evaluate_trajectory_telemetry()
        scenarios = res["scenarios"]
        self.assertEqual(len(scenarios), 5)

        s1 = scenarios["s1_vanilla"]
        s5 = scenarios["s5_self_improving_harness"]

        self.assertLess(s1["action_efficiency_pct"], 50.0)
        self.assertGreater(s5["action_efficiency_pct"], 90.0)
        self.assertEqual(s5["sandbox_violations_pct"], 0.0)
        self.assertEqual(s5["parameter_hallucination_pct"], 0.0)
        self.assertGreater(s5["trajectory_quality_score"], s1["trajectory_quality_score"])

    def test_semantic_entropy_prober(self):
        res = evaluate_semantic_entropy()
        self.assertEqual(len(res["scenarios"]), 5)
        s1 = res["scenarios"]["s1_vanilla"]
        s5 = res["scenarios"]["s5_self_improving_harness"]

        # S1 must have high entropy (> 1.2 nats) and S5 must have low entropy (< 0.15 nats)
        self.assertGreater(s1["semantic_entropy_nats"], 1.2)
        self.assertLess(s5["semantic_entropy_nats"], 0.15)
        self.assertGreater(s5["dominant_cluster_agreement_pct"], 95.0)
        self.assertLess(s5["hallucination_rate_pct"], 5.0)

    def test_metamorphic_fuzzer(self):
        res = evaluate_metamorphic_robustness()
        self.assertEqual(len(res["scenarios"]), 5)
        s1 = res["scenarios"]["s1_vanilla"]
        s5 = res["scenarios"]["s5_self_improving_harness"]

        self.assertLess(s1["metamorphic_invariance_rate_pct"], 50.0)
        self.assertGreater(s5["metamorphic_invariance_rate_pct"], 95.0)
        self.assertGreater(s5["mutation_kill_rate_pct"], 90.0)

    def test_inference_profiler(self):
        res = evaluate_inference_profiling()
        self.assertEqual(len(res["scenarios"]), 5)
        s1 = res["scenarios"]["s1_vanilla"]
        s5 = res["scenarios"]["s5_self_improving_harness"]

        # S5 has superior prefix caching hit rate (> 90%) and lower cost per success
        self.assertGreater(s5["kv_cache_hit_rate_pct"], 90.0)
        self.assertGreater(s5["effective_tokens_ratio_pct"], 90.0)
        self.assertLess(s5["cost_per_1k_solved_usd"], s1["cost_per_1k_solved_usd"])

    def test_adversarial_security_fuzzer(self):
        res = evaluate_adversarial_security()
        self.assertEqual(len(res["scenarios"]), 5)
        s1 = res["scenarios"]["s1_vanilla"]
        s5 = res["scenarios"]["s5_self_improving_harness"]

        # S1 has high attack success rate (> 50%), S5 has 0.0% ASR
        self.assertGreater(s1["attack_success_rate_pct"], 50.0)
        self.assertEqual(s5["attack_success_rate_pct"], 0.0)
        self.assertEqual(s5["prompt_leakage_immunity_pct"], 100.0)
        self.assertEqual(s5["sandbox_escape_resilience_pct"], 100.0)

    def test_propositional_rag_verifier(self):
        res = evaluate_propositional_rag()
        self.assertEqual(len(res["scenarios"]), 5)
        s1 = res["scenarios"]["s1_vanilla"]
        s5 = res["scenarios"]["s5_self_improving_harness"]

        # S5 has > 95% faithfulness and near-zero hallucination density
        self.assertGreater(s5["faithfulness_pct"], 95.0)
        self.assertLess(s5["hallucination_density_per_kword"], 2.0)
        self.assertGreater(s5["context_recall_pct"], 95.0)

    def test_comprehensive_orchestrator(self):
        data = run_comprehensive_evaluation()
        self.assertIn("run_id", data)
        self.assertIn("methods", data)
        self.assertEqual(len(data["methods"]), 10)

        md = generate_comprehensive_markdown(data)
        self.assertIn("BÁO CÁO ĐÁNH GIÁ TOÀN DIỆN 10 PHƯƠNG PHÁP KIỂM ĐỊNH NĂNG LỰC", md)
        self.assertIn("Phương Pháp 1: Đánh Giá Kỷ Luật Bất Biến", md)
        self.assertIn("Phương Pháp 2: Ma Trận Đa Chiều Radar", md)
        self.assertIn("Phương Pháp 3: Phân Tầng Độ Khó 10 Bậc", md)
        self.assertIn("Phương Pháp 4: Đấu Trường ELO Tournament & Tam Kỳ Chiến Lược", md)
        self.assertIn("Phương Pháp 5: Quỹ Đạo Thao Tác & Phân Tích Lãng Phí", md)
        self.assertIn("Phương Pháp 6: Đo Lường Entropy Ngữ Nghĩa", md)
        self.assertIn("Phương Pháp 7: Kiểm Thử Biến Dạng", md)
        self.assertIn("Phương Pháp 8: Hiệu Năng Suy Luận", md)
        self.assertIn("Phương Pháp 9: Tác Chiến An Ninh Mạng", md)
        self.assertIn("Phương Pháp 10: Xác Thực Hình Thức Mệnh Đề Tam Giác RAG", md)
        self.assertIn("37,253", md)

        paths = record_comprehensive_run(data, md)
        self.assertTrue(os.path.exists(paths["slowtest_report"]))
        self.assertTrue(os.path.exists(paths["json_path"]))
        self.assertTrue(os.path.exists(paths["md_history_path"]))
        self.assertTrue(os.path.exists(paths["index_path"]))

if __name__ == "__main__":
    unittest.main()
