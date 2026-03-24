"""
AI管家模块

这是AI客服的核心调度模块，
负责协调意图识别、知识库搜索、回答生成等组件，
形成完整的AI客服响应流程。
"""

from typing import Dict, List, Any, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

from .intent import IntentClassifier, classify_intent
from .knowledge import KnowledgeSearcher, search_knowledge
from .response import ResponseGenerator, generate_response


class AIManager:
    """
    AI管家管理器
    
    协调整个AI客服的响应流程：
    1. 接收用户消息
    2. 意图识别
    3. 知识库检索
    4. 生成回答
    5. 记录日志
    
    Attributes:
        db: MongoDB数据库实例
        intent_classifier: 意图分类器
        knowledge_searcher: 知识库搜索器
        response_generator: 回答生成器
    """
    
    def __init__(self, db: AsyncIOMotorDatabase):
        """
        初始化AI管家
        
        Args:
            db: MongoDB数据库实例
        """
        self.db = db
        self.intent_classifier = IntentClassifier()
        self.knowledge_searcher = KnowledgeSearcher(db)
        self.response_generator = ResponseGenerator()
    
    async def process_message(
        self,
        message: str,
        session_id: str = None,
        user_id: str = None,
        conversation_history: List[Dict] = None
    ) -> Dict[str, Any]:
        """
        处理用户消息的完整流程
        
        这是AI管家的主入口方法，调用此方法即可获得AI回复
        
        Args:
            message: 用户输入的消息
            session_id: 会话ID
            user_id: 用户ID
            conversation_history: 历史对话记录
            
        Returns:
            返回字典包含:
            - reply: AI回复内容
            - reply_type: 回复类型
            - intent: 识别的意图
            - action: 建议的动作
            - data: 附加数据
        """
        # 1. 意图识别
        intent_result = self.intent_classifier.classify(
            message,
            context={"conversation_history": conversation_history}
        )
        
        # 提取实体信息
        entities = self.intent_classifier.extract_entities(message, intent_result.get("intent"))
        intent_result["entities"] = entities
        
        # 2. 知识库检索
        knowledge_items = []
        if intent_result.get("confidence", 0) > 0.3:
            knowledge_items = await self.knowledge_searcher.search(
                query=message,
                business_category=intent_result.get("business_category")
            )
        
        # 格式化知识库上下文
        knowledge_context = await self.knowledge_searcher.format_knowledge_for_context(
            knowledge_items
        )
        
        # 3. 生成回复
        response = self.response_generator.generate(
            message=message,
            intent_result=intent_result,
            knowledge_context=knowledge_context,
            conversation_history=conversation_history
        )
        
        # 4. 判断是否需要创建商机
        lead_info = None
        if intent_result.get("intent") in ["product_inquiry", "service_booking"]:
            if entities.get("products") or entities.get("budget"):
                lead_info = {
                    "intent_type": intent_result.get("intent"),
                    "demand": message,
                    "entities": entities,
                    "confidence": intent_result.get("confidence")
                }
        
        # 5. 记录AI日志
        await self._log_ai_interaction(
            session_id=session_id,
            user_id=user_id,
            message=message,
            intent_result=intent_result,
            response=response
        )
        
        # 6. 组装返回结果
        return {
            "reply": response.get("content", ""),
            "reply_type": response.get("reply_type", "text"),
            "intent": intent_result.get("intent"),
            "intent_name": intent_result.get("intent_name"),
            "confidence": intent_result.get("confidence"),
            "business_category": intent_result.get("business_category"),
            "action": response.get("action", "continue"),
            "knowledge_items": knowledge_items[:3] if knowledge_items else [],
            "lead_info": lead_info,
            "data": response.get("data", {})
        }
    
    async def _log_ai_interaction(
        self,
        session_id: str,
        user_id: str,
        message: str,
        intent_result: Dict,
        response: Dict
    ) -> None:
        """
        记录AI交互日志
        
        Args:
            session_id: 会话ID
            user_id: 用户ID
            message: 用户消息
            intent_result: 意图识别结果
            response: 生成的回复
        """
        from datetime import datetime
        
        log_entry = {
            "session_id": session_id,
            "user_id": user_id,
            "message": message,
            "intent": intent_result.get("intent"),
            "intent_name": intent_result.get("intent_name"),
            "confidence": intent_result.get("confidence"),
            "business_category": intent_result.get("business_category"),
            "response_type": response.get("reply_type"),
            "response_length": len(response.get("content", "")),
            "action": response.get("action"),
            "created_at": datetime.utcnow()
        }
        
        try:
            await self.db.ai_logs.insert_one(log_entry)
        except Exception:
            # 日志记录失败不影响主流程
            pass
    
    async def get_suggestions(
        self,
        message: str,
        intent: str = None
    ) -> List[str]:
        """
        获取建议回复选项
        
        根据当前对话上下文，生成可能的回复选项供用户选择
        
        Args:
            message: 用户当前消息
            intent: 当前意图
            
        Returns:
            建议回复列表
        """
        suggestions = []
        
        # 根据意图生成建议
        if intent == "product_inquiry":
            suggestions = [
                "查看更多产品",
                "有没有更便宜的",
                "可以上门安装吗"
            ]
        elif intent == "service_booking":
            suggestions = [
                "预约上门服务",
                "大概多少钱",
                "需要多长时间"
            ]
        elif intent == "troubleshooting":
            suggestions = [
                "我已经试过了不管用",
                "帮我预约维修",
                "还有其他方法吗"
            ]
        else:
            suggestions = [
                "我想咨询产品",
                "需要上门维修",
                "了解一下价格"
            ]
        
        return suggestions
    
    async def chat_with_ai(
        self,
        messages: List[Dict[str, str]],
        model: str = None
    ) -> Dict[str, Any]:
        """
        直接调用AI模型聊天（不经过管家流程）
        
        用于需要直接使用AI能力的场景
        
        Args:
            messages: 消息列表
            model: 指定的模型
            
        Returns:
            AI响应
        """
        from ..providers import ai_provider_manager
        
        provider = ai_provider_manager.get_provider(model)
        if not provider:
            provider = ai_provider_manager.get_default_provider()
        
        if not provider:
            return {
                "content": "AI服务暂不可用，请稍后再试",
                "error": "No AI provider available"
            }
        
        try:
            response = await provider.chat(messages)
            return {
                "content": response.get("content", ""),
                "model": response.get("model"),
                "usage": response.get("usage", {})
            }
        except Exception as e:
            return {
                "content": f"AI服务出错: {str(e)}",
                "error": str(e)
            }


async def process_user_message(
    db: AsyncIOMotorDatabase,
    message: str,
    session_id: str = None,
    user_id: str = None,
    conversation_history: List[Dict] = None
) -> Dict[str, Any]:
    """
    便捷函数：处理用户消息
    
    Args:
        db: MongoDB数据库
        message: 用户消息
        session_id: 会话ID
        user_id: 用户ID
        conversation_history: 对话历史
        
    Returns:
        AI响应
    """
    manager = AIManager(db)
    return await manager.process_message(
        message=message,
        session_id=session_id,
        user_id=user_id,
        conversation_history=conversation_history
    )
