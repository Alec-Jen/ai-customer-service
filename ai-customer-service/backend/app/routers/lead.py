"""
商机路由

商机创建、查询、更新、分配等接口
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime
from typing import Optional
from bson import ObjectId
import uuid
from ..core.database import get_database
from ..core.security import get_current_admin
from ..models.lead import LeadCreate, LeadUpdate, LeadResponse

router = APIRouter(prefix="/leads", tags=["商机"])


def _generate_lead_no() -> str:
    """生成商机编号"""
    now = datetime.utcnow()
    return f"LD{now.strftime('%Y%m%d')}{str(uuid.uuid4())[-6:].upper()}"


def _intent_type_to_name(intent_type: str) -> str:
    """意图类型转中文名称"""
    mapping = {
        "product_inquiry": "产品咨询",
        "service_booking": "服务预约",
        "cooperation": "合作洽谈",
        "price_quote": "价格询价",
        "other": "其他"
    }
    return mapping.get(intent_type, "其他")


@router.post("")
async def create_lead(
    lead_data: LeadCreate,
    db=Depends(get_database)
):
    """创建商机"""
    lead_doc = {
        "lead_no": _generate_lead_no(),
        "intent_type": lead_data.intent_type,
        "customer_name": lead_data.customer_name,
        "contact_phone": lead_data.contact_phone,
        "demand": lead_data.demand or "",
        "source": lead_data.source or "web",
        "conversation_id": lead_data.conversation_id,
        "order_id": None,
        "status": "new",
        "assigned_to": None,
        "remark": "",
        "estimated_amount": 0.0,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.leads.insert_one(lead_doc)
    
    try:
        from ..services.notification import notification_service
        await notification_service.send_lead_notification(
            lead_no=lead_doc["lead_no"],
            intent_type=_intent_type_to_name(lead_data.intent_type),
            customer_name=lead_data.customer_name or "匿名用户",
            demand=lead_data.demand or "未填写"
        )
    except Exception as e:
        print(f"Failed to send lead notification: {e}")
    
    return {
        "code": 200,
        "msg": "商机创建成功",
        "data": {
            "id": str(result.inserted_id),
            "lead_no": lead_doc["lead_no"]
        }
    }


@router.get("")
async def list_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    assigned_to: Optional[str] = None,
    source: Optional[str] = None,
    keyword: Optional[str] = None,
    db=Depends(get_database),
    current_admin=Depends(get_current_admin)
):
    """商机列表"""
    query = {}
    
    if status:
        query["status"] = status
    if assigned_to:
        query["assigned_to"] = assigned_to
    if source:
        query["source"] = source
    if keyword:
        query["$or"] = [
            {"customer_name": {"$regex": keyword, "$options": "i"}},
            {"contact_phone": {"$regex": keyword, "$options": "i"}},
            {"demand": {"$regex": keyword, "$options": "i"}},
            {"lead_no": {"$regex": keyword, "$options": "i"}}
        ]
    
    total = await db.leads.count_documents(query)
    
    skip = (page - 1) * page_size
    leads = await db.leads.find(query).sort(
        "created_at", -1
    ).skip(skip).limit(page_size).to_list(page_size)
    
    result = []
    for lead in leads:
        result.append({
            "id": str(lead["_id"]),
            "lead_no": lead["lead_no"],
            "intent_type": lead["intent_type"],
            "intent_type_name": _intent_type_to_name(lead["intent_type"]),
            "customer_name": lead.get("customer_name"),
            "contact_phone": lead.get("contact_phone"),
            "demand": lead.get("demand", ""),
            "source": lead.get("source", "web"),
            "conversation_id": lead.get("conversation_id"),
            "status": lead["status"],
            "assigned_to": lead.get("assigned_to"),
            "remark": lead.get("remark", ""),
            "estimated_amount": lead.get("estimated_amount", 0),
            "created_at": lead.get("created_at"),
            "updated_at": lead.get("updated_at")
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
async def get_lead_stats(
    db=Depends(get_database),
    current_admin=Depends(get_current_admin)
):
    """商机统计"""
    total = await db.leads.count_documents({})
    
    status_stats = {}
    pipeline = [
        {"$group": {"_id": "$status", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]
    async for stat in db.leads.aggregate(pipeline):
        status_stats[stat["_id"]] = stat["count"]
    
    source_stats = {}
    pipeline = [
        {"$group": {"_id": "$source", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    async for stat in db.leads.aggregate(pipeline):
        source_stats[stat["_id"]] = stat["count"]
    
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_count = await db.leads.count_documents({"created_at": {"$gte": today_start}})
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "today": today_count,
            "by_status": status_stats,
            "by_source": source_stats
        }
    }


@router.get("/{lead_id}")
async def get_lead_detail(
    lead_id: str,
    db=Depends(get_database)
):
    """商机详情"""
    try:
        lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    except:
        return {
            "code": 404,
            "msg": "商机不存在",
            "data": None
        }
    
    if not lead:
        return {
            "code": 404,
            "msg": "商机不存在",
            "data": None
        }
    
    assigned_info = None
    if lead.get("assigned_to"):
        admin = await db.admins.find_one({"_id": lead["assigned_to"]})
        if admin:
            assigned_info = {
                "id": str(admin["_id"]),
                "username": admin.get("username"),
                "nickname": admin.get("nickname")
            }
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(lead["_id"]),
            "lead_no": lead["lead_no"],
            "intent_type": lead["intent_type"],
            "intent_type_name": _intent_type_to_name(lead["intent_type"]),
            "customer_name": lead.get("customer_name"),
            "contact_phone": lead.get("contact_phone"),
            "demand": lead.get("demand", ""),
            "source": lead.get("source", "web"),
            "conversation_id": lead.get("conversation_id"),
            "order_id": lead.get("order_id"),
            "status": lead["status"],
            "assigned_to": lead.get("assigned_to"),
            "assigned_info": assigned_info,
            "remark": lead.get("remark", ""),
            "estimated_amount": lead.get("estimated_amount", 0),
            "created_at": lead.get("created_at"),
            "updated_at": lead.get("updated_at")
        }
    }


@router.put("/{lead_id}")
async def update_lead(
    lead_id: str,
    update_data: LeadUpdate,
    db=Depends(get_database)
):
    """更新商机"""
    try:
        lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    except:
        return {
            "code": 404,
            "msg": "商机不存在",
            "data": None
        }
    
    if not lead:
        return {
            "code": 404,
            "msg": "商机不存在",
            "data": None
        }
    
    update_dict = {"updated_at": datetime.utcnow()}
    
    if update_data.status is not None:
        update_dict["status"] = update_data.status
    if update_data.customer_name is not None:
        update_dict["customer_name"] = update_data.customer_name
    if update_data.contact_phone is not None:
        update_dict["contact_phone"] = update_data.contact_phone
    if update_data.demand is not None:
        update_dict["demand"] = update_data.demand
    if update_data.assigned_to is not None:
        update_dict["assigned_to"] = update_data.assigned_to
        try:
            from ..services.notification import notification_service
            admin = await db.admins.find_one({"_id": ObjectId(update_data.assigned_to)})
            if admin:
                await notification_service.send_ticket_assigned_notification(
                    ticket_no=lead["lead_no"],
                    ticket_type="商机",
                    assignee_name=admin.get("nickname", admin.get("username", "未知"))
                )
        except Exception as e:
            print(f"Failed to send assignment notification: {e}")
    if update_data.remark is not None:
        update_dict["remark"] = update_data.remark
    if update_data.estimated_amount is not None:
        update_dict["estimated_amount"] = update_data.estimated_amount
    
    await db.leads.update_one(
        {"_id": ObjectId(lead_id)},
        {"$set": update_dict}
    )
    
    return {
        "code": 200,
        "msg": "更新成功",
        "data": None
    }


@router.post("/{lead_id}/assign")
async def assign_lead(
    lead_id: str,
    assigned_to: str,
    db=Depends(get_database)
):
    """分配商机"""
    try:
        lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    except:
        return {
            "code": 404,
            "msg": "商机不存在",
            "data": None
        }
    
    if not lead:
        return {
            "code": 404,
            "msg": "商机不存在",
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
    
    await db.leads.update_one(
        {"_id": ObjectId(lead_id)},
        {"$set": {
            "assigned_to": assigned_to,
            "updated_at": datetime.utcnow()
        }}
    )
    
    try:
        from ..services.notification import notification_service
        await notification_service.send_ticket_assigned_notification(
            ticket_no=lead["lead_no"],
            ticket_type="商机",
            assignee_name=admin.get("nickname", admin.get("username", "未知"))
        )
    except Exception as e:
        print(f"Failed to send assignment notification: {e}")
    
    return {
        "code": 200,
        "msg": "分配成功",
        "data": None
    }


@router.post("/batch-assign")
async def batch_assign_leads(
    lead_ids: list[str],
    assigned_to: str,
    db=Depends(get_database)
):
    """批量分配商机"""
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
    
    object_ids = [ObjectId(lid) for lid in lead_ids]
    
    result = await db.leads.update_many(
        {"_id": {"$in": object_ids}},
        {"$set": {
            "assigned_to": assigned_to,
            "updated_at": datetime.utcnow()
        }}
    )
    
    return {
        "code": 200,
        "msg": f"成功分配 {result.modified_count} 个商机",
        "data": {
            "assigned_count": result.modified_count
        }
    }


@router.delete("/{lead_id}")
async def delete_lead(
    lead_id: str,
    db=Depends(get_database)
):
    """删除商机"""
    try:
        result = await db.leads.delete_one({"_id": ObjectId(lead_id)})
    except:
        return {
            "code": 400,
            "msg": "无效的商机ID",
            "data": None
        }
    
    if result.deleted_count == 0:
        return {
            "code": 404,
            "msg": "商机不存在",
            "data": None
        }
    
    return {
        "code": 200,
        "msg": "删除成功",
        "data": None
    }
