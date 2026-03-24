from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class TicketModel(BaseModel):
    """工单模型"""
    ticket_no: str
    ticket_type: str  # price_approval, transfer, system, external_quote, custom
    title: str
    description: str = ""
    priority: str = "medium"  # low, medium, high, urgent
    status: str = "pending"  # pending, processing, resolved, closed
    assigned_to: Optional[str] = None
    conversation_id: Optional[str] = None
    lead_id: Optional[str] = None
    created_by: Optional[str] = None
    handler_remark: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    
    class Config:
        collection_name = "tickets"


class TicketCreate(BaseModel):
    """工单创建模型"""
    ticket_type: str
    title: str
    description: Optional[str] = ""
    priority: str = "medium"
    assigned_to: Optional[str] = None
    conversation_id: Optional[str] = None
    lead_id: Optional[str] = None


class TicketUpdate(BaseModel):
    """工单更新模型"""
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[str] = None
    handler_remark: Optional[str] = None


class TicketResponse(BaseModel):
    """工单响应模型"""
    id: str
    ticket_no: str
    ticket_type: str
    title: str
    description: str
    priority: str
    status: str
    assigned_to: Optional[str]
    conversation_id: Optional[str]
    lead_id: Optional[str]
    created_by: Optional[str]
    handler_remark: str
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime]
