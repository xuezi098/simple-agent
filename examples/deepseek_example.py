"""
DeepSeek 模型使用示例

展示如何使用 DeepSeek API 进行对话
"""

import os
from simple_agent import Agent, DeepSeekProvider
from simple_agent.tools import calculator, web_search


def main():
    """DeepSeek 使用示例"""

    # 获取 API Key
    api_key = os.environ.get("DEEPSEEK_API_KEY") or "sk-440aff66221c4ce7a11b7d5892f89b96"

    # 方式1：直接使用 DeepSeekProvider（推荐）
    print("=== 方式1：使用 DeepSeekProvider ===")
    llm = DeepSeekProvider(
        model="deepseek-v4-flash",  # 或 "deepseek-reasoner"
        api_key=api_key
    )

    # 创建智能体
    agent = Agent(
        llm=llm,
        tools=[calculator, web_search],
        verbose=True
    )

    # 基础对话
    response = agent.chat("你好，请介绍一下你自己")
    print(f"响应: {response}\n")

    # 使用工具
    response = agent.chat("请帮我计算 (15 + 27) * 3")
    print(f"响应: {response}\n")

    # 方式2：使用 OpenAIProvider 配置 DeepSeek
    print("\n=== 方式2：使用 OpenAIProvider 配置 DeepSeek ===")
    from simple_agent import OpenAIProvider

    llm2 = OpenAIProvider(
        model="deepseek-chat",
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

    agent2 = Agent(llm=llm2)
    response = agent2.chat("用Python写一个快速排序算法")
    print(f"响应: {response}\n")

    # 查看可用模型
    print("\n=== DeepSeek 可用模型 ===")
    models = DeepSeekProvider.list_models()
    for model_name, description in models.items():
        print(f"- {model_name}: {description}")


def chat_with_deepseek():
    """交互式对话示例"""
    print("DeepSeek 交互式对话")
    print("输入 'quit' 或 'exit' 退出")
    print("-" * 40)

    # 获取 API Key
    api_key = os.environ.get("DEEPSEEK_API_KEY") or "sk-440aff66221c4ce7a11b7d5892f89b96"

    # 创建智能体
    llm = DeepSeekProvider(
        model="deepseek-chat",
        api_key=api_key
    )

    agent = Agent(
        llm=llm,
        tools=[calculator, web_search]
    )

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


if __name__ == "__main__":
    # 运行基础示例
    main()

    # 或者运行交互式对话（取消注释）
    # chat_with_deepseek()
