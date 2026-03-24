from fastapi import APIRouter, Depends, HTTPException, status, Header
from datetime import datetime
from typing import Optional
from bson import ObjectId
from ..core.database import get_database
from ..core.security import decode_token

router = APIRouter(prefix="/user", tags=["用户"])


async def get_current_user_id(
    authorization: Optional[str] = Header(None),
    user_id: Optional[str] = Header(None)
) -> Optional[str]:
    """从token或header获取当前用户ID"""
    if authorization and authorization.startswith("Bearer "):
        token = authorization.replace("Bearer ", "")
        payload = decode_token(token)
        if payload and payload.get("type") == "user":
            return payload.get("sub")
    return user_id


@router.get("/me")
async def get_user_info(user_id: str = None, db=Depends(get_database)):
    """获取用户信息"""
    if not user_id:
        return {
            "code": 200,
            "msg": "success",
            "data": None
        }
    
    try:
        user = await db.users.find_one({"_id": ObjectId(user_id)})
    except:
        return {
            "code": 404,
            "msg": "用户不存在",
            "data": None
        }
    
    if not user:
        return {
            "code": 404,
            "msg": "用户不存在",
            "data": None
        }
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(user["_id"]),
            "username": user["username"],
            "nickname": user.get("nickname"),
            "phone": user.get("phone"),
            "email": user.get("email"),
            "avatar": user.get("avatar"),
            "message_count": user.get("message_count", 0),
            "created_at": user.get("created_at")
        }
    }


@router.put("/me")
async def update_user_info(
    user_id: str,
    nickname: str = None,
    phone: str = None,
    email: str = None,
    db=Depends(get_database)
):
    """更新用户信息"""
    update_data = {"updated_at": datetime.utcnow()}
    
    if nickname is not None:
        update_data["nickname"] = nickname
    if phone is not None:
        update_data["phone"] = phone
    if email is not None:
        update_data["email"] = email
    
    result = await db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        return {
            "code": 400,
            "msg": "更新失败",
            "data": None
        }
    
    return {
        "code": 200,
        "msg": "更新成功",
        "data": None
    }


@router.get("/topics")
async def get_user_topics(user_id: str, db=Depends(get_database)):
    """获取用户历史话题"""
    topics = await db.conversation_topics.find(
        {"user_id": user_id}
    ).sort("last_message_at", -1).limit(50).to_list(100)
    
    result = []
    for topic in topics:
        result.append({
            "id": str(topic["_id"]),
            "topic": topic.get("topic", "未知话题"),
            "summary": topic.get("summary"),
            "message_count": topic.get("message_count", 0),
            "last_message_at": topic.get("last_message_at"),
            "created_at": topic.get("created_at")
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": result
    }


@router.get("/topics/{topic_id}")
async def get_topic_detail(topic_id: str, db=Depends(get_database)):
    """获取话题详情"""
    try:
        topic = await db.conversation_topics.find_one({"_id": ObjectId(topic_id)})
    except:
        return {
            "code": 404,
            "msg": "话题不存在",
            "data": None
        }
    
    if not topic:
        return {
            "code": 404,
            "msg": "话题不存在",
            "data": None
        }
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(topic["_id"]),
            "topic": topic.get("topic", "未知话题"),
            "summary": topic.get("summary"),
            "keywords": topic.get("keywords", []),
            "messages": topic.get("messages", []),
            "message_count": topic.get("message_count", 0),
            "last_message_at": topic.get("last_message_at"),
            "created_at": topic.get("created_at")
        }
    }


@router.get("/sessions")
async def get_user_sessions(
    user_id: str,
    page: int = 1,
    page_size: int = 20,
    db=Depends(get_database)
):
    """获取用户会话列表"""
    skip = (page - 1) * page_size
    
    query = {}
    if user_id:
        query["user_id"] = user_id
    
    total = await db.conversations.count_documents(query)
    
    sessions = await db.conversations.find(query).sort(
        "updated_at", -1
    ).skip(skip).limit(page_size).to_list(page_size)
    
    result = []
    for session in sessions:
        last_msg = await db.messages.find_one(
            {"conversation_id": session["session_id"]},
            sort=[("created_at", -1)]
        )
        result.append({
            "id": str(session["_id"]),
            "session_id": session["session_id"],
            "topic": session.get("topic"),
            "message_count": session.get("message_count", 0),
            "status": session.get("status", 1),
            "last_message": last_msg["content"][:100] if last_msg else None,
            "last_message_at": last_msg.get("created_at") if last_msg else None,
            "created_at": session.get("created_at"),
            "updated_at": session.get("updated_at")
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


@router.get("/sessions/{session_id}")
async def get_session_detail(
    session_id: str,
    user_id: str = None,
    db=Depends(get_database)
):
    """获取会话详情"""
    session = await db.conversations.find_one({"session_id": session_id})
    
    if not session:
        return {
            "code": 404,
            "msg": "会话不存在",
            "data": None
        }
    
    if user_id and session.get("user_id") != user_id:
        return {
            "code": 403,
            "msg": "无权访问此会话",
            "data": None
        }
    
    messages = await db.messages.find(
        {"conversation_id": session_id}
    ).sort("created_at", 1).to_list(500)
    
    topic = await db.conversation_topics.find_one({"session_id": session_id})
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(session["_id"]),
            "session_id": session["session_id"],
            "user_id": session.get("user_id"),
            "topic": session.get("topic") or (topic.get("topic") if topic else None),
            "message_count": session.get("message_count", 0),
            "status": session.get("status", 1),
            "messages": [{
                "id": str(msg["_id"]),
                "sender_type": msg["sender_type"],
                "content_type": msg.get("content_type", "text"),
                "content": msg["content"],
                "media_url": msg.get("media_url"),
                "created_at": msg["created_at"]
            } for msg in messages],
            "created_at": session.get("created_at"),
            "updated_at": session.get("updated_at")
        }
    }


@router.post("/topics/{topic_id}/summarize")
async def summarize_topic(
    topic_id: str,
    db=Depends(get_database)
):
    """手动触发话题摘要生成"""
    from bson import ObjectId
    
    try:
        topic = await db.conversation_topics.find_one({"_id": ObjectId(topic_id)})
    except:
        return {
            "code": 404,
            "msg": "话题不存在",
            "data": None
        }
    
    if not topic:
        return {
            "code": 404,
            "msg": "话题不存在",
            "data": None
        }
    
    try:
        from ..services.topic_summarizer import topic_summarizer
        result = await topic_summarizer.generate_summary(
            topic.get("messages", []),
            topic.get("topic")
        )
        
        await db.conversation_topics.update_one(
            {"_id": ObjectId(topic_id)},
            {"$set": {
                "summary": result["summary"],
                "topic": result["topic"],
                "keywords": result["keywords"],
                "updated_at": datetime.utcnow()
            }}
        )
        
        return {
            "code": 200,
            "msg": "摘要生成成功",
            "data": result
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": f"摘要生成失败: {str(e)}",
            "data": None
        }
