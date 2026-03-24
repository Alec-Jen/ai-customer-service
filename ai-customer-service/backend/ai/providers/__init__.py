"""
AI Provider 模块

导出所有AI服务提供者实现

使用示例:
    from ai.providers import ai_provider_manager
    
    # 注册提供者
    from ai.providers import DeepSeekProvider, OllamaProvider
    ai_provider_manager.register_provider("deepseek", DeepSeekProvider(api_key="xxx"))
    ai_provider_manager.register_provider("ollama", OllamaProvider(model="llama3"))
    
    # 使用
    provider = ai_provider_manager.get_provider("deepseek")
    response = await provider.chat(messages)
"""

from .base import BaseProvider, ProviderManager, ai_provider_manager
from .deepseek_provider import DeepSeekProvider
from .qwen_provider import QwenProvider
from .ollama_provider import OllamaProvider
from .litellm_provider import LiteLLMProvider

__all__ = [
    "BaseProvider",
    "ProviderManager",
    "ai_provider_manager",
    "DeepSeekProvider",
    "QwenProvider",
    "OllamaProvider",
    "LiteLLMProvider"
]
