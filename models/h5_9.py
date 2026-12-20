#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""吉比特/中兴 H5-9（中国移动「智能家庭网关 类型十八」）

家族：ZTE 系（.gch 框架 + sendcmd）
默认端口：80
社区实测：issue #48（广东移动，V32.AA1.04）主流程直接跑通，无需改代码。
注意：该机型 8080 无 webFac 工厂口，不要用 --mode factory；
      配置约 498 KB，Telnet 传输截断问题已由 PR #45 修复。
用法：python3 models/h5_9.py -H 192.168.1.1 -u user -p '贴纸密码'
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models._base import run

if __name__ == "__main__":
    sys.exit(run("zte", 80))
