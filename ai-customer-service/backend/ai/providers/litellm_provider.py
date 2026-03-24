"""
LiteLLM 统一AI网关提供者

LiteLLM是一个统一的AI网关，可以同时对接多个AI服务提供商
官网: https://litellm.vercel.app/
"""

import httpx
from typing import List, Dict, Any
from .base import BaseProvider


class LiteLLMProvider(BaseProvider):
    """
    LiteLLM 统一AI网关提供者
    
    通过LiteLLM网关统一调用多个AI服务，
    支持的模型列表: https://litellm.vercel.app/docs/providers
    
    Attributes:
        api_base: LiteLLM服务地址
        api_key: API密钥（如果有）
        model: 模型名称，格式为 "provider/model"
    """
    
    def __init__(
        self,
        model: str = "deepseek/deepseek-chat",
        display_name: str = "LiteLLM (统一网关)",
        api_base: str = "http://localhost:4000",
        api_key: str = None,
        timeout: int = 60
    ):
        """
        初始化LiteLLM提供者
        
        Args:
            model: 模型名称，格式为 "provider/model"
            display_name: 显示名称
            api_base: LiteLLM服务地址
            api_key: API密钥
            timeout: 请求超时时间
        """
        super().__init__(
            name="litellm",
            model=model,
            display_name=display_name,
            api_base=api_base,
            api_key=api_key,
            timeout=timeout
        )
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> Dict[str, Any]:
        """
        发送对话请求到LiteLLM网关
        
        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大生成token数
            **kwargs: 其他参数
            
        Returns:
            返回字典
        """
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if "top_p" in kwargs:
            payload["top_p"] = kwargs["top_p"]
        if "response_format" in kwargs:
            payload["response_format"] = kwargs["response_format"]
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.api_base}/v1/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                choice = data.get("choices", [{}])[0]
                return {
                    "content": choice.get("message", {}).get("content", ""),
                    "usage": data.get("usage", {}),
                    "model": data.get("model", self.model),
                    "finish_reason": choice.get("finish_reason")
                }
        except httpx.ConnectError:
            raise Exception("无法连接到LiteLLM服务，请确保LiteLLM正在运行")
        except httpx.HTTPStatusError as e:
            raise Exception(f"LiteLLM API错误: {e.response.status_code}")
        except Exception as e:
            raise Exception(f"LiteLLM API请求失败: {str(e)}")
    
    async def embeddings(
        self,
        texts: List[str],
        **kwargs
    ) -> List[List[float]]:
        """
        获取文本的向量嵌入
        
        Args:
            texts: 文本列表
            **kwargs: 其他参数
            
        Returns:
            向量列表
        """
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        # LiteLLM支持批量embedding
        payload = {
            "model": self.model,
            "input": texts
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.api_base}/v1/embeddings",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                return [item["embedding"] for item in data.get("data", [])]
        except Exception as e:
            raise Exception(f"LiteLLM Embedding API错误: {str(e)}")
