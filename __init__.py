"""
Simple Agent - 轻量级AI智能体框架

一个简洁、易懂的AI智能体实现，支持工具调用、技能系统、记忆系统和多步骤推理。
"""

__version__ = "0.1.0"
__author__ = "WangKuo"

from .core.agent import Agent
from .core.llm import LLM, OpenAIProvider, DeepSeekProvider, OllamaProvider
from .core.tool import Tool, tool
from .core.skill import Skill, SkillRegistry, SkillStep, skill
from .memory.memory import Memory

__all__ = [
    "Agent",
    "LLM",
    "OpenAIProvider",
    "DeepSeekProvider",
    "OllamaProvider",
    "Tool",
    "tool",
    "Skill",
    "SkillRegistry",
    "skill",
    "Memory",
]
