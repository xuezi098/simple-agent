# Simple Agent Windows 安装说明

## 前提条件

1. **Python 3.10+**
   - 下载: https://www.python.org/downloads/
   - 安装时勾选 "Add Python to PATH"

2. **Conda (推荐)**
   - 下载: https://docs.conda.io/en/latest/miniconda.html
   - 或使用 Anaconda: https://www.anaconda.com/products/distribution

## 安装步骤

### 方式1: 使用 Conda (推荐)

```cmd
# 创建环境
conda create -n py310 python=3.10

# 激活环境
conda activate py310

# 安装依赖
pip install openai

# 进入项目目录
cd path\to\simple_agent

# 安装项目
pip install -e .
```

### 方式2: 使用 venv

```cmd
# 创建虚拟环境
python -m venv venv

# 激活环境
venv\Scripts\activate

# 安装依赖
pip install openai

# 进入项目目录
cd path\to\simple_agent

# 安装项目
pip install -e .
```

## 运行

### 方式1: 使用启动脚本 (推荐)

```cmd
# 双击 start.bat
# 或在命令行运行
start.bat
```

### 方式2: 直接运行

```cmd
python run_agent.py
```

## 设置 API Key

### 方式1: 环境变量 (推荐)

```cmd
# 临时设置
set DEEPSEEK_API_KEY=your-api-key

# 或永久设置 (系统属性 -> 环境变量)
```

### 方式2: 直接修改代码

编辑 `run_agent.py`，修改第 107 行:
```python
api_key = os.environ.get("DEEPSEEK_API_KEY") or "your-api-key-here"
```

## Windows 特定功能

### 系统命令支持

Windows 上支持的命令:
- `dir` - 列出文件
- `systeminfo` - 系统信息
- `ipconfig` - 网络配置
- `tasklist` - 进程列表
- `ping` - 网络测试

### 颜色支持

Windows 10+ 支持 ANSI 颜色代码，颜色会自动启用。

## 常见问题

### 1. 颜色不显示

如果颜色显示为乱码，请确保:
- 使用 Windows 10 或更高版本
- 使用支持 ANSI 的终端（如 Windows Terminal）

### 2. 命令不支持

某些 Linux 命令在 Windows 上不可用，会自动切换到 Windows 等效命令。

### 3. 编码问题

如果遇到编码错误，请设置环境变量:
```cmd
set PYTHONIOENCODING=utf-8
```

## 支持的系统

- Windows 10
- Windows 11
- Windows Server 2016+

## 注意事项

1. **网络访问**: 确保可以访问 `api.deepseek.com`
2. **防火墙**: 可能需要允许 Python 通过防火墙
3. **代理**: 如果使用代理，需要设置环境变量:
   ```cmd
   set http_proxy=http://your-proxy:port
   set https_proxy=http://your-proxy:port
   ```
