# AI智能客服平台 - 本地测试指南

## 环境信息

- **服务器IP**: `1.1.1.1` (需要替换为实际IP)
- **后端API端口**: `13000`
- **前端端口**: `13000` (通过同一端口访问)
- **API文档**: http://1.1.1.1:13000/docs
- **管理后台**: http://1.1.1.1:13000/admin/
- **聊天组件**: http://1.1.1.1:13000/chat-widget/

---

## 快速启动

```bash
cd /home/alec/workspace/ai-customer-service

# 启动服务
./start.sh

# 查看状态
./status.sh

# 查看日志
./logs.sh

# 停止服务
./stop.sh
```

---

## 测试用例

### 1. 健康检查

```bash
curl http://localhost:13000/health
```

**预期**: 返回 `{"status":"ok"}`

---

### 2. 管理后台登录

1. 访问 http://1.1.1.1:13000/admin/
2. 使用默认账号登录:
   - 用户名: `admin`
   - 密码: `admin123`

**预期**: 登录成功，进入仪表盘

---

### 3. AI对话测试

**API测试**:
```bash
curl -X POST http://localhost:13000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "你好，我想咨询一下电脑维修服务"}'
```

**前端测试**:
1. 访问 http://1.1.1.1:13000/admin/
2. 点击左侧"对话记录"菜单
3. 点击任意会话查看对话详情

---

### 4. 商机捕捉测试

1. 在对话中发送: "我想要采购50台办公电脑"
2. 检查商机列表: 管理后台 → 商机管理

**预期**: 系统自动创建商机记录

---

### 5. 报价生成测试

1. 在对话中发送: "给我报个价，联想笔记本T490"
2. 检查报价列表: 管理后台 → 订单管理 → 报价单

**预期**: 系统生成报价单

---

### 6. 工单创建测试

1. 在对话中发送: "帮我转人工"
2. 检查工单列表: 管理后台 → 工单管理

**预期**: 系统创建转人工工单

---

### 7. 商品管理测试

1. 访问 管理后台 → 商品管理
2. 点击"导入模板"下载Excel
3. 编辑Excel添加商品
4. 点击"导入数据"上传

**预期**: 商品批量导入成功

---

### 8. 知识库测试

1. 访问 管理后台 → 知识库管理
2. 添加FAQ问答对
3. 测试问答: 在对话中提问相关问题

**预期**: AI能根据知识库回答问题

---

## 常见问题

### Q: 服务启动失败
```bash
# 查看详细日志
docker logs ai-customer-service

# 检查MongoDB连接
docker exec -it ai-customer-service curl http://1Panel-mongodb-pf7Q:27017
```

### Q: API返回500错误
```bash
# 查看后端日志
docker logs -f ai-customer-service

# 检查数据库连接
docker exec -it ai-customer-service python -c "from app.core.database import db; print(db)"
```

### Q: 前端无法访问API
```bash
# 检查API是否正常运行
curl http://localhost:13000/health

# 检查API配置
# 文件: frontend/admin/js/config.js
```

---

## 生产部署

1. 复制 `docker/nginx.conf` 到 Nginx 配置目录
2. 修改 `server_name` 为实际域名
3. 启动 Nginx
4. 修改 `frontend/admin/js/config.js` 中的 `baseURL` 为 `/api`
5. 部署静态文件到 Nginx 指定目录
