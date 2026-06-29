"""
文件操作工具

提供安全的文件读写功能
"""

import os
from pathlib import Path
from ..core.tool import tool


# 允许访问的目录（安全限制）
ALLOWED_DIRECTORIES = [
    os.path.expanduser("~"),
    "/tmp",
]


def _is_path_safe(file_path: str) -> bool:
    """检查路径是否安全"""
    try:
        abs_path = Path(file_path).resolve()
        for allowed in ALLOWED_DIRECTORIES:
            if str(abs_path).startswith(str(Path(allowed).resolve())):
                return True
        return False
    except Exception:
        return False


@tool(description="读取文件内容")
def read_file(file_path: str) -> dict:
    """
    读取文件内容

    Args:
        file_path: 文件路径

    Returns:
        文件内容
    """
    try:
        if not _is_path_safe(file_path):
            return {"success": False, "error": "不允许访问该路径"}

        path = Path(file_path)

        if not path.exists():
            return {"success": False, "error": f"文件不存在: {file_path}"}

        if not path.is_file():
            return {"success": False, "error": f"不是文件: {file_path}"}

        # 检查文件大小
        size_mb = path.stat().st_size / (1024 * 1024)
        if size_mb > 10:
            return {"success": False, "error": f"文件太大 ({size_mb:.1f}MB)，最大支持10MB"}

        # 尝试读取文本文件
        try:
            content = path.read_text(encoding="utf-8")
            return {
                "success": True,
                "file_path": str(path),
                "content": content,
                "size": len(content),
                "type": "text"
            }
        except UnicodeDecodeError:
            # 如果不是文本文件，返回文件信息
            return {
                "success": True,
                "file_path": str(path),
                "content": f"[二进制文件，大小: {size_mb:.2f}MB]",
                "size": path.stat().st_size,
                "type": "binary"
            }

    except Exception as e:
        return {"success": False, "error": str(e)}


@tool(description="写入内容到文件")
def write_file(file_path: str, content: str) -> dict:
    """
    写入内容到文件

    Args:
        file_path: 文件路径
        content: 要写入的内容

    Returns:
        写入结果
    """
    try:
        if not _is_path_safe(file_path):
            return {"success": False, "error": "不允许访问该路径"}

        path = Path(file_path)

        # 创建父目录
        path.parent.mkdir(parents=True, exist_ok=True)

        # 写入文件（支持文本和二进制）
        try:
            # 尝试作为文本写入
            path.write_text(content, encoding="utf-8")
            file_type = "text"
        except UnicodeDecodeError:
            # 如果失败，作为二进制写入
            path.write_bytes(content.encode("utf-8"))
            file_type = "binary"

        return {
            "success": True,
            "file_path": str(path),
            "size": len(content),
            "type": file_type
        }

    except Exception as e:
        return {"success": False, "error": str(e)}
