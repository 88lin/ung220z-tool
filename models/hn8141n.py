#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""华为 HN8141N（e8-c 平台，天翼网关）

家族：华为 e8-c（issue #64）
默认端口：8080（80 是电信天翼门户 LuCI 壳，不是华为原生界面）
注意：普通账号 useradmin 可登录，但菜单里没有 Telnet 开关；
      开 Telnet 需要超密（telecomadmin），issue #64 未跑通开 Telnet。
用法：python3 models/hn8141n.py -H 192.168.1.1 -u useradmin -P '贴纸密码'
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models._base import run

if __name__ == "__main__":
    sys.exit(run("huawei", 8080))
