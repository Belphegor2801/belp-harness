#!/usr/bin/env python3
"""
test_telegram_notifier.py - Unit Test Suite for Telegram Notifier & Subscriber Store (@belp-harness)
Verifies:
1. Config loader parsing and fallback defaults.
2. Subscriber store operations (add, deduplicate, remove, active list).
3. 7-Stage HTML report formatting and entity escaping.
4. Fail-safe skip when token is missing.
5. Mocked network transmission (urllib.request).
"""

import os
import sys
import json
import tempfile
import unittest
from unittest.mock import patch, MagicMock

# Resolve harness path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BOT_TELE_DIR = os.path.join(REPO_ROOT, "bot-tele")
if BOT_TELE_DIR not in sys.path:
    sys.path.insert(0, BOT_TELE_DIR)

from config import load_bot_config, parse_env_file, BotConfig
from subscriber_store import (
    load_subscribers,
    save_subscribers,
    add_subscriber,
    remove_subscriber,
    get_active_chat_ids,
)
from telegram_notifier import (
    escape_html,
    format_evolution_report_html,
    send_telegram_message,
    broadcast_evolution_report,
)

class TestTelegramNotifier(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.subscribers_file = os.path.join(self.temp_dir.name, "subscribers.json")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_escape_html(self):
        """Test escaping HTML special chars to prevent Telegram parse errors."""
        raw = "<div>Hello & 'World' <test></div>"
        escaped = escape_html(raw)
        self.assertNotIn("<div", escaped)
        self.assertIn("&lt;div&gt;", escaped)
        self.assertIn("&amp;", escaped)

    def test_subscriber_store_crud(self):
        """Test adding, deduplicating, and removing subscribers."""
        # 1. Add first subscriber
        res1 = add_subscriber(
            chat_id="111222333",
            username="alice",
            first_name="Alice",
            file_path=self.subscribers_file
        )
        self.assertTrue(res1["success"])
        self.assertTrue(res1["is_new"])

        # 2. Add second subscriber
        res2 = add_subscriber(
            chat_id="444555666",
            username="bob",
            first_name="Bob",
            file_path=self.subscribers_file
        )
        self.assertTrue(res2["success"])
        self.assertTrue(res2["is_new"])

        # 3. Add duplicate (should update, not duplicate)
        res3 = add_subscriber(
            chat_id="111222333",
            username="alice_updated",
            first_name="Alice B",
            file_path=self.subscribers_file
        )
        self.assertTrue(res3["success"])
        self.assertFalse(res3["is_new"])

        subs = load_subscribers(self.subscribers_file)
        self.assertEqual(len(subs), 2)
        active_ids = get_active_chat_ids(self.subscribers_file)
        self.assertEqual(sorted(active_ids), ["111222333", "444555666"])

        # 4. Remove a subscriber
        rem_res = remove_subscriber("111222333", file_path=self.subscribers_file)
        self.assertTrue(rem_res["found"])
        active_after = get_active_chat_ids(self.subscribers_file)
        self.assertEqual(active_after, ["444555666"])

        # 5. Include fallback chat id
        fallback_active = get_active_chat_ids(self.subscribers_file, fallback_chat_id="999888777")
        self.assertIn("999888777", fallback_active)
        self.assertIn("444555666", fallback_active)

    def test_format_evolution_report_html_contains_7_stages(self):
        """Verify that the generated HTML report contains all 7 stages and essential metadata."""
        sample_trace = {
            "trigger_prompt": "Nâng độ chặt lên x5 lần và học quy tắc",
            "stage_1_signal_capture": {
                "status": "CAPTURED",
                "signal_type": "USER_CORRECTION"
            },
            "stage_2_scope_assessment": {
                "scope": "GLOBAL_TECHNICAL",
                "risk_level": "CRITICAL",
                "requires_crystallization": True
            },
            "stage_3_hypothesis_generation": {
                "variants_count": 3,
                "hypotheses": [
                    {"summary": "Siết chặt kiểm định AST và Merkle Seal", "approach": "Stricter AST"}
                ]
            },
            "stage_4_probe_and_compose": {
                "status": "COMPOSED",
                "target_rule_file": "50-self-improving-agent.md"
            },
            "stage_5_verification_gate": {
                "status": "PASSED",
                "verification_pipeline": "AST Guard + Golden Benchmarks"
            },
            "stage_6_rule_crystallization": {
                "status": "CRYSTALLIZED",
                "crystallized_file": "agy/rules/50-self-improving-agent.md"
            },
            "stage_7_integrity_sealing": {
                "status": "SEALED",
                "merkle_seal_policy": "CRYPTO_SEALED",
                "token_attributed": 450
            }
        }

        sample_record = {
            "id": "EVO-20261114-999",
            "title": "Strict 7-Stage Telegram Reporting Invariant",
            "type": "USER_CORRECTION",
            "trigger": "Nâng độ chặt lên x5 lần và học quy tắc",
            "correct": "Tự động báo cáo quy trình 7 bước qua Telegram bot",
            "files_changed": ["agy/rules/50-self-improving-agent.md"],
            "token_metrics": {"learning_tokens": 450}
        }

        html = format_evolution_report_html(sample_trace, sample_record)

        self.assertIn("BELP-HARNESS", html)
        self.assertIn("EVO-20261114-999", html)
        self.assertIn("Strict 7-Stage Telegram Reporting Invariant", html)
        self.assertIn("1️⃣ <b>Giai đoạn 1", html)
        self.assertIn("2️⃣ <b>Giai đoạn 2", html)
        self.assertIn("3️⃣ <b>Giai đoạn 3", html)
        self.assertIn("H1 [Biến thể Quy chuẩn Tĩnh", html)
        self.assertIn("H2 [Biến thể Quy trình Thao tác", html)
        self.assertIn("H3 [Biến thể Chốt chặn Kiểm thử", html)
        self.assertIn("4️⃣ <b>Giai đoạn 4", html)
        self.assertIn("5️⃣ <b>Giai đoạn 5", html)
        self.assertIn("6️⃣ <b>Giai đoạn 6", html)
        self.assertIn("7️⃣ <b>Giai đoạn 7", html)
        self.assertIn("CRYPTO_SEALED", html)

    def test_broadcast_skipped_when_no_token(self):
        """Verify graceful fallback without crashing when token is unconfigured."""
        cfg = BotConfig(bot_token="", broadcast_enabled=True)
        trace = {"trigger_prompt": "test"}
        record = {"id": "EVO-001", "title": "Test"}

        res = broadcast_evolution_report(trace, record, config=cfg)
        self.assertEqual(res["status"], "SKIPPED")
        self.assertEqual(res["reason"], "TELEGRAM_BOT_TOKEN_NOT_CONFIGURED")

    @patch("urllib.request.urlopen")
    def test_send_telegram_message_mock(self, mock_urlopen):
        """Verify standard library HTTP POST request formatting."""
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "ok": True,
            "result": {"message_id": 12345}
        }).encode("utf-8")
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        res = send_telegram_message(
            token="123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ",
            chat_id="99887766",
            text="<b>Hello Telegram!</b>",
            parse_mode="HTML"
        )

        self.assertTrue(res["success"])
        self.assertEqual(res["message_id"], 12345)

        # Verify call arguments
        called_req = mock_urlopen.call_args[0][0]
        self.assertIn("123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ/sendMessage", called_req.full_url)
        body = json.loads(called_req.data.decode("utf-8"))
        self.assertEqual(body["chat_id"], "99887766")
        self.assertEqual(body["text"], "<b>Hello Telegram!</b>")
        self.assertEqual(body["parse_mode"], "HTML")

    @patch("telegram_notifier.send_telegram_message")
    def test_broadcast_to_multiple_subscribers(self, mock_send):
        """Verify broadcast sends notifications to all registered subscribers."""
        mock_send.return_value = {"success": True, "message_id": 777}

        add_subscriber("101", "user1", "U1", self.subscribers_file)
        add_subscriber("102", "user2", "U2", self.subscribers_file)
        add_subscriber("103", "user3", "U3", self.subscribers_file)

        cfg = BotConfig(
            bot_token="123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ",
            subscribers_file=self.subscribers_file,
            broadcast_enabled=True
        )

        trace = {
            "trigger_prompt": "Test trigger",
            "stage_1_signal_capture": {"status": "CAPTURED"},
            "stage_7_integrity_sealing": {"status": "SEALED"}
        }
        record = {
            "id": "EVO-TEST-01",
            "title": "Broadcast Test Rule",
            "correct": "Everything verified"
        }

        res = broadcast_evolution_report(trace, record, config=cfg)
        self.assertEqual(res["status"], "BROADCASTED")
        self.assertEqual(res["sent_count"], 3)
        self.assertEqual(mock_send.call_count, 3)

if __name__ == "__main__":
    unittest.main()
