"""
记忆系统模块

提供短期记忆和长期记忆管理功能。
"""

from typing import List, Dict, Optional
from datetime import datetime
import json
from pathlib import Path


class MemoryItem:
    """记忆项"""

    def __init__(self, content: str, role: str = "user", metadata: Optional[Dict] = None):
        self.content = content
        self.role = role
        self.timestamp = datetime.now()
        self.metadata = metadata or {}

    def to_dict(self) -> Dict:
        return {
            "content": self.content,
            "role": self.role,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "MemoryItem":
        item = cls(
            content=data["content"],
            role=data.get("role", "user"),
            metadata=data.get("metadata", {})
        )
        item.timestamp = datetime.fromisoformat(data["timestamp"])
        return item


class Memory:
    """
    记忆系统

    支持短期记忆（对话历史）和长期记忆（持久化存储）
    """

    def __init__(self, max_short_term: int = 50, persist_path: Optional[str] = None):
        """
        初始化记忆系统

        Args:
            max_short_term: 短期记忆最大长度
            persist_path: 长期记忆持久化路径
        """
        self.short_term: List[MemoryItem] = []
        self.long_term: List[MemoryItem] = []
        self.max_short_term = max_short_term
        self.persist_path = Path(persist_path) if persist_path else None

        # 加载持久化记忆
        if self.persist_path and self.persist_path.exists():
            self._load()

    def add_short_term(self, content: str, role: str = "user", metadata: Optional[Dict] = None):
        """添加短期记忆"""
        item = MemoryItem(content, role, metadata)
        self.short_term.append(item)

        # 如果超过最大长度，移除最早的
        if len(self.short_term) > self.max_short_term:
            self.short_term = self.short_term[-self.max_short_term:]

    def add_long_term(self, content: str, metadata: Optional[Dict] = None):
        """添加长期记忆"""
        item = MemoryItem(content, "system", metadata)
        self.long_term.append(item)

        # 自动保存
        if self.persist_path:
            self._save()

    def get_context(self, include_long_term: bool = True) -> List[Dict]:
        """
        获取对话上下文

        Args:
            include_long_term: 是否包含长期记忆

        Returns:
            消息列表
        """
        messages = []

        # 长期记忆作为系统消息
        if include_long_term and self.long_term:
            long_term_content = "\n".join([item.content for item in self.long_term[-5:]])
            messages.append({
                "role": "system",
                "content": f"相关背景知识:\n{long_term_content}"
            })

        # 短期记忆
        for item in self.short_term:
            messages.append({
                "role": item.role,
                "content": item.content
            })

        return messages

    def search(self, query: str, limit: int = 5) -> List[MemoryItem]:
        """搜索记忆（简单的关键词匹配）"""
        results = []
        query_lower = query.lower()

        for item in self.short_term + self.long_term:
            if query_lower in item.content.lower():
                results.append(item)

        return results[:limit]

    def clear_short_term(self):
        """清空短期记忆"""
        self.short_term.clear()

    def _save(self):
        """保存到文件"""
        if not self.persist_path:
            return

        data = {
            "long_term": [item.to_dict() for item in self.long_term]
        }

        self.persist_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.persist_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _load(self):
        """从文件加载"""
        if not self.persist_path or not self.persist_path.exists():
            return

        with open(self.persist_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.long_term = [
            MemoryItem.from_dict(item_data)
            for item_data in data.get("long_term", [])
        ]

    def get_stats(self) -> Dict:
        """获取记忆统计信息"""
        return {
            "short_term_count": len(self.short_term),
            "long_term_count": len(self.long_term),
            "max_short_term": self.max_short_term,
            "persist_path": str(self.persist_path) if self.persist_path else None
        }
