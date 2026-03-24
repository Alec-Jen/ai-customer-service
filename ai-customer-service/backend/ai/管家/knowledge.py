"""
知识库搜索模块

负责从知识库中检索相关内容，为AI回答提供知识支撑

功能：
1. 关键词搜索
2. 按类别搜索
3. 全文搜索
"""

from typing import List, Dict, Any, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase


class KnowledgeSearcher:
    """
    知识库搜索器
    
    从MongoDB知识库集合中检索相关内容
    
    Attributes:
        db: MongoDB数据库实例
        max_results: 最大返回结果数
    """
    
    def __init__(self, db: AsyncIOMotorDatabase, max_results: int = 5):
        """
        初始化知识库搜索器
        
        Args:
            db: MongoDB数据库实例
            max_results: 最大返回结果数
        """
        self.db = db
        self.max_results = max_results
    
    async def search(
        self,
        query: str,
        intent: str = None,
        business_category: str = None,
        knowledge_type: str = None,
        limit: int = None
    ) -> List[Dict[str, Any]]:
        """
        搜索知识库
        
        Args:
            query: 搜索关键词
            intent: 意图类型（可选）
            business_category: 业务类别（可选）
            knowledge_type: 知识类型 faq/product/service/troubleshooting（可选）
            limit: 限制返回数量
            
        Returns:
            知识条目列表
        """
        if limit is None:
            limit = self.max_results
        
        # 构建查询条件
        conditions = []
        
        # 关键词搜索（搜索标题、内容和关键词字段）
        if query:
            conditions.append({
                "$or": [
                    {"title": {"$regex": query, "$options": "i"}},
                    {"content": {"$regex": query, "$options": "i"}},
                    {"keywords": {"$regex": query, "$options": "i"}}
                ]
            })
        
        # 状态筛选（只返回启用的知识）
        conditions.append({"status": 1})
        
        # 类型筛选
        if knowledge_type:
            conditions.append({"type": knowledge_type})
        
        query_filter = {"$and": conditions} if conditions else {}
        
        # 执行查询
        cursor = self.db.knowledge.find(query_filter).limit(limit)
        results = await cursor.to_list(length=limit)
        
        # 处理结果
        knowledge_items = []
        for item in results:
            knowledge_items.append({
                "id": str(item.get("_id")),
                "type": item.get("type"),
                "category": item.get("category"),
                "title": item.get("title"),
                "content": item.get("content"),
                "keywords": item.get("keywords", []),
                "relevance_score": self._calculate_relevance(item, query)
            })
        
        # 按相关性排序
        knowledge_items.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        return knowledge_items
    
    def _calculate_relevance(self, item: Dict, query: str) -> float:
        """
        计算知识条目与查询的相关性分数
        
        Args:
            item: 知识条目
            query: 查询关键词
            
        Returns:
            相关性分数（0-1）
        """
        score = 0.0
        query_lower = query.lower()
        
        # 标题匹配得分最高
        if item.get("title") and query_lower in item.get("title", "").lower():
            score += 0.5
        
        # 内容匹配
        if item.get("content") and query_lower in item.get("content", "").lower():
            score += 0.3
        
        # 关键词匹配
        keywords = item.get("keywords", [])
        for kw in keywords:
            if query_lower in kw.lower():
                score += 0.2
                break
        
        return min(score, 1.0)
    
    async def get_related_knowledge(
        self,
        product_id: str = None,
        service_id: str = None,
        limit: int = 3
    ) -> List[Dict[str, Any]]:
        """
        获取关联的知识条目
        
        Args:
            product_id: 商品ID
            service_id: 服务ID
            limit: 返回数量
            
        Returns:
            关联知识列表
        """
        query = {"status": 1}
        
        if product_id:
            query["related_items"] = product_id
        elif service_id:
            query["related_items"] = service_id
        else:
            return []
        
        cursor = self.db.knowledge.find(query).limit(limit)
        results = await cursor.to_list(length=limit)
        
        return [
            {
                "id": str(item.get("_id")),
                "type": item.get("type"),
                "title": item.get("title"),
                "content": item.get("content"),
                "keywords": item.get("keywords", [])
            }
            for item in results
        ]
    
    async def get_faq_by_category(self, category: str) -> List[Dict[str, Any]]:
        """
        获取指定分类的FAQ
        
        Args:
            category: 分类名称
            
        Returns:
            FAQ列表
        """
        cursor = self.db.knowledge.find({
            "type": "faq",
            "category": category,
            "status": 1
        }).limit(20)
        
        results = await cursor.to_list(length=20)
        
        return [
            {
                "id": str(item.get("_id")),
                "title": item.get("title"),
                "content": item.get("content"),
                "keywords": item.get("keywords", [])
            }
            for item in results
        ]
    
    async def get_troubleshooting(
        self,
        business_category: str = None
    ) -> List[Dict[str, Any]]:
        """
        获取故障排查指南
        
        Args:
            business_category: 业务类别
            
        Returns:
            故障排查指南列表
        """
        query = {"type": "troubleshooting", "status": 1}
        
        if business_category:
            query["category"] = business_category
        
        cursor = self.db.knowledge.find(query).limit(20)
        results = await cursor.to_list(length=20)
        
        return [
            {
                "id": str(item.get("_id")),
                "category": item.get("category"),
                "title": item.get("title"),
                "content": item.get("content"),
                "keywords": item.get("keywords", [])
            }
            for item in results
        ]
    
    async def format_knowledge_for_context(
        self,
        knowledge_items: List[Dict]
    ) -> str:
        """
        将知识条目格式化为上下文文本
        
        用于发送给AI模型作为参考
        
        Args:
            knowledge_items: 知识条目列表
            
        Returns:
            格式化的文本
        """
        if not knowledge_items:
            return ""
        
        formatted_parts = []
        
        for i, item in enumerate(knowledge_items, 1):
            part = f"【知识{i}】{item.get('title', '')}\n"
            part += f"类型: {item.get('type', '')} | 分类: {item.get('category', '')}\n"
            part += f"内容: {item.get('content', '')}"
            formatted_parts.append(part)
        
        return "\n\n".join(formatted_parts)


async def search_knowledge(
    db: AsyncIOMotorDatabase,
    query: str,
    limit: int = 5
) -> List[Dict[str, Any]]:
    """
    便捷函数：搜索知识库
    
    Args:
        db: MongoDB数据库
        query: 搜索关键词
        limit: 返回数量
        
    Returns:
        知识条目列表
    """
    searcher = KnowledgeSearcher(db, max_results=limit)
    return await searcher.search(query)
