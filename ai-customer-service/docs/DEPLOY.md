# AI智能客服平台 - 部署指南

## 环境要求

### 已有的服务（1Panel部署）
- ✅ MongoDB 8.2.5 (端口27017)
- ✅ LiteLLM (端口4000)
- ✅ Ollama (端口11434)
- ✅ OpenResty (Web服务器)

### 需要准备
1. **DeepSeek API Key** - [申请地址](https://platform.deepseek.com/)
2. **通义千问API Key** - [申请地址](https://bailian.console.aliyun.com/)（可选）
3. **企业微信群机器人** - 用于发送商机/工单通知

---

## 部署方式

### 方式一：通过1Panel部署（推荐）

1. **进入1Panel**
   - 访问 http://您的服务器IP:10086
   - 登录1Panel

2. **创建应用**
   - 点击「应用商店」或「容器」
   - 选择「创建应用」
   - 选择「Docker Compose」

3. **填写配置**
   - 应用名称：`ai-customer-service`
   - .compose文件内容：复制 `docker/docker-compose.yml` 的内容
   - 或直接上传 docker 文件夹

4. **环境变量配置**
   - 复制 `.env.example` 为 `.env`
   - 填写以下必填项：
     - `DEEPSEEK_API_KEY`：您的DeepSeek API Key
     - `QWEN_API_KEY`：您的通义千问API Key
     - `WECOM_WEBHOOK_URL`：企业微信机器人Webhook地址

5. **网络配置**
   - 选择加入 `1panel-network` 网络（以便访问MongoDB）

6. **完成部署**
   - 点击创建
   - 等待容器启动完成

### 方式二：命令行部署

```bash
# 进入项目目录
cd /home/alec/workspace/ai-customer-service

# 复制环境变量文件
cp .env.example .env

# 编辑.env文件，填写API Key等配置
nano .env

# 构建并启动服务
cd docker
docker-compose up -d

# 查看日志
docker-compose logs -f ai-customer-service
```

---

## 初始化数据库

容器启动后，需要初始化数据库和创建管理员账号：

```bash
# 进入容器
docker exec -it ai-customer-service bash

# 初始化数据库
python scripts/init_db.py

# 初始化知识库（可选，包含常见问题）
python scripts/init_knowledge.py

# 初始化示例商品和服务数据（可选）
python scripts/seed_data.py

# 创建管理员账号
python scripts/create_admin.py
```

---

## 访问地址

部署完成后，访问以下地址：

| 服务 | 地址 | 说明 |
|------|------|------|
| **API服务** | http://服务器IP:18000 | 后端API |
| **健康检查** | http://服务器IP:18000/health | 服务状态 |
| **对话窗口** | 需嵌入网站 | 详见下方 |
| **管理后台** | http://服务器IP:18000/admin | 管理员界面 |

---

## 嵌入网站

### 1. 修改API地址

在 `chat.js` 初始化时指定API地址：

```javascript
AIClientChat.init({
    apiUrl: 'http://服务器IP:18000/api',
    title: '在线客服'
});
```

### 2. HTML嵌入代码

在网站HTML中添加：

```html
<!-- 引入CSS -->
<link rel="stylesheet" href="/static/chat-widget/chat.css">

<!-- 引入JS -->
<script src="/static/chat-widget/chat.js"></script>

<!-- 添加容器 -->
<div id="ai-chat-widget"></div>

<!-- 初始化 -->
<script>
AIClientChat.init({
    apiUrl: 'http://服务器IP:18000/api'
});
</script>
```

### 3. 静态文件部署

将 `frontend/chat-widget/` 目录部署到Web服务器的 `/static/chat-widget/` 路径

---

## 默认账号

| 类型 | 用户名 | 密码 | 说明 |
|------|--------|------|------|
| **管理员** | admin | admin123 | 超级管理员，可登录管理后台 |
| **用户** | 无 | 无 | 游客可直接对话，10条后需注册 |

---

## 配置说明

### 环境变量说明

| 变量名 | 必填 | 默认值 | 说明 |
|--------|------|--------|------|
| DEEPSEEK_API_KEY | ✅ | - | DeepSeek API密钥 |
| QWEN_API_KEY | ❌ | - | 通义千问API密钥 |
| MONGODB_URL | ❌ | 容器内连接地址 | MongoDB连接地址 |
| LITELLM_API_BASE | ❌ | http://litellm:4000 | LiteLLM地址 |
| WECOM_WEBHOOK_URL | ❌ | - | 企业微信Webhook |
| DEBUG | ❌ | true | 调试模式 |

---

## 故障排查

### 1. 容器无法启动
```bash
# 查看日志
docker logs ai-customer-service

# 常见问题：MongoDB连接失败
# 检查MONGODB_URL是否正确
```

### 2. API无法访问
```bash
# 检查端口映射
docker port ai-customer-service

# 检查防火墙
firewall-cmd --list-ports
```

### 3. AI对话无响应
```bash
# 检查LiteLLM是否正常运行
curl http://localhost:4000/health

# 检查API Key是否配置正确
docker exec ai-customer-service env | grep API_KEY
```

---

## 下一步

1. ✅ 完成部署
2. ⬜ 初始化数据库
3. ⬜ 配置AI服务
4. ⬜ 嵌入网站
5. ⬜ 测试对话功能
