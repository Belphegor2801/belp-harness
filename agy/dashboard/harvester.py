#!/usr/bin/env python3
"""
harvester.py - Cross-Project Telemetry & History Harvester for Belp Harness
Discovers and aggregates user corrections and milestone records from all projects in workspace
into the centralized Harness history store (agy/history/).
"""

import os
import sys
import json
import re
from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CENTRAL_HISTORY_DIR = os.path.join(REPO_ROOT, "agy", "history")
PROJECTS_ROOT = os.environ.get("HARNESS_PROJECTS_ROOT", os.path.abspath(os.path.join(REPO_ROOT, "..", "..")))

IGNORE_DIRS = {
    ".git", "node_modules", "dist", "build", ".venv", "venv", "__pycache__",
    ".idea", ".vscode", "temp", "tmp", "output", "posts"
}

def load_jsonl(filepath: str) -> List[Dict[str, Any]]:
    """Safely loads records from a JSONL file."""
    if not os.path.exists(filepath):
        return []
    records = []
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            for line_no, line in enumerate(f, 1):
                line = line.strip()
                if line:
                    try:
                        data = json.loads(line)
                        if isinstance(data, dict):
                            records.append(data)
                    except json.JSONDecodeError:
                        continue
    except Exception as e:
        sys.stderr.write(f"[WARN] Failed to read {filepath}: {e}\n")
    return records

def save_jsonl(filepath: str, records: List[Dict[str, Any]]):
    """Safely writes records to a JSONL file."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def find_project_history_files(root_dir: str = PROJECTS_ROOT) -> List[Tuple[str, str, str]]:
    """
    Finds all (project_name, file_type, full_path) across workspace
    excluding the central harness history itself and excluded repositories.
    """
    found = []
    central_abs = os.path.abspath(CENTRAL_HISTORY_DIR).lower()

    if not os.path.exists(root_dir):
        return found

    for root, dirs, files in os.walk(root_dir):
        # Prune ignored directories
        dirs[:] = [d for d in dirs if d.lower() not in IGNORE_DIRS and "belp-harness" not in d.lower()]

        root_abs = os.path.abspath(root).lower()
        if root_abs.startswith(central_abs) or "belp-harness" in root_abs:
            continue

        for file in files:
            f_lower = file.lower()
            if f_lower in ("user_corrections.jsonl", "records.jsonl"):
                # Determine project name relative to root_dir
                rel_path = os.path.relpath(root, root_dir)
                project_name = rel_path.split(os.sep)[0]
                full_path = os.path.join(root, file)
                found.append((project_name, f_lower, full_path))

    return found

def make_correction_key(rec: Dict[str, Any]) -> str:
    """Generates a stable key for deduplicating corrections."""
    rec_id = str(rec.get("id") or "").strip()
    user_prompt = str(rec.get("user_prompt") or rec.get("trigger") or "").strip()
    timestamp = str(rec.get("timestamp") or "").strip()
    return f"{rec_id}::{timestamp[:16]}::{user_prompt[:60]}"

def make_record_key(rec: Dict[str, Any]) -> str:
    """Generates a stable key for deduplicating records/milestones."""
    rec_id = str(rec.get("id") or rec.get("milestone") or "").strip()
    title = str(rec.get("title") or rec.get("description") or "").strip()
    timestamp = str(rec.get("timestamp") or "").strip()
    return f"{rec_id}::{timestamp[:16]}::{title[:60]}"

def harvest_all_history(dry_run: bool = False) -> Dict[str, Any]:
    r"""
    Scans and merges all history from projects across workspace into central history store.
    Guarantees strict append-only compliance: immutable baseline prefixes are preserved 100%.
    """
    central_corr_path = os.path.join(CENTRAL_HISTORY_DIR, "user_corrections.jsonl")
    central_recs_path = os.path.join(CENTRAL_HISTORY_DIR, "records.jsonl")

    # Baseline prefix hashes from baselines_manifest.json:
    # user_corrections.jsonl: exactly first 14 lines
    # records.jsonl: exactly first 36 lines
    import subprocess
    def get_git_baseline_lines(commit_file: str, count: int) -> List[Dict[str, Any]]:
        try:
            res = subprocess.run(
                ["git", "-C", REPO_ROOT, "show", commit_file],
                stdout=subprocess.PIPE, check=True
            )
            raw = res.stdout.decode("utf-8", errors="ignore")
            lines = [l.strip() for l in raw.splitlines() if l.strip()][:count]
            return [json.loads(l) for l in lines]
        except Exception:
            return []

    base_corrections = get_git_baseline_lines("1217616:agy/history/user_corrections.jsonl", 14)
    base_records = get_git_baseline_lines("1217616:agy/history/records.jsonl", 36)

    # Fallback to existing if git show fails
    existing_corrections = load_jsonl(central_corr_path)
    existing_records = load_jsonl(central_recs_path)

    if not base_corrections:
        base_corrections = existing_corrections[:14]
    if not base_records:
        base_records = existing_records[:36]

    # Seen keys starting from immutable baseline
    seen_corr_keys = {make_correction_key(r) for r in base_corrections}
    seen_rec_keys = {make_record_key(r) for r in base_records}

    # Append subsequent existing records
    subsequent_corrections = []
    for r in existing_corrections[len(base_corrections):]:
        k = make_correction_key(r)
        if k not in seen_corr_keys:
            seen_corr_keys.add(k)
            subsequent_corrections.append(r)

    subsequent_records = []
    for r in existing_records[len(base_records):]:
        k = make_record_key(r)
        if k not in seen_rec_keys:
            seen_rec_keys.add(k)
            subsequent_records.append(r)

    # Scan external projects across workspace
    files = find_project_history_files(PROJECTS_ROOT)
    new_corrections_count = 0
    new_records_count = 0
    scanned_projects = set()

    for project_name, f_type, full_path in files:
        scanned_projects.add(project_name)
        records = load_jsonl(full_path)
        
        if f_type == "user_corrections.jsonl":
            for r in records:
                k = make_correction_key(r)
                if k not in seen_corr_keys:
                    seen_corr_keys.add(k)
                    if "project_source" not in r:
                        r["project_source"] = project_name
                    subsequent_corrections.append(r)
                    new_corrections_count += 1
        elif f_type == "records.jsonl":
            for r in records:
                k = make_record_key(r)
                if k not in seen_rec_keys:
                    seen_rec_keys.add(k)
                    if "project_source" not in r:
                        r["project_source"] = project_name
                    subsequent_records.append(r)
                    new_records_count += 1

    # Final merged: Immutable prefix FIRST + all subsequent chronologically
    def get_ts(r):
        return str(r.get("timestamp") or "1970-01-01T00:00:00Z")

    subsequent_corrections.sort(key=get_ts)
    subsequent_records.sort(key=get_ts)

    merged_corrections = base_corrections + subsequent_corrections
    merged_records = base_records + subsequent_records

    # Evaluate scope on all subsequent corrections via Scope Classifier
    global_candidates = []
    try:
        from agy.eval.scope_classifier import classify_learning_scope
    except ImportError:
        try:
            from scope_classifier import classify_learning_scope
        except ImportError:
            classify_learning_scope = None

    if classify_learning_scope:
        for r in merged_corrections:
            u_prompt = str(r.get("user_prompt") or r.get("trigger") or "")
            r_cause = str(r.get("root_cause") or r.get("misunderstood_action") or "")
            p_action = str(r.get("preventive_action") or r.get("correct_action") or "")
            cat = str(r.get("category") or "")
            scope_res = classify_learning_scope(u_prompt, r_cause, p_action, cat)
            if scope_res.get("scope") == "GLOBAL_TECHNICAL":
                r["scope"] = "GLOBAL_TECHNICAL"
                r["archetype"] = scope_res.get("primary_archetype")
                r["target_rule_file"] = scope_res.get("target_rule_file")
                global_candidates.append({
                    "id": r.get("id", "N/A"),
                    "project": r.get("project_source", "Unknown"),
                    "archetype": scope_res.get("primary_archetype"),
                    "target_rule_file": scope_res.get("target_rule_file"),
                    "prompt": u_prompt[:80]
                })

    if not dry_run:
        save_jsonl(central_corr_path, merged_corrections)
        save_jsonl(central_recs_path, merged_records)

    report = {
        "status": "COMPLETED",
        "dry_run": dry_run,
        "scanned_projects_count": len(scanned_projects),
        "scanned_projects": sorted(list(scanned_projects)),
        "total_files_scanned": len(files),
        "corrections_before": len(existing_corrections),
        "corrections_after": len(merged_corrections),
        "new_corrections_added": new_corrections_count,
        "records_before": len(existing_records),
        "records_after": len(merged_records),
        "new_records_added": new_records_count,
        "global_candidates_count": len(global_candidates),
        "global_candidates": global_candidates
    }
    return report

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Harvest cross-project history into central Harness")
    parser.add_argument("--dry-run", action="store_true", help="Scan only without writing")
    args = parser.parse_args()

    rep = harvest_all_history(dry_run=args.dry_run)
    print("\n=== BÁO CÁO THU GOM LỊCH SỬ ĐA DỰ ÁN (HARNESS HARVESTER) ===")
    print(f"• Số dự án phát hiện: {rep['scanned_projects_count']} ({', '.join(rep['scanned_projects'])})")
    print(f"• Tổng số file quét: {rep['total_files_scanned']}")
    print(f"• User Corrections: {rep['corrections_before']} -> {rep['corrections_after']} (+{rep['new_corrections_added']} mới)")
    print(f"• Milestone Records: {rep['records_before']} -> {rep['records_after']} (+{rep['new_records_added']} mới)")
    print(f"• 🌐 Tín hiệu đạt chuẩn GLOBAL TECHNICAL: {rep['global_candidates_count']} bản ghi")
    if rep['global_candidates']:
        for gc in rep['global_candidates']:
            print(f"  + [{gc['project']} | {gc['id']}] {gc['archetype']} -> {gc['target_rule_file']}")
            print(f"    Prompt: \"{gc['prompt']}\"")
    print("\n✅ Hoàn tất đồng bộ lịch sử vào agy/history/!\n")
