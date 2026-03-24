"""
AI Provider 基类模块
定义AI服务提供者的抽象接口，所有具体的AI实现都应继承此类
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime


class BaseProvider(ABC):
    """
    AI服务提供者基类
    
    所有AI模型提供商（如DeepSeek、Ollama、LiteLLM等）都应继承此类，
    并实现其中的抽象方法。这样可以统一管理不同的AI服务，
    方便后续扩展和切换。
    
    Attributes:
        name: 提供者名称
        model: 使用的模型名称
        display_name: 显示名称（友好）
        enabled: 是否启用
    """
    
    def __init__(
        self,
        name: str,
        model: str,
        display_name: str = None,
        enabled: bool = True,
        api_key: str = None,
        api_base: str = None,
        timeout: int = 60
    ):
        """
        初始化AI提供者
        
        Args:
            name: 提供者标识名
            model: 模型名称
            display_name: 显示给用户看的名称
            enabled: 是否启用
            api_key: API密钥
            api_base: API基础URL
            timeout: 请求超时时间（秒）
        """
        self.name = name
        self.model = model
        self.display_name = display_name or model
        self.enabled = enabled
        self.api_key = api_key
        self.api_base = api_base
        self.timeout = timeout
    
    @abstractmethod
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> Dict[str, Any]:
        """
        发送对话请求到AI模型
        
        这是核心方法，所有AI提供者必须实现此方法。
        输入消息列表，返回AI的响应。
        
        Args:
            messages: 消息列表，格式为 [{"role": "user/assistant/system", "content": "..."}]
            temperature: 温度参数，控制创造性（0-1，越低越保守）
            max_tokens: 最大生成token数
            **kwargs: 其他参数
            
        Returns:
            返回字典，包含:
            - content: AI生成的文本内容
            - usage: token使用量 {"prompt_tokens": int, "completion_tokens": int, "total_tokens": int}
            - model: 实际使用的模型名
            - finish_reason: 结束原因
        """
        pass
    
    @abstractmethod
    async def embeddings(
        self,
        texts: List[str],
        **kwargs
    ) -> List[List[float]]:
        """
        获取文本的向量嵌入
        
        用于知识库的语义搜索等功能。
        
        Args:
            texts: 文本列表
            **kwargs: 其他参数
            
        Returns:
            向量列表，每个元素是一个浮点数列表（向量）
        """
        pass
    
    def is_available(self) -> bool:
        """
        检查AI服务是否可用
        
        可以重写此方法来实现自定义的可用性检查逻辑，
        例如检查API余额、连接状态等。
        
        Returns:
            服务是否可用
        """
        return self.enabled


class ProviderManager:
    """
    AI提供者管理器
    
    统一管理所有的AI服务提供者，
    支持动态注册、获取、切换默认提供者等功能。
    
    使用示例:
        manager = ProviderManager()
        manager.register_provider("deepseek", DeepSeekProvider(...))
        provider = manager.get_provider("deepseek")
        response = await provider.chat(messages)
    """
    
    def __init__(self):
        """初始化管理器"""
        # 存储所有注册的提供者，格式: {name: provider_instance}
        self._providers: Dict[str, BaseProvider] = {}
        # 默认提供者名称
        self._default_provider: Optional[str] = None
    
    def register_provider(self, name: str, provider: BaseProvider) -> None:
        """
        注册一个AI提供者
        
        Args:
            name: 提供者名称（唯一标识）
            provider: 提供者实例
        """
        self._providers[name] = provider
        # 如果是第一个注册的，设为默认
        if self._default_provider is None:
            self._default_provider = name
    
    def get_provider(self, name: str = None) -> Optional[BaseProvider]:
        """
        获取指定的AI提供者
        
        Args:
            name: 提供者名称，如果为None则返回默认提供者
            
        Returns:
            AI提供者实例，如果不存在返回None
        """
        if name is None:
            name = self._default_provider
        return self._providers.get(name)
    
    def get_default_provider(self) -> Optional[BaseProvider]:
        """
        获取默认的AI提供者
        
        Returns:
            默认AI提供者实例
        """
        return self.get_provider(self._default_provider)
    
    def set_default_provider(self, name: str) -> bool:
        """
        设置默认的AI提供者
        
        Args:
            name: 提供者名称
            
        Returns:
            设置是否成功
        """
        if name in self._providers:
            self._default_provider = name
            return True
        return False
    
    def list_providers(self) -> List[Dict[str, Any]]:
        """
        列出所有已注册的提供者
        
        Returns:
            提供者信息列表
        """
        return [
            {
                "name": name,
                "model": provider.model,
                "display_name": provider.display_name,
                "enabled": provider.enabled,
                "available": provider.is_available(),
                "is_default": name == self._default_provider
            }
            for name, provider in self._providers.items()
        ]
    
    def unregister_provider(self, name: str) -> bool:
        """
        注销一个AI提供者
        
        Args:
            name: 提供者名称
            
        Returns:
            注销是否成功
        """
        if name in self._providers:
            del self._providers[name]
            # 如果注销的是默认提供者，重设默认
            if name == self._default_provider:
                self._default_provider = next(iter(self._providers), None)
            return True
        return False


# 全局AI提供者管理器实例
ai_provider_manager = ProviderManager()
