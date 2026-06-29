@echo off
REM Simple Agent Windows 启动脚本

REM 获取脚本所在目录
set SCRIPT_DIR=%~dp0

REM 设置 PYTHONPATH
set PYTHONPATH=%SCRIPT_DIR%;%PYTHONPATH%

REM 使用 conda 环境运行
conda run -n py310 python "%SCRIPT_DIR%run_agent.py" %*
