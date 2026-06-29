# 🤝 贡献指南

感谢你对 Simple Agent 项目的关注！我们欢迎各种形式的贡献。

## 📋 贡献类型

### 1. 代码贡献
- 新增功能
- 修复 Bug
- 性能优化
- 代码重构

### 2. 文档贡献
- 改进文档
- 添加示例
- 翻译文档

### 3. 其他贡献
- 报告问题
- 提出建议
- 分享使用经验

## 🚀 快速开始

### 1. Fork 项目

在 GitHub 上 Fork 项目到你的账号。

### 2. 克隆到本地

```bash
git clone https://github.com/your-username/simple-agent.git
cd simple-agent
```

### 3. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 4. 安装开发依赖

```bash
pip install -e ".[dev]"
```

### 5. 创建特性分支

```bash
git checkout -b feature/your-feature-name
```

## 📝 开发规范

### 代码风格

- 使用 Black 格式化代码：
  ```bash
  black .
  ```

- 代码缩进：4 个空格
- 行长度：最多 100 字符
- 使用类型注解

### 提交信息

使用清晰的提交信息，格式如下：

```
<类型>: <简短描述>

<详细描述（可选）>

<关联的 Issue（可选）>
```

类型包括：
- `feat`: 新功能
- `fix`: 修复 Bug
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具相关

示例：
```
feat: 添加新的 LLM 提供者

添加了对 Anthropic Claude 的支持

Closes #123
```

### 测试

- 为新功能添加测试
- 确保所有测试通过：
  ```bash
  pytest tests/ -v
  ```

- 测试覆盖率目标：> 80%

### 文档

- 为新功能添加文档
- 更新 README.md（如需要）
- 添加示例代码

## 🎯 开发流程

### 1. 选择任务

- 查看 [Issues](https://github.com/your-username/simple-agent/issues)
- 或创建新的 Issue 描述你要做的改动

### 2. 开发

- 编写代码
- 添加测试
- 更新文档

### 3. 提交

```bash
git add .
git commit -m "feat: 添加新功能描述"
git push origin feature/your-feature-name
```

### 4. 创建 Pull Request

- 在 GitHub 上创建 Pull Request
- 填写详细的描述
- 关联相关的 Issue

### 5. 代码审查

- 等待维护者审查
- 根据反馈进行修改

## 🐛 报告问题

### Bug 报告

请包含以下信息：

1. **问题描述**：清晰简洁地描述问题
2. **复现步骤**：如何触发这个问题
3. **期望行为**：你期望会发生什么
4. **实际行为**：实际发生了什么
5. **环境信息**：
   - Python 版本
   - 操作系统
   - Simple Agent 版本
6. **错误信息**：完整的错误堆栈

### 功能建议

请包含以下信息：

1. **功能描述**：你想要什么功能
2. **使用场景**：为什么需要这个功能
3. **实现建议**：如果你有想法的话
4. **替代方案**：你考虑过的其他方案

## 📚 开发资源

### 项目结构

```
simple_agent/
├── core/           # 核心模块
├── memory/         # 记忆系统
├── tools/          # 工具系统
├── examples/       # 示例代码
└── tests/          # 测试代码
```

### 相关文档

- [README.md](README.md) - 项目介绍和使用指南
- [QUICKSTART.md](QUICKSTART.md) - 快速入门
- [API 文档](docs/api.md) - API 参考（待添加）

### 开发工具

- **代码格式化**: Black
- **类型检查**: mypy
- **测试框架**: pytest
- **代码覆盖率**: pytest-cov

## ❓ 常见问题

### Q: 如何运行测试？

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_basic.py -v

# 运行并显示覆盖率
pytest tests/ -v --cov=simple_agent
```

### Q: 如何格式化代码？

```bash
# 格式化所有代码
black .

# 检查代码风格
black --check .
```

### Q: 如何进行类型检查？

```bash
mypy simple_agent/
```

### Q: 如何添加新的工具？

1. 在 `simple_agent/tools/` 目录下创建新文件
2. 使用 `@tool` 装饰器定义工具
3. 在 `__init__.py` 中导出
4. 添加测试
5. 更新文档

示例：
```python
# simple_agent/tools/my_tool.py
from ..core.tool import tool

@tool(description="我的自定义工具")
def my_tool(param1: str, param2: int = 10) -> dict:
    """工具描述"""
    # 实现逻辑
    return {"result": "成功"}
```

## 📞 联系方式

- **GitHub Issues**: [项目 Issues 页面](https://github.com/your-username/simple-agent/issues)
- **邮件**: your-email@example.com

## 📜 行为准则

- 尊重所有参与者
- 接受建设性批评
- 专注于对社区最有利的事情
- 对其他社区成员表示同理心

## 🎉 感谢

感谢所有贡献者的支持！你的贡献让这个项目变得更好。
