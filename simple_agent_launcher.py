#!/usr/bin/env python3
"""
Simple Agent 全局启动器
安装后可在任何目录运行: simple-agent
"""

import sys
import os

# 添加项目路径
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

# 导入并运行 CLI
from simple_agent.cli import main

if __name__ == "__main__":
    main()
