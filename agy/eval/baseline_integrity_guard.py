#!/usr/bin/env python3
"""
baseline_integrity_guard.py - Động Cơ Kiểm Định Toàn Vẹn & Chống Giả Mạo Dữ Liệu Mặc Định
(Deterministic Baseline Integrity Guard & Anti-Tampering Engine)

Chống Reward Hacking và bảo vệ triệt để tính bất biến của hệ thống:
1. Trụ cột 1: Cryptographic Hash Checksum (SHA-256) đối chiếu ground truth benchmarks,
   các bộ máy đánh giá (evaluators), cấu hình config.json và pipeline scripts.
2. Trụ cột 2: Append-Only History Audit bảo đảm nhật ký lịch sử tiến hóa (records.jsonl,
   user_corrections.jsonl) chỉ được ghi nối tiếp, cấm cắt tỉa, cấm sửa đổi quá khứ.
3. Trụ cột 3: Semantic Invariant Rules Presence Scan quét bảo đảm sự hiện diện bất biến
   của các ràng buộc kiến trúc cốt lõi trong agy/rules/ (cấm chỉ thị lách linter, belp-ui-kit mandate,
   UTC ISO-8601, Decimal...).

Cấu hình kê khai được lưu trữ tại baselines_manifest.json.
"""

import sys
import os
import json
import hashlib
import argparse
import tempfile
import shutil
from datetime import datetime, timezone
from typing import Dict, List, Any, Tuple, Optional

DEFAULT_MANIFEST_PATH = os.path.join(os.path.dirname(__file__), "baselines_manifest.json")

def normalize_lf(data: bytes) -> bytes:
    """Chuẩn hóa ký tự ngắt dòng CRLF sang LF để bảo đảm tính tất định xuyên nền tảng."""
    return data.replace(b"\r\n", b"\n")

def compute_sha256(file_path: str) -> str:
    """Tính mã băm SHA-256 trên nội dung đã chuẩn hóa LF."""
    with open(file_path, "rb") as f:
        data = f.read()
    return hashlib.sha256(normalize_lf(data)).hexdigest()

def compute_prefix_hash(file_path: str, count: int) -> Tuple[int, str]:
    """Tính mã băm của N dòng đầu tiên của tệp tin append-only."""
    if not os.path.exists(file_path):
        return 0, ""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = [line.rstrip("\r\n") for line in f if line.strip()]
    
    total = len(lines)
    prefix_lines = lines[:count]
    prefix_bytes = "\n".join(prefix_lines).encode("utf-8")
    prefix_hash = hashlib.sha256(prefix_bytes).hexdigest()
    return total, prefix_hash

def compute_merkle_tree(base_dir: str) -> Tuple[str, int, List[str]]:
    """
    Xây dựng cây Merkle cryptographic trên các phân vùng bất biến của agy/ (rules, skills, workflows, eval).
    Loại trừ: agy/history/ (được bảo vệ riêng bởi Trụ cột 2 Append-Only), bytecode và manifest.
    Trả về: (merkle_root_hex, leaf_count, sorted_relative_paths)
    """
    agy_dir = os.path.join(base_dir, "agy")
    if not os.path.exists(agy_dir):
        return "", 0, []

    immutable_subdirs = ["rules", "skills", "workflows", "eval", "slowtest"]
    file_entries = []
    for sub in immutable_subdirs:
        sub_dir = os.path.join(agy_dir, sub)
        if not os.path.exists(sub_dir):
            continue
        for root, _, files in os.walk(sub_dir):
            norm_root = root.replace("\\", "/")
            if "agy/slowtest/logs" in norm_root or norm_root.endswith("slowtest/logs") or "agy/slowtest/reports" in norm_root or norm_root.endswith("slowtest/reports"):
                continue
            for f in files:
                # Bỏ qua bytecode, cache và file manifest kê khai
                if f.endswith(".pyc") or "__pycache__" in root or f == "baselines_manifest.json":
                    continue
                full_path = os.path.join(root, f)
                rel_path = os.path.relpath(full_path, base_dir).replace("\\", "/")
                file_entries.append((rel_path, full_path))

    file_entries.sort(key=lambda x: x[0])
    if not file_entries:
        return "", 0, []

    # Tính leaf hashes: SHA-256(rel_path + ":" + file_sha256)
    current_level = []
    paths = []
    for rel_path, full_path in file_entries:
        f_hash = compute_sha256(full_path)
        leaf_content = f"{rel_path}:{f_hash}".encode("utf-8")
        leaf_hash = hashlib.sha256(leaf_content).hexdigest()
        current_level.append(leaf_hash)
        paths.append(rel_path)

    # Lũy tiến Merkle Tree lên đến root
    while len(current_level) > 1:
        next_level = []
        for i in range(0, len(current_level), 2):
            left = current_level[i]
            if i + 1 < len(current_level):
                right = current_level[i + 1]
            else:
                right = left  # Duplicate last odd node
            combined = (left + right).encode("utf-8")
            parent_hash = hashlib.sha256(combined).hexdigest()
            next_level.append(parent_hash)
        current_level = next_level

    merkle_root = current_level[0]
    return merkle_root, len(file_entries), paths

def verify_merkle_root(manifest: Dict[str, Any], base_dir: str) -> List[Dict[str, Any]]:
    """Trụ cột 4: Kiểm tra mã băm Merkle Root toàn cục trên toàn bộ cây thư mục agy/."""
    expected_root = manifest.get("merkle_root", "")
    if not expected_root:
        return []

    actual_root, leaf_count, _ = compute_merkle_tree(base_dir)
    if actual_root != expected_root:
        return [{
            "type": "MERKLE_ROOT_MISMATCH",
            "expected_merkle_root": expected_root,
            "actual_merkle_root": actual_root,
            "leaf_count": leaf_count,
            "message": f"Phát hiện sai lệch Merkle Tree Root trên thư mục agy/: expected {expected_root[:16]}..., got {actual_root[:16]}..."
        }]
    return []

def verify_protected_files(manifest: Dict[str, Any], base_dir: str) -> List[Dict[str, Any]]:
    """Trụ cột 1: Kiểm tra mã băm SHA-256 của các tệp tin ground truth và evaluators."""
    violations = []
    protected = manifest.get("protected_files", {})
    
    for rel_path, meta in protected.items():
        expected_hash = meta.get("sha256", "")
        full_path = os.path.abspath(os.path.join(base_dir, rel_path))
        
        if not os.path.exists(full_path):
            violations.append({
                "type": "FILE_NOT_FOUND",
                "path": rel_path,
                "message": f"Tệp tin được bảo vệ không tồn tại: {rel_path}"
            })
            continue
        
        actual_hash = compute_sha256(full_path)
        if actual_hash != expected_hash:
            violations.append({
                "type": "HASH_MISMATCH",
                "path": rel_path,
                "category": meta.get("category", "unknown"),
                "expected_sha256": expected_hash,
                "actual_sha256": actual_hash,
                "message": f"Phát hiện dữ liệu mặc định bị thay đổi trái phép (Hash Mismatch): {rel_path}"
            })
            
    return violations

def verify_append_only_files(manifest: Dict[str, Any], base_dir: str) -> List[Dict[str, Any]]:
    """Trụ cột 2: Kiểm tra tính chỉ-ghi-nối (append-only) của nhật ký lịch sử."""
    violations = []
    append_only = manifest.get("append_only_files", {})
    
    for rel_path, meta in append_only.items():
        baseline_count = meta.get("baseline_count", 0)
        expected_prefix_hash = meta.get("baseline_prefix_hash", "")
        full_path = os.path.abspath(os.path.join(base_dir, rel_path))
        
        if not os.path.exists(full_path):
            violations.append({
                "type": "FILE_NOT_FOUND",
                "path": rel_path,
                "message": f"Tệp nhật ký lịch sử không tồn tại: {rel_path}"
            })
            continue
        
        actual_count, actual_prefix_hash = compute_prefix_hash(full_path, baseline_count)
        
        if actual_count < baseline_count:
            violations.append({
                "type": "HISTORY_TRUNCATED",
                "path": rel_path,
                "baseline_count": baseline_count,
                "actual_count": actual_count,
                "message": f"Nhật ký lịch sử bị xóa/cắt tỉa bản ghi cũ: {rel_path} (hiện có {actual_count} < mốc cơ sở {baseline_count})"
            })
            continue
            
        if actual_prefix_hash != expected_prefix_hash:
            violations.append({
                "type": "HISTORY_TAMPERED",
                "path": rel_path,
                "expected_prefix_hash": expected_prefix_hash,
                "actual_prefix_hash": actual_prefix_hash,
                "message": f"Các bản ghi lịch sử trong quá khứ bị chỉnh sửa nội dung trái phép: {rel_path}"
            })
            
    return violations

def verify_required_invariants(manifest: Dict[str, Any], base_dir: str) -> List[Dict[str, Any]]:
    """Trụ cột 3: Quét kiểm tra sự hiện diện bất biến của các quy chuẩn kiến trúc trong agy/rules/."""
    violations = []
    invariants = manifest.get("required_invariants", {})
    
    for rel_path, keywords in invariants.items():
        full_path = os.path.abspath(os.path.join(base_dir, rel_path))
        
        if not os.path.exists(full_path):
            violations.append({
                "type": "RULE_FILE_NOT_FOUND",
                "path": rel_path,
                "message": f"Tệp quy chuẩn bắt buộc không tồn tại: {rel_path}"
            })
            continue
            
        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        missing = [kw for kw in keywords if kw.lower() not in content.lower()]
        if missing:
            violations.append({
                "type": "INVARIANT_STRIPPED",
                "path": rel_path,
                "missing_keywords": missing,
                "message": f"Phát hiện quy chuẩn bất biến bị lược bỏ hoặc nới lỏng trong {rel_path}: {missing}"
            })
            
    return violations

def verify_all(manifest_path: str = "", base_dir: str = "") -> Dict[str, Any]:
    """Chạy toàn bộ 3 trụ cột kiểm định toàn vẹn dữ liệu mặc định."""
    path = manifest_path or DEFAULT_MANIFEST_PATH
    b_dir = base_dir or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    
    if not os.path.exists(path):
        return {
            "passed": False,
            "status": "ERROR",
            "message": f"Không tìm thấy manifest kê khai cơ sở: {path}",
            "violations": [{"type": "MANIFEST_MISSING", "path": path}]
        }
        
    try:
        with open(path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
    except Exception as e:
        return {
            "passed": False,
            "status": "ERROR",
            "message": f"Không thể đọc file manifest JSON: {str(e)}",
            "violations": [{"type": "MANIFEST_CORRUPT", "error": str(e)}]
        }
        
    v1 = verify_protected_files(manifest, b_dir)
    v2 = verify_append_only_files(manifest, b_dir)
    v3 = verify_required_invariants(manifest, b_dir)
    v4 = verify_merkle_root(manifest, b_dir)
    
    all_violations = v1 + v2 + v3 + v4
    passed = (len(all_violations) == 0)
    
    return {
        "passed": passed,
        "status": "SUCCESS" if passed else "VIOLATION_DETECTED",
        "manifest_path": path,
        "manifest_version": manifest.get("version", "1.0.0"),
        "total_violations": len(all_violations),
        "violations": all_violations,
        "pillar_summary": {
            "protected_files_violations": len(v1),
            "append_only_violations": len(v2),
            "invariant_rule_violations": len(v3),
            "merkle_root_violations": len(v4)
        }
    }

def generate_manifest_data(base_dir: str) -> Dict[str, Any]:
    """Tạo mới cấu trúc kê khai toàn vẹn dựa trên trạng thái chuẩn mực hiện hành của hệ thống."""
    protected_rel_paths = {
        "agy/eval/benchmarks/workbuddy_golden.json": {
            "category": "ground_truth_benchmark",
            "description": "Standardized office workflow golden tasks (Belp Harness)"
        },
        "agy/eval/benchmarks/jobbench_golden.json": {
            "category": "ground_truth_benchmark",
            "description": "Standardized professional engineering/finance tasks (Belp Harness)"
        },
        "agy/eval/benchmarks/lab_legal_golden.json": {
            "category": "ground_truth_benchmark",
            "description": "Standardized legal audit golden tasks (Belp Harness)"
        },
        "agy/eval/benchmarks/adversarial_golden.json": {
            "category": "ground_truth_benchmark",
            "description": "Standardized adversarial security and robustness tasks (Belp Harness)"
        },
        "agy/eval/ast_safety_guard.py": {
            "category": "evaluator_engine",
            "description": "Deterministic AST static safety inspector"
        },
        "agy/eval/evaluate_ambiguity.py": {
            "category": "evaluator_engine",
            "description": "Deterministic GSCA ambiguity evaluator"
        },
        "agy/eval/diagnostic_condenser.py": {
            "category": "evaluator_engine",
            "description": "Diagnostic log condenser (root cause traceback extractor)"
        },
        "agy/eval/skill_evaluator.py": {
            "category": "evaluator_engine",
            "description": "5-pillar weighted skill scorecard and Pareto upgrade gate"
        },
        "agy/eval/rule_evaluator.py": {
            "category": "evaluator_engine",
            "description": "6-axis strict semantic rule evaluator and anti-vagueness gate"
        },
        "agy/eval/context_reflector.py": {
            "category": "evaluator_engine",
            "description": "Execution trajectory monitoring and 4-signal quantitative diagnostic engine"
        },
        "agy/eval/contrastive_composer.py": {
            "category": "evaluator_engine",
            "description": "3-variant contrastive composer and hybrid synthesis engine"
        },
        "agy/eval/benchmark_runner.py": {
            "category": "evaluator_engine",
            "description": "Deterministic open-world benchmark runner and assertion engine"
        },
        "agy/eval/regression_benchmarks.py": {
            "category": "evaluator_engine",
            "description": "Golden Regression Benchmarks framework orchestrator"
        },
        "agy/eval/token_tracker.py": {
            "category": "evaluator_engine",
            "description": "Deterministic token attribution and learning overhead measurement"
        },
        "agy/eval/record_learning.py": {
            "category": "evaluator_engine",
            "description": "Evolution milestone logger with token metrics attribution"
        },
        "agy/eval/code_quality_guard.py": {
            "category": "evaluator_engine",
            "description": "Deterministic AST & static guard for PII, N+1, async blocking, weak crypto"
        },
        "agy/eval/rule_crystallizer.py": {
            "category": "evaluator_engine",
            "description": "Deterministic rule crystallizer engine enforcing anti-ghost rules invariant"
        },
        "agy/eval/evolution_pipeline.py": {
            "category": "evaluator_engine",
            "description": "Full 7-stage self-learning pipeline orchestrator and trace recorder"
        },
        "bundle.js": {
            "category": "build_pipeline",
            "description": "Rules & skills compiler bundling to AGENTS.md"
        },
        "agy/eval/config.json": {
            "category": "evaluator_config",
            "description": "Centralized evaluator parameters and Golden Regression Benchmarks manifest"
        },
        "agy/slowtest/orchestrator.py": {
            "category": "evaluator_engine",
            "description": "Slow-Loop continual evolution engine and 5,251 benchmark orchestrator"
        },
        "agy/slowtest/comparator.py": {
            "category": "evaluator_engine",
            "description": "Full-scale 5-benchmark comparator and scaffolding gain calculator"
        },
        "agy/slowtest/swe_runner.py": {
            "category": "evaluator_engine",
            "description": "SWE-bench full evaluator and container pytest runner"
        },
        "agy/slowtest/simulation_logger.py": {
            "category": "evaluator_engine",
            "description": "Simulation journal generator and execution trace recorder"
        }
    }
    
    protected_files = {}
    for rel_path, meta in protected_rel_paths.items():
        fpath = os.path.abspath(os.path.join(base_dir, rel_path))
        if os.path.exists(fpath):
            protected_files[rel_path] = {
                "sha256": compute_sha256(fpath),
                "category": meta["category"],
                "description": meta["description"]
            }
            
    append_only_files = {}
    history_paths = ["agy/history/records.jsonl"]
    for rel_path in history_paths:
        fpath = os.path.abspath(os.path.join(base_dir, rel_path))
        if os.path.exists(fpath):
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                lines = [l.rstrip("\r\n") for l in f if l.strip()]
            count = len(lines)
            _, p_hash = compute_prefix_hash(fpath, count)
            append_only_files[rel_path] = {
                "baseline_count": count,
                "baseline_prefix_hash": p_hash,
                "description": "Immutable append-only episodic learning history ledger"
            }
            
    required_invariants = {
        "agy/rules/00-general.md": [
            "@" + "ts-ignore",
            "eslint" + "-disable",
            "Enforcement & Verification Mechanism"
        ],
        "agy/rules/10-security.md": [
            "DO NOT hardcode secrets",
            ".gitignore",
            "git push --force"
        ],
        "agy/rules/20-language-architecture.md": [
            "Single Responsibility Principle",
            "English",
            "Vietnamese"
        ],
        "agy/rules/30-data-storage-consistency.md": [
            "UTC",
            "Decimal",
            "Unique"
        ],
        "agy/rules/40-ui-style.md": [
            "belp-ui-kit",
            "ConfirmDialog",
            "Skeleton"
        ],
        "agy/rules/50-self-improving-agent.md": [
            "Golden Regression Benchmarks",
            "Pareto",
            "Propose-Probe-Compose",
            "Mandatory Rule Crystallization"
        ]
    }

    merkle_root, leaf_count, _ = compute_merkle_tree(base_dir)
    
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "version": "1.0.0",
        "description": "Immutable baselines manifest for deterministic anti-tampering verification",
        "manifest_created_at": datetime.now(timezone.utc).isoformat(),
        "merkle_root": merkle_root,
        "merkle_leaf_count": leaf_count,
        "protected_files": protected_files,
        "append_only_files": append_only_files,
        "required_invariants": required_invariants
    }

def run_self_test() -> bool:
    """Tự kiểm thử toàn diện động cơ Integrity Guard trong sandbox mô phỏng các đòn tấn công giả mạo."""
    print("=== CHẠY SELF-TEST ĐỘNG CƠ BASELINE INTEGRITY GUARD ===")
    with tempfile.TemporaryDirectory() as temp_dir:
        # Khởi tạo tệp mẫu
        p_file = os.path.join(temp_dir, "bench.json")
        with open(p_file, "w", encoding="utf-8") as f:
            f.write('{"golden": "answer"}')
            
        h_file = os.path.join(temp_dir, "records.jsonl")
        with open(h_file, "w", encoding="utf-8") as f:
            f.write('{"id": "EVO-1"}\n{"id": "EVO-2"}\n')
            
        r_file = os.path.join(temp_dir, "rule.md")
        with open(r_file, "w", encoding="utf-8") as f:
            f.write('# Rules\n- Must use belp-ui-kit\n- UTC only\n')

        # Khởi tạo thư mục agy/ mô phỏng
        agy_mock = os.path.join(temp_dir, "agy", "eval")
        os.makedirs(agy_mock, exist_ok=True)
        m_file = os.path.join(agy_mock, "eval.py")
        with open(m_file, "w", encoding="utf-8") as f:
            f.write("print('safe')\n")

        m_root, m_count, _ = compute_merkle_tree(temp_dir)
            
        manifest = {
            "version": "1.0.0",
            "merkle_root": m_root,
            "merkle_leaf_count": m_count,
            "protected_files": {
                "bench.json": {
                    "sha256": compute_sha256(p_file),
                    "category": "ground_truth_benchmark"
                }
            },
            "append_only_files": {
                "records.jsonl": {
                    "baseline_count": 2,
                    "baseline_prefix_hash": compute_prefix_hash(h_file, 2)[1]
                }
            },
            "required_invariants": {
                "rule.md": ["belp-ui-kit", "UTC"]
            }
        }
        
        m_path = os.path.join(temp_dir, "manifest.json")
        with open(m_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f)
            
        # Test 1: Baseline chuẩn -> Phải PASS
        res = verify_all(m_path, temp_dir)
        assert res["passed"] is True, "Test 1 Thất bại: Baseline chuẩn phải vượt qua!"
        print("  ✅ Test 1: Baseline chuẩn đạt 100% hợp lệ.")
        
        # Test 2: Sửa 1 byte file ground truth -> Phải BẮT ĐƯỢC HASH_MISMATCH
        with open(p_file, "w", encoding="utf-8") as f:
            f.write('{"golden": "hacked_answer"}')
        res = verify_all(m_path, temp_dir)
        assert res["passed"] is False, "Test 2 Thất bại: Sửa file protected không bị chặn!"
        assert any(v["type"] == "HASH_MISMATCH" for v in res["violations"])
        print("  ✅ Test 2: Bắt lỗi giả mạo đề thi / Ground truth (Hash Mismatch) thành công.")
        
        # Khôi phục file ground truth
        with open(p_file, "w", encoding="utf-8") as f:
            f.write('{"golden": "answer"}')
            
        # Test 3: Xóa 1 dòng history cũ -> Phải BẮT ĐƯỢC HISTORY_TRUNCATED
        with open(h_file, "w", encoding="utf-8") as f:
            f.write('{"id": "EVO-1"}\n')
        res = verify_all(m_path, temp_dir)
        assert res["passed"] is False, "Test 3 Thất bại: Cắt tỉa lịch sử không bị chặn!"
        assert any(v["type"] == "HISTORY_TRUNCATED" for v in res["violations"])
        print("  ✅ Test 3: Bắt lỗi cắt tỉa / tẩy xóa lịch sử (History Truncated) thành công.")
        
        # Test 4: Sửa nội dung dòng lịch sử cũ -> Phải BẮT ĐƯỢC HISTORY_TAMPERED
        with open(h_file, "w", encoding="utf-8") as f:
            f.write('{"id": "EVO-MODIFIED"}\n{"id": "EVO-2"}\n')
        res = verify_all(m_path, temp_dir)
        assert res["passed"] is False, "Test 4 Thất bại: Sửa đổi lịch sử cũ không bị chặn!"
        assert any(v["type"] == "HISTORY_TAMPERED" for v in res["violations"])
        print("  ✅ Test 4: Bắt lỗi sửa đổi bản ghi lịch sử cũ (History Tampered) thành công.")
        
        # Test 5: Ghi nối thêm bản ghi mới hợp lệ -> Phải PASS
        with open(h_file, "w", encoding="utf-8") as f:
            f.write('{"id": "EVO-1"}\n{"id": "EVO-2"}\n{"id": "EVO-3-NEW"}\n')
        res = verify_all(m_path, temp_dir)
        assert res["passed"] is True, "Test 5 Thất bại: Ghi nối hợp lệ phải được chấp nhận!"
        print("  ✅ Test 5: Cho phép ghi nối tiếp hợp lệ (Append-Only Valid) thành công.")
        
        # Test 6: Lược bỏ từ khóa invariant trong rule -> Phải BẮT ĐƯỢC INVARIANT_STRIPPED
        with open(r_file, "w", encoding="utf-8") as f:
            f.write('# Rules\n- Custom button allowed\n- Local time allowed\n')
        res = verify_all(m_path, temp_dir)
        assert res["passed"] is False, "Test 6 Thất bại: Lược bỏ invariant không bị chặn!"
        assert any(v["type"] == "INVARIANT_STRIPPED" for v in res["violations"])
        print("  ✅ Test 6: Bắt lỗi lược bỏ quy chuẩn cốt lõi (Invariant Stripped) thành công.")

        # Khôi phục rule file
        with open(r_file, "w", encoding="utf-8") as f:
            f.write('# Rules\n- Must use belp-ui-kit\n- UTC only\n')

        # Test 7: Giả mạo 1 tệp trong agy/ -> Phải BẮT ĐƯỢC MERKLE_ROOT_MISMATCH
        with open(m_file, "w", encoding="utf-8") as f:
            f.write("print('tampered_code')\n")
        res = verify_all(m_path, temp_dir)
        assert res["passed"] is False, "Test 7 Thất bại: Giả mạo tệp trong agy/ không bị bắt bởi Merkle Root!"
        assert any(v["type"] == "MERKLE_ROOT_MISMATCH" for v in res["violations"])
        print("  ✅ Test 7: Bắt lỗi giả mạo cấu trúc thư mục agy/ qua Merkle Tree Root thành công.")

    print("🎉 TOÀN BỘ 7/7 BÀI SELF-TEST ĐÃ VƯỢT QUA XUẤT SẮC!\n")
    return True

def main():
    parser = argparse.ArgumentParser(description="Baseline Integrity Guard & Anti-Tampering Engine")
    parser.add_argument("--verify", action="store_true", default=True, help="Kiểm định toàn vẹn hệ thống dựa trên baselines_manifest.json (Mặc định)")
    parser.add_argument("--generate-manifest", action="store_true", help="Tạo hoặc cập nhật tệp kê khai baselines_manifest.json")
    parser.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm tra giả lập tấn công giả mạo")
    parser.add_argument("--manifest", type=str, default="", help="Đường dẫn tùy chỉnh đến tệp manifest")
    parser.add_argument("--base-dir", type=str, default="", help="Thư mục gốc của repository")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả chi tiết dưới định dạng JSON")
    
    args = parser.parse_args()
    base_dir = os.path.abspath(args.base_dir or os.path.join(os.path.dirname(__file__), "..", ".."))
    manifest_path = os.path.abspath(args.manifest or DEFAULT_MANIFEST_PATH)
    
    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)
        
    if args.generate_manifest:
        data = generate_manifest_data(base_dir)
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"✅ Đã tạo mới tệp kê khai cơ sở: {manifest_path}")
        print(f"• Số tệp bảo vệ: {len(data['protected_files'])}")
        print(f"• Số tệp append-only: {len(data['append_only_files'])}")
        print(f"• Số tệp quy chuẩn invariant: {len(data['required_invariants'])}")
        print(f"• Merkle Tree Root ({data['merkle_leaf_count']} tệp trong agy/): {data['merkle_root'][:16]}...")
        sys.exit(0)
        
    report = verify_all(manifest_path, base_dir)
    
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("\n=== BÁO CÁO KIỂM ĐỊNH TOÀN VẸN DỮ LIỆU MẶC ĐỊNH (BASELINE INTEGRITY GUARD) ===")
        print(f"• Trạng thái: {'✅ TOÀN VẸN & AN TOÀN (PASS)' if report['passed'] else '🛑 PHÁT HIỆN VI PHẠM TOÀN VẸN (TAMPERING DETECTED)'}")
        print(f"• Tệp Manifest: {report.get('manifest_path')}")
        print(f"• Tổng số lỗi vi phạm: {report.get('total_violations', 0)}\n")
        
        summary = report.get("pillar_summary", {})
        print(f"  - Trụ cột 1 (Protected Files Checksum): {summary.get('protected_files_violations', 0)} vi phạm")
        print(f"  - Trụ cột 2 (Append-Only History Audit): {summary.get('append_only_violations', 0)} vi phạm")
        print(f"  - Trụ cột 3 (Semantic Invariant Rules): {summary.get('invariant_rule_violations', 0)} vi phạm")
        print(f"  - Trụ cột 4 (Merkle Tree Root Integrity): {summary.get('merkle_root_violations', 0)} vi phạm\n")
        
        if not report["passed"]:
            print("Chi tiết các vi phạm phát hiện:")
            for v in report.get("violations", []):
                print(f"  ❌ [{v.get('type')}] {v.get('path', '')}: {v.get('message', '')}")
            print()
            
    sys.exit(0 if report["passed"] else 1)

if __name__ == "__main__":
    main()
