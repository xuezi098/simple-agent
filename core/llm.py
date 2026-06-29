"""
LLM (Large Language Model) 接口模块

提供统一的语言模型接口，支持多种后端（OpenAI、Ollama等）。
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
import json


class LLM(ABC):
    """语言模型抽象基类"""

    @abstractmethod
    def chat(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        与语言模型进行对话

        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            tools: 可选的工具定义列表
            **kwargs: 其他参数

        Returns:
            包含响应的字典
        """
        pass

    @abstractmethod
    def get_tool_calls(self, response: Dict[str, Any]) -> List[Dict]:
        """从响应中提取工具调用"""
        pass

    @abstractmethod
    def get_content(self, response: Dict[str, Any]) -> str:
        """从响应中提取文本内容"""
        pass


class OpenAIProvider(LLM):
    """OpenAI API 提供者"""

    def __init__(
        self,
        model: str = "gpt-3.5-turbo",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        try:
            import openai
            kwargs = {"api_key": api_key}
            if base_url:
                kwargs["base_url"] = base_url
            self.client = openai.OpenAI(**kwargs)
            self.model = model
        except ImportError:
            raise ImportError("请安装 openai: pip install openai")

    def chat(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """调用 OpenAI API"""
        params = {
            "model": self.model,
            "messages": messages,
            **kwargs
        }

        if tools:
            params["tools"] = tools

        response = self.client.chat.completions.create(**params)
        return response.model_dump()

    def get_tool_calls(self, response: Dict[str, Any]) -> List[Dict]:
        """提取工具调用"""
        message = response.get("choices", [{}])[0].get("message", {})
        tool_calls = message.get("tool_calls") or []

        return [
            {
                "id": tc["id"],
                "name": tc["function"]["name"],
                "arguments": json.loads(tc["function"]["arguments"])
            }
            for tc in tool_calls
        ]

    def get_content(self, response: Dict[str, Any]) -> str:
        """提取文本内容"""
        message = response.get("choices", [{}])[0].get("message", {})
        return message.get("content", "")


class DeepSeekProvider(LLM):
    """DeepSeek API 提供者

    使用示例:
        llm = DeepSeekProvider(api_key="your-deepseek-api-key")
        agent = Agent(llm=llm)
    """

    # DeepSeek API 基础 URL
    BASE_URL = "https://api.deepseek.com"

    # 可用模型列表
    MODELS = {
        "deepseek-chat": "DeepSeek-V3（通用对话）",
        "deepseek-reasoner": "DeepSeek-R1（推理模型）",
    }

    def __init__(
        self,
        model: str = "deepseek-chat",
        api_key: Optional[str] = None,
        **kwargs
    ):
        """
        初始化 DeepSeek 提供者

        Args:
            model: 模型名称，可选值：
                   - "deepseek-chat": DeepSeek-V3，适合通用对话
                   - "deepseek-reasoner": DeepSeek-R1，适合复杂推理
            api_key: DeepSeek API Key
            **kwargs: 其他传递给 OpenAI 客户端的参数
        """
        try:
            import openai
            self.client = openai.OpenAI(
                api_key=api_key,
                base_url=self.BASE_URL,
                **kwargs
            )
            self.model = model
        except ImportError:
            raise ImportError("请安装 openai: pip install openai")

    def chat(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """调用 DeepSeek API"""
        params = {
            "model": self.model,
            "messages": messages,
            **kwargs
        }

        if tools:
            params["tools"] = tools

        response = self.client.chat.completions.create(**params)
        return response.model_dump()

    def get_tool_calls(self, response: Dict[str, Any]) -> List[Dict]:
        """提取工具调用"""
        message = response.get("choices", [{}])[0].get("message", {})
        tool_calls = message.get("tool_calls") or []

        return [
            {
                "id": tc["id"],
                "name": tc["function"]["name"],
                "arguments": json.loads(tc["function"]["arguments"])
            }
            for tc in tool_calls
        ]

    def get_content(self, response: Dict[str, Any]) -> str:
        """提取文本内容"""
        message = response.get("choices", [{}])[0].get("message", {})
        return message.get("content", "")

    def get_usage(self, response: Dict[str, Any]) -> Dict[str, int]:
        """提取 token 使用信息"""
        usage = response.get("usage", {})
        return {
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
            "total_tokens": usage.get("total_tokens", 0)
        }

    @classmethod
    def list_models(cls) -> Dict[str, str]:
        """列出所有可用模型"""
        return cls.MODELS.copy()


class OllamaProvider(LLM):
    """Ollama 本地模型提供者"""

    def __init__(self, model: str = "llama2", base_url: str = "http://localhost:11434"):
        try:
            import httpx
            self.base_url = base_url
            self.model = model
            self.client = httpx.Client(base_url=base_url)
        except ImportError:
            raise ImportError("请安装 httpx: pip install httpx")

    def chat(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """调用 Ollama API"""
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }

        if tools:
            payload["tools"] = tools

        response = self.client.post("/api/chat", json=payload)
        return response.json()

    def get_tool_calls(self, response: Dict[str, Any]) -> List[Dict]:
        """提取工具调用"""
        message = response.get("message", {})
        tool_calls = message.get("tool_calls") or []

        return [
            {
                "id": f"call_{i}",
                "name": tc["function"]["name"],
                "arguments": tc["function"]["arguments"]
            }
            for i, tc in enumerate(tool_calls)
        ]

    def get_content(self, response: Dict[str, Any]) -> str:
        """提取文本内容"""
        message = response.get("message", {})
        return message.get("content", "")
