# Simple Agent - 轻量级AI智能体框架

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License MIT">
  <img src="https://img.shields.io/badge/Version-0.1.0-orange.svg" alt="Version 0.1.0">
</p>

> 🚀 一个简洁、易懂、可扩展的AI智能体实现，支持工具调用、记忆系统和多步骤推理。

## ✨ 特性

- 🎯 **简单易懂** - 代码清晰，注释完善，易于学习和修改
- 🔧 **工具系统** - 支持自定义工具，自动参数解析
- 🧠 **记忆管理** - 短期记忆（对话历史）和长期记忆（持久化存储）
- 🔄 **多步骤推理** - 支持复杂的多轮工具调用任务
- 🎨 **灵活配置** - 支持多种LLM后端和自定义系统提示
- 📦 **轻量级** - 最小依赖，快速启动

## 📦 安装

### 使用 pip 安装（推荐）

```bash
pip install simple-agent
```

### 从源码安装

```bash
git clone https://github.com/your-username/simple-agent.git
cd simple-agent
pip install -e .
```

### 安装可选依赖

```bash
# 支持 Ollama 本地模型
pip install simple-agent[ollama]

# 开发依赖
pip install simple-agent[dev]
```

## 🚀 快速开始

### 1. 基础对话（使用 DeepSeek）

```python
from simple_agent import Agent, DeepSeekProvider

# 创建 LLM 提供者
llm = DeepSeekProvider(
    model="deepseek-chat",
    api_key="your-deepseek-api-key"
)

# 创建智能体
agent = Agent(llm=llm)

# 开始对话
response = agent.chat("你好，请介绍一下你自己")
print(response)
```

### 1.1 基础对话（使用 OpenAI）

```python
from simple_agent import Agent, OpenAIProvider

# 创建 LLM 提供者
llm = OpenAIProvider(
    model="gpt-3.5-turbo",
    api_key="your-api-key"
)

# 创建智能体
agent = Agent(llm=llm)

# 开始对话
response = agent.chat("你好，请介绍一下你自己")
print(response)
```

### 2. 使用工具

```python
from simple_agent import Agent, OpenAIProvider
from simple_agent.tools import calculator

# 创建带工具的智能体
agent = Agent(
    llm=OpenAIProvider(api_key="your-api-key"),
    tools=[calculator]
)

# 使用工具完成任务
response = agent.chat("请帮我计算 (15 + 27) * 3")
print(response)
```

### 3. 使用 Ollama 本地模型

```python
from simple_agent import Agent, OllamaProvider
from simple_agent.tools import calculator, web_search

# 创建 Ollama 提供者
llm = OllamaProvider(
    model="llama2",
    base_url="http://localhost:11434"
)

# 创建智能体
agent = Agent(
    llm=llm,
    tools=[calculator, web_search]
)

# 开始对话
response = agent.chat("请帮我搜索一下Python最新版本")
print(response)
```

## 📚 核心概念

### 1. LLM 提供者

LLM 提供者负责与语言模型通信。目前支持：

- **DeepSeekProvider** - 支持 DeepSeek API（推荐）
- **OpenAIProvider** - 支持 OpenAI API（GPT-3.5、GPT-4等）
- **OllamaProvider** - 支持 Ollama 本地模型（Llama2、Mistral等）

```python
from simple_agent import DeepSeekProvider, OpenAIProvider, OllamaProvider

# DeepSeek（推荐）
deepseek_llm = DeepSeekProvider(model="deepseek-chat", api_key="your-key")

# OpenAI
openai_llm = OpenAIProvider(model="gpt-4", api_key="your-key")

# Ollama
ollama_llm = OllamaProvider(model="llama2", base_url="http://localhost:11434")
```

**详细配置请查看 [DeepSeek 配置指南](DEEPSEEK_GUIDE.md)**

### 2. 技能系统（Skill）

技能（Skill）是比工具更高级的能力模块，可以包含：
- 专属的系统提示词
- 多个相关工具
- 预定义的工作流程

#### 创建技能

```python
from simple_agent import Skill, SkillStep, tool

# 定义技能使用的工具
@tool(description="分析代码质量")
def analyze_code(code: str) -> dict:
    return {"quality": "good", "issues": []}

# 创建技能
code_review_skill = Skill(
    name="code_review",
    description="代码审查技能",
    system_prompt="你是一个代码审查专家，可以帮助用户分析代码质量...",
    tools=[analyze_code],
    steps=[
        SkillStep("read", "读取代码", "请分析以下代码: {input}"),
        SkillStep("analyze", "分析质量", "请评估代码质量"),
    ]
)

# 注册到智能体
agent = Agent(llm=llm, skills=[code_review_skill])
```

#### 使用技能

```python
# 使用指定技能处理任务
response = agent.run("请审查这段代码", skill="code_review")

# 或者使用 chat 方法
response = agent.chat("请审查这段代码", skill="code_review")
```

#### 技能 vs 工具

| 特性 | 工具（Tool） | 技能（Skill） |
|------|-------------|---------------|
| 粒度 | 单一原子操作 | 组合多个工具和提示 |
| 上文 | 无状态 | 有专属系统提示 |
| 工作流 | 无 | 支持多步骤流程 |
| 适用场景 | 简单操作 | 复杂任务 |

### 3. 工具系统

工具是智能体与外部世界交互的方式。每个工具是一个 Python 函数。

#### 使用内置工具

```python
from simple_agent.tools import calculator, web_search, read_file, write_file

agent = Agent(
    llm=llm,
    tools=[calculator, web_search, read_file, write_file]
)
```

#### 创建自定义工具

```python
from simple_agent import tool

@tool(description="获取城市天气信息")
def get_weather(city: str) -> dict:
    """获取天气信息"""
    # 你的实现
    return {"city": city, "temp": 22, "weather": "晴"}

# 使用自定义工具
agent = Agent(llm=llm, tools=[get_weather])
```

#### 工具参数说明

工具函数会自动解析参数类型，并生成工具 schema：

```python
@tool(description="计算两个数的和")
def add(a: int, b: int) -> int:
    return a + b

# 自动生成的参数定义:
# {
#     "type": "object",
#     "properties": {
#         "a": {"type": "integer"},
#         "b": {"type": "integer"}
#     },
#     "required": ["a", "b"]
# }
```

### 3. 记忆系统

记忆系统管理对话历史和长期知识。

```python
from simple_agent import Agent
from simple_agent.memory import Memory

# 创建带持久化的记忆
memory = Memory(
    max_short_term=50,  # 短期记忆最大长度
    persist_path="memory.json"  # 持久化路径
)

agent = Agent(llm=llm, memory=memory)

# 添加长期记忆
agent.learn("用户是一名程序员")

# 搜索记忆
results = memory.search("程序员")
```

### 4. 智能体配置

```python
agent = Agent(
    llm=llm,
    system_prompt="你是一个专业的编程助手",  # 自定义系统提示
    tools=[...],
    memory=memory,
    max_iterations=10,  # 最大迭代次数
    verbose=True  # 打印详细信息
)
```

## 🛠️ 内置工具

| 工具 | 描述 | 参数 |
|------|------|------|
| `calculator` | 数学计算 | `expression: str` |
| `web_search` | 网络搜索 | `query: str, num_results: int = 3` |
| `read_file` | 读取文件 | `file_path: str` |
| `write_file` | 写入文件 | `file_path: str, content: str` |

### 使用示例

```python
from simple_agent.tools import calculator, web_search

# 计算器
result = calculator("(15 + 27) * 3")
print(result)  # {'success': True, 'result': 126, 'expression': '...'}

# 网络搜索
result = web_search("Python最新版本", num_results=5)
print(result)  # {'success': True, 'results': [...]}
```

## 🎯 高级用法

### 1. 多步骤推理

智能体可以自动进行多步骤推理，调用多个工具完成复杂任务：

```python
response = agent.chat("""
    请帮我：
    1. 搜索Python最新版本
    2. 计算从Python 3.8到最新版本有多少个版本
    3. 将结果保存到文件
""")
```

### 2. 自定义系统提示

```python
system_prompt = """你是一个专业的数据分析师。

你可以使用工具来：
- 执行数学计算
- 搜索信息
- 读写文件

请用专业、简洁的方式回答问题。"""

agent = Agent(llm=llm, system_prompt=system_prompt)
```

### 3. 对话管理

```python
# 重置对话历史
agent.reset()

# 查看统计信息
stats = agent.get_stats()
print(f"工具数量: {stats['tools_count']}")
print(f"记忆统计: {stats['memory_stats']}")
```

### 4. 错误处理

```python
try:
    response = agent.chat("你的问题")
except Exception as e:
    print(f"发生错误: {e}")
```

## 📁 项目结构

```
simple_agent/
├── __init__.py              # 包初始化
├── core/                    # 核心模块
│   ├── __init__.py
│   ├── agent.py            # 智能体核心类
│   ├── llm.py              # LLM 接口
│   └── tool.py             # 工具系统
├── memory/                  # 记忆系统
│   ├── __init__.py
│   └── memory.py           # 记忆管理
├── tools/                   # 预置工具
│   ├── __init__.py
│   ├── calculator.py       # 计算器
│   ├── web_search.py       # 网络搜索
│   └── file_ops.py         # 文件操作
├── examples/                # 使用示例
│   ├── basic_usage.py      # 基础使用
│   ├── ollama_example.py   # Ollama 示例
│   ├── custom_agent.py     # 自定义智能体
│   └── multi_tool_agent.py # 多工具协作
├── requirements.txt         # 依赖列表
├── setup.py                # 安装配置
├── pyproject.toml          # 现代打包配置
├── .gitignore              # Git 忽略文件
└── README.md               # 项目文档
```

## 🔧 开发指南

### 1. 环境设置

```bash
# 克隆项目
git clone https://github.com/your-username/simple-agent.git
cd simple-agent

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -e ".[dev]"
```

### 2. 代码规范

- 使用 Black 格式化代码：`black .`
- 类型检查：`mypy simple_agent/`
- 运行测试：`pytest`

### 3. 添加新工具

1. 在 `simple_agent/tools/` 目录下创建新文件
2. 使用 `@tool` 装饰器定义工具函数
3. 在 `__init__.py` 中导出

```python
# simple_agent/tools/my_tool.py
from ..core.tool import tool

@tool(description="我的自定义工具")
def my_tool(param1: str, param2: int = 10) -> dict:
    """工具描述"""
    # 实现逻辑
    return {"result": "成功"}
```

### 4. 添加新的 LLM 提供者

1. 在 `simple_agent/core/llm.py` 中添加新类
2. 继承 `LLM` 抽象基类
3. 实现必要的方法

```python
class MyLLMProvider(LLM):
    def chat(self, messages, tools=None, **kwargs):
        # 实现聊天逻辑
        pass

    def get_tool_calls(self, response):
        # 提取工具调用
        pass

    def get_content(self, response):
        # 提取文本内容
        pass
```

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📝 示例代码

### 示例 1: 基础对话

```python
from simple_agent import Agent, OpenAIProvider

llm = OpenAIProvider(api_key="your-key")
agent = Agent(llm=llm)

response = agent.chat("请用Python写一个快速排序算法")
print(response)
```

### 示例 2: 使用计算器

```python
from simple_agent import Agent, OpenAIProvider
from simple_agent.tools import calculator

llm = OpenAIProvider(api_key="your-key")
agent = Agent(llm=llm, tools=[calculator])

response = agent.chat("计算 sin(pi/4) + cos(pi/4)")
print(response)
```

### 示例 3: 文件操作

```python
from simple_agent import Agent, OpenAIProvider
from simple_agent.tools import read_file, write_file

llm = OpenAIProvider(api_key="your-key")
agent = Agent(llm=llm, tools=[read_file, write_file])

response = agent.chat("""
    请帮我：
    1. 创建一个文件 test.txt，写入 "Hello, World!"
    2. 读取这个文件的内容
    3. 告诉我文件内容
""")
print(response)
```

## ❓ 常见问题

### Q: 如何获取 OpenAI API Key？

A: 访问 [OpenAI 官网](https://platform.openai.com/) 注册账号并创建 API Key。

### Q: 如何使用本地模型？

A: 安装 [Ollama](https://ollama.ai/)，启动服务后使用 `OllamaProvider`。

### Q: 工具执行出错怎么办？

A: 智能体会自动处理工具错误，并在响应中告知用户。

### Q: 如何扩展记忆系统？

A: 继承 `Memory` 类，重写存储和检索方法。

## 📊 性能考虑

- **短期记忆**: 默认保留最近 50 条消息，可通过 `max_short_term` 调整
- **最大迭代次数**: 默认 10 次，防止无限循环
- **文件大小限制**: 默认最大 10MB
- **网络超时**: 默认 10 秒

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🔗 相关资源

- [OpenAI API 文档](https://platform.openai.com/docs/)
- [Ollama 文档](https://ollama.ai/docs)
- [Python 官方文档](https://docs.python.org/)

## 💬 反馈

如有问题或建议，请通过以下方式联系：

- 提交 Issue: [GitHub Issues](https://github.com/your-username/simple-agent/issues)
- 发送邮件: your-email@example.com

---

<p align="center">
  如果这个项目对你有帮助，请给个 ⭐ Star 支持一下！
</p>
