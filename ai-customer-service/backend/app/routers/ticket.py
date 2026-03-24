"""
工单路由

工单创建、查询、分配、处理等接口
"""
from fastapi import APIRouter, Depends, Query
from datetime import datetime
from typing import Optional
from bson import ObjectId
import uuid
from ..core.database import get_database
from ..core.security import get_current_admin

router = APIRouter(prefix="/tickets", tags=["工单"])


def _generate_ticket_no() -> str:
    """生成工单编号"""
    now = datetime.utcnow()
    return f"TK{now.strftime('%Y%m%d')}{str(uuid.uuid4())[-6:].upper()}"


def _ticket_type_to_name(ticket_type: str) -> str:
    """工单类型转中文名称"""
    mapping = {
        "price_approval": "价格审批",
        "transfer": "转人工",
        "system": "系统工单",
        "external_quote": "外部询价",
        "product_issue": "产品问题",
        "service_issue": "服务问题",
        "complaint": "投诉建议",
        "custom": "其他"
    }
    return mapping.get(ticket_type, "其他工单")


def _status_to_name(status: str) -> str:
    """状态转中文名称"""
    mapping = {
        "pending": "待处理",
        "processing": "处理中",
        "resolved": "已解决",
        "closed": "已关闭"
    }
    return mapping.get(status, "未知")


def _priority_to_name(priority: str) -> str:
    """优先级转中文名称"""
    mapping = {
        "low": "低",
        "medium": "中",
        "high": "高",
        "urgent": "紧急"
    }
    return mapping.get(priority, "中")


@router.post("")
async def create_ticket(
    ticket_type: str = "custom",
    title: str = "",
    description: str = "",
    priority: str = "medium",
    assigned_to: Optional[str] = None,
    conversation_id: Optional[str] = None,
    lead_id: Optional[str] = None,
    db=Depends(get_database)
):
    """创建工单"""
    ticket_doc = {
        "ticket_no": _generate_ticket_no(),
        "ticket_type": ticket_type,
        "title": title,
        "description": description or "",
        "priority": priority,
        "status": "pending",
        "assigned_to": assigned_to,
        "conversation_id": conversation_id,
        "lead_id": lead_id,
        "created_by": None,
        "handler_remark": "",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "resolved_at": None
    }
    
    result = await db.tickets.insert_one(ticket_doc)
    
    try:
        from ..services.notification import notification_service
        await notification_service.send_ticket_notification(
            ticket_no=ticket_doc["ticket_no"],
            ticket_type=_ticket_type_to_name(ticket_type),
            title=title,
            description=description,
            priority=priority
        )
        
        if assigned_to:
            admin = await db.admins.find_one({"_id": ObjectId(assigned_to)})
            if admin:
                await notification_service.send_ticket_assigned_notification(
                    ticket_no=ticket_doc["ticket_no"],
                    ticket_type=_ticket_type_to_name(ticket_type),
                    assignee_name=admin.get("nickname", admin.get("username", "未知"))
                )
    except Exception as e:
        print(f"Failed to send ticket notification: {e}")
    
    return {
        "code": 200,
        "msg": "工单创建成功",
        "data": {
            "id": str(result.inserted_id),
            "ticket_no": ticket_doc["ticket_no"]
        }
    }


@router.post("/price-approval")
async def create_price_approval_ticket(
    title: str,
    description: str = "",
    product_name: str = "",
    original_price: float = 0,
    discount_price: float = 0,
    reason: str = "",
    conversation_id: Optional[str] = None,
    lead_id: Optional[str] = None,
    db=Depends(get_database)
):
    """创建价格审批工单"""
    ticket_doc = {
        "ticket_no": _generate_ticket_no(),
        "ticket_type": "price_approval",
        "title": title,
        "description": description or f"产品: {product_name}\n原价: ¥{original_price:.2f}\n申请价: ¥{discount_price:.2f}\n申请原因: {reason}",
        "priority": "high" if discount_price < original_price * 0.7 else "medium",
        "status": "pending",
        "assigned_to": None,
        "conversation_id": conversation_id,
        "lead_id": lead_id,
        "created_by": None,
        "handler_remark": "",
        "metadata": {
            "product_name": product_name,
            "original_price": original_price,
            "discount_price": discount_price,
            "reason": reason,
            "discount_rate": discount_price / original_price if original_price > 0 else 0
        },
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "resolved_at": None
    }
    
    result = await db.tickets.insert_one(ticket_doc)
    
    try:
        from ..services.notification import notification_service
        await notification_service.send_price_approval_notification(
            order_no=ticket_doc["ticket_no"],
            product_name=product_name,
            original_price=original_price,
            discount_price=discount_price,
            reason=reason
        )
    except Exception as e:
        print(f"Failed to send price approval notification: {e}")
    
    return {
        "code": 200,
        "msg": "价格审批工单创建成功",
        "data": {
            "id": str(result.inserted_id),
            "ticket_no": ticket_doc["ticket_no"]
        }
    }


@router.post("/transfer")
async def create_transfer_ticket(
    title: str,
    description: str = "",
    conversation_id: Optional[str] = None,
    lead_id: Optional[str] = None,
    db=Depends(get_database)
):
    """创建转人工工单"""
    ticket_doc = {
        "ticket_no": _generate_ticket_no(),
        "ticket_type": "transfer",
        "title": title or "用户请求转人工",
        "description": description,
        "priority": "medium",
        "status": "pending",
        "assigned_to": None,
        "conversation_id": conversation_id,
        "lead_id": lead_id,
        "created_by": None,
        "handler_remark": "",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "resolved_at": None
    }
    
    result = await db.tickets.insert_one(ticket_doc)
    
    try:
        from ..services.notification import notification_service
        await notification_service.send_ticket_notification(
            ticket_no=ticket_doc["ticket_no"],
            ticket_type="转人工",
            title=title or "用户请求转人工",
            description=description,
            priority="medium"
        )
    except Exception as e:
        print(f"Failed to send transfer notification: {e}")
    
    return {
        "code": 200,
        "msg": "转人工工单创建成功",
        "data": {
            "id": str(result.inserted_id),
            "ticket_no": ticket_doc["ticket_no"]
        }
    }


@router.post("/external-quote")
async def create_external_quote_ticket(
    title: str,
    description: str = "",
    product_name: str = "",
    quantity: int = 1,
    conversation_id: Optional[str] = None,
    lead_id: Optional[str] = None,
    db=Depends(get_database)
):
    """创建外部询价工单"""
    ticket_doc = {
        "ticket_no": _generate_ticket_no(),
        "ticket_type": "external_quote",
        "title": title,
        "description": description or f"产品: {product_name}\n数量: {quantity}",
        "priority": "medium",
        "status": "pending",
        "assigned_to": None,
        "conversation_id": conversation_id,
        "lead_id": lead_id,
        "created_by": None,
        "handler_remark": "",
        "metadata": {
            "product_name": product_name,
            "quantity": quantity
        },
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "resolved_at": None
    }
    
    result = await db.tickets.insert_one(ticket_doc)
    
    try:
        from ..services.notification import notification_service
        await notification_service.send_ticket_notification(
            ticket_no=ticket_doc["ticket_no"],
            ticket_type="外部询价",
            title=title,
            description=description,
            priority="medium"
        )
    except Exception as e:
        print(f"Failed to send external quote notification: {e}")
    
    return {
        "code": 200,
        "msg": "外部询价工单创建成功",
        "data": {
            "id": str(result.inserted_id),
            "ticket_no": ticket_doc["ticket_no"]
        }
    }


@router.get("")
async def list_tickets(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    ticket_type: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to: Optional[str] = None,
    keyword: Optional[str] = None,
    db=Depends(get_database),
    current_admin=Depends(get_current_admin)
):
    """工单列表"""
    query = {}
    
    if status:
        query["status"] = status
    if ticket_type:
        query["ticket_type"] = ticket_type
    if priority:
        query["priority"] = priority
    if assigned_to:
        query["assigned_to"] = assigned_to
    if keyword:
        query["$or"] = [
            {"title": {"$regex": keyword, "$options": "i"}},
            {"ticket_no": {"$regex": keyword, "$options": "i"}},
            {"description": {"$regex": keyword, "$options": "i"}}
        ]
    
    total = await db.tickets.count_documents(query)
    
    skip = (page - 1) * page_size
    tickets = await db.tickets.find(query).sort(
        "created_at", -1
    ).skip(skip).limit(page_size).to_list(page_size)
    
    result = []
    for ticket in tickets:
        result.append({
            "id": str(ticket["_id"]),
            "ticket_no": ticket["ticket_no"],
            "ticket_type": ticket["ticket_type"],
            "ticket_type_name": _ticket_type_to_name(ticket["ticket_type"]),
            "title": ticket.get("title"),
            "priority": ticket["priority"],
            "priority_name": _priority_to_name(ticket["priority"]),
            "status": ticket["status"],
            "status_name": _status_to_name(ticket["status"]),
            "assigned_to": ticket.get("assigned_to"),
            "created_at": ticket.get("created_at"),
            "updated_at": ticket.get("updated_at")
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
async def get_ticket_stats(
    db=Depends(get_database),
    current_admin=Depends(get_current_admin)
):
    """工单统计"""
    total = await db.tickets.count_documents({})
    
    status_stats = {}
    pipeline = [
        {"$group": {"_id": "$status", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]
    async for stat in db.tickets.aggregate(pipeline):
        status_stats[stat["_id"]] = stat["count"]
    
    type_stats = {}
    pipeline = [
        {"$group": {"_id": "$ticket_type", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    async for stat in db.tickets.aggregate(pipeline):
        type_stats[stat["_id"]] = stat["count"]
    
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_count = await db.tickets.count_documents({"created_at": {"$gte": today_start}})
    
    pending_count = await db.tickets.count_documents({"status": "pending"})
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "today": today_count,
            "pending": pending_count,
            "by_status": status_stats,
            "by_type": type_stats
        }
    }


@router.get("/{ticket_id}")
async def get_ticket_detail(
    ticket_id: str,
    db=Depends(get_database)
):
    """工单详情"""
    try:
        ticket = await db.tickets.find_one({"_id": ObjectId(ticket_id)})
    except:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    if not ticket:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    assigned_info = None
    if ticket.get("assigned_to"):
        try:
            admin = await db.admins.find_one({"_id": ObjectId(ticket["assigned_to"])})
            if admin:
                assigned_info = {
                    "id": str(admin["_id"]),
                    "username": admin.get("username"),
                    "nickname": admin.get("nickname")
                }
        except:
            pass
    
    conversation_info = None
    if ticket.get("conversation_id"):
        conv = await db.conversations.find_one({"session_id": ticket["conversation_id"]})
        if conv:
            msg_count = await db.messages.count_documents({"conversation_id": ticket["conversation_id"]})
            conversation_info = {
                "session_id": ticket["conversation_id"],
                "message_count": msg_count
            }
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(ticket["_id"]),
            "ticket_no": ticket["ticket_no"],
            "ticket_type": ticket["ticket_type"],
            "ticket_type_name": _ticket_type_to_name(ticket["ticket_type"]),
            "title": ticket.get("title"),
            "description": ticket.get("description", ""),
            "priority": ticket["priority"],
            "priority_name": _priority_to_name(ticket["priority"]),
            "status": ticket["status"],
            "status_name": _status_to_name(ticket["status"]),
            "assigned_to": ticket.get("assigned_to"),
            "assigned_info": assigned_info,
            "conversation_id": ticket.get("conversation_id"),
            "conversation_info": conversation_info,
            "lead_id": ticket.get("lead_id"),
            "metadata": ticket.get("metadata", {}),
            "handler_remark": ticket.get("handler_remark", ""),
            "created_at": ticket.get("created_at"),
            "updated_at": ticket.get("updated_at"),
            "resolved_at": ticket.get("resolved_at")
        }
    }


@router.put("/{ticket_id}")
async def update_ticket(
    ticket_id: str,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to: Optional[str] = None,
    handler_remark: Optional[str] = None,
    db=Depends(get_database)
):
    """更新工单"""
    try:
        ticket = await db.tickets.find_one({"_id": ObjectId(ticket_id)})
    except:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    if not ticket:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    update_dict = {"updated_at": datetime.utcnow()}
    
    if status is not None:
        update_dict["status"] = status
        if status in ["resolved", "closed"]:
            update_dict["resolved_at"] = datetime.utcnow()
    
    if priority is not None:
        update_dict["priority"] = priority
    if assigned_to is not None:
        update_dict["assigned_to"] = assigned_to
        try:
            from ..services.notification import notification_service
            admin = await db.admins.find_one({"_id": ObjectId(assigned_to)})
            if admin:
                await notification_service.send_ticket_assigned_notification(
                    ticket_no=ticket["ticket_no"],
                    ticket_type=_ticket_type_to_name(ticket["ticket_type"]),
                    assignee_name=admin.get("nickname", admin.get("username", "未知"))
                )
        except Exception as e:
            print(f"Failed to send assignment notification: {e}")
    if handler_remark is not None:
        update_dict["handler_remark"] = handler_remark
    
    await db.tickets.update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": update_dict}
    )
    
    return {
        "code": 200,
        "msg": "更新成功",
        "data": None
    }


@router.post("/{ticket_id}/assign")
async def assign_ticket(
    ticket_id: str,
    assigned_to: str,
    db=Depends(get_database)
):
    """分配工单"""
    try:
        ticket = await db.tickets.find_one({"_id": ObjectId(ticket_id)})
    except:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    if not ticket:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    try:
        admin = await db.admins.find_one({"_id": ObjectId(assigned_to)})
    except:
        return {
            "code": 400,
            "msg": "无效的处理人ID",
            "data": None
        }
    
    if not admin:
        return {
            "code": 400,
            "msg": "处理人不存在",
            "data": None
        }
    
    await db.tickets.update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": {
            "assigned_to": assigned_to,
            "updated_at": datetime.utcnow()
        }}
    )
    
    try:
        from ..services.notification import notification_service
        await notification_service.send_ticket_assigned_notification(
            ticket_no=ticket["ticket_no"],
            ticket_type=_ticket_type_to_name(ticket["ticket_type"]),
            assignee_name=admin.get("nickname", admin.get("username", "未知"))
        )
    except Exception as e:
        print(f"Failed to send assignment notification: {e}")
    
    return {
        "code": 200,
        "msg": "分配成功",
        "data": None
    }


@router.post("/{ticket_id}/resolve")
async def resolve_ticket(
    ticket_id: str,
    handler_remark: Optional[str] = None,
    db=Depends(get_database)
):
    """解决工单"""
    try:
        ticket = await db.tickets.find_one({"_id": ObjectId(ticket_id)})
    except:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    if not ticket:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    update_dict = {
        "status": "resolved",
        "resolved_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    if handler_remark:
        update_dict["handler_remark"] = handler_remark
    
    await db.tickets.update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": update_dict}
    )
    
    return {
        "code": 200,
        "msg": "工单已解决",
        "data": None
    }


@router.post("/{ticket_id}/close")
async def close_ticket(
    ticket_id: str,
    handler_remark: Optional[str] = None,
    db=Depends(get_database)
):
    """关闭工单"""
    try:
        ticket = await db.tickets.find_one({"_id": ObjectId(ticket_id)})
    except:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    if not ticket:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    update_dict = {
        "status": "closed",
        "updated_at": datetime.utcnow()
    }
    if handler_remark:
        update_dict["handler_remark"] = handler_remark
    
    await db.tickets.update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": update_dict}
    )
    
    return {
        "code": 200,
        "msg": "工单已关闭",
        "data": None
    }


@router.delete("/{ticket_id}")
async def delete_ticket(
    ticket_id: str,
    db=Depends(get_database)
):
    """删除工单"""
    try:
        result = await db.tickets.delete_one({"_id": ObjectId(ticket_id)})
    except:
        return {
            "code": 400,
            "msg": "无效的工单ID",
            "data": None
        }
    
    if result.deleted_count == 0:
        return {
            "code": 404,
            "msg": "工单不存在",
            "data": None
        }
    
    return {
        "code": 200,
        "msg": "删除成功",
        "data": None
    }
