"""
AI模块初始化
"""

from .providers import (
    BaseProvider,
    ProviderManager,
    ai_provider_manager,
    DeepSeekProvider,
    QwenProvider,
    OllamaProvider,
    LiteLLMProvider
)
from .管家 import (
    AIManager,
    IntentClassifier,
    KnowledgeSearcher,
    ResponseGenerator,
    classify_intent,
    search_knowledge,
    generate_response,
    process_user_message
)

__all__ = [
    # Provider
    "BaseProvider",
    "ProviderManager",
    "ai_provider_manager",
    "DeepSeekProvider",
    "QwenProvider",
    "OllamaProvider",
    "LiteLLMProvider",
    # 管家
    "AIManager",
    "IntentClassifier",
    "KnowledgeSearcher",
    "ResponseGenerator",
    "classify_intent",
    "search_knowledge",
    "generate_response",
    "process_user_message"
]
