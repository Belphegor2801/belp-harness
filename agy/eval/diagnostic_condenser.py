#!/usr/bin/env python3
"""
diagnostic_condenser.py - Bộ Trích Xuất Chẩn Đoán Lỗi (Pass-by-Reference Diagnostic Condenser)
Giải quyết vấn đề Context Pollution & Token Exhaustion:
Thay vì nhồi 10.000 dòng raw test log vào Context Window của Agent, bộ condenser:
1. Lưu toàn bộ raw log xuống đĩa (Data Plane).
2. Dùng Regex/Heuristics bóc tách 3 thành phần cốt lõi:
   - Tên test fail.
   - Lỗi Assertion (Expected vs Actual).
   - 3 dòng Traceback quan trọng nhất.
3. Trả về JSON tóm tắt siêu nhẹ (< 500 ký tự) cho Control Plane (LLM Context).
Cấu hình giới hạn trích xuất được nạp từ config.json.
"""

import sys
import os
import re
import json
import argparse
from typing import Dict, Any, List

DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

FALLBACK_CONFIG = {
    "max_failed_cases": 5,
    "max_assertions": 3,
    "max_traceback_lines": 3,
    "assertion_max_len": 160
}

def load_condenser_config(config_path: str = "") -> Dict[str, Any]:
    path = config_path or DEFAULT_CONFIG_PATH
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("diagnostic_condenser", FALLBACK_CONFIG)
        except Exception:
            pass
    return FALLBACK_CONFIG

def condense_log(log_content: str, source_path: str = "", cfg: Dict[str, Any] = None) -> Dict[str, Any]:
    config = cfg or FALLBACK_CONFIG
    max_cases = config.get("max_failed_cases", 5)
    max_asserts = config.get("max_assertions", 3)
    max_trace = config.get("max_traceback_lines", 3)
    assert_len = config.get("assertion_max_len", 160)

    lines = log_content.splitlines()

    # 1. Xác định trạng thái tổng thể
    has_failure = False
    fail_indicators = [
        r'\bFAIL\b', r'\bFAILED\b', r'\bERR!\b', r'\bError:\b',
        r'npm ERR!', r'AssertionError', r'failures='
    ]
    for pattern in fail_indicators:
        if re.search(pattern, log_content):
            has_failure = True
            break

    status = "FAILED" if has_failure else "PASSED"

    failed_tests: List[str] = []
    assertions: List[str] = []
    key_traceback: List[str] = []

    # 2. Bóc tách tên test case thất bại
    for line in lines:
        m_pytest = re.search(r'FAILED\s+([^\s]+::[^\s]+)', line)
        if m_pytest:
            failed_tests.append(m_pytest.group(1))
            continue
        m_jest = re.search(r'(?:✕|FAIL)\s+(.+)', line)
        if m_jest and not line.strip().startswith('FAIL '):
            failed_tests.append(m_jest.group(1).strip())
            continue
        m_go = re.search(r'--- FAIL:\s+([^\s]+)', line)
        if m_go:
            failed_tests.append(m_go.group(1))

    # 3. Bóc tách Assertions & Lỗi
    for idx, line in enumerate(lines):
        line_strip = line.strip()
        if any(keyword in line_strip for keyword in ['AssertionError:', 'Expected:', 'Received:', 'Error:']):
            if len(assertions) < max_asserts:
                detail = line_strip
                if idx + 1 < len(lines) and lines[idx + 1].strip():
                    detail += " | " + lines[idx + 1].strip()
                assertions.append(detail[:assert_len])

        # 4. Bóc tách Traceback vị trí code
        m_stack = re.search(r'(?:at\s+|File\s+[\'"])([^\'"]+[\'"]?,\s*line\s+\d+|[^\s\(\)]+:\d+:\d+)', line)
        if m_stack and len(key_traceback) < max_trace:
            loc = m_stack.group(1).replace('"', '').strip()
            if not any(ex in loc for ex in ['node_modules', 'site-packages', 'internal/']):
                key_traceback.append(loc)

    failed_tests = list(dict.fromkeys(failed_tests))[:max_cases]
    assertions = list(dict.fromkeys(assertions))[:max_asserts]
    key_traceback = list(dict.fromkeys(key_traceback))[:max_trace]

    return {
        "status": status,
        "raw_log_ref": source_path or "memory",
        "total_lines": len(lines),
        "failed_tests_count": len(failed_tests),
        "failed_cases": failed_tests,
        "key_assertions": assertions,
        "key_traceback": key_traceback,
        "action_required": "Phân tích key_assertions & key_traceback ở trên để sửa code. Đọc raw_log_ref nếu cần xem chi tiết." if has_failure else "None"
    }

def main():
    parser = argparse.ArgumentParser(description="Pass-by-Reference Diagnostic Condenser")
    parser.add_argument("logfile", nargs="?", default="", help="Đường dẫn tệp log cần cô đọng")
    parser.add_argument("--stdin", action="store_true", help="Đọc raw log từ stdin")
    parser.add_argument("--save-raw", type=str, default="", help="Đường dẫn lưu file raw log đầy đủ trên đĩa")
    parser.add_argument("--config", type=str, default="", help="Đường dẫn tệp config.json tùy chỉnh")

    args = parser.parse_args()
    cfg = load_condenser_config(args.config)

    if args.stdin or not args.logfile:
        content = sys.stdin.read()
        source_path = args.save_raw or "stdin_log"
    else:
        if not os.path.exists(args.logfile):
            print(f"Lỗi: Không tìm thấy file log: {args.logfile}")
            sys.exit(1)
        with open(args.logfile, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        source_path = os.path.abspath(args.logfile)

    if args.save_raw and args.stdin:
        os.makedirs(os.path.dirname(os.path.abspath(args.save_raw)), exist_ok=True)
        with open(args.save_raw, 'w', encoding='utf-8') as f:
            f.write(content)
        source_path = os.path.abspath(args.save_raw)

    condensed = condense_log(content, source_path, cfg)
    print(json.dumps(condensed, ensure_ascii=False, indent=2))
    sys.exit(0 if condensed["status"] == "PASSED" else 1)

if __name__ == "__main__":
    main()
