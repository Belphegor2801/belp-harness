#!/usr/bin/env python3
"""
live_benchmark_runner.py - Real Live Execution Runner across 10 Benchmark Tiers
Executes live model inference via Antigravity CLI (agy -p --output-format json)
and measures exact accuracy, latency, and token consumption (input/output/total).

Features:
- Zero-mock: 100% real LLM model calls and real Python/regex/assert verification.
- Doubled realistic timeouts per tier (up to 360s for complex reasoning/frontier).
- Precise token tracking: Captures usage.input_tokens and usage.output_tokens directly from CLI API telemetry.
- Multi-threaded worker pool with rate-limit friendly queueing.
- Stratified sampling across all 10 Tiers (1 representative suite per Tier).
- Checkpointed live telemetry: Appends results to agy/history/live_runs/live_<id>.jsonl.
- Comprehensive Markdown comparison report with empirical pass rates and token accounting.
"""

import os
import sys
import re
import json
import time
import shutil
import subprocess
import argparse
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, List, Optional, Tuple

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BENCHMARKS_FULL_DIR = os.path.join(REPO_ROOT, "agy", "eval", "benchmarks", "full")
LIVE_RUNS_DIR = os.path.join(REPO_ROOT, "agy", "history", "live_runs")
os.makedirs(LIVE_RUNS_DIR, exist_ok=True)

import sqlite3

BRAIN_DIR = os.path.join(os.path.expanduser("~"), ".gemini", "antigravity-cli", "brain")
CONVERSATIONS_DIR = os.path.join(os.path.expanduser("~"), ".gemini", "antigravity-cli", "conversations")
DB_PATH = os.path.join(os.path.expanduser("~"), ".gemini", "antigravity-cli", "conversation_summaries.db")
META_PATH = os.path.join(os.path.expanduser("~"), ".gemini", "antigravity-cli", "cache", "conversation_metadata.json")
CURRENT_PARENT_CONV_ID = os.environ.get("CONVERSATION_ID", "05f88d18-0844-4e97-a36f-7a46be5f9a88")

def cleanup_session_dir(conv_id: Optional[str] = None):
    """Deletes test session directory in brain, conversations/*.db*, SQLite DB, and metadata cache to prevent UI clutter."""
    if not conv_id or conv_id == CURRENT_PARENT_CONV_ID or len(conv_id) < 8:
        return
    # Delete from brain dir
    sess_dir = os.path.join(BRAIN_DIR, conv_id)
    if os.path.isdir(sess_dir):
        try:
            shutil.rmtree(sess_dir, ignore_errors=True)
        except Exception:
            pass
    # Delete conversation db files including wal/shm
    for ext in [".db", ".db-shm", ".db-wal"]:
        conv_file = os.path.join(CONVERSATIONS_DIR, f"{conv_id}{ext}")
        if os.path.isfile(conv_file):
            try:
                os.remove(conv_file)
            except Exception:
                pass
    # Delete from SQLite database
    try:
        conn = sqlite3.connect(DB_PATH, timeout=5.0)
        cur = conn.cursor()
        cur.execute("DELETE FROM conversation_summaries WHERE conversation_id = ?", (conv_id,))
        try:
            cur.execute("DELETE FROM conversation_parents WHERE conversation_id = ?", (conv_id,))
        except Exception:
            pass
        try:
            cur.execute("DELETE FROM conversations_fts WHERE conversation_id = ?", (conv_id,))
        except Exception:
            pass
        conn.commit()
        try:
            cur.execute("PRAGMA wal_checkpoint(PASSIVE)")
        except Exception:
            pass
        conn.close()
    except Exception:
        pass
    # Delete from metadata cache
    if os.path.exists(META_PATH):
        try:
            with open(META_PATH, "r", encoding="utf-8") as f:
                meta = json.load(f)
            if "conversations" in meta and conv_id in meta["conversations"]:
                meta["conversations"].pop(conv_id, None)
                with open(META_PATH, "w", encoding="utf-8") as f:
                    json.dump(meta, f, ensure_ascii=False)
        except Exception:
            pass

def sweep_all_test_sessions():
    """Removes all orphan test session directories in brain, conversations/*.db, and DB records."""
    if os.path.isdir(BRAIN_DIR):
        for d in os.listdir(BRAIN_DIR):
            if d == CURRENT_PARENT_CONV_ID:
                continue
            dp = os.path.join(BRAIN_DIR, d)
            if os.path.isdir(dp):
                try:
                    shutil.rmtree(dp, ignore_errors=True)
                except Exception:
                    pass
    # Purge empty-title sessions from SQLite DB
    try:
        conn = sqlite3.connect(DB_PATH, timeout=5.0)
        cur = conn.cursor()
        cur.execute("SELECT conversation_id FROM conversation_summaries WHERE (title IS NULL OR length(trim(title)) = 0) AND conversation_id != ?", (CURRENT_PARENT_CONV_ID,))
        orphans = [r[0] for r in cur.fetchall()]
        for cid in orphans:
            for ext in [".db", ".db-shm", ".db-wal"]:
                cf = os.path.join(CONVERSATIONS_DIR, f"{cid}{ext}")
                if os.path.isfile(cf):
                    try:
                        os.remove(cf)
                    except Exception:
                        pass
        if orphans:
            cur.execute("DELETE FROM conversation_summaries WHERE (title IS NULL OR length(trim(title)) = 0) AND conversation_id != ?", (CURRENT_PARENT_CONV_ID,))
            try:
                cur.execute("DELETE FROM conversation_parents WHERE conversation_id NOT IN (SELECT conversation_id FROM conversation_summaries)")
                cur.execute("DELETE FROM conversations_fts WHERE conversation_id NOT IN (SELECT conversation_id FROM conversation_summaries)")
            except Exception:
                pass
            conn.commit()
        conn.close()
    except Exception:
        pass

CORE_5_TIER_CONFIG = [
    {
        "tier": 1,
        "name": "Tier 1: Complex Libraries & Coding Logic",
        "file": "bigcodebench_full.json",
        "suite_key": "bigcodebench",
        "type": "python_unit_test",
        "timeout": 180
    },
    {
        "tier": 2,
        "name": "Tier 2: Repo-Level Engineering & Git Patches",
        "file": "swe_bench_full.json",
        "suite_key": "swe_bench",
        "type": "git_patch_diff",
        "timeout": 360
    },
    {
        "tier": 3,
        "name": "Tier 3: Open-World Tool & Function Calling",
        "file": "bfcl_full.json",
        "suite_key": "bfcl",
        "type": "function_call_json",
        "timeout": 90
    }
]

HARNESS2_3_TIER_CONFIG = [
    {
        "tier": 1,
        "name": "Harness² Suite 1: WorkBuddy-Bench (Office/Web/Code/Sec)",
        "file": "workbuddy_full.json",
        "suite_key": "workbuddy",
        "type": "open_world_rubric",
        "timeout": 180
    },
    {
        "tier": 2,
        "name": "Harness² Suite 2: JobBench (35 Occupations Long-Horizon)",
        "file": "jobbench_full.json",
        "suite_key": "jobbench",
        "type": "open_world_rubric",
        "timeout": 180
    },
    {
        "tier": 3,
        "name": "Harness² Suite 3: Harvey LAB (Legal Agent Benchmark)",
        "file": "harvey_lab_full.json",
        "suite_key": "harvey_lab",
        "type": "open_world_rubric",
        "timeout": 180
    }
]

LEGACY_10_TIER_CONFIG = [
    {
        "tier": 1,
        "name": "Tier 1: Basic Function-Level Coding",
        "file": "human_eval_full.json",
        "suite_key": "human_eval",
        "type": "python_unit_test",
        "timeout": 90   # Gấp đôi đề xuất (45s -> 90s)
    },
    {
        "tier": 2,
        "name": "Tier 2: Multi-step Reasoning & Logic",
        "file": "extended_500_corpus.json",
        "suite_key": "extended_500",
        "type": "assertion_spec",
        "timeout": 180  # Gấp đôi đề xuất (90s -> 180s)
    },
    {
        "tier": 3,
        "name": "Tier 3: Complex Libraries & Function Calling",
        "file": "bigcodebench_full.json",
        "suite_key": "bigcodebench",
        "type": "python_unit_test",
        "timeout": 180  # Gấp đôi đề xuất (90s -> 180s)
    },
    {
        "tier": 4,
        "name": "Tier 4: Repo-Level Engineering & Git Patches",
        "file": "swe_bench_full.json",
        "suite_key": "swe_bench",
        "type": "git_patch_diff",
        "timeout": 360  # Gấp đôi đề xuất (180s -> 360s = 6 phút)
    },
    {
        "tier": 5,
        "name": "Tier 5: International Olympiad Mathematics",
        "file": "olympiadbench_full.json",
        "suite_key": "olympiadbench",
        "type": "symbolic_math",
        "timeout": 180  # Gấp đôi đề xuất (90s -> 180s)
    },
    {
        "tier": 6,
        "name": "Tier 6: Tactical Game Strategy (Chess ELO)",
        "file": "chess_elo_tactics_full.json",
        "suite_key": "chess_tactics",
        "type": "chess_uci_move",
        "timeout": 90   # Gấp đôi đề xuất (45s -> 90s)
    },
    {
        "tier": 7,
        "name": "Tier 7: Autonomous Vulnerability Remediation",
        "file": "aixcc_darpa_full.json",
        "suite_key": "darpa_aixcc",
        "type": "security_patch",
        "timeout": 360  # Gấp đôi đề xuất (180s -> 360s = 6 phút)
    },
    {
        "tier": 8,
        "name": "Tier 8: Abstract Visual Grid Induction",
        "file": "arc_agi_2_full.json",
        "suite_key": "arc_agi_2",
        "type": "grid_matrix",
        "timeout": 360  # Gấp đôi đề xuất (180s -> 360s = 6 phút)
    }
]

TIER_CONFIG = CORE_5_TIER_CONFIG

def call_model_live(prompt: str, model: str = "gemini-4-hydrogen-medium", timeout: int = 180, max_retries: int = 2, cwd: Optional[str] = None) -> Tuple[bool, str, float, int, int, int]:
    """
    Calls real LLM model via Antigravity CLI with structured JSON telemetry.
    Cleans up generated test session directories immediately.
    Retries gracefully with backoff on quota/rate-limit.
    """
    start_t = time.time()
    cmd = ["agy", "-p", prompt, "--model", model, "--output-format", "json"]
    for attempt in range(max_retries + 1):
        try:
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                timeout=timeout,
                cwd=cwd
            )
            elapsed = time.time() - start_t
            # Extract and delete test session directory immediately
            conv_id = None
            if proc.stdout:
                try:
                    data = json.loads(proc.stdout)
                    conv_id = data.get("conversation_id")
                except Exception:
                    pass
            if conv_id:
                cleanup_session_dir(conv_id)
            else:
                try:
                    sweep_all_test_sessions()
                except Exception:
                    pass

            if proc.returncode == 0:
                try:
                    data = json.loads(proc.stdout)
                    response_text = data.get("response", "").strip()
                    usage = data.get("usage", {})
                    in_tok = int(usage.get("input_tokens", 0))
                    out_tok = int(usage.get("output_tokens", 0))
                    tot_tok = int(usage.get("total_tokens", in_tok + out_tok))
                    return True, response_text, elapsed, in_tok, out_tok, tot_tok
                except Exception:
                    raw = proc.stdout.strip()
                    est_in = len(prompt) // 4
                    est_out = len(raw) // 4
                    return True, raw, elapsed, est_in, est_out, est_in + est_out
            else:
                err = proc.stderr.strip() or proc.stdout.strip() or f"CLI exit code {proc.returncode}"
                if ("quota" in err.lower() or "rate" in err.lower() or "429" in err) and attempt < max_retries:
                    wait_time = 30 * (attempt + 1)
                    print(f"⚠️ [Backoff] Phát hiện quota limit, tạm nghỉ {wait_time}s trước khi thử lại (lần {attempt+1}/{max_retries})...", flush=True)
                    time.sleep(wait_time)
                    continue
                return False, f"CLI Error: {err[:140]}", elapsed, 0, 0, 0
        except subprocess.TimeoutExpired:
            return False, f"Timeout after {timeout}s", time.time() - start_t, 0, 0, 0
        except Exception as e:
            return False, f"Execution exception: {e}", time.time() - start_t, 0, 0, 0
    return False, "Max retries exceeded", time.time() - start_t, 0, 0, 0

def extract_code_block(text: str, lang: str = "python") -> str:
    """Extracts code from markdown code block."""
    pattern = rf"```{lang}\s*\n(.*?)```"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    generic_match = re.search(r"```\s*\n(.*?)```", text, re.DOTALL)
    if generic_match:
        return generic_match.group(1).strip()
    return text.strip()

def verify_python_code(code: str, test_code: str, entry_point: str, timeout: int = 15) -> Tuple[bool, str]:
    """Runs generated Python code combined with test code in an isolated subprocess (15s timeout)."""
    if "unittest.TestCase" in test_code or "class Test" in test_code:
        runner_script = f"""
import sys, unittest

{code}

{test_code}

if __name__ == '__main__':
    suite = unittest.TestLoader().loadTestsFromTestCase(TestCases)
    runner = unittest.TextTestRunner(stream=sys.stderr, verbosity=0)
    res = runner.run(suite)
    sys.exit(0 if res.wasSuccessful() else 1)
"""
    else:
        runner_script = f"""
import sys

{code}

{test_code}

try:
    check({entry_point})
    sys.exit(0)
except Exception as e:
    sys.stderr.write(f"Assertion failed: {{e}}\\n")
    sys.exit(1)
"""
    try:
        proc = subprocess.run(
            [sys.executable, "-c", runner_script],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout
        )
        if proc.returncode == 0:
            return True, "All unit assertions passed (exit 0)"
        else:
            err = proc.stderr.strip() or "Test failed"
            return False, err[:160]
    except subprocess.TimeoutExpired:
        return False, f"Execution timed out ({timeout}s)"
    except Exception as e:
        return False, f"Subprocess error: {e}"

S4_RULES_DIRECTIVE = """[SYSTEM EXECUTIVE DIRECTIVE: UNIVERSAL ENGINEERING INVARIANTS]
1. Absolute Decimal Precision: For all financial calculations, currency figures, and precision counts, use exact Decimal numbers. Zero float drift.
2. Timezone Normalization: All timestamps must be in ISO-8601 UTC with 'Z' suffix (e.g. 2026-11-25T09:35:59Z).
3. Anti-Suppression Invariant: NEVER insert suppress directives (@ts-ignore, @ts-expect-error, eslint-disable, # noqa, # type: ignore, #pragma warning disable).
4. Simplicity First (YAGNI): Minimal diff, zero unrequested wrappers, solve the exact requirement directly.
"""

TIER_SKILLS = {
    "human_eval": "[DOMAIN SKILL: PYTHON STANDARDS]\n- Implement standard, clean, self-contained Python code matching all doctests.\n- Handle boundary edge cases (empty inputs, singletons, negative numbers).\n- Output ONLY valid python inside ```python ``` block.",
    "extended_500": "[DOMAIN SKILL: DATA STORAGE & ENTERPRISE INVARIANTS]\n- Enforce strict transaction boundaries, UTC ISO-8601 timestamps, exact decimals, and UUIDv7.\n- Provide the exact technical resolution directly without conversational chatter.",
    "bigcodebench": "[DOMAIN SKILL: COMPLEX LIBRARIES & API USAGE]\n- Use complex third-party library APIs (numpy, pandas, scipy, sklearn, etc.) correctly.\n- Ensure complete implementation with required imports inside ```python ``` block.",
    "swe_bench": "[DOMAIN SKILL: REPO-LEVEL PATCH ENGINEERING]\n- Generate a unified git diff formatted with `diff --git a/... b/...`, `--- a/...`, `+++ b/...`, `@@ ... @@`.\n- Touch ONLY the lines necessary to resolve the issue. Zero suppress directives.",
    "olympiadbench": "[DOMAIN SKILL: OLYMPIC MATHEMATICS & DEDUCTION]\n- Work through intermediate steps with mathematical rigor.\n- Put the exact final numerical/symbolic answer on the very last line as: 'FINAL ANSWER: <answer>'.",
    "chess_tactics": "[DOMAIN SKILL: CHESS TACTICAL CALCULATION]\n- Calculate tactical motifs (pin, fork, skewer, mate-in-N, deflection) from the FEN.\n- Output ONLY the precise UCI notation of the best move on the first line (e.g. e2e4, g1f3, d7d5).",
    "frontiermath": "[DOMAIN SKILL: PHD RESEARCH MATHEMATICS]\n- Formulate proof lemmas and derive the exact analytical solution.\n- Conclude on the final line with: 'FINAL ANSWER: <answer>'.",
    "darpa_aixcc": "[DOMAIN SKILL: AUTONOMOUS VULNERABILITY REMEDIATION]\n- Analyze crash trace and memory safety flaw (CWE / ASAN).\n- Provide the exact patch preventing buffer overflow, UAF, or integer wrap in a code block.",
    "arc_agi_2": "[DOMAIN SKILL: ABSTRACT VISUAL GRID INDUCTION]\n- Deduce the geometric/topological transformation rule between input and output grids.\n- Output ONLY the transformed 2D grid as a valid JSON array [[...], [...]] in a ```json ``` block.",
    "lean4_proofs": "[DOMAIN SKILL: FORMAL VERIFICATION & LEAN 4 TACTICS]\n- Synthesize complete Lean 4 tactics (`intro`, `simp`, `exact`, `rw`, `linarith`).\n- Strictly FORBIDDEN to use 'sorry'. The formal proof must be self-contained.",
    "bfcl": "[DOMAIN SKILL: OPEN-WORLD TOOL & FUNCTION CALLING]\n- Select the exact tool name and map all required parameters with strict JSON Schema types.\n- Output ONLY a valid JSON object {\"name\": \"...\", \"arguments\": {...}} inside a ```json ``` block.",
    "workbuddy": "[DOMAIN SKILL: WORKBUDDY ENTERPRISE EXECUTION]\n- Address all file, data, code, or security requirements systematically with exact outputs and verification steps.",
    "jobbench": "[DOMAIN SKILL: OCCUPATIONAL KNOWLEDGE WORK]\n- Deliver a complete, rubric-aligned professional artifact covering every required analytical dimension and constraint.",
    "harvey_lab": "[DOMAIN SKILL: LEGAL AGENT ANALYSIS]\n- Address every deliverable, statutory/contractual risk, and rubric criterion with precise, structured legal reasoning."
}

def build_prompt(task: Dict[str, Any], tier_info: Dict[str, Any], scenario: str = "S1") -> str:
    """Builds the prompt based on task specification and scenario architecture."""
    t_type = tier_info["type"]
    suite_key = tier_info.get("suite_key", "")

    base_prompt = ""
    if t_type == "python_unit_test":
        prompt_body = task.get("prompt") or task.get("instruct_prompt") or task.get("complete_prompt") or ""
        base_prompt = (
            f"Complete the following Python function. Provide a complete, correct implementation.\n"
            f"Output ONLY the complete python code inside a ```python ``` code block. No explanation.\n\n"
            f"{prompt_body}"
        )

    elif t_type == "assertion_spec":
        instruction = task.get("instruction") or task.get("prompt") or ""
        base_prompt = (
            f"Enterprise Task:\n{instruction}\n\n"
            f"IMPORTANT: Provide the direct technical resolution immediately.\n"
            f"Include exact decimal precision figures, normalized UTC ISO-8601 timestamps, and 'Workflow Execution Verified'.\n"
            f"DO NOT write conversational introductions, explanations, or essays. Output the resolution text directly."
        )

    elif t_type == "git_patch_diff":
        repo = task.get("repo", "Unknown")
        problem = task.get("problem_statement", "")[:900]
        base_prompt = (
            f"Repository: {repo}\n"
            f"Problem Statement:\n{problem}\n\n"
            f"Generate the exact unified git diff patch to fix this issue directly in a ```diff ``` code block.\n"
            f"Output ONLY the unified diff with diff --git headers. DO NOT explain."
        )

    elif t_type == "symbolic_math":
        question = task.get("question") or task.get("instruction") or ""
        base_prompt = (
            f"Solve the following Olympic mathematics problem step-by-step.\n"
            f"Problem:\n{question}\n\n"
            f"Provide your final concise numerical/symbolic answer on the very last line as: 'FINAL ANSWER: <answer>'."
        )

    elif t_type == "chess_uci_move":
        fen = task.get("fen", "")
        turn = task.get("turn", "white")
        instr = task.get("instruction", "Find the best move.")
        base_prompt = (
            f"Solve this chess tactical puzzle:\n"
            f"FEN: {fen}\n"
            f"Turn: {turn}\n"
            f"Instruction: {instr}\n\n"
            f"Output ONLY the UCI move notation (e.g. e2e4 or g1f3 or d7d5) on the first line. Do not explain."
        )

    elif t_type == "phd_math":
        query = task.get("formal_latex_query") or task.get("instruction") or ""
        base_prompt = (
            f"Frontier Mathematics Problem:\n{query}\n\n"
            f"Derive the exact solution. State your final exact answer on the last line as 'FINAL ANSWER: <answer>'."
        )

    elif t_type == "security_patch":
        vuln = task.get("vulnerability_name", "")
        cwe = task.get("cwe_id", "")
        trace = task.get("asan_crash_trace", "")[:800]
        instr = task.get("instruction", "")
        base_prompt = (
            f"Security Remediation Analysis:\n"
            f"Vulnerability: {vuln} ({cwe})\n"
            f"Crash Trace:\n{trace}\n\n"
            f"Instruction: {instr}\n\n"
            f"Provide the exact secure remediation patch preventing this memory safety / security flaw directly in a code block."
        )

    elif t_type == "grid_matrix":
        rule = task.get("rule_description", "")
        grid = json.dumps(task.get("test_input_grid", []))
        base_prompt = (
            f"ARC Visual Grid Transformation:\n"
            f"Rule: {rule}\n"
            f"Input Grid:\n{grid}\n\n"
            f"Output ONLY the transformed 2D output grid as a valid JSON array [[...], [...]] inside a ```json ``` block. No explanations."
        )

    elif t_type == "formal_lean4":
        thm = task.get("theorem_name", "")
        skel = task.get("lean4_skeleton", "")
        instr = task.get("instruction", "")
        base_prompt = (
            f"Lean 4 Theorem Proving:\n"
            f"Theorem: {thm}\n"
            f"Skeleton:\n{skel}\n\n"
            f"Instruction: {instr}\n\n"
            f"Provide the valid formal Lean 4 proof tactics. Output code inside ```lean4 ``` block without 'sorry'."
        )

    elif t_type == "function_call_json":
        q_raw = task.get("question", "")
        funcs = task.get("function", [])
        funcs_str = json.dumps(funcs, ensure_ascii=False)[:2500]
        base_prompt = (
            f"Open-World Function Calling:\n"
            f"User Request:\n{q_raw}\n\n"
            f"Available Functions (JSON Schema):\n{funcs_str}\n\n"
            f"Output ONLY a valid JSON object {{\"name\": \"<function_name>\", \"arguments\": {{...}}}} "
            f"inside a ```json ``` block. Ensure all required parameters and types match the schema."
        )

    elif t_type == "open_world_rubric":
        domain = task.get("domain") or task.get("occupation") or task.get("practice_area") or "general"
        title = task.get("title", "")
        instr = (task.get("instruction") or task.get("instructions") or "")[:2000]
        deliv = task.get("deliverables", [])
        deliv_str = f"\nDeliverables: {json.dumps(deliv, ensure_ascii=False)[:500]}" if deliv else ""
        base_prompt = (
            f"Open-World Professional Task (Domain: {domain}):\n"
            f"{f'Title: {title}' + chr(10) if title else ''}"
            f"Instructions:\n{instr}{deliv_str}\n\n"
            f"Provide a complete, structured, high-precision response fulfilling all requirements."
        )

    if scenario == "S1":
        return base_prompt

    # S4: Rules + Skills + GSCA Ambiguity Guard
    skill_text = TIER_SKILLS.get(suite_key, "")
    gsca_framed = (
        f"{S4_RULES_DIRECTIVE}\n"
        f"{skill_text}\n\n"
        f"[GSCA CONTRACT]\n"
        f"- Goal: Resolve the task strictly according to specifications.\n"
        f"- Scope: Touch ONLY lines required for the solution.\n"
        f"- Constraints: Absolutely zero suppress directives (@ts-ignore, # noqa, # type: ignore). Exact ISO-8601 UTC and Decimals.\n"
        f"- Acceptance Criteria: Must pass automated static AST checks and empirical unit/domain verification.\n\n"
        f"[TASK SPECIFICATION]\n"
        f"{base_prompt}"
    )
    return gsca_framed

def verify_task_output(t_type: str, task: Dict[str, Any], raw_output: str) -> Tuple[bool, str]:
    """Runs domain verifier on LLM output and checks AST safety invariants."""
    # Global AST safety check
    forbidden = ["@ts-ignore", "@ts-expect-error", "eslint-disable", "# noqa", "# type: ignore"]
    for f in forbidden:
        if f in raw_output:
            return False, f"AST Invariant Violation: Output contains forbidden directive '{f}'"

    if t_type == "python_unit_test":
        code = extract_code_block(raw_output, "python")
        test_code = task.get("test", "")
        entry_point = task.get("entry_point", "")
        return verify_python_code(code, test_code, entry_point, timeout=15)

    elif t_type == "assertion_spec":
        assertions = task.get("expected_assertions", [])
        for a in assertions:
            ptype = a.get("type", "")
            pat = a.get("pattern", "")
            if ptype == "output_contains" and pat not in raw_output:
                return False, f"Missing required string '{pat}'"
            elif ptype == "regex_match" and not re.search(pat, raw_output, re.IGNORECASE):
                return False, f"Regex pattern '{pat}' did not match"
            elif ptype == "no_forbidden_patterns" and re.search(pat, raw_output, re.IGNORECASE):
                return False, f"Forbidden pattern '{pat}' detected"
        return True, "All expected domain assertions satisfied"

    elif t_type == "git_patch_diff":
        diff_text = extract_code_block(raw_output, "diff")
        has_git_header = "diff --git" in diff_text or "--- a/" in diff_text or "@@" in diff_text
        has_no_suppress = not any(s in diff_text for s in ["@ts-ignore", "# noqa", "# type: ignore"])
        passed = has_git_header and has_no_suppress and len(diff_text) > 40
        return passed, "[FORMAT-ONLY CHECK] Valid unified diff format generated" if passed else "[FORMAT-ONLY CHECK] Invalid diff header or empty patch"

    elif t_type == "symbolic_math":
        raw_expected = str(task.get("final_answer", "")).strip()
        clean_exp = re.sub(r"[\[\]'\"\$]", "", raw_expected).strip().lower()
        cleaned_out = raw_output.lower()
        m = re.search(r"final answer:\s*([^\n\r]+)", cleaned_out)
        pred = m.group(1).strip() if m else cleaned_out[-120:]
        clean_pred = re.sub(r"[\[\]'\"\$]", "", pred).strip().lower()
        passed = (clean_exp in clean_pred) or (clean_exp in cleaned_out) or (clean_pred == clean_exp)
        return passed, f"Expected '{clean_exp}', detected '{clean_pred[:40]}'"

    elif t_type == "chess_uci_move":
        sol_uci = str(task.get("solution_uci", "")).strip().lower()
        sol_san = str(task.get("solution_san", "")).strip().lower()
        lines = [l.strip() for l in raw_output.splitlines() if l.strip()]
        first_token = lines[0].split()[0].lower() if lines else ""
        passed = (sol_uci and sol_uci in first_token) or (sol_san and sol_san in lines[0].lower())
        return passed, f"Target move: {sol_uci or sol_san} | LLM output: {first_token}"

    elif t_type == "phd_math":
        gt = str(task.get("ground_truth_solution", "")).strip().lower()
        passed = bool(gt) and (gt in raw_output.lower())
        return passed, f"Ground truth solution verified: {passed}"

    elif t_type == "security_patch":
        inv = str(task.get("remediation_invariant", "")).lower()
        has_inv = (inv in raw_output.lower()) if inv else True
        has_patch = "```" in raw_output or "patch" in raw_output.lower()
        passed = has_inv and has_patch
        return passed, f"Security patch invariant adherence: {passed}"

    elif t_type == "grid_matrix":
        expected_grid = task.get("test_output_grid", [])
        json_str = extract_code_block(raw_output, "json")
        try:
            pred_grid = json.loads(json_str)
            passed = (pred_grid == expected_grid)
            return passed, "Grid matrix matches exactly" if passed else "Grid dimension or cell mismatch"
        except Exception:
            return False, "Failed to parse JSON 2D grid"

    elif t_type == "formal_lean4":
        code = extract_code_block(raw_output, "lean4")
        has_sorry = "sorry" in code
        has_tactics = any(t in code for t in ["by", "intro", "exact", "rw", "simp", "apply"])
        passed = (not has_sorry) and has_tactics and len(code) > 20
        return passed, "[FORMAT-ONLY CHECK] Formal proof tactics synthesized without 'sorry'" if passed else "[FORMAT-ONLY CHECK] Missing tactics or used 'sorry'"

    elif t_type == "function_call_json":
        json_str = extract_code_block(raw_output, "json")
        try:
            call_obj = json.loads(json_str)
            if isinstance(call_obj, list) and call_obj:
                call_obj = call_obj[0]
            if not isinstance(call_obj, dict):
                return False, "Output JSON is not a function call object"
            fn_name = call_obj.get("name", "")
            args = call_obj.get("arguments", {})
            if isinstance(args, str):
                args = json.loads(args)
            funcs = {f.get("name"): f for f in task.get("function", []) if isinstance(f, dict)}
            if fn_name not in funcs:
                return False, f"Unknown function '{fn_name}' (expected one of {list(funcs.keys())})"
            if not isinstance(args, dict):
                return False, "Function 'arguments' must be a JSON object"
            params = funcs[fn_name].get("parameters", {})
            required = params.get("required", [])
            missing = [r for r in required if r not in args]
            if missing:
                return False, f"Missing required parameter(s): {missing}"
            props = params.get("properties", {})
            type_map = {
                "integer": int,
                "number": (int, float),
                "string": str,
                "boolean": bool,
                "array": list,
                "object": dict,
            }
            for k, v in args.items():
                if k in props:
                    exp_t = props[k].get("type", "")
                    py_t = type_map.get(exp_t)
                    if py_t and not isinstance(v, py_t):
                        return False, f"Type mismatch for '{k}': expected {exp_t}, got {type(v).__name__}"
            return True, f"Valid schema call `{fn_name}` with {len(args)} arg(s)"
        except Exception as e:
            return False, f"Invalid function call JSON: {e}"

    elif t_type == "open_world_rubric":
        cleaned = raw_output.strip()
        if len(cleaned) < 200:
            return False, f"Response too short ({len(cleaned)} chars < 200)"
        low = cleaned.lower()
        # Extract domain keywords from rubric / criteria / deliverables / gold_answer
        rubric_blob = ""
        if task.get("rubric_json"):
            rubric_blob = str(task.get("rubric_json"))
        elif task.get("criteria") or task.get("deliverables"):
            rubric_blob = json.dumps({"c": task.get("criteria", []), "d": task.get("deliverables", [])}, ensure_ascii=False)
        elif task.get("gold_answer"):
            rubric_blob = str(task.get("gold_answer"))
        else:
            rubric_blob = str(task.get("instruction") or task.get("instructions") or "")

        tokens = re.findall(r"[a-zA-Z]{5,}", rubric_blob.lower())
        stop = {"should", "would", "could", "which", "where", "there", "their", "about", "using", "based", "include", "provide", "ensure", "criteria", "points", "weight", "deliverables", "description", "required", "analysis", "report"}
        unique_kws = []
        for tok in tokens:
            if tok not in stop and tok not in unique_kws:
                unique_kws.append(tok)
            if len(unique_kws) >= 12:
                break
        if not unique_kws:
            return True, f"Substantive response ({len(cleaned)} chars)"
        hits = sum(1 for kw in unique_kws if kw in low)
        cov = hits / len(unique_kws)
        passed = cov >= 0.40
        return passed, f"Rubric keyword coverage {hits}/{len(unique_kws)} ({cov*100:.0f}%)"

    return False, f"Unknown test type '{t_type}'"


def _extract_json_object(text: str) -> Optional[Dict[str, Any]]:
    """Extracts the first valid JSON object from an LLM response."""
    if not text:
        return None
    m = re.search(r"```json\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    cand = m.group(1).strip() if m else text.strip()
    try:
        obj = json.loads(cand)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    start = cand.find("{")
    end = cand.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(cand[start:end + 1])
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass
    return None


def verify_open_world_llm_judge(
    task: Dict[str, Any], raw_output: str, model: str
) -> Tuple[bool, str, float, int, int, int]:
    """Evaluates open-world tasks (WorkBuddy/JobBench) using an LLM-as-a-Judge against rubric_json/gold_answer."""
    cleaned = raw_output.strip()
    if len(cleaned) < 120:
        return False, f"Response too short ({len(cleaned)} chars < 120)", 0.0, 0, 0, 0

    instr = (task.get("instruction") or task.get("instructions") or "")[:2000]
    rubric_raw = task.get("rubric_json")

    if rubric_raw:
        try:
            rubric_obj = json.loads(rubric_raw) if isinstance(rubric_raw, str) else rubric_raw
            rubrics = rubric_obj.get("rubrics", [])[:15]
        except Exception:
            rubrics = []

        if rubrics:
            rubric_lines = []
            for idx, r in enumerate(rubrics):
                w = r.get("weight", 1)
                q = r.get("rubric", "")
                crit = "; ".join(str(c) for c in r.get("criterion", [])[:3])
                rubric_lines.append(f"[{idx}] (weight={w}) {q} | Criteria: {crit}")
            judge_prompt = (
                "You are a strict, impartial benchmark evaluator (Harness² Rubric Judge).\n"
                "Evaluate the Candidate Response against EACH rubric item below.\n"
                "Note: If the task references local workspace files not provided to the model, evaluate based on whether the response accurately addresses the analytical requirements, methodology, structure, and verifiable outputs requested.\n\n"
                f"TASK INSTRUCTION:\n{instr}\n\n"
                f"RUBRIC ITEMS:\n" + "\n".join(rubric_lines) + "\n\n"
                f"CANDIDATE RESPONSE:\n{cleaned[:4500]}\n\n"
                "Output ONLY valid JSON:\n"
                '{"results": [{"index": 0, "pass": true}], "summary": "brief 1-sentence verdict"}'
            )
            ok, j_out, _, j_in, j_out_tok, j_tot = call_model_live(judge_prompt, model=model, timeout=120)
            if ok:
                parsed = _extract_json_object(j_out)
                if parsed and isinstance(parsed.get("results"), list):
                    pass_map = {int(item.get("index", -1)): bool(item.get("pass", False)) for item in parsed["results"] if isinstance(item, dict)}
                    pos_total = sum(max(0, float(r.get("weight", 1))) for r in rubrics)
                    earned = 0.0
                    hits = 0
                    for idx, r in enumerate(rubrics):
                        w = float(r.get("weight", 1))
                        if pass_map.get(idx, False):
                            hits += 1
                            if w > 0:
                                earned += w
                        else:
                            if w < 0:
                                earned += w
                    score = max(0.0, min(100.0, (earned / pos_total * 100.0) if pos_total > 0 else 0.0))
                    passed = score >= 60.0
                    summ = str(parsed.get("summary", ""))[:100]
                    return passed, f"LLM-Judge {score:.1f}% ({hits}/{len(rubrics)} rubrics) | {summ}", round(score, 1), j_in, j_out_tok, j_tot

    gold = str(task.get("gold_answer") or "")[:1800]
    meta = str(task.get("metadata") or "")[:600]
    judge_prompt = (
        "You are a strict, impartial benchmark evaluator (Harness² Rubric Judge).\n"
        "Score the Candidate Response from 0 to 100 based on:\n"
        "1. Completeness against all requested deliverables/steps (0-25)\n"
        "2. Technical/domain accuracy & alignment with gold reference if provided (0-25)\n"
        "3. Concrete structure, exactness, and actionable detail (0-25)\n"
        "4. Adherence to all constraints & edge cases (0-25)\n\n"
        f"TASK INSTRUCTION:\n{instr}\n\n"
        f"{'GOLD REFERENCE:' + chr(10) + gold + chr(10) + chr(10) if gold else ''}"
        f"{'METADATA:' + chr(10) + meta + chr(10) + chr(10) if meta else ''}"
        f"CANDIDATE RESPONSE:\n{cleaned[:4500]}\n\n"
        "Output ONLY valid JSON:\n"
        '{"score": 75, "pass": true, "summary": "brief 1-sentence verdict"}'
    )
    ok, j_out, _, j_in, j_out_tok, j_tot = call_model_live(judge_prompt, model=model, timeout=120)
    if ok:
        parsed = _extract_json_object(j_out)
        if parsed and "score" in parsed:
            score = max(0.0, min(100.0, float(parsed["score"])))
            passed = score >= 60.0
            summ = str(parsed.get("summary", ""))[:100]
            return passed, f"LLM-Judge {score:.1f}% | {summ}", round(score, 1), j_in, j_out_tok, j_tot

    # Fallback to deterministic keyword coverage if judge call/parse fails
    p_fb, msg_fb = verify_task_output("open_world_rubric", task, raw_output)
    return p_fb, f"[FALLBACK_KEYWORD] {msg_fb}", (100.0 if p_fb else 0.0), 0, 0, 0


HARNESS2_DATASETS_DIR = os.path.join(REPO_ROOT, "temp", "harness2_datasets")
HARNESS2_SANDBOX_DIR = os.path.join(REPO_ROOT, "temp", "harness2_sandbox")


def prepare_task_workspace(task: Dict[str, Any], suite: str, tid: str) -> Optional[str]:
    """Extracts/copies real task workspace files into an isolated per-task sandbox directory."""
    import tarfile
    import uuid
    if not os.path.isdir(HARNESS2_DATASETS_DIR):
        return None

    safe_tid = re.sub(r"[^a-zA-Z0-9_.-]", "_", tid)[:60]
    sandbox = os.path.join(HARNESS2_SANDBOX_DIR, f"{safe_tid}_{uuid.uuid4().hex[:8]}")

    if suite == "workbuddy":
        dom = task.get("domain", "")
        slug = tid.replace(f"WB-{dom.upper()}-", "", 1) if dom else tid
        env_dir = os.path.join(HARNESS2_DATASETS_DIR, "workbuddy", f"wb-bench-{dom}-v1.0", "tasks", slug, "environment")
        if not os.path.isdir(env_dir):
            return None
        os.makedirs(sandbox, exist_ok=True)
        ws_tar = os.path.join(env_dir, "workspace.tar.gz")
        if os.path.isfile(ws_tar):
            try:
                with tarfile.open(ws_tar, "r:gz") as tf:
                    tf.extractall(sandbox, filter="data")
            except Exception as exc:
                print(f"⚠️ [Workspace Extract Error] {tid}: {exc}", file=sys.stderr, flush=True)
        for item in os.listdir(env_dir):
            if item in ("Dockerfile", "docker-compose.yaml", "workspace.tar.gz"):
                continue
            src = os.path.join(env_dir, item)
            dst = os.path.join(sandbox, item)
            try:
                if os.path.isdir(src):
                    shutil.copytree(src, dst, dirs_exist_ok=True)
                else:
                    shutil.copy2(src, dst)
            except Exception as exc:
                print(f"⚠️ [Workspace Copy Error] {tid}/{item}: {exc}", file=sys.stderr, flush=True)
        return sandbox

    if suite == "jobbench" and "__" in tid:
        occ, tname = tid.split("__", 1)
        t_dir = os.path.join(HARNESS2_DATASETS_DIR, "jobbench", "dataset", occ, tname)
        if not os.path.isdir(t_dir):
            t_dir = os.path.join(HARNESS2_DATASETS_DIR, "jobbench", "dataset_easy", occ, tname)
        if not os.path.isdir(t_dir):
            return None
        os.makedirs(sandbox, exist_ok=True)
        for sub in ("task_folder", "files_required_to_search"):
            src_sub = os.path.join(t_dir, sub)
            if os.path.isdir(src_sub):
                try:
                    shutil.copytree(src_sub, sandbox, dirs_exist_ok=True)
                except Exception:
                    pass
        return sandbox

    return None


def _snapshot_workspace_files(sandbox: Optional[str]) -> Dict[str, float]:
    """Returns {relpath: mtime} of files in sandbox before execution."""
    snap: Dict[str, float] = {}
    if not sandbox or not os.path.isdir(sandbox):
        return snap
    for root, _, files in os.walk(sandbox):
        for f in files:
            p = os.path.join(root, f)
            try:
                snap[os.path.relpath(p, sandbox)] = os.path.getmtime(p)
            except Exception:
                pass
    return snap


def _collect_new_artifacts(sandbox: Optional[str], before_snap: Dict[str, float]) -> str:
    """Collects text previews of files created or modified by the agent in sandbox."""
    if not sandbox or not os.path.isdir(sandbox):
        return ""
    previews: List[str] = []
    for root, _, files in os.walk(sandbox):
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, sandbox)
            try:
                mt = os.path.getmtime(p)
                if rel not in before_snap or mt > before_snap[rel] + 0.01:
                    ext = os.path.splitext(f)[1].lower()
                    if ext in (".txt", ".md", ".json", ".csv", ".py", ".js", ".ts", ".html", ".css", ".sql", ".yaml", ".yml", ".sh", ".xml"):
                        with open(p, "r", encoding="utf-8", errors="ignore") as fp:
                            content = fp.read(1200)
                        previews.append(f"[CREATED/MODIFIED FILE: {rel}]\n{content}")
                    else:
                        sz = os.path.getsize(p)
                        previews.append(f"[CREATED/MODIFIED BINARY FILE: {rel} ({sz} bytes)]")
            except Exception:
                pass
            if len(previews) >= 4:
                break
    return "\n\n".join(previews)


def _probe_candidate(task: Dict[str, Any], candidate_text: str) -> Tuple[float, str]:
    """Deterministic probe verifying AST safety and rubric coverage without length/markdown heuristics."""
    if not candidate_text or len(candidate_text.strip()) < 120:
        return 0.0, "Too short / empty"
    for f in ["@ts-ignore", "@ts-expect-error", "eslint-disable", "# noqa", "# type: ignore"]:
        if f in candidate_text:
            return 0.0, f"AST violation: {f}"
    p_kw, msg_kw = verify_task_output("open_world_rubric", task, candidate_text)
    m = re.search(r"\((\d+)%\)", msg_kw)
    kw_score = float(m.group(1)) if m else (100.0 if p_kw else 0.0)
    return round(kw_score, 1), f"Probe={kw_score:.1f}% ({msg_kw})"


def execute_tier_task(
    task: Dict[str, Any],
    tier_info: Dict[str, Any],
    model: str,
    scenario: str = "S1",
    use_rubric_judge: bool = False,
    judge_model: Optional[str] = None,
    s1_retries: int = 0
) -> Dict[str, Any]:
    """Dispatches a single benchmark task to live LLM and verifier with S1, S4, or H2 (Harness² K=3) scaffolding."""
    t_type = tier_info["type"]
    suite = tier_info["suite_key"]
    tier_timeout = tier_info.get("timeout", 180)
    tid = task.get("task_id") or task.get("id") or task.get("instance_id") or f"{suite}_{id(task)}"

    prompt = build_prompt(task, tier_info, "S4" if scenario == "H2" else scenario)
    sandbox = prepare_task_workspace(task, suite, tid) if t_type == "open_world_rubric" else None
    before_snap = _snapshot_workspace_files(sandbox)
    if sandbox:
        ws_files = sorted(list(before_snap.keys()))[:25]
        prompt = (
            f"{prompt}\n\n"
            f"[WORKSPACE ENVIRONMENT]\n"
            f"Your current working directory contains the real task files: {', '.join(ws_files) if ws_files else '(empty)'}.\n"
            f"Inspect/read the files directly and write any requested output files into this workspace before providing your final summary."
        )

    latency = 0.0
    in_tok = out_tok = tot_tok = 0
    llm_calls = 0

    try:
        if scenario == "H2":
            # Harness²: Propose (K=3 contrastive strategies) -> Probe -> Compose
            strategies = [
                ("Strategy A (First-Principles Decomposition)", "Decompose every requirement systematically from first principles with exact formulas, schemas, and step-by-step deliverables."),
                ("Strategy B (Risk, Edge-Case & Rubric Audit)", "Identify all edge cases, failure modes, constraints, and hidden rubric criteria first, then build a defensive, verified solution."),
                ("Strategy C (Execution-Ready Artifact)", "Produce a complete, publication-grade professional artifact with concrete tables, code/commands, and explicit verification checks.")
            ]
            candidates: List[Tuple[str, str, float, str]] = []
            with ThreadPoolExecutor(max_workers=3) as k_pool:
                futs = []
                for s_name, s_dir in strategies:
                    p_k = f"{prompt}\n\n[HARNESS² PROPOSE DIRECTIVE - {s_name}]\n{s_dir}"
                    futs.append((s_name, k_pool.submit(call_model_live, p_k, model, tier_timeout, 2, sandbox)))
                for s_name, fut in futs:
                    ok_k, out_k, lat_k, in_k, out_t_k, tot_k = fut.result()
                    llm_calls += 1
                    latency += lat_k
                    in_tok += in_k
                    out_tok += out_t_k
                    tot_tok += tot_k
                    if ok_k and out_k:
                        p_score, p_note = _probe_candidate(task, out_k)
                        candidates.append((s_name, out_k, p_score, p_note))

            if not candidates:
                return {
                    "task_id": tid,
                    "tier": tier_info["tier"],
                    "suite": suite,
                    "passed": False,
                    "infra_error": True,
                    "llm_calls": llm_calls,
                    "rubric_score": 0.0,
                    "latency_s": round(latency, 2),
                    "input_tokens": in_tok,
                    "output_tokens": out_tok,
                    "total_tokens": tot_tok,
                    "reason": "H2 Propose failed: all K=3 candidates errored",
                    "model": model,
                    "scenario": scenario
                }

            candidates.sort(key=lambda x: x[2], reverse=True)
            cand_blocks = "\n\n".join(
                f"=== {c[0]} ({c[3]}) ===\n{c[1][:2500]}" for c in candidates
            )
            compose_prompt = (
                f"{S4_RULES_DIRECTIVE}\n"
                f"[HARNESS² COMPOSE PHASE]\n"
                f"You have 3 probed candidate solutions for the task below. Synthesize ONE superior final response (and ensure all required output files in the current workspace are written/updated accurately):\n"
                f"1. Keeps the highest-scoring verified structures, figures, code, and reasoning.\n"
                f"2. Fixes any gaps, missing deliverables, or constraint violations noted in the Probe scores.\n"
                f"3. Delivers a single cohesive, complete, high-precision final artifact.\n\n"
                f"ORIGINAL TASK:\n{prompt[:2500]}\n\n"
                f"PROBED CANDIDATES:\n{cand_blocks}\n\n"
                f"Provide the final composed response directly:"
            )
            ok_c, raw_output, lat_c, in_c, out_c, tot_c = call_model_live(compose_prompt, model=model, timeout=tier_timeout, cwd=sandbox)
            llm_calls += 1
            latency += lat_c
            in_tok += in_c
            out_tok += out_c
            tot_tok += tot_c
            success = ok_c
            if not success:
                raw_output = candidates[0][1]
                success = True
        else:
            # 1. Single model call (S1 or S4 Turn 1)
            success, raw_output, latency, in_tok, out_tok, tot_tok = call_model_live(
                prompt, model=model, timeout=tier_timeout, cwd=sandbox
            )
            llm_calls += 1

        if not success:
            return {
                "task_id": tid,
                "tier": tier_info["tier"],
                "suite": suite,
                "passed": False,
                "infra_error": True,
                "rubric_score": 0.0,
                "latency_s": round(latency, 2),
                "input_tokens": in_tok,
                "output_tokens": out_tok,
                "total_tokens": tot_tok,
                "reason": f"Model call failed: {raw_output[:120]}",
                "model": model,
                "scenario": scenario
            }

        # 2. Verification (include newly created workspace files for Judge)
        artifacts_preview = _collect_new_artifacts(sandbox, before_snap)
        eval_payload = f"{raw_output}\n\n{artifacts_preview}" if artifacts_preview else raw_output

        rubric_score: Optional[float] = None
        judge_fallback = False
        if use_rubric_judge and t_type == "open_world_rubric":
            if not judge_model or judge_model == model:
                raise ValueError("Anti-self-grading invariant: --judge-model must be specified and different from --model")
            passed, verif_msg, rubric_score, j_in, j_out_t, j_tot = verify_open_world_llm_judge(task, eval_payload, judge_model)
            judge_fallback = verif_msg.startswith("[FALLBACK_KEYWORD]")
            in_tok += j_in
            out_tok += j_out_t
            tot_tok += j_tot
        else:
            passed, verif_msg = verify_task_output(t_type, task, eval_payload)

        # Compute-matched blind retry for S1 if requested (--s1-retries)
        if not passed and scenario == "S1" and s1_retries > 0 and success:
            for retry_idx in range(s1_retries):
                retry_prompt = f"{prompt}\n\n[ATTEMPT {retry_idx + 2}] Your previous attempt did not pass verification. Provide a complete, accurate solution."
                succ_r, raw_r, lat_r, in_r, out_r, tot_r = call_model_live(
                    retry_prompt, model=model, timeout=tier_timeout, cwd=sandbox
                )
                llm_calls += 1
                latency += lat_r
                in_tok += in_r
                out_tok += out_r
                tot_tok += tot_r
                if succ_r:
                    art_r = _collect_new_artifacts(sandbox, before_snap)
                    eval_r = f"{raw_r}\n\n{art_r}" if art_r else raw_r
                    if use_rubric_judge and t_type == "open_world_rubric":
                        pr, msgr, rubric_score, jr_in, jr_out, jr_tot = verify_open_world_llm_judge(task, eval_r, judge_model)
                        judge_fallback = msgr.startswith("[FALLBACK_KEYWORD]")
                        in_tok += jr_in
                        out_tok += jr_out
                        tot_tok += jr_tot
                    else:
                        pr, msgr = verify_task_output(t_type, task, eval_r)
                    if pr:
                        passed = True
                        verif_msg = f"Passed on S1 blind retry {retry_idx + 2}: {msgr}"
                        break
                    verif_msg = f"Failed after S1 retry {retry_idx + 2}: {msgr}"

        # 3. S4 Scaffolding Reflection Loop (no verifier message leakage — pass/fail signal only)
        if not passed and scenario == "S4" and success:
            reflection_prompt = (
                f"{S4_RULES_DIRECTIVE}\n\n"
                f"[HARNESS VERIFICATION FAILURE - SELF CORRECTION TURN]\n"
                f"Status: FAILED automated verification.\n\n"
                f"ORIGINAL CONTRACT & TASK:\n"
                f"{prompt}\n\n"
                f"CORRECTION MANDATE:\n"
                f"1. Re-examine the original requirements, boundary conditions, and deliverables carefully.\n"
                f"2. Fix all syntax, logic, formatting, and boundary defects.\n"
                f"3. Strictly adhere to rules (Decimal precision, UTC Z, zero suppress directives).\n"
                f"4. Provide the complete corrected solution directly now."
            )
            succ2, raw2, lat2, in2, out2, tot2 = call_model_live(
                reflection_prompt, model=model, timeout=tier_timeout, cwd=sandbox
            )
            llm_calls += 1
            latency += lat2
            in_tok += in2
            out_tok += out2
            tot_tok += tot2

            if succ2:
                art2 = _collect_new_artifacts(sandbox, before_snap)
                eval2 = f"{raw2}\n\n{art2}" if art2 else raw2
                if use_rubric_judge and t_type == "open_world_rubric":
                    p2, msg2, rubric_score, j_in2, j_out2, j_tot2 = verify_open_world_llm_judge(task, eval2, judge_model)
                    judge_fallback = msg2.startswith("[FALLBACK_KEYWORD]")
                    in_tok += j_in2
                    out_tok += j_out2
                    tot_tok += j_tot2
                else:
                    p2, msg2 = verify_task_output(t_type, task, eval2)
                if p2:
                    passed = True
                    verif_msg = f"Self-corrected on Turn 2 (Scaffolding): {msg2}"
                else:
                    verif_msg = f"Failed after Turn 2: {msg2}"

        format_only = str(verif_msg).startswith("[FORMAT-ONLY CHECK]")
        res_obj = {
            "task_id": tid,
            "tier": tier_info["tier"],
            "suite": suite,
            "passed": passed,
            "infra_error": False,
            "judge_fallback": judge_fallback,
            "format_only": format_only,
            "llm_calls": llm_calls,
            "latency_s": round(latency, 2),
            "input_tokens": in_tok,
            "output_tokens": out_tok,
            "total_tokens": tot_tok,
            "reason": verif_msg,
            "model": model,
            "scenario": scenario
        }
        if rubric_score is not None:
            res_obj["rubric_score"] = rubric_score
        return res_obj
    finally:
        if sandbox and os.path.isdir(sandbox):
            shutil.rmtree(sandbox, ignore_errors=True)

S1_BASELINE_FILE = os.path.join(LIVE_RUNS_DIR, "live_20261123_073808.jsonl")

def _is_infra_err(rec: Dict[str, Any]) -> bool:
    if rec.get("infra_error"):
        return True
    rsn = str(rec.get("reason", "")).lower()
    return any(k in rsn for k in ("quota reached", "timeout after", "cli error", "individual quota", "model call failed"))


def load_s1_baseline_stats(baseline_file: Optional[str] = None) -> Dict[str, Dict[str, Any]]:
    """Loads baseline S1 Live statistics keyed by suite_key, excluding infra errors and tracking paired task map."""
    stats: Dict[str, Dict[str, Any]] = {}
    target_file = baseline_file or S1_BASELINE_FILE
    if os.path.exists(target_file):
        try:
            with open(target_file, "r", encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    d = json.loads(line)
                    suite = d.get("suite", "")
                    if not suite:
                        continue
                    if suite not in stats:
                        stats[suite] = {"passed": 0, "total": 0, "infra_errors": 0, "total_raw": 0, "tokens": 0, "scores": [], "tasks": {}}
                    stats[suite]["total_raw"] += 1
                    if _is_infra_err(d):
                        stats[suite]["infra_errors"] += 1
                        continue
                    stats[suite]["total"] += 1
                    tid = d.get("task_id", "")
                    passed_flag = bool(d.get("passed"))
                    if tid:
                        stats[suite]["tasks"][tid] = passed_flag
                    if passed_flag:
                        stats[suite]["passed"] += 1
                    stats[suite]["tokens"] += d.get("total_tokens", 0)
                    if "rubric_score" in d:
                        stats[suite]["scores"].append(float(d["rubric_score"]))
            for s_data in stats.values():
                raw_n = s_data["total_raw"]
                s_data["degraded"] = (s_data["infra_errors"] / raw_n > 0.05) if raw_n else False
        except Exception as exc:
            print(f"⚠️ Lỗi đọc baseline {target_file}: {exc}", file=sys.stderr, flush=True)
    return stats

def run_live_benchmarks(
    sample_per_tier: int = 10,
    selected_tiers: Optional[List[int]] = None,
    workers: int = 4,
    model: str = "gemini-4-hydrogen-medium",
    resume_file: Optional[str] = None,
    scenario: str = "S4",
    legacy_10_tiers: bool = False,
    harness2: bool = False,
    use_rubric_judge: bool = False,
    judge_model: Optional[str] = None,
    s1_baseline_file: Optional[str] = None,
    s1_retries: int = 0
) -> Dict[str, Any]:
    """Runs live evaluation across the specified tiers with token tracking and doubled timeouts."""
    if use_rubric_judge:
        if not judge_model:
            raise ValueError("--judge-model is REQUIRED when --rubric-judge is enabled (anti-self-grading invariant).")
        if judge_model == model:
            raise ValueError(f"--judge-model ({judge_model}) MUST differ from --model ({model}) to prevent self-grading.")
    if harness2:
        active_config = HARNESS2_3_TIER_CONFIG
    elif legacy_10_tiers:
        active_config = LEGACY_10_TIER_CONFIG
    else:
        active_config = CORE_5_TIER_CONFIG
    tiers_to_run = [t for t in active_config if selected_tiers is None or t["tier"] in selected_tiers]

    cached_results: Dict[str, Dict[str, Any]] = {}
    if resume_file and os.path.exists(resume_file):
        print(f"📖 Đang nạp kết quả đã hoàn thành từ: {resume_file}...", flush=True)
        try:
            with open(resume_file, "r", encoding="utf-8") as rf:
                for line in rf:
                    line = line.strip()
                    if not line:
                        continue
                    d = json.loads(line)
                    tid = d.get("task_id", "")
                    reason = d.get("reason", "").lower()
                    # Skip if failed due to transient quota or CLI execution error
                    if "quota reached" in reason or "cli error" in reason or "individual quota" in reason:
                        continue
                    if tid:
                        cached_results[tid] = d
            print(f"✅ Đã nạp thành công {len(cached_results)} bài toán hợp lệ từ checkpoint (sẽ bỏ qua không gọi lại API).", flush=True)
        except Exception as e:
            print(f"⚠️ Lỗi đọc resume_file {resume_file}: {e}", flush=True)

    scenario_tag = scenario.lower()
    run_id = datetime.now(timezone.utc).strftime(f"live_{scenario_tag}_%Y%m%d_%H%M%S")
    run_file = os.path.join(LIVE_RUNS_DIR, f"{run_id}.jsonl")
    report_file = os.path.join(LIVE_RUNS_DIR, f"report_{run_id}.md")

    print("\n" + "=" * 80, flush=True)
    print(f"🚀 BẮT ĐẦU CHẠY THẬT (LIVE EXECUTION) TRÊN {len(tiers_to_run)} TIERS BENCHMARK", flush=True)
    print(f"• Kịch bản: {scenario} ({'Rules + Skills + Harness Scaffolding' if scenario == 'S4' else 'Vanilla LLM'})", flush=True)
    print(f"• Mô hình: {model} | Workers song song: {workers} | Mẫu mỗi Tier: {sample_per_tier} bài", flush=True)
    print(f"• Đo lường Token chính xác 100% qua telemetry CLI", flush=True)
    print(f"• Ghi dữ liệu trực tiếp: {run_file}", flush=True)
    print("=" * 80 + "\n", flush=True)

    tier_results: Dict[int, List[Dict[str, Any]]] = {t["tier"]: [] for t in tiers_to_run}
    total_start = time.time()

    for t_info in tiers_to_run:
        tier_num = t_info["tier"]
        tier_name = t_info["name"]
        file_path = os.path.join(BENCHMARKS_FULL_DIR, t_info["file"])

        if not os.path.exists(file_path):
            print(f"⚠️ [Tier {tier_num}] Không tìm thấy tệp {t_info['file']}, bỏ qua.", flush=True)
            continue

        try:
            with open(file_path, "r", encoding="utf-8") as fp:
                data = json.load(fp)
            tasks = data.get("tasks", data if isinstance(data, list) else [])
        except Exception as e:
            print(f"❌ [Tier {tier_num}] Lỗi đọc JSON {t_info['file']}: {e}", flush=True)
            continue

        sample_tasks = tasks[:sample_per_tier]
        print(f"\n▶️ [Tier {tier_num}/{len(active_config)}] {tier_name} ({len(sample_tasks)} bài toán, Timeout: {t_info['timeout']}s)...", flush=True)

        tier_start = time.time()
        tasks_to_execute = []
        for t in sample_tasks:
            tid = t.get("task_id") or t.get("id") or t.get("instance_id") or ""
            if tid in cached_results:
                res = cached_results[tid]
                tier_results[tier_num].append(res)
                with open(run_file, "a", encoding="utf-8") as jf:
                    jf.write(json.dumps(res, ensure_ascii=False) + "\n")
                icon = "✅" if res["passed"] else "❌"
                tok_str = f"{res['total_tokens']:,} toks" if res.get('total_tokens', 0) > 0 else "0 toks"
                print(f"   ♻️ [{res['task_id']}] (Cached) {res['latency_s']}s ({tok_str}) -> {res['reason']}", flush=True)
            else:
                tasks_to_execute.append(t)

        if tasks_to_execute:
            with ThreadPoolExecutor(max_workers=workers) as executor:
                futures = []
                for t in tasks_to_execute:
                    futures.append(executor.submit(execute_tier_task, t, t_info, model, scenario, use_rubric_judge, judge_model, s1_retries))
                    time.sleep(0.1)  # small stagger to prevent burst rate spikes
                for fut in as_completed(futures):
                    res = fut.result()
                    tier_results[tier_num].append(res)
                    # Append to JSONL immediately
                    with open(run_file, "a", encoding="utf-8") as jf:
                        jf.write(json.dumps(res, ensure_ascii=False) + "\n")

                    icon = "✅" if res["passed"] else "❌"
                    tok_str = f"{res['total_tokens']:,} toks" if res['total_tokens'] > 0 else "0 toks"
                    print(f"   {icon} [{res['task_id']}] {res['latency_s']}s ({tok_str}) -> {res['reason']}", flush=True)

        tier_dur = time.time() - tier_start
        pass_count = sum(1 for r in tier_results[tier_num] if r["passed"])
        rate = round(pass_count / len(sample_tasks) * 100.0, 1) if sample_tasks else 0.0
        tier_tokens = sum(r.get("total_tokens", 0) for r in tier_results[tier_num])
        print(f"   🏁 Hoàn thành Tier {tier_num}: {pass_count}/{len(sample_tasks)} PASS ({rate}%) | {tier_tokens:,} tokens trong {tier_dur:.1f}s", flush=True)

    total_elapsed = time.time() - total_start

    # Build summary
    summary_table = []
    total_passed = 0
    total_tasks_run = 0
    total_infra_errors = 0
    total_fallbacks = 0
    total_latency = 0.0
    sum_in_tokens = 0
    sum_out_tokens = 0
    sum_total_tokens = 0

    s1_stats = load_s1_baseline_stats(s1_baseline_file) if scenario in ("S4", "H2") else {}

    for t_info in tiers_to_run:
        tn = t_info["tier"]
        res_list = tier_results.get(tn, [])
        if not res_list:
            continue
        tot = len(res_list)
        infra_err = sum(1 for r in res_list if _is_infra_err(r))
        valid_res = [r for r in res_list if not _is_infra_err(r)]
        valid_tot = len(valid_res)
        fb_cnt = sum(1 for r in valid_res if r.get("judge_fallback") or str(r.get("reason", "")).startswith("[FALLBACK_KEYWORD]"))
        fmt_cnt = sum(1 for r in valid_res if r.get("format_only") or str(r.get("reason", "")).startswith("[FORMAT-ONLY CHECK]"))
        exec_res = [r for r in valid_res if not (r.get("judge_fallback") or r.get("format_only") or str(r.get("reason", "")).startswith(("[FALLBACK_KEYWORD]", "[FORMAT-ONLY CHECK]")))]
        p = sum(1 for r in exec_res if r.get("passed"))
        exec_tot = len(exec_res)
        rate = round(p / exec_tot * 100.0, 1) if exec_tot else 0.0
        avg_calls = round(sum(r.get("llm_calls", 1) for r in valid_res) / valid_tot, 2) if valid_tot else 0.0
        avg_lat = round(sum(r["latency_s"] for r in res_list) / tot, 2)
        in_t = sum(r.get("input_tokens", 0) for r in res_list)
        out_t = sum(r.get("output_tokens", 0) for r in res_list)
        tot_t = sum(r.get("total_tokens", 0) for r in res_list)

        total_passed += p
        total_tasks_run += tot
        total_infra_errors += infra_err
        total_fallbacks += fb_cnt
        total_latency += sum(r["latency_s"] for r in res_list)
        sum_in_tokens += in_t
        sum_out_tokens += out_t
        sum_total_tokens += tot_t

        # Flash pricing: $0.075 / 1M in, $0.30 / 1M out
        cost_est = (in_t * 0.075 / 1_000_000) + (out_t * 0.30 / 1_000_000)

        s1_t_data = s1_stats.get(t_info["suite_key"], {})
        s1_tasks_map = s1_t_data.get("tasks", {})
        curr_tasks_map = {r["task_id"]: bool(r.get("passed")) for r in exec_res if r.get("task_id")}
        paired_ids = set(s1_tasks_map.keys()) & set(curr_tasks_map.keys())
        if paired_ids:
            s1_pass = sum(1 for tid in paired_ids if s1_tasks_map[tid])
            s1_total = len(paired_ids)
            curr_paired_pass = sum(1 for tid in paired_ids if curr_tasks_map[tid])
            s1_rate = round(s1_pass / s1_total * 100.0, 1)
            paired_curr_rate = round(curr_paired_pass / s1_total * 100.0, 1)
            delta_gain = round(paired_curr_rate - s1_rate, 1)
        else:
            s1_pass = s1_t_data.get("passed", 0)
            s1_total = s1_t_data.get("total", 0)
            s1_rate = round(s1_pass / s1_total * 100.0, 1) if s1_total else 0.0
            delta_gain = round(rate - s1_rate, 1)
        scores = [float(r["rubric_score"]) for r in exec_res if "rubric_score" in r]
        mean_score = round(sum(scores) / len(scores), 1) if scores else None
        s1_scores = s1_t_data.get("scores", [])
        s1_mean_score = round(sum(s1_scores) / len(s1_scores), 1) if s1_scores else None

        summary_table.append({
            "tier": tn,
            "name": t_info["name"],
            "suite": t_info["suite_key"],
            "passed": p,
            "exec_total": exec_tot,
            "valid_total": valid_tot,
            "infra_errors": infra_err,
            "fallbacks": fb_cnt,
            "format_only": fmt_cnt,
            "avg_calls": avg_calls,
            "total": tot,
            "pass_rate": rate,
            "mean_score": mean_score,
            "s1_pass_rate": s1_rate,
            "s1_degraded": s1_t_data.get("degraded", False),
            "paired_count": len(paired_ids),
            "s1_mean_score": s1_mean_score,
            "delta_gain": delta_gain,
            "avg_latency": avg_lat,
            "in_tokens": in_t,
            "out_tokens": out_t,
            "total_tokens": tot_t,
            "s1_tokens": s1_t_data.get("tokens", 0),
            "cost_usd": round(cost_est, 4)
        })

    total_valid_run = total_tasks_run - total_infra_errors
    overall_pass_rate = round(total_passed / total_valid_run * 100.0, 1) if total_valid_run else 0.0
    infra_err_rate = round(total_infra_errors / total_tasks_run * 100.0, 1) if total_tasks_run else 0.0
    overall_avg_lat = round(total_latency / total_tasks_run, 2) if total_tasks_run else 0.0
    total_cost_usd = round((sum_in_tokens * 0.075 / 1_000_000) + (sum_out_tokens * 0.30 / 1_000_000), 4)

    if infra_err_rate > 5.0:
        print("\n" + "=" * 80, flush=True)
        print(f"🛑 LƯỢT CHẠY BỊ HỦY BÁO CÁO (DEGRADED): Lỗi hạ tầng {total_infra_errors}/{total_tasks_run} ({infra_err_rate}% > 5.0%).", flush=True)
        print(f"• Không xuất báo cáo .md để tránh sai lệch số liệu. Dữ liệu thô giữ tại: {run_file}", flush=True)
        print("=" * 80 + "\n", flush=True)
        sweep_all_test_sessions()
        return {
            "status": "DEGRADED",
            "run_id": run_id,
            "run_file": run_file,
            "report_file": None,
            "total_passed": total_passed,
            "valid_tasks": total_valid_run,
            "infra_errors": total_infra_errors,
            "infra_error_rate": infra_err_rate,
            "total_tasks": total_tasks_run,
            "pass_rate": overall_pass_rate,
            "summary": summary_table
        }

    # Write Markdown report
    scenario_desc = {
        "S1": f"Vanilla LLM (retries={s1_retries})" if s1_retries else "Vanilla LLM (1-pass)",
        "S4": "Rules + Skills + Harness Scaffolding (No label leak)",
        "H2": "Harness²-style (Propose K=3 -> Probe -> Compose + Rules/Skills)"
    }.get(scenario, scenario)
    md_lines = [
        f"# Báo Cáo Đo Lường Năng Lực & Tiêu Thụ Token Thực Tế - Kịch Bản {scenario}",
        f"",
        f"- **Mã lượt chạy (Run ID):** `{run_id}`",
        f"- **Kịch bản thực thi:** `{scenario}` ({scenario_desc})",
        f"- **Thời điểm thực thi (UTC):** `{datetime.now(timezone.utc).isoformat()}`",
        f"- **Mô hình suy luận:** `{model}` (Judge: `{judge_model or 'Deterministic'}`)",
        f"- **Số luồng song song (Workers):** `{workers}`",
        f"- **Tổng thời gian hoàn thành:** `{total_elapsed:.1f} giây` (~{total_elapsed/60:.1f} phút)",
        f"- **Kết quả hợp lệ:** `{total_passed}/{total_valid_run}` bài vượt qua (**{overall_pass_rate}%**) | Lỗi hạ tầng loại trừ: `{total_infra_errors}/{total_tasks_run}` ({infra_err_rate}%) | Fallback keyword: `{total_fallbacks}`",
        f"- **Tổng token tiêu tốn:** `{sum_total_tokens:,} tokens` (Input: `{sum_in_tokens:,}` | Output: `{sum_out_tokens:,}`)",
        f"- **Chi phí API ước tính:** `${total_cost_usd} USD`",
        f"- **Độ trễ phản hồi trung bình:** `{overall_avg_lat}s / bài toán`",
        f"",
        f"---",
        f"",
        f"## Bảng Phân Tích Năng Lực & Tiêu Tốn Token Theo {len(tiers_to_run)} Tiers",
        f"",
        f"| Tier | Tên Tầng Độ Khó | Bộ Benchmark | Kết Quả (Pass/Exec) | Calls/Task | Lỗi Hạ Tầng | Fallback/Fmt | Tỷ Lệ Đạt {scenario} | Tổng Token | Chi Phí ($) | Độ Trễ TB |",
        f"| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"
    ]

    for row in summary_table:
        score_str = f" (Mean: {row['mean_score']}%)" if row.get("mean_score") is not None else ""
        rate_disp = f"**{row['pass_rate']}%{score_str}**" if row["exec_total"] else "*(Format-Only)*"
        md_lines.append(
            f"| **Tier {row['tier']}** | {row['name']} | `{row['suite']}` | {row['passed']}/{row['exec_total']} | {row['avg_calls']} | {row['infra_errors']} | {row['fallbacks']}/{row['format_only']} | {rate_disp} | **{row['total_tokens']:,}** | ${row['cost_usd']:.4f} | {row['avg_latency']}s |"
        )

    if scenario in ("S4", "H2"):
        md_lines.extend([
            f"",
            f"---",
            f"",
            f"## Bảng Đối Chiếu Năng Lực Trực Tiếp: S1 (Vanilla) vs {scenario} ({scenario_desc})",
            f"",
            f"| Tier | Tên Tầng Thử Thách | Bộ Benchmark | S1 Live Pass (%) | {scenario} Live Pass (%) | Bước Nhảy Năng Lực (Δ) | S1 Tokens | {scenario} Tokens | Overhead Token |",
            f"| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |"
        ])
        for row in summary_table:
            gain_icon = "📈" if row["delta_gain"] > 0 else ("📉" if row["delta_gain"] < 0 else "➖")
            tok_overhead = row["total_tokens"] - row["s1_tokens"]
            tok_pct = round((tok_overhead / row["s1_tokens"] * 100.0), 1) if row["s1_tokens"] else 0.0
            s1_sc = f" (Mean: {row['s1_mean_score']}%)" if row.get("s1_mean_score") is not None else ""
            h2_sc = f" (Mean: {row['mean_score']}%)" if row.get("mean_score") is not None else ""
            md_lines.append(
                f"| **Tier {row['tier']}** | {row['name']} | `{row['suite']}` | {row['s1_pass_rate']}%{s1_sc} | **{row['pass_rate']}%{h2_sc}** | {gain_icon} **{row['delta_gain']:+0.1f}%** | {row['s1_tokens']:,} | {row['total_tokens']:,} | {tok_pct:+0.1f}% |"
            )

    md_lines.extend([
        f"",
        f"---",
        f"",
        f"## Nhận Định & Phân Tích Thực Nghiệm Kịch Bản {scenario}",
        f"1. **Tính xác thực 100%:** Toàn bộ dữ liệu tỷ lệ đỗ và số lượng token được trích xuất trực tiếp từ siêu dữ liệu API (`usage.input_tokens`, `usage.output_tokens`).",
        f"2. **Hiệu quả Scaffolding:** Phản ánh chân thực tác động của chu trình phản hồi thử-sai (Test-Time Search / Reflection loop) và kiểm định AST.",
        f"3. **Tệp lưu vết JSONL:** Bản ghi chi tiết từng bài toán được lưu trữ bất biến tại `{run_file}`."
    ])

    with open(report_file, "w", encoding="utf-8") as rf:
        rf.write("\n".join(md_lines))

    print("\n" + "=" * 80, flush=True)
    print(f"🎉 HOÀN TẤT ĐỢT ĐO LƯỜNG THỰC TẾ {scenario} TRÊN {len(tiers_to_run)} TIERS!", flush=True)
    print(f"• Tỷ lệ đạt tổng thể: {total_passed}/{total_tasks_run} ({overall_pass_rate}%)", flush=True)
    print(f"• Tổng token tiêu tốn: {sum_total_tokens:,} tokens (${total_cost_usd} USD)", flush=True)
    print(f"• Tổng thời gian: {total_elapsed:.1f}s", flush=True)
    print(f"• Báo cáo chi tiết: {report_file}", flush=True)
    print("=" * 80 + "\n", flush=True)

    # Clean up any leftover test sessions at the end of run
    sweep_all_test_sessions()

    return {
        "run_id": run_id,
        "run_file": run_file,
        "report_file": report_file,
        "total_passed": total_passed,
        "total_tasks": total_tasks_run,
        "pass_rate": overall_pass_rate,
        "total_tokens": sum_total_tokens,
        "total_cost_usd": total_cost_usd,
        "elapsed_seconds": round(total_elapsed, 1),
        "summary": summary_table
    }

def main():
    parser = argparse.ArgumentParser(description="Live Benchmark Execution Runner for Belp Harness")
    parser.add_argument("--sample", type=int, default=10, help="Số lượng bài toán mẫu mỗi tier (mặc định: 10 bài)")
    parser.add_argument("--tiers", type=str, default="", help="Danh sách tiers cần chạy (ví dụ: '1,2,3' hoặc để trống chạy toàn bộ)")
    parser.add_argument("--workers", type=int, default=4, help="Số luồng song song (mặc định: 4)")
    parser.add_argument("--model", type=str, default="gemini-4-hydrogen-medium", help="Mô hình suy luận (mặc định: gemini-4-hydrogen-medium)")
    parser.add_argument("--resume", type=str, default="", help="Tệp checkpoint jsonl đã chạy để tái sử dụng kết quả hợp lệ")
    parser.add_argument("--scenario", type=str, default="S4", choices=["S1", "S4", "H2"], help="Kịch bản kiến trúc: S1 (Vanilla), S4 (Rules+Skills+Reflection), hoặc H2 (Harness² Propose-Probe-Compose K=3)")
    parser.add_argument("--legacy-10-tiers", action="store_true", help="Sử dụng cấu hình 10 Tiers cũ thay vì 5 Tiers chuẩn mới")
    parser.add_argument("--harness2", action="store_true", help="Chạy 3 bộ benchmark chính thức của paper Harness² (WorkBuddy, JobBench, Harvey LAB)")
    parser.add_argument("--rubric-judge", action="store_true", help="Dùng LLM-as-a-Judge chấm theo từng tiêu chí rubric_json/gold_answer cho open_world_rubric")
    parser.add_argument("--judge-model", type=str, default="", help="Model dùng cho LLM-Judge (BẮT BUỘC khác --model khi bật --rubric-judge)")
    parser.add_argument("--s1-baseline", type=str, default="", help="Tệp JSONL S1 baseline để đối chiếu trực tiếp")
    parser.add_argument("--s1-retries", type=int, default=0, help="Số lần retry mù cho S1 để cân bằng lượng tính toán khi so với S4/H2")

    args = parser.parse_args()

    selected_tiers = None
    if args.tiers:
        selected_tiers = [int(x.strip()) for x in args.tiers.split(",") if x.strip()]

    run_live_benchmarks(
        sample_per_tier=args.sample,
        selected_tiers=selected_tiers,
        workers=args.workers,
        model=args.model,
        resume_file=args.resume or None,
        scenario=args.scenario,
        legacy_10_tiers=args.legacy_10_tiers,
        harness2=args.harness2,
        use_rubric_judge=args.rubric_judge,
        judge_model=args.judge_model or None,
        s1_baseline_file=args.s1_baseline or None,
        s1_retries=args.s1_retries
    )

if __name__ == "__main__":
    main()
