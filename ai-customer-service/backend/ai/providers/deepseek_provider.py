"""
DeepSeek AI 服务提供者实现

基于DeepSeek官方API的实现，支持DeepSeek系列模型
官网: https://platform.deepseek.com/
"""

import httpx
from typing import List, Dict, Any
from .base import BaseProvider


class DeepSeekProvider(BaseProvider):
    """
    DeepSeek AI 服务提供者
    
    支持 DeepSeek-chat 等模型，
    需要在 DeepSeek 平台申请 API Key
    
    Attributes:
        api_key: DeepSeek API密钥
        model: 使用的模型名，默认为 deepseek-chat
    """
    
    # DeepSeek API地址
    API_BASE = "https://api.deepseek.com"
    
    def __init__(
        self,
        api_key: str,
        model: str = "deepseek-chat",
        display_name: str = "DeepSeek Chat",
        timeout: int = 60
    ):
        """
        初始化DeepSeek提供者
        
        Args:
            api_key: DeepSeek API密钥
            model: 模型名称，默认使用 deepseek-chat
            display_name: 显示名称
            timeout: 请求超时时间
        """
        super().__init__(
            name="deepseek",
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
        发送对话请求到DeepSeek API
        
        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            temperature: 温度参数（0-1）
            max_tokens: 最大生成token数
            **kwargs: 其他参数
            
        Returns:
            返回字典，包含:
            - content: AI生成的文本
            - usage: token使用量
            - model: 实际使用的模型
            - finish_reason: 结束原因
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        # 构建请求体
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        # 添加可选参数
        if "top_p" in kwargs:
            payload["top_p"] = kwargs["top_p"]
        if "stream" in kwargs:
            payload["stream"] = kwargs["stream"]
            
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.api_base}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                # 解析响应
                choice = data.get("choices", [{}])[0]
                return {
                    "content": choice.get("message", {}).get("content", ""),
                    "usage": data.get("usage", {}),
                    "model": data.get("model", self.model),
                    "finish_reason": choice.get("finish_reason")
                }
        except httpx.HTTPStatusError as e:
            # HTTP错误（如401认证失败、429限流等）
            raise Exception(f"DeepSeek API错误: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise Exception(f"DeepSeek API请求失败: {str(e)}")
    
    async def embeddings(
        self,
        texts: List[str],
        **kwargs
    ) -> List[List[float]]:
        """
        获取文本的向量嵌入
        
        使用DeepSeek的embedding模型获取文本向量
        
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
            "model": "deepseek-embed",
            "input": texts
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
            raise Exception(f"DeepSeek Embedding API错误: {str(e)}")
