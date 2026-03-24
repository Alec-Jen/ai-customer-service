#!/bin/bash
# AI智能客服平台 - 停止脚本
# 用法: ./stop.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "  AI智能客服平台 - 停止中..."
echo "=========================================="

docker compose -f docker/docker-compose.yml down

echo ""
echo "✓ 服务已停止"
echo "  注意: 数据已持久化到 docker/data/ 目录"
echo ""
