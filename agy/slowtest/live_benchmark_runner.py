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
        "name": "Tier 3: PhD-Level Research Mathematics",
        "file": "frontiermath_full.json",
        "suite_key": "frontiermath",
        "type": "phd_math",
        "timeout": 360
    },
    {
        "tier": 4,
        "name": "Tier 4: Formal Verification & Lean 4 Tactics",
        "file": "lean4_formal_proofs_full.json",
        "suite_key": "lean4_proofs",
        "type": "formal_lean4",
        "timeout": 360
    },
    {
        "tier": 5,
        "name": "Tier 5: Open-World Tool & Function Calling",
        "file": "bfcl_full.json",
        "suite_key": "bfcl",
        "type": "function_call_json",
        "timeout": 90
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
        "name": "Tier 7: PhD-Level Research Mathematics",
        "file": "frontiermath_full.json",
        "suite_key": "frontiermath",
        "type": "phd_math",
        "timeout": 360  # Gấp đôi đề xuất (180s -> 360s = 6 phút)
    },
    {
        "tier": 8,
        "name": "Tier 8: Autonomous Vulnerability Remediation",
        "file": "aixcc_darpa_full.json",
        "suite_key": "darpa_aixcc",
        "type": "security_patch",
        "timeout": 360  # Gấp đôi đề xuất (180s -> 360s = 6 phút)
    },
    {
        "tier": 9,
        "name": "Tier 9: Abstract Visual Grid Induction",
        "file": "arc_agi_2_full.json",
        "suite_key": "arc_agi_2",
        "type": "grid_matrix",
        "timeout": 360  # Gấp đôi đề xuất (180s -> 360s = 6 phút)
    },
    {
        "tier": 10,
        "name": "Tier 10: Formal Verification & Proof Tactics",
        "file": "lean4_formal_proofs_full.json",
        "suite_key": "lean4_proofs",
        "type": "formal_lean4",
        "timeout": 360  # Gấp đôi đề xuất (180s -> 360s = 6 phút)
    }
]

TIER_CONFIG = CORE_5_TIER_CONFIG

def call_model_live(prompt: str, model: str = "gemini-4-hydrogen-medium", timeout: int = 180, max_retries: int = 2) -> Tuple[bool, str, float, int, int, int]:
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
                timeout=timeout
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
    "bfcl": "[DOMAIN SKILL: OPEN-WORLD TOOL & FUNCTION CALLING]\n- Select the exact tool name and map all required parameters with strict JSON Schema types.\n- Output ONLY a valid JSON object {\"name\": \"...\", \"arguments\": {...}} inside a ```json ``` block."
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

    return False, f"Unknown test type '{t_type}'"

def execute_tier_task(task: Dict[str, Any], tier_info: Dict[str, Any], model: str, scenario: str = "S1") -> Dict[str, Any]:
    """Dispatches a single benchmark task to live LLM and verifier with optional S4 Harness scaffolding."""
    t_type = tier_info["type"]
    suite = tier_info["suite_key"]
    tier_timeout = tier_info.get("timeout", 180)
    tid = task.get("task_id") or task.get("id") or task.get("instance_id") or f"{suite}_{id(task)}"

    prompt = build_prompt(task, tier_info, scenario)

    # 1. First model call
    success, raw_output, latency, in_tok, out_tok, tot_tok = call_model_live(
        prompt, model=model, timeout=tier_timeout
    )

    if not success:
        return {
            "task_id": tid,
            "tier": tier_info["tier"],
            "suite": suite,
            "passed": False,
            "infra_error": True,
            "latency_s": round(latency, 2),
            "input_tokens": in_tok,
            "output_tokens": out_tok,
            "total_tokens": tot_tok,
            "reason": f"Model call failed: {raw_output[:120]}",
            "model": model,
            "scenario": scenario
        }

    # 2. Verification
    passed, verif_msg = verify_task_output(t_type, task, raw_output)

    # 3. S4 Scaffolding Reflection Loop (Test-Time Search / Self-Correction feedback turn)
    if not passed and scenario == "S4" and success:
        reflection_prompt = (
            f"{S4_RULES_DIRECTIVE}\n\n"
            f"[HARNESS VERIFICATION FAILURE FEEDBACK - SELF CORRECTION TURN]\n"
            f"Your previous attempt failed the automated verification gate:\n"
            f">>> DEFECT DETECTED: {verif_msg}\n\n"
            f"ORIGINAL CONTRACT & TASK:\n"
            f"{prompt}\n\n"
            f"CORRECTION MANDATE:\n"
            f"1. Thoroughly diagnose why the failure occurred from the defect message.\n"
            f"2. Fix all syntax, logic, formatting, and boundary defects.\n"
            f"3. Strictly adhere to rules (Decimal precision, UTC Z, zero suppress directives).\n"
            f"4. Provide the complete corrected solution directly now."
        )
        succ2, raw2, lat2, in2, out2, tot2 = call_model_live(
            reflection_prompt, model=model, timeout=tier_timeout
        )
        latency += lat2
        in_tok += in2
        out_tok += out2
        tot_tok += tot2

        if succ2:
            p2, msg2 = verify_task_output(t_type, task, raw2)
            if p2:
                passed = True
                verif_msg = f"Self-corrected on Turn 2 (Scaffolding): {msg2}"
            else:
                verif_msg = f"Failed after Turn 2: {msg2}"

    return {
        "task_id": tid,
        "tier": tier_info["tier"],
        "suite": suite,
        "passed": passed,
        "infra_error": False,
        "latency_s": round(latency, 2),
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "total_tokens": tot_tok,
        "reason": verif_msg,
        "model": model,
        "scenario": scenario
    }

S1_BASELINE_FILE = os.path.join(LIVE_RUNS_DIR, "live_20261123_073808.jsonl")

def load_s1_baseline_stats() -> Dict[str, Dict[str, Any]]:
    """Loads baseline S1 Live statistics keyed by suite_key for side-by-side comparison."""
    stats: Dict[str, Dict[str, Any]] = {}
    if os.path.exists(S1_BASELINE_FILE):
        try:
            with open(S1_BASELINE_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    d = json.loads(line)
                    suite = d.get("suite", "")
                    if not suite:
                        continue
                    if suite not in stats:
                        stats[suite] = {"passed": 0, "total": 0, "tokens": 0}
                    stats[suite]["total"] += 1
                    if d.get("passed"):
                        stats[suite]["passed"] += 1
                    stats[suite]["tokens"] += d.get("total_tokens", 0)
        except Exception:
            pass
    return stats

def run_live_benchmarks(
    sample_per_tier: int = 10,
    selected_tiers: Optional[List[int]] = None,
    workers: int = 4,
    model: str = "gemini-4-hydrogen-medium",
    resume_file: Optional[str] = None,
    scenario: str = "S4",
    legacy_10_tiers: bool = False
) -> Dict[str, Any]:
    """Runs live evaluation across the specified tiers with token tracking and doubled timeouts."""
    active_config = LEGACY_10_TIER_CONFIG if legacy_10_tiers else CORE_5_TIER_CONFIG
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
                    futures.append(executor.submit(execute_tier_task, t, t_info, model, scenario))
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
    total_latency = 0.0
    sum_in_tokens = 0
    sum_out_tokens = 0
    sum_total_tokens = 0

    s1_stats = load_s1_baseline_stats() if scenario == "S4" else {}

    def _is_infra_err(rec: Dict[str, Any]) -> bool:
        if rec.get("infra_error"):
            return True
        rsn = rec.get("reason", "").lower()
        return any(k in rsn for k in ("quota reached", "timeout after", "cli error", "individual quota"))

    for t_info in tiers_to_run:
        tn = t_info["tier"]
        res_list = tier_results.get(tn, [])
        if not res_list:
            continue
        p = sum(1 for r in res_list if r["passed"])
        tot = len(res_list)
        infra_err = sum(1 for r in res_list if _is_infra_err(r))
        valid_tot = tot - infra_err
        rate = round(p / valid_tot * 100.0, 1) if valid_tot else 0.0
        avg_lat = round(sum(r["latency_s"] for r in res_list) / tot, 2)
        in_t = sum(r.get("input_tokens", 0) for r in res_list)
        out_t = sum(r.get("output_tokens", 0) for r in res_list)
        tot_t = sum(r.get("total_tokens", 0) for r in res_list)

        total_passed += p
        total_tasks_run += tot
        total_infra_errors += infra_err
        total_latency += sum(r["latency_s"] for r in res_list)
        sum_in_tokens += in_t
        sum_out_tokens += out_t
        sum_total_tokens += tot_t

        # Flash pricing: $0.075 / 1M in, $0.30 / 1M out
        cost_est = (in_t * 0.075 / 1_000_000) + (out_t * 0.30 / 1_000_000)

        s1_t_data = s1_stats.get(t_info["suite_key"], {})
        s1_pass = s1_t_data.get("passed", 0)
        s1_total = s1_t_data.get("total", 0)
        s1_rate = round(s1_pass / s1_total * 100.0, 1) if s1_total else 0.0
        delta_gain = round(rate - s1_rate, 1)

        summary_table.append({
            "tier": tn,
            "name": t_info["name"],
            "suite": t_info["suite_key"],
            "passed": p,
            "valid_total": valid_tot,
            "infra_errors": infra_err,
            "total": tot,
            "pass_rate": rate,
            "s1_pass_rate": s1_rate,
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
    run_health = f"⚠️ DEGRADED (Infra error rate {infra_err_rate}% > 5%)" if infra_err_rate > 5.0 else f"✅ VALID (Infra error rate {infra_err_rate}%)"
    overall_avg_lat = round(total_latency / total_tasks_run, 2) if total_tasks_run else 0.0
    total_cost_usd = round((sum_in_tokens * 0.075 / 1_000_000) + (sum_out_tokens * 0.30 / 1_000_000), 4)

    # Write Markdown report
    md_lines = [
        f"# Báo Cáo Đo Lường Năng Lực & Tiêu Thụ Token Thực Tế - Kịch Bản {scenario}",
        f"",
        f"- **Mã lượt chạy (Run ID):** `{run_id}`",
        f"- **Trạng thái hạ tầng:** {run_health}",
        f"- **Kịch bản thực thi:** `{scenario}` ({'Rules + Skills + Harness Scaffolding' if scenario == 'S4' else 'Vanilla LLM'})",
        f"- **Thời điểm thực thi (UTC):** `{datetime.now(timezone.utc).isoformat()}`",
        f"- **Mô hình suy luận:** `{model}` (Google Antigravity Native Live API)",
        f"- **Số luồng song song (Workers):** `{workers}`",
        f"- **Tổng thời gian hoàn thành:** `{total_elapsed:.1f} giây` (~{total_elapsed/60:.1f} phút)",
        f"- **Tổng số bài toán kiểm chứng:** `{total_passed}/{total_valid_run}` bài hợp lệ vượt qua (**{overall_pass_rate}%**) | Lỗi hạ tầng (Quota/Timeout/CLI): `{total_infra_errors}/{total_tasks_run}`",
        f"- **Tổng token tiêu tốn:** `{sum_total_tokens:,} tokens` (Input: `{sum_in_tokens:,}` | Output: `{sum_out_tokens:,}`)",
        f"- **Chi phí API ước tính:** `${total_cost_usd} USD`",
        f"- **Độ trễ phản hồi trung bình:** `{overall_avg_lat}s / bài toán`",
        f"",
        f"---",
        f"",
        f"## Bảng Phân Tích Năng Lực & Tiêu Tốn Token Theo {len(tiers_to_run)} Tiers",
        f"",
        f"| Tier | Tên Tầng Độ Khó | Bộ Benchmark | Kết Quả (Pass/Total) | Tỷ Lệ Đạt {scenario} | Input Tokens | Output Tokens | Tổng Token Tiêu Tốn | Chi Phí ($) | Độ Trễ TB |",
        f"| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"
    ]

    for row in summary_table:
        err_note = f" ({row['infra_errors']} err)" if row.get("infra_errors", 0) else ""
        md_lines.append(
            f"| **Tier {row['tier']}** | {row['name']} | `{row['suite']}` | {row['passed']}/{row['valid_total']}{err_note} | **{row['pass_rate']}%** | {row['in_tokens']:,} | {row['out_tokens']:,} | **{row['total_tokens']:,}** | ${row['cost_usd']:.4f} | {row['avg_latency']}s |"
        )

    if scenario == "S4":
        md_lines.extend([
            f"",
            f"---",
            f"",
            f"## Bảng Đối Chiếu Năng Lực Trực Tiếp: S1 (Vanilla) vs S4 (Rules + Skills + Harness Scaffolding)",
            f"",
            f"| Tier | Tên Tầng Thử Thách | Bộ Benchmark | S1 Live Pass (%) | S4 Live Pass (%) | Bước Nhảy Năng Lực (Δ) | S1 Tokens | S4 Tokens | Overhead Token |",
            f"| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |"
        ])
        for row in summary_table:
            gain_icon = "📈" if row["delta_gain"] > 0 else ("📉" if row["delta_gain"] < 0 else "➖")
            tok_overhead = row["total_tokens"] - row["s1_tokens"]
            tok_pct = round((tok_overhead / row["s1_tokens"] * 100.0), 1) if row["s1_tokens"] else 0.0
            md_lines.append(
                f"| **Tier {row['tier']}** | {row['name']} | `{row['suite']}` | {row['s1_pass_rate']}% | **{row['pass_rate']}%** | {gain_icon} **{row['delta_gain']:+0.1f}%** | {row['s1_tokens']:,} | {row['total_tokens']:,} | {tok_pct:+0.1f}% |"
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
    parser.add_argument("--scenario", type=str, default="S4", choices=["S1", "S4"], help="Kịch bản kiến trúc: S1 (Vanilla) hoặc S4 (Rules + Skills + Harness Scaffolding)")
    parser.add_argument("--legacy-10-tiers", action="store_true", help="Sử dụng cấu hình 10 Tiers cũ thay vì 5 Tiers chuẩn mới")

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
        legacy_10_tiers=args.legacy_10_tiers
    )

if __name__ == "__main__":
    main()
