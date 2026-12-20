#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""九联 UNG300Z（中国移动智能家庭网关）

家族：ZTE 系（.gch 框架 + sendcmd）
默认端口：80（:8080 的 /webFac 才是工厂口）
社区实测：issue #62（四川移动，2021-09 产），ung220z.py 主流程一次跑通，
          telnet.gch 返回 TelnetSet Success，Web 侧直接读出 DevAuthInfo。
用法：python3 models/ung300z.py -H 192.168.1.1 -u user -p '贴纸密码'
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models._base import run

if __name__ == "__main__":
    sys.exit(run("zte", 80))
