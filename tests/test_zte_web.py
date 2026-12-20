# -*- coding: utf-8 -*-
"""zte_web 的离线自测：不联网，用假的 Telnet 会话校验 shell 输出解析。"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ontkit import zte_web


class FakeTelnet:
    """只回放 shell 输出：run() 按命令里的特征串返回预置文本。"""

    def __init__(self, outputs):
        self.outputs = outputs
        self.commands = []

    def run(self, cmd, timeout=12):
        self.commands.append(cmd)
        for needle, out in self.outputs:
            if needle in cmd:
                return out
        return ""


class DecryptConfigTests(unittest.TestCase):
    def test_ls_error_output_is_not_success(self):
        """ls 的报错也落在 pty 上，非空输出不代表解密文件真的存在。"""
        tn = FakeTelnet([("ls /tmp/debug-decry-cfg",
                          "ls: /tmp/debug-decry-cfg: No such file or directory")])
        self.assertFalse(zte_web.decrypt_config(tn))

    def test_existing_file_is_success(self):
        tn = FakeTelnet([("test -s /tmp/debug-decry-cfg", "__OK__")])
        self.assertTrue(zte_web.decrypt_config(tn))


if __name__ == "__main__":
    unittest.main()


class Sha256LoginTests(unittest.TestCase):
    """issue #71：中兴新固件（F7615UV3b-G-C）的 SHA256 登录页识别。"""

    PAGE = ('<script src="/js/sha256.min.js"></script>'
            '<script>UserRandomNum = "12345678";</script>'
            '<input id="Frm_Loginchecktoken" value="abc123">')

    def test_detects_sha256_page(self):
        self.assertTrue(zte_web.ZteWeb.is_sha256_login(self.PAGE))
        self.assertFalse(zte_web.ZteWeb.is_sha256_login("<form>Frm_Logintoken</form>"))

    def test_extracts_random_and_checktoken(self):
        w = zte_web.ZteWeb("192.0.2.1")
        rnd, tok = w._sha256_payload(self.PAGE)
        self.assertEqual(rnd, "12345678")

    def test_login_uses_sha256_digest_when_page_is_new(self):
        import hashlib

        page = self.PAGE

        class FakeHttp:
            def __init__(self):
                self.sent = None

            def get(self, path, raw=False):
                return page, 200

            def post_form(self, path, data):
                self.sent = data
                return "ok", 200

        w = zte_web.ZteWeb("192.0.2.1", user="user", password="secret")
        w.http = FakeHttp()
        w.login()
        expected = hashlib.sha256(("secret" + "12345678").encode()).hexdigest()
        self.assertEqual(w.http.sent["logincode"], expected)

    def test_legacy_login_still_uses_base64(self):
        import base64

        class FakeHttp:
            def __init__(self):
                self.sent = None

            def get(self, path, raw=False):
                return '<input id="Frm_Logintoken" value="7">', 200

            def post_form(self, path, data):
                self.sent = data
                return "ok", 200

        w = zte_web.ZteWeb("192.0.2.1", user="user", password="secret")
        w.http = FakeHttp()
        w.login()
        self.assertEqual(w.http.sent["logincode"], base64.b64encode(b"secret").decode())
