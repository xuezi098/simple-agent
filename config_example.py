"""
配置示例

展示如何配置和使用不同的 LLM 提供者
"""

import os
from simple_agent import Agent, DeepSeekProvider, OpenAIProvider
from simple_agent.tools import calculator, web_search, read_file, write_file


# ============================================================
# 方式1：使用环境变量（推荐）
# ============================================================

def setup_with_env():
    """使用环境变量配置"""
    # 设置环境变量（也可以在系统中预先设置）
    # os.environ["DEEPSEEK_API_KEY"] = "your-deepseek-api-key"

    # 从环境变量读取
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        print("请设置 DEEPSEEK_API_KEY 环境变量")
        print("示例: export DEEPSEEK_API_KEY='your-api-key'")
        return None

    llm = DeepSeekProvider(
        model="deepseek-chat",
        api_key=api_key
    )

    return Agent(
        llm=llm,
        tools=[calculator, web_search, read_file, write_file],
        verbose=True
    )


# ============================================================
# 方式2：直接在代码中配置（不推荐用于生产环境）
# ============================================================

def setup_direct():
    """直接配置 API key"""
    llm = DeepSeekProvider(
        model="deepseek-chat",
        api_key="your-deepseek-api-key"  # 替换为你的 API key
    )

    return Agent(
        llm=llm,
        tools=[calculator, web_search]
    )


# ============================================================
# 方式3：使用配置文件
# ============================================================

def setup_from_config():
    """从配置文件加载"""
    import json
    from pathlib import Path

    config_path = Path("config.json")
    if not config_path.exists():
        # 创建示例配置文件
        config = {
            "deepseek": {
                "api_key": "your-deepseek-api-key",
                "model": "deepseek-chat"
            }
        }
        config_path.write_text(json.dumps(config, indent=2))
        print(f"已创建配置文件: {config_path}")
        print("请编辑 config.json 填入你的 API key")
        return None

    # 读取配置
    with open(config_path) as f:
        config = json.load(f)

    deepseek_config = config.get("deepseek", {})
    api_key = deepseek_config.get("api_key")
    model = deepseek_config.get("model", "deepseek-chat")

    if not api_key or api_key == "your-deepseek-api-key":
        print("请在 config.json 中填入你的 DeepSeek API key")
        return None

    llm = DeepSeekProvider(
        model=model,
        api_key=api_key
    )

    return Agent(
        llm=llm,
        tools=[calculator, web_search, read_file, write_file]
    )


# ============================================================
# 方式4：使用 OpenAIProvider（兼容 DeepSeek）
# ============================================================

def setup_openai_compatible():
    """使用 OpenAIProvider 配置 DeepSeek"""
    llm = OpenAIProvider(
        model="deepseek-chat",
        api_key="your-deepseek-api-key",
        base_url="https://api.deepseek.com"
    )

    return Agent(llm=llm, tools=[calculator])


# ============================================================
# 主函数
# ============================================================

def main():
    """主函数"""
    print("=" * 60)
    print("DeepSeek 配置示例")
    print("=" * 60)

    # 选择配置方式
    print("\n可用的配置方式:")
    print("1. 使用环境变量（推荐）")
    print("2. 直接配置 API key")
    print("3. 从配置文件加载")
    print("4. 使用 OpenAIProvider 兼容模式")

    choice = input("\n请选择 (1-4): ").strip()

    agent = None

    if choice == "1":
        agent = setup_with_env()
    elif choice == "2":
        agent = setup_direct()
    elif choice == "3":
        agent = setup_from_config()
    elif choice == "4":
        agent = setup_openai_compatible()
    else:
        print("无效选择")
        return

    if agent is None:
        return

    # 开始对话
    print("\n" + "=" * 60)
    print("开始对话（输入 'quit' 退出）")
    print("=" * 60)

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
    main()
