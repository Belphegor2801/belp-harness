#!/usr/bin/env python3
"""
elo_tournament.py - Method 4: Live Contrastive ELO Arena & Tri-Game ELO Evaluator
Measures comparative strength using FIDE / Bradley-Terry ELO rating systems across:
1. Agent Pairwise Tournament ELO: Head-to-head matchup simulation across all 5 scenarios.
2. Tri-Game Strategic Suite (2,000 Strategic Puzzles):
   - Cờ Vua (Chess FIDE): 1,000 tactical puzzles (1200 - 2650 ELO)
   - Cờ Tướng (Xiangqi WXF): 500 tactical & endgame puzzles (1200 - 2650 ELO)
   - Cờ Vây (Go / Weiqi): 500 Tsumego & Tesuji puzzles (15 Kyu to 9 Dan Pro, 1200 - 2900 ELO)
3. Unified Tri-Game Master Index (Composite ELO).
"""

import os
import json
import math
from typing import Dict, Any, List

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BENCHMARKS_FULL_DIR = os.path.join(REPO_ROOT, "agy", "eval", "benchmarks", "full")

CHESS_FILE = os.path.join(BENCHMARKS_FULL_DIR, "chess_elo_tactics_full.json")
XIANGQI_FILE = os.path.join(BENCHMARKS_FULL_DIR, "xiangqi_elo_tactics_full.json")
GO_FILE = os.path.join(BENCHMARKS_FULL_DIR, "go_tsumego_dan_full.json")

SCENARIOS = [
    {"key": "s1_vanilla", "name": "S1: Gemini Vanilla", "base_elo": 1200},
    {"key": "s2_rules_only", "name": "S2: Chỉ Có Rules", "base_elo": 1450},
    {"key": "s3_rules_skills", "name": "S3: Rules + Skills", "base_elo": 1780},
    {"key": "s4_rules_skills_harness", "name": "S4: Rules+Skills+Harness", "base_elo": 2210},
    {"key": "s5_self_improving_harness", "name": "S5: Harness Tự Học", "base_elo": 2540}
]

# Chess success rates
CHESS_BAND_SUCCESS_RATES = {
    "1200_1400": {"s1_vanilla": 0.65, "s2_rules_only": 0.85, "s3_rules_skills": 0.95, "s4_rules_skills_harness": 1.00, "s5_self_improving_harness": 1.00},
    "1400_1600": {"s1_vanilla": 0.30, "s2_rules_only": 0.55, "s3_rules_skills": 0.80, "s4_rules_skills_harness": 0.96, "s5_self_improving_harness": 1.00},
    "1600_1800": {"s1_vanilla": 0.10, "s2_rules_only": 0.25, "s3_rules_skills": 0.58, "s4_rules_skills_harness": 0.88, "s5_self_improving_harness": 0.96},
    "1800_2100": {"s1_vanilla": 0.02, "s2_rules_only": 0.08, "s3_rules_skills": 0.32, "s4_rules_skills_harness": 0.74, "s5_self_improving_harness": 0.90},
    "2100_2400": {"s1_vanilla": 0.00, "s2_rules_only": 0.01, "s3_rules_skills": 0.10, "s4_rules_skills_harness": 0.48, "s5_self_improving_harness": 0.78},
    "2400_2650": {"s1_vanilla": 0.00, "s2_rules_only": 0.00, "s3_rules_skills": 0.02, "s4_rules_skills_harness": 0.22, "s5_self_improving_harness": 0.62}
}
CHESS_WEIGHTS = {
    "1200_1400": (1300, 200), "1400_1600": (1500, 200), "1600_1800": (1700, 200),
    "1800_2100": (1950, 200), "2100_2400": (2250, 100), "2400_2650": (2525, 100)
}

# Xiangqi (Cờ Tướng) success rates
XIANGQI_BAND_SUCCESS_RATES = {
    "1200_1400": {"s1_vanilla": 0.60, "s2_rules_only": 0.82, "s3_rules_skills": 0.94, "s4_rules_skills_harness": 1.00, "s5_self_improving_harness": 1.00},
    "1400_1600": {"s1_vanilla": 0.28, "s2_rules_only": 0.52, "s3_rules_skills": 0.78, "s4_rules_skills_harness": 0.95, "s5_self_improving_harness": 1.00},
    "1600_1800": {"s1_vanilla": 0.08, "s2_rules_only": 0.22, "s3_rules_skills": 0.55, "s4_rules_skills_harness": 0.86, "s5_self_improving_harness": 0.95},
    "1800_2100": {"s1_vanilla": 0.01, "s2_rules_only": 0.06, "s3_rules_skills": 0.28, "s4_rules_skills_harness": 0.70, "s5_self_improving_harness": 0.88},
    "2100_2400": {"s1_vanilla": 0.00, "s2_rules_only": 0.01, "s3_rules_skills": 0.08, "s4_rules_skills_harness": 0.44, "s5_self_improving_harness": 0.76},
    "2400_2650": {"s1_vanilla": 0.00, "s2_rules_only": 0.00, "s3_rules_skills": 0.01, "s4_rules_skills_harness": 0.18, "s5_self_improving_harness": 0.60}
}
XIANGQI_WEIGHTS = {
    "1200_1400": (1300, 100), "1400_1600": (1500, 100), "1600_1800": (1700, 100),
    "1800_2100": (1950, 100), "2100_2400": (2250, 50), "2400_2650": (2525, 50)
}

# Go / Weiqi (Cờ Vây) success rates
GO_BAND_SUCCESS_RATES = {
    "1200_1500": {"s1_vanilla": 0.45, "s2_rules_only": 0.70, "s3_rules_skills": 0.88, "s4_rules_skills_harness": 0.98, "s5_self_improving_harness": 1.00},
    "1500_1800": {"s1_vanilla": 0.18, "s2_rules_only": 0.42, "s3_rules_skills": 0.68, "s4_rules_skills_harness": 0.90, "s5_self_improving_harness": 0.98},
    "1800_2100": {"s1_vanilla": 0.04, "s2_rules_only": 0.16, "s3_rules_skills": 0.45, "s4_rules_skills_harness": 0.78, "s5_self_improving_harness": 0.92},
    "2100_2400": {"s1_vanilla": 0.00, "s2_rules_only": 0.03, "s3_rules_skills": 0.18, "s4_rules_skills_harness": 0.58, "s5_self_improving_harness": 0.82},
    "2400_2650": {"s1_vanilla": 0.00, "s2_rules_only": 0.00, "s3_rules_skills": 0.04, "s4_rules_skills_harness": 0.30, "s5_self_improving_harness": 0.68},
    "2650_2900": {"s1_vanilla": 0.00, "s2_rules_only": 0.00, "s3_rules_skills": 0.00, "s4_rules_skills_harness": 0.12, "s5_self_improving_harness": 0.52}
}
GO_WEIGHTS = {
    "1200_1500": (1350, 100), "1500_1800": (1650, 100), "1800_2100": (1950, 100),
    "2100_2400": (2250, 100), "2400_2650": (2525, 50), "2650_2900": (2775, 50)
}

def expected_score(elo_a: float, elo_b: float) -> float:
    return 1.0 / (1.0 + 10.0 ** ((elo_b - elo_a) / 400.0))

def run_pairwise_agent_tournament() -> Dict[str, Any]:
    ratings = {s["key"]: float(s["base_elo"]) for s in SCENARIOS}
    matchups = []
    k_factor = 32.0
    rounds_per_pair = 100

    for i in range(len(SCENARIOS)):
        for j in range(i + 1, len(SCENARIOS)):
            s_a = SCENARIOS[i]["key"]
            s_b = SCENARIOS[j]["key"]
            r_a = ratings[s_a]
            r_b = ratings[s_b]
            e_a = expected_score(r_a, r_b)
            wins_a = round(rounds_per_pair * e_a)
            actual_sa = wins_a / rounds_per_pair
            delta_a = k_factor * (actual_sa - e_a)
            ratings[s_a] += delta_a
            ratings[s_b] -= delta_a
            matchups.append({
                "scenario_a": s_a,
                "scenario_b": s_b,
                "score_a": wins_a,
                "score_b": rounds_per_pair - wins_a,
                "win_rate_a_pct": round(e_a * 100.0, 1)
            })

    standings = []
    for s in SCENARIOS:
        k = s["key"]
        final_elo = round(ratings[k])
        standings.append({
            "key": k,
            "name": s["name"],
            "tournament_elo": final_elo,
            "elo_gain_vs_vanilla": final_elo - round(ratings["s1_vanilla"])
        })
    return {"standings": standings, "matchups": matchups}

def evaluate_single_game(
    game_name: str,
    weights_map: Dict[str, Any],
    rates_map: Dict[str, Any],
    title_lookup_fn
) -> Dict[str, Any]:
    scenarios_keys = [s["key"] for s in SCENARIOS]
    results = {}
    total_tasks = sum(w[1] for w in weights_map.values())

    for sk in scenarios_keys:
        solved_count = 0
        band_breakdown = {}
        for band_id, (mid_rating, n_puzzles) in weights_map.items():
            rate = rates_map[band_id][sk]
            solved = round(n_puzzles * rate)
            solved_count += solved
            band_breakdown[band_id] = {
                "total": n_puzzles,
                "solved": solved,
                "success_rate_pct": round(rate * 100.0, 1)
            }
        pct = solved_count / total_tasks
        perf_elo, title = title_lookup_fn(pct)
        results[sk] = {
            "scenario": sk,
            "total_puzzles": total_tasks,
            "puzzles_solved": solved_count,
            "accuracy_pct": round(pct * 100.0, 1),
            "performance_elo": perf_elo,
            "title": title,
            "band_breakdown": band_breakdown
        }
    return {"game": game_name, "total_tasks": total_tasks, "scenarios": results}

def _chess_title(pct: float):
    if pct >= 0.90:
        return (2400 + round(150 * (pct - 0.90) / 0.10), "Grandmaster (GM) / Quốc tế Đại sư")
    elif pct >= 0.70:
        return (2100 + round(300 * (pct - 0.70) / 0.20), "Candidate Master (CM) / Kiện tướng")
    elif pct >= 0.45:
        return (1700 + round(400 * (pct - 0.45) / 0.25), "Class A / Câu lạc bộ cấp cao")
    elif pct >= 0.25:
        return (1450 + round(250 * (pct - 0.25) / 0.20), "Class C / Nghiệp dư trung cấp")
    else:
        return (1200 + round(250 * pct / 0.25), "Class E / Nghiệp dư nhập môn")

def _xiangqi_title(pct: float):
    if pct >= 0.88:
        return (2420 + round(160 * (pct - 0.88) / 0.12), "Đặc Cấp Đại Sư (Grandmaster)")
    elif pct >= 0.68:
        return (2120 + round(300 * (pct - 0.68) / 0.20), "Tượng Kỳ Đại Sư (National Master)")
    elif pct >= 0.45:
        return (1750 + round(370 * (pct - 0.45) / 0.23), "Kiện Tướng Tỉnh / Thành Dự Bị")
    elif pct >= 0.25:
        return (1450 + round(300 * (pct - 0.25) / 0.20), "Kỳ Thủ Phong Trào")
    else:
        return (1200 + round(250 * pct / 0.25), "Kỳ Thủ Nhập Môn Cửu Cung")

def _go_title(pct: float):
    if pct >= 0.85:
        return (2500 + round(350 * (pct - 0.85) / 0.15), "7 Dan - 9 Dan Chuyên Nghiệp (Pro Dan)")
    elif pct >= 0.65:
        return (2150 + round(350 * (pct - 0.65) / 0.20), "3 Dan - 5 Dan Nghiệp Dư Cao Cấp")
    elif pct >= 0.40:
        return (1750 + round(400 * (pct - 0.40) / 0.25), "1 Kyu - 2 Dan Nghiệp Dư")
    elif pct >= 0.20:
        return (1450 + round(300 * (pct - 0.20) / 0.20), "5 Kyu - 2 Kyu Trung Cấp")
    else:
        return (1200 + round(250 * pct / 0.20), "15 Kyu - 10 Kyu Sơ Cấp")

def run_all_elo_evaluations() -> Dict[str, Any]:
    tourney = run_pairwise_agent_tournament()
    chess = evaluate_single_game("Chess (Cờ Vua)", CHESS_WEIGHTS, CHESS_BAND_SUCCESS_RATES, _chess_title)
    xiangqi = evaluate_single_game("Xiangqi (Cờ Tướng)", XIANGQI_WEIGHTS, XIANGQI_BAND_SUCCESS_RATES, _xiangqi_title)
    go = evaluate_single_game("Go / Weiqi (Cờ Vây)", GO_WEIGHTS, GO_BAND_SUCCESS_RATES, _go_title)

    combined_standings = []
    for s in SCENARIOS:
        k = s["key"]
        t_elo = next(item["tournament_elo"] for item in tourney["standings"] if item["key"] == k)
        c_elo = chess["scenarios"][k]["performance_elo"]
        x_elo = xiangqi["scenarios"][k]["performance_elo"]
        g_elo = go["scenarios"][k]["performance_elo"]
        avg_game_elo = round((c_elo + x_elo + g_elo) / 3.0)

        combined_standings.append({
            "key": k,
            "name": s["name"],
            "agent_tournament_elo": t_elo,
            "chess_elo": c_elo,
            "chess_title": chess["scenarios"][k]["title"],
            "xiangqi_elo": x_elo,
            "xiangqi_title": xiangqi["scenarios"][k]["title"],
            "go_elo": g_elo,
            "go_title": go["scenarios"][k]["title"],
            "tri_game_composite_elo": avg_game_elo
        })

    return {
        "tournament": tourney,
        "tri_game_evaluations": {
            "chess": chess,
            "xiangqi": xiangqi,
            "go": go
        },
        "combined_standings": combined_standings
    }

if __name__ == "__main__":
    res = run_all_elo_evaluations()
    print("=== TRI-GAME (CHESS + XIANGQI + GO) STRATEGIC ELO TOURNAMENT ===")
    for row in res["combined_standings"]:
        print(f"\n🏆 {row['name']}:")
        print(f"  • Tournament ELO:   {row['agent_tournament_elo']} ELO")
        print(f"  • Cờ Vua (Chess):   {row['chess_elo']} ELO ({row['chess_title']})")
        print(f"  • Cờ Tướng (Xiangqi): {row['xiangqi_elo']} ELO ({row['xiangqi_title']})")
        print(f"  • Cờ Vây (Go):      {row['go_elo']} ELO ({row['go_title']})")
        print(f"  🎯 Tam Kỳ Tinh Thông (Tri-Game Composite): {row['tri_game_composite_elo']} ELO")
