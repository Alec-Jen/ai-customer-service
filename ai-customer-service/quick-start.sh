#!/bin/bash
# AI智能客服平台 - 快速启动脚本
# 用于在已有litellm容器的环境中启动

set -e

CONTAINER_NAME="ai-backend"
PORT=13000
MONGODB_URL="mongodb://alec:lrgsrqc5@1Panel-mongodb-pf7Q:27017"
MONGODB_DB="ai_customer_service"
OLLAMA_URL="http://1Panel-ollama-NYva:11434"

# 项目路径
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=========================================="
echo "  AI智能客服平台 - 快速启动"
echo "=========================================="

# 停止并删除旧容器
echo "清理旧容器..."
docker rm -f $CONTAINER_NAME 2>/dev/null || true

# 创建新容器
echo "创建容器..."
docker run -d \
    --name $CONTAINER_NAME \
    -p ${PORT}:3000 \
    --network 1panel-network \
    --entrypoint /bin/bash \
    docker.litellm.ai/berriai/litellm:main-latest \
    -c "sleep 10000"

# 等待容器启动
sleep 3

# 安装Python依赖
echo "安装依赖..."
docker exec $CONTAINER_NAME apk add --no-cache python3 py3-pip bash curl > /dev/null 2>&1
docker exec $CONTAINER_NAME pip3 install fastapi uvicorn[standard] motor pydantic-settings python-jose[cryptography] passlib bcrypt httpx > /dev/null 2>&1

# 创建目录
echo "创建目录..."
docker exec $CONTAINER_NAME mkdir -p /opt/ai-customer-service/app /opt/ai-customer-service/admin /opt/ai-customer-service/chat-widget /opt/ai-customer-service/data/uploads

# 复制代码
echo "复制代码..."
docker cp ${PROJECT_DIR}/backend/. $CONTAINER_NAME:/opt/ai-customer-service/app/
docker cp ${PROJECT_DIR}/frontend/admin/. $CONTAINER_NAME:/opt/ai-customer-service/admin/
docker cp ${PROJECT_DIR}/frontend/chat-widget/. $CONTAINER_NAME:/opt/ai-customer-service/chat-widget/

# 创建main.py
docker exec $CONTAINER_NAME bash -c 'cat > /opt/ai-customer-service/app/main.py << "EOFMAIN"
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from .core.database import Database
from .routers import (
    auth_router, user_router, chat_router, admin_router,
    product_router, service_router, lead_router, order_router,
    quote_router, ticket_router, category_router, knowledge_router, template_router
)

app = FastAPI(title="AI智能客服平台", description="基于AI的智能客服系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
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

BASE_DIR = "/opt/ai-customer-service"
app.mount("/", StaticFiles(directory=f"{BASE_DIR}/chat-widget", html=True), name="chat")
app.mount("/admin", StaticFiles(directory=f"{BASE_DIR}/admin", html=True), name="admin")
uploads_dir = f"{BASE_DIR}/data/uploads"
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

@app.on_event("startup")
async def startup():
    await Database.connect()
    print("Database connected successfully")

@app.on_event("shutdown")
async def shutdown():
    await Database.disconnect()
    print("Database disconnected")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
EOFMAIN'

# 启动服务
echo "启动服务..."
docker exec $CONTAINER_NAME bash -c "cd /opt/ai-customer-service && MONGODB_URL='${MONGODB_URL}' MONGODB_DATABASE='${MONGODB_DB}' PORT=3000 nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 3000 > /tmp/backend.log 2>&1 &"

# 等待服务启动
sleep 10

# 检查状态
if curl -sf http://localhost:${PORT}/health > /dev/null 2>&1; then
    echo ""
    echo "=========================================="
    echo "  ✅ 服务启动成功！"
    echo "=========================================="
    echo ""
    echo "访问地址:"
    echo "  - 聊天首页: http://localhost:${PORT}/"
    echo "  - 管理后台: http://localhost:${PORT}/admin/"
    echo "  - API文档:  http://localhost:${PORT}/docs"
    echo ""
    echo "默认账号: admin / admin123"
else
    echo ""
    echo "❌ 服务启动失败，请检查日志: docker logs $CONTAINER_NAME"
fi
