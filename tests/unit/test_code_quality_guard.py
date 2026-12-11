import os
import sys
import unittest

EVAL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "agy", "eval"))
if EVAL_DIR not in sys.path:
    sys.path.insert(0, EVAL_DIR)

from code_quality_guard import redact_pii_and_secrets, scan_source_ast


class TestCodeQualityGuard(unittest.TestCase):
    def test_redact_pii_and_secrets(self):
        raw = "User test@example.com phone 0912345678 password=supersecret Bearer abc.def.ghi"
        cleaned = redact_pii_and_secrets(raw)
        self.assertNotIn("test@example.com", cleaned)
        self.assertNotIn("0912345678", cleaned)
        self.assertNotIn("supersecret", cleaned)
        self.assertNotIn("abc.def.ghi", cleaned)
        self.assertIn("[REDACTED_EMAIL]", cleaned)
        self.assertIn("[REDACTED_PHONE]", cleaned)

    def test_detect_pii_log_leak(self):
        code = "def login(password):\n    print(f'Trying {password}')\n"
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["PII_LOG_LEAK"])

    def test_allow_redacted_log(self):
        code = "def login(password):\n    print(redact_pii_and_secrets(password))\n"
        v = scan_source_ast(code)
        self.assertEqual(v, [])

    def test_detect_n_plus_one_query(self):
        code = "def load(ids, cur):\n    for i in ids:\n        cur.execute('SELECT * FROM u WHERE id=?', (i,))\n"
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["N_PLUS_ONE_QUERY"])

    def test_detect_blocking_in_async(self):
        code = "import time\nasync def fetch():\n    time.sleep(1)\n"
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["BLOCKING_IN_ASYNC"])

    def test_detect_weak_crypto(self):
        code = "import hashlib\nh = hashlib.md5(b'abc')\n"
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["WEAK_CRYPTO"])


if __name__ == "__main__":
    unittest.main()
