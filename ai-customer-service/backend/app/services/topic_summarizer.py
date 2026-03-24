"""
话题摘要服务

使用规则生成对话话题的摘要和关键词
"""
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import re
from ..core.database import get_database


class TopicSummarizer:
    """话题摘要生成器"""
    
    def __init__(self):
        self.business_keywords = {
            "电脑": ["电脑", "笔记本", "台式机", "主机", "显示器", "键盘", "鼠标"],
            "打印": ["打印机", "硒鼓", "墨盒", "耗材", "打印"],
            "网络": ["网络", "WiFi", "路由器", "网线", "布线", "宽带"],
            "监控": ["监控", "摄像头", "安防", "录像"],
            "维修": ["维修", "坏了", "问题", "故障", "坏"],
            "购买": ["想买", "购买", "价格", "报价", "多少钱"],
            "办公": ["办公", "文具", "复印"],
            "音响": ["音响", "音箱", "音频", "话筒"],
            "软件": ["软件", "系统", "Windows", "Office"],
            "服务": ["服务", "上门", "安装", "维护"],
        }
    
    def _format_messages(self, messages: List[Dict[str, Any]]) -> str:
        """格式化消息为对话文本"""
        lines = []
        for msg in messages:
            role = "用户" if msg.get("sender_type") == "user" else "助手"
            content = msg.get("content", "")
            lines.append(f"{role}: {content}")
        return "\n".join(lines)
    
    def _extract_keywords(self, messages: List[Dict[str, Any]]) -> List[str]:
        """从消息中提取关键词"""
        keywords = set()
        all_content = " ".join([m.get("content", "") for m in messages])
        
        for category, words in self.business_keywords.items():
            for word in words:
                if word in all_content:
                    keywords.add(word)
        
        return list(keywords)[:10]
    
    def _generate_topic_name(self, messages: List[Dict[str, Any]]) -> str:
        """生成话题名称"""
        keywords = self._extract_keywords(messages)
        
        if keywords:
            return f"关于{keywords[0]}的咨询"
        
        user_msgs = [m for m in messages if m.get("sender_type") == "user"]
        if user_msgs:
            first_msg = user_msgs[0]["content"]
            if len(first_msg) > 20:
                return first_msg[:20] + "..."
            return first_msg
        
        return "新对话"
    
    def _generate_summary(self, messages: List[Dict[str, Any]]) -> str:
        """生成摘要"""
        if not messages:
            return "暂无对话内容"
        
        keywords = self._extract_keywords(messages)
        user_msgs = [m for m in messages if m.get("sender_type") == "user"]
        
        if not user_msgs:
            return "助手发起的新对话"
        
        last_msg = user_msgs[-1].get("content", "")
        if len(last_msg) > 100:
            last_msg = last_msg[:100] + "..."
        
        topic_words = "、".join(keywords[:3]) if keywords else "其他"
        return f"用户咨询{topic_words}相关问题: {last_msg}"
    
    async def generate_summary(
        self,
        messages: List[Dict[str, Any]],
        topic_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        生成话题摘要
        
        Args:
            messages: 消息列表
            topic_name: 当前话题名称
            
        Returns:
            包含summary和keywords的字典
        """
        if not messages:
            return {"summary": "暂无对话内容", "keywords": [], "topic": topic_name or "新对话"}
        
        summary = self._generate_summary(messages)
        keywords = self._extract_keywords(messages)
        topic = topic_name or self._generate_topic_name(messages)
        
        return {
            "summary": summary,
            "topic": topic,
            "keywords": keywords
        }
    
    async def update_topic_summary(self, topic_id: str) -> Optional[Dict[str, Any]]:
        """更新话题的摘要和关键词"""
        db = await get_database()
        
        try:
            from bson import ObjectId
            topic = await db.conversation_topics.find_one({"_id": ObjectId(topic_id)})
        except:
            topic = None
        
        if not topic:
            return None
        
        messages = topic.get("messages", [])
        result = await self.generate_summary(messages, topic.get("topic"))
        
        await db.conversation_topics.update_one(
            {"_id": topic["_id"]},
            {"$set": {
                "summary": result["summary"],
                "topic": result["topic"],
                "keywords": result["keywords"],
                "updated_at": datetime.now(timezone.utc)
            }}
        )
        
        return result


topic_summarizer = TopicSummarizer()
