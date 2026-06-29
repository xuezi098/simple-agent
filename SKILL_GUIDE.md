# 🎯 Skill（技能）系统指南

本指南介绍如何创建和使用自定义技能。

## 📋 什么是 Skill？

**Skill（技能）** 是比 Tool（工具）更高级的能力模块：

| 特性 | Tool | Skill |
|------|------|-------|
| 粒度 | 单一原子操作 | 组合多个工具和提示 |
| 上下文 | 无状态 | 有专属系统提示 |
| 工作流 | 无 | 支持多步骤流程 |
| 适用场景 | 简单操作 | 复杂任务 |

**示例对比**：
- **Tool**: `calculator(expression)` - 计算数学表达式
- **Skill**: `code_review` - 读取代码 → 分析质量 → 提供建议

## 🚀 快速开始

### 方式1：使用 Skill 类

```python
from simple_agent import Agent, DeepSeekProvider, Skill, SkillStep
from simple_agent.core.tool import tool

# 1. 定义技能使用的工具
@tool(description="分析代码复杂度")
def analyze_complexity(code: str) -> dict:
    lines = code.strip().split('\n')
    return {
        "lines": len(lines),
        "complexity": "简单" if len(lines) < 50 else "复杂"
    }

# 2. 创建技能
my_skill = Skill(
    name="code_analysis",
    description="代码分析技能",
    system_prompt="你是一个代码分析专家...",
    tools=[analyze_complexity],
    steps=[
        SkillStep("analyze", "分析代码", "请分析以下代码: {input}"),
    ]
)

# 3. 注册到智能体
llm = DeepSeekProvider(api_key="your-key")
agent = Agent(llm=llm, skills=[my_skill])

# 4. 使用技能
response = agent.run("请分析这段代码", skill="code_analysis")
```

### 方式2：使用装饰器

```python
from simple_agent import skill, tool

@tool(description="计算统计数据")
def calculate_stats(data: str) -> dict:
    numbers = [float(x) for x in data.split(',')]
    return {"mean": sum(numbers) / len(numbers)}

@skill(
    name="data_analysis",
    description="数据分析技能",
    system_prompt="你是一个数据分析专家...",
    tools=[calculate_stats]
)
def data_analysis():
    pass

# 使用
agent = Agent(llm=llm, skills=[data_analysis._skill])
```

## 📝 创建技能详解

### Skill 类参数

```python
Skill(
    name: str,                    # 技能名称（唯一标识）
    description: str,             # 技能描述
    system_prompt: str,           # 专属系统提示词
    tools: List[Tool],            # 技能使用的工具列表
    steps: List[SkillStep],       # 可选的工作流程步骤
    metadata: Dict[str, Any]      # 可选的元数据
)
```

### SkillStep 类

定义技能的执行步骤：

```python
SkillStep(
    name: str,                    # 步骤名称
    description: str,             # 步骤描述
    prompt_template: str,         # 提示词模板（支持 {input}、{context} 变量）
    tools: List[str]              # 此步骤需要的工具名（可选）
)
```

### 完整示例：代码审查技能

```python
from simple_agent import Skill, SkillStep, tool

# 定义工具
@tool(description="分析代码质量")
def analyze_quality(code: str) -> dict:
    issues = []
    if "TODO" in code:
        issues.append("包含未完成的 TODO")
    if len(code.split('\n')) > 100:
        issues.append("代码过长，建议拆分")
    return {"issues": issues, "score": 100 - len(issues) * 10}

@tool(description="生成改进建议")
def suggest_improvements(code: str, analysis: str) -> dict:
    suggestions = []
    if "def " in code:
        suggestions.append("考虑添加类型注解")
    return {"suggestions": suggestions}

# 创建技能
code_review = Skill(
    name="code_review",
    description="专业的代码审查技能",
    system_prompt="""你是一个代码审查专家。

你的职责是：
1. 分析代码结构和质量
2. 识别潜在问题
3. 提供改进建议

请使用工具辅助分析。""",
    tools=[analyze_quality, suggest_improvements],
    steps=[
        SkillStep("analyze", "分析代码", "请分析以下代码的质量:\n{input}"),
        SkillStep("suggest", "提供建议", "基于分析结果，请提供改进建议"),
    ]
)

# 注册并使用
agent = Agent(llm=llm, skills=[code_review])
response = agent.run("请审查这段代码:\nprint('hello')", skill="code_review")
```

## 🔧 使用技能

### 基本用法

```python
# 使用 run 方法指定技能
response = agent.run("你的任务描述", skill="skill_name")

# 使用 chat 方法指定技能
response = agent.chat("你的任务描述", skill="skill_name")
```

### 不指定技能

```python
# 如果不指定技能，使用默认模式
response = agent.chat("你好")  # 不使用任何技能
```

### 查看可用技能

```python
# 列出所有技能
skills = agent.list_skills()
for skill in skills:
    print(f"- {skill['name']}: {skill['description']}")

# 获取特定技能
skill = agent.get_skill("code_review")
print(skill.system_prompt)
```

## 💡 最佳实践

### 1. 技能设计原则

- **单一职责**: 每个技能专注于一类任务
- **清晰提示**: 系统提示词要明确技能的能力和限制
- **工具匹配**: 选择合适的工具组合

### 2. 提示词编写

```python
# 好的提示词
system_prompt="""你是一个专业的代码审查专家。

你的能力：
1. 分析代码质量
2. 识别潜在问题
3. 提供改进建议

使用工具时：
- 先用 analyze_code 分析代码
- 再用 suggest_improvements 提供建议

请用中文回答。"""

# 不好的提示词
system_prompt="你是代码助手"  # 太简单，没有指导
```

### 3. 工具设计

```python
# 好的工具设计
@tool(description="分析代码复杂度，返回行数、函数数、复杂度评级")
def analyze_complexity(code: str) -> dict:
    """分析代码复杂度"""
    # 实现逻辑
    return {"lines": 100, "complexity": "中等"}

# 不好的工具设计
@tool(description="分析代码")
def analyze(code: str) -> dict:
    # 没有说明返回什么
    pass
```

## 🎨 预置技能示例

### 1. 代码审查技能

```python
code_review_skill = Skill(
    name="code_review",
    description="代码审查技能",
    system_prompt="你是代码审查专家...",
    tools=[analyze_code, read_file],
    steps=[
        SkillStep("read", "读取代码", "请读取代码: {input}"),
        SkillStep("analyze", "分析代码", "请分析代码质量"),
    ]
)
```

### 2. 数据分析技能

```python
data_analysis_skill = Skill(
    name="data_analysis",
    description="数据分析技能",
    system_prompt="你是数据分析专家...",
    tools=[calculate_stats, calculator],
    steps=[
        SkillStep("parse", "解析数据", "请解析数据: {input}"),
        SkillStep("analyze", "分析数据", "请计算统计指标"),
    ]
)
```

### 3. 写作助手技能

```python
writing_skill = Skill(
    name="writing_assistant",
    description="写作助手技能",
    system_prompt="你是写作助手...",
    tools=[read_file, write_file],
    steps=[
        SkillStep("read", "读取内容", "请读取: {input}"),
        SkillStep("improve", "改进内容", "请改进内容质量"),
    ]
)
```

## ❓ 常见问题

### Q: Skill 和 Tool 有什么区别？

A:
- **Tool**: 单一原子操作，如 `add(a, b)`
- **Skill**: 组合多个工具和提示，如 `code_review` 包含读取、分析、建议等多个步骤

### Q: 如何选择使用 Skill 还是 Tool？

A:
- 如果是简单的原子操作 → 使用 Tool
- 如果需要多个步骤、专属提示词、工作流 → 使用 Skill

### Q: 技能可以嵌套吗？

A: 当前版本不支持技能嵌套。如果需要复杂工作流，可以在一个技能中组合多个工具。

### Q: 如何调试技能？

A:
```python
agent = Agent(llm=llm, skills=[my_skill], verbose=True)
response = agent.run("测试任务", skill="my_skill")
# verbose=True 会打印详细的执行过程
```

### Q: 技能可以动态修改吗？

A: 可以。技能是普通对象，可以动态修改属性：
```python
skill = agent.get_skill("my_skill")
skill.system_prompt = "新的提示词"
```

## 📊 统计信息

查看技能使用情况：

```python
stats = agent.get_stats()
print(f"技能数量: {stats['skills_count']}")
print(f"技能列表: {stats['skills']}")
```

## 🔗 相关文档

- [README.md](README.md) - 项目完整文档
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - 快速参考卡片
- [examples/skill_example.py](examples/skill_example.py) - 完整示例代码

---

开始创建你的第一个技能吧！🚀
