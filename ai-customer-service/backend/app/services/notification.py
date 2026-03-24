"""
通知服务

支持企业微信等通知渠道
"""
import httpx
from typing import Optional, List, Dict, Any
from datetime import datetime
from ..config import settings


class NotificationService:
    """通知服务"""
    
    def __init__(self):
        self.wecom_webhook_url = settings.wecom_webhook_url
        self.wecom_enabled = bool(self.wecom_webhook_url)
    
    async def send_wecom_message(
        self,
        content: str,
        mentioned_list: Optional[List[str]] = None
    ) -> bool:
        """发送企业微信消息"""
        if not self.wecom_enabled:
            print(f"WeCom not enabled, skipping notification: {content}")
            return False
        
        payload = {
            "msgtype": "text",
            "text": {
                "content": content,
                "mentioned_list": mentioned_list or []
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(
                    self.wecom_webhook_url,
                    json=payload
                )
                result = response.json()
                
                if result.get("errcode") == 0:
                    print(f"WeCom notification sent: {content[:50]}...")
                    return True
                else:
                    print(f"WeCom error: {result.get('errmsg')}")
                    return False
        except Exception as e:
            print(f"Failed to send WeCom notification: {e}")
            return False
    
    async def send_wecom_markdown(
        self,
        content: str,
        mentioned_list: Optional[List[str]] = None
    ) -> bool:
        """发送企业微信Markdown消息"""
        if not self.wecom_enabled:
            print(f"WeCom not enabled, skipping markdown notification")
            return False
        
        payload = {
            "msgtype": "markdown",
            "markdown": {
                "content": content
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(
                    self.wecom_webhook_url,
                    json=payload
                )
                result = response.json()
                
                if result.get("errcode") == 0:
                    return True
                else:
                    print(f"WeCom markdown error: {result.get('errmsg')}")
                    return False
        except Exception as e:
            print(f"Failed to send WeCom markdown: {e}")
            return False
    
    async def send_lead_notification(
        self,
        lead_no: str,
        intent_type: str,
        customer_name: str,
        demand: str
    ) -> bool:
        """发送新商机通知"""
        content = f"""🆕 新商机提醒

**商机编号**: {lead_no}
**意向类型**: {intent_type}
**客户姓名**: {customer_name}
**客户需求**: {demand[:100]}{'...' if len(demand) > 100 else ''}
**创建时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

请及时跟进处理！"""
        
        return await self.send_wecom_markdown(content)
    
    async def send_ticket_notification(
        self,
        ticket_no: str,
        ticket_type: str,
        title: str,
        description: str,
        priority: str = "normal"
    ) -> bool:
        """发送新工单通知"""
        priority_emoji = {"low": "⬇️", "normal": "📋", "high": "🔶", "urgent": "🔴"}.get(priority, "📋")
        
        content = f"""{priority_emoji} 新{priority}级工单

**工单编号**: {ticket_no}
**工单类型**: {ticket_type}
**工单标题**: {title}
**问题描述**: {description[:100]}{'...' if len(description) > 100 else ''}
**创建时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

请及时处理！"""
        
        return await self.send_wecom_markdown(content)
    
    async def send_ticket_assigned_notification(
        self,
        ticket_no: str,
        ticket_type: str,
        assignee_name: str
    ) -> bool:
        """发送工单分配通知"""
        content = f"""📋 工单分配提醒

**工单编号**: {ticket_no}
**工单类型**: {ticket_type}
**分配给**: {assignee_name}
**分配时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

请及时处理！"""
        
        return await self.send_wecom_message(content)
    
    async def send_price_approval_notification(
        self,
        order_no: str,
        product_name: str,
        original_price: float,
        discount_price: float,
        reason: str
    ) -> bool:
        """发送价格审批通知"""
        content = f"""💰 价格审批请求

**订单编号**: {order_no}
**产品名称**: {product_name}
**原价**: ¥{original_price:.2f}
**申请价**: ¥{discount_price:.2f}
**折扣**: {discount_price/original_price*100:.1f}%
**申请原因**: {reason}
**申请时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

请尽快审批！"""
        
        return await self.send_wecom_markdown(content)
    
    async def send_api_key_expiry_notification(
        self,
        provider: str,
        key_name: str,
        days_remaining: int
    ) -> bool:
        """发送API Key过期预警"""
        content = f"""⚠️ API Key 即将过期

**服务商**: {provider}
**Key名称**: {key_name}
**剩余天数**: {days_remaining}天
**提醒时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

请及时续费或更新！"""
        
        return await self.send_wecom_markdown(content)
    
    async def send_conversation_summary(
        self,
        session_id: str,
        topic: str,
        message_count: int,
        key_points: str
    ) -> bool:
        """发送对话摘要通知（高价值对话）"""
        content = f"""📊 高价值对话摘要

**会话ID**: {session_id}
**话题**: {topic}
**消息数**: {message_count}
**要点**: {key_points[:100]}{'...' if len(key_points) > 100 else ''}
**时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""
        
        return await self.send_wecom_markdown(content)


notification_service = NotificationService()
