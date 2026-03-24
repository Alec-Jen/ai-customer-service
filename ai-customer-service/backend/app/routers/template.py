"""
模板路由

Excel模板生成与数据导入
"""
from fastapi import APIRouter, Depends, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from datetime import datetime
from typing import Optional
import io
import csv
import json
from ..core.database import get_database
from ..core.security import get_current_admin

router = APIRouter(prefix="/templates", tags=["模板"])


def generate_csv_from_data(
    headers: list,
    data: list,
    filename: str
) -> StreamingResponse:
    """生成CSV文件"""
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow(headers)
    
    for row in data:
        writer.writerow(row)
    
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


def parse_csv_to_list(content: bytes) -> tuple[list, list]:
    """解析CSV内容"""
    try:
        text = content.decode("utf-8-sig")
    except:
        text = content.decode("gbk")
    
    lines = text.strip().split("\n")
    if not lines:
        return [], []
    
    reader = csv.reader(lines)
    headers = next(reader)
    rows = list(reader)
    
    return headers, rows


@router.get("/products/download")
async def download_product_template():
    """下载商品导入模板"""
    headers = ["SKU", "商品名称", "分类", "品牌", "规格", "单价", "单位", "库存", "描述"]
    
    sample_data = [
        ["COM-001", "联想ThinkPad笔记本", "电脑整机", "联想", "i5/8G/512G", 4999, "台", 10, "商务办公本"],
        ["COM-002", "戴尔台式机", "电脑整机", "戴尔", "i7/16G/1TB", 6999, "台", 5, "设计师台式机"],
        ["PRT-001", "惠普打印机", "办公设备", "惠普", "LaserJet Pro", 1599, "台", 8, "黑白激光打印机"],
        ["NET-001", "TP-Link路由器", "网络设备", "TP-Link", "AC1200", 199, "台", 20, "双频千兆路由器"],
        ["SEC-001", "海康摄像头", "监控安防", "海康威视", "400万高清", 299, "台", 15, "网络监控摄像头"],
    ]
    
    return generate_csv_from_data(headers, sample_data, "product_template.csv")


@router.post("/products/import")
async def import_products(
    file: UploadFile = File(...),
    db=Depends(get_database)
):
    """导入商品数据"""
    if not file.filename.endswith('.csv'):
        return {"code": 400, "msg": "仅支持CSV格式文件", "data": None}
    
    content = await file.read()
    headers, rows = parse_csv_to_list(content)
    
    if not rows:
        return {"code": 400, "msg": "文件为空或格式错误", "data": None}
    
    required_headers = ["SKU", "商品名称"]
    header_set = set(h.strip() for h in headers)
    for req in required_headers:
        if req not in header_set:
            return {"code": 400, "msg": f"缺少必需列: {req}", "data": None}
    
    sku_idx = headers.index("SKU")
    name_idx = headers.index("商品名称")
    
    category_idx = next((i for i, h in enumerate(headers) if h in ["分类", "类别"]), -1)
    brand_idx = next((i for i, h in enumerate(headers) if h in ["品牌", "生产厂家"]), -1)
    specs_idx = next((i for i, h in enumerate(headers) if h in ["规格", "型号"]), -1)
    price_idx = next((i for i, h in enumerate(headers) if h in ["单价", "价格", "售价"]), -1)
    unit_idx = next((i for i, h in enumerate(headers) if h in ["单位"]), -1)
    stock_idx = next((i for i, h in enumerate(headers) if h in ["库存", "数量"]), -1)
    desc_idx = next((i for i, h in enumerate(headers) if h in ["描述", "说明"]), -1)
    
    now = datetime.utcnow()
    success_count = 0
    error_count = 0
    errors = []
    
    for i, row in enumerate(rows, start=2):
        if len(row) <= max(sku_idx, name_idx):
            error_count += 1
            errors.append(f"第{i}行: 数据不完整")
            continue
        
        sku = row[sku_idx].strip()
        name = row[name_idx].strip()
        
        if not sku or not name:
            error_count += 1
            errors.append(f"第{i}行: SKU或名称为空")
            continue
        
        existing = await db.products.find_one({"sku": sku})
        if existing:
            error_count += 1
            errors.append(f"第{i}行: SKU {sku} 已存在")
            continue
        
        try:
            price = float(row[price_idx]) if price_idx >= 0 and row[price_idx].strip() else 0
        except:
            price = 0
        
        try:
            stock = int(row[stock_idx]) if stock_idx >= 0 and row[stock_idx].strip() else 0
        except:
            stock = 0
        
        product_doc = {
            "sku": sku,
            "name": name,
            "category": row[category_idx].strip() if category_idx >= 0 and row[category_idx] else "",
            "brand": row[brand_idx].strip() if brand_idx >= 0 and row[brand_idx] else "",
            "specs": row[specs_idx].strip() if specs_idx >= 0 and row[specs_idx] else "",
            "price": price,
            "unit": row[unit_idx].strip() if unit_idx >= 0 and row[unit_idx] else "个",
            "stock": stock,
            "description": row[desc_idx].strip() if desc_idx >= 0 and row[desc_idx] else "",
            "images": [],
            "status": 1,
            "created_at": now,
            "updated_at": now
        }
        
        await db.products.insert_one(product_doc)
        success_count += 1
    
    return {
        "code": 200,
        "msg": f"导入完成: 成功{success_count}条, 失败{error_count}条",
        "data": {
            "success": success_count,
            "failed": error_count,
            "errors": errors[:20]
        }
    }


@router.get("/services/download")
async def download_service_template():
    """下载服务导入模板"""
    headers = ["服务编码", "服务名称", "分类", "单价", "单位", "预计时长", "包含内容", "附加费用"]
    
    sample_data = [
        ["SVC-001", "电脑上门维修", "维修服务", 150, "次", "2小时", "故障检测+维修+系统优化", "上门费50元"],
        ["SVC-002", "网络调试", "网络服务", 100, "次", "1小时", "路由器设置+网络优化", "配件另算"],
        ["SVC-003", "打印机安装", "安装服务", 80, "次", "30分钟", "驱动安装+网络连接", "线材另算"],
        ["SVC-004", "监控安装", "安装服务", 200, "点位", "2小时/点", "设备安装+调试", "材料另算"],
        ["SVC-005", "数据恢复", "技术服务", 300, "次", "视情况", "硬盘/U盘数据恢复", "不成功不收费"],
    ]
    
    return generate_csv_from_data(headers, sample_data, "service_template.csv")


@router.post("/services/import")
async def import_services(
    file: UploadFile = File(...),
    db=Depends(get_database)
):
    """导入服务数据"""
    if not file.filename.endswith('.csv'):
        return {"code": 400, "msg": "仅支持CSV格式文件", "data": None}
    
    content = await file.read()
    headers, rows = parse_csv_to_list(content)
    
    if not rows:
        return {"code": 400, "msg": "文件为空或格式错误", "data": None}
    
    required_headers = ["服务编码", "服务名称"]
    header_set = set(h.strip() for h in headers)
    for req in required_headers:
        if req not in header_set:
            return {"code": 400, "msg": f"缺少必需列: {req}", "data": None}
    
    code_idx = headers.index("服务编码")
    name_idx = headers.index("服务名称")
    
    category_idx = next((i for i, h in enumerate(headers) if h in ["分类", "类别"]), -1)
    price_idx = next((i for i, h in enumerate(headers) if h in ["单价", "价格"]), -1)
    unit_idx = next((i for i, h in enumerate(headers) if h in ["单位"]), -1)
    time_idx = next((i for i, h in enumerate(headers) if h in ["预计时长", "时长"]), -1)
    includes_idx = next((i for i, h in enumerate(headers) if h in ["包含内容", "服务内容"]), -1)
    fees_idx = next((i for i, h in enumerate(headers) if h in ["附加费用", "额外费用"]), -1)
    desc_idx = next((i for i, h in enumerate(headers) if h in ["描述", "说明"]), -1)
    
    now = datetime.utcnow()
    success_count = 0
    error_count = 0
    errors = []
    
    for i, row in enumerate(rows, start=2):
        if len(row) <= max(code_idx, name_idx):
            error_count += 1
            errors.append(f"第{i}行: 数据不完整")
            continue
        
        code = row[code_idx].strip()
        name = row[name_idx].strip()
        
        if not code or not name:
            error_count += 1
            errors.append(f"第{i}行: 编码或名称为空")
            continue
        
        existing = await db.services.find_one({"code": code})
        if existing:
            error_count += 1
            errors.append(f"第{i}行: 编码 {code} 已存在")
            continue
        
        try:
            price = float(row[price_idx]) if price_idx >= 0 and row[price_idx].strip() else 0
        except:
            price = 0
        
        includes = []
        if includes_idx >= 0 and row[includes_idx]:
            includes = [item.strip() for item in row[includes_idx].split(",")]
        
        extra_fees = {}
        if fees_idx >= 0 and row[fees_idx]:
            for fee in row[fees_idx].split(","):
                if ":" in fee:
                    key, value = fee.split(":", 1)
                    extra_fees[key.strip()] = value.strip()
        
        service_doc = {
            "code": code,
            "name": name,
            "category": row[category_idx].strip() if category_idx >= 0 and row[category_idx] else "",
            "description": row[desc_idx].strip() if desc_idx >= 0 and row[desc_idx] else "",
            "price": price,
            "unit": row[unit_idx].strip() if unit_idx >= 0 and row[unit_idx] else "次",
            "estimated_time": row[time_idx].strip() if time_idx >= 0 and row[time_idx] else "",
            "includes": includes,
            "extra_fees": extra_fees,
            "status": 1,
            "created_at": now,
            "updated_at": now
        }
        
        await db.services.insert_one(service_doc)
        success_count += 1
    
    return {
        "code": 200,
        "msg": f"导入完成: 成功{success_count}条, 失败{error_count}条",
        "data": {
            "success": success_count,
            "failed": error_count,
            "errors": errors[:20]
        }
    }


@router.get("/knowledge/download")
async def download_knowledge_template():
    """下载知识库导入模板"""
    headers = ["标题", "类型", "分类", "关键词", "内容"]
    
    sample_data = [
        ["电脑开机无反应怎么办", "faq", "故障排查", "开机,无反应,黑屏", "1.检查电源线是否连接正常\n2.检查插座是否有电\n3.按住开机键10秒强制关机后重新开机\n4.如仍无法开机请联系维修"],
        ["打印机卡纸怎么处理", "faq", "故障排查", "打印机,卡纸", "1.关闭打印机电源\n2.打开前盖取出硒鼓\n3.轻轻拉出卡住的纸张\n4.重新装回硒鼓合上盖子\n5.尝试重新打印"],
        ["如何设置WiFi路由器", "article", "使用指南", "WiFi,路由器,设置", "1.连接路由器电源和网线\n2.打开浏览器输入192.168.1.1\n3.输入默认账号密码(admin/admin)\n4.按照向导设置PPPoE拨号\n5.设置无线名称和密码"],
        ["监控录像机添加摄像头", "article", "安装指南", "监控,摄像头,录像机", "1.确保摄像头和录像机在同一网络\n2.进入录像机主菜单\n3.选择通道管理-一键添加\n4.等待自动搜索并添加摄像头\n5.如添加失败检查IP地址段是否一致"],
    ]
    
    return generate_csv_from_data(headers, sample_data, "knowledge_template.csv")


@router.post("/knowledge/import")
async def import_knowledge(
    file: UploadFile = File(...),
    db=Depends(get_database)
):
    """导入知识库数据"""
    if not file.filename.endswith('.csv'):
        return {"code": 400, "msg": "仅支持CSV格式文件", "data": None}
    
    content = await file.read()
    headers, rows = parse_csv_to_list(content)
    
    if not rows:
        return {"code": 400, "msg": "文件为空或格式错误", "data": None}
    
    required_headers = ["标题", "内容"]
    header_set = set(h.strip() for h in headers)
    for req in required_headers:
        if req not in header_set:
            return {"code": 400, "msg": f"缺少必需列: {req}", "data": None}
    
    title_idx = headers.index("标题")
    content_idx = headers.index("内容")
    
    type_idx = next((i for i, h in enumerate(headers) if h in ["类型"]), -1)
    category_idx = next((i for i, h in enumerate(headers) if h in ["分类", "类别"]), -1)
    keywords_idx = next((i for i, h in enumerate(headers) if h in ["关键词", "tags"]), -1)
    
    now = datetime.utcnow()
    success_count = 0
    error_count = 0
    errors = []
    
    for i, row in enumerate(rows, start=2):
        if len(row) <= max(title_idx, content_idx):
            error_count += 1
            errors.append(f"第{i}行: 数据不完整")
            continue
        
        title = row[title_idx].strip()
        content_text = row[content_idx].strip()
        
        if not title or not content_text:
            error_count += 1
            errors.append(f"第{i}行: 标题或内容为空")
            continue
        
        item_type = row[type_idx].strip() if type_idx >= 0 and row[type_idx] else "article"
        if item_type not in ["article", "faq", "guide"]:
            item_type = "article"
        
        keywords = []
        if keywords_idx >= 0 and row[keywords_idx]:
            keywords = [k.strip() for k in row[keywords_idx].split(",") if k.strip()]
        
        knowledge_doc = {
            "title": title,
            "content": content_text.replace("\\n", "\n"),
            "type": item_type,
            "category": row[category_idx].strip() if category_idx >= 0 and row[category_idx] else "",
            "keywords": keywords,
            "views": 0,
            "status": 1,
            "created_at": now,
            "updated_at": now
        }
        
        await db.knowledge.insert_one(knowledge_doc)
        success_count += 1
    
    return {
        "code": 200,
        "msg": f"导入完成: 成功{success_count}条, 失败{error_count}条",
        "data": {
            "success": success_count,
            "failed": error_count,
            "errors": errors[:20]
        }
    }


@router.get("/export/products")
async def export_products(
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    db=Depends(get_database)
):
    """导出商品数据"""
    query = {"status": 1}
    
    if category:
        query["category"] = category
    if keyword:
        query["$or"] = [
            {"name": {"$regex": keyword, "$options": "i"}},
            {"sku": {"$regex": keyword, "$options": "i"}}
        ]
    
    products = await db.products.find(query).to_list(10000)
    
    headers = ["SKU", "商品名称", "分类", "品牌", "规格", "单价", "单位", "库存", "描述"]
    data = []
    
    for p in products:
        data.append([
            p.get("sku", ""),
            p.get("name", ""),
            p.get("category", ""),
            p.get("brand", ""),
            p.get("specs", ""),
            p.get("price", 0),
            p.get("unit", "个"),
            p.get("stock", 0),
            p.get("description", "")
        ])
    
    now = datetime.utcnow().strftime("%Y%m%d")
    return generate_csv_from_data(headers, data, f"products_export_{now}.csv")


@router.get("/export/services")
async def export_services(
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    db=Depends(get_database)
):
    """导出服务数据"""
    query = {"status": 1}
    
    if category:
        query["category"] = category
    if keyword:
        query["$or"] = [
            {"name": {"$regex": keyword, "$options": "i"}},
            {"code": {"$regex": keyword, "$options": "i"}}
        ]
    
    services = await db.services.find(query).to_list(10000)
    
    headers = ["服务编码", "服务名称", "分类", "单价", "单位", "预计时长", "包含内容", "描述"]
    data = []
    
    for s in services:
        includes = ",".join(s.get("includes", [])) if s.get("includes") else ""
        data.append([
            s.get("code", ""),
            s.get("name", ""),
            s.get("category", ""),
            s.get("price", 0),
            s.get("unit", "次"),
            s.get("estimated_time", ""),
            includes,
            s.get("description", "")
        ])
    
    now = datetime.utcnow().strftime("%Y%m%d")
    return generate_csv_from_data(headers, data, f"services_export_{now}.csv")


@router.get("/export/knowledge")
async def export_knowledge(
    type: Optional[str] = None,
    category: Optional[str] = None,
    db=Depends(get_database)
):
    """导出知识库数据"""
    query = {"status": 1}
    
    if type:
        query["type"] = type
    if category:
        query["category"] = category
    
    items = await db.knowledge.find(query).to_list(10000)
    
    headers = ["标题", "类型", "分类", "关键词", "内容"]
    data = []
    
    for item in items:
        keywords = ",".join(item.get("keywords", [])) if item.get("keywords") else ""
        data.append([
            item.get("title", ""),
            item.get("type", "article"),
            item.get("category", ""),
            keywords,
            item.get("content", "").replace("\n", "\\n")
        ])
    
    now = datetime.utcnow().strftime("%Y%m%d")
    return generate_csv_from_data(headers, data, f"knowledge_export_{now}.csv")
