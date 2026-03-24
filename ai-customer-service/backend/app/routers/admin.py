from fastapi import APIRouter, Depends, HTTPException, Query, Header
from datetime import datetime
from typing import Optional, List
from bson import ObjectId
from ..core.database import get_database
from ..core.security import get_current_admin, decode_token

router = APIRouter(prefix="/admin", tags=["管理员"])


@router.post("/login")
async def admin_login(username: str, password: str, db=Depends(get_database)):
    """管理员登录"""
    from ..core.security import verify_password, create_access_token
    
    admin = await db.admins.find_one({"username": username})
    if not admin:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    if not verify_password(password, admin["password_hash"]):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    if admin.get("status", 1) != 1:
        raise HTTPException(status_code=403, detail="账号已被禁用")
    
    await db.admins.update_one(
        {"_id": admin["_id"]},
        {"$set": {"last_login_at": datetime.utcnow()}}
    )
    
    role = None
    if admin.get("role_id"):
        role = await db.roles.find_one({"_id": admin["role_id"]})
    
    permissions = role.get("permissions", []) if role else []
    
    access_token = create_access_token(
        data={
            "sub": str(admin["_id"]),
            "type": "admin",
            "username": admin["username"],
            "permissions": permissions
        }
    )
    
    return {
        "code": 200,
        "msg": "登录成功",
        "data": {
            "access_token": access_token,
            "token_type": "Bearer",
            "admin": {
                "id": str(admin["_id"]),
                "username": admin["username"],
                "real_name": admin.get("real_name"),
                "role": role.get("name") if role else "超级管理员",
                "permissions": permissions
            }
        }
    }


@router.get("/stats")
async def get_stats(db=Depends(get_database)):
    """获取统计数据"""
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    user_count = await db.users.count_documents({})
    conversation_count = await db.conversations.count_documents({})
    message_count = await db.messages.count_documents({})
    
    today_conversations = await db.conversations.count_documents({"created_at": {"$gte": today}})
    today_messages = await db.messages.count_documents({"created_at": {"$gte": today}})
    
    lead_count = await db.leads.count_documents({})
    new_leads = await db.leads.count_documents({"status": "new"})
    converted_leads = await db.leads.count_documents({"status": "converted"})
    
    order_count = await db.orders.count_documents({})
    pending_orders = await db.orders.count_documents({"status": "pending"})
    completed_orders = await db.orders.count_documents({"status": "completed"})
    
    ticket_count = await db.tickets.count_documents({})
    pending_tickets = await db.tickets.count_documents({"status": "pending"})
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "users": {
                "total": user_count
            },
            "conversations": {
                "total": conversation_count,
                "today": today_conversations
            },
            "messages": {
                "total": message_count,
                "today": today_messages
            },
            "leads": {
                "total": lead_count,
                "today": new_leads,
                "new": new_leads,
                "converted": converted_leads
            },
            "orders": {
                "total": order_count,
                "today": pending_orders,
                "pending": pending_orders,
                "completed": completed_orders
            },
            "tickets": {
                "total": ticket_count,
                "today": pending_tickets,
                "pending": pending_tickets
            }
        }
    }


@router.get("/admins")
async def get_admins(db=Depends(get_database)):
    """获取管理员列表"""
    admins = await db.admins.find({}).to_list(100)
    
    result = []
    for admin in admins:
        role = None
        if admin.get("role_id"):
            role = await db.roles.find_one({"_id": admin["role_id"]})
        
        result.append({
            "id": str(admin["_id"]),
            "username": admin["username"],
            "real_name": admin.get("real_name"),
            "phone": admin.get("phone"),
            "role": role.get("name") if role else "超级管理员",
            "role_id": str(admin["role_id"]) if admin.get("role_id") else None,
            "status": admin.get("status", 1),
            "created_at": admin.get("created_at"),
            "last_login_at": admin.get("last_login_at")
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": result
    }


@router.post("/admins")
async def create_admin(
    username: str,
    password: str,
    real_name: str = None,
    phone: str = None,
    role_id: str = None,
    db=Depends(get_database)
):
    """创建管理员"""
    from ..core.security import get_password_hash
    
    existing = await db.admins.find_one({"username": username})
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    role = None
    permissions = ["*"]
    if role_id:
        try:
            role = await db.roles.find_one({"_id": ObjectId(role_id)})
            if role:
                permissions = role.get("permissions", [])
        except:
            pass
    
    admin_doc = {
        "username": username,
        "password_hash": get_password_hash(password),
        "real_name": real_name,
        "phone": phone,
        "role_id": ObjectId(role_id) if role_id else None,
        "status": 1,
        "permissions": permissions,
        "created_at": datetime.utcnow()
    }
    
    result = await db.admins.insert_one(admin_doc)
    
    return {
        "code": 200,
        "msg": "创建成功",
        "data": {"id": str(result.inserted_id)}
    }


@router.get("/roles")
async def get_roles(db=Depends(get_database)):
    """获取角色列表"""
    roles = await db.roles.find({}).to_list(100)
    
    result = []
    for role in roles:
        result.append({
            "id": str(role["_id"]),
            "name": role["name"],
            "code": role["code"],
            "permissions": role.get("permissions", []),
            "description": role.get("description"),
            "created_at": role.get("created_at")
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": result
    }


@router.post("/roles")
async def create_role(
    name: str,
    code: str,
    permissions: list = [],
    description: str = None,
    db=Depends(get_database)
):
    """创建角色"""
    existing = await db.roles.find_one({"code": code})
    if existing:
        raise HTTPException(status_code=400, detail="角色代码已存在")
    
    role_doc = {
        "name": name,
        "code": code,
        "permissions": permissions,
        "description": description,
        "created_at": datetime.utcnow()
    }
    
    result = await db.roles.insert_one(role_doc)
    
    return {
        "code": 200,
        "msg": "创建成功",
        "data": {"id": str(result.inserted_id)}
    }


@router.put("/roles/{role_id}")
async def update_role(
    role_id: str,
    name: Optional[str] = None,
    permissions: Optional[List[str]] = None,
    description: Optional[str] = None,
    db=Depends(get_database)
):
    """更新角色"""
    update_data = {}
    
    if name is not None:
        update_data["name"] = name
    if permissions is not None:
        update_data["permissions"] = permissions
    if description is not None:
        update_data["description"] = description
    
    result = await db.roles.update_one(
        {"_id": ObjectId(role_id)},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "更新失败或无变化", "data": None}
    
    return {"code": 200, "msg": "更新成功", "data": None}


@router.delete("/roles/{role_id}")
async def delete_role(
    role_id: str,
    db=Depends(get_database)
):
    """删除角色"""
    role = await db.roles.find_one({"_id": ObjectId(role_id)})
    if not role:
        return {"code": 404, "msg": "角色不存在", "data": None}
    
    if role.get("code") == "super_admin":
        return {"code": 400, "msg": "不能删除超级管理员角色", "data": None}
    
    admin_count = await db.admins.count_documents({"role_id": ObjectId(role_id)})
    if admin_count > 0:
        return {"code": 400, "msg": f"该角色下有{admin_count}个管理员，请先修改", "data": None}
    
    await db.roles.delete_one({"_id": ObjectId(role_id)})
    
    return {"code": 200, "msg": "删除成功", "data": None}


@router.get("/roles/{role_id}")
async def get_role_detail(
    role_id: str,
    db=Depends(get_database)
):
    """获取角色详情"""
    role = await db.roles.find_one({"_id": ObjectId(role_id)})
    
    if not role:
        return {"code": 404, "msg": "角色不存在", "data": None}
    
    admin_count = await db.admins.count_documents({"role_id": ObjectId(role_id)})
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(role["_id"]),
            "name": role["name"],
            "code": role["code"],
            "permissions": role.get("permissions", []),
            "description": role.get("description"),
            "admin_count": admin_count,
            "created_at": role.get("created_at")
        }
    }


@router.post("/roles/init-defaults")
async def init_default_roles(db=Depends(get_database)):
    """初始化默认角色"""
    from ..core.permissions import DEFAULT_ROLES
    
    existing_count = await db.roles.count_documents({})
    if existing_count > 0:
        return {"code": 400, "msg": "角色已存在", "data": None}
    
    now = datetime.utcnow()
    inserted = 0
    
    for code, role_data in DEFAULT_ROLES.items():
        role_doc = {
            **role_data,
            "created_at": now
        }
        await db.roles.insert_one(role_doc)
        inserted += 1
    
    return {"code": 200, "msg": f"成功创建{inserted}个默认角色", "data": {"count": inserted}}


@router.get("/permissions")
async def get_permissions_config():
    """获取权限配置"""
    from ..core.permissions import PERMISSION_GROUPS, ALL_PERMISSIONS
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "groups": PERMISSION_GROUPS,
            "all": ALL_PERMISSIONS
        }
    }


@router.put("/admins/{admin_id}")
async def update_admin(
    admin_id: str,
    real_name: Optional[str] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    role_id: Optional[str] = None,
    status: Optional[int] = None,
    db=Depends(get_database)
):
    """更新管理员"""
    update_data = {}
    
    if real_name is not None:
        update_data["real_name"] = real_name
    if phone is not None:
        update_data["phone"] = phone
    if email is not None:
        update_data["email"] = email
    if status is not None:
        update_data["status"] = status
    if role_id is not None:
        update_data["role_id"] = ObjectId(role_id) if role_id else None
        
        if update_data["role_id"]:
            role = await db.roles.find_one({"_id": update_data["role_id"]})
            if role:
                update_data["permissions"] = role.get("permissions", [])
    
    result = await db.admins.update_one(
        {"_id": ObjectId(admin_id)},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "更新失败或无变化", "data": None}
    
    return {"code": 200, "msg": "更新成功", "data": None}


@router.put("/admins/{admin_id}/password")
async def reset_admin_password(
    admin_id: str,
    new_password: str,
    db=Depends(get_database)
):
    """重置管理员密码"""
    from ..core.security import get_password_hash
    
    result = await db.admins.update_one(
        {"_id": ObjectId(admin_id)},
        {"$set": {"password_hash": get_password_hash(new_password)}}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "密码重置失败", "data": None}
    
    return {"code": 200, "msg": "密码重置成功", "data": None}


@router.delete("/admins/{admin_id}")
async def delete_admin(
    admin_id: str,
    db=Depends(get_database)
):
    """删除管理员"""
    admin = await db.admins.find_one({"_id": ObjectId(admin_id)})
    if not admin:
        return {"code": 404, "msg": "管理员不存在", "data": None}
    
    if admin.get("username") == "admin":
        return {"code": 400, "msg": "不能删除超级管理员", "data": None}
    
    await db.admins.delete_one({"_id": ObjectId(admin_id)})
    
    return {"code": 200, "msg": "删除成功", "data": None}


@router.get("/admins/{admin_id}")
async def get_admin_detail(
    admin_id: str,
    db=Depends(get_database)
):
    """获取管理员详情"""
    admin = await db.admins.find_one({"_id": ObjectId(admin_id)})
    
    if not admin:
        return {"code": 404, "msg": "管理员不存在", "data": None}
    
    role = None
    if admin.get("role_id"):
        role = await db.roles.find_one({"_id": admin["role_id"]})
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(admin["_id"]),
            "username": admin["username"],
            "real_name": admin.get("real_name"),
            "phone": admin.get("phone"),
            "email": admin.get("email"),
            "role_id": str(admin["role_id"]) if admin.get("role_id") else None,
            "role_name": role.get("name") if role else "超级管理员",
            "permissions": admin.get("permissions", []),
            "status": admin.get("status", 1),
            "created_at": admin.get("created_at"),
            "last_login_at": admin.get("last_login_at")
        }
    }


@router.post("/admins/batch-assign-role")
async def batch_assign_role(
    admin_ids: List[str],
    role_id: str,
    db=Depends(get_database)
):
    """批量分配角色"""
    role = await db.roles.find_one({"_id": ObjectId(role_id)})
    if not role:
        return {"code": 400, "msg": "角色不存在", "data": None}
    
    object_ids = [ObjectId(aid) for aid in admin_ids]
    
    result = await db.admins.update_many(
        {"_id": {"$in": object_ids}},
        {"$set": {
            "role_id": ObjectId(role_id),
            "permissions": role.get("permissions", [])
        }}
    )
    
    return {
        "code": 200,
        "msg": f"成功分配{result.modified_count}个管理员",
        "data": {"count": result.modified_count}
    }


@router.get("/profile")
async def get_admin_profile(
    authorization: str = Header(None),
    db=Depends(get_database)
):
    """获取当前管理员资料"""
    if not authorization or not authorization.startswith("Bearer "):
        return {"code": 401, "msg": "未登录", "data": None}
    
    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)
    
    if not payload or payload.get("type") != "admin":
        return {"code": 401, "msg": "无效token", "data": None}
    
    admin_id = payload.get("sub")
    admin = await db.admins.find_one({"_id": ObjectId(admin_id)})
    
    if not admin:
        return {"code": 404, "msg": "管理员不存在", "data": None}
    
    role = None
    if admin.get("role_id"):
        role = await db.roles.find_one({"_id": admin["role_id"]})
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(admin["_id"]),
            "username": admin["username"],
            "real_name": admin.get("real_name"),
            "phone": admin.get("phone"),
            "email": admin.get("email"),
            "avatar": admin.get("avatar"),
            "role": role.get("name") if role else "超级管理员",
            "permissions": admin.get("permissions", []),
            "last_login_at": admin.get("last_login_at")
        }
    }


@router.put("/profile")
async def update_admin_profile(
    real_name: Optional[str] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    avatar: Optional[str] = None,
    authorization: str = Header(None),
    db=Depends(get_database)
):
    """更新当前管理员资料"""
    if not authorization or not authorization.startswith("Bearer "):
        return {"code": 401, "msg": "未登录", "data": None}
    
    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)
    
    if not payload or payload.get("type") != "admin":
        return {"code": 401, "msg": "无效token", "data": None}
    
    admin_id = payload.get("sub")
    
    update_data = {}
    if real_name is not None:
        update_data["real_name"] = real_name
    if phone is not None:
        update_data["phone"] = phone
    if email is not None:
        update_data["email"] = email
    if avatar is not None:
        update_data["avatar"] = avatar
    
    result = await db.admins.update_one(
        {"_id": ObjectId(admin_id)},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "更新失败", "data": None}
    
    return {"code": 200, "msg": "更新成功", "data": None}
