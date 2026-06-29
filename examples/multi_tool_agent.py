"""
多工具协作示例

展示如何使用多个工具协作完成复杂任务
"""

from simple_agent import Agent, OpenAIProvider
from simple_agent.tools import calculator, web_search, read_file, write_file


def main():
    """多工具协作示例"""

    # 创建智能体，配备所有工具
    llm = OpenAIProvider(
        model="gpt-3.5-turbo",
        api_key="your-api-key-here"
    )

    agent = Agent(
        llm=llm,
        tools=[calculator, web_search, read_file, write_file],
        max_iterations=10,
        verbose=True
    )

    # 复杂任务示例
    print("=== 复杂任务示例 ===")

    # 任务1: 计算并写入文件
    print("\n任务1: 计算斐波那契数列前10项并保存")
    response = agent.chat("""
        请帮我：
        1. 计算斐波那契数列的前10项
        2. 将结果保存到 fibonacci.txt 文件
    """)
    print(f"响应: {response}\n")

    # 任务2: 读取文件并分析
    print("\n任务2: 读取文件并分析")
    response = agent.chat("""
        请帮我：
        1. 读取 fibonacci.txt 文件
        2. 计算这些数字的总和
        3. 搜索一下斐波那契数列的应用
    """)
    print(f"响应: {response}\n")

    # 查看所有工具
    print("\n=== 可用工具列表 ===")
    for tool_name, tool_obj in agent.tool_registry.get_all().items():
        print(f"- {tool_name}: {tool_obj.description[:50]}...")


if __name__ == "__main__":
    main()
