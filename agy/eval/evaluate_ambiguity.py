#!/usr/bin/env python3
"""
evaluate_ambiguity.py - Bộ Đánh Giá Mơ Hồ Định Lượng (Deterministic Ambiguity Evaluator)
Đánh giá tính rõ ràng của yêu cầu người dùng dựa trên ma trận GSCA (Goal, Scope, Constraints, Acceptance Criteria).
Chống reward hacking: Tính toán hoàn toàn bằng thuật toán tất định, không dựa vào LLM tự chấm điểm.
Cấu hình ngưỡng và trọng số được tải động từ config.json mà không cần sửa code.
"""

import sys
import os
import re
import json
import argparse
from typing import Dict, Any, List

DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

# Fallback mặc định nếu config.json không tồn tại
FALLBACK_CONFIG = {
    "threshold_standard": 0.55,
    "threshold_strict": 0.35,
    "weights": {
        "goal": 0.35,
        "scope": 0.25,
        "constraints": 0.20,
        "acceptance_criteria": 0.20
    },
    "vague_keywords": [
        r'\blàm gì đó\b', r'\bxem xét\b', r'\btùy bạn\b', r'\btối ưu\b', r'\bcho đẹp\b',
        r'\bnhanh hơn\b', r'\bchút nữa\b', r'\bsao cũng được\b', r'\bổn áp\b', r'\bhợp lý\b',
        r'\btự làm\b', r'\bthích gì làm đó\b', r'\bnhìn chung\b', r'\bđại loại\b',
        r'\bsomething\b', r'\betc\b', r'\bmaybe\b', r'\bmake it better\b', r'\bfast\b'
    ],
    "concrete_verbs": [
        r'\btạo\b', r'\bthêm\b', r'\bsửa\b', r'\bxóa\b', r'\bviết\b', r'\btách\b',
        r'\bchuẩn hóa\b', r'\bcấu hình\b', r'\btriển khai\b', r'\brefactor\b', r'\btest\b',
        r'\bkiểm chứng\b', r'\báp dụng\b', r'\báp\b', r'\bchạy\b', r'\breview\b', r'\bđánh giá\b',
        r'\bxác minh\b', r'\bkhắc phục\b', r'\btổng hợp\b', r'\bphân tích\b', r'\bso sánh\b',
        r'\bcreate\b', r'\badd\b', r'\bupdate\b', r'\bdelete\b', r'\bimplement\b', r'\bbuild\b',
        r'\brefactor\b', r'\bwrite\b', r'\bconfigure\b', r'\bverify\b', r'\bcheck\b', r'\baudit\b',
        r'\brun\b', r'\bfix\b', r'\bapply\b', r'\binvestigate\b', r'\bexplain\b'
    ]
}

def load_eval_config(config_path: str = "") -> Dict[str, Any]:
    path = config_path or DEFAULT_CONFIG_PATH
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("ambiguity_evaluator", FALLBACK_CONFIG)
        except Exception as e:
            sys.stderr.write(f"[Cảnh báo] Không thể đọc {path}: {e}. Sử dụng cấu hình dự phòng.\n")
    return FALLBACK_CONFIG

def evaluate_gsca(
    goal: str,
    scope: str = "",
    constraints: str = "",
    acceptance_criteria: str = "",
    strict_mode: bool = False,
    config: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Tính điểm mơ hồ (ambiguity_score) từ 0.0 (hoàn toàn rõ ràng) đến 1.0 (cực kỳ mơ hồ).
    """
    cfg = config or FALLBACK_CONFIG
    weights = cfg.get("weights", FALLBACK_CONFIG["weights"])
    vague_keywords = cfg.get("vague_keywords", FALLBACK_CONFIG["vague_keywords"])
    concrete_verbs = cfg.get("concrete_verbs", FALLBACK_CONFIG["concrete_verbs"])

    w_goal = weights.get("goal", 0.35)
    w_scope = weights.get("scope", 0.25)
    w_constraints = weights.get("constraints", 0.20)
    w_ac = weights.get("acceptance_criteria", 0.20)

    penalty = 0.0
    feedback: List[str] = []
    strengths: List[str] = []

    # 1. Đánh giá Goal
    goal_text = goal.strip()
    if not goal_text:
        penalty += w_goal
        feedback.append("Goal rỗng: Không xác định được mục tiêu cốt lõi.")
    elif len(goal_text) < 10:
        penalty += w_goal * 0.7
        feedback.append("Goal quá ngắn: Chưa đủ ngữ cảnh mô tả mục tiêu.")
    else:
        has_concrete_verb = any(re.search(p, goal_text, re.IGNORECASE) for p in concrete_verbs)
        has_file_or_tech = bool(re.search(r'[a-zA-Z0-9_\-\.\/\\]+\.[a-zA-Z0-9]+', goal_text))
        if not has_concrete_verb and not has_file_or_tech:
            penalty += w_goal * 0.4
            feedback.append("Goal thiếu động từ hành động cụ thể (create, update, fix, add, refactor).")
        elif has_concrete_verb:
            strengths.append("Goal có động từ hành động cụ thể.")
        else:
            strengths.append("Goal có chỉ định đối tượng kỹ thuật cụ thể.")

        vague_matches = [p for p in vague_keywords if re.search(p, goal_text, re.IGNORECASE)]
        if vague_matches:
            penalty += min(w_goal * 0.6, len(vague_matches) * 0.10)
            feedback.append(f"Goal chứa từ ngữ mơ hồ: {vague_matches}")

    # 2. Đánh giá Scope
    scope_text = scope.strip()
    if not scope_text:
        path_matches = re.findall(r'[a-zA-Z0-9_\-\.\/\\]+\.[a-zA-Z0-9]+', goal_text)
        if path_matches:
            strengths.append(f"Scope được ngầm định qua đường dẫn file trong Goal: {path_matches}")
            penalty += w_scope * 0.2
        else:
            penalty += w_scope
            feedback.append("Scope không xác định: Chưa rõ file/module nào được phép sửa, file nào cấm đụng vào.")
    else:
        strengths.append("Scope được phân định rõ ràng.")

    # 3. Đánh giá Constraints
    constraints_text = constraints.strip()
    if not constraints_text:
        penalty += w_constraints * 0.75
        feedback.append("Thiếu Constraints: Chưa có ràng buộc về công nghệ, thư viện (belp-ui-kit), hoặc quy tắc chất lượng.")
    else:
        strengths.append("Có ràng buộc kỹ thuật rõ ràng.")

    # 4. Đánh giá Acceptance Criteria
    ac_text = acceptance_criteria.strip()
    if not ac_text:
        if re.search(r'\b(test|npm run build|passed|xác nhận|kiểm thử)\b', goal_text, re.IGNORECASE):
            penalty += w_ac * 0.4
            strengths.append("Tiêu chuẩn nghiệm thu được đề cập sơ bộ trong Goal.")
        else:
            penalty += w_ac
            feedback.append("Thiếu Acceptance Criteria: Chưa có kịch bản hoặc lệnh kiểm chứng hoàn thành.")
    else:
        strengths.append("Có tiêu chuẩn nghiệm thu đo lường được.")

    # Giới hạn điểm trong đoạn [0.0, 1.0]
    ambiguity_score = round(min(1.0, max(0.0, penalty)), 3)
    clarity_score = round(1.0 - ambiguity_score, 3)

    # Lấy ngưỡng từ config
    thresh_std = cfg.get("threshold_standard", 0.55)
    thresh_strict = cfg.get("threshold_strict", 0.35)
    threshold = thresh_strict if strict_mode else thresh_std

    can_proceed = ambiguity_score <= threshold
    decision = "PROCEED" if can_proceed else "CLARIFY"

    # Said vs. Assumed Breakdown
    said_items = []
    assumed_items = []

    if goal_text:
        said_items.append(f"Goal: {goal_text[:120]}")
    if scope_text:
        said_items.append(f"Scope: {scope_text[:120]}")
    if constraints_text:
        said_items.append(f"Constraints: {constraints_text[:120]}")
    if ac_text:
        said_items.append(f"Acceptance Criteria: {ac_text[:120]}")

    if not scope_text:
        assumed_items.append("Scope: Chưa chỉ định cụ thể file/module, Agent tự suy đoán phạm vi từ ngữ cảnh.")
    if not constraints_text:
        assumed_items.append("Constraints: Chưa có ràng buộc kỹ thuật rõ ràng, Agent tự suy đoán quy chuẩn mặc định.")
    if not ac_text:
        assumed_items.append("Acceptance Criteria: Thiếu tiêu chuẩn kiểm chứng tường minh, Agent tự suy đoán lệnh test.")

    assumption_risk = "HIGH" if len(assumed_items) >= 2 else ("MEDIUM" if assumed_items else "LOW")

    return {
        "status": "SUCCESS",
        "decision": decision,
        "ambiguity_score": ambiguity_score,
        "clarity_score": clarity_score,
        "threshold": threshold,
        "strict_mode": strict_mode,
        "strengths": strengths,
        "feedback": feedback,
        "said_vs_assumed": {
            "user_said": said_items,
            "agent_assumed": assumed_items,
            "assumption_risk": assumption_risk
        },
        "recommendation": (
            "Yêu cầu đủ rõ ràng để triển khai."
            if can_proceed
            else "Độ mơ hồ vượt ngưỡng an toàn! BẮT BUỘC dừng lại và sử dụng công cụ ask_question để làm rõ các điểm suy đoán với người dùng."
        )
    }

def main():
    parser = argparse.ArgumentParser(description="Đánh giá tính mơ hồ của yêu cầu (GSCA Ambiguity Evaluator)")
    parser.add_argument("--goal", type=str, default="", help="Mục tiêu cốt lõi của yêu cầu")
    parser.add_argument("--scope", type=str, default="", help="Phạm vi file/module được phép tác động")
    parser.add_argument("--constraints", type=str, default="", help="Các ràng buộc kỹ thuật")
    parser.add_argument("--ac", type=str, default="", help="Tiêu chí nghiệm thu (Acceptance Criteria)")
    parser.add_argument("--text", type=str, default="", help="Chuỗi văn bản yêu cầu tổng hợp (nếu chưa tách)")
    parser.add_argument("--strict", action="store_true", help="Bật chế độ siết chặt ngưỡng mơ hồ (từ config)")
    parser.add_argument("--strict-exit", action="store_true", help="Thoát với mã lỗi 2 nếu quyết định là CLARIFY (mặc định: khuyến nghị cảnh báo mà không chặn cứng)")
    parser.add_argument("--config", type=str, default="", help="Đường dẫn tệp cấu hình tùy chỉnh (mặc định: agy/eval/config.json)")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả định dạng JSON thuần")

    args = parser.parse_args()

    goal = args.goal or args.text
    if not goal:
        print(json.dumps({"status": "ERROR", "message": "Vui lòng truyền --goal hoặc --text để đánh giá."}, ensure_ascii=False, indent=2))
        sys.exit(1)

    eval_config = load_eval_config(args.config)

    result = evaluate_gsca(
        goal=goal,
        scope=args.scope,
        constraints=args.constraints,
        acceptance_criteria=args.ac,
        strict_mode=args.strict,
        config=eval_config
    )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("\n=== KẾT QUẢ ĐÁNH GIÁ ĐỘ MƠ HỒ (GSCA AMBIGUITY SCORE) ===")
        print(f"• Quyết định: {'✅ CHO PHÉP TRIỂN KHAI (PROCEED)' if result['decision'] == 'PROCEED' else '🛑 CẦN LÀM RÕ (CLARIFY)'}")
        print(f"• Điểm mơ hồ (Ambiguity Score): {result['ambiguity_score']} (Ngưỡng an toàn: <= {result['threshold']})")
        print(f"• Điểm rõ ràng (Clarity Score): {result['clarity_score'] * 100:.1f}%")
        if result['strengths']:
            print("\nĐiểm rõ ràng ghi nhận:")
            for s in result['strengths']:
                print(f"  + {s}")
        if result['feedback']:
            print("\nCảnh báo điểm thiếu sót / mơ hồ:")
            for f in result['feedback']:
                print(f"  - {f}")
        if result.get('said_vs_assumed'):
            sva = result['said_vs_assumed']
            print(f"\nPhân tách Yêu cầu vs Suy đoán (Rủi ro: {sva.get('assumption_risk', 'UNKNOWN')}):")
            if sva.get('user_said'):
                print("  [Người dùng yêu cầu (Said)]:")
                for item in sva['user_said']:
                    print(f"    • {item}")
            if sva.get('agent_assumed'):
                print("  [Agent suy đoán (Assumed)]:")
                for item in sva['agent_assumed']:
                    print(f"    ⚠️ {item}")
        print(f"\nKhuyến nghị: {result['recommendation']}\n")

    if args.strict_exit or args.strict:
        sys.exit(0 if result["decision"] == "PROCEED" else 2)
    sys.exit(0)

evaluate_ambiguity = evaluate_gsca

if __name__ == "__main__":
    main()
