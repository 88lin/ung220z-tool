# -*- coding: utf-8 -*-
"""天邑 TEWA / 移动 HGS（getObjs/getLogStatus）离线自测，不联网。"""
import http.cookiejar
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ontkit import tewa

SERVICE = {
    "fullPath": tewa.SERVICE_PATH,
    "TelnetEnable": "0",
    "TelnetWANEnable": "0",
    "TelnetUserName": "CMCCAdmin",
    "TelnetPassword": "aDm8H%MdA",
}

LASTGOOD = '''<RgDevice>
<Value Name="aucTeleAccountName" Value="CMCCAdmin"/>
<Value Name="aucTeleAccountPassword" Value="NewP@ss123"/>
</RgDevice>'''


class FakeHttp:
    def __init__(self, status=None, service=None):
        self.cj = http.cookiejar.CookieJar()
        self.status = status if status is not None else {"login": True, "isAdmin": False}
        self.service = service if service is not None else SERVICE
        self.posted = []

    def get(self, path, raw=False):
        if "getLogStatus" in path:
            return json.dumps(self.status), 200
        return "", 404

    def post(self, path, body, raw=False, ctype=None):
        self.posted.append((path, body))
        if path == "/getObjs":
            return json.dumps([self.service]), 200
        if path == "/setObjs":
            return "OK", 200
        return "", 404


def make_t(st=None, svc=None):
    c = tewa.Tewa("192.0.2.1")
    c.http = FakeHttp(status=st, service=svc)
    return c


class ParseLastgoodTests(unittest.TestCase):
    def test_extracts_admin_credentials(self):
        user, pw, fields = tewa.parse_lastgood(LASTGOOD)
        self.assertEqual(user, "CMCCAdmin")
        self.assertEqual(pw, "NewP@ss123")
        self.assertIn("aucTeleAccountName", fields)

    def test_attribute_order_does_not_matter(self):
        text = '<Value Value="P@ss" Name="aucTeleAccountPassword"/>'
        self.assertEqual(tewa.parse_lastgood(text)[1], "P@ss")

    def test_missing_returns_none(self):
        self.assertEqual(tewa.parse_lastgood("garbage")[1], None)


class TewaApiTests(unittest.TestCase):
    def test_token_cookie_set(self):
        c = make_t()
        c.set_token("abc123")
        values = [k.value for k in c.http.cj if k.name == "token"]
        self.assertEqual(values, ["abc123"])

    def test_get_service_parses_object(self):
        c = make_t()
        self.assertEqual(c.get_service()["TelnetPassword"], "aDm8H%MdA")

    def test_set_service_sends_json_array(self):
        c = make_t()
        self.assertTrue(c.set_service({"TelnetEnable": "1"}))
        path, body = c.http.posted[-1]
        self.assertEqual(path, "/setObjs")
        payload = json.loads(body)
        self.assertEqual(payload[0]["fullPath"], tewa.SERVICE_PATH)
        self.assertEqual(payload[0]["TelnetEnable"], "1")

    def test_login_false(self):
        c = make_t(st={"login": False, "isAdmin": False})
        self.assertFalse(c.login_ok())


class FakeTelnet:
    def __init__(self, host, port, timeout=8):
        self.commands = []

    def login(self, user, passwords, timeout=8):
        return True

    def run(self, cmd, timeout=12):
        self.commands.append(cmd)
        return LASTGOOD

    def close(self):
        pass


class ExtractTests(unittest.TestCase):
    def test_disabled_telnet_enables_reads_and_restores(self):
        fake = make_t()
        with mock.patch.object(tewa, "Tewa", lambda *a, **k: fake), \
             mock.patch.object(tewa, "Telnet", FakeTelnet), \
             mock.patch.object(tewa.time, "sleep", lambda *_: None):
            res = tewa.extract("192.0.2.1", "tok", enable_telnet=True, restore=True)
        self.assertTrue(res["ok"])
        self.assertEqual(res["admin_user"], "CMCCAdmin")
        self.assertEqual(res["admin_pwd"], "NewP@ss123")
        sets = [json.loads(b)[0] for p, b in fake.http.posted if p == "/setObjs"]
        self.assertEqual(sets[0]["TelnetEnable"], "1")
        self.assertEqual(sets[-1]["TelnetEnable"], "0", "默认要恢复关闭")

    def test_disabled_without_flag_is_readonly(self):
        fake = make_t()
        with mock.patch.object(tewa, "Tewa", lambda *a, **k: fake):
            res = tewa.extract("192.0.2.1", "tok", enable_telnet=False)
        self.assertEqual(res["reason"], "telnet_disabled")
        self.assertFalse([1 for p, _ in fake.http.posted if p == "/setObjs"])

    def test_bad_token(self):
        fake = make_t(st={"login": False})
        with mock.patch.object(tewa, "Tewa", lambda *a, **k: fake):
            res = tewa.extract("192.0.2.1", "tok")
        self.assertEqual(res["reason"], "not_logged_in")


if __name__ == "__main__":
    unittest.main()
