from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class AdminModel(BaseModel):
    """管理员模型"""
    username: str
    password_hash: str
    role_id: Optional[str] = None
    station_id: Optional[str] = None
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    avatar: Optional[str] = None
    status: int = 1
    permissions: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login_at: Optional[datetime] = None
    
    class Config:
        collection_name = "admins"


class AdminCreate(BaseModel):
    """管理员创建模型"""
    username: str
    password: str
    role_id: Optional[str] = None
    real_name: Optional[str] = None
    phone: Optional[str] = None


class AdminLogin(BaseModel):
    """管理员登录模型"""
    username: str
    password: str


class AdminUpdate(BaseModel):
    """管理员更新模型"""
    password: Optional[str] = None
    role_id: Optional[str] = None
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    status: Optional[int] = None


class AdminResponse(BaseModel):
    """管理员响应模型"""
    id: str
    username: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    avatar: Optional[str] = None
    role_id: Optional[str] = None
    permissions: List[str] = []
    status: int
    created_at: datetime
    last_login_at: Optional[datetime] = None
