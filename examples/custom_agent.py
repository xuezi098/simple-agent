"""
自定义智能体示例

展示如何创建自定义工具和智能体
"""

from simple_agent import Agent, OpenAIProvider, Tool
from simple_agent.core.tool import tool
from simple_agent.memory import Memory


# 定义自定义工具
@tool(description="获取当前天气信息")
def get_weather(city: str) -> dict:
    """获取城市天气（模拟）"""
    # 这里只是模拟数据，实际应用中可以调用天气 API
    weather_data = {
        "北京": {"temp": 22, "weather": "晴", "humidity": 45},
        "上海": {"temp": 25, "weather": "多云", "humidity": 65},
        "广州": {"temp": 28, "weather": "阵雨", "humidity": 80},
    }

    if city in weather_data:
        return {
            "success": True,
            "city": city,
            **weather_data[city]
        }
    else:
        return {
            "success": False,
            "city": city,
            "error": "未找到该城市的天气信息"
        }


@tool(description="发送提醒消息")
def set_reminder(message: str, minutes: int = 30) -> dict:
    """设置提醒（模拟）"""
    # 实际应用中可以集成真正的定时任务系统
    return {
        "success": True,
        "message": f"已设置提醒: {message}",
        "minutes": minutes,
        "note": "这是一个模拟提醒，实际应用中需要集成定时任务系统"
    }


def main():
    """自定义智能体示例"""

    # 创建自定义系统提示
    custom_prompt = """你是一个贴心的个人助理，名叫小助。

你可以帮助用户：
1. 查询天气信息
2. 设置提醒
3. 回答问题

请用友好、简洁的方式回答问题。"""

    # 创建记忆系统（带持久化）
    memory = Memory(
        max_short_term=30,
        persist_path="agent_memory.json"
    )

    # 创建 LLM 提供者
    llm = OpenAIProvider(
        model="gpt-3.5-turbo",
        api_key="your-api-key-here"
    )

    # 创建智能体
    agent = Agent(
        llm=llm,
        system_prompt=custom_prompt,
        tools=[get_weather, set_reminder],
        memory=memory,
        max_iterations=5,
        verbose=True
    )

    # 添加一些长期记忆
    agent.learn("用户住在北京")
    agent.learn("用户是一名软件工程师")
    agent.learn("用户喜欢喝咖啡")

    # 测试对话
    print("=== 个性化助手示例 ===")

    response = agent.chat("你好，今天天气怎么样？")
    print(f"响应: {response}\n")

    response = agent.chat("请帮我设置一个30分钟后喝水的提醒")
    print(f"响应: {response}\n")

    response = agent.chat("根据你对我的了解，给我一些建议")
    print(f"响应: {response}\n")

    # 查看统计
    print("\n=== 统计信息 ===")
    stats = agent.get_stats()
    print(f"工具数量: {stats['tools_count']}")
    print(f"长期记忆: {stats['memory_stats']['long_term_count']} 条")


if __name__ == "__main__":
    main()
