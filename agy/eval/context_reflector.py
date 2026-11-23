#!/usr/bin/env python3
"""
context_reflector.py - Bộ Soi Chiếu & Chẩn Đoán Quỹ Đạo Thực Thi (Context Reflector Engine)
Đóng vai trò là "hệ thống miễn dịch nhận thức", liên tục giám sát quỹ đạo hành động
(Execution Trajectory) của Agent trong thời gian thực để ngăn chặn các vòng lặp bế tắc
và nhận diện chính xác 4 tín hiệu tự học định lượng:

  1. Bẫy Cực Tiểu Địa Phương (Local Minimum Trap): Lỗi lặp lại liên tiếp >= threshold.
  2. Trôi Dạt Ngữ Cảnh (Context Drift): Sửa file ngoài phạm vi (Scope) hoặc vi phạm Constraints.
  3. Tín Hiệu Đính Chính (User Correction Signal): Bắt các từ khóa uốn nắn hành vi từ người dùng.
  4. Hồi Quy Nhận Thức (Cognitive Regression): Làm gãy đổ unit tests hoặc regression benchmarks.
"""

import sys
import os
import re
import json
import argparse
from typing import Dict, List, Any, Optional

DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

FALLBACK_CONFIG = {
    "max_consecutive_errors_threshold": 2,
    "user_correction_keywords": [
        r"\bsai rồi\b", r"\blại sai\b", r"\bbắt buộc\b", r"\btuyệt đối cấm\b",
        r"\bđừng làm\b", r"\bsửa lại\b", r"\blỏng quá\b", r"\bchưa thấy\b",
        r"\bkhông được\b", r"\bđổi lại\b", r"\bback lại\b", r"\byêu cầu\b",
        r"\blàm lại\b", r"\bnhầm rồi\b", r"\bchưa đúng\b", r"\bkhông đúng\b",
        r"\bsai sót\b", r"\blỗi rồi\b", r"\blại lỗi\b", r"\bquá lỏng\b",
        r"\bnâng độ chặt\b", r"\bsiết chặt\b", r"\bnghiêm ngặt\b",
        r"\bkhông được phép\b", r"\bcấm tuyệt đối\b", r"\bhủy bỏ\b",
        r"\bxóa đi\b", r"\brollback\b", r"\bthiếu rồi\b", r"\bchưa đủ\b",
        r"\bchưa xong\b", r"\bwrong\b", r"\bincorrect\b", r"\bdo not\b",
        r"\bmust not\b", r"\bfix this\b", r"\brevert\b", r"\bstricter\b",
        r"\btoo loose\b", r"\bnot allowed\b", r"\bprohibited\b",
        r"\bnever do\b", r"\bfail\b"
    ]
}

def load_config() -> Dict[str, Any]:
    if os.path.exists(DEFAULT_CONFIG_PATH):
        try:
            with open(DEFAULT_CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("reflector", FALLBACK_CONFIG)
        except Exception:
            pass
    return FALLBACK_CONFIG

def detect_user_correction_signal(user_prompt: str, cfg: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Tín hiệu 2: Nhận diện đính chính từ người dùng."""
    keywords = cfg.get("user_correction_keywords", FALLBACK_CONFIG["user_correction_keywords"])
    detected = []
    for kw in keywords:
        if re.search(kw, user_prompt, re.IGNORECASE):
            detected.append(kw)
    return (len(detected) > 0, detected)

def detect_local_minimum_trap(trajectory_steps: List[Dict[str, Any]], threshold: int = 3) -> Dict[str, Any]:
    """Tín hiệu 1: Nhận diện bẫy bế tắc lặp lỗi liên tiếp."""
    consecutive_errors = 0
    last_error_signature = ""
    error_clusters = []

    for step in trajectory_steps:
        status = step.get("status", "")
        error_msg = step.get("error", "") or step.get("content", "")
        
        if status in ["ERROR", "FAILED"] or "error" in error_msg.lower():
            # Tạo chữ ký ngắn gọn của lỗi
            sig = re.sub(r"\s+", " ", error_msg[:120].strip())
            if sig == last_error_signature:
                consecutive_errors += 1
            else:
                consecutive_errors = 1
                last_error_signature = sig
                
            if consecutive_errors >= threshold:
                error_clusters.append({
                    "signature": last_error_signature,
                    "consecutive_count": consecutive_errors
                })
        else:
            consecutive_errors = 0
            last_error_signature = ""

    is_trapped = len(error_clusters) > 0
    return {
        "trapped": is_trapped,
        "max_threshold": threshold,
        "clusters": error_clusters
    }

def detect_context_drift(touched_files: List[str], declared_scope: List[str]) -> Dict[str, Any]:
    """Tín hiệu 3: Nhận diện trôi dạt ngữ cảnh (sửa file ngoài Scope)."""
    if not declared_scope:
        return {"drift_detected": False, "out_of_scope_files": []}
        
    out_of_scope = []
    for tf in touched_files:
        norm_tf = tf.replace("\\", "/").lower()
        matched = False
        for sc in declared_scope:
            norm_sc = sc.replace("\\", "/").lower()
            if norm_sc in norm_tf or norm_tf in norm_sc:
                matched = True
                break
        if not matched:
            out_of_scope.append(tf)

    return {
        "drift_detected": len(out_of_scope) > 0,
        "declared_scope": declared_scope,
        "out_of_scope_files": out_of_scope
    }

def detect_cognitive_regression(benchmark_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Tín hiệu 4: Nhận diện hồi quy nhận thức (làm gãy benchmarks sẵn có)."""
    regressed_benchmarks = []
    for b in benchmark_results:
        if not b.get("passed", True):
            regressed_benchmarks.append({
                "id": b.get("id", "unknown"),
                "name": b.get("name", "unnamed"),
                "error": b.get("error") or b.get("stderr", "Benchmark Failed")
            })

    return {
        "regression_detected": len(regressed_benchmarks) > 0,
        "regressed_count": len(regressed_benchmarks),
        "regressed_benchmarks": regressed_benchmarks
    }

try:
    from scope_classifier import classify_learning_scope
except ImportError:
    try:
        from agy.eval.scope_classifier import classify_learning_scope
    except ImportError:
        classify_learning_scope = None

def diagnose_session(
    user_prompt: str = "",
    trajectory_steps: List[Dict[str, Any]] = None,
    touched_files: List[str] = None,
    declared_scope: List[str] = None,
    benchmark_results: List[Dict[str, Any]] = None,
    cfg: Dict[str, Any] = None
) -> Dict[str, Any]:
    config = cfg or load_config()
    thresh = config.get("max_consecutive_errors_threshold", 3)

    sig1 = detect_local_minimum_trap(trajectory_steps or [], thresh)
    sig2, kw_detected = detect_user_correction_signal(user_prompt or "", config)
    sig3 = detect_context_drift(touched_files or [], declared_scope or [])
    sig4 = detect_cognitive_regression(benchmark_results or [])

    signals_active = {
        "local_minimum_trap": sig1["trapped"],
        "user_correction": sig2,
        "context_drift": sig3["drift_detected"],
        "cognitive_regression": sig4["regression_detected"]
    }

    should_trigger_stage08 = any(signals_active.values())

    scope_eval = None
    if classify_learning_scope and (sig2 or should_trigger_stage08):
        scope_eval = classify_learning_scope(user_prompt=user_prompt or "")

    return {
        "should_trigger_stage08": should_trigger_stage08,
        "active_signals_count": sum(1 for v in signals_active.values() if v),
        "signals": {
            "signal_1_local_minimum": sig1,
            "signal_2_user_correction": {
                "detected": sig2,
                "keywords": kw_detected
            },
            "signal_3_context_drift": sig3,
            "signal_4_cognitive_regression": sig4
        },
        "scope_assessment": scope_eval,
        "recommendation": (
            f"🚨 KÍCH HOẠT STAGE 08 ({'GLOBAL_TECHNICAL' if scope_eval and scope_eval.get('scope') == 'GLOBAL_TECHNICAL' else 'LOCAL_DOMAIN'}): Phát hiện tín hiệu tự học. Triệu hồi Context Triad."
            if should_trigger_stage08
            else "✅ QUỸ ĐẠO BÌNH THƯỜNG: Không có tín hiệu bế tắc, cho phép tiếp tục SDLC tiêu chuẩn."
        )
    }

def run_self_test() -> bool:
    print("=== CHẠY SELF-TEST ĐỘNG CƠ CONTEXT REFLECTOR ===")
    cfg = FALLBACK_CONFIG

    # Test 1: Bẫy bế tắc cục bộ (>= 2 lỗi giống nhau ở chế độ 5X Strict)
    steps = [
        {"status": "ERROR", "error": "TS2322: Type string is not assignable to type number"},
        {"status": "ERROR", "error": "TS2322: Type string is not assignable to type number"}
    ]
    res1 = detect_local_minimum_trap(steps, threshold=2)
    assert res1["trapped"] is True, "Test 1 Thất bại: Không nhận diện được bẫy bế tắc!"
    print("  ✅ Test 1: Nhận diện bẫy bế tắc cục bộ (Local Minimum Trap >= 2) thành công.")

    # Test 2: Tín hiệu đính chính từ người dùng
    prompt = "Sửa sai rồi, rule thêm mới đang hơi lỏng quá, bắt buộc phải có kiểm tra!"
    res2, kws = detect_user_correction_signal(prompt, cfg)
    assert res2 is True and len(kws) >= 2, "Test 2 Thất bại: Không bắt được từ khóa đính chính!"
    print(f"  ✅ Test 2: Bắt được tín hiệu đính chính của người dùng ({kws}).")

    # Test 3: Trôi dạt ngữ cảnh (Context Drift)
    scope = ["src/auth/login.ts", "docs/REQUIREMENTS.md"]
    touched = ["src/auth/login.ts", "src/payment/billing_engine.ts"] # billing_engine ngoài scope
    res3 = detect_context_drift(touched, scope)
    assert res3["drift_detected"] is True, "Test 3 Thất bại: Không phát hiện file ngoài scope!"
    print("  ✅ Test 3: Nhận diện trôi dạt ngữ cảnh (Context Drift) thành công.")

    # Test 4: Hồi quy nhận thức (Cognitive Regression)
    benchmarks = [
        {"id": "bench_01", "passed": True},
        {"id": "bench_02", "passed": False, "error": "Linter failed on rule"}
    ]
    res4 = detect_cognitive_regression(benchmarks)
    assert res4["regression_detected"] is True, "Test 4 Thất bại: Không phát hiện hồi quy benchmark!"
    print("  ✅ Test 4: Nhận diện hồi quy nhận thức (Cognitive Regression) thành công.")

    print("🎉 TOÀN BỘ 4 BÀI SELF-TEST CỦA CONTEXT REFLECTOR ĐÃ VƯỢT QUA XUẤT SẮC!\n")
    return True

def main():
    parser = argparse.ArgumentParser(description="Deterministic Context Reflector Engine")
    parser.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm tra giả lập chẩn đoán")
    parser.add_argument("--user-prompt", type=str, default="", help="Câu nhắc người dùng cần chẩn đoán")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả chi tiết dưới định dạng JSON")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    diag = diagnose_session(user_prompt=args.user_prompt)

    if args.json:
        print(json.dumps(diag, indent=2, ensure_ascii=False))
    else:
        print("\n=== BÁO CÁO SOI CHIẾU NGỮ CẢNH (CONTEXT REFLECTOR) ===")
        print(f"• Kích hoạt Tầng 3 (Tự học): {'🚨 CÓ' if diag['should_trigger_stage08'] else '✅ KHÔNG'}")
        print(f"• Số tín hiệu kích hoạt: {diag['active_signals_count']}/4")
        print(f"\nKhuyến nghị: {diag['recommendation']}\n")

    sys.exit(0)

if __name__ == "__main__":
    main()
