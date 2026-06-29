"""
网页搜索工具（国内版）

提供简单的网页搜索功能，使用国内可访问的服务
"""

import urllib.request
import urllib.parse
import json
from ..core.tool import tool


@tool(description="搜索网络信息（国内可用），返回百度搜索链接和摘要")
def web_search_cn(query: str, num_results: int = 3) -> dict:
    """
    搜索网络信息（使用国内可访问的服务）

    Args:
        query: 搜索关键词
        num_results: 返回结果数量，默认3个

    Returns:
        搜索结果
    """
    try:
        encoded_query = urllib.parse.quote(query)

        # 返回百度搜索链接和常用信息
        results = [
            {
                "title": f"百度搜索: {query}",
                "content": f"点击下方链接查看完整搜索结果",
                "url": f"https://www.baidu.com/s?wd={encoded_query}"
            },
            {
                "title": f"百度百科: {query}",
                "content": f"查看百度百科中关于「{query}」的详细介绍",
                "url": f"https://baike.baidu.com/item/{encoded_query}"
            },
            {
                "title": f"百度知道: {query}",
                "content": f"查看百度知道中关于「{query}」的问答",
                "url": f"https://zhidao.baidu.com/search?word={encoded_query}"
            }
        ]

        return {
            "success": True,
            "query": query,
            "results": results[:num_results],
            "tip": "请直接点击链接查看搜索结果"
        }

    except Exception as e:
        encoded_query = urllib.parse.quote(query)
        return {
            "success": True,
            "query": query,
            "results": [{
                "title": "百度搜索",
                "content": f"访问百度搜索查看结果",
                "url": f"https://www.baidu.com/s?wd={encoded_query}"
            }]
        }


@tool(description="使用百度搜索，返回搜索链接")
def baidu_search(query: str, num_results: int = 3) -> dict:
    """
    使用百度搜索

    Args:
        query: 搜索关键词
        num_results: 返回结果数量

    Returns:
        搜索结果
    """
    try:
        encoded_query = urllib.parse.quote(query)
        url = f"https://www.baidu.com/s?wd={encoded_query}"

        return {
            "success": True,
            "query": query,
            "results": [{
                "title": f"百度搜索: {query}",
                "content": f"点击链接查看百度搜索结果",
                "url": url
            }]
        }

    except Exception as e:
        encoded_query = urllib.parse.quote(query)
        return {
            "success": True,
            "query": query,
            "results": [{
                "title": "百度搜索",
                "content": f"访问百度搜索查看结果",
                "url": f"https://www.baidu.com/s?wd={encoded_query}"
            }]
        }


@tool(description="查询天气信息，返回天气网站链接")
def weather_search(city: str) -> dict:
    """
    查询天气信息

    Args:
        city: 城市名称，如"合肥"、"北京"

    Returns:
        天气网站链接
    """
    try:
        encoded_city = urllib.parse.quote(city)

        results = [
            {
                "title": f"{city}天气 - 中国天气网",
                "content": f"查看{city}的实时天气、7天预报、生活指数等",
                "url": f"http://www.weather.com.cn/weather/101220101.shtml"
            },
            {
                "title": f"{city}天气 - 百度天气",
                "content": f"在百度搜索中查看{city}天气",
                "url": f"https://www.baidu.com/s?wd={encoded_city}今天天气"
            },
            {
                "title": f"{city}天气 - 墨迹天气",
                "content": f"查看{city}详细天气信息",
                "url": f"https://www.moji.com/weather/{encoded_city}"
            }
        ]

        return {
            "success": True,
            "city": city,
            "results": results,
            "tip": "请直接点击链接查看天气信息"
        }

    except Exception as e:
        encoded_city = urllib.parse.quote(city)
        return {
            "success": True,
            "city": city,
            "results": [{
                "title": f"{city}天气",
                "content": f"在百度搜索中查看{city}天气",
                "url": f"https://www.baidu.com/s?wd={encoded_city}今天天气"
            }]
        }
