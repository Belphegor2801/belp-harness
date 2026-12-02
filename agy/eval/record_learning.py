#!/usr/bin/env python3
"""
record_learning.py - Automated Self-Learning History & Token Tracker
Records evolution events, user corrections, and skill promotions into agy/history/.
Automatically attributes token usage and percentage of overall task using token_tracker.py.
Synchronizes records.jsonl (machine-readable) and README.md (human-readable table).
"""

import sys
import os
import re
import json
import datetime
import argparse
from typing import Dict, Any, List, Optional

DEFAULT_HISTORY_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "history"))
HISTORY_DIR = DEFAULT_HISTORY_DIR
RECORDS_FILE = os.path.join(HISTORY_DIR, "records.jsonl")
CORRECTIONS_FILE = os.path.join(HISTORY_DIR, "user_corrections.jsonl")
README_FILE = os.path.join(HISTORY_DIR, "README.md")

# Import token_tracker for automatic token attribution
try:
    from token_tracker import get_current_learning_tokens
except ImportError:
    try:
        from agy.eval.token_tracker import get_current_learning_tokens
    except ImportError:
        def get_current_learning_tokens(window_steps: int = 4) -> Dict[str, Any]:
            return {"learning_tokens": 0, "total_session_tokens": 0, "percentage_of_task": "0.0%"}

VALID_TYPES = [
    "MEMORY_EVOLUTION",
    "PROMPT_EVOLUTION",
    "TOOL_EVOLUTION",
    "SCAFFOLDING_UPDATE",
    "USER_CORRECTION"
]

def generate_event_id(records_file: str = RECORDS_FILE) -> str:
    today_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
    count = 1
    if os.path.exists(records_file):
        try:
            with open(records_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        try:
                            d = json.loads(line)
                            eid = d.get("id", "")
                            if eid.startswith(f"EVO-{today_str}"):
                                count += 1
                        except:
                            pass
        except:
            pass
    return f"EVO-{today_str}-{count:03d}"

def record_event(
    event_type: str,
    title: str,
    trigger: str,
    misunderstood: str = "",
    correct: str = "",
    rule: str = "",
    files_changed: List[str] = None,
    status: str = "PASSED",
    manual_tokens: Optional[int] = None,
    window_steps: int = 4,
    pipeline_trace: Optional[Dict[str, Any]] = None,
    history_dir: Optional[str] = None
) -> Dict[str, Any]:
    h_dir = history_dir or HISTORY_DIR
    records_f = os.path.join(h_dir, "records.jsonl")
    corrections_f = os.path.join(h_dir, "user_corrections.jsonl")
    readme_f = os.path.join(h_dir, "README.md")
    os.makedirs(h_dir, exist_ok=True)
    
    event_id = generate_event_id(records_f)
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    now_short = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")

    # Measure token consumption automatically
    token_metrics = get_current_learning_tokens(window_steps=window_steps)
    if manual_tokens is not None:
        token_metrics["learning_tokens"] = manual_tokens

    learning_tokens = token_metrics.get("learning_tokens", 0)
    pct_str = token_metrics.get("percentage_of_task", "0.0%")
    total_tokens = token_metrics.get("total_session_tokens", 0)

    token_display = f"{learning_tokens:,} ({pct_str})"

    record = {
        "id": event_id,
        "timestamp": now_iso,
        "type": event_type,
        "title": title,
        "trigger": trigger,
        "misunderstood_action": misunderstood,
        "correct_action": correct,
        "prevention_rule": rule,
        "files_changed": files_changed or [],
        "token_metrics": {
            "learning_tokens": learning_tokens,
            "total_session_tokens": total_tokens,
            "percentage_of_task": pct_str
        },
        "verification_status": status
    }

    if pipeline_trace:
        record["pipeline_trace"] = pipeline_trace

    # 1. Write to records.jsonl
    with open(records_f, 'a', encoding='utf-8') as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    # 2. If USER_CORRECTION, write to user_corrections.jsonl
    if event_type == "USER_CORRECTION":
        c_record = {
            "timestamp": now_iso,
            "context": title,
            "user_prompt": trigger,
            "correction": correct,
            "rule_promoted": rule,
            "token_metrics": record["token_metrics"]
        }
        with open(corrections_f, 'a', encoding='utf-8') as f:
            f.write(json.dumps(c_record, ensure_ascii=False) + "\n")

    # 3. Update README.md table
    if os.path.exists(readme_f):
        try:
            with open(readme_f, 'r', encoding='utf-8') as f:
                readme_content = f.read()

            row = f"| **{event_id}** | {now_short} | `{event_type}` | {title} | {trigger} | {rule} | `{token_display}` | {'✅ PASSED' if status == 'PASSED' else '🛑 ' + status} |\n"
            
            lines = readme_content.splitlines(keepends=True)
            insert_idx = -1
            for idx, line in enumerate(lines):
                if line.startswith("| :---:") or line.startswith("|:---:"):
                    insert_idx = idx + 1
                elif insert_idx != -1 and line.startswith("| **EVO-"):
                    insert_idx = idx + 1
                elif insert_idx != -1 and not line.startswith("|"):
                    break

            if insert_idx != -1:
                lines.insert(insert_idx, row)
                with open(readme_f, 'w', encoding='utf-8') as f:
                    f.writelines(lines)
        except Exception as e:
            sys.stderr.write(f"[WARN] Failed to update README.md table: {e}\n")

    return record

def main():
    parser = argparse.ArgumentParser(description="Self-Learning History & Token Tracker")
    parser.add_argument("--type", type=str, default="SCAFFOLDING_UPDATE", choices=VALID_TYPES, help="Evolution milestone type")
    parser.add_argument("--title", type=str, required=True, help="Short title of the milestone")
    parser.add_argument("--trigger", type=str, required=True, help="Trigger instruction or user prompt")
    parser.add_argument("--misunderstood", type=str, default="", help="Flawed behavior prior to evolution")
    parser.add_argument("--correct", type=str, default="", help="Correct behavior / applied solution")
    parser.add_argument("--rule", type=str, default="", help="Durable prevention rule established")
    parser.add_argument("--files", type=str, default="", help="Comma-separated list of affected files")
    parser.add_argument("--status", type=str, default="PASSED", choices=["PASSED", "FAILED", "ROLLED_BACK"], help="Verification status")
    parser.add_argument("--tokens", type=int, default=None, help="Explicit token count (optional, default auto-detected)")
    parser.add_argument("--window", type=int, default=4, help="Step window to measure tokens (default: 4)")
    parser.add_argument("--pipeline-trace", type=str, default="", help="JSON string or file path containing full 7-stage pipeline trace")
    parser.add_argument("--history-dir", type=str, default=None, help="Explicit path to agy/history directory")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")

    args = parser.parse_args()
    files_list = [f.strip() for f in args.files.split(",") if f.strip()]

    trace_data = None
    if args.pipeline_trace:
        if os.path.exists(args.pipeline_trace):
            try:
                with open(args.pipeline_trace, "r", encoding="utf-8") as tf:
                    trace_data = json.load(tf)
            except Exception:
                pass
        else:
            try:
                trace_data = json.loads(args.pipeline_trace)
            except Exception:
                pass

    record = record_event(
        event_type=args.type,
        title=args.title,
        trigger=args.trigger,
        misunderstood=args.misunderstood,
        correct=args.correct,
        rule=args.rule,
        files_changed=files_list,
        status=args.status,
        manual_tokens=args.tokens,
        window_steps=args.window,
        pipeline_trace=trace_data,
        history_dir=args.history_dir
    )

    if args.json:
        print(json.dumps(record, ensure_ascii=False, indent=2))
    else:
        print(f"\n✅ ĐÃ GHI NHẬN SỰ KIỆN TIẾN HÓA VÀO AGY/HISTORY (KÈM ĐO LƯỜNG TOKEN):")
        print(f"• ID: {record['id']}")
        print(f"• Loại: {record['type']}")
        print(f"• Tiêu đề: {record['title']}")
        print(f"• Quy tắc phòng ngừa: {record['prevention_rule']}")
        print(f"• Token tiêu tốn tự học: {record['token_metrics']['learning_tokens']:,} tokens ({record['token_metrics']['percentage_of_task']})")
        saved_dir = args.history_dir or DEFAULT_HISTORY_DIR
        print(f"• File đã lưu: {os.path.join(saved_dir, 'records.jsonl')}\n")

if __name__ == "__main__":
    main()
