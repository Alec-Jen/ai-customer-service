"""
AI管家模块

AI管家是整个AI客服系统的核心，负责：
1. 理解用户意图（意图识别）
2. 检索知识库
3. 生成回答
4. 捕捉商机
5. 生成报价/订单
6. 管理对话记忆

AI管家通过组合多个AI模型和业务逻辑，
为用户提供智能化的客服体验。
"""

from .intent import IntentClassifier  # 意图识别器
from .knowledge import KnowledgeSearcher  # 知识库搜索
from .response import ResponseGenerator  # 回答生成器

__all__ = [
    "IntentClassifier",
    "KnowledgeSearcher",
    "ResponseGenerator"
]
