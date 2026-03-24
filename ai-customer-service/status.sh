#!/bin/bash
# AI智能客服平台 - 状态检查脚本
# 用法: ./status.sh

echo "=========================================="
echo "  AI智能客服平台 - 服务状态"
echo "=========================================="

echo ""
echo "Docker容器状态:"
docker compose -f docker/docker-compose.yml ps

echo ""
echo "=========================================="
echo "  API健康检查"
echo "=========================================="

# 检查后端API
if curl -sf http://localhost:13000/health > /dev/null 2>&1; then
    echo "  ✓ 后端API: 正常"
else
    echo "  ✗ 后端API: 异常"
fi

# 检查MongoDB连接
echo ""
echo "=========================================="
echo "  连接信息"
echo "=========================================="
echo ""
echo "  管理后台: http://localhost:13000/admin/"
echo "  API文档:  http://localhost:13000/docs"
echo ""
