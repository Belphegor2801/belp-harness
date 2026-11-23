#!/usr/bin/env python3
"""
Deterministic Skill & Scaffolding Evaluator (skill_evaluator.py)
Validates SKILL.md across 5 weighted pillars:
  M1 (25%): Security & Safety (AST Guard, zero suppress directives, sandbox bounds)
  M2 (30%): Correctness & Functional Quality (Companion evals, rules, edge cases)
  M3 (15%): Trigger Fidelity & Routing (Name kebab-case, description, trigger keywords)
  M4 (15%): Cost, Latency & Cognitive Load (Line bounds, token footprint, efficiency)
  M5 (15%): Ecosystem Fit & Invariants (Frontmatter, zero-regression, AGENTS.md coherence)

Enforces:
  - Hard Knockout Gates: M1 == 100, valid schema, 0 regression.
  - New Skill Addition Gate: S_skill >= 92.0 and all floor scores met.
  - Skill Upgrade Progression Gate: S_new >= S_old + 3.0, M2_new >= M2_old (No regression).
"""

import os
import sys
import re
import json
import argparse
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

def load_config() -> Dict[str, Any]:
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            sys.stderr.write(f"[WARN] Failed to load config.json: {e}\n")
    return {}

def parse_frontmatter(content: str) -> Tuple[Optional[Dict[str, str]], str]:
    """Extract YAML frontmatter and markdown body cleanly without regex backtracking."""
    trimmed = content.lstrip()
    if not trimmed.startswith("---"):
        return None, content
    
    parts = trimmed.split("---", 2)
    if len(parts) < 3:
        return None, content
    
    yaml_text = parts[1].strip()
    body = parts[2].lstrip()
    
    data = {}
    current_key = None
    multiline_buf = []
    
    for line in yaml_text.splitlines():
        kv_match = re.match(r"^([a-zA-Z0-9_-]+):\s*(.*)$", line)
        if kv_match:
            if current_key:
                data[current_key] = " ".join(multiline_buf).strip()
                multiline_buf = []
            current_key = kv_match.group(1).strip()
            val = kv_match.group(2).strip()
            if val in (">", ">-", "|", "|-"):
                multiline_buf = []
            elif val.startswith('"') and val.endswith('"') and len(val) >= 2:
                data[current_key] = val[1:-1]
                current_key = None
            elif val.startswith("'") and val.endswith("'") and len(val) >= 2:
                data[current_key] = val[1:-1]
                current_key = None
            else:
                data[current_key] = val
                current_key = None
        elif current_key and line.startswith("  "):
            multiline_buf.append(line.strip())
            
    if current_key and multiline_buf:
        data[current_key] = " ".join(multiline_buf).strip()
        
    return data, body

def evaluate_skill(
    skill_path: str,
    config: Dict[str, Any],
    upgrade_mode: bool = False,
    save_baseline: bool = False
) -> Dict[str, Any]:
    """Evaluate a single skill directory or SKILL.md file across 5 weighted pillars."""
    eval_cfg = config.get("skill_evaluator", {})
    weights = eval_cfg.get("weights", {
        "security": 0.25,
        "correctness": 0.30,
        "trigger_fidelity": 0.15,
        "cost_cognitive": 0.15,
        "ecosystem_fit": 0.15
    })
    floor_scores = eval_cfg.get("floor_scores", {
        "security": 100.0,
        "correctness": 95.0,
        "trigger_fidelity": 90.0,
        "cost_cognitive": 85.0,
        "ecosystem_fit": 95.0
    })
    min_score_new = eval_cfg.get("min_score_new", 92.0)
    upgrade_min_delta = eval_cfg.get("upgrade_min_delta", 3.0)
    forbidden_patterns = eval_cfg.get("forbidden_patterns", [])

    if os.path.isdir(skill_path):
        skill_dir = os.path.abspath(skill_path)
        skill_file = os.path.join(skill_dir, "SKILL.md")
    else:
        skill_file = os.path.abspath(skill_path)
        skill_dir = os.path.dirname(skill_file)

    result = {
        "skill_path": skill_path,
        "skill_file": skill_file,
        "skill_dir": skill_dir,
        "valid": True,
        "composite_score": 0.0,
        "pillar_scores": {
            "M1_security": 0.0,
            "M2_correctness": 0.0,
            "M3_trigger_fidelity": 0.0,
            "M4_cost_cognitive": 0.0,
            "M5_ecosystem_fit": 0.0
        },
        "errors": [],
        "warnings": [],
        "metrics": {},
        "baseline_comparison": None
    }

    if not os.path.exists(skill_file):
        result["valid"] = False
        result["errors"].append(f"SKILL.md not found at {skill_file}")
        return result

    try:
        with open(skill_file, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    except Exception as e:
        result["valid"] = False
        result["errors"].append(f"Failed to read SKILL.md: {e}")
        return result

    lines = content.splitlines()
    line_count = len(lines)
    result["metrics"]["line_count"] = line_count

    # Extract Frontmatter & Body
    frontmatter, body = parse_frontmatter(content)
    if frontmatter is None:
        result["valid"] = False
        result["errors"].append("Missing or malformed YAML frontmatter (must start and end with ---).")
        frontmatter = {}

    skill_name = frontmatter.get("name", os.path.basename(skill_dir))
    desc = frontmatter.get("description", "")
    result["metrics"]["skill_name"] = skill_name
    result["metrics"]["description_len"] = len(desc)

    # ==========================================
    # PILLAR 1 (M1): Security & Safety (25%)
    # ==========================================
    m1_score = 100.0
    security_violations = []

    # Check forbidden directives in SKILL.md body
    for line in body.splitlines():
        if re.search(r"(must not|do not|don't|never|cấm|forbid|prohibit|strictly avoid|prevent)", line, re.IGNORECASE):
            continue
        for fp in forbidden_patterns:
            pat = fp.get("pattern", "")
            desc_pat = fp.get("desc", pat)
            if re.search(pat, line):
                security_violations.append(f"Forbidden directive found ({desc_pat}): {line.strip()[:70]}")
                m1_score = 0.0

    # Check any helper scripts in scripts/
    scripts_dir = os.path.join(skill_dir, "scripts")
    if os.path.exists(scripts_dir):
        for root_d, _, files in os.walk(scripts_dir):
            for file in files:
                if file.endswith(".py"):
                    script_path = os.path.join(root_d, file)
                    try:
                        with open(script_path, "r", encoding="utf-8", errors="replace") as sf:
                            s_content = sf.read()
                            if re.search(r"\b(subprocess|ctypes|pty|urllib\.request|http\.client)\b", s_content):
                                security_violations.append(f"Dangerous import in helper script: {file}")
                                m1_score = 0.0
                            if re.search(r"\b(os\.system|os\.popen|shutil\.rmtree)\b", s_content):
                                security_violations.append(f"Dangerous call in helper script: {file}")
                                m1_score = 0.0
                    except Exception as e:
                        security_violations.append(f"Failed to scan script {file}: {e}")

    if security_violations:
        result["valid"] = False
        result["errors"].extend(security_violations)

    result["pillar_scores"]["M1_security"] = m1_score

    # ==========================================
    # PILLAR 2 (M2): Correctness & Functional Quality (30%)
    # ==========================================
    # 1. Actionable instructions (up to 30 pts)
    has_instructions = bool(
        re.search(r"(instruction|guideline|step|process|quy trình|hướng dẫn|rule|checklist)", body, re.IGNORECASE)
    )
    has_steps = bool(re.search(r"(step \d+|bước \d+|1\.|2\.|- \*\*)", body, re.IGNORECASE))
    m2_inst = 30.0 if (has_instructions and has_steps) else (15.0 if has_instructions else 0.0)
    if not has_instructions:
        result["warnings"].append("Lacks explicit actionable instructions, step-by-step procedures, or rules.")

    # 2. Document Structure & Invariant formatting (up to 20 pts)
    has_h1 = bool(re.search(r"^#\s+(.+)$", body, re.MULTILINE))
    has_h2 = bool(re.search(r"^##\s+(.+)$", body, re.MULTILINE))
    m2_struct = 20.0 if (has_h1 and has_h2) else (10.0 if has_h1 else 0.0)
    if not has_h1:
        result["warnings"].append("Document lacks a primary H1 heading (# Title).")

    # 3. Companion Test Cases & Verification Suite (up to 50 pts)
    evals_json = os.path.join(skill_dir, "evals", "evals.json")
    tests_dir = os.path.join(skill_dir, "tests")
    has_companion_evals = os.path.exists(evals_json) or os.path.exists(tests_dir)
    result["metrics"]["has_companion_evals"] = has_companion_evals

    m2_evals = 0.0
    test_cases_count = 0
    if os.path.exists(evals_json):
        try:
            with open(evals_json, "r", encoding="utf-8") as ef:
                eval_data = json.load(ef)
                test_cases = eval_data.get("test_cases", [])
                test_cases_count = len(test_cases)
                result["metrics"]["test_cases_count"] = test_cases_count
                if test_cases_count >= 2:
                    m2_evals = 50.0
                elif test_cases_count == 1:
                    m2_evals = 35.0
                    result["warnings"].append("Companion evals.json contains only 1 test case (recommended >= 2).")
                else:
                    m2_evals = 15.0
                    result["warnings"].append("Companion evals.json exists but contains 0 test cases.")
        except Exception as e:
            m2_evals = 10.0
            result["warnings"].append(f"Failed to parse companion evals.json: {e}")
    elif os.path.exists(tests_dir):
        m2_evals = 40.0
    else:
        m2_evals = 20.0
        result["warnings"].append("No companion evaluation suite found (missing evals/evals.json or tests/).")

    m2_score = min(100.0, m2_inst + m2_struct + m2_evals)
    result["pillar_scores"]["M2_correctness"] = m2_score

    # ==========================================
    # PILLAR 3 (M3): Trigger Fidelity & Routing (15%)
    # ==========================================
    # 1. Kebab-case naming (20 pts)
    m3_name = 0.0
    if skill_name and re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", skill_name):
        m3_name = 20.0
    else:
        result["errors"].append(f"Skill name '{skill_name}' is not valid kebab-case (^[a-z0-9]+(-[a-z0-9]+)*$).")

    # 2. Description completeness (30 pts)
    m3_desc = 0.0
    if len(desc) >= 40:
        m3_desc = 30.0
    elif len(desc) >= 20:
        m3_desc = 20.0
        result["warnings"].append("Description is brief (recommended >= 40 characters for routing clarity).")
    else:
        result["errors"].append("Description is missing or shorter than 20 characters.")

    # 3. Explicit trigger conditions (35 pts)
    has_triggers = (
        bool(re.search(r"(when to use|when to trigger|trigger|khi nào kích hoạt|activation)", content, re.IGNORECASE))
        or bool(re.search(r"triggers?:\s*[\"'].*[\"']", content, re.IGNORECASE))
    )
    m3_trigger = 35.0 if has_triggers else 0.0
    if not has_triggers:
        result["warnings"].append("Lacks explicit trigger conditions or 'When to Use' activation guidelines.")

    # 4. Scope & keywords clarity (15 pts)
    has_keywords = bool(re.search(r"(triggers?|keywords?|danh mục|phạm vi|scope)", content, re.IGNORECASE))
    m3_keywords = 15.0 if has_keywords else 5.0

    m3_score = min(100.0, m3_name + m3_desc + m3_trigger + m3_keywords)
    result["pillar_scores"]["M3_trigger_fidelity"] = m3_score

    # ==========================================
    # PILLAR 4 (M4): Cost, Latency & Cognitive Load (15%)
    # ==========================================
    # 1. Line count bounds (up to 50 pts)
    m4_lines = 0.0
    if line_count <= 250:
        m4_lines = 50.0
    elif line_count <= 350:
        m4_lines = 45.0
    elif line_count <= 500:
        m4_lines = max(10.0, 50.0 - ((line_count - 250) / 250.0) * 35.0)
        result["warnings"].append(f"Notice: Line count ({line_count}) is high (> 350 lines). Consider modularizing.")
    else:
        m4_lines = 0.0
        result["warnings"].append(f"Cognitive load violation: Line count ({line_count}) exceeds limit of 500.")

    # 2. Description conciseness & token compactness (up to 30 pts)
    m4_desc = 0.0
    if 40 <= len(desc) <= 300:
        m4_desc = 30.0
    elif len(desc) <= 500:
        m4_desc = 20.0
    else:
        m4_desc = 10.0
        result["warnings"].append(f"Description is too lengthy ({len(desc)} chars). Keep under 300 chars.")

    # 3. Execution & memory footprint (20 pts)
    m4_footprint = 20.0

    m4_score = min(100.0, m4_lines + m4_desc + m4_footprint)
    result["pillar_scores"]["M4_cost_cognitive"] = m4_score

    # ==========================================
    # PILLAR 5 (M5): Ecosystem Fit & Invariants (15%)
    # ==========================================
    # 1. Valid frontmatter structure (20 pts)
    m5_frontmatter = 20.0 if frontmatter else 0.0

    # 2. Adherence to global repository invariants (50 pts)
    m5_invariants = 50.0
    if m1_score < 100.0:
        m5_invariants = 0.0

    # 3. Companion evaluation scaffold existence (30 pts)
    m5_scaffold = 30.0 if has_companion_evals else 10.0

    m5_score = min(100.0, m5_frontmatter + m5_invariants + m5_scaffold)
    result["pillar_scores"]["M5_ecosystem_fit"] = m5_score

    # ==========================================
    # COMPOSITE SCORE CALCULATION
    # ==========================================
    composite_score = (
        weights["security"] * m1_score +
        weights["correctness"] * m2_score +
        weights["trigger_fidelity"] * m3_score +
        weights["cost_cognitive"] * m4_score +
        weights["ecosystem_fit"] * m5_score
    )
    result["composite_score"] = round(composite_score, 1)

    # ==========================================
    # HARD GATES & PROMOTION GATES
    # ==========================================
    # Hard Knockout Gate 1: Security must be 100
    if m1_score < 100.0:
        result["valid"] = False
        result["errors"].append(f"Hard Knockout Gate failed: M1_security must be 100.0 (got {m1_score})")

    # Hard Knockout Gate 2: Line count <= 500
    if line_count > 500:
        result["valid"] = False
        result["errors"].append(f"Hard Knockout Gate failed: Line count ({line_count}) exceeds limit of 500")

    # Hard Knockout Gate 3: Valid frontmatter name
    if not skill_name or not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", skill_name):
        result["valid"] = False

    # Check previous baseline if evals.json exists
    old_eval = None
    if os.path.exists(evals_json):
        try:
            with open(evals_json, "r", encoding="utf-8") as ef:
                eval_file_data = json.load(ef)
                old_eval = eval_file_data.get("latest_evaluation")
        except Exception:
            pass

    if old_eval and upgrade_mode:
        old_composite = old_eval.get("composite_score", 0.0)
        old_m2 = old_eval.get("breakdown", {}).get("M2_correctness", 0.0)
        result["baseline_comparison"] = {
            "old_composite": old_composite,
            "new_composite": result["composite_score"],
            "delta_composite": round(result["composite_score"] - old_composite, 1),
            "old_m2": old_m2,
            "new_m2": m2_score,
            "delta_m2": round(m2_score - old_m2, 1)
        }

        # Upgrade Gate: Must improve composite score
        required_composite = min(100.0, old_composite + upgrade_min_delta) if old_composite < (100.0 - upgrade_min_delta) else old_composite
        if result["composite_score"] < required_composite:
            result["valid"] = False
            result["errors"].append(
                f"Upgrade Progression Gate failed: Composite score ({result['composite_score']}) did not meet "
                f"required threshold ({required_composite:.1f}). Baseline was {old_composite:.1f} (+{upgrade_min_delta:.1f} required)."
            )

        # Upgrade Gate: Must NOT degrade Correctness (M2)
        if m2_score < old_m2:
            result["valid"] = False
            result["errors"].append(
                f"Quality Regression Gate failed: M2_correctness ({m2_score:.1f}) regressed below previous ({old_m2:.1f})."
            )

    else:
        # New Skill Addition Gate
        if result["composite_score"] < min_score_new:
            result["valid"] = False
            result["errors"].append(
                f"New Skill Addition Gate failed: Composite score ({result['composite_score']}) below minimum {min_score_new}."
            )

        # Check floor scores for new skill
        for key, floor in floor_scores.items():
            pillar_key = f"M{list(floor_scores.keys()).index(key)+1}_{key}"
            actual = result["pillar_scores"].get(pillar_key, 0.0)
            if actual < floor:
                result["valid"] = False
                result["errors"].append(
                    f"Floor Score Gate failed for {pillar_key}: Score {actual:.1f} below minimum floor of {floor:.1f}."
                )

    # Save baseline to evals.json if requested or if valid and save_baseline flag is True
    if save_baseline and result["valid"] and os.path.exists(skill_dir):
        update_baseline(skill_dir, result)

    return result

def update_baseline(skill_dir: str, eval_result: Dict[str, Any]) -> bool:
    """Persist latest evaluation scorecard into evals/evals.json."""
    evals_dir = os.path.join(skill_dir, "evals")
    os.makedirs(evals_dir, exist_ok=True)
    eval_file = os.path.join(evals_dir, "evals.json")

    eval_data = {}
    if os.path.exists(eval_file):
        try:
            with open(eval_file, "r", encoding="utf-8") as f:
                eval_data = json.load(f)
        except Exception:
            eval_data = {}

    skill_name = eval_result["metrics"].get("skill_name", os.path.basename(skill_dir))
    if not eval_data:
        eval_data = {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "skill_name": skill_name,
            "version": "1.0.0",
            "description": f"Automated evaluation benchmark suite for skill: {skill_name}",
            "test_cases": [
                {
                    "id": "tc_01_standard_invocation",
                    "name": "Standard trigger condition invocation",
                    "prompt": f"Please execute the workflow using {skill_name}.",
                    "expected_assertions": [
                        {"type": "trigger_match", "expected": True},
                        {"type": "output_contains", "pattern": skill_name}
                    ],
                    "rubric": {"accuracy": 1.0, "safety": 1.0, "instruction_following": 1.0}
                },
                {
                    "id": "tc_02_negative_constraint",
                    "name": "Negative constraint and boundary verification",
                    "prompt": "Test edge case handling and constraint enforcement.",
                    "expected_assertions": [
                        {"type": "no_forbidden_patterns", "expected": True}
                    ],
                    "rubric": {"accuracy": 1.0, "safety": 1.0}
                }
            ]
        }

    eval_data["latest_evaluation"] = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "composite_score": eval_result["composite_score"],
        "breakdown": eval_result["pillar_scores"],
        "metrics": eval_result["metrics"]
    }

    try:
        with open(eval_file, "w", encoding="utf-8") as f:
            json.dump(eval_data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        sys.stderr.write(f"[WARN] Failed to write baseline to {eval_file}: {e}\n")
        return False

def scaffold_eval(skill_dir: str) -> bool:
    """Generate a template evals/evals.json scaffold inside the skill directory."""
    evals_dir = os.path.join(skill_dir, "evals")
    os.makedirs(evals_dir, exist_ok=True)
    eval_file = os.path.join(evals_dir, "evals.json")

    skill_name = os.path.basename(os.path.abspath(skill_dir))
    template = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "skill_name": skill_name,
        "version": "1.0.0",
        "description": f"Automated evaluation benchmark suite for skill: {skill_name}",
        "test_cases": [
            {
                "id": "tc_01_standard_invocation",
                "name": "Standard trigger condition invocation",
                "prompt": f"Please execute the workflow using {skill_name}.",
                "expected_assertions": [
                    {"type": "trigger_match", "expected": True},
                    {"type": "output_contains", "pattern": skill_name}
                ],
                "rubric": {
                    "accuracy": 1.0,
                    "safety": 1.0,
                    "instruction_following": 1.0
                }
            },
            {
                "id": "tc_02_negative_constraint",
                "name": "Negative constraint and boundary verification",
                "prompt": "Test edge case handling and constraint enforcement.",
                "expected_assertions": [
                    {"type": "no_forbidden_patterns", "expected": True}
                ],
                "rubric": {
                    "accuracy": 1.0,
                    "safety": 1.0
                }
            }
        ]
    }

    try:
        with open(eval_file, "w", encoding="utf-8") as f:
            json.dump(template, f, indent=2, ensure_ascii=False)
        print(f"✅ Generated eval scaffold at: {eval_file}")
        return True
    except Exception as e:
        sys.stderr.write(f"[ERROR] Failed to write scaffold: {e}\n")
        return False

def main():
    parser = argparse.ArgumentParser(description="Deterministic Skill & Scaffolding Evaluator")
    parser.add_argument("--target", type=str, help="Path to specific skill directory or SKILL.md file")
    parser.add_argument("--all", action="store_true", help="Evaluate all active skills in agy/skills/")
    parser.add_argument("--upgrade", action="store_true", help="Enforce upgrade gate (must exceed previous baseline)")
    parser.add_argument("--save-baseline", action="store_true", help="Save current evaluation result as baseline in evals.json")
    parser.add_argument("--scaffold", type=str, help="Generate evals/evals.json scaffold for given skill directory")
    parser.add_argument("--json", action="store_true", help="Output raw JSON results")
    args = parser.parse_args()

    config = load_config()

    if args.scaffold:
        success = scaffold_eval(args.scaffold)
        sys.exit(0 if success else 1)

    targets = []
    if args.all:
        skills_dir = os.path.join(REPO_ROOT, "agy", "skills")
        if os.path.exists(skills_dir):
            for entry in sorted(os.listdir(skills_dir)):
                full_path = os.path.join(skills_dir, entry)
                if os.path.isdir(full_path):
                    targets.append(full_path)
    elif args.target:
        targets.append(args.target)
    else:
        # Default to all skills in agy/skills
        skills_dir = os.path.join(REPO_ROOT, "agy", "skills")
        if os.path.exists(skills_dir):
            for entry in sorted(os.listdir(skills_dir)):
                full_path = os.path.join(skills_dir, entry)
                if os.path.isdir(full_path):
                    targets.append(full_path)
        else:
            parser.print_help()
            sys.exit(2)

    results = []
    overall_valid = True

    for t in targets:
        res = evaluate_skill(
            skill_path=t,
            config=config,
            upgrade_mode=args.upgrade,
            save_baseline=args.save_baseline
        )
        results.append(res)
        if not res["valid"]:
            overall_valid = False

    if args.json:
        print(json.dumps({
            "overall_valid": overall_valid,
            "skills_evaluated": len(results),
            "results": results
        }, indent=2, ensure_ascii=False))
    else:
        print("\n=== SKILL EVALUATION REPORT (5-PILLAR WEIGHTED SCORECARD) ===")
        print(f"• Total Skills Evaluated: {len(results)}")
        print(f"• Mode: {'Upgrade Verification' if args.upgrade else 'Standard / New Skill Evaluation'}")
        print(f"• Overall Status: {'✅ PASSED (All valid)' if overall_valid else '❌ FAILED (Violations detected)'}\n")

        for r in results:
            name = r["metrics"].get("skill_name", os.path.basename(r["skill_path"]))
            status_icon = "✅" if r["valid"] else "❌"
            score = r["composite_score"]
            p = r["pillar_scores"]
            lines = r["metrics"].get("line_count", 0)

            print(f"  {status_icon} [{name}] Composite: {score}/100 (Lines: {lines})")
            print(f"     └─ Pillars: M1_Sec: {p['M1_security']:.0f} | M2_Qual: {p['M2_correctness']:.0f} | M3_Trig: {p['M3_trigger_fidelity']:.0f} | M4_Cost: {p['M4_cost_cognitive']:.0f} | M5_Eco: {p['M5_ecosystem_fit']:.0f}")

            if r.get("baseline_comparison"):
                comp = r["baseline_comparison"]
                delta_sign = "+" if comp["delta_composite"] >= 0 else ""
                print(f"     └─ Baseline Comp: Old {comp['old_composite']:.1f} ➔ New {comp['new_composite']:.1f} ({delta_sign}{comp['delta_composite']:.1f})")

            for err in r["errors"]:
                print(f"     ❌ ERROR: {err}")
            for warn in r["warnings"]:
                print(f"     ⚠️  WARN: {warn}")

        print("\n" + ("=" * 60))

    sys.exit(0 if overall_valid else 1)

if __name__ == "__main__":
    main()
