from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from ..config import settings
from .database import get_database

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """哈希密码"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """解码令牌"""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db = Depends(get_database)
):
    """获取当前登录用户"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload is None:
        raise credentials_exception
    
    user_id: str = payload.get("sub")
    user_type: str = payload.get("type", "user")
    
    if user_id is None:
        raise credentials_exception
    
    if user_type == "user":
        from ..models.user import UserModel
        user = await db.users.find_one({"_id": user_id})
        if user:
            user["id"] = str(user.pop("_id"))
            return UserModel(**user)
    elif user_type == "admin":
        from ..models.admin import AdminModel
        from bson import ObjectId
        try:
            admin = await db.admins.find_one({"_id": ObjectId(user_id)})
        except:
            admin = None
        if admin:
            admin["id"] = str(admin.pop("_id"))
            return AdminModel(**admin)
    
    raise credentials_exception


async def get_current_admin(
    current_user = Depends(get_current_user)
):
    """获取当前管理员用户"""
    from ..models.admin import AdminModel
    if not isinstance(current_user, AdminModel):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="管理员权限不足"
        )
    return current_user


def check_permission(user, required_permission: str) -> bool:
    """检查用户权限"""
    if not hasattr(user, 'permissions'):
        return False
    
    permissions = user.permissions or []
    
    # 超级管理员权限
    if "*" in permissions:
        return True
    
    return required_permission in permissions
