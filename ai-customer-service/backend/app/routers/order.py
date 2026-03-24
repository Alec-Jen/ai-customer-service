"""
订单路由

订单创建、查询、更新、报价生成等接口
"""
from fastapi import APIRouter, Depends, Query
from datetime import datetime
from typing import Optional
from bson import ObjectId
import uuid
from ..core.database import get_database
from ..core.security import get_current_admin

router = APIRouter(prefix="/orders", tags=["订单"])


def _generate_order_no() -> str:
    """生成订单编号"""
    now = datetime.utcnow()
    return f"ORD{now.strftime('%Y%m%d')}{str(uuid.uuid4())[-6:].upper()}"


def _status_to_name(status: str) -> str:
    """状态转中文名称"""
    mapping = {
        "pending": "待确认",
        "confirmed": "已确认",
        "processing": "处理中",
        "completed": "已完成",
        "cancelled": "已取消"
    }
    return mapping.get(status, "未知")


def _order_type_to_name(order_type: str) -> str:
    """订单类型转中文名称"""
    mapping = {
        "product": "产品订单",
        "service": "服务订单",
        "mixed": "混合订单"
    }
    return mapping.get(order_type, "其他订单")


@router.post("")
async def create_order(
    order_type: str = "product",
    customer_name: Optional[str] = None,
    contact_phone: Optional[str] = None,
    address: Optional[str] = "",
    items: str = "[]",
    remark: Optional[str] = "",
    db=Depends(get_database)
):
    """创建订单"""
    import json
    
    try:
        items_list = json.loads(items) if isinstance(items, str) else items
    except:
        items_list = []
    
    total = sum(item.get("subtotal", 0) for item in items_list)
    
    order_doc = {
        "order_no": _generate_order_no(),
        "order_type": order_type,
        "user_id": None,
        "customer_name": customer_name,
        "contact_phone": contact_phone,
        "address": address or "",
        "items": items_list,
        "total_amount": total,
        "status": "pending",
        "remark": remark or "",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.orders.insert_one(order_doc)
    
    return {
        "code": 200,
        "msg": "订单创建成功",
        "data": {
            "id": str(result.inserted_id),
            "order_no": order_doc["order_no"],
            "total_amount": total
        }
    }


@router.get("")
async def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    order_type: Optional[str] = None,
    keyword: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db=Depends(get_database),
    current_admin=Depends(get_current_admin)
):
    """订单列表"""
    query = {}
    
    if status:
        query["status"] = status
    if order_type:
        query["order_type"] = order_type
    if keyword:
        query["$or"] = [
            {"customer_name": {"$regex": keyword, "$options": "i"}},
            {"contact_phone": {"$regex": keyword, "$options": "i"}},
            {"order_no": {"$regex": keyword, "$options": "i"}}
        ]
    if start_date or end_date:
        date_filter = {}
        if start_date:
            date_filter["$gte"] = datetime.fromisoformat(start_date)
        if end_date:
            date_filter["$lte"] = datetime.fromisoformat(end_date)
        query["created_at"] = date_filter
    
    total = await db.orders.count_documents(query)
    
    skip = (page - 1) * page_size
    orders = await db.orders.find(query).sort(
        "created_at", -1
    ).skip(skip).limit(page_size).to_list(page_size)
    
    result = []
    for order in orders:
        result.append({
            "id": str(order["_id"]),
            "order_no": order["order_no"],
            "order_type": order["order_type"],
            "order_type_name": _order_type_to_name(order["order_type"]),
            "customer_name": order.get("customer_name"),
            "contact_phone": order.get("contact_phone"),
            "address": order.get("address", ""),
            "item_count": len(order.get("items", [])),
            "total_amount": order.get("total_amount", 0),
            "status": order["status"],
            "status_name": _status_to_name(order["status"]),
            "remark": order.get("remark", ""),
            "created_at": order.get("created_at"),
            "updated_at": order.get("updated_at")
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "list": result
        }
    }


@router.get("/stats")
async def get_order_stats(
    db=Depends(get_database),
    current_admin=Depends(get_current_admin)
):
    """订单统计"""
    total = await db.orders.count_documents({})
    
    status_stats = {}
    pipeline = [
        {"$group": {"_id": "$status", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]
    async for stat in db.orders.aggregate(pipeline):
        status_stats[stat["_id"]] = stat["count"]
    
    total_amount_pipeline = [
        {"$group": {"_id": None, "total": {"$sum": "$total_amount"}}}
    ]
    total_amount = 0
    async for stat in db.orders.aggregate(total_amount_pipeline):
        total_amount = stat.get("total", 0)
    
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_count = await db.orders.count_documents({"created_at": {"$gte": today_start}})
    today_amount_pipeline = [
        {"$match": {"created_at": {"$gte": today_start}}},
        {"$group": {"_id": None, "total": {"$sum": "$total_amount"}}}
    ]
    today_amount = 0
    async for stat in db.orders.aggregate(today_amount_pipeline):
        today_amount = stat.get("total", 0)
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "today": today_count,
            "total_amount": total_amount,
            "today_amount": today_amount,
            "by_status": status_stats
        }
    }


@router.get("/{order_id}")
async def get_order_detail(
    order_id: str,
    db=Depends(get_database)
):
    """订单详情"""
    try:
        order = await db.orders.find_one({"_id": ObjectId(order_id)})
    except:
        return {
            "code": 404,
            "msg": "订单不存在",
            "data": None
        }
    
    if not order:
        return {
            "code": 404,
            "msg": "订单不存在",
            "data": None
        }
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(order["_id"]),
            "order_no": order["order_no"],
            "order_type": order["order_type"],
            "order_type_name": _order_type_to_name(order["order_type"]),
            "user_id": order.get("user_id"),
            "customer_name": order.get("customer_name"),
            "contact_phone": order.get("contact_phone"),
            "address": order.get("address", ""),
            "items": order.get("items", []),
            "total_amount": order.get("total_amount", 0),
            "status": order["status"],
            "status_name": _status_to_name(order["status"]),
            "remark": order.get("remark", ""),
            "created_at": order.get("created_at"),
            "updated_at": order.get("updated_at")
        }
    }


@router.put("/{order_id}")
async def update_order(
    order_id: str,
    status: Optional[str] = None,
    customer_name: Optional[str] = None,
    contact_phone: Optional[str] = None,
    address: Optional[str] = None,
    remark: Optional[str] = None,
    db=Depends(get_database)
):
    """更新订单"""
    try:
        order = await db.orders.find_one({"_id": ObjectId(order_id)})
    except:
        return {
            "code": 404,
            "msg": "订单不存在",
            "data": None
        }
    
    if not order:
        return {
            "code": 404,
            "msg": "订单不存在",
            "data": None
        }
    
    update_dict = {"updated_at": datetime.utcnow()}
    
    if status is not None:
        update_dict["status"] = status
    if customer_name is not None:
        update_dict["customer_name"] = customer_name
    if contact_phone is not None:
        update_dict["contact_phone"] = contact_phone
    if address is not None:
        update_dict["address"] = address
    if remark is not None:
        update_dict["remark"] = remark
    
    await db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": update_dict}
    )
    
    return {
        "code": 200,
        "msg": "更新成功",
        "data": None
    }


@router.post("/{order_id}/confirm")
async def confirm_order(
    order_id: str,
    db=Depends(get_database)
):
    """确认订单"""
    try:
        order = await db.orders.find_one({"_id": ObjectId(order_id)})
    except:
        return {
            "code": 404,
            "msg": "订单不存在",
            "data": None
        }
    
    if not order:
        return {
            "code": 404,
            "msg": "订单不存在",
            "data": None
        }
    
    if order["status"] not in ["pending", "confirmed"]:
        return {
            "code": 400,
            "msg": "订单状态无法确认",
            "data": None
        }
    
    await db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": {
            "status": "confirmed",
            "updated_at": datetime.utcnow()
        }}
    )
    
    return {
        "code": 200,
        "msg": "订单已确认",
        "data": None
    }


@router.post("/{order_id}/cancel")
async def cancel_order(
    order_id: str,
    reason: Optional[str] = None,
    db=Depends(get_database)
):
    """取消订单"""
    try:
        order = await db.orders.find_one({"_id": ObjectId(order_id)})
    except:
        return {
            "code": 404,
            "msg": "订单不存在",
            "data": None
        }
    
    if not order:
        return {
            "code": 404,
            "msg": "订单不存在",
            "data": None
        }
    
    if order["status"] in ["completed", "cancelled"]:
        return {
            "code": 400,
            "msg": "订单状态无法取消",
            "data": None
        }
    
    update_dict = {
        "status": "cancelled",
        "updated_at": datetime.utcnow()
    }
    if reason:
        update_dict["remark"] = (order.get("remark", "") + f"\n取消原因: {reason}").strip()
    
    await db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": update_dict}
    )
    
    return {
        "code": 200,
        "msg": "订单已取消",
        "data": None
    }


@router.delete("/{order_id}")
async def delete_order(
    order_id: str,
    db=Depends(get_database)
):
    """删除订单"""
    try:
        order = await db.orders.find_one({"_id": ObjectId(order_id)})
    except:
        return {
            "code": 400,
            "msg": "无效的订单ID",
            "data": None
        }
    
    if not order:
        return {
            "code": 404,
            "msg": "订单不存在",
            "data": None
        }
    
    if order["status"] not in ["pending", "cancelled"]:
        return {
            "code": 400,
            "msg": "只能删除待确认或已取消的订单",
            "data": None
        }
    
    await db.orders.delete_one({"_id": ObjectId(order_id)})
    
    return {
        "code": 200,
        "msg": "删除成功",
        "data": None
    }


@router.get("/user/{user_id}")
async def get_user_orders(
    user_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db=Depends(get_database)
):
    """获取用户的订单列表"""
    skip = (page - 1) * page_size
    
    query = {"user_id": user_id}
    total = await db.orders.count_documents(query)
    
    orders = await db.orders.find(query).sort(
        "created_at", -1
    ).skip(skip).limit(page_size).to_list(page_size)
    
    result = []
    for order in orders:
        result.append({
            "id": str(order["_id"]),
            "order_no": order["order_no"],
            "order_type": order["order_type"],
            "item_count": len(order.get("items", [])),
            "total_amount": order.get("total_amount", 0),
            "status": order["status"],
            "status_name": _status_to_name(order["status"]),
            "created_at": order.get("created_at")
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "list": result
        }
    }
