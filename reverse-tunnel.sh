#!/bin/bash
# 家庭服务器：建立到云服务器的 SSH 反向隧道
# 将家庭服务器的 443 端口通过云服务器访问

CLOUD_HOST="106.55.135.206"
CLOUD_PORT="22"
LOCAL_PORT="443"
REMOTE_PORT="8443"
SSH_KEY="/home/alec/.ssh/id_ed25519"

echo "Starting SSH reverse tunnel to $CLOUD_HOST..."
while true; do
    ssh -o StrictHostKeyChecking=no \
        -o ServerAliveInterval=30 \
        -o ServerAliveCountMax=3 \
        -o ExitOnForwardFailure=yes \
        -N -R "$REMOTE_PORT":localhost:"$LOCAL_PORT" \
        -i "$SSH_KEY" \
        -p "$CLOUD_PORT" \
        "$CLOUD_HOST"
    
    echo "Connection lost, reconnecting in 10 seconds..."
    sleep 10
done
