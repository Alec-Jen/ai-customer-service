"""
报价路由

报价单查询、生成、转换订单等接口
"""
from fastapi import APIRouter, Depends, Query
from datetime import datetime
from typing import Optional
from bson import ObjectId
from ..core.database import get_database

router = APIRouter(prefix="/quotes", tags=["报价"])


@router.post("/generate")
async def generate_quote(
    items: str = "[]",
    customer_name: Optional[str] = None,
    contact_phone: Optional[str] = None,
    remark: Optional[str] = None,
    db=Depends(get_database)
):
    """生成报价单"""
    import json
    
    try:
        items_list = json.loads(items) if isinstance(items, str) else items
    except:
        items_list = []
    
    if not items_list:
        return {
            "code": 400,
            "msg": "请至少添加一个报价项目",
            "data": None
        }
    
    try:
        from ..services.quote import quote_service
        quote = await quote_service.generate_quote(
            items=items_list,
            customer_name=customer_name,
            contact_phone=contact_phone,
            remark=remark
        )
        
        quote_id = await quote_service.save_quote(quote)
        
        return {
            "code": 200,
            "msg": "报价单生成成功",
            "data": {
                "id": quote_id,
                "quote_no": quote["quote_no"],
                "items": quote["items"],
                "subtotal": quote["subtotal"],
                "discount": quote["discount"],
                "discount_amount": quote["discount_amount"],
                "total_amount": quote["total_amount"],
                "valid_days": quote["valid_days"],
                "expires_at": quote["expires_at"]
            }
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": f"报价生成失败: {str(e)}",
            "data": None
        }


@router.post("/generate-from-chat")
async def generate_quote_from_chat(
    content: str,
    customer_name: Optional[str] = None,
    contact_phone: Optional[str] = None,
    db=Depends(get_database)
):
    """从对话内容生成报价"""
    try:
        from ..services.quote import quote_service
        quote = await quote_service.generate_quote_from_chat(
            content=content,
            customer_name=customer_name,
            contact_phone=contact_phone
        )
        
        if not quote:
            return {
                "code": 200,
                "msg": "未识别到有效产品或服务需求",
                "data": None
            }
        
        quote_id = await quote_service.save_quote(quote)
        
        return {
            "code": 200,
            "msg": "报价单生成成功",
            "data": {
                "id": quote_id,
                "quote_no": quote["quote_no"],
                "items": quote["items"],
                "total_amount": quote["total_amount"],
                "valid_days": quote["valid_days"],
                "expires_at": quote["expires_at"]
            }
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": f"报价生成失败: {str(e)}",
            "data": None
        }


@router.get("/{quote_no}")
async def get_quote_detail(
    quote_no: str,
    db=Depends(get_database)
):
    """获取报价单详情"""
    quote = await db.quotes.find_one({"quote_no": quote_no})
    
    if not quote:
        return {
            "code": 404,
            "msg": "报价单不存在",
            "data": None
        }
    
    is_expired = quote.get("expires_at") and quote["expires_at"] < datetime.utcnow()
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(quote["_id"]),
            "quote_no": quote["quote_no"],
            "customer_name": quote.get("customer_name"),
            "contact_phone": quote.get("contact_phone"),
            "items": quote.get("items", []),
            "subtotal": quote.get("subtotal", 0),
            "discount": quote.get("discount", 0),
            "discount_amount": quote.get("discount_amount", 0),
            "total_amount": quote.get("total_amount", 0),
            "remark": quote.get("remark", ""),
            "valid_days": quote.get("valid_days", 7),
            "status": quote.get("status", "pending"),
            "is_expired": is_expired,
            "created_at": quote.get("created_at"),
            "expires_at": quote.get("expires_at")
        }
    }


@router.post("/{quote_no}/to-order")
async def convert_quote_to_order(
    quote_no: str,
    customer_name: Optional[str] = None,
    contact_phone: Optional[str] = None,
    address: Optional[str] = None,
    remark: Optional[str] = None,
    db=Depends(get_database)
):
    """将报价单转换为订单"""
    try:
        from ..services.quote import quote_service
        result = await quote_service.create_order_from_quote(
            quote_no=quote_no,
            customer_name=customer_name,
            contact_phone=contact_phone,
            address=address,
            remark=remark
        )
        
        if not result:
            return {
                "code": 400,
                "msg": "报价单不存在或已过期",
                "data": None
            }
        
        return {
            "code": 200,
            "msg": "订单创建成功",
            "data": result
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": f"订单创建失败: {str(e)}",
            "data": None
        }


@router.get("")
async def list_quotes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    keyword: Optional[str] = None,
    db=Depends(get_database)
):
    """报价单列表"""
    query = {}
    
    if status:
        query["status"] = status
    if keyword:
        query["$or"] = [
            {"customer_name": {"$regex": keyword, "$options": "i"}},
            {"quote_no": {"$regex": keyword, "$options": "i"}}
        ]
    
    total = await db.quotes.count_documents(query)
    
    skip = (page - 1) * page_size
    quotes = await db.quotes.find(query).sort(
        "created_at", -1
    ).skip(skip).limit(page_size).to_list(page_size)
    
    result = []
    now = datetime.utcnow()
    for quote in quotes:
        is_expired = quote.get("expires_at") and quote["expires_at"] < now
        result.append({
            "id": str(quote["_id"]),
            "quote_no": quote["quote_no"],
            "customer_name": quote.get("customer_name"),
            "contact_phone": quote.get("contact_phone"),
            "item_count": len(quote.get("items", [])),
            "total_amount": quote.get("total_amount", 0),
            "status": quote.get("status", "pending"),
            "is_expired": is_expired,
            "created_at": quote.get("created_at"),
            "expires_at": quote.get("expires_at")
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
