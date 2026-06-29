"""
Skill（技能）系统模块

允许用户定义和注册自定义技能，每个技能可以有自己的：
- 系统提示词
- 工具集
- 工作流程
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from .tool import Tool, ToolRegistry


@dataclass
class SkillStep:
    """技能执行步骤"""
    name: str
    description: str
    prompt_template: str  # 可以使用 {input}、{context} 等变量
    tools: List[str] = field(default_factory=list)  # 此步骤需要的工具名


@dataclass
class Skill:
    """
    技能定义

    使用示例:
        skill = Skill(
            name="code_review",
            description="代码审查技能",
            system_prompt="你是一个专业的代码审查专家...",
            tools=[read_file, analyze_code],
            steps=[
                SkillStep("read", "读取代码", "请读取以下代码: {input}"),
                SkillStep("analyze", "分析代码", "请分析这段代码的质量"),
            ]
        )
    """
    name: str
    description: str
    system_prompt: str
    tools: List[Tool] = field(default_factory=list)
    steps: List[SkillStep] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """初始化后处理"""
        # 将 Tool 对象转换为 ToolRegistry
        self._tool_registry = ToolRegistry()
        for tool in self.tools:
            if isinstance(tool, Tool):
                self._tool_registry.register(tool)
            elif hasattr(tool, '_tool'):
                self._tool_registry.register(tool._tool)

    def get_tools(self) -> List[Tool]:
        """获取技能的所有工具"""
        return list(self._tool_registry.get_all().values())

    def get_tool_schemas(self) -> List[Dict]:
        """获取工具的 schema 列表"""
        return self._tool_registry.get_schemas()

    def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """执行工具"""
        return self._tool_registry.execute(tool_name, **kwargs)

    def get_system_prompt(self, user_input: str = "", context: str = "") -> str:
        """获取完整的系统提示词"""
        prompt = self.system_prompt

        # 添加步骤说明
        if self.steps:
            prompt += "\n\n执行步骤:\n"
            for i, step in enumerate(self.steps, 1):
                prompt += f"{i}. {step.name}: {step.description}\n"

        return prompt

    def get_step_prompt(self, step_name: str, user_input: str = "", context: str = "") -> str:
        """获取步骤的提示词"""
        for step in self.steps:
            if step.name == step_name:
                return step.prompt_template.format(
                    input=user_input,
                    context=context
                )
        return ""


class SkillRegistry:
    """技能注册表"""

    def __init__(self):
        self.skills: Dict[str, Skill] = {}

    def register(self, skill: Skill):
        """注册技能"""
        self.skills[skill.name] = skill

    def get(self, name: str) -> Optional[Skill]:
        """获取技能"""
        return self.skills.get(name)

    def get_all(self) -> Dict[str, Skill]:
        """获取所有技能"""
        return self.skills.copy()

    def list_skills(self) -> List[Dict[str, str]]:
        """列出所有技能"""
        return [
            {"name": skill.name, "description": skill.description}
            for skill in self.skills.values()
        ]


def skill(
    name: str,
    description: str = "",
    system_prompt: str = "",
    tools: Optional[List] = None,
    steps: Optional[List[SkillStep]] = None
):
    """
    技能装饰器

    使用示例:
        @skill(
            name="code_review",
            description="代码审查技能",
            system_prompt="你是一个代码审查专家..."
        )
        def review_code(code: str) -> dict:
            return {"review": "代码质量良好"}
    """
    def decorator(func: Callable) -> Skill:
        # 从函数获取默认值
        skill_name = name or func.__name__
        skill_desc = description or func.__doc__ or ""
        skill_prompt = system_prompt or f"你是一个专业的{skill_name}助手"

        # 创建技能对象
        skill_obj = Skill(
            name=skill_name,
            description=skill_desc,
            system_prompt=skill_prompt,
            tools=tools or [],
            steps=steps or []
        )

        # 附加工具元数据
        func._skill = skill_obj
        return func

    return decorator
