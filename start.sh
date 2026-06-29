#!/bin/bash
# Simple Agent 启动脚本

# 获取脚本的真实路径（解析符号链接）
SOURCE="${BASH_SOURCE[0]}"
while [ -h "$SOURCE" ]; do
  DIR="$(cd -P "$(dirname "$SOURCE")" && pwd)"
  SOURCE="$(readlink "$SOURCE")"
  [[ $SOURCE != /* ]] && SOURCE="$DIR/$SOURCE"
done
SCRIPT_DIR="$(cd -P "$(dirname "$SOURCE")" && pwd)"

# 使用 conda 环境的 Python
PYTHON_PATH="/home/wangkuo/anaconda3/envs/py310/bin/python"
exec "$PYTHON_PATH" "$SCRIPT_DIR/run_agent.py" "$@"
