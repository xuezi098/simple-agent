#!/usr/bin/env python3
"""
Simple Agent 启动器 - 可在任何目录运行
支持 Linux 和 Windows 系统
"""

import sys
import os
import signal
import platform

# 添加父目录到路径（因为 simple_agent 包在父目录下）
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Windows 颜色支持
if platform.system() == "Windows":
    os.system("")  # 启用 ANSI 支持

# 现在可以导入了
from simple_agent import Agent, DeepSeekProvider
from simple_agent.tools import calculator, web_search, web_search_cn, baidu_search, weather_search, get_news, get_tech_news, get_finance_news, get_sports_news, run_command, list_commands, read_file, write_file

# 颜色定义
class Colors:
    """ANSI 颜色代码"""
    # 用户输入颜色（青色）
    USER_INPUT = "\033[36m"  # Cyan

    # 分析迭代颜色（黄色）
    ITERATION = "\033[33m"  # Yellow

    # 工具调用颜色（紫色）
    TOOL_CALL = "\033[35m"  # Magenta

    # 工具结果颜色（淡蓝色）
    TOOL_RESULT = "\033[94m"  # Light Blue

    # 最终响应颜色（绿色）
    RESPONSE = "\033[32m"  # Green

    # 标题颜色（粗体+青色）
    HEADER = "\033[1;36m"  # Bold Cyan

    # 成功颜色（粗体+绿色）
    SUCCESS = "\033[1;32m"  # Bold Green

    # 警告颜色（粗体+黄色）
    WARNING = "\033[1;33m"  # Bold Yellow

    # 错误颜色（粗体+红色）
    ERROR = "\033[1;31m"  # Bold Red

    # 重置颜色
    RESET = "\033[0m"  # Reset

def print_colored(text, color):
    """打印彩色文本"""
    print(f"{color}{text}{Colors.RESET}")

def print_header(text):
    """打印标题"""
    print(f"\n{Colors.HEADER}{'='*50}")
    print(f"  {text}")
    print(f"{'='*50}{Colors.RESET}")

def print_iteration(iteration, text):
    """打印迭代信息"""
    print(f"\n{Colors.ITERATION}--- 迭代 {iteration} ---")
    print(f"{text}{Colors.RESET}")

def print_tool_call(tool_name, args):
    """打印工具调用"""
    print(f"{Colors.TOOL_CALL}🔧 调用工具: {tool_name}({args}){Colors.RESET}")

def print_tool_result(result):
    """打印工具结果"""
    # 截断过长的结果
    if len(str(result)) > 200:
        result_str = str(result)[:200] + "..."
    else:
        result_str = str(result)
    print(f"{Colors.TOOL_RESULT}📤 工具结果: {result_str}{Colors.RESET}")

def print_response(text):
    """打印最终响应"""
    print(f"\n{Colors.RESPONSE}{'='*50}")
    print(f"  AI 响应")
    print(f"{'='*50}")
    print(f"{text}")
    print(f"{Colors.RESPONSE}{'='*50}{Colors.RESET}")

# 全局变量用于中断控制
interrupted = False
stop_requested = False
agent_instance = None

def signal_handler(sig, frame):
    """处理 Ctrl+C 信号"""
    global interrupted, stop_requested, agent_instance
    stop_requested = True
    interrupted = True
    # 停止智能体
    if agent_instance:
        agent_instance.stop()
    # 不在这里打印消息，让 agent.py 处理

def main():
    """启动智能体"""
    global interrupted

    # 注册信号处理器（Windows 上仅支持 SIGINT）
    try:
        signal.signal(signal.SIGINT, signal_handler)
    except (OSError, ValueError):
        # Windows 上某些信号可能不支持
        pass

    # 获取 API Key
    api_key = os.environ.get("DEEPSEEK_API_KEY") or "sk-440aff66221c4ce7a11b7d5892f89b96"

    # 打印启动信息
    print_header("🤖 Simple Agent 已启动！")
    print(f"{Colors.USER_INPUT}输入 'quit' 或 'exit' 退出")
    print(f"按 Ctrl+C 可停止当前操作并重新输入{Colors.RESET}")
    print(f"{Colors.HEADER}{'-'*50}{Colors.RESET}")

    # 创建智能体
    llm = DeepSeekProvider(
        model="deepseek-v4-flash",
        api_key=api_key
    )

    global agent_instance
    agent_instance = Agent(
        llm=llm,
        tools=[calculator, web_search, web_search_cn, baidu_search, weather_search, get_news, get_tech_news, get_finance_news, get_sports_news, run_command, list_commands, read_file, write_file],
        verbose=True
    )

    # 使用 readline 改善输入体验
    try:
        import readline
    except ImportError:
        pass  # readline 不可用时忽略

    while True:
        try:
            # 检查是否被中断
            if interrupted:
                interrupted = False
                continue

            # 用户输入（青色）
            user_input = input(f"\n{Colors.USER_INPUT}你: {Colors.RESET}").strip()
            if user_input.lower() in ["quit", "exit", "q"]:
                print(f"\n{Colors.SUCCESS}再见！👋{Colors.RESET}")
                break
            if not user_input:
                continue

            # 重置中断标志
            interrupted = False
            stop_requested = False

            # 调用智能体（verbose 输出已在 agent.py 中处理，包括 token 统计）
            response = agent_instance.chat(user_input)

            # 如果被停止，显示提示
            if "操作已停止" in response:
                print(f"{Colors.USER_INPUT}输入新问题继续，或输入 'quit' 退出{Colors.RESET}")

        except KeyboardInterrupt:
            # Ctrl+C 中断 - 等待 agent 处理
            continue
        except EOFError:
            print(f"\n\n{Colors.SUCCESS}再见！👋{Colors.RESET}")
            break
        except Exception as e:
            print(f"\n{Colors.ERROR}错误: {e}{Colors.RESET}")

if __name__ == "__main__":
    main()
