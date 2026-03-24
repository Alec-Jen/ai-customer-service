from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class RoleModel(BaseModel):
    """角色模型"""
    name: str
    code: str
    permissions: List[str] = []
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        collection_name = "roles"


class RoleCreate(BaseModel):
    """角色创建模型"""
    name: str
    code: str
    permissions: List[str] = []
    description: Optional[str] = None


class RoleResponse(BaseModel):
    """角色响应模型"""
    id: str
    name: str
    code: str
    permissions: List[str]
    description: Optional[str]
    created_at: datetime
