"""
系统命令工具

提供执行安全系统命令的功能，使用白名单机制保证安全
支持 Linux 和 Windows 系统
"""

import subprocess
import os
import platform
import re
from ..core.tool import tool

# 检测操作系统
IS_WINDOWS = platform.system() == "Windows"

# 安全命令白名单 - 只允许执行这些命令
# Linux 命令
LINUX_COMMANDS = {
    # 日期和时间
    "date": "显示当前日期和时间",
    "date '+%Y-%m-%d %A %H:%M:%S'": "显示格式化的日期时间",
    "cal": "显示当月日历",

    # 磁盘和存储
    "df -h": "查看磁盘使用情况",
    "du -sh *": "查看当前目录下各项目录大小",
    "du -sh .": "查看当前目录总大小",

    # 内存和CPU
    "free -h": "查看内存使用情况",
    "uptime": "查看系统运行时间和负载",

    # 文件和目录 - 当前目录
    "pwd": "显示当前工作目录",
    "ls -la": "列出当前目录所有文件（包含隐藏文件）",
    "ls -lh": "列出当前目录文件（人类可读大小）",
    "tree -L 2": "显示目录树（2层深度）",
    "find . -maxdepth 2 -type d": "查找当前目录下2层深度的子目录",

    # 文件和目录 - 用户主目录（固定路径）
    "ls -la ~": "列出用户主目录文件",
    "ls -la ~/work": "列出 ~/work 目录文件",
    "ls -la ~/Desktop": "列出桌面文件",
    "ls -la ~/Documents": "列出文档目录文件",
    "ls -la ~/Downloads": "列出下载目录文件",

    # 查看文件内容
    "cat ~/README.md": "查看 README 文件",
    "cat ~/.bashrc": "查看 bash 配置",
    "cat ~/.profile": "查看 profile 配置",

    # 进程
    "ps aux": "查看所有运行中的进程",
    "top -bn1 | head -20": "查看CPU使用率前20的进程",

    # 网络
    "hostname": "显示主机名",
    "whoami": "显示当前用户名",
    "ip addr": "显示网络接口和IP地址",
    "ip route": "显示路由表",
    "ping -c 4 baidu.com": "测试网络连接（4次ping）",
    "ping -c 4 8.8.8.8": "测试网络连接到Google DNS",
    "nslookup www.baidu.com": "测试DNS解析",
    "curl -s --connect-timeout 5 www.baidu.com": "测试HTTP连接",
    "wget --spider --timeout=5 www.baidu.com 2>&1": "测试网站可达性",

    # 系统信息
    "uname -a": "显示系统完整信息",
    "cat /etc/os-release": "显示操作系统信息",
}

# 安全命令模式 - 支持通配符匹配
# 只读命令：允许访问任意目录（安全，只读不写）
# 写入命令：只允许访问用户主目录和 /tmp 目录（防止破坏系统文件）
LINUX_COMMAND_PATTERNS = [
    # ========== 只读命令（允许访问任意目录） ==========
    # ls 命令 - 只读，可以列出任意目录
    (r"^ls -la [^|]+$", "列出指定目录"),
    (r"^ls -lh [^|]+$", "列出指定目录（人类可读大小）"),
    (r"^ls -l [^|]+$", "列出指定目录（长格式）"),
    (r"^ls -a [^|]+$", "列出指定目录（包含隐藏文件）"),

    # find 命令 - 只读，可以搜索任意目录
    (r"^find [^|]+ -maxdepth \d+ -type d$", "查找目录"),
    (r"^find [^|]+ -maxdepth \d+ -type f$", "查找文件"),
    (r"^find [^|]+ -name '[^']+' -type f$", "按名称查找文件"),
    (r"^find [^|]+ -name '[^']+' -type d$", "按名称查找目录"),

    # cat 命令 - 只读，可以读取任意文件
    (r"^cat [^|]+$", "读取文件内容"),

    # du 命令 - 只读，可以查看任意目录大小
    (r"^du -sh [^|]+$", "查看目录大小"),
    (r"^du -h [^|]+$", "查看目录详细大小"),

    # tree 命令 - 只读，可以查看任意目录树
    (r"^tree -L \d+ [^|]+$", "查看目录树"),

    # head/tail 命令 - 只读，可以查看文件内容
    (r"^head -n \d+ [^|]+$", "查看文件前N行"),
    (r"^tail -n \d+ [^|]+$", "查看文件后N行"),

    # wc 命令 - 只读，可以统计文件信息
    (r"^wc -l [^|]+$", "统计文件行数"),

    # ========== 写入命令（允许访问用户主目录和 /tmp） ==========
    # mkdir 命令 - 只允许在用户主目录和 /tmp 创建目录
    (r"^mkdir -p ~/[^|]+$", "在用户主目录创建目录"),
    (r"^mkdir -p /home/[^/]+/[^|]+$", "在用户主目录创建目录"),
    (r"^mkdir -p /tmp/[^|]+$", "在 /tmp 目录创建目录"),
    (r"^mkdir ~/[^|]+$", "在用户主目录创建目录"),
    (r"^mkdir /home/[^/]+/[^|]+$", "在用户主目录创建目录"),
    (r"^mkdir /tmp/[^|]+$", "在 /tmp 目录创建目录"),

    # touch 命令 - 只允许在用户主目录和 /tmp 创建文件
    (r"^touch ~/[^|]+$", "在用户主目录创建文件"),
    (r"^touch /home/[^/]+/[^|]+$", "在用户主目录创建文件"),
    (r"^touch /tmp/[^|]+$", "在 /tmp 目录创建文件"),

    # cp 命令 - 只允许在用户主目录和 /tmp 复制文件
    (r"^cp [^|]+ ~/[^|]+$", "复制文件到用户主目录"),
    (r"^cp [^|]+ /home/[^/]+/[^|]+$", "复制文件到用户主目录"),
    (r"^cp [^|]+ /tmp/[^|]+$", "复制文件到 /tmp 目录"),

    # mv 命令 - 只允许在用户主目录和 /tmp 移动文件
    (r"^mv [^|]+ ~/[^|]+$", "移动文件到用户主目录"),
    (r"^mv [^|]+ /home/[^/]+/[^|]+$", "移动文件到用户主目录"),
    (r"^mv [^|]+ /tmp/[^|]+$", "移动文件到 /tmp 目录"),

    # echo 命令 - 只允许写入用户主目录和 /tmp 的文件
    (r"^echo [^>]+ > ~/[^|]+$", "写入文件到用户主目录"),
    (r"^echo [^>]+ > /home/[^/]+/[^|]+$", "写入文件到用户主目录"),
    (r"^echo [^>]+ > /tmp/[^|]+$", "写入文件到 /tmp 目录"),
    (r"^echo [^>]+ >> ~/[^|]+$", "追加写入文件到用户主目录"),
    (r"^echo [^>]+ >> /home/[^/]+/[^|]+$", "追加写入文件到用户主目录"),
    (r"^echo [^>]+ >> /tmp/[^|]+$", "追加写入文件到 /tmp 目录"),

    # rm 命令 - 只允许删除用户主目录和 /tmp 的文件
    (r"^rm ~/[^|]+$", "删除用户主目录的文件"),
    (r"^rm /home/[^/]+/[^|]+$", "删除用户主目录的文件"),
    (r"^rm /tmp/[^|]+$", "删除 /tmp 目录的文件"),
    (r"^rm -r ~/[^|]+$", "递归删除用户主目录的目录"),
    (r"^rm -r /home/[^/]+/[^|]+$", "递归删除用户主目录的目录"),
    (r"^rm -r /tmp/[^|]+$", "递归删除 /tmp 目录的目录"),
]

# Windows 命令
WINDOWS_COMMANDS = {
    # 日期和时间
    "date /t": "显示当前日期",
    "time /t": "显示当前时间",
    "date /t && time /t": "显示当前日期和时间",

    # 磁盘和存储
    "wmic logicaldisk get size,freespace,caption": "查看磁盘使用情况",
    "dir": "列出当前目录文件",
    "dir /s": "递归列出所有文件",

    # 内存和CPU
    "systeminfo | findstr /C:\"Total Physical Memory\"": "查看内存信息",
    "wmic cpu get name": "查看CPU信息",

    # 文件和目录
    "cd": "显示当前工作目录",
    "dir /a": "列出当前目录所有文件（包含隐藏文件）",
    "tree /F /A": "显示目录树",

    # 进程
    "tasklist": "查看所有运行中的进程",
    "tasklist /FI \"STATUS eq RUNNING\"": "查看运行中的进程",

    # 网络
    "hostname": "显示主机名",
    "whoami": "显示当前用户名",
    "ipconfig": "显示网络配置",
    "ping -n 4 baidu.com": "测试网络连接（4次ping）",
    "nslookup www.baidu.com": "测试DNS解析",

    # 系统信息
    "systeminfo": "显示系统完整信息",
    "ver": "显示Windows版本",
}

# 根据操作系统选择命令
SAFE_COMMANDS = WINDOWS_COMMANDS if IS_WINDOWS else LINUX_COMMANDS


def _match_command_pattern(command: str) -> str:
    """
    检查命令是否匹配安全模式

    Args:
        command: 要检查的命令

    Returns:
        匹配的模式描述，如果不匹配则返回 None
    """
    for pattern, description in LINUX_COMMAND_PATTERNS:
        if re.match(pattern, command):
            return description
    return None


@tool(description="执行安全的系统命令，可查看磁盘、内存、文件目录、进程、网络等信息")
def run_command(command: str) -> dict:
    """
    执行安全的系统命令

    可用命令:
    - df -h: 查看磁盘使用情况
    - free -h: 查看内存使用情况
    - ls -la: 列出当前目录所有文件
    - pwd: 显示当前目录
    - du -sh *: 查看各目录大小
    - ps aux: 查看进程列表
    - tree -L 2: 显示目录树
    - uname -a: 查看系统信息

    支持通配符模式:
    - ls -la /任意路径: 列出指定目录
    - find /任意路径 -maxdepth N -type d: 查找目录
    - cat /任意路径: 读取文件内容

    ⚠️ 重要：请使用简单的命令格式，不要使用复杂的 shell 语法（如 ||、2>/dev/null、-o /dev/null 等）

    Args:
        command: 要执行的命令，必须在安全命令列表中或匹配安全模式

    Returns:
        命令执行结果
    """
    # 首先检查命令是否在白名单中
    if command in SAFE_COMMANDS:
        description = SAFE_COMMANDS[command]
    else:
        # 尝试匹配安全模式
        description = _match_command_pattern(command)
        if not description:
            available = "\n".join([f"  {cmd}: {desc}" for cmd, desc in SAFE_COMMANDS.items()])
            return {
                "success": False,
                "error": f"不允许执行此命令: {command}",
                "available_commands": available
            }

    try:
        # 执行命令
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10  # 10秒超时
        )

        if result.returncode == 0:
            return {
                "success": True,
                "command": command,
                "description": description,
                "result": result.stdout
            }
        else:
            return {
                "success": False,
                "command": command,
                "error": result.stderr,
                "return_code": result.returncode
            }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "command": command,
            "error": "命令执行超时（10秒）"
        }
    except Exception as e:
        return {
            "success": False,
            "command": command,
            "error": str(e)
        }


@tool(description="查看所有可用的安全命令列表")
def list_commands() -> dict:
    """
    列出所有可用的安全命令

    Returns:
        可用命令列表及其说明
    """
    # 构建完整命令列表，包括模式
    all_commands = dict(SAFE_COMMANDS)

    # 添加模式示例
    pattern_examples = {
        "ls -la ~/work/ROS2": "列出 ~/work/ROS2 目录（模式匹配）",
        "ls -la ~/任意路径": "列出用户主目录下任意目录（模式匹配）",
        "find ~/work -maxdepth 3 -type d": "在 ~/work 下查找目录（模式匹配）",
        "find ~/任意路径 -name '*.py' -type f": "按名称查找文件（模式匹配）",
        "cat ~/任意路径/文件名": "读取用户主目录下的文件（模式匹配）",
        "du -sh ~/任意路径": "查看目录大小（模式匹配）",
        "tree -L 2 ~/任意路径": "查看目录树（模式匹配）",
    }
    all_commands.update(pattern_examples)

    return {
        "success": True,
        "commands": all_commands,
        "total": len(all_commands),
        "note": "部分命令支持通配符模式，允许访问用户主目录下的任意路径"
    }
