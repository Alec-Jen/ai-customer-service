#!/bin/bash
# 定时向云服务器报告当前 IPv6 地址

CLOUD_SERVER="106.55.135.206"
CLOUD_PORT="8888"
INTERVAL=60

get_ipv6() {
    ip -6 addr show 2>/dev/null | grep "2409" | grep "mngtmpaddr" | head -1 | awk '{print $2}' | cut -d'/' -f1
}

send_ipv6() {
    local ipv6=$(get_ipv6)
    if [ -n "$ipv6" ]; then
        echo -n "$ipv6" | nc -w 5 "$CLOUD_SERVER" "$CLOUD_PORT" 2>/dev/null
        echo "$(date): Sent IPv6 $ipv6"
    else
        echo "$(date): No IPv6 address found"
    fi
}

while true; do
    send_ipv6
    sleep "$INTERVAL"
done
