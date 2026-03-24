#!/bin/bash
# AI智能客服平台 - 查看日志脚本
# 用法: ./logs.sh [container_name]

CONTAINER_NAME=${1:-ai-customer-service}

echo "=========================================="
echo "  查看 $CONTAINER_NAME 日志 (Ctrl+C退出)"
echo "=========================================="

docker logs -f "$CONTAINER_NAME"
