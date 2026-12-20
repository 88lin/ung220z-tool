# -*- coding: utf-8 -*-
"""HSAN webcmcc 反校验测试（issue #66 误判）。"""
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ung953h1


class FakeClient:
    reply = "{}"

    def __init__(self, ip, timeout=8):
        self.ip = ip

    def post(self, path, params):
        if isinstance(FakeClient.reply, Exception):
            raise FakeClient.reply
        return FakeClient.reply


class ProbeTests(unittest.TestCase):
    def _probe(self, reply):
        FakeClient.reply = reply
        with mock.patch.object(ung953h1, "Client", FakeClient):
            return ung953h1.probe("192.0.2.1")

    def test_hit_requires_auc_private_hex(self):
        self.assertTrue(self._probe(json.dumps(
            {"data": {"auc_private": "ab" * 32}})))

    def test_missing_key_is_not_hsan(self):
        self.assertFalse(self._probe(json.dumps({"data": {}})))

    def test_non_hex_key_is_not_hsan(self):
        self.assertFalse(self._probe(json.dumps(
            {"data": {"auc_private": "<html>login</html>"}})))

    def test_error_response_is_not_hsan(self):
        self.assertFalse(self._probe(json.dumps({"result": "fail"})))

    def test_exception_is_not_hsan(self):
        self.assertFalse(self._probe(OSError("connection reset")))


if __name__ == "__main__":
    unittest.main()
