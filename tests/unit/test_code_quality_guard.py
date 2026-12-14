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

    def test_allow_fetchall_in_for_iter(self):
        code = "def load(cur):\n    for row in cur.fetchall():\n        print(row)\n"
        v = scan_source_ast(code)
        self.assertEqual(v, [])

    def test_allow_hashlib_usedforsecurity_false(self):
        code = "import hashlib\nh = hashlib.sha1(b'key', usedforsecurity=False)\n"
        v = scan_source_ast(code)
        self.assertEqual(v, [])

    def test_detect_hashlib_new_md5_and_ecb(self):
        code = "import hashlib\nh = hashlib.new('md5', b'abc')\nc = AES.new(k, AES.MODE_ECB)\n"
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["WEAK_CRYPTO", "WEAK_CRYPTO"])

    def test_block_mixed_redacted_and_unredacted_log(self):
        code = "def f(email, password):\n    print(f'{mask(email)} {password}')\n"
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["PII_LOG_LEAK"])

    def test_detect_attribute_and_subscript_pii_leak(self):
        code = "def f(user, data):\n    print(user.password, data['jwt'])\n"
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["PII_LOG_LEAK", "PII_LOG_LEAK"])

    def test_detect_n_plus_one_in_list_comp(self):
        code = "def f(ids, cur):\n    return [cur.execute('SELECT 1', (i,)) for i in ids]\n"
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["N_PLUS_ONE_QUERY"])

    def test_detect_from_import_sleep_and_allow_sync_nested_def(self):
        code = "from time import sleep\nasync def f():\n    def helper():\n        sleep(1)\n    sleep(1)\n"
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["BLOCKING_IN_ASYNC"])

    def test_allow_aiofiles_open_aiohttp_session_while_walrus_and_nlp_token(self):
        code = (
            "async def f(session, cur):\n"
            "    async with aiofiles.open('a.txt') as fp:\n"
            "        pass\n"
            "    async with session.get('https://example.com') as resp:\n"
            "        pass\n"
            "    while row := cur.fetchone():\n"
            "        print(token)\n"
        )
        v = scan_source_ast(code)
        self.assertEqual(v, [])

    def test_detect_hardcoded_secret_variants(self):
        code = (
            "class C:\n"
            "    def __init__(self):\n"
            "        self.password = 'real_secret_123'\n"
            "api_key: str = 'my_live_key_999'\n"
            "cfg = {'secret': 'top_secret_val'}\n"
        )
        v = scan_source_ast(code)
        self.assertEqual([x["rule"] for x in v], ["HARDCODED_SECRET", "HARDCODED_SECRET", "HARDCODED_SECRET"])


if __name__ == "__main__":
    unittest.main()
