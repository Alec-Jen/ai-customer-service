from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Header, Body
from datetime import datetime
import uuid
import os
import aiofiles
from bson import ObjectId
from typing import Optional
from ..core.database import get_database
from ..config import settings
from ..core.security import decode_token
from ..services.casual_chat import casual_chat

router = APIRouter(prefix="/chat", tags=["对话"])


async def get_optional_user(
    authorization: Optional[str] = Header(None),
    db=Depends(get_database)
) -> Optional[dict]:
    """获取可选的当前用户"""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    
    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)
    if not payload:
        return None
    
    user_id = payload.get("sub")
    user_type = payload.get("type", "user")
    
    if user_id and user_type == "user":
        try:
            user = await db.users.find_one({"_id": ObjectId(user_id)})
            if user:
                user["_id"] = str(user["_id"])
                return user
        except:
            pass
    return None


def _is_same_topic(new_content: str, existing_topic: dict) -> bool:
    """判断新消息是否属于同一话题"""
    topic_keywords = existing_topic.get("keywords", [])
    new_content_lower = new_content.lower()
    
    for keyword in topic_keywords:
        if keyword.lower() in new_content_lower:
            return True
    
    topic_name = existing_topic.get("topic", "").lower()
    if topic_name and any(word in new_content_lower for word in topic_name.split() if len(word) > 2):
        return True
    
    return False


def _extract_topic_keywords(messages: list) -> list:
    """从消息中提取话题关键词"""
    keywords = set()
    for msg in messages[-10:]:
        content = msg.get("content", "").lower()
        words = content.split()
        for word in words:
            if len(word) > 3 and word not in ["什么", "怎么", "可以", "需要", "这个", "那个", "请问"]:
                keywords.add(word)
    return list(keywords)[:10]


def _generate_topic_name(user_content: str, ai_content: str) -> str:
    """根据对话内容生成话题名称"""
    content = user_content + " " + ai_content
    
    if any(k in content for k in ["电脑", "笔记本", "台式机", "主机"]):
        return "电脑相关咨询"
    elif any(k in content for k in ["打印机", "硒鼓", "墨盒", "耗材"]):
        return "打印机/耗材咨询"
    elif any(k in content for k in ["监控", "摄像头", "安防"]):
        return "监控安防咨询"
    elif any(k in content for k in ["网络", "WiFi", "路由器"]):
        return "网络问题咨询"
    elif any(k in content for k in ["维修", "坏了", "问题"]):
        return "设备维修咨询"
    elif any(k in content for k in ["价格", "多少钱", "报价"]):
        return "价格咨询"
    elif any(k in content for k in ["想买", "购买", "要买"]):
        return "产品购买咨询"
    elif any(k in content for k in ["音响", "音箱", "音频"]):
        return "音响设备咨询"
    elif any(k in content for k in ["办公", "文具", "复印"]):
        return "办公设备咨询"
    else:
        return "综合咨询"


@router.post("/send")
async def send_message(
    session_id: Optional[str] = None,
    content: str = Body(..., embed=True),
    content_type: str = "text",
    media_url: Optional[str] = None,
    user_id: Optional[str] = None,
    db=Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_user)
):
    """发送消息并获取AI回复"""
    
    if not content and not media_url:
        raise HTTPException(status_code=400, detail="消息内容不能为空")
    
    if not session_id:
        session_id = str(uuid.uuid4())
    
    user_obj_id = None
    need_register = False
    
    if current_user:
        user_obj_id = current_user.get("_id")
        new_count = current_user.get("message_count", 0) + 1
        await db.users.update_one(
            {"_id": ObjectId(user_obj_id)},
            {"$set": {"message_count": new_count}}
        )
        if new_count == settings.user_guest_message_limit:
            need_register = True
    elif user_id:
        try:
            user = await db.users.find_one({"_id": ObjectId(user_id)})
            if user:
                user_obj_id = user_id
                new_count = user.get("message_count", 0) + 1
                await db.users.update_one(
                    {"_id": ObjectId(user_id)},
                    {"$set": {"message_count": new_count}}
                )
                if new_count == settings.user_guest_message_limit:
                    need_register = True
        except:
            pass
    
    conv = await db.conversations.find_one({"session_id": session_id})
    if not conv:
        conv_id = await db.conversations.insert_one({
            "session_id": session_id,
            "user_id": user_obj_id,
            "status": 1,
            "message_count": 0,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        conv = await db.conversations.find_one({"_id": conv_id.inserted_id})
    
    user_message_id = await db.messages.insert_one({
        "conversation_id": session_id,
        "sender_type": "user",
        "content_type": content_type,
        "content": content,
        "media_url": media_url,
        "metadata": {},
        "created_at": datetime.utcnow()
    })
    
    await db.conversations.update_one(
        {"session_id": session_id},
        {
            "$inc": {"message_count": 1},
            "$set": {"updated_at": datetime.utcnow()}
        }
    )
    
    # 使用Ollama AI聊天
    reply_type = "text"
    reply_media = None
    
    try:
        ai_reply = await casual_chat.chat(content, session_id)
        
        # 检查是否需要生成文件
        file_info = casual_chat.parse_file_generation(ai_reply)
        if file_info and file_info.get('content'):
            file_type = file_info.get('file_type', '')
            filename = file_info.get('filename', f'document.{file_type}')
            file_content = file_info.get('content', '')
            
            download_url = None
            if file_type in ['ppt', 'word', 'excel']:
                try:
                    if file_type == 'ppt':
                        download_url = casual_chat.generate_pptx(file_content, filename)
                    elif file_type == 'word':
                        download_url = casual_chat.generate_docx(file_content, filename)
                    elif file_type == 'excel':
                        download_url = casual_chat.generate_xlsx(file_content, filename)
                    
                    if download_url:
                        reply_type = "file"
                        reply_media = {
                            "type": file_type,
                            "filename": filename,
                            "url": download_url,
                            "size": len(file_content)
                        }
                        ai_reply = f"📄 文件已生成：{filename}\n\n点击下方链接下载：\n{download_url}"
                except Exception as file_err:
                    print(f"File generation error: {file_err}")
                    
    except Exception as e:
        print(f"AI chat error: {e}")
        # 如果AI服务不可用，使用简单的回复
        if "你好" in content or "在" in content or "hi" in content.lower():
            ai_reply = "嗨~ 你好呀！😊 有什么想聊的吗？"
        elif any(k in content for k in ["电脑", "维修", "服务", "购买"]):
            ai_reply = "这个问题问得好！我们公司提供电脑销售、维修，耗材，网络和监控服务哦～有什么具体需要帮忙的吗？💪"
        else:
            ai_reply = "嗯嗯，收到！😄 你继续说，我听着呢～"
    
    ai_message_id = await db.messages.insert_one({
        "conversation_id": session_id,
        "sender_type": "ai",
        "content_type": reply_type,
        "content": ai_reply,
        "media_url": reply_media,
        "metadata": {"model": "ollama"},
        "created_at": datetime.utcnow()
    })
    
    await db.conversations.update_one(
        {"session_id": session_id},
        {"$set": {"updated_at": datetime.utcnow()}}
    )
    
    lead_info = None
    if user_obj_id:
        recent_topics = await db.conversation_topics.find(
            {"user_id": user_obj_id}
        ).sort("last_message_at", -1).limit(5).to_list(5)
        
        topic = None
        if recent_topics:
            for t in recent_topics:
                if _is_same_topic(content, t):
                    topic = t
                    break
        
        now = datetime.utcnow()
        user_msg_data = {
            "sender_type": "user",
            "content_type": content_type,
            "content": content,
            "media_url": media_url,
            "created_at": now.isoformat()
        }
        ai_msg_data = {
            "sender_type": "ai",
            "content_type": "text",
            "content": ai_reply,
            "media_url": None,
            "created_at": now.isoformat()
        }
        
        if topic:
            await db.conversation_topics.update_one(
                {"_id": topic["_id"]},
                {
                    "$push": {"messages": {"$each": [user_msg_data, ai_msg_data]}},
                    "$inc": {"message_count": 2},
                    "$set": {
                        "last_message_at": now,
                        "keywords": _extract_topic_keywords(topic.get("messages", []) + [user_msg_data, ai_msg_data])
                    }
                }
            )
        else:
            topic_name = _generate_topic_name(content, ai_reply)
            keywords = _extract_topic_keywords([user_msg_data, ai_msg_data])
            await db.conversation_topics.insert_one({
                "user_id": user_obj_id,
                "session_id": session_id,
                "topic": topic_name,
                "keywords": keywords,
                "summary": None,
                "messages": [user_msg_data, ai_msg_data],
                "message_count": 2,
                "last_message_at": now,
                "created_at": now
            })
        
        lead_info = None
        try:
            from ..services.lead_detector import lead_detector
            
            recent_msgs = await db.messages.find(
                {"conversation_id": session_id}
            ).sort("created_at", -1).limit(10).to_list(10)
            
            if len(recent_msgs) >= 3:
                analysis = lead_detector.analyze_conversation(
                    session_id, 
                    list(reversed(recent_msgs))
                )
                
                if analysis["intent_type"] != "other" or analysis["is_high_value"]:
                    lead_id = await lead_detector.create_lead_from_analysis(
                        analysis, user_obj_id
                    )
                    if lead_id:
                        lead_info = {
                            "lead_id": lead_id,
                            "intent_type": analysis["intent_type"],
                            "is_high_value": analysis["is_high_value"]
                        }
        except Exception as e:
            print(f"Lead detection error: {e}")
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "session_id": session_id,
            "user_message_id": str(user_message_id.inserted_id),
            "ai_message_id": str(ai_message_id.inserted_id),
            "reply": ai_reply,
            "reply_type": reply_type,
            "reply_media": reply_media,
            "need_register": need_register,
            "lead_info": lead_info,
            "created_at": datetime.utcnow().isoformat()
        }
    }


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str, db=Depends(get_database)):
    """获取对话历史"""
    messages = await db.messages.find(
        {"conversation_id": session_id}
    ).sort("created_at", 1).to_list(500)
    
    result = []
    for msg in messages:
        result.append({
            "id": str(msg["_id"]),
            "sender_type": msg["sender_type"],
            "content_type": msg.get("content_type", "text"),
            "content": msg["content"],
            "media_url": msg.get("media_url"),
            "created_at": msg["created_at"]
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": result
    }


@router.get("/topics")
async def get_conversation_topics(user_id: str = None, db=Depends(get_database)):
    """获取用户的历史话题"""
    query = {}
    if user_id:
        query["user_id"] = user_id
    
    topics = await db.conversation_topics.find(query).sort(
        "last_message_at", -1
    ).limit(50).to_list(50)
    
    result = []
    for topic in topics:
        result.append({
            "id": str(topic["_id"]),
            "topic": topic.get("topic", "未知话题"),
            "summary": topic.get("summary"),
            "keywords": topic.get("keywords", []),
            "message_count": topic.get("message_count", 0),
            "last_message_at": topic.get("last_message_at")
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": result
    }


@router.get("/topics/{topic_id}/messages")
async def get_topic_messages(topic_id: str, db=Depends(get_database)):
    """获取话题消息"""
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
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(topic["_id"]),
            "topic": topic.get("topic", "未知话题"),
            "summary": topic.get("summary"),
            "messages": topic.get("messages", [])
        }
    }


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传文件"""
    allowed_types = settings.upload_max_size
    
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in [".jpg", ".jpeg", ".png", ".gif", ".mp3", ".mp4", ".pdf", ".doc", ".docx"]:
        raise HTTPException(status_code=400, detail="不支持的文件类型")
    
    upload_dir = settings.upload_dir
    os.makedirs(upload_dir, exist_ok=True)
    
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    async with aiofiles.open(file_path, 'wb') as out_file:
        content = await file.read()
        if len(content) > settings.upload_max_size:
            raise HTTPException(status_code=400, detail="文件大小超过限制")
        await out_file.write(content)
    
    return {
        "code": 200,
        "msg": "上传成功",
        "data": {
            "filename": unique_filename,
            "url": f"/uploads/{unique_filename}",
            "content_type": file.content_type
        }
    }


@router.post("/quote")
async def generate_chat_quote(
    session_id: str,
    user_id: Optional[str] = None,
    db=Depends(get_database)
):
    """根据对话内容生成报价"""
    messages = await db.messages.find(
        {"conversation_id": session_id}
    ).sort("created_at", -1).limit(20).to_list(20)
    
    if len(messages) < 2:
        return {
            "code": 400,
            "msg": "对话消息不足，无法生成报价",
            "data": None
        }
    
    all_content = " ".join([m.get("content", "") for m in reversed(messages)])
    
    user = None
    customer_name = None
    contact_phone = None
    if user_id:
        try:
            user = await db.users.find_one({"_id": ObjectId(user_id)})
            if user:
                customer_name = user.get("nickname") or user.get("username")
                contact_phone = user.get("phone")
        except:
            pass
    
    try:
        from ..services.quote import quote_service
        quote = await quote_service.generate_quote_from_chat(
            content=all_content,
            customer_name=customer_name,
            contact_phone=contact_phone
        )
        
        if not quote:
            return {
                "code": 200,
                "msg": "未识别到产品或服务需求",
                "data": None
            }
        
        quote_id = await quote_service.save_quote(quote)
        
        items_text = "\n".join([
            f"{item['name']} x{item['quantity']} {item['unit']} = ¥{item['subtotal']:.2f}"
            for item in quote["items"]
        ])
        
        ai_reply = f"""好的，我已经为您生成了报价单！

**报价单号**: {quote['quote_no']}

**报价明细**:
{items_text}

**合计**: ¥{quote['total_amount']:.2f}

报价有效期7天。如需下单或有任何疑问，请告诉我！"""
        
        await db.messages.insert_one({
            "conversation_id": session_id,
            "sender_type": "ai",
            "content_type": "text",
            "content": ai_reply,
            "metadata": {"type": "quote", "quote_no": quote["quote_no"]},
            "created_at": datetime.utcnow()
        })
        
        return {
            "code": 200,
            "msg": "报价生成成功",
            "data": {
                "quote_no": quote["quote_no"],
                "items": quote["items"],
                "total_amount": quote["total_amount"],
                "expires_at": quote["expires_at"]
            }
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": f"报价生成失败: {str(e)}",
            "data": None
        }


@router.post("/transfer")
async def transfer_to_human(
    session_id: str,
    reason: str = "",
    user_id: Optional[str] = None,
    db=Depends(get_database)
):
    """请求转人工服务"""
    messages = await db.messages.find(
        {"conversation_id": session_id}
    ).sort("created_at", -1).limit(10).to_list(10)
    
    conversation = await db.conversations.find_one({"session_id": session_id})
    
    user_info = "匿名用户"
    if user_id:
        try:
            user = await db.users.find_one({"_id": ObjectId(user_id)})
            if user:
                user_info = user.get("nickname") or user.get("username", "匿名用户")
        except:
            pass
    
    recent_messages = [m.get("content", "")[:50] for m in reversed(messages[-5:])]
    
    title = f"用户 {user_info} 请求转人工"
    description = f"原因: {reason}\n\n最近对话:\n" + "\n".join(recent_messages)
    
    try:
        ticket_doc = {
            "ticket_no": f"TK{datetime.utcnow().strftime('%Y%m%d')}{str(uuid.uuid4())[-6:].upper()}",
            "ticket_type": "transfer",
            "title": title,
            "description": description,
            "priority": "medium",
            "status": "pending",
            "assigned_to": None,
            "conversation_id": session_id,
            "lead_id": None,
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
                title=title,
                description=description,
                priority="medium"
            )
        except Exception as e:
            print(f"Failed to send notification: {e}")
        
        return {
            "code": 200,
            "msg": "已提交转人工请求，请稍候",
            "data": {
                "ticket_no": ticket_doc["ticket_no"]
            }
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": f"转人工请求失败: {str(e)}",
            "data": None
        }


@router.post("/ticket")
async def create_chat_ticket(
    session_id: str,
    ticket_type: str = "custom",
    title: str = "",
    description: str = "",
    priority: str = "medium",
    user_id: Optional[str] = None,
    db=Depends(get_database)
):
    """在对话中创建工单"""
    user_info = "匿名用户"
    if user_id:
        try:
            user = await db.users.find_one({"_id": ObjectId(user_id)})
            if user:
                user_info = user.get("nickname") or user.get("username", "匿名用户")
        except:
            pass
    
    messages = await db.messages.find(
        {"conversation_id": session_id}
    ).sort("created_at", -1).limit(5).to_list(5)
    
    context = "\n".join([f"{m.get('sender_type')}: {m.get('content', '')[:100]}" for m in reversed(messages)])
    
    full_title = title or f"用户 {user_info} 的工单"
    full_description = description + f"\n\n---对话上下文---\n{context}" if description else f"---对话上下文---\n{context}"
    
    try:
        ticket_doc = {
            "ticket_no": f"TK{datetime.utcnow().strftime('%Y%m%d')}{str(uuid.uuid4())[-6:].upper()}",
            "ticket_type": ticket_type,
            "title": full_title,
            "description": full_description,
            "priority": priority,
            "status": "pending",
            "assigned_to": None,
            "conversation_id": session_id,
            "lead_id": None,
            "created_by": None,
            "handler_remark": "",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "resolved_at": None
        }
        
        result = await db.tickets.insert_one(ticket_doc)
        
        try:
            from ..services.notification import notification_service
            ticket_type_names = {
                "price_approval": "价格审批",
                "transfer": "转人工",
                "external_quote": "外部询价",
                "custom": "其他"
            }
            await notification_service.send_ticket_notification(
                ticket_no=ticket_doc["ticket_no"],
                ticket_type=ticket_type_names.get(ticket_type, "其他"),
                title=full_title,
                description=full_description[:200],
                priority=priority
            )
        except Exception as e:
            print(f"Failed to send notification: {e}")
        
        return {
            "code": 200,
            "msg": "工单已创建",
            "data": {
                "ticket_no": ticket_doc["ticket_no"]
            }
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": f"工单创建失败: {str(e)}",
            "data": None
        }


from fastapi.responses import FileResponse, Response
import os
from urllib.parse import quote

@router.get("/download/{filename}")
async def download_file(filename: str):
    """下载生成的文件"""
    from ..services.casual_chat import casual_chat
    from urllib.parse import unquote
    filename = unquote(filename)
    filepath = casual_chat.get_file_path(filename)
    if filepath and os.path.exists(filepath):
        with open(filepath, 'rb') as f:
            content = f.read()
        encoded_filename = quote(os.path.basename(filepath))
        return Response(
            content=content,
            media_type='application/octet-stream',
            headers={
                'Content-Disposition': f'attachment; filename="{encoded_filename}"; filename*=UTF-8\'\'{encoded_filename}',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'GET, OPTIONS',
                'Access-Control-Allow-Headers': '*',
            }
        )
    return {"code": 404, "msg": "文件不存在"}
