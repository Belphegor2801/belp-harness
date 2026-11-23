#!/usr/bin/env python3
"""
scope_classifier.py - Bộ Phân Định Phạm Vi Tự Học Tự Động (Automated Scope Classifier)
Implements Architectural Pattern Precedence:
Detects universal engineering archetypes (temporary file hygiene, configuration externalization,
multi-tier service fallbacks, security, data consistency) even when expressed in domain-specific language,
preventing universal technical lessons from being buried in local project memory.
"""

import re
from typing import Dict, Any, List, Tuple

# 6 Core Global Technical Archetypes
GLOBAL_ARCHETYPES = {
    "DIRECTORY_HYGIENE": {
        "target_file": "15-directory-structure.md",
        "description": "Quản lý thư mục tạm, cô lập file test, chống xả rác vào thư mục gốc",
        "patterns": [
            r"\b(thư mục|folder|directory)\s+temp\b",
            r"\btemp\s+(directory|folder|path)\b",
            r"\bfile\s+test.*(bên ngoài|thư mục gốc|root)\b",
            r"\b(đưa vào|lưu vào|chuyển vào)\s+temp\b",
            r"\bđừng để (bên ngoài|ở ngoài|root)\b",
            r"\bclean\s*up.*(temp|scratch|artifact)\b",
            r"\bephemeral\s+(file|artifact|test)\b",
            r"\bscratch\s+(file|script)\b",
            r"\broot\s+(directory|clutter|hygiene)\b"
        ]
    },
    "CONFIG_EXTERNALIZATION": {
        "target_file": "20-language-architecture.md",
        "description": "Tách bạch cấu hình ra file ngoài (config.json, .env), cấm hardcode tham số vận hành",
        "patterns": [
            r"\b(thêm|tạo)\s+(1\s+)?file\s+config\b",
            r"\bconfig(\.json|\.example|\s+file)?\b",
            r"\bhardcode(d)?\b",
            r"\bthông số.*(tự chỉnh|tùy chỉnh|cấu hình|config)\b",
            r"\btham số.*(ngoài|file config)\b",
            r"\bexternalize\s+(config|parameter|setting)\b",
            r"\bruntime\s+(parameter|configuration)\b"
        ]
    },
    "RESILIENCE_FALLBACK": {
        "target_file": "20-language-architecture.md",
        "description": "Dự phòng đa tầng khi gọi dịch vụ bên thứ ba bị kiểm duyệt, rate-limit hoặc timeout",
        "patterns": [
            r"\bfallback\b",
            r"\b(kiểm duyệt|censorship|filter)\b",
            r"\bchưa có (giọng đọc|kết quả|audio).*(lỗi|chặn|block)\b",
            r"\b(chuyển sang|dự phòng|failover).*(google|backup|provider|api)\b",
            r"\b(rate\s*limit|429|timeout|retry\s+policy)\b",
            r"\bmulti-tier\s+(fallback|provider|adapter)\b",
            r"\bcircuit\s+breaker\b"
        ]
    },
    "SECURITY_SECRETS": {
        "target_file": "10-security.md",
        "description": "Bảo mật thông tin đăng nhập, token, cấm chỉ thị lách linter và bypass gate",
        "patterns": [
            r"\b(lộ|leak|hardcode).*(secret|key|token|password|mật khẩu)\b",
            r"\b(@ts-ignore|eslint-disable|# noqa|# type:\s*ignore)\b",
            r"\bsuppress\s+directive\b",
            r"\bapi\s*key\b",
            r"\bprivate\s*key\b",
            r"\bast\s*safety\b"
        ]
    },
    "DATA_CONSISTENCY": {
        "target_file": "30-data-storage-consistency.md",
        "description": "Định dạng số tiền Decimal, chống trôi số thực IEEE 754 float, chuẩn thời gian UTC ISO-8601",
        "patterns": [
            r"\b(float|số thực|ieee\s*754).*(tiền|currency|decimal)\b",
            r"\bdecimal\b",
            r"\btrôi số\b",
            r"\b(utc|iso-?8601|timezone)\b",
            r"\boptimistic\s+locking\b",
            r"\bidempotent\b"
        ]
    },
    "CODEBASE_ARCHITECTURE": {
        "target_file": "20-language-architecture.md",
        "description": "Kiến trúc phân tầng, async/await pipeline, convention đặt tên và SOLID",
        "patterns": [
            r"\b(presentation|domain|infrastructure)\s+layer\b",
            r"\bcircular\s+dependency\b",
            r"\bchặn\s+async\b|\.result\b|task\.wait\b",
            r"\bdocumentation[- ]first\b",
            r"\btài liệu trước khi code\b"
        ]
    }
}

LOCAL_DOMAIN_KEYWORDS = [
    r"\bthreads?(\.net)?\b", r"\binstagram\b", r"\bfacebook\b", r"\btiktok\b",
    r"\bhoài my\b", r"\bnam trầm\b", r"\bnam trẻ\b", r"\bnam ấm\b",
    r"\bteencode\b", r"\bvlsp\b", r"\btừ lóng\b", r"\bspoiler\b",
    r"\bvideo 9:16\b", r"\bbài viral\b", r"\btop comment\b",
    r"\bbinance\b", r"\bp2p\b", r"\bfiat\b", r"\btoken bnb\b", r"\bvip\s*\d\b"
]

def classify_learning_scope(
    user_prompt: str,
    root_cause: str = "",
    preventive_action: str = "",
    category: str = "",
    current_project: str = ""
) -> Dict[str, Any]:
    """
    Evaluates whether a user correction or learning event represents
    a GLOBAL_TECHNICAL invariant or a LOCAL_DOMAIN rule.
    """
    combined_text = f"{user_prompt} | {root_cause} | {preventive_action} | {category}".lower()

    # Match against Global Archetypes
    matched_archetypes = []
    for arch_name, arch_info in GLOBAL_ARCHETYPES.items():
        matched_patterns = []
        for pat in arch_info["patterns"]:
            if re.search(pat, combined_text, re.IGNORECASE):
                matched_patterns.append(pat)
        if matched_patterns:
            matched_archetypes.append({
                "archetype": arch_name,
                "target_file": arch_info["target_file"],
                "description": arch_info["description"],
                "matches": matched_patterns
            })

    # Match Local Domain Keywords
    local_domain_matches = []
    for pat in LOCAL_DOMAIN_KEYWORDS:
        if re.search(pat, combined_text, re.IGNORECASE):
            local_domain_matches.append(pat)

    # Decision Logic:
    # If a universal engineering archetype is detected -> Promote to GLOBAL_TECHNICAL
    # even if local domain words were also used in the prompt!
    if matched_archetypes:
        primary = matched_archetypes[0]
        return {
            "scope": "GLOBAL_TECHNICAL",
            "confidence": 0.95,
            "primary_archetype": primary["archetype"],
            "target_rule_file": primary["target_file"],
            "target_plane": f"Semantic Memory (agy/rules/{primary['target_file']})",
            "archetype_description": primary["description"],
            "all_matched_archetypes": [a["archetype"] for a in matched_archetypes],
            "has_domain_context": len(local_domain_matches) > 0,
            "domain_context_keywords": local_domain_matches,
            "rationale": (
                f"Phát hiện khuôn mẫu kiến trúc phổ quát [{primary['archetype']}]. "
                "Theo nguyên tắc Architectural Pattern Precedence, quy tắc kỹ thuật này có giá trị "
                "cho toàn bộ hệ sinh thái nên được đánh dấu là luồng học GLOBAL_TECHNICAL."
            )
        }
    else:
        return {
            "scope": "LOCAL_DOMAIN",
            "confidence": 0.90 if local_domain_matches else 0.70,
            "primary_archetype": None,
            "target_rule_file": None,
            "target_plane": "Domain Knowledge Base (docs/domain/rules/)",
            "archetype_description": "Quy tắc nghiệp vụ miền đặc thù của dự án",
            "all_matched_archetypes": [],
            "has_domain_context": True,
            "domain_context_keywords": local_domain_matches,
            "rationale": (
                "Không phát hiện khuôn mẫu kiến trúc toàn cục. Áp dụng nguyên tắc an toàn "
                "Local-First Safety: Định tuyến vào tri thức nghiệp vụ cục bộ của dự án."
            )
        }

if __name__ == "__main__":
    # Test with the exact 3 historical cases
    test_cases = [
        {
            "id": "CORR-012",
            "prompt": "file test lúc tạo thì đưa vào thư mục temp ấy, đừng để bên ngoài",
            "root_cause": "Thao tác test độc lập tạo file tạm trực tiếp tại thư mục gốc thay vì định tuyến vào thư mục temp."
        },
        {
            "id": "CORR-014",
            "prompt": "Thêm 1 file config nữa, t muốn config tốc độ đọc cho từng loại giọng đọc",
            "root_cause": "Tốc độ đọc bị hardcode trong source code, người dùng không thể tự tinh chỉnh nhanh theo sở thích."
        },
        {
            "id": "CORR-004",
            "prompt": "Các comment chưa có giọng đọc",
            "root_cause": "Microsoft Edge-TTS kích hoạt bộ lọc kiểm duyệt đối với từ ngữ lóng/nhạy cảm ở phần bình luận và trả về lỗi NoAudioReceived, dẫn đến fallback tạo audio câm 3s."
        },
        {
            "id": "CORR-DOMAIN-ONLY",
            "prompt": "Đổi bài viral khác, bài thread này toàn bộ bình luận do chính tác giả trả lời",
            "root_cause": "Bài thread dm.sep tác giả tự sự, không mang tính thảo luận nhiều góc nhìn."
        }
    ]

    print("=== KIỂM THỬ PHÂN ĐỊNH PHẠM VI TỰ HỌC (SCOPE CLASSIFIER) ===\n")
    for tc in test_cases:
        res = classify_learning_scope(tc["prompt"], tc["root_cause"])
        icon = "🌐" if res["scope"] == "GLOBAL_TECHNICAL" else "📂"
        print(f"[{tc['id']}] {icon} Scope: {res['scope']} ({res['confidence']*100:.0f}%)")
        print(f"  • Prompt: \"{tc['prompt']}\"")
        if res["primary_archetype"]:
            print(f"  • Khuôn mẫu: {res['primary_archetype']} -> {res['target_rule_file']}")
        print(f"  • Lý do: {res['rationale']}\n")
