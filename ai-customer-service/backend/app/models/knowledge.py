from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class KnowledgeModel(BaseModel):
    """知识库模型"""
    type: str  # faq, product, service, troubleshooting, business
    category: str = ""
    title: str
    content: str
    keywords: List[str] = []
    related_items: List[str] = []
    status: int = 1
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        collection_name = "knowledge"


class KnowledgeCreate(BaseModel):
    """知识创建模型"""
    type: str
    category: Optional[str] = ""
    title: str
    content: str
    keywords: List[str] = []
    related_items: List[str] = []


class KnowledgeUpdate(BaseModel):
    """知识更新模型"""
    type: Optional[str] = None
    category: Optional[str] = None
    title: Optional[str] = None
    content: Optional[str] = None
    keywords: Optional[List[str]] = None
    related_items: Optional[List[str]] = None
    status: Optional[int] = None


class KnowledgeResponse(BaseModel):
    """知识响应模型"""
    id: str
    type: str
    category: str
    title: str
    content: str
    keywords: List[str]
    related_items: List[str]
    status: int
    created_at: datetime
    updated_at: datetime


class KnowledgeSearchRequest(BaseModel):
    """知识搜索请求"""
    query: str
    type: Optional[str] = None
    category: Optional[str] = None
    limit: int = 5
