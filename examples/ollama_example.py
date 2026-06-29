"""
Ollama 本地模型示例

展示如何使用本地 Ollama 模型
"""

from simple_agent import Agent, OllamaProvider
from simple_agent.tools import calculator, web_search


def main():
    """Ollama 本地模型示例"""

    # 创建 Ollama 提供者
    # 确保 Ollama 服务已启动: ollama serve
    llm = OllamaProvider(
        model="llama2",  # 或其他已安装的模型
        base_url="http://localhost:11434"
    )

    # 创建智能体
    agent = Agent(
        llm=llm,
        tools=[calculator, web_search],
        max_iterations=5,
        verbose=True
    )

    # 测试对话
    print("=== 使用 Ollama 本地模型 ===")

    response = agent.chat("请帮我计算 sqrt(144) + 10 等于多少")
    print(f"响应: {response}\n")

    # 测试网络搜索
    response = agent.chat("请搜索一下 Python 最新版本是什么")
    print(f"响应: {response}\n")


if __name__ == "__main__":
    main()
