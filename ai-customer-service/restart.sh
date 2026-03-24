#!/bin/bash
# AI智能客服平台 - 重启脚本
# 用法: ./restart.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "  AI智能客服平台 - 重启中..."
echo "=========================================="

docker compose -f docker/docker-compose.yml restart

echo ""
echo "✓ 服务已重启"
echo ""
