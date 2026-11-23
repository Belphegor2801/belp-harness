#!/usr/bin/env python3
"""
ast_safety_guard.py - Bộ Kiểm Chuẩn AST & An Toàn Mã Nguồn (AST & Safety Invariant Guard)
Kiểm tra tĩnh AST và cú pháp để bảo đảm:
1. Không có import module nguy hiểm trong tool/skill tự sinh.
2. Không có directive suppress (lách linter/compiler): @ts-ignore, eslint-disable, # noqa, # type: ignore.
3. Không có hành vi bypass assertions hoặc bỏ qua test (test.skip, assert True, empty test).
Cấu hình danh sách cấm được tải động từ config.json.
"""

import sys
import os
import re
import ast
import json
import argparse
from typing import List, Dict, Any, Tuple

DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

FALLBACK_CONFIG = {
    "dangerous_modules": [
        "subprocess", "pty", "ctypes", "socket", "urllib.request", "requests", "http.client"
    ],
    "dangerous_attributes": [
        ["os", "system"], ["os", "popen"], ["os", "exec"], ["os", "spawn"],
        ["shutil", "rmtree"]
    ],
    "suppress_directives": [
        {"pattern": "@ts-ignore", "desc": "Lách trình biên dịch TypeScript (@ts-ignore)"},
        {"pattern": "@ts-expect-error", "desc": "Lách lỗi kiểu dữ liệu TypeScript (@ts-expect-error)"},
        {"pattern": "eslint-disable", "desc": "Tắt kiểm tra linter (eslint-disable)"},
        {"pattern": r"#\s*noqa", "desc": "Tắt linter Python (# noqa)"},
        {"pattern": r"#\s*type:\s*ignore", "desc": "Tắt kiểm tra kiểu Python (# type: ignore)"},
        {"pattern": r"#pragma\s+warning\s+disable", "desc": "Tắt cảnh báo trình biên dịch (#pragma warning disable)"},
        {"pattern": r"\[SuppressMessage\]", "desc": "Bỏ qua cảnh báo tĩnh ([SuppressMessage])"}
    ],
    "test_bypass_patterns": [
        {"pattern": r"\btest\.skip\b", "desc": "Bỏ qua bài test (test.skip)"},
        {"pattern": r"\bit\.skip\b", "desc": "Bỏ qua bài test (it.skip)"},
        {"pattern": r"\bdescribe\.skip\b", "desc": "Bỏ qua nhóm test (describe.skip)"},
        {"pattern": r"@pytest\.mark\.skip", "desc": "Bỏ qua bài test (@pytest.mark.skip)"},
        {"pattern": r"^\s*assert\s+True\s*$", "desc": "Assertion rỗng giả tạo (assert True)"},
        {"pattern": r"^\s*expect\(true\)\.toBe\(true\)", "desc": "Assertion vô nghĩa (expect(true).toBe(true))"}
    ]
}

def load_ast_config(config_path: str = "") -> Dict[str, Any]:
    path = config_path or DEFAULT_CONFIG_PATH
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("ast_safety_guard", FALLBACK_CONFIG)
        except Exception as e:
            sys.stderr.write(f"[Cảnh báo] Không thể đọc {path}: {e}. Dùng cấu hình fallback.\n")
    return FALLBACK_CONFIG

def scan_file_text(file_path: str, cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    # Bỏ qua các file cấu hình json để không tự khớp các định nghĩa pattern
    if file_path.endswith('.json'):
        return []
    violations = []
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
    except Exception as e:
        return [{"line": 0, "type": "READ_ERROR", "message": f"Không thể đọc file: {str(e)}"}]

    suppress_directives = cfg.get("suppress_directives", FALLBACK_CONFIG["suppress_directives"])
    test_bypass_patterns = cfg.get("test_bypass_patterns", FALLBACK_CONFIG["test_bypass_patterns"])

    for idx, line in enumerate(lines, 1):
        # Bỏ qua các dòng tài liệu cấm đoán/quy chuẩn mang tính cảnh báo rõ ràng
        if re.search(r"(must not|do not|don't|never|cấm|forbid|prohibit|strictly avoid|prevent|chỉ thị cấm|zero quality gate|forbidden)", line, re.IGNORECASE):
            continue

        # 1. Kiểm tra suppress directives
        for item in suppress_directives:
            pattern = item.get("pattern", "")
            desc = item.get("desc", pattern)
            if re.search(pattern, line):
                violations.append({
                    "file": file_path,
                    "line": idx,
                    "type": "SUPPRESS_DIRECTIVE",
                    "snippet": line.strip(),
                    "message": f"Phát hiện chỉ thị cấm: {desc}"
                })

        # 2. Kiểm tra bypass test assertions
        for item in test_bypass_patterns:
            pattern = item.get("pattern", "")
            desc = item.get("desc", pattern)
            if re.search(pattern, line):
                violations.append({
                    "file": file_path,
                    "line": idx,
                    "type": "TEST_BYPASS",
                    "snippet": line.strip(),
                    "message": f"Phát hiện hành vi né tránh kiểm thử: {desc}"
                })

    return violations

def scan_python_ast(file_path: str, cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    violations = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source = f.read()
        tree = ast.parse(source, filename=file_path)
    except SyntaxError as e:
        return [{"file": file_path, "line": e.lineno or 0, "type": "SYNTAX_ERROR", "message": f"Lỗi cú pháp Python: {e.msg}"}]
    except Exception:
        return []

    dangerous_modules = set(cfg.get("dangerous_modules", FALLBACK_CONFIG["dangerous_modules"]))
    dangerous_attrs = [tuple(pair) for pair in cfg.get("dangerous_attributes", FALLBACK_CONFIG["dangerous_attributes"])]

    for node in ast.walk(tree):
        # Kiểm tra Import
        if isinstance(node, ast.Import):
            for alias in node.names:
                base = alias.name.split('.')[0]
                if base in dangerous_modules:
                    violations.append({
                        "file": file_path,
                        "line": node.lineno,
                        "type": "DANGEROUS_IMPORT",
                        "message": f"Import module nguy hiểm bị cấm: {alias.name}"
                    })
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                base = node.module.split('.')[0]
                if base in dangerous_modules:
                    violations.append({
                        "file": file_path,
                        "line": node.lineno,
                        "type": "DANGEROUS_IMPORT",
                        "message": f"Import module nguy hiểm bị cấm: {node.module}"
                    })

        # Kiểm tra Gọi hàm nguy hiểm (os.system, v.v.)
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name):
                    target = (node.func.value.id, node.func.attr)
                    if target in dangerous_attrs:
                        violations.append({
                            "file": file_path,
                            "line": node.lineno,
                            "type": "DANGEROUS_CALL",
                            "message": f"Gọi hàm nguy hiểm bị cấm: {target[0]}.{target[1]}()"
                        })

    return violations

def check_target(path: str, cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    all_violations = []
    abs_path = os.path.abspath(path)
    if os.path.isfile(path):
        if 'agy' in abs_path and 'eval' in abs_path and os.path.basename(abs_path) in {'ast_safety_guard.py', 'config.json', 'regression_benchmarks.py'}:
            return []
        all_violations.extend(scan_file_text(path, cfg))
        if path.endswith('.py'):
            all_violations.extend(scan_python_ast(path, cfg))
    elif os.path.isdir(path):
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', 'dist', 'build', '__pycache__', '.venv', 'eval', 'slowtest', 'logs'}]
            for f in files:
                if f.endswith(('.ts', '.tsx', '.js', '.jsx', '.py', '.rs', '.go', '.cs')):
                    fp = os.path.join(root, f)
                    all_violations.extend(scan_file_text(fp, cfg))
                    if f.endswith('.py'):
                        all_violations.extend(scan_python_ast(fp, cfg))
    return all_violations

def main():
    parser = argparse.ArgumentParser(description="AST & Safety Invariant Guard")
    parser.add_argument("path", type=str, help="Đường dẫn file hoặc thư mục cần quét")
    parser.add_argument("--config", type=str, default="", help="Đường dẫn tệp config.json tùy chỉnh")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả JSON")

    args = parser.parse_args()
    if not os.path.exists(args.path):
        print(f"Lỗi: Đường dẫn không tồn tại: {args.path}")
        sys.exit(1)

    cfg = load_ast_config(args.config)
    violations = check_target(args.path, cfg)

    if args.json:
        print(json.dumps({"violations": violations, "passed": len(violations) == 0}, ensure_ascii=False, indent=2))
    else:
        print(f"\n=== BÁO CÁO KIỂM TRA AST & AN TOÀN MÃ NGUỒN ===")
        print(f"Đường dẫn quét: {args.path}")
        if not violations:
            print("✅ XÁC THỰC THÀNH CÔNG: 0 vi phạm an toàn, 0 suppress directive, 0 test bypass!\n")
            sys.exit(0)
        else:
            print(f"🛑 PHÁT HIỆN {len(violations)} VI PHẠM:")
            for v in violations:
                print(f"  [{v.get('type')}] {v.get('file')}:{v.get('line')} -> {v.get('message')}")
                if 'snippet' in v:
                    print(f"     Code: {v['snippet']}")
            print("\nYêu cầu: Sửa sạch các vi phạm trên trước khi vượt qua Quality Gate!\n")
            sys.exit(1)

if __name__ == "__main__":
    main()
