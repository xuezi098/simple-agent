# 🚀 快速入门指南

本指南将帮助你在 5 分钟内开始使用 Simple Agent。

## 第一步：安装

```bash
# 克隆或进入项目目录
cd simple_agent

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装项目
pip install -e .
```

## 第二步：设置 API Key

选择以下任一方式：

### 方式1：环境变量（推荐）

```bash
# Linux/Mac
export OPENAI_API_KEY="your-api-key-here"

# Windows
set OPENAI_API_KEY=your-api-key-here
```

### 方式2：直接在代码中

```python
import os
os.environ["OPENAI_API_KEY"] = "your-api-key-here"
```

## 第三步：开始使用

### 最简单的示例

创建文件 `test_agent.py`：

```python
from simple_agent import Agent, OpenAIProvider

# 创建智能体
llm = OpenAIProvider(api_key="your-api-key")
agent = Agent(llm=llm)

# 开始对话
response = agent.chat("你好，请用Python写一个Hello World程序")
print(response)
```

运行：

```bash
python test_agent.py
```

### 使用工具

创建文件 `test_tools.py`：

```python
from simple_agent import Agent, OpenAIProvider
from simple_agent.tools import calculator

# 创建带工具的智能体
llm = OpenAIProvider(api_key="your-api-key")
agent = Agent(llm=llm, tools=[calculator])

# 使用计算器
response = agent.chat("请帮我计算 (100 + 50) * 2")
print(response)
```

### 使用本地模型（Ollama）

1. 安装 Ollama: https://ollama.ai/

2. 启动 Ollama：

```bash
ollama serve
```

3. 下载模型：

```bash
ollama pull llama2
```

4. 创建文件 `test_ollama.py`：

```python
from simple_agent import Agent, OllamaProvider
from simple_agent.tools import calculator

# 创建 Ollama 智能体
llm = OllamaProvider(model="llama2")
agent = Agent(llm=llm, tools=[calculator])

response = agent.chat("请帮我计算 2 的 10 次方")
print(response)
```

5. 运行：

```bash
python test_ollama.py
```

## 常用命令

### 命令行模式

```bash
# 单次对话
python -m simple_agent --chat "你好"

# 交互模式
python -m simple_agent --interactive

# 使用指定模型
python -m simple_agent --model gpt-4 --chat "你的问题"

# 启用工具
python -m simple_agent --tools calculator,web_search --chat "搜索Python"

# 详细输出
python -m simple_agent --verbose --chat "测试"
```

### 使用 CLI 工具

```bash
# 如果已安装
simple-agent --chat "你好"
simple-agent --interactive
```

## 下一步

1. 阅读 [README.md](README.md) 了解完整功能
2. 查看 `examples/` 目录中的示例代码
3. 尝试创建自己的自定义工具
4. 探索多步骤推理能力

## 常见问题

### Q: 如何获取 OpenAI API Key？

A: 访问 https://platform.openai.com/ 注册账号并创建 API Key。

### Q: 支持哪些模型？

A: 支持所有 OpenAI 兼容的模型，包括：
- GPT-3.5-turbo
- GPT-4
- GPT-4-turbo
- 以及任何 OpenAI API 兼容的模型

### Q: 如何使用其他 LLM 提供者？

A: 继承 `LLM` 类并实现相应方法即可。详见 README.md 中的 "添加新的 LLM 提供者" 部分。

### Q: 工具执行出错怎么办？

A: 智能体会自动处理工具错误，并在响应中告知用户。你也可以在代码中捕获异常。

## 获取帮助

- 查看 [README.md](README.md)
- 提交 Issue: [GitHub Issues](https://github.com/your-username/simple-agent/issues)
- 发送邮件: your-email@example.com

---

祝你使用愉快！🎉
