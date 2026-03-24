"""
通义千问（Qwen）AI 服务提供者实现

基于阿里云百炼平台的通义千问API实现
官网: https://bailian.console.aliyun.com/
"""

import httpx
from typing import List, Dict, Any
from .base import BaseProvider


class QwenProvider(BaseProvider):
    """
    通义千问 AI 服务提供者
    
    支持 Qwen-Turbo、Qwen-Plus、Qwen-Max 等模型
    需要在阿里云百炼平台申请API Key
    
    Attributes:
        api_key: 阿里云API密钥
        model: 使用的模型名，默认为 qwen-turbo
    """
    
    # 通义千问 API地址（百炼平台）
    API_BASE = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    def __init__(
        self,
        api_key: str,
        model: str = "qwen-turbo",
        display_name: str = "通义千问",
        timeout: int = 60
    ):
        """
        初始化通义千问提供者
        
        Args:
            api_key: 阿里云API密钥
            model: 模型名称
            display_name: 显示名称
            timeout: 请求超时时间
        """
        super().__init__(
            name="qwen",
            model=model,
            display_name=display_name,
            api_key=api_key,
            api_base=self.API_BASE,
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
        发送对话请求到通义千问API
        
        Args:
            messages: 消息列表
            temperature: 温度参数（0-1）
            max_tokens: 最大生成token数
            **kwargs: 其他参数
            
        Returns:
            返回字典，包含 content、usage、model、finish_reason
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if "top_p" in kwargs:
            payload["top_p"] = kwargs["top_p"]
        if "stop" in kwargs:
            payload["stop"] = kwargs["stop"]
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.api_base}/chat/completions",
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
        except httpx.HTTPStatusError as e:
            raise Exception(f"通义千问API错误: {e.response.status_code}")
        except Exception as e:
            raise Exception(f"通义千问API请求失败: {str(e)}")
    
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
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": "text-embedding-v3",
            "input": {"texts": texts}
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.api_base}/embeddings",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                return [item["embedding"] for item in data.get("data", [])]
        except Exception as e:
            raise Exception(f"通义千问Embedding API错误: {str(e)}")
