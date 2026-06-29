"""
核心智能体模块

实现智能体的核心逻辑，包括推理、工具调用、技能系统和多步骤执行。
"""

from typing import Dict, List, Optional, Any, Callable, Union
import json
from .llm import LLM
from .tool import Tool, ToolRegistry
from .skill import Skill, SkillRegistry
from ..memory.memory import Memory


class Agent:
    """
    轻量级AI智能体

    支持:
    - 多步骤推理
    - 工具调用
    - 技能系统（Skill）
    - 记忆管理
    - 自定义系统提示
    - 停止/中断功能
    """

    def __init__(
        self,
        llm: LLM,
        system_prompt: Optional[str] = None,
        tools: Optional[List[Tool]] = None,
        skills: Optional[List[Skill]] = None,
        memory: Optional[Memory] = None,
        max_iterations: int = 10,
        verbose: bool = False
    ):
        """
        初始化智能体

        Args:
            llm: 语言模型实例
            system_prompt: 系统提示词
            tools: 工具列表
            skills: 技能列表
            memory: 记忆系统
            max_iterations: 最大迭代次数
            verbose: 是否打印详细信息
        """
        self.llm = llm
        self.system_prompt = system_prompt or self._default_system_prompt()
        self.stop_flag = False  # 停止标志
        self.tool_registry = ToolRegistry()
        self.skill_registry = SkillRegistry()
        self.memory = memory or Memory()
        self.max_iterations = max_iterations
        self.verbose = verbose
        self._current_skill: Optional[Skill] = None

        # 注册工具
        if tools:
            for t in tools:
                if isinstance(t, Tool):
                    self.tool_registry.register(t)
                elif hasattr(t, '_tool'):
                    self.tool_registry.register(t._tool)

        # 注册技能
        if skills:
            for s in skills:
                self.register_skill(s)

    def _default_system_prompt(self) -> str:
        """默认系统提示词"""
        return """你是一个有用的AI助手。你可以使用工具来完成任务。

重要规则：
1. **直接回答用户问题**：不要执行与用户问题无关的命令
2. **先理解再行动**：仔细分析用户的需求，只执行必要的工具调用
3. **避免重复操作**：不要重复执行已经成功或失败的命令
4. **简洁高效**：用最少的步骤完成任务
5. **使用简单命令格式**：不要使用复杂的 shell 语法（如 ||、2>/dev/null、-o /dev/null 等）

使用工具时，请按照以下格式：
- 仔细分析用户的需求
- 如果需要使用工具，调用相应的工具
- 根据工具返回的结果继续推理
- 给出最终答案

请用中文回答问题。"""

    def run(self, user_input: str, skill: Optional[str] = None, **kwargs) -> str:
        """
        运行智能体

        Args:
            user_input: 用户输入
            skill: 可选的技能名称，使用指定技能处理任务
            **kwargs: 额外参数

        Returns:
            最终响应
        """
        # 添加用户消息到记忆
        self.memory.add_short_term(user_input, "user")

        # 如果指定了技能，使用技能的工具和提示词
        if skill:
            skill_obj = self.skill_registry.get(skill)
            if not skill_obj:
                return f"错误: 技能 '{skill}' 不存在"
            self._current_skill = skill_obj
        else:
            self._current_skill = None

        # 获取对话上下文
        messages = self._build_messages(user_input)

        # 获取可用工具的 schema（合并全局工具和技能工具）
        tools_schema = self._get_all_tool_schemas()

        # 初始化 token 使用统计
        total_prompt_tokens = 0
        total_completion_tokens = 0
        total_tokens = 0

        # 多步骤推理循环
        for iteration in range(self.max_iterations):
            # 检查是否被停止
            if self.stop_flag:
                self.stop_flag = False
                if self.verbose:
                    print(f"\n\033[33m⚠️  操作已停止\033[0m")
                return "操作已停止，请输入新问题继续。"

            if self.verbose:
                # 黄色显示迭代信息
                print(f"\n\033[33m--- 迭代 {iteration + 1} ---\033[0m")

            # 调用 LLM（会等待 API 响应）
            response = self.llm.chat(messages, tools=tools_schema, **kwargs)

            # 检查是否在等待期间被停止 - 如果被停止，丢弃响应
            if self.stop_flag:
                self.stop_flag = False
                if self.verbose:
                    print(f"\n\033[33m⚠️  操作已停止（响应已丢弃）\033[0m")
                return "操作已停止，请输入新问题继续。"

            # 统计 token 使用
            usage = self.llm.get_usage(response)
            total_prompt_tokens += usage["prompt_tokens"]
            total_completion_tokens += usage["completion_tokens"]
            total_tokens += usage["total_tokens"]

            # 检查是否有工具调用
            tool_calls = self.llm.get_tool_calls(response)

            if not tool_calls:
                # 没有工具调用，返回最终响应
                content = self.llm.get_content(response)
                self.memory.add_short_term(content, "assistant")

                if self.verbose:
                    # 绿色显示最终响应
                    print(f"\n\033[32m{'='*50}")
                    print(f"  AI 响应")
                    print(f"{'='*50}")
                    print(f"{content}")
                    print(f"{'='*50}\033[0m")
                    # 显示 token 使用统计
                    print(f"\n\033[90m📊 Token 使用统计:")
                    print(f"   输入: {total_prompt_tokens} tokens")
                    print(f"   输出: {total_completion_tokens} tokens")
                    print(f"   总计: {total_tokens} tokens\033[0m")

                return content

            # 执行工具调用 - 保留原始的 tool_calls 格式
            original_tool_calls = response.get("choices", [{}])[0].get("message", {}).get("tool_calls", [])
            messages.append({
                "role": "assistant",
                "content": self.llm.get_content(response),
                "tool_calls": original_tool_calls
            })

            for tool_call in tool_calls:
                # 检查是否被停止
                if self.stop_flag:
                    self.stop_flag = False
                    if self.verbose:
                        print(f"\n\033[33m⚠️  操作已停止\033[0m")
                    return "操作已停止，请输入新问题继续。"

                tool_name = tool_call["name"]
                tool_args = tool_call["arguments"]
                tool_id = tool_call["id"]

                if self.verbose:
                    # 紫色显示工具调用
                    print(f"\033[35m调用工具: {tool_name}({tool_args})\033[0m")

                # 执行工具（优先使用技能的工具）
                try:
                    if self._current_skill and tool_name in self._current_skill._tool_registry.tools:
                        result = self._current_skill.execute_tool(tool_name, **tool_args)
                    else:
                        result = self.tool_registry.execute(tool_name, **tool_args)
                    result_str = json.dumps(result, ensure_ascii=False) if not isinstance(result, str) else result
                except Exception as e:
                    result_str = f"工具执行错误: {str(e)}"

                if self.verbose:
                    # 截断过长的结果
                    if len(result_str) > 200:
                        display_result = result_str[:200] + "..."
                    else:
                        display_result = result_str
                    # 淡蓝色显示工具结果
                    print(f"\033[94m工具结果: {display_result}\033[0m")

                # 添加工具结果到消息
                messages.append({
                    "role": "tool",
                    "type": "tool",
                    "tool_call_id": tool_id,
                    "content": result_str
                })

        # 达到最大迭代次数，尝试让 LLM 生成总结
        if self.verbose:
            print(f"\n\033[33m⚠️  达到最大迭代次数 ({self.max_iterations})，尝试生成总结...\033[0m")

        # 添加提示让 LLM 生成最终响应
        messages.append({
            "role": "user",
            "content": "请根据以上工具调用的结果，总结一下你完成了哪些工作。"
        })

        try:
            response = self.llm.chat(messages, tools=None)
            content = self.llm.get_content(response)
            self.memory.add_short_term(content, "assistant")

            if self.verbose:
                # 绿色显示最终响应
                print(f"\n\033[32m{'='*50}")
                print(f"  AI 响应（总结）")
                print(f"{'='*50}")
                print(f"{content}")
                print(f"{'='*50}\033[0m")

            return content
        except Exception as e:
            if self.verbose:
                print(f"\033[31m生成总结失败: {e}\033[0m")
            return "任务已执行完成，但无法生成总结。请检查工具调用的结果。"

    def stop(self):
        """停止当前操作"""
        self.stop_flag = True

    def _build_messages(self, user_input: str = "") -> List[Dict]:
        """构建消息列表"""
        # 如果使用技能，使用技能的系统提示词
        if self._current_skill:
            system_prompt = self._current_skill.get_system_prompt(user_input)
        else:
            system_prompt = self.system_prompt

        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(self.memory.get_context(include_long_term=False))
        return messages

    def _get_all_tool_schemas(self) -> Optional[List[Dict]]:
        """获取所有可用工具的 schema（合并全局工具和技能工具）"""
        all_schemas = []

        # 全局工具
        if self.tool_registry.tools:
            all_schemas.extend(self.tool_registry.get_schemas())

        # 技能工具
        if self._current_skill and self._current_skill.tools:
            all_schemas.extend(self._current_skill.get_tool_schemas())

        return all_schemas if all_schemas else None

    def register_skill(self, skill: Skill):
        """注册技能"""
        self.skill_registry.register(skill)
        # 同时注册技能的工具到全局工具注册表
        for tool in skill.tools:
            if isinstance(tool, Tool):
                if tool.name not in self.tool_registry.tools:
                    self.tool_registry.register(tool)
            elif hasattr(tool, '_tool'):
                if tool._tool.name not in self.tool_registry.tools:
                    self.tool_registry.register(tool._tool)

    def chat(self, user_input: str, skill: Optional[str] = None) -> str:
        """简化的对话接口"""
        return self.run(user_input, skill=skill)

    def learn(self, fact: str):
        """让智能体学习新知识（添加到长期记忆）"""
        self.memory.add_long_term(fact)

    def reset(self):
        """重置对话历史"""
        self.memory.clear_short_term()

    def get_stats(self) -> Dict:
        """获取智能体统计信息"""
        return {
            "tools_count": len(self.tool_registry.tools),
            "skills_count": len(self.skill_registry.skills),
            "skills": list(self.skill_registry.skills.keys()),
            "memory_stats": self.memory.get_stats(),
            "max_iterations": self.max_iterations,
            "system_prompt_length": len(self.system_prompt)
        }

    def list_skills(self) -> List[Dict[str, str]]:
        """列出所有可用技能"""
        return self.skill_registry.list_skills()

    def get_skill(self, name: str) -> Optional[Skill]:
        """获取技能"""
        return self.skill_registry.get(name)
