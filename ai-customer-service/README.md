# AI智能客服平台

基于FastAPI + MongoDB的AI智能客服系统，支持对话、商机捕捉、订单报价等功能。

## 项目结构

```
ai-customer-service/
├── backend/           # 后端服务
├── frontend/          # 前端
├── config/            # 配置文件
├── scripts/           # 脚本
├── docker/            # Docker配置
├── docs/              # 文档
└── data/              # 数据目录
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python scripts/init_db.py

# 创建管理员
python scripts/create_admin.py

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 技术栈

- FastAPI - 后端框架
- MongoDB - 数据库
- LiteLLM - AI网关
- Ollama - 本地大模型
- Vue3/Native JS - 前端

## 文档

详见 [PROJECT_PLAN.md](./PROJECT_PLAN.md)
