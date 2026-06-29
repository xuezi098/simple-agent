"""
Simple Agent CLI

命令行界面，用于快速测试和交互
"""

import sys
import argparse
from . import Agent, OpenAIProvider
from .tools import calculator, web_search


def main():
    """主入口点"""
    parser = argparse.ArgumentParser(
        description="Simple Agent - 轻量级AI智能体",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  simple-agent --chat "你好"
  simple-agent --model gpt-4 --chat "请帮我计算 1+1"
  simple-agent --tools calculator,web_search --chat "搜索Python最新版本"
        """
    )

    parser.add_argument(
        "--chat", "-c",
        type=str,
        help="发送消息给智能体"
    )

    parser.add_argument(
        "--model", "-m",
        type=str,
        default="gpt-3.5-turbo",
        help="使用的模型 (默认: gpt-3.5-turbo)"
    )

    parser.add_argument(
        "--api-key", "-k",
        type=str,
        help="OpenAI API Key (也可通过 OPENAI_API_KEY 环境变量设置)"
    )

    parser.add_argument(
        "--tools", "-t",
        type=str,
        help="启用的工具，逗号分隔 (可选: calculator, web_search)"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="打印详细信息"
    )

    parser.add_argument(
        "--max-iterations",
        type=int,
        default=20,
        help="最大迭代次数 (默认: 20)"
    )

    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="进入交互模式"
    )

    args = parser.parse_args()

    # 获取 API Key
    import os
    api_key = args.api_key or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("错误: 请提供 OpenAI API Key")
        print("使用 --api-key 参数或设置 OPENAI_API_KEY 环境变量")
        sys.exit(1)

    # 创建 LLM 提供者
    llm = OpenAIProvider(
        model=args.model,
        api_key=api_key
    )

    # 加载工具
    available_tools = {
        "calculator": calculator,
        "web_search": web_search,
    }

    tools = []
    if args.tools:
        for tool_name in args.tools.split(","):
            tool_name = tool_name.strip()
            if tool_name in available_tools:
                tools.append(available_tools[tool_name])
            else:
                print(f"警告: 未知工具 '{tool_name}'，已忽略")

    # 创建智能体
    agent = Agent(
        llm=llm,
        tools=tools,
        verbose=args.verbose,
        max_iterations=args.max_iterations
    )

    # 交互模式
    if args.interactive:
        print("Simple Agent 交互模式")
        print("输入 'quit' 或 'exit' 退出")
        print("-" * 40)

        while True:
            try:
                user_input = input("\n你: ").strip()
                if user_input.lower() in ["quit", "exit", "q"]:
                    print("再见！")
                    break
                if not user_input:
                    continue

                response = agent.chat(user_input)
                print(f"\nAI: {response}")

            except KeyboardInterrupt:
                print("\n\n再见！")
                break
            except Exception as e:
                print(f"\n错误: {e}")

    # 单次对话模式
    elif args.chat:
        response = agent.chat(args.chat)
        print(response)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
