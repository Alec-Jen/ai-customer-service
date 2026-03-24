#!/usr/bin/env python3
"""初始化知识库数据"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime


MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "ai_customer_service"


async def init_knowledge():
    """初始化知识库"""
    print("正在连接MongoDB...")
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    
    print("初始化知识库数据...")
    
    knowledge_data = [
        {
            "type": "business",
            "category": "公司简介",
            "title": "公司介绍",
            "content": "我们是一家经营了30年的本地电脑公司，专注于为客户提供优质的计算机产品销售与维修、耗材销售与维修、网络建设与维护、办公设备销售与维修、监控安防设备的安装与维修、音响设备的安装与维修以及各种文档设计编写等服务。我们以诚信为本，质量第一，服务至上为宗旨，竭诚为广大客户提供满意的服务。",
            "keywords": ["公司", "介绍", "简介", "服务"],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "type": "troubleshooting",
            "category": "打印机",
            "title": "打印机不打印",
            "content": """打印机不打印的常见原因及解决方法：

1. **墨粉/墨水用尽**
   - 表现：打印出来很淡或全白
   - 解决：更换墨盒/硒鼓，或加粉

2. **卡纸**
   - 表现：纸张卡在机器内
   - 解决：关闭电源，打开前盖，取出硒鼓，沿着纸张走向取出卡纸

3. **硒鼓/墨盒未安装好**
   - 表现：提示未识别耗材
   - 解决：取出重新安装，检查芯片接触

4. **打印机驱动问题**
   - 表现：打印队列卡住
   - 解决：在控制面板删除打印机，重新添加

5. **USB线连接问题**
   - 表现：找不到打印机
   - 解决：重新插拔USB线，或更换USB口""",
            "keywords": ["打印机", "不打印", "卡纸", "墨盒", "硒鼓"],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "type": "troubleshooting",
            "category": "电脑",
            "title": "电脑蓝屏",
            "content": """电脑蓝屏的常见原因及解决方法：

1. **驱动冲突**
   - 表现：最近更新驱动后出现蓝屏
   - 解决：进入安全模式，回滚或卸载最近安装的驱动

2. **内存问题**
   - 表现：任何操作都可能蓝屏，代码含MEMORY
   - 解决：用橡皮擦拭内存条金手指，重新插拔或更换

3. **硬盘问题**
   - 表现：蓝屏代码含DISK，启动时频繁蓝屏
   - 解决：运行chkdsk /f /r检查硬盘

4. **系统文件损坏**
   - 表现：更新后出现蓝屏
   - 解决：使用系统还原或重装系统

5. **温度过高**
   - 表现：运行大型程序时蓝屏
   - 解决：清理散热器，更换硅脂""",
            "keywords": ["电脑", "蓝屏", "死机", "崩溃"],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "type": "troubleshooting",
            "category": "网络",
            "title": "网络无法连接",
            "content": """网络无法连接的常见原因及解决方法：

1. **网线问题**
   - 表现：本地连接断开
   - 解决：检查网线是否插紧，更换网线

2. **路由器故障**
   - 表现：所有设备都无法上网
   - 解决：重启路由器

3. **网卡驱动问题**
   - 表现：本地连接显示红叉
   - 解决：重新安装网卡驱动

4. **IP地址冲突**
   - 表现：提示IP地址冲突
   - 解决：将IP地址改为自动获取

5. **DNS问题**
   - 表现：能上QQ但打不开网页
   - 解决：更改DNS为8.8.8.8或114.114.114.114""",
            "keywords": ["网络", "上不了网", "WiFi", "连接"],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "type": "troubleshooting",
            "category": "监控",
            "title": "监控看不到画面",
            "content": """监控看不到画面的常见原因及解决方法：

1. **摄像头断电**
   - 表现：摄像头红外灯不亮
   - 解决：检查电源适配器，测量12V供电

2. **网络连接问题**
   - 表现：NVR显示通道离线
   - 解决：检查网线水晶头，用测线仪检测

3. **硬盘录像机故障**
   - 表现：所有通道都看不到
   - 解决：检查硬盘是否识别，重启录像机

4. **摄像头IP不匹配**
   - 表现：搜索不到摄像头
   - 解决：在录像机里修改摄像头IP

5. **视频线损坏**
   - 表现：某个通道黑屏
   - 解决：更换视频线或BNC头""",
            "keywords": ["监控", "摄像头", "录像机", "看不到"],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "type": "faq",
            "category": "通用",
            "title": "营业时间",
            "content": "我们的营业时间是：周一至周六 8:30-18:00，周日休息。法定节假日正常休息。如有紧急需求，可以电话联系，我们会尽量安排。",
            "keywords": ["营业时间", "上班时间", "开门"],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "type": "faq",
            "category": "通用",
            "title": "联系方式",
            "content": "您可以通过以下方式联系我们：电话咨询、现场到店、或通过本网站在线客服。我们的技术人员会尽快为您解答和处理问题。",
            "keywords": ["联系", "电话", "地址"],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "type": "faq",
            "category": "服务",
            "title": "上门服务",
            "content": "我们提供上门服务，服务范围主要在本地城区。偏远地区可能需要加收一定的上门费用，具体以实际情况为准。上门前请与我们联系预约。",
            "keywords": ["上门", "预约", "上门服务"],
            "status": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    
    for k in knowledge_data:
        existing = await db.knowledge.find_one({
            "type": k["type"],
            "title": k["title"]
        })
        if not existing:
            await db.knowledge.insert_one(k)
            print(f"  - 创建知识: {k['title']}")
        else:
            print(f"  - 知识已存在: {k['title']}")
    
    print("\n知识库初始化完成!")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(init_knowledge())
