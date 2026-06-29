"""
网页搜索工具

提供简单的网页搜索功能（需要网络连接）
"""

import urllib.request
import urllib.parse
import json
from ..core.tool import tool


@tool(description="搜索网络信息，返回搜索结果摘要")
def web_search(query: str, num_results: int = 3) -> dict:
    """
    搜索网络信息

    Args:
        query: 搜索关键词
        num_results: 返回结果数量，默认3个

    Returns:
        搜索结果
    """
    try:
        # 使用 DuckDuckGo Instant Answer API
        encoded_query = urllib.parse.quote(query)
        url = f"https://api.duckduckgo.com/?q={encoded_query}&format=json&no_html=1&skip_disambig=1"

        req = urllib.request.Request(url, headers={
            "User-Agent": "SimpleAgent/1.0"
        })

        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        results = []

        # 提取摘要
        if data.get("Abstract"):
            results.append({
                "title": data.get("Heading", "摘要"),
                "content": data["Abstract"],
                "url": data.get("AbstractURL", "")
            })

        # 提取相关话题
        for topic in data.get("RelatedTopics", [])[:num_results]:
            if isinstance(topic, dict) and "Text" in topic:
                results.append({
                    "title": topic.get("Text", "")[:50],
                    "content": topic.get("Text", ""),
                    "url": topic.get("FirstURL", "")
                })

        if not results:
            return {
                "success": True,
                "query": query,
                "results": [{"title": "无结果", "content": "未找到相关信息", "url": ""}]
            }

        return {
            "success": True,
            "query": query,
            "results": results[:num_results]
        }

    except Exception as e:
        return {
            "success": False,
            "query": query,
            "error": f"搜索失败: {str(e)}"
        }
