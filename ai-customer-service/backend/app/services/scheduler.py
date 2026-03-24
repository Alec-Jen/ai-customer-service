"""
后台任务调度器

处理定时任务，如话题摘要生成、过期数据清理等
"""
import asyncio
from datetime import datetime, timedelta
from typing import Optional
from ..core.database import get_database


class TaskScheduler:
    """后台任务调度器"""
    
    def __init__(self):
        self._running = False
        self._tasks = []
    
    async def start(self):
        """启动调度器"""
        self._running = True
        self._tasks.append(asyncio.create_task(self._topic_summary_task()))
        self._tasks.append(asyncio.create_task(self._cleanup_task()))
    
    async def stop(self):
        """停止调度器"""
        self._running = False
        for task in self._tasks:
            task.cancel()
    
    async def _topic_summary_task(self):
        """定期为话题生成摘要"""
        while self._running:
            try:
                await self._summarize_unfinished_topics()
            except Exception as e:
                print(f"Topic summary task error: {e}")
            await asyncio.sleep(3600)
    
    async def _cleanup_task(self):
        """定期清理过期数据"""
        while self._running:
            try:
                await self._cleanup_old_guest_conversations()
            except Exception as e:
                print(f"Cleanup task error: {e}")
            await asyncio.sleep(86400)
    
    async def _summarize_unfinished_topics(self):
        """为未生成摘要的话题生成摘要"""
        db = get_database()
        
        topics = await db.conversation_topics.find({
            "$or": [
                {"summary": None},
                {"summary": ""}
            ],
            "message_count": {"$gte": 5}
        }).limit(10).to_list(10)
        
        if not topics:
            return
        
        from ..services.topic_summarizer import topic_summarizer
        
        for topic in topics:
            try:
                await topic_summarizer.update_topic_summary(topic["_id"])
                print(f"Updated summary for topic: {topic.get('topic', 'unknown')}")
            except Exception as e:
                print(f"Failed to update topic {topic['_id']}: {e}")
    
    async def _cleanup_old_guest_conversations(self):
        """清理超过30天的访客会话"""
        db = get_database()
        
        cutoff = datetime.utcnow() - timedelta(days=30)
        
        result = await db.conversations.delete_many({
            "user_id": None,
            "created_at": {"$lt": cutoff}
        })
        
        if result.deleted_count > 0:
            print(f"Cleaned up {result.deleted_count} old guest conversations")


task_scheduler = TaskScheduler()
