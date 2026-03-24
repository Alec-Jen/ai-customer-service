"""
权限常量定义
"""
from typing import List

PERMISSION_GROUPS = {
    "dashboard": {
        "name": "数据看板",
        "icon": "fa-tachometer-alt",
        "permissions": ["dashboard.view"]
    },
    "conversations": {
        "name": "对话管理",
        "icon": "fa-comments",
        "permissions": ["conversations.view", "conversations.export"]
    },
    "leads": {
        "name": "商机管理",
        "icon": "fa-handshake",
        "permissions": ["leads.view", "leads.create", "leads.edit", "leads.delete", "leads.export", "leads.assign"]
    },
    "orders": {
        "name": "订单管理",
        "icon": "fa-shopping-cart",
        "permissions": ["orders.view", "orders.create", "orders.edit", "orders.confirm", "orders.cancel", "orders.export"]
    },
    "tickets": {
        "name": "工单管理",
        "icon": "fa-ticket-alt",
        "permissions": ["tickets.view", "tickets.create", "tickets.edit", "tickets.assign", "tickets.resolve"]
    },
    "products": {
        "name": "商品管理",
        "icon": "fa-box",
        "permissions": ["products.view", "products.create", "products.edit", "products.delete", "products.import", "products.export"]
    },
    "services": {
        "name": "服务管理",
        "icon": "fa-cogs",
        "permissions": ["services.view", "services.create", "services.edit", "services.delete", "services.import"]
    },
    "knowledge": {
        "name": "知识库",
        "icon": "fa-book",
        "permissions": ["knowledge.view", "knowledge.create", "knowledge.edit", "knowledge.delete", "knowledge.import"]
    },
    "templates": {
        "name": "模板管理",
        "icon": "fa-file-excel",
        "permissions": ["templates.view", "templates.download", "templates.import"]
    },
    "settings": {
        "name": "系统设置",
        "icon": "fa-cog",
        "permissions": ["settings.view", "settings.edit", "system.config"]
    },
    "users": {
        "name": "用户管理",
        "icon": "fa-users",
        "permissions": ["users.view", "users.edit"]
    },
    "admins": {
        "name": "管理员管理",
        "icon": "fa-user-shield",
        "permissions": ["admins.view", "admins.create", "admins.edit", "admins.delete", "roles.view", "roles.create", "roles.edit", "roles.delete"]
    }
}

ALL_PERMISSIONS: List[str] = []
for group in PERMISSION_GROUPS.values():
    ALL_PERMISSIONS.extend(group["permissions"])

DEFAULT_ROLES = {
    "super_admin": {
        "name": "超级管理员",
        "code": "super_admin",
        "description": "拥有所有权限",
        "permissions": ["*"]
    },
    "manager": {
        "name": "经理",
        "code": "manager",
        "description": "管理层权限，可查看所有数据",
        "permissions": [
            "dashboard.view",
            "conversations.view", "conversations.export",
            "leads.view", "leads.create", "leads.edit", "leads.export", "leads.assign",
            "orders.view", "orders.create", "orders.edit", "orders.confirm", "orders.cancel", "orders.export",
            "tickets.view", "tickets.create", "tickets.edit", "tickets.assign", "tickets.resolve",
            "products.view", "products.create", "products.edit",
            "services.view", "services.create", "services.edit",
            "knowledge.view", "knowledge.create", "knowledge.edit",
            "templates.view", "templates.download", "templates.import",
            "settings.view",
            "users.view"
        ]
    },
    "agent": {
        "name": "客服",
        "code": "agent",
        "description": "客服人员，可处理商机和工单",
        "permissions": [
            "dashboard.view",
            "conversations.view",
            "leads.view", "leads.edit", "leads.assign",
            "orders.view", "orders.confirm",
            "tickets.view", "tickets.edit", "tickets.assign", "tickets.resolve",
            "knowledge.view"
        ]
    },
    "technician": {
        "name": "技术员",
        "code": "technician",
        "description": "技术人员，可处理工单",
        "permissions": [
            "dashboard.view",
            "tickets.view", "tickets.edit", "tickets.resolve",
            "products.view",
            "knowledge.view"
        ]
    }
}
