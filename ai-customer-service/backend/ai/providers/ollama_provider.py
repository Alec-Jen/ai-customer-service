"""
Ollama 本地大模型服务提供者实现

Ollama是一个本地部署大模型的工具，支持 Llama、Qwen 等模型
官网: https://ollama.com/
"""

import httpx
from typing import List, Dict, Any
from .base import BaseProvider


class OllamaProvider(BaseProvider):
    """
    Ollama 本地大模型服务提供者
    
    通过Ollama本地部署的大模型进行推理，
    无需API Key，适合有本地GPU的用户
    
    Attributes:
        api_base: Ollama服务地址，默认为 http://localhost:11434
        model: 模型名称，如 llama3、qwen2.5 等
    """
    
    def __init__(
        self,
        model: str = "llama3",
        display_name: str = None,
        api_base: str = "http://localhost:11434",
        timeout: int = 120
    ):
        """
        初始化Ollama提供者
        
        Args:
            model: 模型名称
            display_name: 显示名称
            api_base: Ollama服务地址
            timeout: 请求超时时间（本地模型可能需要更长时间）
        """
        # 从模型名称提取显示名称
        if display_name is None:
            display_name = f"{model} (本地)"
            
        super().__init__(
            name="ollama",
            model=model,
            display_name=display_name,
            api_base=api_base,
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
        发送对话请求到Ollama本地模型
        
        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大生成token数
            **kwargs: 其他参数
            
        Returns:
            返回字典
        """
        # Ollama API格式与OpenAI兼容
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "options": {
                "num_predict": max_tokens
            },
            "stream": False
        }
        
        if "top_p" in kwargs:
            payload["options"]["top_p"] = kwargs["top_p"]
        if "repeat_penalty" in kwargs:
            payload["options"]["repeat_penalty"] = kwargs["repeat_penalty"]
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.api_base}/api/chat",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                return {
                    "content": data.get("message", {}).get("content", ""),
                    "usage": data.get("eval_count", {}),  # Ollama的使用量字段
                    "model": data.get("model", self.model),
                    "finish_reason": "stop" if data.get("done") else "length"
                }
        except httpx.ConnectError:
            raise Exception("无法连接到Ollama服务，请确保Ollama正在运行")
        except Exception as e:
            raise Exception(f"Ollama API请求失败: {str(e)}")
    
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
        embeddings = []
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                for text in texts:
                    response = await client.post(
                        f"{self.api_base}/api/embeddings",
                        json={
                            "model": self.model,
                            "prompt": text
                        }
                    )
                    response.raise_for_status()
                    data = response.json()
                    embeddings.append(data.get("embedding", []))
                    
            return embeddings
        except Exception as e:
            raise Exception(f"Ollama Embedding API错误: {str(e)}")
    
    def is_available(self) -> bool:
        """
        检查Ollama服务是否可用
        
        尝试连接Ollama的健康检查接口
        """
        try:
            import httpx
            with httpx.Client(timeout=5) as client:
                response = client.get(f"{self.api_base}/")
                return response.status_code == 200
        except:
            return False
