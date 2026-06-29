# 📋 快速参考卡片

## 🎯 一行代码启动

```python
from simple_agent import Agent, DeepSeekProvider
agent = Agent(llm=DeepSeekProvider(api_key="your-key"))
print(agent.chat("你好"))
```

## 🔧 配置方式速查

### DeepSeek（推荐）

```python
from simple_agent import Agent, DeepSeekProvider

# 方式1：直接配置
llm = DeepSeekProvider(
    model="deepseek-chat",      # 或 "deepseek-reasoner"
    api_key="your-api-key"
)

# 方式2：环境变量
import os
llm = DeepSeekProvider(api_key=os.environ.get("DEEPSEEK_API_KEY"))
```

### OpenAI

```python
from simple_agent import Agent, OpenAIProvider

llm = OpenAIProvider(
    model="gpt-3.5-turbo",      # 或 "gpt-4"
    api_key="your-api-key"
)
```

### Ollama（本地）

```python
from simple_agent import Agent, OllamaProvider

llm = OllamaProvider(
    model="llama2",
    base_url="http://localhost:11434"
)
```

## 🛠️ 工具使用速查

```python
from simple_agent.tools import calculator, web_search, read_file, write_file

# 创建带工具的智能体
agent = Agent(llm=llm, tools=[calculator, web_search])

# 使用
response = agent.chat("请帮我计算 (10 + 5) * 2")
```

### 创建自定义工具

```python
from simple_agent import tool

@tool(description="获取天气信息")
def get_weather(city: str) -> dict:
    return {"city": city, "temp": 22, "weather": "晴"}

# 使用
agent = Agent(llm=llm, tools=[get_weather])
```

## 💾 记忆系统速查

```python
from simple_agent.memory import Memory

# 基础记忆
agent = Agent(llm=llm)  # 自动创建记忆

# 持久化记忆
memory = Memory(
    max_short_term=50,           # 短期记忆长度
    persist_path="memory.json"   # 持久化路径
)
agent = Agent(llm=llm, memory=memory)

# 学习新知识
agent.learn("用户是一名程序员")
```

## ⚙️ 配置参数速查

```python
agent = Agent(
    llm=llm,
    system_prompt="你的系统提示",  # 自定义提示
    tools=[...],                   # 工具列表
    memory=memory,                 # 记忆系统
    max_iterations=10,             # 最大迭代次数
    verbose=True                   # 详细输出
)
```

## 📁 命令行速查

```bash
# 单次对话
python -m simple_agent --chat "你好"

# 交互模式
python -m simple_agent --interactive

# 使用 DeepSeek
python -m simple_agent --model deepseek-chat --chat "你好"

# 启用工具
python -m simple_agent --tools calculator,web_search --chat "计算 1+1"

# 详细输出
python -m simple_agent --verbose --chat "测试"
```

## 🔍 常用操作速查

### 重置对话

```python
agent.reset()
```

### 查看统计

```python
stats = agent.get_stats()
print(stats)
```

### 搜索记忆

```python
results = memory.search("关键词")
```

## 🐛 错误处理速查

```python
try:
    response = agent.chat("你的问题")
except Exception as e:
    print(f"错误: {e}")
```

## 📊 模型对比速查

| 模型 | 适用场景 | 响应速度 | 推理能力 |
|------|----------|----------|----------|
| deepseek-chat | 通用对话 | ⚡ 快 | 中等 |
| deepseek-reasoner | 复杂推理 | 🐌 较慢 | 强 |
| gpt-3.5-turbo | 通用对话 | ⚡ 快 | 中等 |
| gpt-4 | 复杂任务 | 🐌 较慢 | 强 |
| llama2 | 本地部署 | ⚡ 快 | 中等 |

## 📚 文档索引

- **README.md** - 完整文档
- **QUICKSTART.md** - 5分钟快速入门
- **DEEPSEEK_GUIDE.md** - DeepSeek 详细配置
- **CONTRIBUTING.md** - 贡献指南
- **examples/** - 示例代码

## 🎉 最小可运行示例

```python
# deepseek_test.py
from simple_agent import Agent, DeepSeekProvider
from simple_agent.tools import calculator

# 配置
llm = DeepSeekProvider(api_key="your-deepseek-api-key")

# 创建智能体
agent = Agent(llm=llm, tools=[calculator])

# 对话
response = agent.chat("请帮我计算 2 的 10 次方")
print(response)
```

运行：
```bash
python deepseek_test.py
```

## 🚨 注意事项

1. **API Key 安全**：不要提交到版本控制
2. **环境变量**：推荐使用环境变量存储 API Key
3. **错误处理**：生产环境添加错误处理
4. **日志记录**：开启 verbose 调试问题
5. **成本控制**：注意 API 调用费用

## 🔗 有用链接

- [DeepSeek 平台](https://platform.deepseek.com/)
- [OpenAI 平台](https://platform.openai.com/)
- [Ollama 官网](https://ollama.ai/)
- [项目 GitHub](https://github.com/your-username/simple-agent)
