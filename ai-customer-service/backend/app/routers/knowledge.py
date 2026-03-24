"""
知识库路由

知识库内容管理
"""
from fastapi import APIRouter, Depends, Query
from datetime import datetime
from typing import Optional, List
from bson import ObjectId
from pydantic import BaseModel
from ..core.database import get_database
from ..core.security import get_current_admin

router = APIRouter(prefix="/knowledge", tags=["知识库"])


class KnowledgeCreate(BaseModel):
    title: str
    content: str
    type: str = "article"
    category: str = ""
    keywords: str = ""


class FAQCreate(BaseModel):
    question: str
    answer: str
    category: str = ""
    keywords: str = ""


@router.get("")
async def get_knowledge_list(
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    type: Optional[str] = Query(None, alias="type"),
    page: int = 1,
    page_size: int = 20,
    db=Depends(get_database)
):
    """获取知识库列表"""
    query = {"status": 1}
    
    if category:
        query["category"] = category
    if type:
        query["type"] = type
    if keyword:
        query["$or"] = [
            {"title": {"$regex": keyword, "$options": "i"}},
            {"content": {"$regex": keyword, "$options": "i"}},
            {"keywords": {"$regex": keyword, "$options": "i"}}
        ]
    
    total = await db.knowledge.count_documents(query)
    
    skip = (page - 1) * page_size
    items = await db.knowledge.find(query).sort(
        "created_at", -1
    ).skip(skip).limit(page_size).to_list(page_size)
    
    result = []
    for item in items:
        result.append({
            "id": str(item["_id"]),
            "title": item.get("title"),
            "category": item.get("category"),
            "type": item.get("type"),
            "keywords": item.get("keywords", []),
            "content": item.get("content", ""),
            "summary": item.get("content", "")[:200] if item.get("content") else "",
            "views": item.get("views", 0),
            "status": item.get("status"),
            "created_at": item.get("created_at"),
            "updated_at": item.get("updated_at")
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


@router.get("/search")
async def search_knowledge(
    q: str = Query(..., description="搜索关键词"),
    limit: int = Query(10, ge=1, le=50),
    db=Depends(get_database)
):
    """搜索知识库"""
    query = {
        "status": 1,
        "$or": [
            {"title": {"$regex": q, "$options": "i"}},
            {"content": {"$regex": q, "$options": "i"}},
            {"keywords": {"$regex": q, "$options": "i"}}
        ]
    }
    
    items = await db.knowledge.find(query).limit(limit).to_list(limit)
    
    result = []
    for item in items:
        content = item.get("content", "")
        snippet = content[:150] + "..." if len(content) > 150 else content
        
        result.append({
            "id": str(item["_id"]),
            "title": item.get("title"),
            "category": item.get("category"),
            "type": item.get("type"),
            "keywords": item.get("keywords", []),
            "snippet": snippet,
            "views": item.get("views", 0)
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": result
    }


@router.get("/faq")
async def get_faq_list(
    category: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    db=Depends(get_database)
):
    """获取FAQ列表"""
    query = {"status": 1, "type": "faq"}
    
    if category:
        query["category"] = category
    
    total = await db.knowledge.count_documents(query)
    
    skip = (page - 1) * page_size
    items = await db.knowledge.find(query).sort(
        "created_at", -1
    ).skip(skip).limit(page_size).to_list(page_size)
    
    result = []
    for item in items:
        result.append({
            "id": str(item["_id"]),
            "question": item.get("title"),
            "answer": item.get("content", ""),
            "category": item.get("category"),
            "keywords": item.get("keywords", []),
            "views": item.get("views", 0)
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


@router.get("/{knowledge_id}")
async def get_knowledge_detail(
    knowledge_id: str,
    db=Depends(get_database)
):
    """获取知识库详情"""
    try:
        item = await db.knowledge.find_one({"_id": ObjectId(knowledge_id)})
    except:
        return {"code": 404, "msg": "知识不存在", "data": None}
    
    if not item:
        return {"code": 404, "msg": "知识不存在", "data": None}
    
    await db.knowledge.update_one(
        {"_id": ObjectId(knowledge_id)},
        {"$inc": {"views": 1}}
    )
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(item["_id"]),
            "title": item.get("title"),
            "category": item.get("category"),
            "type": item.get("type"),
            "keywords": item.get("keywords", []),
            "content": item.get("content", ""),
            "views": item.get("views", 0) + 1,
            "status": item.get("status"),
            "created_at": item.get("created_at"),
            "updated_at": item.get("updated_at")
        }
    }


@router.post("")
async def create_knowledge(
    knowledge: KnowledgeCreate,
    db=Depends(get_database)
):
    """创建知识"""
    keywords_list = [k.strip() for k in knowledge.keywords.split(",") if k.strip()] if knowledge.keywords else []
    
    knowledge_doc = {
        "title": knowledge.title,
        "content": knowledge.content,
        "type": knowledge.type,
        "category": knowledge.category,
        "keywords": keywords_list,
        "views": 0,
        "status": 1,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.knowledge.insert_one(knowledge_doc)
    
    return {
        "code": 200,
        "msg": "创建成功",
        "data": {"id": str(result.inserted_id)}
    }


@router.post("/faq")
async def create_faq(
    faq: FAQCreate,
    db=Depends(get_database)
):
    """创建FAQ"""
    keywords_list = [k.strip() for k in faq.keywords.split(",") if k.strip()] if faq.keywords else []
    
    faq_doc = {
        "title": faq.question,
        "content": faq.answer,
        "type": "faq",
        "category": faq.category,
        "keywords": keywords_list,
        "views": 0,
        "status": 1,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.knowledge.insert_one(faq_doc)
    
    return {
        "code": 200,
        "msg": "创建成功",
        "data": {"id": str(result.inserted_id)}
    }


@router.put("/{knowledge_id}")
async def update_knowledge(
    knowledge_id: str,
    title: Optional[str] = None,
    content: Optional[str] = None,
    type: Optional[str] = None,
    category: Optional[str] = None,
    keywords: Optional[str] = None,
    status: Optional[int] = None,
    db=Depends(get_database)
):
    """更新知识"""
    update_data = {"updated_at": datetime.utcnow()}
    
    if title is not None:
        update_data["title"] = title
    if content is not None:
        update_data["content"] = content
    if type is not None:
        update_data["type"] = type
    if category is not None:
        update_data["category"] = category
    if keywords is not None:
        keywords_list = [k.strip() for k in keywords.split(",") if k.strip()]
        update_data["keywords"] = keywords_list
    if status is not None:
        update_data["status"] = status
    
    result = await db.knowledge.update_one(
        {"_id": ObjectId(knowledge_id)},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "更新失败", "data": None}
    
    return {"code": 200, "msg": "更新成功", "data": None}


@router.delete("/{knowledge_id}")
async def delete_knowledge(
    knowledge_id: str,
    db=Depends(get_database)
):
    """删除知识（软删除）"""
    result = await db.knowledge.update_one(
        {"_id": ObjectId(knowledge_id)},
        {"$set": {"status": 0, "updated_at": datetime.utcnow()}}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "删除失败", "data": None}
    
    return {"code": 200, "msg": "删除成功", "data": None}


@router.post("/import")
async def import_knowledge_batch(
    items: List[dict],
    db=Depends(get_database)
):
    """批量导入知识"""
    now = datetime.utcnow()
    docs = []
    
    for item in items:
        keywords_list = []
        if item.get("keywords"):
            if isinstance(item["keywords"], str):
                keywords_list = [k.strip() for k in item["keywords"].split(",") if k.strip()]
            elif isinstance(item["keywords"], list):
                keywords_list = item["keywords"]
        
        docs.append({
            "title": item.get("title", item.get("question", "")),
            "content": item.get("content", item.get("answer", "")),
            "type": item.get("type", "article"),
            "category": item.get("category", ""),
            "keywords": keywords_list,
            "views": 0,
            "status": 1,
            "created_at": now,
            "updated_at": now
        })
    
    if docs:
        result = await db.knowledge.insert_many(docs)
        count = len(result.inserted_ids)
    else:
        count = 0
    
    return {
        "code": 200,
        "msg": f"成功导入 {count} 条知识",
        "data": {"count": count}
    }


@router.get("/categories/types")
async def get_knowledge_types(db=Depends(get_database)):
    """获取知识库类型统计"""
    pipeline = [
        {"$match": {"status": 1}},
        {"$group": {"_id": "$type", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]
    
    types = {}
    async for stat in db.knowledge.aggregate(pipeline):
        types[stat["_id"]] = stat["count"]
    
    return {
        "code": 200,
        "msg": "success",
        "data": types
    }
