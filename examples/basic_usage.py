"""
基础使用示例

展示如何使用 Simple Agent 进行基本对话
"""

from simple_agent import Agent, OpenAIProvider
from simple_agent.tools import calculator


def main():
    """基础使用示例"""

    # 创建 LLM 提供者
    llm = OpenAIProvider(
        model="gpt-3.5-turbo",
        api_key="your-api-key-here"  # 替换为你的 API key
    )

    # 创建智能体（带计算器工具）
    agent = Agent(
        llm=llm,
        tools=[calculator],
        verbose=True
    )

    # 简单对话
    print("=== 简单对话 ===")
    response = agent.chat("你好，请介绍一下你自己")
    print(f"响应: {response}\n")

    # 使用工具
    print("=== 使用计算器工具 ===")
    response = agent.chat("请帮我计算 (15 + 27) * 3 等于多少")
    print(f"响应: {response}\n")

    # 多轮对话
    print("=== 多轮对话 ===")
    agent.reset()  # 重置对话历史

    response1 = agent.chat("我的名字是小明")
    print(f"用户: 我的名字是小明")
    print(f"AI: {response1}\n")

    response2 = agent.chat("你还记得我叫什么名字吗？")
    print(f"用户: 你还记得我叫什么名字吗？")
    print(f"AI: {response2}\n")

    # 学习新知识
    print("=== 学习新知识 ===")
    agent.learn("用户小明是一名程序员，喜欢Python编程")
    response = agent.chat("根据你对我的了解，你有什么建议给我？")
    print(f"响应: {response}\n")

    # 查看统计信息
    print("=== 统计信息 ===")
    stats = agent.get_stats()
    print(f"工具数量: {stats['tools_count']}")
    print(f"记忆统计: {stats['memory_stats']}")


if __name__ == "__main__":
    main()
