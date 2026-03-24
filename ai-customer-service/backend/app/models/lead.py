from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class LeadModel(BaseModel):
    """商机模型"""
    lead_no: str
    intent_type: str  # product_inquiry, service_booking, cooperation, other
    customer_name: Optional[str] = None
    contact_phone: Optional[str] = None
    demand: str = ""
    source: str = "web"  # web, wechat, phone, offline
    conversation_id: Optional[str] = None
    order_id: Optional[str] = None
    status: str = "new"  # new, contacted, qualified, converted, lost
    assigned_to: Optional[str] = None
    remark: str = ""
    estimated_amount: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        collection_name = "leads"


class LeadCreate(BaseModel):
    """商机创建模型"""
    intent_type: str
    customer_name: Optional[str] = None
    contact_phone: Optional[str] = None
    demand: Optional[str] = None
    source: str = "web"
    conversation_id: Optional[str] = None


class LeadUpdate(BaseModel):
    """商机更新模型"""
    status: Optional[str] = None
    customer_name: Optional[str] = None
    contact_phone: Optional[str] = None
    demand: Optional[str] = None
    assigned_to: Optional[str] = None
    remark: Optional[str] = None
    estimated_amount: Optional[float] = None


class LeadResponse(BaseModel):
    """商机响应模型"""
    id: str
    lead_no: str
    intent_type: str
    customer_name: Optional[str]
    contact_phone: Optional[str]
    demand: str
    source: str
    conversation_id: Optional[str]
    order_id: Optional[str]
    status: str
    assigned_to: Optional[str]
    remark: str
    estimated_amount: float
    created_at: datetime
    updated_at: datetime
