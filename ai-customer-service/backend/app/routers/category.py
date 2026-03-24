"""
分类路由

商品/服务分类管理
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime
from typing import Optional
from ..core.database import get_database
from ..core.security import get_current_admin

router = APIRouter(prefix="/categories", tags=["分类"])


@router.get("")
async def get_categories(
    type: str = Query(None, description="类型: product/service"),
    db=Depends(get_database)
):
    """获取分类列表"""
    query = {}
    if type:
        query["type"] = type
    
    categories = await db.categories.find(query).sort("sort", 1).to_list(100)
    
    result = []
    for cat in categories:
        result.append({
            "id": str(cat["_id"]),
            "name": cat.get("name"),
            "code": cat.get("code"),
            "type": cat.get("type"),
            "icon": cat.get("icon"),
            "sort": cat.get("sort", 0),
            "parent_id": cat.get("parent_id"),
            "description": cat.get("description", ""),
            "created_at": cat.get("created_at")
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": result
    }


@router.get("/tree")
async def get_category_tree(
    type: str = Query(None, description="类型: product/service"),
    db=Depends(get_database)
):
    """获取分类树形结构"""
    query = {}
    if type:
        query["type"] = type
    
    categories = await db.categories.find(query).sort("sort", 1).to_list(100)
    
    tree = []
    for cat in categories:
        if not cat.get("parent_id"):
            node = {
                "id": str(cat["_id"]),
                "name": cat.get("name"),
                "code": cat.get("code"),
                "type": cat.get("type"),
                "icon": cat.get("icon"),
                "sort": cat.get("sort", 0),
                "description": cat.get("description", ""),
                "children": []
            }
            
            for sub_cat in categories:
                if sub_cat.get("parent_id") == str(cat["_id"]):
                    node["children"].append({
                        "id": str(sub_cat["_id"]),
                        "name": sub_cat.get("name"),
                        "code": sub_cat.get("code"),
                        "type": sub_cat.get("type"),
                        "icon": sub_cat.get("icon"),
                        "sort": sub_cat.get("sort", 0),
                        "description": sub_cat.get("description", "")
                    })
            
            tree.append(node)
    
    return {
        "code": 200,
        "msg": "success",
        "data": tree
    }


@router.get("/{category_id}")
async def get_category(category_id: str, db=Depends(get_database)):
    """获取分类详情"""
    from bson import ObjectId
    try:
        category = await db.categories.find_one({"_id": ObjectId(category_id)})
    except:
        return {"code": 404, "msg": "分类不存在", "data": None}
    
    if not category:
        return {"code": 404, "msg": "分类不存在", "data": None}
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(category["_id"]),
            "name": category.get("name"),
            "code": category.get("code"),
            "type": category.get("type"),
            "icon": category.get("icon"),
            "sort": category.get("sort", 0),
            "parent_id": category.get("parent_id"),
            "description": category.get("description", ""),
            "created_at": category.get("created_at")
        }
    }


@router.post("")
async def create_category(
    name: str,
    code: str,
    type: str = "product",
    icon: str = "",
    sort: int = 0,
    parent_id: Optional[str] = None,
    description: str = "",
    db=Depends(get_database)
):
    """创建分类"""
    existing = await db.categories.find_one({"code": code})
    if existing:
        return {"code": 400, "msg": "分类编码已存在", "data": None}
    
    if parent_id:
        parent = await db.categories.find_one({"_id": parent_id})
        if not parent:
            return {"code": 400, "msg": "父分类不存在", "data": None}
    
    category_doc = {
        "name": name,
        "code": code,
        "type": type,
        "icon": icon,
        "sort": sort,
        "parent_id": parent_id,
        "description": description,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.categories.insert_one(category_doc)
    
    return {
        "code": 200,
        "msg": "创建成功",
        "data": {"id": str(result.inserted_id)}
    }


@router.put("/{category_id}")
async def update_category(
    category_id: str,
    name: Optional[str] = None,
    icon: Optional[str] = None,
    sort: Optional[int] = None,
    parent_id: Optional[str] = None,
    description: Optional[str] = None,
    db=Depends(get_database)
):
    """更新分类"""
    from bson import ObjectId
    
    update_data = {"updated_at": datetime.utcnow()}
    
    if name is not None:
        update_data["name"] = name
    if icon is not None:
        update_data["icon"] = icon
    if sort is not None:
        update_data["sort"] = sort
    if parent_id is not None:
        if parent_id == category_id:
            return {"code": 400, "msg": "不能将自己设为父分类", "data": None}
        update_data["parent_id"] = parent_id if parent_id else None
    if description is not None:
        update_data["description"] = description
    
    result = await db.categories.update_one(
        {"_id": ObjectId(category_id)},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "更新失败", "data": None}
    
    return {"code": 200, "msg": "更新成功", "data": None}


@router.delete("/{category_id}")
async def delete_category(
    category_id: str,
    db=Depends(get_database)
):
    """删除分类"""
    from bson import ObjectId
    
    has_children = await db.categories.find_one({"parent_id": category_id})
    if has_children:
        return {"code": 400, "msg": "请先删除子分类", "data": None}
    
    result = await db.categories.delete_one({"_id": ObjectId(category_id)})
    
    if result.deleted_count == 0:
        return {"code": 404, "msg": "分类不存在", "data": None}
    
    return {"code": 200, "msg": "删除成功", "data": None}


@router.post("/init-defaults")
async def init_default_categories(
    db=Depends(get_database)
):
    """初始化默认分类"""
    existing_count = await db.categories.count_documents({})
    if existing_count > 0:
        return {"code": 400, "msg": "分类已存在", "data": None}
    
    product_categories = [
        {"name": "电脑整机", "code": "computer", "icon": "💻", "sort": 1, "type": "product"},
        {"name": "外设配件", "code": "peripheral", "icon": "🖱️", "sort": 2, "type": "product"},
        {"name": "办公设备", "code": "office", "icon": "🖨️", "sort": 3, "type": "product"},
        {"name": "网络设备", "code": "network", "icon": "📡", "sort": 4, "type": "product"},
        {"name": "监控安防", "code": "security", "icon": "📹", "sort": 5, "type": "product"},
        {"name": "办公耗材", "code": "consumable", "icon": "📄", "sort": 6, "type": "product"},
        {"name": "音响设备", "code": "audio", "icon": "🔊", "sort": 7, "type": "product"},
    ]
    
    service_categories = [
        {"name": "安装服务", "code": "install", "icon": "🔧", "sort": 1, "type": "service"},
        {"name": "维修服务", "code": "repair", "icon": "🛠️", "sort": 2, "type": "service"},
        {"name": "网络服务", "code": "network_service", "icon": "🌐", "sort": 3, "type": "service"},
        {"name": "维护保养", "code": "maintenance", "icon": "✨", "sort": 4, "type": "service"},
        {"name": "技术支持", "code": "support", "icon": "📞", "sort": 5, "type": "service"},
        {"name": "咨询顾问", "code": "consulting", "icon": "💬", "sort": 6, "type": "service"},
    ]
    
    now = datetime.utcnow()
    inserted_count = 0
    
    for cat in product_categories + service_categories:
        cat_doc = {
            **cat,
            "parent_id": None,
            "description": "",
            "created_at": now,
            "updated_at": now
        }
        await db.categories.insert_one(cat_doc)
        inserted_count += 1
    
    return {
        "code": 200,
        "msg": f"成功创建 {inserted_count} 个默认分类",
        "data": {"count": inserted_count}
    }
