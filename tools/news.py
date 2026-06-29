"""
新闻获取工具

提供获取新闻内容的功能
"""

import urllib.request
import urllib.parse
import json
import re
import xml.etree.ElementTree as ET
from ..core.tool import tool


@tool(description="获取今日热点新闻，返回新闻标题和摘要")
def get_news(category: str = "热点", num_results: int = 5) -> dict:
    """
    获取今日热点新闻

    Args:
        category: 新闻类别，可选：热点、科技、财经、体育、娱乐、社会
        num_results: 返回新闻数量，默认5条

    Returns:
        新闻列表
    """
    try:
        # 使用 RSS 源获取新闻
        rss_urls = {
            "热点": "https://feedx.net/rss/solidot.xml",
            "科技": "https://feedx.net/rss/solidot.xml",
            "财经": "https://rsshub.app/cls/telegraph",
            "体育": "https://rsshub.app/toutiao/tia sports",
        }

        # 选择 RSS 源
        rss_url = rss_urls.get(category, rss_urls["热点"])

        # 尝试获取 RSS
        try:
            req = urllib.request.Request(rss_url, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            with urllib.request.urlopen(req, timeout=10) as response:
                xml_content = response.read().decode("utf-8", errors="ignore")

            # 解析 RSS
            news_list = parse_rss(xml_content, num_results)
            if news_list:
                return {
                    "success": True,
                    "category": category,
                    "count": len(news_list),
                    "news": news_list
                }
        except Exception as e:
            pass

        # 备用方案：从新闻网站获取标题
        news_list = fetch_news_from_sites(category, num_results)

        if news_list:
            return {
                "success": True,
                "category": category,
                "count": len(news_list),
                "news": news_list
            }

        # 最后备用：返回新闻网站链接
        return {
            "success": True,
            "category": category,
            "count": 3,
            "news": [
                {"title": "百度新闻", "summary": "查看百度新闻热点", "url": "https://news.baidu.com"},
                {"title": "新浪新闻", "summary": "查看新浪新闻热点", "url": "https://news.sina.com.cn"},
                {"title": "腾讯新闻", "summary": "查看腾讯新闻热点", "url": "https://news.qq.com"},
            ],
            "tip": "请点击链接查看新闻"
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def parse_rss(xml_content: str, num_results: int) -> list:
    """解析 RSS 内容"""
    try:
        root = ET.fromstring(xml_content)
        news_list = []

        # 尝试不同的 RSS 格式
        items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")

        for item in items[:num_results]:
            title = item.findtext("title") or item.findtext("{http://www.w3.org/2005/Atom}title") or ""
            link = item.findtext("link") or ""
            description = item.findtext("description") or item.findtext("{http://www.w3.org/2005/Atom}summary") or ""

            # 清理 HTML 标签
            clean_desc = re.sub(r'<[^>]+>', '', description).strip()[:200]

            if title:
                news_list.append({
                    "title": title.strip(),
                    "summary": clean_desc,
                    "url": link
                })

        return news_list
    except Exception:
        return []


def fetch_news_from_sites(category: str, num_results: int) -> list:
    """从新闻网站获取新闻"""
    news_list = []

    # 新闻网站列表
    sites = [
        {
            "name": "百度新闻",
            "url": "https://news.baidu.com",
            "pattern": r'<a[^>]*href="([^"]*)"[^>]*title="([^"]*)"'
        },
        {
            "name": "新浪新闻",
            "url": "https://news.sina.com.cn",
            "pattern": r'<a[^>]*href="([^"]*)"[^>]*title="([^"]*)"'
        },
        {
            "name": "搜狐新闻",
            "url": "https://news.sohu.com",
            "pattern": r'<a[^>]*href="([^"]*)"[^>]*title="([^"]*)"'
        },
    ]

    for site in sites:  # 尝试所有网站
        try:
            req = urllib.request.Request(site["url"], headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            with urllib.request.urlopen(req, timeout=5) as response:
                html = response.read().decode("utf-8", errors="ignore")

            # 提取新闻标题
            matches = re.findall(site["pattern"], html)
            for url, title in matches[:num_results]:
                clean_title = re.sub(r'<[^>]+>', '', title).strip()
                # 过滤掉太短或无效的标题
                if clean_title and len(clean_title) > 5 and not clean_title.startswith("http"):
                    if not url.startswith("http"):
                        url = site["url"] + url
                    news_list.append({
                        "title": clean_title,
                        "summary": f"来源: {site['name']}",
                        "url": url
                    })

            if len(news_list) >= num_results:
                break
        except Exception:
            continue

    return news_list[:num_results]


@tool(description="获取科技新闻")
def get_tech_news(num_results: int = 5) -> dict:
    """
    获取科技新闻

    Args:
        num_results: 返回新闻数量

    Returns:
        科技新闻列表
    """
    return get_news("科技", num_results)


@tool(description="获取财经新闻")
def get_finance_news(num_results: int = 5) -> dict:
    """
    获取财经新闻

    Args:
        num_results: 返回新闻数量

    Returns:
        财经新闻列表
    """
    return get_news("财经", num_results)


@tool(description="获取体育新闻")
def get_sports_news(num_results: int = 5) -> dict:
    """
    获取体育新闻

    Args:
        num_results: 返回新闻数量

    Returns:
        体育新闻列表
    """
    return get_news("体育", num_results)
