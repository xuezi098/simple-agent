"""
计算器工具

提供数学计算功能
"""

import math
from ..core.tool import tool


@tool(description="执行数学计算，支持基本运算和数学函数")
def calculator(expression: str) -> dict:
    """
    执行数学计算

    Args:
        expression: 数学表达式，如 "2 + 3 * 4" 或 "sqrt(16)"

    Returns:
        计算结果
    """
    try:
        # 安全的数学环境
        safe_dict = {
            "__builtins__": {},
            "abs": abs,
            "round": round,
            "min": min,
            "max": max,
            "sum": sum,
            "pow": pow,
            # math 模块函数
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "pi": math.pi,
            "e": math.e,
            "log": math.log,
            "log2": math.log2,
            "log10": math.log10,
            "ceil": math.ceil,
            "floor": math.floor,
        }

        result = eval(expression, safe_dict)
        return {"success": True, "result": result, "expression": expression}

    except Exception as e:
        return {"success": False, "error": str(e), "expression": expression}
