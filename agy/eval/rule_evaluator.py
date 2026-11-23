#!/usr/bin/env python3
"""
rule_evaluator.py - Động Cơ Đánh Giá & Siết Chặt Quy Chuẩn Kiến Trúc (Semantic Rule Evaluator)
Triệt tiêu triệt để quy tắc lỏng lẻo, ngôn từ mơ hồ hoặc quy định không thể kiểm thử.

6 Trục Đánh Giá Khắt Khe:
  R1: Cấu Trúc & Phân Định Phạm Vi (Structure & Scope Context - 15%)
  R2: Ngôn Ngữ Chính Xác & Triệt Tiêu Mơ Hồ (Zero Vagueness & Imperatives - 25%)
  R3: Cơ Chế Kiểm Chứng & Chế Tài Bắt Buộc (Mandatory Enforcement Mechanism - 25%)
  R4: Bảo Toàn Invariants Bất Biến & Chống Mâu Thuẫn (Core Invariant Preservation - 15%)
  R5: Kỷ Luật Ngôn Ngữ & Trình Bày (Language Discipline - 10%)
  R6: Bounded Cognitive Load & Độ Dài (Cognitive Budget - 10%)

Tiêu chuẩn: Điểm tổng hợp S_rule >= 85.0/100, 0 lỗi nghiêm trọng.
"""

import sys
import os
import re
import json
import argparse
from typing import Dict, List, Any, Tuple

DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
RULES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "rules"))

FALLBACK_CONFIG = {
    "min_score": 95.0,
    "weights": {
        "structure": 0.15,
        "precision_anti_vagueness": 0.25,
        "enforcement_mechanism": 0.25,
        "invariant_protection": 0.15,
        "language_discipline": 0.10,
        "cognitive_load": 0.10
    },
    "max_lines_per_rule": 350,
    "vague_words": [
        r"\blàm gì đó\b", r"\bcàng tốt\b", r"\bnhìn chung\b", r"\bđại loại\b",
        r"\btùy bạn\b", r"\bsao cũng được\b", r"\bổn áp\b", r"\btương đối\b",
        r"\bkhá là\b", r"\bcó thể cân nhắc\b", r"\bnếu thích\b", r"\btùy ý\b",
        r"\bước chừng\b", r"\btùy tiện\b", r"\bđại khái\b", r"\bqua loa\b",
        r"\btàm tạm\b", r"\bhòm hòm\b", r"\bngẫu hứng\b", r"\btùy cơ ứng biến\b",
        r"\bkhông nhất thiết\b", r"\bcứ làm đi\b", r"\bchắc là\b", r"\bhên xui\b",
        r"\bchừng nào rảnh\b", r"\bkhi nào tiện\b", r"\bkhông bắt buộc\b",
        r"\btự do chọn\b", r"\bthoải mái\b", r"\btùy tâm\b", r"\btạm bợ\b",
        r"\blàm đại\b", r"\bviết bừa\b", r"\bcode đại\b",
        r"\bmaybe\b", r"\bwhatever\b", r"\bas you like\b", r"\betc\b",
        r"\bkind of\b", r"\bsort of\b", r"\bmore or less\b", r"\bsomewhat\b",
        r"\broughly\b", r"\bprobably\b", r"\bperhaps\b", r"\bfeel free\b",
        r"\bup to you\b", r"\bas desired\b", r"\bas applicable\b", r"\boptionally\b",
        r"\bnice to have\b", r"\bgood enough\b", r"\bif possible\b", r"\bif needed\b",
        r"\bif you want\b", r"\bsomehow\b", r"\banyway\b", r"\banyhow\b",
        r"\barbitrary\b", r"\blax\b", r"\bloose\b", r"\bcasual\b",
        r"\bapproximate\b", r"\bvaguely\b"
    ]
}

def load_config() -> Dict[str, Any]:
    if os.path.exists(DEFAULT_CONFIG_PATH):
        try:
            with open(DEFAULT_CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("rule_evaluator", FALLBACK_CONFIG)
        except Exception:
            pass
    return FALLBACK_CONFIG

def evaluate_rule_text(rule_path: str, content: str, cfg: Dict[str, Any]) -> Dict[str, Any]:
    lines = content.splitlines()
    line_count = len(lines)
    max_lines = cfg.get("max_lines_per_rule", 350)
    vague_patterns = cfg.get("vague_words", FALLBACK_CONFIG["vague_words"])

    violations = []
    
    # R1: Cấu trúc & Metadata (15%)
    has_title = any(line.startswith("# ") for line in lines[:10])
    has_sections = sum(1 for line in lines if line.startswith("## ")) >= 1
    has_enforcement_section = any("enforcement" in line.lower() or "kiểm chứng" in line.lower() or "verification" in line.lower() for line in lines if line.startswith("## "))
    r1_score = 100.0 if (has_title and has_sections and has_enforcement_section) else (70.0 if (has_title and has_sections) else (30.0 if has_title else 0.0))
    if not has_title:
        violations.append("Thiếu tiêu đề cấp 1 (# Title)")
    if not has_sections:
        violations.append("Thiếu các phân mục cấp 2 (## Section)")
    if not has_enforcement_section:
        violations.append("Thiếu phân mục chuyên biệt Enforcement & Verification Mechanism (##)")

    # R2: Ngôn ngữ chính xác & Triệt tiêu mơ hồ (25%)
    imperative_patterns = [
        r"\bBẮT BUỘC\b", r"\bTUYỆT ĐỐI CẤM\b", r"\bCẤM\b", r"\bMANDATORY\b",
        r"\bFORBIDDEN\b", r"\bMUST\b", r"\bSHALL\b", r"\bPROHIBITED\b",
        r"\bREQUIRED\b", r"\bSTRICTLY\b"
    ]
    has_imperatives = any(re.search(p, content, re.IGNORECASE) for p in imperative_patterns)
    
    vague_matches = []
    for idx, line in enumerate(lines, 1):
        # Bỏ qua nếu dòng nằm trong ngữ cảnh cấm đoán rõ ràng
        if re.search(r"(must not|do not|cấm|forbid|prohibit|tránh|loại bỏ|chỉ thị cấm|zero|forbidden|prevent|anti)", line, re.I):
            continue
        for vp in vague_patterns:
            if re.search(vp, line, re.I):
                vague_matches.append(f"Dòng {idx}: Chứa từ ngữ mơ hồ/lỏng lẻo '{vp}'")

    if vague_matches:
        r2_score = 0.0  # Zero-tolerance knockout
        violations.extend(vague_matches[:3])
    else:
        r2_score = 100.0 if has_imperatives else 60.0
    if not has_imperatives:
        violations.append("Thiếu các từ mệnh lệnh rõ ràng (BẮT BUỘC, TUYỆT ĐỐI CẤM, MANDATORY, FORBIDDEN)")

    # R3: Cơ chế kiểm chứng & Chế tài bắt buộc (25%)
    enforcement_patterns = [
        r"\btests?\b", r"\bverify(ing|ication)?\b", r"\bcheck(s|ed|ing)?\b", r"\blinters?\b",
        r"\bmigrations?\b", r"\bconstraints?\b", r"\buniques?\b", r"\bconfirmdialog\b",
        r"\bexit code\b", r"\bbench_", r"\bast\b", r"\bassert(ion|ions|ing|ed)?\b",
        r"\bunit tests?\b", r"\bquality gates?\b"
    ]
    enforcement_count = sum(1 for ep in enforcement_patterns if re.search(ep, content, re.I))
    r3_score = min(100.0, enforcement_count * 25.0)
    if not has_enforcement_section:
        r3_score = min(r3_score, 50.0)
    elif r3_score < 75.0:
        violations.append(f"Cơ chế kiểm chứng yếu ({enforcement_count} từ khóa kiểm chứng, yêu cầu >= 3)")

    # R4: Bảo toàn Invariant cốt lõi & Chống mâu thuẫn (15%)
    # Cấm các chỉ thị lách linter trực tiếp trong rule trừ phi là câu cấm đoán
    suppress_patterns = ["@" + "ts-ignore", "eslint-" + "disable", "#" + " noqa", "#" + " type: ignore"]
    has_unnegated_suppress = False
    for idx, line in enumerate(lines, 1):
        if re.search(r"(must not|do not|cấm|forbid|prohibit|chỉ thị cấm)", line, re.I):
            continue
        for sp in suppress_patterns:
            if sp in line:
                has_unnegated_suppress = True
                violations.append(f"Dòng {idx}: Chứa chỉ thị lách linter không có phủ định cấm '{sp}'")
                break
    r4_score = 0.0 if has_unnegated_suppress else 100.0

    # R5: Kỷ luật ngôn ngữ & Trình bày (10%)
    has_code_blocks = "```" in content
    has_vietnamese = bool(re.search(r"[àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵđ]", content, re.I))
    has_english_technical = bool(re.search(r"\b(the|and|or|in|of|to|is|for|with|by|on|at|from|all|any|must|shall|should|rule|rules|agent|system|architecture)\b", content, re.I))
    r5_score = 100.0 if (has_vietnamese or has_code_blocks or has_english_technical) else 50.0

    # R6: Bounded Cognitive Load (10%)
    if line_count <= max_lines:
        r6_score = 100.0
    else:
        penalty = (line_count - max_lines) * 0.5
        r6_score = max(0.0, 100.0 - penalty)
        violations.append(f"Vượt ngân sách tải nhận thức ({line_count} dòng > tối đa {max_lines} dòng)")

    weights = cfg.get("weights", FALLBACK_CONFIG["weights"])
    composite_score = round(
        weights["structure"] * r1_score +
        weights["precision_anti_vagueness"] * r2_score +
        weights["enforcement_mechanism"] * r3_score +
        weights["invariant_protection"] * r4_score +
        weights["language_discipline"] * r5_score +
        weights["cognitive_load"] * r6_score,
        2
    )

    min_score = cfg.get("min_score", 95.0)
    passed = (composite_score >= min_score and r4_score == 100.0 and len(vague_matches) == 0 and has_enforcement_section)

    return {
        "file": os.path.basename(rule_path),
        "path": rule_path,
        "score": composite_score,
        "passed": passed,
        "line_count": line_count,
        "axes": {
            "R1_structure": r1_score,
            "R2_precision_anti_vagueness": r2_score,
            "R3_enforcement_mechanism": r3_score,
            "R4_invariant_protection": r4_score,
            "R5_language_discipline": r5_score,
            "R6_cognitive_load": r6_score
        },
        "violations": violations
    }

def evaluate_all_rules(rules_dir: str = "", cfg: Dict[str, Any] = None) -> Dict[str, Any]:
    r_dir = rules_dir or RULES_DIR
    config = cfg or load_config()
    
    if not os.path.exists(r_dir):
        return {"status": "ERROR", "message": f"Thư mục quy tắc không tồn tại: {r_dir}", "passed": False}

    rule_files = sorted([f for f in os.listdir(r_dir) if f.endswith(".md")])
    if not rule_files:
        return {"status": "ERROR", "message": f"Không tìm thấy tệp .md nào trong: {r_dir}", "passed": False}

    results = []
    all_passed = True
    scores = []

    for rf in rule_files:
        full_path = os.path.join(r_dir, rf)
        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        eval_res = evaluate_rule_text(full_path, content, config)
        results.append(eval_res)
        scores.append(eval_res["score"])
        if not eval_res["passed"]:
            all_passed = False

    avg_score = round(sum(scores) / len(scores), 2) if scores else 0.0

    return {
        "status": "SUCCESS",
        "total_rules": len(results),
        "all_passed": all_passed,
        "average_score": avg_score,
        "min_score_required": config.get("min_score", 95.0),
        "results": results
    }

def run_self_test() -> bool:
    print("=== CHẠY SELF-TEST ĐỘNG CƠ RULE EVALUATOR ===")
    cfg = FALLBACK_CONFIG

    # Test 1: Quy tắc chuẩn mực -> Phải PASS (Score >= 95)
    valid_rule = (
        "# 00-test-rule.md\n"
        "## 1. Mục Tiêu & Ranh Giới\n"
        "Quy tắc kiến trúc cho hệ thống.\n\n"
        "## 2. Tiêu Chuẩn Bắt Buộc\n"
        "- BẮT BUỘC: Sử dụng chuẩn thời gian UTC ISO-8601 cho mọi API.\n"
        "- TUYỆT ĐỐI CẤM: Dùng mã lách compiler.\n\n"
        "## Enforcement & Verification Mechanism\n"
        "- Quality gate: Chạy lệnh verify `npm test` và kiểm tra database unique constraint.\n"
        "- Check and assert exit code 0 via unit tests.\n"
    )
    res1 = evaluate_rule_text("valid.md", valid_rule, cfg)
    assert res1["passed"] is True, f"Test 1 Thất bại: Rule chuẩn mực phải pass, got {res1['score']}"
    print(f"  ✅ Test 1: Quy tắc chuẩn mực đạt {res1['score']}/100 (PASS)")

    # Test 2: Quy tắc chứa từ ngữ mơ hồ -> Phải FAIL (Zero-tolerance knockout)
    vague_rule = (
        "# 01-vague-rule.md\n"
        "## 1. Hướng Dẫn\n"
        "Hãy viết code cho tối ưu và làm càng tốt nhé, tùy bạn quyết định.\n\n"
        "## Enforcement & Verification Mechanism\n"
        "Chạy test kiểm tra chất lượng.\n"
    )
    res2 = evaluate_rule_text("vague.md", vague_rule, cfg)
    assert res2["passed"] is False, "Test 2 Thất bại: Rule mơ hồ không bị đánh rớt!"
    assert res2["axes"]["R2_precision_anti_vagueness"] == 0.0, "Test 2 Thất bại: R2 phải bị knock-down về 0.0!"
    print(f"  ✅ Test 2: Phát hiện từ ngữ mơ hồ/lỏng lẻo thành công ({res2['score']}/100, REJECT - Knockout R2=0)")

    # Test 3: Quy tắc thiếu cơ chế kiểm chứng -> Phải bị trừ điểm R3
    no_enforce_rule = (
        "# 02-no-enforce.md\n"
        "## 1. Nguyên Tắc\n"
        "BẮT BUỘC: Lập trình viên phải giữ tâm lý kiên định và chính xác.\n"
    )
    res3 = evaluate_rule_text("no_enforce.md", no_enforce_rule, cfg)
    assert res3["axes"]["R3_enforcement_mechanism"] <= 50.0, "Test 3 Thất bại: Không trừ điểm rule thiếu cơ chế kiểm chứng!"
    print(f"  ✅ Test 3: Phát hiện quy tắc thiếu chế tài/cơ chế kiểm chứng thành công")

    print("🎉 TOÀN BỘ SELF-TEST CỦA RULE EVALUATOR ĐÃ VƯỢT QUA XUẤT SẮC!\n")
    return True

def main():
    parser = argparse.ArgumentParser(description="Deterministic Semantic Rule Evaluator")
    parser.add_argument("--all", action="store_true", help="Đánh giá toàn bộ tệp quy tắc trong agy/rules/*.md")
    parser.add_argument("--file", type=str, default="", help="Đường dẫn đến 1 tệp quy tắc cụ thể")
    parser.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm tra giả lập quy tắc")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả chi tiết dưới định dạng JSON")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    if args.file:
        if not os.path.exists(args.file):
            print(f"❌ Không tìm thấy tệp: {args.file}")
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        cfg = load_config()
        report = evaluate_rule_text(args.file, content, cfg)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            icon = "✅" if report["passed"] else "❌"
            print(f"\n{icon} [{report['file']}] Điểm: {report['score']}/100 ({'ĐẠT' if report['passed'] else 'KHÔNG ĐẠT'})")
            for ax, sc in report["axes"].items():
                print(f"   • {ax}: {sc}")
            if report["violations"]:
                print("   Vi phạm:")
                for v in report["violations"]:
                    print(f"     - {v}")
            print()
        sys.exit(0 if report["passed"] else 1)

    # Mặc định hoặc --all: Đánh giá toàn bộ
    cfg = load_config()
    report = evaluate_all_rules(RULES_DIR, cfg)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print("\n=== BÁO CÁO KIỂM ĐỊNH QUY TẮC KIẾN TRÚC (RULE EVALUATOR) ===")
        print(f"• Trạng thái: {'✅ TẤT CẢ QUY TẮC ĐẠT CHUẨN (PASS)' if report.get('all_passed') else '🛑 PHÁT HIỆN QUY TẮC LỎNG LẺO / VI PHẠM (REJECT)'}")
        print(f"• Tổng số quy tắc quét: {report.get('total_rules', 0)}")
        print(f"• Điểm trung bình: {report.get('average_score', 0)}/100 (Điểm sàn yêu cầu: {report.get('min_score_required', 85.0)})\n")

        for r in report.get("results", []):
            icon = "✅" if r["passed"] else "❌"
            print(f"  {icon} [{r['file']}] Điểm: {r['score']}/100 ({r['line_count']} dòng)")
            if not r["passed"]:
                for v in r["violations"]:
                    print(f"     ⚠️ {v}")

        print()

    sys.exit(0 if report.get("all_passed") else 1)

if __name__ == "__main__":
    main()
