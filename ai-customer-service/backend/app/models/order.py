from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class OrderItem(BaseModel):
    """订单明细"""
    type: str  # product, service
    item_id: str
    name: str
    quantity: int = 1
    unit_price: float
    subtotal: float


class OrderModel(BaseModel):
    """订单模型"""
    order_no: str
    order_type: str  # product, service, mixed
    user_id: Optional[str] = None
    customer_name: Optional[str] = None
    contact_phone: Optional[str] = None
    address: str = ""
    items: List[OrderItem] = []
    total_amount: float = 0.0
    status: str = "pending"  # pending, confirmed, processing, completed, cancelled
    remark: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        collection_name = "orders"


class OrderCreate(BaseModel):
    """订单创建模型"""
    order_type: str
    customer_name: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = ""
    items: List[Dict[str, Any]] = []
    remark: Optional[str] = ""


class OrderUpdate(BaseModel):
    """订单更新模型"""
    status: Optional[str] = None
    customer_name: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None
    remark: Optional[str] = None


class OrderResponse(BaseModel):
    """订单响应模型"""
    id: str
    order_no: str
    order_type: str
    user_id: Optional[str]
    customer_name: Optional[str]
    contact_phone: Optional[str]
    address: str
    items: List[Dict[str, Any]]
    total_amount: float
    status: str
    remark: str
    created_at: datetime
    updated_at: datetime
