# 🔧 DeepSeek 配置指南

本指南帮助你快速配置和使用 DeepSeek 模型。

## 📋 前置条件

1. 注册 DeepSeek 账号：https://platform.deepseek.com/
2. 获取 API Key：在控制台的 API Keys 页面创建

## 🚀 快速配置

### 方式1：使用 DeepSeekProvider（推荐）

这是最简单的方式，专门为 DeepSeek 优化：

```python
from simple_agent import Agent, DeepSeekProvider
from simple_agent.tools import calculator, web_search

# 创建 LLM 提供者
llm = DeepSeekProvider(
    model="deepseek-chat",  # 或 "deepseek-reasoner"
    api_key="your-deepseek-api-key"
)

# 创建智能体
agent = Agent(
    llm=llm,
    tools=[calculator, web_search]
)

# 开始对话
response = agent.chat("你好，请介绍一下你自己")
print(response)
```

### 方式2：使用 OpenAIProvider

DeepSeek 兼容 OpenAI API，也可以使用 OpenAIProvider：

```python
from simple_agent import Agent, OpenAIProvider

llm = OpenAIProvider(
    model="deepseek-chat",
    api_key="your-deepseek-api-key",
    base_url="https://api.deepseek.com"
)

agent = Agent(llm=llm)
response = agent.chat("你好")
```

## 🔑 API Key 配置

### 方式1：环境变量（推荐）

```bash
# Linux/Mac
export DEEPSEEK_API_KEY="your-api-key-here"

# Windows
set DEEPSEEK_API_KEY=your-api-key-here
```

然后在代码中：

```python
import os
from simple_agent import Agent, DeepSeekProvider

api_key = os.environ.get("DEEPSEEK_API_KEY")
llm = DeepSeekProvider(api_key=api_key)
agent = Agent(llm=llm)
```

### 方式2：使用 .env 文件

1. 复制 `.env.example` 为 `.env`：
   ```bash
   cp .env.example .env
   ```

2. 编辑 `.env` 文件，填入你的 API Key：
   ```
   DEEPSEEK_API_KEY=your-deepseek-api-key-here
   ```

3. 在代码中加载：
   ```python
   from dotenv import load_dotenv
   import os

   load_dotenv()

   from simple_agent import Agent, DeepSeekProvider

   llm = DeepSeekProvider(api_key=os.environ.get("DEEPSEEK_API_KEY"))
   agent = Agent(llm=llm)
   ```

   需要安装 python-dotenv：
   ```bash
   pip install python-dotenv
   ```

### 方式3：直接在代码中

```python
from simple_agent import Agent, DeepSeekProvider

llm = DeepSeekProvider(
    api_key="your-deepseek-api-key"  # 直接填入
)
agent = Agent(llm=llm)
```

⚠️ **注意**：不要将 API Key 提交到版本控制系统！

## 🎯 模型选择

DeepSeek 提供两种主要模型：

### 1. DeepSeek-V3 (`deepseek-chat`)

- **适用场景**：通用对话、问答、文本生成
- **特点**：响应快，成本低
- **推荐**：大多数场景使用

```python
llm = DeepSeekProvider(model="deepseek-chat")
```

### 2. DeepSeek-R1 (`deepseek-reasoner`)

- **适用场景**：复杂推理、数学问题、逻辑分析
- **特点**：推理能力强，但响应较慢
- **推荐**：需要深度思考的任务

```python
llm = DeepSeekProvider(model="deepseek-reasoner")
```

## 💡 使用示例

### 示例1：基础对话

```python
from simple_agent import Agent, DeepSeekProvider

llm = DeepSeekProvider(
    model="deepseek-chat",
    api_key="your-api-key"
)

agent = Agent(llm=llm)

# 简单对话
response = agent.chat("请用Python写一个快速排序算法")
print(response)
```

### 示例2：使用工具

```python
from simple_agent import Agent, DeepSeekProvider
from simple_agent.tools import calculator, web_search

llm = DeepSeekProvider(api_key="your-api-key")
agent = Agent(llm=llm, tools=[calculator, web_search])

# 使用计算器
response = agent.chat("请帮我计算 (15 + 27) * 3")
print(response)

# 使用搜索
response = agent.chat("请搜索一下Python最新版本")
print(response)
```

### 示例3：多步骤任务

```python
from simple_agent import Agent, DeepSeekProvider
from simple_agent.tools import calculator, read_file, write_file

llm = DeepSeekProvider(api_key="your-api-key")
agent = Agent(llm=llm, tools=[calculator, read_file, write_file])

# 复杂任务
response = agent.chat("""
    请帮我：
    1. 计算斐波那契数列前10项
    2. 将结果保存到 fibonacci.txt 文件
    3. 读取文件确认保存成功
""")
print(response)
```

### 示例4：交互式对话

```python
from simple_agent import Agent, DeepSeekProvider
from simple_agent.tools import calculator

llm = DeepSeekProvider(api_key="your-api-key")
agent = Agent(llm=llm, tools=[calculator])

print("DeepSeek 交互式对话")
print("输入 'quit' 退出")

while True:
    user_input = input("\n你: ").strip()
    if user_input.lower() in ["quit", "exit"]:
        break
    if not user_input:
        continue

    response = agent.chat(user_input)
    print(f"\nAI: {response}")
```

## 🔧 高级配置

### 自定义系统提示

```python
from simple_agent import Agent, DeepSeekProvider

llm = DeepSeekProvider(api_key="your-api-key")

# 自定义系统提示
system_prompt = """你是一个专业的编程助手。

你可以帮助用户：
1. 编写和调试代码
2. 解释代码逻辑
3. 优化代码性能
4. 回答编程问题

请用专业、简洁的方式回答问题。"""

agent = Agent(
    llm=llm,
    system_prompt=system_prompt
)
```

### 调整参数

```python
llm = DeepSeekProvider(
    model="deepseek-chat",
    api_key="your-api-key",
    temperature=0.7,  # 温度参数
    max_tokens=2000   # 最大 token 数
)
```

### 持久化记忆

```python
from simple_agent import Agent, DeepSeekProvider
from simple_agent.memory import Memory

llm = DeepSeekProvider(api_key="your-api-key")

# 创建带持久化的记忆
memory = Memory(
    max_short_term=50,
    persist_path="agent_memory.json"
)

agent = Agent(
    llm=llm,
    memory=memory
)

# 智能体会记住对话
agent.chat("我的名字是小明")
agent.chat("你还记得我叫什么吗？")  # 智能体会记住
```

## ❓ 常见问题

### Q: 如何获取 DeepSeek API Key？

A: 访问 https://platform.deepseek.com/ 注册账号，然后在控制台的 API Keys 页面创建。

### Q: DeepSeek-V3 和 DeepSeek-R1 有什么区别？

A:
- **DeepSeek-V3**：通用对话模型，响应快，成本低，适合大多数场景
- **DeepSeek-R1**：推理模型，推理能力强，适合复杂问题，但响应较慢

### Q: API 调用有限制吗？

A: 是的，DeepSeek 有调用频率限制。具体限制请查看官方文档。

### Q: 如何处理 API 错误？

```python
try:
    response = agent.chat("你的问题")
except Exception as e:
    print(f"错误: {e}")
    # 可以重试或记录日志
```

### Q: 支持流式输出吗？

A: 当前版本不支持流式输出，但可以轻松扩展。流式输出可以提升用户体验。

### Q: 如何监控 API 使用情况？

A: 在 DeepSeek 控制台可以查看 API 调用统计和费用。

## 📊 性能对比

| 特性 | DeepSeek-V3 | DeepSeek-R1 |
|------|-------------|-------------|
| 响应速度 | ⚡ 快 | 🐌 较慢 |
| 推理能力 | 中等 | 强 |
| 成本 | 低 | 中等 |
| 适用场景 | 通用对话 | 复杂推理 |

## 🔗 相关资源

- [DeepSeek 官方文档](https://platform.deepseek.com/api-docs)
- [DeepSeek API 参考](https://platform.deepseek.com/api-docs/zh-cn/)
- [价格信息](https://platform.deepseek.com/pricing)

## 🎉 开始使用

1. 获取 API Key
2. 选择配置方式
3. 运行示例代码
4. 开始你的 AI 之旅！

```bash
# 运行示例
python examples/deepseek_example.py
```

---

祝你使用愉快！🚀
