from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ServiceModel(BaseModel):
    """服务模型"""
    code: str
    name: str
    category: str = ""
    description: str = ""
    price: float = 0.0
    unit: str = "次"
    estimated_time: str = ""
    includes: List[str] = []
    extra_fees: Dict[str, Any] = {}
    status: int = 1
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        collection_name = "services"


class ServiceCreate(BaseModel):
    """服务创建模型"""
    code: str
    name: str
    category: Optional[str] = ""
    description: Optional[str] = ""
    price: float = 0.0
    unit: str = "次"
    estimated_time: Optional[str] = ""
    includes: List[str] = []
    extra_fees: Dict[str, Any] = {}


class ServiceUpdate(BaseModel):
    """服务更新模型"""
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    unit: Optional[str] = None
    estimated_time: Optional[str] = None
    includes: Optional[List[str]] = None
    extra_fees: Optional[Dict[str, Any]] = None
    status: Optional[int] = None


class ServiceResponse(BaseModel):
    """服务响应模型"""
    id: str
    code: str
    name: str
    category: str
    description: str
    price: float
    unit: str
    estimated_time: str
    includes: List[str]
    extra_fees: Dict[str, Any]
    status: int
    created_at: datetime
    updated_at: datetime
