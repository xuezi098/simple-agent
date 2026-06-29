"""
工具系统模块

提供工具定义和管理功能，支持函数装饰器方式定义工具。
"""

from typing import Callable, Dict, Any, Optional, get_type_hints
import inspect
import json
from functools import wraps


class Tool:
    """工具类，封装一个可调用的工具"""

    def __init__(
        self,
        name: str,
        func: Callable,
        description: str = "",
        parameters: Optional[Dict] = None
    ):
        self.name = name
        self.func = func
        self.description = description or func.__doc__ or ""
        self.parameters = parameters or self._generate_parameters()

    def _generate_parameters(self) -> Dict:
        """根据函数签名自动生成参数定义"""
        sig = inspect.signature(self.func)
        hints = get_type_hints(self.func)

        properties = {}
        required = []

        for param_name, param in sig.parameters.items():
            if param_name == "self":
                continue

            param_type = hints.get(param_name, str)
            param_type_name = param_type.__name__ if hasattr(param_type, '__name__') else str(param_type)

            properties[param_name] = {
                "type": self._python_type_to_json(param_type_name),
                "description": f"参数: {param_name}"
            }

            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        return {
            "type": "object",
            "properties": properties,
            "required": required
        }

    def _python_type_to_json(self, type_name: str) -> str:
        """将Python类型名转换为JSON Schema类型"""
        type_mapping = {
            "str": "string",
            "int": "integer",
            "float": "number",
            "bool": "boolean",
            "list": "array",
            "dict": "object",
        }
        return type_mapping.get(type_name, "string")

    def to_schema(self) -> Dict:
        """转换为工具定义 schema"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }

    def execute(self, **kwargs) -> Any:
        """执行工具"""
        return self.func(**kwargs)


def tool(name: Optional[str] = None, description: Optional[str] = None):
    """
    工具装饰器，将函数转换为 Tool 对象

    使用示例:
        @tool(description="计算两个数的和")
        def add(a: int, b: int) -> int:
            return a + b
    """
    def decorator(func: Callable) -> Tool:
        tool_name = name or func.__name__
        tool_desc = description or func.__doc__ or ""

        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        # 附加工具元数据
        wrapper._tool = Tool(tool_name, func, tool_desc)
        return wrapper

    return decorator


class ToolRegistry:
    """工具注册表，管理所有可用工具"""

    def __init__(self):
        self.tools: Dict[str, Tool] = {}

    def register(self, tool_obj: Tool):
        """注册一个工具"""
        self.tools[tool_obj.name] = tool_obj

    def register_function(self, func: Callable, name: Optional[str] = None):
        """将函数注册为工具"""
        tool_name = name or func.__name__
        tool_obj = Tool(tool_name, func)
        self.register(tool_obj)

    def get(self, name: str) -> Optional[Tool]:
        """获取工具"""
        return self.tools.get(name)

    def get_all(self) -> Dict[str, Tool]:
        """获取所有工具"""
        return self.tools.copy()

    def get_schemas(self) -> list:
        """获取所有工具的 schema 列表"""
        return [tool.to_schema() for tool in self.tools.values()]

    def execute(self, name: str, **kwargs) -> Any:
        """执行工具"""
        tool = self.get(name)
        if not tool:
            raise ValueError(f"工具 '{name}' 不存在")
        return tool.execute(**kwargs)
