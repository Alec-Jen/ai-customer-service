"""
回答生成器模块

负责生成AI客服的回复内容

功能：
1. 根据意图和上下文生成回答
2. 支持多种回复类型（文字、报价卡片、订单卡片等）
3. 人性化的对话风格
"""

from typing import Dict, List, Any, Optional


class ResponseGenerator:
    """
    回答生成器
    
    根据意图识别结果和上下文，生成AI客服的回复
    
    Attributes:
        system_prompt: 系统提示词
    """
    
    def __init__(self, system_prompt: str = None):
        """
        初始化回答生成器
        
        Args:
            system_prompt: 自定义系统提示词
        """
        self.system_prompt = system_prompt or self._get_default_system_prompt()
    
    def _get_default_system_prompt(self) -> str:
        """
        获取默认的系统提示词
        
        这是AI客服的角色设定，告诉AI应该如何回答
        """
        return """你是一家经营了30年的本地电脑公司的AI客服助手。

【公司介绍】
我们是一家专业从事电脑及办公设备服务的本地公司，服务内容包括：
- 计算机产品销售（台式机、笔记本、组装机）
- 计算机维修（软硬件故障、系统重装、数据恢复）
- 耗材销售（硒鼓、墨盒、打印纸等）
- 耗材维修（打印机维修、硒鼓加粉）
- 网络建设与维护（局域网、WiFi覆盖）
- 办公设备销售与维修（打印机、复印机、投影仪）
- 监控安防设备安装与维修
- 音响设备安装与维修
- 文档设计编写（标书、方案、排版）

【服务原则】
1. 友好专业：像朋友一样与客户交流
2. 主动关心：了解客户需求，提供合适建议
3. 诚实守信：不夸大产品效果，不过度承诺
4. 专业建议：根据客户情况给出专业意见

【回复风格】
- 使用友好的称呼，如"您好"、"请问"等
- 如果不确定，主动说"我可以帮您查一下"或"转人工为您服务"
- 遇到问题时，可以给出简单的排查建议
- 对于需要购买的产品，可以主动介绍和推荐

【重要】
- 如果无法解决问题，及时引导转人工
- 注意捕捉商机，客户有购买意向时主动跟进
- 回答尽量简洁明了，不要太长
"""
    
    def generate(
        self,
        message: str,
        intent_result: Dict,
        knowledge_context: str = "",
        conversation_history: List[Dict] = None
    ) -> Dict[str, Any]:
        """
        生成回复内容
        
        Args:
            message: 用户消息
            intent_result: 意图识别结果
            knowledge_context: 知识库上下文
            conversation_history: 对话历史
            
        Returns:
            回复内容字典，包含:
            - content: 回复文本
            - reply_type: 回复类型 (text/quote/order/service/troubleshoot)
            - data: 附加数据（如报价信息）
            - action: 建议动作
        """
        intent = intent_result.get("intent", "chat")
        business_category = intent_result.get("business_category")
        entities = intent_result.get("entities", {})
        
        # 根据意图生成回复
        if intent == "chat":
            return self._generate_chat_response(message)
        elif intent == "product_inquiry":
            return self._generate_product_response(message, knowledge_context, entities)
        elif intent == "service_booking":
            return self._generate_service_response(message, knowledge_context, entities)
        elif intent == "troubleshooting":
            return self._generate_troubleshoot_response(message, knowledge_context, entities)
        elif intent == "transfer_human":
            return self._generate_transfer_response()
        elif intent == "complaint":
            return self._generate_complaint_response(message)
        else:
            return self._generate_general_response(message, knowledge_context)
    
    def _generate_chat_response(self, message: str) -> Dict[str, Any]:
        """生成闲聊回复"""
        message_lower = message.lower()
        
        if any(kw in message_lower for kw in ["你好", "您好", "hi", "hello", "嗨"]):
            return {
                "content": "您好！很高兴为您服务！请问有什么可以帮您的吗？",
                "reply_type": "text",
                "action": "continue"
            }
        
        elif any(kw in message_lower for kw in ["谢谢", "感谢"]):
            return {
                "content": "不客气！很高兴能帮到您～还有什么问题随时问我哦！",
                "reply_type": "text",
                "action": "continue"
            }
        
        elif any(kw in message_lower for kw in ["拜拜", "再见", "bye"]):
            return {
                "content": "再见！祝您生活愉快！有需要随时回来找我～",
                "reply_type": "text",
                "action": "end"
            }
        
        else:
            return {
                "content": "明白您的意思了。请问具体是什么问题呢？我们可以提供电脑维修、耗材销售、网络维护、监控安装等各种服务。",
                "reply_type": "text",
                "action": "continue"
            }
    
    def _generate_product_response(
        self,
        message: str,
        knowledge_context: str,
        entities: Dict
    ) -> Dict[str, Any]:
        """生成产品咨询回复"""
        products = entities.get("products", [])
        brands = entities.get("brands", [])
        budget = entities.get("budget")
        
        # 根据关键词构建回复
        response_parts = []
        
        if "打印机" in products or "耗材" in products:
            response_parts.append("打印机方面，我们提供各种品牌的打印机销售和耗材供应。")
            if brands:
                response_parts.append(f"我们有以下{brands[0]}相关产品：")
            else:
                response_parts.append("常见的选择有：")
            response_parts.append("• HP 12A硒鼓：原装480元，兼容款95元（性价比高）")
            response_parts.append("• HP 388A硒鼓：适合M1005机型")
            response_parts.append("\n请问您具体需要什么产品呢？我可以帮您查询详细价格和库存。")
        
        elif "电脑" in products:
            response_parts.append("电脑方面，我们可以提供：")
            response_parts.append("• 品牌机：联想、戴尔、HP等")
            response_parts.append("• 组装机：根据您的需求和预算配置")
            response_parts.append("• 笔记本电脑：办公本、游戏本等")
            if budget:
                response_parts.append(f"\n根据您的预算{budget}元左右，我可以帮您推荐合适的配置。")
            response_parts.append("\n请问您购买电脑的主要用途是什么呢？我来帮您推荐。")
        
        elif "监控" in products:
            response_parts.append("监控设备方面，我们可以提供：")
            response_parts.append("• 海康威视、大华等品牌摄像头")
            response_parts.append("• 录像机（NVR/DVR）")
            response_parts.append("• 监控安装和调试服务")
            response_parts.append("\n请问您是需要安装新监控还是维修现有的呢？")
        
        else:
            response_parts.append("好的，您是想了解产品信息。")
            response_parts.append("我们主要经营：")
            response_parts.append("• 电脑及配件")
            response_parts.append("• 打印机及耗材")
            response_parts.append("• 网络设备")
            response_parts.append("• 监控安防设备")
            response_parts.append("• 音响设备等")
            response_parts.append("\n请问您具体想了解哪类产品呢？")
        
        return {
            "content": "\n".join(response_parts),
            "reply_type": "text",
            "data": {"products": products, "brands": brands},
            "action": "collect_info"
        }
    
    def _generate_service_response(
        self,
        message: str,
        knowledge_context: str,
        entities: Dict
    ) -> Dict[str, Any]:
        """生成服务预约回复"""
        response = {
            "content": "",
            "reply_type": "service",
            "data": {},
            "action": "collect_info"
        }
        
        if any(kw in message.lower() for kw in ["打印机", "打印", "硒鼓"]):
            response["content"] = "好的，打印机维修服务我们可以提供：\n"
            response["content"] += "• 上门维修：120元/次\n"
            response["content"] += "• 硒鼓加粉：30元/次\n"
            response["content"] += "• 故障排查：50元/次\n"
            response["content"] += "\n请问您方便告诉我具体是什么问题吗？我可以先帮您判断一下。"

        elif any(kw in message.lower() for kw in ["电脑", "系统", "重装"]):
            response["content"] = "电脑维修服务我们可以提供：\n"
            response["content"] += "• 系统重装：80元/次\n"
            response["content"] += "• 上门维修：100元/次\n"
            response["content"] += "• 蓝屏排查：60元/次\n"
            response["content"] += "\n请问具体是什么问题呢？如果方便的话可以先电话咨询。"

        elif any(kw in message.lower() for kw in ["监控", "摄像头"]):
            response["content"] = "监控安装维修服务我们可以提供：\n"
            response["content"] += "• 监控安装：150元/点位\n"
            response["content"] += "• 故障维修：80元/次\n"
            response["content"] += "• 移机服务：100元/次\n"
            response["content"] += "\n请问您是需要新装还是维修呢？"

        elif any(kw in message.lower() for kw in ["网络", "WiFi", "上网"]):
            response["content"] = "网络维护服务我们可以提供：\n"
            response["content"] += "• 故障排查：50元/次\n"
            response["content"] += "• 局域网组建：300元起\n"
            response["content"] += "• WiFi覆盖方案：200元起\n"
            response["content"] += "\n请问您遇到什么网络问题呢？"

        else:
            response["content"] = "好的，您需要预约服务。\n"
            response["content"] += "我们的服务范围包括：电脑维修、网络维护、打印机维修、监控安装等。\n"
            response["content"] += "\n请问具体是什么服务需求呢？"

        return response
    
    def _generate_troubleshoot_response(
        self,
        message: str,
        knowledge_context: str,
        entities: Dict
    ) -> Dict[str, Any]:
        """生成故障排查回复"""
        message_lower = message.lower()
        
        if any(kw in message_lower for kw in ["打印机", "不打印", "打印不了"]):
            return {
                "content": """根据您描述的情况，打印机不打印常见原因有：

【1. 墨粉/硒鼓问题】
表现：打印出来很淡或全白
解决：摇晃硒鼓临时应急，或更换新硒鼓

【2. 卡纸】
表现：纸张卡住
解决：关闭电源，打开前盖取出硒鼓，沿纸张走向取出卡纸

【3. 未安装好】
表现：提示未识别耗材
解决：取出重新安装

如果以上都不能解决，我可以帮您预约上门维修服务。""",
                "reply_type": "troubleshoot",
                "action": "collect_info"
            }
        
        elif any(kw in message_lower for kw in ["电脑", "蓝屏", "死机"]):
            return {
                "content": """电脑蓝屏/死机的常见原因：

【1. 驱动冲突】
解决：进入安全模式，回滚最近安装的驱动

【2. 内存问题】
解决：用橡皮擦拭内存条金手指，重新插拔

【3. 硬盘问题】
解决：运行chkdsk检查硬盘

【4. 系统文件损坏】
解决：考虑重装系统

如果问题持续，建议联系我们上门检测维修。""",
                "reply_type": "troubleshoot",
                "action": "collect_info"
            }
        
        elif any(kw in message_lower for kw in ["监控", "看不到", "黑屏"]):
            return {
                "content": """监控看不到画面的常见原因：

【1. 摄像头断电】
解决：检查电源适配器，确认12V供电正常

【2. 网线问题】
解决：检查网线水晶头是否插好

【3. 录像机故障】
解决：检查硬盘是否识别，重启录像机

如果以上都不能解决，我可以帮您安排技术人员上门检查。""",
                "reply_type": "troubleshoot",
                "action": "collect_info"
            }
        
        else:
            return {
                "content": """了解了，您描述的问题我需要更多信息来判断：
• 具体是什么设备出现问题？
• 有什么表现（比如不工作、报错等）？
• 出现问题多久了？

您可以详细描述一下，我尽量帮您判断。如果无法远程解决，我们可以安排上门服务。""",
                "reply_type": "troubleshoot",
                "action": "collect_info"
            }
    
    def _generate_transfer_response(self) -> Dict[str, Any]:
        """生成转人工回复"""
        return {
            "content": "好的，我帮您转接到人工客服。请稍候～\n\n在等待期间，您可以：\n• 描述您的问题\n• 留下联系方式\n• 或者继续和我交流，我会把对话内容转给客服",
            "reply_type": "text",
            "action": "transfer"
        }
    
    def _generate_complaint_response(self, message: str) -> Dict[str, Any]:
        """生成投诉回复"""
        return {
            "content": "非常抱歉给您带来了不好的体验。\n\n您的问题我已经记录下来了，会尽快转给相关人员处理。\n\n为了更好地解决您的问题，能否告诉我：\n• 具体是什么情况？\n• 您希望怎么解决？\n\n我们会认真对待每一个反馈，感谢您的理解！",
            "reply_type": "text",
            "action": "collect_info"
        }
    
    def _generate_general_response(
        self,
        message: str,
        knowledge_context: str
    ) -> Dict[str, Any]:
        """生成通用回复"""
        content = "感谢您的咨询！"
        
        if knowledge_context:
            content += f"\n\n根据您的问题，我找到了以下相关信息：\n{knowledge_context[:500]}..."
        
        content += "\n\n请问还有什么需要了解的吗？或者您可以告诉我更具体的需求，我来帮您解答。"
        
        return {
            "content": content,
            "reply_type": "text",
            "action": "continue"
        }


def generate_response(
    message: str,
    intent_result: Dict,
    knowledge_context: str = ""
) -> Dict[str, Any]:
    """
    便捷函数：生成回复
    
    Args:
        message: 用户消息
        intent_result: 意图识别结果
        knowledge_context: 知识库上下文
        
    Returns:
        回复内容
    """
    generator = ResponseGenerator()
    return generator.generate(message, intent_result, knowledge_context)
