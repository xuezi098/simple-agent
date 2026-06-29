# 📐 代码架构图

## 🗂️ 项目整体结构

```
simple_agent/
│
├── 📄 __init__.py              # 包入口，导出所有公共 API
├── 📄 __main__.py              # 允许 python -m simple_agent 运行
├── 📄 cli.py                   # 命令行界面
│
├── 📁 core/                    # 🎯 核心模块（最重要）
│   ├── 📄 __init__.py
│   ├── 📄 agent.py             # Agent 主类，编排整个流程
│   ├── 📄 llm.py               # LLM 提供者（DeepSeek、OpenAI、Ollama）
│   ├── 📄 tool.py              # 工具系统
│   └── 📄 skill.py             # 技能系统
│
├── 📁 memory/                  # 🧠 记忆系统
│   ├── 📄 __init__.py
│   └── 📄 memory.py            # 短期记忆 + 长期记忆
│
├── 📁 tools/                   # 🔧 预置工具
│   ├── 📄 __init__.py
│   ├── 📄 calculator.py        # 计算器
│   ├── 📄 web_search.py        # 网络搜索
│   └── 📄 file_ops.py          # 文件操作
│
├── 📁 examples/                # 📚 使用示例
│   ├── 📄 basic_usage.py       # 基础使用
│   ├── 📄 deepseek_example.py  # DeepSeek 示例
│   ├── 📄 skill_example.py     # 技能系统示例
│   └── 📄 ...
│
├── 📁 tests/                   # 🧪 测试代码
│   └── 📄 test_basic.py
│
└── 📄 配置文件
    ├── 📄 pyproject.toml       # 项目配置
    ├── 📄 setup.py             # 安装配置
    ├── 📄 requirements.txt     # 依赖列表
    ├── 📄 README.md            # 项目文档
    ├── 📄 CLAUDE.md            # Claude Code 指引
    └── 📄 ...
```

## 🔄 核心架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                         用户输入                                 │
│                    "请帮我计算 1+1"                               │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                          Agent                                   │
│                    (core/agent.py)                               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  1. 接收用户输入                                          │   │
│  │  2. 选择技能（如果指定）                                  │   │
│  │  3. 构建消息上下文                                        │   │
│  │  4. 调用 LLM                                              │   │
│  │  5. 检查工具调用                                          │   │
│  │  6. 执行工具                                              │   │
│  │  7. 返回结果或继续循环                                   │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
          │                    │                    │
          ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   LLM 提供者     │  │   工具系统       │  │   技能系统       │
│  (core/llm.py)  │  │  (core/tool.py) │  │ (core/skill.py) │
│                 │  │                 │  │                 │
│  ┌───────────┐  │  │  ┌───────────┐  │  │  ┌───────────┐  │
│  │ DeepSeek  │  │  │  │ Calculator│  │  │  │ Skill     │  │
│  │ Provider  │  │  │  │ WebSearch │  │  │  │ Registry  │  │
│  ├───────────┤  │  │  │ FileOps   │  │  │  ├───────────┤  │
│  │ OpenAI    │  │  │  │ Custom... │  │  │  │ Skill     │  │
│  │ Provider  │  │  │  └───────────┘  │  │  │ Steps     │  │
│  ├───────────┤  │  │                 │  │  └───────────┘  │
│  │ Ollama    │  │  │  Auto-generates │  │                 │
│  │ Provider  │  │  │  JSON Schema    │  │  Contains       │
│  └───────────┘  │  │  from type hints│  │  tools + steps  │
│                 │  │                 │  │                 │
│  Returns:       │  │  Executes:      │  │  Provides:      │
│  - content      │  │  - @tool funcs  │  │  - system_prompt│
│  - tool_calls   │  │                 │  │  - workflow     │
└─────────────────┘  └─────────────────┘  └─────────────────┘
          │                    │                    │
          └────────────────────┼────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                        记忆系统                                  │
│                    (memory/memory.py)                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  短期记忆 (Short-term)        长期记忆 (Long-term)        │   │
│  │  - 对话历史                    - 持久化知识                │   │
│  │  - 滚动窗口（默认50条）       - JSON 文件存储            │   │
│  │  - 作为上下文发送给 LLM       - 作为系统消息前缀         │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## 📊 模块依赖关系

```
                    ┌─────────────────┐
                    │     Agent       │
                    │  (orchestrator) │
                    └────────┬────────┘
                             │
           ┌─────────────────┼─────────────────┐
           │                 │                 │
           ▼                 ▼                 ▼
    ┌─────────────┐   ┌─────────────┐   ┌─────────────┐
    │     LLM     │   │    Tool     │   │    Skill    │
    │  (abstract) │   │  Registry   │   │  Registry   │
    └──────┬──────┘   └──────┬──────┘   └──────┬──────┘
           │                 │                 │
     ┌─────┴─────┐     ┌─────┴─────┐     ┌─────┴─────┐
     │           │     │           │     │           │
     ▼           ▼     ▼           ▼     ▼           ▼
┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
│DeepSeek │ │ OpenAI  │ │Calculator│ │WebSearch│ │ Skill   │
│Provider │ │Provider │ │ (tool)  │ │ (tool)  │ │ (class) │
└─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘
```

## 🔄 数据流图

```
用户输入
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ 1. Agent.run() 接收输入                                      │
│    - 添加到短期记忆                                          │
│    - 选择技能（如果有）                                      │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. 构建消息上下文 (_build_messages)                          │
│    - 系统提示（全局 or 技能专属）                            │
│    - 长期记忆（作为系统消息前缀）                            │
│    - 短期记忆（对话历史）                                    │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. 获取工具 Schema (_get_all_tool_schemas)                   │
│    - 全局工具                                                │
│    - 技能工具（如果使用技能）                                │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. 调用 LLM (llm.chat)                                      │
│    - 发送消息 + 工具 Schema                                  │
│    - 返回响应                                                │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. 检查工具调用 (llm.get_tool_calls)                        │
│    ├─ 有工具调用 ──────────────────────────────────────────►│
│    │   - 执行工具                                            │
│    │   - 添加结果到消息                                      │
│    │   - 返回步骤 4 继续循环                                 │
│    │                                                        │
│    └─ 无工具调用 ──────────────────────────────────────────►│
│        - 返回最终响应                                        │
│        - 添加到短期记忆                                      │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
  最终响应
```

## 🎯 核心类说明

### Agent (core/agent.py)

```
Agent
├── 属性
│   ├── llm: LLM                    # 语言模型提供者
│   ├── system_prompt: str          # 系统提示词
│   ├── tool_registry: ToolRegistry # 工具注册表
│   ├── skill_registry: SkillRegistry # 技能注册表
│   ├── memory: Memory              # 记忆系统
│   └── max_iterations: int         # 最大循环次数
│
├── 方法
│   ├── run(user_input, skill)      # 主运行方法
│   ├── chat(user_input, skill)     # 简化对话接口
│   ├── register_skill(skill)       # 注册技能
│   ├── learn(fact)                 # 学习新知识
│   ├── reset()                     # 重置对话
│   └── get_stats()                 # 获取统计
```

### LLM (core/llm.py)

```
LLM (抽象基类)
├── chat(messages, tools)           # 调用模型
├── get_tool_calls(response)        # 提取工具调用
└── get_content(response)           # 提取文本内容

├── DeepSeekProvider                # DeepSeek API
│   ├── model: deepseek-chat/reasoner
│   └── base_url: https://api.deepseek.com
│
├── OpenAIProvider                  # OpenAI API
│   ├── model: gpt-3.5-turbo/gpt-4
│   └── 支持自定义 base_url
│
└── OllamaProvider                  # Ollama 本地模型
    ├── model: llama2/mistral
    └── base_url: http://localhost:11434
```

### Tool (core/tool.py)

```
Tool
├── name: str                       # 工具名称
├── func: Callable                  # 工具函数
├── description: str                # 工具描述
├── parameters: Dict                # 自动生成的参数 Schema
├── to_schema()                     # 转换为 JSON Schema
└── execute(**kwargs)               # 执行工具

ToolRegistry
├── tools: Dict[str, Tool]          # 工具字典
├── register(tool)                  # 注册工具
├── get(name)                       # 获取工具
├── get_schemas()                   # 获取所有 Schema
└── execute(name, **kwargs)         # 执行工具
```

### Skill (core/skill.py)

```
Skill
├── name: str                       # 技能名称
├── description: str                # 技能描述
├── system_prompt: str              # 专属系统提示
├── tools: List[Tool]               # 技能工具列表
├── steps: List[SkillStep]          # 工作流程步骤
├── get_system_prompt(input)        # 获取完整提示
├── get_step_prompt(step_name)      # 获取步骤提示
└── execute_tool(name, **kwargs)    # 执行工具

SkillStep
├── name: str                       # 步骤名称
├── description: str                # 步骤描述
├── prompt_template: str            # 提示模板（支持变量）
└── tools: List[str]                # 需要的工具名
```

### Memory (memory/memory.py)

```
Memory
├── short_term: List[MemoryItem]    # 短期记忆（对话历史）
├── long_term: List[MemoryItem]     # 长期记忆（持久化）
├── max_short_term: int             # 短期记忆最大长度
├── persist_path: Path              # 持久化路径
│
├── add_short_term(content, role)   # 添加短期记忆
├── add_long_term(content)          # 添加长期记忆
├── get_context()                   # 获取对话上下文
├── search(query)                   # 搜索记忆
├── clear_short_term()              # 清空短期记忆
├── _save()                         # 保存到文件
└── _load()                         # 从文件加载
```

## 🔧 工具系统详解

```
@tool 装饰器
    │
    ▼
┌─────────────────────────────────────────────────┐
│ 1. 解析函数签名                                  │
│    - inspect.signature(func)                    │
│    - get_type_hints(func)                       │
└─────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────┐
│ 2. 自动生成 JSON Schema                          │
│    {                                            │
│      "type": "object",                          │
│      "properties": {                            │
│        "param1": {"type": "string"},            │
│        "param2": {"type": "integer"}            │
│      },                                         │
│      "required": ["param1"]                     │
│    }                                            │
└─────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────┐
│ 3. 发送给 LLM                                    │
│    - 作为 tools 参数                             │
│    - LLM 根据 Schema 决定调用哪个工具            │
└─────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────┐
│ 4. 执行工具                                      │
│    - tool.execute(**kwargs)                     │
│    - 返回结果                                    │
└─────────────────────────────────────────────────┘
```

## 📚 学习路径建议

### 第一步：理解核心流程

1. 阅读 `core/agent.py` 的 `run()` 方法
2. 理解 Agent Loop（智能体循环）
3. 看懂消息是如何构建和发送的

### 第二步：理解工具系统

1. 阅读 `core/tool.py`
2. 理解 `@tool` 装饰器的工作原理
3. 看懂 JSON Schema 是如何自动生成的

### 第三步：理解 LLM 提供者

1. 阅读 `core/llm.py`
2. 理解抽象基类 `LLM` 的设计
3. 看懂不同提供者如何标准化响应

### 第四步：理解记忆系统

1. 阅读 `memory/memory.py`
2. 理解短期记忆和长期记忆的区别
3. 看懂上下文是如何构建的

### 第五步：理解技能系统

1. 阅读 `core/skill.py`
2. 理解 Skill 和 Tool 的区别
3. 看懂技能如何整合工具和提示词

### 第六步：动手实践

1. 运行 `examples/` 中的示例
2. 尝试创建自己的工具
3. 尝试创建自己的技能

## 🎨 设计模式

### 1. 提供者模式 (Provider Pattern)

```python
# 所有 LLM 提供者实现相同的接口
class LLM(ABC):
    @abstractmethod
    def chat(self, messages, tools) -> Dict: ...
    @abstractmethod
    def get_tool_calls(self, response) -> List: ...
    @abstractmethod
    def get_content(self, response) -> str: ...

# 具体实现
class DeepSeekProvider(LLM): ...
class OpenAIProvider(LLM): ...
class OllamaProvider(LLM): ...
```

### 2. 注册表模式 (Registry Pattern)

```python
# 工具注册表
class ToolRegistry:
    def register(self, tool): ...
    def get(self, name): ...
    def execute(self, name, **kwargs): ...

# 技能注册表
class SkillRegistry:
    def register(self, skill): ...
    def get(self, name): ...
```

### 3. 装饰器模式 (Decorator Pattern)

```python
# 使用装饰器定义工具
@tool(description="计算两数之和")
def add(a: int, b: int) -> int:
    return a + b

# 使用装饰器定义技能
@skill(name="my_skill", description="...")
def my_skill():
    pass
```

### 4. 模板方法模式 (Template Method)

```python
# Agent.run() 定义了算法骨架
def run(self, user_input, skill=None):
    self._add_to_memory(user_input)      # 步骤1
    messages = self._build_messages()     # 步骤2
    tools = self._get_all_tool_schemas()  # 步骤3
    
    for iteration in range(self.max_iterations):
        response = self.llm.chat(messages, tools)  # 步骤4
        tool_calls = self.llm.get_tool_calls(response)  # 步骤5
        
        if not tool_calls:
            return self.llm.get_content(response)  # 步骤6
        
        self._execute_tools(tool_calls)  # 步骤7
```

---

这个架构图可以帮助你快速理解整个项目的结构和工作原理！🚀
