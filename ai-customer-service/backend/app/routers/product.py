from fastapi import APIRouter, Depends, HTTPException, Body
from datetime import datetime
from bson import ObjectId
from typing import Optional, List
from pydantic import BaseModel
from ..core.database import get_database

router = APIRouter(prefix="/products", tags=["商品"])


class ProductCreate(BaseModel):
    sku: str
    name: str
    category: str = ""
    brand: str = ""
    specs: str = ""
    price: float = 0
    unit: str = "个"
    stock: int = 0
    description: str = ""
    images: List[str] = []


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    specs: Optional[str] = None
    price: Optional[float] = None
    unit: Optional[str] = None
    stock: Optional[int] = None
    description: Optional[str] = None
    images: Optional[List[str]] = None
    status: Optional[int] = None


@router.get("")
async def get_products(
    category: str = None,
    keyword: str = None,
    page: int = 1,
    page_size: int = 20,
    db=Depends(get_database)
):
    """获取商品列表"""
    query = {"status": 1}
    
    if category:
        query["category"] = category
    if keyword:
        query["$or"] = [
            {"name": {"$regex": keyword, "$options": "i"}},
            {"brand": {"$regex": keyword, "$options": "i"}},
            {"sku": {"$regex": keyword, "$options": "i"}}
        ]
    
    total = await db.products.count_documents(query)
    
    products = await db.products.find(query).skip(
        (page - 1) * page_size
    ).limit(page_size).to_list(page_size)
    
    result = []
    for p in products:
        result.append({
            "id": str(p["_id"]),
            "sku": p["sku"],
            "name": p["name"],
            "category": p.get("category", ""),
            "brand": p.get("brand", ""),
            "specs": p.get("specs", ""),
            "price": p.get("price", 0),
            "unit": p.get("unit", "个"),
            "stock": p.get("stock", 0),
            "description": p.get("description", ""),
            "images": p.get("images", []),
            "created_at": p.get("created_at")
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "items": result,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }


@router.get("/{product_id}")
async def get_product(product_id: str, db=Depends(get_database)):
    """获取商品详情"""
    try:
        product = await db.products.find_one({"_id": ObjectId(product_id)})
    except:
        return {"code": 404, "msg": "商品不存在", "data": None}
    
    if not product:
        return {"code": 404, "msg": "商品不存在", "data": None}
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": str(product["_id"]),
            "sku": product["sku"],
            "name": product["name"],
            "category": product.get("category", ""),
            "brand": product.get("brand", ""),
            "specs": product.get("specs", ""),
            "price": product.get("price", 0),
            "unit": product.get("unit", "个"),
            "stock": product.get("stock", 0),
            "description": product.get("description", ""),
            "images": product.get("images", []),
            "status": product.get("status", 1),
            "created_at": product.get("created_at"),
            "updated_at": product.get("updated_at")
        }
    }


@router.post("")
async def create_product(
    product: ProductCreate,
    db=Depends(get_database)
):
    """创建商品"""
    existing = await db.products.find_one({"sku": product.sku})
    if existing:
        raise HTTPException(status_code=400, detail="SKU已存在")
    
    product_doc = {
        "sku": product.sku,
        "name": product.name,
        "category": product.category,
        "brand": product.brand,
        "specs": product.specs,
        "price": product.price,
        "unit": product.unit,
        "stock": product.stock,
        "description": product.description,
        "images": product.images,
        "status": 1,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.products.insert_one(product_doc)
    
    return {
        "code": 200,
        "msg": "创建成功",
        "data": {"id": str(result.inserted_id)}
    }


@router.put("/{product_id}")
async def update_product(
    product_id: str,
    product: ProductUpdate,
    db=Depends(get_database)
):
    """更新商品"""
    update_data = {"updated_at": datetime.utcnow()}
    
    if product.name is not None:
        update_data["name"] = product.name
    if product.category is not None:
        update_data["category"] = product.category
    if product.brand is not None:
        update_data["brand"] = product.brand
    if product.specs is not None:
        update_data["specs"] = product.specs
    if product.price is not None:
        update_data["price"] = product.price
    if product.unit is not None:
        update_data["unit"] = product.unit
    if product.stock is not None:
        update_data["stock"] = product.stock
    if product.description is not None:
        update_data["description"] = product.description
    if product.images is not None:
        update_data["images"] = product.images
    if product.status is not None:
        update_data["status"] = product.status
    
    result = await db.products.update_one(
        {"_id": ObjectId(product_id)},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "更新失败", "data": None}
    
    return {"code": 200, "msg": "更新成功", "data": None}


@router.delete("/{product_id}")
async def delete_product(product_id: str, db=Depends(get_database)):
    """删除商品（软删除）"""
    result = await db.products.update_one(
        {"_id": ObjectId(product_id)},
        {"$set": {"status": 0, "updated_at": datetime.utcnow()}}
    )
    
    if result.modified_count == 0:
        return {"code": 400, "msg": "删除失败", "data": None}
    
    return {"code": 200, "msg": "删除成功", "data": None}


@router.get("/search/price")
async def search_product_price(
    keyword: str,
    db=Depends(get_database)
):
    """搜索商品价格"""
    query = {"status": 1}
    
    if keyword:
        query["$or"] = [
            {"name": {"$regex": keyword, "$options": "i"}},
            {"sku": {"$regex": keyword, "$options": "i"}},
            {"brand": {"$regex": keyword, "$options": "i"}}
        ]
    
    products = await db.products.find(query).limit(20).to_list(20)
    
    result = []
    for p in products:
        result.append({
            "id": str(p["_id"]),
            "sku": p.get("sku"),
            "name": p.get("name"),
            "brand": p.get("brand"),
            "category": p.get("category"),
            "price": p.get("price", 0),
            "unit": p.get("unit", "个"),
            "stock": p.get("stock", 0)
        })
    
    return {
        "code": 200,
        "msg": "success",
        "data": result
    }


@router.get("/categories")
async def get_product_categories(db=Depends(get_database)):
    """获取商品分类统计"""
    pipeline = [
        {"$match": {"status": 1}},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    
    categories = {}
    async for stat in db.products.aggregate(pipeline):
        categories[stat["_id"] or "未分类"] = stat["count"]
    
    return {
        "code": 200,
        "msg": "success",
        "data": categories
    }


@router.get("/brands")
async def get_product_brands(db=Depends(get_database)):
    """获取商品品牌列表"""
    pipeline = [
        {"$match": {"status": 1, "brand": {"$ne": ""}}},
        {"$group": {"_id": "$brand", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    
    brands = []
    async for stat in db.products.aggregate(pipeline):
        brands.append({"name": stat["_id"], "count": stat["count"]})
    
    return {
        "code": 200,
        "msg": "success",
        "data": brands
    }
