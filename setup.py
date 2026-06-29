"""
Simple Agent 安装配置
"""

from setuptools import setup, find_packages
from pathlib import Path

# 读取 README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# 手动指定包，因为项目根目录就是 simple_agent 包
packages = ['simple_agent'] + ['simple_agent.' + pkg for pkg in find_packages(where='.')]

setup(
    name="simple-agent",
    version="0.1.0",
    author="WangKuo",
    author_email="your-email@example.com",
    description="一个轻量级的AI智能体框架",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/simple-agent",
    packages=packages,
    package_dir={'simple_agent': '.'},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        "openai>=1.0.0",
    ],
    extras_require={
        "ollama": ["httpx>=0.24.0"],
        "dev": [
            "pytest>=7.0.0",
            "black>=23.0.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "simple-agent=simple_agent.cli:main",
        ],
    },
    keywords="ai, agent, llm, openai, ollama, chatbot",
    license="MIT",
)
