#!/usr/bin/env python3
"""
regression_benchmarks.py - Khung Kiểm Chuẩn Hồi Quy Golden Benchmarks (Zero-Regression Evaluator)
Chống reward hacking: Kiểm tra hồi quy bằng code Python thực thi độc lập 100%.
Không bao giờ để Agent tự chấm điểm bản thân ("self-grading").
Mọi kỹ năng/công cụ mới hoặc bản sửa đổi bắt buộc phải vượt qua toàn bộ Golden Benchmarks trước khi được thăng cấp (Promote).
Cấu hình benchmarks và timeout được nạp động từ config.json.
"""

import sys
import os
import time
import subprocess
import json
import argparse
from typing import List, Dict, Any

DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

FALLBACK_CONFIG = {
    "default_timeout_sec": 30.0,
    "benchmarks": [
        {
            "id": "bench_01_bundle_integrity",
            "name": "Kiểm tra tính toàn vẹn của bundle.js và AGENTS.md",
            "command": ["node", "bundle.js"],
            "cwd_rel": ".",
            "expected_exit_code": 0,
            "max_duration_sec": 10.0
        },
        {
            "id": "bench_02_ast_safety_clean",
            "name": "Kiểm tra AST và kỷ luật kiểm thử trên toàn bộ rules & scripts",
            "command": ["python", "agy/eval/ast_safety_guard.py", "bundle.js"],
            "cwd_rel": ".",
            "expected_exit_code": 0,
            "max_duration_sec": 5.0
        },
        {
            "id": "bench_03_ambiguity_evaluator",
            "name": "Kiểm tra tính tất định của bộ đánh giá mơ hồ",
            "command": ["python", "agy/eval/evaluate_ambiguity.py", "--goal", "Create auth module in src/auth.ts", "--scope", "src/auth.ts", "--constraints", "Clean code", "--ac", "npm test", "--json"],
            "cwd_rel": ".",
            "expected_exit_code": 0,
            "max_duration_sec": 5.0
        }
    ]
}

def load_benchmark_config(config_path: str = "") -> Dict[str, Any]:
    path = config_path or DEFAULT_CONFIG_PATH
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("regression_benchmarks", FALLBACK_CONFIG)
        except Exception:
            pass
    return FALLBACK_CONFIG

def run_benchmark(bench: Dict[str, Any], base_dir: str, default_timeout: float = 30.0) -> Dict[str, Any]:
    cwd = os.path.abspath(os.path.join(base_dir, bench.get("cwd_rel", ".")))
    cmd = bench["command"]
    timeout = bench.get("max_duration_sec", default_timeout)

    start_time = time.time()
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        duration = round(time.time() - start_time, 3)
        exit_code = proc.returncode
        passed = (exit_code == bench.get("expected_exit_code", 0))

        return {
            "id": bench["id"],
            "name": bench["name"],
            "passed": passed,
            "exit_code": exit_code,
            "expected_exit_code": bench.get("expected_exit_code", 0),
            "duration_sec": duration,
            "stdout": proc.stdout.strip()[:300],
            "stderr": proc.stderr.strip()[:300]
        }
    except subprocess.TimeoutExpired:
        return {
            "id": bench["id"],
            "name": bench["name"],
            "passed": False,
            "exit_code": -1,
            "error": f"Quá thời gian tối đa ({timeout}s)",
            "duration_sec": round(time.time() - start_time, 3)
        }
    except Exception as e:
        return {
            "id": bench["id"],
            "name": bench["name"],
            "passed": False,
            "exit_code": -1,
            "error": str(e),
            "duration_sec": round(time.time() - start_time, 3)
        }

def run_all_benchmarks(base_dir: str, candidate_skill_dir: str = "", cfg: Dict[str, Any] = None) -> Dict[str, Any]:
    config = cfg or FALLBACK_CONFIG
    benchmarks = list(config.get("benchmarks", FALLBACK_CONFIG["benchmarks"]))
    default_timeout = config.get("default_timeout_sec", 30.0)

    # Nếu có candidate_skill_dir, thêm benchmark chạy test suite của candidate đó
    if candidate_skill_dir and os.path.exists(candidate_skill_dir):
        test_file = os.path.join(candidate_skill_dir, "test_skill.py")
        if os.path.exists(test_file):
            benchmarks.append({
                "id": f"candidate_test_{os.path.basename(candidate_skill_dir)}",
                "name": f"Unit test nội bộ của ứng viên skill {os.path.basename(candidate_skill_dir)}",
                "command": ["python", "-m", "unittest", "test_skill.py"],
                "cwd_rel": candidate_skill_dir,
                "expected_exit_code": 0,
                "max_duration_sec": 15.0
            })

    results = []
    all_passed = True

    for b in benchmarks:
        r = run_benchmark(b, base_dir, default_timeout)
        results.append(r)
        if not r["passed"]:
            all_passed = False

    passed_count = sum(1 for r in results if r["passed"])
    total_count = len(results)

    verdict = "PROMOTE" if all_passed else "REJECT"

    return {
        "status": "SUCCESS",
        "verdict": verdict,
        "zero_regression": all_passed,
        "total_benchmarks": total_count,
        "passed_count": passed_count,
        "failed_count": total_count - passed_count,
        "results": results,
        "recommendation": (
            "✅ VƯỢT QUA 100% GOLDEN BENCHMARKS: Đạt chuẩn Zero-Regression. Cho phép thăng cấp (Promote) vào Procedural Memory."
            if all_passed
            else "🛑 THẤT BẠI: Phát hiện hồi quy hoặc lỗi kiểm thử! Kích hoạt Rollback / Hủy bỏ ứng viên skill."
        )
    }

def main():
    parser = argparse.ArgumentParser(description="Golden Regression Benchmarks Evaluator")
    parser.add_argument("--candidate", type=str, default="", help="Đường dẫn thư mục skill ứng viên cần kiểm chuẩn")
    parser.add_argument("--config", type=str, default="", help="Đường dẫn tệp config.json tùy chỉnh")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả JSON")

    args = parser.parse_args()
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

    cfg = load_benchmark_config(args.config)
    report = run_all_benchmarks(base_dir, args.candidate, cfg)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("\n=== BÁO CÁO KIỂM CHUẨN HỒI QUY (GOLDEN REGRESSION BENCHMARKS) ===")
        print(f"• Quyết định: {'✅ CHO PHÉP THĂNG CẤP (PROMOTE)' if report['verdict'] == 'PROMOTE' else '🛑 TỪ CHỐI / ROLLBACK (REJECT)'}")
        print(f"• Tiêu chuẩn Zero-Regression: {'ĐẠT (100% Pass)' if report['zero_regression'] else 'KHÔNG ĐẠT'}")
        print(f"• Kết quả: {report['passed_count']}/{report['total_benchmarks']} benchmarks passed\n")

        for r in report["results"]:
            icon = "✅" if r["passed"] else "❌"
            print(f"  {icon} [{r['id']}] {r['name']} ({r.get('duration_sec', 0)}s)")
            if not r["passed"]:
                print(f"     Lỗi: Exit code {r.get('exit_code')} (Kỳ vọng: {r.get('expected_exit_code')})")
                if r.get("stderr"):
                    print(f"     Stderr: {r['stderr']}")

        print(f"\nKhuyến nghị: {report['recommendation']}\n")

    sys.exit(0 if report["zero_regression"] else 1)

if __name__ == "__main__":
    main()
