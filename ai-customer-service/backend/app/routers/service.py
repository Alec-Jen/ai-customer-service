from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
from bson import ObjectId
from ..core.database import get_database

router = APIRouter(prefix="/services", tags=["服务"])


@router.get("")
async def get_services(
    category: str = None,
    keyword: str = None,
    page: int = 1,
    page_size: int = 20,
    db=Depends(get_database)
):
    """获取服务列表"""
    query = {"status": 1}
    
    if category:
        query["category"] = category
    if keyword:
        query["$or"] = [
            {"name": {"$regex": keyword, "$options": "i"}},
            {"code": {"$regex": keyword, "$options": "i"}}
        ]
    
    total = await db.services.count_documents(query)
    
    services = await db.services.find(query).skip(
        (page - 1) * page_size
    ).limit(page_size).to_list(page_size)
    
    result = []
    for s in services:
        result.append({
            "id": str(s["_id"]),
            "code": s["code"],
            "name": s["name"],
            "category": s.get("category", ""),
            "description": s.get("description", ""),
            "price": s.get("price", 0),
            "unit": s.get("unit", "次"),
            "estimated_time": s.get("estimated_time", ""),
            "includes": s.get("includes", []),
            "extra_fees": s.get("extra_fees", {}),
            "created_at": s.get("created_at")
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "items": result,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }


@router.get("/{service_id}")
async def get_service(service_id: str, db=Depends(get_database)):
    """获取服务详情"""
    try:
        service = await db.services.find_one({"_id": ObjectId(service_id)})
    except:
        return {"code": 404, "msg": "服务不存在", "data": None}
    
    if not service:
        return {"code": 404, "msg": "服务不存在", "data": None}
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(service["_id"]),
            "code": service["code"],
            "name": service["name"],
            "category": service.get("category", ""),
            "description": service.get("description", ""),
            "price": service.get("price", 0),
            "unit": service.get("unit", "次"),
            "estimated_time": service.get("estimated_time", ""),
            "includes": service.get("includes", []),
            "extra_fees": service.get("extra_fees", {}),
            "status": service.get("status", 1),
            "created_at": service.get("created_at"),
            "updated_at": service.get("updated_at")
        }
    }


@router.post("")
async def create_service(
    code: str,
    name: str,
    category: str = "",
    description: str = "",
    price: float = 0,
    unit: str = "次",
    estimated_time: str = "",
    includes: list = [],
    extra_fees: dict = {},
    db=Depends(get_database)
):
    """创建服务"""
    existing = await db.services.find_one({"code": code})
    if existing:
        raise HTTPException(status_code=400, detail="服务编码已存在")
    
    service_doc = {
        "code": code,
        "name": name,
        "category": category,
        "description": description,
        "price": price,
        "unit": unit,
        "estimated_time": estimated_time,
        "includes": includes,
        "extra_fees": extra_fees,
        "status": 1,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.services.insert_one(service_doc)
    
    return {
        "code": 200,
        "msg": "创建成功",
        "data": {"id": str(result.inserted_id)}
    }


@router.put("/{service_id}")
async def update_service(
    service_id: str,
    name: str = None,
    category: str = None,
    description: str = None,
    price: float = None,
    unit: str = None,
    estimated_time: str = None,
    includes: list = None,
    extra_fees: dict = None,
    status: int = None,
    db=Depends(get_database)
):
    """更新服务"""
    update_data = {"updated_at": datetime.utcnow()}
    
    if name is not None:
        update_data["name"] = name
    if category is not None:
        update_data["category"] = category
    if description is not None:
        update_data["description"] = description
    if price is not None:
        update_data["price"] = price
    if unit is not None:
        update_data["unit"] = unit
    if estimated_time is not None:
        update_data["estimated_time"] = estimated_time
    if includes is not None:
        update_data["includes"] = includes
    if extra_fees is not None:
        update_data["extra_fees"] = extra_fees
    if status is not None:
        update_data["status"] = status
    
    result = await db.services.update_one(
        {"_id": ObjectId(service_id)},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "更新失败", "data": None}
    
    return {"code": 200, "msg": "更新成功", "data": None}


@router.delete("/{service_id}")
async def delete_service(service_id: str, db=Depends(get_database)):
    """删除服务（软删除）"""
    result = await db.services.update_one(
        {"_id": ObjectId(service_id)},
        {"$set": {"status": 0, "updated_at": datetime.utcnow()}}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "删除失败", "data": None}
    
    return {"code": 200, "msg": "删除成功", "data": None}
