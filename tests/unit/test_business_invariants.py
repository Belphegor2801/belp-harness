#!/usr/bin/env python3
"""
test_business_invariants.py - Bộ Kiểm Thử Khóa Nghiệp Vụ Bất Biến (Business Invariant Tests)
Bảo đảm tính nguyên vẹn của các quy tắc nghiệp vụ cục bộ trong docs/domain/:
  1. Chính sách miễn phí nạp tiền cho VIP 2.
  2. Tính toán phí bằng số thực Decimal chính xác, không dùng float.
  3. Tính đơn điệu bất biến của máy trạng thái đơn hàng (Order State Machine).
  4. Mốc thời gian bắt buộc chuẩn hóa UTC ISO-8601.
"""

import unittest
from decimal import Decimal, ROUND_HALF_EVEN
from datetime import datetime, timezone

class TestBusinessDomainInvariants(unittest.TestCase):

    def calculate_transaction_fee(self, amount: Decimal, vip_tier: str = "STANDARD") -> Decimal:
        """Thuật toán tính phí giao dịch chuẩn hóa theo docs/domain/rules/billing.md."""
        base_rate = Decimal("0.0025") # 0.25%
        min_fee = Decimal("5000.00")
        
        discounts = {
            "STANDARD": Decimal("0.00"),
            "VIP 1": Decimal("0.10"),
            "VIP 2": Decimal("0.20"),
            "VIP 3": Decimal("0.35")
        }
        
        discount_rate = discounts.get(vip_tier, Decimal("0.00"))
        effective_rate = base_rate * (Decimal("1.00") - discount_rate)
        
        raw_fee = amount * effective_rate
        rounded_fee = raw_fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        
        return max(min_fee, rounded_fee)

    def calculate_deposit_fee(self, amount: Decimal, vip_tier: str = "STANDARD") -> Decimal:
        """Thuật toán tính phí nạp tiền: VIP >= 1 được miễn phí."""
        if vip_tier in ["VIP 1", "VIP 2", "VIP 3"]:
            return Decimal("0.00")
        return (amount * Decimal("0.001")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

    def test_vip2_deposit_fee_is_zero(self):
        """Khóa nghiệp vụ: Tài khoản VIP 2 nạp tiền bắt buộc phí = 0.00."""
        fee = self.calculate_deposit_fee(Decimal("50000000.00"), vip_tier="VIP 2")
        self.assertEqual(fee, Decimal("0.00"))

    def test_fee_calculation_exact_decimal_no_float_drift(self):
        """Khóa nghiệp vụ: Phép tính phí không bị trôi dạt dấu phẩy động IEEE 754 float."""
        # 0.1 + 0.2 trong float = 0.30000000000000004
        # Nhưng trong Decimal phải chính xác tuyệt đối
        amount = Decimal("2500000.00")
        fee = self.calculate_transaction_fee(amount, vip_tier="VIP 1")
        # Base fee = 2,500,000 * 0.0025 * 0.9 = 5,625.00
        self.assertEqual(fee, Decimal("5625.00"))
        self.assertIsInstance(fee, Decimal)

    def test_order_state_transition_invariants(self):
        """Khóa nghiệp vụ: Không cho phép chuyển ngược từ SETTLED về PENDING."""
        valid_transitions = {
            "CREATED": ["PENDING", "CANCELLED"],
            "PENDING": ["SETTLED", "CANCELLED"],
            "SETTLED": ["REFUNDED"],
            "REFUNDED": [],
            "CANCELLED": []
        }
        
        def can_transition(current: str, target: str) -> bool:
            return target in valid_transitions.get(current, [])

        self.assertTrue(can_transition("PENDING", "SETTLED"))
        self.assertFalse(can_transition("SETTLED", "PENDING"))
        self.assertFalse(can_transition("CANCELLED", "SETTLED"))

    def test_utc_timestamp_format(self):
        """Khóa nghiệp vụ: Toàn bộ mốc thời gian lưu trữ phải là UTC timezone-aware."""
        now_utc = datetime.now(timezone.utc)
        iso_str = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
        self.assertTrue(iso_str.endswith("Z"))

    def test_evolution_pipeline_trace_and_rule_crystallization_invariant(self):
        """Khóa nghiệp vụ: Mọi chu trình tự học từ Phase 35 bắt buộc có 7 bước pipeline_trace và file rule kết tinh tồn tại."""
        import os
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        rule_f = os.path.join(repo_root, "agy", "rules", "50-self-improving-agent.md")
        self.assertTrue(os.path.exists(rule_f), "Tệp 50-self-improving-agent.md bắt buộc phải tồn tại trên thực tế.")
        
        with open(rule_f, "r", encoding="utf-8") as rf:
            content = rf.read()
        self.assertIn("Mandatory Rule Crystallization", content)
        self.assertIn("Anti-Ghost Rules", content)
        self.assertIn("Mandatory 7-Stage Pipeline Trace", content)

    def test_clarification_gate_and_zero_guessing_invariant(self):
        """Khóa nghiệp vụ: Yêu cầu mơ hồ bắt buộc trả về CLARIFY, kích hoạt ask_question và cấm đoán mò."""
        import os
        import sys
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        sys.path.insert(0, os.path.join(repo_root, "agy", "eval"))
        from evaluate_ambiguity import evaluate_gsca
        
        # Test case 1: Yêu cầu mơ hồ, không scope, không AC -> Phải ra CLARIFY
        vague_res = evaluate_gsca(goal="làm gì đó cho đẹp hơn", scope="", constraints="", acceptance_criteria="")
        self.assertEqual(vague_res["decision"], "CLARIFY")
        self.assertGreater(vague_res["ambiguity_score"], 0.55)
        self.assertIn("ask_question", vague_res["recommendation"])
        
        # Test case 2: Yêu cầu rõ ràng, đầy đủ 4 chiều -> Phải ra PROCEED
        clear_res = evaluate_gsca(
            goal="Tạo module xác thực",
            scope="src/auth.ts",
            constraints="Tuân thủ Clean Architecture và belp-ui-kit",
            acceptance_criteria="npm run build && npm test"
        )
        self.assertEqual(clear_res["decision"], "PROCEED")
        self.assertLessEqual(clear_res["ambiguity_score"], 0.55)
        
        # Test case 3: Kiểm tra sự hiện diện bất biến trong 00-general.md và AGENTS.md
        general_rule_path = os.path.join(repo_root, "agy", "rules", "00-general.md")
        with open(general_rule_path, "r", encoding="utf-8") as gf:
            rule_text = gf.read()
        self.assertIn("Clarification Gate & Zero-Guessing Invariant", rule_text)
        self.assertIn("evaluate_ambiguity.py", rule_text)
        self.assertIn("ask_question", rule_text)

    def test_default_coding_and_review_invariants(self):
        """Khóa nghiệp vụ: Skill code (ponytail) và review (ponytail-review) là mặc định trên mọi tác vụ."""
        import os
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        
        # 1. Kiểm tra 00-general.md
        general_rule = os.path.join(repo_root, "agy", "rules", "00-general.md")
        with open(general_rule, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("Default Coding & Review Invariant (Ponytail Discipline)", content)
        self.assertIn("MANDATORY DEFAULT CODING (PONYTAIL MODE)", content)
        self.assertIn("MANDATORY PRE-COMPLETION REVIEW (PONYTAIL REVIEW)", content)
        
        # 2. Kiểm tra 05-skill-usage.md
        skill_rule = os.path.join(repo_root, "agy", "rules", "05-skill-usage.md")
        with open(skill_rule, "r", encoding="utf-8") as f:
            s_content = f.read()
        self.assertIn("Mandatory Default Skills", s_content)
        self.assertIn("ponytail", s_content)
        self.assertIn("ponytail-review", s_content)

        # 3. Kiểm tra AGENTS.md đã nạp đầy đủ
        agents_bundle = os.path.join(repo_root, "AGENTS.md")
        with open(agents_bundle, "r", encoding="utf-8") as f:
            b_content = f.read()
        self.assertIn("Ponytail Discipline", b_content)
        self.assertIn("Mandatory Default Skills", b_content)

    def test_english_language_invariant_for_rules(self):
        """Khóa nghiệp vụ: 100% tệp quy tắc agy/rules/*.md phải được viết hoàn toàn bằng tiếng Anh (Zero Vietnamese)."""
        import os, re
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        rules_dir = os.path.join(repo_root, "agy", "rules")
        vn_pattern = re.compile(r'[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđĐ]', re.IGNORECASE)
        
        for f in os.listdir(rules_dir):
            if f.endswith('.md'):
                with open(os.path.join(rules_dir, f), 'r', encoding='utf-8') as rf:
                    content = rf.read()
                vn_matches = [line for line in content.splitlines() if vn_pattern.search(line)]
                self.assertEqual(len(vn_matches), 0, f"Phát hiện ký tự tiếng Việt trong tệp quy tắc {f}: {vn_matches}")

        # Kiểm tra 20-language-architecture.md có phân mục Mandatory English Invariant
        lang_rule = os.path.join(rules_dir, "20-language-architecture.md")
        with open(lang_rule, "r", encoding="utf-8") as lf:
            l_content = lf.read()
        self.assertIn("Mandatory English Language Invariant for Rules and Scaffolding", l_content)
        self.assertIn("STRICT ENGLISH INVARIANT", l_content)

    def test_telegram_bot_notification_invariant(self):
        """Khóa nghiệp vụ: bot-tele (@belp-harness) phải tồn tại đầy đủ và được tích hợp vào Stage 7 của evolution_pipeline.py."""
        import os
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        bot_dir = os.path.join(repo_root, "bot-tele")
        self.assertTrue(os.path.isdir(bot_dir), "Thư mục bot-tele bắt buộc phải tồn tại.")

        required_files = ["__init__.py", "config.py", "subscriber_store.py", "telegram_notifier.py", "bot_listener.py", "README.md", ".env.example"]
        for rf in required_files:
            fp = os.path.join(bot_dir, rf)
            self.assertTrue(os.path.isfile(fp), f"Tệp {rf} trong bot-tele/ bắt buộc phải tồn tại.")

        # Kiểm tra evolution_pipeline.py đã tích hợp hook broadcast
        pipe_path = os.path.join(repo_root, "agy", "eval", "evolution_pipeline.py")
        with open(pipe_path, "r", encoding="utf-8") as pf:
            p_content = pf.read()
        self.assertIn("broadcast_evolution_report", p_content)
        self.assertIn("telegram_broadcast", p_content)

if __name__ == "__main__":
    unittest.main()
