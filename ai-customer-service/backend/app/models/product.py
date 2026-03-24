from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ProductModel(BaseModel):
    """商品模型"""
    sku: str
    name: str
    category: str = ""
    brand: str = ""
    specs: str = ""
    price: float = 0.0
    unit: str = "个"
    stock: int = 0
    description: str = ""
    images: List[str] = []
    status: int = 1
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        collection_name = "products"


class ProductCreate(BaseModel):
    """商品创建模型"""
    sku: str
    name: str
    category: Optional[str] = ""
    brand: Optional[str] = ""
    specs: Optional[str] = ""
    price: float = 0.0
    unit: str = "个"
    stock: int = 0
    description: Optional[str] = ""
    images: List[str] = []


class ProductUpdate(BaseModel):
    """商品更新模型"""
    name: Optional[str] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    specs: Optional[str] = None
    price: Optional[float] = None
    unit: Optional[str] = None
    stock: Optional[int] = None
    description: Optional[str] = None
    images: Optional[List[str]] = None
    status: Optional[int] = None


class ProductResponse(BaseModel):
    """商品响应模型"""
    id: str
    sku: str
    name: str
    category: str
    brand: str
    specs: str
    price: float
    unit: str
    stock: int
    description: str
    images: List[str]
    status: int
    created_at: datetime
    updated_at: datetime
