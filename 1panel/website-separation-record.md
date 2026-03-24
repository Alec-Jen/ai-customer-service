# 1Panel 网站配置分离记录

## 问题背景
1Panel v2.1.4 中 ai.lrdngs.fun 和 ai.lrdngs.com 两个域名被合并为一个网站配置，导致无法分别为两个域名申请 SSL 证书。

## 解决方案

### 1. Nginx 配置文件分离

在 OpenResty 容器的 `/home/www/conf.d/` 目录下创建独立的配置文件：

**ai-lrdngs-fun.conf** (HTTP)
```nginx
server {
    listen 80;
    listen [::]:80;
    server_name ai.lrdngs.fun;
    charset utf-8;
    root /www/sites/ai-portal;
    index index.html index.htm;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

**ai-lrdngs-fun-ssl.conf** (HTTPS)
```nginx
server {
    listen 443 ssl;
    listen [::]:443 ssl;
    server_name ai.lrdngs.fun;
    charset utf-8;

    ssl_certificate /usr/local/openresty/nginx/conf/ssl/lrdngs.fun/fullchain.pem;
    ssl_certificate_key /usr/local/openresty/nginx/conf/ssl/lrdngs.fun/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    root /www/sites/ai-portal;
    index index.html index.htm;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

**ai-lrdngs-com.conf** (HTTP)
```nginx
server {
    listen 80;
    listen [::]:80;
    server_name ai.lrdngs.com;
    charset utf-8;
    root /www/sites/ai-portal;
    index index.html index.htm;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

**ai-lrdngs-com-ssl.conf** (HTTPS)
```nginx
server {
    listen 443 ssl;
    listen [::]:443 ssl;
    server_name ai.lrdngs.com;
    charset utf-8;

    ssl_certificate /usr/local/openresty/nginx/conf/ssl/ai.lrdngs.com/fullchain.pem;
    ssl_certificate_key /usr/local/openresty/nginx/conf/ssl/ai.lrdngs.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    root /www/sites/ai-portal;
    index index.html index.htm;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

### 2. 数据库记录分离

在 `agent.db` 数据库中添加新的网站记录：

**websites 表记录**：
- ID=11: ai.lrdngs.fun (原始，SSL=lrdngs.fun)
- ID=12: ai.lrdngs.com (新增，SSL=lrdngs.com)

**website_domains 表记录**：
- ID=10: ai.lrdngs.fun -> website_id=11
- ID=12: ai.lrdngs.com -> website_id=11 (原始)
- ID=13: ai.lrdngs.com -> website_id=12 (新增)

**SQL 操作**：
```sql
-- 插入新网站记录
INSERT INTO websites (id, created_at, updated_at, protocol, primary_domain, type, alias, status, http_config, expire_date, proxy, site_dir, error_log, access_log, default_server, ip_v6, website_ssl_id, "user", "group")
VALUES (12, '2026-03-20 00:00:00+00:00', '2026-03-20 00:00:00+00:00', 'HTTPS', 'ai.lrdngs.com', 'proxy', 'ai-portal-com', 'running', 'HTTPToHTTPS', '2026-06-16 00:00:00+00:00', 'http://127.0.0.1:8080', '/www/sites/ai-portal', 0, 0, 1, 0, 6, 'www-data', 'www-data');

-- 插入域名记录
INSERT INTO website_domains (created_at, updated_at, website_id, domain, ssl, port)
VALUES ('2026-03-20 00:00:00+00:00', '2026-03-20 00:00:00+00:00', 12, 'ai.lrdngs.com', 1, 443);
```

## 注意事项

1. SSL 证书域名必须与网站域名匹配，否则浏览器会提示不安全
2. 数据库修改后需要重启 1Panel 容器使配置生效
3. OpenResty 配置修改后执行 `nginx -s reload` 重新加载

## 相关文件路径

- Nginx 配置: `/home/www/conf.d/`
- 网站根目录: `/www/sites/ai-portal/`
- SSL 证书: `/usr/local/openresty/nginx/conf/ssl/`
- 1Panel 数据库: `/opt/1panel/db/agent.db`
