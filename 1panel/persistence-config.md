# 1Panel 持久化配置方案

## 数据目录结构

```
/home/alec/workspace/1panel/
├── conf.d/                    # Nginx网站配置文件
│   ├── ai-lrdngs-fun.conf
│   ├── ai-lrdngs-fun-ssl.conf
│   ├── ai-lrdngs-com.conf
│   ├── ai-lrdngs-com-ssl.conf
│   ├── ollama.conf
│   └── wedding.conf
├── sites/ai-portal/          # 网站文件
├── logs/                      # Nginx日志
└── openresty/                # OpenResty配置
    └── nginx.conf

# 1Panel管理的SSL证书目录 (由1Panel自动管理)
/opt/1panel/apps/openresty/openresty/conf/ssl/
├── lrdngs.fun/
├── lrdngs.com/
├── ai.lrdngs.fun/
└── ai.lrdngs.com/
```

## 挂载配置

```bash
docker run -d --name 1Panel-openresty-DbzW \
  --network host \
  --restart always \
  -v /home/alec/workspace/1panel/conf.d:/usr/local/openresty/nginx/conf/conf.d \
  -v /opt/1panel/apps/openresty/openresty/conf/ssl:/usr/local/openresty/nginx/conf/ssl \
  -v /home/alec/workspace/1panel/sites/ai-portal:/www/sites/ai-portal \
  -v /home/alec/workspace/1panel/logs:/var/log/nginx \
  -v /home/alec/workspace/1panel/openresty/nginx.conf:/usr/local/openresty/nginx/conf/nginx.conf \
  -v /etc/localtime:/etc/localtime \
  1panel/openresty:latest
```

## 关键说明

1. **nginx.conf 修改**：
   - 将 `include /etc/nginx/conf.d/*.conf;` 改为
   - `include /usr/local/openresty/nginx/conf/conf.d/*.conf;`

2. **SSL证书目录**：
   - 由1Panel管理: `/opt/1panel/apps/openresty/openresty/conf/ssl/`
   - OpenResty读取: `/opt/1panel/apps/openresty/openresty/conf/ssl/`

3. **网站配置**：
   - 网站配置文件在 `/home/alec/workspace/1panel/conf.d/`
   - 网站文件在 `/home/alec/workspace/1panel/sites/ai-portal/`

4. **1Panel 数据库**：
   - 位于 `/opt/1panel/db/agent.db`
   - 已通过 `/opt` 挂载持久化

## 持久化清单

| 数据类型 | 位置 | 说明 |
|---------|------|------|
| 网站配置 | `/home/alec/workspace/1panel/conf.d/` | 需手动备份 |
| SSL证书 | `/opt/1panel/apps/openresty/openresty/conf/ssl/` | 1Panel管理 |
| 网站文件 | `/home/alec/workspace/1panel/sites/ai-portal/` | 需手动备份 |
| Nginx日志 | `/home/alec/workspace/1panel/logs/` | 需手动备份 |
| OpenResty配置 | `/home/alec/workspace/1panel/openresty/nginx.conf` | 需手动备份 |
| 1Panel数据库 | `/opt/1panel/db/` | 已通过/opt持久化 |

## 常用命令

```bash
# 重载Nginx配置
docker exec 1Panel-openresty-DbzW nginx -s reload

# 查看日志
docker logs 1Panel-openresty-DbzW -f

# 重启容器
docker restart 1Panel-openresty-DbzW
```

## 相关文档

- `website-separation-record.md` - 网站分离配置记录
