"""
Skill（技能）系统使用示例

展示如何创建和使用自定义技能
"""

from simple_agent import Agent, DeepSeekProvider, Skill, SkillStep
from simple_agent.core.tool import tool
from simple_agent.tools import calculator, read_file, write_file


# ============================================================
# 方式1：使用 Skill 类创建技能
# ============================================================

def create_code_review_skill() -> Skill:
    """创建代码审查技能"""

    @tool(description="分析代码复杂度")
    def analyze_complexity(code: str) -> dict:
        """分析代码复杂度"""
        lines = code.strip().split('\n')
        loc = len(lines)
        functions = sum(1 for line in lines if 'def ' in line)
        classes = sum(1 for line in lines if 'class ' in line)

        complexity = "简单"
        if loc > 100:
            complexity = "中等"
        if loc > 300:
            complexity = "复杂"

        return {
            "lines_of_code": loc,
            "functions": functions,
            "classes": classes,
            "complexity": complexity
        }

    @tool(description="生成代码改进建议")
    def suggest_improvements(code: str, analysis: str) -> dict:
        """生成代码改进建议"""
        suggestions = []

        if "def " in code:
            suggestions.append("考虑添加类型注解")
        if "class " in code:
            suggestions.append("考虑添加 docstring")
        if len(code.split('\n')) > 50:
            suggestions.append("考虑拆分为更小的函数")

        return {
            "suggestions": suggestions,
            "priority": "high" if len(suggestions) > 2 else "medium"
        }

    # 创建技能
    skill = Skill(
        name="code_review",
        description="专业的代码审查技能，可以分析代码质量并提供改进建议",
        system_prompt="""你是一个专业的代码审查专家。

你的职责是：
1. 分析代码的结构和质量
2. 识别潜在的问题和改进点
3. 提供具体、可操作的建议

请使用工具来辅助分析，并给出专业的审查意见。""",
        tools=[analyze_complexity, suggest_improvements, read_file],
        steps=[
            SkillStep("read", "读取代码", "请读取并分析以下代码: {input}"),
            SkillStep("analyze", "分析代码", "请分析代码的复杂度和质量"),
            SkillStep("suggest", "提供建议", "请提供具体的改进建议"),
        ]
    )

    return skill


def create_data_analysis_skill() -> Skill:
    """创建数据分析技能"""

    @tool(description="计算统计数据")
    def calculate_stats(data: str) -> dict:
        """计算数据的统计信息"""
        try:
            # 解析数据（假设是逗号分隔的数字）
            numbers = [float(x.strip()) for x in data.split(',') if x.strip()]

            if not numbers:
                return {"error": "没有有效的数据"}

            return {
                "count": len(numbers),
                "sum": sum(numbers),
                "mean": sum(numbers) / len(numbers),
                "min": min(numbers),
                "max": max(numbers),
                "range": max(numbers) - min(numbers)
            }
        except ValueError as e:
            return {"error": f"数据解析错误: {str(e)}"}

    skill = Skill(
        name="data_analysis",
        description="数据分析技能，可以计算数据的统计信息",
        system_prompt="""你是一个数据分析专家。

你可以帮助用户：
1. 分析数据集
2. 计算统计指标
3. 发现数据中的模式和趋势

请使用工具来计算具体的统计值。""",
        tools=[calculate_stats, calculator]
    )

    return skill


# ============================================================
# 方式2：使用装饰器创建技能
# ============================================================

from simple_agent import skill as skill_decorator


@skill_decorator(
    name="writing_assistant",
    description="写作助手技能",
    system_prompt="""你是一个专业的写作助手。

你可以帮助用户：
1. 改进文章结构
2. 优化语言表达
3. 检查语法错误
4. 提供写作建议""",
    tools=[read_file, write_file]
)
def writing_assistant():
    """写作助手技能"""
    pass


# ============================================================
# 主函数
# ============================================================

def main():
    """技能系统使用示例"""

    # 创建 LLM 提供者
    llm = DeepSeekProvider(
        model="deepseek-chat",
        api_key="your-deepseek-api-key"  # 替换为你的 API key
    )

    # 创建技能
    code_review_skill = create_code_review_skill()
    data_analysis_skill = create_data_analysis_skill()

    # 创建智能体（注册技能）
    agent = Agent(
        llm=llm,
        skills=[code_review_skill, data_analysis_skill],
        verbose=True
    )

    # 查看可用技能
    print("=== 可用技能 ===")
    for skill_info in agent.list_skills():
        print(f"- {skill_info['name']}: {skill_info['description']}")

    # 使用默认模式（不指定技能）
    print("\n=== 默认模式 ===")
    response = agent.chat("你好，请介绍一下你自己")
    print(f"响应: {response}\n")

    # 使用代码审查技能
    print("=== 使用代码审查技能 ===")
    sample_code = '''
def calculate fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
'''
    response = agent.run(
        f"请审查这段代码:\n{sample_code}",
        skill="code_review"
    )
    print(f"响应: {response}\n")

    # 使用数据分析技能
    print("=== 使用数据分析技能 ===")
    response = agent.run(
        "请分析这组数据: 10, 20, 30, 40, 50, 60, 70, 80, 90, 100",
        skill="data_analysis"
    )
    print(f"响应: {response}\n")

    # 查看统计信息
    print("=== 统计信息 ===")
    stats = agent.get_stats()
    print(f"工具数量: {stats['tools_count']}")
    print(f"技能数量: {stats['skills_count']}")
    print(f"技能列表: {stats['skills']}")


if __name__ == "__main__":
    main()
