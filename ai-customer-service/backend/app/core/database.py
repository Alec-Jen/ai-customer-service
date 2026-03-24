from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
from ..config import settings


class Database:
    """MongoDB数据库连接管理"""
    
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None
    
    @classmethod
    async def connect(cls):
        """连接数据库"""
        cls.client = AsyncIOMotorClient(
            settings.mongodb_url,
            maxPoolSize=50,
            minPoolSize=10
        )
        cls.db = cls.client[settings.mongodb_database]
        
        # 创建索引
        await cls._create_indexes()
        
    @classmethod
    async def disconnect(cls):
        """断开连接"""
        if cls.client:
            cls.client.close()
            cls.client = None
            cls.db = None
    
    @classmethod
    async def _create_indexes(cls):
        """创建集合索引"""
        if cls.db is None:
            return
            
        # 用户集合索引
        await cls.db.users.create_index("username", unique=True)
        await cls.db.users.create_index("phone")
        await cls.db.users.create_index("created_at")
        
        # 管理员集合索引
        await cls.db.admins.create_index("username", unique=True)
        await cls.db.admins.create_index("station_id")
        
        # 角色集合索引
        await cls.db.roles.create_index("code", unique=True)
        
        # 会话集合索引
        await cls.db.conversations.create_index("session_id", unique=True)
        await cls.db.conversations.create_index("user_id")
        await cls.db.conversations.create_index("created_at")
        
        # 消息集合索引
        await cls.db.messages.create_index([("conversation_id", 1), ("created_at", 1)])
        await cls.db.messages.create_index("created_at")
        
        # 历史话题集合索引
        await cls.db.conversation_topics.create_index([("user_id", 1), ("topic", 1)])
        await cls.db.conversation_topics.create_index([("user_id", 1), ("last_message_at", -1)])
        
        # 商品集合索引
        await cls.db.products.create_index("sku", unique=True)
        await cls.db.products.create_index("category")
        await cls.db.products.create_index("name")
        
        # 服务集合索引
        await cls.db.services.create_index("code", unique=True)
        await cls.db.services.create_index("category")
        
        # 订单集合索引
        await cls.db.orders.create_index("order_no", unique=True)
        await cls.db.orders.create_index("user_id")
        await cls.db.orders.create_index("status")
        await cls.db.orders.create_index("created_at")
        
        # 工单集合索引
        await cls.db.tickets.create_index("ticket_no", unique=True)
        await cls.db.tickets.create_index("status")
        await cls.db.tickets.create_index("assigned_to")
        await cls.db.tickets.create_index("created_at")
        
        # 商机集合索引
        await cls.db.leads.create_index("lead_no", unique=True)
        await cls.db.leads.create_index("status")
        await cls.db.leads.create_index("user_id")
        await cls.db.leads.create_index("created_at")
        
        # 知识库集合索引
        await cls.db.knowledge.create_index([("type", 1), ("status", 1)])
        await cls.db.knowledge.create_index("keywords")
        
        # AI日志集合索引
        await cls.db.ai_logs.create_index("conversation_id")
        await cls.db.ai_logs.create_index("created_at")
        
        # 操作日志集合索引
        await cls.db.operation_logs.create_index("user_id")
        await cls.db.operation_logs.create_index("action")
        await cls.db.operation_logs.create_index("created_at")
        
        # 服务站集合索引
        await cls.db.stations.create_index("code", unique=True)
        
        # 系统配置集合索引
        await cls.db.config.create_index("key", unique=True)
        
        # 报价单集合索引
        await cls.db.quotes.create_index("quote_no", unique=True)
        await cls.db.quotes.create_index("status")
        await cls.db.quotes.create_index("created_at")
        
        # 分类集合索引
        await cls.db.categories.create_index("code", unique=True)
        await cls.db.categories.create_index("type")
        await cls.db.categories.create_index("parent_id")
        await cls.db.categories.create_index("sort")
    
    @classmethod
    def get_db(cls) -> AsyncIOMotorDatabase:
        """获取数据库实例"""
        if cls.db is None:
            raise RuntimeError("Database not connected")
        return cls.db


def get_database() -> AsyncIOMotorDatabase:
    """获取数据库的依赖注入函数"""
    return Database.get_db()
