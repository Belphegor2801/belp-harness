#!/usr/bin/env python3
"""
code_quality_guard.py - Deterministic AST & Static Guard for Production Engineering Invariants
Checks Python source files for:
  1. PII / Secret leaks in logs & hardcoded credentials
  2. N+1 DB queries inside loops & comprehensions
  3. Blocking I/O calls inside async functions
  4. Weak cryptographic algorithms (non-CNSA 2.0)
Provides `redact_pii_and_secrets()` utility for safe logging.
"""

import argparse
import ast
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Set

SENSITIVE_VAR_NAMES: Set[str] = {
    "password", "passwd", "pwd", "secret", "api_key", "apikey",
    "private_key", "access_token", "refresh_token", "auth_token",
    "jwt", "cookie", "session_id",
    "ssn", "cccd", "credit_card", "card_number",
}

LOG_CALL_FUNCS: Set[str] = {"print", "debug", "info", "warning", "warn", "error", "critical", "exception"}
DB_QUERY_METHODS: Set[str] = {"execute", "executemany", "fetchone", "fetchall", "find_one", "find_unique", "find_first"}
BLOCKING_ATTR_CALLS: Set[tuple] = {
    ("time", "sleep"),
    ("requests", "get"), ("requests", "post"), ("requests", "put"),
    ("requests", "delete"), ("requests", "patch"),
    ("subprocess", "run"), ("subprocess", "call"), ("subprocess", "check_output"),
    ("urlopen",),
}
HARDCODED_SECRET_NAMES: Set[str] = {"password", "passwd", "secret", "api_key", "apikey", "private_key"}
IMPORTED_BLOCKING_MAP: Dict[str, tuple] = {
    "time": {"sleep"},
    "requests": {"get", "post", "put", "delete", "patch"},
    "subprocess": {"run", "call", "check_output"},
    "urllib.request": {"urlopen"},
}
WEAK_CRYPTO_CALLS: Set[tuple] = {
    ("hashlib", "md5"), ("hashlib", "sha1"),
    ("MD5", "new"), ("SHA1", "new"), ("DES", "new"), ("ARC4", "new"),
}
WEAK_HASHLIB_ALGOS: Set[str] = {"md5", "sha1"}
SAFE_PLACEHOLDER_PREFIXES = ("*", "REDACTED", "changeme", "example", "placeholder", "your_")

SECRET_PATTERNS = [
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "[REDACTED_API_KEY]"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
]
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?<!\d)(?:\+84|0)(?:3|5|7|8|9)\d{8}(?!\d)")
BEARER_RE = re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE)
KV_SECRET_RE = re.compile(r"((?:password|passwd|secret|api_key|token)\s*[:=]\s*['\"]?)([^'\"\s,;]+)", re.IGNORECASE)


def redact_pii_and_secrets(text: str) -> str:
    """Masks emails, VN phone numbers, bearer tokens, private keys, and secret assignments."""
    if not text:
        return text
    masked = text
    for pat, repl in SECRET_PATTERNS:
        masked = pat.sub(repl, masked)
    masked = BEARER_RE.sub(r"\1[REDACTED_TOKEN]", masked)
    masked = KV_SECRET_RE.sub(r"\1[REDACTED]", masked)
    masked = EMAIL_RE.sub("[REDACTED_EMAIL]", masked)
    masked = PHONE_RE.sub("[REDACTED_PHONE]", masked)
    return masked


def _call_name_parts(node: ast.Call) -> tuple:
    func = node.func
    if isinstance(func, ast.Name):
        return (func.id,)
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        return (func.value.id, func.attr)
    if isinstance(func, ast.Attribute):
        return (func.attr,)
    return ()


def _contains_sensitive_name(node: ast.AST) -> List[str]:
    """Recursively collects unredacted sensitive variable/attribute/subscript names in an AST subtree."""
    found: List[str] = []

    def _walk(cur: ast.AST) -> None:
        if isinstance(cur, ast.Call):
            parts = _call_name_parts(cur)
            if parts and any(p.startswith(("redact", "mask")) for p in parts):
                return
        if isinstance(cur, ast.Name):
            if cur.id.lower() in SENSITIVE_VAR_NAMES:
                found.append(cur.id)
            return
        if isinstance(cur, ast.Attribute):
            if cur.attr.lower() in SENSITIVE_VAR_NAMES:
                found.append(f"{cur.attr}")
            _walk(cur.value)
            return
        if isinstance(cur, ast.Subscript):
            sl = cur.slice
            if isinstance(sl, ast.Constant) and isinstance(sl.value, str) and sl.value.lower() in SENSITIVE_VAR_NAMES:
                found.append(sl.value)
            _walk(cur.value)
            return
        for child in ast.iter_child_nodes(cur):
            _walk(child)

    _walk(node)
    return found


def _has_usedforsecurity_false(node: ast.Call) -> bool:
    for kw in node.keywords:
        if kw.arg == "usedforsecurity" and isinstance(kw.value, ast.Constant) and kw.value.value is False:
            return True
    return False


def _is_weak_crypto_call(node: ast.Call, parts: tuple) -> bool:
    if parts in WEAK_CRYPTO_CALLS:
        if parts[0] == "hashlib" and _has_usedforsecurity_false(node):
            return False
        return True
    if parts == ("hashlib", "new") and node.args:
        first = node.args[0]
        if isinstance(first, ast.Constant) and isinstance(first.value, str):
            if first.value.lower() in WEAK_HASHLIB_ALGOS and not _has_usedforsecurity_false(node):
                return True
    if parts == ("AES", "new"):
        for arg in list(node.args) + [kw.value for kw in node.keywords]:
            if isinstance(arg, ast.Attribute) and arg.attr == "MODE_ECB":
                return True
    return False


def scan_source_ast(source: str, file_path: str = "<memory>") -> List[Dict[str, Any]]:
    """Scans Python source text and returns structured invariant violations."""
    violations: List[Dict[str, Any]] = []

    # 1. Raw secret literals check
    for line_no, line in enumerate(source.splitlines(), start=1):
        for pat, _ in SECRET_PATTERNS:
            if pat.search(line):
                violations.append({
                    "rule": "HARDCODED_SECRET",
                    "file": file_path,
                    "line": line_no,
                    "message": "Potential hardcoded secret/private key literal detected.",
                })

    try:
        tree = ast.parse(source, filename=file_path)
    except SyntaxError as exc:
        violations.append({
            "rule": "SYNTAX_ERROR",
            "file": file_path,
            "line": exc.lineno or 1,
            "message": f"SyntaxError: {exc.msg}",
        })
        return violations

    class GuardVisitor(ast.NodeVisitor):
        def __init__(self) -> None:
            self.loop_depth = 0
            self.async_depth = 0
            self.imported_blocking: Set[str] = set()

        def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
            mod = node.module or ""
            if mod in IMPORTED_BLOCKING_MAP:
                allowed = IMPORTED_BLOCKING_MAP[mod]
                for alias in node.names:
                    if alias.name in allowed:
                        self.imported_blocking.add(alias.asname or alias.name)
            self.generic_visit(node)

        def _check_secret_assignment(self, target: ast.AST, value: Optional[ast.AST], line_no: int) -> None:
            if not (isinstance(value, ast.Constant) and isinstance(value.value, str)):
                return
            val = value.value.strip()
            if len(val) < 6 or any(val.lower().startswith(p.lower()) for p in SAFE_PLACEHOLDER_PREFIXES):
                return
            tgt_name = ""
            if isinstance(target, ast.Name):
                tgt_name = target.id
            elif isinstance(target, ast.Attribute):
                tgt_name = target.attr
            if tgt_name.lower() in HARDCODED_SECRET_NAMES:
                violations.append({
                    "rule": "HARDCODED_SECRET",
                    "file": file_path,
                    "line": line_no,
                    "message": f"Hardcoded credential literal assigned to `{tgt_name}`.",
                })

        def visit_Assign(self, node: ast.Assign) -> None:
            for tgt in node.targets:
                self._check_secret_assignment(tgt, node.value, node.lineno)
            self.generic_visit(node)

        def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
            self._check_secret_assignment(node.target, node.value, node.lineno)
            self.generic_visit(node)

        def visit_Dict(self, node: ast.Dict) -> None:
            for k, v in zip(node.keys, node.values):
                if isinstance(k, ast.Constant) and isinstance(k.value, str) and k.value.lower() in HARDCODED_SECRET_NAMES:
                    if isinstance(v, ast.Constant) and isinstance(v.value, str):
                        val = v.value.strip()
                        if len(val) >= 6 and not any(val.lower().startswith(p.lower()) for p in SAFE_PLACEHOLDER_PREFIXES):
                            violations.append({
                                "rule": "HARDCODED_SECRET",
                                "file": file_path,
                                "line": k.lineno,
                                "message": f"Hardcoded credential literal in dict key `{k.value}`.",
                            })
            self.generic_visit(node)

        def visit_For(self, node: ast.For) -> None:
            self.visit(node.iter)
            self.visit(node.target)
            self.loop_depth += 1
            for stmt in node.body:
                self.visit(stmt)
            for stmt in node.orelse:
                self.visit(stmt)
            self.loop_depth -= 1

        def visit_AsyncFor(self, node: ast.AsyncFor) -> None:
            self.visit(node.iter)
            self.visit(node.target)
            self.loop_depth += 1
            for stmt in node.body:
                self.visit(stmt)
            for stmt in node.orelse:
                self.visit(stmt)
            self.loop_depth -= 1

        def visit_While(self, node: ast.While) -> None:
            self.visit(node.test)
            self.loop_depth += 1
            for stmt in node.body:
                self.visit(stmt)
            for stmt in node.orelse:
                self.visit(stmt)
            self.loop_depth -= 1

        def _visit_comp(self, generators: List[ast.comprehension], body_nodes: List[ast.AST]) -> None:
            for gen in generators:
                self.visit(gen.iter)
            self.loop_depth += 1
            for gen in generators:
                self.visit(gen.target)
                for cond in gen.ifs:
                    self.visit(cond)
            for bn in body_nodes:
                self.visit(bn)
            self.loop_depth -= 1

        def visit_ListComp(self, node: ast.ListComp) -> None:
            self._visit_comp(node.generators, [node.elt])

        def visit_SetComp(self, node: ast.SetComp) -> None:
            self._visit_comp(node.generators, [node.elt])

        def visit_GeneratorExp(self, node: ast.GeneratorExp) -> None:
            self._visit_comp(node.generators, [node.elt])

        def visit_DictComp(self, node: ast.DictComp) -> None:
            self._visit_comp(node.generators, [node.key, node.value])

        def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
            prev_async = self.async_depth
            self.async_depth = 0
            self.generic_visit(node)
            self.async_depth = prev_async

        def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
            self.async_depth += 1
            self.generic_visit(node)
            self.async_depth -= 1

        def visit_Call(self, node: ast.Call) -> None:
            parts = _call_name_parts(node)
            method = parts[-1] if parts else ""

            # Check 1: PII / Secret in log calls
            if method in LOG_CALL_FUNCS:
                for arg in list(node.args) + [kw.value for kw in node.keywords]:
                    sens = _contains_sensitive_name(arg)
                    if sens:
                        violations.append({
                            "rule": "PII_LOG_LEAK",
                            "file": file_path,
                            "line": node.lineno,
                            "message": f"Unredacted sensitive variable(s) {sens} logged via `{method}()`.",
                        })

            # Check 2: N+1 DB Query inside loops
            if self.loop_depth > 0 and method in DB_QUERY_METHODS:
                violations.append({
                    "rule": "N_PLUS_ONE_QUERY",
                    "file": file_path,
                    "line": node.lineno,
                    "message": f"Potential N+1 DB query `{method}()` inside loop; batch queries instead.",
                })

            # Check 3: Blocking I/O inside async def
            is_bare_open = isinstance(node.func, ast.Name) and node.func.id == "open"
            is_blocking = (
                is_bare_open
                or parts in BLOCKING_ATTR_CALLS
                or (len(parts) == 1 and parts[0] in self.imported_blocking)
            )
            if self.async_depth > 0 and is_blocking:
                violations.append({
                    "rule": "BLOCKING_IN_ASYNC",
                    "file": file_path,
                    "line": node.lineno,
                    "message": f"Blocking call `{'.'.join(parts)}()` inside async function.",
                })

            # Check 4: Weak crypto (non-CNSA 2.0)
            if _is_weak_crypto_call(node, parts):
                violations.append({
                    "rule": "WEAK_CRYPTO",
                    "file": file_path,
                    "line": node.lineno,
                    "message": f"Weak cryptographic primitive `{'.'.join(parts)}()`; use SHA-384+/AES-256.",
                })

            self.generic_visit(node)

    GuardVisitor().visit(tree)
    return violations


def scan_path(target_path: str) -> Dict[str, Any]:
    """Scans a file or directory tree of Python files."""
    all_violations: List[Dict[str, Any]] = []
    files_scanned = 0
    skip_dirs = {".git", "__pycache__", ".venv", "venv", "node_modules"}

    if os.path.isfile(target_path):
        targets = [target_path] if target_path.endswith(".py") else []
    else:
        targets = []
        for root, dirs, files in os.walk(target_path):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            for fn in files:
                if fn.endswith(".py"):
                    targets.append(os.path.join(root, fn))

    for fp in targets:
        files_scanned += 1
        try:
            with open(fp, "r", encoding="utf-8") as f:
                src = f.read()
            all_violations.extend(scan_source_ast(src, fp))
        except Exception as exc:
            all_violations.append({"rule": "READ_ERROR", "file": fp, "line": 1, "message": str(exc)})

    return {
        "passed": len(all_violations) == 0,
        "files_scanned": files_scanned,
        "violation_count": len(all_violations),
        "violations": all_violations,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Code Quality & Engineering Invariants Guard")
    parser.add_argument("--path", required=True, help="Target Python file or directory to scan")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any violations found")
    args = parser.parse_args()

    result = scan_path(args.path)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASSED" if result["passed"] else "FAILED"
        print(f"[{status}] Scanned {result['files_scanned']} file(s), Violations: {result['violation_count']}")
        for v in result["violations"]:
            print(f"  - [{v['rule']}] {v['file']}:{v['line']} -> {v['message']}")

    if args.strict and not result["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
