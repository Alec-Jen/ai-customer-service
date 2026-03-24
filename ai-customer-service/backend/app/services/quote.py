"""
报价服务

根据用户需求生成产品/服务报价
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
from ..core.database import get_database


class QuoteService:
    """报价服务"""
    
    PRICING_RULES = {
        "product": {
            "markup_rate": 0.15,
            "min_margin": 50
        },
        "service": {
            "hourly_rate": 100,
            "min_charge": 100,
            "travel_rate": 50
        }
    }
    
    def __init__(self):
        self.db = None
    
    def _get_db(self):
        if self.db is None:
            self.db = get_database()
        return self.db
    
    async def search_products(
        self,
        keyword: str,
        category: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """搜索商品"""
        db = self._get_db()
        
        query = {"status": 1}
        if keyword:
            query["$or"] = [
                {"name": {"$regex": keyword, "$options": "i"}},
                {"description": {"$regex": keyword, "$options": "i"}},
                {"keywords": {"$regex": keyword, "$options": "i"}}
            ]
        if category:
            query["category"] = category
        
        products = await db.products.find(query).limit(limit).to_list(limit)
        
        return [{
            "id": str(p["_id"]),
            "name": p.get("name"),
            "sku": p.get("sku"),
            "category": p.get("category"),
            "price": p.get("price", 0),
            "stock": p.get("stock", 0),
            "unit": p.get("unit", "个"),
            "description": p.get("description", "")[:100]
        } for p in products]
    
    async def search_services(
        self,
        keyword: str,
        category: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """搜索服务"""
        db = self._get_db()
        
        query = {"status": 1}
        if keyword:
            query["$or"] = [
                {"name": {"$regex": keyword, "$options": "i"}},
                {"description": {"$regex": keyword, "$options": "i"}}
            ]
        if category:
            query["category"] = category
        
        services = await db.services.find(query).limit(limit).to_list(limit)
        
        return [{
            "id": str(s["_id"]),
            "name": s.get("name"),
            "code": s.get("code"),
            "category": s.get("category"),
            "price": s.get("price", 0),
            "unit": s.get("unit", "次"),
            "description": s.get("description", "")[:100]
        } for s in services]
    
    async def generate_quote(
        self,
        items: List[Dict[str, Any]],
        customer_name: Optional[str] = None,
        contact_phone: Optional[str] = None,
        remark: Optional[str] = None
    ) -> Dict[str, Any]:
        """生成报价单"""
        now = datetime.utcnow()
        quote_no = f"QT{now.strftime('%Y%m%d')}{str(uuid.uuid4())[-6:].upper()}"
        
        quote_items = []
        total_amount = 0
        
        for item in items:
            item_type = item.get("type", "product")
            item_id = item.get("id")
            quantity = item.get("quantity", 1)
            
            if item_type == "product" and item_id:
                product = await self.db.products.find_one({"_id": item_id})
                if product:
                    unit_price = product.get("price", 0)
                    name = product.get("name")
                    unit = product.get("unit", "个")
                else:
                    unit_price = item.get("price", 0)
                    name = item.get("name", "未知商品")
                    unit = item.get("unit", "个")
            elif item_type == "service" and item_id:
                service = await self.db.services.find_one({"_id": item_id})
                if service:
                    unit_price = service.get("price", 0)
                    name = service.get("name")
                    unit = service.get("unit", "次")
                else:
                    unit_price = item.get("price", 0)
                    name = item.get("name", "未知服务")
                    unit = item.get("unit", "次")
            else:
                unit_price = item.get("price", 0)
                name = item.get("name", "未命名项目")
                unit = item.get("unit", "个")
            
            subtotal = unit_price * quantity
            total_amount += subtotal
            
            quote_items.append({
                "type": item_type,
                "id": item_id,
                "name": name,
                "quantity": quantity,
                "unit": unit,
                "unit_price": unit_price,
                "subtotal": subtotal
            })
        
        discount = items[0].get("discount", 0) if items else 0
        discount_amount = total_amount * discount if discount > 0 else 0
        final_amount = total_amount - discount_amount
        
        quote = {
            "quote_no": quote_no,
            "customer_name": customer_name,
            "contact_phone": contact_phone,
            "items": quote_items,
            "subtotal": total_amount,
            "discount": discount,
            "discount_amount": discount_amount,
            "total_amount": final_amount,
            "remark": remark or "",
            "valid_days": 7,
            "created_at": now,
            "expires_at": datetime.fromtimestamp(now.timestamp() + 7 * 86400),
            "status": "pending"
        }
        
        return quote
    
    async def save_quote(self, quote: Dict[str, Any]) -> str:
        """保存报价单到数据库"""
        db = self._get_db()
        result = await db.quotes.insert_one(quote)
        return str(result.inserted_id)
    
    async def create_order_from_quote(
        self,
        quote_no: str,
        customer_name: Optional[str] = None,
        contact_phone: Optional[str] = None,
        address: Optional[str] = None,
        remark: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """从报价单创建订单"""
        db = self._get_db()
        
        quote = await db.quotes.find_one({"quote_no": quote_no})
        if not quote:
            return None
        
        if quote.get("status") == "expired":
            return None
        
        now = datetime.utcnow()
        order_no = f"ORD{now.strftime('%Y%m%d')}{str(uuid.uuid4())[-6:].upper()}"
        
        order_type = "mixed"
        if quote.get("items"):
            types = set(item.get("type") for item in quote["items"])
            if types == {"product"}:
                order_type = "product"
            elif types == {"service"}:
                order_type = "service"
        
        order_doc = {
            "order_no": order_no,
            "quote_no": quote_no,
            "order_type": order_type,
            "user_id": None,
            "customer_name": customer_name or quote.get("customer_name"),
            "contact_phone": contact_phone or quote.get("contact_phone"),
            "address": address or "",
            "items": quote.get("items", []),
            "total_amount": quote.get("total_amount", 0),
            "status": "pending",
            "remark": remark or "",
            "created_at": now,
            "updated_at": now
        }
        
        result = await db.orders.insert_one(order_doc)
        
        await db.quotes.update_one(
            {"quote_no": quote_no},
            {"$set": {"status": "converted", "converted_at": now}}
        )
        
        return {
            "id": str(result.inserted_id),
            "order_no": order_no,
            "total_amount": order_doc["total_amount"]
        }
    
    def _extract_product_from_text(self, content: str) -> List[Dict[str, Any]]:
        """从文本中提取产品需求"""
        items = []
        content_lower = content.lower()
        
        product_mapping = {
            "电脑": ["电脑", "笔记本", "台式机", "主机"],
            "打印机": ["打印机", "打印", "复印机"],
            "显示器": ["显示器", "屏幕", "监视器"],
            "路由器": ["路由器", "路由"],
            "交换机": ["交换机", "交换"],
            "摄像头": ["摄像头", "监控", "摄像机"],
            "键盘鼠标": ["键盘", "鼠标", "键鼠"],
            "U盘": ["U盘", "优盘", "USB"],
            "移动硬盘": ["移动硬盘", "硬盘"]
        }
        
        for product, keywords in product_mapping.items():
            for keyword in keywords:
                if keyword in content_lower:
                    quantity = 1
                    for q_word in ["一台", "两台", "三台", "四台", "五台", "一台", "一套", "一个", "一台"]:
                        if q_word in content:
                            q_map = {"一": 1, "两": 2, "三": 3, "四": 4, "五": 5, "半": 0.5}
                            q = q_map.get(q_word[0], 1)
                            if q_word.endswith("台") or q_word.endswith("个") or q_word.endswith("套"):
                                quantity = q
                            break
                    
                    items.append({
                        "type": "product",
                        "name": product,
                        "quantity": quantity
                    })
                    break
        
        return items
    
    def _extract_service_from_text(self, content: str) -> List[Dict[str, Any]]:
        """从文本中提取服务需求"""
        items = []
        content_lower = content.lower()
        
        service_mapping = {
            "上门安装": ["安装"],
            "上门维修": ["维修", "修理"],
            "网络调试": ["调试", "网络调试"],
            "系统重装": ["重装", "装系统"],
            "数据恢复": ["恢复", "数据恢复"],
            "清洁保养": ["清洁", "保养"]
        }
        
        for service, keywords in service_mapping.items():
            for keyword in keywords:
                if keyword in content_lower:
                    items.append({
                        "type": "service",
                        "name": service,
                        "quantity": 1
                    })
                    break
        
        return items
    
    async def generate_quote_from_chat(
        self,
        content: str,
        customer_name: Optional[str] = None,
        contact_phone: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """从对话内容生成报价"""
        product_items = self._extract_product_from_text(content)
        service_items = self._extract_service_from_text(content)
        
        if not product_items and not service_items:
            return None
        
        all_items = product_items + service_items
        
        quote = await self.generate_quote(
            items=all_items,
            customer_name=customer_name,
            contact_phone=contact_phone
        )
        
        return quote


quote_service = QuoteService()
