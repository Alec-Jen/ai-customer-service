# 技术服务平台部署方案

## 架构

```
用户 → ai.lrdngs.com → DNS: 106.55.135.206 → Nginx 反向代理 → SSH 反向隧道 → 家庭服务器 OpenResty
```

## 域名

| 域名 | 用途 | A 记录 | AAAA 记录 |
|------|------|--------|-----------|
| ai.lrdngs.com | 技术服务平台 | 106.55.135.206 | 2409:8a04:7f13:a41:20c:29ff:fec4:992a |
| ai.lrdngs.fun | 技术服务平台 | 106.55.135.206 | 2409:8a04:7f13:a41:20c:29ff:fec4:992a |

## ddns-go 配置

IPv6 正则匹配规则：`^2409:.*ff:fe.*`
- 匹配 EUI-64 格式地址（由 MAC 地址生成）
- 有效期约 3-5 天，稳定可靠
- 排除临时 /128 地址

## 关键信息

| 项目 | 值 |
|------|-----|
| 云服务器 IPv4 | 106.55.135.206 |
| 云服务器 SSH | alec@106.55.135.206 |
| 家庭服务器 | 通过 SSH 反向隧道暴露 |
| 隧道端口 | 8443 → 443 |
| OpenResty 容器 | 1Panel-openresty-DbzW |

## 实现方式

使用 **SSH 反向隧道**，家庭服务器主动连接到云服务器，将本地 443 端口映射到云服务器 8443 端口。

优点：
- 不需要云服务器有公网 IPv6
- 不需要家庭服务器有固定 IP
- 自动重连，稳定性好

## 组件

### 1. 反向隧道服务 (家庭服务器)

文件：`/home/alec/workspace/reverse-tunnel.sh`

```
ssh -R 8443:localhost:443 alec@106.55.135.206
```

Systemd 服务：`/etc/systemd/system/reverse-tunnel.service`

### 2. Nginx 反向代理 (云服务器)

文件：`/etc/nginx/sites-enabled/ai-portal-proxy.conf`

```
443 → localhost:8443 (通过 SSH 隧道连接家庭服务器 443)
```

### 3. SSL 证书 (云服务器)

Let's Encrypt 自动申请，位于：
- `/etc/letsencrypt/live/ai.lrdngs.com/fullchain.pem`
- `/etc/letsencrypt/ssl-dhparams.pem`

自动续期：Certbot timer

## 维护命令

### 家庭服务器

```bash
# 查看隧道状态
systemctl status reverse-tunnel

# 重启隧道
sudo systemctl restart reverse-tunnel

# 查看日志
journalctl -u reverse-tunnel -f
```

### 云服务器

```bash
# 查看 Nginx 状态
sudo systemctl status nginx

# 重载配置
sudo nginx -s reload

# 查看证书
sudo certbot certificates
```

## 注意事项

1. **云服务器安全组**：需开放 22 (SSH)、80 (HTTP)、443 (HTTPS)、8443 (隧道)
2. **家庭服务器**：需要保持 SSH 密钥登录云服务器
3. **带宽限制**：云服务器 3M 带宽，注意流量使用

## 当前状态

- [x] SSH 反向隧道已配置并运行
- [x] Nginx 反向代理已配置
- [x] SSL 证书已申请（Let's Encrypt）
- [x] ddns-go IPv6 规则正确
- [x] **腾讯云 443 端口安全组规则已放行**
- [ ] 持久化网站目录和 SSL 证书

## 未来架构

```
婚庆平台: love.lrdngs.com, love.lrdngs.fun
- 家庭服务器和云主机并行分流
```

## 更新日志

2026-03-20:
- 成功配置 SSH 反向隧道
- 实现通过云服务器中转访问家庭服务器
- 添加开机自启服务
- 配置 ddns-go IPv6 正则规则 `^2409:.*ff:fe.*`
- 发现腾讯云 443 端口安全组问题，联系客服处理
