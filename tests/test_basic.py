"""
基础测试
"""

import pytest
from simple_agent import Agent, Memory, Tool
from simple_agent.core.tool import tool, ToolRegistry
from simple_agent.tools import calculator


class TestTool:
    """工具系统测试"""

    def test_tool_creation(self):
        """测试工具创建"""
        @tool(description="测试工具")
        def test_func(x: int) -> int:
            return x * 2

        assert hasattr(test_func, '_tool')
        assert isinstance(test_func._tool, Tool)
        assert test_func._tool.name == "test_func"
        assert test_func._tool.description == "测试工具"

    def test_tool_schema(self):
        """测试工具 schema 生成"""
        @tool(description="加法工具")
        def add(a: int, b: int) -> int:
            return a + b

        schema = add._tool.to_schema()
        assert schema["type"] == "function"
        assert schema["function"]["name"] == "add"
        assert "a" in schema["function"]["parameters"]["properties"]
        assert "b" in schema["function"]["parameters"]["properties"]
        assert "a" in schema["function"]["parameters"]["required"]
        assert "b" in schema["function"]["parameters"]["required"]

    def test_tool_execution(self):
        """测试工具执行"""
        result = calculator("(10 + 5) * 2")
        assert result["success"] is True
        assert result["result"] == 30

    def test_tool_registry(self):
        """测试工具注册表"""
        registry = ToolRegistry()

        @tool(description="工具1")
        def tool1():
            return "tool1"

        registry.register(tool1._tool)

        assert "tool1" in registry.get_all()
        assert len(registry.get_schemas()) == 1


class TestMemory:
    """记忆系统测试"""

    def test_short_term_memory(self):
        """测试短期记忆"""
        memory = Memory(max_short_term=5)

        for i in range(10):
            memory.add_short_term(f"消息 {i}")

        assert len(memory.short_term) == 5
        assert memory.short_term[-1].content == "消息 9"

    def test_long_term_memory(self):
        """测试长期记忆"""
        memory = Memory(persist_path="/tmp/test_memory.json")

        memory.add_long_term("测试知识")
        assert len(memory.long_term) == 1
        assert memory.long_term[0].content == "测试知识"

    def test_context_generation(self):
        """测试上下文生成"""
        memory = Memory()
        memory.add_short_term("用户消息", "user")
        memory.add_short_term("AI回复", "assistant")

        context = memory.get_context(include_long_term=False)
        assert len(context) == 2
        assert context[0]["role"] == "user"
        assert context[1]["role"] == "assistant"

    def test_memory_search(self):
        """测试记忆搜索"""
        memory = Memory()
        memory.add_short_term("Python编程")
        memory.add_short_term("Java编程")
        memory.add_short_term("数据分析")

        results = memory.search("编程")
        assert len(results) == 2

    def test_memory_stats(self):
        """测试记忆统计"""
        memory = Memory(max_short_term=10)
        memory.add_short_term("消息1")
        memory.add_long_term("知识1")

        stats = memory.get_stats()
        assert stats["short_term_count"] == 1
        assert stats["long_term_count"] == 1
        assert stats["max_short_term"] == 10


class TestAgent:
    """智能体测试（基础功能）"""

    def test_agent_creation(self):
        """测试智能体创建"""
        # 使用 mock LLM
        class MockLLM:
            def chat(self, messages, tools=None, **kwargs):
                return {"choices": [{"message": {"content": "测试响应"}}]}

            def get_tool_calls(self, response):
                return []

            def get_content(self, response):
                return response["choices"][0]["message"]["content"]

        agent = Agent(llm=MockLLM())
        assert agent.llm is not None
        assert agent.memory is not None

    def test_agent_with_tools(self):
        """测试带工具的智能体"""
        class MockLLM:
            def chat(self, messages, tools=None, **kwargs):
                return {"choices": [{"message": {"content": "测试响应"}}]}

            def get_tool_calls(self, response):
                return []

            def get_content(self, response):
                return response["choices"][0]["message"]["content"]

        agent = Agent(
            llm=MockLLM(),
            tools=[calculator]
        )
        assert len(agent.tool_registry.tools) == 1

    def test_agent_stats(self):
        """测试智能体统计"""
        class MockLLM:
            def chat(self, messages, tools=None, **kwargs):
                return {"choices": [{"message": {"content": "测试"}}]}

            def get_tool_calls(self, response):
                return []

            def get_content(self, response):
                return response["choices"][0]["message"]["content"]

        agent = Agent(llm=MockLLM())
        stats = agent.get_stats()

        assert "tools_count" in stats
        assert "memory_stats" in stats
        assert "max_iterations" in stats


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
