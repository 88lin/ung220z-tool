#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""天邑 TEWA-7100A（中国移动，COGI.V1.0.0）—— 移动 HGS 平台

来源：issue #51
接口：GET /getLogStatus、POST /getObjs、POST /setObjs
流程：普通 user 账号登录浏览器后取 Cookie token → getObjs 读 Telnet 凭据
      → 必要时 setObjs 开 Telnet → Telnet 上 grep lastgood.xml 取超管口令。
注意：登录接口未公开，本工具不自动登录，需用 --token 传入浏览器里的 token。
默认端口：80
用法：python3 models/tewa7100a.py -H 192.168.1.1 --token <token> --enable-telnet
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models._base import run

if __name__ == "__main__":
    sys.exit(run("tewa", 80))
