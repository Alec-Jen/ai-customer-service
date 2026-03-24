from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from .core.database import Database
from .routers import (
    auth_router,
    user_router,
    chat_router,
    admin_router,
    product_router,
    service_router,
    lead_router,
    order_router,
    quote_router,
    ticket_router,
    category_router,
    knowledge_router,
    template_router
)

app = FastAPI(
    title="AI智能客服平台",
    description="基于AI的智能客服系统",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api")
app.include_router(user_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
app.include_router(product_router, prefix="/api")
app.include_router(service_router, prefix="/api")
app.include_router(lead_router, prefix="/api")
app.include_router(order_router, prefix="/api")
app.include_router(quote_router, prefix="/api")
app.include_router(ticket_router, prefix="/api")
app.include_router(category_router, prefix="/api")
app.include_router(knowledge_router, prefix="/api")
app.include_router(template_router, prefix="/api")

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

uploads_dir = os.path.join(base_dir, "data", "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

admin_dir = "/app/admin"
app.mount("/admin", StaticFiles(directory=admin_dir, html=True), name="admin")

chat_widget_dir = "/app/chat-widget"
app.mount("/chat-widget", StaticFiles(directory=chat_widget_dir), name="chat-widget")


@app.on_event("startup")
async def startup():
    """应用启动时连接数据库"""
    await Database.connect()
    print("Database connected successfully")


@app.on_event("shutdown")
async def shutdown():
    """应用关闭时断开数据库"""
    await Database.disconnect()
    print("Database disconnected")


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "AI智能客服平台",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
