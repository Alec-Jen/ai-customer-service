#!/usr/bin/env python3
"""初始化示例商品和服务数据"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime


MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "ai_customer_service"


async def seed_data():
    """初始化示例数据"""
    print("正在连接MongoDB...")
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    
    print("初始化商品数据...")
    
    products = [
        {
            "sku": "CON-LASER-12A-ORG",
            "name": "HP 12A原装硒鼓",
            "category": "耗材",
            "brand": "HP",
            "specs": "适用HP 1010/1012/1015/1018/1020/1022/3050等机型",
            "price": 480.00,
            "unit": "个",
            "stock": 10,
            "description": "原装HP 12A硒鼓，品质保证，打印量约3000页",
            "images": [],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "sku": "CON-LASER-12A-CMP",
            "name": "得力12A兼容硒鼓",
            "category": "耗材",
            "brand": "得力",
            "specs": "三支装，适用HP 1010/1012/1015/1020等机型",
            "price": 95.00,
            "unit": "套",
            "stock": 50,
            "description": "高性价比兼容硒鼓，打印量约9000页/套",
            "images": [],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "sku": "CON-LASER-388A-ORG",
            "name": "HP 388A原装硒鼓",
            "category": "耗材",
            "brand": "HP",
            "specs": "适用HP LaserJet M1005 MFP",
            "price": 520.00,
            "unit": "个",
            "stock": 5,
            "description": "原装HP 388A硒鼓，品质保证",
            "images": [],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "sku": "CON-LASER-388A-CMP",
            "name": "兼容388A硒鼓",
            "category": "耗材",
            "brand": "兼容",
            "specs": "适用HP M1005 MFP",
            "price": 85.00,
            "unit": "个",
            "stock": 30,
            "description": "高性价比兼容硒鼓",
            "images": [],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "sku": "NET-ROUTER-WIFI6",
            "name": "WiFi6路由器",
            "category": "网络设备",
            "brand": "TP-LINK",
            "specs": "AX3000双频全千兆",
            "price": 299.00,
            "unit": "台",
            "stock": 20,
            "description": "WiFi6高速路由器，覆盖范围广，稳定性好",
            "images": [],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    
    for p in products:
        existing = await db.products.find_one({"sku": p["sku"]})
        if not existing:
            await db.products.insert_one(p)
            print(f"  - 创建商品: {p['name']}")
        else:
            print(f"  - 商品已存在: {p['name']}")
    
    print("\n初始化服务数据...")
    
    services = [
        {
            "code": "PC-001",
            "name": "系统重装",
            "category": "电脑维修",
            "description": "Windows系统重装，含常用软件安装",
            "price": 80.00,
            "unit": "次",
            "estimated_time": "1-2小时",
            "includes": ["系统安装", "驱动安装", "常用软件", "数据备份(可选)"],
            "extra_fees": {"系统盘": "如需更换硬盘，费用另计"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "PC-002",
            "name": "上门电脑维修",
            "category": "电脑维修",
            "description": "专业技术员上门检测维修",
            "price": 100.00,
            "unit": "次",
            "estimated_time": "1-3小时",
            "includes": ["上门服务", "故障检测", "简单维修"],
            "extra_fees": {"distance": "偏远地区加收20-50元"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "PC-003",
            "name": "蓝屏/死机故障排查",
            "category": "电脑维修",
            "description": "专业检测蓝屏原因，提供解决方案",
            "price": 60.00,
            "unit": "次",
            "estimated_time": "30分钟-2小时",
            "includes": ["硬件检测", "软件检测", "报告出具"],
            "extra_fees": {},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "PC-004",
            "name": "数据恢复",
            "category": "电脑维修",
            "description": "硬盘/U盘/手机数据恢复",
            "price": 300.00,
            "unit": "起",
            "estimated_time": "1-3天",
            "includes": ["初步检测", "报价确认", "恢复操作"],
            "extra_fees": {"complexity": "复杂情况另议"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "NET-001",
            "name": "网络故障排查",
            "category": "网络维护",
            "description": "网速慢、无法上网等常见问题",
            "price": 50.00,
            "unit": "次",
            "estimated_time": "30分钟-1小时",
            "includes": ["故障检测", "简单修复"],
            "extra_fees": {"parts": "更换配件另计"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "NET-002",
            "name": "企业局域网组建",
            "category": "网络建设",
            "description": "办公室网络布线、路由器/交换机配置",
            "price": 300.00,
            "unit": "起",
            "estimated_time": "半天-1天",
            "includes": ["方案设计", "布线施工", "设备调试"],
            "extra_fees": {"materials": "网线、水晶头等材料另计"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "NET-003",
            "name": "WiFi覆盖方案",
            "category": "网络建设",
            "description": "无线网络覆盖方案设计及安装",
            "price": 200.00,
            "unit": "起",
            "estimated_time": "半天",
            "includes": ["方案设计", "设备安装", "调试优化"],
            "extra_fees": {"equipment": "AP设备另计"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "PRT-001",
            "name": "激光打印机维修",
            "category": "打印机维修",
            "description": "不上纸、卡纸、打印模糊等常见故障",
            "price": 80.00,
            "unit": "次",
            "estimated_time": "30分钟-2小时",
            "includes": ["故障检测", "简单维修", "调试"],
            "extra_fees": {"parts": "更换配件另计"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "PRT-002",
            "name": "打印机上门维修",
            "category": "打印机维修",
            "description": "专业技术员上门服务",
            "price": 120.00,
            "unit": "次",
            "estimated_time": "1-2小时",
            "includes": ["上门服务", "故障检测", "简单维修"],
            "extra_fees": {"distance": "偏远地区加收费用"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "PRT-003",
            "name": "硒鼓加粉",
            "category": "打印机维修",
            "description": "激光打印机硒鼓加粉再生",
            "price": 30.00,
            "unit": "次",
            "estimated_time": "15-30分钟",
            "includes": ["清洁", "加粉", "调试"],
            "extra_fees": {},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "CAM-001",
            "name": "监控安装调试",
            "category": "监控安防",
            "description": "摄像头安装、录像机配置、云平台绑定",
            "price": 150.00,
            "unit": "点位",
            "estimated_time": "1-2小时/点",
            "includes": ["设备安装", "调试", "手机APP绑定"],
            "extra_fees": {"equipment": "设备另购"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "CAM-002",
            "name": "监控故障维修",
            "category": "监控安防",
            "description": "摄像头不显示、录像异常等问题",
            "price": 80.00,
            "unit": "次",
            "estimated_time": "30分钟-2小时",
            "includes": ["故障检测", "简单维修"],
            "extra_fees": {"parts": "更换配件另计"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "DOC-001",
            "name": "标书制作",
            "category": "文档设计",
            "description": "各类投标标书制作排版",
            "price": 200.00,
            "unit": "份",
            "estimated_time": "1-3天",
            "includes": ["内容整理", "排版设计", "打印装订"],
            "extra_fees": {"pages": "超过50页加收费用"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "code": "DOC-002",
            "name": "名片打印",
            "category": "文档设计",
            "description": "彩色/黑白名片打印",
            "price": 5.00,
            "unit": "盒",
            "estimated_time": "30分钟",
            "includes": ["设计(可选)", "打印"],
            "extra_fees": {"design": "设计服务另收费"},
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    
    for s in services:
        existing = await db.services.find_one({"code": s["code"]})
        if not existing:
            await db.services.insert_one(s)
            print(f"  - 创建服务: {s['name']}")
        else:
            print(f"  - 服务已存在: {s['name']}")
    
    print("\n示例数据初始化完成!")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(seed_data())
