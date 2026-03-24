"""
意图识别器模块

负责分析用户消息，识别用户的意图类型

支持的意图类型:
- chat: 闲聊（如你好、在吗）
- product_inquiry: 产品咨询（想买、价格）
- service_booking: 服务预约（预约、维修）
- complaint: 投诉反馈
- cooperation: 合作洽谈
- transfer_human: 转人工
- troubleshooting: 故障咨询
"""

from typing import Dict, List, Tuple, Any


class IntentClassifier:
    """
    意图分类器
    
    通过关键词匹配和规则识别用户意图，
    支持多轮对话中的意图跟踪
    
    Attributes:
        intent_keywords: 各意图类型的关键词映射
        intent_types: 意图类型定义
    """
    
    # 意图类型定义
    INTENT_TYPES = {
        "chat": {"name": "闲聊", "priority": 0},
        "product_inquiry": {"name": "产品咨询", "priority": 10},
        "service_booking": {"name": "服务预约", "priority": 20},
        "complaint": {"name": "投诉反馈", "priority": 30},
        "cooperation": {"name": "合作洽谈", "priority": 40},
        "troubleshooting": {"name": "故障咨询", "priority": 50},
        "transfer_human": {"name": "转人工", "priority": 100},
    }
    
    # 关键词映射表
    INTENT_KEYWORDS = {
        "chat": [
            "你好", "您好", "在吗", "嗨", "hi", "hello", "hey",
            "早上好", "下午好", "晚上好", "拜拜", "再见", "谢谢", "好的"
        ],
        "product_inquiry": [
            "想买", "要买", "购买", "有没有", "多少钱", "价格", "报价",
            "卖", "卖吗", "出售", "产品", "型号", "规格", "优惠"
        ],
        "service_booking": [
            "预约", "上门", "维修", "安装", "维护", "服务",
            "修一下", "帮我看看", "检查一下", "调试", "加粉"
        ],
        "complaint": [
            "不行", "坏了", "没用", "差", "投诉", "问题",
            "不满意", "太贵", "质量差", "不好", "垃圾"
        ],
        "cooperation": [
            "合作", "代理", "批发", "企业", "公司", "团购",
            "批量", "代理", "渠道", "经销商"
        ],
        "troubleshooting": [
            "故障", "坏了", "坏了", "不工作", "报错", "蓝屏",
            "死机", "卡", "慢", "打不开", "不打印", "不显示",
            "上不了网", "看不到", "连不上"
        ],
        "transfer_human": [
            "人工", "客服", "真人", "转人工", "有人吗",
            "人工服务", "我要投诉", "找人工"
        ]
    }
    
    # 业务类别关键词
    BUSINESS_KEYWORDS = {
        "computer": ["电脑", "笔记本", "台式机", "主机", "显示器", "显卡", "内存", "硬盘"],
        "consumable": ["墨盒", "硒鼓", "打印纸", "墨水", "碳粉", "耗材", "加粉"],
        "network": ["网络", "WiFi", "路由器", "网线", "上网"],
        "office": ["打印机", "复印机", "扫描仪", "投影仪", "碎纸机"],
        "security": ["监控", "摄像头", "录像机", "安防", "NVR"],
        "audio": ["音响", "音箱", "功放", "麦克风", "公共广播"],
        "document": ["标书", "方案", "表格", "排版", "打字", "复印", "名片"]
    }
    
    def __init__(self):
        """初始化意图分类器"""
        pass
    
    def classify(self, message: str, context: Dict = None) -> Dict[str, Any]:
        """
        识别用户消息的意图
        
        Args:
            message: 用户输入的消息
            context: 对话上下文（可选）
            
        Returns:
            返回字典包含:
            - intent: 识别的意图类型
            - intent_name: 意图名称
            - confidence: 置信度（0-1）
            - keywords_matched: 匹配的关键词
            - business_category: 识别到的业务类别
        """
        message_lower = message.lower().strip()
        matched_intents = []
        matched_keywords = []
        
        # 遍历各意图类型的关键词
        for intent_type, keywords in self.INTENT_KEYWORDS.items():
            for keyword in keywords:
                if keyword.lower() in message_lower:
                    matched_intents.append(intent_type)
                    matched_keywords.append(keyword)
                    break
        
        # 如果没有匹配任何意图，默认为闲聊
        if not matched_intents:
            return {
                "intent": "chat",
                "intent_name": "闲聊",
                "confidence": 0.5,
                "keywords_matched": [],
                "business_category": self._detect_business_category(message)
            }
        
        # 选择优先级最高的意图
        primary_intent = min(matched_intents, 
                           key=lambda x: self.INTENT_TYPES.get(x, {}).get("priority", 99))
        
        # 计算置信度
        confidence = min(len(matched_keywords) * 0.2 + 0.3, 0.95)
        
        return {
            "intent": primary_intent,
            "intent_name": self.INTENT_TYPES.get(primary_intent, {}).get("name", "未知"),
            "confidence": confidence,
            "keywords_matched": list(set(matched_keywords)),
            "business_category": self._detect_business_category(message)
        }
    
    def _detect_business_category(self, message: str) -> str:
        """
        检测消息涉及的业务类别
        
        Args:
            message: 用户消息
            
        Returns:
            业务类别ID，如果未识别到返回None
        """
        message_lower = message.lower()
        
        for category, keywords in self.BUSINESS_KEYWORDS.items():
            for keyword in keywords:
                if keyword.lower() in message_lower:
                    return category
        
        return None
    
    def extract_entities(self, message: str, intent: str) -> Dict[str, Any]:
        """
        从消息中提取实体信息
        
        根据意图类型，提取相关的实体信息，如：
        - 产品名称
        - 品牌
        - 型号
        - 数量
        - 预算
        
        Args:
            message: 用户消息
            intent: 识别到的意图
            
        Returns:
            提取的实体信息字典
        """
        entities = {
            "products": [],      # 产品相关
            "brands": [],       # 品牌
            "models": [],       # 型号
            "quantity": None,    # 数量
            "budget": None,      # 预算
            "location": None,   # 位置
        }
        
        message_lower = message.lower()
        
        # 提取数量
        import re
        quantity_match = re.search(r'(\d+)\s*(个|台|套|份|次)', message)
        if quantity_match:
            entities["quantity"] = int(quantity_match.group(1))
        
        # 提取预算
        budget_match = re.search(r'(\d+)\s*(元|块|千|万)', message)
        if budget_match:
            amount = int(budget_match.group(1))
            if budget_match.group(2) == "千":
                amount *= 1000
            elif budget_match.group(2) == "万":
                amount *= 10000
            entities["budget"] = amount
        
        # 提取品牌
        brands = ["HP", "惠普", "联想", "Dell", "戴尔", "得力", "兄弟", "佳能", "爱普生",
                  "华为", "TP-LINK", "海康", "海康威视", "大华", "小米"]
        for brand in brands:
            if brand.lower() in message_lower:
                entities["brands"].append(brand)
        
        # 根据意图提取产品关键词
        if intent == "product_inquiry" or intent == "service_booking":
            # 打印机相关
            if any(k in message_lower for k in ["打印机", "打印"]):
                entities["products"].append("打印机")
            if any(k in message_lower for k in ["硒鼓", "墨盒", "墨粉", "耗材"]):
                entities["products"].append("耗材")
            if any(k in message_lower for k in ["电脑", "主机"]):
                entities["products"].append("电脑")
            if any(k in message_lower for k in ["监控", "摄像头"]):
                entities["products"].append("监控")
            if any(k in message_lower for k in ["路由器", "WiFi"]):
                entities["products"].append("网络设备")
        
        return entities


def classify_intent(message: str, context: Dict = None) -> Dict[str, Any]:
    """
    便捷函数：识别意图
    
    Args:
        message: 用户消息
        context: 上下文
        
    Returns:
        意图识别结果
    """
    classifier = IntentClassifier()
    return classifier.classify(message, context)
