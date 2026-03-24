#!/bin/bash
# AI智能客服平台 - 启动脚本
# 用法: ./start.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "  AI智能客服平台 - 启动中..."
echo "=========================================="

# 检查Docker环境
if ! command -v docker &> /dev/null; then
    echo "错误: Docker未安装"
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "错误: Docker Compose未安装"
    exit 1
fi

# 检查MongoDB连接
echo ""
echo "[1/4] 检查MongoDB连接..."
if docker network ls | grep -q 1panel-network; then
    echo "  ✓ 1panel-network网络已存在"
else
    echo "  ! 警告: 1panel-network不存在，将无法连接MongoDB"
fi

# 检查环境变量文件
if [ ! -f ".env" ]; then
    echo ""
    echo "[2/4] 创建环境变量配置文件..."
    cat > .env << 'EOF'
# AI智能客服平台环境变量配置
# 请根据实际情况修改以下配置

# DeepSeek API Key (可选，使用本地Ollama时可留空)
DEEPSEEK_API_KEY=

# 通义千问API Key (可选，使用本地Ollama时可留空)
QWEN_API_KEY=

# 企业微信Webhook通知地址 (可选)
WECOM_WEBHOOK_URL=
EOF
    echo "  ✓ 已创建.env配置文件，请编辑填写API Key"
fi

# 创建必要目录
echo ""
echo "[3/4] 创建数据目录..."
mkdir -p docker/data/uploads docker/logs
echo "  ✓ 数据目录已创建"

# 启动服务
echo ""
echo "[4/4] 启动Docker容器..."
docker compose -f docker/docker-compose.yml up -d --build

# 等待服务启动
echo ""
echo "等待服务启动..."
sleep 5

# 检查服务状态
echo ""
echo "=========================================="
echo "  服务状态检查"
echo "=========================================="

# 检查后端API
if curl -sf http://localhost:13000/health > /dev/null 2>&1; then
    echo "  ✓ 后端API: http://localhost:13000"
else
    echo "  ✗ 后端API: 启动中或失败，请查看日志: docker logs ai-customer-service"
fi

echo ""
echo "=========================================="
echo "  启动完成！"
echo "=========================================="
echo ""
echo "访问地址:"
echo "  - 管理后台: http://localhost:13000/admin/"
echo "  - API文档:  http://localhost:13000/docs"
echo "  - 健康检查: http://localhost:13000/health"
echo ""
echo "常用命令:"
echo "  - 查看日志: docker logs -f ai-customer-service"
echo "  - 停止服务: ./stop.sh"
echo "  - 重启服务: ./restart.sh"
echo ""
