from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ConversationModel(BaseModel):
    """会话模型"""
    session_id: str
    user_id: Optional[str] = None
    topic: Optional[str] = None
    status: int = 1
    message_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        collection_name = "conversations"


class MessageModel(BaseModel):
    """消息模型"""
    conversation_id: str
    sender_type: str  # user, ai, system
    content_type: str = "text"  # text, image, voice, video, file
    content: str = ""
    media_url: Optional[str] = None
    metadata: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        collection_name = "messages"


class ConversationTopicModel(BaseModel):
    """历史话题模型"""
    user_id: str
    topic: str
    keywords: List[str] = []
    summary: Optional[str] = None
    message_count: int = 0
    messages: List[Dict[str, Any]] = []
    last_message_at: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        collection_name = "conversation_topics"


class SendMessageRequest(BaseModel):
    """发送消息请求"""
    session_id: Optional[str] = None
    content: str
    content_type: str = "text"
    media_url: Optional[str] = None


class SendMessageResponse(BaseModel):
    """发送消息响应"""
    session_id: str
    message_id: str
    reply: str
    reply_type: str = "text"
    reply_media: Optional[str] = None
    created_at: datetime
