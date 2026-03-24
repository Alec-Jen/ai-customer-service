from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime
from bson import ObjectId
from ..core.database import get_database
from ..core.security import verify_password, get_password_hash, create_access_token
from ..models.user import UserCreate, UserLogin, UserResponse

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register")
async def register(user_data: UserCreate, db=Depends(get_database)):
    """用户注册"""
    existing = await db.users.find_one({"username": user_data.username})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    user_doc = {
        "username": user_data.username,
        "password_hash": get_password_hash(user_data.password),
        "nickname": user_data.nickname or user_data.username,
        "phone": user_data.phone,
        "status": 1,
        "message_count": 0,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.users.insert_one(user_doc)
    
    return {
        "code": 200,
        "msg": "注册成功",
        "data": {
            "id": str(result.inserted_id),
            "username": user_data.username
        }
    }


@router.post("/login")
async def login(login_data: UserLogin, db=Depends(get_database)):
    """用户登录"""
    user = await db.users.find_one({"username": login_data.username})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    if not verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    if user.get("status", 1) != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号已被禁用"
        )
    
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_login_at": datetime.utcnow()}}
    )
    
    access_token = create_access_token(
        data={"sub": str(user["_id"]), "type": "user", "username": user["username"]}
    )
    
    return {
        "code": 200,
        "msg": "登录成功",
        "data": {
            "access_token": access_token,
            "token_type": "Bearer",
            "user": {
                "id": str(user["_id"]),
                "username": user["username"],
                "nickname": user.get("nickname"),
                "message_count": user.get("message_count", 0)
            }
        }
    }


@router.get("/me")
async def get_current_user_info(db=Depends(get_database), current_user: dict = None):
    """获取当前用户信息（简单版本，不依赖认证）"""
    if current_user:
        return {
            "code": 200,
            "msg": "success",
            "data": {
                "id": str(current_user.get("_id", current_user.get("id", ""))),
                "username": current_user.get("username", ""),
                "nickname": current_user.get("nickname"),
                "message_count": current_user.get("message_count", 0)
            }
        }
    return {
        "code": 401,
        "msg": "Not authenticated",
        "data": None
    }
