#!/usr/bin/env python3
"""
fetch_large_benchmarks.py - Fetch and Normalize Large Real-World Benchmark Datasets
Downloads BigCodeBench (1,140), MMLU-Pro (12,032), BFCL (2,500), and MATH Hendrycks (5,000)
and converts them into standard JSON benchmark files in agy/eval/benchmarks/full/.
"""

import os
import sys
import json
import io
import requests
import pandas as pd
from typing import Dict, Any, List

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BENCHMARKS_FULL_DIR = os.path.join(REPO_ROOT, "agy", "eval", "benchmarks", "full")
os.makedirs(BENCHMARKS_FULL_DIR, exist_ok=True)

def fetch_bigcodebench() -> str:
    out_path = os.path.join(BENCHMARKS_FULL_DIR, "bigcodebench_full.json")
    if os.path.exists(out_path):
        print(f"[SKIP] BigCodeBench already exists at {out_path}")
        return out_path

    print("\n⬇️ Đang tải BigCodeBench (1,140 tasks)...")
    url = "https://huggingface.co/datasets/bigcode/bigcodebench/resolve/main/data/train-00000-of-00001.parquet"
    res = requests.get(url, timeout=60)
    res.raise_for_status()

    df = pd.read_parquet(io.BytesIO(res.content))
    tasks = []
    for _, row in df.iterrows():
        tasks.append({
            "task_id": str(row["task_id"]),
            "complete_prompt": str(row.get("complete_prompt", "")),
            "instruct_prompt": str(row.get("instruct_prompt", "")),
            "canonical_solution": str(row.get("canonical_solution", "")),
            "test": str(row.get("test", "")),
            "entry_point": str(row.get("entry_point", ""))
        })

    payload = {
        "suite_key": "bigcodebench",
        "suite_name": "BigCodeBench (Complex Practical Python)",
        "source": "bigcode/bigcodebench",
        "total_tasks": len(tasks),
        "tasks": tasks
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"✅ Đã lưu BigCodeBench: {len(tasks)} tasks tại {out_path}")
    return out_path

def fetch_mmlu_pro() -> str:
    out_path = os.path.join(BENCHMARKS_FULL_DIR, "mmlu_pro_full.json")
    if os.path.exists(out_path):
        print(f"[SKIP] MMLU-Pro already exists at {out_path}")
        return out_path

    print("\n⬇️ Đang tải MMLU-Pro (12,032 tasks)...")
    url = "https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro/resolve/main/data/test-00000-of-00001.parquet"
    res = requests.get(url, timeout=90)
    res.raise_for_status()

    df = pd.read_parquet(io.BytesIO(res.content))
    tasks = []
    for _, row in df.iterrows():
        options = row.get("options")
        if isinstance(options, (list, tuple)):
            options_list = list(options)
        else:
            options_list = []
        tasks.append({
            "task_id": f"MMLU-PRO-{row['question_id']}",
            "question": str(row.get("question", "")),
            "options": options_list,
            "answer": str(row.get("answer", "")),
            "category": str(row.get("category", "")),
            "src": str(row.get("src", ""))
        })

    payload = {
        "suite_key": "mmlu_pro",
        "suite_name": "MMLU-Pro (14 Disciplines Multi-Turn Reasoning)",
        "source": "TIGER-Lab/MMLU-Pro",
        "total_tasks": len(tasks),
        "tasks": tasks
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"✅ Đã lưu MMLU-Pro: {len(tasks)} tasks tại {out_path}")
    return out_path

def fetch_bfcl() -> str:
    out_path = os.path.join(BENCHMARKS_FULL_DIR, "bfcl_full.json")
    if os.path.exists(out_path):
        print(f"[SKIP] BFCL already exists at {out_path}")
        return out_path

    print("\n⬇️ Đang tải Berkeley Function Calling Leaderboard (BFCL)...")
    bfcl_files = [
        "BFCL_v3_exec_simple.json",
        "BFCL_v3_exec_multiple.json",
        "BFCL_v3_exec_parallel.json",
        "BFCL_v3_exec_parallel_multiple.json",
        "BFCL_v3_simple.json",
        "BFCL_v3_multiple.json",
        "BFCL_v3_parallel.json",
        "BFCL_v3_parallel_multiple.json",
        "BFCL_v3_java.json",
        "BFCL_v3_javascript.json",
        "BFCL_v3_chatable.json",
        "BFCL_v3_irrelevance.json",
        "BFCL_v3_live_irrelevance.json",
        "BFCL_v3_rest.json",
        "BFCL_v3_sql.json"
    ]

    tasks = []
    base_url = "https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard/resolve/main"

    for fname in bfcl_files:
        try:
            r = requests.get(f"{base_url}/{fname}", timeout=20)
            if r.status_code == 200:
                lines = [json.loads(l) for l in r.text.strip().splitlines() if l.strip()]
                for item in lines:
                    tid = str(item.get("id") or f"{fname}_{len(tasks)}")
                    tasks.append({
                        "task_id": f"BFCL-{tid}",
                        "category": fname.replace("BFCL_v3_", "").replace(".json", ""),
                        "question": str(item.get("question") or item.get("prompt") or ""),
                        "function": item.get("function") or item.get("tools") or []
                    })
                print(f"  + Nạp {fname}: {len(lines)} tasks")
        except Exception as e:
            print(f"  - Warning tải {fname}: {e}")

    payload = {
        "suite_key": "bfcl",
        "suite_name": "Berkeley Function Calling (BFCL V4 / V3)",
        "source": "gorilla-llm/Berkeley-Function-Calling-Leaderboard",
        "total_tasks": len(tasks),
        "tasks": tasks
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"✅ Đã lưu BFCL: {len(tasks)} tasks tại {out_path}")
    return out_path

def fetch_math_hendrycks() -> str:
    out_path = os.path.join(BENCHMARKS_FULL_DIR, "math_hendrycks_full.json")
    if os.path.exists(out_path):
        print(f"[SKIP] MATH Hendrycks already exists at {out_path}")
        return out_path

    print("\n⬇️ Đang tải MATH Hendrycks (5,000 tasks official test set)...")
    subjects = [
        "algebra",
        "counting_and_probability",
        "geometry",
        "intermediate_algebra",
        "number_theory",
        "prealgebra",
        "precalculus"
    ]
    tasks = []
    base_url = "https://huggingface.co/datasets/EleutherAI/hendrycks_math/resolve/main"

    for sub in subjects:
        try:
            url = f"{base_url}/{sub}/test-00000-of-00001.parquet"
            r = requests.get(url, timeout=30)
            if r.status_code == 200:
                df = pd.read_parquet(io.BytesIO(r.content))
                for _, row in df.iterrows():
                    tasks.append({
                        "task_id": f"MATH-{sub[:4].upper()}-{len(tasks)+1}",
                        "subject": sub,
                        "problem": str(row.get("problem", "")),
                        "level": str(row.get("level", "")),
                        "solution": str(row.get("solution", ""))
                    })
                print(f"  + Nạp {sub}: {len(df)} tasks")
        except Exception as e:
            print(f"  - Warning tải subject {sub}: {e}")

    payload = {
        "suite_key": "math_hendrycks",
        "suite_name": "MATH Hendrycks (Competition Math 7 Subjects)",
        "source": "EleutherAI/hendrycks_math",
        "total_tasks": len(tasks),
        "tasks": tasks
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"✅ Đã lưu MATH Hendrycks: {len(tasks)} tasks tại {out_path}")
    return out_path

def main():
    print("=" * 80)
    print("🚀 BẮT ĐẦU TẢI VÀ CHUẨN HÓA CÁC BỘ BENCHMARK CỰC LỚN VỀ HARNESS")
    print("=" * 80)
    fetch_bigcodebench()
    fetch_mmlu_pro()
    fetch_bfcl()
    fetch_math_hendrycks()
    print("\n" + "=" * 80)
    print("🎉 HOÀN TẤT NẠP TẤT CẢ CÁC BỘ BENCHMARK LỚN VÀO REPO!")
    print("=" * 80)

if __name__ == "__main__":
    main()
