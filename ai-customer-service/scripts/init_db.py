#!/usr/bin/env python3
"""初始化数据库和创建默认管理员"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime


MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "ai_customer_service"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def init_database():
    """初始化数据库"""
    print("正在连接MongoDB...")
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    
    print("创建索引...")
    
    await db.users.create_index("username", unique=True)
    await db.users.create_index("phone")
    await db.users.create_index("created_at")
    
    await db.admins.create_index("username", unique=True)
    await db.admins.create_index("station_id")
    
    await db.roles.create_index("code", unique=True)
    
    await db.conversations.create_index("session_id", unique=True)
    await db.conversations.create_index("user_id")
    await db.conversations.create_index("created_at")
    
    await db.messages.create_index([("conversation_id", 1), ("created_at", 1)])
    await db.messages.create_index("created_at")
    
    await db.conversation_topics.create_index([("user_id", 1), ("topic", 1)])
    await db.conversation_topics.create_index([("user_id", 1), ("last_message_at", -1)])
    
    await db.products.create_index("sku", unique=True)
    await db.products.create_index("category")
    await db.products.create_index("name")
    
    await db.services.create_index("code", unique=True)
    await db.services.create_index("category")
    
    await db.orders.create_index("order_no", unique=True)
    await db.orders.create_index("user_id")
    await db.orders.create_index("status")
    await db.orders.create_index("created_at")
    
    await db.tickets.create_index("ticket_no", unique=True)
    await db.tickets.create_index("status")
    await db.tickets.create_index("assigned_to")
    await db.tickets.create_index("created_at")
    
    await db.leads.create_index("lead_no", unique=True)
    await db.leads.create_index("status")
    await db.leads.create_index("user_id")
    await db.leads.create_index("created_at")
    
    await db.knowledge.create_index([("type", 1), ("status", 1)])
    await db.knowledge.create_index("keywords")
    
    await db.ai_logs.create_index("conversation_id")
    await db.ai_logs.create_index("created_at")
    
    await db.operation_logs.create_index("user_id")
    await db.operation_logs.create_index("action")
    await db.operation_logs.create_index("created_at")
    
    await db.stations.create_index("code", unique=True)
    
    await db.config.create_index("key", unique=True)
    
    print("索引创建完成!")
    
    print("创建默认角色...")
    roles = [
        {
            "name": "超级管理员",
            "code": "super_admin",
            "permissions": ["*"],
            "description": "拥有所有权限",
            "created_at": datetime.utcnow()
        },
        {
            "name": "客服",
            "code": "customer_service",
            "permissions": [
                "conversations:view",
                "tickets:handle",
                "leads:handle",
                "orders:view"
            ],
            "description": "客服人员",
            "created_at": datetime.utcnow()
        },
        {
            "name": "技术员",
            "code": "technician",
            "permissions": [
                "tickets:handle",
                "orders:view",
                "products:view",
                "services:view"
            ],
            "description": "技术人员",
            "created_at": datetime.utcnow()
        },
        {
            "name": "商品管理员",
            "code": "product_manager",
            "permissions": [
                "products:manage",
                "services:manage",
                "knowledge:manage"
            ],
            "description": "商品和服务管理员",
            "created_at": datetime.utcnow()
        }
    ]
    
    for role in roles:
        existing = await db.roles.find_one({"code": role["code"]})
        if not existing:
            await db.roles.insert_one(role)
            print(f"  - 创建角色: {role['name']}")
        else:
            print(f"  - 角色已存在: {role['name']}")
    
    print("创建默认管理员...")
    admin = await db.admins.find_one({"username": "admin"})
    if not admin:
        await db.admins.insert_one({
            "username": "admin",
            "password_hash": pwd_context.hash("admin123"),
            "real_name": "系统管理员",
            "status": 1,
            "permissions": ["*"],
            "created_at": datetime.utcnow()
        })
        print("  - 创建管理员: admin / admin123")
    else:
        print("  - 管理员已存在: admin")
    
    print("\n数据库初始化完成!")
    print("\n默认账号:")
    print("  用户端: 直接使用，无需注册（游客模式）")
    print("  管理端: username: admin, password: admin123")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(init_database())
