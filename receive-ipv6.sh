#!/bin/bash
# 云服务器：接收家庭服务器 IPv6 地址并更新 Nginx 配置

PORT=8888
NGINX_CONF="/etc/nginx/sites-enabled/ai-portal-proxy.conf"

echo "Listening on port $PORT for IPv6 updates..."

while true; do
    # 接收 IPv6 地址
    IPv6=$(echo | nc -l -p "$PORT" 2>/dev/null)
    
    if [ -n "$IPv6" ]; then
        # 验证 IPv6 格式
        if [[ "$IPv6" =~ ^2409: ]]; then
            echo "$(date): Received IPv6: $IPv6"
            
            # 更新 Nginx 配置
            sed -i "s|proxy_pass http://\[.*\]|proxy_pass http://[$IPv6]|" "$NGINX_CONF"
            
            # 重载 Nginx
            sudo nginx -s reload 2>/dev/null
            
            echo "$(date): Updated Nginx config with $IPv6"
        else
            echo "$(date): Invalid IPv6 received: $IPv6"
        fi
    fi
done
