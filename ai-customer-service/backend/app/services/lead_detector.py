"""
商机检测服务

从对话中识别和提取商机
"""
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from ..core.database import get_database


class LeadDetector:
    """商机检测器"""
    
    INTENT_PATTERNS = {
        "product_inquiry": {
            "keywords": ["想买", "要买", "购买", "多少钱", "价格", "报价", "有卖", "哪里买", "推荐"],
            "weight": 1.0
        },
        "service_booking": {
            "keywords": ["预约", "上门", "维修", "安装", "调试", "清理", "服务", "派人"],
            "weight": 1.0
        },
        "cooperation": {
            "keywords": ["合作", "代理", "批发", "加盟", "企业采购", "批量", "长期合作"],
            "weight": 1.2
        },
        "price_quote": {
            "keywords": ["报价", "多少钱", "价格多少", "怎么卖", "批发价", "优惠", "折扣"],
            "weight": 0.8
        }
    }
    
    HIGH_VALUE_KEYWORDS = [
        "企业", "公司", "学校", "医院", "政府", "批量", "很多",
        "办公室", "会议室", "教室", "门店", "仓库", "工厂",
        "装修", "新开", "开业", "搬迁", "升级", "更新"
    ]
    
    CONTACT_PATTERNS = [
        r"电话[是为:]?\s*(\d{7,11})",
        r"手机[是为:]?\s*(\d{11})",
        r"联系[是为:]?\s*(\d{7,11})",
        r"打\s*(\d{7,11})",
        r"微信[是为:]?\s*([a-zA-Z0-9_]{6,20})",
        r"微信号[是为:]?\s*([a-zA-Z0-9_]{6,20})",
        r"(\d{11})",
    ]
    
    def __init__(self):
        self.db = None
    
    def _get_db(self):
        if self.db is None:
            self.db = get_database()
        return self.db
    
    def extract_intent(self, content: str) -> Tuple[str, float]:
        """
        从消息内容提取意图类型
        
        Returns:
            (intent_type, confidence)
        """
        content_lower = content.lower()
        scores = {}
        
        for intent, config in self.INTENT_PATTERNS.items():
            score = 0
            matched_keywords = []
            
            for keyword in config["keywords"]:
                if keyword.lower() in content_lower:
                    score += config["weight"]
                    matched_keywords.append(keyword)
            
            if matched_keywords:
                scores[intent] = score
        
        if not scores:
            return "other", 0.0
        
        best_intent = max(scores.items(), key=lambda x: x[1])
        return best_intent[0], min(best_intent[1], 1.0)
    
    def extract_contact_info(self, content: str) -> Dict[str, Optional[str]]:
        """提取联系方式"""
        import re
        
        phone = None
        wechat = None
        
        for pattern in self.CONTACT_PATTERNS:
            matches = re.findall(pattern, content)
            for match in matches:
                if len(match) == 11 and match.startswith(("1", "2")):
                    phone = match
                elif len(match) >= 6:
                    wechat = match
        
        return {
            "phone": phone,
            "wechat": wechat
        }
    
    def extract_demand_keywords(self, content: str) -> List[str]:
        """提取需求关键词"""
        keywords = []
        
        product_keywords = {
            "电脑": ["电脑", "笔记本", "台式机", "主机", "显示器", "PC"],
            "打印机": ["打印机", "打印", "复印机", "一体机"],
            "网络设备": ["路由器", "交换机", "AP", "网络"],
            "监控设备": ["监控", "摄像头", "安防", "录像机"],
            "办公设备": ["投影仪", "扫描仪", "碎纸机", "考勤机"],
            "耗材": ["硒鼓", "墨盒", "纸张", "墨水", "色带"],
        }
        
        service_keywords = {
            "维修": ["维修", "修理", "坏了", "故障", "问题"],
            "安装": ["安装", "装", "调试"],
            "网络": ["网络", "WiFi", "布线", "网线"],
        }
        
        content_lower = content.lower()
        
        for category, words in product_keywords.items():
            for word in words:
                if word.lower() in content_lower:
                    keywords.append(category)
                    break
        
        for category, words in service_keywords.items():
            for word in words:
                if word.lower() in content_lower:
                    keywords.append(f"{category}服务")
                    break
        
        return list(set(keywords))
    
    def is_high_value_lead(self, content: str, intent_type: str) -> bool:
        """判断是否为高价值商机"""
        content_lower = content.lower()
        
        for keyword in self.HIGH_VALUE_KEYWORDS:
            if keyword in content_lower:
                return True
        
        if intent_type in ["cooperation", "service_booking"]:
            return True
        
        if any(word in content_lower for word in ["批量", "多台", "很多", "大量"]):
            return True
        
        return False
    
    def analyze_conversation(
        self,
        session_id: str,
        messages: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """分析对话提取商机信息"""
        all_content = " ".join([m.get("content", "") for m in messages])
        
        user_messages = [m for m in messages if m.get("sender_type") == "user"]
        
        intent, confidence = self.extract_intent(all_content)
        
        contact_info = self.extract_contact_info(all_content)
        
        demand_keywords = self.extract_demand_keywords(all_content)
        
        is_high_value = self.is_high_value_lead(all_content, intent)
        
        topic_keywords = []
        if user_messages:
            latest_msg = user_messages[-1].get("content", "")
            for word in ["电脑", "打印", "监控", "网络", "维修", "安装"]:
                if word in latest_msg:
                    topic_keywords.append(word)
        
        return {
            "session_id": session_id,
            "intent_type": intent,
            "intent_confidence": confidence,
            "contact_phone": contact_info["phone"],
            "contact_wechat": contact_info["wechat"],
            "demand_keywords": demand_keywords,
            "demand_summary": self._summarize_demand(all_content),
            "is_high_value": is_high_value,
            "topic_keywords": topic_keywords,
            "message_count": len(messages),
            "user_message_count": len(user_messages)
        }
    
    def _summarize_demand(self, content: str) -> str:
        """总结需求"""
        content = content.strip()
        
        if len(content) <= 100:
            return content
        
        sentences = content.split("。")
        if len(sentences) > 2:
            return sentences[0] + "。" + sentences[1][:50] + "..."
        
        return content[:100] + "..."
    
    async def create_lead_from_analysis(
        self,
        analysis: Dict[str, Any],
        user_id: Optional[str] = None,
        customer_name: Optional[str] = None
    ) -> Optional[str]:
        """从分析结果创建商机"""
        if analysis["intent_type"] == "other" and analysis["intent_confidence"] < 0.3:
            return None
        
        db = self._get_db()
        
        existing = await db.leads.find_one({
            "conversation_id": analysis["session_id"],
            "status": {"$in": ["new", "contacted"]}
        })
        
        if existing:
            return str(existing["_id"])
        
        import uuid
        now = datetime.utcnow()
        lead_no = f"LD{now.strftime('%Y%m%d')}{str(uuid.uuid4())[-6:].upper()}"
        
        lead_doc = {
            "lead_no": lead_no,
            "intent_type": analysis["intent_type"],
            "customer_name": customer_name,
            "contact_phone": analysis["contact_phone"],
            "demand": analysis["demand_summary"],
            "source": "web",
            "conversation_id": analysis["session_id"],
            "order_id": None,
            "status": "new",
            "assigned_to": None,
            "remark": f"需求关键词: {', '.join(analysis['demand_keywords'])}",
            "estimated_amount": 0.0,
            "is_high_value": analysis["is_high_value"],
            "created_at": now,
            "updated_at": now
        }
        
        result = await db.leads.insert_one(lead_doc)
        
        try:
            from ..services.notification import notification_service
            intent_names = {
                "product_inquiry": "产品咨询",
                "service_booking": "服务预约",
                "cooperation": "合作洽谈",
                "price_quote": "价格询价",
                "other": "其他"
            }
            await notification_service.send_lead_notification(
                lead_no=lead_no,
                intent_type=intent_names.get(analysis["intent_type"], "其他"),
                customer_name=customer_name or "匿名用户",
                demand=analysis["demand_summary"]
            )
        except Exception as e:
            print(f"Failed to send lead notification: {e}")
        
        return str(result.inserted_id)
    
    async def detect_and_create_lead(
        self,
        session_id: str,
        user_id: Optional[str] = None,
        customer_name: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """检测并创建商机"""
        db = self._get_db()
        
        messages_cursor = db.messages.find(
            {"conversation_id": session_id}
        ).sort("created_at", 1)
        
        messages = await messages_cursor.to_list(100)
        
        if len(messages) < 2:
            return None
        
        analysis = self.analyze_conversation(session_id, messages)
        
        if analysis["intent_type"] == "other" and analysis["intent_confidence"] < 0.3:
            return None
        
        lead_id = await self.create_lead_from_analysis(
            analysis, user_id, customer_name
        )
        
        if lead_id:
            return {
                "lead_id": lead_id,
                "analysis": analysis
            }
        
        return None


lead_detector = LeadDetector()
